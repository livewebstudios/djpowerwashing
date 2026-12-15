"""Session 1, Task 2: core pages go statewide.

RUN ONCE, in order (T1 -> T6). T5 rewrites some of the sentences this script matches,
so re-running it after T5 stops with "text not found" before writing anything.

Home, About, Services hub, FAQ, Gallery, Before/After, Blog index, Contact:
new title, description, og:title, og:description and H1 built on the positioning
line "Based in Saddle Brook. Serving all of New Jersey." Body copy: "Bergen County"
becomes "New Jersey" wherever Bergen is not the actual subject.
Also drops "Bergen County" from the end of the 13 Bergen town page titles.

Truth rule: the before/after and gallery images are AI-generated (C2PA
trainedAlgorithmicMedia) or unverified stock, so the claims that they are "real",
"actual", "no staging" D&J jobs and their invented town captions are removed.
Every touched line is written without em dashes.
"""
import re
from sitelib import read, write, set_head, replace_all

PHOTO_NOTE = '<p class="photo-note">Illustrative images. Real D&amp;J job photos are coming soon.</p>'
AI_COMMENT = '<!-- PHOTO NEEDED: real D&J job photos. The images below are AI-generated (C2PA trainedAlgorithmicMedia) or unverified stock. Do not present them as D&J work. -->'

EDITS = {}

# ---------------------------------------------------------------- HOME
EDITS['index.html'] = dict(
    head=dict(
        title='Power Washing Across New Jersey | D&amp;J Power Washing',
        desc='Family-owned power washing based in Saddle Brook, serving all of New Jersey. Homes and businesses, two crews, free estimates. Call (201) 917-8510.',
        og_title='Power Washing Across All of New Jersey | D&amp;J Power Washing',
        og_desc='Based in Saddle Brook. Serving all of New Jersey. Family-owned power washing for homes and businesses, with free estimates.',
    ),
    pairs=[
        ('aria-label="D&J Power Washing — Saddle Brook NJ home"', 'aria-label="D&amp;J Power Washing home"'),
        ('<span class="hero-eyebrow"><span class="pulse"></span> Family-Owned · Saddle Brook, NJ</span>',
         '<span class="hero-eyebrow"><span class="pulse"></span> Family-Owned · Based in Saddle Brook, NJ</span>'),
        ('<h1>Spotless Results.<br><span class="accent">Every Time.</span></h1>',
         '<h1 class="hero-title">Power Washing Across New Jersey</h1>\n      <p class="hero-tagline">Spotless Results.<br><span class="accent">Every Time.</span></p>'),
        ('<p class="hero-sub">Revitalize your home or business with Bergen County\'s trusted power washing experts.</p>',
         '<p class="hero-sub">Based in Saddle Brook. Serving all of New Jersey, from Bergen County to Cape May.</p>'),
        ('<p class="hero-body">Transform your property\'s exterior with D&amp;J Power Washing — a family-owned company serving Saddle Brook, Rochelle Park, Paramus, and all of Bergen County, NJ. We use advanced techniques and eco-friendly solutions to strip years of grime and reveal a fresh, vibrant appearance.</p>',
         '<p class="hero-body">D&amp;J Power Washing is a family-owned company with two crews. One works North Jersey out of Saddle Brook. The other covers Central Jersey, the Shore and South Jersey. We use eco-friendly solutions to strip years of grime off homes and businesses.</p>'),
        ('<div class="where">Saddle Brook, NJ · Soft House Wash</div>', '<div class="where">Soft House Wash · Illustrative image</div>'),
        ('<div class="what">15 years of grime — gone in one visit.</div>', '<div class="what">Years of grime, gone in one visit.</div>'),
        ('<div class="stat"><div class="num">15</div><div class="lbl">Years Serving Bergen County</div></div>',
         '<div class="stat"><div class="num">15+</div><div class="lbl">Years in Business</div></div>'),
        ('<p class="lead">From the siding on your house to the pavers in your driveway — if it\'s outside and it\'s dirty, we clean it. Serving homeowners and businesses throughout Bergen County, NJ.</p>',
         '<p class="lead">From the siding on your house to the pavers in your driveway. If it\'s outside and it\'s dirty, we clean it, for homeowners and businesses across New Jersey.</p>'),
        ('alt="Soft house wash service in Bergen County NJ | D&J Power Washing"', 'alt="Soft house wash on a two-story home"'),
        ('alt="Driveway patio sidewalk cleaning Saddle Brook NJ | D&J Power Washing"', 'alt="Pressure washing a concrete walkway"'),
        ('alt="Deck and paver cleaning Bergen County NJ | D&J Power Washing"', 'alt="Surface cleaner on a paver patio"'),
        ('alt="Gutter cleaning service Bergen County NJ | D&J Power Washing"', 'alt="Gutter being flushed with water"'),
        ('alt="Commercial building wash Bergen County NJ | D&J Power Washing"', 'alt="Pressure washing a commercial storefront"'),
        ('alt="Christmas light installation Bergen County NJ | D&J Power Washing"', 'alt="Home lit with white Christmas lights at night"'),
        ('<h2>Why Bergen County Picks D&amp;J Power Washing</h2>', '<h2>Why New Jersey Picks D&amp;J Power Washing</h2>'),
        ('<p class="lead">Four reasons families and business owners across Saddle Brook, Paramus and Hackensack keep calling us back.</p>',
         '<p class="lead">Four reasons families and business owners across New Jersey keep calling us back.</p>'),
        ('<p>Owned and operated by John and Danielle — not a franchise, not a call center. When you call us, you get us.</p>',
         '<p>Owned and operated by John and Danielle. Not a franchise. Not a call center. When you call us, you get us.</p>'),
        ('<p>Eco-friendly, biodegradable cleaning solutions safe for your landscaping, family and pets — without sacrificing power.</p>',
         '<p>Eco-friendly, biodegradable cleaning solutions that are safe for your landscaping, family and pets, and still strong enough to do the job.</p>'),
        ('<span class="eyebrow">Real Results</span>\n      <h2>Real North Jersey Results</h2>\n      <p class="lead">These are actual before and after photos from D&amp;J Power Washing projects in Saddle Brook, Rochelle Park, Lodi, Garfield, and across Bergen County. No filters. No staging.</p>',
         '<span class="eyebrow">Before &amp; After</span>\n      <h2>What a Proper Wash Does</h2>\n      <p class="lead">Concrete and wood hold years of grime. Here is the kind of difference a proper wash makes.</p>\n      ' + PHOTO_NOTE),
        ('<div class="ba-preview">', AI_COMMENT + '\n    <div class="ba-preview">'),
        ('alt="Driveway before pressure washing in Bergen County NJ"', 'alt="Stained concrete driveway before pressure washing"'),
        ('alt="Driveway after pressure washing by D&J Power Washing"', 'alt="Clean concrete driveway after pressure washing"'),
        ('alt="Wood deck before cleaning in Bergen County NJ"', 'alt="Weathered gray wood deck before cleaning"'),
        ('alt="Wood deck after cleaning by D&J Power Washing"', 'alt="Wood deck after cleaning"'),
        ('<p>Saddle Brook, NJ · Soft chemical pre-treatment + surface clean</p>', '<p>Soft chemical pre-treatment plus surface clean</p>'),
        ('<p>Rochelle Park, NJ · Soft wash + brightener treatment</p>', '<p>Soft wash plus brightener treatment</p>'),
        ('<span class="eyebrow">Bergen County, NJ</span>\n      <h2>Serving Saddle Brook, Bergen County &amp; Surrounding NJ Communities</h2>\n      <p class="lead">D&amp;J Power Washing proudly serves homeowners and businesses throughout Bergen County, New Jersey. Whether you\'re in Saddle Brook, Paramus, Fair Lawn, Hackensack — or anywhere in between — we\'re your neighbors and we\'re ready to work.</p>',
         '<span class="eyebrow">All 21 Counties</span>\n      <h2>Based in Saddle Brook. Serving All of New Jersey.</h2>\n      <p class="lead">Home base is Saddle Brook, and the crews go statewide. North Jersey calls <a href="tel:2019178510">(201) 917-8510</a>. Central Jersey, the Shore and South Jersey call <a href="tel:7327666975">(732) 766-6975</a>.</p>'),
        ('<div class="area-grid">\n      <a href="service-areas/saddle-brook-nj.html" class="area-tag featured">Saddle Brook ★</a>',
         '<div class="area-grid">\n      <a href="service-areas/bergen-county-nj.html" class="area-tag">Bergen County</a>\n      <a href="service-areas/passaic-county-nj.html" class="area-tag">Passaic County</a>\n      <a href="service-areas/essex-county-nj.html" class="area-tag">Essex County</a>\n      <a href="service-areas/hudson-county-nj.html" class="area-tag">Hudson County</a>\n      <a href="service-areas/union-county-nj.html" class="area-tag">Union County</a>\n      <a href="service-areas/sussex-county-nj.html" class="area-tag">Sussex County</a>\n      <a href="service-areas/ocean-county-nj.html" class="area-tag">Ocean County</a>\n      <a href="service-areas/saddle-brook-nj.html" class="area-tag featured">Saddle Brook ★</a>'),
        ('<a href="service-areas.html" class="area-tag">View All Areas</a>', '<a href="service-areas.html" class="area-tag">See all service areas</a>'),
        ('<h2>What Bergen County Homeowners Are Saying</h2>\n      <p class="lead">Authentic reviews from neighbors across Saddle Brook, Paramus, and the surrounding North Jersey communities we serve.</p>',
         '<h2>What Our Customers Are Saying</h2>\n      <p class="lead">A few words from homeowners and business owners in Saddle Brook, Paramus and Hackensack.</p>'),
        ('<p>Call us or fill out a quick form — we\'ll schedule your free on-site estimate at a time that works for you.</p>',
         '<p>Call us or fill out a quick form. We\'ll set up your free on-site estimate at a time that works for you.</p>'),
    ],
)

# ---------------------------------------------------------------- ABOUT
EDITS['about.html'] = dict(
    head=dict(
        title='About D&amp;J Power Washing | Family-Owned in Saddle Brook NJ',
        desc='Meet John and Danielle, owners of D&J Power Washing. Family-owned and based in Saddle Brook, NJ, with crews serving homes and businesses across New Jersey.',
        og_title='About D&amp;J Power Washing | Based in Saddle Brook, Serving All of NJ',
        og_desc='Family-owned exterior cleaning run by John and Danielle. Based in Saddle Brook. Serving all of New Jersey.',
    ),
    pairs=[
        ('<h1>About D&amp;J Power Washing — Saddle Brook, Bergen County NJ</h1>',
         '<h1>About D&amp;J Power Washing: Based in Saddle Brook, Serving All of New Jersey</h1>'),
        ('you\'re getting people who live in Bergen County, care about their reputation, and stand behind every single job.',
         'you\'re getting people who live in Bergen County, care about their reputation, and stand behind every single job, whether it\'s down the street or at the Shore.'),
        ('<p>D&amp;J Power Washing serves homeowners and businesses throughout Bergen County, New Jersey — including <a href="service-areas/saddle-brook-nj.html">Saddle Brook</a>',
         '<p>D&amp;J Power Washing started in Saddle Brook and now works across all of New Jersey. Close to home that means <a href="service-areas/saddle-brook-nj.html">Saddle Brook</a>'),
        (', <a href="service-areas/hackensack-nj.html">Hackensack</a>, and surrounding communities. We\'re not just a business operating in this area — we live here.',
         ', <a href="service-areas/hackensack-nj.html">Hackensack</a> and the rest of <a href="service-areas/bergen-county-nj.html">Bergen County</a>. A second crew on the <a href="tel:7327666975">(732) 766-6975</a> line covers Central Jersey, the Shore and South Jersey. See every county we cover on the <a href="service-areas.html">service areas page</a>. We\'re not just a business operating in this area. We live here.'),
        ('<h2 style="margin-top:8px">Serving Our Community — Saddle Brook and Beyond</h2>',
         '<h2 style="margin-top:8px">Saddle Brook Roots, Statewide Reach</h2>'),
        ('<p>Free on-site estimates throughout Bergen County, NJ. John or Danielle will be in touch within 24 hours.</p>',
         '<p>Free on-site estimates anywhere in New Jersey. John or Danielle will be in touch within 24 hours.</p>'),
    ],
)

# ---------------------------------------------------------------- SERVICES HUB
EDITS['services.html'] = dict(
    head=dict(
        title='Power Washing Services in New Jersey | D&amp;J Power Washing',
        desc='Soft house wash, driveway and paver cleaning, gutters, commercial washing, Christmas lights and snow removal across New Jersey. Family-owned. Free estimates.',
        og_title='Power Washing Services Across New Jersey | D&amp;J Power Washing',
        og_desc='12 residential and commercial exterior cleaning services. Based in Saddle Brook. Serving all of New Jersey.',
    ),
    pairs=[
        ('<h1>Residential &amp; Commercial Power Washing Services in Bergen County, NJ</h1>',
         '<h1>Residential &amp; Commercial Power Washing Services in New Jersey</h1>'),
        ('<p class="lead">A complete range of professional exterior cleaning services for homeowners and businesses throughout Saddle Brook, Rochelle Park, Paramus, and all of Bergen County. From delicate stucco to heavy commercial concrete — the right technique, the right equipment, every time.</p>',
         '<p class="lead">Twelve exterior cleaning services for homeowners and businesses across New Jersey, from our home base in Saddle Brook to the Shore. Delicate stucco gets a soft wash. Heavy commercial concrete gets the pressure it needs.</p>'),
        ('alt="Soft house wash for stucco stone and siding in Bergen County NJ | D&J Power Washing"', 'alt="Soft house wash on stone and siding"'),
        ('alt="Driveway patio sidewalk pressure washing in Bergen County NJ"', 'alt="Pressure washing a concrete walkway"'),
        ('alt="Deck and paver cleaning and sanding in Bergen County NJ"', 'alt="Surface cleaner on a paver patio"'),
        ('alt="Gutter cleaning service Bergen County NJ"', 'alt="Gutter being flushed with water"'),
        ('alt="Commercial building wash service Bergen County NJ"', 'alt="Pressure washing a commercial storefront"'),
        ('alt="Exterior window cleaning service Bergen County NJ"', 'alt="Rinsing an exterior window"'),
        ('alt="Solar panel cleaning service Bergen County NJ"', 'alt="Rinsing rooftop solar panels"'),
        ('alt="Dryer vent cleaning service Bergen County NJ"', 'alt="Lint blocking an exterior dryer vent"'),
        ('alt="Awning cleaning service Bergen County NJ"', 'alt="Cleaning a fabric storefront awning"'),
        ('alt="Perimeter downspout jetting service Bergen County NJ"', 'alt="Jetting a downspout drain line"'),
        ('alt="Christmas light installation service Bergen County NJ"', 'alt="Home lit with white Christmas lights at night"'),
        ('alt="Snow removal service Bergen County NJ"', 'alt="Plow truck clearing snow"'),
        ('commercial properties throughout Bergen County, NJ — keeping your property safe and accessible.</p>',
         'commercial properties across New Jersey. Your property stays safe and open all winter.</p>'),
    ],
)

# ---------------------------------------------------------------- FAQ
EDITS['faq.html'] = dict(
    head=dict(
        title='Power Washing FAQ | D&amp;J Power Washing, New Jersey',
        desc='Answers to common power washing questions: soft wash vs pressure, how often to clean, estimates and service areas. D&J Power Washing serves all of New Jersey.',
        og_title='Power Washing FAQ | D&amp;J Power Washing',
        og_desc='Straight answers about soft washing, pressure washing, estimates and where we work. Based in Saddle Brook. Serving all of New Jersey.',
    ),
    pairs=[
        ('<h1>Frequently Asked Questions — D&amp;J Power Washing, Bergen County NJ</h1>',
         '<h1>Power Washing Questions, Answered: D&amp;J Power Washing, New Jersey</h1>'),
        ('Don\'t see what you\'re looking for? Call (201) 917-8510 or send us a message — we\'re happy to help.</p>',
         'Don\'t see your question? Call (201) 917-8510 or (732) 766-6975, or send us a message.</p>'),
        ('Yes. We serve both residential homeowners and commercial clients throughout Bergen County, NJ. Our team is experienced in scaling service to any size — from a single-family home in Saddle Brook to a multi-unit commercial property in Paramus or Hackensack.',
         'Yes. We serve both residential homeowners and commercial clients across New Jersey. We scale the work to the property, from a single-family home in Saddle Brook to a multi-unit commercial building.'),
        ('Most homes in the Bergen County area benefit from an annual or bi-annual cleaning. The North Jersey climate — with its humidity, tree coverage, and seasonal variation — promotes algae, mold, and mildew growth on exterior surfaces.',
         'Most New Jersey homes benefit from a cleaning once or twice a year. Humid summers and heavy tree cover feed algae, mold and mildew on exterior surfaces, and homes near the shore also pick up salt film.'),
        ('And we serve Bergen County because we live here — our reputation in this community matters to us personally.',
         'And we\'re based in Saddle Brook, where we live. Our reputation matters to us personally, whether the job is down the street or down the Parkway.'),
    ],
)

# ---------------------------------------------------------------- GALLERY
EDITS['gallery.html'] = dict(
    head=dict(
        title='Power Washing Photo Gallery | D&amp;J Power Washing NJ',
        desc='Photos of the exterior cleaning work D&J Power Washing does across New Jersey: siding, driveways, decks, gutters, solar, commercial and holiday lights.',
        og_title='Power Washing Photo Gallery | D&amp;J Power Washing',
        og_desc='Siding, driveways, decks, gutters, commercial buildings and holiday lights. Based in Saddle Brook. Serving all of New Jersey.',
    ),
    pairs=[
        ('<h1>D&amp;J Power Washing — Real Results from Bergen County, NJ</h1>',
         '<h1>Power Washing Photo Gallery: D&amp;J Power Washing, New Jersey</h1>'),
        ('<p class="lead">Every photo in this gallery is a real D&amp;J Power Washing project — homes and businesses throughout Saddle Brook, Rochelle Park, Lodi, Garfield, Paramus, and across Bergen County, NJ. No stock photos. No staged shots.</p>',
         '<p class="lead">The work we do for homes and businesses across New Jersey, sorted by service.</p>\n    ' + PHOTO_NOTE),
        ('<p class="lead">Vinyl, stucco, stone — gentle low-pressure cleaning that brings exteriors back to life without surface damage.</p>',
         '<p class="lead">Vinyl, stucco and stone. Gentle low-pressure cleaning brings exteriors back without damaging the surface.</p>'),
        ('<p class="lead">Years of oil, tire marks, and ground-in grime — lifted out of concrete and asphalt. Photographed exactly as the homeowner saw it.</p>',
         '<p class="lead">Years of oil, tire marks and ground-in grime, lifted out of concrete and asphalt.</p>'),
        ('<p class="lead">Storefronts, office buildings, warehouses — clean exteriors project professionalism and bring customers in.</p>',
         '<p class="lead">Storefronts, office buildings and warehouses. A clean exterior looks professional and brings customers in.</p>'),
        ('D&amp;J Power Washing serves educational facilities throughout Bergen County — exteriors, walkways, and common areas.</p>',
         'D&amp;J Power Washing cleans exteriors, walkways and common areas for educational facilities across New Jersey.</p>'),
        ('<p class="lead">D&amp;J Power Washing transforms Bergen County homes and businesses with professional holiday installations — design, install, and post-season removal.</p>',
         '<p class="lead">Professional holiday lighting for New Jersey homes and businesses. We design it, install it and take it down after the season.</p>'),
        ('<p>Contact D&amp;J Power Washing for a free, no-obligation on-site estimate anywhere in Bergen County, NJ.</p>',
         '<p>Contact D&amp;J Power Washing for a free, no-obligation on-site estimate anywhere in New Jersey.</p>'),
        ('<h2>These Results Are Waiting for Your Property</h2>', '<h2>Want This Kind of Clean on Your Property?</h2>'),
    ],
    regex=[
        # invented town captions and location claims in alt text
        (r'(<figcaption>[^<]*?) · [A-Z][A-Za-z .\-]+, NJ(</figcaption>)', r'\1\2'),
        (r'( alt="[^"]*?) — Bergen County NJ"', r'\1"'),
        (r'(<figure class="photo-tile"><img [^>]*? alt="[^"]*?) — [A-Z][A-Za-z .\-]+ NJ"', r'\1"'),
    ],
    insert_before_first=('<div class="photo-grid">', AI_COMMENT),
)

# ---------------------------------------------------------------- BEFORE / AFTER
EDITS['BeforeAfter.html'] = dict(
    head=dict(
        title='Before &amp; After Power Washing | D&amp;J Power Washing NJ',
        desc='Drag the sliders to compare surfaces before and after power washing: siding, driveways, decks, gutters and storefronts. D&J serves all of New Jersey.',
        og_title='Before &amp; After Power Washing | D&amp;J Power Washing',
        og_desc='Drag the sliders and see what a proper wash does. Based in Saddle Brook. Serving all of New Jersey.',
    ),
    pairs=[
        ('<h1>Real North Jersey Results — Drag to See the Difference</h1>',
         '<h1>Before &amp; After Power Washing: Drag to See the Difference</h1>'),
        ('<p class="lead">Every job below was completed by D&amp;J Power Washing on actual homes and businesses throughout Bergen County, NJ. Drag any slider to see the transformation for yourself.</p>',
         '<p class="lead">Siding, driveways, decks, gutters and storefronts. Drag any slider to see what a proper wash does.</p>\n    ' + PHOTO_NOTE),
        ('<div class="stat"><div class="num">15</div><div class="lbl">Years Serving Bergen County</div></div>',
         '<div class="stat"><div class="num">15+</div><div class="lbl">Years in Business</div></div>'),
        ('<p class="lead">Drag any slider left or right to reveal what professional power washing does. No filters. No staging. Just results.</p>',
         '<p class="lead">Drag any slider left or right to see what professional power washing does to each surface.</p>'),
        ('alt="Dirty vinyl siding with algae and mold streaks before soft house wash — Saddle Brook NJ"', 'alt="Dirty vinyl siding with algae and mold streaks before a soft house wash"'),
        ('alt="Clean white vinyl siding after D&J Power Washing soft house wash — Saddle Brook NJ"', 'alt="Clean white vinyl siding after a soft house wash"'),
        ('alt="Stained concrete driveway with oil spots before pressure washing — Rochelle Park NJ"', 'alt="Stained concrete driveway with oil spots before pressure washing"'),
        ('alt="Clean concrete driveway after D&J Power Washing — Rochelle Park NJ"', 'alt="Clean concrete driveway after pressure washing"'),
        ('alt="Weathered gray wood deck with algae before cleaning — Lodi NJ"', 'alt="Weathered gray wood deck with algae before cleaning"'),
        ('alt="Restored cedar wood deck after D&J Power Washing — Lodi NJ"', 'alt="Wood deck after cleaning"'),
        ('alt="Clogged debris-filled gutter before cleaning — Fair Lawn NJ"', 'alt="Clogged gutter full of debris before cleaning"'),
        ('alt="Clean gutter after D&J Power Washing service — Fair Lawn NJ"', 'alt="Clean gutter after service"'),
        ('alt="Dirty commercial building facade before power washing — Paramus NJ Bergen County"', 'alt="Dirty commercial building facade before power washing"'),
        ('alt="Clean commercial building after D&J Power Washing — Paramus NJ Bergen County"', 'alt="Clean commercial building after power washing"'),
        ('<p>D&amp;J Power Washing serves Saddle Brook, Bergen County, and all surrounding North Jersey communities. Family-owned. Free on-site estimates. Satisfaction guaranteed.</p>',
         '<p>Based in Saddle Brook. Serving all of New Jersey. Family-owned, with free on-site estimates and a satisfaction guarantee.</p>'),
        ('<h2>Ready for Results Like These on Your Property?</h2>', '<h2>Ready to See the Difference on Your Property?</h2>'),
    ],
    regex=[
        # invented town location tags on each slider
        (r'\n\s*<span class="loc-tag">📍 [^<]*</span>', ''),
    ],
    insert_before_first=('<div class="ba-grid', AI_COMMENT),
)

# ---------------------------------------------------------------- BLOG INDEX
EDITS['blog/index.html'] = dict(
    head=dict(
        title='Power Washing Blog: Tips &amp; Advice | D&amp;J Power Washing',
        desc='Power washing tips and seasonal advice from D&J Power Washing, a family-owned company based in Saddle Brook and serving homes and businesses across New Jersey.',
        og_title='Power Washing Tips &amp; Advice | D&amp;J Power Washing Blog',
        og_desc='Seasonal exterior cleaning advice from a family-owned crew. Based in Saddle Brook. Serving all of New Jersey.',
    ),
    pairs=[
        ('<p class="lead">Practical exterior-cleaning guidance from D&amp;J Power Washing — written by the team that\'s washed homes and businesses across Bergen County, NJ for over a decade.</p>',
         '<p class="lead">Practical exterior cleaning advice from D&amp;J Power Washing, the family-owned team that has been washing homes and businesses since 2009. Based in Saddle Brook. Serving all of New Jersey.</p>'),
    ],
)

# ---------------------------------------------------------------- CONTACT
EDITS['contact.html'] = dict(
    head=dict(
        title='Contact D&amp;J Power Washing | Free Estimates Across NJ',
        desc='Get a free power washing estimate anywhere in New Jersey. Call (201) 917-8510 in North Jersey or (732) 766-6975 for Central, Shore and South Jersey.',
        og_title='Get a Free Estimate | D&amp;J Power Washing, Serving All of NJ',
        og_desc='Based in Saddle Brook. Serving all of New Jersey. Call (201) 917-8510 or (732) 766-6975, or send the form.',
    ),
    pairs=[
        ('<h1>Get Your Free Power Washing Estimate — Servicing all of NJ</h1>',
         '<h1>Get a Free Power Washing Estimate Anywhere in New Jersey</h1>'),
        ('Fill out the form or give us a call — John or Danielle will be in touch within 24 hours.</p>',
         'Fill out the form or give us a call. John or Danielle will be in touch within 24 hours.</p>'),
        ('<p class="lead">Family-owned, Saddle Brook based, serving Bergen County for over 15 years.</p>',
         '<p class="lead">Family-owned for over 15 years. Based in Saddle Brook. Serving all of New Jersey.</p>'),
        ('<div><div class="lbl">Phone — Saddle Brook, NJ</div>', '<div><div class="lbl">North Jersey crew</div>'),
        ('<div><div class="lbl">Phone — Seaside Park, NJ</div>', '<div><div class="lbl">Central Jersey, Shore &amp; South Jersey crew</div>'),
        ('<div class="val">Saddle Brook, NJ<br>Bergen County</div>', '<div class="val">Based in Saddle Brook, NJ<br>Serving all of New Jersey</div>'),
        ('<div class="val">24/7 · 7 Days A Week</div>', '<div class="val">Open 24/7, 7 days a week</div>'),
        ('title="D&J Power Washing service area map — Saddle Brook, Bergen County NJ"', 'title="Map of Saddle Brook, NJ, home base of D&amp;J Power Washing"'),
        ('Service Area: All of Bergen County, Passaic County, Union County, Essex County, Hudson County, Morris County, Sussex County, Ocean County, Middlesex County, Monmouth County</p>',
         'Service area: all 21 New Jersey counties. North Jersey (Bergen, Passaic, Hudson, Essex, Morris, Sussex, Warren), Central Jersey (Union, Middlesex, Somerset, Hunterdon, Mercer), the Jersey Shore (Monmouth, Ocean) and South Jersey (Burlington, Camden, Gloucester, Atlantic, Cape May, Cumberland, Salem).</p>'),
    ],
)

# ---------------------------------------------------------------- BERGEN TOWN PAGE TITLES
TOWNS = ['elmwood-park', 'fair-lawn', 'garfield', 'hackensack', 'hasbrouck-heights', 'lodi', 'lyndhurst',
         'maywood', 'paramus', 'rochelle-park', 'saddle-brook', 'wallington', 'wood-ridge']


def main():
    for rel, spec in EDITS.items():
        h = read(rel)
        h = set_head(h, rel, **spec['head'])
        h = replace_all(h, rel, spec.get('pairs', []))
        for pat, repl in spec.get('regex', []):
            h = re.sub(pat, repl, h)
        ib = spec.get('insert_before_first')
        if ib and ib[1] not in h:
            i = h.index(ib[0])
            line_start = h.rfind('\n', 0, i) + 1
            indent = h[line_start:i]
            h = h[:line_start] + indent + ib[1] + '\n' + h[line_start:]
        write(rel, h)
        print('updated', rel)

    for t in TOWNS:
        rel = f'service-areas/{t}-nj.html'
        h = read(rel)
        new, n = re.subn(r'(<title>[^<]*?) Bergen County</title>', r'\1</title>', h)
        new, m = re.subn(r'(<meta property="og:title" content="[^"]*?) Bergen County">', r'\1">', new)
        if n:
            write(rel, new)
            print('town title', rel)


def sitewide_nav():
    """Nav and mobile drawer labels that still said Bergen-only. Every page."""
    from sitelib import pages
    for rel in pages():
        h = orig = read(rel)
        h = re.sub(r'<span>12 services (?:·|&middot;) (?:Bergen County, NJ|North &amp; Central NJ)</span>',
                   '<span>12 services &middot; All of New Jersey</span>', h)
        h = h.replace('<div class="lbl">Saddle Brook, NJ</div>', '<div class="lbl">North Jersey</div>')
        h = h.replace('<div class="lbl" style="margin-top:8px">Seaside Park, NJ</div>',
                      '<div class="lbl">Central, Shore &amp; South Jersey</div>')
        if h != orig:
            write(rel, h)


if __name__ == '__main__':
    main()
    sitewide_nav()
