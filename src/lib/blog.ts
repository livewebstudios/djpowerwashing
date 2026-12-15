import { derivedSet } from './images';
import { waterlines } from './chapters';
import { backdrop } from './media';
// Blog posts from _content/posts.json (Decap CMS writes this file). Ported from the static
// site's scripts/build.mjs so titles, descriptions, schema and markup stay the same.
import fs from 'node:fs';
import path from 'node:path';
import { Marked } from 'marked';
import raw from '../../_content/posts.json';
import type { PageRecord } from './pages';

export const SITE = 'https://djpowerwashing.net/';
const BIZ = SITE + '#business';
const BRAND = ' | D&J Power Washing';
const TODAY = new Date().toISOString().slice(0, 10);

export interface Post {
  title: string; slug: string; date: string; category?: string; excerpt?: string; body?: string;
  image?: string; image_alt?: string; seo_title?: string; seo_description?: string; updated?: string;
}

const warned = new Set<string>();
const warn = (m: string) => { if (!warned.has(m)) { warned.add(m); console.warn('blog warning:', m); } };

export const posts: Post[] = ((raw as { posts?: Post[] }).posts ?? [])
  .filter((p) => {
    const ok = p && typeof p.slug === 'string' && /^[a-z0-9]+(?:-[a-z0-9]+)*$/.test(p.slug) && p.slug !== 'index' && p.title;
    if (!ok) warn(`skipped a post with a missing title or a bad slug: ${JSON.stringify(p && p.slug)}`);
    return ok;
  })
  .sort((a, b) => +new Date(b.date) - +new Date(a.date));

export const esc = (s: unknown) => String(s ?? '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');

export function imageSize(file: string): { w: number; h: number } | null {
  try {
    const b = fs.readFileSync(file);
    if (b[0] === 0x89 && b.toString('ascii', 1, 4) === 'PNG') return { w: b.readUInt32BE(16), h: b.readUInt32BE(20) };
    if (b[0] === 0xff && b[1] === 0xd8) {
      let i = 2;
      while (i < b.length) {
        if (b[i] !== 0xff) { i++; continue; }
        const m = b[i + 1];
        const len = b.readUInt16BE(i + 2);
        if (m >= 0xc0 && m <= 0xcf && m !== 0xc4 && m !== 0xc8 && m !== 0xcc) return { h: b.readUInt16BE(i + 5), w: b.readUInt16BE(i + 7) };
        i += 2 + len;
      }
    }
  } catch { /* fall through */ }
  return null;
}
const blogImg = (name: string) => imageSize(path.join(process.cwd(), 'public/images/blog', name));

function wordTrim(s: string, max: number) {
  if (s.length <= max) return s;
  const cut = s.slice(0, max - 1);
  return cut.slice(0, cut.lastIndexOf(' ')).replace(/[\s,.;:]+$/, '') + '…';
}
export function titleFor(p: Post) {
  const base = (p.seo_title || p.title).trim();
  if ((base + BRAND).length <= 60) return base + BRAND;
  if ((base + ' | D&J').length <= 60) return base + ' | D&J';
  if (base.length <= 60) return base;
  warn(`${p.slug}: title trimmed to 60 characters; add an SEO title`);
  return wordTrim(base, 60);
}
export function descFor(p: Post) {
  let d = (p.seo_description || p.excerpt || '').replace(/\s+/g, ' ').trim();
  if (d.length < 120) d = (d + ' From D&J Power Washing, based in Saddle Brook and serving all of New Jersey.').trim();
  if (d.length > 160) d = wordTrim(d, 160);
  if (d.length < 120 || !p.seo_description) warn(`${p.slug}: description built from the excerpt (${d.length} chars); add an SEO description`);
  return d;
}
export const fmtDate = (iso: string) => {
  const d = new Date(iso);
  return isNaN(+d) ? '' : d.toLocaleDateString('en-US', { year: 'numeric', month: 'long', day: 'numeric', timeZone: 'UTC' });
};
export const isoDay = (iso?: string) => { const d = new Date(iso ?? ''); return isNaN(+d) ? TODAY : d.toISOString().slice(0, 10); };
const imgName = (p: Post) => (p.image ? String(p.image).split('/').pop() as string : '');

const marked = new Marked({ gfm: true });
marked.use({ walkTokens(t) { if (t.type === 'heading' && (t as { depth: number }).depth === 1) (t as { depth: number }).depth = 2; } }); // the page owns the only H1

// Blog card (index list and "More From the Blog"); `from` is the page folder depth: posts and the
// index both live in blog/, so links are bare file names.
// Session 3: srcset from public/images/derived/ (the original stays the src).
const POST_SIZES = '(min-width: 780px) 720px, calc(100vw - 40px)';
const cardSet = (name: string, w: number) => { const set = derivedSet(`../images/blog/${name}`, w); return set ? ` srcset="${set}" sizes="(min-width: 1360px) 395px, (min-width: 981px) 29vw, (min-width: 641px) 46vw, calc(100vw - 64px)"` : ''; };

export function card(p: Post, h = 'h3') {
  const href = `${p.slug}.html`;
  const name = imgName(p);
  const size = name && blogImg(name);
  const thumb = name && size
    ? `<a href="${href}" class="blog-thumb" tabindex="-1" aria-hidden="true"><img src="../images/blog/${esc(name)}"${cardSet(name, size.w)} width="${size.w}" height="${size.h}" alt="${esc(p.image_alt || p.title)}" loading="lazy"></a>`
    : `<a href="${href}" class="blog-thumb placeholder" tabindex="-1" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6"><path d="M12 2C7 8 4 12 4 16a8 8 0 0 0 16 0c0-4-3-8-8-14z"/></svg></a>`;
  return `      <article class="blog-card">
        ${thumb}
        <div class="body">
          ${p.category ? `<span class="blog-cat">${esc(p.category)}</span>` : ''}
          <${h}><a href="${href}">${esc(p.title)}</a></${h}>
          <div class="blog-date"><time datetime="${isoDay(p.date)}">${fmtDate(p.date)}</time></div>
          <p class="blog-excerpt">${esc(p.excerpt || '')}</p>
          <a href="${href}" class="blog-more">Read the post <span class="arrow" aria-hidden="true">→</span><span class="sr-only">: ${esc(p.title)}</span></a>
        </div>
      </article>`;
}

export function listHtml() {
  const list = posts.length ? posts.map((p) => card(p)).join('\n') : '      <div class="blog-empty">No posts yet. Check back soon.</div>';
  return '<!-- BUILD:POSTS:START -->\n' + list + '\n      <!-- BUILD:POSTS:END -->';
}

// A post as a page record (head) plus its <main> HTML.
export function postPage(p: Post): { rec: PageRecord; html: string } {
  const rel = `blog/${p.slug}.html`;
  const url = `${SITE}${rel}`;
  const title = titleFor(p);
  const desc = descFor(p);
  const name = imgName(p);
  const size = name && blogImg(name);
  if (name && !size) warn(`${p.slug}: image ${name} not found in public/images/blog`);
  const img = name && size ? { src: `../images/blog/${name}`, abs: `${SITE}images/blog/${encodeURI(name)}`, ...size, set: derivedSet(`../images/blog/${name}`, size.w) } : null;
  const ogImg = img || { abs: `${SITE}images/og/og-default.jpg`, w: 1200, h: 630 };
  const alt = p.image_alt || p.title;
  const published = new Date(p.date);
  const pubIso = isNaN(+published) ? TODAY : published.toISOString();
  const modIso = p.updated && !isNaN(+new Date(p.updated)) ? new Date(p.updated).toISOString() : pubIso;
  const body = (marked.parse(p.body || '') as string)
    // Phone numbers written in a post become tap-to-call links (tracked as click_call by main.js).
    .replace(/(<a\b[^>]*>[\s\S]*?<\/a>)|\((201|732)\) (\d{3})-(\d{4})/g,
      (m, link, a, b, c) => (link ? link : `<a href="tel:${a}${b}${c}">(${a}) ${b}-${c}</a>`));
  const others = posts.filter((x) => x.slug !== p.slug).slice(0, 3);

  const rec: PageRecord = {
    path: rel, type: 'post', title, description: desc, robots: 'index, follow', canonical: url,
    meta: [
      { property: 'og:title', content: p.title },
      { property: 'og:description', content: desc },
      { property: 'og:image', content: ogImg.abs },
      { property: 'og:image:width', content: String(ogImg.w) },
      { property: 'og:image:height', content: String(ogImg.h) },
      { property: 'og:image:alt', content: img ? alt : 'D&J Power Washing: based in Saddle Brook, serving all of New Jersey.' },
      { property: 'og:url', content: url },
      { property: 'og:type', content: 'article' },
      { property: 'article:published_time', content: pubIso },
      { property: 'article:modified_time', content: modIso },
      ...(p.category ? [{ property: 'article:section', content: p.category }] : []),
      { name: 'twitter:card', content: 'summary_large_image' },
      { name: 'twitter:image', content: ogImg.abs },
    ],
    jsonld: [{
      '@context': 'https://schema.org',
      '@graph': [
        {
          '@type': 'WebPage', '@id': `${url}#webpage`, url, name: title, description: desc,
          isPartOf: { '@id': `${SITE}#website` }, about: { '@id': BIZ },
          breadcrumb: { '@id': `${url}#breadcrumb` }, primaryImageOfPage: { '@id': `${url}#image` }, inLanguage: 'en-US',
        },
        {
          '@type': 'BlogPosting', '@id': `${url}#article`, headline: p.title.slice(0, 110), description: desc,
          url, mainEntityOfPage: { '@id': `${url}#webpage` },
          image: { '@type': 'ImageObject', '@id': `${url}#image`, url: ogImg.abs, width: ogImg.w, height: ogImg.h },
          datePublished: pubIso, dateModified: modIso,
          author: { '@id': BIZ }, publisher: { '@id': BIZ },
          ...(p.category ? { articleSection: p.category } : {}),
          inLanguage: 'en-US',
        },
        {
          '@type': 'BreadcrumbList', '@id': `${url}#breadcrumb`,
          itemListElement: [
            { '@type': 'ListItem', position: 1, name: 'Home', item: SITE },
            { '@type': 'ListItem', position: 2, name: 'Blog', item: `${SITE}blog/` },
            { '@type': 'ListItem', position: 3, name: p.title, item: url },
          ],
        },
      ],
    }],
    // Session 3: with derived copies the hero is preloaded responsively (imagesrcset), else as before.
    preload: img && !img.set ? [`images/blog/${name}`] : [],
    preloadSets: img && img.set ? [{ href: img.src, srcset: img.set, sizes: POST_SIZES }] : [],
    headExtra: [], bodyClass: null, phone: 'north', scripts: [],
  };

  // Media and motion pass: the post header (breadcrumb, photo, meta, title) on a sky band, the body
  // on white at the 720px measure, a reading progress line under the site header. Same words in the
  // same order; the breadcrumb and the back link now sit inside the <article>.
  const html = `
<div class="rail-dock post-progress" aria-hidden="true"><span class="mo-progress"></span></div>
<article class="post-article post-bands">
<div class="band post-head sf-sky">
  <div class="container">
    <div class="post-wrap">
      <nav class="crumbs crumbs-light" aria-label="Breadcrumb"><a href="../index.html">Home</a> <span class="sep">/</span> <a href="index.html">Blog</a> <span class="sep">/</span> <span aria-current="page">${esc(p.title)}</span></nav>
        ${img
          ? `<div class="post-hero"><img src="${img.src}"${img.set ? ` srcset="${img.set}" sizes="${POST_SIZES}"` : ''} width="${img.w}" height="${img.h}" alt="${esc(alt)}" fetchpriority="high"></div>`
          : '<div class="post-hero placeholder" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.4"><path d="M12 2C7 8 4 12 4 16a8 8 0 0 0 16 0c0-4-3-8-8-14z"/></svg></div>'}
        <div class="post-meta">
          ${p.category ? `<span class="blog-cat">${esc(p.category)}</span>` : ''}
          <time class="blog-date" datetime="${isoDay(p.date)}">${fmtDate(p.date)}</time>
        </div>
        <h1>${esc(p.title)}</h1>
    </div>
  </div>
</div>
<div class="band post-main sf-white">
  <div class="container">
    <div class="post-wrap">
        <div class="post-body">
${body.trim()}
        </div>
      <a href="index.html" class="post-back">← Back to all posts</a>
    </div>
  </div>
</div>
</article>

<section class="band section sf-wash">
  <div class="container">
    <div class="cta-banner has-bd bd-dark">${backdrop('../', 'bd-deep-water', 40)}
      <div>
        <span class="eyebrow dark">Free Estimates Across New Jersey</span>
        <h2>Want D&amp;J to Take Care of It?</h2>
        <p>Family-owned, based in Saddle Brook, with crews for North Jersey and for Central Jersey, the Shore and South Jersey.</p>
        <div class="phone-line"><a href="tel:2019178510">(201) 917-8510</a> <span class="phone-region">North Jersey</span> <a href="tel:7327666975">(732) 766-6975</a> <span class="phone-region">Central, Shore &amp; South</span></div>
      </div>
      <div class="actions"><a href="../contact.html" class="btn btn-primary">Get a Free Estimate <span class="arrow">&rarr;</span></a></div>
    </div>
  </div>
</section>
${others.length ? `
<section class="band section sf-white">
  <div class="container">
    <div class="section-head">
      <span class="eyebrow">Keep Reading</span>
      <h2>More From the Blog</h2>
    </div>
    <div class="blog-grid">
${others.map((o) => card(o)).join('\n')}
    </div>
  </div>
</section>
` : ''}
`;
  return { rec, html: waterlines(html, rel) };
}
