"""Shared Feature Extraction & Invariants for Dual Dynamics Models."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Tuple

import numpy as np

from autonomous.sim.graph import EnvSpec


NUM_FEATURES = 6


@dataclass(frozen=True)
class RolloutOutcome:
    """Multi-metric rollout summary (prevents single-threshold T_half gaming)."""

    model_name: str
    auc_health: float
    worst_node_min: float
    time_below_half: float
    recovery_score: float
    t_half_hours: int
    first_failing_subsystem: str
    cascade_size: int
    common_cause_min: float
    health_trace: np.ndarray  # shape (steps, N)


def compile_env_arrays(
    env: EnvSpec,
) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Precompute NumPy edge and node arrays for fast vectorized rollouts."""
    src = np.array([e.src for e in env.edges], dtype=np.int64)
    dst = np.array([e.dst for e in env.edges], dtype=np.int64)
    gain = np.array([e.gain for e in env.edges], dtype=np.float64)
    lag = np.array([e.lag for e in env.edges], dtype=np.int64)
    is_cc_edge = np.array([e.edge_type == "common_cause" for e in env.edges], dtype=bool)
    cc_nodes = np.array([i for i, n in enumerate(env.nodes) if n.is_common_cause], dtype=np.int64)
    return src, dst, gain, lag, is_cc_edge, cc_nodes


def extract_node_features_fast(
    n_nodes: int,
    src_arr: np.ndarray,
    dst_arr: np.ndarray,
    cc_nodes: np.ndarray,
    health: np.ndarray,
    prev_health: np.ndarray,
    buffer_rem: np.ndarray,
    last_shock_age: np.ndarray,
) -> np.ndarray:
    """Fast NumPy feature extraction `phi(s_t)` of shape `(N, 6)`."""
    feats = np.empty((n_nodes, NUM_FEATURES), dtype=np.float64)
    feats[:, 0] = health
    feats[:, 1] = np.clip(health - prev_health, -1.0, 1.0)

    min_nbr = np.ones(n_nodes, dtype=np.float64)
    if len(src_arr) > 0:
        np.minimum.at(min_nbr, dst_arr, health[src_arr])
    feats[:, 2] = min_nbr
    feats[:, 3] = np.clip(buffer_rem, 0.0, 1.0)

    cc_health = float(np.min(health[cc_nodes])) if len(cc_nodes) > 0 else float(np.min(health))
    feats[:, 4] = cc_health
    feats[:, 5] = np.exp(-last_shock_age / 6.0)
    return feats


def extract_node_features(
    env: EnvSpec,
    health: np.ndarray,
    prev_health: np.ndarray,
    buffer_rem: np.ndarray,
    last_shock_age: np.ndarray,
    max_steps: int,
) -> np.ndarray:
    """Compatibility wrapper extracting `(N, 6)` features from an EnvSpec."""
    src, dst, _, _, _, cc_nodes = compile_env_arrays(env)
    return extract_node_features_fast(
        env.num_nodes, src, dst, cc_nodes, health, prev_health, buffer_rem, last_shock_age
    )


def summarize_trace(
    model_name: str,
    env: EnvSpec,
    trace: np.ndarray,
    dt_hours: int,
) -> RolloutOutcome:
    """Compute multi-metric evaluation + invariants check from `(steps, N)` health trace."""
    assert np.all(np.isfinite(trace)), "Non-finite values detected in simulation trace."
    assert np.all((trace >= 0.0) & (trace <= 1.0)), "Health invariant [0, 1] violated."

    steps, _ = trace.shape
    mean_per_step = trace.mean(axis=1)
    min_per_step = trace.min(axis=1)
    composite = np.sqrt(mean_per_step * min_per_step)

    auc_health = float(np.mean(composite))
    worst_node_min = float(np.min(trace))
    time_below_half = float(np.mean(composite < 0.50))

    quarter = max(1, steps // 4)
    trough = float(np.min(composite))
    final_q = float(np.mean(composite[-quarter:]))
    recovery_score = float(max(0.0, final_q - trough))

    below_idx = np.where(composite <= 0.50)[0]
    t_half_hours = int(below_idx[0] * dt_hours) if len(below_idx) > 0 else steps * dt_hours

    fail_mask = trace < 0.60
    if np.any(fail_mask):
        first_step = int(np.where(np.any(fail_mask, axis=1))[0][0])
        failing_node = int(np.argmin(trace[first_step]))
        first_sub = env.nodes[failing_node].subsystem
    else:
        first_sub = "none"

    cascade_size = int(np.sum(np.min(trace, axis=0) < 0.60))
    cc_indices = [i for i, node in enumerate(env.nodes) if node.is_common_cause]
    cc_min = float(np.min(trace[:, cc_indices])) if cc_indices else float(np.min(trace))

    return RolloutOutcome(
        model_name=model_name,
        auc_health=round(auc_health, 5),
        worst_node_min=round(worst_node_min, 5),
        time_below_half=round(time_below_half, 5),
        recovery_score=round(recovery_score, 5),
        t_half_hours=t_half_hours,
        first_failing_subsystem=first_sub,
        cascade_size=cascade_size,
        common_cause_min=round(cc_min, 5),
        health_trace=trace,
    )


def verify_rollout_invariants(outcome: RolloutOutcome) -> Dict[str, bool]:
    """Check physical sanity invariants on a RolloutOutcome."""
    return {
        "finite": bool(np.all(np.isfinite(outcome.health_trace))),
        "bounded_0_1": bool(np.all((outcome.health_trace >= 0.0) & (outcome.health_trace <= 1.0))),
        "auc_in_range": 0.0 <= outcome.auc_health <= 1.0,
    }
