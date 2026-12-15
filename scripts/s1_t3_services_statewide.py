"""Session 1, Task 3: the 12 service pages go statewide.

RUN ONCE, in order (T1 -> T6). T5 rewrites some of the sentences this script matches,
so re-running it after T5 stops with "text not found" before writing anything.

Keeps each page's URL, primary keyword phrase (title + H1) and every existing
section. "Bergen County" becomes "New Jersey" where Bergen is not the subject.
The "Across Bergen County" town paragraph keeps its Bergen towns (they are the
home-base towns) and gains a statewide paragraph linking the county pages.

In-season depth: Christmas light installation (booking, takedown, commercial
displays) and snow removal (residential vs. commercial, storm response, where
we plow). Only facts already stated on the site are used.

Also, sitewide: both phone numbers on every CTA band and aside card, in region
order (decision 3), with no inline styles and no em dashes.
"""
import re
from sitelib import pages, read, write, set_head, replace_all, PHONE_732_FIRST

REGION_PARA = (
    '<p>Beyond Bergen County, D&amp;J works across all of New Jersey. The North Jersey crew covers '
    '<a href="../service-areas/passaic-county-nj.html">Passaic</a>, '
    '<a href="../service-areas/hudson-county-nj.html">Hudson</a>, '
    '<a href="../service-areas/essex-county-nj.html">Essex</a>, Morris, '
    '<a href="../service-areas/sussex-county-nj.html">Sussex</a> and Warren counties at '
    '<a href="tel:2019178510">(201) 917-8510</a>. Central Jersey, the Shore and South Jersey, including '
    '<a href="../service-areas/union-county-nj.html">Union</a> and '
    '<a href="../service-areas/ocean-county-nj.html">Ocean</a> counties, book through '
    '<a href="tel:7327666975">(732) 766-6975</a>. See every county on the '
    '<a href="../service-areas.html">service areas page</a>.</p>'
)

SERVICES = {
    'awning-cleaning': dict(
        title='Awning Cleaning in New Jersey | D&amp;J Power Washing',
        desc='Professional awning cleaning across New Jersey. D&J Power Washing safely cleans fabric and metal awnings on homes and storefronts. Free estimates.',
        og_desc='Fabric and metal awning cleaning for homes and storefronts. Based in Saddle Brook. Serving all of New Jersey.',
        alt='Cleaning a fabric storefront awning'),
    'christmas-light-installation': dict(
        title='Christmas Light Installation in NJ | D&amp;J Power Washing',
        desc='Christmas light installation in NJ for homes and businesses: design, commercial-grade LEDs, in-season repairs, takedown and storage. Free estimates.',
        og_desc='Holiday lights designed, installed, fixed mid-season and taken down. Homes and businesses across New Jersey.',
        alt='Home lit with white Christmas lights at night'),
    'commercial-building-wash': dict(
        title='Commercial Building Wash in New Jersey | D&amp;J Power Washing',
        desc='Commercial building washing across New Jersey for storefronts, offices, restaurants and warehouses. Family-owned D&J Power Washing. Free estimates.',
        og_desc='Storefronts, offices and warehouses washed right. Based in Saddle Brook. Serving all of New Jersey.',
        alt='Pressure washing a commercial storefront'),
    'deck-paver-cleaning': dict(
        title='Deck &amp; Paver Cleaning and Sanding in NJ | D&amp;J Power Washing',
        desc='Deck cleaning and paver cleaning with joint re-sanding across New Jersey. D&J Power Washing restores wood decks and brick pavers. Free estimates.',
        og_desc='Wood decks and paver patios cleaned, brightened and re-sanded. Based in Saddle Brook. Serving all of New Jersey.',
        alt='Surface cleaner on a paver patio'),
    'downspout-jetting': dict(
        title='Perimeter Downspout Jetting in NJ | D&amp;J Power Washing',
        desc='Perimeter downspout jetting across New Jersey. D&J Power Washing clears clogged downspouts and drain lines to protect your foundation. Free estimates.',
        og_desc='Clogged downspouts and underground drain lines cleared. Based in Saddle Brook. Serving all of New Jersey.',
        alt='Jetting a downspout drain line'),
    'driveway-patio-cleaning': dict(
        title='Driveway, Patio &amp; Sidewalk Cleaning in NJ | D&amp;J',
        desc='Driveway, patio and sidewalk pressure washing across New Jersey. D&J Power Washing lifts oil, algae and grime from concrete and pavers. Free estimates.',
        og_desc='Oil, tire marks and algae lifted from concrete and pavers. Based in Saddle Brook. Serving all of New Jersey.',
        alt='Pressure washing a concrete walkway'),
    'dryer-vent-cleaning': dict(
        title='Dryer Vent Cleaning in New Jersey | D&amp;J Power Washing',
        desc='Dryer vent cleaning across New Jersey. D&J Power Washing removes lint, debris and blockages that cause dryer fires and slow drying. Free estimates.',
        og_desc='Lint and blockages cleared from dryer vents. Based in Saddle Brook. Serving all of New Jersey.',
        alt='Lint blocking an exterior dryer vent'),
    'gutter-cleaning': dict(
        title='Gutter Cleaning in New Jersey | D&amp;J Power Washing',
        desc='Gutter cleaning across New Jersey. D&J Power Washing clears leaves, debris and clogs from gutters and downspouts so water drains away. Free estimates.',
        og_desc='Gutters and downspouts cleared so water flows away from your house. Based in Saddle Brook. Serving all of New Jersey.',
        alt='Gutter being flushed with water'),
    'snow-removal': dict(
        title='Snow Removal in New Jersey | D&amp;J Power Washing',
        desc='Residential and commercial snow removal in New Jersey: driveways, walkways, parking lots, salting and de-icing on seasonal contracts. Free quotes.',
        og_desc='Driveways, walkways and parking lots cleared and salted all winter. Based in Saddle Brook. Serving New Jersey.',
        alt='Plow truck clearing snow'),
    'soft-house-wash': dict(
        title='Soft House Wash in New Jersey | D&amp;J Power Washing',
        desc='Soft house wash across New Jersey for vinyl, stucco, stone and painted siding. Low-pressure cleaning that kills algae and mildew. Free estimates.',
        og_desc='Low-pressure soft washing for siding, stucco and stone. Based in Saddle Brook. Serving all of New Jersey.',
        alt='Soft house wash on a two-story home'),
    'solar-panel-cleaning': dict(
        title='Solar Panel Cleaning in New Jersey | D&amp;J Power Washing',
        desc='Solar panel cleaning across New Jersey. D&J Power Washing removes pollen, dust and bird droppings with panel-safe, low-pressure methods. Free estimates.',
        og_desc='Panel-safe cleaning that clears pollen, dust and droppings. Based in Saddle Brook. Serving all of New Jersey.',
        alt='Rinsing rooftop solar panels'),
    'window-cleaning': dict(
        title='Exterior Window Cleaning in New Jersey | D&amp;J Power Washing',
        desc='Streak-free exterior window cleaning across New Jersey for homes and businesses. D&J Power Washing clears dirt, pollen and water spots. Free estimates.',
        og_desc='Streak-free exterior windows for homes and businesses. Based in Saddle Brook. Serving all of New Jersey.',
        alt='Rinsing an exterior window'),
}

MAIN_RULES = [
    (r'<h1>(Professional|Reliable) (.+?) in Bergen County, NJ</h1>', r'<h1>\1 \2 in New Jersey</h1>'),
    (r'Expert (.+?) for (Homes &amp; Businesses|Businesses) in Bergen County</h2>', r'Expert \1 for \2 in New Jersey</h2>'),
    (r'Why D&amp;J Power Washing for (.+?) in Bergen County\?</h2>', r'Why D&amp;J Power Washing for \1 in New Jersey?</h2>'),
    (r'<h2>(.+?) for (?:Homes &amp; Businesses|Businesses) Across Bergen County</h2>', r'<h2>\1 Across New Jersey</h2>'),
    (r'<span class="eyebrow dark">Bergen County, NJ</span>', '<span class="eyebrow dark">All of New Jersey</span>'),
    (r'(<h2>Get a Free .+?) in Bergen County, NJ</h2>', r'\1 in New Jersey</h2>'),
    (r'(?:throughout|across) Bergen County, NJ\. From our Saddle Brook home base we (regularly )?(serve|work in)',
     r'across New Jersey. Close to our Saddle Brook home base we \1\2'),
    (r', and surrounding North Jersey (?:communities|towns|commercial corridors)\.</p>',
     ', and the towns around them.</p>\n        ' + REGION_PARA),
    (r', and surrounding North Jersey towns\. (Whether you have a single-story ranch[^<]*)</p>',
     r', and the towns around them. \1</p>\n        ' + REGION_PARA),
]
PHRASES = [
    ("Bergen County's storm drains", 'local storm drains'),
    ('a Bergen County winter', 'a New Jersey winter'),
    ("Bergen County's wet springs", "New Jersey's wet springs"),
    ('Bergen County is full of mature trees — and that means full gutters.', 'New Jersey is full of mature trees, and that means full gutters.'),
    ('helps Bergen County businesses', 'helps New Jersey businesses'),
    ('and in Bergen County, with our pollen-heavy spring', 'and in New Jersey, with our pollen-heavy spring'),
    ('for your peace of mind in Bergen County.', 'for your peace of mind.'),
]
FALLBACK = [
    (r'(?:throughout|across) Bergen County, NJ', 'across New Jersey'),
    (r'(?:throughout|across) Bergen County\b', 'across New Jersey'),
]

CHRISTMAS_DEPTH = '''<h2>Booking, Takedown and Commercial Displays</h2>
        <h3>When to Book Christmas Light Installation</h3>
        <p>We start booking the holiday season in early autumn, and the calendar fills fast. Book before Halloween and you get first pick of installation dates.</p>
        <p>Reading this in December? Call anyway and ask which install dates are still open in your part of the state. North Jersey: <a href="tel:2019178510">(201) 917-8510</a>. Central Jersey, the Shore and South Jersey: <a href="tel:7327666975">(732) 766-6975</a>.</p>
        <h3>Takedown and Storage After the Holidays</h3>
        <p>Takedown is part of the job, not an add-on. After the season we remove every clip and strand and store your lights cleanly for next year. Nothing left hanging on the gutters. No tangled boxes in the basement.</p>
        <h3>Commercial Holiday Displays</h3>
        <p>Storefronts, corporate properties and multi-building campuses get the same full-service package as a house: design, commercial-grade LEDs, in-season repairs and takedown. Rooflines, trees, columns, walkways and signage can all be lit.</p>
        <p>If a strand goes out mid-season, we come back and fix it. That's included with the install.</p>

        '''

SNOW_DEPTH = '''<h2>Residential vs. Commercial Snow Removal</h2>
        <h3>Residential Snow Removal</h3>
        <p>For homes we clear driveways, walkways and sidewalks, then salt or de-ice them so they don't refreeze overnight. You sign on for the season before the first storm, so you're already on the schedule when it snows.</p>
        <h3>Commercial Snow Removal</h3>
        <p>For businesses and property managers we plow parking lots and clear entrances, sidewalks, ADA paths and fire lanes. Priority zones get marked during the property walk, before winter starts. Single storefronts and multi-tenant lots both work.</p>
        <h3>How Storm Response Works</h3>
        <p>Every contract has a trigger depth. When a storm reaches it, we mobilize. Driveways and walkways get cleared, lots get plowed and salted on schedule, and we keep going when the snow gets heavy. Pricing is per-storm, per-event or a flat seasonal rate, agreed before winter.</p>
        <h3>Where We Plow</h3>
        <p>Snow removal runs on seasonal contracts booked through the fall. Want to know whether your address can still get on the schedule this winter? Call the crew for your region. North Jersey: <a href="tel:2019178510">(201) 917-8510</a>. Central Jersey, the Shore and South Jersey: <a href="tel:7327666975">(732) 766-6975</a>.</p>

        '''


def services():
    for slug, s in SERVICES.items():
        rel = f'services/{slug}.html'
        h = read(rel)
        og_title = s['title'].replace(' | D&amp;J Power Washing', '').replace(' | D&amp;J', '') + ' | D&amp;J Power Washing'
        h = set_head(h, rel, title=s['title'], desc=s['desc'], og_title=og_title, og_desc=s['og_desc'])
        a, b = h.index('<main'), h.index('</main>')
        m = h[a:b]
        for pat, repl in MAIN_RULES:
            m = re.sub(pat, repl, m)
        for old, new in PHRASES:
            m = m.replace(old, new)
        for pat, repl in FALLBACK:
            m = re.sub(pat, repl, m)
        m = re.sub(r'alt="[^"]*? in Bergen County NJ \| D&J Power Washing"', f'alt="{s["alt"]}"', m)
        if slug == 'christmas-light-installation' and 'Booking, Takedown and Commercial Displays' not in m:
            anchor = '<h2>Why D&amp;J Power Washing for Christmas Lights in New Jersey?</h2>'
            assert anchor in m, 'christmas anchor'
            m = m.replace(anchor, CHRISTMAS_DEPTH + anchor)
            m = m.replace('<h1>Professional Christmas Light Installation in New Jersey</h1>',
                          '<h1>Professional Christmas Light Installation in NJ</h1>')
        if slug == 'snow-removal' and 'Residential vs. Commercial Snow Removal' not in m:
            anchor = '<h2>Why D&amp;J Power Washing for Snow Removal in New Jersey?</h2>'
            assert anchor in m, 'snow anchor'
            m = m.replace(anchor, SNOW_DEPTH + anchor)
        h = h[:a] + m + h[b:]
        left = re.findall(r'.{40}Bergen County.{30}', h[h.index('<main'):h.index('</main>')])
        left = [x for x in left if 'bergen-county-nj.html' not in x and 'Beyond Bergen County' not in x]
        if left:
            print('  check by eye:', rel, left)
        write(rel, h)
        print('updated', rel)


def phones_html(first_732, kind):
    nums = [('2019178510', '(201) 917-8510', 'North Jersey'),
            ('7327666975', '(732) 766-6975', 'Central, Shore &amp; South')]
    if first_732:
        nums.reverse()
    if kind == 'line':
        inner = ' '.join(f'<a href="tel:{t}">{n}</a> <span class="phone-region">{r}</span>' for t, n, r in nums)
        return f'<div class="phone-line">{inner}</div>'
    rows = '\n'.join(f'          <div class="l">{r}</div>\n          <a href="tel:{t}">{n}</a>' for t, n, r in nums)
    return f'<div class="phone">\n{rows}\n        </div>'


def sitewide_phones():
    for rel in pages():
        h = orig = read(rel)
        first = rel in PHONE_732_FIRST
        if rel == 'index.html':
            h = re.sub(r'<div class="phone-line">\s*(<svg[^>]*>.*?</svg>)\s*<a href="tel:2019178510" style="color:inherit">\(201\) 917-8510</a>\s*</div>',
                       lambda m: phones_html(False, 'line').replace('<div class="phone-line">', '<div class="phone-line">' + m.group(1).replace(' width="20" height="20"', ' aria-hidden="true"') + ' '), h, flags=re.S)
        h = re.sub(r'<div class="phone-line"><a href="tel:\d+" style="color:inherit">[^<]*</a></div>',
                   lambda m: phones_html(first, 'line'), h)
        h = re.sub(r'<div class="phone">\s*<div class="l">[^<]*</div>\s*<a href="tel:\d+">[^<]*</a>\s*</div>',
                   lambda m: phones_html(first, 'aside'), h)
        if h != orig:
            write(rel, h)
            print('phones', rel)


if __name__ == '__main__':
    services()
    sitewide_phones()
