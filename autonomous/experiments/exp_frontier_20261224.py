"""
CLASS: SYNTHETIC_EXPERIMENT_SIMULATION
Autonomously synthesized crucible regression benchmark for archetype_c (2026-12-24).
"""

from autonomous.crucible import BluePolicy, RedPolicy, ShockEvent, simulate_coupled_crucible
from autonomous.experiments_sweep import run_tipping_point_sweep


DISCOVERED_SHOCKS = [{"hour": 70, "subsystem": "financial_clearing", "severity": 0.145}, {"hour": 72, "subsystem": "financial_clearing", "severity": 0.339}, {"hour": 72, "subsystem": "financial_clearing", "severity": 0.516}]
DEFENSE_BONUS = {"power_grid": 0.0, "financial_clearing": 24.0, "food_logistics": 0.0, "telecommunications": 0.0}
DEFENSE_AIRGAP_HOUR = 66


def run_experiment() -> dict:
    """Replay discovered Hall-of-Fame Red/Blue policy pair and tipping cliff for archetype_c."""
    red = RedPolicy(shocks=tuple(ShockEvent(**s) for s in DISCOVERED_SHOCKS))
    blue = BluePolicy(buffer_bonus_hours=DEFENSE_BONUS, airgap_hour=DEFENSE_AIRGAP_HOUR)
    defended = simulate_coupled_crucible("archetype_c", red, blue, sample_step_hours=24)
    sweep = run_tipping_point_sweep(archetype_key="archetype_c")
    return {
        "classification": "CLASS: SYNTHETIC_EXPERIMENT_SIMULATION",
        "archetype_key": "archetype_c",
        "defended_t_half_hours": defended.t_half_crossing_hours,
        "day_14_residual": defended.day_14_residual,
        "expected_cliff_anchor_hour": 120,
        "best_t_half_hours": sweep["best_t_half_hours"],
        "worst_t_half_hours": sweep["worst_t_half_hours"],
    }
