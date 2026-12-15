"""S2 T2: region navigation and footer on every page (safe to re-run).

Replaces each page's <header>, mobile drawer and footer with the canonical versions in
sitelib.py (header_html, drawer_html, footer_html):
- Service Areas becomes a mega dropdown with four region columns (counties), the Bergen
  town pages, and "All Service Areas". Keyboard: a disclosure button with aria-expanded.
- Mobile menu: one accordion per region.
- Footer: an "Areas We Serve" block by region.
Counties without a page yet link to service-areas.html#<region>. Re-run this after any new
county page ships and the links switch to the real page.
"""
import re
from sitelib import pages, read, write, header_html, drawer_html, footer_html

changed = []
for rel in pages():
    h = orig = read(rel)
    h, a = re.subn(r'<header class="site-header">.*?</header>', lambda m: header_html(rel), h, count=1, flags=re.S)
    h, b = re.subn(r'<aside (?:id="mobile-drawer" )?class="mobile-drawer"[^>]*>.*?</aside>', lambda m: drawer_html(rel), h, count=1, flags=re.S)
    h, c = re.subn(r'<footer class="site-footer">.*?</footer>', lambda m: footer_html(rel), h, count=1, flags=re.S)
    if (a, b, c) != (1, 1, 1):
        raise SystemExit(f'{rel}: header/drawer/footer not found {(a, b, c)}')
    if h != orig:
        write(rel, h)
        changed.append(rel)
print(f'{len(changed)} of {len(pages())} pages changed')
