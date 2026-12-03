<script lang="ts">
  import { onMount } from 'svelte';
  import { get } from 'svelte/store';
  import { activeLocale, dict, localeReady, resolveViewDict, type LocaleKey } from '../i18n/store';
  import type { TranslationDict } from '../i18n/en';
  import { findCityById } from '../lib/countrySkies';
  import CountrySkylineSvg from './CountrySkylineSvg.svelte';
  import CountrySkySelect from './CountrySkySelect.svelte';
  import {
    bootstrapHeroCountrySky,
    countryContextStore,
    formatSkyOptionLabel
  } from '../lib/countryContext';

  export let base = '';
  export let compact = false;
  export let showCountrySelect = false;

  const initialSkyCtx = get(countryContextStore);
  export let ssrLocale: LocaleKey = 'en';
  export let ssrDict: Partial<TranslationDict> | undefined = undefined;
  $: d = resolveViewDict($dict, $localeReady, ssrLocale, ssrDict);
  $: effectiveLocale = (!$localeReady && ssrLocale !== 'en' ? ssrLocale : $activeLocale) as LocaleKey;

  let activeCityId = initialSkyCtx.cityId || 'neutral';
  let bgImgEl: HTMLImageElement | null = null;

  $: city = findCityById(activeCityId);
  $: cityImgSrc = `${base}${city.imagePath}`;
  $: localizedCityDisplay =
    activeCityId === 'neutral'
      ? d.hero.cityNeutralName
      : formatSkyOptionLabel(city, d.hero.cityNeutralOption, effectiveLocale);
  $: meetTotoLabel = d.totoCard.heading.replace(/[.。!！]+$/, '');

  function syncBgImgSrc(nextUrl: string) {
    if (!bgImgEl || !nextUrl) return;
    if (bgImgEl.getAttribute('src') !== nextUrl) {
      bgImgEl.setAttribute('src', nextUrl);
    }
    bgImgEl.style.opacity = '1';
  }

  onMount(() => {
    activeCityId = bootstrapHeroCountrySky(activeCityId).cityId;
    const targetCity = findCityById(activeCityId);
    syncBgImgSrc(`${base}${targetCity.imagePath}`);
    setTimeout(() => {
      try {
        const preload = new Image();
        preload.src = `${base}/assets/cities/dawn-sky-base.webp`;
      } catch {}
    }, 600);
  });

  $: if ($countryContextStore.cityId && $countryContextStore.cityId !== activeCityId) {
    activeCityId = $countryContextStore.cityId;
  }
  $: if (typeof window !== 'undefined' && bgImgEl && cityImgSrc) {
    syncBgImgSrc(cityImgSrc);
  }
</script>

<div class="toto-cinema-card" class:compact>
  {#if showCountrySelect}
    <div class="qh-top-bar">
      <CountrySkySelect id="toto-sky-select" {ssrLocale} {ssrDict} />
    </div>
  {/if}

  <div class="cinema-frame-box">
    <!-- Animated Cityscape & Flying Toto Horizon -->
    <div class="cinema-viewport">
      <img
        bind:this={bgImgEl}
        id="hero-city-bg"
        src={cityImgSrc}
        alt={localizedCityDisplay}
        width="760"
        height="428"
        decoding="async"
        class="cinema-bg-img"
      />

      {#if !city.painted}
        <CountrySkylineSvg archetype={city.archetype} />
      {/if}

      <!-- Atmospheric Clouds, Flight Arc Ribbon & Shimmering Horizon Rays -->
      <svg class="cinema-fx-svg" viewBox="0 0 760 428" preserveAspectRatio="xMidYMid slice" aria-hidden="true">
        <defs>
          <radialGradient id="tc-dawn-sun" cx="50%" cy="62%" r="48%">
            <stop offset="0%" stop-color="#fffbeb" stop-opacity="0.65" />
            <stop offset="55%" stop-color="#fde68a" stop-opacity="0.18" />
            <stop offset="100%" stop-color="#fde68a" stop-opacity="0" />
          </radialGradient>
          <linearGradient id="tc-trail-grad" x1="0" y1="0" x2="1" y2="0">
            <stop offset="0%" stop-color="#1b6756" stop-opacity="0" />
            <stop offset="45%" stop-color="#5eead4" stop-opacity="0.6" />
            <stop offset="100%" stop-color="#fbbf24" stop-opacity="0.85" />
          </linearGradient>
        </defs>

        <ellipse cx="420" cy="215" rx="220" ry="120" fill="url(#tc-dawn-sun)" class="fx-sun-bloom" />

        <g class="fx-cloud-slow" opacity="0.52" fill="#fffdf7">
          <path d="M90 88 q24 -18 52 -6 q22 -14 48 0 q16 2 18 14 h-124 q-8 -6 6 -8 z" />
          <path d="M510 74 q20 -14 44 -4 q18 -12 40 2 q12 2 12 10 h-102 q-6 -6 6 -8 z" />
        </g>

        <path
          d="M 40 120 Q 270 30 530 96 T 710 72"
          fill="none"
          stroke="url(#tc-trail-grad)"
          stroke-width="2.6"
          stroke-dasharray="7 7"
          stroke-linecap="round"
          class="fx-flight-arc"
        />

        <g class="fx-water-spark" fill="#fffbeb">
          <circle cx="290" cy="348" r="2.2" />
          <circle cx="385" cy="364" r="1.8" />
          <circle cx="490" cy="352" r="2.4" />
        </g>
      </svg>

      <!-- Real Toto Transparent Character Sprite Flying Across Sky -->
      <div class="toto-flyer-track" aria-hidden="true">
        <div class="toto-flyer">
          <span class="flyer-aura"></span>
          <img
            src={`${base}/assets/toto-flying.webp`}
            alt=""
            width="180"
            height="204"
            decoding="async"
            class="toto-flyer-sprite"
          />
          <svg class="flyer-star" viewBox="0 0 16 16" width="16" height="16">
            <path d="M8 1 L9.6 6.4 L15 8 L9.6 9.6 L8 15 L6.4 9.6 L1 8 L6.4 6.4 Z" fill="#f59e0b" />
          </svg>
        </div>
      </div>
    </div>

    <!-- Calm translucent caption resting smoothly at bottom of horizon frame -->
    <div class="qh-caption-overlay">
      <div class="qh-caption-text">
        <p class="qh-quote">{d.hero.totoCaption}</p>
        <p class="qh-place">
          <strong id="hcn">{localizedCityDisplay}</strong>
        </p>
      </div>
      {#if compact}
        <a href={`${base}/toto/`} class="qh-meet-btn">
          {meetTotoLabel}
        </a>
      {/if}
    </div>
  </div>

  {#if !compact}
    <!-- Calm 4-line readable opening storyboard (/toto/ page, no forced autoplay timer) -->
    <div class="qh-storyboard">
      <div class="qh-story-head">
        <div class="speaker-orb" aria-hidden="true">
          <img
            src={`${base}/assets/toto-flying.webp`}
            alt=""
            width="30"
            height="34"
            decoding="async"
            class="speaker-orb-img"
          />
        </div>
        <span class="speaker-name">{d.totoBeats.speaker}</span>
      </div>

      <ol class="qh-story-list">
        <li>&ldquo;{d.totoIntro.lines[0]}&rdquo;</li>
        <li>{d.totoIntro.lines[1]}</li>
        <li>{d.totoIntro.lines[2]}</li>
        <li><strong>{localizedCityDisplay}:</strong> {d.totoBeats.close}</li>
      </ol>
    </div>
  {/if}
</div>

<style>
  .toto-cinema-card {
    width: 100%;
    max-width: 760px;
    margin-inline: auto;
    background: var(--bg-surface-elevated);
    border: 1.5px solid var(--border-medium);
    border-radius: 16px;
    overflow: hidden;
    box-shadow: var(--shadow-md);
  }

  .qh-top-bar {
    display: flex;
    justify-content: flex-end;
    padding: 0.55rem 0.85rem;
    background: var(--bg-surface);
    border-bottom: 1px solid var(--border-subtle);
  }

  .cinema-frame-box {
    position: relative;
    width: 100%;
  }

  .cinema-viewport {
    position: relative;
    width: 100%;
    aspect-ratio: 16 / 9;
    container-type: inline-size;
    overflow: hidden;
    background: linear-gradient(180deg, #dceee8 0%, #f5ebd4 56%, #fae4bc 73%, #cfe1dc 76%, #dcebe6 100%);
  }

  .cinema-bg-img {
    position: absolute;
    inset: 0;
    display: block;
    width: 100%;
    height: 100%;
    object-fit: cover;
    object-position: center;
    transform-origin: center center;
    animation: kenBurns16s 16s ease-in-out infinite;
    transition: opacity 0.18s ease;
  }

  .cinema-fx-svg {
    position: absolute;
    inset: 0;
    width: 100%;
    height: 100%;
    pointer-events: none;
  }

  .fx-sun-bloom {
    animation: pulseGlow 5s ease-in-out infinite;
    transform-origin: 420px 215px;
  }

  .fx-cloud-slow {
    animation: cloudGlide 16s linear infinite;
  }

  .fx-flight-arc {
    animation: arcGlow 16s linear infinite;
  }

  .fx-water-spark {
    animation: sparkleWater 3.2s ease-in-out infinite;
  }

  .toto-flyer-track {
    position: absolute;
    inset: 0;
    pointer-events: none;
  }

  .toto-flyer {
    position: absolute;
    left: 0;
    top: 0;
    width: 15cqw;
    max-width: 118px;
    min-width: 52px;
    animation: totoFlyLoop 16s cubic-bezier(0.42, 0, 0.58, 1) infinite;
    will-change: transform, opacity;
  }

  .toto-flyer-sprite {
    position: relative;
    display: block;
    width: 100%;
    height: auto;
    animation: totoWingBob 2.2s ease-in-out infinite;
    filter: drop-shadow(0 6px 12px rgba(27, 103, 86, 0.25));
  }

  .flyer-aura {
    position: absolute;
    inset: 10%;
    border-radius: 50%;
    background: radial-gradient(circle, rgba(255, 251, 235, 0.65), rgba(124, 224, 198, 0.28) 55%, transparent 75%);
    animation: pulseGlow 2.6s ease-in-out infinite;
  }

  .flyer-star {
    position: absolute;
    top: 2px;
    inset-inline-end: 0;
    animation: starTwinkle 2.1s ease-in-out infinite;
  }

  /* Clean Quiet Horizon Caption Strip Below Sky Artwork */
  .qh-caption-overlay {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 0.75rem;
    padding: 0.68rem 0.9rem;
    background: var(--bg-surface);
    border-top: 1px solid var(--border-subtle);
  }

  .qh-caption-text {
    min-width: 0;
  }

  .qh-quote {
    margin: 0;
    font-size: 0.78rem;
    font-weight: 600;
    line-height: 1.36;
    color: var(--text-primary);
  }

  .qh-place {
    margin: 0.16rem 0 0;
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 0.3rem;
    font-size: 0.72rem;
    line-height: 1.3;
    color: var(--text-muted);
  }

  .qh-place strong {
    color: var(--text-secondary);
    font-weight: 700;
  }

  .qh-meet-btn {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
    min-height: 34px;
    padding: 0.34rem 0.78rem;
    border-radius: 8px;
    border: 1px solid var(--threat-sovereign-border);
    background: var(--threat-sovereign-bg);
    color: var(--accent-primary);
    font-size: 0.76rem;
    font-weight: 700;
    text-decoration: none;
    white-space: nowrap;
    cursor: pointer;
    transition: background-color 0.16s ease, color 0.16s ease;
  }

  .qh-meet-btn:hover {
    background: var(--accent-primary);
    color: var(--btn-primary-text);
  }

  /* Calm 4-Beat Opening Storyboard (/toto/ page) */
  .qh-storyboard {
    padding: 0.85rem 1rem 0.95rem;
    background: var(--bg-surface);
    border-top: 1px solid var(--border-subtle);
  }

  .qh-story-head {
    display: flex;
    align-items: center;
    gap: 0.5rem;
    margin-bottom: 0.55rem;
  }

  .speaker-orb {
    width: 34px;
    height: 34px;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    background: radial-gradient(circle, #fffbeb 0%, #dcf4ec 100%);
    border: 1.5px solid var(--threat-sovereign-border);
    flex-shrink: 0;
    overflow: hidden;
  }

  .speaker-orb-img {
    width: 24px;
    height: 28px;
    object-fit: contain;
    animation: totoWingBob 2.2s ease-in-out infinite;
  }

  .speaker-name {
    font-size: 0.78rem;
    font-weight: 800;
    color: var(--accent-primary);
    letter-spacing: 0.02em;
  }

  .qh-story-list {
    margin: 0;
    padding-inline-start: 1.25rem;
    display: flex;
    flex-direction: column;
    gap: 0.34rem;
    font-size: 0.82rem;
    line-height: 1.44;
    color: var(--text-secondary);
  }

  .qh-story-list strong {
    color: var(--text-primary);
  }

  :global([dir='rtl']) .arrow-flip {
    display: inline-block;
    transform: scaleX(-1);
  }

  @keyframes kenBurns16s {
    0%, 100% { transform: scale(1) translate3d(0, 0, 0); }
    50% { transform: scale(1.05) translate3d(-1.2%, -0.6%, 0); }
  }

  @keyframes totoFlyLoop {
    0%   { transform: translate3d(10cqw, 9cqw, 0) scale(0.88) rotate(8deg); opacity: 1; }
    24%  { transform: translate3d(68cqw, 7.88cqw, 0) scale(0.96) rotate(-6deg); opacity: 1; }
    44%  { transform: translate3d(42cqw, 10.12cqw, 0) scale(1.22) rotate(0deg); opacity: 1; }
    66%  { transform: translate3d(24cqw, 12.38cqw, 0) scale(1.02) rotate(-8deg); opacity: 1; }
    84%  { transform: translate3d(66cqw, 5.62cqw, 0) scale(0.92) rotate(8deg); opacity: 1; }
    100% { transform: translate3d(10cqw, 9cqw, 0) scale(0.88) rotate(8deg); opacity: 1; }
  }

  @keyframes totoWingBob {
    0%, 100% { transform: translateY(0px); }
    50% { transform: translateY(-4px); }
  }

  @keyframes cloudGlide {
    0% { transform: translateX(-28px); }
    50% { transform: translateX(28px); }
    100% { transform: translateX(-28px); }
  }

  @keyframes arcGlow {
    0%, 100% { opacity: 0.28; }
    25% { opacity: 0.85; }
    65% { opacity: 0.45; }
  }

  @keyframes sparkleWater {
    0%, 100% { opacity: 0.25; }
    50% { opacity: 0.9; }
  }

  @keyframes pulseGlow {
    0%, 100% { opacity: 0.72; transform: scale(0.96); }
    50% { opacity: 1; transform: scale(1.05); }
  }

  @keyframes starTwinkle {
    0%, 100% { opacity: 0.55; transform: scale(0.8) rotate(0deg); }
    50% { opacity: 1; transform: scale(1.15) rotate(22deg); }
  }

  @media (prefers-reduced-motion: reduce) {
    .cinema-bg-img,
    .fx-sun-bloom,
    .fx-cloud-slow,
    .fx-flight-arc,
    .fx-water-spark,
    .toto-flyer,
    .toto-flyer-sprite,
    .flyer-aura,
    .flyer-star,
    .speaker-orb-img {
      animation: none !important;
    }
    .toto-flyer {
      transform: translate3d(42cqw, 9cqw, 0) scale(1);
      opacity: 1;
    }
  }
</style>
