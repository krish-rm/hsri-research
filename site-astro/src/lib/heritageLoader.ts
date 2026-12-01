import heritageIndexRaw from '../data/heritage/index.json';
import {
  toPlayableCountryDomainWish,
  toPlayableHeritageWish,
  type CountryDomainPack,
  type CountryLocaleHook,
  type DoorId,
  type HeritageFullRecord,
  type HeritageIndexEntry,
  type PlayableHeritageWish
} from './heritageTypes';
import type { LocaleKey } from '../i18n/locales';

export const HERITAGE_INDEX: HeritageIndexEntry[] =
  heritageIndexRaw as unknown as HeritageIndexEntry[];

const scriptLoaders = import.meta.glob('../data/heritage/scripts/*.json');

const loadedCache = new Map<string, PlayableHeritageWish>();
const countryPackCache = new Map<string, CountryDomainPack | null>();
const countryPackInflight = new Map<string, Promise<CountryDomainPack | null>>();
const countryLocaleCache = new Map<string, CountryLocaleHook | null>();
const countryLocaleInflight = new Map<string, Promise<CountryLocaleHook | null>>();

export function findHeritageForCountryAndDoor(
  iso: string | null | undefined,
  door: string
): HeritageIndexEntry | null {
  if (!iso || iso === 'GLOBAL') return null;
  const code = iso.toUpperCase();
  return HERITAGE_INDEX.find((h) => h.door === door && h.countries.includes(code)) ?? null;
}

export function findAnyHeritageForCountry(
  iso: string | null | undefined
): HeritageIndexEntry | null {
  if (!iso || iso === 'GLOBAL') return null;
  const code = iso.toUpperCase();
  return HERITAGE_INDEX.find((h) => h.countries.includes(code)) ?? null;
}

export function doorHasHeritageForCountry(
  iso: string | null | undefined,
  door: string
): boolean {
  return findHeritageForCountryAndDoor(iso, door) !== null;
}

export async function loadHeritageBreakthrough(
  id: string
): Promise<PlayableHeritageWish | null> {
  if (loadedCache.has(id)) return loadedCache.get(id)!;
  const matchKey = Object.keys(scriptLoaders).find((k) => k.endsWith(`/${id}.json`));
  if (!matchKey) return null;
  const mod = (await scriptLoaders[matchKey]()) as { default?: HeritageFullRecord } | HeritageFullRecord;
  const rec = ((mod as { default?: HeritageFullRecord }).default ?? mod) as HeritageFullRecord;
  const playable = toPlayableHeritageWish(rec);
  loadedCache.set(id, playable);
  return playable;
}

export function getCachedCountryDomainPack(iso: string | null | undefined): CountryDomainPack | null {
  if (!iso || iso === 'GLOBAL') return null;
  return countryPackCache.get(iso.toUpperCase()) ?? null;
}

export async function loadCountryDomainPack(
  iso: string | null | undefined,
  base = ''
): Promise<CountryDomainPack | null> {
  if (typeof window === 'undefined' || !iso || iso === 'GLOBAL') return null;
  const code = iso.toUpperCase();
  if (countryPackCache.has(code)) return countryPackCache.get(code) ?? null;
  if (countryPackInflight.has(code)) return countryPackInflight.get(code)!;

  const cleanBase = base.replace(/\/$/, '');
  const p = fetch(`${cleanBase}/data/country-domains/${code.toLowerCase()}.json`)
    .then(async (res) => {
      if (!res.ok) return null;
      return (await res.json()) as CountryDomainPack;
    })
    .catch(() => null)
    .then((pack) => {
      countryPackCache.set(code, pack);
      countryPackInflight.delete(code);
      return pack;
    });

  countryPackInflight.set(code, p);
  return p;
}

export async function loadCountryLocaleHook(
  iso: string | null | undefined,
  locale: LocaleKey,
  base = ''
): Promise<CountryLocaleHook | null> {
  if (
    typeof window === 'undefined' ||
    !iso ||
    iso === 'GLOBAL' ||
    locale === 'en' ||
    locale === 'es' ||
    locale === 'ar' ||
    locale === 'rtl-stub'
  ) {
    return null;
  }
  const code = iso.toUpperCase();
  const cacheKey = `${locale}:${code}`;
  if (countryLocaleCache.has(cacheKey)) return countryLocaleCache.get(cacheKey) ?? null;
  if (countryLocaleInflight.has(cacheKey)) return countryLocaleInflight.get(cacheKey)!;

  const cleanBase = base.replace(/\/$/, '');
  const p = fetch(`${cleanBase}/data/i18n-country/${locale}/${code.toLowerCase()}.json`)
    .then(async (res) => {
      if (!res.ok) return null;
      return (await res.json()) as CountryLocaleHook;
    })
    .catch(() => null)
    .then((hook) => {
      countryLocaleCache.set(cacheKey, hook);
      countryLocaleInflight.delete(cacheKey);
      return hook;
    });

  countryLocaleInflight.set(cacheKey, p);
  return p;
}

export function buildPlayableFromCountryPack(
  pack: CountryDomainPack,
  doorId: DoorId
): PlayableHeritageWish {
  return toPlayableCountryDomainWish(pack, doorId);
}
