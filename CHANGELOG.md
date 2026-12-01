# Changelog

All notable changes to the Humanity Superintelligence Readiness Index (HSRI) research repository will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [2.1.0-dev — 148-Country Localized Horizons, 14 Languages & Layman Search Clarity] — 2026-12-01

### Added
- **Unique Signature Cultural/Civic Horizons & 5 Domains Across All 148 Countries (`src/data/country_domains/`, `public/data/country-domains/`, `validate_country_domains.mjs`)**: Authored and validated distinct, cited cultural/civic traditions (`>= 2` verified `https://` sources each) and all 5 localized domains (*Open Problems*, *Everyday Technologies*, *Transformative Powers*, *Culture & Creativity*, *Public Good*) for every studied nation (`148/148`: `39` benchmark + `109` coverage audits = `740` breakthroughs) across all `14` supported languages via lazy client chunks and SSR country sections (`CountryHorizonsSection.astro`).
- **14-Locale SSR Routes, Auto-Geo Arrival & Multilingual SEO (`src/pages/[lang]/`, `src/pages/countries/[id].astro`, `seo.ts`)**: Expanded SSR localized routes and `hreflang` alternates to `14` languages (`EN, ES, AR [RTL], ZH, HI, FR, PT, BN, RU, ID, JA, DE, KO, SW`) with automatic visitor country sky detection on arrival (`COUNTRY_SKIES`) across `148` nations.
- **Public `/research/` Hub & AI Overview Optimization (`src/pages/research.astro`, `public/llms.txt`, `seo.ts`)**: Added `/research/` linking HSRI Research Consortium publications (`/research-updates/`, `/research/decoupling-drill/`, `/monograph/`, `/methodology/`, `/countries/`, `/data/`), published `/llms.txt`, and added Schema.org `FAQPage`, `DataCatalog`, and `CollectionPage` structured data.

### Changed
- **Plain-Language Navigation, Simulator vs. Country Directory Separation & Footer Readability (`src/i18n/*.ts`, `HSRIFooter.svelte`, `countries.astro`, `sandbox.astro`, `CivilizationalSandbox.svelte`)**: Updated navigation, homepage cards, and footer links across all `14` languages to separate the interactive **What-If Shock Simulator** (`/sandbox/`) from read-only **Country Scores & 148 Profiles** (`/countries/`), removed `"Join Friday's recap"` from the Open Science footer column, switched footer links from `'Boldonse'` to readable `Inter` sans with tightened multi-line spacing, and aligned `/data/` license copy strictly to **CC BY-SA 4.0** + `/methodology/` copy to `17` retained non-imputed indicators (`640/663` cells).
- **Mobile 360px Overflow Fixes (`countries/[id].astro`, `methodology.astro`, `data.astro`)**: Fixed horizontal overflow across rated/unrated country hero stat clusters, methodology sidebar navigation links, and data catalog table cards.

## [Unreleased — Phase 2.5 Terminology, Toto & Checkpoint 2.5 Review Fixes] — 2026-11-26

### Changed
- **Status Enum & Build Flag Gating (`wishes.schema.json`, `wishes.json`, `breakthroughCatalog.ts`)**: Replaced mixed status tags strictly with `"draft"` / `"owner_approved"` (all 5 active breakthroughs + 15 dev drafts marked `"draft"`). Gated visual `DRAFT` badges behind `PUBLIC_SHOW_DRAFTS === 'true'` (`npm run build:preview` / `astro dev`, never rendered in production `npm run build`), and gated the 15 newly drafted breakthroughs behind `PUBLIC_SHOW_DEV_BREAKTHROUGHS === 'true'` / `import.meta.env.DEV` so Vite tree-shakes them from production bundles.
- **3-Step Reality Meter (`WishPlayer.svelte`, `wishes.schema.json`, `DECISIONS.md`)**: Replaced numeric `0–100` bar and removed unsupported `Jarvis` `64` metric with a three-step scale (`Imagination` | `Possible soon` | `Real today`), one-line `reason`, cited `source`, and `lastReviewed` date (`observedMetric` gated strictly on `directCapabilityMatch === true`).
- **Terminology Migration & Arabic Wall Fix (`en.ts`, `es.ts`, `ar.ts`)**: Replaced user-facing `wish`/`Kalpa` with `breakthrough`/`Toto`, replaced Arabic `"What the world is asking for"` loose phrasing with plain literal **`تُفتح صفحة «ما الذي يطلبه العالم؟» بعد أول 20 مساهمة مجهولة الهوية.`**, and updated titles/scripts/Privacy/Country/Trail copy while preserving internal IDs and `hr:v1:*` keys.

### Added
- **Pre-Production Drafts & Review Docs (`DRAFT`)**: Drafted all 15 remaining breakthroughs (`wishes.draft15.json`, validated at build time), added native AR/ES review sheets (`reports/TRANSLATION_REVIEW_AR_ES.md`), `reports/PHASE_2_5_MERGE_CHECKLIST.md`, Pilot Episode 1 storyboard (`reports/PILOT_EPISODE_1_STORYBOARD.md`), and Phase 3 backend architecture design (`reports/PHASE_3_DESIGN.md`).
- **Toto Guide Surfaces (`AGENT PROMPT v2` §9)**: Added `TotoIllustration.svelte`, `MeetTotoCard.svelte`, one-time `hr:v1:intro_seen` greeting with `Skip` + `Escape`, beat speech lines/poses, and static `/toto/` route.

## [Unreleased — Phase 2 Wish Player, Readiness Lights & Live ES/AR i18n] — 2026-11-26

### Added
- **Schema-Validated Wish Data (`site-astro/src/data/wishes.schema.json`, `wishes.json`, `scripts/validate_wishes.mjs`)**: Build-time schema & integrity gate validating `atlasRefs` against all 26 `SC-xx` IDs in `asi_scenarios.json`, required honesty notes, Reality Meter citations/`lastReviewed`, closing line parity, and Section 12 banned-jargon rules.
- **Interactive 4-Beat Wish Player (`WishPlayer.svelte`, `WishSceneIllustration.svelte`)**: Playable **Wonder → Wobble → Weight → Way** journey for flagship wishes (*Sanjeevani*, *Jarvis for my life*, *Prove the Riemann Hypothesis*, plus `DRAFT`-marked *Walk into a classic film* and *Fix my river*), animated SVG/CSS scenes with Play/Pause/Replay, transcripts, and `prefers-reduced-motion` static frames.
- **Five Readiness Lights, Trail Card & Shadow Map (`readinessState.ts`, `TrailAndShadowCard.svelte`)**: Local-first (`hr:v1:*`) 0–3 glow lights (`Clarity`, `Foresight`, `Fairness`, `Wisdom`, `Capability`), explicit-selection country link (`x of 5 things in place`), 3-wish shareable PNG/SVG Trail Card export, and 5-wish Shadow Map.
- **Spanish & Arabic Live RTL Localization (`es.ts`, `ar.ts`, `store.ts`, `BaseLayout.astro`)**: Full copy and live `dir="rtl"` language switching in `HSRIFooter.svelte`.

### Changed
- **Phase 1 Layout Weight Trim (forwarded cleanly from `feat/phase-1-story-reframe`)**: Deferred SSR card grids in `FiveDoorsPreview.svelte`, `CountryCatchWidget.svelte`, and extracted `GoDeeperSection.svelte` behind lightweight viewport-matched height shells (`styleLayout` reduced ~33.5%, `totalEls` `616 -> 348`, keeping `a11y: 100` and `CLS: 0`).

## [Unreleased — Phase 1 Story Reframe] — 2026-11-26

### Changed
- **Homepage Reframe (`/` — Story-First Entry)**: Rebuilt `site-astro/src/pages/index.astro` around *"Humanity Readiness: are we ready to receive what we're wishing for?"* with 10 accessible sections (Hero with global coastal skyline switcher & empty-state Readiness Ring, Humanity's Pulse strip, Five Doors preview, Four Moments, Five Lights, `"Can your country catch the gift?"` wired strictly to the 39-nation `country_scores.json` + equal unrated coverage for 109 non-rated/context economies, Pilot teaser, Wish Wall invitation state, `"Why a good wish still needs a good wisher"`, and `"Go deeper"` preserving all research routes and Zenodo DOI).
- **Data Completeness Metric Reconciliation**: Replaced stale hardcoded `84.6% Harmonized` in `HSRIHeader.svelte` (introduced in commit `881a4a1`) with verified **`96.5%`** (`share of retained indicators observed across 39 benchmark countries — 640 / 663 cells in data/normalized_indicators.csv` and `country_scores.json.metadata.avgCoverage`), including a visible one-line definition on `/`.
- **Global i18n + RTL Structure**: Externalized homepage copy into `site-astro/src/i18n/en.ts` with logical CSS and an interactive `dir="rtl"` stub verifier (`#languages`).

### Added
- **`/privacy/` Route (`site-astro/src/pages/privacy.astro`)**: Anonymous, local-first storage policy (`hr:v1:*`) with instant browser inspection, JSON export, and deletion controls.
- **`AUDIT.md` & `DECISIONS.md`**: Phase 0 forensic audit and ratified owner decisions log (`feat/phase-1-story-reframe`).

## [v1.2.0] — 2026-10-12 (Sprint 25: Study 2 Non-Compensatory Aggregation)

### Added
- **Non-Compensatory Mathematical Engine** (`scripts/non_compensatory_engine.py`): Implemented four OECD/JRC aggregation families:
  - Compensatory Linear Weighted Baseline ($H_{\text{lin}} = \sum 0.25 \cdot P_k$)
  - Non-Compensatory Geometric Mean ($H_{\text{geo}} = \prod (P_k + 0.01)^{0.25} - 0.01$)
  - Leontief Minimum Floor / Weakest-Link ($H_{\text{leo}} = (\min P_k)^{0.5} \cdot H_{\text{lin}}^{0.5}$)
  - Choquet Integral with 2-Additive Capacity ($H_{\text{choq}}$) modeling infrastructure exposure traps and discernment synergy.
- **Vulnerability Diagnostics**:
  - Vulnerability Index $V_n = H_{\text{lin}} - H_{\text{geo}}$ and Floor Fragility $F_n = H_{\text{lin}} - H_{\text{leo}}$.
  - High-Compute Vulnerability Trap detection, identifying nations where world-class compute masks acute cognitive or governance collapse.
- **Dataset Generation**: Published `data/hsri_variants.csv` and exported synced JSON payloads to `site-astro`.
- **Econometric Test Suite** (`tests/test_aggregation.py`): 18 comprehensive tests covering scale invariance, monotonicity, zero-floor collapse, AM-GM inequalities, and Rule 3 NaN governance (expanded test suite to **135/135 tests green**).
- **JRC Step 7 Sensitivity Audit** (`research/aggregation-audit/audit_v1.2.md`): $B=1,000$ Dirichlet Monte Carlo weight resampling confirming robust Kendall concordance ($W \ge 0.982$) and identifying extreme bottleneck shifts in Hong Kong (Rank drop -12, $V_n = 0.134$) and the United States (Rank drop -3) vs. resilient balance in Germany (+5) and Austria (+5).
- **Web Portal Interactive Explorer**: Built interactive Aggregation Mode Toggle in `CountryList.svelte` on `humanreadinessindex.org`, with dynamic rank delta badges, trap filters, and methodology disclosures.

## [v0.3.0-dev] — In Progress

### Added
- EXP-01: Fluent Hallucination Detection (Legal) — 3 validated stimuli
- EXP-02: Fluent Hallucination Detection (Medical) — 3 validated stimuli
- Synthetic cohort pilot framework (Lane 6 pre-deployment validation)
- Multi-model divergence log surfaced on /data/ with download
- Research Updates feed: 2 weekly digests live
- v0.2.0 git tag and release notes

### Governance
- TOPIC-003 in human arbitration (2+ sprints)
- TOPIC-004 queued pending TOPIC-003 resolution
- EXP-01 and EXP-02 under IRB gate (not yet deployed to human participants)
- 54/54 unit tests passing

## [v0.2.0] — 2026-09-27
### Added
- **Lane 2 Pipeline Sentinel** (`scripts/pipeline_sentinel.py`): Monthly automated health checks across all 7 institutional data fetchers with anomaly detection, missingness audit, and imputation sensitivity analysis.
- **Lane 1 Literature Sentinel** (`scripts/literature_sentinel.py`): Weekly automated scans of Semantic Scholar and OpenAlex for empirical papers relevant to HSRI construct pillars. Outputs structured JSONL log and markdown digest.
- **Evidence Reconciler** (`scripts/evidence_reconciler.py`): Connects literature log to master evidence table, flagging claims that may need review or upgrade.
- **Multi-Model Ensemble Runner** (`scripts/run_ensemble_debate.py`): Framework for executing adversarial methodology debates across multiple LLM families. Divergence log formalized as a citable dataset (CC BY 4.0).
- **Open Data Layer**: All three core datasets publicly downloadable at `/downloads/`. Schema documented in `data-dictionary.md`.
- **CI Post-Deploy Smoke Test**: Authoritative deployment verification built into `deploy.yml`. Agent self-verification is supplementary only.
- **SGP Band Sensitivity Documentation**: Singapore's EMLI missingness and Band A→B imputation sensitivity (Δ 2.93 pts) documented in methodology docs and live country profile.
- **GitHub Actions Workflows**: `ingestion-health.yml` (monthly) and `literature-sentinel.yml` (weekly) running in production.
### Fixed
- Footer navigation links corrected for GitHub Pages base URL (`/hsri-research/`).
- Leaderboard pagination label fixed: "Showing 10 of 39 countries" (was "10 of 10"). Root cause: Svelte client-side hydration overwriting SSR prop with local slice length.
- CHANGELOG pillar count corrected from 5 to 4 across documentation.
### Governance
- 37/37 unit tests passing across 6 test modules.
- All lane integration gates tested (Lane 1→3 handoff, Lane 2 HOLD-RELEASE block, concordance threshold gate).
- No autonomous merge permissions added at any lane.

### Deployment Postmortem (Sprints 1–4)
GitHub Pages was configured to serve from the raw `main` branch rather
than from the Actions workflow artifact. This caused the compiled `dist/`
output to be ignored in favor of raw source files. The smoke test was
checking the workflow artifact rather than the public-facing URL,
producing false PASS results for three consecutive sprints. Fixed by
switching Pages source to "GitHub Actions" in repository settings and
hardening the smoke test to use regex matching with explicit cache-bypass
headers against the canonical public URL.

## [v0.2.2] — 2026-09-23: Real Raw Data Ingestion Engine & Empirical Completeness Architecture

### Added
- **Modular Data Ingestion Engine (`scripts/ingestion/`):**
  - Created `base_fetcher.py` defining standardized fetch/extract/validate contracts.
  - Implemented `fetch_world_bank.py` for Worldwide Governance Indicators (`DEC_AGY_001`) and Digital Adoption (`ENAB_004`).
  - Implemented `fetch_vdem.py` for Varieties of Democracy liberal democracy index (`DEC_AGY_002`).
  - Implemented `fetch_oecd_pisa.py` for PISA 2022 Digital Reading (`AI_LIT_002`) and Fact vs. Opinion (`META_COG_001`).
  - Implemented `fetch_unesco.py` for Tertiary STEM Enrollment (`AI_LIT_004`).
  - Implemented `fetch_itu.py` for ITU Development Index (`ENAB_003`) and Digital Skills (`AI_LIT_005`).
  - Implemented `fetch_imf.py` for IMF AI Preparedness Index (`ENAB_002`).
  - Implemented `fetch_oxford_ai.py` for Oxford Insights Government AI Readiness Index (`ENAB_001`).
  - Established `data/raw/` repository archive directory with licensing and provenance standards.
- **Automated Data Quality & Regression Suite (`tests/test_ingestion.py`):**
  - Added 11 automated test specifications verifying missingness preservation, normalized score boundaries in $[0, 1]$, pillar score integrity, and web export synchronization.
- **Empirical Missingness Harmonization:**
  - Implemented `scripts/ingestion/harmonize_observations.py` generating `data/raw_observations_harmonized.csv` (780 records).
  - Preserved authentic missing values (`NaN`) across geographic and sample limits: non-European economies missing EMLI (`META_COG_002`), unsurveyed economies in KPMG AI Trust (`CAL_TRUST_001`), and non-participating nations in Reuters DNR (`META_COG_003`) and PIAAC (`AI_LIT_001`).
  - Generated `research/empirical_coverage_summary.md` detailing country-by-country completeness across all 17 Retained indicators (96.5% overall completeness).
- **Documentation Synchronization:**
  - Updated `docs/12-index-construction-methodology.md` with Section 4 covering the 60% empirical threshold rule and proportional weight re-scaling.

### Changed
- **Pillar Calculation & Proportional Re-scaling:**
  - Updated `scripts/data_normalization.py` to preserve NaNs during z-score, min-max, and rank scaling.
  - Updated `scripts/index_construction.py` to compute genuine mathematical coverage per pillar and overall index score based on observed indicators ($\ge 60\%$ threshold).
  - Stored authentic empirical coverage fractions in `final_country_scores.csv` and `pillar_scores.csv`.
- **Site Presentation of Provenance:**
  - Country profiles (`countries/[id].astro`) now display observed raw values and exact status (`Observed` vs `Missing` with reasons).
  - Global header (`HSRIHeader.svelte`) displays overall data completeness (96.5% Harmonized).
  - Data portal (`data.astro`) now provides direct public download of `raw_observations_harmonized.csv`.

## [v0.2.1] — 2026-09-22: Benchmark Integrity, Coverage Audit & Epistemic Humility Remediation

### Changed
- **Fabricated Coverage Relabeled to Unverified:**
  - Audited all 30 indicators in `data/indicators.csv` against repository contents (`remediation/01-coverage-audit.md`).
  - Disclosed that primary microdata observation extracts are absent from the repository; survey-based indicators (e.g. KPMG Trust, Ipsos AI Monitor, Reuters DNR) cannot cover all 39 countries simultaneously.
  - Replaced fabricated `coverage = 1.0` (100%) claims across `final_country_scores.csv`, `pillar_scores.csv`, and all UI components with explicit `"Unverified"` and `"Data Completeness Unverified"` disclaimers.
  - Added an indicator-by-indicator empirical provenance table to every individual country profile page (`countries/[id].astro`).
- **Country Scope & Denominators Reconciled:**
  - Forensically reconstructed the conflicting denominators: 195 (globally recognized nations), 86 (unrated evaluated nations with insufficient data), 59 (partial/context nations in source matrices), and 39 (retained high-income/OECD benchmark cohort) (`remediation/02-scope-decision.md`).
  - Resolved homepage banner error that previously displayed "Countries Rated 86/195" to truthfully state "39 of 195 Rated (86 Unrated)".
  - Added explicit geographic composition warnings across the homepage, countries directory, and data explorer disclosing that all 39 scored countries are high-income/OECD economies and that Sub-Saharan Africa, South Asia, Southeast Asia, and Latin America are unrated due to data availability constraints.
- **False Precision Eliminated:**
  - Truncated 16-decimal floating-point numbers across the analytical pipeline (`scripts/index_construction.py`, `scripts/exposure_modeling.py`, `scripts/export_web_data.py`), CSV outputs, and JSON bundles to 2 decimal places for 0–100 scale scores and 4 decimal places for 0–1 normalized weights/shares.
- **Dead Links & False Citations Removed:**
  - Removed three placeholder research publications linking to dead `#` anchors on the Data page (`data.astro`).
  - Added explicit disclosure: *"No peer-reviewed publications use this dataset yet."*
  - Replaced dead `#` anchor for documentation with a working route to `/methodology` and replaced contact anchor with a direct link to GitHub Issues.
  - Removed unsupported claim of "BRICS+" coverage.
- **Sweep Findings & Statistical Humility:**
  - Relabeled methodology tab from "Scale Validation (α > 0.90)" to "Diagnostics (Exploratory α)" and replaced hardcoded mock values with true calculated pipeline metrics (`remediation/03-sweep-findings.md`).
  - Added prominent caveats that high Cronbach's alpha values reflect systemic collinearity across wealthy OECD nations rather than psychometric scale validation.
  - Removed deterministic `±2 years` timeline confidence interval from `TimelinePreview.svelte`, relabeling it as an exploratory projection with formal uncertainty quantification pending.
  - Disclosed stylized proxy assumptions in occupational exposure and labor vulnerability simulation models.
- **Empirical Evidence Tracking:**
  - Updated `research/evidence/master-evidence-table.csv` and `evidence/master-evidence-table.csv` with 4 new entries cataloging claims regarding coverage status, scale validation, sample composition, and projection intervals.

## [v0.2.0] — 2026-09-20: Analytical Pipeline, Static Web Portal & Repository Modernization

### Added
- **Full Analytical Pipeline (Phases 0–6):**
  - Harmonized empirical indicator datasets across 39 economies (`data/`).
  - Implemented 4-pillar mathematical index construction with min-max normalization, PCA robustness checks, and scenario cross-point modeling.
  - Generated comprehensive country profiles, SWOT matrices, and narrative evaluations for 39 economies (`research/country_profiles/`, `research/integrated_narratives/`).
  - Added scenario crossing year projections and labor market vulnerability assessments.
- **Production Interactive Web Portal (`site-astro/`):**
  - Built static web application using Astro 7 and Svelte 5 (45 statically generated pages).
  - Implemented interactive country profile pages with SVG radar charts, readiness-exposure gap gauges, and SWOT matrices.
  - Built interactive Head-to-Head Comparison matrix comparing countries across all 4 pillars.
  - Created dynamic Weight Calculator allowing custom pillar weight recalculation on the fly.
  - Integrated full methodology explorer, construct audit, and interactive simulator.
- **Automated Verification & Tests:**
  - Added unit test suite for multi-agent evidence review pipeline (`tests/test_agents.py`).
  - Verified 100% mathematical consistency across pipeline scripts and web data exports.

### Changed
- **Professional Repository Restructuring:**
  - Consolidated scattered research outputs (`country_profiles/`, `integrated_narratives/`, `evidence/`, `not_rated_scenarios/`, `outreach/`) into unified `research/` directory.
  - Relocated agent memory, scan logs, and divergence logs into `hsri_agents/logs/`.
  - Cleaned repository root to standard professional layout (10 directories, 9 standard files).
  - Updated all 16 pipeline scripts and configuration modules to reference new standardized paths.

## v0.1.0-draft — Initial scaffold from merged research report

- Initial public research repository scaffold and static documentation website using MkDocs with Material theme.
- Restructured research synthesis into a 9-page evidence-tiered format across `docs/`.
- Implemented five-tier inline evidence taxonomy with colored badges and explicit `[UNVERIFIED — NEEDS SOURCE]` tags.
- Compiled `evidence/master-evidence-table.csv` auditing 40 distinct empirical claims against verifiable peer-reviewed sources.
- Established repository governance, ethical risk safeguards, CC-BY 4.0 licensing, and Contributor Covenant v2.1 code of conduct.
- Configured automated GitHub Actions deployment workflow for GitHub Pages.
