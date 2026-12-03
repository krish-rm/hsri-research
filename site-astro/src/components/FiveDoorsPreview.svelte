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
  let revealed = true;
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
  $: completedCount = Object.values(completedIds).filter(Boolean).length;
  $: domainDevItems = INCLUDE_DEV_BREAKTHROUGHS
    ? PLAYABLE_WISHES.filter((w) => w.door === selectedDoor.id)
    : [];

  $: primaryPlayableWish = selectedDoor.wishes.find((w) => 'id' in w && w.id && WISH_BY_ID.has(w.id));
  $: primaryPlayableObj = primaryPlayableWish?.id ? WISH_BY_ID.get(primaryPlayableWish.id) ?? null : null;

  interface DoorStoryModel {
    doorId: DoorId;
    doorTitle: string;
    icon: string;
    honesty: string;
    kicker: string;
    title: string;
    summary: string;
    safeguard: string | null;
    visualVariant: string;
    played: boolean;
    isDraft: boolean;
    disabled: boolean;
    archiveHref: string | null;
    toggleLabel: string;
    toggleMode: 'toGlobal' | 'toLocal' | 'jumpDoor' | null;
    playKind: 'country' | 'heritage' | 'global';
    wishObj: WishItem | null;
    heritageEntry: HeritageIndexEntry | null;
  }

  $: doorCards = d.doors.items.map((doorItem): DoorStoryModel => {
    const dk = doorItem.id as DoorId;
    const cDom = activeCountryPack?.domains?.[dk] ?? null;
    const cMeta =
      activeCountryPack && cDom
        ? resolveCountryDomainMeta(activeCountryPack, dk, effectiveLocale, activeCountryHook)
        : null;
    const hEntry = findHeritageForCountryAndDoor(activeIso, doorItem.id);
    const hMeta = hEntry ? resolveHeritageMeta(hEntry, effectiveLocale, effectiveOverlay) : null;
    const pWish = doorItem.wishes.find((w) => 'id' in w && w.id && WISH_BY_ID.has(w.id));
    const pObj = pWish?.id ? WISH_BY_ID.get(pWish.id) ?? null : null;

    if (cDom && cMeta && activeCountryPack && !preferGlobal) {
      const cId = `country-${cDom.id}`;
      const honestyText = pickHonestyScale(cDom.honestyLabel, d);
      return {
        doorId: dk,
        doorTitle: doorItem.title,
        icon: doorItem.icon,
        honesty: honestyText,
        kicker: `${doorItem.title} · ${honestyText}`,
        title: cMeta.chipTitle,
        summary: cMeta.summary,
        safeguard: cMeta.dependencyLabel,
        visualVariant: cDom.id,
        played: Boolean(completedIds[cId]),
        isDraft: false,
        disabled: false,
        archiveHref: `${base}/countries/${activeIso.toLowerCase()}/#cultural-horizons`,
        toggleLabel: d.heritageUi.seeGlobalBtn,
        toggleMode: 'toGlobal',
        playKind: 'country',
        wishObj: pObj,
        heritageEntry: hEntry
      };
    }

    if (!cDom && hEntry && hMeta && !preferGlobal) {
      const hId = `heritage-${hEntry.id}`;
      const honestyText = pickHonestyScale(hEntry.honestyLabel, d);
      return {
        doorId: dk,
        doorTitle: doorItem.title,
        icon: doorItem.icon,
        honesty: honestyText,
        kicker: `${doorItem.title} · ${honestyText}`,
        title: hMeta.chipTitle,
        summary: hMeta.summary,
        safeguard: hMeta.dependencyLabel,
        visualVariant: hEntry.id,
        played: Boolean(completedIds[hId]),
        isDraft: false,
        disabled: loadingHeritage,
        archiveHref: `${base}/traditions/${hEntry.slug}/`,
        toggleLabel: d.heritageUi.seeGlobalBtn,
        toggleMode: 'toGlobal',
        playKind: 'heritage',
        wishObj: pObj,
        heritageEntry: hEntry
      };
    }

    const tMode =
      preferGlobal && (cDom || hEntry)
        ? ('toLocal' as const)
        : anyCountryHeritage && anyCountryHeritage.door !== doorItem.id
          ? ('jumpDoor' as const)
          : null;

    return {
      doorId: dk,
      doorTitle: doorItem.title,
      icon: doorItem.icon,
      honesty: pWish?.honesty ?? '',
      kicker: pWish?.honesty ? `${doorItem.title} · ${pWish.honesty}` : doorItem.title,
      title: pWish?.title ?? doorItem.title,
      summary: pWish?.beatSummary ?? doorItem.lead,
      safeguard: null,
      visualVariant: doorItem.id,
      played: Boolean(pObj && completedIds[pObj.id]),
      isDraft: Boolean(SHOW_DRAFT_BADGE && pObj?.status === 'draft'),
      disabled: !pObj,
      archiveHref: null,
      toggleLabel: tMode ? d.heritageUi.seeLocalBtn.replace('{country}', activeCountryLabel) : '',
      toggleMode: tMode,
      playKind: 'global',
      wishObj: pObj,
      heritageEntry: hEntry
    };
  });

  $: activeCardModel = doorCards.find((card) => card.doorId === activeDoorId) ?? doorCards[0];
  $: activeDoorIdx = Math.max(0, doorCards.findIndex((card) => card.doorId === activeCardModel.doorId));

  let featureCardEl: HTMLElement | null = null;
  const formatDoorNum = (idx: number) => String(idx + 1).padStart(2, '0');

  function selectDoorMobileJump(id: string) {
    chooseDoor(id);
    if (typeof window !== 'undefined' && window.innerWidth <= 860) {
      featureCardEl?.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
    }
  }

  function handleCardToggle(card: DoorStoryModel) {
    if (card.toggleMode === 'toGlobal') {
      preferGlobal = true;
    } else if (card.toggleMode === 'toLocal') {
      preferGlobal = false;
    } else if (card.toggleMode === 'jumpDoor' && anyCountryHeritage) {
      chooseDoor(anyCountryHeritage.door);
    }
  }

  function handleCardPlay(card: DoorStoryModel) {
    activeDoorId = card.doorId;
    if (card.playKind === 'country' && activeCountryPack) {
      launchCountryDomain(activeCountryPack, card.doorId);
    } else if (card.playKind === 'heritage' && card.heritageEntry) {
      launchHeritage(card.heritageEntry);
    } else if (card.wishObj) {
      launchWish(card.wishObj.id);
    }
  }

  function chooseDoor(id: string) {
    activeDoorId = id;
    activeWishId = null;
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

<!-- STEP 2: EDITORIAL 5-DOMAIN INDEX & BREAKTHROUGH FEATURE -->
<section id="wish-doors" class="story-section doors-section">
  <div class="section-wrap">
    <!-- Clean Editorial Header Bar -->
    <header class="qs-head-bar">
      <div class="qs-head-copy">
        <div class="qs-kicker-row">
          {#if activeIso !== 'GLOBAL'}
            <span class="persp-kicker">
              <span class="kicker-dot" aria-hidden="true"></span>
              {d.heritageUi.perspectiveBadge.replace('{country}', activeCountryLabel)}
            </span>
            <button
              type="button"
              class="persp-reset-link"
              onclick={() => syncCountryContext(findCityById('neutral'), true)}
            >
              {d.heritageUi.resetGlobalBtn}
            </button>
          {:else}
            <span class="persp-kicker">
              <span class="kicker-dot" aria-hidden="true"></span>
              {d.player.doorsBadge}
            </span>
          {/if}
        </div>

        {#if activeIso !== 'GLOBAL'}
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

      <a href={`${base}/traditions/`} class="qs-traditions-link">
        {d.heritageUi.otherTraditionsLabel.replace(/[:：]\s*$/, '')} ({traditionCount})
        <span class="arrow-flip" aria-hidden="true">&rarr;</span>
      </a>
    </header>

    {#if revealed}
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
        {:else if !showingCountryDomain && !showingHeritage && INCLUDE_DEV_BREAKTHROUGHS && domainDevItems.length > 0}
          <div class="door-dev-panel" role="tabpanel" aria-live="polite">
            <div class="dp-wishes-grid">
              {#each domainDevItems as item}
                <article class="dp-wish-card">
                  <div class="qs-meta-line">
                    <span class="qs-domain-tag">{selectedDoor.title} &middot; {pickHonestyScale(item.honestyLabel, d)}</span>
                  </div>
                  <h3 class="qs-dev-title">{pickBaseLText(item.title, effectiveLocale)}</h3>
                  <p class="qs-summary">{pickBaseLText(item.wobble.text, effectiveLocale)}</p>
                  <button type="button" class="dp-play-btn" onclick={() => launchWish(item.id)}>
                    {completedIds[item.id] ? `✓ ${d.player.playedBadge} · ` : ''}{d.player.playBtn}
                    {#if SHOW_DRAFT_BADGE && item.status === 'draft'} (DRAFT){/if}
                    <span class="arrow-flip" aria-hidden="true">&rarr;</span>
                  </button>
                </article>
              {/each}
            </div>
          </div>
        {:else}
          <!-- MOBILE (<860px) OPTION A: Immediate 5-Domain Pill Bar so all 5 domains are unmistakable -->
          <div class="mob-domain-pills" role="tablist" aria-label={d.heritageUi.domainsTablistAria}>
            {#each doorCards as card, idx}
              <button
                type="button"
                role="tab"
                aria-selected={activeDoorId === card.doorId}
                class="mob-domain-pill"
                class:is-active={activeDoorId === card.doorId}
                onclick={() => chooseDoor(card.doorId)}
              >
                <span class="mob-pill-num">{formatDoorNum(idx)}</span>
                <span>{card.doorTitle}</span>
              </button>
            {/each}
          </div>

          <!-- DESKTOP & MOBILE OPTION A SPLIT: Interactive 5-Domain Index + Featured Illustrated Card -->
          <div class="ed-split-grid">
            <div class="ed-index-col" role="tablist" aria-label={d.heritageUi.domainsTablistAria}>
              {#each doorCards as card, idx}
                <button
                  type="button"
                  role="tab"
                  aria-selected={activeDoorId === card.doorId}
                  class="ed-index-row"
                  class:is-active={activeDoorId === card.doorId}
                  onmouseenter={() => { if (typeof window === 'undefined' || window.innerWidth > 860) chooseDoor(card.doorId); }}
                  onfocus={() => chooseDoor(card.doorId)}
                  onclick={() => selectDoorMobileJump(card.doorId)}
                >
                  <span class="ed-row-medallion" aria-hidden="true">
                    {#if card.icon === 'chalkboard'}
                      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                        <rect x="3" y="4" width="18" height="13" rx="1.5" />
                        <path d="M7 9h6M7 13h9M9 17l-1.5 3M15 17l1.5 3" stroke-linecap="round" />
                      </svg>
                    {:else if card.icon === 'pocket'}
                      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                        <path d="M5 6h14v7a7 7 0 0 1-14 0V6z" />
                        <circle cx="12" cy="12" r="2.5" stroke="currentColor" />
                      </svg>
                    {:else if card.icon === 'eye'}
                      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                        <path d="M2 12s4-5.5 10-5.5S22 12 22 12s-4 5.5-10 5.5S2 12 2 12z" />
                        <circle cx="12" cy="12" r="3" />
                      </svg>
                    {:else if card.icon === 'frame'}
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

                  <img
                    src={`${base}/assets/domains/${card.doorId}.webp`}
                    alt=""
                    width="56"
                    height="34"
                    loading="lazy"
                    decoding="async"
                    class="ed-row-thumb"
                    aria-hidden="true"
                  />

                  <span class="ed-row-text">
                    <span class="ed-row-title">{card.doorTitle}</span>
                    <span class="ed-row-preview">{card.title}</span>
                  </span>

                  <span class="ed-row-num" aria-hidden="true">{formatDoorNum(idx)}</span>
                  <span class="ed-row-arrow arrow-flip" aria-hidden="true">&rarr;</span>
                </button>
              {/each}
            </div>

            <!-- Featured Domain Preview Card (Hard Offset Shadow Visual + Full Country-Personalized Content) -->
            <article class="ed-feature-card" bind:this={featureCardEl} role="tabpanel" aria-live="polite">
              <div class="ed-media-wrap">
                <div class="ed-media-frame">
                  <img
                    src={`${base}/assets/domains/${activeCardModel.doorId}.webp`}
                    alt={activeCardModel.doorTitle}
                    width="640"
                    height="360"
                    loading="lazy"
                    decoding="async"
                    class="ed-domain-img"
                  />
                  <span class="ed-media-pill">
                    {activeCardModel.doorTitle}{#if activeCardModel.honesty} &middot; {activeCardModel.honesty}{/if}
                  </span>
                  <span class="ed-count-pill">{activeDoorIdx + 1} / {doorCards.length}</span>
                </div>
              </div>

              <div class="ed-feature-copy">
                <span class="ed-feature-kicker">{activeCardModel.kicker}</span>
                <h3 class="ed-feature-title">{activeCardModel.title}</h3>
                <p class="ed-feature-summary">{activeCardModel.summary}</p>
                {#if activeCardModel.safeguard}
                  <p class="ed-feature-lens">
                    <strong>{d.heritageUi.traditionTestsLabel}</strong> {activeCardModel.safeguard}
                  </p>
                {/if}
              </div>

              <div class="ed-feature-actions">
                <button
                  type="button"
                  class="dp-play-btn"
                  disabled={activeCardModel.disabled}
                  onclick={() => handleCardPlay(activeCardModel)}
                >
                  {activeCardModel.played ? `✓ ${d.player.playedBadge} · ` : ''}{d.player.playBtn}
                  {#if activeCardModel.isDraft} (DRAFT){/if}
                  <span class="arrow-flip" aria-hidden="true">&rarr;</span>
                </button>

                {#if activeCardModel.archiveHref || activeCardModel.toggleMode}
                  <div class="qs-secondary-links">
                    {#if activeCardModel.archiveHref}
                      <a href={activeCardModel.archiveHref} class="qs-text-link">
                        {d.heritageUi.readArchiveLink} <span class="arrow-flip" aria-hidden="true">&rarr;</span>
                      </a>
                    {/if}
                    {#if activeCardModel.toggleMode}
                      <button type="button" class="qs-text-link" onclick={() => handleCardToggle(activeCardModel)}>
                        {activeCardModel.toggleLabel}
                      </button>
                    {/if}
                  </div>
                {/if}
              </div>
            </article>
          </div>
        {/if}
      </div>

      <!-- Progressive Disclosure: Only show Readiness Lights bar after 1+ completed or active playthrough -->
      {#if completedCount > 0 || activeWish !== null}
        <div id="five-lights" class="lights-inline-wrap">
          <TrailAndShadowCard compact={true} {ssrLocale} {ssrDict} />
        </div>
      {/if}
    {/if}
  </div>
</section>

<style>
  .story-section {
    contain: layout style;
    padding: clamp(1.5rem, 3vw, 2.3rem) 0;
    scroll-margin-top: 90px;
  }

  .doors-section {
    background: var(--bg-canvas);
    border-bottom: 1px solid var(--border-subtle);
    min-height: 420px;
  }

  .section-wrap {
    max-width: 1240px;
    margin: 0 auto;
    padding: 0 clamp(1rem, 3vw, 2.25rem);
  }

  /* Clean Editorial Header */
  .qs-head-bar {
    display: flex;
    flex-wrap: wrap;
    align-items: flex-end;
    justify-content: space-between;
    gap: 0.8rem 1.5rem;
    background: transparent;
    padding-bottom: 0.9rem;
    margin-bottom: 1.35rem;
    border-bottom: 1px solid var(--border-medium);
  }

  .qs-head-copy {
    flex: 1 1 460px;
    min-width: 0;
  }

  .qs-kicker-row {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 0.6rem 0.9rem;
    margin-bottom: 0.45rem;
  }

  .persp-kicker {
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

  :global([dir='rtl']) .persp-kicker {
    font-family: var(--font-family-sans);
    letter-spacing: 0;
  }

  .persp-reset-link {
    border: 0;
    background: transparent;
    padding: 0;
    color: var(--text-muted);
    font-size: 0.76rem;
    font-weight: 700;
    text-decoration: underline;
    text-underline-offset: 3px;
    cursor: pointer;
  }

  .persp-reset-link:hover {
    color: var(--accent-primary);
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

  :global([dir='rtl']) .sec-title {
    font-family: var(--font-family-sans);
    letter-spacing: 0;
  }

  .sec-sub {
    font-size: 0.96rem;
    color: var(--text-secondary);
    margin: 0;
    max-width: 60ch;
  }

  .qs-traditions-link {
    font-size: 0.84rem;
    font-weight: 700;
    color: var(--accent-primary);
    text-decoration: underline;
    text-underline-offset: 3px;
    white-space: nowrap;
    flex-shrink: 0;
  }

  .qs-traditions-link:hover {
    color: var(--accent-primary-hover);
  }

  /* Desktop 2-Column Interactive Index Split */
  .ed-split-grid {
    display: grid;
    grid-template-columns: minmax(0, 1.08fr) minmax(0, 0.92fr);
    gap: clamp(1.5rem, 3.5vw, 3rem);
    align-items: start;
  }

  .ed-index-col {
    display: flex;
    flex-direction: column;
    border-top: 1px solid var(--border-subtle);
  }

  .ed-index-row {
    display: flex;
    align-items: center;
    gap: 1rem;
    width: 100%;
    padding: 0.95rem 0.75rem;
    border: 0;
    border-bottom: 1px solid var(--border-subtle);
    background: transparent;
    text-align: start;
    cursor: pointer;
    transition: background-color 0.16s ease, transform 0.16s ease;
  }

  .ed-index-row:hover,
  .ed-index-row.is-active {
    background: var(--bg-surface-sunken);
  }

  .ed-index-row:hover .ed-row-title,
  .ed-index-row.is-active .ed-row-title {
    color: var(--accent-primary);
  }

  .ed-index-row:hover .ed-row-arrow,
  .ed-index-row.is-active .ed-row-arrow {
    transform: translateX(5px);
    color: var(--accent-primary);
  }

  :global([dir='rtl']) .ed-index-row:hover .ed-row-arrow,
  :global([dir='rtl']) .ed-index-row.is-active .ed-row-arrow {
    transform: scaleX(-1) translateX(5px);
  }

  .ed-row-medallion {
    width: 48px;
    height: 48px;
    border-radius: 50%;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    background: var(--bg-surface-elevated);
    border: 1px solid var(--border-medium);
    color: var(--text-primary);
    flex-shrink: 0;
    transition: background-color 0.16s ease, color 0.16s ease, border-color 0.16s ease;
  }

  .ed-index-row.is-active .ed-row-medallion {
    background: var(--accent-primary);
    border-color: var(--accent-primary);
    color: var(--btn-primary-text);
  }

  .ed-row-medallion svg {
    width: 20px;
    height: 20px;
  }

  .ed-row-text {
    display: flex;
    flex-direction: column;
    gap: 0.16rem;
    min-width: 0;
    flex: 1 1 auto;
  }

  .ed-row-title {
    font-family: var(--font-family-display);
    font-size: clamp(1.16rem, 1.85vw, 1.44rem);
    font-weight: 800;
    line-height: 1.25;
    letter-spacing: 0.015em;
    color: var(--text-primary);
    transition: color 0.16s ease;
  }

  :global([dir='rtl']) .ed-row-title {
    font-family: var(--font-family-sans);
  }

  .ed-row-preview {
    font-size: 0.84rem;
    line-height: 1.35;
    color: var(--text-secondary);
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }

  .ed-row-arrow {
    font-size: 1.15rem;
    font-weight: 800;
    color: var(--text-muted);
    flex-shrink: 0;
    transition: transform 0.16s ease, color 0.16s ease;
  }

  /* Right Featured Editorial Card (Hard Offset Shadow Visual + 3-Element Copy) */
  .ed-feature-card {
    display: flex;
    flex-direction: column;
    gap: 1.15rem;
    min-width: 0;
  }

  .ed-media-wrap {
    padding-inline-end: 8px;
    padding-bottom: 8px;
  }

  .ed-media-frame {
    position: relative;
    display: flex;
    align-items: center;
    justify-content: center;
    aspect-ratio: 16 / 9;
    padding: 0;
    overflow: hidden;
    background: linear-gradient(180deg, #e3f1eb 0%, #f9edd5 68%, #efe3ca 100%);
    border: 1px solid var(--border-medium);
    box-shadow: 8px 8px 0 0 var(--accent-primary);
  }

  .ed-domain-img {
    display: block;
    width: 100%;
    height: 100%;
    object-fit: cover;
    object-position: center;
  }

  .ed-row-thumb,
  .ed-row-num,
  .mob-domain-pills {
    display: none;
  }

  .ed-media-pill {
    position: absolute;
    bottom: 10px;
    inset-inline-start: 10px;
    padding: 0.22rem 0.72rem;
    border-radius: 9999px;
    background: var(--bg-glass, rgba(253, 251, 247, 0.94));
    border: 1px solid var(--border-medium);
    font-size: 0.72rem;
    font-weight: 700;
    color: var(--text-primary);
  }

  .ed-count-pill {
    position: absolute;
    top: 10px;
    inset-inline-end: 10px;
    padding: 0.2rem 0.55rem;
    border-radius: 6px;
    background: var(--accent-primary);
    color: var(--btn-primary-text, #ffffff);
    font-family: var(--font-family-mono);
    font-size: 0.72rem;
    font-weight: 800;
    letter-spacing: 0.04em;
  }

  .ed-feature-copy {
    display: flex;
    flex-direction: column;
    gap: 0.42rem;
  }

  .ed-feature-kicker {
    font-family: var(--font-family-mono);
    font-size: 0.72rem;
    font-weight: 800;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: var(--accent-primary);
  }

  :global([dir='rtl']) .ed-feature-kicker {
    font-family: var(--font-family-sans);
    letter-spacing: 0;
  }

  .ed-feature-title {
    margin: 0;
    font-family: var(--font-family-sans);
    font-size: clamp(1.25rem, 2vw, 1.52rem);
    font-weight: 800;
    line-height: 1.25;
    letter-spacing: -0.015em;
    color: var(--text-primary);
  }

  :global([dir='rtl']) .ed-feature-title {
    font-family: var(--font-family-sans);
  }

  .ed-feature-summary {
    margin: 0;
    font-size: 0.95rem;
    line-height: 1.56;
    color: var(--text-secondary);
    display: -webkit-box;
    -webkit-line-clamp: 3;
    -webkit-box-orient: vertical;
    overflow: hidden;
  }

  .ed-feature-lens {
    margin: 0.2rem 0 0;
    font-size: 0.84rem;
    line-height: 1.48;
    color: var(--text-muted);
  }

  .ed-feature-lens strong {
    color: var(--accent-primary);
    font-weight: 700;
  }

  .ed-feature-actions {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 0.75rem 1.15rem;
    padding-top: 0.25rem;
  }

  .dp-play-btn {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    gap: 0.45rem;
    border: 2px solid var(--text-primary);
    background: var(--bg-surface-elevated);
    color: var(--text-primary);
    border-radius: 8px;
    padding: 0.62rem 1.2rem;
    font-size: 0.9rem;
    font-weight: 800;
    cursor: pointer;
    min-height: 44px;
    flex-shrink: 0;
    box-shadow: 4px 4px 0 0 var(--accent-primary);
    transition: background-color 0.16s ease, color 0.16s ease, border-color 0.16s ease, transform 0.16s ease;
  }

  .dp-play-btn:hover:not(:disabled) {
    background: var(--accent-primary);
    border-color: var(--accent-primary);
    color: var(--btn-primary-text);
    transform: translate(-1px, -1px);
  }

  .dp-play-btn:disabled {
    opacity: 0.55;
    cursor: not-allowed;
  }

  .qs-secondary-links {
    display: inline-flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 0.45rem 0.95rem;
  }

  .qs-text-link {
    border: 0;
    background: transparent;
    padding: 0;
    font-size: 0.8rem;
    font-weight: 700;
    color: var(--text-secondary);
    text-decoration: underline;
    text-underline-offset: 3px;
    cursor: pointer;
  }

  .qs-text-link:hover {
    color: var(--accent-primary);
  }

  .lights-inline-wrap {
    margin-top: 1.25rem;
  }

  /* Dev grid fallback */
  .door-dev-panel {
    background: var(--bg-surface-elevated);
    border: 1px solid var(--border-medium);
    border-radius: 16px;
    overflow: hidden;
  }

  .dp-wishes-grid {
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 0.85rem;
    padding: 1.1rem;
  }

  .dp-wish-card {
    background: var(--bg-surface);
    border: 1px solid var(--border-subtle);
    border-radius: 12px;
    padding: 0.95rem;
    display: flex;
    flex-direction: column;
    gap: 0.5rem;
  }

  .qs-meta-line {
    font-size: 0.74rem;
  }

  .qs-domain-tag {
    font-family: var(--font-family-mono);
    font-weight: 800;
    text-transform: uppercase;
    letter-spacing: 0.03em;
    color: var(--accent-primary);
  }

  .qs-dev-title {
    margin: 0;
    font-size: 1.02rem;
    font-weight: 700;
    color: var(--text-primary);
  }

  .qs-summary {
    margin: 0;
    font-size: 0.88rem;
    line-height: 1.5;
    color: var(--text-secondary);
  }

  :global([dir='rtl']) .arrow-flip {
    display: inline-block;
    transform: scaleX(-1);
  }

  @media (max-width: 860px) {
    .mob-domain-pills {
      display: flex;
      flex-wrap: wrap;
      gap: 0.42rem;
      margin-bottom: 1.15rem;
    }

    .mob-domain-pill {
      display: inline-flex;
      align-items: center;
      gap: 0.35rem;
      padding: 0.42rem 0.72rem;
      min-height: 36px;
      border-radius: 8px;
      border: 1px solid var(--border-medium);
      background: var(--bg-surface-elevated);
      color: var(--text-secondary);
      font-size: 0.78rem;
      font-weight: 700;
      cursor: pointer;
      transition: background-color 0.15s ease, border-color 0.15s ease, color 0.15s ease;
    }

    .mob-domain-pill.is-active {
      background: var(--accent-primary);
      border-color: var(--accent-primary);
      color: var(--btn-primary-text, #ffffff);
      box-shadow: var(--shadow-sm);
    }

    .mob-pill-num {
      font-family: var(--font-family-mono);
      font-size: 0.68rem;
      font-weight: 800;
      opacity: 0.85;
    }

    .ed-split-grid {
      grid-template-columns: 1fr;
      gap: 1.5rem;
    }

    .ed-feature-card {
      order: 1;
    }

    .ed-index-col {
      order: 2;
      border-top: 1px solid var(--border-medium);
    }

    .ed-row-medallion {
      display: none;
    }

    .ed-row-thumb {
      display: block;
      width: 58px;
      height: 36px;
      object-fit: cover;
      border-radius: 6px;
      border: 1px solid var(--border-medium);
      flex-shrink: 0;
    }

    .ed-index-row {
      gap: 0.75rem;
      padding: 0.75rem 0.5rem;
    }

    .ed-row-title {
      font-size: 0.96rem;
    }

    .ed-row-num {
      display: inline-block;
      font-family: var(--font-family-mono);
      font-size: 0.68rem;
      font-weight: 800;
      color: var(--text-muted);
      flex-shrink: 0;
    }

    .ed-feature-summary {
      display: block;
      -webkit-line-clamp: unset;
      overflow: visible;
    }

    .ed-media-wrap {
      padding-inline-end: 5px;
      padding-bottom: 5px;
    }

    .ed-media-frame {
      box-shadow: 5px 5px 0 0 var(--accent-primary);
    }

    .ed-feature-actions .dp-play-btn {
      width: 100%;
    }

    .dp-wishes-grid {
      grid-template-columns: 1fr;
    }
  }

  @media (max-width: 768px) {
    .story-section {
      padding-top: 2.35rem;
      padding-bottom: 3rem;
    }
  }
</style>
