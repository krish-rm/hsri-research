"""Closed-Loop Reactive Blue Controllers & Heuristic Baselines for Crucible v2."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, Dict, Tuple

import numpy as np

from autonomous.sim.dyn_a import simulate_dyn_a
from autonomous.sim.dyn_b import simulate_dyn_b
from autonomous.sim.graph import EnvSpec
from autonomous.sim.invariants import NUM_FEATURES, RolloutOutcome


FEATURE_NAMES: Tuple[str, ...] = (
    "health",
    "delta_health",
    "min_neighbor_health",
    "buffer_remaining",
    "common_cause_health",
    "shock_recency",
)


def _softmax(logits: np.ndarray, temp: float = 1.0) -> np.ndarray:
    scaled = logits / max(1e-3, temp)
    shifted = scaled - np.max(scaled)
    exp_v = np.exp(shifted)
    return exp_v / np.sum(exp_v)


@dataclass(frozen=True)
class LinearReactiveBlue:
    """Interpretable linear-softmax reactive controller `u_t = softmax(W · phi(s_t))`."""

    weights: Tuple[float, ...]
    temperature: float = 1.0

    def __call__(self, feats: np.ndarray) -> np.ndarray:
        w = np.asarray(self.weights, dtype=np.float64)
        logits = feats @ w
        return _softmax(logits, temp=self.temperature)

    def to_dict(self) -> Dict[str, object]:
        return {
            "weights": {name: round(float(w), 4) for name, w in zip(FEATURE_NAMES, self.weights)},
            "temperature": round(self.temperature, 3),
        }

    @classmethod
    def from_vector(cls, vec: np.ndarray, temperature: float = 1.0) -> "LinearReactiveBlue":
        clipped = np.clip(vec, -6.0, 6.0)
        return cls(weights=tuple(float(x) for x in clipped[:NUM_FEATURES]), temperature=temperature)


def build_reactive_baselines() -> Dict[str, LinearReactiveBlue]:
    """Interpretable non-evolutionary reactive heuristics on the same `phi(s_t)` interface."""
    return {
        "equal_alloc": LinearReactiveBlue(weights=(0.0, 0.0, 0.0, 0.0, 0.0, 0.0), temperature=1.0),
        "protect_weakest_node": LinearReactiveBlue(weights=(-4.0, 0.0, 0.0, 0.0, 0.0, 0.0), temperature=1.0),
        "protect_shocked_low_buf": LinearReactiveBlue(weights=(-1.5, -1.5, 0.0, -2.0, 0.0, 3.0), temperature=1.0),
        "protect_upstream_neighbors": LinearReactiveBlue(weights=(-1.0, 0.0, -3.5, 0.0, -1.0, 1.0), temperature=1.0),
    }


def evaluate_worst_model(
    env: EnvSpec,
    blue_fn: Callable[[np.ndarray], np.ndarray],
    red_shock_schedule: np.ndarray,
    steps: int = 84,
    dt_hours: int = 4,
) -> Tuple[float, RolloutOutcome, RolloutOutcome]:
    """
    Evaluate a Blue controller across BOTH independent dynamics models (`dyn_a` & `dyn_b`).
    Returns `(worst_model_auc, outcome_a, outcome_b)` so exploiting one equation fails the other.
    """
    out_a = simulate_dyn_a(env, blue_fn, red_shock_schedule, steps=steps, dt_hours=dt_hours)
    out_b = simulate_dyn_b(env, blue_fn, red_shock_schedule, steps=steps, dt_hours=dt_hours)
    worst_auc = min(out_a.auc_health, out_b.auc_health)
    return worst_auc, out_a, out_b
