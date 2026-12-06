<script lang="ts">
  import { onMount } from 'svelte';
  import SovereignGlobe from './SovereignGlobe.svelte';
  import SovereignInspectorCard from './SovereignInspectorCard.svelte';
  import scoresData from '../data/country_scores.json';

  let {
    countries = scoresData.countries,
    totalCount = 148
  }: {
    countries?: any[];
    totalCount?: number;
  } = $props();

  const base = (import.meta.env.BASE_URL || '').replace(/\/$/, '');

  let selectedId: string | null = $state(null);

  const featuredLeaderId =
    [...countries].sort((a, b) => (a.rank_L2 ?? a.rank ?? 999) - (b.rank_L2 ?? b.rank ?? 999))[0]?.id ?? 'nor';

  const quickLeaders = $derived.by(() =>
    ['nor', 'fin', 'usa', 'jpn', 'deu', 'sgp']
      .map((id) => countries.find((c) => (c.id || '').toLowerCase() === id))
      .filter(Boolean)
  );

  let auditCount = $derived(Math.max(0, totalCount - countries.length));

  onMount(() => {
    // Pre-populate top benchmark nation on desktop while keeping mobile unobstructed until tap
    if (typeof window !== 'undefined' && window.matchMedia('(min-width: 769px)').matches && !selectedId) {
      selectedId = featuredLeaderId;
    }
  });

  function handleSelect(id: string | null) {
    selectedId = id;
  }

  function handleClose() {
    selectedId = null;
  }
</script>

<div class="globe-layout">
  <div class="globe-main">
    <SovereignGlobe
      {countries}
      bind:selectedId
      onSelect={handleSelect}
    />
    <p class="scope-note">
      <strong>Sample scope:</strong> {countries.length} rated benchmark nations; {auditCount} additional countries carry non-imputed empirical coverage profiles.
      <a href={`${base}/coverage/`}>Coverage audit &rarr;</a> &middot;
      <a href={`${base}/data/`}>Open datasets</a>
    </p>
  </div>

  <div class="globe-inspector" id="globe-inspector">
    {#if selectedId}
      <SovereignInspectorCard
        {selectedId}
        {countries}
        onClose={handleClose}
      />
    {:else}
      <div class="placeholder-shadow-wrap">
        <div class="inspector-placeholder">
          <div class="ph-kicker">SOVEREIGN TELEMETRY INSPECTOR</div>
          <div class="ph-title">Select a Nation on the Globe</div>
          <p>
            Inspect Decoupling Half-Life, Layer 1 vs Layer 2 rank delta, and weakest-link constraints across all {countries.length} benchmark economies.
          </p>

          <div class="ph-legend">
            <span><i style="background:#10b981"></i> Resilient</span>
            <span><i style="background:#f59e0b"></i> Transitional</span>
            <span><i style="background:#ef4444"></i> Fragility Trap</span>
          </div>

          {#if quickLeaders.length > 0}
            <div class="ph-quick">
              <span class="ph-quick-lbl">Quick inspect:</span>
              <div class="ph-chips">
                {#each quickLeaders as qc}
                  <button type="button" class="ph-chip" onclick={() => (selectedId = qc.id)}>
                    {qc.name}
                  </button>
                {/each}
              </div>
            </div>
          {/if}
        </div>
      </div>
    {/if}
  </div>
</div>

<style>
  .globe-layout {
    display: grid;
    grid-template-columns: minmax(0, 1.45fr) minmax(0, 0.9fr);
    gap: 1.35rem;
    align-items: start;
  }

  .globe-main {
    min-width: 0;
  }

  .globe-inspector {
    min-width: 0;
    position: sticky;
    top: 88px;
  }

  .placeholder-shadow-wrap {
    padding-inline-end: 8px;
    padding-bottom: 8px;
  }

  .inspector-placeholder {
    background: var(--bg-surface-elevated);
    border: 1px solid var(--border-medium);
    box-shadow: 8px 8px 0 0 var(--accent-primary);
    padding: 1.35rem;
    display: flex;
    flex-direction: column;
    gap: 0.75rem;
  }

  .ph-kicker {
    font-family: var(--font-family-mono);
    font-size: 0.68rem;
    font-weight: 800;
    letter-spacing: 0.08em;
    color: var(--accent-primary);
  }

  .ph-title {
    font-weight: 800;
    color: var(--text-primary);
    font-size: 1.15rem;
    line-height: 1.25;
  }

  .inspector-placeholder p {
    margin: 0;
    color: var(--text-secondary);
    font-size: 0.88rem;
    line-height: 1.52;
  }

  .ph-legend {
    display: flex;
    gap: 0.85rem;
    font-size: 0.76rem;
    color: var(--text-muted);
    flex-wrap: wrap;
    padding-bottom: 0.65rem;
    border-bottom: 1px solid var(--border-subtle);
  }

  .ph-legend span {
    display: flex;
    align-items: center;
    gap: 0.35rem;
  }

  .ph-legend i {
    width: 8px;
    height: 8px;
    border-radius: 50%;
    display: inline-block;
  }

  .ph-quick {
    display: flex;
    flex-direction: column;
    gap: 0.45rem;
  }

  .ph-quick-lbl {
    font-family: var(--font-family-mono);
    font-size: 0.68rem;
    font-weight: 700;
    color: var(--text-muted);
    text-transform: uppercase;
  }

  .ph-chips {
    display: flex;
    flex-wrap: wrap;
    gap: 0.4rem;
  }

  .ph-chip {
    padding: 0.32rem 0.68rem;
    border-radius: 9999px;
    border: 1px solid var(--border-medium);
    background: var(--bg-surface);
    color: var(--text-primary);
    font-size: 0.76rem;
    font-weight: 700;
    cursor: pointer;
  }

  .ph-chip:hover {
    border-color: var(--accent-primary);
    color: var(--accent-primary);
  }

  .scope-note {
    margin-top: 0.75rem;
    font-size: 0.82rem;
    color: var(--text-secondary);
    background: var(--bg-surface-sunken);
    border-inline-start: 3px solid var(--accent-primary);
    padding: 0.6rem 0.85rem;
    line-height: 1.45;
  }

  .scope-note a {
    color: var(--accent-primary);
    font-weight: 700;
    text-decoration: underline;
    text-underline-offset: 2px;
  }

  @media (max-width: 980px) {
    .globe-layout {
      grid-template-columns: 1fr;
    }

    .globe-inspector {
      position: static;
    }
  }
</style>
