<script lang="ts">
  import { onMount } from 'svelte';
  import { get } from 'svelte/store';
  import { activeLocale, dict, getCountryDisplayName, localeReady, resolveViewDict, type LocaleKey } from '../i18n/store';
  import type { TranslationDict } from '../i18n/en';
  import { trackEvent } from '../lib/privacyStorage';
  import { REGION_GROUP_ORDER, findCityById } from '../lib/countrySkies';
  import {
    COUNTRIES_BY_REGION_GROUP,
    bootstrapHeroCountrySky,
    countryContextStore,
    formatSkyOptionLabel,
    syncCountryContext
  } from '../lib/countryContext';
  import TotoCinemaPlayer from './TotoCinemaPlayer.svelte';

  export let base = '';
  export let ssrLocale: LocaleKey = 'en';
  export let ssrDict: Partial<TranslationDict> | undefined = undefined;

  $: d = resolveViewDict($dict, $localeReady, ssrLocale, ssrDict);
  $: effectiveLocale = (!$localeReady && ssrLocale !== 'en' ? ssrLocale : $activeLocale) as LocaleKey;

  let activeCityId = get(countryContextStore).cityId || 'neutral';
  let showTotoModal = false;

  $: activeCountryName =
    $countryContextStore.iso && $countryContextStore.iso !== 'GLOBAL'
      ? getCountryDisplayName($countryContextStore.iso, $countryContextStore.countryName, effectiveLocale)
      : '';

  onMount(() => {
    activeCityId = bootstrapHeroCountrySky(activeCityId).cityId;
  });

  $: if ($countryContextStore.cityId && $countryContextStore.cityId !== activeCityId) {
    activeCityId = $countryContextStore.cityId;
  }

  function handleCitySelect(id: string) {
    activeCityId = id;
    syncCountryContext(findCityById(id), true);
    trackEvent('hero_city_switch', { city: id });
  }

  function handleCta(target: 'breakthrough' | 'country') {
    trackEvent('hero_cta_click', { target });
  }

  function handleModalKeydown(e: KeyboardEvent) {
    if (showTotoModal && e.key === 'Escape') {
      showTotoModal = false;
    }
  }
</script>

<svelte:window onkeydown={handleModalKeydown} />

<section class="hero-story">
  <div class="hero-container">
    <div class="hero-grid">
      <!-- Left: Unified Editorial Header, Inline Country Pill & Direct CTAs -->
      <div class="hero-copy">
        <div class="hero-kicker-row">
          <div class="eyebrow-pill">
            <span class="pulse-dot" aria-hidden="true"></span>
            <span>{d.hero.eyebrow}</span>
          </div>

          <div class="hero-country-pill">
            <label class="sr-only" for="hero-city-select">{d.hero.citySelectLabel}</label>
            <select
              id="hero-city-select"
              class="hero-country-select"
              bind:value={activeCityId}
              onchange={() => handleCitySelect(activeCityId)}
            >
              <option value="neutral">{d.hero.cityNeutralOption}</option>
              {#each REGION_GROUP_ORDER as groupName}
                <optgroup label={`${d.hero.regionGroups[groupName] ?? groupName} (${COUNTRIES_BY_REGION_GROUP[groupName].length})`}>
                  {#each COUNTRIES_BY_REGION_GROUP[groupName] as c}
                    <option value={c.id}>{formatSkyOptionLabel(c, d.hero.cityNeutralOption, effectiveLocale)}</option>
                  {/each}
                </optgroup>
              {/each}
            </select>
            <svg class="select-caret" viewBox="0 0 12 12" width="11" height="11" aria-hidden="true">
              <path d="M2.5 4.25 L6 7.75 L9.5 4.25" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" />
            </svg>
          </div>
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
          <a href="#country-check" class="btn-secondary-hero" onclick={() => handleCta('country')}>
            <span id="hero-cta-secondary-label">
              {activeCountryName
                ? d.hero.ctaCountrySecondary.replace('{country}', activeCountryName)
                : d.hero.ctaSecondary}
            </span>
          </a>
        </div>
      </div>

      <!-- Right: Calm Horizon Artwork + Toto Presence -->
      <div class="hero-visual">
        <TotoCinemaPlayer
          base={base}
          compact={true}
          {ssrLocale}
          {ssrDict}
          onMeetToto={() => (showTotoModal = true)}
        />
      </div>
    </div>
  </div>
</section>

{#if showTotoModal}
  <div
    class="toto-modal-backdrop"
    role="presentation"
    onclick={(e) => { if (e.target === e.currentTarget) showTotoModal = false; }}
  >
    <div class="toto-modal-card" role="dialog" aria-modal="true" aria-labelledby="toto-modal-title">
      <div class="toto-modal-head">
        <div>
          <span class="toto-modal-eyebrow">{d.totoCard.eyebrow}</span>
          <h2 id="toto-modal-title" class="toto-modal-title">{d.totoCard.heading}</h2>
        </div>
        <button
          type="button"
          class="toto-modal-close"
          onclick={() => (showTotoModal = false)}
          aria-label={d.headerUi?.menuCloseAria || 'Close'}
        >
          &times;
        </button>
      </div>

      <p class="toto-modal-body">{d.totoCard.body}</p>

      <ol class="toto-modal-lines">
        <li>&ldquo;{d.totoIntro.lines[0]}&rdquo;</li>
        <li>{d.totoIntro.lines[1]}</li>
        <li>{d.totoIntro.lines[2]}</li>
        <li>{d.totoBeats.close}</li>
      </ol>

      <div class="toto-modal-actions">
        <a href="#wish-doors" class="btn-primary-hero" onclick={() => (showTotoModal = false)}>
          <span>{d.totoCard.ctaPrimary}</span>
          <span class="arrow-flip" aria-hidden="true">&rarr;</span>
        </a>
        <a href={`${base}/toto/`} class="btn-secondary-hero">
          <span>{d.totoCard.ctaSecondary}</span>
        </a>
      </div>
    </div>
  </div>
{/if}

<style>
  .hero-story {
    contain: layout style;
    padding: clamp(1.35rem, 3vw, 2.35rem) 0 clamp(1.2rem, 2.5vw, 1.9rem);
    background: radial-gradient(900px 420px at 50% 0%, var(--accent-primary-glow), transparent 65%),
      var(--bg-canvas);
  }

  .hero-container {
    max-width: 1180px;
    margin: 0 auto;
    padding: 0 1.15rem;
  }

  .hero-grid {
    display: grid;
    grid-template-columns: 1.05fr 1fr;
    gap: clamp(1.2rem, 3vw, 2.25rem);
    align-items: center;
  }

  .hero-kicker-row {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 0.45rem 0.65rem;
    margin-bottom: 0.85rem;
  }

  .eyebrow-pill {
    display: inline-flex;
    align-items: center;
    gap: 0.45rem;
    padding: 0.28rem 0.8rem;
    border-radius: 9999px;
    background: var(--bg-surface-elevated);
    border: 1px solid var(--border-medium);
    font-family: var(--font-family-mono);
    font-size: 0.7rem;
    font-weight: 700;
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

  .hero-country-pill {
    position: relative;
    display: inline-flex;
    align-items: center;
    max-width: min(265px, 82vw);
    border-radius: 9999px;
    background: var(--bg-surface-elevated);
    border: 1px solid var(--border-medium);
    box-shadow: var(--shadow-sm);
    color: var(--accent-primary);
    transition: border-color 0.16s ease;
  }

  .hero-country-pill:hover,
  .hero-country-pill:focus-within {
    border-color: var(--accent-primary);
  }

  .hero-country-select {
    appearance: none;
    -webkit-appearance: none;
    background: transparent;
    border: 0;
    color: var(--text-primary);
    font-size: 0.76rem;
    font-weight: 700;
    line-height: 1.2;
    padding: 0.34rem 0.78rem;
    padding-inline-end: 1.65rem;
    min-height: 30px;
    max-width: 100%;
    text-overflow: ellipsis;
    overflow: hidden;
    white-space: nowrap;
    cursor: pointer;
  }

  .hero-country-select:focus {
    outline: none;
  }

  .select-caret {
    position: absolute;
    inset-inline-end: 0.62rem;
    pointer-events: none;
    color: var(--accent-primary);
  }

  .hero-title {
    font-family: var(--font-family-display);
    font-size: clamp(1.85rem, 3.85vw, 2.88rem);
    font-weight: 800;
    line-height: 1.32;
    letter-spacing: -0.01em;
    color: var(--text-primary);
    max-width: 21ch;
    margin: 0 0 0.8rem;
  }

  .hero-title-accent {
    color: var(--accent-primary);
  }

  :global([dir='rtl']) .hero-title {
    font-family: var(--font-family-sans);
    font-weight: 800;
    letter-spacing: 0;
    line-height: 1.28;
  }

  .hero-subhead {
    font-size: clamp(0.96rem, 1.5vw, 1.1rem);
    line-height: 1.56;
    color: var(--text-secondary);
    max-width: 520px;
    margin: 0 0 1.25rem;
  }

  .cta-row {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 0.65rem;
  }

  .btn-primary-hero,
  .btn-secondary-hero {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    gap: 0.45rem;
    min-height: 44px;
    padding: 0.62rem 1.08rem;
    border-radius: 10px;
    font-weight: 700;
    font-size: 0.88rem;
    text-align: center;
    text-decoration: none;
    transition: transform 0.16s ease, background-color 0.16s ease, border-color 0.16s ease;
  }

  .btn-primary-hero {
    background: var(--accent-primary);
    color: var(--btn-primary-text);
    box-shadow: var(--shadow-sm);
  }

  .btn-primary-hero:hover {
    background: var(--accent-primary-hover);
    transform: translateY(-1px);
  }

  .btn-secondary-hero {
    background: var(--bg-surface-elevated);
    color: var(--text-primary);
    border: 1.5px solid var(--border-medium);
  }

  .btn-secondary-hero:hover {
    border-color: var(--accent-primary);
    color: var(--accent-primary);
  }

  .hero-visual {
    display: flex;
    flex-direction: column;
    gap: 0.4rem;
  }

  /* On-Demand "Meet Toto" Editorial Modal */
  .toto-modal-backdrop {
    position: fixed;
    inset: 0;
    z-index: 90;
    background: var(--bg-overlay);
    backdrop-filter: blur(4px);
    -webkit-backdrop-filter: blur(4px);
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 1rem;
  }

  .toto-modal-card {
    width: 100%;
    max-width: 470px;
    max-height: 90vh;
    overflow-y: auto;
    border-radius: 18px;
    background: var(--bg-surface-elevated);
    border: 1.5px solid var(--border-medium);
    box-shadow: var(--shadow-lg);
    padding: 1.35rem 1.45rem;
    color: var(--text-primary);
  }

  .toto-modal-head {
    display: flex;
    align-items: flex-start;
    justify-content: space-between;
    gap: 1rem;
    margin-bottom: 0.75rem;
  }

  .toto-modal-eyebrow {
    display: block;
    font-family: var(--font-family-mono);
    font-size: 0.68rem;
    font-weight: 700;
    letter-spacing: 0.08em;
    color: var(--accent-primary);
  }

  .toto-modal-title {
    margin: 0.2rem 0 0;
    font-family: var(--font-family-display);
    font-size: 1.5rem;
    line-height: 1.2;
    color: var(--text-primary);
  }

  .toto-modal-close {
    width: 34px;
    height: 34px;
    border-radius: 8px;
    border: 1px solid var(--border-medium);
    background: var(--bg-surface);
    color: var(--text-secondary);
    font-size: 1.25rem;
    line-height: 1;
    cursor: pointer;
    flex-shrink: 0;
  }

  .toto-modal-close:hover {
    border-color: var(--accent-primary);
    color: var(--accent-primary);
  }

  .toto-modal-body {
    margin: 0 0 0.85rem;
    font-size: 0.9rem;
    line-height: 1.55;
    color: var(--text-secondary);
  }

  .toto-modal-lines {
    margin: 0 0 1.1rem;
    padding: 0.8rem 1rem 0.8rem 2rem;
    border-radius: 12px;
    background: var(--bg-surface);
    border: 1px solid var(--border-subtle);
    font-size: 0.84rem;
    line-height: 1.5;
    color: var(--text-primary);
  }

  .toto-modal-lines li + li {
    margin-top: 0.42rem;
  }

  .toto-modal-actions {
    display: flex;
    flex-wrap: wrap;
    gap: 0.6rem;
  }

  .sr-only {
    position: absolute;
    width: 1px;
    height: 1px;
    overflow: hidden;
    clip: rect(0, 0, 0, 0);
    white-space: nowrap;
  }

  :global([dir='rtl']) .arrow-flip {
    display: inline-block;
    transform: scaleX(-1);
  }

  @media (max-width: 920px) {
    .hero-grid {
      grid-template-columns: 1fr;
    }
  }

  @media (max-width: 520px) {
    .cta-row,
    .toto-modal-actions {
      display: grid;
      grid-template-columns: 1fr;
    }
  }
</style>
