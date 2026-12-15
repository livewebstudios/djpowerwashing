"""S0 T2: Christmas band on Home (under the stats bar, above "What D&J Power Washing Does
Best") and a Booking Now pill on the services-grid Christmas card. Safe to re-run.

Both carry data-until from sitelib.SEASON and hide themselves after that day.
Photo: images/christmas/*.jpg if Danielle has supplied real install photos, else the blog
image, with no caption (photo notes were removed sitewide in 0385f44; Session 1 T1).
Run from the repo root: python3 scripts/s0_t2_home.py
"""
import glob
import os
import re
from sitelib import ROOT, SEASON, read, write

START, END = '<!-- SEASON:BAND:START -->', '<!-- SEASON:BAND:END -->'
U = SEASON['until']
CHECK = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" aria-hidden="true"><path d="M20 6L9 17l-5-5"/></svg>'


def christmas_photo():
    """(src from the site root, width, height, alt, caption or None)."""
    real = sorted(glob.glob(os.path.join(ROOT, 'images', 'christmas', '*.jpg')))
    if real:
        raise SystemExit('images/christmas/ has photos: wire the real photo in here (see the handoff, Photos)')
    return ('images/blog/blog-christmas-lights.jpg', 1408, 768,
            'Two-story house at dusk with white Christmas lights along the roofline and on the shrubs',
            None)  # no photo note: Jon removed them sitewide (0385f44); Session 1 T1 dropped this one


def band():
    src, w, h, alt, cap = christmas_photo()
    checks = '\n'.join(f'          <li>{CHECK} {t}</li>' for t in [
        'Design Consultation', 'Commercial-Grade LEDs', 'In-Season Repairs Included', 'Takedown and Storage Included'])
    figcap = f'\n          <figcaption class="photo-note">{cap}</figcaption>' if cap else ''
    return f'''{START}
<!-- ========== CHRISTMAS LIGHTS (season band, hides itself after {U}) ========== -->
<section class="section season-band-section" data-until="{U}" aria-labelledby="season-band-h">
  <div class="container">
    <div class="season-band reveal-up" data-link-location="season_band">
      <div class="season-band-copy">
        <span class="eyebrow dark">Holiday Lights</span>
        <h2 id="season-band-h">Christmas Lights, Without the Ladder</h2>
        <p class="season-band-lead">We design it, hang it, fix it if a strand goes out, and take it all down after the holidays. Homes and businesses across New Jersey.</p>
        <ul class="season-checks">
{checks}
        </ul>
        <p class="season-band-line">Call for open December dates.</p>
        <div class="season-actions">
          <a href="contact.html?service=christmas" class="btn btn-primary">Get a Free Christmas Light Quote <span class="arrow">&rarr;</span></a>
          <div class="season-calls">
            <div class="season-call"><a href="tel:2019178510" class="btn btn-secondary light">Call (201) 917-8510</a><span class="season-call-region">North Jersey</span></div>
            <div class="season-call"><a href="tel:7327666975" class="btn btn-secondary light">Call (732) 766-6975</a><span class="season-call-region">Central, Shore and South</span></div>
          </div>
        </div>
        <a href="services/christmas-light-installation.html" class="season-band-link">See Christmas light installation <span class="arrow" aria-hidden="true">&rarr;</span></a>
      </div>
      <figure class="season-band-media">
        <img loading="lazy" width="{w}" height="{h}" src="{src}" alt="{alt}">{figcap}
      </figure>
    </div>
  </div>
</section>
{END}'''


rel = 'index.html'
h = orig = read(rel)
b = band()
if START in h:
    h = re.sub(re.escape(START) + r'.*?' + re.escape(END), lambda m: b, h, count=1, flags=re.S)
else:
    anchor = '<!-- ========== SERVICES PREVIEW ========== -->'
    if h.count(anchor) != 1:
        raise SystemExit('services preview anchor not found once')
    h = h.replace(anchor, b + '\n\n' + anchor, 1)

# Booking Now pill on the Christmas card in the services grid
pill = f'<span class="season-pill" data-until="{U}">Booking Now</span>'
card = re.compile(r'(<a href="services/christmas-light-installation\.html" class="service-card[^"]*"[^>]*>\s*<div class="thumb">)(?:<span class="season-pill"[^>]*>[^<]*</span>)?')
h, n = card.subn(lambda m: m.group(1) + pill, h, count=1)
if n != 1:
    raise SystemExit('Christmas service card not found')

if h != orig:
    write(rel, h)
    print('index.html updated')
else:
    print('index.html unchanged')
