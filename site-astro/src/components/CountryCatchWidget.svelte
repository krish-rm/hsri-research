<script lang="ts">
  import { onMount } from 'svelte';
  import { get } from 'svelte/store';
  import type { CountrySummaryItem } from '../lib/countryData';
  import { dict, activeLocale, storyOverlay, localeReady, resolveViewDict, getCountryDisplayName, type LocaleKey } from '../i18n/store';
  import { resolveCountryDomainMeta, resolveHeritageMeta, type StoryLocalePack } from '../i18n/storyTypes';
  import type { TranslationDict } from '../i18n/en';
  import { trackEvent } from '../lib/privacyStorage';
  import { setSelectedCountryForReadiness } from '../lib/readinessState';
  import { countryContextStore, syncCountryContext } from '../lib/countryContext';
  import { detectBrowserCountrySky, findCityById } from '../lib/countrySkies';
  import {
    findAnyHeritageForCountry,
    loadCountryDomainPack,
    loadCountryLocaleHook
  } from '../lib/heritageLoader';
  import type { CountryDomainPack, CountryLocaleHook } from '../lib/heritageTypes';

  export let countries: CountrySummaryItem[] = [];
  export let base = '';
  export let ssrLocale: LocaleKey = 'en';
  export let ssrDict: Partial<TranslationDict> | undefined = undefined;
  export let ssrStoryOverlay: StoryLocalePack | undefined = undefined;
  $: d = resolveViewDict($dict, $localeReady, ssrLocale, ssrDict);
  $: effectiveLocale = (!$localeReady && ssrLocale !== 'en' ? ssrLocale : $activeLocale) as LocaleKey;
  $: effectiveOverlay = (!$localeReady && ssrLocale !== 'en' && ssrStoryOverlay ? ssrStoryOverlay : $storyOverlay);

  const initialCtx = get(countryContextStore);
  const initialDetectedIso =
    initialCtx.iso && initialCtx.iso !== 'GLOBAL' ? initialCtx.iso : 'NOR';

  let allCountries: CountrySummaryItem[] = countries;
  let catalogReady = false;
  let boxEl: HTMLDivElement | null = null;
  let selectedIso = initialDetectedIso;
  let searchFilter = '';
  let filterMode: 'all' | 'rated' | 'unrated' = 'all';
  let localeDetected = initialCtx.iso !== 'GLOBAL' && !initialCtx.explicit;
  let highlightedIdx: number | null = null;
  let detailsOpen = false;
  let lastSyncedCtxKey =
    initialCtx.iso !== 'GLOBAL'
      ? `${initialCtx.iso}::${initialCtx.explicit ? '1' : '0'}`
      : '';

  $: filteredCountries = allCountries.filter((c) => {
    const q = searchFilter.trim().toLowerCase();
    if (!q) return true;
    const locName = getCountryDisplayName(c.iso, c.name, effectiveLocale).toLowerCase();
    return (
      c.name.toLowerCase().includes(q) ||
      locName.includes(q) ||
      c.iso.toLowerCase().includes(q)
    );
  });
  $: ratedFiltered = filteredCountries.filter((c) => c.kind === 'rated');
  $: unratedFiltered = filteredCountries.filter((c) => c.kind === 'unrated');

  $: visibleDirectoryCountries = (() => {
    const baseList =
      filterMode === 'rated'
        ? ratedFiltered
        : filterMode === 'unrated'
          ? unratedFiltered
          : filteredCountries;
    // Float the active country to the top when not searching so auto-detected countries are immediately visible
    if (!searchFilter.trim()) {
      const idx = baseList.findIndex((c) => c.iso === selectedIso);
      if (idx > 0) {
        return [baseList[idx], ...baseList.slice(0, idx), ...baseList.slice(idx + 1)];
      }
    }
    return baseList;
  })();

  $: activeCountry =
    allCountries.find((c) => c.iso === selectedIso) ?? (catalogReady ? allCountries[0] : null);
  $: fallbackCountryLabel =
    selectedIso !== 'GLOBAL'
      ? getCountryDisplayName(
          selectedIso,
          $countryContextStore.iso === selectedIso && $countryContextStore.countryName !== 'Global'
            ? $countryContextStore.countryName
            : selectedIso,
          effectiveLocale
        )
      : '';
  $: activeCountryName = activeCountry
    ? getCountryDisplayName(activeCountry.iso, activeCountry.name, effectiveLocale)
    : fallbackCountryLabel;

  let countryPacks: Record<string, CountryDomainPack | null> = {};
  let countryHooks: Record<string, CountryLocaleHook | null> = {};

  function ensureCountryBannerData(iso: string, loc: LocaleKey) {
    if (typeof window === 'undefined' || !iso || iso === 'GLOBAL') return;
    const code = iso.toUpperCase();
    if (!(code in countryPacks)) {
      loadCountryDomainPack(code, base).then((pack) => {
        countryPacks = { ...countryPacks, [code]: pack };
      });
    }
    if (loc !== 'en' && loc !== 'es' && loc !== 'ar' && loc !== 'rtl-stub') {
      const hKey = `${loc}:${code}`;
      if (!(hKey in countryHooks)) {
        loadCountryLocaleHook(code, loc, base).then((hook) => {
          countryHooks = { ...countryHooks, [hKey]: hook };
        });
      }
    }
  }

  $: activeBannerIso = (activeCountry?.iso ?? selectedIso ?? '').toUpperCase();
  $: if (typeof window !== 'undefined' && activeBannerIso && activeBannerIso !== 'GLOBAL') {
    ensureCountryBannerData(activeBannerIso, effectiveLocale);
  }
  $: countryPackBanner = activeBannerIso ? (countryPacks[activeBannerIso] ?? null) : null;
  $: countryHookBanner = activeBannerIso
    ? (countryHooks[`${effectiveLocale}:${activeBannerIso}`] ?? null)
    : null;
  $: countryHeritage =
    selectedIso && selectedIso !== 'GLOBAL'
      ? findAnyHeritageForCountry(activeCountry?.iso ?? selectedIso)
      : null;
  $: countryHeritageMeta = countryHeritage
    ? resolveHeritageMeta(countryHeritage, effectiveLocale, effectiveOverlay)
    : null;
  $: resolvedTraditionBanner = (() => {
    if (countryPackBanner) {
      const meta = resolveCountryDomainMeta(countryPackBanner, 'epic', effectiveLocale, countryHookBanner);
      return {
        traditionLabel: meta.traditionLabel,
        href: `${base}/countries/${activeBannerIso.toLowerCase()}/#cultural-horizons`
      };
    }
    if (countryHeritage && countryHeritageMeta) {
      return {
        traditionLabel: countryHeritageMeta.traditionLabel,
        href: `${base}/traditions/${countryHeritage.slug}/`
      };
    }
    return null;
  })();

  function getCatchStatusText(status: 'Easily' | 'With effort' | 'Struggles'): string {
    if (status === 'Easily') return d.country.catchStates.easily;
    if (status === 'With effort') return d.country.catchStates.effort;
    return d.country.catchStates.struggles;
  }

  $: localizedCatchStatus =
    activeCountry?.kind === 'rated' ? getCatchStatusText(activeCountry.catchStatus) : '';

  interface VisualCoverage {
    total: number;
    observed: number;
    observedFlags: string[];
    missingFlags: string[];
    headline: string;
  }

  function splitFlagsList(raw: string): string[] {
    const colonIdx = raw.indexOf(':');
    if (colonIdx < 0) return [];
    return raw
      .slice(colonIdx + 1)
      .replace(/\.$/, '')
      .split(',')
      .map((s) => s.trim())
      .filter(Boolean);
  }

  function extractObservedRatio(obs: string): { observed: number; total: number } | null {
    const nineMatch = obs.match(/(\d+)\/(\d+)/);
    if (nineMatch) return { observed: Number(nineMatch[1]), total: Number(nineMatch[2]) };
    const ofMatch = obs.match(/(\d+)\s+of\s+(\d+)/i);
    if (ofMatch) return { observed: Number(ofMatch[1]), total: Number(ofMatch[2]) };
    return null;
  }

  function parseVisualCoverage(obs: string, miss: string): VisualCoverage {
    const ratio = extractObservedRatio(obs);
    const total = ratio ? ratio.total : 4;
    const observed = ratio ? ratio.observed : 1;
    const observedFlags = splitFlagsList(obs);
    const missingFlags = splitFlagsList(miss);
    const obsClean = obs.split(':')[0].replace(/\.$/, '').trim();
    const rawMiss = miss.split(':')[0].replace(/\.$/, '').replace(/\s+for$/i, '').trim();
    const missClean =
      missingFlags.length > 0 && /^Missing/i.test(rawMiss) && !/\(\d+\/\d+\)/.test(rawMiss)
        ? `${missingFlags.length} unmeasured survey gap${missingFlags.length === 1 ? '' : 's'}`
        : rawMiss;
    return {
      total,
      observed,
      observedFlags,
      missingFlags,
      headline: `${obsClean} · ${missClean}`
    };
  }

  function getDirectoryScore(c: CountrySummaryItem): string {
    if (c.kind === 'rated') return `${c.checklistCount}/5`;
    const ratio = extractObservedRatio(c.observedSummary);
    return ratio ? `${ratio.observed}/${ratio.total}` : '—';
  }

  $: unratedVisual =
    activeCountry && activeCountry.kind === 'unrated'
      ? parseVisualCoverage(activeCountry.observedSummary, activeCountry.missingSummary)
      : null;

  $: ratedReadyItems =
    activeCountry?.kind === 'rated' ? activeCountry.checklist.filter((item) => item.pass) : [];
  $: ratedGapItems =
    activeCountry?.kind === 'rated' ? activeCountry.checklist.filter((item) => !item.pass) : [];

  function applyCountrySelection(iso: string, pushContext = true) {
    selectedIso = iso;
    localeDetected = false;
    const found = allCountries.find((c) => c.iso === iso);
    if (found) {
      setSelectedCountryForReadiness({
        iso: found.iso,
        name: found.name,
        kind: found.kind,
        checklistCount: found.kind === 'rated' ? found.checklistCount : undefined
      });
    }
    if (pushContext) {
      syncCountryContext(findCityById(iso), true);
      highlightedIdx = null;
    }
    trackEvent('country_selected', { iso });
  }

  function pickCountry(iso: string) {
    applyCountrySelection(iso, true);
  }

  $: if ($countryContextStore.iso && $countryContextStore.iso !== 'GLOBAL') {
    const syncKey = `${$countryContextStore.iso}:${$countryContextStore.highlightChecklistIdx ?? ''}:${$countryContextStore.explicit ? '1' : '0'}`;
    if (syncKey !== lastSyncedCtxKey && allCountries.some((c) => c.iso === $countryContextStore.iso)) {
      lastSyncedCtxKey = syncKey;
      searchFilter = '';
      if (selectedIso !== $countryContextStore.iso) {
        applyCountrySelection($countryContextStore.iso, false);
        localeDetected = !$countryContextStore.explicit;
      }
      if ($countryContextStore.highlightChecklistIdx !== null) {
        highlightedIdx = $countryContextStore.highlightChecklistIdx;
        detailsOpen = true;
      }
    }
  }

  onMount(async () => {
    boxEl?.removeAttribute('data-prepaint-pending');
    try {
      const mod = await import('../data/country_catch_catalog.json');
      allCountries = (mod.default ?? mod) as CountrySummaryItem[];
      catalogReady = true;
    } catch {
      allCountries = countries;
      catalogReady = true;
    }
    try {
      const availSet = new Set(allCountries.map((c) => c.iso));
      let matchIso = '';
      if ($countryContextStore.iso && $countryContextStore.iso !== 'GLOBAL' && availSet.has($countryContextStore.iso)) {
        matchIso = $countryContextStore.iso;
        localeDetected = !$countryContextStore.explicit;
      } else {
        const detected = detectBrowserCountrySky();
        if (detected.sky.iso !== 'GLOBAL' && availSet.has(detected.sky.iso)) {
          matchIso = detected.sky.iso;
          localeDetected = true;
          syncCountryContext(detected.sky, false);
        }
      }

      if (matchIso) {
        selectedIso = matchIso;
        const found = allCountries.find((c) => c.iso === matchIso);
        if (found) {
          setSelectedCountryForReadiness({
            iso: found.iso,
            name: found.name,
            kind: found.kind,
            checklistCount: found.kind === 'rated' ? found.checklistCount : undefined
          });
        }
      }
    } catch {
      // Keep neutral fallback NOR
    }
  });
</script>

<!-- STEP 3: EDITORIAL COUNTRY DIRECTORY & READINESS DOSSIER -->
<section id="country-check" class="country-section">
  <div class="section-wrap">
    <header class="cc-head-bar">
      <div class="cc-head-copy">
        <div class="cc-kicker-row">
          <span class="cc-kicker">
            <span class="kicker-dot" aria-hidden="true"></span>
            {#if activeCountry?.kind === 'rated'}
              {d.country.benchmarkBadge} &middot; {activeCountry.region}
            {:else}
              {d.country.unratedBadge}
            {/if}
            {#if localeDetected}
              &middot; {d.country.autoDetectedBadge}
            {/if}
          </span>
        </div>

        <h2 id="country-check-heading" class="sec-title">
          {activeCountryName
            ? d.heritageUi.countryCatchHeading.replace('{country}', activeCountryName)
            : d.country.heading}
        </h2>
        <p class="sec-sub">{d.country.subhead}</p>
      </div>

      <a href={`${base}/countries/`} class="cc-all-link">
        {d.country.benchmarkGroupTpl.replace('{count}', String(catalogReady ? allCountries.filter((c) => c.kind === 'rated').length : 39))}
        <span class="arrow-flip" aria-hidden="true">&rarr;</span>
      </a>
    </header>

    <div class="cc-mosaic-grid">
      <!-- LEFT COLUMN: Search + Scope Tabs + Tactile Country Directory -->
      <div class="cc-dir-col">
        <div class="cc-search-wrap">
          <label for="country-search-input" class="sr-only">{d.country.searchLabel}</label>
          <input
            id="country-search-input"
            type="search"
            bind:value={searchFilter}
            placeholder={d.country.searchPlaceholder}
            class="search-input"
          />
        </div>

        <div class="cc-filter-tabs" role="tablist" aria-label={d.country.selectLabel}>
          <button
            type="button"
            role="tab"
            aria-selected={filterMode === 'all'}
            class="cc-tab-pill"
            class:is-active={filterMode === 'all'}
            onclick={() => (filterMode = 'all')}
          >
            {d.heritageUi.allTraditionsBtn.replace('{count}', String(filteredCountries.length))}
          </button>
          <button
            type="button"
            role="tab"
            aria-selected={filterMode === 'rated'}
            class="cc-tab-pill"
            class:is-active={filterMode === 'rated'}
            onclick={() => (filterMode = 'rated')}
          >
            {d.country.benchmarkGroupTpl.replace('{count}', String(ratedFiltered.length))}
          </button>
          <button
            type="button"
            role="tab"
            aria-selected={filterMode === 'unrated'}
            class="cc-tab-pill"
            class:is-active={filterMode === 'unrated'}
            onclick={() => (filterMode = 'unrated')}
          >
            {d.country.coverageGroupTpl.replace('{count}', String(unratedFiltered.length))}
          </button>
        </div>

        <div class="cc-dir-list" role="listbox" aria-label={d.country.selectLabel}>
          {#if visibleDirectoryCountries.length === 0}
            <div class="cc-dir-empty">
              <span>0 &middot; {d.country.selectLabel}</span>
              <button
                type="button"
                class="cc-reset-btn"
                onclick={() => {
                  searchFilter = '';
                  filterMode = 'all';
                }}
              >
                {d.heritageUi.allTraditionsBtn.replace('{count}', String(allCountries.length))}
              </button>
            </div>
          {:else}
            {#each visibleDirectoryCountries as c (c.iso)}
              {@const locName = getCountryDisplayName(c.iso, c.name, effectiveLocale)}
              {@const isSelected = c.iso === selectedIso}
              <button
                type="button"
                role="option"
                aria-selected={isSelected}
                class="cc-dir-row"
                class:is-active={isSelected}
                onclick={() => pickCountry(c.iso)}
              >
                <span class="cc-dir-main">
                  <span class="cc-dir-name">
                    {locName}
                    <small class="cc-dir-iso">({c.iso})</small>
                  </span>
                  <span class="cc-dir-meta">
                    {#if c.kind === 'rated'}
                      {getCatchStatusText(c.catchStatus)} &middot; {c.cloudDaysText}
                    {:else}
                      {d.country.partialDataSuffix}
                    {/if}
                    {#if isSelected && localeDetected}
                      &middot; {d.country.autoDetectedBadge}
                    {/if}
                  </span>
                </span>
                <span class="cc-dir-score" class:is-rated={c.kind === 'rated'}>
                  {getDirectoryScore(c)}
                </span>
              </button>
            {/each}
          {/if}
        </div>
      </div>

      <!-- RIGHT COLUMN: Offset-Shadow Editorial Country Dossier -->
      <div class="compact-country-box cc-dossier-wrap" bind:this={boxEl}>
        <p class="cc-prepaint-pending" aria-hidden="true"></p>

        {#if activeCountry && activeCountry.kind === 'rated'}
          <article class="country-card-row cc-dossier-card" aria-live="polite">
            <div class="cc-dossier-head">
              <div>
                <span class="cc-dossier-kicker rated">
                  {d.country.benchmarkBadge} &middot; {activeCountry.region}{#if localeDetected}&nbsp;&middot; {d.country.autoDetectedBadge}{/if}
                </span>
                <h3 class="rp-name">{activeCountryName} <small class="iso-small">({activeCountry.iso})</small></h3>
              </div>

              <div class="cc-score-corner">
                <span class="cc-big-stat">{activeCountry.checklistCount} / 5</span>
                <span class="cc-score-sub">{d.country.safeguardsReadyLabel}</span>
              </div>
            </div>

            <div class="battery-bars" aria-hidden="true">
              {#each activeCountry.checklist as chk}
                <span class="b-seg" class:on={chk.pass} class:gap={!chk.pass}></span>
              {/each}
            </div>

            <div class="cc-stats-strip">
              <div class="cc-stat-cell">
                <span>{d.country.runsOfflineLabel}</span>
                <strong>{activeCountry.cloudDaysText}</strong>
              </div>
              <div class="cc-stat-cell">
                <span>{d.country.catchesLabel}</span>
                <strong
                  class:good={activeCountry.catchStatus === 'Easily'}
                  class:mid={activeCountry.catchStatus === 'With effort'}
                  class:warn={activeCountry.catchStatus === 'Struggles'}
                >{localizedCatchStatus}</strong>
              </div>
              <div class="cc-stat-cell">
                <span>{d.country.safeguardsReadyLabel}</span>
                <strong>{d.country.ofFiveTpl.replace('{count}', String(activeCountry.checklistCount))}</strong>
              </div>
            </div>

            <div class="cc-ledger-grid">
              <div class="cc-ledger-col">
                <div class="cc-ledger-label good">{d.heritageUi.weightRatedInPlace} ({ratedReadyItems.length})</div>
                <ul class="cc-ledger-list">
                  {#each ratedReadyItems as item}
                    <li class:is-highlighted={highlightedIdx !== null && activeCountry.checklist[highlightedIdx]?.label === item.label}>
                      <span class="cc-mark good" aria-hidden="true">&#10003;</span>
                      <span>{item.label}</span>
                    </li>
                  {/each}
                </ul>
              </div>

              <div class="cc-ledger-col">
                <div class="cc-ledger-label warn">
                  {ratedGapItems.length > 0 ? `${d.heritageUi.weightRatedGap} (${ratedGapItems.length})` : d.country.mainConstraintLabel.replace(/[:：]\s*$/, '')}
                </div>
                <ul class="cc-ledger-list">
                  {#if ratedGapItems.length > 0}
                    {#each ratedGapItems as item}
                      <li class:is-highlighted={highlightedIdx !== null && activeCountry.checklist[highlightedIdx]?.label === item.label}>
                        <span class="cc-mark warn" aria-hidden="true">&#9675;</span>
                        <span>{item.label}</span>
                      </li>
                    {/each}
                  {:else}
                    <li>
                      <span class="cc-mark muted" aria-hidden="true">&bull;</span>
                      <span>{activeCountry.weakestLinkPlain}</span>
                    </li>
                  {/if}
                </ul>
              </div>
            </div>

            <details class="cc-details" bind:open={detailsOpen}>
              <summary>{d.country.detailsSummaryTpl.replace('{country}', activeCountryName)}</summary>
              <p class="cc-weak"><strong>{d.country.mainConstraintLabel}</strong> {activeCountry.weakestLinkPlain}</p>
              <ul class="cl-items">
                {#each activeCountry.checklist as item, idx}
                  <li class:passed={item.pass} class:focused-check={highlightedIdx === idx}>
                    <span>{item.pass ? '✓' : '○'} {item.label}</span>
                    <small>{item.metricNote}</small>
                  </li>
                {/each}
              </ul>
            </details>

            <div class="cc-dossier-foot">
              <a href={`${base}/countries/${activeCountry.id}/`} class="btn-country-link">
                {d.country.openCountryCta}
                <span class="arrow-flip" aria-hidden="true">&rarr;</span>
              </a>
              {#if resolvedTraditionBanner}
                <a href={resolvedTraditionBanner.href} class="cc-tradition-link">
                  {resolvedTraditionBanner.traditionLabel} &middot; {d.heritageUi.readArchiveLink}
                  <span class="arrow-flip" aria-hidden="true">&rarr;</span>
                </a>
              {/if}
            </div>
          </article>

        {:else if activeCountry && activeCountry.kind === 'unrated'}
          <article class="country-card-row cc-dossier-card" aria-live="polite">
            <div class="cc-dossier-head">
              <div>
                <span class="cc-dossier-kicker unrated">
                  {d.country.unratedBadge}{#if localeDetected}&nbsp;&middot; {d.country.autoDetectedBadge}{/if}
                </span>
                <h3 class="rp-name">{activeCountryName} <small class="iso-small">({activeCountry.iso})</small></h3>
              </div>

              {#if unratedVisual}
                <div class="cc-score-corner">
                  <span class="cc-big-stat">{unratedVisual.observed} / {unratedVisual.total}</span>
                  <span class="cc-score-sub">{d.country.neverGuessedNote}</span>
                </div>
              {/if}
            </div>

            {#if unratedVisual}
              <div class="cov-progress-bars" aria-hidden="true">
                {#each Array.from({ length: unratedVisual.total }) as _, sIdx}
                  <span class="cov-seg" class:filled={sIdx < unratedVisual.observed}></span>
                {/each}
              </div>

              <p class="ur-summary">{unratedVisual.headline} &middot; {d.country.neverGuessedNote}</p>

              {#if unratedVisual.observedFlags.length > 0 || unratedVisual.missingFlags.length > 0}
                <div class="cc-ledger-grid">
                  {#if unratedVisual.observedFlags.length > 0}
                    <div class="cc-ledger-col">
                      <div class="cc-ledger-label good">{d.heritageUi.coverageObservedLabel} ({unratedVisual.observedFlags.length})</div>
                      <ul class="cc-ledger-list">
                        {#each unratedVisual.observedFlags as flag}
                          <li>
                            <span class="cc-mark good" aria-hidden="true">&#10003;</span>
                            <span>{flag}</span>
                          </li>
                        {/each}
                      </ul>
                    </div>
                  {/if}

                  {#if unratedVisual.missingFlags.length > 0}
                    <div class="cc-ledger-col">
                      <div class="cc-ledger-label warn">{d.heritageUi.coverageMissingLabel} ({unratedVisual.missingFlags.length})</div>
                      <ul class="cc-ledger-list">
                        {#each unratedVisual.missingFlags as flag}
                          <li>
                            <span class="cc-mark warn" aria-hidden="true">&#9675;</span>
                            <span>{flag}</span>
                          </li>
                        {/each}
                      </ul>
                    </div>
                  {/if}
                </div>
              {/if}
            {/if}

            <div class="cc-dossier-foot">
              <a href={`${base}/countries/${activeCountry.iso.toLowerCase()}/`} class="btn-country-link">
                {d.country.openCountryCta}
                <span class="arrow-flip" aria-hidden="true">&rarr;</span>
              </a>
              {#if resolvedTraditionBanner}
                <a href={resolvedTraditionBanner.href} class="cc-tradition-link">
                  {resolvedTraditionBanner.traditionLabel} &middot; {d.heritageUi.readArchiveLink}
                  <span class="arrow-flip" aria-hidden="true">&rarr;</span>
                </a>
              {/if}
            </div>
          </article>

        {:else if !activeCountry && activeCountryName}
          <article class="country-card-row cc-dossier-card">
            <div class="cc-dossier-head">
              <div>
                <span class="cc-dossier-kicker unrated">{d.country.autoDetectedBadge}</span>
                <h3 class="rp-name">{activeCountryName} <small class="iso-small">({selectedIso})</small></h3>
              </div>
            </div>
            <p class="ur-summary">{d.country.checkingBaseline}</p>
          </article>
        {/if}
      </div>
    </div>
  </div>
</section>

<style>
  .country-section {
    contain: layout style;
    padding: clamp(1.75rem, 3.4vw, 2.75rem) 0;
    scroll-margin-top: 90px;
    background: var(--bg-surface-sunken);
    border-bottom: 1px solid var(--border-subtle);
  }

  .section-wrap {
    max-width: 1240px;
    margin: 0 auto;
    padding: 0 clamp(1rem, 3vw, 2.25rem);
  }

  /* Left-Aligned Editorial Header matching #wish-doors */
  .cc-head-bar {
    display: flex;
    flex-wrap: wrap;
    align-items: flex-end;
    justify-content: space-between;
    gap: 0.85rem 1.5rem;
    background: transparent;
    padding-bottom: 0.95rem;
    margin-bottom: 1.45rem;
    border-bottom: 1px solid var(--border-medium);
  }

  .cc-head-copy {
    flex: 1 1 460px;
    min-width: 0;
  }

  .cc-kicker-row {
    margin-bottom: 0.42rem;
  }

  .cc-kicker {
    display: inline-flex;
    align-items: center;
    gap: 0.42rem;
    font-family: var(--font-family-mono);
    font-size: 0.72rem;
    font-weight: 800;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: var(--accent-primary);
  }

  .kicker-dot {
    width: 8px;
    height: 8px;
    border-radius: 50%;
    background: var(--accent-primary);
    flex-shrink: 0;
  }

  :global([dir='rtl']) .cc-kicker {
    font-family: var(--font-family-sans);
    letter-spacing: 0;
  }

  .sec-title {
    font-family: var(--font-family-sans);
    font-size: clamp(1.45rem, 2.7vw, 2rem);
    font-weight: 800;
    color: var(--text-primary);
    margin: 0 0 0.35rem;
    line-height: 1.22;
    letter-spacing: -0.02em;
  }

  .sec-sub {
    font-size: 0.95rem;
    color: var(--text-secondary);
    margin: 0;
    max-width: 58ch;
  }

  .cc-all-link {
    font-size: 0.84rem;
    font-weight: 700;
    color: var(--accent-primary);
    text-decoration: underline;
    text-underline-offset: 3px;
    white-space: nowrap;
    flex-shrink: 0;
  }

  .cc-all-link:hover {
    color: var(--accent-primary-hover);
  }

  /* 2-Column Editorial Directory + Offset Dossier */
  .cc-mosaic-grid {
    display: grid;
    grid-template-columns: minmax(0, 0.88fr) minmax(0, 1.12fr);
    gap: clamp(1.25rem, 3vw, 2.15rem);
    align-items: start;
  }

  /* Left Directory Browser */
  .cc-dir-col {
    display: flex;
    flex-direction: column;
    gap: 0.65rem;
    min-width: 0;
  }

  .search-input {
    width: 100%;
    min-height: 42px;
    padding: 0.5rem 0.85rem;
    border-radius: 10px;
    border: 1px solid var(--border-medium);
    background: var(--bg-surface-elevated);
    color: var(--text-primary);
    font-size: 0.9rem;
    font-family: var(--font-family-sans);
  }

  .search-input:focus {
    outline: none;
    border-color: var(--accent-primary);
    box-shadow: 0 0 0 2px var(--accent-primary-glow);
  }

  .cc-filter-tabs {
    display: flex;
    flex-wrap: wrap;
    gap: 0.4rem;
  }

  .cc-tab-pill {
    padding: 0.3rem 0.72rem;
    border-radius: 9999px;
    border: 1px solid var(--border-medium);
    background: var(--bg-surface-elevated);
    color: var(--text-secondary);
    font-size: 0.75rem;
    font-weight: 700;
    cursor: pointer;
    transition: background-color 0.15s ease, color 0.15s ease, border-color 0.15s ease;
  }

  .cc-tab-pill:hover {
    border-color: var(--accent-primary);
    color: var(--text-primary);
  }

  .cc-tab-pill.is-active {
    background: var(--accent-primary);
    border-color: var(--accent-primary);
    color: var(--btn-primary-text);
  }

  .cc-dir-list {
    max-height: 365px;
    overflow-y: auto;
    border: 1px solid var(--border-medium);
    border-radius: 12px;
    background: var(--bg-surface-elevated);
  }

  .cc-dir-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 0.75rem;
    width: 100%;
    padding: 0.68rem 0.88rem;
    border: 0;
    border-bottom: 1px solid var(--border-subtle);
    border-inline-start: 3px solid transparent;
    background: transparent;
    text-align: start;
    cursor: pointer;
    transition: background-color 0.14s ease, border-color 0.14s ease;
  }

  .cc-dir-row:last-child {
    border-bottom: 0;
  }

  .cc-dir-row:hover {
    background: var(--bg-surface);
  }

  .cc-dir-row.is-active {
    background: var(--bg-surface-sunken);
    border-inline-start-color: var(--accent-primary);
  }

  .cc-dir-main {
    display: flex;
    flex-direction: column;
    gap: 0.12rem;
    min-width: 0;
  }

  .cc-dir-name {
    font-size: 0.88rem;
    font-weight: 700;
    color: var(--text-primary);
    line-height: 1.25;
  }

  .cc-dir-iso {
    font-family: var(--font-family-mono);
    font-size: 0.74rem;
    font-weight: 500;
    color: var(--text-muted);
  }

  .cc-dir-meta {
    font-size: 0.75rem;
    color: var(--text-secondary);
    line-height: 1.3;
  }

  .cc-dir-score {
    font-family: var(--font-family-mono);
    font-size: 0.78rem;
    font-weight: 800;
    color: var(--threat-warning);
    flex-shrink: 0;
  }

  .cc-dir-score.is-rated {
    color: var(--threat-sovereign);
  }

  .cc-dir-empty {
    padding: 1.25rem;
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 0.55rem;
    font-size: 0.84rem;
    color: var(--text-muted);
    text-align: center;
  }

  .cc-reset-btn {
    border: 1px solid var(--border-medium);
    background: var(--bg-surface);
    color: var(--accent-primary);
    font-size: 0.78rem;
    font-weight: 700;
    border-radius: 8px;
    padding: 0.35rem 0.75rem;
    cursor: pointer;
  }

  /* Pre-paint Pending Guard */
  .cc-prepaint-pending {
    display: none;
    margin: 0;
    padding: 1rem 1.15rem;
    border-radius: 12px;
    background: var(--bg-surface-elevated);
    border: 1px dashed var(--border-medium);
    font-size: 0.9rem;
    font-weight: 600;
    color: var(--text-primary);
    text-align: center;
  }

  .compact-country-box:global([data-prepaint-pending='true']) .country-card-row {
    display: none;
  }

  .compact-country-box:global([data-prepaint-pending='true']) .cc-prepaint-pending {
    display: block;
  }

  /* Right Offset-Shadow Dossier Card */
  .cc-dossier-wrap {
    padding-inline-end: 8px;
    padding-bottom: 8px;
    min-width: 0;
  }

  .cc-dossier-card {
    background: var(--bg-surface-elevated);
    border: 1px solid var(--border-medium);
    padding: clamp(1.1rem, 2.3vw, 1.55rem);
    box-shadow: 8px 8px 0 0 var(--accent-primary);
    display: flex;
    flex-direction: column;
    gap: 1rem;
  }

  .cc-dossier-head {
    display: flex;
    flex-wrap: wrap;
    justify-content: space-between;
    align-items: flex-start;
    gap: 0.75rem 1.25rem;
    padding-bottom: 0.8rem;
    border-bottom: 1px solid var(--border-subtle);
  }

  .cc-dossier-kicker {
    display: block;
    font-family: var(--font-family-mono);
    font-size: 0.7rem;
    font-weight: 800;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    margin-bottom: 0.25rem;
  }

  .cc-dossier-kicker.rated {
    color: var(--threat-sovereign);
  }

  .cc-dossier-kicker.unrated {
    color: var(--threat-warning);
  }

  :global([dir='rtl']) .cc-dossier-kicker {
    font-family: var(--font-family-sans);
    letter-spacing: 0;
  }

  .rp-name {
    margin: 0;
    font-size: clamp(1.3rem, 2.2vw, 1.65rem);
    font-weight: 800;
    color: var(--text-primary);
    line-height: 1.2;
  }

  .iso-small {
    font-family: var(--font-family-mono);
    font-size: 0.85rem;
    color: var(--text-muted);
    font-weight: 500;
  }

  .cc-score-corner {
    display: flex;
    flex-direction: column;
    align-items: flex-end;
    text-align: end;
    flex-shrink: 0;
  }

  .cc-big-stat {
    font-family: var(--font-family-mono);
    font-size: 1.65rem;
    font-weight: 800;
    line-height: 1.05;
    color: var(--text-primary);
    font-variant-numeric: tabular-nums;
  }

  .cc-score-sub {
    font-size: 0.74rem;
    color: var(--text-muted);
    margin-top: 0.18rem;
  }

  .battery-bars,
  .cov-progress-bars {
    display: flex;
    gap: 4px;
  }

  .b-seg,
  .cov-seg {
    flex: 1 1 0;
    height: 7px;
    border-radius: 4px;
    background: var(--bg-surface);
    border: 1px dashed var(--threat-warning-border);
  }

  .b-seg.on,
  .cov-seg.filled {
    background: var(--threat-sovereign);
    border: 0;
  }

  /* Inline Rated Summary Strip (Hairline Divided) */
  .cc-stats-strip {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 0.75rem;
    padding: 0.65rem 0;
    border-top: 1px solid var(--border-subtle);
    border-bottom: 1px solid var(--border-subtle);
  }

  .cc-stat-cell {
    display: flex;
    flex-direction: column;
    gap: 0.14rem;
  }

  .cc-stat-cell span {
    font-size: 0.74rem;
    color: var(--text-muted);
    font-weight: 600;
  }

  .cc-stat-cell strong {
    font-size: 0.94rem;
    color: var(--text-primary);
  }

  .cc-stat-cell strong.good { color: var(--threat-sovereign); }
  .cc-stat-cell strong.mid { color: var(--threat-warning); }
  .cc-stat-cell strong.warn { color: var(--threat-critical); }

  .ur-summary {
    margin: 0;
    font-size: 0.85rem;
    font-weight: 600;
    line-height: 1.45;
    color: var(--text-secondary);
  }

  /* Clean 2-Column Editorial Checklist Ledger */
  .cc-ledger-grid {
    display: grid;
    grid-template-columns: 1.15fr 0.85fr;
    gap: 1rem 1.35rem;
  }

  .cc-ledger-label {
    font-family: var(--font-family-mono);
    font-size: 0.68rem;
    font-weight: 800;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    margin-bottom: 0.45rem;
  }

  :global([dir='rtl']) .cc-ledger-label {
    font-family: var(--font-family-sans);
    letter-spacing: 0;
  }

  .cc-ledger-label.good { color: var(--threat-sovereign); }
  .cc-ledger-label.warn { color: var(--threat-warning); }

  .cc-ledger-list {
    list-style: none;
    margin: 0;
    padding: 0;
    display: flex;
    flex-direction: column;
    gap: 0.38rem;
    font-size: 0.84rem;
    line-height: 1.38;
    color: var(--text-primary);
  }

  .cc-ledger-list li {
    display: flex;
    align-items: flex-start;
    gap: 0.45rem;
  }

  .cc-ledger-list li.is-highlighted {
    font-weight: 800;
    color: var(--accent-primary);
  }

  .cc-mark {
    font-weight: 800;
    flex-shrink: 0;
  }

  .cc-mark.good { color: var(--threat-sovereign); }
  .cc-mark.warn { color: var(--threat-warning); }
  .cc-mark.muted { color: var(--text-muted); }

  /* Expandable Numeric Safeguard Details */
  .cc-details summary {
    cursor: pointer;
    font-size: 0.8rem;
    font-weight: 700;
    color: var(--accent-primary);
  }

  .cc-weak {
    margin: 0.55rem 0;
    font-size: 0.84rem;
    color: var(--text-secondary);
  }

  .cl-items {
    list-style: none;
    padding: 0;
    margin: 0;
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 0.4rem;
    font-size: 0.8rem;
  }

  .cl-items li {
    padding: 0.42rem 0.62rem;
    border-radius: 8px;
    background: var(--bg-surface);
    border: 1px solid var(--border-subtle);
    display: flex;
    flex-direction: column;
    color: var(--text-secondary);
  }

  .cl-items li.passed {
    border-color: var(--threat-sovereign-border);
    color: var(--text-primary);
  }

  .cl-items li.focused-check {
    border: 2px solid var(--accent-primary);
    background: var(--threat-sovereign-bg);
  }

  /* Footer CTA + Quiet Single-Line Tradition Link */
  .cc-dossier-foot {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 0.75rem 1.25rem;
    padding-top: 0.85rem;
    border-top: 1px solid var(--border-subtle);
  }

  .btn-country-link {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    gap: 0.45rem;
    min-height: 42px;
    padding: 0.55rem 1.15rem;
    border-radius: 8px;
    border: 2px solid var(--text-primary);
    background: var(--bg-surface-elevated);
    color: var(--text-primary);
    text-decoration: none;
    font-weight: 800;
    font-size: 0.86rem;
    box-shadow: 4px 4px 0 0 var(--accent-primary);
    transition: background-color 0.16s ease, color 0.16s ease, border-color 0.16s ease, transform 0.16s ease;
  }

  .btn-country-link:hover {
    background: var(--accent-primary);
    border-color: var(--accent-primary);
    color: var(--btn-primary-text);
    transform: translate(-1px, -1px);
  }

  .cc-tradition-link {
    font-size: 0.8rem;
    font-weight: 700;
    color: var(--accent-primary);
    text-decoration: underline;
    text-underline-offset: 3px;
  }

  .cc-tradition-link:hover {
    color: var(--accent-primary-hover);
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

  @media (max-width: 860px) {
    .cc-mosaic-grid {
      grid-template-columns: 1fr;
    }

    .cc-dir-list {
      max-height: 230px;
    }
  }

  @media (max-width: 640px) {
    .cc-stats-strip,
    .cc-ledger-grid,
    .cl-items {
      grid-template-columns: 1fr;
    }

    .btn-country-link {
      width: 100%;
    }
  }

  @media (max-width: 768px) {
    .country-section {
      padding-top: 2.45rem;
      padding-bottom: 3rem;
    }
  }
</style>
