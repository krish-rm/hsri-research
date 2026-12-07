"""Unit tests for Phase 2 Pure-Python Crucible & Goodhart Boundary Auditor."""

from __future__ import annotations

from pathlib import Path

from autonomous.auditor import run_goodhart_boundary_audit
from autonomous.baselines import run_baseline_benchmark
from autonomous.crucible import (
    MAX_BLUE_BUFFER_BONUS_HOURS,
    MAX_RED_SHOCK_BUDGET,
    run_crucible_evolution,
)
from autonomous.orchestrator import run_daily


def test_crucible_is_deterministic_zero_llm_and_discovers_cascades():
    r1 = run_crucible_evolution(archetype_key="archetype_b", generations=8, population_size=10, seed=42)
    r2 = run_crucible_evolution(archetype_key="archetype_b", generations=8, population_size=10, seed=42)

    assert r1["classification"] == "CLASS: SYNTHETIC_EXPERIMENT_SIMULATION"
    assert r1["llm_calls_used"] == 0
    assert r1["metrics"] == r2["metrics"]

    shocks = r1["discovered_red_policy"]["shocks"]
    assert len(shocks) == 3
    assert sum(s["severity"] for s in shocks) <= MAX_RED_SHOCK_BUDGET + 1e-6

    bonus = r1["discovered_blue_policy"]["buffer_bonus_hours"]
    assert sum(bonus.values()) <= MAX_BLUE_BUFFER_BONUS_HOURS + 0.1

    m = r1["metrics"]
    assert m["red_attack_t_half_hours"] <= m["baseline_t_half_hours"]
    assert m["blue_defended_t_half_hours"] >= m["red_attack_t_half_hours"]
    assert len(r1["trajectories"]["baseline"]) > 10


def test_goodhart_auditor_exposes_linear_vs_leontief_divergence():
    audit = run_goodhart_boundary_audit(iso_codes=("USA", "SGP", "NOR"), budget=0.16, trials=80, seed=7)
    assert audit["classification"] == "CLASS: SYNTHETIC_EXPERIMENT_SIMULATION"
    assert audit["llm_calls_used"] == 0
    assert len(audit["countries"]) == 3

    for row in audit["countries"]:
        assert row["optimal_leontief_gain"] >= row["naive_gaming_leontief_gain"]
        assert row["goodhart_divergence"] >= 0.0


def test_orchestrator_runs_crucible_and_auditor_end_to_end(tmp_path: Path):
    ledger = tmp_path / "data" / "frontier" / "ledger.jsonl"
    status = tmp_path / "data" / "frontier" / "status.json"
    latest = tmp_path / "data" / "frontier" / "latest_cycle.json"
    research_dir = tmp_path / "research" / "frontier"

    rec = run_daily(
        mode="active",
        provider_mode="mock",
        archetype_key="archetype_b",
        ledger_path=ledger,
        status_path=status,
        latest_cycle_path=latest,
        research_dir=research_dir,
        repo_root=tmp_path,
    )
    assert rec.verdict == "ACCEPTED"
    assert "baseline_t_half_hours" in rec.metric_delta
    assert "red_attack_t_half_hours" in rec.metric_delta
    assert (tmp_path / "data" / "frontier" / "crucible_latest.json").exists()
    assert (tmp_path / "data" / "frontier" / "audit_latest.json").exists()
    assert (tmp_path / "data" / "frontier" / "crucible_hall_of_fame.json").exists()
    assert (tmp_path / "data" / "frontier" / "baseline_benchmark.json").exists()
    assert (tmp_path / "data" / "frontier" / "calibration_latest.json").exists()
    assert (tmp_path / "data" / "frontier" / "readiness_playbook.json").exists()


def test_baseline_bank_scores_evolved_vs_heuristics():
    res = run_crucible_evolution(archetype_key="archetype_b", generations=8, population_size=10, seed=42)
    bench = run_baseline_benchmark("archetype_b", res["discovered_blue_policy"], seed=42)
    assert bench["classification"] == "CLASS: SYNTHETIC_EXPERIMENT_SIMULATION"
    assert bench["llm_calls_used"] == 0
    assert set(bench["baselines"].keys()) == {
        "equal_buffer",
        "protect_weakest",
        "protect_central",
        "random_search_best",
    }
    assert isinstance(bench["margin_over_best_baseline_auc"], float)


def test_hall_of_fame_carries_over_generations_across_days(tmp_path: Path):
    hof_path = tmp_path / "data" / "frontier" / "crucible_hall_of_fame.json"
    day1 = run_crucible_evolution(
        archetype_key="archetype_b",
        generations=6,
        population_size=8,
        seed=43,
        hall_of_fame_path=hof_path,
        persist_hall_of_fame=True,
    )
    assert day1["cumulative_generations"] == 6
    assert hof_path.exists()

    day2 = run_crucible_evolution(
        archetype_key="archetype_b",
        generations=6,
        population_size=8,
        seed=44,
        hall_of_fame_path=hof_path,
        persist_hall_of_fame=True,
    )
    assert day2["cumulative_generations"] == 12
    assert day2["league_size"] >= 1
    assert "blue_worst_case_league_t_half_hours" in day2["metrics"]
