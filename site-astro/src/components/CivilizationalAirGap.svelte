<script lang="ts">
  import layer2Data from '../data/hsri_layer2.json';

  interface CountryLayer2 {
    country_iso3: string;
    overall_score: number;
    h_layer1: number;
    h_layer2: number;
    v_asi: number;
    rank_layer1: number;
    rank_layer2: number;
    rank_delta_sovereignty: number;
    t_half_hours: number;
    vsr: number;
    v_coord: number;
    p5_epistemic: number;
    p6_decoupling: number;
    p7_coordination: number;
    p8_post_labor: number;
    layer2_bottleneck: string;
    fragility_tier: string;
    high_compute_trap: boolean;
  }

  // Country name mapping
  const countryNames: Record<string, string> = {
    NOR: 'Norway', FIN: 'Finland', ISL: 'Iceland', DNK: 'Denmark', SWE: 'Sweden',
    AUT: 'Austria', DEU: 'Germany', NLD: 'Netherlands', CHE: 'Switzerland', CAN: 'Canada',
    NZL: 'New Zealand', AUS: 'Australia', JPN: 'Japan', GBR: 'United Kingdom', FRA: 'France',
    IRL: 'Ireland', BEL: 'Belgium', EST: 'Estonia', LUX: 'Luxembourg', ESP: 'Spain',
    ITA: 'Italy', PRT: 'Portugal', CZE: 'Czech Republic', SVN: 'Slovenia', POL: 'Poland',
    SVK: 'Slovakia', LTU: 'Lithuania', LVA: 'Latvia', GRC: 'Greece', CYP: 'Cyprus',
    MLT: 'Malta', HUN: 'Hungary', BGR: 'Bulgaria', ROU: 'Romania', MKD: 'North Macedonia',
    ISR: 'Israel', KOR: 'South Korea', USA: 'United States', SGP: 'Singapore', HKG: 'Hong Kong'
  };

  const countries: CountryLayer2[] = (layer2Data as CountryLayer2[]).sort((a, b) => {
    const nameA = countryNames[a.country_iso3] || a.country_iso3;
    const nameB = countryNames[b.country_iso3] || b.country_iso3;
    return nameA.localeCompare(nameB);
  });

  // Selected state
  let selectedIso = 'SGP';
  let blackoutHours = 72;

  $: selectedCountry = countries.find(c => c.country_iso3 === selectedIso) || countries[0];

  // Duration presets
  const presets = [
    { label: '12 Hours', hours: 12 },
    { label: '24 Hours', hours: 24 },
    { label: '48 Hours', hours: 48 },
    { label: '72 Hours (Default)', hours: 72 },
    { label: '7 Days (168h)', hours: 168 },
    { label: '30 Days (720h)', hours: 720 },
  ];

  // Mathematical Decoupling Decay: 1 - 2^(-t / T_half)
  $: tHalf = selectedCountry ? selectedCountry.t_half_hours : 24.0;
  $: decayFraction = 1.0 - Math.pow(2, -blackoutHours / Math.max(1.0, tHalf));
  $: decayPercent = Math.min(100, Math.max(0, decayFraction * 100));
  $: survivalPercent = Math.max(0, 100 - decayPercent);

  // Sector failure thresholds relative to T_half
  interface Sector {
    id: string;
    name: string;
    thresholdMultiplier: number;
    description: string;
  }

  const sectors: Sector[] = [
    {
      id: 'finance',
      name: 'Financial Settlement & Clearing',
      thresholdMultiplier: 0.5,
      description: 'High-frequency algorithmic liquidity provision, clearing houses, and cross-border payment settlement.'
    },
    {
      id: 'telecom',
      name: 'Telecommunications & Cloud Mesh',
      thresholdMultiplier: 1.0,
      description: 'Dynamic traffic routing, autonomous peering, edge microservices, and remote API gateways.'
    },
    {
      id: 'energy',
      name: 'Smart Energy & Grid Dispatch',
      thresholdMultiplier: 1.5,
      description: 'Renewable intermittency balancing, automated substation switching, and load forecasting.'
    },
    {
      id: 'health',
      name: 'Emergency Health & Supply Chains',
      thresholdMultiplier: 2.0,
      description: 'Hospital bed allocation triage, pharmaceutical cold-chain logistics, and automated dispatch.'
    },
    {
      id: 'governance',
      name: 'Institutional & Civil Continuity',
      thresholdMultiplier: 3.0,
      description: 'Administrative decision registries, emergency statutory enforcement, and judicial scheduling.'
    }
  ];

  function getSectorStatus(multiplier: number, tHalfH: number, blackoutH: number) {
    const failureH = multiplier * tHalfH;
    const ratio = blackoutH / Math.max(0.1, failureH);

    if (ratio < 0.6) {
      return { label: 'OPERATIONAL', color: '#10b981', badgeClass: 'badge-nominal', progress: ratio * 100 };
    } else if (ratio < 1.0) {
      return { label: 'DEGRADED', color: '#f59e0b', badgeClass: 'badge-warning', progress: ratio * 100 };
    } else if (ratio < 2.0) {
      return { label: 'CRITICAL FAILURE', color: '#ef4444', badgeClass: 'badge-danger', progress: 100 };
    } else {
      return { label: 'CATASTROPHIC COLLAPSE', color: '#7f1d1d', badgeClass: 'badge-severe', progress: 100 };
    }
  }
</script>

<div class="airgap-simulator" id="airgap-simulator-root">
  <div class="sim-header">
    <div class="header-titles">
      <div class="badge-tag">LAYER 2 EMPIRICAL SIMULATOR</div>
      <h3>Civilizational Air-Gap Decoupling Simulator</h3>
      <p class="sim-desc">
        Simulates an abrupt, zero-notice synthetic intelligence network severance (72-Hour Air-Gap Scenario).
        Measures the empirical cascading collapse of critical institutional infrastructure under national
        Decoupling Half-Life (T_half) constraints.
      </p>
    </div>
  </div>

  <!-- Control Controls Panel -->
  <div class="control-grid">
    <!-- Country Selector -->
    <div class="control-card">
      <label for="country-select" class="control-label">Target Nation (39 Benchmark Nations):</label>
      <select id="country-select" bind:value={selectedIso} class="styled-select">
        {#each countries as c}
          <option value={c.country_iso3}>
            {countryNames[c.country_iso3] || c.country_iso3} ({c.country_iso3}) — T_half: {c.t_half_hours >= 720 ? `${Math.round(c.t_half_hours / 24)} days` : `${c.t_half_hours}h`}
          </option>
        {/each}
      </select>
      <div class="country-meta">
        <span class="meta-item">
          <strong>Adoption Rank (Layer 1):</strong> #{selectedCountry.rank_layer1}
        </span>
        <span class="meta-item">
          <strong>Sovereignty Rank (Layer 2):</strong> #{selectedCountry.rank_layer2}
        </span>
        <span class="meta-item rank-delta" class:negative={selectedCountry.rank_delta_sovereignty < 0}>
          <strong>Rank Shift:</strong> {selectedCountry.rank_delta_sovereignty > 0 ? `+${selectedCountry.rank_delta_sovereignty}` : selectedCountry.rank_delta_sovereignty}
        </span>
      </div>
    </div>

    <!-- Blackout Duration Slider -->
    <div class="control-card">
      <div class="slider-title-row">
        <span class="control-label">Synthetic Blackout Duration:</span>
        <span class="duration-display">{blackoutHours} Hours ({Math.round((blackoutHours / 24) * 10) / 10} Days)</span>
      </div>
      <input
        type="range"
        id="blackout-slider"
        min="6"
        max="336"
        step="6"
        bind:value={blackoutHours}
        class="styled-range"
      />
      <div class="presets-row">
        {#each presets as p}
          <button
            class="preset-btn"
            class:active={blackoutHours === p.hours}
            on:click={() => blackoutHours = p.hours}
          >
            {p.label}
          </button>
        {/each}
      </div>
    </div>
  </div>

  <!-- Simulation KPI Banner -->
  <div class="kpi-shadow-wrap">
    <div class="kpi-banner" class:trap-active={selectedCountry.high_compute_trap}>
    <div class="kpi-col">
      <span class="kpi-label">Decoupling Half-Life (T_half)</span>
      <span class="kpi-value text-accent">
        {selectedCountry.t_half_hours >= 720 ? `${Math.round(selectedCountry.t_half_hours / 24)} Days` : `${selectedCountry.t_half_hours} Hours`}
      </span>
      <span class="kpi-sub">Critical institutional decay halving interval</span>
    </div>

    <div class="kpi-col">
      <span class="kpi-label">Systemic Operational Decay</span>
      <span class="kpi-value" class:text-danger={decayPercent > 50} class:text-warning={decayPercent > 20 && decayPercent <= 50} class:text-success={decayPercent <= 20}>
        {decayPercent.toFixed(1)}%
      </span>
      <span class="kpi-sub">Autonomous functions rendered non-operational</span>
    </div>

    <div class="kpi-col">
      <span class="kpi-label">Residual Unassisted Agency</span>
      <span class="kpi-value" class:text-success={survivalPercent >= 70} class:text-warning={survivalPercent >= 30 && survivalPercent < 70} class:text-danger={survivalPercent < 30}>
        {survivalPercent.toFixed(1)}%
      </span>
      <span class="kpi-sub">Human unassisted operational capacity</span>
    </div>

      <div class="kpi-col">
        <span class="kpi-label">Vulnerability Trap Alert</span>
        <span class="kpi-value" class:text-danger={selectedCountry.high_compute_trap}>
          {selectedCountry.high_compute_trap ? 'TRAP DETECTED' : 'BALANCED BUFFER'}
        </span>
        <span class="kpi-sub">V_ASI: {selectedCountry.v_asi.toFixed(3)}</span>
      </div>
    </div>
  </div>

  <!-- Sector Failure Cascading Breakdown -->
  <div class="sectors-section">
    <div class="section-title-row">
      <h4>Infrastructure Sector Failure Sequence (t = {blackoutHours}h)</h4>
      <span class="legend-note">Calculated against T_half = {selectedCountry.t_half_hours}h</span>
    </div>

    <div class="sectors-grid">
      {#each sectors as sec}
        {@const status = getSectorStatus(sec.thresholdMultiplier, selectedCountry.t_half_hours, blackoutHours)}
        {@const failThresholdH = sec.thresholdMultiplier * selectedCountry.t_half_hours}
        <div class="sector-card" style="border-left: 4px solid {status.color};">
          <div class="sector-card-top">
            <div class="sec-meta">
              <span class="sec-name">{sec.name}</span>
              <span class="sec-threshold">Failure Threshold: {failThresholdH >= 24 ? `${Math.round(failThresholdH / 24 * 10) / 10}d` : `${failThresholdH}h`}</span>
            </div>
            <span class="status-badge {status.badgeClass}">{status.label}</span>
          </div>
          <p class="sec-desc">{sec.description}</p>
          <div class="stress-bar-wrapper">
            <div class="stress-bar-fill" style="width: {Math.min(100, (blackoutHours / Math.max(0.1, failThresholdH)) * 100)}%; background-color: {status.color};"></div>
          </div>
          <div class="stress-bar-labels">
            <span>0h (Cutoff)</span>
            <span>Threshold: {failThresholdH}h</span>
            <span>Active: {blackoutHours}h</span>
          </div>
        </div>
      {/each}
    </div>
  </div>

  <!-- Analytical Takeaway Drawer -->
  <div class="analysis-box">
    <div class="analysis-header">
      <span class="analysis-tag">ECONOMETRIC FINDING</span>
      <h5>The High-Compute Decoupling Asymmetry</h5>
    </div>
    <p>
      {#if selectedCountry.high_compute_trap}
        <strong>{countryNames[selectedCountry.country_iso3] || selectedCountry.country_iso3}</strong> exhibits an acute 
        <em>High-Compute Vulnerability Trap</em>. While ranking <strong>#{selectedCountry.rank_layer1}</strong> in conventional AI adoption 
        due to massive compute density and digital infrastructure, its Civilizational Decoupling Half-Life is only 
        <strong>{selectedCountry.t_half_hours} hours</strong>. In an unannounced 72-hour air-gap scenario, over 
        <strong>{decayPercent.toFixed(1)}%</strong> of systemic administrative and financial coordination fails, dropping it to 
        <strong>#{selectedCountry.rank_layer2}</strong> in global sovereign survival capability.
      {:else}
        <strong>{countryNames[selectedCountry.country_iso3] || selectedCountry.country_iso3}</strong> maintains 
        resilient sovereign reserves with a Decoupling Half-Life of <strong>{selectedCountry.t_half_hours >= 720 ? `${Math.round(selectedCountry.t_half_hours / 24)} days` : `${selectedCountry.t_half_hours} hours`}</strong>. 
        Its deep analog fallback protocols, decentralized energy balancing, and robust unassisted human institutional agency 
        limit 72-hour operational degradation to just <strong>{decayPercent.toFixed(1)}%</strong>, preserving sovereign continuity.
      {/if}
    </p>
  </div>
</div>

<style>
  .airgap-simulator {
    background: var(--bg-surface-elevated);
    border: 1px solid var(--border-medium);
    border-radius: 6px;
    padding: 1.5rem;
    color: var(--text-primary);
    font-family: inherit;
    margin: 0;
  }

  .badge-tag {
    display: inline-block;
    font-family: var(--font-family-mono);
    font-size: 0.72rem;
    font-weight: 800;
    letter-spacing: 0.08em;
    color: var(--accent-primary);
    margin-bottom: 0.4rem;
  }

  .sim-header h3 {
    font-size: clamp(1.25rem, 2.2vw, 1.65rem);
    font-weight: 800;
    margin: 0 0 0.45rem 0;
    color: var(--text-primary);
    letter-spacing: -0.02em;
  }

  .sim-desc {
    color: var(--text-secondary);
    font-size: 0.92rem;
    line-height: 1.55;
    max-width: 72ch;
    margin: 0;
  }

  .control-grid {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 1.15rem;
    margin: 1.5rem 0;
  }

  @media (max-width: 768px) {
    .control-grid {
      grid-template-columns: 1fr;
    }
  }

  .control-card {
    background: var(--bg-surface-sunken);
    border: 1px solid var(--border-medium);
    border-radius: 6px;
    padding: 1.1rem;
    display: flex;
    flex-direction: column;
    gap: 0.7rem;
  }

  .control-label {
    font-size: 0.84rem;
    font-weight: 700;
    color: var(--text-primary);
  }

  .styled-select {
    background: var(--bg-surface-elevated);
    color: var(--text-primary);
    border: 1px solid var(--border-medium);
    border-radius: 6px;
    padding: 0.55rem 0.75rem;
    font-size: 0.9rem;
    font-weight: 600;
    cursor: pointer;
    outline: none;
    transition: border-color 0.15s;
  }

  .styled-select:focus {
    border-color: var(--accent-primary);
  }

  .country-meta {
    display: flex;
    flex-wrap: wrap;
    gap: 0.65rem;
    font-size: 0.78rem;
    color: var(--text-secondary);
  }

  .rank-delta {
    color: var(--threat-sovereign);
    font-weight: 700;
  }

  .rank-delta.negative {
    color: var(--threat-critical);
  }

  .slider-title-row {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 0.5rem;
  }

  .duration-display {
    font-family: var(--font-family-mono);
    font-size: 0.92rem;
    font-weight: 800;
    color: var(--accent-primary);
  }

  .styled-range {
    width: 100%;
    accent-color: var(--accent-primary);
    cursor: pointer;
  }

  .presets-row {
    display: flex;
    flex-wrap: wrap;
    gap: 0.4rem;
  }

  .preset-btn {
    background: var(--bg-surface-elevated);
    border: 1px solid var(--border-medium);
    color: var(--text-secondary);
    font-size: 0.75rem;
    font-weight: 600;
    padding: 0.28rem 0.55rem;
    border-radius: 4px;
    cursor: pointer;
    transition: all 0.15s;
  }

  .preset-btn:hover {
    color: var(--text-primary);
    border-color: var(--accent-primary);
  }

  .preset-btn.active {
    background: var(--accent-primary);
    border-color: var(--accent-primary);
    color: var(--btn-primary-text);
    font-weight: 700;
  }

  .kpi-shadow-wrap {
    padding-inline-end: 8px;
    padding-bottom: 8px;
    margin-bottom: 1.75rem;
  }

  .kpi-banner {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    background: var(--bg-surface-elevated);
    border: 1px solid var(--border-medium);
    box-shadow: 8px 8px 0 0 var(--accent-primary);
    padding: 1.15rem 1.25rem;
    gap: 1rem;
  }

  @media (max-width: 900px) {
    .kpi-banner {
      grid-template-columns: 1fr 1fr;
    }
  }

  @media (max-width: 500px) {
    .kpi-banner {
      grid-template-columns: 1fr;
    }
  }

  .kpi-banner.trap-active {
    box-shadow: 8px 8px 0 0 var(--threat-critical);
  }

  .kpi-col {
    display: flex;
    flex-direction: column;
    gap: 0.25rem;
  }

  .kpi-label {
    font-family: var(--font-family-mono);
    font-size: 0.72rem;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    color: var(--text-muted);
    font-weight: 700;
  }

  .kpi-value {
    font-family: var(--font-family-mono);
    font-size: 1.4rem;
    font-weight: 800;
    color: var(--text-primary);
  }

  .kpi-sub {
    font-size: 0.76rem;
    color: var(--text-secondary);
  }

  .text-accent { color: var(--accent-primary); }
  .text-danger { color: var(--threat-critical); }
  .text-warning { color: var(--threat-warning); }
  .text-success { color: var(--threat-sovereign); }

  .sectors-section {
    margin-bottom: 1.75rem;
  }

  .section-title-row {
    display: flex;
    flex-wrap: wrap;
    justify-content: space-between;
    align-items: baseline;
    gap: 0.5rem;
    margin-bottom: 0.9rem;
  }

  .section-title-row h4 {
    font-size: 1.1rem;
    font-weight: 800;
    margin: 0;
    color: var(--text-primary);
  }

  .legend-note {
    font-family: var(--font-family-mono);
    font-size: 0.78rem;
    color: var(--text-muted);
  }

  .sectors-grid {
    display: flex;
    flex-direction: column;
    gap: 0.85rem;
  }

  .sector-card {
    background: var(--bg-surface);
    border: 1px solid var(--border-subtle);
    border-radius: 6px;
    padding: 0.95rem 1.15rem;
    display: flex;
    flex-direction: column;
    gap: 0.45rem;
  }

  .sector-card-top {
    display: flex;
    flex-wrap: wrap;
    justify-content: space-between;
    align-items: center;
    gap: 0.5rem;
  }

  .sec-meta {
    display: flex;
    flex-wrap: wrap;
    align-items: baseline;
    gap: 0.65rem;
  }

  .sec-name {
    font-size: 0.94rem;
    font-weight: 800;
    color: var(--text-primary);
  }

  .sec-threshold {
    font-family: var(--font-family-mono);
    font-size: 0.74rem;
    color: var(--text-muted);
  }

  .sec-desc {
    font-size: 0.84rem;
    color: var(--text-secondary);
    margin: 0;
    line-height: 1.45;
  }

  .status-badge {
    font-family: var(--font-family-mono);
    font-size: 0.7rem;
    font-weight: 700;
    letter-spacing: 0.04em;
    padding: 0.2rem 0.55rem;
    border-radius: 4px;
    text-transform: uppercase;
  }

  .badge-nominal {
    background: var(--threat-sovereign-bg);
    color: var(--threat-sovereign);
  }

  .badge-warning {
    background: var(--threat-warning-bg);
    color: var(--threat-warning);
  }

  .badge-danger {
    background: var(--threat-critical-bg);
    color: var(--threat-critical);
  }

  .badge-severe {
    background: var(--threat-critical-bg);
    color: var(--threat-critical);
    border: 1px solid var(--threat-critical);
  }

  .stress-bar-wrapper {
    height: 8px;
    background: var(--bg-surface-sunken);
    border-radius: 2px;
    overflow: hidden;
    margin-top: 0.25rem;
  }

  .stress-bar-fill {
    height: 100%;
    transition: width 0.3s ease;
  }

  .stress-bar-labels {
    display: flex;
    justify-content: space-between;
    font-family: var(--font-family-mono);
    font-size: 0.7rem;
    color: var(--text-muted);
  }

  .analysis-box {
    background: var(--bg-surface-sunken);
    border: 1px solid var(--border-medium);
    border-radius: 6px;
    padding: 1.15rem;
  }

  .analysis-header {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 0.65rem;
    margin-bottom: 0.5rem;
  }

  .analysis-tag {
    font-family: var(--font-family-mono);
    font-size: 0.7rem;
    font-weight: 800;
    color: var(--accent-primary);
    background: var(--bg-surface-elevated);
    border: 1px solid var(--border-medium);
    padding: 0.16rem 0.5rem;
    border-radius: 4px;
  }

  .analysis-header h5 {
    font-size: 0.96rem;
    font-weight: 800;
    color: var(--text-primary);
    margin: 0;
  }

  .analysis-box p {
    font-size: 0.88rem;
    color: var(--text-secondary);
    line-height: 1.55;
    margin: 0;
  }

  .analysis-box em {
    color: var(--threat-critical);
    font-style: normal;
    font-weight: 700;
  }

  @media (max-width: 640px) {
    .airgap-simulator {
      padding: 1rem;
    }
  }
</style>
