// D&J Power Washing: one-time port tool (Session 1 T4).
//
// Walks the built static site (the parity baseline, `_handoff/baseline/` by default) and, for
// every page except the blog posts (those come from _content/posts.json), writes:
//   src/port/<path>.html  the inner HTML of <main>, word for word
//   src/port/<path>.json  the page record: title, description, robots, canonical, Open Graph and
//                         Twitter tags in order, JSON-LD blocks, page type, the header phone
//                         region, body class, head extras and the scripts after the footer.
// Internal paths inside a fragment stay exactly as written (they are already relative to the
// page's own folder, and Astro writes the page to the same folder).
//
// Seasonal markup inside <main> becomes a placeholder the page route fills with a season
// component: <!--ASTRO:SeasonBand-->, <!--ASTRO:SeasonPill-->, <!--ASTRO:SeasonCallout-->.
// The blog index list between the BUILD:POSTS markers becomes <!--ASTRO:BlogList-->.
//
// Usage (repo root): node scripts/extract.mjs [baselineDir]

import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const BASE = path.resolve(ROOT, process.argv[2] || '_handoff/baseline');
const OUT = path.join(ROOT, 'src/port');

const unesc = (s) => s
  .replace(/&quot;/g, '"').replace(/&#39;/g, "'").replace(/&lt;/g, '<').replace(/&gt;/g, '>')
  .replace(/&amp;/g, '&');

function walk(dir = '', out = []) {
  for (const e of fs.readdirSync(path.join(BASE, dir), { withFileTypes: true })) {
    const rel = dir ? `${dir}/${e.name}` : e.name;
    if (e.isDirectory()) { if (e.name !== 'admin') walk(rel, out); }
    else if (e.name.endsWith('.html')) out.push(rel);
  }
  return out;
}

function pageType(rel) {
  if (rel === 'index.html') return 'home';
  if (rel === 'services.html') return 'services-hub';
  if (rel.startsWith('services/')) return 'service';
  if (rel === 'service-areas.html') return 'area-hub';
  if (/^service-areas\/[a-z-]+-county-nj\.html$/.test(rel)) return 'county';
  if (rel.startsWith('service-areas/')) return 'town';
  if (rel === 'blog/index.html') return 'blog-index';
  return rel.replace(/\.html$/, ''); // about, contact, faq, gallery, beforeafter
}

// Resolve a path written relative to `rel`'s folder to a path from the site root.
const fromRoot = (rel, u) => path.posix.normalize(path.posix.join(path.posix.dirname(rel), u));

function extract(rel, html) {
  const head = html.match(/<head>([\s\S]*?)<\/head>/)[1];
  const attr = (re) => { const m = head.match(re); return m ? unesc(m[1]) : null; };

  const rec = { path: rel, type: pageType(rel) };
  rec.title = unesc(head.match(/<title>([\s\S]*?)<\/title>/)[1]);
  rec.description = attr(/<meta name="description" content="([^"]*)"/);
  rec.robots = attr(/<meta name="robots" content="([^"]*)"/);
  rec.canonical = attr(/<link rel="canonical" href="([^"]*)"/);

  // Open Graph, article and Twitter tags, in document order.
  rec.meta = [...head.matchAll(/<meta (property|name)="((?:og|article|twitter):[^"]*)" content="([^"]*)">/g)]
    .map((m) => ({ [m[1]]: m[2], content: unesc(m[3]) }));

  rec.jsonld = [...head.matchAll(/<script type="application\/ld\+json">([\s\S]*?)<\/script>/g)]
    .map((m) => JSON.parse(m[1]));

  rec.preload = [...head.matchAll(/<link rel="preload" as="image" href="([^"]*)">/g)].map((m) => fromRoot(rel, m[1]));

  // Anything else page-specific in the head (Home: Search Console verification, Netlify Identity).
  rec.headExtra = [];
  if (/<meta name="google-site-verification"/.test(head)) {
    rec.headExtra.push({ meta: 'google-site-verification', content: attr(/<meta name="google-site-verification" content="([^"]*)"/) });
  }
  if (head.includes('netlify-identity-widget.js')) rec.headExtra.push({ script: 'https://identity.netlify.com/v1/netlify-identity-widget.js' });

  const body = html.match(/<body([^>]*)>/)[1];
  const cls = body.match(/class="([^"]*)"/);
  rec.bodyClass = cls ? cls[1] : null;

  const chrome = html.slice(html.indexOf('<body'), html.indexOf('<main'));
  const tel = chrome.match(/<a href="tel:(\d+)" class="header-phone"/)[1];
  rec.phone = tel === '2019178510' ? 'north' : 'south';

  // Scripts after the footer, other than main.js: external (site-root path) or inline.
  const tail = html.slice(html.indexOf('</footer>'));
  rec.scripts = [];
  for (const m of tail.matchAll(/<script(?: src="([^"]*)")?>([\s\S]*?)<\/script>/g)) {
    if (m[1]) {
      const p = fromRoot(rel, m[1]);
      if (p !== 'assets/js/main.js') rec.scripts.push({ src: p });
    } else rec.scripts.push({ inline: m[2] });
  }

  let main = html.slice(html.indexOf('<main id="main">') + '<main id="main">'.length, html.indexOf('</main>'));
  main = main
    .replace(/<!-- SEASON:BAND:START -->[\s\S]*?<!-- SEASON:BAND:END -->/, '<!--ASTRO:SeasonBand-->')
    .replace(/<span class="season-pill" data-until="[^"]*">Booking Now<\/span>/, '<!--ASTRO:SeasonPill-->')
    .replace(/<!-- SEASON:CALLOUT:START -->[\s\S]*?<!-- SEASON:CALLOUT:END -->/, '<!--ASTRO:SeasonCallout-->')
    .replace(/(<!-- BUILD:POSTS:START -->)[\s\S]*?(<!-- BUILD:POSTS:END -->)/, '<!--ASTRO:BlogList-->');
  if (/data-until=/.test(main)) throw new Error(`${rel}: seasonal markup left in the fragment`);
  return { rec, main };
}

let n = 0;
fs.rmSync(OUT, { recursive: true, force: true });
for (const rel of walk().sort()) {
  const html = fs.readFileSync(path.join(BASE, rel), 'utf8');
  if (rel.startsWith('blog/') && rel !== 'blog/index.html') continue; // posts render from posts.json
  const { rec, main } = extract(rel, html);
  const base = path.join(OUT, rel.replace(/\.html$/, ''));
  fs.mkdirSync(path.dirname(base), { recursive: true });
  fs.writeFileSync(`${base}.html`, main, 'utf8');
  fs.writeFileSync(`${base}.json`, JSON.stringify(rec, null, 2) + '\n', 'utf8');
  n++;
}
console.log(`extract: ${n} pages from ${path.relative(ROOT, BASE)} into src/port/`);
