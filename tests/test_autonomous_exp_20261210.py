"""CLASS: SYNTHETIC_EXPERIMENT_SIMULATION — Automated test for autonomous/experiments/exp_frontier_20261210.py."""

from autonomous.experiments.exp_frontier_20261210 import run_experiment


def test_frontier_experiment_20261210():
    out = run_experiment()
    assert out["classification"] == "CLASS: SYNTHETIC_EXPERIMENT_SIMULATION"
    assert out["defended_t_half_hours"] >= 4
    assert out["best_t_half_hours"] >= out["worst_t_half_hours"]
