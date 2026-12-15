"""Session 2 (T4, T5): build county and town service-area pages from content files.

Usage (from the repo root):
    python3 scripts/s2_area_pages.py            # build every page in scripts/content/
    python3 scripts/s2_area_pages.py monmouth   # build one

Each content file in scripts/content/<name>.py defines PAGE (a dict, see the keys used in
render()). The page follows the county page spec in the handoff: H1, intro with the region
phone first, local conditions tied to services, all 12 services, the official municipality
list in columns, FAQ (visible and FAQPage schema), CTA band, nearby counties, breadcrumb.

After building: run s1_t4_schema.py (Service + FAQPage + BreadcrumbList), s2_t2_nav.py (nav
and footer links switch to the new page), s2_t3_hub.py (hub map and cards), build.mjs.
"""
import html
import importlib.util
import json
import os
import sys
from sitelib import (ROOT, SITE, GA4, PHONES, REGIONS, read, write, header_html, drawer_html, footer_html,
                     county_href, county_exists, phone_732_first, link, region_of)

CONTENT = os.path.join(ROOT, 'scripts', 'content')
# Session 3: official municipality lists for all 21 counties (Census 2024 Gazetteer). A content file
# that sets 'county' and no 'municipalities' gets its list from here.
MUNIS = json.load(open(os.path.join(ROOT, 'scripts', 'data', 'nj_municipalities_2024.json'), encoding='utf-8'))

SERVICES = [  # (slug, name) in the order the service pages list them
    ('soft-house-wash', 'Soft House Wash'),
    ('driveway-patio-cleaning', 'Driveway, Patio &amp; Sidewalk Cleaning'),
    ('deck-paver-cleaning', 'Deck &amp; Paver Cleaning'),
    ('gutter-cleaning', 'Gutter Cleaning'),
    ('window-cleaning', 'Exterior Window Cleaning'),
    ('solar-panel-cleaning', 'Solar Panel Cleaning'),
    ('commercial-building-wash', 'Commercial Building Wash'),
    ('awning-cleaning', 'Awning Cleaning'),
    ('dryer-vent-cleaning', 'Dryer Vent Cleaning'),
    ('downspout-jetting', 'Perimeter Downspout Jetting'),
    ('christmas-light-installation', 'Christmas Light Installation'),
    ('snow-removal', 'Snow Removal'),
]


# Service thumbnails the Bergen town pages already used (Session 1 flagged them as stock-looking; kept,
# alt text is the same descriptive alt the services hub uses, with no town claim, per Jon's caption decision).
THUMBS = {
    'soft-house-wash': ('softhouse.jpg', 'Soft house wash on a two-story home'),
    'driveway-patio-cleaning': ('sidewalk.jpg', 'Pressure washing a concrete walkway'),
    'gutter-cleaning': ('gutter.jpg', 'Gutter being flushed with water'),
    'deck-paver-cleaning': ('paver.jpg', 'Surface cleaner on a paver patio'),
    'commercial-building-wash': ('commerica.jpg', 'Pressure washing a commercial storefront'),
    'christmas-light-installation': ('christmalight.jpg', 'Home lit with white Christmas lights at night'),
    'window-cleaning': ('exter.jpg', 'Rinsing an exterior window'),
    'awning-cleaning': ('awning.jpg', 'Cleaning a fabric storefront awning'),
    'downspout-jetting': ('perimeter.jpg', 'Jetting a downspout drain line'),
    'dryer-vent-cleaning': ('dryert.jpg', 'Lint blocking an exterior dryer vent'),
    'solar-panel-cleaning': ('solar.jpg', 'Rinsing rooftop solar panels'),
    'snow-removal': ('snow.jpg', 'Plow truck clearing snow'),
}


def esc_attr(s):
    return s.replace('"', '&quot;')


def load(name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(CONTENT, name + '.py'))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.PAGE


def head(rel, P):
    url = SITE + rel
    t, d = html.unescape(P['title']), html.unescape(P['desc'])
    assert len(t) <= 60, f'{rel}: title {len(t)}: {t}'
    assert 120 <= len(d) <= 160, f'{rel}: description {len(d)}: {d}'
    og_t = esc_attr(P.get('og_title', P['title']))
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{P['title']}</title>
  <meta name="description" content="{esc_attr(P['desc'])}">
  <meta name="robots" content="index, follow">
  <link rel="canonical" href="{url}">
  <link rel="icon" href="../images/favicon.png">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Montserrat:wght@500;600;700&family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="../assets/css/main.css">

  <meta property="og:title" content="{og_t}">
  <meta property="og:description" content="{esc_attr(P['desc'])}">
  <meta property="og:image" content="https://djpowerwashing.net/images/og/og-default.jpg">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta property="og:image:alt" content="D&amp;J Power Washing: based in Saddle Brook, serving all of New Jersey. (201) 917-8510 and (732) 766-6975.">
  <meta property="og:url" content="{url}">
  <meta property="og:type" content="website">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:image" content="https://djpowerwashing.net/images/og/og-default.jpg">

  <!-- Google tag (gtag.js) -->
  <script async src="https://www.googletagmanager.com/gtag/js?id={GA4}"></script>
  <script>
    window.dataLayer = window.dataLayer || [];
    function gtag(){{dataLayer.push(arguments);}}
    gtag('js', new Date());
    gtag('config', '{GA4}');
  </script>
</head>'''


def phone_order(rel):
    return ['732', '201'] if phone_732_first(rel) else ['201', '732']


def render(P):
    rel = f"service-areas/{P['slug']}.html"
    L = lambda t: link(rel, t)  # noqa: E731
    order = phone_order(rel)
    first = PHONES[order[0]]

    # --- crumbs: Home / Service Areas / [County /] Page
    crumbs = [f'<a href="{L("index.html")}">Home</a>', f'<a href="{L("service-areas.html")}">Service Areas</a>']
    if P.get('town_of'):  # Session 4: town pages show their county in the breadcrumb
        crumbs.append(f'<a href="{county_href(rel, P["town_of"])}">{P["town_of"]} County</a>')
    crumbs.append(f'<span>{P["crumb"]}</span>')
    crumbs = ' <span class="sep">/</span> '.join(crumbs)

    # --- conditions
    cond = '\n\n'.join(f'        <h3>{h}</h3>\n' + '\n'.join(f'        <p>{p}</p>' for p in ps)
                       for h, ps in P['conditions'])

    # --- services (all 12, each with a local reason)
    svc_rows = []
    for slug, name in SERVICES:
        reason = P['services'][slug]
        svc_rows.append(f'          <li><a href="{L("services/" + slug + ".html")}"><strong>{name}</strong></a> {reason}</li>')
    assert len(svc_rows) == 12

    # --- towns (official list, in columns; link the ones that have pages)
    towns = []
    chips = P.get('towns_style') == 'chips'
    for name in P.get('municipalities') or MUNIS[P['county']]:
        target = P.get('town_links', {}).get(name)
        if chips:
            towns.append(f'          <a class="chip" href="{L(target)}">{name}</a>' if target else f'          <span class="chip">{name}</span>')
        else:
            towns.append(f'          <li><a href="{L(target)}">{name}</a></li>' if target else f'          <li>{name}</li>')
    if chips:
        towns.append(f'          <a class="chip teal" href="{county_href(rel, P["town_of"])}">All {P["town_of"]} County</a>')
        towns_block = '        <div class="chip-list u-mt-24">\n' + '\n'.join(towns) + '\n        </div>'
    else:
        towns_block = '        <ul class="town-cols">\n' + '\n'.join(towns) + '\n        </ul>'

    # --- Session 4: "Why ... choose D&J" list (Bergen town pages keep this section)
    why = ''
    if P.get('why'):
        why = (f'\n        <h2>{P["why_h2"]}</h2>\n        <ul class="feature-list">\n'
               + '\n'.join(f'          <li><strong>{a}</strong>{b}</li>' for a, b in P['why'])
               + '\n        </ul>\n')

    # --- Session 4: the service card grid the Bergen town pages already had (kept, rewritten per town)
    top = ''
    if P.get('top'):
        eyebrow, h2, lead, cards = P['top']
        cs = []
        for slug, name, blurb in cards:
            img, alt = THUMBS[slug]
            cs.append(f'      <a href="{L("services/" + slug + ".html")}" class="service-card"><div class="thumb">'
                      f'<img loading="lazy" width="426" height="285" src="{L("images/servicethumbs/" + img)}" alt="{alt}">'
                      f'</div><div class="body"><h3>{name}</h3><p>{blurb}</p>'
                      f'<span class="more">See {name.lower().replace("christmas", "Christmas")} &rarr;</span></div></a>')
        top = f'''
<section class="section alt">
  <div class="container">
    <div class="section-head">
      <span class="eyebrow">{eyebrow}</span>
      <h2>{h2}</h2>
      <p class="lead">{lead}</p>
    </div>
    <div class="service-grid">
{chr(10).join(cs)}
    </div>
  </div>
</section>
'''

    # --- FAQ
    faq = '\n'.join(f'''      <details class="faq-item">
        <summary>{q}</summary>
        <div class="answer">{a}</div>
      </details>''' for q, a in P['faq'])

    # --- nearby counties
    nearby = '\n'.join(f'          <a class="chip" href="{county_href(rel, c)}">{c} County</a>' for c in P['nearby'])

    # --- aside phones
    aside_phones = '\n'.join(
        f'          <div class="l">{"North Jersey" if k == "201" else "Central, Shore &amp; South"}</div>\n'
        f'          <a href="{PHONES[k][0]}">{PHONES[k][1]}</a>' for k in order)
    band_phones = ' '.join(
        f'<a href="{PHONES[k][0]}">{PHONES[k][1]}</a> <span class="phone-region">{"North Jersey" if k == "201" else "Central, Shore &amp; South"}</span>'
        for k in order)

    extra = P.get('extra_sections', '')
    main = f'''<main id="main">

<section class="page-hero">
  <div class="container">
    <div class="crumbs">{crumbs}</div>
    <h1>{P['h1']}</h1>
    <p class="lead">{P['lead']}</p>
  </div>
</section>

<section class="section">
  <div class="container">
    <div class="split">
      <div class="prose">
        <!-- PHOTO NEEDED: {P['photo_needed']} -->
        <h2 class="u-mt-0">{P['intro_h2']}</h2>
{chr(10).join(f'        <p>{p}</p>' for p in P['intro'])}

        <h2>{P['conditions_h2']}</h2>
{chr(10).join(f'        <p>{p}</p>' for p in P.get('conditions_intro', []))}
{cond}

        <h2>{P['services_h2']}</h2>
        <p>{P['services_intro']}</p>
        <ul class="svc-list">
{chr(10).join(svc_rows)}
        </ul>

{why}
        <h2 id="towns">{P['towns_h2']}</h2>
{chr(10).join(f'        <p>{p}</p>' for p in ([P['towns_intro']] if isinstance(P['towns_intro'], str) else P['towns_intro']))}
{towns_block}
{chr(10).join(f'        <p>{p}</p>' for p in P.get('towns_after', []))}
      </div>

      <aside class="aside-card">
        <h3>{P['aside'][0]}</h3>
        <p>{P['aside'][1]}</p>
        <a href="{L("contact.html")}" class="btn btn-primary">Get a Free Estimate <span class="arrow">&rarr;</span></a>
        <div class="phone">
{aside_phones}
        </div>
      </aside>
    </div>
  </div>
</section>
{extra}{top}
<section class="section{'' if top else ' alt'}" id="faq">
  <div class="container">
    <div class="section-head">
      <span class="eyebrow">{P['faq_eyebrow']}</span>
      <h2>{P['faq_h2']}</h2>
    </div>
    <div class="faq-section">
{faq}
    </div>
  </div>
</section>

<section class="section">
  <div class="container">
    <div class="cta-banner">
      <div>
        <span class="eyebrow dark">{P['cta'][0]}</span>
        <h2>{P['cta'][1]}</h2>
        <p>{P['cta'][2]}</p>
        <div class="phone-line">{band_phones}</div>
      </div>
      <div class="actions">
        <a href="{L("contact.html")}" class="btn btn-primary">Get a Free Estimate <span class="arrow">&rarr;</span></a>
        <a href="{first[0]}" class="btn btn-secondary light">Call {first[1]}</a>
      </div>
    </div>
  </div>
</section>

<section class="section nearby">
  <div class="container">
    <div class="section-head">
      <span class="eyebrow">{P['nearby_eyebrow']}</span>
      <h2>{P['nearby_h2']}</h2>
      <p class="lead">{P['nearby_intro']}</p>
    </div>
    <div class="chip-list">
{nearby}
          <a class="chip teal" href="{L("service-areas.html")}">All service areas</a>
    </div>
  </div>
</section>

</main>'''

    page = f'''{head(rel, P)}
<body>
<a class="skip-link" href="#main">Skip to main content</a>

{header_html(rel)}

{drawer_html(rel)}

{main}

{footer_html(rel)}

<script src="{L("assets/js/main.js")}"></script>
</body>
</html>
'''
    write(rel, page)
    return rel


def main(names):
    names = names or sorted(f[:-3] for f in os.listdir(CONTENT) if f.endswith('.py') and not f.startswith('_'))
    for n in names:
        print('built', render(load(n)))


if __name__ == '__main__':
    main(sys.argv[1:])
