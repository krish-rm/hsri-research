import { writable } from 'svelte/store';
import { getCountryDisplayName, type LocaleKey } from '../i18n/store';
import {
  COUNTRY_SKIES,
  REGION_GROUP_ORDER,
  detectBrowserCountrySky,
  findCityById,
  type CountrySky,
  type RegionGroup
} from './countrySkies';

export interface CountryContextState {
  iso: string;
  cityId: string;
  countryName: string;
  explicit: boolean;
  highlightChecklistIdx: number | null;
}

const DEFAULT_CTX: CountryContextState = {
  iso: 'GLOBAL',
  cityId: 'neutral',
  countryName: 'Global',
  explicit: false,
  highlightChecklistIdx: null
};

export function getCountryParamFromUrl(): CountrySky | null {
  if (typeof window === 'undefined') return null;
  try {
    const q = new URLSearchParams(window.location.search).get('c');
    if (!q) return null;
    const match = findCityById(q);
    return match && (match.id === q.toLowerCase() || match.iso.toLowerCase() === q.toLowerCase())
      ? match
      : null;
  } catch {
    return null;
  }
}

function resolveInitialCountryContext(): CountryContextState {
  if (typeof window === 'undefined') return DEFAULT_CTX;
  const urlMatch = getCountryParamFromUrl();
  if (urlMatch) {
    return {
      iso: urlMatch.iso,
      cityId: urlMatch.id,
      countryName: urlMatch.country,
      explicit: true,
      highlightChecklistIdx: null
    };
  }
  const preset = (window as any).__hc || (window as any).__hrHeroCity;
  if (preset) {
    const presetMatch = findCityById(String(preset));
    if (presetMatch && presetMatch.iso !== 'GLOBAL') {
      return {
        iso: presetMatch.iso,
        cityId: presetMatch.id,
        countryName: presetMatch.country,
        explicit: false,
        highlightChecklistIdx: null
      };
    }
  }
  const detected = detectBrowserCountrySky();
  if (detected.sky.iso !== 'GLOBAL') {
    return {
      iso: detected.sky.iso,
      cityId: detected.sky.id,
      countryName: detected.sky.country,
      explicit: false,
      highlightChecklistIdx: null
    };
  }
  return DEFAULT_CTX;
}

export const countryContextStore = writable<CountryContextState>(resolveInitialCountryContext());

export function syncCountryContext(
  sky: CountrySky,
  explicit: boolean,
  highlightChecklistIdx: number | null = null
) {
  countryContextStore.set({
    iso: sky.iso,
    cityId: sky.id,
    countryName: sky.country,
    explicit,
    highlightChecklistIdx
  });

  if (explicit && typeof window !== 'undefined') {
    try {
      const url = new URL(window.location.href);
      if (sky.iso === 'GLOBAL') {
        url.searchParams.delete('c');
      } else {
        url.searchParams.set('c', sky.iso);
      }
      window.history.replaceState({}, '', url.toString());
    } catch {
      // Ignore history API restrictions
    }
  }
}

export const COUNTRIES_BY_REGION_GROUP = REGION_GROUP_ORDER.reduce(
  (acc, group) => {
    acc[group] = COUNTRY_SKIES.filter((c) => c.regionGroup === group);
    return acc;
  },
  {} as Record<Exclude<RegionGroup, 'Featured Skies'>, CountrySky[]>
);

export function formatSkyOptionLabel(
  city: CountrySky,
  neutralOption: string,
  loc: LocaleKey
): string {
  if (city.iso === 'GLOBAL') return neutralOption;
  const countryLoc = getCountryDisplayName(city.iso, city.country, loc);
  if (!city.city || city.city === city.country || city.city === countryLoc) {
    return countryLoc;
  }
  return `${city.city}, ${countryLoc}`;
}

export function bootstrapHeroCountrySky(currentCityId: string): {
  cityId: string;
  autoSuggested: boolean;
} {
  try {
    const urlMatch = getCountryParamFromUrl();
    if (urlMatch) {
      syncCountryContext(urlMatch, true);
      return { cityId: urlMatch.id, autoSuggested: false };
    }
    if (currentCityId === 'neutral' && typeof window !== 'undefined') {
      const preset = (window as any).__hc || (window as any).__hrHeroCity;
      if (
        preset &&
        COUNTRY_SKIES.some(
          (c) => c.id === preset || c.iso.toLowerCase() === String(preset).toLowerCase()
        )
      ) {
        const resolved = findCityById(preset);
        syncCountryContext(resolved, false);
        return { cityId: resolved.id, autoSuggested: resolved.id !== 'neutral' };
      }
      const detected = detectBrowserCountrySky();
      if (detected.sky.iso !== 'GLOBAL') {
        syncCountryContext(detected.sky, false);
        return { cityId: detected.sky.id, autoSuggested: true };
      }
      syncCountryContext(findCityById(currentCityId), false);
    }
  } catch {
    // Keep Coastal Harbour default
  }
  return {
    cityId: currentCityId,
    autoSuggested: currentCityId !== 'neutral'
  };
}

export function focusSafeguardInCountryCheck(isoOrId: string, checklistIdx: number) {
  const sky = findCityById(isoOrId);
  syncCountryContext(sky, true, checklistIdx);
  if (typeof document !== 'undefined') {
    document.getElementById('country-check')?.scrollIntoView({ behavior: 'smooth', block: 'start' });
  }
}
