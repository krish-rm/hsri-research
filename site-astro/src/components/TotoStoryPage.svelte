<script lang="ts">
  import { onMount } from 'svelte';
  import { dict, initLocale } from '../i18n/store';
  import CountrySkySelect from './CountrySkySelect.svelte';
  import TotoIllustration from './TotoIllustration.svelte';
  import TotoCinemaPlayer from './TotoCinemaPlayer.svelte';

  export let base = '';

  onMount(() => {
    initLocale();
  });
</script>

<div class="toto-hero-band">
  <section class="toto-editorial-hero" aria-labelledby="toto-page-heading">
    <div class="toto-hero-copy">
      <div class="toto-kicker-row">
        <span class="toto-pill">
          <span class="pulse-dot" aria-hidden="true"></span>
          <span>{$dict.totoPage.eyebrow}</span>
        </span>
        <CountrySkySelect id="toto-city-select" />
      </div>

      <h1 id="toto-page-heading">{$dict.totoPage.title}</h1>
      <p class="toto-lead">{$dict.totoPage.lead}</p>

      <div class="toto-top-cta">
        <a href={`${base}/#wish-doors`} class="btn-start">
          <span>{$dict.totoPage.backCta}</span>
          <span class="arrow-flip" aria-hidden="true">&rarr;</span>
        </a>
        <a href={`${base}/`} class="btn-home-outline">{$dict.totoPage.homeLink}</a>
      </div>
    </div>

    <div class="toto-cinema-showcase">
      <TotoCinemaPlayer base={base} compact={false} showCountrySelect={false} />
    </div>
  </section>
</div>

<section class="toto-story-main">
  <!-- Visual Expression Strip -->
  <div class="poses-row" aria-label={$dict.totoPage.posesLabel}>
    <figure class="pose-card">
      <TotoIllustration pose="calm" size={68} label={$dict.totoPage.poses[0].alt} />
      <figcaption>
        <strong>{$dict.totoPage.poses[0].name}</strong>
        <span>{$dict.totoPage.poses[0].caption}</span>
      </figcaption>
    </figure>
    <figure class="pose-card">
      <TotoIllustration pose="curious" size={68} label={$dict.totoPage.poses[1].alt} />
      <figcaption>
        <strong>{$dict.totoPage.poses[1].name}</strong>
        <span>{$dict.totoPage.poses[1].caption}</span>
      </figcaption>
    </figure>
    <figure class="pose-card">
      <TotoIllustration pose="apologetic" size={68} label={$dict.totoPage.poses[2].alt} />
      <figcaption>
        <strong>{$dict.totoPage.poses[2].name}</strong>
        <span>{$dict.totoPage.poses[2].caption}</span>
      </figcaption>
    </figure>
  </div>

  <!-- Structured Character Guide: Paired Identity + Numbered Rules -->
  <div class="guide-layout">
    <div class="identity-pair">
      <article class="story-card accent-card toto-identity-card">
        <div class="toto-portrait-wrap">
          <img
            src={`${base}/assets/toto-character.webp`}
            alt={$dict.totoCard.svgAlt}
            width="104"
            height="104"
            decoding="async"
            class="toto-hero-portrait"
          />
        </div>
        <div class="toto-identity-copy">
          <h2>{$dict.totoPage.whoTitle}</h2>
          <p>{$dict.totoPage.whoBody}</p>
        </div>
      </article>

      <article class="story-card">
        <h2>{$dict.totoPage.notTitle}</h2>
        <p>{$dict.totoPage.notBody}</p>
      </article>
    </div>

    <article class="story-card rules-card">
      <h2>{$dict.totoPage.rulesTitle}</h2>
      <ol class="numbered-rules">
        {#each $dict.totoPage.rules as rule, idx}
          <li>
            <span class="rule-badge" aria-hidden="true">{idx + 1}</span>
            <span>{rule}</span>
          </li>
        {/each}
      </ol>
    </article>
  </div>

  <!-- How Every Breakthrough Story Unfolds -->
  <section class="toto-extra-section" aria-label={$dict.beats.heading}>
    <h2>{$dict.beats.heading}</h2>
    <div class="beats-grid">
      {#each $dict.beats.items as beat, idx}
        <div class="beat-card">
          <span class="beat-num">0{idx + 1}</span>
          <h3>{beat.key}</h3>
          <p>{beat.desc}</p>
        </div>
      {/each}
    </div>
    <p class="beats-footer">{$dict.beats.footerLine}</p>
  </section>

  <!-- Why a Ready World Matters -->
  <section class="toto-extra-section" aria-label={$dict.wisher.heading}>
    <h2>{$dict.wisher.heading}</h2>
    <div class="wisher-grid">
      {#each $dict.wisher.cards as card, idx}
        <article class="story-card">
          <div class="wc-title-row">
            <span class="wc-icon" aria-hidden="true">
              {#if idx === 0}
                <svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2">
                  <path d="M13 2L4 14h7l-1 8 9-12h-7l1-8z" stroke-linejoin="round" />
                </svg>
              {:else}
                <svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2">
                  <circle cx="6" cy="12" r="3" />
                  <circle cx="18" cy="6" r="3" />
                  <circle cx="18" cy="18" r="3" />
                  <path d="M8.7 10.7l6.6-3.4M8.7 13.3l6.6 3.4" />
                </svg>
              {/if}
            </span>
            <h3>{card.title}</h3>
          </div>
          <p>{card.body}</p>
          <details class="card-tech">
            <summary>&#9432; {$dict.pulse.tooltipTrigger}</summary>
            <p>{card.techHint}</p>
          </details>
        </article>
      {/each}
    </div>
    <p class="beats-footer">{$dict.wisher.closingLine}</p>
  </section>

  <!-- Episode & Community Themes -->
  <section id="this-week" class="toto-extra-section" aria-label={$dict.episode.heading}>
    <h2>{$dict.episode.heading}</h2>
    <div class="wisher-grid">
      <article class="story-card">
        <span class="toto-pill subtle">{$dict.episode.badge}</span>
        <h3>{$dict.episode.episodeLabel}: &ldquo;{$dict.episode.title}&rdquo;</h3>
        <p>{$dict.episode.synopsis}</p>
        <p class="muted-note">{$dict.episode.voteNote}</p>
      </article>

      <article class="story-card">
        <h3>{$dict.wishWall.heading}</h3>
        <div class="theme-chips" aria-label={$dict.wishWall.heading}>
          {#each $dict.wishWall.themes as th}
            <span class="theme-chip">{th}</span>
          {/each}
        </div>
        <p>{$dict.wishWall.emptyHeadline}</p>
        <p class="muted-note">{$dict.wishWall.emptyBody}</p>
        <div class="wall-cta-wrap">
          <a href={`${base}/#wish-doors`} class="wall-cta-link">
            {$dict.wishWall.cta} <span class="arrow-flip" aria-hidden="true">&rarr;</span>
          </a>
        </div>
      </article>
    </div>
  </section>
</section>

<style>
  .toto-hero-band {
    padding: clamp(1.35rem, 3vw, 2.35rem) 0 clamp(1.1rem, 2.4vw, 1.75rem);
    background: radial-gradient(900px 420px at 50% 0%, var(--accent-primary-glow), transparent 65%),
      var(--bg-canvas);
  }

  .toto-editorial-hero {
    max-width: 1180px;
    margin: 0 auto;
    padding: 0 1.15rem;
    display: grid;
    grid-template-columns: 1fr 1.08fr;
    gap: clamp(1.25rem, 3vw, 2.3rem);
    align-items: start;
  }

  .toto-hero-copy {
    padding-top: 0.25rem;
  }

  .toto-kicker-row {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 0.45rem 0.65rem;
    margin-bottom: 0.85rem;
  }

  .toto-pill {
    display: inline-flex;
    align-items: center;
    gap: 0.45rem;
    font-family: var(--font-family-mono);
    font-size: 0.7rem;
    font-weight: 700;
    letter-spacing: 0.08em;
    color: var(--accent-primary);
    background: var(--bg-surface-elevated);
    border: 1px solid var(--border-medium);
    padding: 0.28rem 0.8rem;
    border-radius: 9999px;
  }

  .toto-pill.subtle {
    background: var(--threat-sovereign-bg);
    border-color: var(--threat-sovereign-border);
    margin-bottom: 0.55rem;
  }

  :global([dir='rtl']) .toto-pill {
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

  .toto-hero-copy h1 {
    font-family: var(--font-family-display);
    font-size: clamp(2rem, 4vw, 2.95rem);
    font-weight: 800;
    line-height: 1.24;
    letter-spacing: -0.01em;
    color: var(--text-primary);
    margin: 0 0 0.75rem;
  }

  :global([dir='rtl']) .toto-hero-copy h1 {
    font-family: var(--font-family-sans);
    letter-spacing: 0;
  }

  .toto-lead {
    font-size: clamp(0.96rem, 1.45vw, 1.08rem);
    line-height: 1.56;
    color: var(--text-secondary);
    margin: 0 0 1.25rem;
    max-width: 52ch;
  }

  .toto-top-cta {
    display: flex;
    flex-wrap: wrap;
    gap: 0.65rem;
    align-items: center;
  }

  .btn-start,
  .btn-home-outline {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    gap: 0.45rem;
    min-height: 44px;
    padding: 0.62rem 1.12rem;
    border-radius: 10px;
    text-decoration: none;
    font-weight: 700;
    font-size: 0.88rem;
    transition: transform 0.16s ease, background-color 0.16s ease, border-color 0.16s ease;
  }

  .btn-start {
    background: var(--accent-primary);
    color: var(--btn-primary-text);
    box-shadow: var(--shadow-sm);
  }

  .btn-start:hover {
    background: var(--accent-primary-hover);
    transform: translateY(-1px);
  }

  .btn-home-outline {
    background: var(--bg-surface-elevated);
    color: var(--text-primary);
    border: 1.5px solid var(--border-medium);
  }

  .btn-home-outline:hover {
    border-color: var(--accent-primary);
    color: var(--accent-primary);
  }

  .toto-story-main {
    max-width: 1040px;
    margin: 0 auto;
    padding: 0.75rem 1.15rem 3.25rem;
  }

  /* Poses */
  .poses-row {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 0.9rem;
    margin-bottom: 1.45rem;
  }

  .pose-card {
    margin: 0;
    background: var(--bg-surface-elevated);
    border: 1.5px solid var(--border-medium);
    border-radius: 16px;
    padding: 1rem 1.05rem;
    display: flex;
    flex-direction: column;
    align-items: center;
    text-align: center;
    gap: 0.55rem;
    box-shadow: var(--shadow-sm);
  }

  .pose-card figcaption {
    display: flex;
    flex-direction: column;
    gap: 0.18rem;
  }

  .pose-card strong {
    font-size: 0.96rem;
    color: var(--text-primary);
  }

  .pose-card span {
    font-size: 0.82rem;
    color: var(--text-secondary);
    line-height: 1.44;
  }

  /* Identity & Numbered Rules */
  .guide-layout {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 0.95rem;
    margin-bottom: 1.65rem;
  }

  .identity-pair {
    display: flex;
    flex-direction: column;
    gap: 0.95rem;
  }

  .story-card {
    background: var(--bg-surface);
    border: 1.5px solid var(--border-medium);
    border-radius: 16px;
    padding: 1.05rem 1.2rem;
  }

  .accent-card {
    border-inline-start: 4px solid var(--accent-primary);
  }

  .toto-identity-card {
    display: flex;
    align-items: center;
    gap: 1rem;
  }

  .toto-portrait-wrap {
    flex-shrink: 0;
    width: 96px;
    height: 96px;
    border-radius: 16px;
    overflow: hidden;
    background: var(--bg-surface-sunken);
    border: 1px solid var(--border-medium);
  }

  .toto-hero-portrait {
    display: block;
    width: 100%;
    height: 100%;
    object-fit: cover;
    animation: totoGentleFloat 3.8s ease-in-out infinite;
  }

  @keyframes totoGentleFloat {
    0%, 100% { transform: translateY(0px) scale(1); }
    50% { transform: translateY(-3px) scale(1.02); }
  }

  @media (prefers-reduced-motion: reduce) {
    .toto-hero-portrait {
      animation: none !important;
    }
  }

  .story-card h2,
  .story-card h3 {
    font-size: 1.05rem;
    margin: 0 0 0.42rem;
    color: var(--accent-primary);
  }

  .story-card p {
    font-size: 0.89rem;
    line-height: 1.54;
    color: var(--text-secondary);
    margin: 0 0 0.45rem;
  }

  .story-card p:last-child {
    margin-bottom: 0;
  }

  .numbered-rules {
    list-style: none;
    padding: 0;
    margin: 0.35rem 0 0;
    display: flex;
    flex-direction: column;
    gap: 0.7rem;
  }

  .numbered-rules li {
    display: flex;
    align-items: flex-start;
    gap: 0.65rem;
    font-size: 0.9rem;
    line-height: 1.5;
    color: var(--text-secondary);
  }

  .rule-badge {
    flex-shrink: 0;
    width: 24px;
    height: 24px;
    border-radius: 50%;
    background: var(--threat-sovereign-bg);
    border: 1px solid var(--threat-sovereign-border);
    color: var(--accent-primary);
    font-family: var(--font-family-mono);
    font-size: 0.75rem;
    font-weight: 800;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    margin-top: 0.05rem;
  }

  /* Supporting Sections */
  .toto-extra-section {
    margin-top: 1.85rem;
    padding-top: 1.55rem;
    border-top: 1px solid var(--border-subtle);
  }

  .toto-extra-section h2 {
    font-family: var(--font-family-display);
    text-align: center;
    font-size: clamp(1.3rem, 2.5vw, 1.65rem);
    line-height: 1.28;
    margin: 0 0 1rem;
    color: var(--text-primary);
  }

  :global([dir='rtl']) .toto-extra-section h2 {
    font-family: var(--font-family-sans);
  }

  .beats-grid {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 0.75rem;
    margin-bottom: 0.9rem;
  }

  .beat-card {
    background: var(--bg-surface-elevated);
    border: 1px solid var(--border-medium);
    border-radius: 14px;
    padding: 0.88rem 0.95rem;
  }

  .beat-num {
    font-family: var(--font-family-mono);
    font-size: 0.7rem;
    font-weight: 800;
    color: var(--accent-primary);
  }

  .beat-card h3 {
    margin: 0.2rem 0 0.24rem;
    font-size: 0.98rem;
    color: var(--text-primary);
  }

  .beat-card p {
    margin: 0;
    font-size: 0.84rem;
    color: var(--text-secondary);
    line-height: 1.4;
  }

  .beats-footer {
    text-align: center;
    font-weight: 800;
    font-size: 0.94rem;
    color: var(--accent-primary);
    margin: 0;
  }

  .wisher-grid {
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 0.95rem;
    margin-bottom: 0.9rem;
  }

  .wc-title-row {
    display: flex;
    align-items: center;
    gap: 0.5rem;
    margin-bottom: 0.45rem;
  }

  .wc-title-row h3 {
    margin: 0;
    color: var(--text-primary);
  }

  .wc-icon {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 30px;
    height: 30px;
    border-radius: 8px;
    background: var(--threat-sovereign-bg);
    color: var(--accent-primary);
  }

  .theme-chips {
    display: flex;
    flex-wrap: wrap;
    gap: 0.4rem;
    margin: 0.3rem 0 0.65rem;
  }

  .theme-chip {
    font-family: var(--font-family-mono);
    font-size: 0.72rem;
    font-weight: 700;
    padding: 0.2rem 0.6rem;
    border-radius: 9999px;
    background: var(--bg-surface-sunken);
    border: 1px solid var(--border-subtle);
    color: var(--text-primary);
  }

  .wall-cta-wrap {
    margin-top: 0.65rem;
  }

  .wall-cta-link {
    display: inline-flex;
    align-items: center;
    gap: 0.35rem;
    font-size: 0.84rem;
    font-weight: 700;
    color: var(--accent-primary);
    text-decoration: none;
  }

  .wall-cta-link:hover {
    text-decoration: underline;
  }

  .card-tech {
    margin-top: 0.4rem;
  }

  .card-tech summary {
    cursor: pointer;
    font-size: 0.78rem;
    font-weight: 600;
    color: var(--accent-primary);
  }

  .card-tech p {
    margin-top: 0.35rem;
    font-size: 0.82rem;
  }

  .muted-note {
    font-size: 0.78rem;
    color: var(--text-muted);
    margin-top: 0.25rem;
  }

  :global([dir='rtl']) .arrow-flip {
    display: inline-block;
    transform: scaleX(-1);
  }

  @media (max-width: 920px) {
    .toto-editorial-hero {
      grid-template-columns: 1fr;
    }
  }

  @media (max-width: 760px) {
    .toto-story-main {
      padding: 0.5rem 0.95rem 2.2rem;
    }

    .poses-row {
      grid-template-columns: 1fr;
      gap: 0.6rem;
    }

    .pose-card {
      flex-direction: row;
      text-align: start;
      align-items: center;
      padding: 0.72rem 0.85rem;
      gap: 0.75rem;
    }

    .toto-identity-card {
      flex-direction: column;
      align-items: flex-start;
    }

    .guide-layout,
    .wisher-grid {
      grid-template-columns: 1fr;
      gap: 0.75rem;
    }

    .beats-grid {
      grid-template-columns: repeat(2, 1fr);
      gap: 0.6rem;
    }
  }

  @media (max-width: 520px) {
    .toto-top-cta {
      display: grid;
      grid-template-columns: 1fr;
    }
  }
</style>
