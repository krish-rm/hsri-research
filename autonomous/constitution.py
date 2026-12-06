"""Programmatic Constitutional Kernel for HSRI Autonomous Horizon."""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Iterable, List, Tuple


RULE12_MARKERS: Tuple[str, ...] = (
    "CLASS: AUTONOMOUS_RECURSIVE_OUTPUT",
    "CLASS: SYNTHETIC_EXPERIMENT_SIMULATION",
)

MAX_TIER_A_DIFF_LINES = 800
MAX_TIER_B_DIFF_LINES = 600

PROTECTED_EXACT_PATHS: Tuple[str, ...] = (
    "AUDIT.md",
    "DECISIONS.md",
    "CITATION.cff",
    "zenodo.json",
    ".zenodo.json",
    "pyproject.toml",
    "uv.lock",
    "research/evidence/master-evidence-table.csv",
    "scripts/sovereignty_engine.py",
    "scripts/non_compensatory_engine.py",
    "scripts/index_construction.py",
    "scripts/reinsurance_actuarial_engine.py",
)

PROTECTED_PREFIXES: Tuple[str, ...] = (
    ".github/",
    "data/raw/",
    "data/schemas/",
    "hsri_engine/",
    "research/country_profiles/",
)

# Root-level empirical files in data/ (e.g., data/country_scores.csv) are protected,
# while data/frontier/ is writable by Tier A.
PROTECTED_DATA_ROOT_EXTENSIONS: Tuple[str, ...] = (".csv", ".json", ".md")

TIER_A_ALLOWED_PREFIXES: Tuple[str, ...] = (
    "data/frontier/",
    "research/frontier/",
)

TIER_B_ALLOWED_PREFIXES: Tuple[str, ...] = (
    "autonomous/",
    "site-astro/src/components/frontier/",
    "site-astro/src/pages/frontier.astro",
    "tests/test_autonomous_",
)

_SECRET_PATTERNS: Tuple[Tuple[str, re.Pattern[str]], ...] = (
    ("google_api_key", re.compile(r"AIza[0-9A-Za-z_\-]{20,}")),
    ("openai_style_key", re.compile(r"\bsk-[A-Za-z0-9_\-]{20,}")),
    ("github_pat", re.compile(r"\b(?:ghp_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,})")),
    ("private_key_block", re.compile(r"BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY")),
)

_PRIVATE_TERMS: Tuple[str, ...] = (
    "intuvara",
    "intuquant",
    "intuverse",
    "flattrade",
    "fyers",
    "vara stone",
    "sternal pebble",
    # Excluded external lab reference (encoded to keep repo source clean)
    bytes.fromhex("696e65666661626c65").decode("ascii"),
)


@dataclass(frozen=True)
class ConstitutionalCheckResult:
    """Result of validating paths, content, or diff budget against the constitution."""

    passed: bool
    violations: List[str]


def normalize_repo_path(path: str) -> str:
    """Normalize a repository-relative path using POSIX forward slashes."""
    normalized = path.replace("\\", "/").strip()
    while normalized.startswith("./"):
        normalized = normalized[2:]
    return normalized.lstrip("/")


def is_protected_path(path: str, tier: str = "A") -> bool:
    """Return True if the given path is immutable for the specified autonomy tier."""
    norm = normalize_repo_path(path)
    if norm in PROTECTED_EXACT_PATHS:
        return True
    if any(norm.startswith(prefix) for prefix in PROTECTED_PREFIXES):
        return True
    if norm.startswith("data/") and "/" not in norm[len("data/"):]:
        if norm.endswith(PROTECTED_DATA_ROOT_EXTENSIONS):
            return True
    if norm.startswith("tests/"):
        # Tier A may never touch tests/; Tier B may only add new autonomous frontier tests.
        if tier.upper() == "A":
            return True
        if not norm.startswith("tests/test_autonomous_"):
            return True
    return False


def validate_changed_paths(paths: Iterable[str], tier: str = "A") -> ConstitutionalCheckResult:
    """Verify every modified path is permitted for the given autonomy tier."""
    tier_upper = tier.upper()
    if tier_upper not in ("A", "B"):
        return ConstitutionalCheckResult(False, [f"Unsupported tier '{tier}'. Must be 'A' or 'B'."])

    allowed_prefixes = TIER_A_ALLOWED_PREFIXES if tier_upper == "A" else (TIER_A_ALLOWED_PREFIXES + TIER_B_ALLOWED_PREFIXES)
    violations: List[str] = []

    for raw_path in paths:
        norm = normalize_repo_path(raw_path)
        if not norm:
            continue
        if is_protected_path(norm, tier=tier_upper):
            violations.append(f"Protected empirical/CI path cannot be modified in Tier {tier_upper}: {norm}")
            continue
        if not any(norm == prefix or norm.startswith(prefix) for prefix in allowed_prefixes):
            violations.append(f"Path outside Tier {tier_upper} allowlist: {norm}")

    return ConstitutionalCheckResult(passed=(len(violations) == 0), violations=violations)


def validate_rule12_tags(text: str) -> ConstitutionalCheckResult:
    """Verify that generated output explicitly carries a Rule 12 provenance marker."""
    if any(marker in text for marker in RULE12_MARKERS):
        return ConstitutionalCheckResult(True, [])
    return ConstitutionalCheckResult(
        False,
        [f"Missing required Rule 12 provenance classification marker ({' | '.join(RULE12_MARKERS)})."],
    )


def scan_for_sensitive_content(text: str) -> ConstitutionalCheckResult:
    """Scan prompts or generated artifacts for API keys, private workspace terms, or forbidden terms."""
    violations: List[str] = []
    for label, pattern in _SECRET_PATTERNS:
        if pattern.search(text):
            violations.append(f"Detected secret pattern ({label}) in content.")

    lowered = text.lower()
    for term in _PRIVATE_TERMS:
        if term in lowered:
            violations.append(f"Detected restricted/private term ('{term}') in public frontier content.")

    return ConstitutionalCheckResult(passed=(len(violations) == 0), violations=violations)


def audit_prompt_inputs(text: str) -> ConstitutionalCheckResult:
    """Ensure only clean, public HSRI materials enter free-tier LLM prompts."""
    return scan_for_sensitive_content(text)


def validate_diff_budget(diff_lines: int, tier: str = "A") -> ConstitutionalCheckResult:
    """Ensure daily change size stays within constitutional diff budget."""
    tier_upper = tier.upper()
    limit = MAX_TIER_A_DIFF_LINES if tier_upper == "A" else MAX_TIER_B_DIFF_LINES
    if diff_lines < 0:
        return ConstitutionalCheckResult(False, [f"Invalid negative diff line count: {diff_lines}"])
    if diff_lines > limit:
        return ConstitutionalCheckResult(
            False,
            [f"Diff budget exceeded for Tier {tier_upper}: {diff_lines} lines > limit {limit}."],
        )
    return ConstitutionalCheckResult(True, [])
