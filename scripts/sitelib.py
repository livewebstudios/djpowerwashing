"""Shared helpers for D&J Power Washing dev-time scripts.

Every page repeats its own head, nav and footer, so sitewide changes are made
by scripts that import this module and edit every file in place.
Run all scripts from the repo root: python3 scripts/<name>.py
"""
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = 'https://djpowerwashing.net/'
GA4 = 'G-WXBYWX8SWL'
BIZ_ID = 'https://djpowerwashing.net/#business'
FACEBOOK = 'https://www.facebook.com/djpwllc/'
YELP = 'https://www.yelp.com/biz/d-and-j-power-washing-saddle-brook-3'
SKIP_DIRS = {'.git', 'admin', 'node_modules', '_handoff', 'scripts'}


def pages():
    """Every public HTML page, relative to the repo root (same set the audit uses)."""
    out = []
    for d, dirs, files in os.walk(ROOT):
        dirs[:] = [x for x in dirs if x not in SKIP_DIRS]
        for f in files:
            if f.endswith('.html'):
                out.append(os.path.relpath(os.path.join(d, f), ROOT))
    return sorted(out)


def prefix(rel):
    """Relative prefix from a page back to the site root ('' or '../')."""
    depth = rel.count('/')
    return '../' * depth


def read(rel):
    with open(os.path.join(ROOT, rel), encoding='utf-8') as fh:
        return fh.read()


def write(rel, text):
    with open(os.path.join(ROOT, rel), 'w', encoding='utf-8', newline='\n') as fh:
        fh.write(text)


def url_for(rel):
    return SITE + ('' if rel == 'index.html' else rel)


def sub_once(pattern, repl, text, flags=0, required=True, label=''):
    new, n = re.subn(pattern, repl, text, count=1, flags=flags)
    if required and n == 0:
        raise SystemExit(f'pattern not found ({label}): {pattern[:80]}')
    return new


ICON_PHONE = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true">'
              '<path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67'
              'A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72c.13.95.36 1.88.68 2.78a2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.3-1.25'
              'a2 2 0 0 1 2.11-.45c.9.32 1.83.55 2.78.68A2 2 0 0 1 22 16.92z"/></svg>')
ICON_MAIL = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true">'
             '<path d="M4 4h16c1.1 0 2 .9 2 2v12c0 1.1-.9 2-2 2H4c-1.1 0-2-.9-2-2V6c0-1.1.9-2 2-2z"/><path d="M22 6l-10 7L2 6"/></svg>')
ICON_FB = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true">'
           '<path d="M18 2h-3a5 5 0 0 0-5 5v3H7v4h3v8h4v-8h3l1-4h-4V7a1 1 0 0 1 1-1h3z"/></svg>')
ICON_PIN = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true">'
            '<path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0 1 18 0z"/><circle cx="12" cy="10" r="3"/></svg>')
ICON_CLOCK = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true">'
              '<circle cx="12" cy="12" r="10"/><path d="M12 6v6l4 2"/></svg>')

FOOTER_SERVICES = [
    ('services/soft-house-wash.html', 'Soft House Wash'),
    ('services/driveway-patio-cleaning.html', 'Driveway &amp; Patio'),
    ('services/deck-paver-cleaning.html', 'Deck &amp; Paver'),
    ('services/gutter-cleaning.html', 'Gutter Cleaning'),
    ('services/commercial-building-wash.html', 'Commercial Wash'),
    ('services/christmas-light-installation.html', 'Christmas Lights'),
    ('services/snow-removal.html', 'Snow Removal'),
    ('services.html', 'All 12 Services'),
]
FOOTER_AREAS = [
    ('service-areas/bergen-county-nj.html', 'Bergen County'),
    ('service-areas/passaic-county-nj.html', 'Passaic County'),
    ('service-areas/essex-county-nj.html', 'Essex County'),
    ('service-areas/hudson-county-nj.html', 'Hudson County'),
    ('service-areas/union-county-nj.html', 'Union County'),
    ('service-areas/sussex-county-nj.html', 'Sussex County'),
    ('service-areas/ocean-county-nj.html', 'Ocean County'),
    ('service-areas.html', 'All Service Areas'),
]


def footer_html(rel, phones_732_first=False):
    """The one canonical footer. Links are relative to the page at `rel`."""
    pre = prefix(rel)
    phones = [('tel:2019178510', '(201) 917-8510'), ('tel:7327666975', '(732) 766-6975')]
    if phones_732_first:
        phones.reverse()
    phone_links = '<br>'.join(f'<a href="{t}">{n}</a>' for t, n in phones)
    svc = '\n'.join(f'          <li><a href="{pre}{h}">{t}</a></li>' for h, t in FOOTER_SERVICES)
    areas = '\n'.join(f'          <li><a href="{pre}{h}">{t}</a></li>' for h, t in FOOTER_AREAS)
    return f'''<footer class="site-footer">
  <div class="container">
    <div class="footer-grid">
      <div class="footer-brand">
        <img src="{pre}images/logowhite.png" alt="D&amp;J Power Washing LLC &amp; More" width="500" height="284" loading="lazy">
        <p>Family-owned exterior cleaning since 2009. Based in Saddle Brook. Serving all of New Jersey.</p>
      </div>

      <div>
        <h2 class="footer-h">Services</h2>
        <ul>
{svc}
        </ul>
      </div>

      <div>
        <h2 class="footer-h">Service Areas</h2>
        <ul>
{areas}
        </ul>
      </div>

      <div class="footer-contact">
        <h2 class="footer-h">Get In Touch</h2>
        <div class="row">{ICON_PHONE}<div>{phone_links}</div></div>
        <div class="row">{ICON_MAIL}<a href="mailto:djpwllc@gmail.com">djpwllc@gmail.com</a></div>
        <div class="row">{ICON_FB}<a href="{FACEBOOK}" target="_blank" rel="noopener" aria-label="D&amp;J Power Washing on Facebook (opens in a new tab)">Facebook</a></div>
        <div class="row">{ICON_PIN}<span>Based in Saddle Brook, NJ<br>Serving all of New Jersey</span></div>
        <div class="row">{ICON_CLOCK}<span>Open 24/7, 7 days a week</span></div>
      </div>
    </div>

    <div class="footer-bottom">
      <div>&copy; <span data-year>2026</span> D&amp;J Power Washing LLC &amp; More &middot; All Rights Reserved</div>
      <div>Built by <a href="https://livewebstudios.com" target="_blank" rel="noopener">Live Web Studios</a> <a href="https://livewebstudios.com" class="lws-badge" target="_blank" rel="noopener"><img src="{pre}images/verifiedsecured.png" alt="Verified &amp; Secured by Live Web Studios" width="150" height="37" loading="lazy"></a></div>
    </div>
  </div>
</footer>'''


# Pages whose region phone is the 732 (Shore and Central) crew. Grows in Sessions 2-3.
PHONE_732_FIRST = {
    'service-areas/ocean-county-nj.html',
    'service-areas/union-county-nj.html',
}


def _attr(text):
    return text.replace('"', '&quot;')


def set_head(h, rel, title=None, desc=None, og_title=None, og_desc=None):
    """Replace title / meta description / og:title / og:description. Values are HTML-escaped text
    (use &amp; for &). Checks the audit's length rules on the decoded strings."""
    import html as _html
    if title is not None:
        t = _html.unescape(title)
        assert len(t) <= 60, f'{rel}: title {len(t)} chars: {t}'
        h = sub_once(r'<title>.*?</title>', lambda m: f'<title>{title}</title>', h, re.S, label=rel + ' title')
    if desc is not None:
        d = _html.unescape(desc)
        assert 120 <= len(d) <= 160, f'{rel}: description {len(d)} chars: {d}'
        h = sub_once(r'<meta name="description" content="[^"]*">',
                     lambda m: f'<meta name="description" content="{_attr(desc)}">', h, label=rel + ' desc')
    if og_title is not None:
        h = sub_once(r'<meta property="og:title" content="[^"]*">',
                     lambda m: f'<meta property="og:title" content="{_attr(og_title)}">', h, label=rel + ' og:title')
    if og_desc is not None:
        h = sub_once(r'<meta property="og:description" content="[^"]*">',
                     lambda m: f'<meta property="og:description" content="{_attr(og_desc)}">', h, label=rel + ' og:desc')
    return h


def replace_all(h, rel, pairs):
    """Apply exact (old, new) replacements; every old string must be present."""
    for old, new in pairs:
        if new in h:
            continue  # already applied (scripts are safe to re-run, even when new contains old)
        if old not in h:
            raise SystemExit(f'{rel}: text not found:\n  {old[:160]}')
        h = h.replace(old, new)
    return h
