"""
CLASS: SYNTHETIC_EXPERIMENT_SIMULATION
Autonomously synthesized crucible regression benchmark for archetype_b (2026-12-10).
"""

from autonomous.crucible import BluePolicy, RedPolicy, ShockEvent, simulate_coupled_crucible
from autonomous.experiments_sweep import run_tipping_point_sweep


DISCOVERED_SHOCKS = [{"hour": 13, "subsystem": "financial_clearing", "severity": 0.328}, {"hour": 15, "subsystem": "financial_clearing", "severity": 0.455}, {"hour": 35, "subsystem": "power_grid", "severity": 0.217}]
DEFENSE_BONUS = {"power_grid": 0.52, "financial_clearing": 22.58, "food_logistics": 0.9, "telecommunications": 0.0}
DEFENSE_AIRGAP_HOUR = 30


def run_experiment() -> dict:
    """Replay discovered Hall-of-Fame Red/Blue policy pair and tipping cliff for archetype_b."""
    red = RedPolicy(shocks=tuple(ShockEvent(**s) for s in DISCOVERED_SHOCKS))
    blue = BluePolicy(buffer_bonus_hours=DEFENSE_BONUS, airgap_hour=DEFENSE_AIRGAP_HOUR)
    defended = simulate_coupled_crucible("archetype_b", red, blue, sample_step_hours=24)
    sweep = run_tipping_point_sweep(archetype_key="archetype_b")
    return {
        "classification": "CLASS: SYNTHETIC_EXPERIMENT_SIMULATION",
        "archetype_key": "archetype_b",
        "defended_t_half_hours": defended.t_half_crossing_hours,
        "day_14_residual": defended.day_14_residual,
        "expected_cliff_anchor_hour": 120,
        "best_t_half_hours": sweep["best_t_half_hours"],
        "worst_t_half_hours": sweep["worst_t_half_hours"],
    }
