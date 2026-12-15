"""Session 1, Task 4: schema rebuild. Safe to re-run (rebuilds every block).

- Home: the one business entity (@id https://djpowerwashing.net/#business),
  plus WebSite and WebPage.
- Every other page: one @graph with its page type referencing the business by
  @id, a Service where the page is about a service or a place, and a
  BreadcrumbList.
- FAQPage on faq.html is generated from the visible <details class="faq-item">
  questions and answers, so schema and page can never drift apart.
No aggregateRating or review markup (decision 10).
"""
import html
import json
import re
from sitelib import pages, read, write, url_for, SITE, BIZ_ID, FACEBOOK, YELP, TOWN_COUNTY, county_page

WEBSITE_ID = SITE + '#website'
DAYS = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
COUNTIES = ['Atlantic', 'Bergen', 'Burlington', 'Camden', 'Cape May', 'Cumberland', 'Essex', 'Gloucester',
            'Hudson', 'Hunterdon', 'Mercer', 'Middlesex', 'Monmouth', 'Morris', 'Ocean', 'Passaic', 'Salem',
            'Somerset', 'Sussex', 'Union', 'Warren']
NJ = {'@type': 'State', 'name': 'New Jersey'}

BUSINESS = {
    '@type': 'HomeAndConstructionBusiness',
    '@id': BIZ_ID,
    'name': 'D&J Power Washing LLC & More',
    'alternateName': 'D&J Power Washing',
    'description': 'Family-owned power washing and exterior cleaning company based in Saddle Brook, NJ, '
                   'serving homes and businesses in all 21 New Jersey counties.',
    'url': SITE,
    'logo': SITE + 'images/logo.png',
    # No real D&J job photo exists yet (see OPEN_QUESTIONS). The default share card is a brand
    # graphic, not a photo of work. Swap in a real job photo when Danielle sends one.
    'image': SITE + 'images/og/og-default.jpg',
    'telephone': ['+1-201-917-8510', '+1-732-766-6975'],
    'email': 'djpwllc@gmail.com',
    'contactPoint': [
        {'@type': 'ContactPoint', 'telephone': '+1-201-917-8510', 'contactType': 'customer service',
         'areaServed': 'North Jersey', 'availableLanguage': 'English'},
        {'@type': 'ContactPoint', 'telephone': '+1-732-766-6975', 'contactType': 'customer service',
         'areaServed': 'Central Jersey, Jersey Shore and South Jersey', 'availableLanguage': 'English'},
    ],
    'address': {'@type': 'PostalAddress', 'addressLocality': 'Saddle Brook', 'addressRegion': 'NJ',
                'addressCountry': 'US'},
    'openingHoursSpecification': [{'@type': 'OpeningHoursSpecification', 'dayOfWeek': DAYS,
                                   'opens': '00:00', 'closes': '23:59'}],
    'areaServed': [NJ] + [{'@type': 'AdministrativeArea', 'name': f'{c} County, NJ', 'containedInPlace': NJ}
                          for c in COUNTIES],
    'sameAs': [FACEBOOK, YELP],
}

PAGE_TYPES = {
    'index.html': 'WebPage', 'about.html': 'AboutPage', 'contact.html': 'ContactPage', 'faq.html': 'FAQPage',
    'gallery.html': 'CollectionPage', 'beforeafter.html': 'CollectionPage', 'services.html': 'CollectionPage',
    'service-areas.html': 'CollectionPage', 'blog/index.html': 'CollectionPage',
}
SECTIONS = {'services/': ('Services', 'services.html'), 'service-areas/': ('Service Areas', 'service-areas.html'),
            'blog/': ('Blog', 'blog/index.html')}


def text(s):
    s = re.sub(r'<[^>]+>', '', s)
    return re.sub(r'\s+', ' ', html.unescape(s)).strip()


def head_value(h, pattern):
    m = re.search(pattern, h, re.S)
    return text(m.group(1)) if m else ''


def crumb_name(h, rel):
    m = re.search(r'<div class="crumbs">(.*?)</div>', h, re.S)
    if m:
        last = re.findall(r'<span>([^<]*)</span>', m.group(1))
        if last:
            return text(last[-1])
    return text(re.search(r'<h1[^>]*>(.*?)</h1>', h, re.S).group(1)) if '<h1' in h else 'Blog Post'


def breadcrumbs(h, rel):
    items = [('Home', SITE)]
    for pre, (name, href) in SECTIONS.items():
        if rel.startswith(pre) and rel != href:
            items.append((name, url_for(href)))
    # Session 4: town pages show their county in the visible breadcrumb; the schema follows it.
    slug = rel.split('/')[-1].replace('.html', '')
    if rel.startswith('service-areas/') and slug in TOWN_COUNTY:
        county = TOWN_COUNTY[slug]
        crumbs = re.search(r'<div class="crumbs">(.*?)</div>', h, re.S)
        if crumbs and f'{county} County</a>' in crumbs.group(1):
            items.append((f'{county} County', url_for(county_page(county))))
    items.append((crumb_name(h, rel), url_for(rel)))
    return {'@type': 'BreadcrumbList', '@id': url_for(rel) + '#breadcrumb',
            'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'name': n, 'item': u}
                                for i, (n, u) in enumerate(items)]}


def faq_entities(h):
    out = []
    for q, a in re.findall(r'<details class="faq-item">\s*<summary>(.*?)</summary>\s*<div class="answer">(.*?)</div>\s*</details>', h, re.S):
        out.append({'@type': 'Question', 'name': text(q), 'acceptedAnswer': {'@type': 'Answer', 'text': text(a)}})
    return out




def place_for(rel, h):
    slug = rel.split('/')[-1].replace('.html', '')
    if slug.endswith('-county-nj'):
        county = slug.replace('-county-nj', '').replace('-', ' ').title()
        return {'@type': 'AdministrativeArea', 'name': f'{county} County, NJ', 'containedInPlace': NJ}, f'{county} County, NJ'
    town = head_value(h, r'<span>([^<]*)</span>\s*</div>') or slug
    town = re.sub(r',?\s*NJ$', '', text(town))
    county = TOWN_COUNTY[slug]  # Session 4: every town page is in sitelib.TOWN_COUNTY
    return {'@type': 'City', 'name': f'{town}, NJ',
            'containedInPlace': {'@type': 'AdministrativeArea', 'name': f'{county} County, NJ', 'containedInPlace': NJ}}, f'{town}, NJ'


def graph_for(rel, h):
    url = url_for(rel)
    title = head_value(h, r'<title>(.*?)</title>')
    desc = head_value(h, r'<meta name="description" content="([^"]*)"')
    page = {'@type': PAGE_TYPES.get(rel, 'WebPage'), '@id': url + '#webpage', 'url': url, 'name': title,
            'description': desc, 'isPartOf': {'@id': WEBSITE_ID}, 'about': {'@id': BIZ_ID},
            'publisher': {'@id': BIZ_ID}, 'inLanguage': 'en-US'}
    g = []
    if rel == 'index.html':
        g.append(BUSINESS)
        g.append({'@type': 'WebSite', '@id': WEBSITE_ID, 'url': SITE, 'name': 'D&J Power Washing',
                  'publisher': {'@id': BIZ_ID}, 'inLanguage': 'en-US'})
        g.append(page)
        return g
    if rel == 'faq.html':
        page['mainEntity'] = faq_entities(h)
        assert page['mainEntity'], 'faq: no questions parsed'
    g.append(page)
    if rel.startswith('services/'):
        name = crumb_name(h, rel)
        g.append({'@type': 'Service', '@id': url + '#service', 'name': name, 'serviceType': name,
                  'provider': {'@id': BIZ_ID}, 'areaServed': NJ, 'url': url, 'description': desc})
        page['mainEntity'] = {'@id': url + '#service'}
    elif rel.startswith('service-areas/'):
        area, label = place_for(rel, h)
        g.append({'@type': 'Service', '@id': url + '#service', 'name': f'Power washing in {label}',
                  'serviceType': 'Power washing and exterior cleaning', 'provider': {'@id': BIZ_ID},
                  'areaServed': area, 'url': url, 'description': desc})
        page['mainEntity'] = {'@id': url + '#service'}
        # Session 2: area pages with a visible FAQ also get FAQPage, built from the visible text.
        qs = faq_entities(h)
        if qs:
            g.append({'@type': 'FAQPage', '@id': url + '#faq', 'url': url, 'isPartOf': {'@id': url + '#webpage'},
                      'mainEntity': qs, 'inLanguage': 'en-US'})
    g.append(breadcrumbs(h, rel))
    return g


def main():
    for rel in pages():
        h = read(rel)
        h = re.sub(r'\n?[ \t]*(?:<!--[^>]*Schema[^>]*-->\s*)?<script type="application/ld\+json">.*?</script>', '', h, flags=re.S)
        block = json.dumps({'@context': 'https://schema.org', '@graph': graph_for(rel, h)}, indent=2, ensure_ascii=False)
        block = '\n'.join('  ' + line for line in block.split('\n'))
        tag = f'  <script type="application/ld+json">\n{block}\n  </script>\n'
        m = re.search(r'[ \t]*<!-- Google tag \(gtag\.js\) -->', h)
        i = m.start() if m else h.index('</head>')
        h = h[:i] + tag + h[i:]
        write(rel, h)
    print('schema rebuilt on', len(pages()), 'pages')


if __name__ == '__main__':
    main()
