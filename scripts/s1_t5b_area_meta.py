"""Session 1, Task 5 (part b): fix meta descriptions the em dash scrub left clumsy or that run past 160
characters (county pages, the hub, two long town names), the service areas hub title, the contact form
placeholder and email subject, and width/height on the JS-built blog images. Safe to re-run.
Re-run scripts/s1_t4_schema.py afterwards so schema descriptions match."""
import os
from sitelib import ROOT, read, write, set_head, replace_all

DESCS = {
    'service-areas/bergen-county-nj.html': 'Power washing across Bergen County, NJ from our Saddle Brook home base: soft house washes, driveways, gutters, pavers and commercial work. Free estimates.',
    'service-areas/essex-county-nj.html': 'Power washing in Essex County, NJ: Newark, Montclair, Bloomfield, West Orange, Livingston and more. Homes and businesses. Family-owned. Free estimates.',
    'service-areas/hudson-county-nj.html': 'Power washing in Hudson County, NJ: Jersey City, Hoboken, Bayonne, Union City, Secaucus and more. Homes and businesses. Family-owned. Free estimates.',
    'service-areas/passaic-county-nj.html': 'Power washing in Passaic County, NJ: Paterson, Clifton, Wayne, Hawthorne, Pompton Lakes and more. Homes and businesses. Family-owned. Free estimates.',
    'service-areas/union-county-nj.html': 'Power washing in Union County, NJ: Elizabeth, Westfield, Cranford, Summit, Plainfield and more. Homes and businesses. Free estimates: (732) 766-6975.',
    'service-areas/ocean-county-nj.html': 'Power washing in Ocean County, NJ: Toms River, Lakewood, Brick, Point Pleasant, Seaside Park and the Shore. Salt-air exterior cleaning. (732) 766-6975.',
    'service-areas/sussex-county-nj.html': 'Power washing in Sussex County, NJ: Newton, Sparta, Vernon, Hopatcong, Hampton and more. Lake-area decks, log homes and soft house washes. Free estimates.',
    'service-areas/saddle-brook-nj.html': 'D&J Power Washing is based in Saddle Brook, NJ: residential and commercial pressure washing, soft house washes, gutter cleaning and more. Free estimates.',
    'service-areas/hasbrouck-heights-nj.html': 'D&J Power Washing provides residential & commercial pressure washing, soft house wash, gutter cleaning & more in Hasbrouck Heights, NJ. Free estimates.',
    'service-areas/rochelle-park-nj.html': 'D&J Power Washing provides residential & commercial pressure washing, soft house wash, gutter cleaning & more in Rochelle Park, NJ. Free estimates.',
}
COUNTY_OG = {k for k in DESCS if 'county' in k}


def main():
    for rel, d in DESCS.items():
        h = read(rel)
        h = set_head(h, rel, desc=d.replace('&', '&amp;'), og_desc=(d.replace('&', '&amp;') if rel in COUNTY_OG else None))
        write(rel, h)
    rel = 'service-areas.html'
    h = read(rel)
    h = set_head(h, rel, title='Power Washing Service Areas Across NJ | D&amp;J Power Washing',
                 desc='D&amp;J Power Washing serves all 21 New Jersey counties from Saddle Brook. Find your county or town, then call (201) 917-8510 or (732) 766-6975.',
                 og_title='Power Washing Service Areas Across New Jersey | D&amp;J Power Washing',
                 og_desc='Based in Saddle Brook. Serving all of New Jersey. Find your county or town and get a free estimate.')
    write(rel, h)
    rel = 'contact.html'
    h = read(rel)
    h = replace_all(h, rel, [
        ('placeholder="Tell us about your property — square footage, surface types, anything else helpful."',
         'placeholder="Tell us about your property: square footage, surface types, anything else helpful."'),
        ('value="New Free Estimate Request — D&J Power Washing"', 'value="New free estimate request from the D&amp;J Power Washing website"'),
    ])
    write(rel, h)
    for rel, cls in (('blog/index.html', ''), ('blog/post.html', '')):
        if not os.path.exists(os.path.join(ROOT, rel)):
            continue  # blog/post.html was removed in Session 2 (posts are prerendered)
        h = read(rel)
        h = h.replace("""<img src="../images/blog/' + escapeHtml(imgName) + '" alt=""",
                      """<img src="../images/blog/' + escapeHtml(imgName) + '" width="1408" height="768" alt=""")
        write(rel, h)


if __name__ == '__main__':
    main()
