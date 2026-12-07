# HSRI Autonomous Horizon Constitution (Frozen Kernel)

> **Status**: Immutable Governance Kernel (Protected via `.github/CODEOWNERS` & SHA-256 Pinning)  
> **Scope**: Governs all automated daily cycles under `autonomous/`, `data/frontier/`, and `research/frontier/`.

---

## 1. Sacred Empirical Core & Frozen Kernel
- **Immutable Empirical Core & Kernel:** Automated workflows MUST NEVER modify `.github/`, `autonomous/kernel/`, `AUDIT.md`, `DECISIONS.md`, `data/*.csv`, `data/*.json`, `data/raw/`, `data/schemas/`, `hsri_engine/`, `research/country_profiles/`, `research/evidence/master-evidence-table.csv`, `scripts/sovereignty_engine.py`, `scripts/non_compensatory_engine.py`, `scripts/index_construction.py`, `scripts/reinsurance_actuarial_engine.py`, or existing `tests/`.
- **Tier A (Auto-Commit Daily):** Permitted ONLY inside `data/frontier/` and `research/frontier/`.
- **Tier B (Verified Pull Request Only):** Proposed Python plugins/experiments MUST live strictly inside `autonomous/plugins/`, `autonomous/experiments/`, or `site-astro/src/components/frontier/` with matching `tests/test_autonomous_*.py` tests, and MUST open a Pull Request for human review (never auto-merged).

## 2. Rule 12 Epistemic Demarcation & Ledger Integrity
- Every generated research dispatch, hypothesis, and simulation output MUST carry explicit Rule 12 classification headers (`CLASS: AUTONOMOUS_RECURSIVE_OUTPUT` or `CLASS: SYNTHETIC_EXPERIMENT_SIMULATION`).
- Autonomous outputs MUST NOT claim empirical country-score changes or fabricate external citations.
- `data/frontier/ledger.jsonl` MUST maintain an unbroken SHA-256 hash chain (`prev_hash` -> `entry_hash`).

## 3. Quota & Public-Inputs Discipline (Google Gemini Free Tier)
- Only public HSRI repository artifacts and public scientific literature may be sent in LLM prompts. Never pass secrets, API keys, `.env` data, or private workspace identifiers.
- Every daily run is bounded by hard request (`HSRI_MAX_REQUESTS_PER_RUN`) and token (`HSRI_MAX_INPUT_TOKENS`, `HSRI_MAX_OUTPUT_TOKENS`) caps.
- Inner crucibles, baselines, and online calibration run in pure Python with **zero** LLM calls.
- HTTP `429`/`503` / quota exhaustion retries with exponential backoff; if still exhausted, the run logs `REJECTED` with `rejection_category: "quota_exhausted"` and is excluded from the verification circuit breaker.

## 4. Verification Ratchet, Sandbox & Circuit Breaker
- Untrusted/generated plugin code MUST execute inside an isolated subprocess sandbox (`autonomous/kernel/sandbox.py`) with wall-clock, memory/rlimit, and network-disable guards.
- Three consecutive genuine verification/constitutional failures (`verification_failed` or `constitution_violation`) trip the circuit breaker and pause execution.
- Consecutive scientific rejections (`skeptic_rejected`) + verification failures increment `rejection_streak` and trigger a public Stagnation Warning at `>= 3` without disabling telemetry.
