"""Verification Ratchet Gate for HSRI Autonomous Horizon (Frozen Kernel)."""

from __future__ import annotations

import os
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, Iterable, List

from autonomous.kernel.constitution import (
    scan_for_sensitive_content,
    validate_changed_paths,
    validate_diff_budget,
    validate_rule12_tags,
)
from autonomous.kernel.memory import REPO_ROOT


@dataclass
class VerificationResult:
    """Outcome of running constitutional, test, and build gates."""

    passed: bool
    checks: Dict[str, bool] = field(default_factory=dict)
    failures: List[str] = field(default_factory=list)
    rejection_category: str = "none"  # none | constitution_violation | verification_failed


def _run_subprocess(cmd: List[str], cwd: Path, timeout_seconds: int = 300) -> subprocess.CompletedProcess[str]:
    """Run a verification subprocess capturing stdout/stderr cleanly."""
    return subprocess.run(
        cmd,
        cwd=str(cwd),
        capture_output=True,
        text=True,
        timeout=timeout_seconds,
        check=False,
    )


def verify_cycle(
    changed_paths: Iterable[str],
    generated_texts: Dict[str, str],
    tier: str = "A",
    diff_lines: int = 0,
    run_pytest: bool = False,
    run_astro_build: bool = False,
    repo_root: Path = REPO_ROOT,
) -> VerificationResult:
    """Execute constitutional checks and optional test/build gates."""
    checks: Dict[str, bool] = {}
    failures: List[str] = []
    has_constitution_failure = False
    has_runtime_failure = False

    # 1. Constitutional path guard
    path_res = validate_changed_paths(changed_paths, tier=tier)
    checks["paths_valid"] = path_res.passed
    if not path_res.passed:
        has_constitution_failure = True
        failures.extend(path_res.violations)

    # 2. Diff size budget
    diff_res = validate_diff_budget(diff_lines, tier=tier)
    checks["diff_budget_valid"] = diff_res.passed
    if not diff_res.passed:
        has_constitution_failure = True
        failures.extend(diff_res.violations)

    # 3. Rule 12 provenance & secret/private-term scan
    rule12_ok = True
    sensitivity_ok = True
    for label, content in generated_texts.items():
        r12 = validate_rule12_tags(content)
        if not r12.passed:
            rule12_ok = False
            has_constitution_failure = True
            failures.extend(f"[{label}] {msg}" for msg in r12.violations)

        sens = scan_for_sensitive_content(content)
        if not sens.passed:
            sensitivity_ok = False
            has_constitution_failure = True
            failures.extend(f"[{label}] {msg}" for msg in sens.violations)

    checks["rule12_tags_valid"] = rule12_ok
    checks["sensitive_content_clean"] = sensitivity_ok

    # 4. Optional pytest verification
    if run_pytest:
        proc = _run_subprocess([sys.executable, "-m", "pytest", "-q"], cwd=repo_root)
        pytest_ok = proc.returncode == 0
        checks["pytest_passed"] = pytest_ok
        if not pytest_ok:
            has_runtime_failure = True
            tail = (proc.stdout + "\n" + proc.stderr).strip()[-500:]
            failures.append(f"pytest failed (exit {proc.returncode}): {tail}")

    # 5. Optional Astro build verification
    if run_astro_build:
        npm_cmd = "npm.cmd" if os.name == "nt" else "npm"
        astro_dir = repo_root / "site-astro"
        proc = _run_subprocess([npm_cmd, "run", "build"], cwd=astro_dir)
        astro_ok = proc.returncode == 0
        checks["astro_build_passed"] = astro_ok
        if not astro_ok:
            has_runtime_failure = True
            tail = (proc.stdout + "\n" + proc.stderr).strip()[-500:]
            failures.append(f"Astro build failed (exit {proc.returncode}): {tail}")

    passed = len(failures) == 0
    if passed:
        category = "none"
    elif has_constitution_failure:
        category = "constitution_violation"
    elif has_runtime_failure:
        category = "verification_failed"
    else:
        category = "verification_failed"

    return VerificationResult(
        passed=passed,
        checks=checks,
        failures=failures,
        rejection_category=category,
    )
