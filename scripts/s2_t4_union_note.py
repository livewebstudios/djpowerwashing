"""S2 T4: tell Union County visitors (and Google) that Union Beach is in Monmouth County.

"power washing union beach nj" was landing on the Union County page. Adds one short
paragraph to that page's towns section, linking the Union Beach and Monmouth County pages.
Adds, never removes (rule 8). Safe to re-run.
"""
from sitelib import read, write, replace_all

REL = 'service-areas/union-county-nj.html'
ANCHOR = ('Fanwood, Clark, Garwood, and the surrounding Union County, NJ communities.</p>\n')
NOTE = ('        <p class="area-note">Looking for Union Beach? It sounds like it belongs here, but Union Beach is a '
        'Bayshore borough on Raritan Bay in <a href="monmouth-county-nj.html">Monmouth County</a>, covered by our '
        'Shore crew at (732) 766-6975. See <a href="union-beach-nj.html">power washing in Union Beach, NJ</a>.</p>\n')

h = read(REL)
h = replace_all(h, REL, [(ANCHOR, ANCHOR + NOTE)])
write(REL, h)
print('Union Beach note in place on', REL)
