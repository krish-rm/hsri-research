"""Hash-Chained Frontier Ledger, Status Aggregation, and Circuit-Breaker Math (Frozen Kernel)."""

from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Tuple


REPO_ROOT = Path(__file__).resolve().parent.parent.parent
FRONTIER_DATA_DIR = REPO_ROOT / "data" / "frontier"
FRONTIER_RESEARCH_DIR = REPO_ROOT / "research" / "frontier"
LEDGER_PATH = FRONTIER_DATA_DIR / "ledger.jsonl"
STATUS_PATH = FRONTIER_DATA_DIR / "status.json"
LATEST_CYCLE_PATH = FRONTIER_DATA_DIR / "latest_cycle.json"

CIRCUIT_BREAKER_THRESHOLD = 3
STAGNATION_STREAK_THRESHOLD = 3
GENESIS_PREV_HASH = "0" * 64


@dataclass
class CycleRecord:
    """Single daily autonomous cycle record stored in hash-chained `data/frontier/ledger.jsonl`."""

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
    rejection_category: str = "none"  # none | quota_exhausted | skeptic_rejected | verification_failed | constitution_violation
    failure_reason: str = ""
    artifacts: List[str] = field(default_factory=list)
    quota_usage: Dict[str, Any] = field(default_factory=dict)
    prev_hash: str = ""
    entry_hash: str = ""

    def canonical_payload(self) -> Dict[str, Any]:
        """Return canonical payload excluding `entry_hash` for deterministic SHA-256 hashing."""
        data = asdict(self)
        data.pop("entry_hash", None)
        return data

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
            prev_hash=str(payload.get("prev_hash", "")),
            entry_hash=str(payload.get("entry_hash", "")),
        )


def compute_entry_hash(record: CycleRecord) -> str:
    """Compute SHA-256 digest of a CycleRecord's canonical payload including `prev_hash`."""
    serialized = json.dumps(record.canonical_payload(), sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(serialized.encode("utf-8")).hexdigest()


def verify_ledger_chain(records: List[CycleRecord]) -> Tuple[bool, List[str]]:
    """Verify hash-chain continuity (`prev_hash` and `entry_hash`) across all ledger records."""
    errors: List[str] = []
    expected_prev = GENESIS_PREV_HASH
    for idx, rec in enumerate(records):
        if rec.prev_hash != expected_prev:
            errors.append(
                f"Entry {idx} ({rec.cycle_id}): prev_hash mismatch "
                f"(expected {expected_prev[:12]}..., got {rec.prev_hash[:12]}...)."
            )
        expected_hash = compute_entry_hash(rec)
        if rec.entry_hash != expected_hash:
            errors.append(
                f"Entry {idx} ({rec.cycle_id}): entry_hash mismatch "
                f"(expected {expected_hash[:12]}..., got {rec.entry_hash[:12]}...)."
            )
        expected_prev = rec.entry_hash or expected_hash
    return len(errors) == 0, errors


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


def count_rejection_streak(records: List[CycleRecord]) -> int:
    """
    Count trailing consecutive rejections (`verification_failed`, `constitution_violation`,
    and `skeptic_rejected`), excluding transient `quota_exhausted` and `DRY_RUN`.
    Surfaces scientific/engineering stagnation even when the CI circuit breaker stays open.
    """
    streak = 0
    for rec in reversed(records):
        if rec.verdict in ("ACCEPTED", "PR_OPENED"):
            break
        if rec.verdict == "DRY_RUN":
            continue
        if rec.verdict == "REJECTED":
            if rec.rejection_category == "quota_exhausted":
                continue
            streak += 1
    return streak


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
    rejection_streak = count_rejection_streak(records)
    chain_valid, chain_errors = verify_ledger_chain(records)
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
        "rejection_streak": rejection_streak,
        "stagnation_warning": rejection_streak >= STAGNATION_STREAK_THRESHOLD,
        "ledger_chain_valid": chain_valid,
        "ledger_chain_errors": chain_errors,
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
    """Hash-chain and append a CycleRecord to `ledger.jsonl`, then refresh `status.json`."""
    ledger_path.parent.mkdir(parents=True, exist_ok=True)
    status_path.parent.mkdir(parents=True, exist_ok=True)

    existing = load_ledger(ledger_path)
    prev_hash = existing[-1].entry_hash if existing and existing[-1].entry_hash else (
        compute_entry_hash(existing[-1]) if existing else GENESIS_PREV_HASH
    )
    record.prev_hash = prev_hash
    record.entry_hash = compute_entry_hash(record)

    with ledger_path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(record.to_dict(), ensure_ascii=False) + "\n")

    records = load_ledger(ledger_path)
    summary = build_status_summary(records, configured_mode=configured_mode)
    status_path.write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return summary
