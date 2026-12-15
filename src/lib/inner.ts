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
//   county and town    every H2 gets an id; an empty chapter rail <nav> before the hero that
//                      public/assets/js/motion.js fills from the H2s (no text in the server HTML)
//   media and motion   (Dec 15) the chapter engine (src/lib/chapters.ts) turns the .split column
//                      into full-width chapters; every band gets a surface, media and a waterline
//   service-areas hub  the county map <svg> becomes the NjMap island (same paths, titles, labels)
//   beforeafter        each comparison becomes the BeforeAfter island (same images, alt, labels)
//
// Nothing here may add visible text to <main>: scripts/parity.mjs compares the word sequence.
import type { PageRecord } from './pages';
import { addSrcsets, derivedSet } from './images';
import { prefix } from './paths';
import { chapterize, waterlines, must, panorama, backdrop, illCard, locatorCard, regionOf, regionArt, countyOf, bdBlend, splitAt, type Sf } from './chapters';
import { serviceIcon } from './media';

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
  // Media and motion pass: the hero is the first band, on .sf-sky. Service pages get the droplets
  // backdrop (45%, the 960w copy, not lazy, low priority), county and town pages their region's
  // panorama on the bottom edge. The hero photo settles once; the text rises once (CSS, at load).
  const p = prefix(rec.path);
  const slug = rec.path.replace(/^.*\//, '').replace(/\.html$/, '');
  const holidayHero = heroClass.includes('ph-holiday');
  let heroMedia = '', heroBand = '';
  if (type === 'service' && !holidayHero) { heroMedia = backdrop(p, 'bd-droplets-sky', 45, { hero: true }); heroBand = ` has-bd${bdBlend('sky')}`; }
  if (type === 'county' || type === 'town') {
    const art = regionArt(regionOf(countyOf(rec.path)!));
    heroMedia = panorama(p, art.name, { mirror: art.mirror });
    heroBand = ' has-pano';
  }
  if (type === 'gallery') { heroMedia = backdrop(p, 'bd-wet-pavers', 35, { hero: true }); heroBand = ` has-bd${bdBlend('sky')}`; }
  if (type === 'blog-index') { heroMedia = panorama(p, 'ill-main-street'); heroBand = ' has-pano'; }
  // An illustration card at right in the hero (services hub; Contact from 1024px).
  const HERO_ILL: Record<string, string> = { 'services-hub': 'ill-equipment', contact: 'ill-estimate' };
  const heroIll = HERO_ILL[type] ? `\n    <div class="ph-ill${type === 'contact' ? ' ph-ill-wide' : ''}">${illCard(p, HERO_ILL[type], { sizes: '(min-width: 1024px) 460px, calc(100vw - 40px)' })}</div>` : '';
  if (heroIll) heroClass += ' ph-has-ill';
  html = html.replace(/<section class="page-hero">\s*(?:<span class="glow-top" aria-hidden="true"><\/span>\s*)?<div class="container">([\s\S]*?)<\/div>\s*<\/section>/, (_m, inner) => {
    const hero = `<section class="${holidayHero ? '' : 'band '}page-hero ph${holidayHero ? '' : ' sf-sky'}${heroClass}${heroBand}">${heroMedia}\n  <span class="ph-circle" aria-hidden="true"></span>\n  <div class="container ph-grid">\n    <div class="ph-text">${inner}</div>${photo ? `\n    <figure class="ph-photo" data-surface>${photo}</figure>` : ''}${heroIll}\n  </div>\n</section>`;
    // The in-season Christmas hero stays the rounded ink card; the sky band is a wrapper around it.
    return holidayHero ? `<div class="band ph-band sf-sky">\n${hero}\n</div>` : hero;
  });
  must(html.includes('page-hero ph'), `no page hero on ${rec.path}`);

  // ---------- County and town pages: H2 ids and the chapter rail ----------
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
    // The chapter rail (section 6, point 3): a sticky dock before the hero, empty in the server HTML;
    // motion.js fills it with one chip per H2 and the Free Estimate button, and shows it once the hero
    // has scrolled away. Without JavaScript it stays hidden and nothing depends on it.
    html = `<div class="rail-dock">\n  <nav class="chapter-rail" aria-label="On this page" hidden><div class="container rail-inner"><ul class="rail-chips"></ul></div><span class="mo-progress" aria-hidden="true"></span></nav>\n</div>\n` + html;
  }

  // ---------- The chapter engine (service, county, town, About) ----------
  if (['service', 'county', 'town', 'about'].includes(type)) html = chapterize({ path: rec.path, type, p, slug }, html);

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

  html = restBands(rec, html, p);
  html = surfaceSections(rec, html, p);
  html = waterlines(html, rec.path);
  return { html, preload, sliders, map };
}

// ---------- About, Contact, FAQ, Gallery, Before & After: their own bands (section 7, "The rest") ----------
// One section holding several groups becomes one band per group; the words and their order stay.
function groupBands(html: string, groupCls: string, path: string, band: (g: string, i: number) => string): string {
  const re = new RegExp(`<section class="section">\\s*<div class="container">((?:\\s|<!--[\\s\\S]*?-->)*<div class="${groupCls}">[\\s\\S]*?)<\\/div>\\s*<\\/section>`);
  const m = html.match(re);
  must(m, `no ${groupCls} groups on ${path}`);
  const parts = splitAt(m[1], 'div');
  must(!parts[0].replace(/<!--[\s\S]*?-->/g, '').trim(), `content before the ${groupCls} groups on ${path}`);
  const groups = parts.slice(1);
  must(groups.every((g) => g.startsWith(`<div class="${groupCls}`)), `unexpected block among the ${groupCls} groups on ${path}`);
  return html.replace(m[0], groups.map((g, i) => band(g.trim(), i)).join('\n\n'));
}
const GALLERY_ICON: Record<string, string> = {
  'Soft House Washes': 'soft-house-wash', 'Driveways, Patios &amp; Sidewalks': 'driveway-patio-cleaning', 'Decks &amp; Pavers': 'deck-paver-cleaning',
  'Gutters &amp; Downspouts': 'gutter-cleaning', 'Solar Panels': 'solar-panel-cleaning', 'Dryer Vents': 'dryer-vent-cleaning',
  'Commercial Work': 'commercial-building-wash', 'School &amp; Institutional Cleaning': 'commercial-building-wash', 'Christmas Lights': 'christmas-light-installation',
};
function restBands(rec: PageRecord, html: string, p: string): string {
  const type = rec.type;
  if (type === 'about') {
    // The values grid is the cobalt statement band.
    const v = html.match(/<section class="section alt">(\s*<div class="container">\s*<div class="section-head">[\s\S]*?class="feature-grid"[\s\S]*?)<\/section>/);
    must(v, 'no values grid on About');
    html = html.replace(v[0], `<section class="band section sf-cobalt has-bd bd-dark statement">${backdrop(p, 'bd-ripple-cobalt', 30)}${v[1]}</section>`);
    // "Saddle Brook Roots, Statewide Reach" on sky with the regions locator; "Where D&J Is Headed" on white with the neighborhood.
    const r = html.match(/<section class="section">\s*<div class="container">\s*<div class="prose u-maxw-840">([\s\S]*?)<\/div>\s*<\/div>\s*<\/section>/);
    must(r, 'no roots section on About');
    const parts = splitAt(r[1], 'h2');
    must(parts.length === 3, `About roots: expected two H2s, got ${parts.length - 1}`);
    const roots = (parts[0] + parts[1]).trim(), headed = parts[2].trim();
    html = html.replace(r[0], `<section class="band chapter sf-sky" data-kind="where">\n  <div class="container ch-where"><div class="ch-media">${locatorCard('regions', undefined, 'ch-loc')}</div><div class="ch-text">${roots}</div></div>\n</section>\n\n<section class="band chapter sf-white" data-kind="plain">\n  <div class="container ch-duo"><div class="ch-text">${headed}</div><div class="ch-media">${illCard(p, 'ill-neighborhood', { cls: 'ch-ill' })}</div></div>\n</section>`);
  }
  if (type === 'contact') {
    // The form on a light band with the droplets at 40%. Nothing in or near the form moves after load.
    const m = html.match(/<section class="section">(\s*<div class="container">\s*<div class="contact-grid">)/);
    must(m, 'no contact grid on Contact');
    html = html.replace(m[0], `<section class="band section sf-wash has-bd bd-still contact-band">${backdrop(p, 'bd-droplets-sky', 40)}${m[1]}`);
  }
  if (type === 'faq') {
    const ills = ['ill-equipment', 'ill-estimate', 'ill-two-crews'];
    const sfs: Sf[] = ['white', 'wash', 'white'];
    html = groupBands(html, 'faq-section', rec.path, (g, i) => {
      must(i < 3, 'more than three FAQ groups');
      return `<section class="band section sf-${sfs[i]} faq-band">\n  <div class="container"><div class="faq-cols"><div class="faq-main">${g}</div><div class="faq-side"><div class="ch-stick">${illCard(p, ills[i], { cls: 'faq-ill', sizes: '(min-width: 1024px) 400px, 1px' })}</div></div></div></div>\n</section>`;
    });
  }
  if (type === 'gallery') {
    html = groupBands(html, 'gallery-section', rec.path, (g, i) => {
      const out = g.replace(/<h2>([^<]*)<\/h2>/, (_m, t) => {
        const slug = GALLERY_ICON[t];
        must(slug, `no icon for the gallery section "${t}"`);
        return `<h2 class="gal-h">${serviceIcon(slug, 'svc-ic gal-ic')}${t}</h2>`;
      }).replace('<div class="photo-grid">', '<div class="photo-grid" data-surface-group>');
      return `<section class="band section sf-${i % 2 ? 'wash' : 'white'} gallery-band">\n  <div class="container">${out}</div>\n</section>`;
    });
  }
  if (type === 'beforeafter') {
    const st = html.match(/<section class="container">(\s*<div class="stats[^"]*">[\s\S]*?)<\/section>/);
    must(st, 'no stats on Before & After');
    html = html.replace(st[0], `<section class="band section sf-cobalt has-bd bd-dark statement stats-band">${backdrop(p, 'bd-ripple-cobalt', 30)}\n  <div class="container">${st[1]}</div>\n</section>`);
    const ba = html.match(/<section class="section">(\s*<div class="container">\s*<div class="section-head">[\s\S]*?<div class="ba-grid">)/);
    must(ba, 'no slider grid on Before & After');
    html = html.replace(ba[0], `<section class="band section sf-deep has-bd bd-dark ba-band">${backdrop(p, 'bd-deep-water', 45)}${ba[1]}`);
  }
  return html;
}

// ---------- Every other band: its surface and media (section 7) ----------
type Role = 'related' | 'cta' | 'faq' | 'top' | 'nearby' | 'other';
function roleOf(sec: string): Role {
  if (/class="cta-banner"/.test(sec)) return 'cta';
  if (/class="related"/.test(sec)) return 'related';
  if (/<section[^>]*id="faq"/.test(sec)) return 'faq';
  if (/<section class="section nearby"/.test(sec)) return 'nearby';
  if (/class="service-grid"/.test(sec) && /class="section-head"/.test(sec)) return 'top';
  return 'other';
}
const ROLE_SF: Record<string, Partial<Record<Role, Sf>>> = {
  service: { related: 'white', cta: 'wash' },
  county: { top: 'wash', faq: 'white', cta: 'sky', nearby: 'wash' },
  'services-hub': { top: 'wash', cta: 'white' },
  'area-hub': { cta: 'sky' },
  about: { cta: 'wash' },
  contact: {},
  faq: { cta: 'wash' },
  gallery: { cta: 'wash' },
  beforeafter: { cta: 'wash' },
  'blog-index': { other: 'wash' },
};
// Bands known by their id (the service areas hub, section 7): surface and the panorama on the bottom edge.
const ID_SF: Record<string, Record<string, { sf: Sf; pano?: [string, boolean] }>> = {
  'area-hub': {
    map: { sf: 'white' },
    'north-jersey': { sf: 'wash', pano: ['ill-neighborhood', false] },
    'central-jersey': { sf: 'white', pano: ['ill-main-street', false] },
    'jersey-shore': { sf: 'sky', pano: ['ill-shore', false] },
    'south-jersey': { sf: 'white', pano: ['ill-neighborhood', true] },
    'bergen-towns': { sf: 'wash' },
    'town-pages': { sf: 'white' },
  },
  'services-hub': { 'all-services': { sf: 'wash' } },
};
ROLE_SF.town = ROLE_SF.county;

function surfaceSections(rec: PageRecord, html: string, p: string): string {
  const table = ROLE_SF[rec.type] || {};
  let prev: Sf | null = null;
  return html.replace(/<section class="(section(?: alt)?(?: nearby)?(?: region-section)?|container)"((?: id="[^"]*")?)>([\s\S]*?)<\/section>|<(section|div) class="band [^"]*\bsf-(\w+)/g, (whole, cls, id, body, _el, bandSf) => {
    if (bandSf) { prev = bandSf as Sf; return whole; }
    const role = roleOf(whole);
    const byId = ID_SF[rec.type]?.[(id.match(/id="([^"]*)"/) || [])[1]];
    let sf: Sf = byId?.sf ?? table[role] ?? (/\balt\b/.test(cls) ? 'wash' : 'white');
    if (sf === prev) sf = sf === 'white' ? 'wash' : 'white';
    prev = sf;
    let inner = body;
    let extra = '';
    if (role === 'cta') {
      // The rounded gradient card keeps its shape and gets a water texture inside.
      const bd = rec.type === 'service' || rec.type === 'services-hub' ? backdrop(p, 'bd-ripple-cobalt', 25) : backdrop(p, 'bd-deep-water', 40);
      inner = inner.replace('<div class="cta-banner">', `<div class="cta-banner has-bd bd-dark">${bd}`);
    }
    if (role === 'faq' && (rec.type === 'county' || rec.type === 'town')) {
      const m = inner.match(/^(\s*<div class="container">)([\s\S]*)(<\/div>\s*)$/);
      must(m, `faq section shape on ${rec.path}`);
      inner = `${m[1]}<div class="faq-cols"><div class="faq-main">${m[2]}</div><div class="faq-side"><div class="ch-stick">${illCard(p, 'ill-equipment', { cls: 'faq-ill', sizes: '(min-width: 1024px) 400px, 1px' })}</div></div></div>${m[3]}`;
      extra = ' faq-band';
    }
    if (byId?.pano) { inner += panorama(p, byId.pano[0], { mirror: byId.pano[1] }); extra += ' has-pano'; }
    const rest = cls.replace(/^section|^container/, '').replace(/\balt\b/, '').replace(/\s+/g, ' ').trim();
    const base = cls.startsWith('container') ? 'section stats-band' : 'section';
    return `<section class="band ${base}${rest ? ` ${rest}` : ''} sf-${sf}${extra}"${id}>${inner}</section>`;
  });
}
