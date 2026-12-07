"""NumPy Separable Evolution Strategy (ES) for Closed-Loop Reactive Blue Controllers (0 LLM calls)."""

from __future__ import annotations

from typing import List, Optional, Tuple

import numpy as np

from autonomous.policies import LinearReactiveBlue, evaluate_worst_model
from autonomous.sim.graph import EnvSpec
from autonomous.sim.invariants import NUM_FEATURES


def _cvar_score(scores: List[float], alpha: float = 0.5) -> float:
    """Conditional Value at Risk (mean of lowest `alpha` fraction) to enforce worst-case robustness."""
    if not scores:
        return 0.0
    ordered = sorted(scores)
    k = max(1, int(len(ordered) * alpha))
    return float(sum(ordered[:k]) / k)


def optimize_blue_es(
    envs: Tuple[EnvSpec, ...],
    red_schedules: Tuple[np.ndarray, ...],
    init_weights: Optional[np.ndarray] = None,
    generations: int = 10,
    pop_size: int = 12,
    sigma: float = 0.65,
    lr: float = 0.35,
    rollout_budget: int = 360,
    seed: int = 42,
) -> Tuple[LinearReactiveBlue, float, int]:
    """
    Optimize `LinearReactiveBlue` weights using antithetic NumPy Evolution Strategy
    against worst-model (`min(dyn_a, dyn_b)`) CVaR fitness within an exact `rollout_budget`.

    Returns `(best_controller, best_cvar_auc, rollouts_used)`.
    """
    rng = np.random.default_rng(seed)
    mu = (
        np.array(init_weights, dtype=np.float64)
        if init_weights is not None
        else np.array([-2.0, -1.0, -1.5, -1.0, -0.5, 2.0], dtype=np.float64)
    )
    std = np.full(NUM_FEATURES, sigma, dtype=np.float64)

    rollouts_used = 0
    best_vec = mu.copy()
    best_score = -1.0

    # Pair environments & schedules deterministically for fast CVaR evaluation
    eval_pairs = [(envs[i % len(envs)], red_schedules[i % len(red_schedules)]) for i in range(max(len(envs), len(red_schedules)))]
    eval_pairs = eval_pairs[:4]

    def _eval_vec(vec: np.ndarray) -> float:
        nonlocal rollouts_used
        ctrl = LinearReactiveBlue.from_vector(vec)
        scores: List[float] = []
        for env, sched in eval_pairs:
            if rollouts_used + 2 > rollout_budget:
                break
            worst_auc, _, _ = evaluate_worst_model(env, ctrl, sched, steps=84, dt_hours=4)
            rollouts_used += 2
            scores.append(worst_auc)
        return _cvar_score(scores, alpha=0.5) if scores else 0.0

    best_score = _eval_vec(best_vec)

    half_pop = max(2, pop_size // 2)
    for _gen in range(generations):
        if rollouts_used + len(eval_pairs) * 4 > rollout_budget:
            break

        noise_list = []
        rewards = []
        for _ in range(half_pop):
            if rollouts_used + len(eval_pairs) * 4 > rollout_budget:
                break
            eps = rng.normal(0.0, 1.0, size=NUM_FEATURES)
            cand_pos = mu + std * eps
            cand_neg = mu - std * eps
            r_pos = _eval_vec(cand_pos)
            r_neg = _eval_vec(cand_neg)

            if r_pos > best_score:
                best_score = r_pos
                best_vec = cand_pos.copy()
            if r_neg > best_score:
                best_score = r_neg
                best_vec = cand_neg.copy()

            noise_list.append(eps)
            rewards.append(r_pos - r_neg)

        if not noise_list:
            break
        r_arr = np.asarray(rewards, dtype=np.float64)
        r_std = float(np.std(r_arr))
        if r_std > 1e-8:
            norm_r = (r_arr - np.mean(r_arr)) / r_std
            grad = np.zeros(NUM_FEATURES, dtype=np.float64)
            for eps, adv in zip(noise_list, norm_r):
                grad += adv * eps
            grad /= max(1, len(noise_list))
            mu = np.clip(mu + lr * grad, -6.0, 6.0)
        std = np.maximum(0.15, std * 0.92)

    return LinearReactiveBlue.from_vector(best_vec), round(best_score, 5), rollouts_used
