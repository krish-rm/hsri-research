"""Empirical Telemetry Calibration & External Ground-Truth Feedback Loop (0 LLM calls)."""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional


@dataclass
class ForecastRecord:
    """Falsifiable 24-hour macro precursor forecast logged to `forecasts.jsonl`."""

    forecast_id: str
    cycle_id: str
    date: str
    predicted_threat_score: float
    predicted_delta_t_seconds: float
    prob_cors_10_persists: float
    prob_hptg_above_075: float
    scored: bool = False
    actual_threat_score: Optional[float] = None
    actual_delta_t_seconds: Optional[float] = None
    brier_score: Optional[float] = None
    threat_abs_error: Optional[float] = None
    meta: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ForecastRecord":
        return cls(
            forecast_id=str(data.get("forecast_id", "")),
            cycle_id=str(data.get("cycle_id", "")),
            date=str(data.get("date", "")),
            predicted_threat_score=float(data.get("predicted_threat_score", 0.0)),
            predicted_delta_t_seconds=float(data.get("predicted_delta_t_seconds", 0.0)),
            prob_cors_10_persists=float(data.get("prob_cors_10_persists", 0.5)),
            prob_hptg_above_075=float(data.get("prob_hptg_above_075", 0.5)),
            scored=bool(data.get("scored", False)),
            actual_threat_score=data.get("actual_threat_score"),
            actual_delta_t_seconds=data.get("actual_delta_t_seconds"),
            brier_score=data.get("brier_score"),
            threat_abs_error=data.get("threat_abs_error"),
            meta=dict(data.get("meta") or {}),
        )


def _read_precursor_snapshot(repo_root: Path) -> Dict[str, Any]:
    path = repo_root / "data" / "telemetry" / "precursor_summary.json"
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return {}


def _load_forecasts(forecasts_path: Path) -> List[ForecastRecord]:
    if not forecasts_path.exists():
        return []
    records: List[ForecastRecord] = []
    for line in forecasts_path.read_text(encoding="utf-8").splitlines():
        trimmed = line.strip()
        if not trimmed:
            continue
        records.append(ForecastRecord.from_dict(json.loads(trimmed)))
    return records


def _save_forecasts(forecasts_path: Path, records: List[ForecastRecord]) -> None:
    forecasts_path.parent.mkdir(parents=True, exist_ok=True)
    body = "\n".join(json.dumps(r.to_dict(), ensure_ascii=False) for r in records)
    forecasts_path.write_text((body + "\n") if body else "", encoding="utf-8")


def run_calibration_cycle(
    cycle_id: str,
    date_str: str,
    repo_root: Path,
    forecasts_path: Path,
    persist: bool = False,
) -> Dict[str, Any]:
    """
    Score unscored prior forecasts against live precursor telemetry and issue the next
    24h falsifiable empirical forecast. Uses 0 LLM calls.
    """
    snapshot = _read_precursor_snapshot(repo_root)
    threat_now = float(snapshot.get("master_precursor_threat_score") or 8.44)
    s1 = snapshot.get("stream_1_autonomy_seismometer") or {}
    s2 = snapshot.get("stream_2_latent_drift_detector") or {}
    s3 = snapshot.get("stream_3_verification_wedge") or {}

    hptg_now = float(s1.get("hptg") or 0.7557)
    delta_t_now = float(s3.get("delta_t_seconds") or 4798.5)
    cors_now = float(s3.get("cors_rating") or 10.0)
    vel_per_month = float(s3.get("velocity_per_month") or 156.413)
    wedge_ratio = float(s3.get("wedge_ratio") or 3200.0)
    parseability = float(s2.get("human_parseability") or 0.306)

    records = _load_forecasts(forecasts_path)

    # 1. Score any unscored prior forecast(s) from earlier dates/cycles
    outcome_cors_10 = 1.0 if cors_now >= 9.9 else 0.0
    outcome_hptg_075 = 1.0 if hptg_now >= 0.75 else 0.0
    newly_scored = 0

    for rec in records:
        if rec.scored or rec.cycle_id == cycle_id:
            continue
        brier_cors = (rec.prob_cors_10_persists - outcome_cors_10) ** 2
        brier_hptg = (rec.prob_hptg_above_075 - outcome_hptg_075) ** 2
        rec.brier_score = round((brier_cors + brier_hptg) / 2.0, 5)
        rec.actual_threat_score = round(threat_now, 4)
        rec.actual_delta_t_seconds = round(delta_t_now, 2)
        rec.threat_abs_error = round(abs(rec.predicted_threat_score - threat_now), 4)
        rec.scored = True
        newly_scored += 1

    # 2. Issue next 24h kinematic forecast (bounded linear trend + sticky high-regime probability)
    daily_delta_t_drift = vel_per_month / 30.0
    next_forecast = ForecastRecord(
        forecast_id=f"FC-{cycle_id}",
        cycle_id=cycle_id,
        date=date_str,
        predicted_threat_score=round(min(10.0, max(0.0, threat_now)), 4),
        predicted_delta_t_seconds=round(delta_t_now + daily_delta_t_drift, 2),
        prob_cors_10_persists=0.95 if cors_now >= 9.9 else 0.50,
        prob_hptg_above_075=0.90 if hptg_now >= 0.75 else 0.35,
        meta={"telemetry_timestamp": snapshot.get("timestamp", "unknown")},
    )

    if persist:
        updated_records = [r for r in records if r.cycle_id != cycle_id] + [next_forecast]
        _save_forecasts(forecasts_path, updated_records)
        scored_pool = [r for r in updated_records if r.scored and r.brier_score is not None]
    else:
        scored_pool = [r for r in records if r.scored and r.brier_score is not None]

    mean_brier = (
        round(sum(r.brier_score for r in scored_pool if r.brier_score is not None) / len(scored_pool), 5)
        if scored_pool
        else None
    )
    mean_mae = (
        round(sum(r.threat_abs_error for r in scored_pool if r.threat_abs_error is not None) / len(scored_pool), 4)
        if scored_pool
        else None
    )

    return {
        "classification": "CLASS: AUTONOMOUS_RECURSIVE_OUTPUT",
        "llm_calls_used": 0,
        "observed_telemetry": {
            "master_precursor_threat_score": threat_now,
            "cors_rating": cors_now,
            "delta_t_seconds": delta_t_now,
            "wedge_ratio": wedge_ratio,
            "hptg": hptg_now,
            "human_parseability": parseability,
        },
        "scored_forecasts_count": len(scored_pool),
        "newly_scored_this_cycle": newly_scored,
        "mean_brier_score": mean_brier,
        "mean_threat_mae": mean_mae,
        "next_forecast": next_forecast.to_dict(),
    }
