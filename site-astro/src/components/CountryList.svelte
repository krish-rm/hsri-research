<script lang="ts">
  import countryScoresData from '../data/country_scores.json';

  export let countries = countryScoresData.countries;

  let aggregationMode: 'linear' | 'geometric' | 'leontief' | 'choquet' = 'linear';
  let showTrapsOnly = false;
  let selectedFragilityTier = '';

  let searchTerm = '';
  let selectedRegion = '';
  let selectedBand = '';
  let sortBy = 'rank';

  function getActiveScore(country: any, mode: string): number {
    if (!country.variants) return country.score;
    switch (mode) {
      case 'geometric':
        return country.variants.hsri_geometric;
      case 'leontief':
        return country.variants.hsri_leontief;
      case 'choquet':
        return country.variants.hsri_choquet;
      default:
        return country.variants.hsri_linear || country.score;
    }
  }

  function getActiveRank(country: any, mode: string): number {
    if (!country.variants) return country.rank;
    switch (mode) {
      case 'geometric':
        return country.variants.rank_geometric;
      case 'leontief':
        return country.variants.rank_leontief;
      case 'choquet':
        return country.variants.rank_choquet;
      default:
        return country.variants.rank_linear || country.rank;
    }
  }

  function getRankDelta(country: any, mode: string): number {
    if (!country.variants) return 0;
    switch (mode) {
      case 'geometric':
        return country.variants.rank_delta_geo;
      case 'leontief':
        return country.variants.rank_delta_leo;
      case 'choquet':
        return country.variants.rank_delta_choq;
      default:
        return 0;
    }
  }

  $: filteredCountries = countries.filter((country) => {
    const matchesSearch =
      country.name.toLowerCase().includes(searchTerm.toLowerCase()) ||
      country.code.toLowerCase().includes(searchTerm.toLowerCase());
    const matchesRegion = !selectedRegion || country.region === selectedRegion;
    const matchesBand = !selectedBand || country.band === selectedBand;
    const matchesTrap = !showTrapsOnly || (country.variants && country.variants.high_compute_trap);
    const matchesFragility =
      !selectedFragilityTier ||
      (country.variants && country.variants.fragility_tier === selectedFragilityTier);
    return matchesSearch && matchesRegion && matchesBand && matchesTrap && matchesFragility;
  });

  $: sortedCountries = [...filteredCountries].sort((a, b) => {
    switch (sortBy) {
      case 'name':
        return a.name.localeCompare(b.name);
      case 'score':
        return getActiveScore(b, aggregationMode) - getActiveScore(a, aggregationMode);
      case 'score-low':
        return getActiveScore(a, aggregationMode) - getActiveScore(b, aggregationMode);
      case 'exposure':
        return b.exposure - a.exposure;
      case 'vulnerability':
        return (b.variants?.vulnerability_index || 0) - (a.variants?.vulnerability_index || 0);
      case 'delta-drop':
        return getRankDelta(b, aggregationMode) - getRankDelta(a, aggregationMode);
      default:
        return getActiveRank(a, aggregationMode) - getActiveRank(b, aggregationMode);
    }
  });

  function getBandColor(band: string) {
    const colors: Record<string, string> = {
      A: '#1b6756',
      B: '#2563eb',
      C: '#b45309',
      D: '#dc2626',
      F: '#991b1b'
    };
    return colors[band] || '#57534e';
  }

  const base = (import.meta.env.BASE_URL || '').replace(/\/$/, '');
</script>

<div class="country-list-container">
  <!-- Econometric Aggregation Switcher -->
  <div class="aggregation-mode-bar">
    <div class="mode-header">
      <div class="mode-badge-wrap">
        <span class="mode-badge">STUDY 2 RATIFIED</span>
        <span class="mode-title">Econometric Aggregation Model</span>
      </div>
      <p class="mode-description">
        Compensatory averaging allows digital infrastructure to mask discernment and governance deficits. Toggle non-compensatory models below to expose weakest-link bottlenecks.
      </p>
    </div>

    <div class="mode-buttons-group">
      <button
        type="button"
        class="mode-btn"
        class:is-active={aggregationMode === 'linear'}
        on:click={() => (aggregationMode = 'linear')}
      >
        <span class="btn-name">Linear Baseline</span>
        <span class="btn-sub">Equal weight (0.25 &times; 4)</span>
      </button>

      <button
        type="button"
        class="mode-btn"
        class:is-active={aggregationMode === 'geometric'}
        on:click={() => (aggregationMode = 'geometric')}
      >
        <span class="btn-name">Geometric Mean</span>
        <span class="btn-sub">AM-GM penalty (&epsilon; = 0.01)</span>
      </button>

      <button
        type="button"
        class="mode-btn"
        class:is-active={aggregationMode === 'leontief'}
        on:click={() => (aggregationMode = 'leontief')}
      >
        <span class="btn-name">Leontief Floor</span>
        <span class="btn-sub">Weakest-link bottleneck (&beta; = 0.50)</span>
      </button>

      <button
        type="button"
        class="mode-btn"
        class:is-active={aggregationMode === 'choquet'}
        on:click={() => (aggregationMode = 'choquet')}
      >
        <span class="btn-name">Choquet Integral</span>
        <span class="btn-sub">Infra-discernment 2-additive synergy</span>
      </button>
    </div>

    {#if aggregationMode !== 'linear'}
      <div class="mode-active-alert">
        <strong>Active Non-Compensatory Model:</strong>
        {#if aggregationMode === 'leontief'}
          <span>Leontief Floor penalizes nations whose weakest pillar drops below baseline. Balanced nations rise while heavily skewed adopters drop.</span>
        {:else if aggregationMode === 'geometric'}
          <span>Geometric mean strictly enforces the AM-GM inequality across unequal pillar investments.</span>
        {:else}
          <span>Choquet capacity penalizes rapid digital rollout built without concurrent cognitive discernment safeguards.</span>
        {/if}
      </div>
    {/if}
  </div>

  <!-- Search & Filters Toolbar -->
  <div class="list-filters-bar">
    <div class="search-box">
      <input
        type="search"
        placeholder="Search 39 benchmark countries by name or ISO3..."
        bind:value={searchTerm}
        aria-label="Search benchmark countries"
        class="search-input"
      />
    </div>

    <div class="filter-dropdowns">
      <select bind:value={selectedRegion} aria-label="Filter by region" class="filter-select">
        <option value="">All Regions</option>
        <option value="europe">Europe</option>
        <option value="north-america">North America</option>
        <option value="asia">Asia</option>
        <option value="oceania">Oceania</option>
      </select>

      <select bind:value={selectedBand} aria-label="Filter by score band" class="filter-select">
        <option value="">All Bands</option>
        <option value="A">Band A (80&ndash;100)</option>
        <option value="B">Band B (70&ndash;79)</option>
        <option value="C">Band C (60&ndash;69)</option>
        <option value="D">Band D (50&ndash;59)</option>
        <option value="F">Band F (&lt;50)</option>
      </select>

      <select bind:value={selectedFragilityTier} aria-label="Filter by fragility tier" class="filter-select">
        <option value="">All Fragility Tiers</option>
        <option value="Low">Low Fragility</option>
        <option value="Moderate">Moderate</option>
        <option value="High">High Fragility</option>
        <option value="Critical">Critical Bottleneck</option>
      </select>

      <select bind:value={sortBy} aria-label="Sort countries" class="filter-select">
        <option value="rank">Sort: Active Rank</option>
        <option value="score">Sort: Active Score (High&ndash;Low)</option>
        <option value="score-low">Sort: Active Score (Low&ndash;High)</option>
        <option value="vulnerability">Sort: Vulnerability Index</option>
        <option value="delta-drop">Sort: Worst Rank Drop</option>
        <option value="exposure">Sort: Macro Exposure</option>
        <option value="name">Sort: Name (A&ndash;Z)</option>
      </select>
    </div>

    <label class="trap-checkbox-label">
      <input type="checkbox" bind:checked={showTrapsOnly} />
      <span>High-Compute Traps Only</span>
    </label>
  </div>

  <!-- Hairline Summary KPI Strip -->
  <div class="country-stats">
    <div class="stat-item">
      <div class="stat-label">Filtered Nations</div>
      <div class="stat-number">{sortedCountries.length}</div>
    </div>
    <div class="stat-item">
      <div class="stat-label">Avg Active Score</div>
      <div class="stat-number accent">
        {sortedCountries.length > 0
          ? (sortedCountries.reduce((sum, c) => sum + getActiveScore(c, aggregationMode), 0) / sortedCountries.length).toFixed(1)
          : '0.0'}
      </div>
    </div>
    <div class="stat-item">
      <div class="stat-label">Fragility Traps</div>
      <div class="stat-number warn">
        {sortedCountries.filter((c) => c.variants?.high_compute_trap).length}
      </div>
    </div>
    <div class="stat-item">
      <div class="stat-label">High/Critical Vn</div>
      <div class="stat-number">
        {sortedCountries.filter((c) => (c.variants?.vulnerability_index || 0) >= 0.02).length}
      </div>
    </div>
  </div>

  <!-- Editorial Cards Grid -->
  <div class="countries-grid">
    {#each sortedCountries as country}
      {@const activeRank = getActiveRank(country, aggregationMode)}
      {@const activeScore = getActiveScore(country, aggregationMode)}
      {@const rankDelta = getRankDelta(country, aggregationMode)}
      <a
        href={`${base}/countries/${country.id.toLowerCase()}/`}
        class="country-card"
        class:trap-border={country.variants?.high_compute_trap}
      >
        <div class="card-header">
          <div class="country-info">
            <div class="rank-container">
              <span class="rank-badge">#{activeRank}</span>
              {#if aggregationMode !== 'linear' && rankDelta !== 0}
                <span class="delta-badge {rankDelta > 0 ? 'delta-down' : 'delta-up'}">
                  {rankDelta > 0 ? `-${rankDelta}` : `+${Math.abs(rankDelta)}`}
                </span>
              {/if}
            </div>
            <div class="name-group">
              <h3>{country.name}</h3>
              <div class="code-row">
                <span class="country-code">{country.code}</span>
                {#if country.variants?.high_compute_trap}
                  <span class="trap-badge-card" title="High digital infrastructure masks governance or discernment deficits">
                    FRAGILITY TRAP
                  </span>
                {/if}
              </div>
            </div>
          </div>

          <div class="country-score">
            <div class="score-value" style="color: {getBandColor(country.band)}">
              {activeScore.toFixed(1)}
            </div>
            <span class="score-band" style="background-color: {getBandColor(country.band)}">
              Band {country.band}
            </span>
          </div>
        </div>

        {#if country.variants}
          <div class="bottleneck-row">
            <span class="bottleneck-tag">Bottleneck: <strong>{country.variants.bottleneck_pillar}</strong></span>
            <span class="fragility-tag tier-{country.variants.fragility_tier.toLowerCase()}">
              Vn {country.variants.vulnerability_index.toFixed(3)} &middot; {country.variants.fragility_tier}
            </span>
          </div>
        {/if}

        <div class="country-metrics">
          <div class="metric-bar">
            <div class="bar-labels">
              <span class="metric-label">AI Literacy</span>
              <span class="metric-value">{country.pillars.ai_literacy}%</span>
            </div>
            <div class="bar-container">
              <div class="bar-fill" style="width: {country.pillars.ai_literacy}%; background-color: var(--accent-primary);"></div>
            </div>
          </div>

          <div class="metric-bar">
            <div class="bar-labels">
              <span class="metric-label">Critical Discernment</span>
              <span class="metric-value">{country.pillars.critical_discernment}%</span>
            </div>
            <div class="bar-container">
              <div class="bar-fill" style="width: {country.pillars.critical_discernment}%; background-color: #2c8470;"></div>
            </div>
          </div>

          <div class="metric-bar">
            <div class="bar-labels">
              <span class="metric-label">Institutional Governance</span>
              <span class="metric-value">{country.pillars.institutional_governance}%</span>
            </div>
            <div class="bar-container">
              <div class="bar-fill" style="width: {country.pillars.institutional_governance}%; background-color: var(--threat-warning, #b45309);"></div>
            </div>
          </div>

          <div class="metric-bar">
            <div class="bar-labels">
              <span class="metric-label">Digital Infrastructure</span>
              <span class="metric-value">{country.pillars.digital_infrastructure}%</span>
            </div>
            <div class="bar-container">
              <div class="bar-fill" style="width: {country.pillars.digital_infrastructure}%; background-color: var(--text-secondary);"></div>
            </div>
          </div>
        </div>

        <div class="card-footer">
          <div class="country-exposure">
            <span class="exposure-label">Macro Exposure</span>
            <div class="exposure-bar">
              <div class="exposure-fill" style="width: {country.exposure}%"></div>
            </div>
            <span class="exposure-value">{country.exposure}%</span>
          </div>
          <span class="view-profile-cta">Open Dossier &rarr;</span>
        </div>
      </a>
    {/each}
  </div>

  {#if sortedCountries.length === 0}
    <div class="no-results">
      <p>No countries match your current filter criteria.</p>
      <button
        type="button"
        class="reset-filters-btn"
        on:click={() => {
          searchTerm = '';
          selectedRegion = '';
          selectedBand = '';
          showTrapsOnly = false;
          selectedFragilityTier = '';
        }}
      >
        Reset All Filters
      </button>
    </div>
  {/if}
</div>

<style>
  .country-list-container {
    width: 100%;
  }

  /* Aggregation Bar */
  .aggregation-mode-bar {
    background: var(--bg-surface-sunken);
    border: 1px solid var(--border-medium);
    border-radius: 12px;
    padding: 1.1rem 1.25rem;
    margin-bottom: 1.25rem;
  }

  .mode-header {
    margin-bottom: 0.9rem;
  }

  .mode-badge-wrap {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 0.6rem;
    margin-bottom: 0.35rem;
  }

  .mode-badge {
    font-family: var(--font-family-mono);
    background: var(--accent-primary);
    color: var(--btn-primary-text);
    font-size: 0.66rem;
    font-weight: 800;
    padding: 0.16rem 0.5rem;
    border-radius: 9999px;
    letter-spacing: 0.06em;
  }

  .mode-title {
    font-size: 1.08rem;
    font-weight: 800;
    color: var(--text-primary);
  }

  .mode-description {
    font-size: 0.84rem;
    color: var(--text-secondary);
    margin: 0;
    line-height: 1.48;
    max-width: 72ch;
  }

  .mode-buttons-group {
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    gap: 0.55rem;
  }

  .mode-btn {
    background: var(--bg-surface-elevated);
    border: 1px solid var(--border-medium);
    border-radius: 10px;
    padding: 0.65rem 0.85rem;
    text-align: start;
    cursor: pointer;
    display: flex;
    flex-direction: column;
    gap: 0.14rem;
    transition: border-color 0.15s ease, background-color 0.15s ease;
  }

  .mode-btn:hover {
    border-color: var(--accent-primary);
  }

  .mode-btn.is-active {
    background: var(--accent-primary);
    border-color: var(--accent-primary);
    color: var(--btn-primary-text);
  }

  .btn-name {
    font-size: 0.84rem;
    font-weight: 800;
    color: var(--text-primary);
  }

  .mode-btn.is-active .btn-name {
    color: var(--btn-primary-text);
  }

  .btn-sub {
    font-size: 0.72rem;
    color: var(--text-muted);
  }

  .mode-btn.is-active .btn-sub {
    color: var(--btn-primary-text);
    opacity: 0.9;
  }

  .mode-active-alert {
    margin-top: 0.85rem;
    background: var(--bg-surface-elevated);
    border-inline-start: 3px solid var(--accent-primary);
    padding: 0.6rem 0.85rem;
    font-size: 0.8rem;
    color: var(--text-secondary);
    line-height: 1.45;
  }

  .mode-active-alert strong {
    color: var(--text-primary);
    margin-inline-end: 0.35rem;
  }

  /* Filter Toolbar */
  .list-filters-bar {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 0.65rem;
    margin-bottom: 1.15rem;
  }

  .search-box {
    flex: 1 1 220px;
    min-width: 0;
  }

  .search-input {
    width: 100%;
    min-height: 40px;
    padding: 0.45rem 0.8rem;
    border: 1px solid var(--border-medium);
    border-radius: 8px;
    background: var(--bg-surface-elevated);
    color: var(--text-primary);
    font-size: 0.86rem;
    font-family: var(--font-family-sans);
  }

  .search-input:focus {
    outline: none;
    border-color: var(--accent-primary);
  }

  .filter-dropdowns {
    display: flex;
    flex-wrap: wrap;
    gap: 0.5rem;
  }

  .filter-select {
    min-height: 40px;
    max-width: 100%;
    padding: 0.42rem 0.75rem;
    border: 1px solid var(--border-medium);
    border-radius: 8px;
    font-size: 0.8rem;
    background: var(--bg-surface-elevated);
    color: var(--text-primary);
    font-family: var(--font-family-sans);
    cursor: pointer;
  }

  .trap-checkbox-label {
    display: inline-flex;
    align-items: center;
    gap: 0.45rem;
    min-height: 40px;
    cursor: pointer;
    font-size: 0.78rem;
    font-weight: 700;
    color: var(--threat-warning);
    background: var(--threat-warning-bg);
    padding: 0.35rem 0.75rem;
    border-radius: 8px;
    border: 1px solid var(--threat-warning-border);
  }

  /* Hairline Summary KPI Strip */
  .country-stats {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 0.85rem;
    padding: 0.8rem 0;
    border-top: 1px solid var(--border-medium);
    border-bottom: 1px solid var(--border-medium);
    margin-bottom: 1.5rem;
  }

  .stat-item {
    display: flex;
    flex-direction: column;
    gap: 0.14rem;
  }

  .stat-label {
    font-family: var(--font-family-mono);
    font-size: 0.68rem;
    color: var(--text-muted);
    text-transform: uppercase;
    letter-spacing: 0.05em;
    font-weight: 700;
  }

  .stat-number {
    font-family: var(--font-family-mono);
    font-size: 1.45rem;
    font-weight: 800;
    color: var(--text-primary);
    line-height: 1.1;
    font-variant-numeric: tabular-nums;
  }

  .stat-number.accent { color: var(--accent-primary); }
  .stat-number.warn { color: var(--threat-warning); }

  /* Country Grid */
  .countries-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(min(320px, 100%), 1fr));
    gap: 1.15rem;
  }

  .country-card {
    background: var(--bg-surface-elevated);
    padding: 1.15rem 1.2rem;
    border: 1px solid var(--border-medium);
    display: flex;
    flex-direction: column;
    text-decoration: none;
    color: inherit;
    transition: transform 0.15s ease, box-shadow 0.15s ease, border-color 0.15s ease;
  }

  .country-card:hover {
    transform: translate(-2px, -2px);
    box-shadow: 6px 6px 0 0 var(--accent-primary);
    border-color: var(--accent-primary);
  }

  .country-card.trap-border {
    border-inline-start: 4px solid var(--threat-warning);
  }

  .card-header {
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    gap: 0.75rem;
    margin-bottom: 0.75rem;
  }

  .country-info {
    display: flex;
    align-items: flex-start;
    gap: 0.65rem;
    min-width: 0;
  }

  .rank-container {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 0.2rem;
    flex-shrink: 0;
  }

  .rank-badge {
    font-family: var(--font-family-mono);
    font-size: 0.8rem;
    font-weight: 800;
    color: var(--text-primary);
    background: var(--bg-surface-sunken);
    border: 1px solid var(--border-subtle);
    padding: 0.2rem 0.48rem;
    border-radius: 6px;
  }

  .delta-badge {
    font-family: var(--font-family-mono);
    font-size: 0.66rem;
    font-weight: 800;
    padding: 0.08rem 0.35rem;
    border-radius: 4px;
  }

  .delta-down {
    color: var(--threat-critical);
  }

  .delta-up {
    color: var(--threat-sovereign);
  }

  .name-group h3 {
    font-size: 1.08rem;
    font-weight: 800;
    color: var(--text-primary);
    margin: 0 0 0.22rem;
    line-height: 1.22;
  }

  .code-row {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 0.35rem;
  }

  .country-code {
    font-family: var(--font-family-mono);
    font-size: 0.72rem;
    font-weight: 700;
    color: var(--text-muted);
  }

  .trap-badge-card {
    font-family: var(--font-family-mono);
    font-size: 0.62rem;
    font-weight: 800;
    color: var(--threat-warning);
    background: var(--threat-warning-bg);
    border: 1px solid var(--threat-warning-border);
    padding: 0.08rem 0.38rem;
    border-radius: 4px;
  }

  .country-score {
    text-align: end;
    flex-shrink: 0;
  }

  .score-value {
    font-family: var(--font-family-mono);
    font-weight: 800;
    font-size: 1.28rem;
    line-height: 1;
    margin-bottom: 0.22rem;
  }

  .score-band {
    display: inline-block;
    font-family: var(--font-family-mono);
    font-size: 0.66rem;
    font-weight: 800;
    color: #ffffff;
    padding: 0.12rem 0.42rem;
    border-radius: 4px;
  }

  .bottleneck-row {
    display: flex;
    flex-wrap: wrap;
    justify-content: space-between;
    align-items: center;
    gap: 0.4rem;
    background: var(--bg-surface-sunken);
    border-radius: 6px;
    padding: 0.38rem 0.65rem;
    margin-bottom: 0.85rem;
    font-size: 0.72rem;
  }

  .bottleneck-tag {
    color: var(--text-secondary);
  }

  .fragility-tag {
    font-family: var(--font-family-mono);
    font-weight: 700;
  }

  .tier-critical { color: var(--threat-critical); }
  .tier-high { color: var(--threat-warning); }
  .tier-moderate { color: var(--text-secondary); }
  .tier-low { color: var(--threat-sovereign); }

  .country-metrics {
    display: flex;
    flex-direction: column;
    gap: 0.5rem;
    margin-bottom: 0.95rem;
  }

  .metric-bar {
    display: flex;
    flex-direction: column;
    gap: 0.2rem;
  }

  .bar-labels {
    display: flex;
    justify-content: space-between;
    font-size: 0.74rem;
  }

  .metric-label {
    color: var(--text-secondary);
  }

  .metric-value {
    font-family: var(--font-family-mono);
    font-weight: 700;
    color: var(--text-primary);
  }

  .bar-container {
    height: 6px;
    background: var(--bg-surface-sunken);
    border-radius: 9999px;
    overflow: hidden;
  }

  .bar-fill {
    height: 100%;
    border-radius: 9999px;
  }

  .card-footer {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 0.65rem;
    border-top: 1px solid var(--border-subtle);
    padding-top: 0.7rem;
    margin-top: auto;
  }

  .country-exposure {
    display: flex;
    align-items: center;
    gap: 0.45rem;
    font-size: 0.74rem;
  }

  .exposure-label {
    color: var(--text-muted);
  }

  .exposure-bar {
    width: 44px;
    height: 5px;
    background: var(--bg-surface-sunken);
    border-radius: 9999px;
    overflow: hidden;
  }

  .exposure-fill {
    height: 100%;
    background: var(--text-muted);
    border-radius: 9999px;
  }

  .exposure-value {
    font-family: var(--font-family-mono);
    font-weight: 700;
    color: var(--text-secondary);
  }

  .view-profile-cta {
    font-size: 0.78rem;
    font-weight: 800;
    color: var(--accent-primary);
  }

  .no-results {
    text-align: center;
    padding: 2.5rem 1.25rem;
    background: var(--bg-surface-elevated);
    border: 1px solid var(--border-medium);
    border-radius: 12px;
  }

  .reset-filters-btn {
    border: 2px solid var(--text-primary);
    background: var(--bg-surface-elevated);
    color: var(--text-primary);
    padding: 0.5rem 1rem;
    border-radius: 8px;
    cursor: pointer;
    font-weight: 800;
    font-size: 0.82rem;
    box-shadow: 3px 3px 0 0 var(--accent-primary);
  }

  @media (max-width: 900px) {
    .mode-buttons-group {
      grid-template-columns: repeat(2, minmax(0, 1fr));
    }
  }

  @media (max-width: 640px) {
    .mode-buttons-group {
      grid-template-columns: 1fr;
    }

    .country-stats {
      grid-template-columns: repeat(2, 1fr);
    }

    .filter-select {
      flex: 1 1 calc(50% - 0.5rem);
    }
  }
</style>
