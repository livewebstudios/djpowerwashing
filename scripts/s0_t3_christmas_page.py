"""S0 T3: services/christmas-light-installation.html for the December push. Safe to re-run.

Adds, never replaces: URL, title, H1 and every existing section stay.
- Booking callout under the hero lead (data-until: hides after the season). The existing
  "Reading this in December?" paragraph moves up into it, so it is on the page once.
- New meta description (120-160), mirrored in og:description and the WebPage schema node.
- The Christmas photo, larger, under the opening section (Illustrative caption: truth rule).
- H2 "Christmas Light Installers Near You in New Jersey" with the four regions linked.
- Visible FAQ plus a FAQPage node in the existing @graph.
Run from the repo root: python3 scripts/s0_t3_christmas_page.py
"""
import html
import json
import re
from sitelib import SEASON, SITE, read, write

REL = 'services/christmas-light-installation.html'
URL = SITE + REL
U = SEASON['until']
DESC = ('Christmas light installation in NJ for homes and businesses. Design, commercial-grade LEDs, '
        'repairs and takedown included. Call for open December dates.')
assert 120 <= len(DESC) <= 160, len(DESC)

MOVED = ('<p>Reading this in December? Call anyway and ask which install dates are still open in your part of the state. '
         'North Jersey: <a href="tel:2019178510">(201) 917-8510</a>. Central Jersey, the Shore and South Jersey: '
         '<a href="tel:7327666975">(732) 766-6975</a>.</p>')

CALLOUT = f'''<!-- SEASON:CALLOUT:START -->
    <div class="season-callout" data-until="{U}" data-link-location="season_callout">
      <p class="season-callout-h"><span class="season-callout-dot" aria-hidden="true"></span><strong>Booking now.</strong> Call for open December dates.</p>
      {MOVED}
      <a href="../contact.html?service=christmas" class="btn btn-primary">Get a Free Christmas Light Quote <span class="arrow">&rarr;</span></a>
    </div>
    <!-- SEASON:CALLOUT:END -->'''

PHOTO = '''<!-- S0:PHOTO:START -->
        <!-- PHOTO NEEDED: real D&J install photo. This image is AI-generated (C2PA). Do not present it as D&J work. -->
        <figure class="season-photo">
          <img loading="lazy" width="1408" height="768" src="../images/blog/blog-christmas-lights.jpg" alt="Two-story house at dusk with white Christmas lights along the roofline and on the shrubs">
          <figcaption class="photo-note">Illustrative image</figcaption>
        </figure>
        <!-- S0:PHOTO:END -->'''

NEAR = '''<!-- S0:NEAR:START -->
        <h2>Christmas Light Installers Near You in New Jersey</h2>
        <p>D&amp;J runs two crews. The <a href="../service-areas.html#north-jersey">North Jersey</a> crew works out of our Saddle Brook home base and covers Bergen, Passaic, Hudson, Essex, Morris, Sussex and Warren counties. Call <a href="tel:2019178510">(201) 917-8510</a>.</p>
        <p>The second crew covers <a href="../service-areas.html#central-jersey">Central Jersey</a>, <a href="../service-areas.html#jersey-shore">the Jersey Shore</a> and <a href="../service-areas.html#south-jersey">South Jersey</a>, from Union and Middlesex down to Cape May. Call <a href="tel:7327666975">(732) 766-6975</a>. Homes and businesses get the same full-service install wherever you are.</p>
        <!-- S0:NEAR:END -->'''

FAQ = [
    ('Is it too late to book Christmas lights in December?',
     "Call. We'll tell you which install dates are still open in your part of the state."),
    ('Is takedown included?',
     'Yes. After the holidays we remove every clip and strand and store your lights for next year.'),
    ('What happens if a strand goes out?',
     'We come back and fix it. That is included with the install.'),
    ('Do you light businesses?',
     'Yes. Storefronts, corporate properties and multi-building campuses get the same full-service package.'),
    ('What can you light?',
     'Rooflines, eaves, trees, columns, walkways and signage.'),
    ('Do you come to my town?',
     'We work across New Jersey. North Jersey calls (201) 917-8510. Central Jersey, the Shore and South Jersey call (732) 766-6975.'),
]


def faq_html():
    def ans(a):
        a = html.escape(a, quote=False)
        return (a.replace('(201) 917-8510', '<a href="tel:2019178510">(201) 917-8510</a>')
                 .replace('(732) 766-6975', '<a href="tel:7327666975">(732) 766-6975</a>'))
    items = '\n'.join(f'''          <details class="faq-item">
            <summary>{html.escape(q, quote=False)}</summary>
            <div class="answer">{ans(a)}</div>
          </details>''' for q, a in FAQ)
    return f'''<!-- S0:FAQ:START -->
        <div class="faq-section season-faq">
          <h2>Christmas Light Installation FAQ</h2>
{items}
        </div>
        <!-- S0:FAQ:END -->'''


def block(h, start, end, new, before=None, after=None):
    """Replace the marked block if present, else insert it before/after an anchor (once)."""
    if start in h:
        return re.sub(re.escape(start) + r'.*?' + re.escape(end), lambda m: new, h, count=1, flags=re.S)
    anchor = before or after
    if h.count(anchor) != 1:
        raise SystemExit(f'anchor not found once: {anchor[:60]}')
    return h.replace(anchor, (new + '\n        ' + anchor) if before else (anchor + '\n        ' + new), 1)


h = orig = read(REL)

# 1. Meta description, og:description, WebPage description
d_attr = html.escape(DESC)
h = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{d_attr}">', h, count=1)
h = re.sub(r'<meta property="og:description" content="[^"]*">', f'<meta property="og:description" content="{d_attr}">', h, count=1)

# 2. JSON-LD: WebPage description + FAQPage node (re-dumped in the file's own format)
m = re.search(r'(<script type="application/ld\+json">\n)(.*?)(\n  </script>)', h, re.S)
ld = json.loads(m.group(2))
graph = ld['@graph']
for node in graph:
    if node.get('@type') == 'WebPage':
        node['description'] = DESC
graph[:] = [n for n in graph if n.get('@type') != 'FAQPage']
graph.append({
    '@type': 'FAQPage',
    '@id': URL + '#faq',
    'url': URL,
    'isPartOf': {'@id': URL + '#webpage'},
    'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in FAQ],
})
dumped = '\n'.join('  ' + l for l in json.dumps(ld, indent=2, ensure_ascii=False).split('\n'))
h = h[:m.start(2)] + dumped + h[m.end(2):]

# 3. Move the December paragraph out of "When to Book" and into the hero callout
moved_in_body = '        ' + MOVED + '\n'
if moved_in_body in h:
    h = h.replace(moved_in_body, '', 1)
lead = re.search(r'(<section class="page-hero">.*?<p class="lead">.*?</p>)', h, re.S)
if not lead:
    raise SystemExit('page hero lead not found')
if '<!-- SEASON:CALLOUT:START -->' in h:
    h = re.sub(r'<!-- SEASON:CALLOUT:START -->.*?<!-- SEASON:CALLOUT:END -->', lambda m: CALLOUT, h, count=1, flags=re.S)
else:
    h = h[:lead.end()] + '\n    ' + CALLOUT + h[lead.end():]
assert h.count('Reading this in December?') == 1

# 4. Photo after the opening section, before "What to Expect"
h = block(h, '<!-- S0:PHOTO:START -->', '<!-- S0:PHOTO:END -->', PHOTO,
          before="<h2>What to Expect from D&amp;J's Christmas Light Process</h2>")

# 5. Near-you H2 and the FAQ after the Where We Work block
h = block(h, '<!-- S0:NEAR:START -->', '<!-- S0:NEAR:END -->', NEAR, after='<!-- /S3:where-we-work -->')
h = block(h, '<!-- S0:FAQ:START -->', '<!-- S0:FAQ:END -->', faq_html(), after='<!-- S0:NEAR:END -->')

if h != orig:
    write(REL, h)
    print(REL, 'updated')
else:
    print(REL, 'unchanged')
