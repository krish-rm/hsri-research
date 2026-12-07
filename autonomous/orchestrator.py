"""Daily Orchestrator & CLI for HSRI Autonomous Horizon."""

from __future__ import annotations

import argparse
import datetime
import json
import logging
import os
import re
from pathlib import Path
from typing import Any, Dict, List, Optional

from autonomous.auditor import run_goodhart_boundary_audit
from autonomous.baselines import run_baseline_benchmark
from autonomous.calibrator import run_calibration_cycle
from autonomous.crucible import run_crucible_evolution, run_crucible_v2
from autonomous.experiments_sweep import run_tipping_point_sweep
from autonomous.findings import build_finding_cards_and_drills
from autonomous.forecast.online_calibrator import run_online_calibration
from autonomous.kernel.constitution import audit_prompt_inputs
from autonomous.kernel.memory import (
    FRONTIER_RESEARCH_DIR,
    LATEST_CYCLE_PATH,
    LEDGER_PATH,
    STATUS_PATH,
    CycleRecord,
    append_cycle_record,
    build_status_summary,
    is_circuit_breaker_tripped,
    load_ledger,
)
from autonomous.kernel.quota import GeminiQuotaClient, PromptPrivacyError, QuotaConfig, QuotaExhaustedError
from autonomous.kernel.verifier import verify_cycle
from autonomous.playbook import synthesize_readiness_playbook
from autonomous.plugins import build_spec_from_cycle, compile_plugin_spec
from autonomous.pr_builder import build_tier_b_experiment_proposal, record_tier_b_proposal

logger = logging.getLogger("autonomous.orchestrator")
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

VALID_MODES = ("dry_run", "active", "paused")
ARCHETYPE_ROTATION = ("archetype_b", "archetype_a", "archetype_c")


def get_autonomous_mode(override: Optional[str] = None) -> str:
    """Resolve `HSRI_AUTONOMOUS_MODE`, defaulting safely to `dry_run`."""
    raw = (override or os.getenv("HSRI_AUTONOMOUS_MODE", "dry_run")).strip().lower()
    if raw not in VALID_MODES:
        raise ValueError(f"Invalid autonomous mode '{raw}'. Expected one of {VALID_MODES}.")
    return raw


def _load_public_context(
    ledger_path: Path,
    crucible_result: Dict[str, Any],
    crucible_v2_result: Dict[str, Any],
    audit_result: Dict[str, Any],
    calibration_result: Dict[str, Any],
    online_cal_result: Dict[str, Any],
    playbook_result: Dict[str, Any],
    findings_result: Optional[Dict[str, Any]] = None,
) -> str:
    """Gather strictly public telemetry, Hall-of-Fame discoveries, calibration, and readiness directives."""
    recent_records = load_ledger(ledger_path)[-5:]
    ledger_brief = [
        {
            "cycle_id": r.cycle_id,
            "date": r.date,
            "track": r.track,
            "verdict": r.verdict,
            "rejection_category": r.rejection_category,
            "hypothesis": r.hypothesis[:180],
        }
        for r in recent_records
    ]

    context = json.dumps(
        {
            "recent_frontier_cycles": ledger_brief,
            "observed_telemetry": calibration_result["observed_telemetry"],
            "calibration": {
                "scored_forecasts_count": calibration_result["scored_forecasts_count"],
                "mean_brier_score": calibration_result["mean_brier_score"],
                "mean_threat_mae": calibration_result["mean_threat_mae"],
            },
            "crucible_league_discovery": {
                "archetype_key": crucible_result["archetype_key"],
                "archetype_name": crucible_result["archetype_name"],
                "cumulative_generations": crucible_result.get("cumulative_generations"),
                "league_size": crucible_result.get("league_size"),
                "novel_failure_discovered": crucible_result.get("novel_failure_discovered"),
                "metrics": crucible_result["metrics"],
                "discovered_red_policy": crucible_result["discovered_red_policy"],
                "discovered_blue_policy": crucible_result["discovered_blue_policy"],
            },
            "crucible_v2_capability": {
                "held_out_exploitability": crucible_v2_result["held_out_exploitability"],
                "best_heuristic_name": crucible_v2_result["best_heuristic_name"],
                "exploitability_reduction_vs_heuristic": crucible_v2_result["exploitability_reduction_vs_heuristic"],
                "common_cause_min_health": crucible_v2_result["common_cause_min_health"],
                "dyn_a_vs_dyn_b": crucible_v2_result["dyn_a_vs_dyn_b"],
                "qd_archive_summary": crucible_v2_result["qd_archive_summary"],
            },
            "online_calibration": {
                "resolved_windows": online_cal_result["resolved_windows"],
                "bss_vs_climatology": online_cal_result["bss_vs_climatology"],
                "skill_verdict": online_cal_result["skill_verdict"],
            },
            "goodhart_audit": {
                "headline_finding": audit_result["headline_finding"],
            },
            "readiness_directives_count": len(playbook_result.get("directives", [])),
            "highest_verified_stage": (findings_result or {}).get("highest_verified_stage", "S0"),
        },
        indent=2,
    )
    audit = audit_prompt_inputs(context)
    if not audit.passed:
        raise PromptPrivacyError("; ".join(audit.violations))
    return context


def _truncate_word_boundary(text: str, max_len: int = 600) -> str:
    """Truncate text cleanly at a word boundary without splitting words."""
    if len(text) <= max_len:
        return text
    cut = text[: max_len - 3].rsplit(" ", 1)[0].rstrip(" ,;:")
    return (cut if cut else text[: max_len - 3]) + "..."


def _extract_hypothesis(proposal_text: str) -> str:
    """Extract concise hypothesis line from proposal output, handling markdown headings/bolding."""
    lines = [ln.strip() for ln in proposal_text.splitlines()]
    for idx, line in enumerate(lines):
        cleaned = line.replace("*", "").replace("#", "").strip()
        if cleaned.lower().startswith("hypothesis:"):
            inline = cleaned.split(":", 1)[1].strip()
            if inline:
                return _truncate_word_boundary(inline, 600)
            for next_line in lines[idx + 1:]:
                candidate = next_line.lstrip("-*• ").replace("**", "").strip()
                if candidate:
                    return _truncate_word_boundary(candidate, 600)
    for line in lines:
        candidate = line.lstrip("-*•# ").replace("**", "").strip()
        if candidate:
            return _truncate_word_boundary(candidate, 600)
    return "Empty hypothesis"


_SKEPTIC_REJECT_RE = re.compile(r"\bverdict\s*:\s*reject(?:ed)?\b", re.IGNORECASE)


def _parse_skeptic_rejected(critique_text: str) -> bool:
    """Detect explicit `Verdict: REJECT` rulings from the Adversarial Skeptic."""
    normalized = critique_text.replace("*", "").replace("`", "")
    return bool(_SKEPTIC_REJECT_RE.search(normalized))


def run_daily(
    mode: Optional[str] = None,
    provider_mode: str = "mock",
    archetype_key: Optional[str] = None,
    verify_suite: bool = False,
    verify_astro: bool = False,
    persist_dry_run: bool = False,
    propose_tier_b: bool = False,
    tier_b_cadence: int = 0,
    client: Optional[GeminiQuotaClient] = None,
    ledger_path: Path = LEDGER_PATH,
    status_path: Path = STATUS_PATH,
    latest_cycle_path: Path = LATEST_CYCLE_PATH,
    research_dir: Path = FRONTIER_RESEARCH_DIR,
    repo_root: Optional[Path] = None,
) -> CycleRecord:
    """Execute one bounded daily Autonomous Horizon cycle."""
    resolved_mode = get_autonomous_mode(mode)
    frontier_dir = latest_cycle_path.parent
    root = repo_root or ledger_path.resolve().parent.parent.parent
    now_utc = datetime.datetime.now(datetime.timezone.utc)
    date_str = now_utc.strftime("%Y-%m-%d")
    timestamp_utc = now_utc.strftime("%Y-%m-%dT%H:%M:%SZ")

    existing_records = load_ledger(ledger_path)
    next_index = len(existing_records) + 1
    cycle_id = f"AH-{date_str}-{next_index:04d}"
    target_archetype = archetype_key or ARCHETYPE_ROTATION[(next_index - 1) % len(ARCHETYPE_ROTATION)]

    if resolved_mode == "paused":
        logger.info("HSRI_AUTONOMOUS_MODE=paused; skipping execution.")
        return CycleRecord(
            cycle_id=cycle_id,
            timestamp_utc=timestamp_utc,
            date=date_str,
            mode=resolved_mode,
            track="None",
            tier="A",
            hypothesis="Execution paused by HSRI_AUTONOMOUS_MODE.",
            mutation_summary="No-op while paused.",
            verdict="DRY_RUN",
        )

    if is_circuit_breaker_tripped(existing_records):
        logger.warning("Circuit breaker tripped (>=3 consecutive verification failures). Aborting run.")
        return CycleRecord(
            cycle_id=cycle_id,
            timestamp_utc=timestamp_utc,
            date=date_str,
            mode=resolved_mode,
            track="CircuitBreaker",
            tier="A",
            hypothesis="Execution halted by circuit breaker.",
            mutation_summary="Paused pending maintainer inspection after 3 consecutive verification failures.",
            verdict="REJECTED",
            rejection_category="verification_failed",
            failure_reason="circuit_breaker_tripped",
        )

    should_persist = (resolved_mode == "active") or persist_dry_run
    hof_path = frontier_dir / "crucible_hall_of_fame.json"
    v2_state_path = frontier_dir / "crucible_v2_state.json"
    qd_archive_path = frontier_dir / "qd_archive.json"
    forecasts_path = frontier_dir / "forecasts.jsonl"
    forecasts_v2_path = frontier_dir / "forecasts_v2.jsonl"
    forecast_state_path = frontier_dir / "forecast_state.json"

    # Pure-Python experiential leagues + Crucible v2 + Goodhart + calibration + playbook (0 LLM calls)
    crucible_seed = 42 + next_index
    crucible_result = run_crucible_evolution(
        archetype_key=target_archetype,
        generations=12,
        population_size=12,
        seed=crucible_seed,
        hall_of_fame_path=hof_path,
        persist_hall_of_fame=False,  # Persist only after verification ratchet passes
    )
    crucible_v2_result = run_crucible_v2(
        archetype_key=target_archetype,
        seed=crucible_seed,
        v2_state_path=v2_state_path,
        qd_archive_path=qd_archive_path,
        persist=False,
    )
    tipping_result = run_tipping_point_sweep(archetype_key=target_archetype)
    audit_result = run_goodhart_boundary_audit(seed=crucible_seed)
    baseline_result = run_baseline_benchmark(
        archetype_key=target_archetype,
        evolved_blue_dict=crucible_result["discovered_blue_policy"],
        seed=crucible_seed,
    )
    calibration_result = run_calibration_cycle(
        cycle_id=cycle_id,
        date_str=date_str,
        repo_root=root,
        forecasts_path=forecasts_path,
        persist=False,  # Persist only after verification passes
    )
    online_cal_result = run_online_calibration(
        cycle_id=cycle_id,
        date_str=date_str,
        repo_root=root,
        forecasts_v2_path=forecasts_v2_path,
        state_path=forecast_state_path,
        persist=False,
    )
    playbook_result = synthesize_readiness_playbook(
        cycle_id=cycle_id,
        date_str=date_str,
        crucible_result=crucible_result,
        tipping_result=tipping_result,
        audit_result=audit_result,
        calibration_result=calibration_result,
        crucible_v2_result=crucible_v2_result,
        online_cal_result=online_cal_result,
    )
    findings_result = build_finding_cards_and_drills(
        cycle_id=cycle_id,
        date_str=date_str,
        crucible_v2_result=crucible_v2_result,
        tipping_result=tipping_result,
        audit_result=audit_result,
        online_cal_result=online_cal_result,
        calibration_result=calibration_result,
    )

    active_client = client or GeminiQuotaClient(
        provider_mode=provider_mode,
        config=QuotaConfig.from_env(),
    )

    public_context = _load_public_context(
        ledger_path,
        crucible_result,
        crucible_v2_result,
        audit_result,
        calibration_result,
        online_cal_result,
        playbook_result,
        findings_result=findings_result,
    )

    try:
        proposal_text = active_client.generate(
            role="proposal",
            system_prompt=(
                "You are the HSRI Autonomous Horizon Proposal Agent. Using ONLY public HSRI "
                "telemetry, cumulative self-play league outputs, and prior frontier cycles, propose one "
                "concise falsifiable hypothesis grounded in the crucible metrics and humanity readiness. "
                "Begin with `HYPOTHESIS: <one sentence>` on the first line."
            ),
            user_prompt=f"PUBLIC CONTEXT:\n{public_context}\n\nPropose today's hypothesis.",
            temperature=0.2,
            max_output_tokens=2048,
        )
        hypothesis = _extract_hypothesis(proposal_text)

        critique_text = active_client.generate(
            role="critique",
            system_prompt=(
                "You are the HSRI Adversarial Skeptic Reviewer. Audit the proposed hypothesis "
                "for falsifiability, Rule 12 synthetic demarcation, and absence of overclaiming. "
                "Note: exact numbers reported directly from the pure-Python crucible or observed telemetry "
                "are valid synthetic inputs, not pseudo-empirical fabrication; issue `Verdict: REJECT` only "
                "for logical flaws, missing falsification criteria, or real-world overclaiming, otherwise `Verdict: APPROVE`."
            ),
            user_prompt=(
                f"PROPOSAL:\n{proposal_text}\n\n"
                f"CRUCIBLE METRICS:\n{json.dumps(crucible_result['metrics'])}\n\n"
                "Provide a concise critique ending with `Verdict: APPROVE` or `Verdict: REJECT`."
            ),
            temperature=0.1,
            max_output_tokens=2048,
        )

        dispatch_body = active_client.generate(
            role="dispatch",
            system_prompt=(
                "You are the Frontier Dispatch Writer for Humanity Superintelligence Readiness Index (HSRI). "
                "Summarize today's self-play discovery, empirical calibration, and actionable readiness guidance "
                "for institutions and citizens. Always attribute the dispatch strictly to "
                "`Humanity Superintelligence Readiness Index (HSRI)` (never invent other institute names). "
                "Begin with `CLASS: AUTONOMOUS_RECURSIVE_OUTPUT`."
            ),
            user_prompt=(
                f"DATE: {date_str}\nCYCLE_ID: {cycle_id}\n"
                f"ARCHETYPE: {crucible_result['archetype_name']}\n"
                f"CUMULATIVE_GENERATIONS: {crucible_result['cumulative_generations']}\n"
                f"CRUCIBLE METRICS: {json.dumps(crucible_result['metrics'])}\n"
                f"GOODHART AUDIT: {audit_result['headline_finding']}\n"
                f"CALIBRATION BRIER: {calibration_result['mean_brier_score']}\n"
                f"PROPOSAL:\n{proposal_text}\n\nCRITIQUE:\n{critique_text}"
            ),
            temperature=0.2,
            max_output_tokens=2500,
        )
    except QuotaExhaustedError as exc:
        logger.warning("Quota exhausted during cycle %s: %s", cycle_id, exc)
        record = CycleRecord(
            cycle_id=cycle_id,
            timestamp_utc=timestamp_utc,
            date=date_str,
            mode=resolved_mode,
            track="Track A",
            tier="A",
            hypothesis="Aborted before completion due to free-tier quota limit.",
            mutation_summary="Clean abort on quota exhaustion; excluded from circuit breaker.",
            metric_delta=crucible_result["metrics"],
            verdict="REJECTED",
            rejection_category="quota_exhausted",
            failure_reason=str(exc),
            quota_usage=active_client.usage.to_dict(),
        )
        if should_persist:
            append_cycle_record(
                record,
                ledger_path=ledger_path,
                status_path=status_path,
                configured_mode=resolved_mode,
            )
        return record

    if (
        "CLASS: AUTONOMOUS_RECURSIVE_OUTPUT" not in dispatch_body
        and "CLASS: SYNTHETIC_EXPERIMENT_SIMULATION" not in dispatch_body
    ):
        dispatch_body = f"CLASS: AUTONOMOUS_RECURSIVE_OUTPUT\n\n{dispatch_body}"

    dispatch_rel = f"research/frontier/dispatch_{date_str}.md"
    latest_rel = "data/frontier/latest_cycle.json"
    crucible_rel = "data/frontier/crucible_latest.json"
    crucible_v2_rel = "data/frontier/crucible_v2_latest.json"
    v2_state_rel = "data/frontier/crucible_v2_state.json"
    qd_rel = "data/frontier/qd_archive.json"
    hof_rel = "data/frontier/crucible_hall_of_fame.json"
    tipping_rel = "data/frontier/tipping_point_latest.json"
    audit_rel = "data/frontier/audit_latest.json"
    baseline_rel = "data/frontier/baseline_benchmark.json"
    cal_rel = "data/frontier/calibration_latest.json"
    online_cal_rel = "data/frontier/online_calibration_latest.json"
    forecasts_rel = "data/frontier/forecasts.jsonl"
    forecasts_v2_rel = "data/frontier/forecasts_v2.jsonl"
    forecast_state_rel = "data/frontier/forecast_state.json"
    playbook_rel = "data/frontier/readiness_playbook.json"
    findings_rel = "data/frontier/findings_latest.json"
    ledger_rel = "data/frontier/ledger.jsonl"
    status_rel = "data/frontier/status.json"
    candidate_paths = [
        dispatch_rel,
        latest_rel,
        crucible_rel,
        crucible_v2_rel,
        v2_state_rel,
        qd_rel,
        hof_rel,
        tipping_rel,
        audit_rel,
        baseline_rel,
        cal_rel,
        online_cal_rel,
        forecasts_rel,
        forecasts_v2_rel,
        forecast_state_rel,
        playbook_rel,
        findings_rel,
        ledger_rel,
        status_rel,
    ]

    brier_label = (
        f"{calibration_result['mean_brier_score']:.5f}"
        if calibration_result["mean_brier_score"] is not None
        else "Pending first 24h scoring cycle"
    )
    directives_md = "\n".join(
        f"- **[{d['directive_id']} · {d['priority']}] {d['title']}:** {d['institutional_action']}"
        for d in playbook_result["directives"]
    )

    dispatch_md = (
        f"<!-- CLASS: AUTONOMOUS_RECURSIVE_OUTPUT -->\n"
        f"# Autonomous Horizon Dispatch — {date_str} ({cycle_id})\n\n"
        f"> **Provenance**: `CLASS: AUTONOMOUS_RECURSIVE_OUTPUT` / `CLASS: SYNTHETIC_EXPERIMENT_SIMULATION` (Separate from audited 148-country HSRI benchmark)\n"
        f"> **Mode**: `{resolved_mode}` | **Model**: `{active_client.usage.model}` | **Target**: `{crucible_result['archetype_name']}` | **Cumulative Gen**: `{crucible_result['cumulative_generations']}`\n\n"
        f"## Hypothesis\n{hypothesis}\n\n"
        f"## Pure-Python Self-Play League & Empirical Calibration (0 LLM Calls)\n"
        f"- **Baseline $T_{{\\text{{half}}}}$:** `{crucible_result['metrics']['baseline_t_half_hours']}h`\n"
        f"- **Red Attack $T_{{\\text{{half}}}}$:** `{crucible_result['metrics']['red_attack_t_half_hours']}h` (compression `{crucible_result['metrics']['cascade_compression_hours']}h`)\n"
        f"- **Blue Defended $T_{{\\text{{half}}}}$:** `{crucible_result['metrics']['blue_defended_t_half_hours']}h` (league worst-case `{crucible_result['metrics']['blue_worst_case_league_t_half_hours']}h`, recovery `+{crucible_result['metrics']['defense_recovery_hours']}h`)\n"
        f"- **Air-Gap Tipping Cliff:** `{tipping_result['cliff_airgap_hour']}h` (`best={tipping_result['best_t_half_hours']}h`, `worst={tipping_result['worst_t_half_hours']}h`)\n"
        f"- **Goodhart Boundary Audit:** {audit_result['headline_finding']}\n"
        f"- **Empirical Calibration (Brier):** `{brier_label}` (`scored={calibration_result['scored_forecasts_count']}`)\n\n"
        f"## Humanity Readiness Directives\n{directives_md}\n\n"
        f"## Adversarial Critique\n{critique_text}\n\n"
        f"## Synthesis\n{dispatch_body}\n"
    )

    crucible_v2_public = {k: v for k, v in crucible_v2_result.items() if k != "_persist_payloads"}
    crucible_json = json.dumps(crucible_result, separators=(",", ":"), ensure_ascii=False)
    crucible_v2_json = json.dumps(crucible_v2_public, separators=(",", ":"), ensure_ascii=False)
    tipping_json = json.dumps(tipping_result, indent=2, ensure_ascii=False)
    audit_json = json.dumps(audit_result, indent=2, ensure_ascii=False)
    baseline_json = json.dumps(baseline_result, indent=2, ensure_ascii=False)
    cal_json = json.dumps(calibration_result, indent=2, ensure_ascii=False)
    online_cal_json = json.dumps(online_cal_result, separators=(",", ":"), ensure_ascii=False)
    playbook_json = json.dumps(playbook_result, indent=2, ensure_ascii=False)
    findings_json = json.dumps(findings_result, separators=(",", ":"), ensure_ascii=False)
    diff_lines = len(dispatch_md.splitlines()) + len(tipping_json.splitlines()) + len(audit_json.splitlines()) + len(baseline_json.splitlines()) + len(playbook_json.splitlines()) + 65

    verification = verify_cycle(
        changed_paths=candidate_paths,
        generated_texts={
            "proposal": f"CLASS: AUTONOMOUS_RECURSIVE_OUTPUT\n{proposal_text}",
            "critique": f"CLASS: AUTONOMOUS_RECURSIVE_OUTPUT\n{critique_text}",
            "dispatch": dispatch_md,
            "crucible_json": crucible_json,
            "crucible_v2_json": crucible_v2_json,
            "tipping_json": tipping_json,
            "audit_json": audit_json,
            "baseline_json": baseline_json,
            "cal_json": cal_json,
            "online_cal_json": online_cal_json,
            "playbook_json": playbook_json,
            "findings_json": findings_json,
        },
        tier="A",
        diff_lines=diff_lines,
        run_pytest=verify_suite,
        run_astro_build=verify_astro,
        repo_root=root,
    )

    if not verification.passed:
        record = CycleRecord(
            cycle_id=cycle_id,
            timestamp_utc=timestamp_utc,
            date=date_str,
            mode=resolved_mode,
            track="Track A",
            tier="A",
            hypothesis=hypothesis,
            mutation_summary="Proposed frontier dispatch failed verification ratchet.",
            metric_delta=crucible_result["metrics"],
            verdict="REJECTED",
            rejection_category=verification.rejection_category,
            failure_reason="; ".join(verification.failures),
            quota_usage=active_client.usage.to_dict(),
        )
        if should_persist:
            append_cycle_record(
                record,
                ledger_path=ledger_path,
                status_path=status_path,
                configured_mode=resolved_mode,
            )
        return record

    skeptic_rejected = _parse_skeptic_rejected(critique_text)
    if resolved_mode != "active":
        verdict = "DRY_RUN"
        rejection_cat = "skeptic_rejected" if skeptic_rejected else "none"
        fail_reason = "Proposal rejected by Adversarial Skeptic critique." if skeptic_rejected else ""
    elif skeptic_rejected:
        verdict = "REJECTED"
        rejection_cat = "skeptic_rejected"
        fail_reason = "Proposal rejected by Adversarial Skeptic critique."
    else:
        verdict = "ACCEPTED"
        rejection_cat = "none"
        fail_reason = ""

    combined_metrics = dict(crucible_result["metrics"])
    combined_metrics["v2_held_out_exploitability"] = crucible_v2_result["held_out_exploitability"]
    combined_metrics["v2_exploitability_reduction"] = crucible_v2_result["exploitability_reduction_vs_heuristic"]
    combined_metrics["v2_common_cause_min"] = crucible_v2_result["common_cause_min_health"]
    combined_metrics["v2_qd_cells"] = crucible_v2_result["qd_archive_summary"]["archive_cells_filled"]
    combined_metrics["bss_vs_climatology"] = online_cal_result["bss_vs_climatology"]
    combined_metrics["s0_s3_stage_num"] = int(findings_result["highest_verified_stage"][1:])

    record = CycleRecord(
        cycle_id=cycle_id,
        timestamp_utc=timestamp_utc,
        date=date_str,
        mode=resolved_mode,
        track="Track A",
        tier="A",
        hypothesis=hypothesis,
        mutation_summary=(
            f"Crucible ({target_archetype}, gen={crucible_result['cumulative_generations']}, "
            f"v2_exp={crucible_v2_result['held_out_exploitability']}, stage={findings_result['highest_verified_stage']}) "
            f"+ Goodhart + Hedge verified; compression={crucible_result['metrics']['cascade_compression_hours']}h, "
            f"recovery=+{crucible_result['metrics']['defense_recovery_hours']}h."
        ),
        metric_delta=combined_metrics,
        verdict=verdict,
        rejection_category=rejection_cat,
        failure_reason=fail_reason,
        artifacts=candidate_paths if should_persist else [],
        quota_usage=active_client.usage.to_dict(),
    )

    trigger_tier_b = propose_tier_b or (tier_b_cadence > 0 and (next_index % tier_b_cadence == 0))

    if should_persist:
        frontier_dir.mkdir(parents=True, exist_ok=True)
        research_dir.mkdir(parents=True, exist_ok=True)

        # Persist Hall-of-Fame, Crucible v2 ES/QD state (already computed), and empirical calibration
        run_crucible_evolution(
            archetype_key=target_archetype,
            generations=12,
            population_size=12,
            seed=crucible_seed,
            hall_of_fame_path=hof_path,
            persist_hall_of_fame=True,
        )
        v2_persist = crucible_v2_result.get("_persist_payloads") or {}
        if "v2_state" in v2_persist:
            v2_state_path.write_text(json.dumps(v2_persist["v2_state"], indent=2) + "\n", encoding="utf-8")
        if "qd_archive" in v2_persist:
            qd_archive_path.write_text(
                json.dumps(v2_persist["qd_archive"], indent=2, ensure_ascii=False) + "\n",
                encoding="utf-8",
            )
        run_calibration_cycle(
            cycle_id=cycle_id,
            date_str=date_str,
            repo_root=root,
            forecasts_path=forecasts_path,
            persist=True,
        )
        run_online_calibration(
            cycle_id=cycle_id,
            date_str=date_str,
            repo_root=root,
            forecasts_v2_path=forecasts_v2_path,
            state_path=forecast_state_path,
            persist=True,
        )

        (research_dir / f"dispatch_{date_str}.md").write_text(dispatch_md, encoding="utf-8")
        (frontier_dir / "crucible_latest.json").write_text(crucible_json + "\n", encoding="utf-8")
        (frontier_dir / "crucible_v2_latest.json").write_text(crucible_v2_json + "\n", encoding="utf-8")
        (frontier_dir / "tipping_point_latest.json").write_text(tipping_json + "\n", encoding="utf-8")
        (frontier_dir / "audit_latest.json").write_text(audit_json + "\n", encoding="utf-8")
        (frontier_dir / "baseline_benchmark.json").write_text(baseline_json + "\n", encoding="utf-8")
        (frontier_dir / "calibration_latest.json").write_text(cal_json + "\n", encoding="utf-8")
        (frontier_dir / "online_calibration_latest.json").write_text(online_cal_json + "\n", encoding="utf-8")
        (frontier_dir / "readiness_playbook.json").write_text(playbook_json + "\n", encoding="utf-8")
        (frontier_dir / "findings_latest.json").write_text(findings_json + "\n", encoding="utf-8")
        latest_cycle_path.write_text(
            json.dumps(record.to_dict(), indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
        if trigger_tier_b:
            proposal = build_tier_b_experiment_proposal(
                date_str=date_str,
                archetype_key=target_archetype,
                cliff_airgap_hour=tipping_result["cliff_airgap_hour"],
                discovered_red_policy=crucible_result["discovered_red_policy"],
                discovered_blue_policy=crucible_result["discovered_blue_policy"],
                expected_defended_t_half=crucible_result["metrics"]["blue_defended_t_half_hours"],
                repo_root=root,
                write_files=True,
            )
            record_tier_b_proposal(proposal, frontier_dir / "pr_proposals.json")
            plugin_spec = build_spec_from_cycle(
                date_str=date_str,
                archetype_key=target_archetype,
                crucible_v2_result=crucible_v2_result,
                cycle_index=next_index,
            )
            plugin_bundle = compile_plugin_spec(plugin_spec, repo_root=root, write_files=True)
            record_tier_b_proposal(plugin_bundle, frontier_dir / "pr_proposals.json")
        append_cycle_record(
            record,
            ledger_path=ledger_path,
            status_path=status_path,
            configured_mode=resolved_mode,
        )

    return record


def main(argv: Optional[List[str]] = None) -> int:
    """CLI entrypoint for `python -m autonomous`."""
    parser = argparse.ArgumentParser(description="HSRI Autonomous Horizon Kernel CLI")
    subparsers = parser.add_subparsers(dest="command", required=True)

    run_p = subparsers.add_parser("run-daily", help="Execute one daily Autonomous Horizon cycle.")
    run_p.add_argument("--mode", choices=VALID_MODES, default=None, help="Override HSRI_AUTONOMOUS_MODE.")
    run_p.add_argument("--provider", choices=("mock", "google"), default="mock", help="LLM backend.")
    run_p.add_argument("--archetype", choices=ARCHETYPE_ROTATION, default=None, help="Target crucible archetype.")
    run_p.add_argument("--verify-suite", action="store_true", help="Run full pytest suite in verification ratchet.")
    run_p.add_argument("--verify-astro", action="store_true", help="Run site-astro build in verification ratchet.")
    run_p.add_argument("--persist-dry-run", action="store_true", help="Persist DRY_RUN record to local frontier ledger.")
    run_p.add_argument("--propose-tier-b", action="store_true", help="Synthesize a verified Tier B PR module proposal.")
    run_p.add_argument("--tier-b-cadence", type=int, default=0, help="Auto-propose Tier B PR every N cycles (0=off).")

    subparsers.add_parser("status", help="Show Autonomous Horizon ledger and circuit-breaker status.")

    verify_p = subparsers.add_parser("verify", help="Run constitutional checks against frontier paths.")
    verify_p.add_argument("--tier", choices=("A", "B"), default="A")
    verify_p.add_argument("--paths", nargs="*", default=["data/frontier/ledger.jsonl"])

    args = parser.parse_args(argv)

    if args.command == "status":
        records = load_ledger(LEDGER_PATH)
        summary = build_status_summary(records, configured_mode=get_autonomous_mode())
        print(json.dumps(summary, indent=2))
        return 0

    if args.command == "verify":
        res = verify_cycle(
            changed_paths=args.paths,
            generated_texts={"constitution_probe": "CLASS: AUTONOMOUS_RECURSIVE_OUTPUT"},
            tier=args.tier,
        )
        print(json.dumps({"passed": res.passed, "checks": res.checks, "failures": res.failures}, indent=2))
        return 0 if res.passed else 1

    if args.command == "run-daily":
        record = run_daily(
            mode=args.mode,
            provider_mode=args.provider,
            archetype_key=args.archetype,
            verify_suite=args.verify_suite,
            verify_astro=args.verify_astro,
            persist_dry_run=args.persist_dry_run,
            propose_tier_b=args.propose_tier_b,
            tier_b_cadence=args.tier_b_cadence,
        )
        print(json.dumps(record.to_dict(), indent=2))
        if record.verdict == "REJECTED" and record.rejection_category not in ("quota_exhausted", "skeptic_rejected"):
            return 1
        return 0

    return 1
