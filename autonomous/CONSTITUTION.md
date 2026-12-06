# HSRI Autonomous Horizon Constitution

> **Status**: Immutable Governance Kernel (Protected via `.github/CODEOWNERS`)  
> **Scope**: Governs all automated daily cycles under `autonomous/`, `data/frontier/`, and `research/frontier/`.

---

## 1. Sacred Core vs. Autonomous Frontier
- **Immutable Empirical Core:** Automated workflows MUST NEVER modify `.github/`, `AUDIT.md`, `DECISIONS.md`, `data/*.csv`, `data/*.json`, `data/raw/`, `data/schemas/`, `hsri_engine/`, `research/country_profiles/`, `research/evidence/master-evidence-table.csv`, `scripts/sovereignty_engine.py`, `scripts/non_compensatory_engine.py`, `scripts/index_construction.py`, `scripts/reinsurance_actuarial_engine.py`, or `tests/`.
- **Tier A (Auto-Commit Daily):** Permitted ONLY inside `data/frontier/` and `research/frontier/`.
- **Tier B (Verified Pull Request Only):** Proposed Python modules or Svelte components under `autonomous/` and `site-astro/src/components/frontier/` MUST open a Pull Request for maintainer review and NEVER auto-merge during burn-in.

## 2. Rule 12 Epistemic Demarcation
- Every generated research dispatch, hypothesis, and simulation output MUST carry explicit Rule 12 classification headers (`CLASS: AUTONOMOUS_RECURSIVE_OUTPUT` or `CLASS: SYNTHETIC_EXPERIMENT_SIMULATION`).
- Autonomous outputs MUST NOT claim empirical country-score changes or fabricate external citations.

## 3. Quota & Public-Inputs Discipline (Google Gemini Free Tier)
- Only public HSRI repository artifacts and public scientific literature may be sent in LLM prompts. Never pass secrets, API keys, `.env` data, or private workspace identifiers.
- Every daily run is bounded by hard request (`HSRI_MAX_REQUESTS_PER_RUN`) and token (`HSRI_MAX_INPUT_TOKENS`, `HSRI_MAX_OUTPUT_TOKENS`) caps.
- Simulation crucibles run in pure Python with **zero** LLM calls.
- HTTP `429` / quota exhaustion retries with exponential backoff; if still exhausted, the run logs `REJECTED` with `rejection_category: "quota_exhausted"` and is excluded from the verification circuit breaker.

## 4. Verification Ratchet & Circuit Breaker
- Nothing commits to `main` unless path guards, diff-size budgets, Rule 12 markers, secret scans, `pytest`, and the `site-astro` build all pass.
- Both accepted and rejected hypotheses are recorded in `data/frontier/ledger.jsonl` for public transparency.
- Three consecutive genuine verification/constitutional failures (`verification_failed` or `constitution_violation`) trip the circuit breaker and pause autonomous execution until human review.
