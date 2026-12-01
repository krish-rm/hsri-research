<script lang="ts">
  import { dict, localeReady, resolveViewDict, type LocaleKey } from '../i18n/store';
  import type { TranslationDict } from '../i18n/en';

  export let base = '';
  export let ssrLocale: LocaleKey = 'en';
  export let ssrDict: Partial<TranslationDict> | undefined = undefined;

  $: d = resolveViewDict($dict, $localeReady, ssrLocale, ssrDict);
  $: cards = d.deeper.cards ?? [];
</script>

<section id="go-deeper" class="evidence-section">
  <div class="story-container">
    <header class="es-head-bar">
      <div class="es-head">
        <span class="es-kicker">{d.deeper.eyebrow}</span>
        <h2>{d.deeper.heading}</h2>
        <p>{d.deeper.subhead}</p>
      </div>
      <a href={`${base}/sandbox/`} class="es-primary-cta">
        {d.deeper.primaryCta} <span class="arrow-flip" aria-hidden="true">&rarr;</span>
      </a>
    </header>

    <!-- Editorial Discovery Cards (3-up Grid Desktop -> Horizontal Swipe Rail Mobile) -->
    {#if cards.length > 0}
      <div class="es-cards-rail" role="list" aria-label={d.deeper.heading}>
        {#each cards as card}
          <article class="es-card" role="listitem">
            <a href={`${base}${card.href}`} class="es-card-link">
              <span class="es-card-tag">{card.tag}</span>
              <h3 class="es-card-title">{card.title}</h3>
              <p class="es-card-desc">{card.desc}</p>
              <span class="es-card-cta">
                <span class="arrow-flip" aria-hidden="true">&rarr;</span>
              </span>
            </a>
            {#if card.extraLinks && card.extraLinks.length > 0}
              <div class="es-extra-links">
                {#each card.extraLinks as ex}
                  <a href={`${base}${ex.href}`} class="es-extra-chip">{ex.label}</a>
                {/each}
              </div>
            {/if}
          </article>
        {/each}
      </div>
    {/if}

    <!-- Empirical Scope Proof Strip -->
    <div class="proof-stats" aria-label={d.deeper.eyebrow}>
      <div class="ps-card">
        <strong>39</strong>
        <span>{d.deeper.statNations}</span>
      </div>
      <div class="ps-card">
        <strong>96.5%</strong>
        <span>{d.deeper.statCompleteness}</span>
      </div>
      <div class="ps-card">
        <strong>26</strong>
        <span>{d.deeper.statScenarios}</span>
      </div>
      <div class="ps-card">
        <strong>14</strong>
        <span>{d.deeper.statSignals}</span>
      </div>
    </div>

    <div class="es-actions">
      <details class="es-citation-note">
        <summary>{d.deeper.citationSummary}</summary>
        <p>{d.deeper.releaseNote}</p>
      </details>
    </div>
  </div>
</section>

<style>
  .evidence-section {
    contain: layout style;
    padding: clamp(1.75rem, 3.6vw, 3rem) 0;
    background: var(--bg-surface-sunken);
    border-top: 1px solid var(--border-subtle);
  }

  .story-container {
    max-width: 1240px;
    margin: 0 auto;
    padding: 0 clamp(1rem, 3vw, 2.25rem);
  }

  .es-head-bar {
    display: flex;
    flex-wrap: wrap;
    align-items: flex-end;
    justify-content: space-between;
    gap: 1rem 1.5rem;
    padding-bottom: 1rem;
    margin-bottom: 1.25rem;
    border-bottom: 1px solid var(--border-medium);
  }

  .es-head {
    flex: 1 1 460px;
    min-width: 0;
    text-align: start;
  }

  .es-kicker {
    display: inline-block;
    font-family: var(--font-family-mono);
    font-size: 0.7rem;
    font-weight: 800;
    letter-spacing: 0.08em;
    color: var(--accent-primary);
    margin-bottom: 0.35rem;
  }

  :global([dir='rtl']) .es-kicker {
    font-family: var(--font-family-sans);
    letter-spacing: 0;
  }

  .es-head h2 {
    margin: 0 0 0.3rem;
    font-family: var(--font-family-display);
    font-size: clamp(1.4rem, 2.7vw, 1.95rem);
    font-weight: 900;
    color: var(--text-primary);
    line-height: 1.2;
  }

  :global([dir='rtl']) .es-head h2 {
    font-family: var(--font-family-sans);
  }

  .es-head p {
    margin: 0;
    max-width: 60ch;
    font-size: 0.92rem;
    color: var(--text-secondary);
    line-height: 1.5;
  }

  .es-primary-cta {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    gap: 0.45rem;
    min-height: 44px;
    padding: 0.6rem 1.2rem;
    border-radius: 8px;
    border: 2px solid var(--text-primary);
    background: var(--bg-surface-elevated);
    color: var(--text-primary);
    font-size: 0.88rem;
    font-weight: 800;
    text-decoration: none;
    white-space: nowrap;
    box-shadow: 4px 4px 0 0 var(--accent-primary);
    transition: background-color 0.16s ease, color 0.16s ease, border-color 0.16s ease, transform 0.16s ease;
  }

  .es-primary-cta:hover {
    background: var(--accent-primary);
    border-color: var(--accent-primary);
    color: var(--btn-primary-text);
    transform: translate(-1px, -1px);
  }

  /* Editorial 3-Up Research Grid */
  .es-cards-rail {
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 0.85rem;
    margin-bottom: 1.15rem;
  }

  .es-card {
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    background: var(--bg-surface-elevated);
    border: 1px solid var(--border-subtle);
    border-radius: 16px;
    padding: 1rem 1.05rem;
    transition: transform 0.16s ease, border-color 0.16s ease;
  }

  .es-card:hover {
    transform: translateY(-2px);
    border-color: var(--accent-primary);
  }

  .es-card-link {
    display: flex;
    flex-direction: column;
    flex: 1 1 auto;
    text-decoration: none;
    color: inherit;
    text-align: start;
  }

  .es-card-tag {
    display: inline-block;
    align-self: flex-start;
    font-family: var(--font-family-mono);
    font-size: 0.64rem;
    font-weight: 800;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    padding: 0.18rem 0.55rem;
    border-radius: 9999px;
    background: var(--threat-sovereign-bg);
    color: var(--accent-primary);
    margin-bottom: 0.55rem;
  }

  :global([dir='rtl']) .es-card-tag {
    font-family: var(--font-family-sans);
    letter-spacing: 0;
  }

  .es-card-title {
    margin: 0 0 0.35rem;
    font-size: 1.04rem;
    font-weight: 800;
    line-height: 1.3;
    color: var(--text-primary);
  }

  .es-card-desc {
    margin: 0 0 0.65rem;
    font-size: 0.84rem;
    line-height: 1.48;
    color: var(--text-secondary);
    display: -webkit-box;
    -webkit-line-clamp: 3;
    -webkit-box-orient: vertical;
    overflow: hidden;
  }

  .es-card-cta {
    margin-top: auto;
    font-size: 0.85rem;
    font-weight: 800;
    color: var(--accent-primary);
  }

  .es-extra-links {
    display: flex;
    flex-wrap: wrap;
    gap: 0.35rem;
    margin-top: 0.65rem;
    padding-top: 0.55rem;
    border-top: 1px solid var(--border-subtle);
  }

  .es-extra-chip {
    font-size: 0.72rem;
    font-weight: 700;
    color: var(--accent-primary);
    background: var(--bg-surface);
    border: 1px solid var(--border-medium);
    border-radius: 9999px;
    padding: 0.16rem 0.55rem;
    text-decoration: none;
  }

  .es-extra-chip:hover {
    border-color: var(--accent-primary);
  }

  .proof-stats {
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    gap: 0.7rem;
    margin-bottom: 0.9rem;
  }

  .ps-card {
    background: var(--bg-surface);
    border: 1px solid var(--border-subtle);
    border-radius: 12px;
    padding: 0.75rem 0.65rem;
    display: flex;
    flex-direction: column;
    align-items: center;
    text-align: center;
    gap: 0.2rem;
  }

  .ps-card strong {
    font-family: var(--font-family-mono);
    font-size: 1.24rem;
    font-weight: 800;
    color: var(--accent-primary);
    line-height: 1.1;
  }

  .ps-card span {
    font-size: 0.75rem;
    color: var(--text-secondary);
    line-height: 1.3;
  }

  .es-actions {
    display: flex;
    justify-content: center;
  }

  .es-citation-note {
    font-size: 0.78rem;
    color: var(--text-secondary);
    max-width: 680px;
    text-align: center;
  }

  .es-citation-note summary {
    cursor: pointer;
    font-weight: 600;
    color: var(--accent-primary);
  }

  .es-citation-note p {
    margin: 0.45rem 0 0;
    line-height: 1.45;
  }

  :global([dir='rtl']) .arrow-flip {
    display: inline-block;
    transform: scaleX(-1);
  }

  @media (max-width: 960px) {
    .es-cards-rail {
      grid-template-columns: repeat(2, minmax(0, 1fr));
    }
  }

  @media (max-width: 680px) {
    .es-head-bar {
      align-items: flex-start;
    }

    .es-primary-cta {
      width: 100%;
    }

    .es-cards-rail {
      display: flex;
      overflow-x: auto;
      gap: 0.75rem;
      padding-bottom: 0.45rem;
      scroll-snap-type: x mandatory;
      -webkit-overflow-scrolling: touch;
    }

    .es-card {
      flex: 0 0 82%;
      scroll-snap-align: start;
    }

    .proof-stats {
      grid-template-columns: repeat(2, 1fr);
      gap: 0.5rem;
    }
  }
</style>
