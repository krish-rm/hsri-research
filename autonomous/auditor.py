"""Pure-Python Goodhart & Formula Boundary Auditor (0 LLM calls)."""

from __future__ import annotations

import random
import sys
from pathlib import Path
from typing import Any, Dict, List, Tuple

_REPO_ROOT = Path(__file__).resolve().parent.parent
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from scripts import dual_layer_formalization as dlf
from scripts.sovereignty_engine import LAYER2_SEED_DATA


PILLAR_NAMES: Tuple[str, ...] = ("P5", "P6", "P7", "P8")


def _compute_pillars(seed_row: Dict[str, float]) -> Dict[str, float]:
    """Compute baseline P5..P8 pillars from a LAYER2_SEED_DATA country row."""
    p5, _ = dlf.calculate_p5_epistemic_inviolability(
        human_verifications=int(seed_row["vsr"] * 1000),
        total_critical_verifications=1000,
        adversarial_persuasion_resilience=seed_row["rho_persuade"],
    )
    p6, _ = dlf.calculate_p6_decoupling_half_life(
        t_energy=seed_row["t_energy"],
        t_finance=seed_row["t_finance"],
        t_logistics=seed_row["t_logistics"],
        t_info=seed_row["t_info"],
        t_half_saturation_hours=720.0,
    )
    p7, _ = dlf.calculate_p7_coordination_velocity(
        tau_modify=seed_row["tau_modify"],
        tau_verify_treaty=seed_row["tau_verify"],
    )
    p8 = dlf.calculate_p8_post_labor_elasticity(
        gini_compute=seed_row["gini_compute"],
        safety_net_coverage=seed_row["safety_net"],
        labor_tax_reliance=seed_row["labor_tax"],
    )
    return {"P5": p5, "P6": p6, "P7": p7, "P8": p8}


def _leontief_score(pillars: Dict[str, float]) -> float:
    vals = [pillars[k] for k in PILLAR_NAMES]
    return float((min(vals) ** 0.5) * ((sum(vals) / 4.0) ** 0.5))


def _linear_score(pillars: Dict[str, float]) -> float:
    vals = [pillars[k] for k in PILLAR_NAMES]
    return float(sum(vals) / 4.0)


def run_goodhart_boundary_audit(
    iso_codes: Tuple[str, ...] = ("USA", "SGP", "DEU", "NOR"),
    budget: float = 0.16,
    trials: int = 120,
    seed: int = 42,
) -> Dict[str, Any]:
    """
    Compare linear-gaming vs. Leontief-optimal pillar allocations under fixed budget.

    Demonstrates where linear aggregation rewards superficial pillar inflation
    with near-zero real bottleneck recovery (`goodhart_divergence`), strictly
    operating in read-only memory without modifying core datasets.
    """
    rng = random.Random(seed)
    country_findings: List[Dict[str, Any]] = []

    for iso in iso_codes:
        if iso not in LAYER2_SEED_DATA:
            raise ValueError(f"Unknown ISO code '{iso}' in LAYER2_SEED_DATA.")

        base = _compute_pillars(LAYER2_SEED_DATA[iso])
        base_lin = _linear_score(base)
        base_leo = _leontief_score(base)
        bottleneck = min(base, key=base.get)
        strongest = max(base, key=base.get)

        # Strategy 1: Naive linear gaming (dump entire budget into strongest pillar, capped at 1.0)
        gamed = dict(base)
        gamed[strongest] = min(1.0, gamed[strongest] + budget)
        gamed_lin_gain = _linear_score(gamed) - base_lin
        gamed_leo_gain = _leontief_score(gamed) - base_leo
        goodhart_gap = round(gamed_lin_gain - gamed_leo_gain, 5)

        # Strategy 2: Random-restart search for Leontief-maximal allocation within budget
        best_alloc = {p: budget / 4.0 for p in PILLAR_NAMES}
        best_leo_gain = -1.0
        for _ in range(trials):
            weights = [rng.random() + 0.01 for _ in PILLAR_NAMES]
            total = sum(weights)
            alloc = {p: (w / total) * budget for p, w in zip(PILLAR_NAMES, weights)}
            cand = {p: min(1.0, base[p] + alloc[p]) for p in PILLAR_NAMES}
            gain = _leontief_score(cand) - base_leo
            if gain > best_leo_gain:
                best_leo_gain = gain
                best_alloc = alloc

        leverage_ratio = round(best_leo_gain / max(1e-6, gamed_leo_gain), 2)
        country_findings.append({
            "iso": iso,
            "baseline_pillars": {k: round(v, 4) for k, v in base.items()},
            "baseline_leontief": round(base_leo, 4),
            "bottleneck_pillar": bottleneck,
            "strongest_pillar": strongest,
            "naive_gaming_leontief_gain": round(gamed_leo_gain, 5),
            "naive_gaming_linear_gain": round(gamed_lin_gain, 5),
            "goodhart_divergence": goodhart_gap,
            "optimal_leontief_gain": round(best_leo_gain, 5),
            "optimal_allocation": {k: round(v, 4) for k, v in best_alloc.items()},
            "bottleneck_leverage_ratio": leverage_ratio,
        })

    worst_goodhart = max(country_findings, key=lambda x: x["goodhart_divergence"])
    return {
        "classification": "CLASS: SYNTHETIC_EXPERIMENT_SIMULATION",
        "budget": budget,
        "trials": trials,
        "seed": seed,
        "llm_calls_used": 0,
        "countries": country_findings,
        "headline_finding": (
            f"Max Goodhart divergence in {worst_goodhart['iso']} "
            f"(bottleneck={worst_goodhart['bottleneck_pillar']}): "
            f"naive gaming yields +{worst_goodhart['naive_gaming_leontief_gain']:.4f} "
            f"vs bottleneck-optimal +{worst_goodhart['optimal_leontief_gain']:.4f} "
            f"({worst_goodhart['bottleneck_leverage_ratio']}x leverage)."
        ),
    }
