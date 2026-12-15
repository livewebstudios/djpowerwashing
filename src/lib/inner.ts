// Session 3: the Home Base inner-page kit, applied to the ported fragments at build time.
//
// The fragments in src/port/ stay exactly as Session 1 extracted them (the words, links, images
// and heading order are the SEO record). This module only adds wrappers, classes and ids, moves an
// existing photo into the page hero, and swaps two interactive pieces for React islands whose
// server HTML carries the same text:
//
//   every inner page   page hero: sky hero with a soft circle, text column, optional photo column
//   service pages      the page's own service photo moves from "You Might Also Need" into the hero;
//                      the Christmas page in season uses its Christmas photo and the ink holiday hero
//   "Where We Work"    the four region lines become region tiles (class + region per line)
//   county and town    every H2 gets an id; the aside column gets an empty jump-list <nav> that
//                      public/assets/js/inner.js fills from the H2s (no text in the server HTML)
//   service-areas hub  the county map <svg> becomes the NjMap island (same paths, titles, labels)
//   beforeafter        each comparison becomes the BeforeAfter island (same images, alt, labels)
//
// Nothing here may add visible text to <main>: scripts/parity.mjs compares the word sequence.
import type { PageRecord } from './pages';
import { addSrcsets, derivedSet } from './images';

export interface SliderProps {
  before: { src: string; alt: string; width: number; height: number };
  after: { src: string; alt: string; width: number; height: number };
  label: string;
  knob: string;
  wide: boolean;   // the full-width tile (commercial)
}
export interface MapCounty { slug: string; region: string; href: string; label: string; d: string }
export interface MapLabel { x: string; y: string; anchor: string; cls: string; county: string; text: string }
export interface MapProps { viewBox: string; width: string; height: string; title: string; titleId: string; counties: MapCounty[]; labels: MapLabel[]; hq: string }

export interface InnerResult {
  html: string;
  preload: string[];            // extra images to preload (site-root paths)
  sliders: SliderProps[];       // <!--ASTRO:Slider0--> ...
  map: MapProps | null;         // <!--ASTRO:NjMap-->
}

const attr = (tag: string, name: string) => (tag.match(new RegExp(`\\s${name}="([^"]*)"`)) || [])[1] ?? '';
const decode = (s: string) => s.replace(/&amp;/g, '&').replace(/&#9733;/g, '★').replace(/&middot;/g, '·').replace(/&rarr;/g, '→');
const slugify = (s: string) => decode(s.replace(/<[^>]+>/g, '')).toLowerCase().replace(/&/g, ' and ').replace(/[^a-z0-9]+/g, '-').replace(/^-+|-+$/g, '');
const rootPath = (src: string) => src.replace(/^(\.\.\/)+/, '');

function must(cond: unknown, msg: string): asserts cond { if (!cond) throw new Error(`inner.ts: ${msg}`); }

export function transformInner(rec: PageRecord, input: string, opts: { inSeason: boolean }): InnerResult {
  let html = input;
  const preload: string[] = [];
  const sliders: SliderProps[] = [];
  let map: MapProps | null = null;
  const type = rec.type;

  // ---------- Service pages: the hero photo ----------
  let photo = '';
  let heroClass = '';
  if (type === 'service') {
    const holiday = opts.inSeason && rec.path === 'services/christmas-light-installation.html';
    if (holiday) {
      // The Christmas photo (Session 0) moves from the article into the ink holiday hero.
      const m = html.match(/<figure class="season-photo">\s*(<img[^>]*>)\s*<\/figure>/);
      must(m, `no season photo on ${rec.path}`);
      html = html.replace(m[0], '');
      const img = m[1];
      const src = attr(img, 'src');
      photo = img
        .replace(' loading="lazy"', '')
        .replace('<img ', `<img fetchpriority="high" decoding="async" srcset="${derivedSet(src, +attr(img, 'width'))}" sizes="(min-width: 1200px) 560px, (min-width: 900px) 42vw, calc(100vw - 40px)" `);
      // No preload: the browser picks 720w or 1408w from srcset; fetchpriority does the rest.
      heroClass = ' ph-has-photo ph-wide ph-holiday';
    } else {
      // The page's own service photo (426 x 285) moves out of "You Might Also Need".
      const m = html.match(/<div class="split">\s*(<img[^>]*class="img-card"[^>]*>)/);
      must(m, `no service photo on ${rec.path}`);
      html = html.replace(m[0], '<div class="related">');
      const img = m[1];
      photo = img.replace(' loading="lazy"', '').replace(' class="img-card"', '').replace('<img ', '<img fetchpriority="high" decoding="async" ');
      preload.push(rootPath(attr(img, 'src')));
      heroClass = ' ph-has-photo';
    }
    // "Where We Work": four region lines become region tiles.
    html = html.replace(/(<!-- S3:where-we-work -->[\s\S]*?)<ul class="svc-list">([\s\S]*?)(<\/ul>\s*<!-- \/S3:where-we-work -->)/, (_m, a, list, z) => {
      const tiles = list.replace(/<li><a href="([^"]*#(north|central|south)-jersey|[^"]*#jersey-(shore))"/g, (_x: string, href: string, r1: string, r2: string) => `<li class="where-tile r-${r1 || r2}"><a href="${href}"`);
      return `${a}<ul class="svc-list where-tiles">${tiles}${z}`;
    });
  }

  // ---------- Page hero (every inner page) ----------
  html = html.replace(/<section class="page-hero">\s*(?:<span class="glow-top" aria-hidden="true"><\/span>\s*)?<div class="container">([\s\S]*?)<\/div>\s*<\/section>/, (_m, inner) =>
    `<section class="page-hero ph${heroClass}">\n  <span class="ph-circle" aria-hidden="true"></span>\n  <div class="container ph-grid">\n    <div class="ph-text">${inner}</div>${photo ? `\n    <figure class="ph-photo">${photo}</figure>` : ''}\n  </div>\n</section>`);
  must(html.includes('class="page-hero ph'), `no page hero on ${rec.path}`);

  // ---------- County and town pages: H2 ids and the jump list ----------
  if (type === 'county' || type === 'town') {
    const used = new Set<string>([...html.matchAll(/\sid="([^"]+)"/g)].map((m) => m[1]));
    html = html.replace(/<h2(\s+class="[^"]*")?>([\s\S]*?)<\/h2>/g, (_m, cls = '', text) => {
      // Town pages link to "<county>.html#towns"; on counties without that id (Essex, Ocean, Union:
      // pre-existing broken anchors) the towns H2 takes it.
      let id = !used.has('towns') && /Towns We Serve/.test(text) ? 'towns' : slugify(text).slice(0, 60).replace(/-+$/, '');
      let n = 2;
      while (used.has(id)) id = `${slugify(text).slice(0, 56)}-${n++}`;
      used.add(id);
      return `<h2${cls} id="${id}">${text}</h2>`;
    });
    const before = html;
    html = html.replace(/(<aside class="aside-card">[\s\S]*?<\/aside>)/, '<div class="aside-col">\n        <nav class="jump-list" aria-label="On this page" hidden></nav>\n        $1\n      </div>');
    must(html !== before, `no aside on ${rec.path}`);
  }

  // ---------- Service areas hub: the county map island ----------
  if (type === 'area-hub') {
    const m = html.match(/<svg ([^>]*)>\s*<title id="([^"]+)">([^<]*)<\/title>([\s\S]*?)<\/svg>/);
    must(m, 'no map on the hub');
    const svgTag = `<svg ${m[1]}>`;
    const body = m[4];
    const counties: MapCounty[] = [...body.matchAll(/<a class="nj-county r-(\w+)" href="([^"]+)" aria-label="([^"]+)" data-county="([^"]+)"><title>[^<]*<\/title><path d="([^"]+)"\/?>(?:<\/path>)?<\/a>/g)]
      .map((x) => ({ region: x[1], href: x[2], label: decode(x[3]), slug: x[4], d: x[5] }));
    const labels: MapLabel[] = [...body.matchAll(/<text x="([^"]+)" y="([^"]+)" text-anchor="([^"]+)" class="nj-label ([^"]+)" data-county="([^"]+)">([^<]*)<\/text>/g)]
      .map((x) => ({ x: x[1], y: x[2], anchor: x[3], cls: x[4], county: x[5], text: decode(x[6]) }));
    const hq = (body.match(/<g class="nj-hq" aria-hidden="true">([\s\S]*?)<\/g>/) || [])[1] || '';
    must(counties.length === 21 && labels.length === 21 && hq, `map parse: ${counties.length} counties, ${labels.length} labels`);
    map = { viewBox: attr(svgTag, 'viewBox'), width: attr(svgTag, 'width'), height: attr(svgTag, 'height'), titleId: m[2], title: decode(m[3]), counties, labels, hq };
    html = html.replace(m[0], '<!--ASTRO:NjMap-->');
  }

  // ---------- Before & After: slider islands ----------
  if (type === 'beforeafter') {
    html = html.replace(/<div class="comparison" data-slider>([\s\S]*?)<span class="handle-icon">([^<]*)<\/span><\/div>\s*<\/div>\s*<\/div>/g, (_m, inner, knob, offset: number, whole: string) => {
      const imgs = [...inner.matchAll(/<img[^>]*>/g)].map((x) => x[0]);
      const pick = (cls: string) => {
        const t = imgs.find((i) => i.includes(cls));
        must(t, `slider image ${cls}`);
        return { src: attr(t, 'src'), alt: decode(attr(t, 'alt')), width: +attr(t, 'width'), height: +attr(t, 'height') };
      };
      must(/<span class="lbl lbl-b">Before<\/span>\s*<span class="lbl lbl-a">After<\/span>/.test(inner), 'slider labels');
      const before = pick('ba-img-before'), after = pick('ba-img-after');
      const i = sliders.length;
      const badges = [...whole.slice(0, offset).matchAll(/<span class="svc-badge">([^<]*)<\/span>/g)];
      const name = badges.length ? decode(badges[badges.length - 1][1]) : 'Before and after';
      const tiles = [...whole.slice(0, offset).matchAll(/<div class="ba-tile( grid-wide)?">/g)];
      const wide = !!(tiles.length && tiles[tiles.length - 1][1]);
      sliders.push({ before, after, knob, wide, label: `${name}, before and after: drag or use the arrow keys to compare` });
      return `<!--ASTRO:Slider${i}-->`;
    });
    must(sliders.length === 5, `expected 5 sliders, got ${sliders.length}`);
  }

  // ---------- Gallery: srcset on the 1376px before and after photos shown as tiles ----------
  if (type === 'gallery') html = addSrcsets(html, '(min-width: 1360px) 318px, (min-width: 1100px) 24vw, (min-width: 768px) 32vw, 48vw');

  return { html, preload, sliders, map };
}
