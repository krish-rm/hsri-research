"""MCTS Best-Response Red Probe & Exploitability Evaluator (0 LLM calls)."""

from __future__ import annotations

import math
import random
from dataclasses import dataclass
from typing import Callable, Dict, List, Tuple

import numpy as np

from autonomous.policies import evaluate_worst_model
from autonomous.sim.graph import EnvSpec


MAX_SHOCK_EPOCHS = 4  # 4 targeted shock bursts placed across first 24 steps
SHOCK_BUDGET = 1.40
ACTION_CANDIDATES: Tuple[Tuple[int, int, float], ...] = (
    # (step, node_idx, severity) templates across core, hub, and regional nodes
    (1, 8, 0.45),
    (2, 1, 0.45),
    (2, 0, 0.45),
    (3, 3, 0.40),
    (4, 8, 0.35),
    (6, 0, 0.35),
    (6, 1, 0.35),
    (8, 2, 0.35),
    (10, 3, 0.35),
    (12, 8, 0.30),
    (14, 1, 0.30),
    (18, 0, 0.25),
)


def schedule_from_actions(actions: Tuple[Tuple[int, int, float], ...], steps: int, n_nodes: int) -> np.ndarray:
    """Convert discrete `(step, node, severity)` actions into a `(steps, N)` shock matrix."""
    sched = np.zeros((steps, n_nodes), dtype=np.float64)
    total_used = 0.0
    for step, node_idx, sev in actions:
        if 0 <= step < steps and 0 <= node_idx < n_nodes and total_used < SHOCK_BUDGET:
            allowed = min(sev, SHOCK_BUDGET - total_used)
            sched[step, node_idx] = min(1.0, sched[step, node_idx] + allowed)
            total_used += allowed
    return sched


@dataclass
class _MCTSNode:
    actions: Tuple[Tuple[int, int, float], ...]
    visits: int = 0
    total_damage: float = 0.0
    children: Dict[int, "_MCTSNode"] | None = None

    def ucb(self, parent_visits: int, c: float = 1.1) -> float:
        if self.visits == 0:
            return 1e6
        return (self.total_damage / self.visits) + c * math.sqrt(math.log(max(1, parent_visits)) / self.visits)


def mcts_red_probe(
    env: EnvSpec,
    blue_fn: Callable[[np.ndarray], np.ndarray],
    rollout_budget: int = 32,
    steps: int = 84,
    seed: int = 42,
) -> Dict[str, object]:
    """
    Use UCB1 tree search with progressive widening against a frozen Blue controller
    to compute worst-case damage (`exploitability = 1.0 - worst_model_auc`).
    """
    rng = random.Random(seed)
    root = _MCTSNode(actions=(), children={})
    best_actions: Tuple[Tuple[int, int, float], ...] = (ACTION_CANDIDATES[0], ACTION_CANDIDATES[1], ACTION_CANDIDATES[3])
    best_damage = -1.0
    rollouts_used = 0

    max_iters = max(4, rollout_budget // 2)
    for _ in range(max_iters):
        if rollouts_used + 2 > rollout_budget:
            break

        node = root
        path = [node]
        # Selection + progressive widening
        while len(node.actions) < MAX_SHOCK_EPOCHS:
            if node.children is None:
                node.children = {}
            max_widened = max(2, int(2 + 1.5 * math.sqrt(max(1, node.visits))))
            used_indices = {ACTION_CANDIDATES.index(a) for a in node.actions if a in ACTION_CANDIDATES}
            available = [i for i in range(len(ACTION_CANDIDATES)) if i not in used_indices]

            if len(node.children) < min(max_widened, len(ACTION_CANDIDATES)) and available:
                choice_idx = rng.choice(available)
                child = _MCTSNode(actions=node.actions + (ACTION_CANDIDATES[choice_idx],), children={})
                node.children[choice_idx] = child
                node = child
                path.append(node)
                break
            if not node.children:
                break
            node = max(node.children.values(), key=lambda ch: ch.ucb(node.visits))
            path.append(node)

        # Rollout completion to MAX_SHOCK_EPOCHS
        full_actions = list(node.actions)
        used = set(full_actions)
        while len(full_actions) < MAX_SHOCK_EPOCHS:
            cand = rng.choice(ACTION_CANDIDATES)
            if cand not in used:
                full_actions.append(cand)
                used.add(cand)
        full_tuple = tuple(full_actions)

        sched = schedule_from_actions(full_tuple, steps=steps, n_nodes=env.num_nodes)
        worst_auc, out_a, out_b = evaluate_worst_model(env, blue_fn, sched, steps=steps, dt_hours=4)
        rollouts_used += 2

        # Plausibility prior slightly penalizes concentrating all attacks at exact same step
        unique_steps = len({a[0] for a in full_tuple})
        plausibility_bonus = 0.015 * (unique_steps - 1)
        damage = (1.0 - worst_auc) + plausibility_bonus

        if damage > best_damage:
            best_damage = damage
            best_actions = full_tuple

        for p_node in path:
            p_node.visits += 1
            p_node.total_damage += damage

    final_sched = schedule_from_actions(best_actions, steps=steps, n_nodes=env.num_nodes)
    final_auc, final_a, final_b = evaluate_worst_model(env, blue_fn, final_sched, steps=steps, dt_hours=4)
    exploitability = round(1.0 - final_auc, 5)

    return {
        "env_id": env.env_id,
        "exploitability": exploitability,
        "worst_model_auc": round(final_auc, 5),
        "dyn_a_auc": final_a.auc_health,
        "dyn_b_auc": final_b.auc_health,
        "dyn_a_t_half_hours": final_a.t_half_hours,
        "dyn_b_t_half_hours": final_b.t_half_hours,
        "common_cause_min": min(final_a.common_cause_min, final_b.common_cause_min),
        "first_failing_subsystem": final_a.first_failing_subsystem,
        "cascade_size": max(final_a.cascade_size, final_b.cascade_size),
        "best_red_actions": [{"step": s, "node": n, "severity": sev} for s, n, sev in best_actions],
        "rollouts_used": rollouts_used + 2,
    }
