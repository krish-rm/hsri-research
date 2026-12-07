"""Unit tests for Phase 3 Tipping-Point Sweep & Tier B PR Builder."""

from __future__ import annotations

from pathlib import Path

from autonomous.calibrator import run_calibration_cycle
from autonomous.experiments_sweep import run_tipping_point_sweep
from autonomous.orchestrator import run_daily
from autonomous.pr_builder import build_tier_b_experiment_proposal, validate_safe_python_ast


def test_tipping_point_sweep_finds_airgap_cliff():
    res = run_tipping_point_sweep(archetype_key="archetype_b")
    assert res["classification"] == "CLASS: SYNTHETIC_EXPERIMENT_SIMULATION"
    assert res["llm_calls_used"] == 0
    assert len(res["sweep"]) >= 5
    assert res["best_t_half_hours"] >= res["worst_t_half_hours"]


def test_tier_b_proposal_builds_valid_module_and_test(tmp_path: Path):
    proposal = build_tier_b_experiment_proposal(
        date_str="2026-12-06",
        archetype_key="archetype_b",
        cliff_airgap_hour=24,
        repo_root=tmp_path,
        write_files=True,
    )
    assert proposal.verification_passed
    assert proposal.failures == []
    assert (tmp_path / proposal.module_rel_path).exists()
    assert (tmp_path / proposal.test_rel_path).exists()


def test_orchestrator_persists_tipping_point_and_tier_b_proposal(tmp_path: Path):
    ledger = tmp_path / "data" / "frontier" / "ledger.jsonl"
    status = tmp_path / "data" / "frontier" / "status.json"
    latest = tmp_path / "data" / "frontier" / "latest_cycle.json"
    research_dir = tmp_path / "research" / "frontier"

    rec = run_daily(
        mode="active",
        provider_mode="mock",
        archetype_key="archetype_b",
        propose_tier_b=True,
        ledger_path=ledger,
        status_path=status,
        latest_cycle_path=latest,
        research_dir=research_dir,
        repo_root=tmp_path,
    )
    assert rec.verdict == "ACCEPTED"
    assert (tmp_path / "data" / "frontier" / "tipping_point_latest.json").exists()
    assert (tmp_path / "data" / "frontier" / "pr_proposals.json").exists()


def test_ast_sandbox_rejects_unsafe_imports_and_eval():
    assert validate_safe_python_ast("import os\nos.system('id')")
    assert validate_safe_python_ast("eval('1+1')")
    assert not validate_safe_python_ast("import math\nx = math.sqrt(4)")


def test_calibrator_scores_prior_forecast_on_second_cycle(tmp_path: Path):
    forecasts_path = tmp_path / "data" / "frontier" / "forecasts.jsonl"
    c1 = run_calibration_cycle("AH-1", "2026-12-06", tmp_path, forecasts_path, persist=True)
    assert c1["scored_forecasts_count"] == 0

    c2 = run_calibration_cycle("AH-2", "2026-12-07", tmp_path, forecasts_path, persist=True)
    assert c2["newly_scored_this_cycle"] == 1
    assert c2["scored_forecasts_count"] == 1
    assert 0.0 <= c2["mean_brier_score"] <= 1.0
