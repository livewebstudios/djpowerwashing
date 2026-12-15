"""S2 T6: kill-list and voice scan of visible text on the pages Session 2 touched (plus posts.json).

Flags: em dashes, Jon's banned phrases, AI-tell vocabulary, "While X, Y" openers, and
", marking/reflecting/underscoring/highlighting" tails. Prints hits; exit 1 if any.
"""
import html
import json
import re
import sys
from sitelib import ROOT, pages, read

BANNED = ['learn more', 'click here', 'submit', 'schedule a free consultation', "don't hesitate", 'circle back',
          'seamless', 'comprehensive', 'robust', 'leverage', 'utilize', 'furthermore', 'moreover', 'additionally',
          'cutting-edge', 'best-in-class', 'game-changing', 'delve', 'streamlined', 'synergy']
TAILS = re.compile(r',\s+(marking|reflecting|underscoring|highlighting|showcasing)\b', re.I)
WHILE = re.compile(r'(^|[.!?]\s+)While\b')


def visible(h):
    h = re.sub(r'<script.*?</script>|<style.*?</style>', ' ', h, flags=re.S)
    return html.unescape(re.sub(r'<[^>]+>', ' ', h))


def scan(name, text):
    hits = []
    if '—' in text:
        hits.append(f'{text.count(chr(0x2014))} em dash')
    low = text.lower()
    for b in BANNED:
        n = len(re.findall(r'\b' + re.escape(b) + r'\b', low))
        if n:
            hits.append(f'"{b}" x{n}')
    # "solutions" as business-speak; "cleaning solutions" (the chemistry) is fine.
    biz = re.findall(r'\b(?<!cleaning )(?<!washing )(?<!eco-friendly )(?<!biodegradable )solutions\b', low)
    if biz:
        hits.append(f'"solutions" x{len(biz)}')
    if TAILS.search(text):
        hits.append('participial tail: ' + TAILS.search(text).group(0))
    if WHILE.search(text):
        hits.append('"While X, Y" opener')
    if hits:
        print(f'{name}: ' + '; '.join(hits))
    return len(hits)


bad = 0
targets = sys.argv[1:] or pages()
for rel in targets:
    bad += scan(rel, visible(read(rel)))
for p in json.load(open(f'{ROOT}/_content/posts.json', encoding='utf-8'))['posts']:
    bad += scan('posts.json:' + p['slug'], ' '.join(str(p.get(k, '')) for k in ('title', 'excerpt', 'body', 'seo_title', 'seo_description')))
print('scan hits:', bad)
sys.exit(1 if bad else 0)
