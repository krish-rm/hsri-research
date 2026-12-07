"""S0..S3 Epistemic Finding Cards & Common-Cause Decoupling Drills (0 LLM Calls)."""

from __future__ import annotations

from typing import Any, Dict, List, Optional


MIN_EMPIRICAL_WINDOWS_FOR_S2 = 60


def build_finding_cards_and_drills(
    cycle_id: str,
    date_str: str,
    crucible_v2_result: Dict[str, Any],
    tipping_result: Dict[str, Any],
    audit_result: Dict[str, Any],
    online_cal_result: Dict[str, Any],
    calibration_result: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """
    Distill Crucible v2 dual-physics evidence, Goodhart boundary audits, tipping cliffs,
    and online Hedge calibration into tiered S0..S3 Finding Cards and executable Decoupling Drills.
    Zero LLM calls; strictly separates simulation (S0/S1) from empirical calibration (S2/S3).
    """
    archetype_key = str(crucible_v2_result.get("archetype_key", "archetype_b"))
    rollouts_used = int(crucible_v2_result.get("rollouts_used", 0))
    dyn_cmp = crucible_v2_result.get("dyn_a_vs_dyn_b", {})
    dyn_a_auc = float(dyn_cmp.get("dyn_a_auc", 0.0))
    dyn_b_auc = float(dyn_cmp.get("dyn_b_auc", 0.0))
    cc_min = float(crucible_v2_result.get("common_cause_min_health", 0.0))

    held_out_exp = float(crucible_v2_result.get("held_out_exploitability", 1.0))
    best_heur_name = str(crucible_v2_result.get("best_heuristic_name", "protect_weakest_node"))
    best_heur_exp = float(crucible_v2_result.get("best_heuristic_exploitability", 1.0))
    exp_reduction = float(crucible_v2_result.get("exploitability_reduction_vs_heuristic", 0.0))
    beats_heuristics = bool(crucible_v2_result.get("beats_all_heuristics_on_exploitability", False))
    qd_cells = int(crucible_v2_result.get("qd_archive_summary", {}).get("archive_cells_filled", 0))
    nash_val = float(crucible_v2_result.get("nash_league", {}).get("nash_game_value_auc", 0.0))

    resolved_windows = int(online_cal_result.get("resolved_windows", 0))
    bss_clim = online_cal_result.get("bss_vs_climatology")
    bss_pers = online_cal_result.get("bss_vs_persistence")
    skill_verdict = str(online_cal_result.get("skill_verdict", "NO_CONFIDENT_SKILL_YET"))
    s2_verified = (
        resolved_windows >= MIN_EMPIRICAL_WINDOWS_FOR_S2
        and bss_clim is not None
        and bss_pers is not None
        and float(bss_clim) > 0.0
        and float(bss_pers) > 0.0
    )

    cliff_hour = int(tipping_result.get("cliff_airgap_hour", 24))
    worst_goodhart = max(
        audit_result.get("countries", []),
        key=lambda row: float(row.get("goodhart_divergence", 0.0)),
        default={
            "iso": "SGP",
            "bottleneck_pillar": "P6",
            "bottleneck_leverage_ratio": 1.0,
            "goodhart_divergence": 0.0,
        },
    )

    obs = (calibration_result or {}).get("observed_telemetry", {})
    wedge_ratio = float(obs.get("wedge_ratio") or 3200.0)
    hptg = float(obs.get("hptg") or 0.7557)
    parseability = float(obs.get("human_parseability") or 0.306)

    s0_verified = rollouts_used > 0 and (dyn_a_auc > 0.0 or dyn_b_auc > 0.0)
    s1_status = "VERIFIED" if beats_heuristics else "EXPLORING"
    s2_status = "VERIFIED" if s2_verified else "GATED_PENDING_SAMPLES"
    s3_status = "PROTOCOL_READY_HUMAN_DRILL"

    if s2_verified:
        highest_stage = "S2"
    elif beats_heuristics:
        highest_stage = "S1"
    else:
        highest_stage = "S0"

    finding_cards: List[Dict[str, Any]] = [
        {
            "card_id": f"{cycle_id}-S0",
            "stage": "S0",
            "stage_name": "Synthetic Dual-Physics Observation",
            "provenance_class": "CLASS: SYNTHETIC_EXPERIMENT_SIMULATION",
            "status": "VERIFIED" if s0_verified else "PENDING",
            "title": f"Common-Cause Hub Propagation Across Dual Physics ({archetype_key})",
            "claim": (
                f"Across {rollouts_used} budgeted rollouts, shared automation hub failure compresses min common-cause "
                f"health to {cc_min:.3f}; dual dynamics diverge by {abs(dyn_a_auc - dyn_b_auc):.4f} AUC "
                f"(dyn_a={dyn_a_auc:.4f}, dyn_b={dyn_b_auc:.4f})."
            ),
            "evidence_metrics": {
                "rollouts_used": rollouts_used,
                "dyn_a_auc": round(dyn_a_auc, 5),
                "dyn_b_auc": round(dyn_b_auc, 5),
                "common_cause_min_health": round(cc_min, 5),
                "qd_archive_cells": qd_cells,
            },
            "falsification_criteria": (
                "Falsified if a static single-equation simulator produces >0.15 AUC error against dyn_a/dyn_b invariants."
            ),
        },
        {
            "card_id": f"{cycle_id}-S1",
            "stage": "S1",
            "stage_name": "Held-Out Counterfactual Stress",
            "provenance_class": "CLASS: SYNTHETIC_EXPERIMENT_SIMULATION",
            "status": s1_status,
            "title": f"Closed-Loop Reactive Blue vs MCTS Best-Response Red ({archetype_key})",
            "claim": (
                f"LinearReactiveBlue reaches held-out MCTS exploitability {held_out_exp:.4f} vs best heuristic "
                f"`{best_heur_name}` ({best_heur_exp:.4f}), delta={exp_reduction:+.4f}, Nash value={nash_val:.4f}."
            ),
            "evidence_metrics": {
                "held_out_exploitability": round(held_out_exp, 5),
                "best_heuristic_name": best_heur_name,
                "best_heuristic_exploitability": round(best_heur_exp, 5),
                "exploitability_reduction_vs_heuristic": round(exp_reduction, 5),
                "nash_game_value_auc": round(nash_val, 5),
            },
            "falsification_criteria": (
                "Promotes to VERIFIED only when held-out MCTS worst-model exploitability strictly beats every static and reactive baseline."
            ),
        },
        {
            "card_id": f"{cycle_id}-S2",
            "stage": "S2",
            "stage_name": "Out-of-Sample Empirical Forecast Skill",
            "provenance_class": "CLASS: AUTONOMOUS_RECURSIVE_OUTPUT",
            "status": s2_status,
            "title": "Online Hedge Calibration Against Climatology & Persistence",
            "claim": (
                f"Evaluated {resolved_windows}/{MIN_EMPIRICAL_WINDOWS_FOR_S2} required non-overlapping resolved windows; "
                f"verdict=`{skill_verdict}`, BSS_clim={bss_clim}, BSS_pers={bss_pers}."
            ),
            "evidence_metrics": {
                "resolved_windows": resolved_windows,
                "required_windows": MIN_EMPIRICAL_WINDOWS_FOR_S2,
                "bss_vs_climatology": bss_clim,
                "bss_vs_persistence": bss_pers,
                "skill_verdict": skill_verdict,
            },
            "falsification_criteria": (
                f"Remains gated below S2 until >= {MIN_EMPIRICAL_WINDOWS_FOR_S2} resolved windows show strictly positive BSS over both climatology and persistence."
            ),
        },
        {
            "card_id": f"{cycle_id}-S3",
            "stage": "S3",
            "stage_name": "Human-Verified Institutional Drill Readiness",
            "provenance_class": "CLASS: AUTONOMOUS_RECURSIVE_OUTPUT",
            "status": s3_status,
            "title": f"Tabletop Air-Gap & Bottleneck Drill Anchored at Hour {cliff_hour}h",
            "claim": (
                f"Maps Crucible tipping cliff ({cliff_hour}h) and Goodhart bottleneck `{worst_goodhart['bottleneck_pillar']}` "
                f"({worst_goodhart['iso']}, {worst_goodhart['bottleneck_leverage_ratio']}x leverage) to operator decoupling drills."
            ),
            "evidence_metrics": {
                "cliff_airgap_hour": cliff_hour,
                "bottleneck_iso": worst_goodhart["iso"],
                "bottleneck_pillar": worst_goodhart["bottleneck_pillar"],
                "bottleneck_leverage_ratio": worst_goodhart["bottleneck_leverage_ratio"],
                "empirical_wedge_ratio": wedge_ratio,
            },
            "falsification_criteria": (
                "Validated only through live institutional/human tabletop sign-off (`/research/decoupling-drill`); simulation alone never certifies S3."
            ),
        },
    ]

    decoupling_drills: List[Dict[str, Any]] = [
        {
            "drill_id": "DRILL-CC-01",
            "inject_ref": "INJ-01 / Shared AI Hub Outage",
            "target_subsystem": "shared_ai_hub -> financial_clearing & power_grid",
            "trigger_window": f"T+0h to T+{cliff_hour}h",
            "severity_signal": f"common_cause_min_health={cc_min:.3f}",
            "operator_steps": [
                "T+0h: Detect API/orchestration stall on shared automation control plane and freeze automated batch settlements.",
                f"T+{max(1, cliff_hour // 2)}h: Sever shared external cloud webhooks before crossing the {cliff_hour}h decoupling cliff.",
                f"T+{cliff_hour}h: Cut over financial clearing and grid dispatch to air-gapped domestic/manual fallback relays.",
            ],
            "verification_check": "Confirm clearing backlog and substation frequency remain inside manual buffer without cloud callbacks for 72h.",
        },
        {
            "drill_id": "DRILL-BN-02",
            "inject_ref": "INJ-04 / Bottleneck Illusion Audit",
            "target_subsystem": f"{worst_goodhart['iso']} Pillar {worst_goodhart['bottleneck_pillar']}",
            "trigger_window": "Quarterly + Pre-Procurement Gate",
            "severity_signal": f"goodhart_gap={worst_goodhart['goodhart_divergence']}",
            "operator_steps": [
                f"Run non-compensatory Leontief audit prioritizing `{worst_goodhart['bottleneck_pillar']}` ({worst_goodhart['bottleneck_leverage_ratio']}x margin).",
                "Reject frontier AI rollouts that increase headline digital scores without expanding physical/verification buffers.",
                "Bind procurement sign-off to physical cold-start restart latency.",
            ],
            "verification_check": "Minimum pillar score strictly increases under adversarial single-vendor cutoff inject.",
        },
        {
            "drill_id": "DRILL-OV-03",
            "inject_ref": "INJ-07 / Verification Wedge Freeze",
            "target_subsystem": "human_oversight & epistemic_audit",
            "trigger_window": "Continuous / Sub-Second Guardrail",
            "severity_signal": f"wedge={wedge_ratio:,.0f}x · hptg={hptg * 100:.1f}% · parse={parseability * 100:.1f}%",
            "operator_steps": [
                "Disable synchronous human one-click approval on multi-agent autonomous pipelines.",
                "Enforce deterministic rate caps, cryptographic provenance headers, and append-only audit logs.",
                "Trigger manual quarantine whenever human parseability drops below safe review cadence.",
            ],
            "verification_check": "Zero unverified autonomous state mutations escape audit log replay.",
        },
    ]

    return {
        "classification": "CLASS: AUTONOMOUS_RECURSIVE_OUTPUT",
        "cycle_id": cycle_id,
        "date": date_str,
        "llm_calls_used": 0,
        "highest_verified_stage": highest_stage,
        "s2_empirical_gate_open": s2_verified,
        "finding_cards": finding_cards,
        "decoupling_drills": decoupling_drills,
    }
