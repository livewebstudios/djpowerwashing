// D&J Power Washing: the parity gate (handoff section 7). Compares the Astro build (dist/) with
// the static-site baseline and exits non-zero on any difference that parity-allow.json does not
// list. This is how the rebuild keeps the SEO.
//
//   node scripts/parity.mjs                       # dist/ vs _handoff/baseline/
//   node scripts/parity.mjs --dist dist --baseline /path/to/baseline
//   PARITY_BASELINE=/path/to/baseline node scripts/parity.mjs
//
// Checks: the set of .html paths; sitemap URLs; robots.txt and _redirects byte for byte; per page
// title, description, robots, canonical, og:title/description/image/url/type, twitter:card/image;
// one H1 with the same text; the ordered H2/H3 list (a set on Home); JSON-LD deep-equal ignoring
// key order; every baseline link inside <main> (target + anchor text); header and footer link sets;
// every baseline image inside <main> (src + alt); the visible word sequence inside <main> (on Home,
// where sections move: the same words plus every baseline text block unbroken); the GA4 ID on
// every page; the Formspree action on Contact; and a kill-list scan of all visible text.
//
// Intended additions are marked in the build with data-parity-add="<key>". Each key is reported
// as an "added" difference that parity-allow.json must list; marked elements are then left out of
// every other comparison.
//
// parity-allow.json: [{ "page": "index.html" | "*", "check": "text" | "added" | ..., "match":
// "substring of the difference" (optional), "exact": true (optional: the whole difference must
// equal "match"), "reason": "why" }]. Every entry needs a reason.
// Unused entries are listed.

import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { parse } from 'node-html-parser';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const arg = (name, def) => { const i = process.argv.indexOf(name); return i > 0 ? process.argv[i + 1] : def; };
const DIST = path.resolve(ROOT, arg('--dist', 'dist'));
const BASE = path.resolve(ROOT, arg('--baseline', process.env.PARITY_BASELINE || '_handoff/baseline'));
const ALLOW_FILE = path.join(ROOT, 'scripts/parity-allow.json');
const GA4 = 'G-WXBYWX8SWL';
const FORMSPREE = 'https://formspree.io/f/xkoyobad';
const KILL = ['learn more', 'click here', 'submit', 'circle back', "don't hesitate", 'schedule a free consultation'];
// New pages the handoff asks for (section 6: an on-brand 404). Not a URL change: Netlify serves it
// for missing URLs only, and it is noindex and not in the sitemap.
const EXPECTED_NEW = new Set(['404.html']);

if (!fs.existsSync(BASE)) { console.error(`parity: baseline not found at ${BASE}`); process.exit(2); }
if (!fs.existsSync(DIST)) { console.error(`parity: build not found at ${DIST} (run npm run build)`); process.exit(2); }

const allow = fs.existsSync(ALLOW_FILE) ? JSON.parse(fs.readFileSync(ALLOW_FILE, 'utf8')) : [];
for (const a of allow) if (!a.reason) { console.error(`parity-allow.json: entry without a reason: ${JSON.stringify(a)}`); process.exit(2); }
const used = new Set();
const diffs = [];
function diff(page, check, detail) {
  const i = allow.findIndex((a) => (a.page === page || a.page === '*') && a.check === check
    && (!a.match || (a.exact ? detail === a.match : detail.includes(a.match))));
  if (i >= 0) { used.add(i); return; }
  diffs.push({ page, check, detail });
}

function walk(dir, sub = '', out = []) {
  for (const e of fs.readdirSync(path.join(dir, sub), { withFileTypes: true })) {
    const rel = sub ? `${sub}/${e.name}` : e.name;
    if (e.isDirectory()) { if (!['_astro', 'node_modules'].includes(e.name)) walk(dir, rel, out); }
    else if (e.name.endsWith('.html')) out.push(rel);
  }
  return out;
}

const norm = (s) => String(s ?? '').replace(/ /g, ' ').replace(/\s+/g, ' ').trim();
const words = (s) => norm(s).split(' ').filter(Boolean);

function load(file) {
  const doc = parse(fs.readFileSync(file, 'utf8'), { comment: false, blockTextElements: { script: true, style: true, noscript: true, pre: true } });
  return doc;
}
function visibleText(node) {
  if (!node) return '';
  const clone = parse(node.toString(), { comment: false, blockTextElements: { script: true, style: true, noscript: true, pre: true } });
  clone.querySelectorAll('script, style, noscript, template').forEach((n) => n.remove());
  return clone.textContent;
}
// Visible text with a space at every block boundary, so "<div>800+</div><div>Jobs</div>" reads
// "800+ Jobs" (textContent would glue it into "800+Jobs"). Used by the Home text check.
const BLOCK = new Set(['address', 'article', 'aside', 'blockquote', 'br', 'dd', 'div', 'dl', 'dt', 'figcaption', 'figure', 'footer',
  'form', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'header', 'hr', 'li', 'main', 'nav', 'ol', 'option', 'optgroup', 'p', 'section', 'select', 'table', 'td', 'th', 'tr', 'ul']);
const SKIP = new Set(['script', 'style', 'noscript', 'template']);
// loose = true puts a space at every element boundary (inline ones too).
function blockText(node, loose = false) {
  if (!node) return '';
  if (node.nodeType === 3) return node.text;
  if (node.nodeType !== 1) return '';
  const tag = (node.rawTagName || '').toLowerCase();
  if (SKIP.has(tag)) return '';
  const inner = node.childNodes.map((c) => blockText(c, loose)).join('');
  return loose || BLOCK.has(tag) ? ` ${inner} ` : inner;
}
const meta = (doc, key) => {
  const el = doc.querySelector(`meta[name="${key}"]`) || doc.querySelector(`meta[property="${key}"]`);
  return el ? el.getAttribute('content') : null;
};
const decode = (s) => (s == null ? s : parse(`<p>${s}</p>`).textContent);

function sortKeys(v) {
  if (Array.isArray(v)) return v.map(sortKeys);
  if (v && typeof v === 'object') return Object.fromEntries(Object.keys(v).sort().map((k) => [k, sortKeys(v[k])]));
  return v;
}
const ldOf = (doc) => doc.querySelectorAll('script[type="application/ld+json"]').map((s) => JSON.stringify(sortKeys(JSON.parse(s.rawText))));

// A link's target, resolved from the page's folder to a site-root path, so "bergen-county-nj.html"
// and "../service-areas/bergen-county-nj.html" on a service-areas page count as the same target.
function target(page, href) {
  if (href == null) return href;
  if (/^([a-z][a-z0-9+.-]*:|#|\/\/)/i.test(href)) return href;
  const m = href.match(/^([^?#]*)(.*)$/);
  const p = m[1] ? path.posix.normalize(path.posix.join(path.posix.dirname(page), m[1])) : page;
  return p + m[2];
}
function linksIn(page, nodes) {
  return nodes.flatMap((n) => (n ? n.querySelectorAll('a[href]') : []))
    .map((a) => `${target(page, a.getAttribute('href'))} | ${norm(visibleText(a))}`);
}
// Chrome links: everything in <body> before <main> (season bar, header, mobile menu) and after it.
function chrome(doc) {
  const body = doc.querySelector('body');
  const kids = body ? body.childNodes.filter((n) => n.nodeType === 1) : [];
  const mi = kids.findIndex((n) => n.rawTagName === 'main');
  return { head: kids.slice(0, mi), foot: kids.slice(mi + 1) };
}
function multisetDiff(a, b) {
  const m = new Map();
  for (const x of a) m.set(x, (m.get(x) || 0) + 1);
  for (const x of b) m.set(x, (m.get(x) || 0) - 1);
  const missing = [], extra = [];
  for (const [k, v] of m) { if (v > 0) missing.push(`${k}${v > 1 ? ` (x${v})` : ''}`); if (v < 0) extra.push(`${k}${v < -1 ? ` (x${-v})` : ''}`); }
  return { missing, extra };
}
function firstDivergence(a, b) {
  let i = 0;
  while (i < a.length && i < b.length && a[i] === b[i]) i++;
  const ctx = (w) => w.slice(Math.max(0, i - 8), i + 12).join(' ');
  return `at word ${i}: baseline "...${ctx(a)}..." | build "...${ctx(b)}..."`;
}

// ---------- site-level ----------
const basePages = walk(BASE).sort();
const distPages = walk(DIST).sort();
const bset = new Set(basePages), dset = new Set(distPages);
for (const p of basePages) if (!dset.has(p)) diff(p, 'path', `missing from the build: ${p}`);
for (const p of distPages) if (!bset.has(p) && !EXPECTED_NEW.has(p)) diff(p, 'path', `new page not in the baseline: ${p}`);

const locs = (f) => (fs.existsSync(f) ? [...fs.readFileSync(f, 'utf8').matchAll(/<loc>([^<]*)<\/loc>/g)].map((m) => m[1]).sort() : null);
{
  const a = locs(path.join(BASE, 'sitemap.xml')), b = locs(path.join(DIST, 'sitemap.xml'));
  if (!b) diff('sitemap.xml', 'sitemap', 'missing from the build');
  else {
    const { missing, extra } = multisetDiff(a, b);
    for (const m of missing) diff('sitemap.xml', 'sitemap', `URL missing: ${m}`);
    for (const e of extra) diff('sitemap.xml', 'sitemap', `URL added: ${e}`);
  }
}
for (const f of ['robots.txt', '_redirects']) {
  const a = fs.readFileSync(path.join(BASE, f)), bp = path.join(DIST, f);
  if (!fs.existsSync(bp)) diff(f, 'bytes', 'missing from the build');
  else if (!a.equals(fs.readFileSync(bp))) diff(f, 'bytes', 'not byte-identical');
}

// ---------- per page ----------
const META = ['description', 'robots', 'og:title', 'og:description', 'og:image', 'og:url', 'og:type', 'twitter:card', 'twitter:image'];
let killHits = 0;
let dashes = 0;
for (const p of distPages) {
  if (p.startsWith('admin/')) continue;
  const d = load(path.join(DIST, p));
  const vis = norm(visibleText(d.querySelector('body'))).toLowerCase();
  for (const k of KILL) if (vis.includes(k)) { killHits++; diff(p, 'killlist', `"${k}" in visible text`); }
  dashes += (vis.match(/—/g) || []).length;
  if (!d.toString().includes(GA4)) diff(p, 'ga4', 'GA4 ID missing');
}

for (const p of basePages) {
  if (!dset.has(p) || p.startsWith('admin/')) continue;
  const a = load(path.join(BASE, p)), b = load(path.join(DIST, p));

  // Intended additions (handoff section 7's list) carry data-parity-add="<key>" in the build.
  // Each key must be in parity-allow.json (check "added"); the marked elements are then left out
  // of every comparison below, so they can never hide a change to the baseline content.
  const added = b.querySelectorAll('[data-parity-add]');
  for (const k of new Set(added.map((n) => n.getAttribute('data-parity-add')))) diff(p, 'added', k);
  for (const n of added) n.remove();

  const ta = norm(a.querySelector('title')?.textContent), tb = norm(b.querySelector('title')?.textContent);
  if (ta !== tb) diff(p, 'title', `"${ta}" -> "${tb}"`);
  for (const k of META) {
    const va = decode(meta(a, k)), vb = decode(meta(b, k));
    if (va !== vb) diff(p, `meta:${k}`, `"${va}" -> "${vb}"`);
  }
  const ca = a.querySelector('link[rel="canonical"]')?.getAttribute('href') ?? null;
  const cb = b.querySelector('link[rel="canonical"]')?.getAttribute('href') ?? null;
  if (ca !== cb) diff(p, 'canonical', `"${ca}" -> "${cb}"`);

  const h1a = a.querySelectorAll('h1').map((h) => norm(visibleText(h)));
  const h1b = b.querySelectorAll('h1').map((h) => norm(visibleText(h)));
  if (h1b.length !== 1) diff(p, 'h1', `${h1b.length} H1 elements in the build`);
  if (h1a.join(' / ') !== h1b.join(' / ')) diff(p, 'h1', `"${h1a.join(' / ')}" -> "${h1b.join(' / ')}"`);

  const hs = (doc) => doc.querySelectorAll('h2, h3').map((h) => `${h.rawTagName.toLowerCase()}: ${norm(visibleText(h))}`);
  const ha = hs(a), hb = hs(b);
  if (p === 'index.html') {
    const { missing, extra } = multisetDiff(ha, hb);
    for (const m of missing) diff(p, 'headings', `missing ${m}`);
    for (const e of extra) diff(p, 'headings', `added ${e}`);
  } else if (ha.join('\n') !== hb.join('\n')) {
    const { missing, extra } = multisetDiff(ha, hb);
    if (!missing.length && !extra.length) diff(p, 'headings', 'same H2/H3 texts in a different order');
    for (const m of missing) diff(p, 'headings', `missing ${m}`);
    for (const e of extra) diff(p, 'headings', `added ${e}`);
  }

  const la = ldOf(a), lb = ldOf(b);
  if (la.length !== lb.length) diff(p, 'jsonld', `${la.length} blocks -> ${lb.length} blocks`);
  la.forEach((x, i) => { if (x !== lb[i]) diff(p, 'jsonld', `block ${i + 1} differs`); });

  const ma = a.querySelector('main'), mb = b.querySelector('main');
  if (!mb) { diff(p, 'main', 'no <main> in the build'); continue; }

  const { missing: lostLinks } = multisetDiff(linksIn(p, [ma]), linksIn(p, [mb]));
  for (const m of lostLinks) diff(p, 'link', `main link missing: ${m}`);

  const ca2 = chrome(a), cb2 = chrome(b);
  for (const [part, x, y] of [['header', ca2.head, cb2.head], ['footer', ca2.foot, cb2.foot]]) {
    const { missing, extra } = multisetDiff(linksIn(p, x), linksIn(p, y));
    for (const m of missing) diff(p, `${part}-links`, `missing ${m}`);
    for (const e of extra) diff(p, `${part}-links`, `added ${e}`);
  }

  const imgs = (m) => m.querySelectorAll('img').map((i) => `${target(p, i.getAttribute('src'))} | ${norm(i.getAttribute('alt') ?? '')}`);
  const { missing: lostImgs } = multisetDiff(imgs(ma), imgs(mb));
  for (const m of lostImgs) diff(p, 'image', `main image missing: ${m}`);

  const wa = words(visibleText(ma)), wb = words(visibleText(mb));
  if (p === 'index.html') {
    const wa = words(blockText(ma)), wb = words(blockText(mb));
    // Home (handoff section 5) moves whole sections (Why above Services, the stats under Why, the
    // hero's body paragraph into Why), so the page-wide word order cannot match. Instead: the same
    // words, the same number of times; and every baseline text block (each element with text of
    // its own, e.g. a paragraph, heading, list item, label) appears word for word, unbroken.
    const { missing, extra } = multisetDiff(wa, wb);
    for (const m of missing) diff(p, 'text', `word missing: ${m}`);
    for (const e of extra) diff(p, 'text', `word added: ${e}`);
    const hay = ` ${wb.join(' ')} `, hayLoose = ` ${words(blockText(mb, true)).join(' ')} `;
    const blocks = ma.querySelectorAll('*').filter((el) => !['script', 'style', 'noscript', 'template'].includes(el.rawTagName?.toLowerCase())
      && el.childNodes.some((c) => c.nodeType === 3 && norm(c.rawText) !== ''));
    for (const el of blocks) {
      const w = words(blockText(el)), wl = words(blockText(el, true));
      if (w.length && !hay.includes(` ${w.join(' ')} `) && !hayLoose.includes(` ${wl.join(' ')} `)) diff(p, 'text', `block broken or changed: "${w.join(' ')}"`);
    }
  } else if (wa.join(' ') !== wb.join(' ')) diff(p, 'text', firstDivergence(wa, wb));

  if (p === 'contact.html') {
    const fa = a.querySelectorAll('form').map((f) => f.getAttribute('action'));
    const fb = b.querySelectorAll('form').map((f) => f.getAttribute('action'));
    if (fa.join() !== fb.join() || !fb.includes(FORMSPREE)) diff(p, 'formspree', `${fa.join()} -> ${fb.join()}`);
  }
}

// ---------- report ----------
const unused = allow.map((a, i) => (used.has(i) ? null : a)).filter(Boolean);
console.log(`parity: ${basePages.length} baseline pages, ${distPages.length} built pages, ${allow.length} allow entries (${used.size} used)`);
console.log(`parity: kill-list hits ${killHits}; em dashes in visible text ${dashes}`);
for (const u of unused) console.log(`parity: unused allow entry: ${JSON.stringify(u)}`);
if (diffs.length) {
  const byCheck = {};
  for (const d of diffs) byCheck[d.check] = (byCheck[d.check] || 0) + 1;
  for (const d of diffs.slice(0, 200)) console.log(`DIFF ${d.page} [${d.check}] ${d.detail}`);
  if (diffs.length > 200) console.log(`... and ${diffs.length - 200} more`);
  console.log(`parity: FAIL, ${diffs.length} differences ${JSON.stringify(byCheck)}`);
  process.exit(1);
}
console.log('parity: PASS');
