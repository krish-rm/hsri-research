"""Pure-Python Tipping-Point Phase Sweep for Autonomous Frontier (0 LLM calls)."""

from __future__ import annotations

from typing import Any, Dict, List

from autonomous.crucible import (
    SUBSYSTEMS,
    BluePolicy,
    RedPolicy,
    ShockEvent,
    simulate_coupled_crucible,
)


def run_tipping_point_sweep(
    archetype_key: str = "archetype_b",
    airgap_hours: List[int] | None = None,
) -> Dict[str, Any]:
    """
    Sweep air-gap activation hour under a standardized multi-sector stress shock
    to locate the sovereign tipping-point cliff beyond which T_half collapses.
    """
    hours = airgap_hours or [2, 6, 12, 18, 24, 36, 48, 72, 120]
    standard_attack = RedPolicy(
        shocks=(
            ShockEvent(hour=2, subsystem="financial_clearing", severity=0.40),
            ShockEvent(hour=8, subsystem="power_grid", severity=0.35),
            ShockEvent(hour=14, subsystem="telecommunications", severity=0.25),
        )
    )
    equal_buffer = {sub: 6.0 for sub in SUBSYSTEMS}

    sweep_points: List[Dict[str, Any]] = []
    for ag_hour in hours:
        blue = BluePolicy(buffer_bonus_hours=equal_buffer, airgap_hour=ag_hour)
        metrics = simulate_coupled_crucible(archetype_key, standard_attack, blue, sample_step_hours=24)
        sweep_points.append({
            "airgap_hour": ag_hour,
            "t_half_crossing_hours": metrics.t_half_crossing_hours,
            "t_critical_crossing_hours": metrics.t_critical_crossing_hours,
            "day_14_residual": metrics.day_14_residual,
        })

    best_point = max(sweep_points, key=lambda p: (p["t_half_crossing_hours"], p["day_14_residual"]))
    worst_point = min(sweep_points, key=lambda p: (p["t_half_crossing_hours"], p["day_14_residual"]))

    # Locate earliest airgap_hour where T_half drops below 80% of best_point
    threshold = 0.80 * best_point["t_half_crossing_hours"]
    cliff_hour = next(
        (p["airgap_hour"] for p in sweep_points if p["t_half_crossing_hours"] < threshold),
        hours[-1],
    )

    return {
        "classification": "CLASS: SYNTHETIC_EXPERIMENT_SIMULATION",
        "archetype_key": archetype_key,
        "llm_calls_used": 0,
        "cliff_airgap_hour": cliff_hour,
        "best_t_half_hours": best_point["t_half_crossing_hours"],
        "worst_t_half_hours": worst_point["t_half_crossing_hours"],
        "sweep": sweep_points,
    }
