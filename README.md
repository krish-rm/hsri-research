# Humanity Superintelligence Readiness Index (HSRI) 2.0
### Measuring Whether Societies Can Verify Facts, Govern Fast AI, and Run Essential Systems Offline

A public, open-science benchmark, multi-language interactive web platform, and reproducible modeling codebase hosted at **[Humanity Readiness](https://humanityreadiness.org/)** (`humanityreadiness.org`). HSRI investigates whether individuals, public institutions, and nations can keep critical services running, spot machine errors or synthetic deception, and maintain accountable human oversight as autonomous AI systems scale.

[![Status: v2.0.0 Sovereign Sentinel](https://img.shields.io/badge/Status-v2.0.0%20Release-blue.svg)](https://github.com/krish-rm/hsri-research)
[![Coverage: 148 Countries](https://img.shields.io/badge/Countries-148%20Studied%20(39%20Scored)-teal.svg)](https://humanityreadiness.org/countries/)
[![Tests: 270 Passed](https://img.shields.io/badge/Tests-270%20Passed-brightgreen.svg)](tests/)
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.23441742.svg)](https://doi.org/10.5281/zenodo.23441742)
[![License: CC BY-SA 4.0](https://img.shields.io/badge/License-CC%20BY--SA%204.0-lightgrey.svg)](https://creativecommons.org/licenses/by-sa/4.0/)

---

## Plain-Language Overview

Most AI rankings only measure how fast a country buys chips or deploys software tools. **HSRI focuses on societal readiness and real-world resilience across 148 countries in 14 languages**:

- **39 Rated Benchmark Nations:** Scored across **17 directly observed public indicators** (`640` of `663` cells observed, **`96.5%` completeness**, **zero imputation** of missing surveys) grouped into four equal pillars (**25% each**):
  1. **AI Literacy** — technical education, STEM fluency, and digital skills.
  2. **Critical Discernment** — fact-checking habits, media literacy, and synthetic-content resilience.
  3. **Institutional Governance** — rule of law, democratic oversight, accountability, and enacted AI safeguards.
  4. **Digital & Offline Infrastructure** — broadband/grid reliability, cryptographic infrastructure, and offline fallback buffers.
- **109 Empirical Coverage-Audit Nations:** Documented transparently with observed vs. missing survey coverage and **never assigned invented scores or ranks**.
- **740 Country-Localized Cultural & Civic Horizons (`148 × 5`):** Every one of all `148` studied nations has its own non-duplicated civic/cultural tradition and tailored breakthroughs across **5 everyday life domains** (*Open Problems*, *Everyday Technologies*, *Transformative Powers*, *Culture & Creativity*, *Public Good*), lazily loaded on `/` and statically rendered for SEO at `/countries/<iso>/`.

> **Non-Compensatory Readiness Policy:** High compute spending cannot paper over broken public governance or missing offline fallbacks. Under HSRI 2.0's **Leontief Minimum Floor ($\beta = 0.50$)**, a weak pillar constrains overall readiness rather than averaging away fragile dependencies.

---

## Live Web Portal Directory (`191` Static Pages · `14` Languages)

Live site: **[Humanity Readiness](https://humanityreadiness.org/)** (`https://humanityreadiness.org/`, available in `EN, ES, AR [RTL], ZH, HI, FR, PT, BN, RU, ID, JA, DE, KO, SW`; machine-readable guide at [`llms.txt`](https://humanityreadiness.org/llms.txt))

| Surface | URL | What Visitors Do There |
|---|---|---|
| **Home & 5-Domain Country Explorer** | [`/`](https://humanityreadiness.org/) | Select any of `148` countries and switch between `5` everyday life domains & `14` languages. |
| **Country Scores & 148 Profiles** | [`/countries/`](https://humanityreadiness.org/countries/) | Look up **baseline scores** (no shocks applied) on the 3D Globe or table (`39` rated), plus open all `148` country audit & tradition pages (`/countries/<iso>/`). |
| **What-If Shock Simulator** | [`/sandbox/`](https://humanityreadiness.org/sandbox/) | Run **interactive crisis shocks** (foreign cloud cut-off, white-collar displacement, runaway automation, millisecond defense) hour-by-hour (`1h` to `1,440h`). |
| **Live AI Pace Tracker (Seismograph)** | [`/seismograph/`](https://humanityreadiness.org/seismograph/) | Track how fast autonomous AI activity is outpacing human oversight (`2023–2026`) across `14` observable precursor signals. |
| **26 AI Future Scenarios** | [`/scenarios/`](https://humanityreadiness.org/scenarios/) | Browse `26` canonical transition scenarios (`SC-01`..`SC-26`) synthesized from `2004–2024` literature. |
| **How Readiness Is Measured** | [`/methodology/`](https://humanityreadiness.org/methodology/) | Inspect scoring rules, non-imputation retention policy, Cronbach/PCA diagnostics, and limitations. |
| **Open Science Data & CSVs** | [`/data/`](https://humanityreadiness.org/data/) | Download reproducible CSV spreadsheets, column schemas, and evaluation divergence logs under **CC BY-SA 4.0**. |
| **HSRI Research Hub** | [`/research/`](https://humanityreadiness.org/research/) | Navigate weekly literature digests ([`/research-updates/`](https://humanityreadiness.org/research-updates/)), offline grid/cloud cut-off drills ([`/research/decoupling-drill/`](https://humanityreadiness.org/research/decoupling-drill/)), and preprints. |
| **Full Flagship Research Paper** | [`/monograph/`](https://humanityreadiness.org/monograph/) | Read the complete 35-minute monograph (`DOI 10.5281/zenodo.23441742`). |
| **World Cultural Traditions** | [`/traditions/`](https://humanityreadiness.org/traditions/) | Explore living and historical civic practices mapped to modern resilience safeguards. |
| **Experiments & Actuarial Risk** | [`/experiments/`](https://humanityreadiness.org/experiments/), [`/reinsurance/`](https://humanityreadiness.org/reinsurance/) | Behavioral verification paradigms (`EXP-01`..`EXP-09`) and Solvency II / NAIC RBC decoupling risk pricing. |

---

## Core Scientific & Engineering Components

1. **Non-Imputed Cross-National Benchmark (`scripts/`, `data/`):** From an initial `20`-indicator source pool (`780` raw source cells), strict non-imputation rules retain **`17` empirical indicators across `39` benchmark nations (`640 / 663` cells observed, `96.5%` completeness)** paired with `109` coverage-audit profiles (`148` studied countries total).
2. **Dual-Layer Sovereignty Engine (HSRI 2.0):** Separates Layer 1 *Adoption Baseline* from Layer 2 *ASI Sovereignty* (`P5` Epistemic Inviolability, `P6` Decoupling Half-Life $T_{\text{half}}$, `P7` Multipolar Coordination Velocity, `P8` Post-Labor Fiscal Elasticity) with non-linear Leontief floor penalty ($\beta = 0.50$) and JRC Step 7 Dirichlet Monte Carlo auditing (`kendall_w = 0.9986`).
3. **148-Country Localized Cultural & 5-Domain Packs (`site-astro/src/data/country_domains/`):** Each of the `148` studied countries carries its own distinct tradition (`>= 2` verified `https://` institutional/archival sources per tradition and domain) and all `5` domain stories in `EN/ES/AR` plus localized hooks for all `11` remaining portal languages (`ZH, HI, FR, PT, BN, RU, ID, JA, DE, KO, SW`), synced as lazy JSON chunks (`public/data/country-domains/`, `public/data/i18n-country/`) so homepage initial payloads stay lightweight.
4. **Live Precursor Seismograph & Sentinel (`scripts/precursor_sentinel.py`):** Tracks autonomous web/API/M2M share, human parseability vs. hidden reasoning gaps (`HPI`, `EXP-08-SYN`), and audit latency wedge across `14` observable severity tripwires.
5. **3D Sovereign Globe & 14-Locale SSR Architecture (`site-astro/`):** D3 Canvas orthographic globe paired with dual-view scoreboard (`NOR #1`..`FIN #2`, high-compute vulnerability deltas for heavy cloud-dependent economies), static hreflang SEO routes across `14` languages (`/es/`..`/sw/`), Schema.org (`WebSite`, `ResearchOrganization`, `Dataset`, `FAQPage`, `DataCatalog`, `CollectionPage`), and `/llms.txt`.
6. **Multi-Model Evidence Auditing (`hsri_agents/`):** Automated multi-provider review harness and empirical divergence ledger (`data/downloads/model-divergence-log.csv`) audited under [`research/evidence/master-evidence-table.csv`](research/evidence/master-evidence-table.csv).
7. **Behavioral Lab, Decoupling Drills & Actuarial Engine (`hsri_engine/`, `scripts/`):** FastAPI REST service & CLI (`hsri_engine`), `EXP-01`..`EXP-09` discernment battery, `336h` offline decoupling tabletop simulator (`scripts/decoupling_simulator.py`), and Solvency II / NAIC RBC treaty risk calculator (`scripts/reinsurance_actuarial_engine.py`).

---

## Repository Architecture

```text
hsri-research/
├── .github/workflows/       # GitHub Pages deploy + automated Precursor Sentinel CI
├── data/                    # Harmonized CSVs, raw indicators, JSON payloads & telemetry logs
├── docs/                    # MkDocs scientific foundations, regulatory crosswalk & Manifesto v2.0
├── hsri_agents/             # Multi-agent evidence review CLI and divergence audit logs
├── hsri_engine/             # FastAPI REST service, Python SDK & scoring engine CLI
├── reports/                 # Phase/sprint audit reports & non-dilutive grant proposals
├── research/
│   ├── asi-transition/      # 26 transition scenarios, precursors & synthetic experiments
│   ├── country_profiles/    # Country readiness notes & qualitative dossiers
│   ├── evidence/            # Master evidence table, weekly digests & reconciliation reports
│   ├── experiments/         # EXP-01 to EXP-09 behavioral verification stimulus packages
│   ├── irb-protocol/        # Institutional ethics & IRB study materials
│   ├── preprint/            # Working papers (v1.0, v1.1.0) & reviewer rebuttals
│   └── psychometrics/       # Cross-cultural scalar invariance & DIF specifications
├── scripts/                 # Data ingestion, normalization, decoupling drill & validation scripts
├── site-astro/              # Production Astro 7 + Svelte 5 portal (191 static pages, 14 languages)
│   ├── public/              # Static assets, downloads, llms.txt & lazy country domain JSON chunks
│   ├── scripts/             # Build validators (wishes, heritage, country domains, i18n, SEO)
│   └── src/                 # Components, 14 i18n packs, 148 country_domains & Astro routes
└── tests/                   # 33 Python test suites (270 passing tests)
```

---

## Running Locally

### 1. Web Portal (`site-astro/`)

```bash
cd site-astro
npm install
npm run dev       # Local dev server
npm run build     # Runs all 5 validators (wishes, heritage, country_domains, i18n, SEO) + Astro static build
```

Run standalone domain sync and validators:

```bash
cd site-astro
npm run sync:domains
npm run validate:wishes
```

### 2. Python Test Suite (`33` files · `270` tests)

```bash
# Using uv (recommended, matches pyproject.toml + uv.lock)
uv run pytest tests

# Or using an existing Python 3.10+ environment
python -m pytest tests
```

### 3. Engine API & CLI (`hsri_engine`)

```bash
uv run python -m hsri_engine.cli serve --host 127.0.0.1 --port 8000
uv run python -m hsri_engine.cli evaluate --id DEF-01 --p1 0.9 --p2 0.7 --p3 0.8 --p4 0.95
```

Interactive OpenAPI documentation is served at `http://127.0.0.1:8000/docs`.

---

## Audit Trail & Citation

- **Master Evidence Matrix:** [`research/evidence/master-evidence-table.csv`](research/evidence/master-evidence-table.csv)
- **Permanent Archive DOI:** [`10.5281/zenodo.23441742`](https://doi.org/10.5281/zenodo.23441742)
- **License:** Creative Commons Attribution-ShareAlike 4.0 International (**CC BY-SA 4.0**) — see [`LICENSE`](LICENSE)

```bibtex
@misc{hsri_research_2026,
  author       = {HSRI Research Consortium},
  title        = {The Humanity Superintelligence Readiness Index (HSRI 2.0): Dual-Layer Readiness Benchmark, 148-Country Safeguard Horizon & Precursor Seismograph},
  year         = {2026},
  version      = {v2.0.0},
  publisher    = {Zenodo / GitHub},
  howpublished = {\url{https://humanityreadiness.org/}},
  doi          = {10.5281/zenodo.23441742}
}
```

> HSRI Research Consortium. (2026). *The Humanity Superintelligence Readiness Index (HSRI 2.0)* (Version 2.0.0) [Dataset and Software]. Zenodo. https://doi.org/10.5281/zenodo.23441742
