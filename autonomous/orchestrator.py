"""Daily Orchestrator & CLI for HSRI Autonomous Horizon."""

from __future__ import annotations

import argparse
import datetime
import json
import logging
import os
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

from autonomous.constitution import audit_prompt_inputs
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
from autonomous.quota import GeminiQuotaClient, PromptPrivacyError, QuotaConfig, QuotaExhaustedError
from autonomous.verifier import verify_cycle

logger = logging.getLogger("autonomous.orchestrator")
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

VALID_MODES = ("dry_run", "active", "paused")


def get_autonomous_mode(override: Optional[str] = None) -> str:
    """Resolve `HSRI_AUTONOMOUS_MODE`, defaulting safely to `dry_run`."""
    raw = (override or os.getenv("HSRI_AUTONOMOUS_MODE", "dry_run")).strip().lower()
    if raw not in VALID_MODES:
        raise ValueError(f"Invalid autonomous mode '{raw}'. Expected one of {VALID_MODES}.")
    return raw


def _load_public_context(repo_root: Path, ledger_path: Path) -> str:
    """Gather strictly public HSRI telemetry and recent ledger history for prompt input."""
    recent_records = load_ledger(ledger_path)[-5:]
    ledger_brief = [
        {
            "cycle_id": r.cycle_id,
            "date": r.date,
            "track": r.track,
            "verdict": r.verdict,
            "rejection_category": r.rejection_category,
            "hypothesis": r.hypothesis[:200],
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
        },
        indent=2,
    )
    audit = audit_prompt_inputs(context)
    if not audit.passed:
        raise PromptPrivacyError("; ".join(audit.violations))
    return context


def _extract_hypothesis(proposal_text: str) -> str:
    """Extract concise hypothesis line from proposal output."""
    for line in proposal_text.splitlines():
        if line.strip().upper().startswith("HYPOTHESIS:"):
            return line.split(":", 1)[1].strip()
    return proposal_text.strip().splitlines()[0][:240] if proposal_text.strip() else "Empty hypothesis"


def run_daily(
    mode: Optional[str] = None,
    provider_mode: str = "mock",
    verify_suite: bool = False,
    verify_astro: bool = False,
    persist_dry_run: bool = False,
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

    active_client = client or GeminiQuotaClient(
        provider_mode=provider_mode,
        config=QuotaConfig.from_env(),
    )

    public_context = _load_public_context(root, ledger_path)
    should_persist = (resolved_mode == "active") or persist_dry_run

    try:
        proposal_text = active_client.generate(
            role="proposal",
            system_prompt=(
                "You are the HSRI Autonomous Horizon Proposal Agent. Using ONLY public HSRI "
                "telemetry and prior frontier cycles, propose one bounded synthetic simulation "
                "or resilience audit hypothesis. Never alter empirical country scores."
            ),
            user_prompt=f"PUBLIC CONTEXT:\n{public_context}\n\nPropose today's hypothesis.",
            temperature=0.2,
            max_output_tokens=600,
        )
        hypothesis = _extract_hypothesis(proposal_text)

        critique_text = active_client.generate(
            role="critique",
            system_prompt=(
                "You are the HSRI Adversarial Skeptic Reviewer. Audit the proposed hypothesis "
                "for falsifiability, Rule 12 synthetic demarcation, and absence of overclaiming."
            ),
            user_prompt=f"PROPOSAL:\n{proposal_text}\n\nProvide a concise critique.",
            temperature=0.1,
            max_output_tokens=600,
        )

        dispatch_body = active_client.generate(
            role="dispatch",
            system_prompt=(
                "You are the HSRI Frontier Dispatch Writer. Summarize today's cycle clearly for "
                "human observers. Begin with `CLASS: AUTONOMOUS_RECURSIVE_OUTPUT`."
            ),
            user_prompt=(
                f"DATE: {date_str}\nCYCLE_ID: {cycle_id}\n"
                f"PROPOSAL:\n{proposal_text}\n\nCRITIQUE:\n{critique_text}"
            ),
            temperature=0.2,
            max_output_tokens=1000,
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

    if "CLASS: AUTONOMOUS_RECURSIVE_OUTPUT" not in dispatch_body and "CLASS: SYNTHETIC_EXPERIMENT_SIMULATION" not in dispatch_body:
        dispatch_body = f"CLASS: AUTONOMOUS_RECURSIVE_OUTPUT\n\n{dispatch_body}"

    dispatch_rel = f"research/frontier/dispatch_{date_str}.md"
    latest_rel = "data/frontier/latest_cycle.json"
    ledger_rel = "data/frontier/ledger.jsonl"
    status_rel = "data/frontier/status.json"
    candidate_paths = [dispatch_rel, latest_rel, ledger_rel, status_rel]

    dispatch_md = (
        f"<!-- CLASS: AUTONOMOUS_RECURSIVE_OUTPUT -->\n"
        f"# Autonomous Horizon Dispatch — {date_str} ({cycle_id})\n\n"
        f"> **Provenance**: `CLASS: AUTONOMOUS_RECURSIVE_OUTPUT` (Separate from audited 148-country HSRI benchmark)\n"
        f"> **Mode**: `{resolved_mode}` | **Model**: `{active_client.usage.model}`\n\n"
        f"## Hypothesis\n{hypothesis}\n\n"
        f"## Adversarial Critique\n{critique_text}\n\n"
        f"## Synthesis\n{dispatch_body}\n"
    )

    diff_lines = len(dispatch_md.splitlines()) + 30
    verification = verify_cycle(
        changed_paths=candidate_paths,
        generated_texts={
            "proposal": f"CLASS: AUTONOMOUS_RECURSIVE_OUTPUT\n{proposal_text}",
            "critique": f"CLASS: AUTONOMOUS_RECURSIVE_OUTPUT\n{critique_text}",
            "dispatch": dispatch_md,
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
        mutation_summary=f"Generated verified daily frontier dispatch ({dispatch_rel}).",
        metric_delta={"checks_passed": len(verification.checks)},
        verdict=verdict,
        rejection_category="none",
        artifacts=candidate_paths if should_persist else [],
        quota_usage=active_client.usage.to_dict(),
    )

    if should_persist:
        research_dir.mkdir(parents=True, exist_ok=True)
        (research_dir / f"dispatch_{date_str}.md").write_text(dispatch_md, encoding="utf-8")
        latest_cycle_path.parent.mkdir(parents=True, exist_ok=True)
        latest_cycle_path.write_text(
            json.dumps(record.to_dict(), indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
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
    run_p.add_argument("--verify-suite", action="store_true", help="Run full pytest suite in verification ratchet.")
    run_p.add_argument("--verify-astro", action="store_true", help="Run site-astro build in verification ratchet.")
    run_p.add_argument("--persist-dry-run", action="store_true", help="Persist DRY_RUN record to local frontier ledger.")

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
            verify_suite=args.verify_suite,
            verify_astro=args.verify_astro,
            persist_dry_run=args.persist_dry_run,
        )
        print(json.dumps(record.to_dict(), indent=2))
        if record.verdict == "REJECTED" and record.rejection_category != "quota_exhausted":
            return 1
        return 0

    return 1
