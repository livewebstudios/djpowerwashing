// /sitemap.xml: every page plus every post, same URL set as the static site. <lastmod> comes from
// git (the page's fragment and record in src/port/, or _content/posts.json for posts).
import { execFileSync } from 'node:child_process';
import { allPages } from '../lib/pages';
import { posts, isoDay, SITE, esc } from '../lib/blog';

const TODAY = new Date().toISOString().slice(0, 10);
function git(args: string[]) {
  try { return execFileSync('git', args, { encoding: 'utf8', stdio: ['ignore', 'pipe', 'ignore'] }).trim(); }
  catch { return ''; }
}
const lastmod = (...files: string[]) => files.map((f) => git(['log', '-1', '--format=%cs', '--', f])).filter(Boolean).sort().pop() || TODAY;

function meta(rel: string): [string, string] {
  if (rel === 'index.html') return ['monthly', '1.0'];
  if (rel === 'blog/index.html') return ['weekly', '0.8'];
  if (['services.html', 'service-areas.html', 'service-areas/bergen-county-nj.html'].includes(rel)) return ['monthly', '0.9'];
  if (/^service-areas\/[a-z-]+-county-nj\.html$/.test(rel)) return ['monthly', '0.85'];
  if (rel === 'service-areas/saddle-brook-nj.html' || rel.startsWith('services/') || rel === 'contact.html') return ['monthly', '0.8'];
  if (rel.startsWith('service-areas/') || rel === 'about.html') return ['monthly', '0.7'];
  if (rel === 'faq.html') return ['monthly', '0.5'];
  return ['monthly', '0.6'];
}

export function GET() {
  if (git(['rev-parse', '--is-shallow-repository']) === 'true') git(['fetch', '--unshallow', '--quiet']);
  const postsDate = lastmod('_content/posts.json');
  const pageRows = allPages()
    .map((r) => r.path)
    .sort((a, b) => Number(a !== 'index.html') - Number(b !== 'index.html') || a.localeCompare(b))
    .map((rel) => {
      const src = 'src/port/' + rel.replace(/\.html$/, '');
      const loc = rel === 'index.html' ? SITE : rel === 'blog/index.html' ? `${SITE}blog/` : SITE + rel;
      const mod = lastmod(`${src}.html`, `${src}.json`);
      return [loc, rel === 'blog/index.html' ? [mod, postsDate].sort().pop() as string : mod, ...meta(rel)];
    });
  const postRows = posts.map((p) => [`${SITE}blog/${p.slug}.html`, [postsDate, isoDay(p.updated || p.date)].sort().pop() as string, 'monthly', '0.6']);
  const rows = [...pageRows, ...postRows];
  const xml = `<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
${rows.map(([l, m, c, p]) => `  <url>\n    <loc>${esc(l)}</loc>\n    <lastmod>${m}</lastmod>\n    <changefreq>${c}</changefreq>\n    <priority>${p}</priority>\n  </url>`).join('\n')}
</urlset>
`;
  return new Response(xml, { headers: { 'Content-Type': 'application/xml; charset=utf-8' } });
}
