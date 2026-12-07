"""Unit tests for Sprint 2 Crucible v2 (Dual Physics, ES, MCTS, Nash, QD) & Online Hedge Calibrator."""

from __future__ import annotations

from pathlib import Path

import numpy as np

from autonomous.adversary import ACTION_CANDIDATES, mcts_red_probe, schedule_from_actions
from autonomous.crucible import run_crucible_v2
from autonomous.forecast.online_calibrator import run_online_calibration
from autonomous.league import solve_nash_mixture
from autonomous.policies import LinearReactiveBlue, evaluate_worst_model
from autonomous.sim.graph import build_archetype_env, generate_env_spec
from autonomous.sim.invariants import verify_rollout_invariants


def test_dual_physics_dyn_a_and_dyn_b_respect_invariants_and_common_cause():
    env = build_archetype_env("archetype_b", seed=42)
    assert any(node.is_common_cause for node in env.nodes)
    assert any(edge.edge_type == "common_cause" for edge in env.edges)

    ctrl = LinearReactiveBlue(weights=(-2.0, -1.0, -1.0, -1.0, -1.0, 2.0))
    sched = schedule_from_actions((ACTION_CANDIDATES[0], ACTION_CANDIDATES[1]), steps=84, n_nodes=env.num_nodes)
    worst_auc, out_a, out_b = evaluate_worst_model(env, ctrl, sched)

    assert 0.0 <= worst_auc <= 1.0
    assert all(verify_rollout_invariants(out_a).values())
    assert all(verify_rollout_invariants(out_b).values())
    assert out_a.model_name != out_b.model_name


def test_nash_regret_matching_produces_valid_probability_mixtures():
    payoff = np.array([[0.60, 0.40], [0.45, 0.55]], dtype=np.float64)
    p_b, p_r = solve_nash_mixture(payoff, iterations=300)
    assert np.isclose(np.sum(p_b), 1.0)
    assert np.isclose(np.sum(p_r), 1.0)
    assert np.all(p_b >= 0.0) and np.all(p_r >= 0.0)


def test_mcts_probe_and_crucible_v2_end_to_end(tmp_path: Path):
    v2_state = tmp_path / "crucible_v2_state.json"
    qd_path = tmp_path / "qd_archive.json"

    res1 = run_crucible_v2(
        archetype_key="archetype_b",
        seed=42,
        v2_state_path=v2_state,
        qd_archive_path=qd_path,
        persist=True,
    )
    assert res1["classification"] == "CLASS: SYNTHETIC_EXPERIMENT_SIMULATION"
    assert res1["llm_calls_used"] == 0
    assert 0.0 <= res1["held_out_exploitability"] <= 1.0
    assert v2_state.exists()
    assert qd_path.exists()
    assert res1["qd_archive_summary"]["archive_cells_filled"] >= 1

    # Second cycle warm-starts ES from persisted weights
    res2 = run_crucible_v2(
        archetype_key="archetype_a",
        seed=43,
        v2_state_path=v2_state,
        qd_archive_path=qd_path,
        persist=True,
    )
    assert res2["rollouts_used"] > 0


def test_online_hedge_calibrator_resolves_and_computes_bss(tmp_path: Path):
    fc_path = tmp_path / "forecasts_v2.jsonl"
    st_path = tmp_path / "forecast_state.json"

    r1 = run_online_calibration("C1", "2026-12-06", tmp_path, fc_path, st_path, persist=True)
    assert r1["resolved_windows"] == 0
    assert "NO_CONFIDENT_SKILL_YET" in r1["skill_verdict"]

    r2 = run_online_calibration("C2", "2026-12-07", tmp_path, fc_path, st_path, persist=True)
    assert r2["newly_resolved_this_cycle"] == 1
    assert r2["resolved_windows"] == 1
    assert r2["bss_vs_climatology"] is not None
    assert abs(sum(r2["expert_weights"].values()) - 1.0) < 1e-4
