// Syncs per-country 5-domain source packs (`src/data/country_domains/<iso>.json`)
// and per-language hook bundles (`src/data/country_domain_locales/<lang>.json`)
// into static lazy-loadable runtime paths under `public/data/`.
import fs from 'node:fs';
import path from 'node:path';

const root = path.resolve(import.meta.dirname, '..');
const srcDomainsDir = path.join(root, 'src/data/country_domains');
const pubDomainsDir = path.join(root, 'public/data/country-domains');
const srcLocalesDir = path.join(root, 'src/data/country_domain_locales');
const pubLocalesDir = path.join(root, 'public/data/i18n-country');

const EXTRA_LOCALES = ['zh', 'hi', 'fr', 'pt', 'bn', 'ru', 'id', 'ja', 'de', 'ko', 'sw'];

fs.mkdirSync(pubDomainsDir, { recursive: true });
fs.mkdirSync(pubLocalesDir, { recursive: true });

let domainCount = 0;
if (fs.existsSync(srcDomainsDir)) {
  const files = fs.readdirSync(srcDomainsDir).filter((f) => f.endsWith('.json'));
  const expectedSet = new Set(files.map((f) => f.toLowerCase()));
  for (const old of fs.readdirSync(pubDomainsDir)) {
    if (old.endsWith('.json') && !expectedSet.has(old.toLowerCase())) {
      fs.unlinkSync(path.join(pubDomainsDir, old));
    }
  }
  for (const f of files) {
    const data = fs.readFileSync(path.join(srcDomainsDir, f), 'utf8');
    const outFile = path.join(pubDomainsDir, f.toLowerCase());
    fs.writeFileSync(outFile, data);
    domainCount += 1;
  }
}

let localeHookCount = 0;
for (const lang of EXTRA_LOCALES) {
  const srcFile = path.join(srcLocalesDir, `${lang}.json`);
  const langPubDir = path.join(pubLocalesDir, lang);
  fs.mkdirSync(langPubDir, { recursive: true });
  if (!fs.existsSync(srcFile)) continue;
  const map = JSON.parse(fs.readFileSync(srcFile, 'utf8'));
  const expected = new Set(Object.keys(map).map((iso) => `${iso.toLowerCase()}.json`));
  for (const old of fs.readdirSync(langPubDir)) {
    if (old.endsWith('.json') && !expected.has(old.toLowerCase())) {
      fs.unlinkSync(path.join(langPubDir, old));
    }
  }
  for (const [iso, hookObj] of Object.entries(map)) {
    const outFile = path.join(langPubDir, `${iso.toLowerCase()}.json`);
    fs.writeFileSync(outFile, JSON.stringify(hookObj));
    localeHookCount += 1;
  }
}

console.log(`sync_country_domains: synced ${domainCount} country domain packs + ${localeHookCount} locale hook files to public/data/`);
