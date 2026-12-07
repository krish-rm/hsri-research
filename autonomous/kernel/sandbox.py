"""Isolated Subprocess Sandbox with Resource Limits & Network Lockout (Frozen Kernel)."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, Optional

from autonomous.kernel.memory import REPO_ROOT


@dataclass(frozen=True)
class SandboxResult:
    """Result of executing untrusted/generated Python code inside an isolated subprocess."""

    passed: bool
    returncode: int
    stdout: str
    stderr: str
    timed_out: bool = False
    parsed_json: Optional[Dict[str, Any]] = None


def _build_minimal_env(repo_root: Path) -> Dict[str, str]:
    """Construct minimal environment stripping all API keys and secrets."""
    env: Dict[str, str] = {
        "PYTHONPATH": str(repo_root),
        "PYTHONNOUSERSITE": "1",
        "PYTHONDONTWRITEBYTECODE": "1",
    }
    for key in ("PATH", "SYSTEMROOT", "WINDIR", "COMSPEC", "PATHEXT", "TEMP", "TMP"):
        val = os.environ.get(key)
        if val:
            env[key] = val
    return env


def run_in_sandbox(
    script_body: str,
    timeout_seconds: int = 15,
    memory_mb: int = 512,
    cpu_seconds: int = 10,
    repo_root: Path = REPO_ROOT,
) -> SandboxResult:
    """
    Execute Python script body inside a fresh isolated subprocess with:
    - Stripped environment (zero API keys/secrets)
    - Network socket lockout
    - POSIX resource limits (`RLIMIT_CPU`, `RLIMIT_AS`, `RLIMIT_NOFILE`) when on Linux/macOS
    - Hard wall-clock timeout kill on all platforms
    """
    wrapper = f"""
import json, socket, sys

def _deny_network(*args, **kwargs):
    raise PermissionError("Network access is disabled inside HSRI sandbox.")

socket.socket = _deny_network
socket.create_connection = _deny_network

try:
    import resource
    mem_bytes = {int(memory_mb)} * 1024 * 1024
    resource.setrlimit(resource.RLIMIT_CPU, ({int(cpu_seconds)}, {int(cpu_seconds)}))
    try:
        resource.setrlimit(resource.RLIMIT_AS, (mem_bytes, mem_bytes))
    except (ValueError, OSError):
        pass
    try:
        resource.setrlimit(resource.RLIMIT_NOFILE, (64, 64))
    except (ValueError, OSError):
        pass
except ImportError:
    pass

{script_body}
"""
    with tempfile.TemporaryDirectory(prefix="hsri_sandbox_") as tmp_dir:
        runner_path = Path(tmp_dir) / "sandbox_task.py"
        runner_path.write_text(wrapper, encoding="utf-8")

        try:
            proc = subprocess.run(
                [sys.executable, str(runner_path)],
                cwd=tmp_dir,
                env=_build_minimal_env(repo_root),
                capture_output=True,
                text=True,
                timeout=timeout_seconds,
                check=False,
            )
        except subprocess.TimeoutExpired as exc:
            return SandboxResult(
                passed=False,
                returncode=-1,
                stdout=(exc.stdout or "") if isinstance(exc.stdout, str) else "",
                stderr=f"Sandbox wall-clock timeout ({timeout_seconds}s) exceeded.",
                timed_out=True,
            )

        parsed: Optional[Dict[str, Any]] = None
        if proc.returncode == 0 and proc.stdout.strip():
            last_line = proc.stdout.strip().splitlines()[-1]
            try:
                candidate = json.loads(last_line)
                if isinstance(candidate, dict):
                    parsed = candidate
            except json.JSONDecodeError:
                pass

        return SandboxResult(
            passed=(proc.returncode == 0),
            returncode=proc.returncode,
            stdout=proc.stdout,
            stderr=proc.stderr,
            timed_out=False,
            parsed_json=parsed,
        )
