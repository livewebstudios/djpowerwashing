"""Session 1 QA, /polish pass: consistent literal CTA labels. Safe to re-run.
- "Schedule Your Free Estimate" (too close to the banned "Schedule a free consultation")
  becomes "Get a Free Estimate", matching the aside buttons.
- Every card's "more" label follows one pattern: "See <thing> →".
  Service cards use the service name in lower case; area cards keep place names as written.
"""
import html
import re
from sitelib import pages, read, write


def label_for(block):
    h3 = re.search(r'<h3[^>]*>(.*?)</h3>', block, re.S)
    if not h3:
        return None
    inner = re.sub(r'<span\b[^>]*>.*?</span>', '', h3.group(1), flags=re.S)  # drop "★ HQ" badges
    name = html.unescape(re.sub(r'<[^>]+>', '', inner)).strip()
    if 'area-card' in block[:200]:
        name = re.sub(r',\s*NJ$', '', name)
        return f'See {name} →'
    return f'See {name.lower().replace("christmas", "Christmas")} →'


def relabel(h):
    def card(m):
        block = m.group(0)
        more = re.search(r'<span class="more"[^>]*>(.*?)</span>', block, re.S)
        lab = label_for(block)
        if not more or not lab:
            return block
        return block[:more.start(1)] + html.escape(lab, quote=False) + block[more.end(1):]
    return re.sub(r'<a\b[^>]*class="(?:service-card|area-card)[^"]*"[^>]*>.*?</a>', card, h, flags=re.S)


for rel in pages():
    h = orig = read(rel)
    h = h.replace('Schedule Your Free Estimate', 'Get a Free Estimate')
    h = relabel(h)
    if h != orig:
        write(rel, h)
        print('polished', rel)
