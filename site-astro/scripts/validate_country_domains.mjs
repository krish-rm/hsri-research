// Build-time Integrity Validator for Per-Country 5-Domain Packs
// Verifies:
// - Valid ISO3 codes matching country_catch_catalog.json (148 countries)
// - Unique, non-duplicated signature traditionLabel across every covered country (EN, ES, AR)
// - All 5 doors (mysteries, gadgets, epic, movie, world) present per covered country
// - Character limits for mobile 360px layout, valid SC-xx atlasRefs, valid binding metrics/lights/shadows
// - >= 2 verified https:// sources on countryTradition AND each of the 5 domains
// - Zero banned jargon or retired terminology across EN/ES/AR + all 11 locale hook files
// - Rule R6 non-imputation: zero guessed scores/ranks/bands/metrics on unrated countries
// - Exact sync between src/data/country_domains and public/data/country-domains + i18n-country hooks
import fs from 'node:fs';
import path from 'node:path';

const root = path.resolve(import.meta.dirname, '..');
const srcDomainsDir = path.join(root, 'src/data/country_domains');
const pubDomainsDir = path.join(root, 'public/data/country-domains');
const srcLocalesDir = path.join(root, 'src/data/country_domain_locales');
const pubLocalesDir = path.join(root, 'public/data/i18n-country');
const atlasPath = path.join(root, 'src/data/asi_scenarios.json');
const catalogPath = path.join(root, 'src/data/country_catch_catalog.json');

const atlasRaw = JSON.parse(fs.readFileSync(atlasPath, 'utf8'));
const atlasList = Array.isArray(atlasRaw) ? atlasRaw : atlasRaw.scenarios || Object.values(atlasRaw);
const validAtlasIds = new Set(atlasList.map((s) => s.id || s.code).filter(Boolean));

const catalog = JSON.parse(fs.readFileSync(catalogPath, 'utf8'));
const catalogByIso = new Map(catalog.map((c) => [c.iso.toUpperCase(), c]));

const VALID_DOORS = ['mysteries', 'gadgets', 'epic', 'movie', 'world'];
const DOOR_ICON_MAP = {
  mysteries: 'chalkboard',
  gadgets: 'pocket',
  epic: 'eye',
  movie: 'frame',
  world: 'lamp'
};
const VALID_METRICS = new Set(['t_half', 'infrastructure', 'discernment', 'governance', 'p8_post_labor']);
const VALID_HONESTY = new Set(['Imagination', 'Possible soon', 'Real today']);
const VALID_ERA = new Set(['living', 'historical']);
const VALID_STATUS = new Set(['review_open', 'published']);
const VALID_SHADOWS = new Set(['Control', 'Dependence', 'Power', 'Truth', 'Speed']);
const VALID_LIGHTS = new Set(['Clarity', 'Foresight', 'Fairness', 'Wisdom', 'Capability']);
const EXTRA_LOCALES = ['zh', 'hi', 'fr', 'pt', 'bn', 'ru', 'id', 'ja', 'de', 'ko', 'sw'];

const BANNED_JARGON = [
  /leontief/i,
  /weakest-link floor/i,
  /rice['’]?s theorem/i,
  /verification latency wedge/i,
  /solvency ii/i,
  /naic rbc/i,
  /econometric/i,
  /decoupling half-life/i,
  /sovereign autarky/i,
  /\btelemetry\b/i,
  /\btripwire\b/i,
  /\bvassal\b/i,
  /\barchetype\b/i,
  /\bt_half\b/i,
  /\brho_crit\b/i,
  /\br_sys\b/i,
  /\bregime shift\b/i,
  /\bregime flip\b/i,
  /\bphase transition\b/i,
  /\bphase boundary\b/i,
  /\bapocalypse\b/i,
  /\bdoomsday\b/i,
  /\bkill switch\b/i,
  /\bcatastrophic failure\b/i,
  /\bcritical slowing down\b/i,
  /\bearly warning signal\b/i
];

const RETIRED_TERMS =
  /\b(wish|wishes|wished|wishing|wisher|wishers|wishgiver|kalpa)\b|dese(o|os|a|as|ar|aría|arías|ando|ado)|أمني(ة|ات)|متمن|كالبا|تتمن|نتمنا/i;
const NON_DANDA_DEVANAGARI = /[\u0900-\u0963\u0966-\u097F]/;

const errors = [];

function checkTextClean(str, label, loc = 'en') {
  if (typeof str !== 'string' || str.trim().length === 0) {
    errors.push(`${label}: missing non-empty string`);
    return;
  }
  for (const pat of BANNED_JARGON) {
    if (pat.test(str)) {
      errors.push(`${label}: contains banned jargon ${pat}`);
    }
  }
  if (RETIRED_TERMS.test(str)) {
    errors.push(`${label}: contains retired term: ${str}`);
  }
  if (loc === 'bn' && NON_DANDA_DEVANAGARI.test(str)) {
    errors.push(`${label}: Devanagari glyph leaked into Bengali string`);
  }
}

function checkLoc(val, label, maxLen = 420) {
  if (!val || typeof val !== 'object') {
    errors.push(`${label}: expected localized {en, es, ar} object`);
    return;
  }
  for (const k of ['en', 'es', 'ar']) {
    const s = val[k];
    checkTextClean(s, `${label}.${k}`, k);
    if (typeof s === 'string' && s.length > maxLen) {
      errors.push(`${label}.${k}: exceeds ${maxLen} char budget (${s.length} chars)`);
    }
  }
}

function checkSources(sources, label) {
  if (!Array.isArray(sources) || sources.length < 2) {
    errors.push(`${label}: requires >= 2 verified sources`);
    return;
  }
  const urls = new Set();
  for (const src of sources) {
    if (!src || typeof src.title !== 'string' || !src.title.trim()) {
      errors.push(`${label}: source missing title`);
    } else {
      checkTextClean(src.title, `${label}.source.title`);
    }
    if (!src || typeof src.url !== 'string' || !src.url.startsWith('https://')) {
      errors.push(`${label}: source URL must start with https:// (got ${src?.url})`);
    } else if (src.url.includes('vertexaisearch.cloud.google.com')) {
      errors.push(`${label}: redirect URL disallowed; resolve to canonical https:// destination`);
    } else {
      urls.add(src.url);
    }
    if (!src || typeof src.note !== 'string' || !src.note.trim()) {
      errors.push(`${label}: source missing note`);
    } else {
      checkTextClean(src.note, `${label}.source.note`);
    }
  }
  if (urls.size < 2) {
    errors.push(`${label}: requires >= 2 distinct https:// source URLs`);
  }
}

if (!fs.existsSync(srcDomainsDir)) {
  console.log('validate_country_domains: OK (0 country domain packs initialized yet)');
  process.exit(0);
}

const files = fs.readdirSync(srcDomainsDir).filter((f) => f.endsWith('.json')).sort();
if (files.length === 0) {
  console.log('validate_country_domains: OK (0 country domain packs initialized yet)');
  process.exit(0);
}

const seenTradEn = new Map();
const seenTradEs = new Map();
const seenTradAr = new Map();
const coveredIsos = new Set();

const localeMaps = {};
for (const lang of EXTRA_LOCALES) {
  const lp = path.join(srcLocalesDir, `${lang}.json`);
  localeMaps[lang] = fs.existsSync(lp) ? JSON.parse(fs.readFileSync(lp, 'utf8')) : {};
}

for (const file of files) {
  const srcPath = path.join(srcDomainsDir, file);
  const raw = fs.readFileSync(srcPath, 'utf8');
  const pack = JSON.parse(raw);
  const iso = String(pack.iso || '').toUpperCase();
  const tag = `country_domains(${file})`;

  if (file !== `${iso.toLowerCase()}.json`) {
    errors.push(`${tag}: filename must match lowercase ISO '${iso.toLowerCase()}.json'`);
  }
  const catEntry = catalogByIso.get(iso);
  if (!catEntry) {
    errors.push(`${tag}: ISO '${iso}' not found in country_catch_catalog.json`);
    continue;
  }
  if (coveredIsos.has(iso)) {
    errors.push(`${tag}: duplicate ISO '${iso}'`);
  }
  coveredIsos.add(iso);

  if (pack.countryName !== catEntry.name) {
    errors.push(`${tag}: countryName '${pack.countryName}' !== catalog '${catEntry.name}'`);
  }

  // Verify public mirror exists & matches
  const pubPath = path.join(pubDomainsDir, file.toLowerCase());
  if (!fs.existsSync(pubPath)) {
    errors.push(`${tag}: missing public mirror ${pubPath} (run sync_country_domains.mjs)`);
  } else {
    const pubRaw = fs.readFileSync(pubPath, 'utf8');
    if (pubRaw !== raw) {
      errors.push(`${tag}: public mirror out of sync with src (run sync_country_domains.mjs)`);
    }
  }

  // Country tradition checks & strict global uniqueness
  const trad = pack.countryTradition;
  if (!trad) {
    errors.push(`${tag}: missing countryTradition`);
  } else {
    checkLoc(trad.traditionLabel, `${tag}.countryTradition.traditionLabel`, 56);
    checkLoc(trad.originRegion, `${tag}.countryTradition.originRegion`, 56);
    checkLoc(trad.originNote, `${tag}.countryTradition.originNote`, 220);
    if (!VALID_ERA.has(trad.era)) {
      errors.push(`${tag}.countryTradition.era: invalid '${trad.era}'`);
    }
    checkSources(trad.sources, `${tag}.countryTradition`);

    const enKey = trad.traditionLabel?.en?.trim().toLowerCase();
    const esKey = trad.traditionLabel?.es?.trim().toLowerCase();
    const arKey = trad.traditionLabel?.ar?.trim().toLowerCase();
    if (enKey) {
      if (seenTradEn.has(enKey)) {
        errors.push(`${tag}: duplicate traditionLabel.en '${trad.traditionLabel.en}' (also used by ${seenTradEn.get(enKey)})`);
      } else seenTradEn.set(enKey, iso);
    }
    if (esKey) {
      if (seenTradEs.has(esKey)) {
        errors.push(`${tag}: duplicate traditionLabel.es '${trad.traditionLabel.es}' (also used by ${seenTradEs.get(esKey)})`);
      } else seenTradEs.set(esKey, iso);
    }
    if (arKey) {
      if (seenTradAr.has(arKey)) {
        errors.push(`${tag}: duplicate traditionLabel.ar '${trad.traditionLabel.ar}' (also used by ${seenTradAr.get(arKey)})`);
      } else seenTradAr.set(arKey, iso);
    }
  }

  // All 5 domains required
  if (!pack.domains || typeof pack.domains !== 'object') {
    errors.push(`${tag}: missing domains map`);
    continue;
  }

  for (const door of VALID_DOORS) {
    const dom = pack.domains[door];
    const dTag = `${tag}.domains.${door}`;
    if (!dom) {
      errors.push(`${dTag}: missing required domain '${door}'`);
      continue;
    }
    if (dom.id !== `${iso.toLowerCase()}-${door}`) {
      errors.push(`${dTag}: id '${dom.id}' must equal '${iso.toLowerCase()}-${door}'`);
    }
    if (dom.door !== door) errors.push(`${dTag}: door '${dom.door}' !== '${door}'`);
    if (dom.icon !== DOOR_ICON_MAP[door]) errors.push(`${dTag}: icon '${dom.icon}' must be '${DOOR_ICON_MAP[door]}'`);
    if (!VALID_ERA.has(dom.era)) errors.push(`${dTag}: invalid era '${dom.era}'`);
    if (!VALID_STATUS.has(dom.status)) errors.push(`${dTag}: invalid status '${dom.status}'`);
    if (!VALID_HONESTY.has(dom.honestyLabel)) errors.push(`${dTag}: invalid honestyLabel '${dom.honestyLabel}'`);
    if (!VALID_SHADOWS.has(dom.shadowTag)) errors.push(`${dTag}: invalid shadowTag '${dom.shadowTag}'`);

    checkLoc(dom.doorTitle, `${dTag}.doorTitle`, 48);
    checkLoc(dom.traditionLabel, `${dTag}.traditionLabel`, 56);
    checkLoc(dom.chipTitle, `${dTag}.chipTitle`, 72);
    checkLoc(dom.title, `${dTag}.title`, 96);
    checkLoc(dom.summary, `${dTag}.summary`, 180);
    checkLoc(dom.honestyNote, `${dTag}.honestyNote`, 220);

    if (!dom.binding || !VALID_METRICS.has(dom.binding.primary)) {
      errors.push(`${dTag}: invalid binding.primary '${dom.binding?.primary}'`);
    }
    if (dom.binding?.secondary && !VALID_METRICS.has(dom.binding.secondary)) {
      errors.push(`${dTag}: invalid binding.secondary '${dom.binding.secondary}'`);
    }
    if (
      typeof dom.binding?.safeguardChecklistIdx !== 'number' ||
      dom.binding.safeguardChecklistIdx < 0 ||
      dom.binding.safeguardChecklistIdx > 4
    ) {
      errors.push(`${dTag}: safeguardChecklistIdx must be 0..4`);
    }
    checkLoc(dom.binding?.dependencyLabel, `${dTag}.binding.dependencyLabel`, 140);

    if (!Array.isArray(dom.atlasRefs) || dom.atlasRefs.length === 0) {
      errors.push(`${dTag}: atlasRefs must contain >= 1 SC-xx ID`);
    } else {
      for (const sc of dom.atlasRefs) {
        if (!validAtlasIds.has(sc)) errors.push(`${dTag}: unknown atlasRef '${sc}'`);
      }
    }

    checkLoc(dom.wonder?.text, `${dTag}.wonder.text`, 360);
    checkLoc(dom.wonder?.totoLine, `${dTag}.wonder.totoLine`, 90);
    checkLoc(dom.wonder?.transcript, `${dTag}.wonder.transcript`, 360);
    checkLoc(dom.wobble?.text, `${dTag}.wobble.text`, 360);
    checkLoc(dom.wobble?.transcript, `${dTag}.wobble.transcript`, 360);
    checkLoc(dom.weight?.question, `${dTag}.weight.question`, 160);
    checkLoc(dom.weight?.transcript, `${dTag}.weight.transcript`, 360);

    if (!Array.isArray(dom.weight?.options) || dom.weight.options.length !== 3) {
      errors.push(`${dTag}: weight.options must have 3 choices`);
    } else {
      const seenOptIds = new Set();
      for (const opt of dom.weight.options) {
        seenOptIds.add(opt.id);
        checkLoc(opt.text, `${dTag}.weight.options[${opt.id}].text`, 140);
        if (!VALID_LIGHTS.has(opt.light)) errors.push(`${dTag}.weight.options[${opt.id}]: invalid light '${opt.light}'`);
        if (!VALID_SHADOWS.has(opt.shadow)) errors.push(`${dTag}.weight.options[${opt.id}]: invalid shadow '${opt.shadow}'`);
      }
      for (const reqId of ['a', 'b', 'c']) {
        if (!seenOptIds.has(reqId)) errors.push(`${dTag}: missing weight option '${reqId}'`);
      }
    }

    checkLoc(dom.way?.text, `${dTag}.way.text`, 360);
    checkLoc(dom.way?.actionCardTitle, `${dTag}.way.actionCardTitle`, 90);
    checkLoc(dom.way?.actionCardStep, `${dTag}.way.actionCardStep`, 220);
    checkLoc(dom.way?.pledgeLabel, `${dTag}.way.pledgeLabel`, 80);
    checkLoc(dom.way?.transcript, `${dTag}.way.transcript`, 360);

    if (dom.closingLine !== 'Every great breakthrough needs a ready world.') {
      errors.push(`${dTag}: invalid closingLine`);
    }

    const rm = dom.realityMeter;
    if (!rm || !VALID_HONESTY.has(rm.scale)) {
      errors.push(`${dTag}.realityMeter.scale: invalid '${rm?.scale}'`);
    } else if (rm.scale !== dom.honestyLabel) {
      errors.push(`${dTag}.realityMeter.scale (${rm.scale}) !== honestyLabel (${dom.honestyLabel})`);
    }
    checkLoc(rm?.reason, `${dTag}.realityMeter.reason`, 360);
    if (!rm?.source || typeof rm.source !== 'string' || rm.source.trim().length < 3) {
      errors.push(`${dTag}.realityMeter.source: missing`);
    } else {
      checkTextClean(rm.source, `${dTag}.realityMeter.source`);
    }
    if (!rm?.sourceUrl || typeof rm.sourceUrl !== 'string' || !rm.sourceUrl.startsWith('https://')) {
      errors.push(`${dTag}.realityMeter.sourceUrl: must start with https://`);
    }
    if (!rm?.lastReviewed || !/^\d{4}-\d{2}-\d{2}$/.test(rm.lastReviewed)) {
      errors.push(`${dTag}.realityMeter.lastReviewed: must be YYYY-MM-DD`);
    }

    // Rule R6: Never fabricate composite readiness scores, ranks, bands, or metrics on unrated countries
    if (catEntry.kind === 'unrated') {
      if (rm?.observedMetric !== null && rm?.observedMetric !== undefined) {
        errors.push(`${dTag}: Rule R6 violation — unrated country must keep observedMetric: null`);
      }
      const combinedEn = `${dom.title?.en || ''} ${dom.summary?.en || ''} ${dom.honestyNote?.en || ''} ${dom.wonder?.text?.en || ''} ${dom.wobble?.text?.en || ''} ${dom.way?.text?.en || ''} ${rm?.reason?.en || ''}`;
      if (/\b(?:score|rank|band)\b\s*(?::|=|#)?\s*(?:\d+(?:\.\d+)?\/100|[A-F]\b|#\d+\/39)/i.test(combinedEn)) {
        errors.push(`${dTag}: Rule R6 violation — unrated country mentions fabricated HSRI score/rank/band`);
      }
    }

    checkSources(dom.sources, dTag);
    checkLoc(dom.reviewers, `${dTag}.reviewers`, 160);
  }

  // Validate 11 locale hook packs for this country
  for (const lang of EXTRA_LOCALES) {
    const hook = localeMaps[lang]?.[iso];
    const hTag = `country_domain_locales/${lang}.json[${iso}]`;
    if (!hook) {
      errors.push(`${hTag}: missing locale hook for studied country ${iso}`);
      continue;
    }
    checkTextClean(hook.traditionLabel, `${hTag}.traditionLabel`, lang);
    checkTextClean(hook.originNote, `${hTag}.originNote`, lang);
    for (const door of VALID_DOORS) {
      const dh = hook.domains?.[door];
      if (!dh) {
        errors.push(`${hTag}.domains.${door}: missing`);
        continue;
      }
      checkTextClean(dh.chipTitle, `${hTag}.domains.${door}.chipTitle`, lang);
      checkTextClean(dh.title, `${hTag}.domains.${door}.title`, lang);
      checkTextClean(dh.summary, `${hTag}.domains.${door}.summary`, lang);
      checkTextClean(dh.dependencyLabel, `${hTag}.domains.${door}.dependencyLabel`, lang);
      checkTextClean(dh.actionCardTitle, `${hTag}.domains.${door}.actionCardTitle`, lang);
      if (dh.doorTitle !== undefined) checkTextClean(dh.doorTitle, `${hTag}.domains.${door}.doorTitle`, lang);
      if (dh.honestyNote !== undefined) checkTextClean(dh.honestyNote, `${hTag}.domains.${door}.honestyNote`, lang);
      if (dh.actionCardStep !== undefined) checkTextClean(dh.actionCardStep, `${hTag}.domains.${door}.actionCardStep`, lang);
      if (dh.pledgeLabel !== undefined) checkTextClean(dh.pledgeLabel, `${hTag}.domains.${door}.pledgeLabel`, lang);
    }
    const pubHookPath = path.join(pubLocalesDir, lang, `${iso.toLowerCase()}.json`);
    if (!fs.existsSync(pubHookPath)) {
      errors.push(`${hTag}: missing public hook ${pubHookPath} (run sync_country_domains.mjs)`);
    }
  }
}

if (errors.length > 0) {
  console.error(`COUNTRY DOMAINS VALIDATION FAILED (${errors.length} error(s)):`);
  for (const e of errors.slice(0, 60)) console.error(' -', e);
  if (errors.length > 60) console.error(` ... and ${errors.length - 60} more errors`);
  process.exit(1);
}

const ratedCovered = [...coveredIsos].filter((iso) => catalogByIso.get(iso)?.kind === 'rated').length;
const unratedCovered = coveredIsos.size - ratedCovered;
console.log(
  `validate_country_domains: OK (${coveredIsos.size}/148 countries [${ratedCovered}/39 rated, ${unratedCovered}/109 coverage], ${coveredIsos.size * 5} localized domain breakthroughs, ${EXTRA_LOCALES.length + 3} languages, 0 errors)`
);
