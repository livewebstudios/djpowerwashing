"""Session 3, Task 4: bring the seven original county pages up to the county page spec.

Usage (from the repo root):
    python3 scripts/s3_t4_refresh.py            # all seven
    python3 scripts/s3_t4_refresh.py essex      # one

Rule 8 (don't break what ranks): every page keeps its URL, title, meta description, H1 and every
existing section and paragraph. This script only ADDS:
  - a crew paragraph at the top of the intro (region crew, region phone first)
  - "What <County> County Homes and Businesses Deal With" (government-sourced local conditions)
  - the full official municipality list in columns (Census 2024 Gazetteer, scripts/data/)
  - a county FAQ (visible, and FAQPage schema via s1_t4_schema.py)
  - a "Call <region phone>" button in the CTA band, phones in region order
  - "Nearby Counties" links (Census county adjacency file)
The one thing it replaces: the old self-linking town chips (each chip linked back to the same county
page) become the full municipality list. Bergen keeps its chips, which link to real town pages.

Safe to re-run: it always starts from the page as Session 2 left it (commit BASE), then the usual
s2_t2_nav.py and s1_t4_schema.py runs rebuild nav, footer and schema.

Content per county: scripts/content/refresh/<county>.py (REFRESH dict).
"""
import importlib.util
import json
import os
import re
import subprocess
import sys
from sitelib import ROOT, PHONES, BERGEN_TOWNS, OTHER_TOWNS, write, county_href, link, phone_732_first

BASE = '8792903'  # Session 2's last commit: the pages exactly as they ranked going into Session 3
CONTENT = os.path.join(ROOT, 'scripts', 'content', 'refresh')
MUNIS = json.load(open(os.path.join(ROOT, 'scripts', 'data', 'nj_municipalities_2024.json'), encoding='utf-8'))
COUNTIES = ['bergen', 'passaic', 'hudson', 'essex', 'union', 'sussex', 'ocean']


def load(name):
    spec = importlib.util.spec_from_file_location('refresh_' + name, os.path.join(CONTENT, name + '.py'))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.REFRESH


def base_html(rel):
    return subprocess.run(['git', 'show', f'{BASE}:{rel}'], cwd=ROOT, check=True, capture_output=True,
                          text=True).stdout


def once(pattern, repl, h, label, flags=re.S):
    new, n = re.subn(pattern, repl, h, count=1, flags=flags)
    if n != 1:
        raise SystemExit(f'{label}: pattern not found')
    return new


def phone_label(k):
    return 'North Jersey' if k == '201' else 'Central, Shore &amp; South'


def refresh(name):
    R = load(name)
    county = R['county']
    rel = f'service-areas/{name}-county-nj.html'
    h = base_html(rel)
    # Bergen has exactly 70 municipalities (Census 2024 Gazetteer), not "70+"
    h = h.replace('across all 70+ municipalities of Bergen County', 'across all 70 municipalities of Bergen County')
    order = ['732', '201'] if phone_732_first(rel) else ['201', '732']
    first = PHONES[order[0]]

    # 1. crew paragraph(s) right under the intro heading
    crew = '\n'.join(f'        <p>{p}</p>' for p in R['crew'])
    h = once(r'(<h2 class="u-mt-0">.*?</h2>\n)', r'\1' + crew.replace('\\', r'\\') + '\n', h, 'intro')

    # 2. local conditions, before the services list
    cond = [f'        <h2>{R["conditions_h2"]}</h2>']
    cond += [f'        <p>{p}</p>' for p in R.get('conditions_intro', [])]
    for h3, ps in R['conditions']:
        cond.append(f'        <h3>{h3}</h3>')
        cond += [f'        <p>{p}</p>' for p in ps]
    cond = '\n'.join(cond) + '\n\n'
    h = once(r'([ \t]*<h2>Our Power Washing Services Across)', lambda m: cond + m.group(1), h, 'conditions')

    # 3. full municipality list (Census 2024 Gazetteer), in columns
    # Session 4: link every town that has its own page (Bergen's 13, plus the new towns in this county)
    towns_by_name = {n: slug for slug, n in BERGEN_TOWNS} if name == 'bergen' else {}
    towns_by_name.update({n: slug for slug, n, c in OTHER_TOWNS if c == county})
    items = []
    for m in MUNIS[county]:
        short = re.sub(r' (Borough|Township|City|Town|Village)$', '', m)
        slug = towns_by_name.get(short)
        items.append(f'          <li><a href="{slug}.html">{m}</a></li>' if slug else f'          <li>{m}</li>')
    towns = (f'        <p>{R["towns_full_intro"]}</p>\n        <ul class="town-cols">\n' + '\n'.join(items)
             + '\n        </ul>\n')
    if name == 'bergen':  # chips link to real town pages: keep them, add the full list after
        h = once(r'(<div class="chip-list u-mt-24">.*?</div>\n)', lambda m: m.group(1) + towns, h, 'towns')
    else:  # chips only linked back to this same page: the full list replaces them
        h = once(r'\n?[ \t]*<div class="chip-list u-mt-24">.*?</div>\n', '\n' + towns, h, 'towns')

    # 4. aside phones in region order
    aside = '\n'.join(f'          <div class="l">{phone_label(k)}</div>\n          <a href="{PHONES[k][0]}">{PHONES[k][1]}</a>'
                      for k in order)
    h = once(r'(<aside class="aside-card">.*?<div class="phone">\n).*?(\n[ \t]*</div>\n[ \t]*</aside>)',
             lambda m: m.group(1) + aside + m.group(2), h, 'aside')

    # 5. CTA band: phones in region order, plus a Call button for the region line
    line = ' '.join(f'<a href="{PHONES[k][0]}">{PHONES[k][1]}</a> <span class="phone-region">{phone_label(k)}</span>'
                    for k in order)
    h = once(r'<div class="phone-line">.*?</div>', f'<div class="phone-line">{line}</div>', h, 'phone-line')
    h = once(r'(<div class="actions"><a href="\.\./contact\.html" class="btn btn-primary">.*?</a>)(</div>)',
             lambda m: m.group(1) + f' <a href="{first[0]}" class="btn btn-secondary light">Call {first[1]}</a>' + m.group(2),
             h, 'cta call')

    # 6. FAQ before the CTA band, nearby counties after it
    faq = '\n'.join(f'''      <details class="faq-item">
        <summary>{q}</summary>
        <div class="answer">{a}</div>
      </details>''' for q, a in R['faq'])
    faq_sec = f'''<section class="section alt" id="faq">
  <div class="container">
    <div class="section-head">
      <span class="eyebrow">{county} County FAQ</span>
      <h2>{R["faq_h2"]}</h2>
    </div>
    <div class="faq-section">
{faq}
    </div>
  </div>
</section>

'''
    h = once(r'(<section class="section">\s*<div class="container">\s*<div class="cta-banner">)',
             lambda m: faq_sec + m.group(1), h, 'faq')
    chips = '\n'.join(f'          <a class="chip" href="{county_href(rel, c)}">{c} County</a>' for c in R['nearby'])
    nearby = f'''
<section class="section nearby">
  <div class="container">
    <div class="section-head">
      <span class="eyebrow">Nearby Counties</span>
      <h2>{R["nearby_h2"]}</h2>
      <p class="lead">{R["nearby_intro"]}</p>
    </div>
    <div class="chip-list">
{chips}
          <a class="chip teal" href="{link(rel, 'service-areas.html')}">All service areas</a>
    </div>
  </div>
</section>

</main>'''
    h = once(r'\n*</main>', nearby, h, 'nearby')
    write(rel, h)
    return rel


def main(names):
    for n in names or COUNTIES:
        print('refreshed', refresh(n))


if __name__ == '__main__':
    main(sys.argv[1:])
