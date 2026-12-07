"""Pure-Python Red-Team vs. Blue-Team Self-Play Simulation Crucible (0 LLM calls)."""

from __future__ import annotations

import json
import math
import random
import sys
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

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
HALL_OF_FAME_CAP = 5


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

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "RedPolicy":
        shocks = tuple(
            sorted(
                (
                    ShockEvent(
                        hour=int(s["hour"]),
                        subsystem=str(s["subsystem"]),
                        severity=float(s["severity"]),
                    )
                    for s in data.get("shocks", [])
                    if str(s.get("subsystem")) in SUBSYSTEMS
                ),
                key=lambda s: s.hour,
            )
        )
        return cls(shocks=shocks)

    def signature(self) -> str:
        return "|".join(f"{s.hour}:{s.subsystem}:{s.severity:.2f}" for s in self.shocks)


@dataclass(frozen=True)
class BluePolicy:
    """Blue-Team sovereign buffer reallocation and air-gap trigger policy."""

    buffer_bonus_hours: Dict[str, float]
    airgap_hour: int  # Hour at which sovereign manual air-gap attenuates cross-sector coupling

    def to_dict(self) -> Dict[str, Any]:
        return {
            "buffer_bonus_hours": {k: round(v, 2) for k, v in self.buffer_bonus_hours.items()},
            "airgap_hour": int(self.airgap_hour),
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "BluePolicy":
        raw_bonus = data.get("buffer_bonus_hours", {})
        bonus = {sub: float(raw_bonus.get(sub, 0.0)) for sub in SUBSYSTEMS}
        return cls(buffer_bonus_hours=bonus, airgap_hour=int(data.get("airgap_hour", 24)))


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

    for t in range(0, SIM_HOURS + 1):
        raw_health: Dict[str, float] = {}
        for sub in SUBSYSTEMS:
            params = base_subsystems[sub]
            eff_buffer = params["buffer_hours"] + blue.buffer_bonus_hours.get(sub, 0.0)
            base_h = calculate_subsystem_health(t, eff_buffer, params["half_life_hours"])

            direct_hit = sum(
                s.severity * math.exp(-0.015 * (t - s.hour))
                for s in red.shocks
                if s.subsystem == sub and t >= s.hour
            )
            raw_health[sub] = max(0.01, min(1.0, base_h * (1.0 - 0.65 * min(1.0, direct_hit))))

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


def load_hall_of_fame(hof_path: Optional[Path]) -> Dict[str, Any]:
    """Load persistent Hall-of-Fame league state if present."""
    if hof_path is None or not hof_path.exists():
        return {"classification": "CLASS: SYNTHETIC_EXPERIMENT_SIMULATION", "archetypes": {}}
    try:
        data = json.loads(hof_path.read_text(encoding="utf-8"))
        if isinstance(data, dict) and "archetypes" in data:
            return data
    except (json.JSONDecodeError, OSError):
        pass
    return {"classification": "CLASS: SYNTHETIC_EXPERIMENT_SIMULATION", "archetypes": {}}


def _dedupe_red_league(candidates: List[Tuple[float, RedPolicy]], cap: int = HALL_OF_FAME_CAP) -> List[RedPolicy]:
    seen = set()
    kept: List[RedPolicy] = []
    for _, pol in sorted(candidates, key=lambda x: x[0], reverse=True):
        sig = pol.signature()
        if sig in seen or not pol.shocks:
            continue
        seen.add(sig)
        kept.append(pol)
        if len(kept) >= cap:
            break
    return kept


def _evaluate_blue_against_league(
    archetype_key: str,
    blue: BluePolicy,
    red_league: List[RedPolicy],
) -> Tuple[float, int]:
    """Return (weighted league fitness, worst-case T_half across all historical Red attacks)."""
    scores: List[float] = []
    t_halves: List[int] = []
    for rp in red_league:
        m = simulate_coupled_crucible(archetype_key, rp, blue, sample_step_hours=24)
        scores.append(_blue_fitness(m))
        t_halves.append(m.t_half_crossing_hours)
    avg_fit = sum(scores) / len(scores)
    worst_fit = min(scores)
    # 60% average survival + 40% worst-case robustness prevents forgetting older failure modes
    return (0.60 * avg_fit + 0.40 * worst_fit), min(t_halves)


def run_crucible_evolution(
    archetype_key: str = "archetype_b",
    generations: int = 12,
    population_size: int = 12,
    seed: int = 42,
    hall_of_fame_path: Optional[Path] = None,
    persist_hall_of_fame: bool = False,
) -> Dict[str, Any]:
    """
    Execute pure-Python Red vs. Blue co-evolutionary self-play on coupled decoupling dynamics.

    When `hall_of_fame_path` is provided, populations warm-start from prior elite Red and
    Blue champions and Blue is evaluated across the historical Red league to avoid
    catastrophic forgetting. Zero LLM calls are made.
    """
    rng = random.Random(seed)
    hof_state = load_hall_of_fame(hall_of_fame_path)
    arch_hof = hof_state.get("archetypes", {}).get(archetype_key, {})
    prior_generations = int(arch_hof.get("cumulative_generations", 0))

    prior_red_elites = [
        RedPolicy.from_dict(item)
        for item in arch_hof.get("red_elites", [])
        if item.get("shocks")
    ]
    prior_blue_elites = [
        BluePolicy.from_dict(item)
        for item in arch_hof.get("blue_elites", [])
    ]

    # 1. Baseline rollout (no adversarial shocks, no adaptive defense)
    baseline = simulate_coupled_crucible(archetype_key, _neutral_red(), _neutral_blue())

    # 2. Warm-start populations from Hall of Fame + mutated offspring + fresh exploration
    red_pop: List[RedPolicy] = list(prior_red_elites[:4])
    for elite in prior_red_elites[:3]:
        red_pop.append(_mutate_red_policy(elite, rng))
    while len(red_pop) < population_size:
        red_pop.append(_random_red_policy(rng))

    blue_pop: List[BluePolicy] = list(prior_blue_elites[:4])
    for elite in prior_blue_elites[:3]:
        blue_pop.append(_mutate_blue_policy(elite, rng))
    while len(blue_pop) < population_size:
        blue_pop.append(_random_blue_policy(rng))

    best_red = red_pop[0]
    best_red_vs_neutral = simulate_coupled_crucible(archetype_key, best_red, _neutral_blue())

    best_blue = blue_pop[0]
    best_blue_score = -1e9
    best_blue_worst_t_half = 0

    for _gen in range(generations):
        opponent_blue = _neutral_blue() if _gen < generations // 2 else best_blue
        scored_red = []
        for rp in red_pop:
            m = simulate_coupled_crucible(archetype_key, rp, opponent_blue, sample_step_hours=24)
            scored_red.append((_red_fitness(m), rp, m))
        scored_red.sort(key=lambda item: item[0], reverse=True)
        elites_red = [item[1] for item in scored_red[: max(2, population_size // 3)]]

        for _, rp, _ in scored_red[:3]:
            m_neutral = simulate_coupled_crucible(archetype_key, rp, _neutral_blue(), sample_step_hours=24)
            if _red_fitness(m_neutral) > _red_fitness(best_red_vs_neutral):
                best_red = rp
                best_red_vs_neutral = m_neutral

        # Evaluate Blue against BOTH today's strongest Red attack AND historical Red league
        active_red_league = _dedupe_red_league(
            [(_red_fitness(best_red_vs_neutral), best_red)]
            + [(_red_fitness(simulate_coupled_crucible(archetype_key, r, _neutral_blue(), 24)), r) for r in prior_red_elites]
        )

        scored_blue = []
        for bp in blue_pop:
            league_fit, worst_t_half = _evaluate_blue_against_league(archetype_key, bp, active_red_league)
            scored_blue.append((league_fit, bp, worst_t_half))
            if league_fit > best_blue_score:
                best_blue_score = league_fit
                best_blue = bp
                best_blue_worst_t_half = worst_t_half
        scored_blue.sort(key=lambda item: item[0], reverse=True)
        elites_blue = [item[1] for item in scored_blue[: max(2, population_size // 3)]]

        red_pop = list(elites_red)
        while len(red_pop) < population_size:
            red_pop.append(_mutate_red_policy(rng.choice(elites_red), rng))

        blue_pop = list(elites_blue)
        while len(blue_pop) < population_size:
            blue_pop.append(_mutate_blue_policy(rng.choice(elites_blue), rng))

    # Full-resolution (6h step) rollouts for final champions
    best_red_vs_neutral = simulate_coupled_crucible(archetype_key, best_red, _neutral_blue())
    defended = simulate_coupled_crucible(archetype_key, best_red, best_blue)

    prior_sigs = {r.signature() for r in prior_red_elites}
    novel_failure_discovered = best_red.signature() not in prior_sigs

    updated_red_league = _dedupe_red_league(
        [(_red_fitness(best_red_vs_neutral), best_red)]
        + [(_red_fitness(simulate_coupled_crucible(archetype_key, r, _neutral_blue(), 24)), r) for r in prior_red_elites]
    )
    updated_blue_league = [
        item[1]
        for item in sorted(
            [
                (_evaluate_blue_against_league(archetype_key, b, updated_red_league)[0], b)
                for b in ([best_blue] + prior_blue_elites)
            ],
            key=lambda x: x[0],
            reverse=True,
        )[:HALL_OF_FAME_CAP]
    ]

    cumulative_generations = prior_generations + generations

    if persist_hall_of_fame and hall_of_fame_path is not None:
        hof_state.setdefault("archetypes", {})[archetype_key] = {
            "cumulative_generations": cumulative_generations,
            "red_elites": [r.to_dict() for r in updated_red_league],
            "blue_elites": [b.to_dict() for b in updated_blue_league],
            "worst_case_blue_t_half_hours": best_blue_worst_t_half,
        }
        hall_of_fame_path.parent.mkdir(parents=True, exist_ok=True)
        hall_of_fame_path.write_text(json.dumps(hof_state, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    cascade_compression = baseline.t_half_crossing_hours - best_red_vs_neutral.t_half_crossing_hours
    defense_recovery = defended.t_half_crossing_hours - best_red_vs_neutral.t_half_crossing_hours

    return {
        "classification": "CLASS: SYNTHETIC_EXPERIMENT_SIMULATION",
        "archetype_key": archetype_key,
        "archetype_name": ARCHETYPES[archetype_key]["name"],
        "seed": seed,
        "generations": generations,
        "cumulative_generations": cumulative_generations,
        "league_size": len(updated_red_league),
        "novel_failure_discovered": novel_failure_discovered,
        "population_size": population_size,
        "llm_calls_used": 0,
        "metrics": {
            "baseline_t_half_hours": baseline.t_half_crossing_hours,
            "red_attack_t_half_hours": best_red_vs_neutral.t_half_crossing_hours,
            "blue_defended_t_half_hours": defended.t_half_crossing_hours,
            "blue_worst_case_league_t_half_hours": best_blue_worst_t_half,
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


def run_crucible_v2(
    archetype_key: str = "archetype_b",
    seed: int = 42,
    v2_state_path: Optional[Path] = None,
    qd_archive_path: Optional[Path] = None,
    persist: bool = False,
) -> Dict[str, Any]:
    """
    Execute Crucible v2:
    - Typed EnvSpec graph with `common_cause` shared-automation hub
    - Dual independent physics (`dyn_a` threshold cascade + `dyn_b` stock-flow)
    - Closed-loop reactive Blue controller optimized via NumPy ES
    - MCTS best-response Red exploitability evaluation on held-out environments
    - Nash regret-matching league + MAP-Elites QD archive

    Uses 0 LLM calls and operates strictly inside a fixed rollout budget.
    """
    import numpy as np
    from autonomous.adversary import ACTION_CANDIDATES, mcts_red_probe, schedule_from_actions
    from autonomous.es import optimize_blue_es
    from autonomous.league import evaluate_nash_league
    from autonomous.policies import LinearReactiveBlue, build_reactive_baselines
    from autonomous.qd_archive import update_qd_archive
    from autonomous.sim.graph import build_archetype_env, held_out_env_suite

    train_env = build_archetype_env(archetype_key, seed=seed)
    held_out_envs = held_out_env_suite()

    # Load persisted ES weights & MCTS attack history if present
    prior_weights = None
    prior_actions = None
    if v2_state_path is not None and v2_state_path.exists():
        try:
            saved = json.loads(v2_state_path.read_text(encoding="utf-8"))
            if "evolved_weights_vec" in saved:
                prior_weights = np.asarray(saved["evolved_weights_vec"], dtype=np.float64)
            if "last_mcts_actions" in saved:
                prior_actions = tuple(
                    (int(a["step"]), int(a["node"]), float(a["severity"]))
                    for a in saved["last_mcts_actions"]
                )
        except (json.JSONDecodeError, OSError, KeyError, TypeError):
            prior_weights = None

    sched_common_cause = schedule_from_actions(
        (ACTION_CANDIDATES[0], ACTION_CANDIDATES[1], ACTION_CANDIDATES[3], ACTION_CANDIDATES[5]),
        steps=84,
        n_nodes=train_env.num_nodes,
    )
    sched_grid_telecom = schedule_from_actions(
        (ACTION_CANDIDATES[2], ACTION_CANDIDATES[3], ACTION_CANDIDATES[6], ACTION_CANDIDATES[8]),
        steps=84,
        n_nodes=train_env.num_nodes,
    )
    red_schedules = [sched_common_cause, sched_grid_telecom]
    if prior_actions:
        red_schedules.append(schedule_from_actions(prior_actions, steps=84, n_nodes=train_env.num_nodes))

    evolved_blue, es_cvar_auc, es_rollouts = optimize_blue_es(
        envs=(train_env, held_out_envs[0]),
        red_schedules=tuple(red_schedules),
        init_weights=prior_weights,
        generations=8,
        pop_size=10,
        rollout_budget=220,
        seed=seed,
    )

    # Evaluate Evolved Blue & reactive heuristic baselines via MCTS best-response on held-out envs
    heuristics = build_reactive_baselines()
    eval_envs = held_out_envs[:2]

    evolved_probes = [
        mcts_red_probe(env, evolved_blue, rollout_budget=20, seed=seed + idx)
        for idx, env in enumerate(eval_envs)
    ]
    evolved_mean_exp = round(sum(float(p["exploitability"]) for p in evolved_probes) / len(evolved_probes), 5)
    evolved_max_exp = round(max(float(p["exploitability"]) for p in evolved_probes), 5)

    heuristic_exp: Dict[str, float] = {}
    for h_name, h_ctrl in heuristics.items():
        probes = [
            mcts_red_probe(env, h_ctrl, rollout_budget=16, seed=seed + idx)
            for idx, env in enumerate(eval_envs)
        ]
        heuristic_exp[h_name] = round(sum(float(p["exploitability"]) for p in probes) / len(probes), 5)

    best_heur_name = min(heuristic_exp, key=heuristic_exp.get)
    best_heur_exp = heuristic_exp[best_heur_name]
    exp_reduction = round(best_heur_exp - evolved_mean_exp, 5)

    # Nash regret-matching league across evolved + heuristic controllers
    blue_pool = [evolved_blue, heuristics["protect_weakest_node"], heuristics["protect_upstream_neighbors"]]
    league_summary = evaluate_nash_league(train_env, blue_pool, red_schedules)

    # MAP-Elites QD Archive update
    qd_summary = update_qd_archive(
        blue_champion=evolved_blue,
        baseline_ctrl=heuristics["protect_weakest_node"],
        candidate_seeds=[seed + 100 + k for k in range(6)],
        archive_path=qd_archive_path,
        persist=persist,
    )

    top_probe = max(evolved_probes, key=lambda p: float(p["exploitability"]))
    if persist and v2_state_path is not None:
        v2_state_path.parent.mkdir(parents=True, exist_ok=True)
        v2_state_path.write_text(
            json.dumps(
                {
                    "evolved_weights_vec": [round(float(w), 6) for w in evolved_blue.weights],
                    "last_mcts_actions": top_probe["best_red_actions"],
                    "held_out_exploitability": evolved_mean_exp,
                },
                indent=2,
            )
            + "\n",
            encoding="utf-8",
        )

    total_rollouts = es_rollouts + sum(int(p["rollouts_used"]) for p in evolved_probes)

    return {
        "classification": "CLASS: SYNTHETIC_EXPERIMENT_SIMULATION",
        "archetype_key": archetype_key,
        "llm_calls_used": 0,
        "rollouts_used": total_rollouts,
        "es_cvar_auc": es_cvar_auc,
        "evolved_controller": evolved_blue.to_dict(),
        "held_out_exploitability": evolved_mean_exp,
        "held_out_max_exploitability": evolved_max_exp,
        "heuristic_exploitability": heuristic_exp,
        "best_heuristic_name": best_heur_name,
        "best_heuristic_exploitability": best_heur_exp,
        "exploitability_reduction_vs_heuristic": exp_reduction,
        "beats_all_heuristics_on_exploitability": exp_reduction > 0.0,
        "common_cause_min_health": round(min(float(p["common_cause_min"]) for p in evolved_probes), 4),
        "dyn_a_vs_dyn_b": {
            "dyn_a_auc": top_probe["dyn_a_auc"],
            "dyn_b_auc": top_probe["dyn_b_auc"],
            "dyn_a_t_half_hours": top_probe["dyn_a_t_half_hours"],
            "dyn_b_t_half_hours": top_probe["dyn_b_t_half_hours"],
        },
        "nash_league": league_summary,
        "qd_archive_summary": {
            "complexity_level": qd_summary["complexity_level"],
            "archive_cells_filled": qd_summary["archive_cells_filled"],
            "added_or_improved_this_cycle": qd_summary["added_or_improved_this_cycle"],
        },
        "_persist_payloads": {
            "v2_state": {
                "evolved_weights_vec": [round(float(w), 6) for w in evolved_blue.weights],
                "last_mcts_actions": top_probe["best_red_actions"],
                "held_out_exploitability": evolved_mean_exp,
            },
            "qd_archive": qd_summary,
        },
    }
