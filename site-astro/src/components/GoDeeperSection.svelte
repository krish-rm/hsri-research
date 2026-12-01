<script lang="ts">
  import { dict, localeReady, resolveViewDict, type LocaleKey } from '../i18n/store';
  import type { TranslationDict } from '../i18n/en';

  export let base = '';
  export let ssrLocale: LocaleKey = 'en';
  export let ssrDict: Partial<TranslationDict> | undefined = undefined;
  export let pulseKey: 'steady' | 'stirring' | 'rising' = 'rising';
  export let pulseScore = 8.44;

  $: d = resolveViewDict($dict, $localeReady, ssrLocale, ssrDict);
  $: clampedPulse = Math.max(0, Math.min(10, Number.isFinite(pulseScore) ? pulseScore : 8.44));
  $: pulseState = d.pulse.states[pulseKey] ?? d.pulse.states.rising;
  $: latestCards = d.deeper.cards ?? [];
</script>

<section id="go-deeper" class="foundation-section" aria-label={d.deeper.eyebrow}>
  <div class="foundation-container">
    <div class="foundation-card">
      <div class="foundation-head">{d.deeper.eyebrow}</div>

      <div class="foundation-list">
        <a href={`${base}/seismograph/`} class="foundation-item">
          <div class="fi-copy">
            <span class="fi-kicker">{d.pulse.label}</span>
            <span class="fi-title">{pulseState.word} &mdash; {clampedPulse.toFixed(1)}/10</span>
            <span class="fi-meta">{d.pulse.aiPaceLabel}</span>
          </div>
          <span class="fi-arrow arrow-flip" aria-hidden="true">&rarr;</span>
        </a>

        {#each latestCards.slice(1, 5) as card}
          <a href={`${base}${card.href}`} class="foundation-item">
            <div class="fi-copy">
              <span class="fi-kicker">{card.tag}</span>
              <span class="fi-title">{card.title}</span>
              <span class="fi-meta">{card.desc}</span>
            </div>
            <span class="fi-arrow arrow-flip" aria-hidden="true">&rarr;</span>
          </a>
        {/each}
      </div>
    </div>
  </div>
</section>

<style>
  .foundation-section {
    contain: layout style;
    padding: clamp(1.75rem, 3.6vw, 3rem) 0;
    background: var(--bg-canvas);
  }

  .foundation-container {
    max-width: 1120px;
    margin: 0 auto;
    padding: 0 clamp(1rem, 3vw, 2.25rem);
  }

  .foundation-card {
    padding: 0.4rem 1rem;
    border-radius: 14px;
    background: var(--bg-surface);
    border: 1px solid var(--border-subtle);
  }

  .foundation-head {
    font-family: var(--font-family-mono);
    font-size: 0.74rem;
    font-weight: 900;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    color: var(--text-primary);
    padding: 0.85rem 0.25rem 0.75rem;
    border-bottom: 1.5px solid var(--border-strong);
  }

  .foundation-list {
    display: flex;
    flex-direction: column;
  }

  .foundation-item {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 1rem;
    padding: 0.95rem 0.35rem;
    border-top: 1px solid var(--border-subtle);
    text-decoration: none;
    transition: background-color 0.14s ease;
  }

  .foundation-item:first-child {
    border-top: 0;
  }

  .foundation-item:hover {
    background: var(--accent-primary-glow);
  }

  .fi-copy {
    display: flex;
    flex-direction: column;
    gap: 0.2rem;
    min-width: 0;
    text-align: start;
  }

  .fi-kicker {
    font-family: var(--font-family-mono);
    font-size: 0.66rem;
    font-weight: 800;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: var(--accent-primary);
  }

  .fi-title {
    font-size: 1rem;
    font-weight: 800;
    line-height: 1.3;
    color: var(--text-primary);
  }

  .fi-meta {
    font-size: 0.84rem;
    line-height: 1.45;
    color: var(--text-secondary);
  }

  .fi-arrow {
    font-size: 1rem;
    font-weight: 800;
    color: var(--accent-primary);
    flex-shrink: 0;
  }

  :global([dir='rtl']) .foundation-head,
  :global([dir='rtl']) .fi-kicker {
    font-family: var(--font-family-sans);
    letter-spacing: 0;
  }

  :global([dir='rtl']) .arrow-flip {
    display: inline-block;
    transform: scaleX(-1);
  }
</style>
