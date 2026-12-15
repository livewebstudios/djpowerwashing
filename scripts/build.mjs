// D&J Power Washing: Netlify build (node scripts/build.mjs, publish ".").
//
// 1. Prerenders every post in _content/posts.json to blog/<slug>.html: full head, unique
//    title and description, canonical, Open Graph with the post's image, BlogPosting and
//    BreadcrumbList JSON-LD, one H1, markdown rendered here at build time.
// 2. Renders the blog index card list into blog/index.html between the BUILD:POSTS markers.
// 3. Writes sitemap.xml (every page plus every post, <lastmod> from git, build date fallback).
//
// Header, mobile menu and footer are copied from blog/index.html, which the sitewide
// scripts keep current, so the generated posts always match the rest of the site.
// Stdlib only, plus marked vendored in scripts/vendor (no runtime library on the site).
// Generated files (blog/<slug>.html, sitemap.xml) are in .gitignore.

import fs from 'node:fs';
import path from 'node:path';
import { execFileSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { Marked } from './vendor/marked.esm.js';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const SITE = 'https://djpowerwashing.net/';
const BIZ = SITE + '#business';
const BRAND = ' | D&J Power Washing';
const SKIP_DIRS = new Set(['.git', 'admin', 'node_modules', '_handoff', 'scripts', '.claude', '.netlify']);
const TODAY = new Date().toISOString().slice(0, 10);
const START = '<!-- BUILD:POSTS:START -->';
const END = '<!-- BUILD:POSTS:END -->';
const warnings = [];

const rd = (rel) => fs.readFileSync(path.join(ROOT, rel), 'utf8');
const wr = (rel, s) => fs.writeFileSync(path.join(ROOT, rel), s, 'utf8');
const esc = (s) => String(s ?? '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');

// ---------- git dates ----------
function git(args) {
  try { return execFileSync('git', args, { cwd: ROOT, encoding: 'utf8', stdio: ['ignore', 'pipe', 'ignore'] }).trim(); }
  catch { return ''; }
}
if (git(['rev-parse', '--is-shallow-repository']) === 'true') {
  // A shallow clone would give every file the same date. Try to fetch history; carry on if we can't.
  git(['fetch', '--unshallow', '--quiet']);
}
const lastmod = (rel) => git(['log', '-1', '--format=%cs', '--', rel]) || TODAY;

// ---------- images ----------
function imageSize(file) {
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

// ---------- posts ----------
const raw = JSON.parse(rd('_content/posts.json'));
const posts = (Array.isArray(raw.posts) ? raw.posts : [])
  .filter((p) => {
    const ok = p && typeof p.slug === 'string' && /^[a-z0-9]+(?:-[a-z0-9]+)*$/.test(p.slug) && p.slug !== 'index' && p.title;
    if (!ok) warnings.push(`skipped a post with a missing title or a bad slug: ${JSON.stringify(p && p.slug)}`);
    return ok;
  })
  .sort((a, b) => new Date(b.date) - new Date(a.date));
const postsDate = lastmod('_content/posts.json');

function wordTrim(s, max) {
  if (s.length <= max) return s;
  const cut = s.slice(0, max - 1);
  return cut.slice(0, cut.lastIndexOf(' ')).replace(/[\s,.;:]+$/, '') + '…';
}
function titleFor(p) {
  const base = (p.seo_title || p.title).trim();
  if ((base + BRAND).length <= 60) return base + BRAND;
  if ((base + ' | D&J').length <= 60) return base + ' | D&J';
  if (base.length <= 60) return base;
  warnings.push(`${p.slug}: title trimmed to 60 characters; add an SEO title`);
  return wordTrim(base, 60);
}
function descFor(p) {
  let d = (p.seo_description || p.excerpt || '').replace(/\s+/g, ' ').trim();
  if (d.length < 120) d = (d + ' From D&J Power Washing, based in Saddle Brook and serving all of New Jersey.').trim();
  if (d.length > 160) d = wordTrim(d, 160);
  if (d.length < 120 || !(p.seo_description)) warnings.push(`${p.slug}: description built from the excerpt (${d.length} chars); add an SEO description`);
  return d;
}
const fmtDate = (iso) => {
  const d = new Date(iso);
  return isNaN(d) ? '' : d.toLocaleDateString('en-US', { year: 'numeric', month: 'long', day: 'numeric', timeZone: 'UTC' });
};
const isoDay = (iso) => { const d = new Date(iso); return isNaN(d) ? TODAY : d.toISOString().slice(0, 10); };
const imgName = (p) => (p.image ? String(p.image).split('/').pop() : '');

const marked = new Marked({ gfm: true });
marked.use({ walkTokens(t) { if (t.type === 'heading' && t.depth === 1) t.depth = 2; } }); // the page owns the only H1

// ---------- template from blog/index.html ----------
let indexHtml = rd('blog/index.html');
if (!indexHtml.includes(START) || !indexHtml.includes(END)) throw new Error('blog/index.html is missing the BUILD:POSTS markers');
const headInner = indexHtml.match(/<head>([\s\S]*?)<\/head>/)[1];
const baseHead = headInner
  .replace(/\s*<title>[\s\S]*?<\/title>/, '')
  .replace(/\s*<meta name="description"[^>]*>/, '')
  .replace(/\s*<link rel="canonical"[^>]*>/, '')
  .replace(/\s*<meta property="(?:og|article):[^"]*"[^>]*>/g, '')
  .replace(/\s*<meta name="twitter:[^"]*"[^>]*>/g, '')
  .replace(/\s*<script type="application\/ld\+json">[\s\S]*?<\/script>/g, '');
// headTop: charset + viewport. headMid: robots, icon, fonts, CSS. headGa: the GA4 tag.
const [headTop, headMid, headGa] = (() => {
  const k = baseHead.indexOf('<meta name="robots"');
  const g = baseHead.indexOf('<!-- Google tag');
  if (k < 0 || g < k) throw new Error('blog/index.html head: expected robots meta, then the GA4 tag');
  return [baseHead.slice(0, k).trimEnd(), baseHead.slice(k, g).trim(), baseHead.slice(g).trim()];
})();
const chrome = indexHtml.slice(indexHtml.indexOf('<body>'), indexHtml.indexOf('<main id="main">'));
const mainJs = '<script src="../assets/js/main.js"></script>';
const footer = indexHtml.slice(indexHtml.indexOf('</main>') + '</main>'.length, indexHtml.indexOf(mainJs));

function card(p, h = 'h3') {
  const href = `${p.slug}.html`;
  const name = imgName(p);
  const size = name && imageSize(path.join(ROOT, 'images/blog', name));
  const thumb = name && size
    ? `<a href="${href}" class="blog-thumb" tabindex="-1" aria-hidden="true"><img src="../images/blog/${esc(name)}" width="${size.w}" height="${size.h}" alt="${esc(p.image_alt || p.title)}" loading="lazy"></a>`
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

function postPage(p) {
  const url = `${SITE}blog/${p.slug}.html`;
  const title = titleFor(p);
  const desc = descFor(p);
  const name = imgName(p);
  const size = name && imageSize(path.join(ROOT, 'images/blog', name));
  if (name && !size) warnings.push(`${p.slug}: image ${name} not found in images/blog`);
  const img = name && size ? { src: `../images/blog/${name}`, abs: `${SITE}images/blog/${encodeURI(name)}`, ...size } : null;
  const ogImg = img || { abs: `${SITE}images/og/og-default.jpg`, w: 1200, h: 630 };
  const alt = p.image_alt || p.title;
  const published = new Date(p.date);
  const pubIso = isNaN(published) ? TODAY : published.toISOString();
  const modIso = p.updated && !isNaN(new Date(p.updated)) ? new Date(p.updated).toISOString() : pubIso;
  const body = marked.parse(p.body || '')
    // Phone numbers written in a post become tap-to-call links (tracked as click_call by main.js).
    .replace(/(<a\b[^>]*>[\s\S]*?<\/a>)|\((201|732)\) (\d{3})-(\d{4})/g,
      (m, link, a, b, c) => (link ? link : `<a href="tel:${a}${b}${c}">(${a}) ${b}-${c}</a>`));
  const others = posts.filter((x) => x.slug !== p.slug).slice(0, 3);

  const ld = {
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
  };
  const ldJson = JSON.stringify(ld, null, 2).replace(/</g, '\\u003c').split('\n').map((l) => '  ' + l).join('\n');

  const head = `${headTop}
  <title>${esc(title)}</title>
  <meta name="description" content="${esc(desc)}">
  ${headMid}
  <link rel="canonical" href="${url}">${img ? `\n  <link rel="preload" as="image" href="${img.src}">` : ''}

  <meta property="og:title" content="${esc(p.title)}">
  <meta property="og:description" content="${esc(desc)}">
  <meta property="og:image" content="${ogImg.abs}">
  <meta property="og:image:width" content="${ogImg.w}">
  <meta property="og:image:height" content="${ogImg.h}">
  <meta property="og:image:alt" content="${esc(img ? alt : 'D&J Power Washing: based in Saddle Brook, serving all of New Jersey.')}">
  <meta property="og:url" content="${url}">
  <meta property="og:type" content="article">
  <meta property="article:published_time" content="${pubIso}">
  <meta property="article:modified_time" content="${modIso}">${p.category ? `\n  <meta property="article:section" content="${esc(p.category)}">` : ''}
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:image" content="${ogImg.abs}">

  <script type="application/ld+json">
${ldJson}
  </script>
  ${headGa}`;

  return `<!DOCTYPE html>
<html lang="en">
<head>
${head.replace(/^\n+/, '')}
</head>
${chrome}<main id="main">

<section class="section">
  <div class="container">
    <div class="post-wrap">
      <nav class="crumbs crumbs-light" aria-label="Breadcrumb"><a href="../index.html">Home</a> <span class="sep">/</span> <a href="index.html">Blog</a> <span class="sep">/</span> <span aria-current="page">${esc(p.title)}</span></nav>
      <article class="post-article">
        ${img
          ? `<div class="post-hero"><img src="${img.src}" width="${img.w}" height="${img.h}" alt="${esc(alt)}" fetchpriority="high"></div>`
          : '<div class="post-hero placeholder" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.4"><path d="M12 2C7 8 4 12 4 16a8 8 0 0 0 16 0c0-4-3-8-8-14z"/></svg></div>'}
        <div class="post-meta">
          ${p.category ? `<span class="blog-cat">${esc(p.category)}</span>` : ''}
          <time class="blog-date" datetime="${isoDay(p.date)}">${fmtDate(p.date)}</time>
        </div>
        <h1>${esc(p.title)}</h1>
        <div class="post-body">
${body.trim()}
        </div>
      </article>
      <a href="index.html" class="post-back">← Back to all posts</a>
    </div>
  </div>
</section>

<section class="section">
  <div class="container">
    <div class="cta-banner">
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
<section class="section alt">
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
</main>${footer}${mainJs}
</body>
</html>
`;
}

// ---------- write posts ----------
const generated = new Set();
for (const p of posts) {
  const rel = `blog/${p.slug}.html`;
  wr(rel, postPage(p));
  generated.add(rel);
}
// Remove pages for posts that were deleted or renamed in the CMS (only files this build owns).
for (const f of fs.readdirSync(path.join(ROOT, 'blog'))) {
  const rel = `blog/${f}`;
  if (f.endsWith('.html') && f !== 'index.html' && !generated.has(rel)) {
    const h = rd(rel);
    if (h.includes('"@type": "BlogPosting"')) { fs.unlinkSync(path.join(ROOT, rel)); console.log('removed stale', rel); }
  }
}

// ---------- blog index list ----------
const list = posts.length ? posts.map((p) => card(p)).join('\n') : '      <div class="blog-empty">No posts yet. Check back soon.</div>';
indexHtml = indexHtml.slice(0, indexHtml.indexOf(START) + START.length) + '\n' + list + '\n      ' + indexHtml.slice(indexHtml.indexOf(END));
wr('blog/index.html', indexHtml);

// ---------- sitemap ----------
function walk(dir = '', out = []) {
  for (const e of fs.readdirSync(path.join(ROOT, dir), { withFileTypes: true })) {
    const rel = dir ? `${dir}/${e.name}` : e.name;
    if (e.isDirectory()) { if (!SKIP_DIRS.has(e.name)) walk(rel, out); }
    else if (e.name.endsWith('.html')) out.push(rel);
  }
  return out;
}
function meta(rel) {
  if (rel === 'index.html') return ['monthly', '1.0'];
  if (rel === 'blog/index.html') return ['weekly', '0.8'];
  if (['services.html', 'service-areas.html', 'service-areas/bergen-county-nj.html'].includes(rel)) return ['monthly', '0.9'];
  if (/^service-areas\/[a-z-]+-county-nj\.html$/.test(rel)) return ['monthly', '0.85'];
  if (rel === 'service-areas/saddle-brook-nj.html' || rel.startsWith('services/') || rel === 'contact.html') return ['monthly', '0.8'];
  if (rel.startsWith('service-areas/') || rel === 'about.html') return ['monthly', '0.7'];
  if (rel === 'faq.html') return ['monthly', '0.5'];
  return ['monthly', '0.6'];
}
const pageRows = walk()
  .filter((rel) => !generated.has(rel) && !/(^|\/)(404|post)\.html$/.test(rel))
  .sort((a, b) => (a !== 'index.html') - (b !== 'index.html') || a.localeCompare(b))
  .map((rel) => {
    const loc = rel === 'index.html' ? SITE : rel === 'blog/index.html' ? `${SITE}blog/` : SITE + rel;
    return [loc, rel === 'blog/index.html' ? [lastmod(rel), postsDate].sort().pop() : lastmod(rel), ...meta(rel)];
  });
const postRows = posts.map((p) => [`${SITE}blog/${p.slug}.html`, [postsDate, isoDay(p.updated || p.date)].sort().pop(), 'monthly', '0.6']);
const rows = [...pageRows, ...postRows];
const xml = `<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
${rows.map(([l, m, c, p]) => `  <url>\n    <loc>${esc(l)}</loc>\n    <lastmod>${m}</lastmod>\n    <changefreq>${c}</changefreq>\n    <priority>${p}</priority>\n  </url>`).join('\n')}
</urlset>
`;
wr('sitemap.xml', xml);

console.log(`build: ${posts.length} posts prerendered, blog index rendered, sitemap.xml ${rows.length} urls`);
for (const w of warnings) console.warn('warning:', w);
