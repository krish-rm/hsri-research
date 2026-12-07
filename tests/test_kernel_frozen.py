"""Frozen Kernel Integrity Guard — verifies SHA-256 pins and live ledger hash chain."""

from __future__ import annotations

import hashlib
from pathlib import Path

from autonomous.kernel.memory import LEDGER_PATH, load_ledger, verify_ledger_chain


REPO_ROOT = Path(__file__).resolve().parent.parent

PINNED_KERNEL_SHA256 = {
    "autonomous/kernel/__init__.py": "cd3fc6fc957b9a5cd66996c2834a22fb7016a9450485a9c418d72474e6d824e8",
    "autonomous/kernel/CONSTITUTION.md": "075e1f98bcbef9b6b9d06e27d11ab4dd642a1551077964cc0b3ccb4e3a180e2e",
    "autonomous/kernel/constitution.py": "d9c2bb9b9144631c1b81ad4947744ec384747b0adb7b0bda9f84c9ec51089c84",
    "autonomous/kernel/memory.py": "646516e28a8b244cb3858e6dfabb2956ed98a8de39b1cb62b5adbf495f424f31",
    "autonomous/kernel/quota.py": "edafa62a3d55a01e51e9bd9be9246173780d4b3180740055b57b652077b15d2f",
    "autonomous/kernel/sandbox.py": "fc9b0c2c49e47a69471cacf317ae2b81017af93391d9ec2dd1a1505775004996",
    "autonomous/kernel/verifier.py": "84bd24acd47a1e7eadd765ddd43ca6d7a2028a649bf5f4ccc4d7ea88cf1cdc73",
}


def _normalized_sha256(path: Path) -> str:
    raw = path.read_bytes().replace(b"\r\n", b"\n")
    return hashlib.sha256(raw).hexdigest()


def test_frozen_kernel_hashes_match_pins():
    for rel_path, expected_digest in PINNED_KERNEL_SHA256.items():
        target = REPO_ROOT / rel_path
        assert target.exists(), f"Missing frozen kernel file: {rel_path}"
        actual = _normalized_sha256(target)
        assert actual == expected_digest, (
            f"Frozen kernel file modified without maintainer pin update: {rel_path} "
            f"(expected {expected_digest}, got {actual})"
        )


def test_live_frontier_ledger_hash_chain_is_intact():
    records = load_ledger(LEDGER_PATH)
    valid, errors = verify_ledger_chain(records)
    assert valid, f"Live frontier ledger hash-chain broken: {errors}"
