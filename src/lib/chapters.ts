// The chapter engine (media and motion pass, handoff section 6). Runs inside transformInner.
//
// It breaks the long ".split > .prose + aside" column of service, county, town and About pages
// into full-width chapters, one per top-level <h2>, each its own <section> with a surface, and
// gives every band on an inner page its surface, its media and its waterline edge.
//
// Like the rest of inner.ts it only adds wrappers, classes, ids and decorative nodes (images with
// alt="" and aria-hidden, SVGs with aria-hidden). It adds no word to <main>, never changes the order
// of headings or words (scripts/parity.mjs compares the word sequence), and fails the build with
// must() on any shape it does not expect.
import { illCard, panorama, backdrop, serviceIcon, serviceOf, locatorCard, countyOf, regionOf, regionArt, waterline } from './media';

export type Sf = 'white' | 'wash' | 'sky' | 'cobalt' | 'deep';
export type Kind = 'intro' | 'cards' | 'grid' | 'steps' | 'list' | 'features' | 'towns' | 'where' | 'plain';

export function must(cond: unknown, msg: string): asserts cond { if (!cond) throw new Error(`inner.ts: ${msg}`); }

// ---------- a tiny tag scanner: positions of <tag at nesting depth 0 ----------
const VOID = new Set(['img', 'br', 'hr', 'input', 'meta', 'link', 'source', 'wbr', 'area', 'col', 'embed', 'track', 'path', 'circle', 'rect', 'ellipse', 'line', 'polyline', 'polygon', 'use', 'stop']);
export function topLevel(html: string, tag: string): number[] {
  const out: number[] = [];
  let depth = 0;
  for (const m of html.matchAll(/<!--[\s\S]*?-->|<(\/?)([a-zA-Z][a-zA-Z0-9]*)\b(?:[^>"']|"[^"]*"|'[^']*')*?(\/?)>/g)) {
    if (m[0].startsWith('<!--')) continue;
    const name = m[2].toLowerCase();
    if (m[1]) { depth--; continue; }
    if (depth === 0 && name === tag) out.push(m.index!);
    if (!VOID.has(name) && !m[3]) depth++;
  }
  must(depth === 0, `unbalanced markup while looking for <${tag}>`);
  return out;
}
/** Split at depth-0 <tag>: [before, part1, part2, ...] (each part starts with <tag). */
export function splitAt(html: string, tag: string): string[] {
  const at = topLevel(html, tag);
  const parts = [html.slice(0, at[0] ?? html.length)];
  at.forEach((p, i) => parts.push(html.slice(p, at[i + 1] ?? html.length)));
  return parts;
}

// ---------- classification (section 6, point 4): by what is in a chapter, never by page ----------
export function classify(chunk: string, first: boolean): Kind {
  if (first) return 'intro';
  const h3 = topLevel(chunk, 'h3').length;   // H3s inside step lists or FAQ blocks do not count
  if (/<ul class="svc-list where-tiles">/.test(chunk)) return 'where';
  if (h3 >= 2 && h3 <= 6) return 'cards';
  if (h3 >= 7) return 'grid';
  if (/class="num"/.test(chunk)) return 'steps';
  if (/<ul class="svc-list">/.test(chunk)) return 'list';
  if (/<ul class="feature-list">/.test(chunk)) return 'features';
  if (/class="chip-list|<ul class="town-cols">/.test(chunk)) return 'towns';
  return 'plain';
}

// ---------- per page type: surfaces (section 7) ----------
const SURFACES: Record<string, Partial<Record<Kind | 'estimate', Sf>>> = {
  service: { intro: 'white', steps: 'cobalt', cards: 'sky', features: 'wash', where: 'sky', list: 'sky', grid: 'sky', towns: 'sky', estimate: 'deep' },
  county:  { intro: 'white', cards: 'sky', list: 'deep', grid: 'deep', features: 'white', towns: 'sky', steps: 'wash', where: 'sky', estimate: 'cobalt' },
  about:   { intro: 'white', estimate: 'sky' },
};
SURFACES.town = SURFACES.county;
// About's table (section 7) reads "Meet John & Danielle" as plain on wash, although it has two H3s.
const KIND_OVERRIDE: Record<string, Record<number, Kind>> = { 'about.html': { 1: 'plain' } };

export interface Ctx { path: string; type: string; p: string; slug: string }

const bdBlend = (sf: Sf) => (sf === 'cobalt' || sf === 'deep' ? ' bd-dark' : ' bd-light');

// ---------- chapter layouts ----------
function head(chunk: string): { head: string; rest: string } {
  const h3 = topLevel(chunk, 'h3');
  return h3.length ? { head: chunk.slice(0, h3[0]), rest: chunk.slice(h3[0]) } : { head: chunk, rest: '' };
}
function factCards(rest: string, icons: boolean): string {
  const cards = splitAt(rest, 'h3').slice(1);
  must(cards.length, 'fact cards without an <h3>');
  return cards.map((c) => {
    const href = (c.match(/^<h3[^>]*>\s*<a href="([^"]+)"/) || [])[1];
    const slug = icons && href ? serviceOf(href) : null;
    return `<div class="fact-card on-card${slug ? ' has-ic' : ''}">${slug ? `<span class="fc-ic">${serviceIcon(slug)}</span>` : ''}${c.trim()}</div>`;
  }).join('\n');
}
function iconTiles(list: string): string {
  // ul.svc-list: each tile gets the icon matched from its link or its bold name.
  return list.replace(/<li>(\s*<a href="([^"]+)">\s*<strong>([^<]*)<\/strong>)/g, (m, inner, href) => {
    const slug = serviceOf(href);
    return slug ? `<li class="tile on-card">${serviceIcon(slug)}${inner}` : `<li class="tile on-card">${inner}`;
  });
}

function media(ctx: Ctx, kind: Kind): string {
  const { p } = ctx;
  if (kind === 'intro') {
    if (ctx.type === 'service') return illCard(p, `ill-${ctx.slug}`, { cls: 'ch-ill' });
    if (ctx.type === 'county') return locatorCard('county', countyOf(ctx.path)!, 'ch-loc');
    if (ctx.type === 'town') return locatorCard('town', countyOf(ctx.path)!, 'ch-loc');
    if (ctx.type === 'about') return illCard(p, 'ill-two-crews', { cls: 'ch-ill' });
  }
  if (kind === 'cards') {
    if (ctx.type === 'county' || ctx.type === 'town') return illCard(p, 'ill-soft-house-wash', { cls: 'ch-ill' });
    if (ctx.slug === 'christmas-light-installation') return illCard(p, 'ill-estimate', { cls: 'ch-ill' });
    if (ctx.slug === 'snow-removal') return illCard(p, 'ill-two-crews', { cls: 'ch-ill' });
    return illCard(p, 'ill-equipment', { cls: 'ch-ill' });
  }
  return '';
}

function chapter(ctx: Ctx, kind: Kind, sf: Sf, chunk: string, n: number): string {
  const { p } = ctx;
  const id = ` data-kind="${kind}"`;
  const open = (extra = '') => `<section class="band chapter sf-${sf}${extra}"${id}>`;
  const C = (inner: string, cls = '') => `\n  <div class="container${cls ? ` ${cls}` : ''}">${inner}\n  </div>\n</section>`;
  switch (kind) {
    case 'intro':
      return open() + C(`<div class="ch-text">${chunk}</div><div class="ch-media">${media(ctx, 'intro')}</div>`, 'ch-intro');
    case 'cards': {
      const { head: h, rest } = head(chunk);
      return open() + C(`<div class="ch-side"><div class="ch-stick">${h}${media(ctx, 'cards')}</div></div><div class="fact-list" data-surface-group>${factCards(rest, false)}</div>`, 'ch-cards');
    }
    case 'grid': {
      const { head: h, rest } = head(chunk);
      const bd = sf === 'deep' || sf === 'cobalt' ? backdrop(p, 'bd-deep-water', 40) : '';
      return open(bd ? ` has-bd${bdBlend(sf)}` : '') + C(`${bd}<div class="ch-head">${h}</div><div class="fact-grid" data-surface-group>${factCards(rest, true)}</div>`, 'ch-grid');
    }
    case 'steps': {
      const m = chunk.match(/<(ol|div) class="steps[^"]*">/);
      must(m, `steps chapter without a steps list on ${ctx.path}`);
      const at = chunk.indexOf(m[0]);
      const bd = sf === 'cobalt' ? backdrop(p, 'bd-ripple-cobalt', 30) : '';
      const line = '<svg class="steps-line" viewBox="0 0 1000 4" preserveAspectRatio="none" aria-hidden="true" focusable="false"><path data-draw pathLength="1" d="M0 2H1000"/></svg>';
      const steps = chunk.slice(at).replace(m[0], `${m[0].replace('">', ' steps-row" data-surface-group>')}`);
      return open(bd ? ` has-bd${bdBlend(sf)}` : '') + C(`${bd}<div class="ch-head">${chunk.slice(0, at)}</div><div class="steps-wrap">${line}${steps}</div>`, 'ch-steps');
    }
    case 'list': {
      const at = chunk.indexOf('<ul class="svc-list">');
      const bd = sf === 'deep' ? backdrop(p, 'bd-deep-water', 40) : '';
      const list = iconTiles(chunk.slice(at)).replace('<ul class="svc-list">', '<ul class="svc-list tile-grid" data-surface-group>');
      return open(bd ? ` has-bd${bdBlend(sf)}` : '') + C(`${bd}<div class="ch-head">${chunk.slice(0, at)}</div>${list}`, 'ch-list');
    }
    case 'features': {
      const at = chunk.indexOf('<ul class="feature-list">');
      const list = chunk.slice(at).replace('<ul class="feature-list">', '<ul class="feature-list tiles" data-surface-group>');
      const crews = ctx.type === 'county' || ctx.type === 'town';
      const body = crews ? `<div class="feat-row">${illCard(p, 'ill-two-crews', { cls: 'feat-ill', sizes: '(min-width: 1024px) 400px, 1px' })}${list}</div>` : list;
      return open() + C(`<div class="ch-head">${chunk.slice(0, at)}</div>${body}`, `ch-features${crews ? ' has-feat-ill' : ''}`);
    }
    case 'towns':
      return open() + C(`<div class="ch-towns-body">${chunk}</div>`, 'ch-towns');
    case 'where': {
      const pano = panorama(p, 'ill-neighborhood');
      return open(' has-pano') + C(`<div class="ch-media">${locatorCard('regions', undefined, 'ch-loc')}</div><div class="ch-text">${chunk}</div>`, 'ch-where') .replace(/<\/section>$/, `${pano}\n</section>`);
    }
    default:
      return open() + C(`<div class="ch-plain">${chunk}</div>`, 'ch-plain-wrap');
  }
  void n;
}

function estimate(ctx: Ctx, sf: Sf, aside: string): string {
  const { p } = ctx;
  if (ctx.type === 'about') {
    return `<section class="band chapter sf-${sf}" data-kind="estimate">\n  <div class="container ch-estimate est-about">${aside.replace('<aside class="aside-card">', '<aside class="aside-card on-card" data-surface>')}</div>\n</section>`;
  }
  const bd = sf === 'deep' ? backdrop(p, 'bd-deep-water', 55) : backdrop(p, 'bd-ripple-cobalt', 30);
  const panel = aside.replace('<aside class="aside-card">', `<aside class="aside-card est-panel${sf === 'cobalt' ? ' est-statement' : ''}" data-surface>`);
  return `<section class="band chapter sf-${sf} has-bd${bdBlend(sf)}" data-kind="estimate">${bd}\n  <div class="container ch-estimate">${panel}${illCard(p, 'ill-estimate', { cls: 'est-ill', sizes: '(min-width: 1024px) 460px, 1px' })}</div>\n</section>`;
}

/** The .split block: chapters, then the aside as its own estimate section. */
export function chapterize(ctx: Ctx, html: string): string {
  const re = /<section class="section">\s*<div class="container">\s*<div class="split">\s*<div class="prose">([\s\S]*?)<\/div>\s*(<aside class="aside-card">[\s\S]*?<\/aside>)\s*<\/div>\s*<\/div>\s*<\/section>/;
  const m = html.match(re);
  must(m, `no .split > .prose + aside on ${ctx.path}`);
  const parts = splitAt(m[1], 'h2');
  must(parts.length >= 3, `expected at least two H2 chapters on ${ctx.path}, got ${parts.length - 1}`);
  const lead = parts.shift()!;   // anything before the first H2 (a PHOTO NEEDED comment) joins chapter 1
  must(!/<[a-z]/i.test(lead.replace(/<!--[\s\S]*?-->/g, '')), `content before the first H2 on ${ctx.path}`);
  parts[0] = lead + parts[0];
  const table = SURFACES[ctx.type];
  must(table, `no surface table for ${ctx.type}`);
  const kinds = parts.map((c, i) => KIND_OVERRIDE[ctx.path]?.[i] ?? classify(c, i === 0));
  const sfs: (Sf | null)[] = kinds.map((k) => (k === 'plain' ? null : table[k] ?? null));
  for (const [i, k] of kinds.entries()) must(sfs[i] || k === 'plain', `no surface for a ${k} chapter on ${ctx.path}`);
  const est = table.estimate!;
  // Plain chapters alternate white and wash so no two neighbours share a surface.
  sfs.forEach((s, i) => {
    if (s) return;
    const prev = i ? sfs[i - 1] : 'sky';
    const next = i + 1 < sfs.length ? sfs[i + 1] : est;
    sfs[i] = (['white', 'wash'] as Sf[]).find((c) => c !== prev && c !== next) ?? 'white';
  });
  const out = parts.map((c, i) => chapter(ctx, kinds[i], sfs[i]!, c.trim(), i)).join('\n\n') + '\n\n' + estimate(ctx, est, m[2]);
  return html.replace(m[0], out);
}

// ---------- the waterline pass: every boundary between two different surfaces ----------
export function waterlines(html: string, ctxPath: string): string {
  let prev: string | null = null, n = 0;
  return html.replace(/<(section|div) class="band ([^"]*)"([^>]*)>/g, (tag, el, cls, rest) => {
    const sf = (cls.match(/\bsf-(white|wash|sky|cobalt|deep)\b/) || [])[1];
    must(sf, `a band without a surface on ${ctxPath}: ${tag}`);
    must(sf !== prev, `two neighbouring bands share the ${sf} surface on ${ctxPath}`);
    const first = prev === null;
    prev = sf;
    if (first || /\bno-wl\b/.test(cls)) return tag;
    const v = n % 3, mirror = Math.floor(n / 3) % 2 === 1;
    n++;
    return `<${el} class="band ${cls} wl wl-${v + 1}${mirror ? ' wl-m' : ''}"${rest}>${waterline(v, mirror)}`;
  });
}

export { regionOf, regionArt, countyOf, panorama, backdrop, illCard, locatorCard, bdBlend };
