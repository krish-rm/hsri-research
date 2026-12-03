<script lang="ts">
  import precursorSummary from '../data/precursor_summary.json';
  import autonomyData from '../data/autonomy_seismometer.json';
  import asiPrecursors from '../data/asi_precursors.json';
  import layer2Data from '../data/hsri_layer2.json';
  import CivilizationalAirGap from './CivilizationalAirGap.svelte';
  import TelemetryUptimeBadge from './TelemetryUptimeBadge.svelte';
  import VerificationHorizonChart from './VerificationHorizonChart.svelte';

  const base = (import.meta.env.BASE_URL || '').replace(/\/$/, '');

  // Three plain tabs preserving full tool depth
  let activeTab: 'visuals' | 'signs' | 'backup' = 'visuals';

  // Layman status mapping matching Homepage Decision #1 (Steady / Stirring / Rising)
  const overallScore = Number(precursorSummary.master_precursor_threat_score ?? 8.44);
  const pulseWord = overallScore < 4.0 ? 'Steady' : overallScore < 7.0 ? 'Stirring' : 'Rising';

  // Radial gauge needle angle: 0 -> -90deg (left), 10 -> +90deg (right)
  const needleDeg = -90 + (Math.min(10, Math.max(0, overallScore)) / 10) * 180;

  // Real metrics from precursor_summary & autonomy_seismometer
  const s1 = precursorSummary.stream_1_autonomy_seismometer;
  const s2 = precursorSummary.stream_2_latent_drift_detector;
  const s3 = precursorSummary.stream_3_verification_wedge;

  const m2mDots = Math.round(s1.m2m_share * 100); // 64 of 100
  const readableBlocks = Math.round(s2.human_parseability * 10); // 3 of 10
  const series = autonomyData.timeseries || [];
  const milestones = autonomyData.milestones || [];
  let selectedMilestoneId = milestones[milestones.length - 1]?.milestone_id || 'MS-2026-02';

  $: activeMilestone = milestones.find((m: any) => m.milestone_id === selectedMilestoneId) || milestones[milestones.length - 1];

  // Historical Seismograph Trajectory SVG curve (17 points from 2023-01 to 2026-10)
  const TW = 640;
  const TH = 158;
  const tPadL = 54;
  const tPadR = 30;
  const tPadT = 16;
  const tPadB = 28;
  const tX = (i: number) => tPadL + (i / Math.max(1, series.length - 1)) * (TW - tPadL - tPadR);
  const tY = (score: number) => TH - tPadB - (Math.min(10, Math.max(0, score)) / 10) * (TH - tPadT - tPadB);
  const trendPolyline = series.map((pt: any, i: number) => `${tX(i).toFixed(1)},${tY(pt.seismograph_score).toFixed(1)}`).join(' ');
  const trendArea = series.length
    ? `M ${tX(0).toFixed(1)},${(TH - tPadB).toFixed(1)} L ${trendPolyline} L ${tX(series.length - 1).toFixed(1)},${(TH - tPadB).toFixed(1)} Z`
    : '';

  // Battery comparison (Singapore vs Norway) from hsri_layer2.json
  const sgpEntry = layer2Data.find((c: any) => c.country_iso3 === 'SGP');
  const norEntry = layer2Data.find((c: any) => c.country_iso3 === 'NOR');

  // 14 Early Warning Signs filters
  let signStatusFilter: 'all' | 'red' | 'amber' | 'green' = 'all';
  let signSearch = '';
  let selectedSignId = asiPrecursors[0]?.id || 'PREC-001';

  const countRed = asiPrecursors.filter(p => p.status_color === 'red').length;
  const countAmber = asiPrecursors.filter(p => p.status_color === 'amber').length;
  const countGreen = asiPrecursors.filter(p => p.status_color === 'green').length;

  $: filteredSigns = asiPrecursors.filter(p => {
    const okStatus = signStatusFilter === 'all' || p.status_color === signStatusFilter;
    const okQ = !signSearch.trim() ||
      p.id.toLowerCase().includes(signSearch.toLowerCase()) ||
      p.description.toLowerCase().includes(signSearch.toLowerCase());
    return okStatus && okQ;
  });

  $: selectedSign = asiPrecursors.find(p => p.id === selectedSignId) || asiPrecursors[0];

  function plainStatusLabel(color: string) {
    if (color === 'red') return 'Happening today';
    if (color === 'amber') return 'Early signs appearing';
    return 'Being watched';
  }

  function openBackupTest() {
    activeTab = 'backup';
    if (typeof document !== 'undefined') {
      document.getElementById('seismograph-root')?.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }
  }
</script>

<div class="seismo-shell" id="seismograph-root">
  <!-- UNIFIED EDITORIAL MASTHEAD + OFFSET SPEEDOMETER DOSSIER -->
  <header class="seismo-masthead">
    <div class="seismo-top-row">
      <span class="seismo-kicker">
        <span class="kicker-dot" aria-hidden="true"></span>
        <a href={base ? `${base}/` : '/'}>Home</a>
        <span class="kicker-sep" aria-hidden="true">/</span>
        <span>Live Pace Tracker &middot; {asiPrecursors.length} Signals</span>
      </span>

      <div class="visual-tabs" role="tablist" aria-label="Choose visual view">
        <button
          type="button"
          role="tab"
          aria-selected={activeTab === 'visuals'}
          class="vtab"
          class:active={activeTab === 'visuals'}
          on:click={() => (activeTab = 'visuals')}
        >
          Visual Charts
        </button>
        <button
          type="button"
          role="tab"
          aria-selected={activeTab === 'signs'}
          class="vtab"
          class:active={activeTab === 'signs'}
          on:click={() => (activeTab = 'signs')}
        >
          <span>14 Early Signs</span>
          <span class="vtab-pill">{countRed}</span>
        </button>
        <button
          type="button"
          role="tab"
          aria-selected={activeTab === 'backup'}
          class="vtab"
          class:active={activeTab === 'backup'}
          on:click={() => (activeTab = 'backup')}
        >
          Backup Test
        </button>
      </div>
    </div>

    <div class="seismo-hero-grid">
      <div class="hv-left">
        <h1 class="hv-title">
          How fast is AI moving <span class="seismo-accent">compared to human review?</span>
        </h1>
        <p class="hv-lead">
          Visual gauges tracking the gap between automated computer speed and how fast people can inspect what happens.
        </p>
        <div class="hv-meta-row">
          <div class="uptime-wrap">
            <TelemetryUptimeBadge />
          </div>
          <a href={`${base}/sandbox/`} class="seismo-bridge-link">
            Test cloud shocks in Simulator &rarr;
          </a>
        </div>
      </div>

      <div class="gauge-shadow-wrap">
        <div class="hv-gauge-card" aria-label={`Current pace reading: ${pulseWord}, technical score ${overallScore.toFixed(2)} out of 10`}>
          <div class="gauge-dossier-head">
            <span class="gd-label">PACE VERDICT</span>
            <span class="gd-status">{pulseWord.toUpperCase()}</span>
          </div>

          <!-- Clean Radial Speedometer SVG -->
          <svg viewBox="0 0 220 132" width="220" height="132" class="gauge-svg" role="img" aria-label={`Half-circle speedometer pointing to ${pulseWord} (${overallScore.toFixed(2)} out of 10)`}>
            <!-- Background arc track: Steady (0-4), Stirring (4-7), Rising (7-10) -->
            <path d="M 24 112 A 86 86 0 0 1 68 38" fill="none" stroke="var(--threat-sovereign)" stroke-width="14" stroke-linecap="round" opacity="0.88" />
            <path d="M 74 34 A 86 86 0 0 1 156 44" fill="none" stroke="var(--threat-warning)" stroke-width="14" stroke-linecap="round" opacity="0.88" />
            <path d="M 162 49 A 86 86 0 0 1 196 112" fill="none" stroke="var(--threat-critical)" stroke-width="14" stroke-linecap="round" opacity="0.92" />

            <!-- Zone labels -->
            <text x="18" y="127" class="g-zone">Steady</text>
            <text x="110" y="16" text-anchor="middle" class="g-zone">Stirring</text>
            <text x="202" y="127" text-anchor="end" class="g-zone">Rising</text>

            <!-- Pointer needle -->
            <g transform={`translate(110 112) rotate(${needleDeg})`}>
              <polygon points="-4,0 0,-74 4,0" fill="var(--text-primary)" />
              <circle cx="0" cy="0" r="8" fill="var(--text-primary)" />
              <circle cx="0" cy="0" r="3" fill="var(--bg-surface-elevated)" />
            </g>
          </svg>

          <div class="gauge-readout">
            <span class="gauge-word">{pulseWord}</span>
            <span class="gauge-sub">Machines move faster than manual step-by-step checks.</span>
            <details class="gauge-tech">
              <summary>&#9432; Technical reading: {overallScore.toFixed(2)} / 10</summary>
              <span>Composite precursor monitor updated periodically from open telemetry logs.</span>
            </details>
          </div>
        </div>
      </div>
    </div>
  </header>

  <!-- TAB 1: HAIRLINE EDITORIAL VISUAL CHAPTERS -->
  <div class="charts-stream" role="tabpanel" hidden={activeTab !== 'visuals'}>
      <!-- VISUAL 1: 1.5s vs 80m RACE + 2022-2026 CURVE -->
      <div class="chart-chapter">
        <VerificationHorizonChart />
      </div>

      <!-- VISUALS 2 & 3: TWO PICTOGRAM PANELS -->
      <div class="chart-chapter pictograms-grid">
        <!-- Pictogram 2: 100-dot Machine-to-Machine Share -->
        <article class="pic-card">
          <span class="pic-kicker">2 &middot; WHO CLICKS &ldquo;APPROVE&rdquo;?</span>
          <h3 class="pic-title">Roughly 6 in 10 automated steps happen machine-to-machine</h3>

          <!-- 10x10 Visual Dot Grid -->
          <div class="dot-grid-wrap">
            <div class="dot-matrix" role="img" aria-label={`${m2mDots} out of 100 dots represent automated machine-to-machine calls without human clicks`}>
              {#each Array(100) as _, idx}
                <span class="m-dot" class:machine={idx < m2mDots}></span>
              {/each}
            </div>
            <div class="pic-legend">
              <span class="leg-chip"><i class="sw-m"></i> Machine-to-machine ({m2mDots}%)</span>
              <span class="leg-chip"><i class="sw-h"></i> Human-triggered ({100 - m2mDots}%)</span>
            </div>
          </div>

          <details class="pic-details">
            <summary>&#9432; Technical sources ({(s1.m2m_share * 100).toFixed(1)}% composite)</summary>
            <p>Weighted across API agent traffic, automated payments, smart contracts, and autonomous web activity (Stream 1: {s1.score.toFixed(2)}/10).</p>
          </details>
        </article>

        <!-- Pictogram 3: 10-block Readable vs Compressed Language -->
        <article class="pic-card">
          <span class="pic-kicker">3 &middot; CAN PEOPLE READ WHAT AI THINKS?</span>
          <h3 class="pic-title">About 3 in 10 steps stay plain enough for humans to follow live</h3>

          <!-- 10-Tile Visual Readability Strip -->
          <div class="read-blocks-wrap">
            <div class="read-grid" role="img" aria-label={`${readableBlocks} out of 10 blocks readable in plain text; ${10 - readableBlocks} blocks compressed or hidden`}>
              {#each Array(10) as _, idx}
                {#if idx < readableBlocks}
                  <div class="r-tile readable" title="Readable plain language step">
                    <span class="r-icon">Aa</span>
                    <span class="r-lbl">Plain</span>
                  </div>
                {:else}
                  <div class="r-tile opaque" title="Hidden scratchpad or compressed code">
                    <span class="r-icon">&bull;&bull;&bull;</span>
                    <span class="r-lbl">Hidden</span>
                  </div>
                {/if}
              {/each}
            </div>
            <div class="pic-legend">
              <span class="leg-chip"><i class="sw-h"></i> Easy to inspect ({Math.round(s2.human_parseability * 100)}%)</span>
              <span class="leg-chip"><i class="sw-o"></i> Hidden / shorthand ({Math.round((1 - s2.human_parseability) * 100)}%)</span>
            </div>
          </div>

          <details class="pic-details">
            <summary>&#9432; Technical details (Stream 2: {s2.score.toFixed(2)}/10)</summary>
            <p>Human-readable share: {(s2.human_parseability * 100).toFixed(1)}% &middot; Hidden chain-of-thought gap: {(s1.hptg * 100).toFixed(1)}% (EXP-08-SYN).</p>
          </details>
        </article>
      </div>

      <!-- VISUAL 4: 2023 -> 2026 TIMELINE + MODEL VISIBILITY MILESTONES -->
      <section class="chart-chapter timeline-chapter">
        <div class="tv-head">
          <div>
            <span class="pic-kicker">4 &middot; 2023&ndash;2026 TREND &amp; MODEL OPENNESS</span>
            <h2 class="chapter-title">How AI pace climbed &mdash; and why open weights help humans see</h2>
            <p class="tv-sub">Select a release milestone: open-weight models gave researchers clear windows inside, while closed loops reduced visibility.</p>
          </div>
          <span class="tv-now-pill">2023: 1.05 &rarr; Today: {series[series.length - 1]?.seismograph_score.toFixed(2)}</span>
        </div>

        <div class="timeline-split">
          <!-- 2023-2026 Smooth Area Chart SVG -->
          <div class="trend-frame">
            <svg viewBox={`0 0 ${TW} ${TH}`} class="trend-svg" role="img" aria-label="Trend line rising from 1.05 in January 2023 to 8.78 in October 2026">
              <defs>
                <linearGradient id="paceTrendFill" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="0%" stop-color="var(--accent-primary)" stop-opacity="0.28" />
                  <stop offset="100%" stop-color="var(--accent-primary)" stop-opacity="0.02" />
                </linearGradient>
              </defs>
              <line x1={tPadL} y1={tY(4)} x2={TW - tPadR} y2={tY(4)} stroke="var(--border-subtle)" stroke-dasharray="4 4" />
              <text x={tPadL - 6} y={tY(4) + 3} text-anchor="end" class="ax-txt">Stirring</text>
              <line x1={tPadL} y1={tY(7)} x2={TW - tPadR} y2={tY(7)} stroke="var(--border-subtle)" stroke-dasharray="4 4" />
              <text x={tPadL - 6} y={tY(7) + 3} text-anchor="end" class="ax-txt">Rising</text>

              <path d={trendArea} fill="url(#paceTrendFill)" />
              <polyline points={trendPolyline} fill="none" stroke="var(--accent-primary)" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" />

              {#each series as pt, idx}
                {#if idx === 0 || idx === series.length - 1 || idx % 4 === 0}
                  <circle cx={tX(idx)} cy={tY(pt.seismograph_score)} r={idx === series.length - 1 ? 5.5 : 3.5} fill="var(--accent-primary)" />
                  <text x={tX(idx)} y={TH - 8} text-anchor="middle" class="ax-txt">{pt.period.slice(0, 7)}</text>
                {/if}
              {/each}
            </svg>
          </div>

          <!-- Clickable Model Openness Inspector -->
          <div class="milestone-inspector">
            <div class="ms-inspector-label">INSPECT RELEASE MILESTONE</div>
            <div class="milestone-pills" role="tablist" aria-label="Model releases and openness">
              {#each milestones as ms}
                <button
                  type="button"
                  class="ms-pill"
                  class:selected={selectedMilestoneId === ms.milestone_id}
                  class:open-model={ms.human_readable_proofs}
                  on:click={() => (selectedMilestoneId = ms.milestone_id)}
                >
                  <span class="ms-dot" class:open={ms.human_readable_proofs}></span>
                  <span>{(ms.model_or_event || ms.milestone_id || '').split('(')[0].trim()}</span>
                </button>
              {/each}
            </div>

            {#if activeMilestone}
              <div class="ms-visual-meter">
                <div class="ms-vm-top">
                  <strong>{activeMilestone.model_or_event || activeMilestone.milestone_id}</strong>
                  <span class="ms-badge" class:open={activeMilestone.human_readable_proofs}>
                    {activeMilestone.human_readable_proofs ? 'Open weights / visible reasoning' : 'Closed weights / hidden steps'}
                  </span>
                </div>
                <div class="vis-bar-row">
                  <span class="vis-lbl">Inspection clarity:</span>
                  <div class="vis-track">
                    <div class="vis-fill" class:open={activeMilestone.human_readable_proofs} style="width: {Math.round(activeMilestone.auditability_score * 100)}%"></div>
                  </div>
                  <strong>{Math.round(activeMilestone.auditability_score * 100)}%</strong>
                </div>
                <p class="ms-note">{activeMilestone.notes}</p>
              </div>
            {/if}
          </div>
        </div>
      </section>

      <!-- VISUAL 5: COUNTRY BATTERY COMPARISON & NEXT STEP (EDITORIAL CALLOUT BAR) -->
      <section class="chart-chapter">
        <div class="bridge-strip">
          <div class="bv-left">
            <span class="pic-kicker">5 &middot; WHY BACKUPS MATTER FOR EVERY COUNTRY</span>
            <h3 class="pic-title">If automated tools pause, how long can essentials keep running?</h3>
            <div class="battery-compare">
              <div class="bat-row">
                <span class="bat-country">Singapore (high digital reliance)</span>
                <div class="bat-cells" aria-label={`1 of 5 backup bars (~${sgpEntry ? sgpEntry.t_half_hours : 24} hours)`}>
                  <span class="b-cell low"></span><span class="b-cell"></span><span class="b-cell"></span><span class="b-cell"></span><span class="b-cell"></span>
                </div>
                <strong>{sgpEntry ? `${sgpEntry.t_half_hours}h` : '24h'}</strong>
              </div>
              <div class="bat-row">
                <span class="bat-country">Norway (deep offline reserves)</span>
                <div class="bat-cells" aria-label={`5 of 5 backup bars (${norEntry ? Math.round(norEntry.t_half_hours / 24) : 60} days)`}>
                  <span class="b-cell ok"></span><span class="b-cell ok"></span><span class="b-cell ok"></span><span class="b-cell ok"></span><span class="b-cell ok"></span>
                </div>
                <strong>{norEntry ? `${Math.round(norEntry.t_half_hours / 24)}d` : '60d'}</strong>
              </div>
            </div>
          </div>

          <div class="bv-actions">
            <button type="button" class="cta-offset-btn" on:click={openBackupTest}>
              Run Cloud Backup Test &rarr;
            </button>
            <a href={`${base}/countries/`} class="btn-ghost">Explore Country Index</a>
            <a href={`${base}/#wish-doors`} class="btn-ghost">60s Breakthrough Story</a>
          </div>
        </div>
      </section>
    </div>

  <!-- TAB 2: 14 EARLY SIGNS (INDEX + OFFSET VERIFICATION DOSSIER) -->
  <div class="signs-view" role="tabpanel" hidden={activeTab !== 'signs'}>
      <!-- Visual 14-Indicator Stacked Bar -->
      <div class="signs-overview-bar">
        <div class="so-top">
          <strong>14 real-world signals researchers watch</strong>
          <span>{countRed} happening today &middot; {countAmber} showing early signs &middot; {countGreen} being watched</span>
        </div>
        <div class="so-segments" aria-hidden="true">
          <div class="seg-red" style="flex: {countRed}">{countRed} Today</div>
          <div class="seg-amber" style="flex: {countAmber}">{countAmber} Early</div>
          {#if countGreen > 0}<div class="seg-green" style="flex: {countGreen}">{countGreen} Watch</div>{/if}
        </div>
      </div>

      <div class="signs-filters">
        <input
          type="search"
          placeholder="Search 14 signals..."
          bind:value={signSearch}
          class="sign-search"
        />
        <div class="sign-pills">
          <button type="button" class="sp-btn" class:active={signStatusFilter === 'all'} on:click={() => (signStatusFilter = 'all')}>All ({asiPrecursors.length})</button>
          <button type="button" class="sp-btn" class:active={signStatusFilter === 'red'} on:click={() => (signStatusFilter = 'red')}>Today ({countRed})</button>
          <button type="button" class="sp-btn" class:active={signStatusFilter === 'amber'} on:click={() => (signStatusFilter = 'amber')}>Early ({countAmber})</button>
          <button type="button" class="sp-btn" class:active={signStatusFilter === 'green'} on:click={() => (signStatusFilter = 'green')}>Watch ({countGreen})</button>
        </div>
      </div>

      <div class="signs-split">
        <div class="signs-list">
          {#each filteredSigns as p}
            <button
              type="button"
              class="sign-card"
              class:selected={selectedSignId === p.id}
              on:click={() => (selectedSignId = p.id)}
            >
              <div class="sc-top">
                <span class="sc-id">{p.id}</span>
                <span class="sc-badge {p.status_color}">{plainStatusLabel(p.status_color)}</span>
              </div>
              <p class="sc-desc">{p.description}</p>
            </button>
          {/each}
        </div>

        {#if selectedSign}
          <aside class="drawer-shadow-wrap">
            <div class="sign-drawer">
              <div class="drawer-dossier-head">
                <span class="dd-kicker">VERIFICATION DOSSIER &middot; {selectedSign.id}</span>
                <span class="sc-badge {selectedSign.status_color}">{plainStatusLabel(selectedSign.status_color)}</span>
              </div>
              <p class="sd-desc">{selectedSign.description}</p>

              <div class="sd-box">
                <span class="sd-lbl">What researchers watch for</span>
                <p>{selectedSign.proposed_threshold}</p>
              </div>
              <div class="sd-box">
                <span class="sd-lbl">Observed so far</span>
                <p>{selectedSign.baseline_or_time_series}</p>
              </div>

              <details class="pic-details">
                <summary>&#9432; Verification notes &amp; blind-spot risks</summary>
                <p><strong>How measured:</strong> {selectedSign.measurement_method}</p>
                <p><strong>False-alarm risk:</strong> {selectedSign.false_positive_risk}</p>
                <p><strong>Missed-signal risk:</strong> {selectedSign.false_negative_risk}</p>
                <p><strong>Independent checkable:</strong> {selectedSign.outsider_verifiable} &middot; {selectedSign.data_holder}</p>
              </details>
            </div>
          </aside>
        {/if}
      </div>
    </div>

  <!-- TAB 3: BACKUP SIMULATOR -->
  <div class="backup-wrap" role="tabpanel" hidden={activeTab !== 'backup'}>
    <CivilizationalAirGap />
  </div>
</div>

<style>
  .seismo-shell {
    padding: clamp(1.35rem, 2.8vw, 2.25rem) 0 0;
    color: var(--text-primary);
  }

  /* Unified Left-Aligned Editorial Masthead */
  .seismo-masthead {
    background: transparent;
    padding-bottom: 1.45rem;
    margin-bottom: 1.75rem;
    border-bottom: 1px solid var(--border-medium);
  }

  .seismo-top-row {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 0.75rem 1.25rem;
    margin-bottom: 1.15rem;
  }

  .seismo-kicker {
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

  .seismo-kicker a {
    color: inherit;
    text-decoration: none;
  }

  .seismo-kicker a:hover {
    text-decoration: underline;
  }

  .kicker-sep {
    color: var(--text-muted);
  }

  .kicker-dot {
    width: 8px;
    height: 8px;
    border-radius: 50%;
    background: var(--accent-primary);
    flex-shrink: 0;
  }

  /* Segmented Tab Switcher (Desktop inline pill / Mobile 3-col bar) */
  .visual-tabs {
    display: inline-grid;
    grid-auto-flow: column;
    grid-auto-columns: max-content;
    gap: 0.25rem;
    padding: 0.24rem;
    border-radius: 9999px;
    border: 1px solid var(--border-medium);
    background: var(--bg-surface-elevated);
  }

  .vtab {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    gap: 0.4rem;
    border: 0;
    background: transparent;
    color: var(--text-secondary);
    padding: 0.44rem 0.95rem;
    border-radius: 9999px;
    font-size: 0.78rem;
    font-weight: 700;
    line-height: 1.25;
    cursor: pointer;
    transition: background-color 0.15s ease, color 0.15s ease;
  }

  .vtab:hover {
    color: var(--text-primary);
  }

  .vtab.active {
    background: var(--accent-primary);
    color: var(--btn-primary-text);
  }

  .vtab-pill {
    font-family: var(--font-family-mono);
    font-size: 0.68rem;
    padding: 0.08rem 0.42rem;
    border-radius: 9999px;
    background: var(--bg-surface-sunken);
    color: var(--threat-critical);
  }

  .vtab.active .vtab-pill {
    background: rgba(255, 255, 255, 0.22);
    color: var(--btn-primary-text);
  }

  .seismo-hero-grid {
    display: grid;
    grid-template-columns: minmax(0, 1.25fr) minmax(0, 0.9fr);
    gap: clamp(1.35rem, 3vw, 2.25rem);
    align-items: center;
  }

  .hv-title {
    margin: 0 0 0.7rem;
    font-family: var(--font-family-sans);
    font-size: clamp(1.75rem, 3.2vw, 2.65rem);
    font-weight: 800;
    line-height: 1.14;
    letter-spacing: -0.025em;
    color: var(--text-primary);
    max-width: 24ch;
  }

  .seismo-accent {
    color: var(--accent-primary);
  }

  .hv-lead {
    margin: 0 0 1rem;
    font-size: 0.98rem;
    line-height: 1.55;
    color: var(--text-secondary);
    max-width: 58ch;
  }

  .hv-meta-row {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 0.75rem 1.25rem;
  }

  .uptime-wrap :global(.uptime-badge) {
    margin: 0;
  }

  .seismo-bridge-link {
    font-size: 0.84rem;
    font-weight: 700;
    color: var(--accent-primary);
    text-decoration: underline;
    text-underline-offset: 3px;
    white-space: nowrap;
  }

  .seismo-bridge-link:hover {
    color: var(--accent-primary-hover);
  }

  /* Offset-Shadow Speedometer Dossier */
  .gauge-shadow-wrap {
    padding-inline-end: 8px;
    padding-bottom: 8px;
  }

  .hv-gauge-card {
    background: var(--bg-surface-elevated);
    border: 1px solid var(--border-medium);
    box-shadow: 8px 8px 0 0 var(--accent-primary);
    padding: 1.05rem 1.15rem;
    text-align: center;
    display: flex;
    flex-direction: column;
    align-items: center;
  }

  .gauge-dossier-head {
    width: 100%;
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding-bottom: 0.55rem;
    margin-bottom: 0.45rem;
    border-bottom: 1px solid var(--border-subtle);
    font-family: var(--font-family-mono);
    font-size: 0.72rem;
    font-weight: 800;
  }

  .gd-label {
    color: var(--text-muted);
    letter-spacing: 0.06em;
  }

  .gd-status {
    color: var(--threat-critical);
    letter-spacing: 0.05em;
  }

  .gauge-svg {
    max-width: 100%;
    height: auto;
  }

  .g-zone {
    font-family: var(--font-family-mono);
    font-size: 9.5px;
    font-weight: 700;
    fill: var(--text-secondary);
  }

  .gauge-readout {
    margin-top: 0.25rem;
    display: flex;
    flex-direction: column;
    gap: 0.25rem;
    width: 100%;
  }

  .gauge-word {
    font-size: 1.32rem;
    font-weight: 800;
    color: var(--threat-critical);
  }

  .gauge-sub {
    font-size: 0.82rem;
    color: var(--text-secondary);
    line-height: 1.4;
  }

  .gauge-tech {
    margin-top: 0.25rem;
    font-size: 0.76rem;
    color: var(--text-secondary);
  }

  .gauge-tech summary {
    cursor: pointer;
    font-family: var(--font-family-mono);
    font-weight: 700;
    color: var(--accent-primary);
  }

  /* Hairline Editorial Chapters (Tab 1) */
  .charts-stream {
    display: flex;
    flex-direction: column;
  }

  .chart-chapter + .chart-chapter {
    border-top: 1px solid var(--border-medium);
    margin-top: clamp(1.65rem, 3vw, 2.35rem);
    padding-top: clamp(1.65rem, 3vw, 2.35rem);
  }

  /* Pictogram Cards */
  .pictograms-grid {
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 1.25rem;
  }

  .pic-card {
    background: var(--bg-surface-elevated);
    border: 1px solid var(--border-medium);
    border-radius: 6px;
    padding: 1.3rem;
  }

  .pic-kicker {
    display: block;
    font-family: var(--font-family-mono);
    font-size: 0.72rem;
    font-weight: 800;
    letter-spacing: 0.08em;
    color: var(--accent-primary);
    margin-bottom: 0.3rem;
  }

  .pic-title {
    margin: 0 0 0.85rem;
    font-size: 1.12rem;
    font-weight: 800;
    line-height: 1.3;
    color: var(--text-primary);
  }

  .chapter-title {
    margin: 0 0 0.35rem;
    font-size: clamp(1.25rem, 2.3vw, 1.65rem);
    font-weight: 800;
    line-height: 1.2;
    letter-spacing: -0.02em;
    color: var(--text-primary);
  }

  .dot-grid-wrap,
  .read-blocks-wrap {
    background: var(--bg-surface);
    border: 1px solid var(--border-subtle);
    border-radius: 6px;
    padding: 0.9rem;
    margin-bottom: 0.75rem;
  }

  .dot-matrix {
    display: grid;
    grid-template-columns: repeat(10, 1fr);
    gap: 6px;
    max-width: 240px;
    margin: 0 auto 0.75rem;
  }

  .m-dot {
    width: 14px;
    height: 14px;
    border-radius: 2px;
    background: var(--border-medium);
    opacity: 0.55;
  }

  .m-dot.machine {
    background: var(--threat-warning);
    opacity: 1;
  }

  .read-grid {
    display: grid;
    grid-template-columns: repeat(5, 1fr);
    gap: 0.45rem;
    margin-bottom: 0.75rem;
  }

  .r-tile {
    border-radius: 4px;
    padding: 0.45rem 0.25rem;
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 2px;
    border: 1px solid var(--border-subtle);
  }

  .r-tile.readable {
    background: var(--threat-sovereign-bg);
    border-color: var(--threat-sovereign-border);
    color: var(--threat-sovereign);
  }

  .r-tile.opaque {
    background: var(--bg-surface-sunken);
    color: var(--text-muted);
  }

  .r-icon {
    font-family: var(--font-family-mono);
    font-weight: 800;
    font-size: 0.86rem;
  }

  .r-lbl {
    font-size: 0.68rem;
    font-weight: 700;
  }

  .pic-legend {
    display: flex;
    flex-wrap: wrap;
    justify-content: center;
    gap: 0.5rem 1rem;
    font-size: 0.76rem;
    color: var(--text-secondary);
  }

  .leg-chip {
    display: inline-flex;
    align-items: center;
    gap: 0.35rem;
    font-weight: 600;
  }

  .sw-m,
  .sw-h,
  .sw-o {
    width: 10px;
    height: 10px;
    border-radius: 2px;
    display: inline-block;
  }

  .sw-m { background: var(--threat-warning); }
  .sw-h { background: var(--threat-sovereign); }
  .sw-o { background: var(--border-strong); }

  .pic-details summary {
    cursor: pointer;
    font-size: 0.78rem;
    font-weight: 600;
    color: var(--text-secondary);
  }

  .pic-details p {
    margin: 0.45rem 0 0;
    font-size: 0.8rem;
    color: var(--text-secondary);
    line-height: 1.45;
  }

  /* Timeline Chapter */
  .tv-head {
    display: flex;
    flex-wrap: wrap;
    justify-content: space-between;
    align-items: flex-end;
    gap: 0.75rem 1.25rem;
    margin-bottom: 1rem;
  }

  .tv-sub {
    margin: 0;
    font-size: 0.92rem;
    color: var(--text-secondary);
    max-width: 64ch;
    line-height: 1.5;
  }

  .tv-now-pill {
    font-family: var(--font-family-mono);
    font-size: 0.76rem;
    font-weight: 700;
    padding: 0.35rem 0.75rem;
    border-radius: 6px;
    background: var(--bg-surface-sunken);
    border: 1px solid var(--border-medium);
    color: var(--accent-primary);
    flex-shrink: 0;
  }

  .timeline-split {
    display: grid;
    grid-template-columns: minmax(0, 1.15fr) minmax(0, 0.95fr);
    gap: 1.25rem;
    align-items: start;
  }

  .trend-frame {
    background: var(--bg-surface-elevated);
    border: 1px solid var(--border-medium);
    border-radius: 6px;
    padding: 0.75rem;
  }

  .trend-svg {
    width: 100%;
    height: auto;
    display: block;
  }

  .ax-txt {
    font-family: var(--font-family-mono);
    font-size: 9.5px;
    fill: var(--text-muted);
  }

  .milestone-inspector {
    background: var(--bg-surface-sunken);
    border: 1px solid var(--border-medium);
    border-radius: 6px;
    padding: 1rem;
  }

  .ms-inspector-label {
    font-family: var(--font-family-mono);
    font-size: 0.68rem;
    font-weight: 800;
    letter-spacing: 0.08em;
    color: var(--text-muted);
    margin-bottom: 0.55rem;
  }

  .milestone-pills {
    display: flex;
    flex-wrap: wrap;
    gap: 0.38rem;
    margin-bottom: 0.85rem;
  }

  .ms-pill {
    display: inline-flex;
    align-items: center;
    gap: 0.35rem;
    padding: 0.34rem 0.65rem;
    border-radius: 4px;
    border: 1px solid var(--border-medium);
    background: var(--bg-surface-elevated);
    color: var(--text-secondary);
    font-size: 0.76rem;
    font-weight: 600;
    cursor: pointer;
    min-height: 34px;
  }

  .ms-pill.selected {
    border-color: var(--accent-primary);
    background: var(--bg-canvas);
    color: var(--text-primary);
    box-shadow: 2px 2px 0 0 var(--accent-primary);
  }

  .ms-dot {
    width: 8px;
    height: 8px;
    border-radius: 50%;
    background: var(--threat-warning);
  }

  .ms-dot.open {
    background: var(--threat-sovereign);
  }

  .ms-visual-meter {
    background: var(--bg-surface-elevated);
    border: 1px solid var(--border-medium);
    border-radius: 4px;
    padding: 0.85rem 0.95rem;
  }

  .ms-vm-top {
    display: flex;
    flex-wrap: wrap;
    justify-content: space-between;
    align-items: center;
    gap: 0.45rem;
    margin-bottom: 0.5rem;
    font-size: 0.9rem;
    color: var(--text-primary);
  }

  .ms-badge {
    font-family: var(--font-family-mono);
    font-size: 0.68rem;
    font-weight: 700;
    padding: 0.14rem 0.5rem;
    border-radius: 4px;
    background: var(--threat-warning-bg);
    color: var(--threat-warning);
  }

  .ms-badge.open {
    background: var(--threat-sovereign-bg);
    color: var(--threat-sovereign);
  }

  .vis-bar-row {
    display: flex;
    align-items: center;
    gap: 0.65rem;
    margin-bottom: 0.45rem;
    font-size: 0.8rem;
    color: var(--text-secondary);
  }

  .vis-track {
    flex: 1;
    height: 9px;
    border-radius: 2px;
    background: var(--bg-surface-sunken);
    overflow: hidden;
  }

  .vis-fill {
    height: 100%;
    background: var(--threat-warning);
    transition: width 0.25s ease;
  }

  .vis-fill.open {
    background: var(--threat-sovereign);
  }

  .ms-note {
    margin: 0;
    font-size: 0.8rem;
    color: var(--text-secondary);
    line-height: 1.45;
  }

  /* Country Battery Bridge Strip */
  .bridge-strip {
    background: var(--bg-surface-sunken);
    border: 1px solid var(--border-medium);
    border-radius: 6px;
    padding: 1.35rem 1.45rem;
    display: flex;
    flex-wrap: wrap;
    justify-content: space-between;
    align-items: center;
    gap: 1.25rem;
  }

  .bv-left {
    flex: 1 1 380px;
  }

  .battery-compare {
    display: flex;
    flex-direction: column;
    gap: 0.55rem;
  }

  .bat-row {
    display: flex;
    align-items: center;
    gap: 0.7rem;
    font-size: 0.86rem;
    color: var(--text-primary);
  }

  .bat-country {
    min-width: 215px;
  }

  .bat-cells {
    display: flex;
    gap: 4px;
  }

  .b-cell {
    width: 18px;
    height: 10px;
    border-radius: 2px;
    background: var(--bg-surface-elevated);
    border: 1px solid var(--border-medium);
  }

  .b-cell.low {
    background: var(--threat-critical);
    border-color: var(--threat-critical);
  }

  .b-cell.ok {
    background: var(--threat-sovereign);
    border-color: var(--threat-sovereign);
  }

  .bv-actions {
    display: flex;
    flex-wrap: wrap;
    gap: 0.6rem;
    align-items: center;
  }

  .cta-offset-btn {
    padding: 0.58rem 1.15rem;
    border-radius: 6px;
    border: 2px solid var(--text-primary);
    background: var(--bg-surface-elevated);
    color: var(--text-primary);
    font-size: 0.84rem;
    font-weight: 800;
    box-shadow: 4px 4px 0 0 var(--accent-primary);
    cursor: pointer;
    min-height: 42px;
    transition: background-color 0.15s ease, color 0.15s ease, border-color 0.15s ease;
  }

  .cta-offset-btn:hover {
    background: var(--accent-primary);
    border-color: var(--accent-primary);
    color: var(--btn-primary-text);
  }

  .btn-ghost {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    min-height: 42px;
    padding: 0.55rem 0.95rem;
    border-radius: 6px;
    font-size: 0.84rem;
    font-weight: 700;
    text-decoration: none;
    cursor: pointer;
    background: var(--bg-surface-elevated);
    color: var(--text-primary);
    border: 1px solid var(--border-medium);
  }

  .btn-ghost:hover {
    border-color: var(--accent-primary);
    color: var(--accent-primary);
  }

  /* Tab 2: 14 Early Signs */
  .signs-overview-bar {
    background: var(--bg-surface-sunken);
    border: 1px solid var(--border-medium);
    border-radius: 6px;
    padding: 1rem 1.15rem;
    margin-bottom: 1rem;
  }

  .so-top {
    display: flex;
    flex-wrap: wrap;
    justify-content: space-between;
    gap: 0.4rem;
    margin-bottom: 0.55rem;
    font-size: 0.88rem;
    color: var(--text-primary);
  }

  .so-segments {
    display: flex;
    gap: 2px;
    border: 1px solid var(--border-medium);
    border-radius: 4px;
    overflow: hidden;
    font-family: var(--font-family-mono);
    font-size: 0.72rem;
    font-weight: 700;
    color: #fff;
    text-align: center;
  }

  .seg-red { background: var(--threat-critical); padding: 0.32rem 0.5rem; }
  .seg-amber { background: var(--threat-warning); padding: 0.32rem 0.5rem; }
  .seg-green { background: var(--threat-sovereign); padding: 0.32rem 0.5rem; }

  .signs-filters {
    display: flex;
    flex-wrap: wrap;
    gap: 0.65rem;
    margin-bottom: 1.15rem;
  }

  .sign-search {
    flex: 1 1 220px;
    min-height: 40px;
    padding: 0.45rem 0.8rem;
    border-radius: 6px;
    border: 1px solid var(--border-medium);
    background: var(--bg-surface-elevated);
    color: var(--text-primary);
  }

  .sign-pills {
    display: flex;
    flex-wrap: wrap;
    gap: 0.4rem;
  }

  .sp-btn {
    min-height: 38px;
    padding: 0.35rem 0.8rem;
    border-radius: 6px;
    border: 1px solid var(--border-medium);
    background: var(--bg-surface-elevated);
    color: var(--text-secondary);
    font-weight: 700;
    font-size: 0.78rem;
    cursor: pointer;
  }

  .sp-btn.active {
    background: var(--accent-primary);
    border-color: var(--accent-primary);
    color: var(--btn-primary-text);
  }

  .signs-split {
    display: grid;
    grid-template-columns: minmax(0, 1.05fr) minmax(0, 1fr);
    gap: 1.35rem;
    align-items: start;
  }

  .signs-list {
    border: 1px solid var(--border-medium);
    background: var(--bg-surface-elevated);
    max-height: 620px;
    overflow-y: auto;
  }

  .sign-card {
    display: block;
    width: 100%;
    text-align: start;
    background: transparent;
    border: 0;
    border-bottom: 1px solid var(--border-subtle);
    border-inline-start: 4px solid transparent;
    padding: 0.9rem 1rem;
    cursor: pointer;
    transition: background-color 0.14s ease, border-color 0.14s ease;
  }

  .sign-card:last-child {
    border-bottom: 0;
  }

  .sign-card:hover {
    background: var(--bg-surface);
  }

  .sign-card.selected {
    border-inline-start-color: var(--accent-primary);
    background: var(--bg-surface-sunken);
  }

  .sc-top {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 0.35rem;
  }

  .sc-id {
    font-family: var(--font-family-mono);
    font-size: 0.74rem;
    font-weight: 800;
    color: var(--text-primary);
  }

  .sc-badge {
    font-family: var(--font-family-mono);
    font-size: 0.68rem;
    font-weight: 700;
    padding: 0.14rem 0.5rem;
    border-radius: 4px;
  }

  .sc-badge.red {
    background: var(--threat-critical-bg);
    color: var(--threat-critical);
  }
  .sc-badge.amber {
    background: var(--threat-warning-bg);
    color: var(--threat-warning);
  }
  .sc-badge.green {
    background: var(--threat-sovereign-bg);
    color: var(--threat-sovereign);
  }

  .sc-desc {
    margin: 0;
    font-size: 0.86rem;
    color: var(--text-secondary);
    line-height: 1.45;
  }

  .drawer-shadow-wrap {
    padding-inline-end: 8px;
    padding-bottom: 8px;
    position: sticky;
    top: 84px;
  }

  .sign-drawer {
    background: var(--bg-surface-elevated);
    border: 1px solid var(--border-medium);
    box-shadow: 8px 8px 0 0 var(--accent-primary);
    padding: 1.25rem;
  }

  .drawer-dossier-head {
    display: flex;
    flex-wrap: wrap;
    justify-content: space-between;
    align-items: center;
    gap: 0.5rem;
    padding-bottom: 0.65rem;
    margin-bottom: 0.75rem;
    border-bottom: 1px solid var(--border-subtle);
  }

  .dd-kicker {
    font-family: var(--font-family-mono);
    font-size: 0.72rem;
    font-weight: 800;
    letter-spacing: 0.06em;
    color: var(--accent-primary);
  }

  .sd-desc {
    margin: 0 0 0.85rem;
    font-size: 0.92rem;
    color: var(--text-primary);
    line-height: 1.5;
    font-weight: 600;
  }

  .sd-box {
    background: var(--bg-surface-sunken);
    border: 1px solid var(--border-subtle);
    border-radius: 4px;
    padding: 0.72rem 0.85rem;
    margin-bottom: 0.65rem;
  }

  .sd-lbl {
    display: block;
    font-family: var(--font-family-mono);
    font-size: 0.68rem;
    font-weight: 800;
    text-transform: uppercase;
    color: var(--accent-primary);
    margin-bottom: 0.2rem;
  }

  .sd-box p {
    margin: 0;
    font-size: 0.84rem;
    color: var(--text-secondary);
    line-height: 1.45;
  }

  .charts-stream[hidden],
  .signs-view[hidden],
  .backup-wrap[hidden] {
    display: none;
  }

  @media (max-width: 960px) {
    .seismo-hero-grid,
    .pictograms-grid,
    .timeline-split,
    .signs-split {
      grid-template-columns: 1fr;
    }
    .drawer-shadow-wrap {
      position: static;
    }
  }

  @media (max-width: 640px) {
    .seismo-top-row {
      flex-direction: column;
      align-items: stretch;
      gap: 0.65rem;
    }

    .visual-tabs {
      display: grid;
      grid-template-columns: repeat(3, minmax(0, 1fr));
      grid-auto-flow: row;
      width: 100%;
      border-radius: 12px;
      padding: 0.25rem;
    }

    .vtab {
      border-radius: 9px;
      padding: 0.48rem 0.35rem;
      font-size: 0.74rem;
      flex-wrap: wrap;
      gap: 0.25rem;
      text-align: center;
    }

    .seismo-bridge-link {
      white-space: normal;
    }

    .pic-card,
    .bridge-strip,
    .sign-drawer {
      padding: 1rem;
    }

    .bat-row {
      flex-wrap: wrap;
    }
    .bat-country {
      min-width: 100%;
    }
    .vis-bar-row {
      flex-wrap: wrap;
    }
  }

  @media (max-width: 768px) {
    .seismo-masthead {
      padding-bottom: 1.65rem;
      margin-bottom: 2rem;
    }

    .chart-chapter + .chart-chapter {
      margin-top: 2.35rem;
      padding-top: 2.25rem;
    }
  }
</style>
