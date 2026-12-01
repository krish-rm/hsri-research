// Build-time Node server helper for Astro pages (.astro frontmatter only).
// Caches per-country 5-domain JSON packs and localized tradition summaries so
// Astro static generation never bundles 148 x 5 breakthroughs into client JS.
import fs from 'node:fs';
import path from 'node:path';
import type { CountryDomainPack, CountryLocaleHook } from './heritageTypes';
import type { LocaleCode } from '../i18n/locales';

let cachedPacks: Map<string, CountryDomainPack> | null = null;
const cachedLocaleMaps = new Map<string, Record<string, CountryLocaleHook>>();

function resolveDataDir(subDir: string): string {
  const fromCwd = path.resolve(process.cwd(), 'src/data', subDir);
  if (fs.existsSync(fromCwd)) return fromCwd;
  const fromSite = path.resolve(process.cwd(), 'site-astro/src/data', subDir);
  if (fs.existsSync(fromSite)) return fromSite;
  return fromCwd;
}

function ensurePacksLoaded(): Map<string, CountryDomainPack> {
  if (cachedPacks) return cachedPacks;
  const map = new Map<string, CountryDomainPack>();
  const dir = resolveDataDir('country_domains');
  if (fs.existsSync(dir)) {
    for (const file of fs.readdirSync(dir)) {
      if (!file.endsWith('.json')) continue;
      try {
        const pack = JSON.parse(fs.readFileSync(path.join(dir, file), 'utf8')) as CountryDomainPack;
        if (pack?.iso) {
          map.set(pack.iso.toUpperCase(), pack);
        }
      } catch {
        // Ignore malformed files; validator catches schema issues
      }
    }
  }
  cachedPacks = map;
  return map;
}

function ensureLocaleMapLoaded(lang: LocaleCode): Record<string, CountryLocaleHook> {
  if (lang === 'en' || lang === 'es' || lang === 'ar') return {};
  if (cachedLocaleMaps.has(lang)) return cachedLocaleMaps.get(lang)!;
  const filePath = path.join(resolveDataDir('country_domain_locales'), `${lang}.json`);
  let data: Record<string, CountryLocaleHook> = {};
  if (fs.existsSync(filePath)) {
    try {
      data = JSON.parse(fs.readFileSync(filePath, 'utf8')) as Record<string, CountryLocaleHook>;
    } catch {
      data = {};
    }
  }
  cachedLocaleMaps.set(lang, data);
  return data;
}

export function getAllCountryDomainPacksServer(): CountryDomainPack[] {
  return [...ensurePacksLoaded().values()].sort((a, b) => a.countryName.localeCompare(b.countryName));
}

export function getCountryDomainPackServer(iso: string | null | undefined): CountryDomainPack | null {
  if (!iso || iso === 'GLOBAL') return null;
  return ensurePacksLoaded().get(iso.toUpperCase()) ?? null;
}

export function getCountryTraditionsMapForLocaleServer(lang: LocaleCode): Record<string, string> {
  const packs = ensurePacksLoaded();
  const localeHooks = ensureLocaleMapLoaded(lang);
  const out: Record<string, string> = {};
  for (const [iso, pack] of packs.entries()) {
    const hookLabel = localeHooks[iso]?.traditionLabel;
    const baseLabel =
      lang === 'es'
        ? pack.countryTradition.traditionLabel.es
        : lang === 'ar'
          ? pack.countryTradition.traditionLabel.ar
          : pack.countryTradition.traditionLabel.en;
    out[iso] = hookLabel || baseLabel || pack.countryTradition.traditionLabel.en;
  }
  return out;
}
