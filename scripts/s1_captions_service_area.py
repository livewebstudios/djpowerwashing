"""Session 1 follow-up (Jon, 2026-12-15): put the town names back on the photo captions as
service-area captions ("Serving Lodi, NJ") instead of claims about where each photo was taken.

The towns are taken from the pre-session version of each page (commit e3b9cf1), photo by photo,
so every page carries exactly the same town names it had before Session 1 (SEO-neutral).
Alt text stays descriptive with no towns. Safe to re-run.
"""
import re
import subprocess
from sitelib import ROOT, read, write

BASE = 'e3b9cf1'


def old(rel):
    return subprocess.run(['git', 'show', f'{BASE}:{rel}'], cwd=ROOT, capture_output=True, text=True, check=True).stdout


def gallery():
    rel = 'gallery.html'
    towns = [re.search(r' · ([^·<]+), NJ</figcaption>', c).group(1)
             for c in re.findall(r'<figcaption>[^<]*</figcaption>', old(rel))]
    h = read(rel)
    caps = re.findall(r'<figcaption>(.*?)</figcaption>', h)
    assert len(caps) == len(towns) == 29, (len(caps), len(towns))
    it = iter(towns)

    def cap(m):
        town = next(it)
        base = re.sub(r'\s*(?:· )?(?:<span class="cap-area">)?Serving [^<]*(?:</span>)?$', '', m.group(1)).strip()
        # town on its own short line so phone captions don't wrap over the photo
        return f'<figcaption>{base} <span class="cap-area">Serving {town}, NJ</span></figcaption>'
    write(rel, re.sub(r'<figcaption>(.*?)</figcaption>', cap, h))


def before_after():
    rel = 'beforeafter.html'  # renamed from BeforeAfter.html in Session 2; the old commit has the old name
    towns = re.findall(r'<span class="loc-tag">📍 ([^<]+)</span>', old('BeforeAfter.html'))
    assert len(towns) == 5, towns
    h = read(rel)
    h = re.sub(r'\n[ \t]*<span class="loc-tag">[^<]*</span>', '', h)  # idempotent
    it = iter(towns)
    h, n = re.subn(r'(<div class="ba-head">\s*<span class="svc-badge">[^<]*</span>)',
                   lambda m: m.group(1) + f'\n          <span class="loc-tag">Serving {next(it)}</span>', h)
    assert n == 5, n
    write(rel, h)


def home():
    rel = 'index.html'
    h = read(rel)
    h = re.sub(r'<div class="where">Soft House Wash(?: · Serving [^<]*)?</div>',
               '<div class="where">Soft House Wash · Serving Saddle Brook, NJ</div>', h)
    h = re.sub(r'<p>(?:Serving Saddle Brook, NJ · )?Soft chemical pre-treatment plus surface clean</p>',
               '<p>Serving Saddle Brook, NJ · Soft chemical pre-treatment plus surface clean</p>', h)
    h = re.sub(r'<p>(?:Serving Rochelle Park, NJ · )?Soft wash plus brightener treatment</p>',
               '<p>Serving Rochelle Park, NJ · Soft wash plus brightener treatment</p>', h)
    write(rel, h)


if __name__ == '__main__':
    gallery()
    before_after()
    home()
    print('captions restored as service-area captions')
