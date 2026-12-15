"""Session 1, Task 1: sitewide head and footer pass.

- GA4 on every page that lacks it
- twitter:card on every page
- one canonical footer on every page (sitelib.footer_html): h2.footer-h headings
  (no skips), Facebook link, positioning line, 24/7 hours, internal links,
  "Built by Live Web Studios", badge at 150x37
- small heading-skip fixes outside the footer (home, services hub, blog index)
Idempotent: safe to run twice.
"""
import re
from sitelib import pages, read, write, GA4, FACEBOOK, footer_html, PHONE_732_FIRST

GA_SNIPPET = f'''  <!-- Google tag (gtag.js) -->
  <script async src="https://www.googletagmanager.com/gtag/js?id={GA4}"></script>
  <script>
    window.dataLayer = window.dataLayer || [];
    function gtag(){{dataLayer.push(arguments);}}
    gtag('js', new Date());
    gtag('config', '{GA4}');
  </script>
'''

TWITTER = '  <meta name="twitter:card" content="summary_large_image">\n'

FB_ROW = ('<div class="row"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" '
          'stroke-width="2" aria-hidden="true"><path d="M18 2h-3a5 5 0 0 0-5 5v3H7v4h3v8h4v-8h3l1-4h-4V7'
          'a1 1 0 0 1 1-1h3z"/></svg><a href="' + FACEBOOK + '" target="_blank" rel="noopener" '
          'aria-label="D&amp;J Power Washing on Facebook (opens in a new tab)">Facebook</a></div>')

BRAND_P_OLD = re.compile(r'<p>Family-owned exterior cleaning serving Saddle Brook and all of Bergen County, NJ since 2009\. Precision\. Care\. Excellence\.</p>')
BRAND_P_NEW = '<p>Family-owned exterior cleaning since 2009. Based in Saddle Brook. Serving all of New Jersey.</p>'

changed = []
for p in pages():
    h = orig = read(p)

    # GA4
    if GA4 not in h:
        h = h.replace('</head>', GA_SNIPPET + '</head>', 1)

    # twitter:card
    if 'name="twitter:card"' not in h:
        m = re.search(r'[ \t]*<meta property="og:type"[^>]*>\n', h)
        if m:
            h = h[:m.end()] + TWITTER + h[m.end():]
        else:
            h = h.replace('</head>', TWITTER + '</head>', 1)

    # Footer: replace with the one canonical footer (scripts/sitelib.py footer_html)
    h, n = re.subn(r'<footer class="site-footer">.*?</footer>',
                   lambda m: footer_html(p, p in PHONE_732_FIRST), h, count=1, flags=re.S)
    if n == 0:
        raise SystemExit(f'{p}: no footer found')

    # Heading skips outside the footer
    if p == 'index.html':
        h = h.replace('<h4>Concrete Driveway Restoration</h4>', '<h3>Concrete Driveway Restoration</h3>')
        h = h.replace('<h4>Backyard Deck Revival</h4>', '<h3>Backyard Deck Revival</h3>')
    if p == 'services.html' and 'id="all-services"' not in h:
        h = h.replace('''<section class="section">
  <div class="container">
    <div class="service-grid">''', '''<section class="section" id="all-services">
  <div class="container">
    <div class="section-head">
      <span class="eyebrow">12 Services</span>
      <h2>Every Exterior Cleaning Service We Offer</h2>
    </div>
    <div class="service-grid">''', 1)
    if p == 'blog/index.html' and 'Latest Posts' not in h:
        h = h.replace('''    <div id="blog-list" class="blog-grid">''', '''    <div class="section-head">
      <span class="eyebrow">From the Blog</span>
      <h2>Latest Posts</h2>
    </div>
    <div id="blog-list" class="blog-grid">''', 1)

    # Contact form honeypot (Formspree)
    if p == 'contact.html' and 'name="_gotcha"' not in h:
        h = h.replace('<input type="hidden" name="_subject"',
                      '<input type="text" name="_gotcha" class="hp-field" tabindex="-1" autocomplete="off" aria-hidden="true">\n\n        <input type="hidden" name="_subject"', 1)

    if p == 'contact.html' and 'id="estimate-form"' not in h:
        h = h.replace('<form class="contact-form', '<form id="estimate-form" class="contact-form', 1)

    if h != orig:
        write(p, h)
        changed.append(p)

print(f'{len(changed)} files changed')
for c in changed:
    print('  ', c)
