<script lang="ts">
  import scoresData from '../data/country_scores.json';

  let {
    selectedId = null,
    countries = scoresData.countries,
    onClose = () => {}
  }: {
    selectedId: string | null;
    countries?: any[];
    onClose?: () => void;
  } = $props();

  const base = (import.meta.env.BASE_URL || '').replace(/\/$/, '');

  let selected = $derived.by(() => {
    if (!selectedId) return null;
    return countries.find((c: any) => (c.id || '').toLowerCase() === selectedId.toLowerCase()) ?? null;
  });

  function tier(c: any) {
    const h = c?.H_Layer2 ?? c?.H_L2 ?? c?.variants?.hsri_leontief ?? 0;
    const delta = c?.rank_delta ?? c?.variants?.rank_delta_leo ?? 0;
    if (h >= 0.40 && delta > -15) {
      return { label: 'Resilient Sovereignty', cls: 'sovereign' };
    }
    if (h >= 0.25 && delta > -15) {
      return { label: 'Transitional', cls: 'warning' };
    }
    return { label: 'High-Compute Fragility Trap', cls: 'critical' };
  }

  function halfLifeLabel(h: any) {
    const v = h ?? 48;
    if (v >= 336) return `${v}+ Hours · Resilient Autarky`;
    if (v >= 72) return `${v} Hours · Sustained Hold`;
    if (v >= 24) return `${v} Hours · Constrained Window`;
    return `${v} Hours · High Cloud Exposure`;
  }

  function cliff(c: any): string {
    if (!c) return '';
    const b = c.variants?.bottleneck_pillar ?? c.bottleneck_pillar ?? 'institutional capacity';
    const isTrap = c.variants?.high_compute_trap ?? c.high_compute_trap ?? false;
    const trap = isTrap
      ? 'High digital infrastructure masks acute deficits in ' + b.toLowerCase() + '.'
      : 'Balanced capacity preserves manual fallback under severance.';
    const exp = c.exposure != null ? ` Macro exposure ${c.exposure}%.` : '';
    return `${trap}${exp} Bottleneck: ${b}.`;
  }

  let sheetY = $state(0);
  let dragging = $state(false);
  let startTouchY = 0;

  function onTouchStart(e: TouchEvent) {
    dragging = true;
    startTouchY = e.touches[0].clientY;
  }

  function onTouchMove(e: TouchEvent) {
    if (!dragging) return;
    const dy = e.touches[0].clientY - startTouchY;
    if (dy > 0) sheetY = dy;
  }

  function onTouchEnd() {
    dragging = false;
    if (sheetY > 120) {
      onClose();
    }
    sheetY = 0;
  }

  function onKeydown(e: KeyboardEvent) {
    if (e.key === 'Escape') {
      onClose();
    }
  }
</script>

<svelte:window onkeydown={onKeydown} />

{#if selected}
  {@const t = tier(selected)}
  {@const th = selected.T_half_h ?? selected.variants?.T_half_h ?? 48}
  {@const d = selected.rank_delta ?? selected.variants?.rank_delta_leo ?? 0}
  <div class="inspector-shadow-wrap">
    <aside
      class="inspector"
      role="dialog"
      aria-modal="false"
      aria-label={`${selected.name} sovereign telemetry`}
      style:transform={sheetY ? `translateY(${sheetY}px)` : undefined}
      ontouchstart={onTouchStart}
      ontouchmove={onTouchMove}
      ontouchend={onTouchEnd}
    >
      <div class="drag-handle" aria-hidden="true"></div>
      <button type="button" class="close" aria-label="Close inspector" onclick={onClose}>&times;</button>

      <div class="head">
        <div class="head-info">
          <span class="tier-kicker" class:sovereign={t.cls === 'sovereign'} class:warning={t.cls === 'warning'} class:critical={t.cls === 'critical'}>
            {t.label}
          </span>
          <div class="name">
            {selected.name} <span class="code">{selected.code}</span>
          </div>
          <div class="meta">
            {selected.region ?? '—'} &middot; {selected.peerGroup ?? selected.incomeGroup ?? 'Benchmark'} &middot; L2 Rank #{selected.rank_L2 ?? selected.rank}
          </div>
        </div>
      </div>

      <div class="metrics">
        <div class="metric">
          <div class="label">Decoupling Half-Life (T<sub>half</sub>)</div>
          <div class="value" class:sovereign={t.cls === 'sovereign'} class:warning={t.cls === 'warning'} class:critical={t.cls === 'critical'}>
            {halfLifeLabel(th)}
          </div>
          {#if selected.ci_95 || selected.variants?.ci_95}
            <div class="sub">
              95% CI [{(selected.ci_95 ?? selected.variants?.ci_95)[0]} &ndash; {(selected.ci_95 ?? selected.variants?.ci_95)[1]}] &middot; Dirichlet B=1000
            </div>
          {/if}
        </div>
        <div class="metric">
          <div class="label">Dual-Layer Rank Delta</div>
          <div class="delta">
            L1 #{selected.rank_L1 ?? selected.legacy_rank_linear ?? '—'} &rarr; L2 #{selected.rank_L2 ?? selected.rank ?? '—'}
            <span class="badge" class:neg={d < 0} class:pos={d > 0}>
              {d === 0 ? '0' : d < 0 ? `${d}` : `+${d}`}
            </span>
          </div>
          <div class="sub">
            Leontief floor &beta;=0.50 &middot; {selected.variants?.high_compute_trap || selected.high_compute_trap ? 'High-Compute Trap' : 'Balanced Profile'}
          </div>
        </div>
      </div>

      <div class="pillars">
        <div class="label">4-Pillar Balance</div>
        <div class="bars">
          {#each [
            ['P1 Cognitive Discernment', selected.pillars?.critical_discernment ?? selected.pillars?.ai_literacy ?? selected.pillars?.P1 ?? 0, 'var(--accent-primary)'],
            ['P2 Institutional Agency', selected.pillars?.institutional_governance ?? selected.pillars?.institutional ?? selected.pillars?.P2 ?? 0, '#2c8470'],
            ['P3 Tech Exposure', selected.pillars?.digital_infrastructure ?? selected.pillars?.technological ?? selected.pillars?.P3 ?? 0, 'var(--threat-warning, #b45309)'],
            ['P4 Societal Resilience', selected.pillars?.social ?? selected.pillars?.economic ?? selected.pillars?.P4 ?? 0, 'var(--threat-sovereign, #1b6756)']
          ] as [pLabel, val, col]}
            <div class="bar-row">
              <span class="bar-label">{pLabel}</span>
              <div class="bar-track">
                <div
                  class="bar-fill"
                  style:width={`${Math.max(4, Math.min(100, Number(val)))}%`}
                  style:background={col}
                ></div>
              </div>
              <span class="bar-val">{Number(val).toFixed(1)}</span>
            </div>
          {/each}
        </div>
      </div>

      <div class="cliff">
        <div class="label">Decoupling Cliff Diagnosis</div>
        <p>{cliff(selected)}</p>
      </div>

      <a class="cta" href={`${base}/countries/${(selected.id || '').toLowerCase()}/`}>
        View Full Sovereign Dossier &amp; SWOT &rarr;
      </a>
      <div class="prov">HSRI Research Consortium &middot; DOI 10.5281/zenodo.23441742 &middot; CC BY-SA 4.0</div>
    </aside>
  </div>
{/if}

<style>
  .inspector-shadow-wrap {
    padding-inline-end: 8px;
    padding-bottom: 8px;
  }

  .inspector {
    position: relative;
    background: var(--bg-surface-elevated);
    border: 1px solid var(--border-medium);
    box-shadow: 8px 8px 0 0 var(--accent-primary);
    padding: 1.25rem;
    display: flex;
    flex-direction: column;
    gap: 0.9rem;
    box-sizing: border-box;
  }

  .drag-handle {
    display: none;
  }

  .close {
    position: absolute;
    top: 10px;
    inset-inline-end: 10px;
    width: 28px;
    height: 28px;
    border-radius: 50%;
    border: 1px solid var(--border-medium);
    background: var(--bg-surface);
    color: var(--text-muted);
    cursor: pointer;
    font-size: 18px;
    line-height: 1;
    display: flex;
    align-items: center;
    justify-content: center;
  }

  .close:hover {
    color: var(--text-primary);
    border-color: var(--accent-primary);
  }

  .head {
    padding-inline-end: 2rem;
    padding-bottom: 0.75rem;
    border-bottom: 1px solid var(--border-subtle);
  }

  .tier-kicker {
    display: inline-block;
    font-family: var(--font-family-mono);
    font-size: 0.68rem;
    font-weight: 800;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    margin-bottom: 0.25rem;
  }

  .tier-kicker.sovereign { color: var(--threat-sovereign); }
  .tier-kicker.warning { color: var(--threat-warning); }
  .tier-kicker.critical { color: var(--threat-critical); }

  .name {
    font-weight: 800;
    color: var(--text-primary);
    font-size: 1.28rem;
    line-height: 1.2;
  }

  .code {
    font-family: var(--font-family-mono);
    font-size: 0.76rem;
    color: var(--text-muted);
    font-weight: 600;
    margin-inline-start: 4px;
  }

  .meta {
    font-size: 0.78rem;
    color: var(--text-secondary);
    margin-top: 0.2rem;
  }

  .metrics {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 0.85rem;
    padding-bottom: 0.8rem;
    border-bottom: 1px solid var(--border-subtle);
  }

  .label {
    font-family: var(--font-family-mono);
    font-size: 0.66rem;
    font-weight: 800;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    color: var(--text-muted);
    margin-bottom: 0.25rem;
  }

  .value {
    font-weight: 800;
    font-size: 0.94rem;
    color: var(--text-primary);
    line-height: 1.3;
  }

  .value.sovereign { color: var(--threat-sovereign); }
  .value.warning { color: var(--threat-warning); }
  .value.critical { color: var(--threat-critical); }

  .sub {
    font-size: 0.72rem;
    color: var(--text-muted);
    margin-top: 0.2rem;
    line-height: 1.35;
  }

  .delta {
    font-family: var(--font-family-mono);
    font-size: 0.86rem;
    font-weight: 800;
    color: var(--text-primary);
    display: flex;
    gap: 0.4rem;
    align-items: center;
    flex-wrap: wrap;
  }

  .badge {
    font-size: 0.72rem;
    padding: 0.08rem 0.42rem;
    border-radius: 6px;
    border: 1px solid var(--border-medium);
  }

  .badge.neg {
    color: var(--threat-critical);
    background: var(--bg-surface-sunken);
  }

  .badge.pos {
    color: var(--threat-sovereign);
    background: var(--threat-sovereign-bg);
  }

  .bars {
    display: flex;
    flex-direction: column;
    gap: 0.45rem;
  }

  .bar-row {
    display: grid;
    grid-template-columns: 155px 1fr 38px;
    gap: 0.5rem;
    align-items: center;
  }

  .bar-label {
    font-size: 0.76rem;
    color: var(--text-secondary);
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }

  .bar-track {
    height: 7px;
    background: var(--bg-surface-sunken);
    border-radius: 9999px;
    overflow: hidden;
  }

  .bar-fill {
    height: 100%;
    border-radius: 9999px;
    transition: width 0.3s ease;
  }

  .bar-val {
    font-family: var(--font-family-mono);
    font-size: 0.75rem;
    font-weight: 700;
    color: var(--text-primary);
    text-align: end;
  }

  .cliff p {
    margin: 0;
    font-size: 0.84rem;
    color: var(--text-secondary);
    line-height: 1.48;
    background: var(--bg-surface-sunken);
    border-inline-start: 3px solid var(--accent-primary);
    padding: 0.65rem 0.8rem;
  }

  .cta {
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 0.65rem 1rem;
    border-radius: 8px;
    border: 2px solid var(--text-primary);
    background: var(--bg-surface-elevated);
    color: var(--text-primary);
    text-decoration: none;
    font-weight: 800;
    font-size: 0.85rem;
    box-shadow: 4px 4px 0 0 var(--accent-primary);
    transition: background-color 0.15s ease, color 0.15s ease, border-color 0.15s ease;
  }

  .cta:hover {
    background: var(--accent-primary);
    border-color: var(--accent-primary);
    color: var(--btn-primary-text);
  }

  .prov {
    font-family: var(--font-family-mono);
    font-size: 0.64rem;
    color: var(--text-muted);
    text-align: center;
  }

  @media (max-width: 768px) {
    .inspector-shadow-wrap {
      padding: 0;
    }

    .inspector {
      position: fixed;
      left: 10px;
      right: 10px;
      bottom: 10px;
      z-index: 60;
      max-height: min(74vh, 580px);
      overflow-y: auto;
      border-radius: 14px;
      background: var(--bg-surface-elevated);
      border: 1.5px solid var(--border-medium);
      box-shadow: 0 20px 40px rgba(0, 0, 0, 0.35);
      animation: sheetIn 0.28s cubic-bezier(0.16, 1, 0.3, 1);
    }

    .drag-handle {
      display: block;
      width: 36px;
      height: 4px;
      border-radius: 9999px;
      background: var(--border-medium);
      margin: 0 auto 4px auto;
    }

    .metrics {
      grid-template-columns: 1fr;
    }

    .bar-row {
      grid-template-columns: 1fr 1fr 38px;
    }

    .bar-row .bar-label {
      grid-column: 1 / -1;
    }
  }

  @keyframes sheetIn {
    from {
      transform: translateY(16px);
      opacity: 0;
    }
    to {
      transform: translateY(0);
      opacity: 1;
    }
  }
</style>
