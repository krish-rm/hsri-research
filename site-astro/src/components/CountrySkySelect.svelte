<script lang="ts">
  import { onMount, tick } from 'svelte';
  import { get } from 'svelte/store';
  import {
    activeLocale,
    dict,
    getCountryDisplayName,
    localeReady,
    resolveViewDict,
    type LocaleKey
  } from '../i18n/store';
  import type { TranslationDict } from '../i18n/en';
  import { COUNTRY_SKIES, REGION_GROUP_ORDER, findCityById } from '../lib/countrySkies';
  import {
    COUNTRIES_BY_REGION_GROUP,
    bootstrapHeroCountrySky,
    countryContextStore,
    formatSkyOptionLabel,
    syncCountryContext
  } from '../lib/countryContext';
  import { trackEvent } from '../lib/privacyStorage';

  export let id = 'hero-city-select';
  export let ssrLocale: LocaleKey = 'en';
  export let ssrDict: Partial<TranslationDict> | undefined = undefined;

  const QUICK_CITY_IDS = ['mumbai', 'usa', 'gbr', 'jpn', 'nor', 'dubai', 'saopaulo', 'nairobi', 'neutral'] as const;

  $: d = resolveViewDict($dict, $localeReady, ssrLocale, ssrDict);
  $: effectiveLocale = (!$localeReady && ssrLocale !== 'en' ? ssrLocale : $activeLocale) as LocaleKey;

  let activeCityId = get(countryContextStore).cityId || 'neutral';
  let open = false;
  let searchQuery = '';
  let wrapEl: HTMLDivElement | null = null;
  let triggerEl: HTMLButtonElement | null = null;
  let searchEl: HTMLInputElement | null = null;

  $: activeCity = findCityById(activeCityId);
  $: activeDisplayLabel =
    activeCityId === 'neutral'
      ? d.hero.cityNeutralName
      : formatSkyOptionLabel(activeCity, d.hero.cityNeutralOption, effectiveLocale);

  $: quickCities = QUICK_CITY_IDS.map((qid) => findCityById(qid));

  $: normalizedQuery = searchQuery.trim().toLowerCase();
  $: filteredResults = normalizedQuery
    ? COUNTRY_SKIES.filter((c) => {
        const locCountry =
          c.iso === 'GLOBAL'
            ? d.hero.cityNeutralOption
            : getCountryDisplayName(c.iso, c.country, effectiveLocale);
        const locRegion = d.hero.regionGroups[c.regionHint] ?? c.regionHint;
        return (
          locCountry.toLowerCase().includes(normalizedQuery) ||
          c.country.toLowerCase().includes(normalizedQuery) ||
          c.city.toLowerCase().includes(normalizedQuery) ||
          c.iso.toLowerCase().includes(normalizedQuery) ||
          locRegion.toLowerCase().includes(normalizedQuery)
        );
      })
    : [];

  onMount(() => {
    activeCityId = bootstrapHeroCountrySky(activeCityId).cityId;
  });

  $: if ($countryContextStore.cityId && $countryContextStore.cityId !== activeCityId) {
    activeCityId = $countryContextStore.cityId;
  }

  async function togglePopover() {
    open = !open;
    if (open) {
      searchQuery = '';
      await tick();
      searchEl?.focus();
    }
  }

  function closePopover(restoreFocus = false) {
    open = false;
    searchQuery = '';
    if (restoreFocus) triggerEl?.focus();
  }

  function selectCity(cityId: string) {
    activeCityId = cityId;
    syncCountryContext(findCityById(cityId), true);
    trackEvent('hero_city_switch', { city: cityId });
    closePopover(true);
  }

  function handleWindowClick(e: MouseEvent) {
    if (open && wrapEl && !wrapEl.contains(e.target as Node)) {
      closePopover(false);
    }
  }

  function handleKeydown(e: KeyboardEvent) {
    if (open && e.key === 'Escape') {
      e.preventDefault();
      closePopover(true);
    }
  }

  function quickLabel(c: (typeof COUNTRY_SKIES)[number]): string {
    if (c.iso === 'GLOBAL') return d.heritageUi?.resetGlobalBtn || d.hero.cityNeutralName;
    return getCountryDisplayName(c.iso, c.country, effectiveLocale);
  }
</script>

<svelte:window onclick={handleWindowClick} onkeydown={handleKeydown} />

<div class="country-pill-wrap" bind:this={wrapEl}>
  <button
    {id}
    bind:this={triggerEl}
    type="button"
    class="country-trigger-btn"
    aria-haspopup="dialog"
    aria-expanded={open}
    aria-label={d.hero.citySelectLabel}
    onclick={togglePopover}
  >
    <svg class="cp-pin-icon" viewBox="0 0 16 16" width="13" height="13" aria-hidden="true">
      <path
        d="M8 1.5a4.5 4.5 0 0 0-4.5 4.5c0 3.1 4.5 8.5 4.5 8.5s4.5-5.4 4.5-8.5A4.5 4.5 0 0 0 8 1.5zm0 6a1.5 1.5 0 1 1 0-3 1.5 1.5 0 0 1 0 3z"
        fill="none"
        stroke="currentColor"
        stroke-width="1.35"
        stroke-linejoin="round"
      />
    </svg>
    <span id={`${id}-label`} class="cp-city-label">{activeDisplayLabel}</span>
    <span class="cp-change-chip">
      <span>{d.hero.changeBtn}</span>
      <svg viewBox="0 0 12 12" width="10" height="10" aria-hidden="true">
        <path
          d="M2.5 4.25 L6 7.75 L9.5 4.25"
          fill="none"
          stroke="currentColor"
          stroke-width="1.65"
          stroke-linecap="round"
          stroke-linejoin="round"
        />
      </svg>
    </span>
  </button>

  {#if open}
    <div
      class="cp-backdrop"
      role="presentation"
      onclick={() => closePopover(false)}
    ></div>

    <div
      class="cp-popover"
      role="dialog"
      aria-label={d.hero.citySelectLabel}
    >
      <div class="cp-pop-head">
        <span class="cp-pop-title">{d.hero.citySelectLabel}</span>
        <button
          type="button"
          class="cp-close-btn"
          onclick={() => closePopover(true)}
          aria-label={d.headerUi?.menuCloseAria || 'Close'}
        >
          &times;
        </button>
      </div>

      <div class="cp-search-wrap">
        <input
          bind:this={searchEl}
          type="search"
          bind:value={searchQuery}
          placeholder={d.country?.searchPlaceholder || d.hero.citySelectLabel}
          aria-label={d.country?.searchPlaceholder || d.hero.citySelectLabel}
          class="cp-search-input"
        />
      </div>

      {#if !normalizedQuery}
        <div class="cp-quick-row">
          {#each quickCities as qc}
            <button
              type="button"
              class="cp-quick-chip"
              class:active={qc.id === activeCityId}
              onclick={() => selectCity(qc.id)}
            >
              {quickLabel(qc)}
            </button>
          {/each}
        </div>
      {/if}

      <div class="cp-results-list" role="listbox" aria-label={d.hero.citySelectLabel}>
        {#if normalizedQuery}
          {#if filteredResults.length === 0}
            <div class="cp-empty">
              <span>0 · {d.hero.citySelectLabel}</span>
              <button
                type="button"
                class="cp-quick-chip"
                onclick={() => selectCity('neutral')}
              >
                {d.heritageUi?.resetGlobalBtn || d.hero.cityNeutralOption}
              </button>
            </div>
          {:else}
            {#each filteredResults as c}
              <button
                type="button"
                role="option"
                aria-selected={c.id === activeCityId}
                class="cp-result-row"
                class:active={c.id === activeCityId}
                onclick={() => selectCity(c.id)}
              >
                <span class="cp-row-name">{formatSkyOptionLabel(c, d.hero.cityNeutralOption, effectiveLocale)}</span>
                <span class="cp-row-region">{d.hero.regionGroups[c.regionHint] ?? c.regionHint}</span>
              </button>
            {/each}
          {/if}
        {:else}
          <button
            type="button"
            role="option"
            aria-selected={activeCityId === 'neutral'}
            class="cp-result-row"
            class:active={activeCityId === 'neutral'}
            onclick={() => selectCity('neutral')}
          >
            <span class="cp-row-name">{d.hero.cityNeutralOption}</span>
            <span class="cp-row-region">{d.hero.regionGroups['Global view'] ?? 'Global'}</span>
          </button>

          {#each REGION_GROUP_ORDER as groupName}
            <div class="cp-group-label">
              {d.hero.regionGroups[groupName] ?? groupName} ({COUNTRIES_BY_REGION_GROUP[groupName].length})
            </div>
            {#each COUNTRIES_BY_REGION_GROUP[groupName] as c}
              <button
                type="button"
                role="option"
                aria-selected={c.id === activeCityId}
                class="cp-result-row"
                class:active={c.id === activeCityId}
                onclick={() => selectCity(c.id)}
              >
                <span class="cp-row-name">{formatSkyOptionLabel(c, d.hero.cityNeutralOption, effectiveLocale)}</span>
                <span class="cp-row-region">{c.iso}</span>
              </button>
            {/each}
          {/each}
        {/if}
      </div>
    </div>
  {/if}
</div>

<style>
  .country-pill-wrap {
    position: relative;
    display: inline-block;
    max-width: 100%;
  }

  .country-trigger-btn {
    display: inline-flex;
    align-items: center;
    gap: 0.42rem;
    max-width: 100%;
    min-height: 32px;
    padding: 0.24rem 0.34rem 0.24rem 0.65rem;
    border-radius: 9999px;
    background: var(--bg-surface-elevated);
    border: 1px solid var(--border-medium);
    box-shadow: var(--shadow-sm);
    color: var(--text-primary);
    font-size: 0.78rem;
    font-weight: 700;
    cursor: pointer;
    transition: border-color 0.16s ease, box-shadow 0.16s ease;
  }

  :global([dir='rtl']) .country-trigger-btn {
    padding: 0.24rem 0.65rem 0.24rem 0.34rem;
  }

  .country-trigger-btn:hover,
  .country-trigger-btn:focus-visible {
    border-color: var(--accent-primary);
    box-shadow: 0 0 0 2px var(--accent-primary-glow);
    outline: none;
  }

  .cp-pin-icon {
    color: var(--accent-primary);
    flex-shrink: 0;
  }

  .cp-city-label {
    max-width: min(175px, 46vw);
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
    color: var(--text-primary);
  }

  .cp-change-chip {
    display: inline-flex;
    align-items: center;
    gap: 0.24rem;
    padding: 0.18rem 0.52rem;
    border-radius: 6px;
    background: #f3e8ff;
    border: 1px solid #d8b4fe;
    color: #6b21a8;
    font-size: 0.72rem;
    font-weight: 700;
    line-height: 1.2;
    flex-shrink: 0;
    transition: background-color 0.16s ease, border-color 0.16s ease;
  }

  .country-trigger-btn:hover .cp-change-chip,
  .country-trigger-btn:focus-visible .cp-change-chip {
    background: #ede9fe;
    border-color: #c084fc;
  }

  :global([data-theme='dark']) .cp-change-chip {
    background: rgba(168, 85, 247, 0.2);
    border-color: rgba(192, 132, 252, 0.45);
    color: #e9d5ff;
  }

  :global([data-theme='dark']) .country-trigger-btn:hover .cp-change-chip,
  :global([data-theme='dark']) .country-trigger-btn:focus-visible .cp-change-chip {
    background: rgba(168, 85, 247, 0.3);
    border-color: rgba(216, 180, 254, 0.65);
  }

  .cp-backdrop {
    display: none;
  }

  .cp-popover {
    position: absolute;
    top: calc(100% + 0.45rem);
    inset-inline-start: 0;
    z-index: 80;
    width: min(350px, calc(100vw - 2rem));
    border-radius: 16px;
    background: var(--bg-surface-elevated);
    border: 1.5px solid var(--border-medium);
    box-shadow: var(--shadow-lg);
    padding: 0.75rem;
    display: flex;
    flex-direction: column;
    gap: 0.55rem;
    text-align: start;
  }

  .cp-pop-head {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 0.5rem;
    padding-inline: 0.15rem;
  }

  .cp-pop-title {
    font-size: 0.76rem;
    font-weight: 800;
    color: var(--text-primary);
  }

  .cp-close-btn {
    width: 28px;
    height: 28px;
    border-radius: 7px;
    border: 1px solid var(--border-subtle);
    background: var(--bg-surface);
    color: var(--text-secondary);
    font-size: 1.1rem;
    line-height: 1;
    cursor: pointer;
    flex-shrink: 0;
  }

  .cp-close-btn:hover {
    border-color: var(--accent-primary);
    color: var(--accent-primary);
  }

  .cp-search-input {
    width: 100%;
    min-height: 38px;
    padding: 0.42rem 0.72rem;
    border-radius: 10px;
    border: 1.5px solid var(--border-medium);
    background: var(--bg-surface);
    color: var(--text-primary);
    font-size: 0.84rem;
  }

  .cp-search-input:focus {
    outline: none;
    border-color: var(--accent-primary);
    box-shadow: 0 0 0 2px var(--accent-primary-glow);
  }

  .cp-quick-row {
    display: flex;
    flex-wrap: wrap;
    gap: 0.34rem;
  }

  .cp-quick-chip {
    border: 1px solid var(--border-medium);
    background: var(--bg-surface);
    color: var(--text-secondary);
    border-radius: 9999px;
    padding: 0.22rem 0.6rem;
    font-size: 0.73rem;
    font-weight: 700;
    cursor: pointer;
    min-height: 28px;
  }

  .cp-quick-chip:hover {
    border-color: var(--accent-primary);
    color: var(--accent-primary);
  }

  .cp-quick-chip.active {
    background: var(--accent-primary);
    border-color: var(--accent-primary);
    color: var(--btn-primary-text);
  }

  .cp-results-list {
    max-height: 240px;
    overflow-y: auto;
    border: 1px solid var(--border-subtle);
    border-radius: 10px;
    background: var(--bg-surface);
  }

  .cp-group-label {
    padding: 0.35rem 0.68rem;
    font-family: var(--font-family-mono);
    font-size: 0.66rem;
    font-weight: 800;
    letter-spacing: 0.04em;
    text-transform: uppercase;
    color: var(--text-muted);
    background: var(--bg-surface-sunken);
    border-top: 1px solid var(--border-subtle);
    border-bottom: 1px solid var(--border-subtle);
  }

  .cp-result-row {
    width: 100%;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 0.5rem;
    padding: 0.48rem 0.7rem;
    border: 0;
    border-bottom: 1px solid var(--border-subtle);
    background: transparent;
    color: var(--text-primary);
    font-size: 0.8rem;
    text-align: start;
    cursor: pointer;
  }

  .cp-result-row:last-child {
    border-bottom: 0;
  }

  .cp-result-row:hover {
    background: var(--bg-surface-elevated);
    color: var(--accent-primary);
  }

  .cp-result-row.active {
    background: var(--threat-sovereign-bg);
    color: var(--accent-primary);
    font-weight: 700;
  }

  .cp-row-name {
    min-width: 0;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
  }

  .cp-row-region {
    font-family: var(--font-family-mono);
    font-size: 0.68rem;
    color: var(--text-muted);
    flex-shrink: 0;
  }

  .cp-empty {
    margin: 0;
    padding: 0.85rem;
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 0.45rem;
    text-align: center;
    font-size: 0.8rem;
    color: var(--text-muted);
  }

  @media (max-width: 640px) {
    .cp-backdrop {
      display: block;
      position: fixed;
      inset: 0;
      z-index: 88;
      background: var(--bg-overlay);
      backdrop-filter: blur(3px);
      -webkit-backdrop-filter: blur(3px);
    }

    .cp-popover {
      position: fixed;
      top: 4.5rem;
      inset-inline: 0.85rem;
      width: auto;
      max-width: 420px;
      margin-inline: auto;
      max-height: 75vh;
      z-index: 95;
    }

    .cp-results-list {
      max-height: 36vh;
    }
  }
</style>
