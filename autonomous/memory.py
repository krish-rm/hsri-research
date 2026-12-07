"""Append-only Frontier Ledger, Status Aggregation, and Circuit-Breaker Math."""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional


REPO_ROOT = Path(__file__).resolve().parent.parent
FRONTIER_DATA_DIR = REPO_ROOT / "data" / "frontier"
FRONTIER_RESEARCH_DIR = REPO_ROOT / "research" / "frontier"
LEDGER_PATH = FRONTIER_DATA_DIR / "ledger.jsonl"
STATUS_PATH = FRONTIER_DATA_DIR / "status.json"
LATEST_CYCLE_PATH = FRONTIER_DATA_DIR / "latest_cycle.json"

CIRCUIT_BREAKER_THRESHOLD = 3


@dataclass
class CycleRecord:
    """Single daily autonomous cycle record stored in `data/frontier/ledger.jsonl`."""

    cycle_id: str
    timestamp_utc: str
    date: str
    mode: str
    track: str
    tier: str
    hypothesis: str
    mutation_summary: str
    metric_delta: Dict[str, Any] = field(default_factory=dict)
    verdict: str = "DRY_RUN"  # ACCEPTED | PR_OPENED | REJECTED | DRY_RUN
    rejection_category: str = "none"  # none | quota_exhausted | verification_failed | constitution_violation
    failure_reason: str = ""
    artifacts: List[str] = field(default_factory=list)
    quota_usage: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        """Return JSON-serializable dictionary."""
        return asdict(self)

    @classmethod
    def from_dict(cls, payload: Dict[str, Any]) -> "CycleRecord":
        """Construct CycleRecord from parsed JSON object."""
        return cls(
            cycle_id=str(payload.get("cycle_id", "")),
            timestamp_utc=str(payload.get("timestamp_utc", "")),
            date=str(payload.get("date", "")),
            mode=str(payload.get("mode", "dry_run")),
            track=str(payload.get("track", "Track A")),
            tier=str(payload.get("tier", "A")),
            hypothesis=str(payload.get("hypothesis", "")),
            mutation_summary=str(payload.get("mutation_summary", "")),
            metric_delta=dict(payload.get("metric_delta") or {}),
            verdict=str(payload.get("verdict", "DRY_RUN")),
            rejection_category=str(payload.get("rejection_category", "none")),
            failure_reason=str(payload.get("failure_reason", "")),
            artifacts=list(payload.get("artifacts") or []),
            quota_usage=dict(payload.get("quota_usage") or {}),
        )


def load_ledger(ledger_path: Path = LEDGER_PATH) -> List[CycleRecord]:
    """Load chronological cycle records from `ledger.jsonl`."""
    if not ledger_path.exists():
        return []
    records: List[CycleRecord] = []
    with ledger_path.open("r", encoding="utf-8") as handle:
        for line in handle:
            stripped = line.strip()
            if not stripped:
                continue
            records.append(CycleRecord.from_dict(json.loads(stripped)))
    return records


def count_consecutive_verification_failures(records: List[CycleRecord]) -> int:
    """
    Count trailing consecutive genuine verification/constitution failures.

    Quota aborts (`quota_exhausted`), healthy scientific rejections by the
    Adversarial Skeptic (`skeptic_rejected`), and `DRY_RUN` entries are excluded
    so transient API busyness or normal falsification never trips the circuit breaker.
    """
    consecutive = 0
    for rec in reversed(records):
        if rec.verdict in ("ACCEPTED", "PR_OPENED"):
            break
        if rec.verdict == "DRY_RUN":
            continue
        if rec.verdict == "REJECTED":
            if rec.rejection_category in ("quota_exhausted", "skeptic_rejected"):
                continue
            consecutive += 1
    return consecutive


def is_circuit_breaker_tripped(
    records: List[CycleRecord],
    threshold: int = CIRCUIT_BREAKER_THRESHOLD,
) -> bool:
    """Return True if genuine verification failures meet or exceed threshold."""
    return count_consecutive_verification_failures(records) >= threshold


def build_status_summary(
    records: List[CycleRecord],
    configured_mode: str = "dry_run",
) -> Dict[str, Any]:
    """Build aggregate observability metrics for `data/frontier/status.json`."""
    consecutive_failures = count_consecutive_verification_failures(records)
    return {
        "classification": "CLASS: AUTONOMOUS_RECURSIVE_OUTPUT",
        "configured_mode": configured_mode,
        "total_cycles": len(records),
        "accepted_count": sum(1 for r in records if r.verdict == "ACCEPTED"),
        "pr_opened_count": sum(1 for r in records if r.verdict == "PR_OPENED"),
        "dry_run_count": sum(1 for r in records if r.verdict == "DRY_RUN"),
        "rejected_verification_count": sum(
            1
            for r in records
            if r.verdict == "REJECTED"
            and r.rejection_category not in ("quota_exhausted", "skeptic_rejected")
        ),
        "rejected_skeptic_count": sum(
            1
            for r in records
            if r.verdict == "REJECTED" and r.rejection_category == "skeptic_rejected"
        ),
        "rejected_quota_count": sum(
            1
            for r in records
            if r.verdict == "REJECTED" and r.rejection_category == "quota_exhausted"
        ),
        "consecutive_verification_failures": consecutive_failures,
        "circuit_breaker_threshold": CIRCUIT_BREAKER_THRESHOLD,
        "circuit_breaker_tripped": consecutive_failures >= CIRCUIT_BREAKER_THRESHOLD,
        "latest_cycle": records[-1].to_dict() if records else None,
    }


def append_cycle_record(
    record: CycleRecord,
    ledger_path: Path = LEDGER_PATH,
    status_path: Path = STATUS_PATH,
    configured_mode: str = "dry_run",
) -> Dict[str, Any]:
    """Append a CycleRecord to `ledger.jsonl` and refresh `status.json`."""
    ledger_path.parent.mkdir(parents=True, exist_ok=True)
    status_path.parent.mkdir(parents=True, exist_ok=True)

    with ledger_path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(record.to_dict(), ensure_ascii=False) + "\n")

    records = load_ledger(ledger_path)
    summary = build_status_summary(records, configured_mode=configured_mode)
    status_path.write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return summary
