<script lang="ts">
  import { activeLocale, dict, getCountryDisplayName, localeReady, resolveViewDict, type LocaleKey } from '../i18n/store';
  import type { TranslationDict } from '../i18n/en';
  import { trackEvent } from '../lib/privacyStorage';
  import { countryContextStore } from '../lib/countryContext';
  import CountrySkySelect from './CountrySkySelect.svelte';
  import TotoCinemaPlayer from './TotoCinemaPlayer.svelte';

  export let base = '';
  export let ssrLocale: LocaleKey = 'en';
  export let ssrDict: Partial<TranslationDict> | undefined = undefined;

  $: d = resolveViewDict($dict, $localeReady, ssrLocale, ssrDict);
  $: effectiveLocale = (!$localeReady && ssrLocale !== 'en' ? ssrLocale : $activeLocale) as LocaleKey;

  $: activeCountryName =
    $countryContextStore.iso && $countryContextStore.iso !== 'GLOBAL'
      ? getCountryDisplayName($countryContextStore.iso, $countryContextStore.countryName, effectiveLocale)
      : '';

  function handleCta(target: 'breakthrough' | 'country' | 'toto' | 'sandbox') {
    trackEvent('hero_cta_click', { target });
  }
</script>

<section class="hero-story">
  <div class="hero-container">
    <!-- BAND 1: Wide Editorial Lead Header (Story Kicker + Location Control -> Headline -> Subhead & CTA) -->
    <div class="hero-lead-band">
      <div class="hero-kicker-row">
        <span class="eyebrow-kicker">
          <span class="pulse-dot" aria-hidden="true"></span>
          <span>{d.hero.eyebrow}</span>
        </span>

        <CountrySkySelect {ssrLocale} {ssrDict} />
      </div>

      <h1 class="hero-title">
        {d.hero.headlineLead}<span class="hero-title-accent">{d.hero.headlineAccent}</span>
      </h1>

      <div class="hero-lead-foot">
        <p class="hero-subhead">{d.hero.subhead}</p>

        <div class="cta-row">
          <a href="#wish-doors" class="btn-primary-hero" onclick={() => handleCta('breakthrough')}>
            <span id="hero-cta-primary-label">
              {activeCountryName
                ? d.hero.ctaCountryPrimary.replace('{country}', activeCountryName)
                : d.hero.ctaPrimary}
            </span>
            <span class="arrow-flip" aria-hidden="true">&rarr;</span>
          </a>
        </div>
      </div>
    </div>

    <!-- BAND 2: 3-Tile Editorial Mosaic (Wide Dawn Horizon + 2 Action Pathway Cards) -->
    <div class="hero-mosaic-grid">
      <div class="hero-cinema-tile">
        <TotoCinemaPlayer base={base} compact={true} {ssrLocale} {ssrDict} />
      </div>

      <div class="hero-format-stack" aria-label={d.hero.eyebrow}>
        <a href="#country-check" class="format-card fc-country" onclick={() => handleCta('country')}>
          <svg class="fc-art" viewBox="0 0 320 200" preserveAspectRatio="xMidYMid slice" aria-hidden="true">
            <rect width="320" height="200" fill="#1b6756" />
            <path d="M0 150 L76 96 L142 132 L224 76 L320 124 L320 200 L0 200 Z" fill="#142531" fill-opacity="0.72" />
            <circle cx="245" cy="54" r="22" fill="#fbf7ee" fill-opacity="0.82" />
          </svg>
          <span class="fc-scrim" aria-hidden="true"></span>
          <span class="fc-eyebrow">
            <span class="fc-dot" aria-hidden="true"></span>
            {d.country.benchmarkBadge}
          </span>
          <span class="fc-title-row">
            <span id="hero-cta-secondary-label" class="fc-title">
              {activeCountryName
                ? d.hero.ctaCountrySecondary.replace('{country}', activeCountryName)
                : d.hero.ctaSecondary}
            </span>
            <span class="fc-arrow arrow-flip" aria-hidden="true">&rarr;</span>
          </span>
        </a>

        <a href={`${base}/sandbox/`} class="format-card fc-sandbox" onclick={() => handleCta('sandbox')}>
          <svg class="fc-art" viewBox="0 0 320 200" preserveAspectRatio="xMidYMid slice" aria-hidden="true">
            <rect width="320" height="200" fill="#1e1915" />
            <path d="M0 130 Q72 68 144 126 T278 110 T320 92" fill="none" stroke="#5eead4" stroke-width="3" />
            <path d="M0 160 Q88 120 170 154 T320 140" fill="none" stroke="#fbbf24" stroke-opacity="0.7" stroke-width="2" />
          </svg>
          <span class="fc-scrim" aria-hidden="true"></span>
          <span class="fc-eyebrow">
            <span class="fc-dot" aria-hidden="true"></span>
            {d.headerUi.nav.sandboxBadge}
          </span>
          <span class="fc-title-row">
            <span class="fc-title">{d.headerUi.nav.sandbox}</span>
            <span class="fc-arrow arrow-flip" aria-hidden="true">&rarr;</span>
          </span>
        </a>
      </div>
    </div>
  </div>
</section>

<style>
  .hero-story {
    position: relative;
    z-index: 30;
    padding: clamp(1.35rem, 2.8vw, 2.25rem) 0 clamp(1.5rem, 3vw, 2.35rem);
    background: var(--bg-surface-sunken);
    border-bottom: 1px solid var(--border-subtle);
  }

  .hero-container {
    max-width: 1240px;
    margin: 0 auto;
    padding: 0 clamp(1rem, 3vw, 2.25rem);
  }

  /* Band 1: Full-width Lead Editorial Header */
  .hero-lead-band {
    padding-bottom: 1.35rem;
    margin-bottom: 1.35rem;
    border-bottom: 1px solid var(--border-medium);
  }

  .hero-kicker-row {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 0.5rem 0.9rem;
    margin-bottom: 0.8rem;
  }

  .eyebrow-kicker {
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

  :global([dir='rtl']) .eyebrow-kicker {
    font-family: var(--font-family-sans);
    letter-spacing: 0;
  }

  .pulse-dot {
    width: 8px;
    height: 8px;
    border-radius: 50%;
    background: var(--accent-primary);
    flex-shrink: 0;
  }

  .hero-title {
    font-family: var(--font-family-sans);
    font-size: clamp(1.95rem, 3.6vw, 3rem);
    font-weight: 800;
    line-height: 1.14;
    letter-spacing: -0.025em;
    color: var(--text-primary);
    max-width: 32ch;
    margin: 0 0 0.9rem;
  }

  .hero-title-accent {
    color: var(--accent-primary);
  }

  :global([dir='rtl']) .hero-title {
    letter-spacing: 0;
    line-height: 1.24;
  }

  .hero-lead-foot {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 0.95rem 1.75rem;
  }

  .hero-subhead {
    font-size: clamp(0.96rem, 1.3vw, 1.06rem);
    line-height: 1.54;
    color: var(--text-secondary);
    max-width: 58ch;
    margin: 0;
    flex: 1 1 320px;
  }

  .cta-row {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 0.65rem;
    flex-shrink: 0;
  }

  .btn-primary-hero {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    gap: 0.5rem;
    min-height: 46px;
    padding: 0.68rem 1.3rem;
    border-radius: 8px;
    border: 2px solid var(--text-primary);
    background: var(--bg-surface-elevated);
    color: var(--text-primary);
    font-weight: 800;
    font-size: 0.92rem;
    text-decoration: none;
    box-shadow: 4px 4px 0 0 var(--accent-primary);
    transition: transform 0.16s ease, background-color 0.16s ease, color 0.16s ease, border-color 0.16s ease;
  }

  .btn-primary-hero:hover {
    background: var(--accent-primary);
    border-color: var(--accent-primary);
    color: var(--btn-primary-text);
    transform: translate(-1px, -1px);
  }

  /* Band 2: 3-Tile Mosaic Below Headline */
  .hero-mosaic-grid {
    display: grid;
    grid-template-columns: minmax(0, 1.75fr) minmax(0, 1fr);
    gap: 1.15rem;
    align-items: stretch;
  }

  .hero-cinema-tile {
    min-width: 0;
    display: flex;
  }

  .hero-cinema-tile :global(.toto-cinema-card) {
    max-width: none;
    width: 100%;
    height: 100%;
    display: flex;
    flex-direction: column;
    border-radius: 12px;
  }

  .hero-cinema-tile :global(.cinema-frame-box) {
    height: 100%;
    display: flex;
    flex-direction: column;
  }

  .hero-cinema-tile :global(.cinema-viewport) {
    flex: 1 1 auto;
    aspect-ratio: 16 / 8.6;
    min-height: 220px;
  }

  .hero-cinema-tile :global(.qh-caption-overlay) {
    flex-wrap: wrap;
    margin-top: auto;
  }

  /* Right 2-Card Stack */
  .hero-format-stack {
    display: flex;
    flex-direction: column;
    gap: 0.95rem;
    min-width: 0;
  }

  .format-card {
    position: relative;
    flex: 1 1 0;
    min-height: 164px;
    border-radius: 12px;
    overflow: hidden;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    padding: 1rem 1.05rem;
    text-decoration: none;
    border: 1px solid var(--border-subtle);
    transition: transform 0.16s ease, border-color 0.16s ease;
  }

  .format-card:hover {
    transform: translateY(-2px);
    border-color: var(--accent-primary);
  }

  .fc-art {
    position: absolute;
    inset: 0;
    width: 100%;
    height: 100%;
    display: block;
  }

  .fc-scrim {
    position: absolute;
    inset: 0;
    background: linear-gradient(180deg, rgba(15, 23, 42, 0.34) 0%, rgba(15, 23, 42, 0.78) 100%);
  }

  .fc-eyebrow {
    position: relative;
    z-index: 2;
    display: inline-flex;
    align-items: center;
    gap: 0.4rem;
    font-family: var(--font-family-mono);
    font-size: 0.68rem;
    font-weight: 800;
    letter-spacing: 0.09em;
    text-transform: uppercase;
    color: #f8fafc;
  }

  .fc-dot {
    width: 7px;
    height: 7px;
    border-radius: 50%;
    background: var(--accent-gradient-end);
    flex-shrink: 0;
  }

  .fc-title-row {
    position: relative;
    z-index: 2;
    display: flex;
    align-items: flex-end;
    justify-content: space-between;
    gap: 0.75rem;
  }

  .fc-title {
    font-family: var(--font-family-sans);
    font-size: 1.15rem;
    font-weight: 800;
    line-height: 1.24;
    color: #ffffff;
  }

  .fc-arrow {
    font-size: 1.1rem;
    font-weight: 800;
    color: #ffffff;
    flex-shrink: 0;
  }

  :global([dir='rtl']) .fc-eyebrow {
    font-family: var(--font-family-sans);
    letter-spacing: 0;
  }

  :global([dir='rtl']) .arrow-flip {
    display: inline-block;
    transform: scaleX(-1);
  }

  @media (max-width: 860px) {
    .hero-mosaic-grid {
      grid-template-columns: 1fr;
    }

    .hero-cinema-tile :global(.cinema-viewport) {
      aspect-ratio: 16 / 9;
      min-height: 185px;
    }

    .hero-lead-band {
      padding-bottom: 1.1rem;
      margin-bottom: 1.1rem;
    }

    .cta-row,
    .btn-primary-hero {
      width: 100%;
    }

    .format-card {
      min-height: 132px;
    }
  }

  @media (max-width: 768px) {
    .hero-story {
      padding-top: 1.5rem;
      padding-bottom: 3rem;
    }

    .hero-lead-band {
      padding-bottom: 1.5rem;
      margin-bottom: 1.5rem;
    }

    .hero-mosaic-grid {
      gap: 1.4rem;
    }
  }
</style>
