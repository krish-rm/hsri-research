"""Payoff Matrix & Nash Regret-Matching League Solver (0 LLM calls)."""

from __future__ import annotations

from typing import Dict, List, Tuple

import numpy as np

from autonomous.policies import LinearReactiveBlue, evaluate_worst_model
from autonomous.sim.graph import EnvSpec


def solve_nash_mixture(payoff_matrix: np.ndarray, iterations: int = 200) -> Tuple[np.ndarray, np.ndarray]:
    """
    Solve approximate two-player zero-sum Nash equilibrium via regret matching.
    `payoff_matrix[i, j]` is Blue_i's worst-model AUC against Red_j.
    Returns `(blue_mixture, red_mixture)`.
    """
    m, n = payoff_matrix.shape
    if m == 0 or n == 0:
        return np.array([]), np.array([])

    regret_b = np.zeros(m, dtype=np.float64)
    regret_r = np.zeros(n, dtype=np.float64)
    sum_b = np.zeros(m, dtype=np.float64)
    sum_r = np.zeros(n, dtype=np.float64)

    for _ in range(iterations):
        pos_b = np.maximum(0.0, regret_b)
        p_b = pos_b / np.sum(pos_b) if np.sum(pos_b) > 1e-12 else np.full(m, 1.0 / m)

        pos_r = np.maximum(0.0, regret_r)
        p_r = pos_r / np.sum(pos_r) if np.sum(pos_r) > 1e-12 else np.full(n, 1.0 / n)

        sum_b += p_b
        sum_r += p_r

        # Expected payoff for each pure strategy against opponent mixture
        val_b = payoff_matrix @ p_r
        game_val = float(p_b @ val_b)
        regret_b += val_b - game_val

        val_r = p_b @ payoff_matrix  # Red wants to minimize Blue payoff
        regret_r += game_val - val_r

    nash_b = sum_b / max(1e-12, float(np.sum(sum_b)))
    nash_r = sum_r / max(1e-12, float(np.sum(sum_r)))
    return nash_b, nash_r


def evaluate_nash_league(
    env: EnvSpec,
    blue_pool: List[LinearReactiveBlue],
    red_schedules: List[np.ndarray],
) -> Dict[str, object]:
    """Build empirical `Blue x Red` payoff matrix and solve Nash mixture weights."""
    m, n = len(blue_pool), len(red_schedules)
    payoff = np.zeros((m, n), dtype=np.float64)
    for i, b_ctrl in enumerate(blue_pool):
        for j, r_sched in enumerate(red_schedules):
            worst_auc, _, _ = evaluate_worst_model(env, b_ctrl, r_sched, steps=84, dt_hours=4)
            payoff[i, j] = worst_auc

    nash_b, nash_r = solve_nash_mixture(payoff)
    nash_value = float(nash_b @ payoff @ nash_r) if m > 0 and n > 0 else 0.0
    return {
        "payoff_matrix": [[round(float(x), 4) for x in row] for row in payoff],
        "nash_blue_weights": [round(float(x), 4) for x in nash_b],
        "nash_red_weights": [round(float(x), 4) for x in nash_r],
        "nash_game_value_auc": round(nash_value, 5),
    }
