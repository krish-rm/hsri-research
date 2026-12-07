"""Unit tests for Sprint 3 Spec-then-Compile Tier B Plugins & S0..S3 Finding Cards."""

from __future__ import annotations

import json
from pathlib import Path

from autonomous.findings import MIN_EMPIRICAL_WINDOWS_FOR_S2, build_finding_cards_and_drills
from autonomous.orchestrator import run_daily
from autonomous.plugins import (
    PluginSpec,
    build_spec_from_cycle,
    compile_plugin_spec,
    validate_plugin_spec,
)


def test_plugin_spec_validation_rejects_budget_overrun_and_bad_weights():
    bad = PluginSpec(
        spec_id="SPEC-BAD",
        kind="invalid_kind",
        date="2026-12-07",
        archetype_key="archetype_b",
        shock_actions=[
            {"step": 1, "node_idx": 8, "severity": 0.60},
            {"step": 2, "node_idx": 1, "severity": 0.60},
            {"step": 3, "node_idx": 0, "severity": 0.60},  # total 1.80 > 1.40
        ],
        blue_weights=[0.0, 0.0],  # wrong len != 6
    )
    errors = validate_plugin_spec(bad)
    assert any("Invalid plugin kind" in e for e in errors)
    assert any("exceeds budget" in e for e in errors)
    assert any("length 6" in e for e in errors)


def test_spec_compiler_compiles_and_sandboxes_plugin(tmp_path: Path):
    for idx in (1, 2, 3):
        spec = build_spec_from_cycle(
            date_str="2026-12-07",
            archetype_key="archetype_b",
            crucible_v2_result={"common_cause_min_health": 0.28, "champion_policy": {"weights": {}, "temperature": 1.0}},
            cycle_index=idx,
        )
        bundle = compile_plugin_spec(spec, repo_root=tmp_path, write_files=True)
        assert bundle.verification_passed, f"Unexpected failures for {spec.kind}: {bundle.failures}"
        assert bundle.failures == []
        assert (tmp_path / bundle.module_rel_path).exists()
        assert (tmp_path / bundle.test_rel_path).exists()


def test_findings_s2_gating_respects_sample_size_and_drills():
    v2_sample = {
        "archetype_key": "archetype_b",
        "rollouts_used": 64,
        "held_out_exploitability": 0.21,
        "best_heuristic_name": "protect_weakest_node",
        "best_heuristic_exploitability": 0.28,
        "exploitability_reduction_vs_heuristic": 0.07,
        "beats_all_heuristics_on_exploitability": True,
        "common_cause_min_health": 0.31,
        "dyn_a_vs_dyn_b": {"dyn_a_auc": 0.72, "dyn_b_auc": 0.76},
        "qd_archive_summary": {"archive_cells_filled": 8},
        "nash_league": {"nash_game_value_auc": 0.69},
    }
    tipping = {"cliff_airgap_hour": 24}
    audit = {"countries": [{"iso": "SGP", "bottleneck_pillar": "P6", "bottleneck_leverage_ratio": 2.4, "goodhart_divergence": 0.32}]}

    # Case 1: < 60 windows -> S2 must remain sample-gated
    low_cal = {
        "resolved_windows": 5,
        "bss_vs_climatology": 0.12,
        "bss_vs_persistence": 0.08,
        "skill_verdict": "NO_CONFIDENT_SKILL_YET",
    }
    out_gated = build_finding_cards_and_drills("AH-1", "2026-12-07", v2_sample, tipping, audit, low_cal)
    assert out_gated["s2_empirical_gate_open"] is False
    assert out_gated["highest_verified_stage"] == "S1"
    s2_card = next(c for c in out_gated["finding_cards"] if c["stage"] == "S2")
    assert s2_card["status"] == "GATED_PENDING_SAMPLES"
    assert len(out_gated["decoupling_drills"]) == 3
    assert out_gated["decoupling_drills"][0]["drill_id"] == "DRILL-CC-01"

    # Case 2: >= 60 windows + positive BSS over both baselines -> S2 unlocks
    open_cal = {
        "resolved_windows": MIN_EMPIRICAL_WINDOWS_FOR_S2,
        "bss_vs_climatology": 0.14,
        "bss_vs_persistence": 0.06,
        "skill_verdict": "POSITIVE_SKILL",
    }
    out_open = build_finding_cards_and_drills("AH-2", "2026-12-07", v2_sample, tipping, audit, open_cal)
    assert out_open["s2_empirical_gate_open"] is True
    assert out_open["highest_verified_stage"] == "S2"


def test_orchestrator_persists_findings_hrd04_and_plugin_bundle(tmp_path: Path):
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
    assert "s0_s3_stage_num" in rec.metric_delta

    findings_path = tmp_path / "data" / "frontier" / "findings_latest.json"
    playbook_path = tmp_path / "data" / "frontier" / "readiness_playbook.json"
    proposals_path = tmp_path / "data" / "frontier" / "pr_proposals.json"
    assert findings_path.exists()
    assert playbook_path.exists()
    assert proposals_path.exists()

    findings = json.loads(findings_path.read_text(encoding="utf-8"))
    assert len(findings["finding_cards"]) == 4
    assert len(findings["decoupling_drills"]) == 3

    playbook = json.loads(playbook_path.read_text(encoding="utf-8"))
    assert any(d["directive_id"] == "HRD-04" for d in playbook["directives"])

    proposals = json.loads(proposals_path.read_text(encoding="utf-8"))
    assert len(proposals) >= 2
    assert any("kind" in p and p.get("verification_passed") is True for p in proposals)
