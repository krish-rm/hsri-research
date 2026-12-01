<script lang="ts">
  import { onMount } from 'svelte';
  import { activeLocale, dict, initLocale, localeReady, resolveViewDict, setLocale, SUPPORTED_LOCALES, getLocaleMeta, type LocaleKey } from '../i18n/store';
  import type { TranslationDict } from '../i18n/en';
  import { trackEvent } from '../lib/privacyStorage';

  export let currentPath = '';
  export let showStatsBar = true;
  export let ssrLocale: LocaleKey = 'en';
  export let ssrDict: Partial<TranslationDict> | undefined = undefined;

  $: d = resolveViewDict($dict, $localeReady, ssrLocale, ssrDict);
  $: effectiveLocale = (!$localeReady && ssrLocale !== 'en' ? ssrLocale : $activeLocale) as LocaleKey;

  // ── Types ──────────────────────────────────────────────────────────
  type NavChild = { name: string; href: string; desc: string; external?: boolean };
  type NavGroup = { name: string; href?: string; live?: boolean; badge?: string; children?: NavChild[] };
  type PrimaryItem = { name: string; href: string; badge?: string; live?: boolean };

  // ── Config — Localized reactively via d.headerUi ───────────────
  $: primaryNav = [
    { name: d.headerUi.nav.sandbox || 'Sandbox', href: '/sandbox/', badge: d.headerUi.nav.sandboxBadge || 'SIMULATOR' },
    { name: d.headerUi.nav.countries || 'Country Index', href: '/countries/' },
    { name: d.headerUi.nav.seismograph || 'Seismograph', href: '/seismograph/', live: true },
    { name: d.headerUi.nav.scenarios || 'Scenario Atlas', href: '/scenarios/' },
    { name: d.headerUi.nav.monograph || 'Monograph', href: '/monograph/', badge: d.headerUi.nav.monographBadge || 'TREATISE' },
  ] as PrimaryItem[];

  $: utilityGroup = {
    name: d.headerUi.nav.scienceGroup,
    children: [
      { name: d.headerUi.utility.methodology, href: '/methodology/', desc: d.headerUi.utility.methodologyDesc },
      { name: d.headerUi.utility.data, href: '/data/', desc: d.headerUi.utility.dataDesc },
      { name: d.headerUi.utility.researchLogs, href: '/research-updates/', desc: d.headerUi.utility.researchLogsDesc },
      { name: 'DOI 10.5281/zenodo.23441742', href: 'https://doi.org/10.5281/zenodo.23441742', desc: d.headerUi.utility.doiDesc, external: true },
    ],
  } as NavGroup;

  $: currentLocaleMeta = getLocaleMeta(effectiveLocale);

  const base = (import.meta.env.BASE_URL || '/').replace(/\/$/, '');
  const withBase = (href: string) => {
    if (href.startsWith('http')) return href;
    if (!base) return href;
    return href.startsWith('/') ? `${base}${href}` : `${base}/${href}`;
  };

  // ── State ─────────────────────────────────────────────────────────
  let isMenuOpen = false;
  let isUtilityOpen = false;
  let isUtilityMobileOpen = false;
  let isLangOpen = false;
  let isScrolled = false;
  let currentTheme: 'dark' | 'light' = 'light';

  let utilityTriggerEl: HTMLButtonElement | null = null;
  let utilityMenuEl: HTMLDivElement | null = null;
  let langTriggerEl: HTMLButtonElement | null = null;
  let langMenuEl: HTMLDivElement | null = null;

  function toggleMenu(e?: Event) {
    if (e) { e.preventDefault(); e.stopPropagation(); }
    isMenuOpen = !isMenuOpen;
    if (!isMenuOpen) isUtilityMobileOpen = false;
    if (isMenuOpen) isLangOpen = false;
  }
  function closeMenu() { isMenuOpen = false; isUtilityMobileOpen = false; }
  function toggleUtility() { isUtilityOpen = !isUtilityOpen; if (isUtilityOpen) isLangOpen = false; }
  function closeUtility() { isUtilityOpen = false; }
  function toggleLangMenu() { isLangOpen = !isLangOpen; if (isLangOpen) isUtilityOpen = false; }
  function closeLangMenu() { isLangOpen = false; }

  function chooseLocale(loc: LocaleKey) {
    setLocale(loc);
    trackEvent('locale_switched', { locale: loc });
    isLangOpen = false;
    if (typeof window !== 'undefined') {
      window.dispatchEvent(new Event('hr:hydrate'));
    }
  }

  // ── Theme ─────────────────────────────────────────────────────────
  function initTheme() {
    if (typeof window === 'undefined') return;
    const saved = localStorage.getItem('hsri-theme') as 'dark' | 'light' | null;
    currentTheme = saved === 'dark' ? 'dark' : 'light';
    if (document.documentElement.getAttribute('data-theme') !== currentTheme) {
      document.documentElement.setAttribute('data-theme', currentTheme);
    }
  }
  function toggleTheme() {
    currentTheme = currentTheme === 'dark' ? 'light' : 'dark';
    if (typeof window !== 'undefined') {
      document.documentElement.setAttribute('data-theme', currentTheme);
      localStorage.setItem('hsri-theme', currentTheme);
    }
  }

  // ── Active matching ───────────────────────────────────────────────
  function isActive(href: string): boolean {
    if (!currentPath) return false;
    const p = currentPath.replace(/\/$/, '') || '/';
    const h = href.replace(/\/$/, '') || '/';
    const fullH = withBase(href).replace(/\/$/, '') || '/';
    if (h === '/' || h === base || fullH === '/') {
      return p === '/' || p === base || p === '';
    }
    return p === h || p === fullH || p.startsWith(h + '/') || p.startsWith(fullH + '/');
  }
  function isGroupActive(children?: NavChild[]): boolean {
    if (!children) return false;
    return children.some(c => !c.external && isActive(c.href));
  }

  // ── A11y: click outside + Escape + focus management ──────────────
  function onWindowClick(e: MouseEvent) {
    const t = e.target as Node;
    if (isUtilityOpen && !utilityTriggerEl?.contains(t) && !utilityMenuEl?.contains(t)) {
      closeUtility();
    }
    if (isLangOpen && !langTriggerEl?.contains(t) && !langMenuEl?.contains(t)) {
      closeLangMenu();
    }
  }
  function onKeydown(e: KeyboardEvent) {
    if (e.key === 'Escape') {
      if (isUtilityOpen) { closeUtility(); utilityTriggerEl?.focus(); }
      if (isLangOpen) { closeLangMenu(); langTriggerEl?.focus(); }
      if (isMenuOpen) closeMenu();
    }
  }

  onMount(() => {
    initTheme();
    initLocale();
    if (typeof window !== 'undefined') {
      if (!currentPath) {
        currentPath = window.location.pathname;
      }
      const onScroll = () => { isScrolled = window.scrollY > 20; };
      window.addEventListener('scroll', onScroll, { passive: true });
      onScroll();
      return () => window.removeEventListener('scroll', onScroll);
    }
  });
</script>

<svelte:window on:click={onWindowClick} on:keydown={onKeydown} />

<header class="hsri-header">
  <div class="header-outer-container">
    <div class="header-content">
      <!-- Brand — sole Home affordance -->
      <a href={withBase('/')} class="header-brand" aria-label={d.headerUi.homeAria}>
        <svg class="logo" width="38" height="38" viewBox="0 0 40 40" fill="none" aria-hidden="true">
          <circle cx="20" cy="20" r="19" stroke="var(--primary-color)" stroke-width="2"/>
          <path d="M20 5 L15 15 L5 20 L15 25 L20 35 L25 25 L35 20 L25 15 Z" fill="var(--primary-color)" opacity="0.8"/>
          <circle cx="20" cy="20" r="8" fill="var(--bg-canvas, #fbf7ee)"/>
        </svg>
        <div class="brand-text">
          <h1 class="site-title">HSRI</h1>
          <p class="site-tagline">{d.headerUi.tagline}</p>
        </div>
      </a>

      <!-- Desktop Primary Nav — 3 pillars -->
      <nav class="main-nav" aria-label={d.headerUi.primaryNavAria}>
        <ul class="nav-list">
          {#each primaryNav as item}
            <li class="nav-item">
              <a
                href={withBase(item.href)}
                class="nav-link"
                class:active={isActive(item.href)}
                class:live-link={item.live}
                aria-current={isActive(item.href) ? 'page' : undefined}
              >
                {#if item.live}<span class="live-dot" aria-hidden="true"></span>{/if}
                {item.name}
                {#if item.live}<span class="live-label">{d.headerUi.nav.liveBadge}</span>{/if}
                {#if item.badge}<span class="nav-badge">{item.badge}</span>{/if}
              </a>
            </li>
          {/each}

          <!-- Utility dropdown — desktop -->
          <li class="nav-item utility-item">
            <button
              bind:this={utilityTriggerEl}
              type="button"
              class="nav-link utility-trigger"
              class:active={isGroupActive(utilityGroup.children) || isUtilityOpen}
              aria-haspopup="true"
              aria-expanded={isUtilityOpen}
              aria-controls="utility-menu"
              on:click={toggleUtility}
            >
              {utilityGroup.name}
              <span class="chevron" class:open={isUtilityOpen} aria-hidden="true">▾</span>
            </button>

            {#if isUtilityOpen}
              <div
                bind:this={utilityMenuEl}
                id="utility-menu"
                class="utility-menu"
                role="menu"
              >
                {#each utilityGroup.children ?? [] as child}
                  <a
                    href={withBase(child.href)}
                    class="utility-link"
                    class:active={isActive(child.href)}
                    role="menuitem"
                    target={child.external ? '_blank' : undefined}
                    rel={child.external ? 'noopener noreferrer' : undefined}
                    on:click={closeUtility}
                  >
                    <span class="utility-name">
                      {child.name}
                      {#if child.external}<span aria-hidden="true" class="ext">↗</span>{/if}
                    </span>
                    <span class="utility-desc">{child.desc}</span>
                  </a>
                {/each}
              </div>
            {/if}
          </li>
        </ul>

        <!-- Divider + Language + Theme -->
        <span class="nav-divider" aria-hidden="true"></span>

        <div class="lang-item">
          <button
            bind:this={langTriggerEl}
            type="button"
            class="lang-trigger-btn"
            class:active={isLangOpen}
            aria-haspopup="listbox"
            aria-expanded={isLangOpen}
            aria-controls="header-lang-menu"
            aria-label={d.headerUi.langSwitcherAria}
            title={d.headerUi.langMenuLabel}
            on:click={toggleLangMenu}
          >
            <svg class="lang-globe-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
              <circle cx="12" cy="12" r="10"/>
              <path d="M2 12h20"/>
              <path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"/>
            </svg>
            <span class="lang-short">{currentLocaleMeta.short}</span>
            <span class="chevron" class:open={isLangOpen} aria-hidden="true">▾</span>
          </button>

          {#if isLangOpen}
            <div
              bind:this={langMenuEl}
              id="header-lang-menu"
              class="lang-menu"
              role="listbox"
              aria-label={d.headerUi.langSwitcherAria}
            >
              {#each SUPPORTED_LOCALES as locOpt}
                <button
                  type="button"
                  class="lang-option"
                  class:active={effectiveLocale === locOpt.code}
                  role="option"
                  aria-selected={effectiveLocale === locOpt.code}
                  on:click={() => chooseLocale(locOpt.code)}
                >
                  <span class="lang-opt-native">{locOpt.label}</span>
                  <span class="lang-opt-meta">{locOpt.englishName}</span>
                </button>
              {/each}
            </div>
          {/if}
        </div>

        <button type="button" class="theme-toggle-btn" on:click={toggleTheme}
          aria-label={currentTheme === 'dark' ? d.headerUi.themeLightAria : d.headerUi.themeDarkAria}
          title={currentTheme === 'dark' ? d.headerUi.themeLightAria : d.headerUi.themeDarkAria}>
          {#if currentTheme === 'dark'}
            <!-- Light bulb icon (switch to cream) -->
            <svg class="theme-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
              <path d="M15 14c.2-1 .7-1.7 1.5-2.5 1-.9 1.5-2.2 1.5-3.5A6 6 0 0 0 6 8c0 1.3.5 2.6 1.5 3.5.8.8 1.3 1.5 1.5 2.5"/>
              <path d="M9 18h6"/>
              <path d="M10 22h4"/>
            </svg>
          {:else}
            <!-- Crescent moon icon (switch to dark) -->
            <svg class="theme-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
              <path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"/>
            </svg>
          {/if}
        </button>

        <!-- Hamburger — only <768px -->
        <button type="button" class="mobile-menu-button" on:click={toggleMenu}
          aria-label={isMenuOpen ? d.headerUi.menuCloseAria : d.headerUi.menuOpenAria} aria-expanded={isMenuOpen}>
          {#if isMenuOpen}
            <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
              <line x1="18" y1="6" x2="6" y2="18"/>
              <line x1="6" y1="6" x2="18" y2="18"/>
            </svg>
          {:else}
            <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
              <line x1="3" y1="12" x2="21" y2="12"/>
              <line x1="3" y1="6" x2="21" y2="6"/>
              <line x1="3" y1="18" x2="21" y2="18"/>
            </svg>
          {/if}
        </button>
      </nav>
    </div>

    <!-- Stats bar — research pages desktop only, hides on scroll -->
    {#if showStatsBar}
      <div class="stats-bar" class:hidden-on-scroll={isScrolled}>
        <div class="stats-container">
          <div class="stat-item"><span class="stat-label">Benchmark Scope</span><span class="stat-value">39 <small>Nations</small></span></div>
          <div class="stat-item"><span class="stat-label">Benchmark Mean</span><span class="stat-value">53.8 <small>/ 100</small></span></div>
          <div class="stat-item" title="Share of retained indicators observed across 39 benchmark countries (640 of 663 cells)"><span class="stat-label">Data Completeness</span><span class="stat-value">96.5% <small>Retained indicators · 39 countries</small></span></div>
          <div class="stat-item"><span class="stat-label">Index Status</span><span class="stat-value" style="display:flex;align-items:center;gap:6px;"><span class="status-dot"></span><span style="font-size:0.85rem;color:#92400e;">Preview Release</span></span></div>
        </div>
      </div>
    {/if}
  </div>

  <!-- Mobile Drawer -->
  {#if isMenuOpen}
    <div class="mobile-menu" role="dialog" aria-modal="true" aria-label={d.headerUi.primaryNavAria}>
      <ul class="mobile-nav-list">
        {#each primaryNav as item}
          <li class="mobile-nav-item">
            <a href={withBase(item.href)} class="mobile-nav-link" class:active={isActive(item.href)} on:click={closeMenu}>
              {#if item.live}<span class="live-dot" aria-hidden="true"></span>{/if}
              {item.name}
              {#if item.live}<span class="live-label">{d.headerUi.nav.liveBadge}</span>{/if}
              {#if item.badge}<span class="nav-badge">{item.badge}</span>{/if}
            </a>
          </li>
        {/each}

        <!-- Mobile accordion for Science & Data -->
        <li class="mobile-nav-item mobile-accordion">
          <button type="button" class="mobile-accordion-trigger" on:click={() => (isUtilityMobileOpen = !isUtilityMobileOpen)} aria-expanded={isUtilityMobileOpen}>
            <span>{utilityGroup.name}</span>
            <span class="chevron" class:open={isUtilityMobileOpen} aria-hidden="true">▾</span>
          </button>
          {#if isUtilityMobileOpen}
            <ul class="mobile-sub-list">
              {#each utilityGroup.children ?? [] as child}
                <li>
                  <a href={withBase(child.href)} class="mobile-sub-link" class:active={isActive(child.href)} target={child.external ? '_blank' : undefined} rel={child.external ? 'noopener noreferrer' : undefined} on:click={closeMenu}>
                    <span>{child.name}</span><span class="sub-desc">{child.desc}</span>
                  </a>
                </li>
              {/each}
            </ul>
          {/if}
        </li>

        <!-- Mobile language switcher -->
        <li class="mobile-nav-item mobile-lang-item">
          <p class="mobile-lang-heading">{d.headerUi.langMenuLabel}</p>
          <div class="mobile-lang-grid" role="group" aria-label={d.headerUi.langSwitcherAria}>
            {#each SUPPORTED_LOCALES as locOpt}
              <button
                type="button"
                class="mobile-lang-pill"
                class:active={effectiveLocale === locOpt.code}
                aria-pressed={effectiveLocale === locOpt.code}
                on:click={() => { chooseLocale(locOpt.code); closeMenu(); }}
              >
                {locOpt.label}
              </button>
            {/each}
          </div>
        </li>

      </ul>
    </div>
  {/if}
</header>

<style>
  /* ── Header shell ── */
  .hsri-header{
    background-color: var(--bg-glass, rgba(251, 247, 238, 0.92));
    backdrop-filter: blur(10px);
    -webkit-backdrop-filter: blur(10px);
    border-bottom: 1px solid var(--border-subtle, rgba(226, 232, 240, 0.15));
    position: sticky; top: 0; z-index: 1000;
    box-shadow: none; width: 100%;
    transition: background-color 0.25s ease, border-color 0.25s ease;
  }
  .header-outer-container{ width: 100%; max-width: 100%; padding: 0 1.5rem; box-sizing: border-box; }
  .header-content{ display: flex; justify-content: flex-start; align-items: center; gap: clamp(1rem, 2vw, 2.5rem); padding: 0.52rem 0; width: 100%; box-sizing: border-box; }
  .header-brand{ display: flex; align-items: center; gap: 0.65rem; flex-shrink: 0; text-decoration: none; color: inherit; }
  .logo{ flex-shrink: 0; }
  .brand-text{ display: flex; flex-direction: column; }
  .site-title {
    margin: 0;
    font-family: var(--font-family-display, 'Boldonse', sans-serif);
    font-size: 1.55rem;
    font-weight: 700;
    color: var(--primary-color);
    line-height: 1.1;
    letter-spacing: 0.04em;
  }
  .site-tagline{ margin: 0; font-size: 0.72rem; color: var(--text-secondary); white-space: nowrap; line-height: 1.2; }

  /* ── Primary nav ── */
  .main-nav{ display: flex; align-items: center; flex: 1; justify-content: flex-start; min-width: 0; }
  .nav-list{ display: flex; align-items: center; gap: clamp(0.35rem, 0.85vw, 1.1rem); margin: 0; padding: 0; list-style: none; white-space: nowrap; }
  .nav-item{ flex-shrink: 0; position: relative; }
  .utility-item{ position: relative; }

  .nav-link {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    padding: 0.38rem 0.75rem;
    border-radius: 6px;
    color: var(--text-secondary);
    text-decoration: none;
    font-family: var(--font-family-display, 'Boldonse', sans-serif);
    font-weight: 600;
    font-size: clamp(0.92rem, 1.0vw, 1.02rem);
    letter-spacing: 0.03em;
    white-space: nowrap;
    transition: all 0.15s ease;
    border: 1px solid transparent;
    background: transparent;
    cursor: pointer;
  }
  .nav-link:hover{ color: var(--text-primary); background-color: var(--bg-surface-elevated); }
  .nav-link.active{ color: var(--accent-primary); font-weight: 700; background-color: var(--accent-primary-glow); }
  .nav-link::after{
    content: ''; position: absolute; bottom: -2px; left: 0.55rem; right: 0.55rem; height: 2.5px;
    background-color: var(--primary-color); border-radius: 2px; transform: scaleX(0); transition: transform 0.2s ease;
  }
  .nav-link:hover::after{ transform: scaleX(0.7); }
  .nav-link.active::after{ transform: scaleX(1); background-color: var(--primary-color); }

  /* Live dot */
  .live-dot{ width: 6px; height: 6px; border-radius: 50%; background: #ef4444; display: inline-block; flex-shrink: 0;
    animation: pulseDot 2s infinite; }
  @keyframes pulseDot{
    0%{ transform: scale(0.95); opacity: 0.75; }
    70%{ transform: scale(1.15); opacity: 1; }
    100%{ transform: scale(0.95); opacity: 0.75; }
  }
  .live-label{ font-family: var(--font-family-mono, monospace); font-size: 0.62rem; font-weight: 800; letter-spacing: 0.08em; color: var(--threat-critical, #ef4444); margin-inline-start: 2px; }
  .nav-badge{ font-family: var(--font-family-mono, monospace); font-size: 0.58rem; font-weight: 800; letter-spacing: 0.06em; color: #fff; background: var(--accent-primary); padding: 1px 5px; border-radius: 9999px; line-height: 1.4; }

  /* Utility trigger */
  .utility-trigger{ gap: 4px; }
  .chevron{ font-size: 0.65rem; transition: transform 0.2s ease; display: inline-block; }
  .chevron.open{ transform: rotate(180deg); }

  /* Divider before theme */
  .nav-divider{ width: 1px; height: 22px; background: var(--border-subtle, rgba(226, 232, 240, 0.2)); margin-inline: 0.65rem 0.35rem; flex-shrink: 0; }

  /* Utility dropdown */
  .utility-menu{
    position: absolute; top: calc(100% + 10px); inset-inline-end: 0; min-width: 320px;
    background: var(--bg-surface-elevated, #ffffff);
    border: 1.5px solid var(--border-medium, #d4caa8);
    border-radius: 12px;
    box-shadow: var(--shadow-lg, 0 12px 28px rgba(45,35,20,0.12));
    padding: 8px;
    display: flex; flex-direction: column; gap: 3px;
    z-index: 1001;
  }
  .utility-link{
    display: flex; flex-direction: column; gap: 2px;
    padding: 10px 14px; border-radius: 8px; text-decoration: none;
    transition: all 0.15s ease;
    border: 1px solid transparent;
  }
  .utility-link:hover{
    background: var(--accent-primary-glow);
    border-color: var(--border-subtle);
  }
  .utility-link.active{
    background: var(--accent-primary-glow);
    border-inline-start: 3.5px solid var(--accent-primary);
  }
  .utility-name {
    font-family: var(--font-family-display, 'Boldonse', sans-serif);
    font-size: 0.96rem;
    font-weight: 700;
    letter-spacing: 0.03em;
    color: var(--text-primary);
    display: inline-flex;
    align-items: center;
    gap: 6px;
  }
  .utility-link:hover .utility-name,
  .utility-link.active .utility-name {
    color: var(--accent-primary);
  }
  .utility-desc{
    font-size: 0.78rem;
    color: var(--text-secondary);
    font-weight: 500;
    line-height: 1.35;
  }
  .utility-link:hover .utility-desc,
  .utility-link.active .utility-desc {
    color: var(--text-primary);
  }
  .ext{ font-size: 0.7rem; opacity: 0.7; }

  /* Theme Toggle & Language Selector */
  .lang-item {
    position: relative;
    flex-shrink: 0;
  }
  .lang-trigger-btn {
    display: inline-flex;
    align-items: center;
    gap: 5px;
    height: 36px;
    padding: 0 0.62rem;
    border-radius: 8px;
    background-color: var(--bg-surface-elevated);
    border: 1px solid var(--border-medium);
    color: var(--text-primary);
    font-family: var(--font-family-mono, monospace);
    font-size: 0.76rem;
    font-weight: 700;
    cursor: pointer;
    transition: all 0.2s cubic-bezier(0.16, 1, 0.3, 1);
    white-space: nowrap;
  }
  .lang-trigger-btn:hover,
  .lang-trigger-btn.active {
    color: var(--accent-primary);
    border-color: var(--accent-primary);
    box-shadow: 0 0 12px -2px var(--accent-primary-glow);
  }
  .lang-globe-icon {
    width: 15px;
    height: 15px;
    flex-shrink: 0;
  }
  .lang-short {
    line-height: 1;
  }
  .lang-menu {
    position: absolute;
    top: calc(100% + 10px);
    inset-inline-end: 0;
    width: min(360px, calc(100vw - 24px));
    background: var(--bg-surface-elevated, #ffffff);
    border: 1.5px solid var(--border-medium, #d4caa8);
    border-radius: 12px;
    box-shadow: var(--shadow-lg, 0 12px 28px rgba(45, 35, 20, 0.14));
    padding: 8px;
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 4px;
    z-index: 1002;
  }
  .lang-option {
    display: flex;
    flex-direction: column;
    align-items: flex-start;
    gap: 1px;
    padding: 7px 10px;
    border-radius: 8px;
    border: 1px solid transparent;
    background: transparent;
    text-align: start;
    cursor: pointer;
    color: var(--text-primary);
    transition: background-color 0.15s ease, border-color 0.15s ease;
  }
  .lang-option:hover {
    background: var(--accent-primary-glow);
    border-color: var(--border-subtle);
  }
  .lang-option.active {
    background: var(--accent-primary-glow);
    border-color: var(--accent-primary);
  }
  .lang-opt-native {
    font-size: 0.82rem;
    font-weight: 700;
    color: var(--text-primary);
    line-height: 1.25;
  }
  .lang-option.active .lang-opt-native {
    color: var(--accent-primary);
  }
  .lang-opt-meta {
    font-size: 0.68rem;
    color: var(--text-secondary);
    line-height: 1.2;
  }

  .theme-toggle-btn{
    display: inline-flex; align-items: center; justify-content: center;
    width: 36px; height: 36px; padding: 0; margin-inline-start: 0.35rem; border-radius: 8px;
    background-color: var(--bg-surface-elevated); border: 1px solid var(--border-medium); color: var(--text-primary);
    cursor: pointer; transition: all 0.2s cubic-bezier(0.16, 1, 0.3, 1); flex-shrink: 0;
  }
  .theme-toggle-btn:hover{
    color: var(--accent-primary); border-color: var(--accent-primary);
    box-shadow: 0 0 12px -2px var(--accent-primary-glow); transform: translateY(-1px);
  }
  .theme-icon{ width: 18px; height: 18px; transition: transform 0.25s ease; }
  .theme-toggle-btn:hover .theme-icon{ transform: rotate(15deg); }

  /* Hamburger — hidden on desktop */
  .mobile-menu-button{ display: none; background: none; border: none; padding: var(--spacing-sm); cursor: pointer; color: var(--text-primary); margin-inline-start: auto; }

  /* Stats bar */
  .stats-bar{
    background-color: var(--surface-color); border-top: 1px solid var(--border-color); padding: 0.5rem 0;
    transition: max-height 0.28s cubic-bezier(0.4,0,0.2,1), opacity 0.22s ease, padding 0.28s ease, border-color 0.28s ease;
    max-height: 80px; opacity: 1; overflow: hidden;
  }
  .stats-bar.hidden-on-scroll{ max-height: 0; opacity: 0; padding-top: 0; padding-bottom: 0; border-top: 1px solid transparent; pointer-events: none; }
  .stats-container{ display: flex; justify-content: center; gap: clamp(1rem, 3.5vw, var(--spacing-xl)); align-items: center; }
  .stat-item{ display: flex; flex-direction: column; align-items: center; }
  .stat-label{ font-size: var(--font-size-xs); color: var(--text-secondary); margin-bottom: 2px; }
  .stat-value {
    font-family: var(--font-family-display, 'Boldonse', sans-serif);
    font-size: 1.15rem;
    font-weight: 700;
    letter-spacing: 0.03em;
    color: var(--primary-color);
    direction: ltr;
    unicode-bidi: isolate;
  }
  .stat-value small{ font-size: 0.72rem; font-weight: 400; opacity: 0.85; }
  .status-dot{ display: inline-block; width: 8px; height: 8px; border-radius: 50%; background: #f59e0b; flex-shrink: 0; }

  /* ── Responsive: keep 6 nav items + language selector + theme toggle cleanly inside 1280px ── */
  @media (max-width: 1380px){
    .site-tagline{ display: none; }
    .header-outer-container{ padding: 0 1rem; }
    .header-content{ gap: 0.75rem; }
    .nav-list{ gap: 0.2rem; }
    .nav-link{ font-size: 0.83rem; padding: 0.32rem 0.46rem; gap: 4px; letter-spacing: 0.01em; }
    .nav-divider{ margin-inline: 0.28rem 0.2rem; }
  }
  @media (max-width: 1320px){
    .nav-badge{ display: none; }
    .nav-link{ font-size: 0.81rem; padding: 0.3rem 0.42rem; }
    .lang-trigger-btn{ padding: 0 0.5rem; }
  }
  @media (max-width: 768px){
    .header-content{ justify-content: space-between; gap: 0.75rem; }
    .main-nav{ flex: none; display: flex; align-items: center; gap: 0.5rem; margin-inline-start: auto; }
    .nav-list{ display: none; }
    .nav-divider{ display: none; }
    .theme-toggle-btn{ padding: 0.35rem 0.5rem; }
    
    .mobile-menu-button{
      display: inline-flex !important; align-items: center; justify-content: center; width: 40px; height: 40px; padding: 0;
      border-radius: 8px; border: 1px solid var(--border-medium); background-color: var(--bg-surface-elevated); color: var(--text-primary);
      cursor: pointer; box-shadow: var(--shadow-sm); transition: all 0.2s cubic-bezier(0.16, 1, 0.3, 1);
    }
    .mobile-menu-button:hover{ border-color: var(--accent-primary); color: var(--accent-primary); background-color: var(--bg-surface); }
    .stats-bar{ display: none; }
    .mobile-menu{
      position: absolute; top: 100%; left: 0; right: 0;
      background-color: var(--bg-surface-elevated);
      box-shadow: var(--shadow-lg); border-bottom: 2px solid var(--border-medium);
      padding: 1rem 1.25rem; z-index: 9999; display: block;
      max-height: calc(100dvh - 60px); overflow-y: auto;
    }
    .mobile-nav-list{ list-style: none; padding: 0; margin: 0; display: flex; flex-direction: column; gap: 0.35rem; }
    .mobile-nav-item{ border-bottom: 1px solid var(--border-subtle); padding-bottom: 0.35rem; }
    .mobile-nav-item:last-child{ border-bottom: none; padding-bottom: 0; }
    .mobile-nav-link {
    display: flex;
    align-items: center;
    gap: 8px;
    padding: 0.75rem 1rem;
    border-radius: 8px;
    color: var(--text-primary);
    text-decoration: none;
    font-family: var(--font-family-display, 'Boldonse', sans-serif);
    font-size: 1.10rem;
    font-weight: 600;
    letter-spacing: 0.03em;
    transition: all 0.15s ease;
  }
    .mobile-nav-link.active{ color: var(--accent-primary); background-color: var(--accent-primary-glow); font-weight: 700; border-inline-start: 3px solid var(--accent-primary); }
    .mobile-nav-link:hover{ color: var(--accent-primary); background-color: var(--bg-surface); }
    .mobile-accordion{ border-bottom: 1px solid var(--border-subtle); }
    .mobile-accordion-trigger{
      width: 100%; display: flex; align-items: center; justify-content: space-between;
      padding: 12px 10px; min-height: 44px; border: none; background: transparent; color: var(--text-primary);
      font-size: 1.05rem; font-weight: 600; cursor: pointer; border-radius: 8px; text-align: start;
    }
    .mobile-accordion-trigger:hover{ background: var(--bg-surface); color: var(--accent-primary); }
    .mobile-sub-list{ list-style: none; margin: 6px 0 8px 0; margin-inline-start: 12px; padding: 0; display: flex; flex-direction: column; gap: 0.25rem; border-inline-start: 2px solid var(--border-subtle); padding-inline-start: 12px; }
    .mobile-sub-link{ display: flex; flex-direction: column; gap: 3px; padding: 10px 12px; border-radius: 8px; text-decoration: none; color: var(--text-primary); transition: all 0.15s ease; }
    .mobile-sub-link:hover{ background: var(--accent-primary-glow); }
    .mobile-sub-link.active{ background: var(--accent-primary-glow); border-inline-start: 3.5px solid var(--accent-primary); }
    .mobile-sub-link span:first-child{ font-family: var(--font-family-display, 'Boldonse', sans-serif); font-size: 0.96rem; font-weight: 700; color: var(--text-primary); }
    .mobile-sub-link:hover span:first-child, .mobile-sub-link.active span:first-child{ color: var(--accent-primary); }
    .sub-desc{ font-size: 0.78rem; color: var(--text-secondary); font-weight: 500; }
    .mobile-lang-item { padding: 0.55rem 0.25rem 0.25rem; border-bottom: none; }
    .mobile-lang-heading { font-family: var(--font-family-mono, monospace); font-size: 0.72rem; font-weight: 700; color: var(--text-secondary); margin: 0 0 0.45rem; }
    .mobile-lang-grid { display: flex; flex-wrap: wrap; gap: 0.4rem; }
    .mobile-lang-pill {
      border: 1px solid var(--border-medium); background: var(--bg-surface); color: var(--text-primary);
      border-radius: 9999px; padding: 0.3rem 0.65rem; font-size: 0.78rem; font-weight: 600; cursor: pointer;
    }
    .mobile-lang-pill.active {
      background: var(--accent-primary); border-color: var(--accent-primary); color: var(--btn-primary-text, #ffffff);
    }

  }
</style>
