"""S0 T1: the Christmas season bar above the header on every page (safe to re-run).

Inserts (or refreshes) the block between the SEASON:BAR markers right after the skip link.
scripts/build.mjs copies everything between <body> and <main> from blog/index.html into the
prerendered posts, so the posts get the bar on the next build.
Run from the repo root: python3 scripts/s0_t1_season_bar.py
"""
import re
from sitelib import pages, read, write, season_bar_html, SEASON_BAR_START, SEASON_BAR_END

changed = []
for rel in pages():
    h = orig = read(rel)
    block = season_bar_html(rel)
    if SEASON_BAR_START in h:
        h = re.sub(re.escape(SEASON_BAR_START) + r'.*?' + re.escape(SEASON_BAR_END), lambda m: block, h, count=1, flags=re.S)
    else:
        h, n = re.subn(r'(<a class="skip-link" href="#main">[^<]*</a>\n)', lambda m: m.group(1) + block + '\n', h, count=1)
        if n == 0:
            h, n = re.subn(r'(<body[^>]*>\n)', lambda m: m.group(1) + block + '\n', h, count=1)
        if n == 0:
            raise SystemExit(f'{rel}: no <body> found')
    if h != orig:
        write(rel, h)
        changed.append(rel)
print(f'{len(changed)} of {len(pages())} pages changed')
