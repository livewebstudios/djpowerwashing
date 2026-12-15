"""S2 T1 (run-once, safe to re-run): blog posts say New Jersey where they meant it, and
each post gets an seo_title / seo_description for the prerendered page.

Bergen stays only where Bergen is the actual subject (the Saddle Brook home base).
Slugs are unchanged on purpose: the old post.html?slug= URLs 301 to /blog/<slug>.html.
"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PATH = os.path.join(ROOT, '_content', 'posts.json')

PHONES = ('North Jersey: (201) 917-8510. Central Jersey, the Shore and South Jersey: (732) 766-6975.')

EDITS = {
    'how-often-power-wash-home-new-jersey': {
        'excerpt': ("Most New Jersey homeowners wait too long between cleanings. Here's the schedule "
                    "that keeps your home looking its best year-round."),
        'seo_title': 'How Often Should You Power Wash Your NJ Home?',
        'seo_description': ('How often to power wash a New Jersey home: siding, driveways, decks, gutters '
                            'and roofs, surface by surface, from a family-owned NJ crew.'),
        'body': [
            ('For most homes in Bergen County, NJ, a professional power wash once a year is the minimum.',
             'For most homes in New Jersey, a professional power wash once a year is the minimum.'),
            ('D&J Power Washing serves Saddle Brook, Rochelle Park, Paramus, and all of Bergen County. '
             'Call us for a free estimate: (201) 917-8510.',
             'D&J Power Washing is based in Saddle Brook and serves all of New Jersey. Call for a free '
             'estimate. ' + PHONES),
        ],
    },
    'soft-wash-vs-pressure-wash-difference': {
        'seo_title': 'Soft Wash vs. Pressure Wash: Which Do You Need?',
        'seo_description': ('Soft washing or pressure washing? Which surfaces each method is right for, '
                            'and why the wrong one damages siding, roofs and painted wood.'),
        'body': [
            ('Call (201) 917-8510 for a free estimate in Bergen County.',
             'Free estimates anywhere in New Jersey. ' + PHONES),
        ],
    },
    '5-signs-driveway-needs-cleaning-before-summer': {
        'excerpt': ("Winter is hard on New Jersey driveways. Here are five signs it's time to call "
                    "before BBQ season starts."),
        'seo_title': '5 Signs Your Driveway Needs Cleaning Before Summer',
        'seo_description': ('Road salt, freeze-thaw and oil stains: five signs your New Jersey driveway '
                            'needs a professional cleaning before summer, and what each one means.'),
        'body': [
            ('Bergen County winters mean road salt, freeze-thaw cycles, and months of grime buildup.',
             'New Jersey winters mean road salt, freeze-thaw cycles, and months of grime buildup.'),
            ('D&J Power Washing serves Saddle Brook, Rochelle Park, Paramus, Hackensack, and all of '
             'Bergen County. Free estimates at (201) 917-8510.',
             'D&J Power Washing is based in Saddle Brook and cleans driveways across New Jersey. '
             'Free estimates. ' + PHONES),
        ],
    },
    'commercial-power-washing-bergen-county-nj': {
        'title': 'Why Commercial Properties in New Jersey Need Regular Power Washing',
        'seo_title': 'Why NJ Commercial Properties Need Power Washing',
        'seo_description': ('Why New Jersey storefronts, offices and plazas need regular power washing: '
                            'first impressions, slip hazards, tenant retention and building life.'),
        'body': [
            ('**Code compliance:** Some municipalities require commercial property owners to maintain '
             'clean exteriors. Bergen County is no exception.',
             '**Code compliance:** Some municipalities require commercial property owners to maintain '
             'clean exteriors. Check your town\'s property maintenance code.'),
            ('D&J Power Washing handles commercial accounts throughout Bergen County. We work around '
             'your business hours. Call (201) 917-8510 or email djpwllc@gmail.com for a commercial estimate.',
             'D&J Power Washing handles commercial accounts across New Jersey. We work around your '
             'business hours. ' + PHONES + ' Or email djpwllc@gmail.com for a commercial estimate.'),
        ],
    },
    'gutter-cleaning-spring-fall-new-jersey': {
        'excerpt': ("Clogged gutters cause water damage, foundation issues, and pest problems. Here's why "
                    "twice-a-year cleaning isn't optional in New Jersey."),
        'seo_title': 'Gutter Cleaning in NJ: Why Spring and Fall Matter',
        'seo_description': ('Why New Jersey gutters need cleaning every spring and fall: water damage, ice '
                            'dams, pests and foundation problems, plus what a full cleaning includes.'),
        'body': [
            ('Serving Saddle Brook, Rochelle Park, Paramus, Hackensack, and all of Bergen County. '
             'Call (201) 917-8510 for a free estimate.',
             'Based in Saddle Brook and serving all of New Jersey. Free estimates. ' + PHONES),
        ],
    },
    'christmas-light-installation-bergen-county-nj': {
        'title': 'Christmas Light Installation in New Jersey: Book Early, Stress Less',
        'excerpt': ('Professional Christmas light installation across New Jersey from a Saddle Brook '
                    'family business. D&J handles setup, takedown, and storage so you don\'t have to.'),
        'seo_title': 'Christmas Light Installation in NJ: Book Early',
        'seo_description': ('Professional Christmas light installation in New Jersey: custom fit, '
                            'commercial-grade LEDs, takedown and storage. Why booking early matters.'),
        'body': [
            ('October and November fill fast in Bergen County.',
             'October and November fill fast.'),
            ('## Serving Bergen County\n\nD&J Power Washing installs Christmas lights throughout Saddle '
             'Brook, Rochelle Park, Paramus, Fair Lawn, Hackensack, and surrounding Bergen County communities.',
             '## Serving New Jersey\n\nD&J Power Washing installs Christmas lights from our home base in '
             'Saddle Brook, Rochelle Park, Paramus, Fair Lawn and Hackensack out across New Jersey.'),
            ('Call (201) 917-8510 or email djpwllc@gmail.com to get on the schedule before spots fill up.',
             PHONES + ' Or email djpwllc@gmail.com to get on the schedule before spots fill up.'),
        ],
    },
}


def main():
    with open(PATH, encoding='utf-8') as fh:
        data = json.load(fh)
    seen = set()
    for post in data['posts']:
        e = EDITS.get(post['slug'])
        if not e:
            continue
        seen.add(post['slug'])
        for k in ('title', 'excerpt', 'seo_title', 'seo_description'):
            if k in e:
                post[k] = e[k]
        for old, new in e.get('body', []):
            if new in post['body']:
                continue
            if old not in post['body']:
                raise SystemExit(f"{post['slug']}: text not found: {old[:80]}")
            post['body'] = post['body'].replace(old, new)
        assert len(post['seo_title']) <= 54, (post['slug'], len(post['seo_title']))
        assert 120 <= len(post['seo_description']) <= 160, (post['slug'], len(post['seo_description']))
    assert seen == set(EDITS), set(EDITS) - seen
    with open(PATH, 'w', encoding='utf-8', newline='\n') as fh:
        json.dump(data, fh, indent=2, ensure_ascii=False)
        fh.write('\n')
    for post in data['posts']:
        left = [w for w in ('Bergen',) if w in post['title'] + post['excerpt'] + post['body']]
        print(post['slug'], '| Bergen left:', left, '|', len(post['seo_title']), len(post['seo_description']))


if __name__ == '__main__':
    main()
