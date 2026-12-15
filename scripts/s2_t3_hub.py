"""S2 T3: the statewide service areas hub (service-areas.html). Safe to re-run.

Rebuilds <main> of service-areas.html:
- H1 "Power Washing Across All of New Jersey"
- a clickable county map: inline SVG from scripts/data/nj-counties.json (made once by
  scripts/s2_t3_map.mjs from Census boundaries), colored by region, every county a link
- the four regions, each with a short paragraph, its phone and its county cards
- the Bergen County towns section and the closing CTA kept from the old hub

County cards link to the county page when it exists; otherwise they are plain cards with
the region phone. Re-run after new county pages ship (Session 3) and they become links.
"""
import json
import os
import re
from sitelib import (ROOT, REGIONS, PHONES, OTHER_TOWNS, read, write, county_exists, county_page, region_of, sub_once)

REL = 'service-areas.html'
MAP = json.load(open(os.path.join(ROOT, 'scripts/data/nj-counties.json'), encoding='utf-8'))

# Region styling hooks (colors live in main.css as --region-* custom properties).
RCLASS = {'north-jersey': 'r-north', 'central-jersey': 'r-central', 'jersey-shore': 'r-shore', 'south-jersey': 'r-south'}

# Label nudges in map units (small or oddly shaped counties).
LABEL_NUDGE = {
    'Hudson': (16, 4, 'start'), 'Union': (-2, 3, 'middle'), 'Essex': (-6, 0, 'middle'),
    'Bergen': (2, -8, 'middle'), 'Passaic': (-12, -10, 'middle'), 'Camden': (6, 4, 'middle'),
    'Gloucester': (-6, 0, 'middle'), 'Cape May': (6, 6, 'middle'), 'Ocean': (-14, 0, 'middle'),
    'Monmouth': (-4, -6, 'middle'), 'Middlesex': (4, 2, 'middle'), 'Mercer': (-4, 0, 'middle'),
    'Salem': (4, 0, 'middle'), 'Morris': (0, 6, 'middle'), 'Somerset': (3, 2, 'middle'), 'Warren': (4, 0, 'middle'),
}

# Card copy. The seven counties that already had cards keep their exact wording (rule 8).
# The rest name real municipalities only: no claims about jobs or local conditions.
BLURBS = {
    'Bergen': 'Our regional service hub, covering all 70 municipalities of Bergen County with residential and commercial exterior cleaning.',
    'Hudson': 'Jersey City, Hoboken, Bayonne, Union City, Secaucus. Brownstones, condos, storefronts, and warehouses across the Gold Coast.',
    'Essex': 'Newark, Montclair, Bloomfield, West Orange, Livingston, Maplewood. From urban storefronts to leafy Victorian neighborhoods.',
    'Passaic': 'Paterson, Clifton, Wayne, Hawthorne, Pompton Lakes. Right next door to Bergen and a regular run for our crew.',
    'Union': 'Elizabeth, Westfield, Cranford, Summit, Plainfield. Suburban downtowns, urban commercial corridors, and everything between.',
    'Sussex': 'Newton, Sparta, Vernon, Hopatcong. Lake homes, log cabins, and the rural properties that define northwestern New Jersey.',
    'Ocean': 'Toms River, Lakewood, Brick, Point Pleasant, Seaside, LBI. Call the Shore line at (732) 766-6975.',
    'Morris': 'Morristown, Parsippany-Troy Hills, Randolph, Denville, Madison, Mount Olive. Wooded lots and lake towns west of Essex.',
    'Warren': 'Phillipsburg, Hackettstown, Belvidere, Blairstown, Washington. Delaware River towns and the farm roads between them.',
    'Middlesex': 'New Brunswick, Edison, Woodbridge, Piscataway, Perth Amboy, Monroe. Homes, apartments and commercial property along the Turnpike.',
    'Somerset': 'Somerville, Bridgewater, Franklin, Hillsborough, Bernardsville, Bound Brook. Single-family neighborhoods and town centers.',
    'Hunterdon': 'Flemington, Clinton, Lambertville, Readington, Raritan Township. Homes, barns and long driveways in western Central Jersey.',
    'Mercer': 'Trenton, Princeton, Hamilton, Ewing, Lawrence, Hopewell. From the state capital to Princeton\'s historic districts.',
    'Monmouth': 'Freehold, Red Bank, Long Branch, Asbury Park, Middletown, Union Beach. Bayshore and oceanfront towns alike.',
    'Burlington': 'Mount Holly, Moorestown, Mount Laurel, Medford, Burlington City, Willingboro. The largest county in New Jersey by land area.',
    'Camden': 'Camden, Cherry Hill, Haddonfield, Collingswood, Voorhees, Gloucester Township. Neighborhoods across the river from Philadelphia.',
    'Gloucester': 'Woodbury, Glassboro, Deptford, Washington Township, Harrison Township, West Deptford. Subdivisions and farmland edges.',
    'Atlantic': 'Atlantic City, Egg Harbor Township, Hammonton, Galloway, Margate, Ventnor. Shore homes, inland towns and hospitality properties.',
    'Cape May': 'Cape May, Ocean City, Wildwood, Stone Harbor, Avalon, Lower Township. The southern tip of the Jersey Shore.',
    'Cumberland': 'Vineland, Millville, Bridgeton, Upper Deerfield, Commercial Township. Homes, farms and commercial property along the bay.',
    'Salem': 'Salem, Pennsville, Carneys Point, Woodstown, Penns Grove, Elmer. Rural homes and farm buildings along the Delaware.',
}

REGION_COPY = {
    'north-jersey': ('Home turf. Our North Jersey crew works out of Saddle Brook in Bergen County and covers the seven northern '
                     'counties, from storefronts and brownstones near the Hudson to the lake and farm towns of Sussex and Warren.'),
    'central-jersey': ('Our second crew, on the 732 line, covers Central Jersey: Union, Middlesex, Somerset, Hunterdon and '
                       'Mercer. Suburban neighborhoods, town centers, apartments and commercial property along the Turnpike '
                       'and Route 1.'),
    'jersey-shore': ('Monmouth and Ocean counties, on the 732 line. Salt air and sand wear on siding, decks and windows '
                     'faster than inland weather does, so shore properties tend to need cleaning more often.'),
    'south-jersey': ('The seven South Jersey counties, from the Philadelphia suburbs in Camden and Burlington down to Cape May. '
                     'Call the 732 line for an estimate anywhere in South Jersey.'),
}

PIN = ('<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true">'
       '<path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0 1 18 0z"/><circle cx="12" cy="10" r="3"/></svg>')


def county_target(county, rid):
    return county_page(county) if county_exists(county) else f'#{rid}'


def map_svg():
    x, y, w, h = MAP['viewBox']
    w += 18  # room for the Hudson label east of the county
    vb = f'{x} {y} {w} {h}'
    shapes, labels = [], []
    for rid, name, phone, counties in REGIONS:
        for c in counties:
            data = MAP['counties'][c]
            has_page = county_exists(c)
            tip = f'{c} County: {name}' + ('' if has_page else f', call {PHONES[phone][1]}')
            dx, dy, anchor = LABEL_NUDGE.get(c, (0, 0, 'middle'))
            key = c.lower().replace(' ', '-')
            cls = ' outside' if anchor == 'start' else ''  # label placed beside the county
            shapes.append(
                f'      <a class="nj-county {RCLASS[rid]}" href="{county_target(c, rid)}" aria-label="{tip}" '
                f'data-county="{key}"><title>{tip}</title><path d="{data["d"]}"/></a>')
            # Labels go in a later group so no neighboring county is drawn over them.
            labels.append(f'        <text x="{data["cx"] + dx:.1f}" y="{data["cy"] + dy:.1f}" text-anchor="{anchor}" '
                          f'class="nj-label {RCLASS[rid]}{cls}" data-county="{key}">{c}</text>')
    sx, sy = MAP['saddleBrook']
    star = (f'      <g class="nj-hq" aria-hidden="true"><circle cx="{sx}" cy="{sy}" r="6.5"/>'
            f'<path d="M{sx} {sy - 4.2}l1.2 2.6 2.8.3-2.1 1.9.6 2.8-2.5-1.5-2.5 1.5.6-2.8-2.1-1.9 2.8-.3z"/></g>')
    return f'''    <figure class="nj-map">
      <svg viewBox="{vb}" width="{w}" height="{h}" role="group" aria-labelledby="nj-map-title">
      <title id="nj-map-title">Map of New Jersey's 21 counties, colored by region. Select a county.</title>
{chr(10).join(shapes)}
      <g class="nj-labels" aria-hidden="true">
{chr(10).join(labels)}
      </g>
{star}
      </svg>
      <figcaption>County boundaries: U.S. Census Bureau. The star marks our home base in Saddle Brook.</figcaption>
    </figure>'''


def legend():
    rows = []
    for rid, name, phone, counties in REGIONS:
        tel, num, _ = PHONES[phone]
        rows.append(f'''          <li>
            <span class="swatch {RCLASS[rid]}" aria-hidden="true"></span>
            <div>
              <a class="legend-name" href="#{rid}">{name}</a>
              <span class="legend-meta">{len(counties)} counties &middot; <a href="{tel}">{num}</a></span>
            </div>
          </li>''')
    return '\n'.join(rows)


def county_card(c, rid, phone):
    blurb = BLURBS[c]
    if c == 'Bergen':
        return f'''      <a href="{county_page(c)}" class="area-card area-card-hq">
        <div class="pin pin-on-dark">{PIN}</div>
        <h3 class="u-white">Bergen County, NJ <span class="u-teal">&#9733; HQ</span></h3>
        <p class="u-on-dark-soft">{blurb}</p>
        <span class="more u-teal">See Bergen County &rarr;</span>
      </a>'''
    if county_exists(c):
        return f'''      <a href="{county_page(c)}" class="area-card">
        <div class="pin">{PIN}</div>
        <h3>{c} County, NJ</h3>
        <p>{blurb}</p>
        <span class="more">See {c} County &rarr;</span>
      </a>'''
    tel, num, _ = PHONES[phone]
    return f'''      <div class="area-card area-card-plain">
        <div class="pin">{PIN}</div>
        <h3>{c} County, NJ</h3>
        <p>{blurb}</p>
        <a class="more" href="{tel}">Call {num} &rarr;</a>
      </div>'''


def other_towns_section():
    """Session 4: every town page outside Bergen, grouped by region, each card naming its county and crew."""
    order = {c: i for i, r in enumerate(REGIONS) for c in r[3]}
    towns = sorted(OTHER_TOWNS, key=lambda t: (order[t[2]], t[2], t[1]))
    cards = []
    for slug, town, county in towns:
        rid, rname, phone = region_of(county)
        num = PHONES[phone][1]
        crew = 'North Jersey crew' if phone == '201' else f'{rname} on the 732 line'
        cards.append(f'''      <a href="service-areas/{slug}.html" class="area-card">
        <div class="pin">{PIN}</div>
        <h3>{town}, NJ</h3>
        <p>{county} County. {crew}, {num}.</p>
        <span class="more">See {town} &rarr;</span>
      </a>''')
    return f'''<section class="section alt" id="town-pages">
  <div class="container">
    <div class="section-head">
      <span class="eyebrow">Town Pages &middot; Beyond Bergen</span>
      <h2>More New Jersey Towns With Their Own Page</h2>
      <p class="lead">These towns have a page of their own, with local conditions and the crew that covers them. Every other town is on its county page.</p>
    </div>

    <div class="area-card-grid">

{chr(10).join(cards)}

    </div>
  </div>
</section>'''


def region_section(i, rid, name, phone, counties):
    tel, num, label = PHONES[phone]
    other = PHONES['201' if phone == '732' else '732']
    cards = '\n\n'.join(county_card(c, rid, phone) for c in counties)
    alt = ' alt' if i % 2 == 0 else ''
    return f'''<section class="section{alt} region-section" id="{rid}">
  <div class="container">
    <div class="section-head">
      <span class="eyebrow"><span class="swatch {RCLASS[rid]}" aria-hidden="true"></span>{name} &middot; {len(counties)} Counties</span>
      <h2>Power Washing in {name}</h2>
      <p class="lead">{REGION_COPY[rid]}</p>
      <p class="region-phone"><a href="{tel}">{num}</a> <span>{name} crew</span></p>
    </div>

    <div class="area-card-grid">

{cards}

    </div>
  </div>
</section>'''


def main():
    h = read(REL)
    m = re.search(r'<main id="main">(.*)</main>', h, re.S)
    old_main = m.group(1)
    # Keep the Bergen towns section exactly as it is (rule 8).
    towns = re.search(r'<section class="section(?: alt)?"(?: id="bergen-towns")?>\s*<div class="container">\s*<div class="section-head">\s*'
                      r'<span class="eyebrow">Bergen County &middot; 13\+ Towns</span>.*?</section>', old_main, re.S)
    if not towns:
        raise SystemExit('Bergen towns section not found')
    towns = re.sub(r'^<section class="section(?: alt)?"(?: id="bergen-towns")?>', '<section class="section" id="bergen-towns">', towns.group(0))

    regions = '\n\n'.join(region_section(i, *r) for i, r in enumerate(REGIONS))
    pages = sum(county_exists(c) for r in REGIONS for c in r[3])
    new_main = f'''

<section class="page-hero">
  <div class="container">
    <div class="crumbs"><a href="index.html">Home</a> <span class="sep">/</span> <span>Service Areas</span></div>
    <h1>Power Washing Across All of New Jersey</h1>
    <p class="lead">Based in Saddle Brook. Serving all of New Jersey. D&amp;J Power Washing is a family business with two crews: one for North Jersey on (201) 917-8510, and one for Central Jersey, the Shore and South Jersey on (732) 766-6975. Homes and businesses in all 21 counties, with free estimates.</p>
  </div>
</section>

<section class="section" id="map">
  <div class="container">
    <div class="hub-map-grid">
{map_svg()}
      <div class="hub-map-side">
        <span class="eyebrow">21 Counties &middot; 2 Crews</span>
        <h2>Find Your County</h2>
        <p>Select your county on the map to see the services and towns we cover there, or jump to your region below. Every county is colored by the crew that covers it.</p>
        <ul class="map-legend">
{legend()}
        </ul>
        <p class="map-note">Don't see a page for your county yet? We still work there. Call your region's number for a free estimate.</p>
      </div>
    </div>
  </div>
</section>

{regions}

{towns}

{other_towns_section()}

<section class="section">
  <div class="container">
    <div class="cta-banner">
      <div>
        <span class="eyebrow dark">All of New Jersey</span>
        <h2>Don't See Your Town? We Probably Still Cover It.</h2>
        <p>D&amp;J Power Washing covers all 21 New Jersey counties. Call the number for your region with your address and we'll set up a free estimate.</p>
        <div class="phone-line"><a href="tel:2019178510">(201) 917-8510</a> <span class="phone-region">North Jersey</span> <a href="tel:7327666975">(732) 766-6975</a> <span class="phone-region">Central, Shore &amp; South</span></div>
      </div>
      <div class="actions"><a href="contact.html" class="btn btn-primary">Get a Free Estimate <span class="arrow">&rarr;</span></a></div>
    </div>
  </div>
</section>

'''
    h = h.replace(old_main, new_main, 1)
    write(REL, h)
    print(f'service-areas.html rebuilt: 21 counties on the map, {pages} with their own page')


if __name__ == '__main__':
    main()
