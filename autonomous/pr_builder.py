"""Tier B Verified Pull-Request Proposal Generator (AST-Sandboxed, Human Review Required)."""

from __future__ import annotations

import ast
import json
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional

from autonomous.kernel.memory import REPO_ROOT
from autonomous.kernel.sandbox import run_in_sandbox
from autonomous.kernel.verifier import VerificationResult, verify_cycle


ALLOWED_IMPORT_PREFIXES = ("autonomous.", "autonomous", "math", "json")
FORBIDDEN_CALLS = {"eval", "exec", "compile", "open", "__import__", "system", "popen"}


@dataclass
class TierBProposal:
    """Self-verified Tier B module + test bundle staged for PR review."""

    proposal_id: str
    date: str
    branch_name: str
    module_rel_path: str
    test_rel_path: str
    summary: str
    verification_passed: bool
    failures: List[str]

    def to_dict(self) -> Dict[str, object]:
        return asdict(self)


def validate_safe_python_ast(source: str, label: str = "module") -> List[str]:
    """Enforce strict AST sandbox rules on autonomously synthesized Python code."""
    errors: List[str] = []
    try:
        tree = ast.parse(source)
    except SyntaxError as exc:
        return [f"AST syntax error in {label}: {exc}"]

    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                if not alias.name.startswith(ALLOWED_IMPORT_PREFIXES):
                    errors.append(f"Forbidden import '{alias.name}' in {label}")
        elif isinstance(node, ast.ImportFrom):
            mod = node.module or ""
            if not mod.startswith(ALLOWED_IMPORT_PREFIXES):
                errors.append(f"Forbidden import-from '{mod}' in {label}")
        elif isinstance(node, ast.Call):
            if isinstance(node.func, ast.Name) and node.func.id in FORBIDDEN_CALLS:
                errors.append(f"Forbidden call '{node.func.id}()' in {label}")
            elif isinstance(node.func, ast.Attribute) and node.func.attr in FORBIDDEN_CALLS:
                errors.append(f"Forbidden attribute call '.{node.func.attr}()' in {label}")

    return errors


def build_tier_b_experiment_proposal(
    date_str: str,
    archetype_key: str,
    cliff_airgap_hour: int,
    discovered_red_policy: Optional[Dict[str, Any]] = None,
    discovered_blue_policy: Optional[Dict[str, Any]] = None,
    expected_defended_t_half: Optional[int] = None,
    repo_root: Path = REPO_ROOT,
    write_files: bool = False,
) -> TierBProposal:
    """
    Synthesize and constitutionally verify a bounded Tier B Python stress-test module
    encoding today's discovered Red/Blue crucible policies + matching pytest regression test.
    Never auto-merges; intended strictly for PR review.
    """
    slug = date_str.replace("-", "")
    module_rel = f"autonomous/experiments/exp_frontier_{slug}.py"
    test_rel = f"tests/test_autonomous_exp_{slug}.py"
    branch_name = f"autonomous/proposal-{date_str}"

    red_shocks = (discovered_red_policy or {}).get("shocks") or [
        {"hour": 4, "subsystem": "financial_clearing", "severity": 0.4},
        {"hour": 8, "subsystem": "power_grid", "severity": 0.35},
        {"hour": 14, "subsystem": "telecommunications", "severity": 0.25},
    ]
    blue_bonus = (discovered_blue_policy or {}).get("buffer_bonus_hours") or {
        "power_grid": 6.0,
        "financial_clearing": 12.0,
        "food_logistics": 3.0,
        "telecommunications": 3.0,
    }
    blue_airgap = int((discovered_blue_policy or {}).get("airgap_hour", cliff_airgap_hour))

    shocks_repr = json.dumps(red_shocks)
    bonus_repr = json.dumps(blue_bonus)
    min_t_half = max(1, int(expected_defended_t_half or 1))

    module_code = (
        f'"""\n'
        f"CLASS: SYNTHETIC_EXPERIMENT_SIMULATION\n"
        f"Autonomously synthesized crucible regression benchmark for {archetype_key} ({date_str}).\n"
        f'"""\n\n'
        f"from autonomous.crucible import BluePolicy, RedPolicy, ShockEvent, simulate_coupled_crucible\n"
        f"from autonomous.experiments_sweep import run_tipping_point_sweep\n\n\n"
        f"DISCOVERED_SHOCKS = {shocks_repr}\n"
        f"DEFENSE_BONUS = {bonus_repr}\n"
        f"DEFENSE_AIRGAP_HOUR = {blue_airgap}\n\n\n"
        f"def run_experiment() -> dict:\n"
        f'    """Replay discovered Hall-of-Fame Red/Blue policy pair and tipping cliff for {archetype_key}."""\n'
        f"    red = RedPolicy(shocks=tuple(ShockEvent(**s) for s in DISCOVERED_SHOCKS))\n"
        f"    blue = BluePolicy(buffer_bonus_hours=DEFENSE_BONUS, airgap_hour=DEFENSE_AIRGAP_HOUR)\n"
        f'    defended = simulate_coupled_crucible("{archetype_key}", red, blue, sample_step_hours=24)\n'
        f'    sweep = run_tipping_point_sweep(archetype_key="{archetype_key}")\n'
        f"    return {{\n"
        f'        "classification": "CLASS: SYNTHETIC_EXPERIMENT_SIMULATION",\n'
        f'        "archetype_key": "{archetype_key}",\n'
        f'        "defended_t_half_hours": defended.t_half_crossing_hours,\n'
        f'        "day_14_residual": defended.day_14_residual,\n'
        f'        "expected_cliff_anchor_hour": {int(cliff_airgap_hour)},\n'
        f'        "best_t_half_hours": sweep["best_t_half_hours"],\n'
        f'        "worst_t_half_hours": sweep["worst_t_half_hours"],\n'
        f"    }}\n"
    )

    test_code = (
        f'"""CLASS: SYNTHETIC_EXPERIMENT_SIMULATION — Automated test for {module_rel}."""\n\n'
        f"from autonomous.experiments.exp_frontier_{slug} import run_experiment\n\n\n"
        f"def test_frontier_experiment_{slug}():\n"
        f"    out = run_experiment()\n"
        f'    assert out["classification"] == "CLASS: SYNTHETIC_EXPERIMENT_SIMULATION"\n'
        f'    assert out["defended_t_half_hours"] >= {min(min_t_half, 4)}\n'
        f'    assert out["best_t_half_hours"] >= out["worst_t_half_hours"]\n'
    )

    ast_errors = validate_safe_python_ast(module_code, "module") + validate_safe_python_ast(test_code, "test")

    # Execute generated logic inside isolated resource-limited subprocess sandbox
    sandbox_errors: List[str] = []
    if not ast_errors:
        probe_script = (
            f"{module_code}\n"
            f"res = run_experiment()\n"
            f"assert res['classification'] == 'CLASS: SYNTHETIC_EXPERIMENT_SIMULATION'\n"
            f"print(json.dumps(res))\n"
        )
        # Note: inject json import for stdout print inside wrapper; wrapper already imports json
        sb = run_in_sandbox(probe_script, timeout_seconds=15, memory_mb=512, repo_root=repo_root)
        if not sb.passed:
            sandbox_errors.append(f"Sandbox execution failed ({sb.returncode}): {sb.stderr.strip()[:200]}")

    diff_lines = len(module_code.splitlines()) + len(test_code.splitlines())
    ver: VerificationResult = verify_cycle(
        changed_paths=[module_rel, test_rel],
        generated_texts={"module": module_code, "test": test_code},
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
            init_path.write_text('"""Autonomously proposed synthetic frontier experiments."""\n', encoding="utf-8")
        tst_path.parent.mkdir(parents=True, exist_ok=True)
        mod_path.write_text(module_code, encoding="utf-8")
        tst_path.write_text(test_code, encoding="utf-8")

    return TierBProposal(
        proposal_id=f"PR-{slug}",
        date=date_str,
        branch_name=branch_name,
        module_rel_path=module_rel,
        test_rel_path=test_rel,
        summary=(
            f"Tier B self-play regression benchmark for {archetype_key} "
            f"(airgap={blue_airgap}h, cliff={cliff_airgap_hour}h)."
        ),
        verification_passed=passed,
        failures=all_failures,
    )


def record_tier_b_proposal(proposal: Any, out_path: Path) -> None:
    """Persist Tier B PR or Spec-then-Compile plugin manifest in `data/frontier/pr_proposals.json`."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    existing: List[Dict[str, object]] = []
    if out_path.exists():
        try:
            existing = json.loads(out_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            existing = []
    payload = proposal.to_dict() if hasattr(proposal, "to_dict") else dict(proposal)
    existing.append(payload)
    out_path.write_text(json.dumps(existing[-20:], indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
