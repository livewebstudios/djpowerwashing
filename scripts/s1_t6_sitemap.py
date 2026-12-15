"""Session 1, Task 6: regenerate sitemap.xml with <lastmod> from each file's last git commit.
Keeps existing changefreq/priority where the old sitemap had them. Keeps the blog
post.html?slug= entries until Session 2 prerenders the blog (lastmod = posts.json's last commit).
Run after committing the page changes so lastmod reflects them."""
import re
import subprocess
from datetime import date
from sitelib import ROOT, pages, url_for, SITE

old = open(f'{ROOT}/sitemap.xml', encoding='utf-8').read()
meta = {}
for block in re.findall(r'<url>(.*?)</url>', old, re.S):
    loc = re.search(r'<loc>([^<]*)</loc>', block).group(1)
    cf = re.search(r'<changefreq>([^<]*)</changefreq>', block)
    pr = re.search(r'<priority>([^<]*)</priority>', block)
    meta[loc] = (cf.group(1) if cf else 'monthly', pr.group(1) if pr else '0.8')
blog_q = [loc for loc in meta if '?slug=' in loc]


def lastmod(path):
    out = subprocess.run(['git', 'log', '-1', '--format=%cs', '--', path], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    return out or date.today().isoformat()


rows = []
for rel in sorted(pages(), key=lambda r: (r != 'index.html', r)):
    if rel == 'blog/post.html':
        continue
    loc = url_for(rel)
    cf, pr = meta.get(loc, ('monthly', '0.9' if rel in ('services.html', 'service-areas.html') else '0.8'))
    rows.append((loc, lastmod(rel), cf, pr))
for loc in blog_q:
    cf, pr = meta[loc]
    rows.append((loc.replace('&', '&amp;'), lastmod('_content/posts.json'), cf, pr))

body = '\n'.join(f'  <url>\n    <loc>{l}</loc>\n    <lastmod>{m}</lastmod>\n    <changefreq>{c}</changefreq>\n    <priority>{p}</priority>\n  </url>'
                 for l, m, c, p in rows)
xml = f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{body}\n</urlset>\n'
open(f'{ROOT}/sitemap.xml', 'w', encoding='utf-8').write(xml)
print(len(rows), 'urls')
