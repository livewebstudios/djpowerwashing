"""Session 3, Task 5: internal linking. Safe to re-run (every block is replaced, never stacked).

1. Every service page: the "Beyond Bergen County" paragraph links every county it names (Morris and
   Warren had no page before), and a "Where We Work" block follows it with the four regions, each
   with its phone and all of its county pages.
2. Home: a "Serving All 21 New Jersey Counties" band inside the "Based in Saddle Brook" section,
   linking every county page and the hub.
3. Blog posts (_content/posts.json): each post links the service pages it talks about and the
   service areas hub. Done with exact, one-time string edits, so a re-run changes nothing.
Run s2_t2_nav.py afterwards only if REGIONS changed (it doesn't touch these blocks).
"""
import json
import os
import re
from sitelib import ROOT, REGIONS, PHONES, BERGEN_TOWNS, read, write, link, county_href

SERVICE_PAGES = sorted(f'services/{f}' for f in os.listdir(os.path.join(ROOT, 'services')) if f.endswith('.html'))
START, END = '<!-- S3:where-we-work -->', '<!-- /S3:where-we-work -->'
HSTART, HEND = '<!-- S3:county-band -->', '<!-- /S3:county-band -->'
SWATCH = {'north-jersey': 'r-north', 'central-jersey': 'r-central', 'jersey-shore': 'r-shore', 'south-jersey': 'r-south'}


def strip_block(h, a, b):
    return re.sub(r'\n?[ \t]*' + re.escape(a) + r'.*?' + re.escape(b) + r'\n?', '\n', h, flags=re.S)


def where_we_work(rel, snow):
    rows = []
    for rid, name, phone, counties in REGIONS:
        tel, num, _ = PHONES[phone]
        cs = ', '.join(f'<a href="{county_href(rel, c)}">{c}</a>' for c in counties)
        rows.append(f'          <li><a href="{link(rel, "service-areas.html#" + rid)}"><strong>{name}</strong></a> '
                    f'<a href="{tel}">{num}</a>. {cs}.</li>')
    note = ('Snow work depends on the storm and the street, so call the line for your region to ask about yours.'
            if snow else 'Every county has its own page with its towns and the right number to call.')
    return (f'        {START}\n        <h3>Where We Work</h3>\n        <p>{note}</p>\n        <ul class="svc-list">\n'
            + '\n'.join(rows) + f'\n        </ul>\n        {END}\n')


def services():
    n = 0
    for rel in SERVICE_PAGES:
        h = strip_block(read(rel), START, END)
        # link the county names that had no page when Session 1 wrote this paragraph
        m = re.search(r'<p>Beyond Bergen County, D&amp;J works across all of New Jersey\..*?</p>\n', h, re.S)
        assert m, rel
        p = m.group(0)
        p = p.replace(', Morris, ', f', <a href="{county_href(rel, "Morris")}">Morris</a>, ')
        p = p.replace(' and Warren counties', f' and <a href="{county_href(rel, "Warren")}">Warren</a> counties')
        p += where_we_work(rel, rel.endswith('snow-removal.html'))
        h = h[:m.start()] + p + h[m.end():]
        # the home-base paragraph names Bergen towns that have pages but were never linked
        m = re.search(r'<p>[^\n]*Close to our Saddle Brook home base[^\n]*</p>', h)
        if m:
            q = m.group(0)
            for slug, town in BERGEN_TOWNS:
                q = re.sub(r'(?<=[ ,])' + re.escape(town) + r'(?=[,.]| and )',
                           f'<a href="../service-areas/{slug}.html">{town}</a>', q, count=1) \
                    if f'>{town}</a>' not in q else q
            h = h[:m.start()] + q + h[m.end():]
        write(rel, h)
        n += 1
    print('where we work:', n, 'service pages')


def home():
    rel = 'index.html'
    h = strip_block(read(rel), HSTART, HEND)
    cols = []
    for rid, name, phone, counties in REGIONS:
        tel, num, _ = PHONES[phone]
        chips = '\n'.join(f'          <a class="chip" href="{county_href(rel, c)}">{c}</a>' for c in counties)
        cols.append(f'''      <div class="county-band-col">
        <h4><span class="swatch {SWATCH[rid]}" aria-hidden="true"></span><a href="service-areas.html#{rid}">{name}</a></h4>
        <a class="county-band-phone" href="{tel}">{num}</a>
        <div class="chip-list">
{chips}
        </div>
      </div>''')
    band = f'''    {HSTART}
    <div class="county-band">
      <h3>Serving All 21 New Jersey Counties</h3>
      <p>Pick your county to see the towns we cover, what local homes deal with, and which crew to call.</p>
      <div class="county-band-grid">
{chr(10).join(cols)}
      </div>
      <a href="service-areas.html" class="btn btn-primary">See the Service Area Map <span class="arrow">&rarr;</span></a>
    </div>
    {HEND}
'''
    # inside the "Based in Saddle Brook" section, after its area grid
    m = re.search(r'(<h2>Based in Saddle Brook\. Serving All of New Jersey\.</h2>.*?<div class="area-grid">.*?\n    </div>\n)', h, re.S)
    assert m, 'home area grid'
    h = h[:m.end()] + band + h[m.end():]
    write(rel, h)
    print('home: county band')


HUB = '../service-areas.html'
S = '../services/'
POST_EDITS = {
    'how-often-power-wash-home-new-jersey': [
        ('**Vinyl and aluminum siding:**', f'**Vinyl and aluminum siding** ([soft house wash]({S}soft-house-wash.html)):'),
        ('**Concrete driveways and walkways:**', f'**Concrete driveways and walkways** ([driveway cleaning]({S}driveway-patio-cleaning.html)):'),
        ('**Wooden decks:**', f'**Wooden decks** ([deck cleaning]({S}deck-paver-cleaning.html)):'),
        ('**Gutters:**', f'**Gutters** ([gutter cleaning]({S}gutter-cleaning.html)):'),
        ('and serves all of New Jersey. Call', f'and serves [all 21 New Jersey counties]({HUB}). Call'),
    ],
    'soft-wash-vs-pressure-wash-difference': [
        ('Your driveway gets pressure. Your siding gets a soft wash.',
         f'Your driveway gets [pressure]({S}driveway-patio-cleaning.html). Your siding gets a [soft wash]({S}soft-house-wash.html).'),
        ('Your deck gets the treatment it needs', f'Your [deck]({S}deck-paver-cleaning.html) gets the treatment it needs'),
        ('Free estimates anywhere in New Jersey.', f'Free estimates anywhere in [New Jersey]({HUB}).'),
    ],
    '5-signs-driveway-needs-cleaning-before-summer': [
        ('cleans driveways across New Jersey.',
         f'cleans [driveways, patios and sidewalks]({S}driveway-patio-cleaning.html) across [all 21 New Jersey counties]({HUB}). '
         f'Paver driveways get their own care: see [deck and paver cleaning]({S}deck-paver-cleaning.html).'),
    ],
    'commercial-power-washing-bergen-county-nj': [
        ('and a full building wash once or twice a year.',
         f'and a full [building wash]({S}commercial-building-wash.html) once or twice a year. '
         f'Storefront [awnings]({S}awning-cleaning.html) and parking lots need the same attention.'),
        ('handles commercial accounts across New Jersey.', f'handles commercial accounts across [New Jersey]({HUB}).'),
    ],
    'gutter-cleaning-spring-fall-new-jersey': [
        ('We clean gutters and flush downspouts completely.',
         f'We [clean gutters]({S}gutter-cleaning.html) and flush downspouts completely.'),
        ('flag any drainage issues we notice while we\'re up there.',
         f'flag any drainage issues we notice while we\'re up there. If a buried drain line is packed solid, '
         f'[perimeter downspout jetting]({S}downspout-jetting.html) clears it.'),
        ('Based in Saddle Brook and serving all of New Jersey.', f'Based in Saddle Brook and serving [all of New Jersey]({HUB}).'),
    ],
    'christmas-light-installation-bergen-county-nj': [
        ('Professional installation means your home looks great',
         f'[Professional installation]({S}christmas-light-installation.html) means your home looks great'),
        ('Rochelle Park, Paramus, Fair Lawn and Hackensack out across New Jersey.',
         f'Rochelle Park, Paramus, Fair Lawn and Hackensack out across [New Jersey]({HUB}). '
         f'Closer to home, see our [Bergen County](../service-areas/bergen-county-nj.html) page.'),
    ],
}


def posts():
    path = os.path.join(ROOT, '_content', 'posts.json')
    raw = open(path, encoding='utf-8').read()
    data = json.loads(raw)
    lst = data if isinstance(data, list) else data['posts']
    changed = 0
    for p in lst:
        for old, new in POST_EDITS.get(p['slug'], []):
            if new in p['body']:
                continue  # already applied
            assert p['body'].count(old) == 1, (p['slug'], old)
            p['body'] = p['body'].replace(old, new)
            changed += 1
    indent = 2 if raw.startswith('{\n  ') or raw.startswith('[\n  ') else None
    with open(path, 'w', encoding='utf-8', newline='\n') as fh:
        fh.write(json.dumps(data, indent=indent, ensure_ascii=False) + ('\n' if raw.endswith('\n') else ''))
    print('posts: edits applied', changed)


if __name__ == '__main__':
    services()
    home()
    posts()
