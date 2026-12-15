"""Session 1, Task 5: share images and hygiene. Safe to re-run.

1. og:image / twitter:image point at the right card in images/og/ (service pages get their own).
2. Em dashes leave visible text. Each one is rewritten by context, not swapped for a hyphen:
   a short aside between two dashes becomes commas; a pivot becomes a new sentence; a list
   lead-in becomes a colon; a trailing qualifier ("including", "especially", "from"...)
   becomes a comma. OVERRIDES holds hand-written rewrites where the rules read badly.
   Every change is printed so it can be checked by eye (python3 scripts/s1_t5_hygiene.py > log).
3. "Learn More" becomes a literal label ("See gutter cleaning").
4. Inline style="" attributes move into assets/css/main.css as classes; the Before/After
   page's <style> block moves too.
5. Every <img> gets real width/height; loading="lazy" on everything except above-the-fold
   images (header logo, home hero review badge), which load eagerly.
"""
import html
import os
import re
from PIL import Image
from sitelib import ROOT, pages, read, write, SITE, prefix

LOG = []

# ------------------------------------------------------------------ 1. share cards
SERVICE_CARDS = {'awning-cleaning', 'christmas-light-installation', 'commercial-building-wash', 'deck-paver-cleaning',
                 'downspout-jetting', 'driveway-patio-cleaning', 'dryer-vent-cleaning', 'gutter-cleaning',
                 'snow-removal', 'soft-house-wash', 'solar-panel-cleaning', 'window-cleaning'}


def card_for(rel):
    slug = os.path.basename(rel).replace('.html', '')
    if rel.startswith('services/') and slug in SERVICE_CARDS:
        return f'og-{slug}.jpg'
    return 'og-default.jpg'


def share_tags(h, rel):
    img = f'{SITE}images/og/{card_for(rel)}'
    h = re.sub(r'\n[ \t]*<meta property="og:image(?::[a-z]+)?" content="[^"]*">', '', h)
    h = re.sub(r'\n[ \t]*<meta name="twitter:(?:image|image:alt)" content="[^"]*">', '', h)
    alt = 'D&amp;J Power Washing: based in Saddle Brook, serving all of New Jersey. (201) 917-8510 and (732) 766-6975.'
    block = (f'\n  <meta property="og:image" content="{img}">'
             f'\n  <meta property="og:image:width" content="1200">'
             f'\n  <meta property="og:image:height" content="630">'
             f'\n  <meta property="og:image:alt" content="{alt}">')
    h = re.sub(r'(<meta property="og:description" content="[^"]*">)', lambda m: m.group(1) + block, h, count=1)
    h = re.sub(r'(<meta name="twitter:card" content="[^"]*">)',
               lambda m: m.group(1) + f'\n  <meta name="twitter:image" content="{img}">', h, count=1)
    return h


# ------------------------------------------------------------------ 2. em dashes
OVERRIDES = {
    # headings and short labels
    'John — Owner &amp; Lead Technician': 'John, Owner &amp; Lead Technician',
    'Danielle — Owner &amp; Operations': 'Danielle, Owner &amp; Operations',
    'Exterior Cleaning Built for Ocean County, NJ — And the Jersey Shore': 'Exterior Cleaning Built for Ocean County, NJ and the Jersey Shore',
    'D&amp;J Power Washing — Serving All of Bergen County, NJ': 'D&amp;J Power Washing: Serving All of Bergen County, NJ',
    '— Select a service —': 'Select a service',
    '— Optional —': 'Optional',
    # sentences the rules would leave clumsy
    "Welcome to D&amp;J Power Washing LLC &amp; More — where we're not just cleaning your property, we're protecting it, restoring it, and taking personal pride in how it looks when we leave.":
        "Welcome to D&amp;J Power Washing LLC &amp; More. We're not just cleaning your property. We're protecting it, restoring it, and taking personal pride in how it looks when we leave.",
    "you're not getting a franchise or a call center — you're getting people":
        "you're not getting a franchise or a call center. You're getting people",
    'Saddle Brook is more than our service area — it\'s our home.': 'Saddle Brook is more than our service area. It\'s our home.',
    'Saddle Brook is our home base — and our neighbors are our best customers.': 'Saddle Brook is our home base, and our neighbors are our best customers.',
    'Safe for landscaping, families, pets — and the bay, the ocean, and the lagoon out back.':
        'Safe for landscaping, families and pets. Safe for the bay, the ocean and the lagoon out back, too.',
    'Salt spray and hard water on Ocean County windows — gone.': 'Salt spray and hard water on Ocean County windows? Gone.',
    "Exterior cleaning here isn't optional — it's how you keep a property from aging twice as fast as it would inland.":
        "Exterior cleaning here isn't optional. It's how you keep a property from aging twice as fast as it would inland.",
    'Pine needles, oak debris, and salt-corroded brackets — Ocean County gutters need attention twice a year.':
        'Pine needles, oak debris and salt-corroded brackets mean Ocean County gutters need attention twice a year.',
    "The best Christmas displays on your block aren't accidents — they're planned,":
        "The best Christmas displays on your block aren't accidents. They're planned,",
    'Customers form an opinion about your operation before they ever walk in the door — and a streaked,':
        'Customers form an opinion about your operation before they ever walk in the door, and a streaked,',
    'Wood decks and paver patios are designed for outdoor living — but': 'Wood decks and paver patios are designed for outdoor living. But',
    'But the gutter is only half the story — the downspouts': 'But the gutter is only half the story. The downspouts',
    'Lint is one of the most flammable substances in your home — and dryer vents': 'Lint is one of the most flammable substances in your home, and dryer vents',
    "Wood and pavers are not surfaces you blast away at — they require": "Wood and pavers are not surfaces you blast away at. They require",
    'An awning is one of the first things people notice about your property — a faded,': 'An awning is one of the first things people notice about your property. A faded,',
    'One nor\'easter can drop a foot of wet, heavy snow overnight — and suddenly': 'One nor\'easter can drop a foot of wet, heavy snow overnight, and suddenly',
    'The result is a deeper, longer-lasting clean than blasting at high pressure ever could deliver — and zero risk':
        'The result is a deeper, longer-lasting clean than blasting at high pressure ever could deliver, with zero risk',
    'Studies show dirty panels can lose anywhere from 5% to 25% of their output — and in New Jersey,':
        'Studies show dirty panels can lose anywhere from 5% to 25% of their output. And in New Jersey,',
    'We live here. We shop here. Our reputation in Bergen County matters because this is home — and our neighbors are watching.':
        'We live here. We shop here. Our reputation in Bergen County matters because this is home, and our neighbors are watching.',
    'Storefronts, offices, warehouses — a clean exterior projects professionalism.': 'Storefronts, offices, warehouses. A clean exterior looks professional.',
    'Booking was easy and the price was fair — exactly what they quoted.': 'Booking was easy and the price was fair, exactly what they quoted.',
    'Tree-heavy Essex neighborhoods need regular gutter clearing — we handle it.': 'Tree-heavy Essex neighborhoods need regular gutter clearing. We handle it.',
    'Bergen County is our home base — the other six are part of our regular service area across North and Central New Jersey.':
        'Bergen County is our home base. The other six are part of our regular service area across North and Central New Jersey.',
    "Don't see your town? We still cover it — call (201) 917-8510.": "Don't see your town? We still cover it. Call (201) 917-8510.",
    'The southern half of the county — Paterson, Clifton, Passaic, and Hawthorne — is dense,':
        'The southern half of the county (Paterson, Clifton, Passaic and Hawthorne) is dense,',
    'We assess the facade material — EIFS, brick, masonry, metal panel, or vinyl — and select':
        'We assess the facade material (EIFS, brick, masonry, metal panel or vinyl) and select',
    'Water-fed pole with purified water on upper stories, traditional squeegee on lower glass — a streak-free, residue-free finish.':
        'Water-fed pole with purified water on upper stories, traditional squeegee on lower glass. The finish is streak-free and residue-free.',
    'Wood decks and brick paver patios get our full restoration treatment — cleaning, brightening, and joint re-sanding for a polished result.':
        'Wood decks and brick paver patios get our full restoration treatment: cleaning, brightening, and joint re-sanding for a polished result.',
    'We revive weathered wood and tired pavers — then re-sand the joints': 'We revive weathered wood and tired pavers, then re-sand the joints',
    'Salt-air mildew and algae come off cleanly — the right method for shore-house siding.':
        'Salt-air mildew and algae come off cleanly. Soft washing is the right method for shore-house siding.',
    'Paterson, Clifton, Wayne, Hawthorne, Pompton Lakes — right next door to Bergen and a regular run for our crew.':
        'Paterson, Clifton, Wayne, Hawthorne, Pompton Lakes. Right next door to Bergen and a regular run for our crew.',
    'Newark, Montclair, Bloomfield, West Orange, Livingston, Maplewood — from urban storefronts to leafy Victorian neighborhoods.':
        'Newark, Montclair, Bloomfield, West Orange, Livingston, Maplewood. From urban storefronts to leafy Victorian neighborhoods.',
    'so water flows where it should — away from your home.': 'so water flows where it should, away from your home.',
    'surrounded by densely packed residential blocks — a lot of older': 'surrounded by densely packed residential blocks: a lot of older',
    'Toms River, Lakewood, Brick, Point Pleasant, Seaside, LBI — with our Seaside Park line at (732) 766-6975 for the Jersey Shore.':
        'Toms River, Lakewood, Brick, Point Pleasant, Seaside, LBI. Call the Shore line at (732) 766-6975.',
    'Safe for your landscaping, family, and pets — without compromising power.':
        'Safe for your landscaping, family and pets, and still strong enough to do the job.',
    'Safe for landscaping, families, and pets — without compromising power.':
        'Safe for landscaping, families and pets, and still strong enough to do the job.',
}

LIST_LEADS = ('from ', 'including ', 'especially ', 'plus ', 'followed by ', 'removing ', 'improving ', 'restoring ',
              'protecting ', 'preventing ', 'keeping ', 'leaving ', 'preserving ', 'coordinating ', 'pre-rinsing ',
              'with ', 'where ', 'so ', 'scheduled ', 'down through', 'right next door', 'and ', 'which ',
              'whether ', 'all ', 'a ', 'an ', 'the right method', 'covering ', 'by ', 'far ', 'without ')
COLON_LEADS = ('what ', 'roofline', 'retail storefronts', 'per-storm', 'algae, ', 'disconnecting ', 'stronger ')
SENTENCE_STARTS = ('no ', 'not ', 'we ', "we'", 'it', "that'", 'your ', 'you', 'get ', 'early ', 'climbing ', 'certificates ',
                   'locked ', 'safer', 'the ', 'magic', 'keeps ', 'slip-', 'important ', 'fire ', 'clean ', 'leaving ',
                   'algae', 'gone', 'book ', 'bundle', 'included', 'per-storm', 'when ', 'just ', 'by ', 'on ', 'in ',
                   'stronger', 'even', 'spot-', 'never', 'this ', 'they', 'what ', 'how ', 'there', 'our ', 'one ', 'roof',
                   'proper', 'brownstones', 'suburban', 'with our', 'right next')


def cap(s):
    i = 0
    while i < len(s) and not s[i].isalpha():
        i += 1
    return s[:i] + s[i:i + 1].upper() + s[i + 1:] if i < len(s) else s


def fix_node(t):
    """Rewrite em dashes in one visible text node."""
    if '—' not in t:
        return t
    for old, new in OVERRIDES.items():
        t = t.replace(old, new)
    if '—' not in t:
        return t
    # paired aside: X — short middle — Z  ->  X, middle, Z
    t = re.sub(r'\s+—\s+([^—.!?]{1,90}?)\s+—\s+', r', \1, ', t)
    out = []
    parts = re.split(r'\s*—\s*', t)
    out.append(parts[0])
    for right in parts[1:]:
        left = out[-1]
        r = right.lstrip()
        rl = r.lower()
        if not r:                       # dash at end of node (text continues in the next tag)
            out[-1] = left + ','
            out.append(' ')
            continue
        if left.rstrip().endswith(('?', '!', '.')):
            out[-1] = left.rstrip()
            out.append(' ' + cap(r))
        elif r[:1].isupper() and not rl.startswith(('and ', 'but ')) and ',' in r.split(' ')[0] + r[:40]:
            out[-1] = left.rstrip() + ':'                     # capitalised list after the dash
            out.append(' ' + r)
        elif rl.startswith(COLON_LEADS):
            out[-1] = left.rstrip() + ':'
            out.append(' ' + r)
        elif rl.startswith('but '):
            out[-1] = left.rstrip() + '.'
            out.append(' ' + cap(r))
        elif rl.startswith(LIST_LEADS) and not rl.startswith(SENTENCE_STARTS[:0]):
            out[-1] = left.rstrip() + ','
            out.append(' ' + r)
        else:                                                   # pivot: new sentence
            out[-1] = left.rstrip() + '.'
            out.append(' ' + cap(r))
    return ''.join(out)


def scrub_dashes(h, rel):
    h = h.replace('&mdash;', '—')
    # attributes: alt / title / aria-label / content
    def attr_fix(m):
        name, val = m.group(1), m.group(2)
        if '—' not in val:
            return m.group(0)
        if name == 'alt' and val.startswith('D&J Power Washing LLC & More —'):
            val = 'D&amp;J Power Washing LLC &amp; More'
        elif val.startswith('Google Reviews 5 Stars —'):
            val = 'Google Reviews: 5 stars for D&amp;J Power Washing'
        else:
            val = re.sub(r'\s*—\s*', ', ', val)
        return f'{name}="{val}"'
    h = re.sub(r'\b(alt|title|aria-label|content)="([^"]*)"', attr_fix, h)
    # <title>
    h = re.sub(r'<title>([^<]*)</title>', lambda m: '<title>' + re.sub(r'\s*—\s*', ' ', m.group(1)) + '</title>', h)
    # visible text nodes outside <script>/<style>
    pieces = re.split(r'(<script\b.*?</script>|<style\b.*?</style>|<[^>]+>)', h, flags=re.S)
    for i, p in enumerate(pieces):
        if i % 2 == 0 and '—' in p:
            new = fix_node(p)
            if new != p:
                LOG.append((rel, p.strip()[:300], new.strip()[:300]))
                pieces[i] = new
    h = ''.join(pieces)
    # a node ending in "," before a tag whose text starts with a capital: we split a sentence across tags
    return h


# ------------------------------------------------------------------ 3. learn more
def literal_labels(h):
    """Within each card (<a ...>...</a>), label the "more" span from that card's own <h3>.
    Also repairs labels a first version of this function built from the wrong heading."""
    def card(m):
        block = m.group(0)
        h3 = re.search(r'<h3>(.*?)</h3>', block, re.S)
        more = re.search(r'<span class="more">(.*?)</span>', block, re.S)
        if not h3 or not more:
            return block
        current = more.group(1)
        if not (current.startswith('Learn More') or (current.startswith('See ') and ('\n' in current or len(current) > 60))):
            return block
        name = html.unescape(re.sub(r'<[^>]+>', '', h3.group(1))).strip()
        label = name.lower().replace('christmas', 'Christmas')
        return block[:more.start(1)] + f'See {html.escape(label, quote=False)} →' + block[more.end(1):]
    return re.sub(r'<a\b[^>]*class="service-card"[^>]*>.*?</a>', card, h, flags=re.S)


# ------------------------------------------------------------------ 4. inline styles
STYLE_CLASSES = {
    'margin-top:0': 'u-mt-0',
    'margin-top:24px': 'u-mt-24',
    'display:grid;gap:12px;margin-top:24px;list-style:none;padding-left:0': 'link-stack',
    'border-radius:12px;box-shadow:var(--shadow-card);width:100%': 'img-card',
    'margin:24px 0 8px': 'u-steps-gap',
    'color:var(--teal)': 'u-teal',
    'color:var(--orange)': 'u-orange',
    'font-weight:400;color:var(--text-soft);font-size:14px;display:block;margin-top:4px': 'card-subtitle',
    'font-size:15px;margin-bottom:28px': 'form-intro',
    'color:var(--text-soft);font-size:14px': 'u-small-soft',
    'color:rgba(255,255,255,0.7)': 'u-on-dark-soft',
    'color:#fff': 'u-white',
    'margin-top:8px': 'u-mt-8',
    'margin-bottom:8px': 'u-mb-8',
    'text-align:center;margin-top:48px': 'text-center mt-48',
    'text-align:center': 'text-center',
    'max-width:840px': 'u-maxw-840',
    'margin-top:-60px': 'u-mt-neg60',
    'background:rgba(11,188,212,0.18);color:var(--teal)': 'pin-on-dark',
    'background:var(--navy);color:#fff;border-color:var(--navy)': 'area-card-hq',
    'width:160px; height:auto; border:0;': 'reviews-badge-sm',
    'color:inherit': 'u-inherit',
}

STYLE_CSS = '''
/* ---------- UTILITIES (moved from inline style attributes, Session 1) ---------- */
.u-mt-0 { margin-top: 0; }
.u-mt-8 { margin-top: 8px; }
.u-mt-24 { margin-top: 24px; }
.u-mb-8 { margin-bottom: 8px; }
.u-mt-neg60 { margin-top: -60px; }
.u-steps-gap { margin: 24px 0 8px; }
.u-maxw-840 { max-width: 840px; }
.u-teal { color: var(--teal); }
.u-orange { color: var(--orange); }
.u-white { color: #fff; }
.u-inherit { color: inherit; }
.u-on-dark-soft { color: rgba(255,255,255,0.7); }
.u-small-soft { color: var(--text-soft); font-size: 14px; }
.link-stack { display: grid; gap: 12px; margin-top: 24px; list-style: none; padding-left: 0; }
.img-card { border-radius: 12px; box-shadow: var(--shadow-card); width: 100%; height: auto; }
.card-subtitle { display: block; margin-top: 4px; font-weight: 400; color: var(--text-soft); font-size: 14px; }
.form-intro { font-size: 15px; margin-bottom: 28px; }
.pin-on-dark { background: rgba(11,188,212,0.18); color: var(--teal); }
.area-card-hq { background: var(--navy); color: #fff; border-color: var(--navy); }
.reviews-badge-sm { width: 160px; height: auto; border: 0; }
'''


def move_styles(h, rel):
    def fix(m):
        tag = m.group(0)
        sm = re.search(r'\sstyle="([^"]*)"', tag)
        key = re.sub(r'\s*;\s*$', '', sm.group(1).strip())
        key2 = sm.group(1).strip()
        cls = STYLE_CLASSES.get(key2) or STYLE_CLASSES.get(key) or STYLE_CLASSES.get(key.replace(' ', ''))
        if not cls:
            raise SystemExit(f'{rel}: no class mapped for style="{sm.group(1)}"')
        tag = tag.replace(sm.group(0), '')
        if re.search(r'\sclass="', tag):
            tag = re.sub(r'\sclass="([^"]*)"', lambda c: f' class="{c.group(1)} {cls}"', tag, count=1)
        else:
            tag = re.sub(r'^<([a-zA-Z0-9]+)', lambda t: f'<{t.group(1)} class="{cls}"', tag, count=1)
        return tag
    return re.sub(r'<[a-zA-Z0-9]+\b[^>]*\sstyle="[^"]*"[^>]*>', fix, h, flags=re.S)


def move_style_block(h, rel, css_parts):
    m = re.search(r'\n?[ \t]*<style>(.*?)</style>\n?', h, re.S)
    if m:
        css_parts.append(f'\n/* ---------- {rel} (moved from a page <style> block, Session 1) ---------- */\n'
                         + '\n'.join(line[4:] if line.startswith('    ') else line for line in m.group(1).strip('\n').split('\n')) + '\n')
        h = h[:m.start()] + '\n' + h[m.end():]
    return h


# ------------------------------------------------------------------ 5. images
_dims = {}


def dims(rel, src):
    path = os.path.normpath(os.path.join(ROOT, os.path.dirname(rel), src))
    if path not in _dims:
        with Image.open(path) as im:
            _dims[path] = im.size
    return _dims[path]


EAGER = ('logoblack.png', 'logo.png', 'gr2.jpg')   # header logo and the home hero review badge


def fix_imgs(h, rel):
    body = h.index('<body')
    hero_end = h.find('</section>', h.find('class="hero"')) if 'class="hero"' in h else -1

    def one_at(m, offset):
        return one(m, offset + m.start())

    def one(m, pos):
        tag = m.group(0)
        src = re.search(r'\ssrc="([^"]+)"', tag).group(1)
        w, hh = dims(rel, src)
        tag = re.sub(r'\s(?:width|height)="[^"]*"', '', tag)
        tag = tag.replace('<img ', f'<img width="{w}" height="{hh}" ', 1)
        above_fold = (src.endswith(EAGER[:2]) and 'site-logo' in h[max(0, pos - 200):pos]) or \
                     (src.endswith('gr2.jpg') and hero_end != -1 and pos < hero_end)
        tag = re.sub(r'\sloading="[^"]*"', '', tag)
        if not above_fold:
            tag = tag.replace('<img ', '<img loading="lazy" ', 1)
        return tag
    # skip <img> markup that lives inside JavaScript strings
    pieces = re.split(r'(<script\b.*?</script>)', h[body:], flags=re.S)
    offset = body
    out = []
    for i, p in enumerate(pieces):
        if i % 2 == 0:
            p = re.sub(r'<img\b[^>]*>', lambda m: one_at(m, offset), p)
        out.append(p)
        offset += len(pieces[i])
    return h[:body] + ''.join(out)


def main():
    css_extra = []
    for rel in pages():
        h = orig = read(rel)
        h = share_tags(h, rel)
        h = scrub_dashes(h, rel)
        h = literal_labels(h)
        h = move_style_block(h, rel, css_extra)
        h = move_styles(h, rel)
        h = fix_imgs(h, rel)
        if h != orig:
            write(rel, h)
    css_path = os.path.join(ROOT, 'assets', 'css', 'main.css')
    css = open(css_path, encoding='utf-8').read()
    if '.u-mt-0 {' not in css:
        css += STYLE_CSS
    for part in css_extra:
        if part.strip().split('\n')[1][:40] not in css:
            css += part
    open(css_path, 'w', encoding='utf-8').write(css)
    for rel, a, b in LOG:
        print(f'--- {rel}\n  - {a}\n  + {b}')
    print(f'\n{len(LOG)} text nodes rewritten')


if __name__ == '__main__':
    main()
