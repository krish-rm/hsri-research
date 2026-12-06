"""Pure-Python Red-Team vs. Blue-Team Self-Play Simulation Crucible (0 LLM calls)."""

from __future__ import annotations

import math
import random
import sys
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Dict, List, Tuple

_REPO_ROOT = Path(__file__).resolve().parent.parent
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from scripts.decoupling_simulator import ARCHETYPES, calculate_subsystem_health


SUBSYSTEMS: Tuple[str, ...] = (
    "power_grid",
    "financial_clearing",
    "food_logistics",
    "telecommunications",
)

# Asymmetric cross-sector cascade coupling: COUPLING_MATRIX[source][target]
COUPLING_MATRIX: Dict[str, Dict[str, float]] = {
    "power_grid": {
        "financial_clearing": 0.45,
        "food_logistics": 0.50,
        "telecommunications": 0.55,
    },
    "financial_clearing": {
        "power_grid": 0.15,
        "food_logistics": 0.40,
        "telecommunications": 0.20,
    },
    "food_logistics": {
        "power_grid": 0.10,
        "financial_clearing": 0.10,
        "telecommunications": 0.10,
    },
    "telecommunications": {
        "power_grid": 0.35,
        "financial_clearing": 0.50,
        "food_logistics": 0.30,
    },
}

MAX_RED_SHOCK_BUDGET = 1.0
MAX_BLUE_BUFFER_BONUS_HOURS = 24.0
SIM_HOURS = 336


@dataclass(frozen=True)
class ShockEvent:
    """Single adversarial shock injection targeting one subsystem at a given hour."""

    hour: int
    subsystem: str
    severity: float  # Normalized [0, 1], sum across shocks <= MAX_RED_SHOCK_BUDGET


@dataclass(frozen=True)
class RedPolicy:
    """Red-Team multi-sector attack schedule."""

    shocks: Tuple[ShockEvent, ...]

    def to_dict(self) -> Dict[str, Any]:
        return {"shocks": [asdict(s) for s in self.shocks]}


@dataclass(frozen=True)
class BluePolicy:
    """Blue-Team sovereign buffer reallocation and air-gap trigger policy."""

    buffer_bonus_hours: Dict[str, float]
    airgap_hour: int  # Hour at which sovereign manual air-gap attenuates cross-sector coupling

    def to_dict(self) -> Dict[str, Any]:
        return {
            "buffer_bonus_hours": {k: round(v, 2) for k, v in self.buffer_bonus_hours.items()},
            "airgap_hour": self.airgap_hour,
        }


@dataclass
class SimulationMetrics:
    """Summary trajectory metrics for one crucible rollout."""

    t_first_fracture_hours: int
    t_half_crossing_hours: int
    t_critical_crossing_hours: int
    day_14_residual: float
    timeline: List[Dict[str, Any]]


def _neutral_red() -> RedPolicy:
    return RedPolicy(shocks=())


def _neutral_blue() -> BluePolicy:
    return BluePolicy(
        buffer_bonus_hours={s: 0.0 for s in SUBSYSTEMS},
        airgap_hour=SIM_HOURS + 1,
    )


def simulate_coupled_crucible(
    archetype_key: str,
    red: RedPolicy,
    blue: BluePolicy,
    sample_step_hours: int = 6,
) -> SimulationMetrics:
    """Run a 336-hour coupled cascade rollout for an archetype under Red/Blue policies."""
    if archetype_key not in ARCHETYPES:
        raise ValueError(f"Unknown archetype '{archetype_key}'. Expected one of {list(ARCHETYPES.keys())}.")

    arch = ARCHETYPES[archetype_key]
    base_subsystems = arch["subsystems"]

    t_first_fracture: int | None = None
    t_half_crossing: int | None = None
    t_critical_crossing: int | None = None
    timeline: List[Dict[str, Any]] = []

    # Track cumulative shock load per subsystem
    for t in range(0, SIM_HOURS + 1):
        # Compute independent base health with Blue buffer augmentation
        raw_health: Dict[str, float] = {}
        for sub in SUBSYSTEMS:
            params = base_subsystems[sub]
            eff_buffer = params["buffer_hours"] + blue.buffer_bonus_hours.get(sub, 0.0)
            base_h = calculate_subsystem_health(t, eff_buffer, params["half_life_hours"])

            # Direct Red shock attenuation once hour is reached
            direct_hit = sum(
                s.severity * math.exp(-0.015 * (t - s.hour))
                for s in red.shocks
                if s.subsystem == sub and t >= s.hour
            )
            raw_health[sub] = max(0.01, min(1.0, base_h * (1.0 - 0.65 * min(1.0, direct_hit))))

        # Apply coupled cascade penalties (attenuated by 55% once sovereign air-gap activates)
        coupling_factor = 0.45 if t >= blue.airgap_hour else 1.0
        coupled_health: Dict[str, float] = {}
        for sub in SUBSYSTEMS:
            cascade_drag = 0.0
            for src in SUBSYSTEMS:
                if src == sub:
                    continue
                weight = COUPLING_MATRIX[src][sub]
                deficit = 1.0 - raw_health[src]
                cascade_drag += weight * deficit * 0.45 * coupling_factor
            coupled_health[sub] = round(max(0.01, min(1.0, raw_health[sub] * (1.0 - min(0.85, cascade_drag)))), 4)

        vals = list(coupled_health.values())
        linear_avg = sum(vals) / 4.0
        weakest_sub = min(coupled_health, key=coupled_health.get)
        weakest_val = coupled_health[weakest_sub]
        leontief_composite = round(math.sqrt(weakest_val * linear_avg), 4)

        if t_first_fracture is None and leontief_composite < 0.90:
            t_first_fracture = t
        if t_half_crossing is None and leontief_composite <= 0.50:
            t_half_crossing = t
        if t_critical_crossing is None and leontief_composite <= 0.20:
            t_critical_crossing = t

        if t % sample_step_hours == 0 or t == SIM_HOURS:
            timeline.append({
                "hour": t,
                "leontief_composite": leontief_composite,
                "linear_composite": round(linear_avg, 4),
                "weakest_link": weakest_sub,
                **coupled_health,
            })

    return SimulationMetrics(
        t_first_fracture_hours=t_first_fracture if t_first_fracture is not None else SIM_HOURS,
        t_half_crossing_hours=t_half_crossing if t_half_crossing is not None else SIM_HOURS,
        t_critical_crossing_hours=t_critical_crossing if t_critical_crossing is not None else SIM_HOURS,
        day_14_residual=timeline[-1]["leontief_composite"],
        timeline=timeline,
    )


def _random_red_policy(rng: random.Random) -> RedPolicy:
    weights = [rng.random() + 0.1 for _ in range(3)]
    total = sum(weights)
    severities = [round((w / total) * MAX_RED_SHOCK_BUDGET, 3) for w in weights]
    # Normalize exact sum <= 1.0
    severities[-1] = round(max(0.0, MAX_RED_SHOCK_BUDGET - sum(severities[:-1])), 3)
    shocks = tuple(
        sorted(
            (
                ShockEvent(
                    hour=rng.randint(1, 60),
                    subsystem=rng.choice(SUBSYSTEMS),
                    severity=sev,
                )
                for sev in severities
            ),
            key=lambda s: s.hour,
        )
    )
    return RedPolicy(shocks=shocks)


def _mutate_red_policy(policy: RedPolicy, rng: random.Random) -> RedPolicy:
    if rng.random() < 0.25 or not policy.shocks:
        return _random_red_policy(rng)
    shocks = list(policy.shocks)
    idx = rng.randrange(len(shocks))
    target = shocks[idx]
    new_hour = max(1, min(72, target.hour + rng.randint(-8, 8)))
    new_sub = rng.choice(SUBSYSTEMS) if rng.random() < 0.4 else target.subsystem
    shocks[idx] = ShockEvent(hour=new_hour, subsystem=new_sub, severity=target.severity)
    return RedPolicy(shocks=tuple(sorted(shocks, key=lambda s: s.hour)))


def _random_blue_policy(rng: random.Random) -> BluePolicy:
    weights = [rng.random() + 0.05 for _ in SUBSYSTEMS]
    total = sum(weights)
    bonus = {
        sub: round((w / total) * MAX_BLUE_BUFFER_BONUS_HOURS, 2)
        for sub, w in zip(SUBSYSTEMS, weights)
    }
    return BluePolicy(buffer_bonus_hours=bonus, airgap_hour=rng.randint(2, 48))


def _mutate_blue_policy(policy: BluePolicy, rng: random.Random) -> BluePolicy:
    if rng.random() < 0.25:
        return _random_blue_policy(rng)
    bonus = dict(policy.buffer_bonus_hours)
    src = rng.choice(SUBSYSTEMS)
    dst = rng.choice(SUBSYSTEMS)
    shift = min(bonus[src], rng.uniform(1.0, 6.0))
    bonus[src] = round(bonus[src] - shift, 2)
    bonus[dst] = round(bonus[dst] + shift, 2)
    new_airgap = max(2, min(72, policy.airgap_hour + rng.randint(-6, 6)))
    return BluePolicy(buffer_bonus_hours=bonus, airgap_hour=new_airgap)


def _red_fitness(metrics: SimulationMetrics) -> float:
    """Higher means stronger Red attack (faster collapse, lower Day-14 survival)."""
    return -float(metrics.t_half_crossing_hours) - 25.0 * metrics.day_14_residual


def _blue_fitness(metrics: SimulationMetrics) -> float:
    """Higher means stronger Blue defense (longer T_half, higher Day-14 survival)."""
    return float(metrics.t_half_crossing_hours) + 25.0 * metrics.day_14_residual


def run_crucible_evolution(
    archetype_key: str = "archetype_b",
    generations: int = 12,
    population_size: int = 12,
    seed: int = 42,
) -> Dict[str, Any]:
    """
    Execute pure-Python Red vs. Blue co-evolutionary self-play on coupled decoupling dynamics.

    Zero LLM calls are made. All outputs are tagged `CLASS: SYNTHETIC_EXPERIMENT_SIMULATION`.
    """
    rng = random.Random(seed)

    # 1. Baseline rollout (no adversarial shocks, no adaptive defense)
    baseline = simulate_coupled_crucible(archetype_key, _neutral_red(), _neutral_blue())

    # 2. Initialize populations
    red_pop = [_random_red_policy(rng) for _ in range(population_size)]
    blue_pop = [_random_blue_policy(rng) for _ in range(population_size)]

    best_red = red_pop[0]
    best_red_vs_neutral = simulate_coupled_crucible(archetype_key, best_red, _neutral_blue())

    best_blue = blue_pop[0]
    best_blue_score = -1e9

    for _gen in range(generations):
        # Evolve Red against current top Blue (and neutral baseline on early gens)
        opponent_blue = _neutral_blue() if _gen < generations // 2 else best_blue
        scored_red = []
        for rp in red_pop:
            m = simulate_coupled_crucible(archetype_key, rp, opponent_blue)
            scored_red.append((_red_fitness(m), rp, m))
        scored_red.sort(key=lambda item: item[0], reverse=True)
        elites_red = [item[1] for item in scored_red[: max(2, population_size // 3)]]

        # Track strongest attack against undefended baseline
        for _, rp, _ in scored_red[:3]:
            m_neutral = simulate_coupled_crucible(archetype_key, rp, _neutral_blue())
            if _red_fitness(m_neutral) > _red_fitness(best_red_vs_neutral):
                best_red = rp
                best_red_vs_neutral = m_neutral

        # Evolve Blue against strongest Red attack discovered so far
        scored_blue = []
        for bp in blue_pop:
            m = simulate_coupled_crucible(archetype_key, best_red, bp)
            fit = _blue_fitness(m)
            scored_blue.append((fit, bp, m))
            if fit > best_blue_score:
                best_blue_score = fit
                best_blue = bp
        scored_blue.sort(key=lambda item: item[0], reverse=True)
        elites_blue = [item[1] for item in scored_blue[: max(2, population_size // 3)]]

        # Next generation via elitism + mutation
        red_pop = list(elites_red)
        while len(red_pop) < population_size:
            red_pop.append(_mutate_red_policy(rng.choice(elites_red), rng))

        blue_pop = list(elites_blue)
        while len(blue_pop) < population_size:
            blue_pop.append(_mutate_blue_policy(rng.choice(elites_blue), rng))

    defended = simulate_coupled_crucible(archetype_key, best_red, best_blue)

    cascade_compression = baseline.t_half_crossing_hours - best_red_vs_neutral.t_half_crossing_hours
    defense_recovery = defended.t_half_crossing_hours - best_red_vs_neutral.t_half_crossing_hours

    return {
        "classification": "CLASS: SYNTHETIC_EXPERIMENT_SIMULATION",
        "archetype_key": archetype_key,
        "archetype_name": ARCHETYPES[archetype_key]["name"],
        "seed": seed,
        "generations": generations,
        "population_size": population_size,
        "llm_calls_used": 0,
        "metrics": {
            "baseline_t_half_hours": baseline.t_half_crossing_hours,
            "red_attack_t_half_hours": best_red_vs_neutral.t_half_crossing_hours,
            "blue_defended_t_half_hours": defended.t_half_crossing_hours,
            "cascade_compression_hours": cascade_compression,
            "defense_recovery_hours": defense_recovery,
            "baseline_day14_residual": baseline.day_14_residual,
            "red_attack_day14_residual": best_red_vs_neutral.day_14_residual,
            "blue_defended_day14_residual": defended.day_14_residual,
        },
        "discovered_red_policy": best_red.to_dict(),
        "discovered_blue_policy": best_blue.to_dict(),
        "trajectories": {
            "baseline": baseline.timeline,
            "red_attack": best_red_vs_neutral.timeline,
            "blue_defended": defended.timeline,
        },
    }
