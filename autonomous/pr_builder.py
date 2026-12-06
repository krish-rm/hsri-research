"""Tier B Verified Pull-Request Proposal Generator (No Auto-Merge)."""

from __future__ import annotations

import ast
import json
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Dict, List

from autonomous.memory import REPO_ROOT
from autonomous.verifier import VerificationResult, verify_cycle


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


def build_tier_b_experiment_proposal(
    date_str: str,
    archetype_key: str,
    cliff_airgap_hour: int,
    repo_root: Path = REPO_ROOT,
    write_files: bool = False,
) -> TierBProposal:
    """
    Synthesize and constitutionally verify a bounded Tier B Python stress-test module
    and matching pytest file. Never auto-merges; intended strictly for PR review.
    """
    slug = date_str.replace("-", "")
    module_rel = f"autonomous/experiments/exp_frontier_{slug}.py"
    test_rel = f"tests/test_autonomous_exp_{slug}.py"
    branch_name = f"autonomous/proposal-{date_str}"

    module_code = (
        f'"""\n'
        f"CLASS: SYNTHETIC_EXPERIMENT_SIMULATION\n"
        f"Autonomously proposed frontier stress-test for {archetype_key} ({date_str}).\n"
        f'"""\n\n'
        f"from autonomous.experiments_sweep import run_tipping_point_sweep\n\n\n"
        f"def run_experiment() -> dict:\n"
        f'    """Verify tipping-point cliff sensitivity for {archetype_key}."""\n'
        f'    res = run_tipping_point_sweep(archetype_key="{archetype_key}")\n'
        f"    res[\"expected_cliff_anchor_hour\"] = {int(cliff_airgap_hour)}\n"
        f"    return res\n"
    )

    test_code = (
        f'"""CLASS: SYNTHETIC_EXPERIMENT_SIMULATION — Automated test for {module_rel}."""\n\n'
        f"from autonomous.experiments.exp_frontier_{slug} import run_experiment\n\n\n"
        f"def test_frontier_experiment_{slug}():\n"
        f"    out = run_experiment()\n"
        f'    assert out["classification"] == "CLASS: SYNTHETIC_EXPERIMENT_SIMULATION"\n'
        f'    assert out["best_t_half_hours"] >= out["worst_t_half_hours"]\n'
    )

    # Syntax pre-check via AST
    syntax_errors: List[str] = []
    for label, src in (("module", module_code), ("test", test_code)):
        try:
            ast.parse(src)
        except SyntaxError as exc:
            syntax_errors.append(f"AST syntax error in {label}: {exc}")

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

    all_failures = syntax_errors + ver.failures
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
            f"Tier B synthetic tipping-point benchmark for {archetype_key} "
            f"(cliff_airgap_hour={cliff_airgap_hour}h)."
        ),
        verification_passed=passed,
        failures=all_failures,
    )


def record_tier_b_proposal(proposal: TierBProposal, out_path: Path) -> None:
    """Persist Tier B PR proposal manifest in `data/frontier/pr_proposals.json`."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    existing: List[Dict[str, object]] = []
    if out_path.exists():
        try:
            existing = json.loads(out_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            existing = []
    existing.append(proposal.to_dict())
    out_path.write_text(json.dumps(existing[-20:], indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
