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

  // Quick-compare representative countries from hsri_layer2.json
  const quickCountryIsos = ['SGP', 'USA', 'GBR', 'DEU', 'NOR'];

  // Selected state
  let selectedIso = 'SGP';
  let blackoutHours = 72;

  $: selectedCountry = countries.find(c => c.country_iso3 === selectedIso) || countries[0];
  $: selectedName = countryNames[selectedCountry.country_iso3] || selectedCountry.country_iso3;

  // Duration presets synced identically with range slider (6h -> 720h)
  const presets = [
    { label: '12h', hours: 12 },
    { label: '24h (1d)', hours: 24 },
    { label: '48h (2d)', hours: 48 },
    { label: '72h (3d)', hours: 72 },
    { label: '7d (168h)', hours: 168 },
    { label: '14d (336h)', hours: 336 },
    { label: '30d (720h)', hours: 720 },
  ];

  // Mathematical Decoupling Decay: 1 - 2^(-t / T_half)
  $: tHalf = selectedCountry ? selectedCountry.t_half_hours : 24.0;
  $: decayFraction = 1.0 - Math.pow(2, -blackoutHours / Math.max(1.0, tHalf));
  $: decayPercent = Math.min(100, Math.max(0, decayFraction * 100));
  $: survivalPercent = Math.max(0, 100 - decayPercent);

  function formatHours(h: number): string {
    if (h >= 48) {
      const days = Math.round((h / 24) * 10) / 10;
      return `${days}d (${h}h)`;
    }
    return `${h}h`;
  }

  function formatHalfLife(h: number): string {
    return h >= 48 ? `${Math.round(h / 24)} Days` : `${h} Hours`;
  }

  // Truthful structural classification distinguishing rapid cloud-cutoff fragility from high automation + strong buffers
  function getProfileSummary(c: CountryLayer2, hours: number, survPct: number, decayPct: number) {
    const name = countryNames[c.country_iso3] || c.country_iso3;
    const rankPhrase =
      c.rank_delta_sovereignty > 0
        ? `rises +${c.rank_delta_sovereignty} places from adoption rank #${c.rank_layer1} to #${c.rank_layer2} offline`
        : c.rank_delta_sovereignty < 0
          ? `drops ${Math.abs(c.rank_delta_sovereignty)} places from adoption rank #${c.rank_layer1} to #${c.rank_layer2} offline`
          : `holds steady at rank #${c.rank_layer2} both online and offline`;

    if (c.rank_delta_sovereignty < 0 && c.t_half_hours < 240) {
      return {
        badge: 'CLOUD-RELIANT FRAGILITY',
        tone: 'critical',
        narrative: `${name} scores high on everyday software adoption (#${c.rank_layer1}), yet ${rankPhrase} because core services rely on continuous cloud connectivity (${c.t_half_hours}h buffer half-life). At ${formatHours(hours)} paused, ${decayPct.toFixed(1)}% of dependent coordination stalls, leaving ${survPct.toFixed(1)}% manual capacity.`
      };
    }

    if (c.t_half_hours >= 480) {
      return {
        badge: c.rank_delta_sovereignty >= 0 ? 'DEEP OFFLINE RESERVES' : 'STRONG MANUAL BUFFER',
        tone: 'sovereign',
        narrative: `${name} maintains a resilient ${formatHalfLife(c.t_half_hours).toLowerCase()} decoupling buffer and ${rankPhrase}. At ${formatHours(hours)} offline, ${survPct.toFixed(1)}% of manual institutional continuity stays intact (bottleneck stays long-run ${c.layer2_bottleneck.toLowerCase()}).`
      };
    }

    return {
      badge: c.rank_delta_sovereignty < 0 ? 'MODERATE BUFFER / EXPOSED' : 'BALANCED RESERVES',
      tone: survPct < 45 ? 'warning' : 'sovereign',
      narrative: `${name} carries an intermediate ${c.t_half_hours}h manual buffer and ${rankPhrase}. After ${formatHours(hours)} without cloud routing, ${survPct.toFixed(1)}% manual capacity holds while ${decayPct.toFixed(1)}% of automated workflows face strain.`
    };
  }

  $: profile = getProfileSummary(selectedCountry, blackoutHours, survivalPercent, decayPercent);

  // Sector failure thresholds relative to T_half (ordered chronologically from earliest strain to latest)
  interface Sector {
    id: string;
    name: string;
    thresholdMultiplier: number;
    description: string;
  }

  const sectors: Sector[] = [
    {
      id: 'finance',
      name: 'Payments & Settlement Clearing',
      thresholdMultiplier: 0.5,
      description: 'Card settlement rails, interbank clearing queues, and high-frequency digital payments.'
    },
    {
      id: 'telecom',
      name: 'Telecom Routing & Cloud APIs',
      thresholdMultiplier: 1.0,
      description: 'Dynamic network routing, identity tokens, and remote software gateways.'
    },
    {
      id: 'energy',
      name: 'Smart Energy & Grid Dispatch',
      thresholdMultiplier: 1.5,
      description: 'Automated substation switching, renewable load balancing, and dispatch forecasting.'
    },
    {
      id: 'health',
      name: 'Hospital Triage & Cold Chain',
      thresholdMultiplier: 2.0,
      description: 'Emergency bed scheduling, pharmaceutical cold-chain tracking, and fleet dispatch.'
    },
    {
      id: 'governance',
      name: 'Public Records & Civil Continuity',
      thresholdMultiplier: 3.0,
      description: 'Statutory benefit registries, administrative filings, and court dockets.'
    }
  ];

  // Draining Manual Reserve %: 100% at cutoff -> 50% at manual limit hour -> tapers toward 0% when overloaded
  function getSectorStatus(multiplier: number, tHalfH: number, blackoutH: number) {
    const failureH = multiplier * tHalfH;
    const ratio = blackoutH / Math.max(0.1, failureH);
    const remainingPct = Math.round(100 * Math.pow(2, -blackoutH / Math.max(0.5, failureH)));

    if (ratio < 0.55) {
      return {
        label: 'RUNNING SMOOTHLY',
        color: 'var(--threat-sovereign)',
        badgeClass: 'badge-nominal',
        remainingPct
      };
    } else if (ratio < 1.0) {
      return {
        label: 'UNDER STRAIN',
        color: 'var(--threat-warning)',
        badgeClass: 'badge-warning',
        remainingPct
      };
    } else if (ratio < 1.8) {
      return {
        label: 'FALLBACK OVERLOAD',
        color: 'var(--threat-critical)',
        badgeClass: 'badge-danger',
        remainingPct
      };
    } else {
      return {
        label: 'MANUAL LIMIT EXCEEDED',
        color: 'var(--threat-critical)',
        badgeClass: 'badge-severe',
        remainingPct
      };
    }
  }
</script>

<div class="airgap-simulator" id="airgap-simulator-root">
  <div class="sim-header">
    <span class="badge-tag">CLOUD &amp; AI OUTAGE SURVIVAL TEST &middot; 39 BENCHMARK NATIONS</span>
    <h3>If automated cloud systems pause for {formatHours(blackoutHours)}, can {selectedName} keep running manually?</h3>
    <p class="sim-desc">
      Tests how fast essential public services hit their manual fallback limits when foreign AI APIs and cloud routing go offline &mdash; comparing fast digital adopters against deeply buffered economies.
    </p>
  </div>

  <!-- Control Panel -->
  <div class="control-grid">
    <!-- Country Selector + Quick Contrast Chips -->
    <div class="control-card">
      <div class="control-head-row">
        <label for="country-select" class="control-label">Compare Nation ({countries.length} Rated)</label>
        <span class="rank-pill" class:negative={selectedCountry.rank_delta_sovereignty < 0}>
          Layer 1 #{selectedCountry.rank_layer1} &rarr; Offline #{selectedCountry.rank_layer2}
          ({selectedCountry.rank_delta_sovereignty > 0 ? `+${selectedCountry.rank_delta_sovereignty}` : selectedCountry.rank_delta_sovereignty})
        </span>
      </div>

      <div class="quick-nations" role="group" aria-label="Quick nation presets">
        {#each quickCountryIsos as iso}
          {@const item = countries.find(c => c.country_iso3 === iso)}
          {#if item}
            <button
              type="button"
              class="quick-chip"
              class:active={selectedIso === iso}
              on:click={() => (selectedIso = iso)}
            >
              {countryNames[iso]} <span>({item.t_half_hours >= 48 ? `${Math.round(item.t_half_hours / 24)}d` : `${item.t_half_hours}h`})</span>
            </button>
          {/if}
        {/each}
      </div>

      <select id="country-select" bind:value={selectedIso} class="styled-select">
        {#each countries as c}
          <option value={c.country_iso3}>
            {countryNames[c.country_iso3] || c.country_iso3} ({c.country_iso3}) &mdash; Manual half-life: {c.t_half_hours >= 48 ? `${Math.round(c.t_half_hours / 24)} days` : `${c.t_half_hours}h`}
          </option>
        {/each}
      </select>
    </div>

    <!-- Outage Duration Slider (Full 6h-720h Synced with Presets) -->
    <div class="control-card">
      <div class="slider-title-row">
        <label for="blackout-slider" class="control-label">Cloud Pause Duration (6h &ndash; 30d)</label>
        <span class="duration-display">{formatHours(blackoutHours)}</span>
      </div>
      <input
        type="range"
        id="blackout-slider"
        min="6"
        max="720"
        step="6"
        bind:value={blackoutHours}
        class="styled-range"
      />
      <div class="presets-row">
        {#each presets as p}
          <button
            type="button"
            class="preset-btn"
            class:active={blackoutHours === p.hours}
            on:click={() => (blackoutHours = p.hours)}
          >
            {p.label}
          </button>
        {/each}
      </div>
    </div>
  </div>

  <!-- Offset-Shadow Verdict Dossier -->
  <div class="kpi-shadow-wrap">
    <div class="kpi-banner" class:trap-active={profile.tone === 'critical'}>
      <div class="kpi-dossier-head">
        <span class="kpi-nation-title">{selectedName} ({selectedCountry.country_iso3}) &middot; Hour {blackoutHours} Assessment</span>
        <span class="kpi-status-pill {profile.tone}">{profile.badge}</span>
      </div>

      <div class="kpi-metrics-grid">
        <div class="kpi-col">
          <span class="kpi-label">Manual Buffer Half-Life</span>
          <span class="kpi-value text-accent">{formatHalfLife(selectedCountry.t_half_hours)}</span>
          <span class="kpi-sub">Hours until manual reserves halve</span>
        </div>

        <div class="kpi-col">
          <span class="kpi-label">Manual Continuity Left</span>
          <span class="kpi-value" class:text-success={survivalPercent >= 65} class:text-warning={survivalPercent >= 30 && survivalPercent < 65} class:text-danger={survivalPercent < 30}>
            {survivalPercent.toFixed(1)}%
          </span>
          <span class="kpi-sub">At {formatHours(blackoutHours)} offline</span>
        </div>

        <div class="kpi-col">
          <span class="kpi-label">Cloud Workflows Stalled</span>
          <span class="kpi-value">{decayPercent.toFixed(1)}%</span>
          <span class="kpi-sub">Automated functions paused</span>
        </div>

        <div class="kpi-col">
          <span class="kpi-label">Offline Sovereignty Rank</span>
          <span class="kpi-value">
            #{selectedCountry.rank_layer2}
            <small class:text-success={selectedCountry.rank_delta_sovereignty >= 0} class:text-danger={selectedCountry.rank_delta_sovereignty < 0}>
              ({selectedCountry.rank_delta_sovereignty > 0 ? `+${selectedCountry.rank_delta_sovereignty}` : selectedCountry.rank_delta_sovereignty})
            </small>
          </span>
          <span class="kpi-sub">vs. Adoption rank #{selectedCountry.rank_layer1}</span>
        </div>
      </div>

      <p class="kpi-assessment-note">{profile.narrative}</p>
    </div>
  </div>

  <!-- Chronological Draining Sector Cascade -->
  <div class="sectors-section">
    <div class="section-title-row">
      <h4>What Breaks First? Remaining Manual Reserve at Hour {blackoutHours}</h4>
      <span class="legend-note">Bars drain 100% &rarr; 0% against T_half = {formatHalfLife(selectedCountry.t_half_hours)}</span>
    </div>

    <div class="sectors-list">
      {#each sectors as sec, idx}
        {@const failThresholdH = sec.thresholdMultiplier * selectedCountry.t_half_hours}
        {@const status = getSectorStatus(sec.thresholdMultiplier, selectedCountry.t_half_hours, blackoutHours)}
        <div class="sector-row" style="border-inline-start: 4px solid {status.color};">
          <div class="sector-card-top">
            <div class="sec-meta">
              <span class="sec-step">0{idx + 1}</span>
              <span class="sec-name">{sec.name}</span>
              <span class="sec-threshold">Manual limit: {formatHours(failThresholdH)}</span>
            </div>
            <div class="sec-status-right">
              <span class="sec-pct">{status.remainingPct}% left</span>
              <span class="status-badge {status.badgeClass}">{status.label}</span>
            </div>
          </div>
          <p class="sec-desc">{sec.description}</p>
          <div class="reserve-track" aria-hidden="true">
            <div
              class="reserve-fill"
              style="width: {Math.max(3, status.remainingPct)}%; background-color: {status.color};"
            ></div>
          </div>
        </div>
      {/each}
    </div>
  </div>

  <details class="airgap-method">
    <summary>&#9432; Model methodology &amp; formula details ({selectedCountry.country_iso3})</summary>
    <p>
      Uses exponential decoupling decay <code>1 - 2^(-t / T_half)</code> from HSRI Layer 2 metrics (<code>T_half = {selectedCountry.t_half_hours}h</code>, <code>V_ASI = {selectedCountry.v_asi.toFixed(3)}</code>, Primary Bottleneck: <code>{selectedCountry.layer2_bottleneck}</code>).
    </p>
  </details>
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

  .control-head-row {
    display: flex;
    flex-wrap: wrap;
    justify-content: space-between;
    align-items: center;
    gap: 0.45rem;
  }

  .rank-pill {
    font-family: var(--font-family-mono);
    font-size: 0.72rem;
    font-weight: 800;
    color: var(--threat-sovereign);
  }

  .rank-pill.negative {
    color: var(--threat-critical);
  }

  .quick-nations {
    display: flex;
    flex-wrap: wrap;
    gap: 0.35rem;
  }

  .quick-chip {
    background: var(--bg-surface-elevated);
    border: 1px solid var(--border-medium);
    color: var(--text-primary);
    font-size: 0.75rem;
    font-weight: 700;
    padding: 0.32rem 0.58rem;
    border-radius: 4px;
    cursor: pointer;
    transition: border-color 0.15s, background-color 0.15s, color 0.15s;
  }

  .quick-chip span {
    font-family: var(--font-family-mono);
    font-weight: 600;
    opacity: 0.85;
  }

  .quick-chip:hover {
    border-color: var(--accent-primary);
  }

  .quick-chip.active {
    background: var(--accent-primary);
    border-color: var(--accent-primary);
    color: var(--btn-primary-text);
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
    font-size: 0.86rem;
    font-weight: 600;
    cursor: pointer;
    outline: none;
    transition: border-color 0.15s;
  }

  .styled-select:focus {
    border-color: var(--accent-primary);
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
    gap: 0.35rem;
  }

  .preset-btn {
    background: var(--bg-surface-elevated);
    border: 1px solid var(--border-medium);
    color: var(--text-secondary);
    font-family: var(--font-family-mono);
    font-size: 0.74rem;
    font-weight: 700;
    padding: 0.3rem 0.55rem;
    border-radius: 4px;
    cursor: pointer;
    transition: all 0.15s;
  }

  .preset-btn:hover {
    color: var(--text-primary);
    border-color: var(--accent-primary);
  }

  .preset-btn.active {
    background: var(--text-primary);
    border-color: var(--text-primary);
    color: var(--text-inverted);
  }

  .kpi-shadow-wrap {
    padding-inline-end: 8px;
    padding-bottom: 8px;
    margin-bottom: 1.75rem;
  }

  .kpi-banner {
    background: var(--bg-surface-elevated);
    border: 1px solid var(--border-medium);
    box-shadow: 8px 8px 0 0 var(--accent-primary);
    padding: 1.2rem 1.25rem;
    display: flex;
    flex-direction: column;
    gap: 1rem;
  }

  .kpi-banner.trap-active {
    box-shadow: 8px 8px 0 0 var(--threat-critical);
  }

  .kpi-dossier-head {
    display: flex;
    flex-wrap: wrap;
    justify-content: space-between;
    align-items: center;
    gap: 0.5rem;
    padding-bottom: 0.65rem;
    border-bottom: 1px solid var(--border-subtle);
  }

  .kpi-nation-title {
    font-family: var(--font-family-mono);
    font-size: 0.76rem;
    font-weight: 800;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    color: var(--accent-primary);
  }

  .kpi-status-pill {
    font-family: var(--font-family-mono);
    font-size: 0.7rem;
    font-weight: 800;
    padding: 0.18rem 0.6rem;
    border-radius: 4px;
    border: 1px solid;
  }

  .kpi-status-pill.critical {
    background: var(--threat-critical-bg);
    color: var(--threat-critical);
    border-color: var(--threat-critical);
  }

  .kpi-status-pill.warning {
    background: var(--threat-warning-bg);
    color: var(--threat-warning);
    border-color: var(--threat-warning);
  }

  .kpi-status-pill.sovereign {
    background: var(--threat-sovereign-bg);
    color: var(--threat-sovereign);
    border-color: var(--threat-sovereign);
  }

  .kpi-metrics-grid {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 1rem;
  }

  @media (max-width: 900px) {
    .kpi-metrics-grid {
      grid-template-columns: 1fr 1fr;
    }
  }

  @media (max-width: 500px) {
    .kpi-metrics-grid {
      grid-template-columns: 1fr;
    }
  }

  .kpi-col {
    display: flex;
    flex-direction: column;
    gap: 0.22rem;
  }

  .kpi-label {
    font-family: var(--font-family-mono);
    font-size: 0.7rem;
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

  .kpi-value small {
    font-size: 0.84rem;
    font-weight: 800;
  }

  .kpi-sub {
    font-size: 0.76rem;
    color: var(--text-secondary);
  }

  .kpi-assessment-note {
    margin: 0;
    padding: 0.8rem 0.95rem;
    background: var(--bg-surface-sunken);
    border: 1px solid var(--border-subtle);
    border-radius: 4px;
    font-size: 0.86rem;
    line-height: 1.5;
    color: var(--text-secondary);
  }

  .text-accent { color: var(--accent-primary); }
  .text-danger { color: var(--threat-critical); }
  .text-warning { color: var(--threat-warning); }
  .text-success { color: var(--threat-sovereign); }

  .sectors-section {
    margin-bottom: 1.35rem;
  }

  .section-title-row {
    display: flex;
    flex-wrap: wrap;
    justify-content: space-between;
    align-items: baseline;
    gap: 0.5rem;
    margin-bottom: 0.85rem;
  }

  .section-title-row h4 {
    font-size: 1.1rem;
    font-weight: 800;
    margin: 0;
    color: var(--text-primary);
  }

  .legend-note {
    font-family: var(--font-family-mono);
    font-size: 0.76rem;
    color: var(--text-muted);
  }

  .sectors-list {
    border: 1px solid var(--border-medium);
    background: var(--bg-surface);
  }

  .sector-row {
    padding: 0.95rem 1.15rem;
    border-bottom: 1px solid var(--border-subtle);
    display: flex;
    flex-direction: column;
    gap: 0.42rem;
  }

  .sector-row:last-child {
    border-bottom: 0;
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
    gap: 0.5rem;
  }

  .sec-step {
    font-family: var(--font-family-mono);
    font-size: 0.74rem;
    font-weight: 800;
    color: var(--accent-primary);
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

  .sec-status-right {
    display: flex;
    align-items: center;
    gap: 0.55rem;
  }

  .sec-pct {
    font-family: var(--font-family-mono);
    font-size: 0.78rem;
    font-weight: 800;
    color: var(--text-primary);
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
    padding: 0.18rem 0.52rem;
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

  .reserve-track {
    height: 9px;
    background: var(--bg-surface-sunken);
    border: 1px solid var(--border-subtle);
    border-radius: 2px;
    overflow: hidden;
    margin-top: 0.2rem;
  }

  .reserve-fill {
    height: 100%;
    transition: width 0.25s ease, background-color 0.25s ease;
  }

  .airgap-method {
    font-size: 0.8rem;
    color: var(--text-secondary);
  }

  .airgap-method summary {
    cursor: pointer;
    font-weight: 700;
    color: var(--text-secondary);
  }

  .airgap-method p {
    margin: 0.5rem 0 0;
    padding: 0.75rem 0.9rem;
    background: var(--bg-surface-sunken);
    border: 1px solid var(--border-subtle);
    border-radius: 4px;
    line-height: 1.5;
  }

  .airgap-method code {
    font-family: var(--font-family-mono);
    font-size: 0.76rem;
    color: var(--text-primary);
  }

  @media (max-width: 640px) {
    .airgap-simulator {
      padding: 1rem;
    }
    .sector-row {
      padding: 0.85rem;
    }
  }
</style>
