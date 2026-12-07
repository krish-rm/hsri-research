"""Spec-then-Compile DSL Compiler for Safe Tier B Crucible v2 Plugins."""

from __future__ import annotations

import json
import re
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional

from autonomous.kernel.memory import REPO_ROOT
from autonomous.kernel.sandbox import run_in_sandbox
from autonomous.kernel.verifier import VerificationResult, verify_cycle
from autonomous.pr_builder import validate_safe_python_ast

VALID_PLUGIN_KINDS = ("shock_scenario", "mitigation_rule", "metric_probe")
VALID_ARCHETYPES = ("archetype_a", "archetype_b", "archetype_c")
MAX_SHOCK_BUDGET = 1.40
_SAFE_SLUG_RE = re.compile(r"[^a-z0-9_]+")


@dataclass(frozen=True)
class PluginSpec:
    """Declarative Tier B plugin specification compiled into verified Python."""

    spec_id: str
    kind: str
    date: str
    archetype_key: str
    shock_actions: List[Dict[str, Any]]
    blue_weights: List[float]
    temperature: float = 1.0
    airgap_step: int = 12
    expected_min_auc: float = 0.05
    rationale: str = ""

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class CompiledPluginBundle:
    """Compiled & sandbox-verified Tier B plugin module and pytest bundle."""

    proposal_id: str
    spec_id: str
    kind: str
    date: str
    branch_name: str
    module_rel_path: str
    test_rel_path: str
    summary: str
    verification_passed: bool
    failures: List[str] = field(default_factory=list)
    spec: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


def validate_plugin_spec(spec: PluginSpec) -> List[str]:
    """Validate declarative PluginSpec against bounded typed-graph invariants."""
    errors: List[str] = []
    if spec.kind not in VALID_PLUGIN_KINDS:
        errors.append(f"Invalid plugin kind '{spec.kind}'; expected one of {VALID_PLUGIN_KINDS}.")
    if spec.archetype_key not in VALID_ARCHETYPES:
        errors.append(f"Invalid archetype_key '{spec.archetype_key}'; expected one of {VALID_ARCHETYPES}.")

    if not (1 <= len(spec.shock_actions) <= 4):
        errors.append("shock_actions must contain between 1 and 4 discrete shock actions.")

    total_sev = 0.0
    for idx, act in enumerate(spec.shock_actions):
        step = int(act.get("step", -1))
        node_idx = int(act.get("node_idx", -1))
        sev = float(act.get("severity", -1.0))
        if not (0 <= step < 84):
            errors.append(f"shock_actions[{idx}].step={step} out of [0, 83].")
        if not (0 <= node_idx < 10):
            errors.append(f"shock_actions[{idx}].node_idx={node_idx} out of [0, 9].")
        if not (0.05 <= sev <= 0.60):
            errors.append(f"shock_actions[{idx}].severity={sev} out of [0.05, 0.60].")
        total_sev += max(0.0, sev)
    if total_sev > MAX_SHOCK_BUDGET + 1e-6:
        errors.append(f"Total shock severity {total_sev:.3f} exceeds budget {MAX_SHOCK_BUDGET}.")

    if len(spec.blue_weights) != 6:
        errors.append(f"blue_weights must have length 6, got {len(spec.blue_weights)}.")
    else:
        for i, w in enumerate(spec.blue_weights):
            if not (-6.0 <= float(w) <= 6.0):
                errors.append(f"blue_weights[{i}]={w} out of [-6.0, 6.0].")

    if not (0.2 <= float(spec.temperature) <= 3.0):
        errors.append(f"temperature={spec.temperature} out of [0.2, 3.0].")
    if not (1 <= int(spec.airgap_step) <= 84):
        errors.append(f"airgap_step={spec.airgap_step} out of [1, 84].")
    if not (0.0 <= float(spec.expected_min_auc) <= 1.0):
        errors.append(f"expected_min_auc={spec.expected_min_auc} out of [0.0, 1.0].")

    return errors


def build_spec_from_cycle(
    date_str: str,
    archetype_key: str,
    crucible_v2_result: Optional[Dict[str, Any]] = None,
    cycle_index: int = 1,
) -> PluginSpec:
    """Derive a declarative PluginSpec deterministically from Crucible v2 telemetry."""
    kind = VALID_PLUGIN_KINDS[(max(1, cycle_index) - 1) % len(VALID_PLUGIN_KINDS)]
    champ_policy = (crucible_v2_result or {}).get("champion_policy", {})
    weights_map = champ_policy.get("weights", {})
    ordered_feats = (
        "health",
        "delta_health",
        "min_neighbor_health",
        "buffer_remaining",
        "common_cause_health",
        "shock_recency",
    )
    blue_weights = [
        round(max(-6.0, min(6.0, float(weights_map.get(f, default)))), 4)
        for f, default in zip(ordered_feats, (-3.0, -1.0, -2.0, -1.5, -2.5, 2.0))
    ]
    temperature = max(0.25, min(2.5, float(champ_policy.get("temperature", 1.0))))
    common_health = float((crucible_v2_result or {}).get("common_cause_min_health", 0.35))
    airgap_step = 4 if common_health < 0.30 else 8

    # Common-cause hub (node 8) + core financial (node 1) + power grid (node 0) probe
    shock_actions = [
        {"step": 1, "node_idx": 8, "severity": 0.45},
        {"step": 2, "node_idx": 1, "severity": 0.40},
        {"step": 4, "node_idx": 0, "severity": 0.35},
    ]
    slug_date = date_str.replace("-", "")
    return PluginSpec(
        spec_id=f"SPEC-{slug_date}-{kind}",
        kind=kind,
        date=date_str,
        archetype_key=archetype_key if archetype_key in VALID_ARCHETYPES else "archetype_b",
        shock_actions=shock_actions,
        blue_weights=blue_weights,
        temperature=temperature,
        airgap_step=airgap_step,
        expected_min_auc=0.05,
        rationale=(
            f"Compiled {kind} plugin stress-testing shared automation hub isolation on {archetype_key} "
            f"(airgap_step={airgap_step}, common_cause_min={common_health:.3f})."
        ),
    )


def _slugify(date_str: str, kind: str) -> str:
    raw = f"{date_str.replace('-', '')}_{kind}".lower()
    cleaned = _SAFE_SLUG_RE.sub("_", raw).strip("_")
    return cleaned or "plugin_default"


def compile_plugin_spec(
    spec: PluginSpec,
    repo_root: Path = REPO_ROOT,
    write_files: bool = False,
) -> CompiledPluginBundle:
    """
    Compile a validated declarative PluginSpec into a bounded Tier B module & pytest,
    verify AST safety, execute inside isolated subprocess sandbox, and pass Tier B constitution checks.
    """
    spec_errors = validate_plugin_spec(spec)
    slug = _slugify(spec.date, spec.kind)
    module_rel = f"autonomous/plugins/plugin_{slug}.py"
    test_rel = f"tests/test_autonomous_plugin_{slug}.py"
    branch_name = f"autonomous/plugin-{spec.date}"
    proposal_id = f"PLG-{slug.upper()}"

    if spec_errors:
        return CompiledPluginBundle(
            proposal_id=proposal_id,
            spec_id=spec.spec_id,
            kind=spec.kind,
            date=spec.date,
            branch_name=branch_name,
            module_rel_path=module_rel,
            test_rel_path=test_rel,
            summary=spec.rationale or f"Rejected invalid PluginSpec {spec.spec_id}.",
            verification_passed=False,
            failures=spec_errors,
            spec=spec.to_dict(),
        )

    actions_tuple = tuple(
        (int(a["step"]), int(a["node_idx"]), round(float(a["severity"]), 4))
        for a in spec.shock_actions
    )
    weights_tuple = tuple(round(float(w), 4) for w in spec.blue_weights)
    temp_val = round(float(spec.temperature), 4)
    exp_auc = round(float(spec.expected_min_auc), 4)

    module_code = (
        f'"""\n'
        f"CLASS: SYNTHETIC_EXPERIMENT_SIMULATION\n"
        f"Compiled Tier B {spec.kind} plugin from spec {spec.spec_id} ({spec.date}).\n"
        f'"""\n\n'
        f"from autonomous.adversary import schedule_from_actions\n"
        f"from autonomous.policies import LinearReactiveBlue, evaluate_worst_model\n"
        f"from autonomous.sim.graph import build_archetype_env\n\n\n"
        f"PLUGIN_SPEC = {json.dumps(spec.to_dict(), sort_keys=True)}\n"
        f"SHOCK_ACTIONS = {actions_tuple!r}\n"
        f"BLUE_WEIGHTS = {weights_tuple!r}\n"
        f"BLUE_TEMP = {temp_val!r}\n"
        f"AIRGAP_STEP = {int(spec.airgap_step)}\n\n\n"
        f"def run_plugin() -> dict:\n"
        f'    """Execute declarative Tier B Crucible v2 plugin inside dual-physics graph."""\n'
        f'    env = build_archetype_env("{spec.archetype_key}", seed=101)\n'
        f"    sched = schedule_from_actions(SHOCK_ACTIONS, steps=84, n_nodes=env.num_nodes)\n"
        f"    blue = LinearReactiveBlue(weights=BLUE_WEIGHTS, temperature=BLUE_TEMP)\n"
        f"    worst_auc, out_a, out_b = evaluate_worst_model(env, blue, sched, steps=84)\n"
        f"    return {{\n"
        f'        "classification": "CLASS: SYNTHETIC_EXPERIMENT_SIMULATION",\n'
        f'        "spec_id": "{spec.spec_id}",\n'
        f'        "kind": "{spec.kind}",\n'
        f'        "archetype_key": "{spec.archetype_key}",\n'
        f'        "airgap_step": AIRGAP_STEP,\n'
        f'        "worst_model_auc": round(float(worst_auc), 5),\n'
        f'        "dyn_a_auc": round(float(out_a.auc_health), 5),\n'
        f'        "dyn_b_auc": round(float(out_b.auc_health), 5),\n'
        f'        "common_cause_min": round(float(min(out_a.common_cause_min, out_b.common_cause_min)), 5),\n'
        f"    }}\n"
    )

    test_code = (
        f'"""CLASS: SYNTHETIC_EXPERIMENT_SIMULATION — Automated test for {module_rel}."""\n\n'
        f"from autonomous.plugins.plugin_{slug} import run_plugin\n\n\n"
        f"def test_plugin_{slug}():\n"
        f"    res = run_plugin()\n"
        f'    assert res["classification"] == "CLASS: SYNTHETIC_EXPERIMENT_SIMULATION"\n'
        f'    assert 0.0 <= res["worst_model_auc"] <= 1.0\n'
        f'    assert res["worst_model_auc"] >= {exp_auc}\n'
    )

    ast_errors = validate_safe_python_ast(module_code, "plugin_module") + validate_safe_python_ast(
        test_code, "plugin_test"
    )

    sandbox_errors: List[str] = []
    if not ast_errors:
        probe_script = (
            f"{module_code}\n"
            f"out = run_plugin()\n"
            f"assert out['classification'] == 'CLASS: SYNTHETIC_EXPERIMENT_SIMULATION'\n"
            f"assert 0.0 <= out['worst_model_auc'] <= 1.0\n"
            f"print(json.dumps(out))\n"
        )
        sb = run_in_sandbox(probe_script, timeout_seconds=20, memory_mb=512, repo_root=repo_root)
        if not sb.passed:
            sandbox_errors.append(f"Sandbox execution failed ({sb.returncode}): {sb.stderr.strip()[:200]}")

    diff_lines = len(module_code.splitlines()) + len(test_code.splitlines())
    ver: VerificationResult = verify_cycle(
        changed_paths=[module_rel, test_rel],
        generated_texts={"plugin_module": module_code, "plugin_test": test_code},
        tier="B",
        diff_lines=diff_lines,
        run_pytest=False,
        run_astro_build=False,
        repo_root=repo_root,
    )

    all_failures = ast_errors + sandbox_errors + ver.failures
    passed = len(all_failures) == 0

    if write_files and passed:
        mod_path = repo_root / module_rel
        tst_path = repo_root / test_rel
        mod_path.parent.mkdir(parents=True, exist_ok=True)
        init_path = mod_path.parent / "__init__.py"
        if not init_path.exists():
            init_path.write_text('"""Compiled Tier B plugins."""\n', encoding="utf-8")
        tst_path.parent.mkdir(parents=True, exist_ok=True)
        mod_path.write_text(module_code, encoding="utf-8")
        tst_path.write_text(test_code, encoding="utf-8")

    return CompiledPluginBundle(
        proposal_id=proposal_id,
        spec_id=spec.spec_id,
        kind=spec.kind,
        date=spec.date,
        branch_name=branch_name,
        module_rel_path=module_rel,
        test_rel_path=test_rel,
        summary=spec.rationale or f"Spec-then-Compile {spec.kind} plugin for {spec.archetype_key}.",
        verification_passed=passed,
        failures=all_failures,
        spec=spec.to_dict(),
    )
