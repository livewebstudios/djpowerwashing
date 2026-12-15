"""S0 T4: December Christmas light post in _content/posts.json, plus a closing link from the
older Christmas post. Safe to re-run (replaces the post by slug, adds the link once).
Then run: node scripts/build.mjs
"""
import json
import os
from sitelib import ROOT

SLUG = 'december-christmas-light-installation-new-jersey'
TITLE = 'Is It Too Late for Christmas Lights? December Installs in New Jersey'
BODY = """## Short Answer: Call and Ask

Maybe not. It's the middle of December and half the block already has a glowing roofline. You're wondering if you missed your shot this year.

Pick up the phone. We'll tell you which install dates are still open in your part of the state.

North Jersey: (201) 917-8510. Central Jersey, the Shore and South Jersey: (732) 766-6975.

We don't post a cutoff date online. One call settles it.

## A December Install Gets the Full Package

Booking late doesn't mean you get less. A December job comes with the same [full-service Christmas light installation](../services/christmas-light-installation.html) as one booked back in the fall:

- **Design consultation.** We walk the property with you and lay out what gets lit.
- **Commercial-grade LEDs.** Brighter and tougher than the strings at the big-box store.
- **Proper clips and timer hookup.** Every strand is secured, and the display runs on a timer so you're not out at midnight unplugging it.
- **In-season repairs.** If a strand goes out, we come back and fix it. That's included.
- **Takedown and storage.** After the holidays we remove every clip and strand and store your lights for next year.

That last one matters more than people think. Nobody wants to be on a ladder in January pulling frozen clips off the gutters.

## What We Can Light

Rooflines and eaves are the classic look. We also do trees, columns, walkways and signage. You don't have to do all of it. During the design consultation we talk through what makes sense for your house and your budget, then build the layout around that.

## Homes and Businesses

It isn't only houses. Storefronts, corporate properties and multi-building campuses get the same package: design, commercial-grade LEDs, in-season repairs and takedown.

If your business wants to look lit for the last stretch of the holiday season, call and ask what's still open. A storefront with a dark roofline in late December stands out, and not in a good way.

## Where We Work

D&J is based in Saddle Brook and works across [all of New Jersey](../service-areas.html). Two crews keep it simple:

- **North Jersey:** Bergen, Passaic, Hudson, Essex, Morris, Sussex and Warren counties. Call (201) 917-8510.
- **Central Jersey, the Shore and South Jersey:** Union and Middlesex through Monmouth and Ocean, all the way down to Cape May. Call (732) 766-6975.

Not sure which side of the line you're on? The [service areas map](../service-areas.html) shows every county and the number to call.

## What to Have Ready When You Call

Have your town handy so we can match you with the right crew. Then think about what you'd like lit. Maybe it's just the roofline. Maybe it's the roofline, the two trees out front and the walkway. If it's a business, mention whether it's one storefront or a campus with a few buildings.

That's enough to set up a design consultation. We'll handle the rest.

## How to Get on the Schedule

The fastest way is a phone call. Use the number for your region and ask which December dates are open.

Rather not call? Fill out the [free Christmas light quote form](../contact.html?service=christmas). Christmas Light Installation is already picked for you, so all you add is your contact details and what you'd like lit. John or Danielle will get back to you.

Estimates are free, and we're licensed and insured. The lights go up and come down after the holidays without you touching a ladder.

Want the whole rundown first? Our [Christmas light installation page](../services/christmas-light-installation.html) covers every step, from the design consultation to takedown."""

POST = {
    'title': TITLE,
    'slug': SLUG,
    'date': '2026-12-15T09:00:00.000Z',
    'category': 'Seasonal Services',
    'excerpt': "Wondering if it's too late for Christmas lights this year? Call and ask which December install dates are still open in your part of New Jersey.",
    'image': 'blog-christmas-lights.jpg',
    'image_alt': 'Two-story house at dusk with white Christmas lights along the roofline and on the shrubs',
    'body': BODY,
    'seo_title': 'December Christmas Lights in NJ',
    'seo_description': 'Too late for Christmas lights in New Jersey? Call and ask which December install dates are open. Design, LEDs, repairs and takedown included.',
}
assert len(POST['seo_title']) < 40, len(POST['seo_title'])
assert 120 <= len(POST['seo_description']) <= 160, len(POST['seo_description'])

OLD_SLUG = 'christmas-light-installation-bergen-county-nj'
LINE = f"Reading this in December? See [{TITLE}]({SLUG}.html)."

path = os.path.join(ROOT, '_content', 'posts.json')
raw = open(path, encoding='utf-8').read()
data = json.loads(raw)
posts = [p for p in data['posts'] if p.get('slug') != SLUG]
posts.append(POST)
for p in posts:
    if p['slug'] == OLD_SLUG and LINE not in p['body']:
        p['body'] = p['body'].rstrip() + '\n\n' + LINE
data['posts'] = posts
out = json.dumps(data, indent=2, ensure_ascii=True) + '\n'
if out != raw:
    open(path, 'w', encoding='utf-8', newline='\n').write(out)
    print('posts.json updated')
else:
    print('posts.json unchanged')
words = len([w for w in BODY.replace('#', ' ').split() if any(c.isalnum() for c in w)])
print('body words:', words)
