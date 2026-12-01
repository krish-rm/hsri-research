<script lang="ts">
  import { onMount } from 'svelte';
  import { get } from 'svelte/store';
  import { activeLocale, dict, localeReady, resolveViewDict, type LocaleKey } from '../i18n/store';
  import type { TranslationDict } from '../i18n/en';
  import { REGION_GROUP_ORDER, findCityById } from '../lib/countrySkies';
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

  $: d = resolveViewDict($dict, $localeReady, ssrLocale, ssrDict);
  $: effectiveLocale = (!$localeReady && ssrLocale !== 'en' ? ssrLocale : $activeLocale) as LocaleKey;

  let activeCityId = get(countryContextStore).cityId || 'neutral';

  onMount(() => {
    activeCityId = bootstrapHeroCountrySky(activeCityId).cityId;
  });

  $: if ($countryContextStore.cityId && $countryContextStore.cityId !== activeCityId) {
    activeCityId = $countryContextStore.cityId;
  }

  function handleSelect(cityId: string) {
    activeCityId = cityId;
    syncCountryContext(findCityById(cityId), true);
    trackEvent('hero_city_switch', { city: cityId });
  }
</script>

<div class="country-pill">
  <label class="sr-only" for={id}>{d.hero.citySelectLabel}</label>
  <select
    {id}
    class="country-pill-select"
    bind:value={activeCityId}
    onchange={() => handleSelect(activeCityId)}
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
    <path
      d="M2.5 4.25 L6 7.75 L9.5 4.25"
      fill="none"
      stroke="currentColor"
      stroke-width="1.6"
      stroke-linecap="round"
      stroke-linejoin="round"
    />
  </svg>
</div>

<style>
  .country-pill {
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

  .country-pill:hover,
  .country-pill:focus-within {
    border-color: var(--accent-primary);
  }

  .country-pill-select {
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

  .country-pill-select:focus {
    outline: none;
  }

  .select-caret {
    position: absolute;
    inset-inline-end: 0.62rem;
    pointer-events: none;
    color: var(--accent-primary);
  }

  .sr-only {
    position: absolute;
    width: 1px;
    height: 1px;
    overflow: hidden;
    clip: rect(0, 0, 0, 0);
    white-space: nowrap;
  }
</style>
