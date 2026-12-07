"""Typed Dependency Graph (`EnvSpec`) with Common-Cause Automation Node."""

from __future__ import annotations

import random
from dataclasses import asdict, dataclass
from typing import Any, Dict, List, Literal, Tuple

EdgeType = Literal["supply", "control", "finance", "common_cause"]

SUBSYSTEM_TAGS: Tuple[str, ...] = (
    "power_grid",
    "financial_clearing",
    "food_logistics",
    "telecommunications",
    "common_cause",
)


@dataclass(frozen=True)
class NodeSpec:
    """Single node in an infrastructure + shared-automation dependency graph."""

    node_id: str
    subsystem: str
    region: str
    capacity: float
    buffer: float
    redundancy: float
    recovery_rate: float
    is_common_cause: bool = False


@dataclass(frozen=True)
class EdgeSpec:
    """Directed coupling edge between two nodes."""

    src: int
    dst: int
    edge_type: EdgeType
    gain: float
    lag: int  # Discrete steps delay (>= 1)


@dataclass(frozen=True)
class EnvSpec:
    """Complete environment specification for Crucible v2 rollouts."""

    env_id: str
    archetype_key: str
    nodes: Tuple[NodeSpec, ...]
    edges: Tuple[EdgeSpec, ...]
    seed: int = 42

    @property
    def num_nodes(self) -> int:
        return len(self.nodes)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "env_id": self.env_id,
            "archetype_key": self.archetype_key,
            "seed": self.seed,
            "nodes": [asdict(n) for n in self.nodes],
            "edges": [asdict(e) for e in self.edges],
        }


_ARCHETYPE_PROFILES: Dict[str, Dict[str, float]] = {
    "archetype_a": {"buf": 0.25, "red": 0.20, "rec": 0.025, "cc_gain": 0.65},
    "archetype_b": {"buf": 0.45, "red": 0.35, "rec": 0.035, "cc_gain": 0.55},
    "archetype_c": {"buf": 0.78, "red": 0.72, "rec": 0.055, "cc_gain": 0.30},
}


def build_archetype_env(archetype_key: str = "archetype_b", seed: int = 42) -> EnvSpec:
    """
    Build a 10-node typed dependency graph for an archetype:
    - Nodes 0..3: Primary infrastructure (`power_grid`, `financial_clearing`, `food_logistics`, `telecommunications`)
    - Nodes 4..7: Regional secondary / municipal fallback nodes
    - Node 8: Core cloud / model orchestration (`common_cause`)
    - Node 9: Sovereign manual override relay (`control` backup)
    """
    prof = _ARCHETYPE_PROFILES.get(archetype_key, _ARCHETYPE_PROFILES["archetype_b"])
    rng = random.Random(seed)

    def _jitter(base: float, lo: float = 0.05, hi: float = 0.98) -> float:
        return round(max(lo, min(hi, base + rng.uniform(-0.08, 0.08))), 3)

    nodes = (
        NodeSpec("grid_core", "power_grid", "core", 1.0, _jitter(prof["buf"]), _jitter(prof["red"]), prof["rec"]),
        NodeSpec("fin_core", "financial_clearing", "core", 1.0, _jitter(prof["buf"] * 0.7), _jitter(prof["red"] * 0.8), prof["rec"]),
        NodeSpec("food_core", "food_logistics", "core", 1.0, _jitter(prof["buf"] * 1.15), _jitter(prof["red"]), prof["rec"]),
        NodeSpec("tel_core", "telecommunications", "core", 1.0, _jitter(prof["buf"] * 0.85), _jitter(prof["red"]), prof["rec"]),
        NodeSpec("grid_reg", "power_grid", "regional", 0.9, _jitter(prof["buf"] * 1.1), _jitter(prof["red"] * 1.1), prof["rec"] * 1.1),
        NodeSpec("fin_reg", "financial_clearing", "regional", 0.9, _jitter(prof["buf"] * 0.8), _jitter(prof["red"] * 0.9), prof["rec"]),
        NodeSpec("food_reg", "food_logistics", "regional", 0.9, _jitter(prof["buf"] * 1.2), _jitter(prof["red"] * 1.1), prof["rec"] * 1.1),
        NodeSpec("tel_reg", "telecommunications", "regional", 0.9, _jitter(prof["buf"] * 0.9), _jitter(prof["red"]), prof["rec"]),
        NodeSpec("shared_ai_hub", "common_cause", "global", 1.0, _jitter(prof["buf"] * 0.6), _jitter(prof["red"] * 0.65), prof["rec"] * 0.8, is_common_cause=True),
        NodeSpec("manual_relay", "telecommunications", "sovereign", 0.85, _jitter(prof["buf"] * 1.25), _jitter(prof["red"] * 1.2), prof["rec"] * 1.2),
    )

    cc_g = prof["cc_gain"]
    edges = (
        # Core physical/supply & finance couplings
        EdgeSpec(0, 1, "supply", 0.42, 1),
        EdgeSpec(0, 2, "supply", 0.45, 2),
        EdgeSpec(0, 3, "supply", 0.52, 1),
        EdgeSpec(3, 1, "control", 0.48, 1),
        EdgeSpec(3, 0, "control", 0.35, 1),
        EdgeSpec(1, 2, "finance", 0.42, 2),
        EdgeSpec(1, 5, "finance", 0.38, 1),
        EdgeSpec(0, 4, "supply", 0.40, 1),
        EdgeSpec(2, 6, "supply", 0.38, 2),
        EdgeSpec(3, 7, "control", 0.42, 1),
        # Common-cause shared AI dependency across all 4 core subsystems
        EdgeSpec(8, 0, "common_cause", cc_g, 1),
        EdgeSpec(8, 1, "common_cause", min(0.85, cc_g + 0.12), 1),
        EdgeSpec(8, 2, "common_cause", cc_g * 0.85, 2),
        EdgeSpec(8, 3, "common_cause", min(0.85, cc_g + 0.08), 1),
        # Sovereign manual relay stabilization into regional/core nodes
        EdgeSpec(9, 4, "control", 0.25, 1),
        EdgeSpec(9, 5, "control", 0.25, 1),
        EdgeSpec(9, 6, "control", 0.22, 1),
    )
    return EnvSpec(
        env_id=f"{archetype_key}_s{seed}",
        archetype_key=archetype_key,
        nodes=nodes,
        edges=edges,
        seed=seed,
    )


def generate_env_spec(seed: int, complexity_level: int = 0) -> EnvSpec:
    """Parametric environment generator for MAP-Elites QD archive and held-out suites."""
    rng = random.Random(seed)
    arch = rng.choice(["archetype_a", "archetype_b", "archetype_c"])
    base = build_archetype_env(arch, seed=seed)

    # Perturb gains and add up to complexity_level extra cross-region edges
    new_edges: List[EdgeSpec] = []
    for e in base.edges:
        scale = rng.uniform(0.82, 1.18)
        new_edges.append(
            EdgeSpec(
                src=e.src,
                dst=e.dst,
                edge_type=e.edge_type,
                gain=round(max(0.05, min(0.90, e.gain * scale)), 3),
                lag=max(1, min(4, e.lag + rng.choice([0, 0, 1]))),
            )
        )

    extra = min(4, max(0, complexity_level))
    for _ in range(extra):
        src = rng.randint(0, base.num_nodes - 1)
        dst = rng.randint(0, base.num_nodes - 1)
        if src != dst:
            new_edges.append(
                EdgeSpec(
                    src=src,
                    dst=dst,
                    edge_type=rng.choice(["supply", "control", "finance", "common_cause"]),
                    gain=round(rng.uniform(0.15, 0.45), 3),
                    lag=rng.randint(1, 3),
                )
            )

    return EnvSpec(
        env_id=f"gen_{arch}_c{complexity_level}_s{seed}",
        archetype_key=arch,
        nodes=base.nodes,
        edges=tuple(new_edges),
        seed=seed,
    )


def held_out_env_suite() -> Tuple[EnvSpec, ...]:
    """Fixed held-out evaluation graphs never used in ES training."""
    return (
        generate_env_spec(seed=9101, complexity_level=1),
        generate_env_spec(seed=9102, complexity_level=2),
        generate_env_spec(seed=9103, complexity_level=2),
        generate_env_spec(seed=9104, complexity_level=3),
    )
