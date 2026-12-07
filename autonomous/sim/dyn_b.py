"""Dynamics Model B: Vectorized Stock-Flow & Buffer Reservoir Physics (0 LLM calls)."""

from __future__ import annotations

from typing import Callable

import numpy as np

from autonomous.sim.graph import EnvSpec
from autonomous.sim.invariants import (
    RolloutOutcome,
    compile_env_arrays,
    extract_node_features_fast,
    summarize_trace,
)


def simulate_dyn_b(
    env: EnvSpec,
    blue_policy_fn: Callable[[np.ndarray], np.ndarray],
    red_shock_schedule: np.ndarray,
    steps: int = 84,
    dt_hours: int = 4,
) -> RolloutOutcome:
    """Dynamics B (Continuous Stock-Flow & Queueing) using vectorized NumPy edge scatter."""
    n = env.num_nodes
    src_arr, dst_arr, gain_arr, lag_arr, is_cc_edge, cc_nodes = compile_env_arrays(env)
    edge_weight = gain_arr * np.where(is_cc_edge, 1.20, 0.85)

    health = np.ones(n, dtype=np.float64)
    prev_health = np.ones(n, dtype=np.float64)
    buffer_rem = np.array([node.buffer for node in env.nodes], dtype=np.float64)
    redundancy = np.array([node.redundancy for node in env.nodes], dtype=np.float64)
    recovery = np.array([node.recovery_rate for node in env.nodes], dtype=np.float64)
    capacity = np.array([node.capacity for node in env.nodes], dtype=np.float64)
    last_shock_age = np.full(n, 20.0, dtype=np.float64)

    trace = np.zeros((steps, n), dtype=np.float64)
    has_edges = len(src_arr) > 0

    for t in range(steps):
        feats = extract_node_features_fast(
            n, src_arr, dst_arr, cc_nodes, health, prev_health, buffer_rem, last_shock_age
        )
        u_t = np.clip(blue_policy_fn(feats), 0.0, 1.0)
        u_sum = float(np.sum(u_t))
        if u_sum > 1e-8:
            u_t = u_t / u_sum

        shock = np.clip(red_shock_schedule[t], 0.0, 1.0) if t < len(red_shock_schedule) else np.zeros(n)
        last_shock_age = np.where(shock > 0.02, 0.0, last_shock_age + 1.0)

        inflow_deficit = np.zeros(n, dtype=np.float64)
        if has_edges and t > 0:
            src_steps = np.maximum(0, t - lag_arr)
            src_h = trace[src_steps, src_arr]
            shortfall = np.maximum(0.0, 1.0 - src_h)
            attenuation = np.maximum(0.15, 1.0 - 0.55 * u_t[dst_arr] - 0.30 * redundancy[dst_arr])
            contrib = edge_weight * shortfall * attenuation * 0.14
            np.add.at(inflow_deficit, dst_arr, contrib)

        buffer_drain = shock * 0.65 + inflow_deficit * 0.60
        buffer_recharge = recovery * (0.35 + 1.4 * u_t) * (1.0 - buffer_rem)
        buffer_rem = np.clip(buffer_rem - buffer_drain + buffer_recharge, 0.0, 1.0)

        uncovered_stress = (shock * 0.55 + inflow_deficit) * (1.0 - 0.60 * buffer_rem)
        restoration = recovery * capacity * (0.4 + 1.6 * u_t) * (1.0 - health)

        prev_health = health.copy()
        health = np.clip(health - uncovered_stress + restoration, 0.01, 1.0)
        trace[t] = health

    return summarize_trace("dyn_b_stockflow", env, trace, dt_hours)
