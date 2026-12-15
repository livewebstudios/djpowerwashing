"""Session 4: quick checks for town pages while writing them.

Usage (from the repo root):
    python3 scripts/s4_check.py                 # every town page
    python3 scripts/s4_check.py hackensack-nj   # only report these (still compared against all towns)

For each page: audit word count (same words() as _handoff/seo_audit.py, min 900), body words inside
<main>, highest 5-gram Jaccard against any other town page (bar 0.25), em dashes and kill-list phrases
in visible text. Read-only.
"""
import html
import itertools
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KILL = ['learn more', 'click here', 'submit', 'schedule a free consultation', "don't hesitate", 'circle back',
        'hidden gem', 'nestled', 'boasts', 'vibrant', 'tapestry', 'testament', 'elevate', 'seamless']


def words(h):  # identical to the audit's words()
    h = re.sub(r'<script.*?</script>|<style.*?</style>|<nav.*?</nav>|<header.*?</header>|<footer.*?</footer>', '', h, flags=re.S)
    return re.findall(r'[a-z]+', html.unescape(re.sub(r'<[^>]+>', ' ', h)).lower())


def sh(w):
    return set(tuple(w[i:i + 5]) for i in range(len(w) - 5))


def main(only):
    d = os.path.join(ROOT, 'service-areas')
    towns = sorted(f[:-5] for f in os.listdir(d) if f.endswith('.html') and 'county' not in f)
    H = {t: open(os.path.join(d, t + '.html'), encoding='utf-8').read() for t in towns}
    W = {t: words(H[t]) for t in towns}
    S = {t: sh(W[t]) for t in towns}
    best = {t: (0, '') for t in towns}
    for a, b in itertools.combinations(towns, 2):
        j = len(S[a] & S[b]) / max(1, len(S[a] | S[b]))
        if j > best[a][0]: best[a] = (j, b)
        if j > best[b][0]: best[b] = (j, a)
    bad = 0
    for t in towns:
        if only and t not in only:
            continue
        main_ = re.search(r'<main.*?</main>', H[t], re.S).group(0)
        vis = html.unescape(re.sub(r'<[^>]+>', ' ', re.sub(r'<script.*?</script>', '', main_, flags=re.S)))
        body = len(re.findall(r"[A-Za-z0-9'&]+", vis))
        em = vis.count('\u2014')
        kills = [k for k in KILL if re.search(r'\b' + re.escape(k) + r'\b', vis, re.I)]
        flag = []
        if len(W[t]) < 900: flag.append('SHORT')
        if best[t][0] > 0.25: flag.append('OVERLAP')
        if em: flag.append(f'{em} EM DASH')
        if kills: flag.append('KILL ' + ','.join(kills))
        bad += bool(flag)
        print(f'{t:26s} audit_words={len(W[t]):5d} main_words={body:5d} max_overlap={best[t][0]:.3f} vs {best[t][1]:24s} {" ".join(flag)}')
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main(set(sys.argv[1:])))
