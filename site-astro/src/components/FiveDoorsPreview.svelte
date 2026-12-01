<script lang="ts">
  import { onMount, tick } from 'svelte';
  import { get } from 'svelte/store';
  import { dict, activeLocale, storyOverlay, localeReady, resolveViewDict, getCountryDisplayName, type LocaleKey } from '../i18n/store';
  import { pickBaseLText, pickHonestyScale, resolveCountryDomainMeta, resolveHeritageMeta, type StoryLocalePack } from '../i18n/storyTypes';
  import type { TranslationDict } from '../i18n/en';
  import { trackEvent } from '../lib/privacyStorage';
  import { readinessStore } from '../lib/readinessState';
  import { countryContextStore, syncCountryContext } from '../lib/countryContext';
  import { findCityById } from '../lib/countrySkies';
  import {
    CORE_BREAKTHROUGHS,
    loadAllBreakthroughs
  } from '../lib/breakthroughCatalog';
  import {
    HERITAGE_INDEX,
    buildPlayableFromCountryPack,
    doorHasHeritageForCountry,
    findAnyHeritageForCountry,
    findHeritageForCountryAndDoor,
    loadCountryDomainPack,
    loadCountryLocaleHook,
    loadHeritageBreakthrough
  } from '../lib/heritageLoader';
  import type {
    CountryDomainPack,
    CountryLocaleHook,
    DoorId,
    HeritageIndexEntry,
    PlayableHeritageWish
  } from '../lib/heritageTypes';

  const SHOW_DRAFT_BADGE = __HSRI_SHOW_DRAFTS__;
  const INCLUDE_DEV_BREAKTHROUGHS = __HSRI_INCLUDE_DEV15__;
  import WishPlayer, { type WishItem } from './WishPlayer.svelte';
  import TrailAndShadowCard from './TrailAndShadowCard.svelte';
  import ConceptVisualSvg from './ConceptVisualSvg.svelte';

  export let base = '';
  export let ssrLocale: LocaleKey = 'en';
  export let ssrDict: Partial<TranslationDict> | undefined = undefined;
  export let ssrStoryOverlay: StoryLocalePack | undefined = undefined;
  export let traditionCount = HERITAGE_INDEX.length;
  $: d = resolveViewDict($dict, $localeReady, ssrLocale, ssrDict);
  $: effectiveLocale = (!$localeReady && ssrLocale !== 'en' ? ssrLocale : $activeLocale) as LocaleKey;
  $: effectiveOverlay = (!$localeReady && ssrLocale !== 'en' && ssrStoryOverlay ? ssrStoryOverlay : $storyOverlay);

  const VALID_DOOR_IDS = new Set(['mysteries', 'gadgets', 'epic', 'movie', 'world']);
  const initialCtx = get(countryContextStore);
  const initialLocalHeritage = initialCtx.iso !== 'GLOBAL' ? findAnyHeritageForCountry(initialCtx.iso) : null;

  let catalog: WishItem[] = CORE_BREAKTHROUGHS;
  let heritageCache: Record<string, PlayableHeritageWish> = {};
  let countryPacks: Record<string, CountryDomainPack | null> = {};
  let countryHooks: Record<string, CountryLocaleHook | null> = {};
  let revealed = false;
  let activeDoorId = initialLocalHeritage ? initialLocalHeritage.door : 'epic';
  let activeWishId: string | null = null;
  let preferGlobal = false;
  let lastSeenIso = initialCtx.iso;
  let loadingHeritage = false;
  let hasExplicitDoorParam = false;
  let playerAnchorEl: HTMLElement | null = null;

  function ensureCountryPackLoaded(iso: string, loc: LocaleKey) {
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

  onMount(async () => {
    revealed = true;
    try {
      const doorParam = new URLSearchParams(window.location.search).get('door')?.toLowerCase();
      if (doorParam && VALID_DOOR_IDS.has(doorParam)) {
        activeDoorId = doorParam;
        hasExplicitDoorParam = true;
      }
    } catch {
      // Ignore query errors
    }
    if (activeIso !== 'GLOBAL') {
      ensureCountryPackLoaded(activeIso, effectiveLocale);
    }
    if (INCLUDE_DEV_BREAKTHROUGHS) {
      catalog = await loadAllBreakthroughs();
    }
  });

  $: activeIso = $countryContextStore.iso;
  $: activeCountryLabel =
    activeIso !== 'GLOBAL'
      ? getCountryDisplayName(activeIso, $countryContextStore.countryName, effectiveLocale)
      : d.hero.cityNeutralName;
  $: if (revealed && activeIso !== 'GLOBAL') {
    ensureCountryPackLoaded(activeIso, effectiveLocale);
  }
  $: if (activeIso !== lastSeenIso) {
    lastSeenIso = activeIso;
    preferGlobal = false;
    const localMatch = findAnyHeritageForCountry(activeIso);
    if (localMatch && !activeWishId && !hasExplicitDoorParam && !countryPacks[activeIso]) {
      activeDoorId = localMatch.door;
    }
  }
  $: PLAYABLE_WISHES = catalog;
  $: WISH_BY_ID = new Map(PLAYABLE_WISHES.map((w) => [w.id, w]));
  $: selectedDoor = d.doors.items.find((doorItem) => doorItem.id === activeDoorId) ?? d.doors.items[0];
  $: activeDoorKey = selectedDoor.id as DoorId;
  $: activeCountryPack = activeIso !== 'GLOBAL' ? (countryPacks[activeIso] ?? null) : null;
  $: activeCountryHook =
    activeIso !== 'GLOBAL' ? (countryHooks[`${effectiveLocale}:${activeIso}`] ?? null) : null;
  $: activeCountryDomain = activeCountryPack?.domains?.[activeDoorKey] ?? null;
  $: activeCountryDomainMeta =
    activeCountryPack && activeCountryDomain
      ? resolveCountryDomainMeta(activeCountryPack, activeDoorKey, effectiveLocale, activeCountryHook)
      : null;
  $: doorHeritage = findHeritageForCountryAndDoor(activeIso, selectedDoor.id);
  $: doorHeritageMeta = doorHeritage ? resolveHeritageMeta(doorHeritage, effectiveLocale, effectiveOverlay) : null;
  $: anyCountryHeritage = findAnyHeritageForCountry(activeIso);
  $: anyCountryHeritageMeta = anyCountryHeritage
    ? resolveHeritageMeta(anyCountryHeritage, effectiveLocale, effectiveOverlay)
    : null;
  $: preloadedAutoTrad =
    typeof window !== 'undefined' &&
    (window as any).__hrAutoCountry?.iso === activeIso &&
    (window as any).__hrAutoCountry?.trad
      ? String((window as any).__hrAutoCountry.trad)
      : '';
  $: headingTraditionLabel =
    activeCountryDomainMeta?.traditionLabel ||
    preloadedAutoTrad ||
    anyCountryHeritageMeta?.traditionLabel ||
    '';
  $: showingCountryDomain = Boolean(activeCountryDomain && !preferGlobal);
  $: showingHeritage = Boolean(!activeCountryDomain && doorHeritage && !preferGlobal);
  $: activeWish =
    (activeWishId ? WISH_BY_ID.get(activeWishId) ?? heritageCache[activeWishId] : null) ?? null;
  $: completedIds = $readinessStore.wishes;
  $: domainDevItems = INCLUDE_DEV_BREAKTHROUGHS
    ? PLAYABLE_WISHES.filter((w) => w.door === selectedDoor.id)
    : [];

  function chooseDoor(id: string) {
    activeDoorId = id;
    activeWishId = null;
    preferGlobal = false;
    hasExplicitDoorParam = true;
    trackEvent('door_preview_select', { door: id });
  }

  async function launchWish(wishId: string) {
    activeWishId = wishId;
    await tick();
    playerAnchorEl?.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
  }

  async function launchCountryDomain(pack: CountryDomainPack, doorId: DoorId) {
    const playable = buildPlayableFromCountryPack(pack, doorId);
    heritageCache = { ...heritageCache, [playable.id]: playable };
    activeWishId = playable.id;
    await tick();
    playerAnchorEl?.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
  }

  async function launchHeritage(entry: HeritageIndexEntry) {
    loadingHeritage = true;
    try {
      const loaded = await loadHeritageBreakthrough(entry.id);
      if (loaded) {
        heritageCache = { ...heritageCache, [loaded.id]: loaded };
        activeWishId = loaded.id;
        await tick();
        playerAnchorEl?.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
      }
    } finally {
      loadingHeritage = false;
    }
  }

  function selectWorldTradition(entry: HeritageIndexEntry) {
    const targetIso = entry.countries[0] ?? 'NOR';
    syncCountryContext(findCityById(targetIso), true);
    activeDoorId = entry.door;
    activeWishId = null;
    preferGlobal = false;
    trackEvent('door_preview_select', { door: `heritage:${entry.id}` });
  }

  function playNextUnseenWish() {
    if (activeCountryPack && activeWishId?.startsWith(`country-${activeCountryPack.iso.toLowerCase()}-`)) {
      const order: DoorId[] = ['mysteries', 'gadgets', 'epic', 'movie', 'world'];
      const curIdx = order.indexOf(activeDoorKey);
      const nextDoor = order[(curIdx + 1) % order.length];
      activeDoorId = nextDoor;
      launchCountryDomain(activeCountryPack, nextDoor);
      return;
    }
    const next = PLAYABLE_WISHES.find((w) => !completedIds[w.id] && w.id !== activeWishId)
      ?? PLAYABLE_WISHES[(PLAYABLE_WISHES.findIndex((w) => w.id === activeWishId) + 1) % PLAYABLE_WISHES.length];
    if (next) {
      activeDoorId = next.door;
      launchWish(next.id);
    }
  }
</script>

<!-- STEP 2: COMPACT 60-SECOND BREAKTHROUGH EXPLORER -->
<section id="wish-doors" class="story-section doors-section">
  <div class="section-wrap">
    <div class="section-head">
      {#if activeIso !== 'GLOBAL'}
        <div class="persp-eyebrow-row">
          <span class="persp-pill">
            {d.heritageUi.perspectiveBadge.replace('{country}', activeCountryLabel)}
          </span>
          <button
            type="button"
            class="persp-reset-btn"
            onclick={() => syncCountryContext(findCityById('neutral'), true)}
          >
            {d.heritageUi.resetGlobalBtn}
          </button>
        </div>
        <h2 id="doors-sec-title" class="sec-title">
          {#if headingTraditionLabel}
            {d.heritageUi.countryHeadingTradition
              .replace('{country}', activeCountryLabel)
              .replace('{tradition}', headingTraditionLabel)}
          {:else}
            {d.heritageUi.countryHeadingGlobal.replace('{country}', activeCountryLabel)}
          {/if}
        </h2>
        <p id="doors-sec-sub" class="sec-sub">
          {d.heritageUi.countrySubhead.replace('{country}', activeCountryLabel)}
        </p>
      {:else}
        <h2 id="doors-sec-title" class="sec-title">{d.doors.heading}</h2>
        <p id="doors-sec-sub" class="sec-sub">{d.doors.microcopy}</p>
      {/if}
    </div>

    {#if revealed}
      <!-- Navigation First: Show All 5 Domain Options Upfront (with Selected Country's Tradition Highlighted) -->
      <div class="domains-explorer-band">
        {#if activeIso !== 'GLOBAL'}
          <p class="band-micro-label">{d.heritageUi.otherDomainsLabel.replace('{country}', activeCountryLabel)}</p>
        {/if}
        <div class="doors-tabs" role="tablist" aria-label={d.heritageUi.domainsTablistAria}>
          {#each d.doors.items as door}
            <button
              type="button"
              role="tab"
              aria-selected={activeDoorId === door.id}
              class="door-tab"
              class:selected={activeDoorId === door.id}
              onclick={() => chooseDoor(door.id)}
            >
              <span class="door-icon" aria-hidden="true">
                {#if door.icon === 'chalkboard'}
                  <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                    <rect x="3" y="4" width="18" height="13" rx="1.5" />
                    <path d="M7 9h6M7 13h9M9 17l-1.5 3M15 17l1.5 3" stroke-linecap="round" />
                  </svg>
                {:else if door.icon === 'pocket'}
                  <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                    <path d="M5 6h14v7a7 7 0 0 1-14 0V6z" />
                    <circle cx="12" cy="12" r="2.5" stroke="var(--accent-primary)" />
                  </svg>
                {:else if door.icon === 'eye'}
                  <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                    <path d="M2 12s4-5.5 10-5.5S22 12 22 12s-4 5.5-10 5.5S2 12 2 12z" />
                    <circle cx="12" cy="12" r="3" />
                  </svg>
                {:else if door.icon === 'frame'}
                  <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                    <rect x="3" y="5" width="18" height="14" rx="1.5" />
                    <path d="M10 9l5 3-5 3V9z" stroke-linejoin="round" />
                  </svg>
                {:else}
                  <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                    <path d="M8 16h8l-1.5 4h-5L8 16z" />
                    <circle cx="12" cy="11" r="3.5" />
                  </svg>
                {/if}
              </span>
              <span class="door-title">{door.title}</span>
              {#if Boolean(activeCountryPack?.domains?.[door.id as DoorId]) || doorHasHeritageForCountry(activeIso, door.id)}
                <span
                  class="door-heritage-dot"
                  title={d.heritageUi.localHorizonTag.replace('{country}', activeCountryLabel)}
                  aria-hidden="true"
                ></span>
              {/if}
            </button>
          {/each}
        </div>
      </div>

      <!-- Active Tabpanel Stage: Selected Country Tradition / Active Domain Visual Concept Card -->
      <div bind:this={playerAnchorEl}>
        {#if activeWish}
          {#key activeWish.id}
            <WishPlayer
              wish={activeWish}
              base={base}
              countryHook={activeCountryHook}
              onClose={() => (activeWishId = null)}
              onNextWish={playNextUnseenWish}
            />
          {/key}
        {:else}
          {@const visualVariant = showingCountryDomain && activeCountryDomain
            ? activeCountryDomain.id
            : showingHeritage && doorHeritage
              ? doorHeritage.id
              : selectedDoor.id}
          <div class="door-preview-panel" role="tabpanel" aria-live="polite">
            <div class="visual-stage-grid">
              <!-- Visual Story Concept Column -->
              <div class="vs-art-col">
                <ConceptVisualSvg variant={visualVariant} door={selectedDoor.id} />
                <div class="vs-flow-pills" aria-hidden="true">
                  <span class="flow-step">{d.heritageUi.flowWonder}</span>
                  <span class="flow-sep arrow-flip">&rarr;</span>
                  <span class="flow-step warn">{d.heritageUi.flowWobble}</span>
                  <span class="flow-sep arrow-flip">&rarr;</span>
                  <span class="flow-step catch">
                    {d.heritageUi.flowCatch.replace('{country}', activeIso === 'GLOBAL' ? 'HSRI' : activeCountryLabel)}
                  </span>
                </div>
              </div>

              <!-- Precedence Context & Action Column -->
              <div class="vs-copy-col">
                <div class="dp-header-line">
                  <span class="dp-door-tag">{selectedDoor.title}</span>
                  <span class="dp-lead">{selectedDoor.lead}</span>
                </div>

                <div class="heritage-swap-bar">
                  {#if activeCountryDomain && showingCountryDomain}
                    <div class="hs-left">
                      <span class="hs-pill">
                        {d.heritageUi.localHorizonTag.replace('{country}', activeCountryLabel)}
                      </span>
                      <span class="hs-era">
                        {activeCountryDomain.era === 'living' ? d.heritageUi.livingBadge : d.heritageUi.historicalBadge}
                      </span>
                    </div>
                    <div class="hs-actions">
                      <a href={`${base}/countries/${activeIso.toLowerCase()}/#cultural-horizons`} class="hs-archive-link">
                        {d.heritageUi.readArchiveLink} <span class="arrow-flip" aria-hidden="true">&rarr;</span>
                      </a>
                      <button type="button" class="hs-toggle-btn" onclick={() => (preferGlobal = true)}>
                        {d.heritageUi.seeGlobalBtn}
                      </button>
                    </div>
                  {:else if activeCountryDomain && preferGlobal}
                    <div class="hs-left">
                      <span class="hs-muted">{d.doors.sampleHeading}</span>
                    </div>
                    <div class="hs-actions">
                      <button type="button" class="hs-toggle-btn active" onclick={() => (preferGlobal = false)}>
                        {d.heritageUi.seeLocalBtn.replace('{country}', activeCountryLabel)}
                      </button>
                    </div>
                  {:else if doorHeritage && showingHeritage}
                    <div class="hs-left">
                      <span class="hs-pill">
                        {d.heritageUi.localHorizonTag.replace('{country}', activeCountryLabel)}
                      </span>
                      <span class="hs-era">
                        {doorHeritage.era === 'living' ? d.heritageUi.livingBadge : d.heritageUi.historicalBadge}
                      </span>
                    </div>
                    <div class="hs-actions">
                      <a href={`${base}/traditions/${doorHeritage.slug}/`} class="hs-archive-link">
                        {d.heritageUi.readArchiveLink} <span class="arrow-flip" aria-hidden="true">&rarr;</span>
                      </a>
                      <button type="button" class="hs-toggle-btn" onclick={() => (preferGlobal = true)}>
                        {d.heritageUi.seeGlobalBtn}
                      </button>
                    </div>
                  {:else if doorHeritage && preferGlobal}
                    <div class="hs-left">
                      <span class="hs-muted">{d.doors.sampleHeading}</span>
                    </div>
                    <div class="hs-actions">
                      <button type="button" class="hs-toggle-btn active" onclick={() => (preferGlobal = false)}>
                        {d.heritageUi.seeLocalBtn.replace('{country}', activeCountryLabel)}
                      </button>
                    </div>
                  {:else if anyCountryHeritage && anyCountryHeritage.door !== selectedDoor.id}
                    {@const targetDoor = d.doors.items.find((doorItem) => doorItem.id === anyCountryHeritage.door)}
                    <div class="hs-left">
                      <span class="hs-muted">
                        {d.heritageUi.livesInOtherDoor
                          .replace('{country}', activeCountryLabel)
                          .replace('{door}', targetDoor?.title ?? anyCountryHeritage.door)}
                      </span>
                    </div>
                    <div class="hs-actions">
                      <button
                        type="button"
                        class="hs-toggle-btn active"
                        onclick={() => chooseDoor(anyCountryHeritage.door)}
                      >
                        {targetDoor?.title ?? 'Open'} <span class="arrow-flip" aria-hidden="true">&rarr;</span>
                      </button>
                    </div>
                  {:else if activeIso !== 'GLOBAL'}
                    <div class="hs-left">
                      <span class="hs-muted">{d.heritageUi.noLocalYet.replace('{country}', activeCountryLabel)}</span>
                    </div>
                  {:else}
                    <div class="hs-left">
                      <span class="hs-muted">{d.doors.sampleHeading}</span>
                    </div>
                  {/if}
                </div>

                {#if activeCountryPack && activeCountryDomain && showingCountryDomain && activeCountryDomainMeta}
                  {@const cId = `country-${activeCountryDomain.id}`}
                  <article class="dp-focus-card is-heritage-focus">
                    <div class="dp-focus-copy">
                      <div class="dp-wish-head">
                        <h3>{activeCountryDomainMeta.chipTitle}</h3>
                        <span class="honesty-pill">{pickHonestyScale(activeCountryDomain.honestyLabel, d)}</span>
                        <span class="tradition-mini-pill">{activeCountryDomainMeta.traditionLabel}</span>
                      </div>
                      <p class="dp-wish-beat">{activeCountryDomainMeta.summary}</p>
                      <p class="binding-preview-line">
                        <strong>{d.heritageUi.traditionTestsLabel}</strong>
                        {activeCountryDomainMeta.dependencyLabel}
                      </p>
                    </div>
                    <button
                      type="button"
                      class="dp-play-btn"
                      onclick={() => launchCountryDomain(activeCountryPack, activeDoorKey)}
                    >
                      {completedIds[cId] ? `✓ ${d.player.playedBadge} · ` : ''}{d.player.playBtn}
                      <span class="arrow-flip" aria-hidden="true">&rarr;</span>
                    </button>
                  </article>
                {:else if doorHeritage && showingHeritage && doorHeritageMeta}
                  {@const hId = `heritage-${doorHeritage.id}`}
                  <article class="dp-focus-card is-heritage-focus">
                    <div class="dp-focus-copy">
                      <div class="dp-wish-head">
                        <h3>{doorHeritageMeta.chipTitle}</h3>
                        <span class="honesty-pill">{pickHonestyScale(doorHeritage.honestyLabel, d)}</span>
                        <span class="tradition-mini-pill">{doorHeritageMeta.traditionLabel}</span>
                      </div>
                      <p class="dp-wish-beat">{doorHeritageMeta.summary}</p>
                      <p class="binding-preview-line">
                        <strong>{d.heritageUi.traditionTestsLabel}</strong>
                        {doorHeritageMeta.dependencyLabel}
                      </p>
                    </div>
                    <button
                      type="button"
                      class="dp-play-btn"
                      disabled={loadingHeritage}
                      onclick={() => launchHeritage(doorHeritage)}
                    >
                      {completedIds[hId] ? `✓ ${d.player.playedBadge} · ` : ''}{d.player.playBtn}
                      <span class="arrow-flip" aria-hidden="true">&rarr;</span>
                    </button>
                  </article>
                {:else if INCLUDE_DEV_BREAKTHROUGHS && domainDevItems.length > 0}
                  <div class="dp-wishes-grid">
                    {#each domainDevItems as item}
                      <article class="dp-wish-card">
                        <div class="dp-wish-head">
                          <h4>{pickBaseLText(item.title, effectiveLocale)}</h4>
                          <span class="honesty-pill">{pickHonestyScale(item.honestyLabel, d)}</span>
                        </div>
                        <p class="dp-wish-beat">{pickBaseLText(item.wobble.text, effectiveLocale)}</p>
                        <button type="button" class="dp-play-btn" onclick={() => launchWish(item.id)}>
                          {completedIds[item.id] ? `✓ ${d.player.playedBadge} · ` : ''}{d.player.playBtn}
                          {#if SHOW_DRAFT_BADGE && item.status === 'draft'} (DRAFT){/if}
                          <span class="arrow-flip" aria-hidden="true">&rarr;</span>
                        </button>
                      </article>
                    {/each}
                  </div>
                {:else}
                  {@const playableList = selectedDoor.wishes.filter((w) => 'id' in w && w.id && WISH_BY_ID.has(w.id))}
                  {@const stubList = selectedDoor.wishes.filter((w) => !('id' in w && w.id && WISH_BY_ID.has(w.id)))}

                  {#each playableList as wish}
                    {@const playableObj = WISH_BY_ID.get(wish.id!)}
                    {#if playableObj}
                      <article class="dp-focus-card">
                        <div class="dp-focus-copy">
                          <div class="dp-wish-head">
                            <h3>{wish.title}</h3>
                            <span class="honesty-pill" title={wish.honestyNote}>{wish.honesty}</span>
                          </div>
                          <p class="dp-wish-beat">{wish.beatSummary}</p>
                        </div>
                        <button
                          type="button"
                          class="dp-play-btn"
                          onclick={() => launchWish(playableObj.id)}
                        >
                          {completedIds[playableObj.id] ? `✓ ${d.player.playedBadge} · ` : ''}{d.player.playBtn}
                          {#if SHOW_DRAFT_BADGE && playableObj.status === 'draft'} (DRAFT){/if}
                          <span class="arrow-flip" aria-hidden="true">&rarr;</span>
                        </button>
                      </article>
                    {/if}
                  {/each}

                  {#if stubList.length > 0}
                    <p class="dp-upcoming-line">
                      {d.heritageUi.plannedNextLabel} {stubList.map((s) => `${s.title} (${s.honesty})`).join(' · ')}
                    </p>
                  {/if}
                {/if}
              </div>
            </div>
          </div>
        {/if}
      </div>

      <!-- Compact Scrollable World Traditions Switcher (Secondary Comparison Rail) -->
      <div class="world-horizons-bar" aria-label={d.heritageUi.traditionsAria}>
        <span class="wh-label">{d.heritageUi.otherTraditionsLabel}</span>
        <div class="wh-scroll">
          {#each HERITAGE_INDEX as h}
            {@const isSelected = Boolean(doorHeritage?.id === h.id && showingHeritage)}
            {@const hMeta = resolveHeritageMeta(h, effectiveLocale, effectiveOverlay)}
            <button
              type="button"
              class="wh-chip"
              class:active={isSelected}
              onclick={() => selectWorldTradition(h)}
              title={`${hMeta.originRegion}: ${hMeta.chipTitle}`}
            >
              {hMeta.traditionLabel}
            </button>
          {/each}
        </div>
        <a href={`${base}/traditions/`} class="wh-all-link">
          {d.heritageUi.allTraditionsBtn.replace('{count}', String(traditionCount))}
          <span class="arrow-flip" aria-hidden="true">&rarr;</span>
        </a>
      </div>

      <!-- Compact Five Lights Visual Diagram (Expands smoothly once player runs) -->
      <div id="five-lights" class="lights-inline-wrap">
        <TrailAndShadowCard compact={true} {ssrLocale} {ssrDict} />
      </div>
    {/if}
  </div>
</section>

<style>
  .story-section {
    contain: layout style;
    padding: clamp(1.35rem, 3vw, 2.25rem) 0;
    scroll-margin-top: 90px;
  }

  .doors-section {
    background: var(--bg-surface-sunken);
    border-top: 1px solid var(--border-subtle);
    border-bottom: 1px solid var(--border-subtle);
    min-height: 410px;
  }

  .section-wrap {
    max-width: 1180px;
    margin: 0 auto;
    padding: 0 1.15rem;
  }

  .section-head {
    text-align: center;
    max-width: 680px;
    margin: 0 auto 1rem;
  }

  .sec-title {
    font-family: var(--font-family-sans);
    font-size: clamp(1.4rem, 2.8vw, 1.95rem);
    font-weight: 800;
    color: var(--text-primary);
    margin: 0 0 0.35rem;
    line-height: 1.2;
    letter-spacing: -0.02em;
  }

  .sec-sub {
    font-size: 0.94rem;
    color: var(--text-secondary);
    margin: 0;
  }

  .persp-eyebrow-row {
    display: inline-flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: center;
    gap: 0.45rem;
    margin-bottom: 0.45rem;
  }

  .persp-pill {
    font-family: var(--font-family-mono);
    font-size: 0.7rem;
    font-weight: 800;
    letter-spacing: 0.04em;
    text-transform: uppercase;
    padding: 0.2rem 0.65rem;
    border-radius: 9999px;
    background: var(--threat-sovereign-bg);
    color: var(--accent-primary);
    border: 1px solid var(--threat-sovereign-border);
  }

  .persp-reset-btn {
    border: 1px solid var(--border-medium);
    background: var(--bg-surface-elevated);
    color: var(--text-secondary);
    border-radius: 9999px;
    padding: 0.16rem 0.55rem;
    font-size: 0.72rem;
    font-weight: 700;
    cursor: pointer;
  }

  .persp-reset-btn:hover {
    border-color: var(--accent-primary);
    color: var(--accent-primary);
  }

  .visual-stage-grid {
    display: grid;
    grid-template-columns: 240px minmax(0, 1fr);
    gap: 1.05rem;
    align-items: center;
  }

  .vs-art-col {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 0.45rem;
  }

  .vs-flow-pills {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: center;
    gap: 0.18rem;
    font-size: 0.63rem;
    font-weight: 700;
  }

  .flow-step {
    padding: 0.08rem 0.34rem;
    border-radius: 6px;
    background: var(--bg-surface-sunken);
    color: var(--text-secondary);
    white-space: nowrap;
  }

  .flow-step.warn {
    background: var(--threat-warning-bg);
    color: var(--threat-warning);
  }

  .flow-step.catch {
    background: var(--threat-sovereign-bg);
    color: var(--threat-sovereign);
    max-width: 112px;
    overflow: hidden;
    text-overflow: ellipsis;
  }

  .flow-sep {
    color: var(--text-muted);
    font-size: 0.72rem;
  }

  .vs-copy-col {
    min-width: 0;
  }

  .binding-preview-line {
    margin: 0.45rem 0 0;
    padding: 0.35rem 0.55rem;
    border-radius: 8px;
    background: var(--threat-sovereign-bg);
    border: 1px solid var(--threat-sovereign-border);
    font-size: 0.8rem;
    color: var(--text-primary);
    line-height: 1.38;
  }

  .domains-explorer-band {
    margin: 0 0 0.75rem;
  }

  .band-micro-label {
    margin: 0 0 0.45rem;
    text-align: center;
    font-size: 0.78rem;
    font-weight: 700;
    color: var(--text-secondary);
  }

  .doors-tabs {
    display: flex;
    flex-wrap: wrap;
    justify-content: center;
    gap: 0.45rem;
    margin-bottom: 0;
  }

  .world-horizons-bar {
    display: flex;
    align-items: center;
    gap: 0.5rem;
    margin: 0.85rem auto 0.2rem;
    padding: 0.36rem 0.65rem;
    border-radius: 12px;
    background: var(--bg-surface-elevated);
    border: 1px solid var(--border-medium);
  }

  .wh-label {
    font-family: var(--font-family-mono);
    font-size: 0.68rem;
    font-weight: 800;
    text-transform: uppercase;
    color: var(--accent-primary);
    white-space: nowrap;
    flex-shrink: 0;
  }

  .wh-scroll {
    display: flex;
    align-items: center;
    gap: 0.35rem;
    overflow-x: auto;
    scrollbar-width: none;
    -ms-overflow-style: none;
    padding: 2px 0;
    flex: 1 1 auto;
    min-width: 0;
  }

  .wh-scroll::-webkit-scrollbar {
    display: none;
  }

  .wh-chip {
    border: 1px solid var(--border-medium);
    background: var(--bg-surface);
    color: var(--text-secondary);
    border-radius: 9999px;
    padding: 0.22rem 0.65rem;
    font-size: 0.75rem;
    font-weight: 700;
    white-space: nowrap;
    cursor: pointer;
    flex-shrink: 0;
    min-height: 28px;
  }

  .wh-chip:hover {
    border-color: var(--accent-primary);
    color: var(--accent-primary);
  }

  .wh-chip.active {
    background: var(--threat-sovereign-bg);
    border-color: var(--accent-primary);
    color: var(--accent-primary);
  }

  .wh-all-link {
    font-size: 0.74rem;
    font-weight: 800;
    color: var(--accent-primary);
    text-decoration: none;
    white-space: nowrap;
    flex-shrink: 0;
  }

  .wh-all-link:hover {
    text-decoration: underline;
  }

  .door-tab {
    display: inline-flex;
    align-items: center;
    gap: 0.42rem;
    min-height: 40px;
    padding: 0.42rem 0.85rem;
    border-radius: 9999px;
    background: var(--bg-surface-elevated);
    border: 1.5px solid var(--border-medium);
    color: var(--text-secondary);
    font-size: 0.84rem;
    font-weight: 700;
    cursor: pointer;
    transition: border-color 0.15s ease, background-color 0.15s ease, color 0.15s ease;
  }

  .door-tab:hover {
    border-color: var(--accent-primary);
    color: var(--accent-primary);
  }

  .door-tab.selected {
    background: var(--accent-primary);
    border-color: var(--accent-primary);
    color: var(--btn-primary-text);
  }

  .door-heritage-dot {
    width: 7px;
    height: 7px;
    border-radius: 50%;
    background: var(--accent-primary);
    flex-shrink: 0;
  }

  .door-tab.selected .door-heritage-dot {
    background: #fef3c7;
  }

  .heritage-swap-bar {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 0.4rem 0.65rem;
    min-height: 30px;
    margin-bottom: 0.65rem;
    padding: 0.35rem 0.65rem;
    border-radius: 9px;
    background: var(--bg-surface);
    border: 1px dashed var(--border-medium);
    font-size: 0.78rem;
  }

  .hs-left,
  .hs-actions {
    display: inline-flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 0.45rem;
  }

  .hs-pill {
    font-family: var(--font-family-mono);
    font-size: 0.68rem;
    font-weight: 800;
    color: var(--accent-primary);
  }

  .hs-era {
    font-size: 0.7rem;
    color: var(--text-muted);
    padding: 0.05rem 0.42rem;
    border-radius: 9999px;
    background: var(--bg-surface-sunken);
  }

  .hs-muted {
    color: var(--text-secondary);
  }

  .hs-archive-link {
    color: var(--accent-primary);
    font-weight: 700;
    text-decoration: none;
    font-size: 0.75rem;
  }

  .hs-archive-link:hover {
    text-decoration: underline;
  }

  .hs-toggle-btn {
    border: 1px solid var(--border-medium);
    background: var(--bg-surface-elevated);
    color: var(--text-secondary);
    border-radius: 7px;
    padding: 0.2rem 0.55rem;
    font-size: 0.74rem;
    font-weight: 700;
    cursor: pointer;
    min-height: 28px;
  }

  .hs-toggle-btn.active,
  .hs-toggle-btn:hover {
    border-color: var(--accent-primary);
    color: var(--accent-primary);
    background: var(--threat-sovereign-bg);
  }

  .tradition-mini-pill {
    font-size: 0.7rem;
    font-weight: 700;
    padding: 0.14rem 0.5rem;
    border-radius: 6px;
    background: var(--bg-surface-sunken);
    color: var(--text-secondary);
  }

  .door-icon {
    width: 18px;
    height: 18px;
    display: inline-flex;
    flex-shrink: 0;
  }

  .door-icon svg {
    width: 100%;
    height: 100%;
  }

  .door-preview-panel {
    background: var(--bg-surface-elevated);
    border: 1px solid var(--border-medium);
    border-radius: 16px;
    padding: 1.15rem 1.25rem;
    box-shadow: var(--shadow-sm);
  }

  .dp-header-line {
    display: flex;
    flex-wrap: wrap;
    align-items: baseline;
    gap: 0.35rem 0.75rem;
    margin-bottom: 0.75rem;
  }

  .dp-door-tag {
    font-family: var(--font-family-mono);
    font-size: 0.72rem;
    font-weight: 800;
    text-transform: uppercase;
    color: var(--accent-primary);
  }

  .dp-lead {
    font-size: 0.86rem;
    color: var(--text-secondary);
  }

  .dp-focus-card {
    background: var(--bg-surface);
    border: 1px solid var(--border-subtle);
    border-radius: 12px;
    padding: 1rem 1.1rem;
    display: flex;
    flex-wrap: wrap;
    justify-content: space-between;
    align-items: center;
    gap: 0.85rem 1.25rem;
  }

  .dp-focus-copy {
    flex: 1 1 380px;
  }

  .dp-wish-head {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 0.5rem;
    margin-bottom: 0.35rem;
  }

  .dp-wish-head h3,
  .dp-wish-head h4 {
    margin: 0;
    font-size: 1.08rem;
    font-weight: 800;
    color: var(--text-primary);
  }

  .honesty-pill {
    font-family: var(--font-family-mono);
    font-size: 0.68rem;
    font-weight: 700;
    padding: 0.14rem 0.5rem;
    border-radius: 6px;
    background: var(--threat-sovereign-bg);
    color: var(--threat-sovereign);
    border: 1px solid var(--threat-sovereign-border);
  }

  .dp-wish-beat {
    margin: 0;
    font-size: 0.9rem;
    color: var(--text-secondary);
    line-height: 1.5;
  }

  .dp-play-btn {
    display: inline-flex;
    align-items: center;
    gap: 0.4rem;
    border: 0;
    background: var(--accent-primary);
    color: var(--btn-primary-text);
    border-radius: 10px;
    padding: 0.65rem 1.15rem;
    font-size: 0.9rem;
    font-weight: 700;
    cursor: pointer;
    min-height: 44px;
    flex-shrink: 0;
  }

  .dp-play-btn:hover {
    background: var(--accent-primary-hover);
  }

  .dp-upcoming-line {
    margin: 0.65rem 0 0;
    font-size: 0.78rem;
    color: var(--text-muted);
  }

  .lights-inline-wrap {
    margin-top: 0.95rem;
  }

  .dp-wishes-grid {
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 0.75rem;
  }

  .dp-wish-card {
    background: var(--bg-surface);
    border: 1px solid var(--border-subtle);
    border-radius: 12px;
    padding: 0.9rem;
  }

  :global([dir='rtl']) .arrow-flip {
    display: inline-block;
    transform: scaleX(-1);
  }

  @media (max-width: 780px) {
    .visual-stage-grid {
      grid-template-columns: 1fr;
    }
    .vs-art-col :global(.concept-visual-svg) {
      max-width: 240px;
    }
  }

  @media (max-width: 640px) {
    .doors-section {
      min-height: 450px;
    }
    .world-horizons-bar {
      flex-wrap: wrap;
      gap: 0.32rem 0.5rem;
    }
    .wh-label {
      order: 1;
    }
    .wh-all-link {
      order: 2;
      margin-inline-start: auto;
    }
    .wh-scroll {
      order: 3;
      flex: 1 0 100%;
    }
    .door-tab {
      flex: 1 1 calc(50% - 0.25rem);
      justify-content: center;
      font-size: 0.78rem;
      padding: 0.4rem 0.55rem;
    }
    .door-preview-panel {
      padding: 0.85rem;
    }
    .dp-focus-card {
      padding: 0.85rem;
    }
    .dp-play-btn {
      width: 100%;
      justify-content: center;
    }
    .dp-wishes-grid {
      grid-template-columns: 1fr;
    }
  }
</style>

