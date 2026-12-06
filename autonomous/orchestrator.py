"""Daily Orchestrator & CLI for HSRI Autonomous Horizon."""

from __future__ import annotations

import argparse
import datetime
import json
import logging
import os
from pathlib import Path
from typing import Any, Dict, List, Optional

from autonomous.auditor import run_goodhart_boundary_audit
from autonomous.constitution import audit_prompt_inputs
from autonomous.crucible import run_crucible_evolution
from autonomous.experiments_sweep import run_tipping_point_sweep
from autonomous.memory import (
    FRONTIER_DATA_DIR,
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
from autonomous.pr_builder import build_tier_b_experiment_proposal, record_tier_b_proposal
from autonomous.quota import GeminiQuotaClient, PromptPrivacyError, QuotaConfig, QuotaExhaustedError
from autonomous.verifier import verify_cycle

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
    repo_root: Path,
    ledger_path: Path,
    crucible_result: Dict[str, Any],
    audit_result: Dict[str, Any],
) -> str:
    """Gather strictly public HSRI telemetry, crucible discoveries, and recent ledger history."""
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

    precursor_path = repo_root / "data" / "telemetry" / "precursor_summary.json"
    precursor_snapshot: Dict[str, Any] = {}
    if precursor_path.exists():
        try:
            precursor_snapshot = json.loads(precursor_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            precursor_snapshot = {"status": "unreadable"}

    context = json.dumps(
        {
            "recent_frontier_cycles": ledger_brief,
            "precursor_telemetry": {
                "master_precursor_threat_score": precursor_snapshot.get("master_precursor_threat_score"),
                "overall_classification": precursor_snapshot.get("overall_classification"),
                "provenance": precursor_snapshot.get("provenance"),
            },
            "crucible_discovery": {
                "archetype_key": crucible_result["archetype_key"],
                "archetype_name": crucible_result["archetype_name"],
                "metrics": crucible_result["metrics"],
                "discovered_red_policy": crucible_result["discovered_red_policy"],
                "discovered_blue_policy": crucible_result["discovered_blue_policy"],
            },
            "goodhart_audit": {
                "headline_finding": audit_result["headline_finding"],
            },
        },
        indent=2,
    )
    audit = audit_prompt_inputs(context)
    if not audit.passed:
        raise PromptPrivacyError("; ".join(audit.violations))
    return context


def _extract_hypothesis(proposal_text: str) -> str:
    """Extract concise hypothesis line from proposal output, handling markdown headings/bolding."""
    lines = [ln.strip() for ln in proposal_text.splitlines()]
    for idx, line in enumerate(lines):
        cleaned = line.replace("*", "").replace("#", "").strip()
        if cleaned.lower().startswith("hypothesis:"):
            inline = cleaned.split(":", 1)[1].strip()
            if inline:
                return inline[:320]
            for next_line in lines[idx + 1:]:
                candidate = next_line.lstrip("-*• ").replace("**", "").strip()
                if candidate:
                    return candidate[:320]
    for line in lines:
        candidate = line.lstrip("-*•# ").replace("**", "").strip()
        if candidate:
            return candidate[:320]
    return "Empty hypothesis"


def run_daily(
    mode: Optional[str] = None,
    provider_mode: str = "mock",
    archetype_key: Optional[str] = None,
    verify_suite: bool = False,
    verify_astro: bool = False,
    persist_dry_run: bool = False,
    propose_tier_b: bool = False,
    client: Optional[GeminiQuotaClient] = None,
    ledger_path: Path = LEDGER_PATH,
    status_path: Path = STATUS_PATH,
    latest_cycle_path: Path = LATEST_CYCLE_PATH,
    research_dir: Path = FRONTIER_RESEARCH_DIR,
    repo_root: Optional[Path] = None,
) -> CycleRecord:
    """Execute one bounded daily Autonomous Horizon cycle."""
    resolved_mode = get_autonomous_mode(mode)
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

    # Pure-Python experiential Crucible + Tipping-Point Sweep + Goodhart Audit (0 LLM calls)
    crucible_seed = 42 + next_index
    crucible_result = run_crucible_evolution(
        archetype_key=target_archetype,
        generations=12,
        population_size=12,
        seed=crucible_seed,
    )
    tipping_result = run_tipping_point_sweep(archetype_key=target_archetype)
    audit_result = run_goodhart_boundary_audit(seed=crucible_seed)

    active_client = client or GeminiQuotaClient(
        provider_mode=provider_mode,
        config=QuotaConfig.from_env(),
    )

    public_context = _load_public_context(root, ledger_path, crucible_result, audit_result)
    should_persist = (resolved_mode == "active") or persist_dry_run

    try:
        proposal_text = active_client.generate(
            role="proposal",
            system_prompt=(
                "You are the HSRI Autonomous Horizon Proposal Agent. Using ONLY public HSRI "
                "telemetry, pure-Python crucible outputs, and prior frontier cycles, propose one "
                "concise falsifiable hypothesis grounded in the crucible metrics. Never alter empirical country scores."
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
                "and crucible numbers for falsifiability, Rule 12 synthetic demarcation, and absence of overclaiming."
            ),
            user_prompt=(
                f"PROPOSAL:\n{proposal_text}\n\n"
                f"CRUCIBLE METRICS:\n{json.dumps(crucible_result['metrics'])}\n\n"
                "Provide a concise critique."
            ),
            temperature=0.1,
            max_output_tokens=2048,
        )

        dispatch_body = active_client.generate(
            role="dispatch",
            system_prompt=(
                "You are the HSRI Frontier Dispatch Writer. Summarize today's crucible discovery and "
                "critique clearly for human observers. Begin with `CLASS: AUTONOMOUS_RECURSIVE_OUTPUT`."
            ),
            user_prompt=(
                f"DATE: {date_str}\nCYCLE_ID: {cycle_id}\n"
                f"ARCHETYPE: {crucible_result['archetype_name']}\n"
                f"CRUCIBLE METRICS: {json.dumps(crucible_result['metrics'])}\n"
                f"GOODHART AUDIT: {audit_result['headline_finding']}\n"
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
    tipping_rel = "data/frontier/tipping_point_latest.json"
    audit_rel = "data/frontier/audit_latest.json"
    ledger_rel = "data/frontier/ledger.jsonl"
    status_rel = "data/frontier/status.json"
    candidate_paths = [dispatch_rel, latest_rel, crucible_rel, tipping_rel, audit_rel, ledger_rel, status_rel]

    dispatch_md = (
        f"<!-- CLASS: AUTONOMOUS_RECURSIVE_OUTPUT -->\n"
        f"# Autonomous Horizon Dispatch — {date_str} ({cycle_id})\n\n"
        f"> **Provenance**: `CLASS: AUTONOMOUS_RECURSIVE_OUTPUT` / `CLASS: SYNTHETIC_EXPERIMENT_SIMULATION` (Separate from audited 148-country HSRI benchmark)\n"
        f"> **Mode**: `{resolved_mode}` | **Model**: `{active_client.usage.model}` | **Target**: `{crucible_result['archetype_name']}`\n\n"
        f"## Hypothesis\n{hypothesis}\n\n"
        f"## Pure-Python Crucible Summary (0 LLM Calls)\n"
        f"- **Baseline $T_{{\\text{{half}}}}$:** `{crucible_result['metrics']['baseline_t_half_hours']}h`\n"
        f"- **Red Attack $T_{{\\text{{half}}}}$:** `{crucible_result['metrics']['red_attack_t_half_hours']}h` (compression `{crucible_result['metrics']['cascade_compression_hours']}h`)\n"
        f"- **Blue Defended $T_{{\\text{{half}}}}$:** `{crucible_result['metrics']['blue_defended_t_half_hours']}h` (recovery `+{crucible_result['metrics']['defense_recovery_hours']}h`)\n"
        f"- **Air-Gap Tipping Cliff:** `{tipping_result['cliff_airgap_hour']}h` (`best={tipping_result['best_t_half_hours']}h`, `worst={tipping_result['worst_t_half_hours']}h`)\n"
        f"- **Goodhart Boundary Audit:** {audit_result['headline_finding']}\n\n"
        f"## Adversarial Critique\n{critique_text}\n\n"
        f"## Synthesis\n{dispatch_body}\n"
    )

    crucible_json = json.dumps(crucible_result, separators=(",", ":"), ensure_ascii=False)
    tipping_json = json.dumps(tipping_result, indent=2, ensure_ascii=False)
    audit_json = json.dumps(audit_result, indent=2, ensure_ascii=False)
    diff_lines = len(dispatch_md.splitlines()) + len(tipping_json.splitlines()) + len(audit_json.splitlines()) + 40

    verification = verify_cycle(
        changed_paths=candidate_paths,
        generated_texts={
            "proposal": f"CLASS: AUTONOMOUS_RECURSIVE_OUTPUT\n{proposal_text}",
            "critique": f"CLASS: AUTONOMOUS_RECURSIVE_OUTPUT\n{critique_text}",
            "dispatch": dispatch_md,
            "crucible_json": crucible_json,
            "tipping_json": tipping_json,
            "audit_json": audit_json,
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

    verdict = "ACCEPTED" if resolved_mode == "active" else "DRY_RUN"
    record = CycleRecord(
        cycle_id=cycle_id,
        timestamp_utc=timestamp_utc,
        date=date_str,
        mode=resolved_mode,
        track="Track A",
        tier="A",
        hypothesis=hypothesis,
        mutation_summary=(
            f"Crucible ({target_archetype}) + Goodhart audit verified; "
            f"compression={crucible_result['metrics']['cascade_compression_hours']}h, "
            f"recovery=+{crucible_result['metrics']['defense_recovery_hours']}h."
        ),
        metric_delta=crucible_result["metrics"],
        verdict=verdict,
        rejection_category="none",
        artifacts=candidate_paths if should_persist else [],
        quota_usage=active_client.usage.to_dict(),
    )

    if should_persist:
        frontier_dir = latest_cycle_path.parent
        frontier_dir.mkdir(parents=True, exist_ok=True)
        research_dir.mkdir(parents=True, exist_ok=True)

        (research_dir / f"dispatch_{date_str}.md").write_text(dispatch_md, encoding="utf-8")
        (frontier_dir / "crucible_latest.json").write_text(crucible_json + "\n", encoding="utf-8")
        (frontier_dir / "tipping_point_latest.json").write_text(tipping_json + "\n", encoding="utf-8")
        (frontier_dir / "audit_latest.json").write_text(audit_json + "\n", encoding="utf-8")
        latest_cycle_path.write_text(
            json.dumps(record.to_dict(), indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
        if propose_tier_b:
            proposal = build_tier_b_experiment_proposal(
                date_str=date_str,
                archetype_key=target_archetype,
                cliff_airgap_hour=tipping_result["cliff_airgap_hour"],
                repo_root=root,
                write_files=True,
            )
            record_tier_b_proposal(proposal, frontier_dir / "pr_proposals.json")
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
        )
        print(json.dumps(record.to_dict(), indent=2))
        if record.verdict == "REJECTED" and record.rejection_category != "quota_exhausted":
            return 1
        return 0

    return 1
