"""MAP-Elites Quality-Diversity Archive & Regret-Based Environment Generator (0 LLM calls)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import numpy as np

from autonomous.adversary import ACTION_CANDIDATES, schedule_from_actions
from autonomous.policies import LinearReactiveBlue, evaluate_worst_model
from autonomous.sim.graph import EnvSpec, generate_env_spec
from autonomous.sim.invariants import RolloutOutcome


MAX_COMPLEXITY_CAP = 3  # Hard cap matching CONSTITUTION


def compute_behavior_descriptor(outcome: RolloutOutcome) -> Tuple[str, str, str, str]:
    """
    4D MAP-Elites behavior descriptor:
      (cascade_size_band, first_failing_subsystem, common_cause_band, t_half_band)
    """
    if outcome.cascade_size <= 2:
        casc_band = "low"
    elif outcome.cascade_size <= 5:
        casc_band = "med"
    else:
        casc_band = "high"

    if outcome.common_cause_min >= 0.75:
        cc_band = "intact"
    elif outcome.common_cause_min >= 0.45:
        cc_band = "strained"
    else:
        cc_band = "collapsed"

    if outcome.t_half_hours <= 24:
        th_band = "fast"
    elif outcome.t_half_hours <= 120:
        th_band = "mid"
    else:
        th_band = "resilient"

    return (casc_band, outcome.first_failing_subsystem, cc_band, th_band)


def load_qd_archive(archive_path: Optional[Path]) -> Dict[str, Any]:
    if archive_path is None or not archive_path.exists():
        return {"classification": "CLASS: SYNTHETIC_EXPERIMENT_SIMULATION", "complexity_level": 0, "cells": {}}
    try:
        data = json.loads(archive_path.read_text(encoding="utf-8"))
        if isinstance(data, dict) and "cells" in data:
            return data
    except (json.JSONDecodeError, OSError):
        pass
    return {"classification": "CLASS: SYNTHETIC_EXPERIMENT_SIMULATION", "complexity_level": 0, "cells": {}}


def update_qd_archive(
    blue_champion: LinearReactiveBlue,
    baseline_ctrl: LinearReactiveBlue,
    candidate_seeds: List[int],
    archive_path: Optional[Path] = None,
    persist: bool = False,
) -> Dict[str, Any]:
    """
    Generate candidate `EnvSpec` environments, filter by minimal criterion (0.10 <= auc <= 0.90),
    compute regret (`baseline_auc - champion_auc` or `best_known - current`), and populate
    MAP-Elites quality-diversity cells. Complexity widens only when coverage passes threshold.
    """
    state = load_qd_archive(archive_path)
    cells: Dict[str, Dict[str, Any]] = dict(state.get("cells") or {})
    complexity = min(MAX_COMPLEXITY_CAP, int(state.get("complexity_level", 0)))

    probe_sched = schedule_from_actions(
        (ACTION_CANDIDATES[0], ACTION_CANDIDATES[1], ACTION_CANDIDATES[3], ACTION_CANDIDATES[5]),
        steps=84,
        n_nodes=10,
    )

    added_or_improved = 0
    for seed in candidate_seeds:
        env: EnvSpec = generate_env_spec(seed=seed, complexity_level=complexity)
        champ_auc, out_a, _ = evaluate_worst_model(env, blue_champion, probe_sched, steps=84, dt_hours=4)
        base_auc, _, _ = evaluate_worst_model(env, baseline_ctrl, probe_sched, steps=84, dt_hours=4)

        # Minimal criterion: neither trivial (>0.90) nor impossible (<0.10)
        if not (0.10 <= champ_auc <= 0.90):
            continue

        regret = round(abs(champ_auc - base_auc), 5)
        descriptor = compute_behavior_descriptor(out_a)
        cell_key = "|".join(descriptor)

        existing = cells.get(cell_key)
        if existing is None or regret > float(existing.get("regret", -1.0)):
            cells[cell_key] = {
                "cell_key": cell_key,
                "descriptor": list(descriptor),
                "env_id": env.env_id,
                "seed": seed,
                "complexity_level": complexity,
                "champion_auc": round(champ_auc, 5),
                "baseline_auc": round(base_auc, 5),
                "regret": regret,
            }
            added_or_improved += 1

    # Complexity ratchet: widen generator range only when archive coverage >= 4 * (complexity + 1)
    if len(cells) >= 4 * (complexity + 1) and complexity < MAX_COMPLEXITY_CAP:
        complexity += 1

    updated = {
        "classification": "CLASS: SYNTHETIC_EXPERIMENT_SIMULATION",
        "complexity_level": complexity,
        "archive_cells_filled": len(cells),
        "added_or_improved_this_cycle": added_or_improved,
        "cells": cells,
    }
    if persist and archive_path is not None:
        archive_path.parent.mkdir(parents=True, exist_ok=True)
        archive_path.write_text(json.dumps(updated, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    return updated
