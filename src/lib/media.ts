// Media and motion pass (handoff sections 4, 5 and 8): the decorative layer every page shares.
// All of it is markup only, rendered at build time, and none of it carries a visible word:
//
//   mediaImg()     an illustration, panorama or backdrop <img alt="" aria-hidden> with srcset
//   illCard()      an illustration in its rounded frame (the "illustration card")
//   panorama()     a panorama docked on the bottom edge of a band, sliding sideways (drift x)
//   backdrop()     a photographic water texture behind a band (drift y), with the band overlay
//   serviceIcon()  the 12 service icons (24px grid, 2px stroke, currentColor)
//   locator()      the NJ locator: county, town or regions mode, drawn from the hub map's paths
//   waterline()    the 2px line that rides a band's curved top edge and draws once
//
// The Astro components ServiceIcon, Locator and Waterline wrap these for the pages written in
// Astro (Home); the build-time transform (inner.ts) calls them directly.
import fs from 'node:fs';
import path from 'node:path';
import site from '../data/site.json';

const MEDIA = path.resolve('public/images/media');
const have = new Set(fs.existsSync(MEDIA) ? fs.readdirSync(MEDIA) : []);
function need(file: string) { if (!have.has(file)) throw new Error(`media.ts: public/images/media/${file} is missing (run node scripts/media.mjs)`); }

// ---------- images ----------
export type MediaName = string;   // ill-<slug>, ill-neighborhood, bd-deep-water, ...
const SIZE: Record<string, [number, number]> = { ill: [1168, 880], pano: [1344, 752], bd: [1600, 905] };
const PANOS = new Set(['ill-neighborhood', 'ill-main-street', 'ill-shore']);

/** An <img> for a media file. p is the page's relative prefix ('' or '../'). */
export function mediaImg(p: string, name: MediaName, o: { sizes?: string; cls?: string; hero?: boolean } = {}): string {
  const dir = `${p}images/media/`;
  const cls = o.cls ? ` class="${o.cls}"` : '';
  if (name.startsWith('bd-')) {
    need(`${name}-960.jpg`); need(`${name}-1600.jpg`);
    if (o.hero) {
      // Hero backdrops: the 960w copy only, not lazy, low priority. The LCP element stays the hero photo or H1.
      return `<img${cls} src="${dir}${name}-960.jpg" width="960" height="543" alt="" aria-hidden="true" decoding="async" fetchpriority="low">`;
    }
    return `<img${cls} src="${dir}${name}-960.jpg" srcset="${dir}${name}-960.jpg 960w, ${dir}${name}-1600.jpg 1600w" sizes="${o.sizes || '100vw'}" width="960" height="543" alt="" aria-hidden="true" loading="lazy" decoding="async">`;
  }
  need(`${name}.jpg`); need(`${name}-640.jpg`);
  const [w, h] = PANOS.has(name) ? SIZE.pano : SIZE.ill;
  return `<img${cls} src="${dir}${name}.jpg" srcset="${dir}${name}-640.jpg 640w, ${dir}${name}.jpg ${w}w" sizes="${o.sizes || '(min-width: 1024px) 540px, calc(100vw - 40px)'}" width="${w}" height="${h}" alt="" aria-hidden="true" loading="lazy" decoding="async">`;
}

/** The illustration card: rounded frame, 1px sky border, card shadow. Rises once, then drifts 24px. */
export function illCard(p: string, name: MediaName, o: { cls?: string; sizes?: string; drift?: boolean } = {}): string {
  return `<figure class="ill-card${o.cls ? ` ${o.cls}` : ''}" aria-hidden="true" data-surface><div class="ill-frame"${o.drift === false ? '' : ' data-drift="card"'}>${mediaImg(p, name, { sizes: o.sizes })}</div></figure>`;
}

/** A panorama docked on a band's bottom edge (the band needs class has-pano). */
export function panorama(p: string, name: MediaName, o: { mirror?: boolean } = {}): string {
  return `<div class="pano${o.mirror ? ' pano-m' : ''}" aria-hidden="true">${mediaImg(p, name, { cls: 'pano-img', sizes: '(min-width: 768px) 104vw, 640px' })}</div>`;
}

/** A backdrop behind a band's content (the band needs class has-bd). op: the opacity, in percent. */
export function backdrop(p: string, name: MediaName, op: number, o: { hero?: boolean } = {}): string {
  return `<div class="bd bd-o${op}" aria-hidden="true">${mediaImg(p, name, { cls: 'bd-img', hero: o.hero, sizes: '(min-width: 961px) 1600px, 960px' })}</div>`;
}

// ---------- service icons ----------
const ICON: Record<string, string> = {
  'soft-house-wash': '<path d="M3 11.5 12 4l9 7.5"/><path d="M5.5 10v10h13V10"/><path d="M10 20v-5.5h4V20"/>',
  'driveway-patio-cleaning': '<path d="M9 3h6l5 18H4z"/><path d="M12 7v2M12 12v2.5M12 17.5V20"/>',
  'deck-paver-cleaning': '<rect x="3" y="5" width="18" height="12" rx="1.5"/><path d="M3 9h18M3 13h18M7 17v3M17 17v3"/>',
  'gutter-cleaning': '<path d="M3 6h18"/><path d="M4 6v3a3 3 0 0 0 3 3h10a3 3 0 0 0 3-3V6"/><path d="M8 15.5 7.2 17M12 15.5l-.8 1.5M16 15.5l-.8 1.5"/>',
  'window-cleaning': '<rect x="5" y="3.5" width="14" height="16" rx="1.5"/><path d="M12 3.5v16M5 11.5h14M3.5 20.5h17"/>',
  'solar-panel-cleaning': '<path d="M5 5h14l2 10H3z"/><path d="M4 10h16M9.5 5l-1 10M14.5 5l1 10M12 15v4.5M8.5 20h7"/>',
  'commercial-building-wash': '<path d="M3 4.5h18l-1 5H4z"/><path d="M4.5 9.5V20h15V9.5"/><path d="M9.5 20v-5.5h5V20"/>',
  'dryer-vent-cleaning': '<circle cx="12" cy="12" r="8.5"/><path d="M8 9.5h8M7.5 12h9M8 14.5h8"/>',
  'awning-cleaning': '<path d="M4 4h16l1 7H3z"/><path d="M3 11c0 1.4 1 2.4 2.25 2.4S7.5 12.4 7.5 11c0 1.4 1 2.4 2.25 2.4S12 12.4 12 11c0 1.4 1 2.4 2.25 2.4S16.5 12.4 16.5 11c0 1.4 1 2.4 2.25 2.4S21 12.4 21 11"/><path d="M5 13.4V20M19 13.4V20"/>',
  'downspout-jetting': '<path d="M4 4h12v4"/><path d="M12 8v8a4 4 0 0 0 4 4h4"/><path d="M16 8v6.5a1.5 1.5 0 0 0 1.5 1.5H20"/>',
  'christmas-light-installation': '<path d="M2 4.5c3.5 3 6.5 3 10 0s6.5-3 10 0"/><path d="M6 6.8v1.4M12 4.5v1.4M18 6.8v1.4"/><ellipse cx="6" cy="11" rx="2" ry="2.8"/><ellipse cx="12" cy="8.7" rx="2" ry="2.8"/><ellipse cx="18" cy="11" rx="2" ry="2.8"/>',
  'snow-removal': '<path d="M12 3v18M4.2 7.5l15.6 9M4.2 16.5l15.6-9"/><path d="M9.5 4.5 12 7l2.5-2.5M9.5 19.5 12 17l2.5 2.5"/>',
};
export const SERVICE_SLUGS = Object.keys(ICON);

export function serviceIcon(slug: string, cls = 'svc-ic'): string {
  const d = ICON[slug];
  if (!d) throw new Error(`media.ts: no icon for ${slug}`);
  return `<svg class="${cls}" viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">${d}</svg>`;
}

/** The service slug an href points at (any relative prefix), or null. */
export function serviceOf(href: string): string | null {
  const m = href.match(/(?:^|\/)services\/([a-z-]+)\.html$/) || href.match(/^([a-z-]+)\.html$/);
  return m && ICON[m[1]] ? m[1] : null;
}

// ---------- the NJ locator ----------
interface County { slug: string; region: string; d: string; cx: number; cy: number }
let MAP: { viewBox: string; counties: County[]; star: [number, number]; hq: string } | null = null;

function mapData() {
  if (MAP) return MAP;
  const src = fs.readFileSync(path.resolve('src/port/service-areas.html'), 'utf8');
  const svg = src.match(/<svg ([^>]*viewBox="([^"]+)"[^>]*role="group"[^>]*)>([\s\S]*?)<\/svg>/);
  if (!svg) throw new Error('media.ts: no county map in src/port/service-areas.html');
  const counties: County[] = [...svg[3].matchAll(/<a class="nj-county r-(\w+)" href="service-areas\/([a-z-]+)\.html"[^>]*><title>[^<]*<\/title><path d="([^"]+)"/g)].map((m) => {
    const pts = [...m[3].matchAll(/(-?\d+(?:\.\d+)?),(-?\d+(?:\.\d+)?)/g)].map((x) => [+x[1], +x[2]]);
    const cx = pts.reduce((a, q) => a + q[0], 0) / pts.length, cy = pts.reduce((a, q) => a + q[1], 0) / pts.length;
    return { region: m[1], slug: m[2], d: m[3], cx: +cx.toFixed(1), cy: +cy.toFixed(1) };
  });
  const hq = (svg[3].match(/<g class="nj-hq" aria-hidden="true">([\s\S]*?)<\/g>/) || [])[1] || '';
  const c = hq.match(/<circle cx="([\d.]+)" cy="([\d.]+)"/);
  if (counties.length !== 21 || !c) throw new Error(`media.ts: locator parse found ${counties.length} counties`);
  MAP = { viewBox: svg[2], counties, star: [+c[1], +c[2]], hq };
  return MAP;
}

export type LocatorMode = 'county' | 'town' | 'regions';
/** county: a county page slug (bergen-county-nj); for town mode, the town's county. */
export function locator(mode: LocatorMode, county?: string): string {
  const m = mapData();
  const [sx, sy] = m.star;
  const star = `<g class="lmap-star"><circle cx="${sx}" cy="${sy}" r="9"/><path d="M${sx} ${(sy - 6).toFixed(1)}l1.7 3.6 3.9.4-2.9 2.7.8 3.9-3.5-2-3.5 2 .8-3.9-2.9-2.7 3.9-.4z"/></g>`;
  if (mode === 'regions') {
    const order = ['north', 'central', 'shore', 'south'];
    const base = m.counties.map((c) => `<path d="${c.d}"/>`).join('');
    const groups = order.map((r) => `<g class="lmap-r lmap-r-${r}">${m.counties.filter((c) => c.region === r).map((c) => `<path d="${c.d}"/>`).join('')}</g>`).join('');
    return `<svg class="lmap lmap-regions" viewBox="${m.viewBox}" preserveAspectRatio="xMidYMid meet" aria-hidden="true" focusable="false"><g class="lmap-base">${base}</g>${groups}${star}</svg>`;
  }
  const me = m.counties.find((c) => c.slug === county);
  if (!me) throw new Error(`media.ts: locator has no county ${county}`);
  const base = m.counties.map((c) => `<path class="${c.slug === me.slug ? 'lmap-me-base' : c.region === me.region ? 'lmap-reg' : 'lmap-out'}" d="${c.d}"/>`).join('');
  // A curved route from Saddle Brook to the county's centre (the average of its path points).
  // On Bergen the star is inside the county: no route.
  let route = '';
  if (me.slug !== 'bergen-county-nj') {
    const dx = me.cx - sx, dy = me.cy - sy, len = Math.hypot(dx, dy);
    const k = Math.min(0.22, 60 / Math.max(len, 1) + 0.08);
    const qx = (sx + me.cx) / 2 - dy * k, qy = (sy + me.cy) / 2 + dx * k;
    route = `<path class="lmap-route" data-draw pathLength="1" d="M${sx} ${sy}Q${qx.toFixed(1)} ${qy.toFixed(1)} ${me.cx} ${me.cy}"/>`;
  }
  const pin = mode === 'town' ? `<g class="lmap-pin"><circle cx="${me.cx}" cy="${me.cy}" r="11"/><circle class="lmap-pin-dot" cx="${me.cx}" cy="${me.cy}" r="4"/></g>` : '';
  return `<svg class="lmap lmap-${mode}" viewBox="${m.viewBox}" preserveAspectRatio="xMidYMid meet" aria-hidden="true" focusable="false"><g class="lmap-base">${base}</g><path class="lmap-me" d="${me.d}"/>${route}${star}${pin}</svg>`;
}

/** The locator in its white rounded card. */
export function locatorCard(mode: LocatorMode, county?: string, cls = ''): string {
  return `<figure class="lmap-card${cls ? ` ${cls}` : ''}" aria-hidden="true" data-surface>${locator(mode, county)}</figure>`;
}

/** The county page slug for a county or town page path. */
export function countyOf(pagePath: string): string | null {
  const slug = pagePath.replace(/^.*\//, '').replace(/\.html$/, '');
  if (/-county-nj$/.test(slug)) return slug;
  const t = site.towns.find((x) => x.slug === slug);
  return t ? t.county : null;
}
/** north, central, shore or south for a county page slug. */
export function regionOf(countySlug: string): string {
  const r = site.regions.find((g) => g.counties.some((c) => c.slug === countySlug));
  if (!r) throw new Error(`media.ts: no region for ${countySlug}`);
  return r.id.replace(/-jersey$|^jersey-/, '');
}
/** Region art (section 7): North the neighborhood, Central main street, Shore the shore, South the neighborhood mirrored. */
export function regionArt(region: string): { name: string; mirror: boolean } {
  return { north: { name: 'ill-neighborhood', mirror: false }, central: { name: 'ill-main-street', mirror: false }, shore: { name: 'ill-shore', mirror: false }, south: { name: 'ill-neighborhood', mirror: true } }[region]!;
}

// ---------- the waterline ----------
// Three curve variants, alternated and mirrored. The curve is the top edge of the lower band: the
// band is pulled up over the band above by the edge height and masked to this shape in CSS
// (classes wl-1 .. wl-3, wl-m mirrors), so its own colour and gradient run into the curve with no
// seam. This SVG is only the 2px lighter line that rides the curve and draws once.
export const WAVES = [
  'M0 34C240 6 520 4 760 26S1200 62 1440 30',
  'M0 22C300 58 620 60 900 34S1260 4 1440 20',
  'M0 46C360 8 1080 8 1440 46',
];
export function waterline(variant: number, mirror: boolean): string {
  return `<svg class="wl-line${mirror ? ' wl-line-m' : ''}" viewBox="0 0 1440 64" preserveAspectRatio="none" aria-hidden="true" focusable="false"><path data-draw d="${WAVES[variant % 3]}" pathLength="1"/></svg>`;
}
