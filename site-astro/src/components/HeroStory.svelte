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

  $: meetTotoHeading = d.totoCard.heading.replace(/[.。!！]+$/, '');

  function handleCta(target: 'breakthrough' | 'country' | 'toto' | 'sandbox') {
    trackEvent('hero_cta_click', { target });
  }
</script>

<section class="hero-story">
  <div class="hero-container">
    <div class="hero-magazine-grid">
      <!-- COLUMN 1: LEAD EDITORIAL STORY (16:9 Toto Horizon + Kept Change Pill + H1 + CTA) -->
      <div class="hero-lead-col">
        <div class="lead-media-wrap">
          <TotoCinemaPlayer base={base} compact={true} {ssrLocale} {ssrDict} />
        </div>

        <div class="hero-kicker-row">
          <div class="eyebrow-pill">
            <span class="pulse-dot" aria-hidden="true"></span>
            <span>{d.hero.eyebrow}</span>
          </div>

          <CountrySkySelect {ssrLocale} {ssrDict} />
        </div>

        <h1 class="hero-title">
          {d.hero.headlineLead}<span class="hero-title-accent">{d.hero.headlineAccent}</span>
        </h1>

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

      <!-- COLUMN 2: 3 STACKED FORMAT CARDS (Toto / Country Check / Shock Simulator) -->
      <div class="hero-format-col" aria-label={d.hero.eyebrow}>
        <a href={`${base}/toto/`} class="format-card fc-toto" onclick={() => handleCta('toto')}>
          <svg class="fc-art" viewBox="0 0 320 240" preserveAspectRatio="xMidYMid slice" aria-hidden="true">
            <defs>
              <radialGradient id="fc-orb" cx="50%" cy="46%" r="50%">
                <stop offset="0%" stop-color="#fffbeb" stop-opacity="0.95" />
                <stop offset="45%" stop-color="#5eead4" stop-opacity="0.45" />
                <stop offset="100%" stop-color="#142531" stop-opacity="0" />
              </radialGradient>
            </defs>
            <rect width="320" height="240" fill="#142531" />
            <circle cx="160" cy="112" r="78" fill="url(#fc-orb)" />
            <circle cx="160" cy="112" r="52" fill="none" stroke="#5eead4" stroke-opacity="0.55" stroke-width="1.6" stroke-dasharray="6 4" />
            <circle cx="160" cy="112" r="21" fill="#fdfbf7" />
          </svg>
          <span class="fc-scrim" aria-hidden="true"></span>
          <span class="fc-eyebrow">
            <span class="fc-dot" aria-hidden="true"></span>
            {d.totoCard.eyebrow}
          </span>
          <span class="fc-title">{meetTotoHeading}</span>
        </a>

        <a href="#country-check" class="format-card fc-country" onclick={() => handleCta('country')}>
          <svg class="fc-art" viewBox="0 0 320 240" preserveAspectRatio="xMidYMid slice" aria-hidden="true">
            <rect width="320" height="240" fill="#1b6756" />
            <path d="M0 175 L76 116 L142 154 L224 92 L320 144 L320 240 L0 240 Z" fill="#142531" fill-opacity="0.72" />
            <circle cx="245" cy="64" r="24" fill="#fbf7ee" fill-opacity="0.82" />
          </svg>
          <span class="fc-scrim" aria-hidden="true"></span>
          <span class="fc-eyebrow">
            <span class="fc-dot" aria-hidden="true"></span>
            {d.country.benchmarkBadge}
          </span>
          <span id="hero-cta-secondary-label" class="fc-title">
            {activeCountryName
              ? d.hero.ctaCountrySecondary.replace('{country}', activeCountryName)
              : d.hero.ctaSecondary}
          </span>
        </a>

        <a href={`${base}/sandbox/`} class="format-card fc-sandbox" onclick={() => handleCta('sandbox')}>
          <svg class="fc-art" viewBox="0 0 320 240" preserveAspectRatio="xMidYMid slice" aria-hidden="true">
            <rect width="320" height="240" fill="#1e1915" />
            <path d="M0 155 Q72 86 144 150 T278 134 T320 112" fill="none" stroke="#5eead4" stroke-width="3" />
            <path d="M0 185 Q88 140 170 178 T320 162" fill="none" stroke="#fbbf24" stroke-opacity="0.7" stroke-width="2" />
          </svg>
          <span class="fc-scrim" aria-hidden="true"></span>
          <span class="fc-eyebrow">
            <span class="fc-dot" aria-hidden="true"></span>
            {d.headerUi.nav.sandboxBadge}
          </span>
          <span class="fc-title">{d.headerUi.nav.sandbox}</span>
        </a>
      </div>
    </div>
  </div>
</section>

<style>
  .hero-story {
    position: relative;
    z-index: 30;
    padding: clamp(1.35rem, 3vw, 2.75rem) 0 clamp(1.5rem, 3.2vw, 2.75rem);
    background: var(--bg-surface-sunken);
    border-bottom: 1px solid var(--border-subtle);
  }

  .hero-container {
    max-width: 1240px;
    margin: 0 auto;
    padding: 0 clamp(1rem, 3vw, 2.25rem);
  }

  .hero-magazine-grid {
    display: grid;
    grid-template-columns: minmax(0, 1.65fr) minmax(0, 0.95fr);
    gap: 1.25rem;
    align-items: stretch;
  }

  /* Column 1: Lead Story */
  .hero-lead-col {
    display: flex;
    flex-direction: column;
    min-width: 0;
  }

  .lead-media-wrap {
    margin-bottom: 1rem;
  }

  .lead-media-wrap :global(.toto-cinema-card) {
    max-width: none;
    border-radius: 10px;
  }

  .hero-kicker-row {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 0.45rem 0.65rem;
    margin-bottom: 0.72rem;
  }

  .eyebrow-pill {
    display: inline-flex;
    align-items: center;
    gap: 0.42rem;
    padding: 0.24rem 0.72rem;
    border-radius: 9999px;
    background: var(--bg-surface-elevated);
    border: 1px solid var(--border-medium);
    font-family: var(--font-family-mono);
    font-size: 0.68rem;
    font-weight: 800;
    letter-spacing: 0.08em;
    color: var(--accent-primary);
  }

  :global([dir='rtl']) .eyebrow-pill {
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
    font-family: var(--font-family-display);
    font-size: clamp(1.85rem, 3.1vw, 2.75rem);
    font-weight: 900;
    line-height: 1.15;
    letter-spacing: -0.015em;
    color: var(--text-primary);
    max-width: 24ch;
    margin: 0 0 0.72rem;
  }

  .hero-title-accent {
    color: var(--accent-primary);
  }

  :global([dir='rtl']) .hero-title {
    font-family: var(--font-family-sans);
    font-weight: 800;
    letter-spacing: 0;
    line-height: 1.24;
  }

  .hero-subhead {
    font-size: clamp(0.95rem, 1.3vw, 1.05rem);
    line-height: 1.52;
    color: var(--text-secondary);
    max-width: 56ch;
    margin: 0 0 1.15rem;
  }

  .cta-row {
    margin-top: auto;
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 0.65rem;
  }

  .btn-primary-hero {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    gap: 0.5rem;
    min-height: 46px;
    padding: 0.65rem 1.2rem;
    border-radius: 8px;
    border: 2px solid var(--text-primary);
    background: var(--bg-surface-elevated);
    color: var(--text-primary);
    font-weight: 800;
    font-size: 0.9rem;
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

  /* Column 2: 3 Stacked Visual Format Cards */
  .hero-format-col {
    display: flex;
    flex-direction: column;
    gap: 1rem;
    min-width: 0;
  }

  .format-card {
    position: relative;
    flex: 1 1 0;
    min-height: 175px;
    border-radius: 10px;
    overflow: hidden;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    padding: 0.9rem;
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
    background: linear-gradient(180deg, rgba(15, 23, 42, 0.36) 0%, rgba(15, 23, 42, 0.72) 100%);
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

  .fc-title {
    position: relative;
    z-index: 2;
    font-family: var(--font-family-display);
    font-size: 1.18rem;
    font-weight: 800;
    line-height: 1.22;
    color: #ffffff;
  }

  :global([dir='rtl']) .fc-eyebrow,
  :global([dir='rtl']) .fc-title {
    font-family: var(--font-family-sans);
    letter-spacing: 0;
  }

  :global([dir='rtl']) .arrow-flip {
    display: inline-block;
    transform: scaleX(-1);
  }

  @media (max-width: 860px) {
    .hero-magazine-grid {
      grid-template-columns: 1fr;
    }

    .format-card {
      min-height: 138px;
    }

    .btn-primary-hero {
      width: 100%;
    }
  }
</style>
