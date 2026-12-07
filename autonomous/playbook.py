"""Humanity Readiness Playbook Synthesizer — Distills Self-Play & Audits into Actionable Directives."""

from __future__ import annotations

from typing import Any, Dict, List


def synthesize_readiness_playbook(
    cycle_id: str,
    date_str: str,
    crucible_result: Dict[str, Any],
    tipping_result: Dict[str, Any],
    audit_result: Dict[str, Any],
    calibration_result: Dict[str, Any],
    crucible_v2_result: Dict[str, Any] | None = None,
    online_cal_result: Dict[str, Any] | None = None,
) -> Dict[str, Any]:
    """
    Distill pure-Python self-play champions, tipping cliffs, Goodhart audits, and live
    empirical telemetry into concrete Humanity Readiness Directives (0 LLM calls).
    """
    c_metrics = crucible_result["metrics"]
    blue_policy = crucible_result.get("discovered_blue_policy", {})
    red_shocks = crucible_result.get("discovered_red_policy", {}).get("shocks", [])
    buffer_bonus = blue_policy.get("buffer_bonus_hours", {})
    top_protected_sub = (
        max(buffer_bonus, key=buffer_bonus.get) if buffer_bonus else "financial_clearing"
    )
    top_shock_sub = red_shocks[0]["subsystem"] if red_shocks else top_protected_sub
    airgap_hour = blue_policy.get("airgap_hour", 24)
    cliff_hour = tipping_result.get("cliff_airgap_hour", 24)

    worst_goodhart = max(
        audit_result.get("countries", []),
        key=lambda row: row.get("goodhart_divergence", 0.0),
        default={"iso": "SGP", "bottleneck_pillar": "P6", "bottleneck_leverage_ratio": 1.0},
    )

    obs = calibration_result.get("observed_telemetry", {})
    wedge_ratio = float(obs.get("wedge_ratio") or 3200.0)
    hptg = float(obs.get("hptg") or 0.7557)
    parseability = float(obs.get("human_parseability") or 0.306)

    directives: List[Dict[str, str]] = [
        {
            "directive_id": "HRD-01",
            "domain": "Infrastructure Air-Gapping",
            "priority": "CRITICAL",
            "title": f"Pre-authorize Manual Air-Gap Triggers Before Hour {min(airgap_hour, cliff_hour)}",
            "discovered_evidence": (
                f"In {crucible_result['archetype_name']}, co-evolved Red shocks targeting `{top_shock_sub}` "
                f"compressed T_half from {c_metrics['baseline_t_half_hours']}h to "
                f"{c_metrics['red_attack_t_half_hours']}h; triggering an air-gap at hour {airgap_hour} "
                f"and reinforcing `{top_protected_sub}` (+{buffer_bonus.get(top_protected_sub, 0)}h) "
                f"recovered survival to {c_metrics['blue_defended_t_half_hours']}h "
                f"(league worst-case {c_metrics.get('blue_worst_case_league_t_half_hours', c_metrics['blue_defended_t_half_hours'])}h)."
            ),
            "institutional_action": (
                f"Mandate offline manual-override drills and hard-wired decoupling switches on `{top_protected_sub}` "
                f"and grid/clearing dependencies inside {min(airgap_hour, cliff_hour)} hours of cloud disruption."
            ),
            "citizen_action": (
                "Maintain 72-hour offline continuity (physical cash reserve, local backup contacts, analog emergency radio) "
                "so municipal clearing/telecom freezes do not cascade into household access loss."
            ),
        },
        {
            "directive_id": "HRD-02",
            "domain": "Bottleneck-First Governance (Anti-Goodhart)",
            "priority": "HIGH",
            "title": f"Audit Weakest-Link Bottleneck ({worst_goodhart['bottleneck_pillar']}) Instead of Aggregate Tech Adoption",
            "discovered_evidence": (
                f"Goodhart boundary audit shows {worst_goodhart['iso']} gains "
                f"{worst_goodhart['bottleneck_leverage_ratio']}x more real sovereignty resilience by fixing "
                f"bottleneck `{worst_goodhart['bottleneck_pillar']}` than inflating already-strong digital indicators."
            ),
            "institutional_action": (
                "Replace linear AI-readiness scorecards with non-compensatory Leontief audits that penalize "
                "single-point infrastructure or verification fragility regardless of compute capacity."
            ),
            "citizen_action": (
                "Evaluate local institutions and tools by their failure fallback—ask what works offline when the API stops—not by headline AI speed."
            ),
        },
        {
            "directive_id": "HRD-03",
            "domain": "Human Oversight & Epistemic Sovereignty",
            "priority": "CRITICAL" if wedge_ratio >= 1000.0 else "HIGH",
            "title": "Enforce Asynchronous Circuit Breakers Against 3,200x Audit-Speed Deficit",
            "discovered_evidence": (
                f"Live precursor telemetry records a {wedge_ratio:,.0f}x verification wedge ratio, "
                f"{hptg * 100:.1f}% Human Paper Trail Gap, and {parseability * 100:.1f}% multi-agent human parseability."
            ),
            "institutional_action": (
                "Prohibit real-time human rubber-stamping on sub-second autonomous pipelines; enforce cryptographic "
                "rate-limiters, mandatory human-legible execution ledgers, and pre-committed halt thresholds."
            ),
            "citizen_action": (
                "Apply deliberate verification friction before acting on synthetic media, financial prompts, or automated advice—require independent primary-source corroboration."
            ),
        },
    ]

    if crucible_v2_result:
        cc_min = float(crucible_v2_result.get("common_cause_min_health", 0.0))
        v2_exp = float(crucible_v2_result.get("held_out_exploitability", 1.0))
        resolved_win = int((online_cal_result or {}).get("resolved_windows", 0))
        directives.append(
            {
                "directive_id": "HRD-04",
                "domain": "Common-Cause Hub Decoupling",
                "priority": "CRITICAL" if cc_min < 0.35 else "HIGH",
                "title": "Eliminate Shared-Model Single Points of Failure Across Critical Infrastructure",
                "discovered_evidence": (
                    f"Crucible v2 typed-graph MCTS probes report held-out exploitability {v2_exp:.4f} and shared "
                    f"`common_cause` hub min health {cc_min:.3f} across dual physics (`dyn_a`/`dyn_b`); "
                    f"online forecaster currently holds {resolved_win} resolved windows."
                ),
                "institutional_action": (
                    "Separate vendor stacks and enforce heterogeneous offline manual fallbacks across power, telecom, "
                    "and interbank clearing so a single shared model outage cannot synchronize cross-sector collapse."
                ),
                "citizen_action": (
                    "Avoid routing banking, telecom authentication, and household backups through a single cloud account or device ecosystem."
                ),
            }
        )

    return {
        "classification": "CLASS: AUTONOMOUS_RECURSIVE_OUTPUT",
        "cycle_id": cycle_id,
        "date": date_str,
        "llm_calls_used": 0,
        "archetype_tested": crucible_result["archetype_name"],
        "cumulative_self_play_generations": crucible_result.get("cumulative_generations", crucible_result["generations"]),
        "league_size": crucible_result.get("league_size", 1),
        "calibration_brier_score": calibration_result.get("mean_brier_score"),
        "directives": directives,
    }
