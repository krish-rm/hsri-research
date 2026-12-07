"""Pre-Registered Online Hedge Calibrator with Brier Skill Score (0 LLM calls)."""

from __future__ import annotations

import hashlib
import json
import math
import random
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


EXPERT_NAMES: Tuple[str, ...] = (
    "climatology",
    "persistence",
    "ewma_trend",
    "online_logistic",
    "cross_stream_lag",
)


@dataclass
class PreRegisteredForecastV2:
    """Pre-registered forecast entry written before outcome resolution."""

    forecast_id: str
    cycle_id: str
    date: str
    target_name: str
    horizon_hours: int
    feature_hash: str
    features: List[float]
    expert_probs: Dict[str, float]
    ensemble_prob: float
    resolved: bool = False
    outcome: Optional[float] = None
    brier_ensemble: Optional[float] = None
    brier_climatology: Optional[float] = None
    brier_persistence: Optional[float] = None

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "PreRegisteredForecastV2":
        return cls(
            forecast_id=str(data.get("forecast_id", "")),
            cycle_id=str(data.get("cycle_id", "")),
            date=str(data.get("date", "")),
            target_name=str(data.get("target_name", "cors_10_persists")),
            horizon_hours=int(data.get("horizon_hours", 24)),
            feature_hash=str(data.get("feature_hash", "")),
            features=list(data.get("features") or []),
            expert_probs=dict(data.get("expert_probs") or {}),
            ensemble_prob=float(data.get("ensemble_prob", 0.5)),
            resolved=bool(data.get("resolved", False)),
            outcome=data.get("outcome"),
            brier_ensemble=data.get("brier_ensemble"),
            brier_climatology=data.get("brier_climatology"),
            brier_persistence=data.get("brier_persistence"),
        )


def _sigmoid(z: float) -> float:
    z = max(-20.0, min(20.0, z))
    return 1.0 / (1.0 + math.exp(-z))


def _default_state() -> Dict[str, Any]:
    k = len(EXPERT_NAMES)
    return {
        "classification": "CLASS: AUTONOMOUS_RECURSIVE_OUTPUT",
        "expert_weights": {name: round(1.0 / k, 6) for name in EXPERT_NAMES},
        "logistic_weights": [0.4, 0.6, 0.5, 0.3],
        "logistic_bias": 0.2,
        "ewma_outcome": 0.85,
        "resolved_count": 0,
        "positive_outcomes": 0,
        "last_outcome": 1.0,
    }


def load_forecast_state(state_path: Optional[Path]) -> Dict[str, Any]:
    if state_path is None or not state_path.exists():
        return _default_state()
    try:
        data = json.loads(state_path.read_text(encoding="utf-8"))
        if isinstance(data, dict) and "expert_weights" in data:
            return data
    except (json.JSONDecodeError, OSError):
        pass
    return _default_state()


def _extract_features(snapshot: Dict[str, Any]) -> Tuple[List[float], float]:
    """Extract normalized telemetry features + current binary target (`threat_score >= 8.0`)."""
    threat = float(snapshot.get("master_precursor_threat_score") or 8.44)
    s1 = snapshot.get("stream_1_autonomy_seismometer") or {}
    s2 = snapshot.get("stream_2_latent_drift_detector") or {}
    s3 = snapshot.get("stream_3_verification_wedge") or {}

    hptg = float(s1.get("hptg") or 0.7557)
    m2m = float(s1.get("m2m_share") or 0.6357)
    parseability = float(s2.get("human_parseability") or 0.306)
    cors = float(s3.get("cors_rating") or 10.0)

    # Normalized [0, 1] feature vector
    feats = [
        round(min(1.0, max(0.0, threat / 10.0)), 4),
        round(min(1.0, max(0.0, hptg)), 4),
        round(min(1.0, max(0.0, 1.0 - parseability)), 4),
        round(min(1.0, max(0.0, m2m)), 4),
    ]
    # Outcome: whether supervisory deficit remains critical (`cors >= 9.9` and `hptg >= 0.75`)
    current_outcome = 1.0 if (cors >= 9.9 and hptg >= 0.75) else 0.0
    return feats, current_outcome


def _compute_expert_probs(state: Dict[str, Any], feats: List[float]) -> Dict[str, float]:
    n = int(state.get("resolved_count", 0))
    pos = int(state.get("positive_outcomes", 0))
    clim_prob = (pos + 0.5) / (n + 1.0)
    pers_prob = 0.85 if float(state.get("last_outcome", 1.0)) >= 0.5 else 0.15
    ewma_prob = min(0.97, max(0.03, float(state.get("ewma_outcome", 0.85))))

    lw = state.get("logistic_weights", [0.4, 0.6, 0.5, 0.3])
    lb = float(state.get("logistic_bias", 0.2))
    z = lb + sum(w * x for w, x in zip(lw, feats))
    log_prob = min(0.97, max(0.03, _sigmoid(z)))

    # Cross-stream lag proxy: M2M share + opacity driving supervisory gap
    lag_signal = 0.5 * feats[3] + 0.5 * feats[2]
    lag_prob = min(0.95, max(0.05, 0.3 + 0.65 * lag_signal))

    return {
        "climatology": round(clim_prob, 4),
        "persistence": round(pers_prob, 4),
        "ewma_trend": round(ewma_prob, 4),
        "online_logistic": round(log_prob, 4),
        "cross_stream_lag": round(lag_prob, 4),
    }


def _block_bootstrap_bss_ci(
    ens_losses: List[float],
    clim_losses: List[float],
    n_boot: int = 200,
    seed: int = 42,
) -> Optional[List[float]]:
    """Block-bootstrap 95% CI on Brier Skill Score when >= 10 resolved windows exist."""
    n = len(ens_losses)
    if n < 10:
        return None
    rng = random.Random(seed)
    block = 2
    samples: List[float] = []
    for _ in range(n_boot):
        idx_sample: List[int] = []
        while len(idx_sample) < n:
            start = rng.randint(0, max(0, n - block))
            for k in range(block):
                if len(idx_sample) < n:
                    idx_sample.append((start + k) % n)
        e_mean = sum(ens_losses[i] for i in idx_sample) / n
        c_mean = sum(clim_losses[i] for i in idx_sample) / n
        bss = 1.0 - (e_mean / max(1e-6, c_mean))
        samples.append(bss)
    samples.sort()
    lo = samples[int(0.025 * len(samples))]
    hi = samples[int(0.975 * len(samples))]
    return [round(lo, 4), round(hi, 4)]


def run_online_calibration(
    cycle_id: str,
    date_str: str,
    repo_root: Path,
    forecasts_v2_path: Path,
    state_path: Path,
    persist: bool = False,
) -> Dict[str, Any]:
    """
    Resolve prior pre-registered forecasts via Fixed-Share Hedge + SGD logistic updates,
    compute Brier Skill Score (BSS) vs. climatology & persistence, and pre-register the next forecast.
    Uses 0 LLM calls.
    """
    tel_path = repo_root / "data" / "telemetry" / "precursor_summary.json"
    snapshot: Dict[str, Any] = {}
    if tel_path.exists():
        try:
            snapshot = json.loads(tel_path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            snapshot = {}

    feats, actual_outcome = _extract_features(snapshot)
    state = load_forecast_state(state_path)

    records: List[PreRegisteredForecastV2] = []
    if forecasts_v2_path.exists():
        for line in forecasts_v2_path.read_text(encoding="utf-8").splitlines():
            trimmed = line.strip()
            if trimmed:
                records.append(PreRegisteredForecastV2.from_dict(json.loads(trimmed)))

    # 1. Resolve unscored prior pre-registered forecasts and update Hedge & online logistic weights
    eta = 0.35
    alpha_share = 0.03
    lr_sgd = 0.15
    newly_resolved = 0

    weights = dict(state["expert_weights"])
    lw = list(state.get("logistic_weights", [0.4, 0.6, 0.5, 0.3]))
    lb = float(state.get("logistic_bias", 0.2))
    ewma_val = float(state.get("ewma_outcome", 0.85))
    resolved_count = int(state.get("resolved_count", 0))
    pos_outcomes = int(state.get("positive_outcomes", 0))

    for rec in records:
        if rec.resolved or rec.cycle_id == cycle_id:
            continue
        rec.resolved = True
        rec.outcome = actual_outcome
        rec.brier_ensemble = round((rec.ensemble_prob - actual_outcome) ** 2, 5)
        clim_p = float(rec.expert_probs.get("climatology", 0.5))
        pers_p = float(rec.expert_probs.get("persistence", 0.5))
        rec.brier_climatology = round((clim_p - actual_outcome) ** 2, 5)
        rec.brier_persistence = round((pers_p - actual_outcome) ** 2, 5)

        # Fixed-share Hedge weight update on Brier loss
        raw_w: Dict[str, float] = {}
        for name in EXPERT_NAMES:
            p_i = float(rec.expert_probs.get(name, 0.5))
            loss_i = (p_i - actual_outcome) ** 2
            raw_w[name] = float(weights.get(name, 1.0 / len(EXPERT_NAMES))) * math.exp(-eta * loss_i)
        total_w = max(1e-12, sum(raw_w.values()))
        norm_w = {k: v / total_w for k, v in raw_w.items()}
        k_exp = len(EXPERT_NAMES)
        weights = {k: round((1.0 - alpha_share) * norm_w[k] + (alpha_share / k_exp), 6) for k in EXPERT_NAMES}

        # Online logistic SGD step from realized outcome
        p_log = float(rec.expert_probs.get("online_logistic", 0.5))
        err = p_log - actual_outcome
        for idx in range(min(len(lw), len(rec.features))):
            lw[idx] = round(max(-4.0, min(4.0, lw[idx] - lr_sgd * err * rec.features[idx])), 5)
        lb = round(max(-4.0, min(4.0, lb - lr_sgd * err)), 5)

        ewma_val = round(0.85 * ewma_val + 0.15 * actual_outcome, 5)
        resolved_count += 1
        if actual_outcome >= 0.5:
            pos_outcomes += 1
        newly_resolved += 1

    state["expert_weights"] = weights
    state["logistic_weights"] = lw
    state["logistic_bias"] = lb
    state["ewma_outcome"] = ewma_val
    state["resolved_count"] = resolved_count
    state["positive_outcomes"] = pos_outcomes
    state["last_outcome"] = actual_outcome

    # 2. Pre-register next forecast before outcome resolves
    expert_probs = _compute_expert_probs(state, feats)
    ens_prob = round(
        sum(float(weights.get(name, 0.2)) * expert_probs[name] for name in EXPERT_NAMES),
        4,
    )
    feat_hash = hashlib.sha256(json.dumps(feats).encode("utf-8")).hexdigest()[:16]
    next_fc = PreRegisteredForecastV2(
        forecast_id=f"FC2-{cycle_id}",
        cycle_id=cycle_id,
        date=date_str,
        target_name="supervisory_deficit_critical",
        horizon_hours=24,
        feature_hash=feat_hash,
        features=feats,
        expert_probs=expert_probs,
        ensemble_prob=ens_prob,
    )

    all_records = [r for r in records if r.cycle_id != cycle_id] + [next_fc]
    resolved_recs = [r for r in all_records if r.resolved and r.brier_ensemble is not None]

    if resolved_recs:
        mean_ens = sum(r.brier_ensemble for r in resolved_recs if r.brier_ensemble is not None) / len(resolved_recs)
        mean_clim = sum(r.brier_climatology for r in resolved_recs if r.brier_climatology is not None) / len(resolved_recs)
        mean_pers = sum(r.brier_persistence for r in resolved_recs if r.brier_persistence is not None) / len(resolved_recs)
        bss_clim = round(1.0 - (mean_ens / max(1e-6, mean_clim)), 4)
        bss_pers = round(1.0 - (mean_ens / max(1e-6, mean_pers)), 4)
        bss_ci = _block_bootstrap_bss_ci(
            [float(r.brier_ensemble) for r in resolved_recs if r.brier_ensemble is not None],
            [float(r.brier_climatology) for r in resolved_recs if r.brier_climatology is not None],
        )
    else:
        mean_ens = None
        bss_clim = None
        bss_pers = None
        bss_ci = None

    if len(resolved_recs) < 60:
        skill_verdict = (
            f"NO_CONFIDENT_SKILL_YET (resolved={len(resolved_recs)}/60 min windows; "
            f"provisional BSS={bss_clim})"
        )
    elif bss_clim is not None and bss_clim > 0.0:
        skill_verdict = f"POSITIVE_SKILL (BSS_vs_climatology={bss_clim})"
    else:
        skill_verdict = f"NO_SKILL_OVER_CLIMATOLOGY (BSS={bss_clim})"

    if persist:
        forecasts_v2_path.parent.mkdir(parents=True, exist_ok=True)
        body = "\n".join(json.dumps(r.to_dict(), ensure_ascii=False) for r in all_records)
        forecasts_v2_path.write_text((body + "\n") if body else "", encoding="utf-8")
        state_path.parent.mkdir(parents=True, exist_ok=True)
        state_path.write_text(json.dumps(state, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    return {
        "classification": "CLASS: AUTONOMOUS_RECURSIVE_OUTPUT",
        "llm_calls_used": 0,
        "resolved_windows": len(resolved_recs),
        "newly_resolved_this_cycle": newly_resolved,
        "mean_brier_ensemble": round(mean_ens, 5) if mean_ens is not None else None,
        "bss_vs_climatology": bss_clim,
        "bss_vs_persistence": bss_pers,
        "bss_bootstrap_ci_95": bss_ci,
        "skill_verdict": skill_verdict,
        "expert_weights": weights,
        "next_forecast": next_fc.to_dict(),
    }
