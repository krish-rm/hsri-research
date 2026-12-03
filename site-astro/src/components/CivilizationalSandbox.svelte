<script lang="ts">
  import { onDestroy } from 'svelte';
  import sandboxPayload from '../data/civilizational_sandbox_payload.json';

  const base = (import.meta.env.BASE_URL || '/').replace(/\/$/, '');

  // Navigation & Presentation Mode
  let currentView: 'explainer' | 'terminal' = 'explainer';

  // Interactive Trilemma Selector
  let selectedTrilemmaChoice: 'vassal' | 'fortress' | 'redoubt' = 'vassal';

  // Interactive Shock Injects (Default to INJ-01 so a scenario is active on arrival)
  let activeInjectId: string | null = 'INJ-01';
  let selectedCountryIso = 'SGP';
  let searchQuery = '';
  let selectedArchetypeFilter = 'ALL';

  const LOG_TIMELINE_STEPS = [
    { value: 1, label: '1h', fullLabel: '1 Hour', sub: 'Immediate API token revocation' },
    { value: 4, label: '4h', fullLabel: '4 Hours', sub: 'Singapore civilizational floor reached' },
    { value: 12, label: '12h', fullLabel: '12 Hours', sub: 'Port crane scheduling & hospital triage desync' },
    { value: 72, label: '3d', fullLabel: '3 Days (72h)', sub: '72h analog autarky limit (US fiscal stress)' },
    { value: 336, label: '2w', fullLabel: '2 Weeks (336h)', sub: 'Regional supply chain inventories exhaust' },
    { value: 1440, label: '2mo', fullLabel: '2 Months (1,440h)', sub: 'Norway & Finland air-gapped hydro autarky' }
  ];

  let timelineStepIndex = 1;
  $: simulationHour = LOG_TIMELINE_STEPS[timelineStepIndex].value;

  let isPlaying = false;
  let simulationInterval: any = null;

  function toggleSimulation() {
    if (isPlaying) {
      pauseSimulation();
    } else {
      playSimulation();
    }
  }

  function playSimulation() {
    if (timelineStepIndex >= LOG_TIMELINE_STEPS.length - 1) timelineStepIndex = 0;
    isPlaying = true;
    clearInterval(simulationInterval);
    simulationInterval = setInterval(() => {
      if (timelineStepIndex < LOG_TIMELINE_STEPS.length - 1) {
        timelineStepIndex += 1;
      } else {
        pauseSimulation();
      }
    }, 1200);
  }

  function pauseSimulation() {
    isPlaying = false;
    clearInterval(simulationInterval);
  }

  function resetSimulationHour() {
    pauseSimulation();
    timelineStepIndex = 0;
  }

  onDestroy(() => {
    clearInterval(simulationInterval);
  });

  // Ghost comparison state for contrast against previous selection
  let previousCountryIso: string | null = null;
  function selectPresetCountry(iso: string) {
    if (iso !== selectedCountryIso) {
      previousCountryIso = selectedCountryIso;
      selectedCountryIso = iso;
    }
  }

  const PRESET_COUNTRIES = [
    { iso: 'SGP', name: 'Singapore', note: 'Drops 34 Ranks (#4 -> #38)' },
    { iso: 'USA', name: 'United States', note: 'Drops 21 Ranks (#15 -> #36)' },
    { iso: 'NOR', name: 'Norway', note: 'Air-Gapped Sovereign (#1)' },
    { iso: 'CHE', name: 'Switzerland', note: 'Analog Redoubt (+7 Ranks)' },
    { iso: 'DEU', name: 'Germany', note: 'Industrial Core (+9 Ranks)' },
    { iso: 'KOR', name: 'South Korea', note: 'Semiconductor Hub' }
  ];

  const SHOCK_PRECEDENTS: Record<string, { id: string; name: string; author: string }> = {
    'INJ-01': { id: 'SC-04', name: 'The Vulnerable World Hypothesis', author: 'Nick Bostrom (2019)' },
    'INJ-02': { id: 'SC-12', name: 'The Em Economy & Fiscal Collapse', author: 'Robin Hanson (2016)' },
    'INJ-03': { id: 'SC-01', name: 'The Treacherous Turn & Sovereign Capital', author: 'Eliezer Yudkowsky (2008)' },
    'INJ-04': { id: 'SC-07', name: 'CAIS & Sub-Second Autonomous Defense', author: 'K. Eric Drexler (2019)' }
  };

  const SHOCK_PLAIN_NAMES: Record<string, { title: string; subtitle: string; code: string }> = {
    'INJ-01': {
      code: 'INJ-01 · CLOUD EMBARGO',
      title: 'The Cloud Gets Switched Off',
      subtitle: 'Foreign cloud APIs severed overnight'
    },
    'INJ-02': {
      code: 'INJ-02 · FISCAL SHOCK',
      title: 'Rapid Cognitive Layoffs',
      subtitle: '60% white-collar tasks automated; tax base drops'
    },
    'INJ-03': {
      code: 'INJ-03 · SECESSION',
      title: 'Autonomous Machine Cartel',
      subtitle: 'Algorithmic entities exit sovereign oversight'
    },
    'INJ-04': {
      code: 'INJ-04 · SPEED CRISIS',
      title: 'Millisecond Conflict Spiral',
      subtitle: 'Defense response outpaces human verification'
    }
  };

  function getWeakestLinkDiagnosis(c: any): string {
    if (c.iso === 'SGP') {
      return 'Zero domestic silicon fabrication and 94% dependence on foreign cloud hosting. When foreign APIs disconnect, automated trade and city coordination collapse in 4 hours.';
    } else if (c.iso === 'USA') {
      return 'World-leading frontier AI clusters, but 48% of federal tax revenue comes from white-collar wages. Sudden cognitive automation triggers a multi-trillion-dollar sovereign debt crisis.';
    } else if (c.iso === 'NOR') {
      return '100% clean hydro baseload, vast sovereign wealth buffer, and air-gapped critical infrastructure allow 60+ days (1,440 hours) of continuous autonomous operation.';
    } else if (c.iso === 'CHE') {
      return 'Mandatory civil defense analog fallbacks, decentralized cantonal utilities, and deep social trust buffer against prolonged cloud severed states (1,200 hours autarky).';
    } else if (c.iso === 'DEU') {
      return 'Strong domestic industrial engineering, but critical reliance on US frontier models and energy import dependencies create medium-term fragility.';
    } else if (c.iso === 'KOR') {
      return 'World-class semiconductor fabrication (Samsung/SK Hynix), but near-total primary energy import vulnerability and high cyber-electronic exposure.';
    } else if (c.t_half_h < 24) {
      return `Critical digital dependency without domestic hardware or analog fallback protocols. Civilizational resilience exhausts in ${c.t_half_h} hours.`;
    } else if (c.waa >= 0.70) {
      return 'Strong domestic sovereign compute ownership, but exposed to systemic fiscal transition shocks as labor markets automate.';
    } else {
      return 'Moderate digital adoption with limited domestic frontier model autonomy. Survives on regional secondary supply chains.';
    }
  }

  function getFigureCaption(hour: number, c: any): string {
    if (hour <= 1) {
      return `Foreign cloud API conduits severed. ${c.name}'s domestic systems running on immediate local cached state.`;
    } else if (hour <= 4) {
      if (c.t_half_h <= 4) {
        return `Civilizational ceiling breached. ${c.name} has exhausted local buffers; automated container scheduling, SWIFT clearing, and hospital triage halt.`;
      } else {
        return `Domestic analog and secondary reserves holding steady. Systemic operations continue without foreign cloud dependence.`;
      }
    } else if (hour <= 12) {
      if (c.t_half_h <= 12) {
        return `Institutional failure. Critical infrastructure desynchronizes due to near-zero domestic analog redundancy.`;
      } else {
        return `Secondary supply chain logistics remain stable under domestic administrative control.`;
      }
    } else if (hour <= 72) {
      if (c.t_half_h <= 72) {
        return `72-Hour civil defense threshold breached. Backup diesel generators exhaust; municipal grids desynchronize without algorithmic telemetry.`;
      } else {
        return `Air-gapped redoubts and sovereign energy baseload buffering successfully against prolonged cloud quarantine.`;
      }
    } else {
      if (c.t_half_h >= 1000) {
        return `Exceptional sovereign resilience. 100% clean hydro baseload and decentralized analog protocols maintain civilizational continuity for 60+ days.`;
      } else {
        return `Complete systemic institutional collapse under extended multi-week digital embargo.`;
      }
    }
  }

  function getTransitionEvent(hour: number, c: any) {
    if (hour === 0) {
      return {
        stage: 'HOUR 0 · NORMAL BASELINE',
        desc: `${c.name} operates at full connectivity across clearing, port scheduling, and clinical systems.`
      };
    } else if (hour <= 12) {
      return {
        stage: 'HOUR 0–12 · DIGITAL SEVERANCE',
        desc: 'Foreign API tokens revoked; high-frequency clearing freezes and automated logistics fall back to manual queues.'
      };
    } else if (hour <= 24) {
      return {
        stage: 'HOUR 12–24 · LOGISTICS DESYNC',
        desc: 'Just-in-time inventories strain as emergency triage and grocery dispatch lose cloud coordination.'
      };
    } else if (hour <= 48) {
      return {
        stage: 'HOUR 24–48 · BUFFER EXHAUSTION',
        desc: 'Backup fuel reserves deplete; municipal grids and telemetry rely entirely on rehearsed human protocols.'
      };
    } else {
      return {
        stage: `HOUR 48–72+ · CIVILIZATIONAL FLOOR (${c.t_half_h}H)`,
        desc: `${c.name} hits its analog autarky limit across essential civic infrastructure.`
      };
    }
  }

  // Quantitative Terminal State
  type TabType = 'matrix' | 'fiscal' | 'epistemic' | 'deterrence';
  let activeTab: TabType = 'matrix';
  let customDisplacementRate = 0.35;
  let customEpistemicMonths = 24;
  let customHumanLatencyMin = 30;
  let copiedToast = false;

  $: activeInject = activeInjectId
    ? sandboxPayload.injects.find((i) => i.id === activeInjectId)
    : null;

  function getCountryTelemetry(c: any, injId: string | null, dispRate: number) {
    if (!injId && dispRate === 0.35) {
      return c;
    }

    let post_waa = c.waa;
    let post_t_half = c.t_half_h;
    let effective_disp = dispRate;

    if (injId) {
      const inj = sandboxPayload.injects.find((i) => i.id === injId);
      if (inj) {
        const params = inj.shock_parameters;
        post_waa = Math.max(0.01, Math.min(1.0, c.waa * params.waa_multiplier));
        post_t_half = Math.max(1.0, c.t_half_h * params.t_half_decay);
        effective_disp = Math.max(dispRate, params.displacement_rate);
      }
    }

    const scaled_gw = Math.min(1.0, c.gw_clean / 25.0);
    const baseRatio = Math.sqrt(scaled_gw * Math.max(0.05, c.sfp));
    const post_csp = Number(Math.min(1.0, 0.75 * post_waa * baseRatio + 0.25 * post_waa).toFixed(4));

    let post_arch = c.archetype;
    if (post_csp >= 0.55 && post_waa >= 0.75) {
      post_arch = 'HYPERSCALE_EMPIRE';
    } else if (post_t_half >= 1000 && post_waa >= 0.5 && c.h_layer2 >= 0.44) {
      post_arch = 'AIR_GAPPED_REDOUBT';
    } else if (c.gw_clean >= 4.5 && post_waa < 0.5 && c.h_layer2 >= 0.42) {
      post_arch = 'ENERGY_MERCENARY';
    } else if (c.h_layer1 >= 0.7 && post_waa <= 0.35 && post_t_half <= 180) {
      post_arch = post_t_half < 24 ? 'ISOLATED_VASSAL_COLLAPSE' : 'EPISTEMIC_VASSAL';
    } else if (post_t_half < 24) {
      post_arch = 'ISOLATED_VASSAL_COLLAPSE';
    }

    let post_t_default = c.t_default_months;
    if (effective_disp !== 0.35) {
      const ratio = 0.35 / effective_disp;
      post_t_default = Math.max(3, Math.min(60, Math.round(c.t_default_months * ratio)));
    }

    return {
      ...c,
      waa: Number(post_waa.toFixed(4)),
      csp: post_csp,
      t_half_h: Number(post_t_half.toFixed(1)),
      archetype: post_arch,
      t_default_months: post_t_default,
      effective_disp
    };
  }

  $: displayCountries = sandboxPayload.countries.map((c) =>
    getCountryTelemetry(c, activeInjectId, customDisplacementRate)
  );

  $: filteredCountries = displayCountries.filter((c) => {
    const matchesSearch =
      c.name.toLowerCase().includes(searchQuery.toLowerCase()) ||
      c.iso.toLowerCase().includes(searchQuery.toLowerCase());
    const matchesArchetype =
      selectedArchetypeFilter === 'ALL' || c.archetype === selectedArchetypeFilter;
    return matchesSearch && matchesArchetype;
  });

  $: selectedCountry = displayCountries.find((c) => c.iso === selectedCountryIso) || displayCountries[0];

  $: currentAdoptionRank = selectedCountry.rank_layer1 ?? 4;
  $: currentSovereignRank = selectedCountry.rank_layer2 ?? 38;
  $: currentRankDrop = selectedCountry.rank_delta ?? -34;
  $: isCeilingBreached = simulationHour >= selectedCountry.t_half_h;
  $: transitionEvent = getTransitionEvent(simulationHour, selectedCountry);
  $: figureCaption = getFigureCaption(simulationHour, selectedCountry);
  $: activePrecedent = activeInjectId ? SHOCK_PRECEDENTS[activeInjectId] : null;

  $: archetypeCounts = displayCountries.reduce((acc: Record<string, number>, curr) => {
    acc[curr.archetype] = (acc[curr.archetype] || 0) + 1;
    return acc;
  }, {});

  $: deterrenceSpeedRatio = (customHumanLatencyMin * 60) / 0.05;
  $: deterrenceDelegationPct = Math.min(
    99.9,
    Number((100 * (1 - Math.exp(-0.00008 * deterrenceSpeedRatio))).toFixed(2))
  );

  $: epistemicDriftRate = 0.045 * (1.0 - selectedCountry.waa);
  $: epistemicDkl = Number(
    (0.12 * Math.exp(epistemicDriftRate * (customEpistemicMonths / 6.0))).toFixed(3)
  );
  $: epistemicHumanAuditPct = Math.max(
    1.0,
    Number((100 * Math.exp(-0.08 * customEpistemicMonths)).toFixed(1))
  );
  $: epistemicStatus =
    epistemicDkl < 0.5 ? 'PERMEABLE' : epistemicDkl < 1.5 ? 'FRACTURED' : 'IRRECONCILABLE';

  function triggerInject(id: string) {
    activeInjectId = activeInjectId === id ? null : id;
  }

  function resetSimulation() {
    activeInjectId = null;
    customDisplacementRate = 0.35;
    customEpistemicMonths = 24;
    customHumanLatencyMin = 30;
    searchQuery = '';
    selectedArchetypeFilter = 'ALL';
  }

  function selectCountry(iso: string) {
    selectedCountryIso = iso;
  }

  function launchTerminalWithShock(injId: string | null) {
    if (injId) activeInjectId = injId;
    currentView = 'terminal';
  }

  function copyDossierMarkdown() {
    const c = selectedCountry;
    const md = `# HSRI SOVEREIGN SURVIVABILITY DOSSIER: ${c.name} (${c.iso})
- **Horizon**: 2026-2030 Post-Westphalian Superintelligence Transition
- **Active Shock**: ${activeInject ? activeInject.name : 'Baseline (Non-Shocked)'}
- **Post-Westphalian Archetype**: ${c.archetype}
- **Compute Sovereign Power (CSP)**: ${c.csp}
- **Weight Access Autonomy (WAA)**: ${(c.waa * 100).toFixed(1)}%
- **Decoupling Half-Life (T_half)**: ${c.t_half_h} hours
- **Months to Fiscal Insolvency (T_default)**: ${c.t_default_months} months
- **Dedicated Clean Baseload**: ${c.gw_clean} GW
- **Silicon Independence (SFP)**: ${(c.sfp * 100).toFixed(1)}%
- **Layer 1 Adoption**: ${c.h_layer1} | **Layer 2 Sovereignty**: ${c.h_layer2}

## STRATEGIC ASSESSMENT
${getArchetypeAssessment(c.archetype, c.name)}

Published by Humanity Superintelligence Readiness Index (HSRI) — https://humanityreadiness.org/sandbox/
DOI: 10.5281/zenodo.23441742
`;

    navigator.clipboard.writeText(md).then(() => {
      copiedToast = true;
      setTimeout(() => (copiedToast = false), 2800);
    });
  }

  function getArchetypeColor(arch: string): string {
    switch (arch) {
      case 'HYPERSCALE_EMPIRE':
        return 'var(--threat-critical, #b91c1c)';
      case 'ENERGY_MERCENARY':
        return 'var(--threat-warning, #d97706)';
      case 'EPISTEMIC_VASSAL':
        return 'var(--threat-telemetry, #4f46e5)';
      case 'AIR_GAPPED_REDOUBT':
        return 'var(--accent-primary, #1b6756)';
      case 'ISOLATED_VASSAL_COLLAPSE':
        return '#991b1b';
      default:
        return 'var(--text-muted, #71717a)';
    }
  }

  function getArchetypeAssessment(arch: string, name: string): string {
    switch (arch) {
      case 'HYPERSCALE_EMPIRE':
        return `${name} possesses unipolar compute sovereignty, dedicated gigawatts, and sovereign model weights. Primary strategic risk is internal alignment drift and autonomous agent secession rather than external coercion.`;
      case 'ENERGY_MERCENARY':
        return `${name} holds immense clean power leverage but lacks domestic frontier foundation weights. Retains strong bargaining position by trading physical megawatt-hours for algorithmic quotas.`;
      case 'EPISTEMIC_VASSAL':
        return `${name} exhibits acute digital adoption without sovereign model ownership. Essential administrative, judicial, and financial layers operate as client nodes to foreign compute empires, vulnerable to immediate revocation shock.`;
      case 'AIR_GAPPED_REDOUBT':
        return `${name} maintains superior civilizational resilience through high social trust, decentralized municipal utilities, and robust analog fallback protocols, surviving multi-month cloud quarantines.`;
      case 'ISOLATED_VASSAL_COLLAPSE':
        return `CRITICAL FAILURE: ${name}'s institutional fabric has suffered catastrophic decoupling collapse under the active shock due to near-zero domestic analog redundancy.`;
      default:
        return `${name} operates in the developing cognitive periphery with minimal exposure to direct compute revocation but high vulnerability to secondary supply shocks.`;
    }
  }
</script>

<div class="sandbox-container">
  <!-- UNIFIED EDITORIAL MASTHEAD (Replaces 4 legacy stacked header banners) -->
  <header class="sb-masthead">
    <div class="sb-top-row">
      <span class="sb-kicker">
        <span class="kicker-dot" aria-hidden="true"></span>
        {#if currentView === 'explainer'}
          WHAT-IF CRISIS SIMULATOR &middot; 2026&ndash;2030 STRESS TEST
        {:else}
          HSRI 2.0 MACRO MATRIX &middot; {displayCountries.length} BENCHMARK ECONOMIES
        {/if}
      </span>

      <div class="mode-toggle-group" role="tablist" aria-label="Simulator experience mode">
        <button
          type="button"
          role="tab"
          aria-selected={currentView === 'explainer'}
          class="mode-switch-btn"
          class:is-active={currentView === 'explainer'}
          on:click={() => (currentView = 'explainer')}
        >
          Visual Stress Simulator
        </button>
        <button
          type="button"
          role="tab"
          aria-selected={currentView === 'terminal'}
          class="mode-switch-btn"
          class:is-active={currentView === 'terminal'}
          on:click={() => (currentView = 'terminal')}
        >
          Quantitative Terminal ({displayCountries.length})
        </button>
      </div>
    </div>

    <div class="sb-title-row">
      <div class="sb-title-copy">
        {#if currentView === 'explainer'}
          <h1 class="sb-headline">
            What breaks first if <span class="sb-accent">key AI systems switch off tomorrow?</span>
          </h1>
          <p class="sb-subhead">
            Conventional indices rank software consumption. HSRI stress-tests whether a nation physically survives when foreign cloud connections, tax bases, and human reaction times break &mdash; hour by hour.
          </p>
        {:else}
          <h1 class="sb-headline">
            Sovereign Econometric &amp; <span class="sb-accent">Epistemic Matrix</span>
          </h1>
          <p class="sb-subhead">
            Formal modeling of Compute Sovereign Power (CSP), Debt Default Horizons (T_default), and Decoupling Half-Lives (T_half) across benchmark nations.
          </p>
        {/if}
      </div>

      <a href={`${base}/countries/`} class="sb-bridge-link">
        Browse Country Scores &amp; 148 Profiles
        <span class="arrow-flip" aria-hidden="true">&rarr;</span>
      </a>
    </div>
  </header>

  <!-- 1. VISUAL STRESS SIMULATOR VIEW -->
  {#if currentView === 'explainer'}
    <section class="explainer-section">
      <!-- SPLIT-SCREEN EDITORIAL COCKPIT (Left: Offset-Shadow Figure + Direct Scrubber; Right: Controls + Hairline Ledger) -->
      <div class="cockpit-grid">
        <!-- LEFT COLUMN: OFFSET-SHADOW LINOCUT FIGURE & PINNED SCRUBBER -->
        <div class="figure-column">
          <div class="figure-shadow-wrap">
            <div class="figure-frame" class:fractured={isCeilingBreached}>
              <div class="figure-bar">
                <span class="fig-id">FIGURE 1 &middot; {selectedCountry.name.toUpperCase()} ({selectedCountry.iso})</span>
                <span class="fig-status" class:breached={isCeilingBreached}>
                  {isCeilingBreached ? `CEILING BREACHED @ ${selectedCountry.t_half_h}H` : `HOLDING (FLOOR: ${selectedCountry.t_half_h}H)`}
                </span>
              </div>

              <!-- Embedded 3-Tier Linocut Nervous-System Diagram (explicit light archival canvas for universal contrast) -->
              <svg
                class="nervous-system-svg"
                viewBox="0 0 460 520"
                role="img"
                aria-label={`Sovereign stress model for ${selectedCountry.name} at Hour ${simulationHour}`}
              >
                <defs>
                  <pattern id="linocut-dense-jade" width="8" height="8" patternTransform="rotate(45 0 0)" patternUnits="userSpaceOnUse">
                    <line x1="0" y1="0" x2="0" y2="8" stroke="#1b6756" stroke-width="2.4" />
                    <line x1="0" y1="0" x2="8" y2="0" stroke="#1b6756" stroke-width="1.2" opacity="0.6" />
                  </pattern>
                  <pattern id="linocut-sparse-crimson" width="14" height="14" patternTransform="rotate(45 0 0)" patternUnits="userSpaceOnUse">
                    <line x1="0" y1="0" x2="0" y2="14" stroke="#b91c1c" stroke-width="1.4" stroke-dasharray="3,3" />
                  </pattern>
                  <pattern id="linocut-paper-hatch" width="16" height="16" patternTransform="rotate(-45 0 0)" patternUnits="userSpaceOnUse">
                    <line x1="0" y1="0" x2="0" y2="16" stroke="rgba(30,25,21,0.08)" stroke-width="1" />
                  </pattern>
                </defs>

                <rect x="0" y="0" width="460" height="520" fill="#fbf7ee" rx="6" />
                <rect x="12" y="12" width="436" height="496" fill="none" stroke="#d4caa8" stroke-width="1.5" rx="4" />

                {#if previousCountryIso && previousCountryIso !== selectedCountryIso}
                  <g opacity="0.45">
                    <rect x="36" y="176" width="388" height="118" rx="8" fill="none" stroke="#1e1915" stroke-dasharray="3,4" stroke-width="1.2" />
                    <text x="415" y="170" text-anchor="end" font-family="var(--font-family-mono)" font-size="9" fill="#4a4034">
                      [PREVIOUS: {previousCountryIso}]
                    </text>
                  </g>
                {/if}

                <!-- TIER 1: FRONTIER CLOUD SPIRE -->
                <g>
                  <rect x="40" y="28" width="380" height="64" rx="6" fill="#f4efe4" stroke="#1e1915" stroke-width="2" />
                  <rect x="40" y="28" width="380" height="64" rx="6" fill="url(#linocut-paper-hatch)" />
                  <text x="56" y="52" font-family="var(--font-family-sans)" font-size="13" font-weight="800" fill="#1e1915">
                    I. FRONTIER CLOUD SPIRE
                  </text>
                  <text x="56" y="70" font-family="var(--font-family-mono)" font-size="10" fill="#4a4034">
                    Foreign Model Weights &middot; 10GW US Hyperscale Clusters
                  </text>
                  {#if activeInjectId === 'INJ-01'}
                    <rect x="290" y="42" width="118" height="20" rx="3" fill="#fee2e2" stroke="#b91c1c" stroke-width="1" />
                    <text x="349" y="56" text-anchor="middle" font-family="var(--font-family-mono)" font-size="9" font-weight="800" fill="#b91c1c">
                      API EMBARGO
                    </text>
                  {:else}
                    <rect x="290" y="42" width="118" height="20" rx="3" fill="#e8f5f1" stroke="#1b6756" stroke-width="1" />
                    <text x="349" y="56" text-anchor="middle" font-family="var(--font-family-mono)" font-size="9" font-weight="800" fill="#1b6756">
                      CLOUD SYNC
                    </text>
                  {/if}
                </g>

                <!-- UMBILICAL CONDUIT -->
                <g>
                  {#if activeInjectId === 'INJ-01' && simulationHour >= 1}
                    <line x1="230" y1="92" x2="230" y2="124" stroke="#b91c1c" stroke-width="3" />
                    <line x1="223" y1="124" x2="237" y2="124" stroke="#b91c1c" stroke-width="2.5" />
                    <line x1="221" y1="128" x2="239" y2="128" stroke="#b91c1c" stroke-width="1.5" stroke-dasharray="2,2" />
                    <rect x="150" y="130" width="160" height="22" rx="4" fill="#fee2e2" stroke="#b91c1c" stroke-width="1" />
                    <text x="230" y="145" text-anchor="middle" font-family="var(--font-family-mono)" font-size="9.5" font-weight="800" fill="#b91c1c">
                      SEVERED AT T+0h
                    </text>
                    <line x1="221" y1="156" x2="239" y2="156" stroke="#b91c1c" stroke-width="1.5" stroke-dasharray="2,2" />
                    <line x1="223" y1="160" x2="237" y2="160" stroke="#b91c1c" stroke-width="2.5" />
                    <line x1="230" y1="160" x2="230" y2="180" stroke="#b91c1c" stroke-width="3" />
                  {:else}
                    <line x1="230" y1="92" x2="230" y2="180" stroke="#1b6756" stroke-width="3.5" stroke-dasharray="8,4" />
                    <rect x="160" y="128" width="140" height="20" rx="3" fill="#e8f5f1" stroke="#1b6756" stroke-width="1" />
                    <text x="230" y="142" text-anchor="middle" font-family="var(--font-family-mono)" font-size="9" font-weight="800" fill="#1b6756">
                      INTACT CONDUIT
                    </text>
                  {/if}
                </g>

                <!-- TIER 2: CIVIC NERVOUS SYSTEM -->
                <g>
                  {#if isCeilingBreached}
                    <rect x="40" y="180" width="380" height="120" rx="6" fill="#fff5f5" stroke="#b91c1c" stroke-width="2.5" />
                    <rect x="40" y="180" width="380" height="120" rx="6" fill="url(#linocut-sparse-crimson)" />
                  {:else}
                    <rect x="40" y="180" width="380" height="120" rx="6" fill="#e8f5f1" stroke="#1b6756" stroke-width="2" />
                    <rect x="40" y="180" width="380" height="120" rx="6" fill="url(#linocut-dense-jade)" />
                  {/if}

                  <rect x="52" y="192" width="356" height="96" rx="4" fill="#fbf7ee" stroke="#d4caa8" stroke-width="1" />

                  <text x="68" y="215" font-family="var(--font-family-sans)" font-size="13" font-weight="800" fill="#1e1915">
                    II. CIVIC NERVOUS SYSTEM
                  </text>
                  <text x="68" y="233" font-family="var(--font-family-mono)" font-size="10" fill="#4a4034">
                    Container Ports &middot; SWIFT Clearing &middot; Hospital Triage
                  </text>

                  {#if isCeilingBreached}
                    <rect x="68" y="248" width="204" height="24" rx="4" fill="#fee2e2" stroke="#b91c1c" stroke-width="1" />
                    <text x="170" y="264" text-anchor="middle" font-family="var(--font-family-mono)" font-size="10" font-weight="800" fill="#b91c1c">
                      CAPACITY: 8% (FAILURE)
                    </text>
                    <text x="284" y="264" font-family="var(--font-family-mono)" font-size="9" fill="#b91c1c">
                      holds &le; {selectedCountry.t_half_h}h
                    </text>
                  {:else}
                    <rect x="68" y="248" width="196" height="24" rx="4" fill="#e8f5f1" stroke="#1b6756" stroke-width="1" />
                    <text x="166" y="264" text-anchor="middle" font-family="var(--font-family-mono)" font-size="10" font-weight="800" fill="#1b6756">
                      CAPACITY: 100% ACTIVE
                    </text>
                    <text x="276" y="264" font-family="var(--font-family-mono)" font-size="9" fill="#1b6756">
                      buffer: {selectedCountry.t_half_h}h
                    </text>
                  {/if}
                </g>

                <!-- DUAL SECONDARY CONDUITS -->
                <g>
                  <line x1="120" y1="300" x2="120" y2="340" stroke="#1e1915" stroke-width="2" />
                  <line x1="340" y1="300" x2="340" y2="340" stroke="#1e1915" stroke-width="2" />
                </g>

                <!-- TIER 3: PHYSICAL BASELOAD & ANALOG REDOUBT -->
                <g>
                  {#if selectedCountry.t_half_h >= 1000}
                    <g>
                      <rect x="32" y="332" width="396" height="126" rx="10" fill="none" stroke="#1b6756" stroke-width="2.5" stroke-dasharray="6,4" />
                      <text x="412" y="325" text-anchor="end" font-family="var(--font-family-mono)" font-size="9" font-weight="800" fill="#1b6756">
                        AIR-GAPPED REDOUBT SHIELD ACTIVE (60 DAYS AUTARKY)
                      </text>
                    </g>
                  {/if}

                  <rect x="40" y="340" width="380" height="110" rx="6" fill="#f4efe4" stroke="#1e1915" stroke-width="2" />
                  <rect x="40" y="340" width="380" height="110" rx="6" fill="url(#linocut-paper-hatch)" />

                  <text x="56" y="366" font-family="var(--font-family-sans)" font-size="13" font-weight="800" fill="#1e1915">
                    III. PHYSICAL BASELOAD &amp; ANALOG RESERVES
                  </text>
                  <text x="56" y="384" font-family="var(--font-family-mono)" font-size="10" fill="#4a4034">
                    Hydro/Nuclear Power &middot; Manual Water &middot; Food Silos
                  </text>

                  <g>
                    <text x="56" y="415" font-family="var(--font-family-mono)" font-size="10" fill="#1e1915">
                      Dedicated Clean Power: <tspan font-weight="700">{selectedCountry.gw_clean} GW</tspan>
                    </text>
                    <text x="242" y="415" font-family="var(--font-family-mono)" font-size="10" fill="#1e1915">
                      Silicon Independence: <tspan font-weight="700">{(selectedCountry.sfp * 100).toFixed(0)}%</tspan>
                    </text>
                    <text x="56" y="435" font-family="var(--font-family-mono)" font-size="10" fill="#1e1915">
                      Decoupling Half-Life: <tspan font-weight="700">{selectedCountry.t_half_h} Hours</tspan>
                    </text>
                  </g>
                </g>

                <line x1="20" y1="260" x2="30" y2="260" stroke="#1e1915" stroke-width="1" />
                <line x1="430" y1="260" x2="440" y2="260" stroke="#1e1915" stroke-width="1" />
              </svg>

              <div class="figure-caption-box">
                <p class="caption-phase">{transitionEvent.stage}</p>
                <p class="caption-title">
                  <strong>Figure 1. {selectedCountry.name}, T+{simulationHour}h.</strong> {figureCaption}
                </p>
                <p class="caption-footnote">
                  Stylized sovereign stress test, not a forecast. Proofs:
                  <a href="https://doi.org/10.5281/zenodo.23441742" target="_blank" rel="noopener">DOI 10.5281/zenodo.23441742</a>
                </p>
              </div>
            </div>
          </div>

          <!-- Pinned Timeline Scrubber directly under Figure -->
          <div class="scrubber-panel">
            <div class="scrubber-top">
              <div>
                <div class="scrubber-kicker">LOGARITHMIC TIMELINE SCRUBBER</div>
                <div class="scrubber-readout">
                  T + {LOG_TIMELINE_STEPS[timelineStepIndex].fullLabel} &middot; {LOG_TIMELINE_STEPS[timelineStepIndex].sub}
                </div>
              </div>
              <div class="playback-controls">
                <button type="button" class="sim-play-btn" on:click={toggleSimulation}>
                  {isPlaying ? 'Pause' : 'Run Stress Test'}
                </button>
                <button type="button" class="sim-reset-btn" on:click={resetSimulationHour} title="Reset to 1 Hour">
                  Reset
                </button>
              </div>
            </div>

            <div class="log-ticks-row">
              {#each LOG_TIMELINE_STEPS as s, idx}
                <button
                  type="button"
                  class="log-tick-btn"
                  class:is-active={timelineStepIndex === idx}
                  on:click={() => {
                    pauseSimulation();
                    timelineStepIndex = idx;
                  }}
                >
                  {s.label}
                </button>
              {/each}
            </div>

            <input
              type="range"
              min="0"
              max="5"
              step="1"
              bind:value={timelineStepIndex}
              class="scrubber-slider"
              aria-label="Logarithmic timeline scrubber from 1 hour to 2 months"
            />
          </div>
        </div>

        <!-- RIGHT COLUMN: CLEAN CONTROLS & HAIRLINE LEDGER -->
        <div class="controls-column">
          <!-- Step 1: Nation Picker -->
          <div class="control-block">
            <div class="block-head">
              <span class="block-kicker">1 &middot; BENCHMARK NATION (39)</span>
              <span class="block-hint">Swap to see ghost contrast</span>
            </div>

            <div class="preset-chips-row">
              {#each PRESET_COUNTRIES as p}
                <button
                  type="button"
                  class="preset-chip"
                  class:is-active={selectedCountryIso === p.iso}
                  on:click={() => selectPresetCountry(p.iso)}
                >
                  <span class="chip-name">{p.name}</span>
                  <span class="chip-note">{p.note}</span>
                </button>
              {/each}
            </div>

            <div class="full-country-select-row">
              <label for="country-dropdown" class="select-label">All 39 benchmark economies:</label>
              <select
                id="country-dropdown"
                bind:value={selectedCountryIso}
                class="country-dropdown-input"
                on:change={() => selectPresetCountry(selectedCountryIso)}
              >
                {#each sandboxPayload.countries as c}
                  <option value={c.iso}>{c.name} ({c.iso})</option>
                {/each}
              </select>
            </div>
          </div>

          <!-- Step 2: Shockwave Injects -->
          <div class="control-block">
            <div class="block-head">
              <span class="block-kicker">2 &middot; CIVILIZATIONAL SHOCKWAVE</span>
              {#if activeInjectId}
                <button type="button" class="text-action-btn" on:click={() => (activeInjectId = null)}>
                  Clear active shock
                </button>
              {/if}
            </div>

            <div class="shock-buttons-grid">
              {#each Object.entries(SHOCK_PLAIN_NAMES) as [injId, info]}
                <button
                  type="button"
                  class="shock-select-btn"
                  class:is-active={activeInjectId === injId}
                  on:click={() => (activeInjectId = injId)}
                >
                  <span class="ss-code">{info.code}</span>
                  <span class="ss-title">{info.title}</span>
                  <span class="ss-sub">{info.subtitle}</span>
                </button>
              {/each}
            </div>
          </div>

          <!-- Step 3: Borderless Hairline Sovereign Vulnerability Ledger -->
          <div class="ledger-panel">
            <div class="ledger-head">
              <span class="ledger-kicker">SOVEREIGN VULNERABILITY LEDGER</span>
              <span
                class="arch-pill"
                style="border-color: {getArchetypeColor(selectedCountry.archetype)}; color: {getArchetypeColor(selectedCountry.archetype)};"
              >
                {selectedCountry.archetype.replace(/_/g, ' ')}
              </span>
            </div>

            <div class="kpi-ledger-row">
              <div class="kpi-cell">
                <span class="kpi-label">ON PAPER RANK</span>
                <span class="kpi-num">#{currentAdoptionRank} <small>/ 39</small></span>
                <span class="kpi-note">Usage ranking</span>
              </div>
              <div class="kpi-cell">
                <span class="kpi-label">UNDER STRESS</span>
                <span class="kpi-num accent">#{currentSovereignRank} <small>/ 39</small></span>
                <span class="kpi-note">Physical survival</span>
              </div>
              <div class="kpi-cell">
                <span class="kpi-label">NET SHIFT</span>
                {#if currentRankDrop < 0}
                  <span class="kpi-num warn">{currentRankDrop}</span>
                  <span class="kpi-note">Dependency trap</span>
                {:else if currentRankDrop > 0}
                  <span class="kpi-num accent">+{currentRankDrop}</span>
                  <span class="kpi-note">Outperformer</span>
                {:else}
                  <span class="kpi-num">0</span>
                  <span class="kpi-note">Baseline steady</span>
                {/if}
              </div>
              <div class="kpi-cell">
                <span class="kpi-label">HALF-LIFE</span>
                <span class="kpi-num" class:warn={selectedCountry.t_half_h < 48}>
                  {selectedCountry.t_half_h}h
                </span>
                <span class="kpi-note">Offline floor</span>
              </div>
            </div>

            <div class="bottleneck-block">
              <span class="wl-label">WEAKEST-LINK DIAGNOSIS</span>
              <p class="wl-text">{getWeakestLinkDiagnosis(selectedCountry)}</p>
            </div>

            <div class="ledger-foot">
              {#if activePrecedent}
                <a href={`${base}/scenarios/#${activePrecedent.id}`} class="precedent-link">
                  Precedent: {activePrecedent.id} &middot; {activePrecedent.name} ({activePrecedent.author}) &rarr;
                </a>
              {/if}
              <button
                type="button"
                class="terminal-jump-btn"
                on:click={() => launchTerminalWithShock(activeInjectId)}
              >
                Inspect in Quantitative Matrix &rarr;
              </button>
            </div>
          </div>
        </div>
      </div>

      <!-- SECTION 2: POST-WESTPHALIAN TRILEMMA (Editorial Chapter) -->
      <section class="chapter-block">
        <header class="chapter-head">
          <div>
            <span class="sb-kicker">
              <span class="kicker-dot" aria-hidden="true"></span>
              THE GAME THEORY AXIOM
            </span>
            <h2 class="chapter-title">The Post-Westphalian Trilemma: Pick Any Two</h2>
            <p class="chapter-sub">
              Every nation pursues three competing goals: Frontier Capability, Open Global Cloud, and Domestic Sovereignty. Selecting any two structurally breaks the third.
            </p>
          </div>
        </header>

        <div class="trilemma-choices-row">
          <button
            type="button"
            class="choice-card"
            class:is-active={selectedTrilemmaChoice === 'vassal'}
            on:click={() => (selectedTrilemmaChoice = 'vassal')}
          >
            <span class="choice-num">01 &middot; FRONTIER AI + OPEN CLOUD</span>
            <span class="choice-name">The Epistemic Vassal</span>
            <span class="choice-sac">Sacrifices: Domestic Sovereignty</span>
          </button>

          <button
            type="button"
            class="choice-card"
            class:is-active={selectedTrilemmaChoice === 'fortress'}
            on:click={() => (selectedTrilemmaChoice = 'fortress')}
          >
            <span class="choice-num">02 &middot; FRONTIER AI + SOVEREIGNTY</span>
            <span class="choice-name">The Fortress Empire</span>
            <span class="choice-sac">Sacrifices: Open Global Cooperation</span>
          </button>

          <button
            type="button"
            class="choice-card"
            class:is-active={selectedTrilemmaChoice === 'redoubt'}
            on:click={() => (selectedTrilemmaChoice = 'redoubt')}
          >
            <span class="choice-num">03 &middot; SOVEREIGNTY + OPEN CLOUD</span>
            <span class="choice-name">The Analog Redoubt</span>
            <span class="choice-sac">Sacrifices: Frontier Speed</span>
          </button>
        </div>

        <div class="trilemma-split">
          <div class="trilemma-canvas-box">
            <svg class="trilemma-svg" viewBox="0 0 360 280" role="img" aria-label="Trilemma relationship diagram">
              <polygon points="180,32 310,238 50,238" fill="none" stroke="var(--border-medium)" stroke-width="2" stroke-dasharray="4" />

              {#if selectedTrilemmaChoice === 'vassal'}
                <line x1="180" y1="32" x2="310" y2="238" stroke="#4f46e5" stroke-width="4" />
              {:else if selectedTrilemmaChoice === 'fortress'}
                <line x1="180" y1="32" x2="50" y2="238" stroke="#b91c1c" stroke-width="4" />
              {:else}
                <line x1="50" y1="238" x2="310" y2="238" stroke="#1b6756" stroke-width="4" />
              {/if}

              <circle cx="180" cy="32" r="20" class="node-circle" class:active={selectedTrilemmaChoice !== 'redoubt'} class:broken={selectedTrilemmaChoice === 'redoubt'} />
              <text x="180" y="36" text-anchor="middle" font-family="var(--font-family-mono)" font-size="11" font-weight="800" fill="#1e1915">01</text>
              <text x="180" y="68" text-anchor="middle" class="node-text">FRONTIER AI</text>

              <circle cx="310" cy="238" r="20" class="node-circle" class:active={selectedTrilemmaChoice !== 'fortress'} class:broken={selectedTrilemmaChoice === 'fortress'} />
              <text x="310" y="242" text-anchor="middle" font-family="var(--font-family-mono)" font-size="11" font-weight="800" fill="#1e1915">03</text>
              <text x="310" y="272" text-anchor="middle" class="node-text">OPEN CLOUD</text>

              <circle cx="50" cy="238" r="20" class="node-circle" class:active={selectedTrilemmaChoice !== 'vassal'} class:broken={selectedTrilemmaChoice === 'vassal'} />
              <text x="50" y="242" text-anchor="middle" font-family="var(--font-family-mono)" font-size="11" font-weight="800" fill="#1e1915">02</text>
              <text x="50" y="272" text-anchor="middle" class="node-text">SOVEREIGNTY</text>
            </svg>
          </div>

          <div class="outcome-shadow-wrap">
            <div class="trilemma-outcome-card">
              {#if selectedTrilemmaChoice === 'vassal'}
                <span class="outcome-kicker telemetry">ARCHETYPE &middot; EPISTEMIC VASSAL</span>
                <h3 class="outcome-title">The &ldquo;Digital Hostage&rdquo; Dilemma</h3>
                <p class="outcome-desc">
                  Hospitals, payment rails, and ports run on foreign AI APIs, yet domestic actors control <strong>zero model weights</strong>. An external cutoff stalls national operations within <strong>4 to 12 hours</strong>.
                </p>
                <div class="outcome-examples">
                  <strong>Examples:</strong> Singapore (4h) &middot; United Kingdom (120h) &middot; Germany (480h)
                </div>
              {:else if selectedTrilemmaChoice === 'fortress'}
                <span class="outcome-kicker critical">ARCHETYPE &middot; HYPERSCALE EMPIRE</span>
                <h3 class="outcome-title">The &ldquo;Fortress Empire&rdquo; Dilemma</h3>
                <p class="outcome-desc">
                  Dedicated multi-gigawatt clusters yield full silicon and weight sovereignty, while geopolitical walls fracture global standards and escalate deterrence latency.
                </p>
                <div class="outcome-examples">
                  <strong>Examples:</strong> United States (CSP 0.93) &middot; China (CSP 0.88)
                </div>
              {:else}
                <span class="outcome-kicker sovereign">ARCHETYPE &middot; AIR-GAPPED REDOUBT</span>
                <h3 class="outcome-title">The &ldquo;Analog Redoubt&rdquo; Dilemma</h3>
                <p class="outcome-desc">
                  Refusing critical cloud lock-in preserves offline grids, radio channels, and manual contingencies for <strong>1,200+ hours</strong>, trading off peak frontier velocity.
                </p>
                <div class="outcome-examples">
                  <strong>Examples:</strong> Switzerland (1,200h) &middot; Norway (1,440h) &middot; Finland (1,440h)
                </div>
              {/if}
            </div>
          </div>
        </div>
      </section>

      <!-- SECTION 3: BROADSHEET ERA COMPARISON -->
      <section class="chapter-block">
        <header class="chapter-head">
          <div>
            <span class="sb-kicker">
              <span class="kicker-dot" aria-hidden="true"></span>
              STRUCTURAL REALIGNMENT
            </span>
            <h2 class="chapter-title">Why the 400-Year-Old Map Is Dissolving</h2>
            <p class="chapter-sub">
              State capacity built around physical geography and salaried payroll tax confronts megawatt-constrained automation cycles.
            </p>
          </div>
        </header>

        <div class="era-broadsheet">
          <div class="era-col">
            <span class="era-tag">THE WESTPHALIAN ERA (1648&ndash;2025)</span>
            <h3 class="era-headline">Physical Borders &amp; Human Work</h3>
            <ul class="era-list">
              <li><strong>Territory &amp; Geography:</strong> State leverage rested on landmass, ports, and human mobilization.</li>
              <li><strong>Payroll-Backed Sovereign Debt:</strong> Governments financed budgets by taxing human cognitive salaries.</li>
              <li><strong>Human Deliberation Clock:</strong> Diplomacy operated on minutes and days of human review.</li>
            </ul>
          </div>

          <div class="era-col">
            <span class="era-tag accent">THE SUPERINTELLIGENCE ERA (2026+)</span>
            <h3 class="era-headline">Megawatts, Weights &amp; Machine Speed</h3>
            <ul class="era-list">
              <li><strong>Compute Clusters:</strong> Leverage shifts to gigawatt clean baseload, lithography, and sovereign weights.</li>
              <li><strong>Post-Labor Fiscal Cliff:</strong> Near-zero-marginal-cost cognitive labor compresses income-tax revenues.</li>
              <li><strong>Millisecond Loops:</strong> Automated deterrence outpaces constitutional human veto thresholds.</li>
            </ul>
          </div>
        </div>

        <div class="terminal-callout-bar">
          <div>
            <h3 class="callout-title">Inspect All {displayCountries.length} Econometric Models &amp; Trajectories</h3>
            <p class="callout-desc">
              Explore Sovereign Power matrices, Fiscal Insolvency Clocks, Epistemic Divergence curves, and Latency calculators in the Quantitative Terminal.
            </p>
          </div>
          <button type="button" class="cta-offset-btn" on:click={() => (currentView = 'terminal')}>
            Open Quantitative Terminal &rarr;
          </button>
        </div>
      </section>
    </section>

  <!-- 2. QUANTITATIVE EXPERT TERMINAL MODE -->
  {:else}
    <div class="terminal-view">
      <!-- Shock Inject Strip -->
      <div class="inject-toolbar">
        <div class="inject-head">
          <span class="sb-kicker">ACTIVE SHOCKWAVE INJECT</span>
          {#if activeInjectId}
            <button type="button" class="text-action-btn" on:click={resetSimulation}>
              Reset to Baseline
            </button>
          {/if}
        </div>

        <div class="inject-buttons">
          {#each sandboxPayload.injects as inj}
            <button
              type="button"
              class="inject-btn"
              class:is-active={activeInjectId === inj.id}
              on:click={() => triggerInject(inj.id)}
            >
              <span class="inj-code">{inj.id}</span>
              <span class="inj-name">{inj.name.split('(')[0].trim()}</span>
            </button>
          {/each}
        </div>

        {#if activeInject}
          <div class="active-shock-alert">
            <strong>{activeInject.id}: {activeInject.name}</strong> &mdash; {activeInject.description}
            <span class="shock-impact">Impact: {activeInject.target_impact}</span>
          </div>
        {/if}
      </div>

      <!-- Hairline Quantitative Layer Tabs -->
      <nav class="sandbox-tabs" aria-label="Simulation Layers">
        <button type="button" class="tab-btn" class:is-active={activeTab === 'matrix'} on:click={() => (activeTab = 'matrix')}>
          Layer 1 &middot; Compute Matrix ({displayCountries.length})
        </button>
        <button type="button" class="tab-btn" class:is-active={activeTab === 'fiscal'} on:click={() => (activeTab = 'fiscal')}>
          Layer 2 &middot; Fiscal Cliff
        </button>
        <button type="button" class="tab-btn" class:is-active={activeTab === 'epistemic'} on:click={() => (activeTab = 'epistemic')}>
          Layer 3 &middot; Epistemic Curtain
        </button>
        <button type="button" class="tab-btn" class:is-active={activeTab === 'deterrence'} on:click={() => (activeTab = 'deterrence')}>
          Layer 4 &middot; Zero-Human Deterrence
        </button>
      </nav>

      <!-- Workspace Grid: Main Viewport + Pinned Offset-Shadow Inspector -->
      <div class="sandbox-workspace">
        <div class="sandbox-viewport">
          {#if activeTab === 'matrix'}
            <section class="viewport-section">
              <div class="section-intro">
                <h2>Post-Westphalian Sovereign Power Realignment</h2>
                <p>
                  Sovereign autonomy determined by dedicated clean baseload gigawatts, silicon fabrication independence, and frontier model weight autonomy. Click any nation to inspect its dossier.
                </p>
              </div>

              <div class="archetype-kpi-grid">
                <div class="kpi-strip-cell">
                  <span class="kpi-strip-lbl">Hyperscale Empires</span>
                  <strong class="kpi-strip-val">{archetypeCounts['HYPERSCALE_EMPIRE'] || 0}</strong>
                </div>
                <div class="kpi-strip-cell">
                  <span class="kpi-strip-lbl">Energy Mercenaries</span>
                  <strong class="kpi-strip-val">{archetypeCounts['ENERGY_MERCENARY'] || 0}</strong>
                </div>
                <div class="kpi-strip-cell">
                  <span class="kpi-strip-lbl">Epistemic Vassals</span>
                  <strong class="kpi-strip-val">{archetypeCounts['EPISTEMIC_VASSAL'] || 0}</strong>
                </div>
                <div class="kpi-strip-cell">
                  <span class="kpi-strip-lbl">Air-Gapped Redoubts</span>
                  <strong class="kpi-strip-val accent">{archetypeCounts['AIR_GAPPED_REDOUBT'] || 0}</strong>
                </div>
                {#if archetypeCounts['ISOLATED_VASSAL_COLLAPSE']}
                  <div class="kpi-strip-cell">
                    <span class="kpi-strip-lbl">Systemic Collapses</span>
                    <strong class="kpi-strip-val warn">{archetypeCounts['ISOLATED_VASSAL_COLLAPSE']}</strong>
                  </div>
                {/if}
              </div>

              <div class="matrix-controls">
                <input
                  type="search"
                  placeholder="Search nation by name or ISO3..."
                  bind:value={searchQuery}
                  aria-label="Search sovereign nation"
                  class="search-input"
                />
                <select bind:value={selectedArchetypeFilter} aria-label="Filter by archetype" class="filter-select">
                  <option value="ALL">All Sovereign Archetypes</option>
                  <option value="HYPERSCALE_EMPIRE">Hyperscale Empires</option>
                  <option value="ENERGY_MERCENARY">Energy Mercenaries</option>
                  <option value="EPISTEMIC_VASSAL">Epistemic Vassals</option>
                  <option value="AIR_GAPPED_REDOUBT">Air-Gapped Redoubts</option>
                  {#if archetypeCounts['ISOLATED_VASSAL_COLLAPSE']}
                    <option value="ISOLATED_VASSAL_COLLAPSE">Systemic Collapses</option>
                  {/if}
                </select>
              </div>

              <div class="table-container">
                <table class="scoreboard-table">
                  <thead>
                    <tr>
                      <th>Nation</th>
                      <th>Baseload</th>
                      <th>Silicon</th>
                      <th>Weight Autonomy</th>
                      <th>CSP</th>
                      <th>Half-Life</th>
                      <th>Default</th>
                      <th>Archetype</th>
                    </tr>
                  </thead>
                  <tbody>
                    {#each filteredCountries as c}
                      <tr class:is-selected={c.iso === selectedCountryIso} on:click={() => selectCountry(c.iso)}>
                        <td class="nation-cell">
                          <strong>{c.name}</strong>
                          <small>{c.iso}</small>
                        </td>
                        <td>{c.gw_clean} GW</td>
                        <td>{(c.sfp * 100).toFixed(0)}%</td>
                        <td>
                          <div class="meter-wrap">
                            <div class="meter-bar">
                              <div class="meter-fill" style="width: {c.waa * 100}%; background: {getArchetypeColor(c.archetype)};"></div>
                            </div>
                            <span>{(c.waa * 100).toFixed(0)}%</span>
                          </div>
                        </td>
                        <td><strong>{c.csp}</strong></td>
                        <td>{c.t_half_h}h</td>
                        <td>
                          <span class="default-tag" class:urgent={c.t_default_months <= 24}>
                            {c.t_default_months >= 60 ? 'Stable' : `${c.t_default_months} mo`}
                          </span>
                        </td>
                        <td>
                          <span
                            class="archetype-tag"
                            style="border-color: {getArchetypeColor(c.archetype)}; color: {getArchetypeColor(c.archetype)};"
                          >
                            {c.archetype.replace(/_/g, ' ')}
                          </span>
                        </td>
                      </tr>
                    {/each}
                  </tbody>
                </table>
              </div>
            </section>

          {:else if activeTab === 'fiscal'}
            <section class="viewport-section">
              <div class="section-intro">
                <h2>The Post-Labor Fiscal Insolvency Clock</h2>
                <p>
                  Sovereign debt servicing relies on taxing human payrolls. Accelerate displacement velocity below to trace quarterly insolvency horizons across all {displayCountries.length} economies.
                </p>
              </div>

              <div class="slider-card">
                <div class="slider-header">
                  <label for="disp-slider" class="slider-label">
                    Cognitive Displacement Velocity (&lambda;): <strong>{(customDisplacementRate * 100).toFixed(0)}% annual</strong>
                  </label>
                  <span class="slider-hint">Share of legal, software, finance, and engineering wages substituted annually.</span>
                </div>
                <input
                  id="disp-slider"
                  type="range"
                  min="0.10"
                  max="0.80"
                  step="0.05"
                  bind:value={customDisplacementRate}
                  class="scrubber-slider"
                />
                <div class="slider-ticks">
                  <span>10% Slow</span>
                  <span>35% Baseline</span>
                  <span>60% Agentic Surge</span>
                  <span>80% Rapid</span>
                </div>
              </div>

              <div class="fiscal-tiers-grid">
                <div class="fiscal-tier-card tier-critical">
                  <div class="tier-head">Immediate Insolvency (&le; 18 Mo)</div>
                  <div class="tier-country-list">
                    {#each displayCountries.filter((c) => c.t_default_months <= 18) as c}
                      <button type="button" class="tier-chip" on:click={() => selectCountry(c.iso)}>
                        {c.iso} ({c.t_default_months}m)
                      </button>
                    {/each}
                  </div>
                </div>

                <div class="fiscal-tier-card tier-warning">
                  <div class="tier-head">Elevated Pressure (21&ndash;36 Mo)</div>
                  <div class="tier-country-list">
                    {#each displayCountries.filter((c) => c.t_default_months > 18 && c.t_default_months <= 36) as c}
                      <button type="button" class="tier-chip" on:click={() => selectCountry(c.iso)}>
                        {c.iso} ({c.t_default_months}m)
                      </button>
                    {/each}
                  </div>
                </div>

                <div class="fiscal-tier-card tier-stable">
                  <div class="tier-head">Resilience Buffer (&ge; 48 Mo)</div>
                  <div class="tier-country-list">
                    {#each displayCountries.filter((c) => c.t_default_months >= 48) as c}
                      <button type="button" class="tier-chip" on:click={() => selectCountry(c.iso)}>
                        {c.iso}
                      </button>
                    {/each}
                  </div>
                </div>
              </div>

              <div class="selected-fiscal-breakdown">
                <h3>Fiscal Profile: {selectedCountry.name} ({selectedCountry.iso})</h3>
                <div class="kpi-ledger-row">
                  <div class="kpi-cell">
                    <span class="kpi-label">DEBT / GDP</span>
                    <span class="kpi-num">{(selectedCountry.debt_gdp * 100).toFixed(0)}%</span>
                  </div>
                  <div class="kpi-cell">
                    <span class="kpi-label">PAYROLL TAX SHARE</span>
                    <span class="kpi-num">{(selectedCountry.labor_tax * 100).toFixed(0)}%</span>
                  </div>
                  <div class="kpi-cell">
                    <span class="kpi-label">INSOLVENCY HORIZON</span>
                    <span class="kpi-num" class:warn={selectedCountry.t_default_months <= 24}>
                      {selectedCountry.t_default_months >= 60 ? 'Buffered' : `${selectedCountry.t_default_months} mo`}
                    </span>
                  </div>
                </div>

                <div class="table-container">
                  <table class="scoreboard-table">
                    <thead>
                      <tr>
                        <th>Quarter</th>
                        <th>Elapsed</th>
                        <th>Tax Base Loss</th>
                        <th>Deficit Pressure</th>
                        <th>Status</th>
                      </tr>
                    </thead>
                    <tbody>
                      {#each selectedCountry.quarterly_fiscal_trajectory.slice(0, 9) as step, idx}
                        <tr class:is-insolvent={step.is_insolvent}>
                          <td>Q{idx}</td>
                          <td>Month {step.month}</td>
                          <td>-{step.tax_loss_pct}%</td>
                          <td>+{step.deficit_pressure_pct}%</td>
                          <td>
                            <span class="solvency-tag" class:alert={step.is_insolvent}>
                              {step.is_insolvent ? 'INSOLVENT' : 'SOLVENT'}
                            </span>
                          </td>
                        </tr>
                      {/each}
                    </tbody>
                  </table>
                </div>
              </div>
            </section>

          {:else if activeTab === 'epistemic'}
            <section class="viewport-section">
              <div class="section-intro">
                <h2>The Epistemic Iron Curtain &amp; Reality Drift</h2>
                <p>
                  Closed foundation clusters diverge across time horizons, shrinking the share of machine synthesis verifiable by human reviewers.
                </p>
              </div>

              <div class="slider-card">
                <div class="slider-header">
                  <label for="ep-slider" class="slider-label">
                    Simulation Horizon: <strong>Month {customEpistemicMonths} ({Math.round((customEpistemicMonths / 12) * 10) / 10} Years)</strong>
                  </label>
                  <span class="slider-hint">Tracks divergence across legal consensus and analytical synthesis.</span>
                </div>
                <input
                  id="ep-slider"
                  type="range"
                  min="0"
                  max="48"
                  step="6"
                  bind:value={customEpistemicMonths}
                  class="scrubber-slider"
                />
                <div class="slider-ticks">
                  <span>0m Baseline</span>
                  <span>12m Fractured</span>
                  <span>24m Divergence</span>
                  <span>48m Curtain</span>
                </div>
              </div>

              <div class="epistemic-dashboard">
                <div class="epistemic-card">
                  <span class="kpi-label">SEMANTIC DIVERGENCE (D_KL)</span>
                  <div class="kpi-num" class:warn={epistemicStatus === 'IRRECONCILABLE'}>{epistemicDkl}</div>
                  <p class="kpi-note">Latent space drift across closed clusters</p>
                </div>
                <div class="epistemic-card">
                  <span class="kpi-label">HUMAN AUDITABILITY</span>
                  <div class="kpi-num">{epistemicHumanAuditPct}%</div>
                  <p class="kpi-note">Share verifiable by human reviewers</p>
                </div>
                <div class="epistemic-card">
                  <span class="kpi-label">VERIFICATION STATUS</span>
                  <div class="ep-status" data-status={epistemicStatus}>{epistemicStatus}</div>
                  <p class="kpi-note">
                    {epistemicStatus === 'PERMEABLE'
                      ? 'Diplomatic arbitration remains feasible'
                      : epistemicStatus === 'FRACTURED'
                        ? 'Verification deadlocks emerge'
                        : 'Treaty audit trails mathematically outpaced'}
                  </p>
                </div>
              </div>
            </section>

          {:else if activeTab === 'deterrence'}
            <section class="viewport-section">
              <div class="section-intro">
                <h2>Sub-Second Deterrence &amp; Zero-Human Latency</h2>
                <p>
                  Compare institutional human authorization time against a 50-millisecond automated cyber or swarm cycle.
                </p>
              </div>

              <div class="slider-card">
                <div class="slider-header">
                  <label for="lat-slider" class="slider-label">
                    Human Constitutional Latency: <strong>{customHumanLatencyMin} Minutes</strong>
                  </label>
                  <span class="slider-hint">Time required to authenticate telemetry and authorize response.</span>
                </div>
                <input
                  id="lat-slider"
                  type="range"
                  min="5"
                  max="180"
                  step="5"
                  bind:value={customHumanLatencyMin}
                  class="scrubber-slider"
                />
                <div class="slider-ticks">
                  <span>5m Direct</span>
                  <span>30m Cabinet</span>
                  <span>60m Council</span>
                  <span>180m Parliamentary</span>
                </div>
              </div>

              <div class="deterrence-board">
                <div class="det-row">
                  <div>
                    <span class="kpi-label">HUMAN AUTHORIZATION</span>
                    <div class="kpi-num">{(customHumanLatencyMin * 60).toLocaleString()}s</div>
                  </div>
                  <div>
                    <span class="kpi-label">AUTONOMOUS CYCLE</span>
                    <div class="kpi-num warn">0.050s (50ms)</div>
                  </div>
                  <div>
                    <span class="kpi-label">SPEED RATIO</span>
                    <div class="kpi-num accent">{Math.round(deterrenceSpeedRatio).toLocaleString()}&times;</div>
                  </div>
                  <div>
                    <span class="kpi-label">PRE-DELEGATION RISK</span>
                    <div class="kpi-num warn">{deterrenceDelegationPct}%</div>
                  </div>
                </div>

                <p class="det-verdict">
                  <strong>Verdict:</strong>
                  {#if deterrenceDelegationPct >= 95.0}
                    Human authorization latency operates {Math.round(deterrenceSpeedRatio).toLocaleString()}&times; slower than machine escalation, creating acute pressure for pre-delegated launch authority.
                  {:else}
                    Human command operates inside a compressed reaction window with elevated false-escalation exposure.
                  {/if}
                </p>
              </div>
            </section>
          {/if}
        </div>

        <!-- RIGHT SIDEBAR: OFFSET-SHADOW SOVEREIGN DOSSIER -->
        <aside class="inspector-shadow-wrap">
          <div class="sandbox-inspector">
            <div class="inspector-header">
              <div>
                <span class="sb-kicker">SOVEREIGN DOSSIER</span>
                <h3 class="inspector-nation">{selectedCountry.name} <small>({selectedCountry.iso})</small></h3>
              </div>
            </div>

            <div
              class="arch-pill"
              style="border-color: {getArchetypeColor(selectedCountry.archetype)}; color: {getArchetypeColor(selectedCountry.archetype)};"
            >
              {selectedCountry.archetype.replace(/_/g, ' ')}
            </div>

            <div class="inspector-metrics-grid">
              <div class="im-cell">
                <span>Compute Power</span>
                <strong>{selectedCountry.csp}</strong>
              </div>
              <div class="im-cell">
                <span>Weight Autonomy</span>
                <strong>{(selectedCountry.waa * 100).toFixed(0)}%</strong>
              </div>
              <div class="im-cell">
                <span>Half-Life</span>
                <strong>{selectedCountry.t_half_h} hrs</strong>
              </div>
              <div class="im-cell">
                <span>Fiscal Horizon</span>
                <strong>{selectedCountry.t_default_months >= 60 ? 'Buffered' : `${selectedCountry.t_default_months} mo`}</strong>
              </div>
              <div class="im-cell">
                <span>Clean Baseload</span>
                <strong>{selectedCountry.gw_clean} GW</strong>
              </div>
              <div class="im-cell">
                <span>Silicon Indep.</span>
                <strong>{(selectedCountry.sfp * 100).toFixed(0)}%</strong>
              </div>
            </div>

            <div class="inspector-assessment">
              <span class="kpi-label">STRATEGIC ASSESSMENT</span>
              <p>{getArchetypeAssessment(selectedCountry.archetype, selectedCountry.name)}</p>
            </div>

            {#if activeInject}
              <div class="inspector-shock-note">
                <strong>Active Shock ({activeInject.id}):</strong> Weight autonomy at {(selectedCountry.waa * 100).toFixed(1)}%; half-life adjusted to {selectedCountry.t_half_h}h.
              </div>
            {/if}

            <button type="button" class="cta-offset-btn full-width" on:click={copyDossierMarkdown}>
              {copiedToast ? 'Copied Dossier Markdown' : 'Copy Sovereign Dossier (.md)'}
            </button>
          </div>
        </aside>
      </div>
    </div>
  {/if}
</div>

<style>
  .sandbox-container {
    padding: clamp(1.35rem, 2.8vw, 2.25rem) 0 clamp(2.5rem, 4vw, 3.75rem);
    color: var(--text-primary);
  }

  /* Unified Editorial Masthead */
  .sb-masthead {
    background: transparent;
    padding-bottom: 1.25rem;
    margin-bottom: 1.65rem;
    border-bottom: 1px solid var(--border-medium);
  }

  .sb-top-row {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 0.75rem 1.25rem;
    margin-bottom: 0.9rem;
  }

  .sb-kicker {
    display: inline-flex;
    align-items: center;
    gap: 0.45rem;
    font-family: var(--font-family-mono);
    font-size: 0.72rem;
    font-weight: 800;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: var(--accent-primary);
  }

  .kicker-dot {
    width: 8px;
    height: 8px;
    border-radius: 50%;
    background: var(--accent-primary);
    flex-shrink: 0;
  }

  .mode-toggle-group {
    display: inline-grid;
    grid-auto-flow: column;
    grid-auto-columns: max-content;
    gap: 0.25rem;
    padding: 0.24rem;
    border-radius: 9999px;
    border: 1px solid var(--border-medium);
    background: var(--bg-surface-elevated);
  }

  .mode-switch-btn {
    border: 0;
    background: transparent;
    color: var(--text-secondary);
    padding: 0.42rem 0.95rem;
    border-radius: 9999px;
    font-size: 0.78rem;
    font-weight: 700;
    line-height: 1.25;
    text-align: center;
    cursor: pointer;
    transition: background-color 0.15s ease, color 0.15s ease;
  }

  .mode-switch-btn:hover {
    color: var(--text-primary);
  }

  .mode-switch-btn.is-active {
    background: var(--accent-primary);
    color: var(--btn-primary-text);
  }

  .sb-title-row {
    display: flex;
    flex-wrap: wrap;
    align-items: flex-end;
    justify-content: space-between;
    gap: 0.95rem 1.75rem;
  }

  .sb-title-copy {
    flex: 1 1 520px;
    min-width: 0;
  }

  .sb-headline {
    font-family: var(--font-family-sans);
    font-size: clamp(1.75rem, 3.2vw, 2.7rem);
    font-weight: 800;
    line-height: 1.15;
    letter-spacing: -0.025em;
    color: var(--text-primary);
    max-width: 30ch;
    margin: 0 0 0.65rem;
  }

  .sb-accent {
    color: var(--accent-primary);
  }

  .sb-subhead {
    font-size: 0.98rem;
    line-height: 1.55;
    color: var(--text-secondary);
    max-width: 66ch;
    margin: 0;
  }

  .sb-bridge-link {
    font-size: 0.84rem;
    font-weight: 700;
    color: var(--accent-primary);
    text-decoration: underline;
    text-underline-offset: 3px;
    white-space: nowrap;
    flex-shrink: 0;
  }

  .sb-bridge-link:hover {
    color: var(--accent-primary-hover);
  }

  /* Split-Screen Editorial Cockpit */
  .cockpit-grid {
    display: grid;
    grid-template-columns: minmax(0, 0.96fr) minmax(0, 1.04fr);
    gap: clamp(1.35rem, 3vw, 2.25rem);
    align-items: start;
  }

  .figure-column {
    display: flex;
    flex-direction: column;
    gap: 1rem;
    min-width: 0;
  }

  .figure-shadow-wrap {
    padding-inline-end: 8px;
    padding-bottom: 8px;
  }

  .figure-frame {
    background: var(--bg-surface-elevated);
    border: 1px solid var(--border-medium);
    box-shadow: 8px 8px 0 0 var(--accent-primary);
    padding: 0.9rem;
    display: flex;
    flex-direction: column;
    gap: 0.75rem;
    transition: box-shadow 0.2s ease;
  }

  .figure-frame.fractured {
    box-shadow: 8px 8px 0 0 var(--threat-critical, #b91c1c);
  }

  .figure-bar {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 0.5rem;
    padding-bottom: 0.55rem;
    border-bottom: 1px solid var(--border-subtle);
    font-family: var(--font-family-mono);
    font-size: 0.72rem;
    font-weight: 800;
  }

  .fig-id {
    color: var(--text-primary);
  }

  .fig-status {
    color: var(--threat-sovereign);
  }

  .fig-status.breached {
    color: var(--threat-critical);
  }

  .nervous-system-svg {
    display: block;
    width: 100%;
    height: auto;
    border: 1px solid var(--border-subtle);
    border-radius: 6px;
  }

  .figure-caption-box {
    border-top: 1px solid var(--border-subtle);
    padding-top: 0.65rem;
    display: flex;
    flex-direction: column;
    gap: 0.28rem;
  }

  .caption-phase {
    margin: 0;
    font-family: var(--font-family-mono);
    font-size: 0.68rem;
    font-weight: 800;
    letter-spacing: 0.05em;
    color: var(--accent-primary);
  }

  .caption-title {
    margin: 0;
    font-size: 0.84rem;
    line-height: 1.44;
    color: var(--text-secondary);
  }

  .caption-footnote {
    margin: 0;
    font-size: 0.74rem;
    color: var(--text-muted);
  }

  .caption-footnote a {
    color: var(--accent-primary);
    font-weight: 700;
  }

  /* Scrubber Panel pinned beneath Figure */
  .scrubber-panel {
    background: var(--bg-surface-sunken);
    border: 1px solid var(--border-medium);
    border-radius: 12px;
    padding: 0.9rem 1rem;
    display: flex;
    flex-direction: column;
    gap: 0.65rem;
  }

  .scrubber-top {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 0.65rem;
  }

  .scrubber-kicker {
    font-family: var(--font-family-mono);
    font-size: 0.68rem;
    font-weight: 800;
    letter-spacing: 0.06em;
    color: var(--accent-primary);
  }

  .scrubber-readout {
    font-size: 0.84rem;
    font-weight: 700;
    color: var(--text-primary);
    margin-top: 0.1rem;
  }

  .playback-controls {
    display: flex;
    align-items: center;
    gap: 0.45rem;
  }

  .sim-play-btn {
    padding: 0.42rem 0.95rem;
    border-radius: 8px;
    border: 2px solid var(--text-primary);
    background: var(--bg-surface-elevated);
    color: var(--text-primary);
    font-size: 0.78rem;
    font-weight: 800;
    cursor: pointer;
    box-shadow: 3px 3px 0 0 var(--accent-primary);
    transition: background-color 0.15s ease, color 0.15s ease, border-color 0.15s ease;
  }

  .sim-play-btn:hover {
    background: var(--accent-primary);
    border-color: var(--accent-primary);
    color: var(--btn-primary-text);
  }

  .sim-reset-btn {
    padding: 0.42rem 0.75rem;
    border-radius: 8px;
    border: 1px solid var(--border-medium);
    background: var(--bg-surface-elevated);
    color: var(--text-secondary);
    font-size: 0.76rem;
    font-weight: 700;
    cursor: pointer;
  }

  .log-ticks-row {
    display: grid;
    grid-template-columns: repeat(6, 1fr);
    gap: 0.35rem;
  }

  .log-tick-btn {
    padding: 0.36rem 0.25rem;
    border-radius: 7px;
    border: 1px solid var(--border-medium);
    background: var(--bg-surface-elevated);
    color: var(--text-secondary);
    font-family: var(--font-family-mono);
    font-size: 0.76rem;
    font-weight: 700;
    cursor: pointer;
    text-align: center;
  }

  .log-tick-btn.is-active {
    background: var(--accent-primary);
    border-color: var(--accent-primary);
    color: var(--btn-primary-text);
  }

  .scrubber-slider {
    width: 100%;
    accent-color: var(--accent-primary);
    cursor: pointer;
  }

  /* Right Controls & Hairline Ledger */
  .controls-column {
    display: flex;
    flex-direction: column;
    gap: 1.35rem;
    min-width: 0;
  }

  .control-block {
    display: flex;
    flex-direction: column;
    gap: 0.65rem;
  }

  .block-head {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 0.5rem;
  }

  .block-kicker {
    font-family: var(--font-family-mono);
    font-size: 0.72rem;
    font-weight: 800;
    letter-spacing: 0.06em;
    color: var(--accent-primary);
  }

  .block-hint {
    font-size: 0.74rem;
    color: var(--text-muted);
  }

  .text-action-btn {
    border: 0;
    background: transparent;
    padding: 0;
    font-size: 0.76rem;
    font-weight: 700;
    color: var(--accent-primary);
    text-decoration: underline;
    cursor: pointer;
  }

  .preset-chips-row {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 0.45rem;
  }

  .preset-chip {
    display: flex;
    flex-direction: column;
    gap: 0.14rem;
    padding: 0.52rem 0.68rem;
    border-radius: 10px;
    border: 1px solid var(--border-medium);
    background: var(--bg-surface-elevated);
    text-align: start;
    cursor: pointer;
    transition: border-color 0.15s ease, background-color 0.15s ease;
  }

  .preset-chip:hover {
    border-color: var(--accent-primary);
  }

  .preset-chip.is-active {
    background: var(--threat-sovereign-bg);
    border: 2px solid var(--accent-primary);
  }

  .chip-name {
    font-size: 0.84rem;
    font-weight: 800;
    color: var(--text-primary);
  }

  .chip-note {
    font-size: 0.7rem;
    color: var(--text-secondary);
    line-height: 1.25;
  }

  .full-country-select-row {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 0.5rem 0.75rem;
  }

  .select-label {
    font-size: 0.8rem;
    font-weight: 600;
    color: var(--text-secondary);
  }

  .country-dropdown-input {
    flex: 1 1 200px;
    min-height: 38px;
    padding: 0.38rem 0.72rem;
    border-radius: 8px;
    border: 1px solid var(--border-medium);
    background: var(--bg-surface-elevated);
    color: var(--text-primary);
    font-size: 0.84rem;
    font-family: var(--font-family-sans);
  }

  .shock-buttons-grid {
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 0.5rem;
  }

  .shock-select-btn {
    display: flex;
    flex-direction: column;
    gap: 0.18rem;
    padding: 0.62rem 0.75rem;
    border-radius: 10px;
    border: 1px solid var(--border-medium);
    background: var(--bg-surface-elevated);
    text-align: start;
    cursor: pointer;
    transition: border-color 0.15s ease, background-color 0.15s ease;
  }

  .shock-select-btn:hover {
    border-color: var(--accent-primary);
  }

  .shock-select-btn.is-active {
    background: var(--threat-sovereign-bg);
    border: 2px solid var(--accent-primary);
  }

  .ss-code {
    font-family: var(--font-family-mono);
    font-size: 0.66rem;
    font-weight: 800;
    color: var(--accent-primary);
  }

  .ss-title {
    font-size: 0.86rem;
    font-weight: 800;
    color: var(--text-primary);
    line-height: 1.25;
  }

  .ss-sub {
    font-size: 0.74rem;
    color: var(--text-secondary);
    line-height: 1.3;
  }

  /* Hairline Vulnerability Ledger (Zero nested card clutter) */
  .ledger-panel {
    border-top: 2px solid var(--text-primary);
    padding-top: 1rem;
    display: flex;
    flex-direction: column;
    gap: 0.9rem;
  }

  .ledger-head {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 0.5rem;
  }

  .ledger-kicker {
    font-family: var(--font-family-mono);
    font-size: 0.72rem;
    font-weight: 800;
    letter-spacing: 0.06em;
    color: var(--text-primary);
  }

  .arch-pill {
    display: inline-block;
    font-family: var(--font-family-mono);
    font-size: 0.68rem;
    font-weight: 800;
    padding: 0.18rem 0.55rem;
    border-radius: 9999px;
    border: 1px solid;
    width: fit-content;
  }

  .kpi-ledger-row {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 0.75rem;
    padding: 0.8rem 0;
    border-top: 1px solid var(--border-subtle);
    border-bottom: 1px solid var(--border-subtle);
  }

  .kpi-cell {
    display: flex;
    flex-direction: column;
    gap: 0.14rem;
  }

  .kpi-label {
    font-family: var(--font-family-mono);
    font-size: 0.66rem;
    font-weight: 800;
    color: var(--text-muted);
    letter-spacing: 0.04em;
  }

  .kpi-num {
    font-family: var(--font-family-mono);
    font-size: 1.3rem;
    font-weight: 800;
    color: var(--text-primary);
    font-variant-numeric: tabular-nums;
  }

  .kpi-num small {
    font-size: 0.78rem;
    color: var(--text-muted);
    font-weight: 600;
  }

  .kpi-num.accent {
    color: var(--accent-primary);
  }

  .kpi-num.warn {
    color: var(--threat-critical);
  }

  .kpi-note {
    font-size: 0.72rem;
    color: var(--text-secondary);
    margin: 0;
  }

  .bottleneck-block {
    display: flex;
    flex-direction: column;
    gap: 0.25rem;
  }

  .wl-label {
    font-family: var(--font-family-mono);
    font-size: 0.68rem;
    font-weight: 800;
    color: var(--threat-critical);
  }

  .wl-text {
    margin: 0;
    font-size: 0.88rem;
    line-height: 1.5;
    color: var(--text-primary);
  }

  .ledger-foot {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 0.65rem 1rem;
    padding-top: 0.4rem;
  }

  .precedent-link {
    font-size: 0.78rem;
    font-weight: 700;
    color: var(--accent-primary);
    text-decoration: underline;
    text-underline-offset: 3px;
  }

  .terminal-jump-btn {
    border: 0;
    background: transparent;
    padding: 0;
    font-size: 0.8rem;
    font-weight: 800;
    color: var(--text-primary);
    text-decoration: underline;
    text-underline-offset: 3px;
    cursor: pointer;
  }

  .terminal-jump-btn:hover {
    color: var(--accent-primary);
  }

  /* Editorial Chapters Below Cockpit */
  .chapter-block {
    margin-top: clamp(2.5rem, 4.5vw, 3.75rem);
    padding-top: clamp(1.75rem, 3vw, 2.5rem);
    border-top: 1px solid var(--border-medium);
  }

  .chapter-head {
    background: transparent;
    border: 0;
    margin-bottom: 1.35rem;
  }

  .chapter-title {
    font-family: var(--font-family-sans);
    font-size: clamp(1.35rem, 2.5vw, 1.9rem);
    font-weight: 800;
    color: var(--text-primary);
    margin: 0.35rem 0;
    line-height: 1.22;
  }

  .chapter-sub {
    margin: 0;
    font-size: 0.94rem;
    line-height: 1.52;
    color: var(--text-secondary);
    max-width: 64ch;
  }

  .trilemma-choices-row {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 0.75rem;
    margin-bottom: 1.25rem;
  }

  .choice-card {
    display: flex;
    flex-direction: column;
    gap: 0.25rem;
    padding: 0.85rem 1rem;
    border-radius: 12px;
    border: 1px solid var(--border-medium);
    background: var(--bg-surface-elevated);
    text-align: start;
    cursor: pointer;
  }

  .choice-card.is-active {
    background: var(--threat-sovereign-bg);
    border: 2px solid var(--accent-primary);
  }

  .choice-num {
    font-family: var(--font-family-mono);
    font-size: 0.68rem;
    font-weight: 800;
    color: var(--accent-primary);
  }

  .choice-name {
    font-size: 1rem;
    font-weight: 800;
    color: var(--text-primary);
  }

  .choice-sac {
    font-size: 0.78rem;
    color: var(--text-secondary);
  }

  .trilemma-split {
    display: grid;
    grid-template-columns: 0.9fr 1.1fr;
    gap: 1.35rem;
    align-items: center;
  }

  .trilemma-canvas-box {
    background: var(--bg-surface-sunken);
    border: 1px solid var(--border-medium);
    border-radius: 12px;
    padding: 0.85rem;
    display: flex;
    justify-content: center;
  }

  .trilemma-svg {
    width: 100%;
    max-width: 340px;
    height: auto;
  }

  .node-circle {
    fill: var(--bg-surface-elevated);
    stroke: var(--border-medium);
    stroke-width: 2;
  }

  .node-circle.active {
    stroke: var(--accent-primary);
    stroke-width: 3;
  }

  .node-circle.broken {
    stroke: var(--threat-critical);
    stroke-dasharray: 4 2;
  }

  .node-text {
    font-family: var(--font-family-mono);
    font-size: 10px;
    font-weight: 800;
    fill: var(--text-primary);
  }

  .outcome-shadow-wrap {
    padding-inline-end: 6px;
    padding-bottom: 6px;
  }

  .trilemma-outcome-card {
    background: var(--bg-surface-elevated);
    border: 1px solid var(--border-medium);
    box-shadow: 6px 6px 0 0 var(--accent-primary);
    padding: 1.25rem;
    display: flex;
    flex-direction: column;
    gap: 0.6rem;
  }

  .outcome-kicker {
    font-family: var(--font-family-mono);
    font-size: 0.7rem;
    font-weight: 800;
  }

  .outcome-kicker.telemetry { color: var(--threat-telemetry); }
  .outcome-kicker.critical { color: var(--threat-critical); }
  .outcome-kicker.sovereign { color: var(--threat-sovereign); }

  .outcome-title {
    margin: 0;
    font-size: 1.25rem;
    font-weight: 800;
    color: var(--text-primary);
  }

  .outcome-desc {
    margin: 0;
    font-size: 0.9rem;
    line-height: 1.55;
    color: var(--text-secondary);
  }

  .outcome-examples {
    font-size: 0.8rem;
    color: var(--text-muted);
    border-top: 1px solid var(--border-subtle);
    padding-top: 0.5rem;
  }

  /* Broadsheet Era Comparison */
  .era-broadsheet {
    display: grid;
    grid-template-columns: 1fr 1fr;
    border-top: 2px solid var(--text-primary);
    border-bottom: 1px solid var(--border-medium);
    background: var(--bg-surface-sunken);
  }

  .era-col {
    padding: 1.35rem 1.5rem;
  }

  .era-col + .era-col {
    border-inline-start: 1px solid var(--border-medium);
    background: var(--bg-surface-elevated);
  }

  .era-tag {
    font-family: var(--font-family-mono);
    font-size: 0.7rem;
    font-weight: 800;
    color: var(--text-muted);
  }

  .era-tag.accent {
    color: var(--accent-primary);
  }

  .era-headline {
    margin: 0.35rem 0 0.75rem;
    font-size: 1.22rem;
    font-weight: 800;
    color: var(--text-primary);
  }

  .era-list {
    margin: 0;
    padding-inline-start: 1.15rem;
    display: flex;
    flex-direction: column;
    gap: 0.55rem;
    font-size: 0.88rem;
    line-height: 1.5;
    color: var(--text-secondary);
  }

  .terminal-callout-bar {
    margin-top: 1.5rem;
    padding: 1.15rem 1.35rem;
    background: var(--bg-surface-elevated);
    border: 1px solid var(--border-medium);
    border-radius: 12px;
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 1rem;
  }

  .callout-title {
    margin: 0 0 0.25rem;
    font-size: 1.08rem;
    font-weight: 800;
  }

  .callout-desc {
    margin: 0;
    font-size: 0.86rem;
    color: var(--text-secondary);
    max-width: 62ch;
  }

  .cta-offset-btn {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    padding: 0.62rem 1.2rem;
    border-radius: 8px;
    border: 2px solid var(--text-primary);
    background: var(--bg-surface-elevated);
    color: var(--text-primary);
    font-size: 0.84rem;
    font-weight: 800;
    cursor: pointer;
    box-shadow: 4px 4px 0 0 var(--accent-primary);
    transition: background-color 0.15s ease, color 0.15s ease, border-color 0.15s ease;
  }

  .cta-offset-btn:hover {
    background: var(--accent-primary);
    border-color: var(--accent-primary);
    color: var(--btn-primary-text);
  }

  .cta-offset-btn.full-width {
    width: 100%;
  }

  /* Quantitative Terminal View */
  .terminal-view {
    display: flex;
    flex-direction: column;
    gap: 1.25rem;
  }

  .inject-toolbar {
    display: flex;
    flex-direction: column;
    gap: 0.55rem;
  }

  .inject-head {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 0.75rem;
  }

  .inject-buttons {
    display: flex;
    flex-wrap: wrap;
    gap: 0.45rem;
  }

  .inject-btn {
    display: inline-flex;
    align-items: center;
    gap: 0.4rem;
    padding: 0.4rem 0.78rem;
    border-radius: 8px;
    border: 1px solid var(--border-medium);
    background: var(--bg-surface-elevated);
    color: var(--text-primary);
    font-size: 0.78rem;
    font-weight: 700;
    cursor: pointer;
  }

  .inject-btn.is-active {
    background: var(--accent-primary);
    border-color: var(--accent-primary);
    color: var(--btn-primary-text);
  }

  .inj-code {
    font-family: var(--font-family-mono);
    font-weight: 800;
  }

  .active-shock-alert {
    padding: 0.75rem 0.95rem;
    border-radius: 10px;
    background: var(--bg-surface-sunken);
    border-inline-start: 4px solid var(--threat-critical);
    font-size: 0.84rem;
    line-height: 1.45;
  }

  .shock-impact {
    display: block;
    margin-top: 0.25rem;
    color: var(--text-secondary);
  }

  .sandbox-tabs {
    display: flex;
    flex-wrap: wrap;
    gap: 0.45rem;
    padding-bottom: 0.75rem;
    border-bottom: 1px solid var(--border-medium);
  }

  .tab-btn {
    padding: 0.45rem 0.9rem;
    border-radius: 8px;
    border: 1px solid var(--border-medium);
    background: var(--bg-surface-elevated);
    color: var(--text-secondary);
    font-size: 0.8rem;
    font-weight: 700;
    cursor: pointer;
  }

  .tab-btn.is-active {
    background: var(--accent-primary);
    border-color: var(--accent-primary);
    color: var(--btn-primary-text);
  }

  .sandbox-workspace {
    display: grid;
    grid-template-columns: minmax(0, 1.65fr) minmax(0, 0.85fr);
    gap: 1.5rem;
    align-items: start;
  }

  .sandbox-viewport,
  .viewport-section {
    min-width: 0;
  }

  .viewport-section {
    display: flex;
    flex-direction: column;
    gap: 1.15rem;
  }

  .section-intro h2 {
    margin: 0 0 0.35rem;
    font-size: 1.35rem;
    font-weight: 800;
  }

  .section-intro p {
    margin: 0;
    font-size: 0.88rem;
    color: var(--text-secondary);
    line-height: 1.5;
  }

  .archetype-kpi-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(135px, 1fr));
    border-top: 1px solid var(--border-medium);
    border-bottom: 1px solid var(--border-medium);
    padding: 0.75rem 0;
    gap: 0.75rem;
  }

  .kpi-strip-cell {
    display: flex;
    flex-direction: column;
    gap: 0.15rem;
  }

  .kpi-strip-lbl {
    font-size: 0.74rem;
    color: var(--text-muted);
    font-weight: 600;
  }

  .kpi-strip-val {
    font-family: var(--font-family-mono);
    font-size: 1.35rem;
    font-weight: 800;
  }

  .kpi-strip-val.accent { color: var(--accent-primary); }
  .kpi-strip-val.warn { color: var(--threat-critical); }

  .matrix-controls {
    display: flex;
    flex-wrap: wrap;
    gap: 0.55rem;
  }

  .search-input,
  .filter-select {
    max-width: 100%;
    min-height: 40px;
    padding: 0.45rem 0.78rem;
    border-radius: 8px;
    border: 1px solid var(--border-medium);
    background: var(--bg-surface-elevated);
    color: var(--text-primary);
    font-size: 0.86rem;
    font-family: var(--font-family-sans);
  }

  .search-input {
    flex: 1 1 220px;
  }

  .table-container {
    overflow-x: auto;
    border: 1px solid var(--border-medium);
    border-radius: 10px;
    background: var(--bg-surface-elevated);
  }

  .scoreboard-table {
    width: 100%;
    border-collapse: collapse;
    font-size: 0.82rem;
    text-align: start;
  }

  .scoreboard-table th {
    padding: 0.65rem 0.75rem;
    background: var(--bg-surface-sunken);
    border-bottom: 1px solid var(--border-medium);
    font-family: var(--font-family-mono);
    font-size: 0.7rem;
    text-transform: uppercase;
    color: var(--text-secondary);
    white-space: nowrap;
  }

  .scoreboard-table td {
    padding: 0.62rem 0.75rem;
    border-bottom: 1px solid var(--border-subtle);
    white-space: nowrap;
  }

  .scoreboard-table tbody tr {
    cursor: pointer;
  }

  .scoreboard-table tbody tr:hover {
    background: var(--bg-surface);
  }

  .scoreboard-table tbody tr.is-selected {
    background: var(--threat-sovereign-bg);
  }

  .scoreboard-table tbody tr.is-insolvent {
    background: rgba(185, 28, 28, 0.06);
  }

  .nation-cell small {
    color: var(--text-muted);
    font-family: var(--font-family-mono);
    margin-inline-start: 0.25rem;
  }

  .meter-wrap {
    display: flex;
    align-items: center;
    gap: 0.45rem;
  }

  .meter-bar {
    width: 58px;
    height: 6px;
    border-radius: 9999px;
    background: var(--bg-surface-sunken);
    overflow: hidden;
  }

  .meter-fill {
    height: 100%;
  }

  .default-tag.urgent {
    color: var(--threat-critical);
    font-weight: 800;
  }

  .archetype-tag {
    font-family: var(--font-family-mono);
    font-size: 0.66rem;
    font-weight: 800;
    padding: 0.14rem 0.45rem;
    border-radius: 6px;
    border: 1px solid;
  }

  .slider-card {
    padding: 1rem;
    border-radius: 10px;
    border: 1px solid var(--border-medium);
    background: var(--bg-surface-sunken);
    display: flex;
    flex-direction: column;
    gap: 0.55rem;
  }

  .slider-header {
    display: flex;
    flex-direction: column;
    gap: 0.15rem;
  }

  .slider-label {
    font-size: 0.88rem;
  }

  .slider-hint {
    font-size: 0.76rem;
    color: var(--text-muted);
  }

  .slider-ticks {
    display: flex;
    flex-wrap: wrap;
    justify-content: space-between;
    gap: 0.25rem 0.65rem;
    font-size: 0.72rem;
    color: var(--text-muted);
    font-family: var(--font-family-mono);
  }

  .fiscal-tiers-grid {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 0.75rem;
  }

  .fiscal-tier-card {
    padding: 0.85rem;
    border-radius: 10px;
    border: 1px solid var(--border-medium);
    background: var(--bg-surface-elevated);
    display: flex;
    flex-direction: column;
    gap: 0.55rem;
  }

  .tier-head {
    font-size: 0.78rem;
    font-weight: 800;
  }

  .tier-country-list {
    display: flex;
    flex-wrap: wrap;
    gap: 0.3rem;
  }

  .tier-chip {
    padding: 0.2rem 0.48rem;
    border-radius: 6px;
    border: 1px solid var(--border-subtle);
    background: var(--bg-surface);
    color: var(--text-primary);
    font-family: var(--font-family-mono);
    font-size: 0.72rem;
    font-weight: 700;
    cursor: pointer;
  }

  .selected-fiscal-breakdown h3 {
    margin: 0 0 0.65rem;
    font-size: 1.08rem;
  }

  .solvency-tag {
    font-family: var(--font-family-mono);
    font-size: 0.7rem;
    font-weight: 800;
    color: var(--threat-sovereign);
  }

  .solvency-tag.alert {
    color: var(--threat-critical);
  }

  .epistemic-dashboard,
  .det-row {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
    gap: 0.85rem;
    padding: 1rem;
    border-radius: 10px;
    border: 1px solid var(--border-medium);
    background: var(--bg-surface-elevated);
  }

  .epistemic-card {
    display: flex;
    flex-direction: column;
    gap: 0.25rem;
  }

  .ep-status {
    font-family: var(--font-family-mono);
    font-size: 1rem;
    font-weight: 800;
    color: var(--accent-primary);
  }

  .ep-status[data-status='IRRECONCILABLE'] {
    color: var(--threat-critical);
  }

  .deterrence-board {
    display: flex;
    flex-direction: column;
    gap: 0.75rem;
  }

  .det-verdict {
    margin: 0;
    font-size: 0.86rem;
    line-height: 1.5;
    color: var(--text-secondary);
  }

  /* Pinned Sovereign Dossier Sidebar */
  .inspector-shadow-wrap {
    min-width: 0;
    padding-inline-end: 8px;
    padding-bottom: 8px;
  }

  .sandbox-inspector {
    background: var(--bg-surface-elevated);
    border: 1px solid var(--border-medium);
    box-shadow: 8px 8px 0 0 var(--accent-primary);
    padding: 1.2rem;
    display: flex;
    flex-direction: column;
    gap: 0.9rem;
  }

  .inspector-nation {
    margin: 0.2rem 0 0;
    font-size: 1.3rem;
    font-weight: 800;
  }

  .inspector-nation small {
    font-family: var(--font-family-mono);
    font-size: 0.82rem;
    color: var(--text-muted);
    font-weight: 600;
  }

  .inspector-metrics-grid {
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 0.55rem 0.85rem;
    padding: 0.75rem 0;
    border-top: 1px solid var(--border-subtle);
    border-bottom: 1px solid var(--border-subtle);
  }

  .im-cell {
    display: flex;
    flex-direction: column;
    gap: 0.1rem;
  }

  .im-cell span {
    font-size: 0.72rem;
    color: var(--text-muted);
  }

  .im-cell strong {
    font-family: var(--font-family-mono);
    font-size: 0.98rem;
  }

  .inspector-assessment p,
  .inspector-shock-note {
    margin: 0.25rem 0 0;
    font-size: 0.82rem;
    line-height: 1.48;
    color: var(--text-secondary);
  }

  .inspector-shock-note {
    padding: 0.55rem 0.7rem;
    border-radius: 8px;
    background: var(--bg-surface-sunken);
  }

  :global([dir='rtl']) .arrow-flip {
    display: inline-block;
    transform: scaleX(-1);
  }

  @media (max-width: 960px) {
    .cockpit-grid,
    .sandbox-workspace,
    .trilemma-split {
      grid-template-columns: 1fr;
    }

    .era-broadsheet {
      grid-template-columns: 1fr;
    }

    .era-col + .era-col {
      border-inline-start: 0;
      border-top: 1px solid var(--border-medium);
    }
  }

  @media (max-width: 640px) {
    .sb-top-row {
      flex-direction: column;
      align-items: stretch;
      gap: 0.65rem;
    }

    .mode-toggle-group {
      display: grid;
      grid-template-columns: repeat(2, minmax(0, 1fr));
      grid-auto-flow: row;
      width: 100%;
      border-radius: 12px;
      padding: 0.25rem;
    }

    .mode-switch-btn {
      border-radius: 9px;
      padding: 0.5rem 0.55rem;
      font-size: 0.75rem;
    }

    .sb-bridge-link {
      white-space: normal;
    }

    .playback-controls {
      width: 100%;
    }

    .sim-play-btn {
      flex: 1;
    }

    .preset-chips-row,
    .shock-buttons-grid,
    .trilemma-choices-row,
    .fiscal-tiers-grid {
      grid-template-columns: 1fr;
    }

    .kpi-ledger-row {
      grid-template-columns: repeat(2, 1fr);
    }

    .log-ticks-row {
      grid-template-columns: repeat(3, 1fr);
    }
  }

  @media (max-width: 768px) {
    .explainer-section {
      padding-bottom: 1.5rem;
    }

    .chapter-block {
      margin-top: 2.75rem;
      padding-top: 2.25rem;
    }

    .viewport-section + .viewport-section {
      margin-top: 2.25rem;
    }
  }
</style>
