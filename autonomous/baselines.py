"""Baseline Bank & Held-Out Evaluation Harness for Crucible Blue Policies (0 LLM calls)."""

from __future__ import annotations

import random
from typing import Any, Dict, List, Tuple

from autonomous.crucible import (
    COUPLING_MATRIX,
    MAX_BLUE_BUFFER_BONUS_HOURS,
    SUBSYSTEMS,
    BluePolicy,
    RedPolicy,
    ShockEvent,
    simulate_coupled_crucible,
)
from scripts.decoupling_simulator import ARCHETYPES


# Fixed held-out shock suite never used during evolutionary training
HELD_OUT_SHOCK_SUITES: Tuple[Tuple[str, RedPolicy], ...] = (
    (
        "early_clearing_flash",
        RedPolicy(shocks=(
            ShockEvent(hour=2, subsystem="financial_clearing", severity=0.50),
            ShockEvent(hour=10, subsystem="telecommunications", severity=0.30),
            ShockEvent(hour=22, subsystem="power_grid", severity=0.20),
        )),
    ),
    (
        "grid_telecom_tandem",
        RedPolicy(shocks=(
            ShockEvent(hour=4, subsystem="power_grid", severity=0.45),
            ShockEvent(hour=8, subsystem="telecommunications", severity=0.35),
            ShockEvent(hour=24, subsystem="food_logistics", severity=0.20),
        )),
    ),
    (
        "delayed_logistics_squeeze",
        RedPolicy(shocks=(
            ShockEvent(hour=16, subsystem="food_logistics", severity=0.40),
            ShockEvent(hour=28, subsystem="power_grid", severity=0.35),
            ShockEvent(hour=40, subsystem="financial_clearing", severity=0.25),
        )),
    ),
    (
        "telecom_blackout_burst",
        RedPolicy(shocks=(
            ShockEvent(hour=3, subsystem="telecommunications", severity=0.55),
            ShockEvent(hour=14, subsystem="financial_clearing", severity=0.25),
            ShockEvent(hour=30, subsystem="power_grid", severity=0.20),
        )),
    ),
    (
        "balanced_sustained_wave",
        RedPolicy(shocks=(
            ShockEvent(hour=6, subsystem="power_grid", severity=0.25),
            ShockEvent(hour=18, subsystem="financial_clearing", severity=0.35),
            ShockEvent(hour=36, subsystem="telecommunications", severity=0.40),
        )),
    ),
)


def build_heuristic_baselines(archetype_key: str) -> Dict[str, BluePolicy]:
    """Build deterministic common-sense baseline policies for an archetype."""
    arch_subs = ARCHETYPES[archetype_key]["subsystems"]

    # 1. Equal allocation across all 4 subsystems
    equal_policy = BluePolicy(
        buffer_bonus_hours={s: round(MAX_BLUE_BUFFER_BONUS_HOURS / 4.0, 2) for s in SUBSYSTEMS},
        airgap_hour=24,
    )

    # 2. Protect weakest subsystem (minimum baseline buffer_hours)
    weakest_sub = min(SUBSYSTEMS, key=lambda s: arch_subs[s]["buffer_hours"])
    weakest_bonus = {s: (MAX_BLUE_BUFFER_BONUS_HOURS if s == weakest_sub else 0.0) for s in SUBSYSTEMS}
    weakest_policy = BluePolicy(buffer_bonus_hours=weakest_bonus, airgap_hour=12)

    # 3. Protect highest-centrality subsystems (outgoing COUPLING_MATRIX sum)
    centrality = {s: sum(COUPLING_MATRIX[s].values()) for s in SUBSYSTEMS}
    total_cent = sum(centrality.values())
    central_bonus = {
        s: round((centrality[s] / total_cent) * MAX_BLUE_BUFFER_BONUS_HOURS, 2)
        for s in SUBSYSTEMS
    }
    central_policy = BluePolicy(buffer_bonus_hours=central_bonus, airgap_hour=12)

    return {
        "equal_buffer": equal_policy,
        "protect_weakest": weakest_policy,
        "protect_central": central_policy,
    }


def evaluate_policy_on_held_out(archetype_key: str, policy: BluePolicy) -> Dict[str, Any]:
    """Score a BluePolicy across the fixed held-out shock suite using AUC and T_half."""
    aucs: List[float] = []
    t_halves: List[int] = []
    residuals: List[float] = []

    for _, red in HELD_OUT_SHOCK_SUITES:
        metrics = simulate_coupled_crucible(archetype_key, red, policy, sample_step_hours=12)
        auc = sum(pt["leontief_composite"] for pt in metrics.timeline) / max(1, len(metrics.timeline))
        aucs.append(auc)
        t_halves.append(metrics.t_half_crossing_hours)
        residuals.append(metrics.day_14_residual)

    return {
        "mean_auc_health": round(sum(aucs) / len(aucs), 5),
        "mean_t_half_hours": round(sum(t_halves) / len(t_halves), 2),
        "worst_t_half_hours": min(t_halves),
        "mean_day14_residual": round(sum(residuals) / len(residuals), 4),
    }


def _random_search_baseline(archetype_key: str, seed: int = 101, n_samples: int = 36) -> BluePolicy:
    """Equal-budget random search baseline over BluePolicy space."""
    rng = random.Random(seed)
    best_pol = None
    best_auc = -1.0
    for _ in range(n_samples):
        weights = [rng.random() + 0.05 for _ in SUBSYSTEMS]
        total = sum(weights)
        bonus = {s: round((w / total) * MAX_BLUE_BUFFER_BONUS_HOURS, 2) for s, w in zip(SUBSYSTEMS, weights)}
        cand = BluePolicy(buffer_bonus_hours=bonus, airgap_hour=rng.randint(2, 48))
        score = evaluate_policy_on_held_out(archetype_key, cand)["mean_auc_health"]
        if score > best_auc:
            best_auc = score
            best_pol = cand
    assert best_pol is not None
    return best_pol


def run_baseline_benchmark(
    archetype_key: str,
    evolved_blue_dict: Dict[str, Any],
    seed: int = 42,
) -> Dict[str, Any]:
    """Compare evolved Blue champion against baseline heuristics + random search on held-out shocks."""
    evolved_blue = BluePolicy.from_dict(evolved_blue_dict)
    evolved_scores = evaluate_policy_on_held_out(archetype_key, evolved_blue)

    baselines = build_heuristic_baselines(archetype_key)
    baselines["random_search_best"] = _random_search_baseline(archetype_key, seed=seed)

    baseline_results: Dict[str, Dict[str, Any]] = {}
    for name, pol in baselines.items():
        baseline_results[name] = evaluate_policy_on_held_out(archetype_key, pol)

    best_name = max(baseline_results, key=lambda n: baseline_results[n]["mean_auc_health"])
    best_auc = baseline_results[best_name]["mean_auc_health"]
    margin_auc = round(evolved_scores["mean_auc_health"] - best_auc, 5)
    margin_t_half = round(
        evolved_scores["mean_t_half_hours"] - baseline_results[best_name]["mean_t_half_hours"],
        2,
    )

    return {
        "classification": "CLASS: SYNTHETIC_EXPERIMENT_SIMULATION",
        "archetype_key": archetype_key,
        "held_out_suite_size": len(HELD_OUT_SHOCK_SUITES),
        "llm_calls_used": 0,
        "evolved_blue": evolved_scores,
        "baselines": baseline_results,
        "best_baseline_name": best_name,
        "best_baseline_auc": best_auc,
        "margin_over_best_baseline_auc": margin_auc,
        "margin_over_best_baseline_t_half_hours": margin_t_half,
        "beats_all_baselines": margin_auc > 0.0,
    }
