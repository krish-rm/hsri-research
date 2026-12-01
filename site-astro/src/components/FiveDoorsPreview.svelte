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

  $: primaryPlayableWish = selectedDoor.wishes.find((w) => 'id' in w && w.id && WISH_BY_ID.has(w.id));
  $: primaryPlayableObj = primaryPlayableWish?.id ? WISH_BY_ID.get(primaryPlayableWish.id) ?? null : null;

  $: activeStoryCard = (() => {
    if (showingCountryDomain && activeCountryPack && activeCountryDomain && activeCountryDomainMeta) {
      const cId = `country-${activeCountryDomain.id}`;
      return {
        tagLeft: `${selectedDoor.title} · ${pickHonestyScale(activeCountryDomain.honestyLabel, d)}`,
        tagRight: activeCountryDomainMeta.traditionLabel,
        title: activeCountryDomainMeta.chipTitle,
        summary: activeCountryDomainMeta.summary,
        safeguard: activeCountryDomainMeta.dependencyLabel,
        played: Boolean(completedIds[cId]),
        isDraft: false,
        disabled: false,
        archiveHref: `${base}/countries/${activeIso.toLowerCase()}/#cultural-horizons`,
        toggleLabel: d.heritageUi.seeGlobalBtn,
        toggleMode: 'toGlobal' as const,
        playKind: 'country' as const
      };
    }

    if (showingHeritage && doorHeritage && doorHeritageMeta) {
      const hId = `heritage-${doorHeritage.id}`;
      return {
        tagLeft: `${selectedDoor.title} · ${pickHonestyScale(doorHeritage.honestyLabel, d)}`,
        tagRight: doorHeritageMeta.traditionLabel,
        title: doorHeritageMeta.chipTitle,
        summary: doorHeritageMeta.summary,
        safeguard: doorHeritageMeta.dependencyLabel,
        played: Boolean(completedIds[hId]),
        isDraft: false,
        disabled: loadingHeritage,
        archiveHref: `${base}/traditions/${doorHeritage.slug}/`,
        toggleLabel: d.heritageUi.seeGlobalBtn,
        toggleMode: 'toGlobal' as const,
        playKind: 'heritage' as const
      };
    }

    const toggleMode =
      preferGlobal && (activeCountryDomain || doorHeritage)
        ? ('toLocal' as const)
        : anyCountryHeritage && anyCountryHeritage.door !== selectedDoor.id
          ? ('jumpDoor' as const)
          : null;
    const toggleLabel = toggleMode
      ? d.heritageUi.seeLocalBtn.replace('{country}', activeCountryLabel)
      : '';

    return {
      tagLeft: `${selectedDoor.title} · ${primaryPlayableWish?.honesty ?? ''}`,
      tagRight: '',
      title: primaryPlayableWish?.title ?? selectedDoor.title,
      summary: primaryPlayableWish?.beatSummary ?? selectedDoor.lead,
      safeguard: null as string | null,
      played: Boolean(primaryPlayableObj && completedIds[primaryPlayableObj.id]),
      isDraft: Boolean(SHOW_DRAFT_BADGE && primaryPlayableObj?.status === 'draft'),
      disabled: !primaryPlayableObj,
      archiveHref: null as string | null,
      toggleLabel,
      toggleMode,
      playKind: 'global' as const
    };
  })();

  function handleStoryToggle() {
    if (activeStoryCard.toggleMode === 'toGlobal') {
      preferGlobal = true;
    } else if (activeStoryCard.toggleMode === 'toLocal') {
      preferGlobal = false;
    } else if (activeStoryCard.toggleMode === 'jumpDoor' && anyCountryHeritage) {
      chooseDoor(anyCountryHeritage.door);
    }
  }

  function handleStoryPlay() {
    if (activeStoryCard.playKind === 'country' && activeCountryPack) {
      launchCountryDomain(activeCountryPack, activeDoorKey);
    } else if (activeStoryCard.playKind === 'heritage' && doorHeritage) {
      launchHeritage(doorHeritage);
    } else if (primaryPlayableObj) {
      launchWish(primaryPlayableObj.id);
    }
  }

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

<!-- STEP 2: QUIET STORY BREAKTHROUGH EXPLORER -->
<section id="wish-doors" class="story-section doors-section">
  <div class="section-wrap">
    <!-- Calm Section Header + World Traditions Link -->
    <header class="qs-head-bar">
      <div class="qs-head-copy">
        <div class="qs-kicker-row">
          {#if activeIso !== 'GLOBAL'}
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
          {:else}
            <span class="persp-pill">{d.doors.doorsBadge}</span>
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
      <!-- Clean 5 Domain Selector Pills -->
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
                  <circle cx="12" cy="12" r="2.5" stroke="currentColor" />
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
          </button>
        {/each}
      </div>

      <!-- Active Stage: Quiet Story Card OR Interactive 4-Beat Player -->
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
          <div class="door-preview-panel" role="tabpanel" aria-live="polite">
            <div class="dp-wishes-grid">
              {#each domainDevItems as item}
                <article class="dp-wish-card">
                  <div class="qs-meta-line">
                    <span class="qs-domain-tag">{selectedDoor.title} &middot; {pickHonestyScale(item.honestyLabel, d)}</span>
                  </div>
                  <h4 class="qs-dev-title">{pickBaseLText(item.title, effectiveLocale)}</h4>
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
          {@const visualVariant = showingCountryDomain && activeCountryDomain
            ? activeCountryDomain.id
            : showingHeritage && doorHeritage
              ? doorHeritage.id
              : selectedDoor.id}
          <div class="door-preview-panel" role="tabpanel" aria-live="polite">
            <div class="visual-stage-grid">
              <!-- Left Visual Panel + Quiet 3-Beat Flow Strip -->
              <div class="vs-art-col">
                <div class="vs-art-canvas">
                  <ConceptVisualSvg variant={visualVariant} door={selectedDoor.id} />
                </div>
                <div class="qs-flow-bar" aria-hidden="true">
                  <span>{d.heritageUi.flowWonder}</span>
                  <span class="flow-sep arrow-flip">&rarr;</span>
                  <span class="flow-warn">{d.heritageUi.flowWobble}</span>
                  <span class="flow-sep arrow-flip">&rarr;</span>
                  <span class="flow-catch">
                    {d.heritageUi.flowCatch.replace('{country}', activeIso === 'GLOBAL' ? 'HSRI' : activeCountryLabel)}
                  </span>
                </div>
              </div>

              <!-- Right Clean Story Copy: Tag -> Title -> Summary/Safeguard -> Actions -->
              <div class="vs-copy-col">
                <div class="qs-copy-body">
                  <div class="qs-meta-line">
                    <span class="qs-domain-tag">{activeStoryCard.tagLeft}</span>
                    {#if activeStoryCard.tagRight}
                      <span class="qs-tradition-note">{activeStoryCard.tagRight}</span>
                    {/if}
                  </div>

                  <h3 class="qs-headline">{activeStoryCard.title}</h3>
                  <p class="qs-summary">{activeStoryCard.summary}</p>

                  {#if activeStoryCard.safeguard}
                    <div class="qs-safeguard-box">
                      <strong>{d.heritageUi.traditionTestsLabel}</strong>
                      <span>{activeStoryCard.safeguard}</span>
                    </div>
                  {/if}
                </div>

                <div class="qs-actions-row">
                  <button
                    type="button"
                    class="dp-play-btn"
                    disabled={activeStoryCard.disabled}
                    onclick={handleStoryPlay}
                  >
                    {activeStoryCard.played ? `✓ ${d.player.playedBadge} · ` : ''}{d.player.playBtn}
                    {#if activeStoryCard.isDraft} (DRAFT){/if}
                    <span class="arrow-flip" aria-hidden="true">&rarr;</span>
                  </button>

                  {#if activeStoryCard.archiveHref || activeStoryCard.toggleMode}
                    <div class="qs-secondary-links">
                      {#if activeStoryCard.archiveHref}
                        <a href={activeStoryCard.archiveHref} class="qs-text-link">
                          {d.heritageUi.readArchiveLink} <span class="arrow-flip" aria-hidden="true">&rarr;</span>
                        </a>
                      {/if}
                      {#if activeStoryCard.toggleMode}
                        <button type="button" class="qs-text-link" onclick={handleStoryToggle}>
                          {activeStoryCard.toggleLabel}
                        </button>
                      {/if}
                    </div>
                  {/if}
                </div>
              </div>
            </div>
          </div>
        {/if}
      </div>

      <!-- Quiet Collapsed Checks Strip (Expands smoothly once first story finishes) -->
      <div id="five-lights" class="lights-inline-wrap">
        <TrailAndShadowCard compact={true} {ssrLocale} {ssrDict} />
      </div>
    {/if}
  </div>
</section>

<style>
  .story-section {
    contain: layout style;
    padding: clamp(1.5rem, 3.2vw, 2.5rem) 0;
    scroll-margin-top: 90px;
  }

  .doors-section {
    background: var(--bg-canvas);
    border-bottom: 1px solid var(--border-subtle);
    min-height: 410px;
  }

  .section-wrap {
    max-width: 1240px;
    margin: 0 auto;
    padding: 0 clamp(1rem, 3vw, 2.25rem);
  }

  /* Calm Header Row */
  .qs-head-bar {
    display: flex;
    flex-wrap: wrap;
    align-items: flex-end;
    justify-content: space-between;
    gap: 0.9rem 1.5rem;
    padding-bottom: 1rem;
    margin-bottom: 1rem;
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
    gap: 0.45rem;
    margin-bottom: 0.5rem;
  }

  .persp-pill {
    font-family: var(--font-family-mono);
    font-size: 0.7rem;
    font-weight: 800;
    letter-spacing: 0.05em;
    text-transform: uppercase;
    padding: 0.2rem 0.65rem;
    border-radius: 9999px;
    background: var(--threat-sovereign-bg);
    color: var(--accent-primary);
    border: 1px solid var(--threat-sovereign-border);
  }

  :global([dir='rtl']) .persp-pill {
    font-family: var(--font-family-sans);
    letter-spacing: 0;
  }

  .persp-reset-btn {
    border: 1px solid var(--border-medium);
    background: var(--bg-surface-elevated);
    color: var(--text-secondary);
    border-radius: 9999px;
    padding: 0.18rem 0.62rem;
    font-size: 0.72rem;
    font-weight: 700;
    cursor: pointer;
    min-height: 26px;
  }

  .persp-reset-btn:hover {
    border-color: var(--accent-primary);
    color: var(--accent-primary);
  }

  .sec-title {
    font-family: var(--font-family-display);
    font-size: clamp(1.45rem, 2.8vw, 2rem);
    font-weight: 800;
    color: var(--text-primary);
    margin: 0 0 0.35rem;
    line-height: 1.24;
    letter-spacing: -0.01em;
  }

  :global([dir='rtl']) .sec-title {
    font-family: var(--font-family-sans);
    letter-spacing: 0;
  }

  .sec-sub {
    font-size: 0.94rem;
    color: var(--text-secondary);
    margin: 0;
    max-width: 60ch;
  }

  .qs-traditions-link {
    font-size: 0.8rem;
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

  /* 5 Clean Domain Pills */
  .doors-tabs {
    display: flex;
    flex-wrap: wrap;
    justify-content: flex-start;
    gap: 0.45rem;
    margin-bottom: 0.95rem;
  }

  .door-tab {
    display: inline-flex;
    align-items: center;
    gap: 0.42rem;
    min-height: 40px;
    padding: 0.42rem 0.9rem;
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

  .door-icon {
    width: 17px;
    height: 17px;
    display: inline-flex;
    flex-shrink: 0;
  }

  .door-icon svg {
    width: 100%;
    height: 100%;
  }

  /* Quiet Story Card */
  .door-preview-panel {
    background: var(--bg-surface-elevated);
    border: 1.5px solid var(--border-medium);
    border-radius: 16px;
    overflow: hidden;
    box-shadow: var(--shadow-sm);
  }

  .visual-stage-grid {
    display: grid;
    grid-template-columns: minmax(0, 0.78fr) minmax(0, 1.22fr);
    align-items: stretch;
  }

  .vs-art-col {
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    background: var(--bg-surface);
    border-inline-end: 1px solid var(--border-subtle);
  }

  .vs-art-canvas {
    flex: 1 1 auto;
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 1.1rem 1rem;
  }

  .qs-flow-bar {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: center;
    gap: 0.3rem 0.45rem;
    padding: 0.58rem 0.85rem;
    border-top: 1px solid var(--border-subtle);
    background: var(--bg-surface-elevated);
    font-size: 0.74rem;
    font-weight: 700;
    color: var(--text-secondary);
  }

  .flow-sep {
    color: var(--text-muted);
  }

  .flow-warn {
    color: var(--threat-warning);
  }

  .flow-catch {
    color: var(--accent-primary);
  }

  .vs-copy-col {
    min-width: 0;
    padding: 1.25rem 1.45rem;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    gap: 1.05rem;
  }

  .qs-copy-body {
    display: flex;
    flex-direction: column;
    gap: 0.55rem;
  }

  .qs-meta-line {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 0.35rem 0.75rem;
    font-size: 0.74rem;
  }

  .qs-domain-tag {
    font-family: var(--font-family-mono);
    font-weight: 800;
    text-transform: uppercase;
    letter-spacing: 0.03em;
    color: var(--accent-primary);
  }

  :global([dir='rtl']) .qs-domain-tag {
    font-family: var(--font-family-sans);
    letter-spacing: 0;
  }

  .qs-tradition-note {
    font-size: 0.75rem;
    font-weight: 600;
    color: var(--text-muted);
  }

  .qs-headline {
    margin: 0;
    font-family: var(--font-family-display);
    font-size: clamp(1.18rem, 2vw, 1.45rem);
    font-weight: 700;
    line-height: 1.28;
    color: var(--text-primary);
  }

  :global([dir='rtl']) .qs-headline {
    font-family: var(--font-family-sans);
  }

  .qs-summary {
    margin: 0;
    font-size: 0.92rem;
    line-height: 1.56;
    color: var(--text-secondary);
  }

  .qs-safeguard-box {
    margin-top: 0.2rem;
    padding: 0.65rem 0.85rem;
    border-radius: 10px;
    background: var(--bg-surface);
    border: 1px solid var(--border-subtle);
    border-inline-start: 4px solid var(--accent-primary);
    font-size: 0.82rem;
    line-height: 1.48;
    color: var(--text-primary);
  }

  .qs-safeguard-box strong {
    color: var(--accent-primary);
    margin-inline-end: 0.3rem;
  }

  .qs-actions-row {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 0.7rem 1rem;
    padding-top: 0.85rem;
    border-top: 1px solid var(--border-subtle);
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
    font-size: 0.78rem;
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
    margin-top: 0.9rem;
  }

  /* Dev grid fallback */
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

  .qs-dev-title {
    margin: 0;
    font-size: 1.02rem;
    font-weight: 700;
    color: var(--text-primary);
  }

  :global([dir='rtl']) .arrow-flip {
    display: inline-block;
    transform: scaleX(-1);
  }

  @media (max-width: 820px) {
    .visual-stage-grid {
      grid-template-columns: 1fr;
    }

    .vs-art-col {
      border-inline-end: 0;
      border-bottom: 1px solid var(--border-subtle);
    }

    .vs-art-canvas :global(.concept-visual-svg) {
      max-width: 240px;
    }
  }

  @media (max-width: 640px) {
    .doors-section {
      min-height: 450px;
    }

    .qs-head-bar {
      align-items: flex-start;
    }

    .doors-tabs {
      flex-wrap: nowrap;
      overflow-x: auto;
      padding-bottom: 0.35rem;
      -webkit-overflow-scrolling: touch;
      scrollbar-width: none;
    }

    .doors-tabs::-webkit-scrollbar {
      display: none;
    }

    .door-tab {
      flex: 0 0 auto;
      justify-content: center;
      font-size: 0.8rem;
      padding: 0.44rem 0.82rem;
      white-space: nowrap;
    }

    .vs-copy-col {
      padding: 1rem;
    }

    .dp-play-btn {
      width: 100%;
    }

    .dp-wishes-grid {
      grid-template-columns: 1fr;
    }
  }
</style>
