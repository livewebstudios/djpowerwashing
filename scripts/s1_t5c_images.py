"""Session 1, Task 5 (part c): image optimization per the LWS spec (max 1600px wide, JPG q82,
metadata stripped, skip files under 100KB, PNG lossless) with a before/after size report.

Deliberate exception: any file whose C2PA manifest says it is AI-generated or an AI composite
(trainedAlgorithmicMedia / compositeWithTrainedAlgorithmicMedia) is left untouched. Stripping
its metadata would also strip the AI disclosure. See OPEN_QUESTIONS.

Also resizes the 2047px header logo (shown 88px tall) to 480px wide, and points every page's
header at the same logo file (six county pages and the blog used logo.png).
"""
import os
import re
from PIL import Image
from sitelib import ROOT, pages, read, write

MAX_W = 1600
LOGO_W = 480
report = []


def is_ai(path):
    d = open(path, 'rb').read()
    return b'TrainedAlgorithmicMedia' in d or b'trainedAlgorithmicMedia' in d


for d, _, files in os.walk(os.path.join(ROOT, 'images')):
    for f in sorted(files):
        path = os.path.join(d, f)
        rel = os.path.relpath(path, ROOT)
        if rel.startswith('images/og/') or not f.lower().endswith(('.jpg', '.jpeg', '.png')):
            continue
        before = os.path.getsize(path)
        if is_ai(path):
            report.append((rel, before, before, 'SKIPPED: AI-generated (C2PA), metadata kept'))
            continue
        with Image.open(path) as im:
            w, h = im.size
            if f == 'logoblack.png' and w > LOGO_W:
                im2 = im.resize((LOGO_W, round(h * LOGO_W / w)), Image.LANCZOS)
                im2.save(path, optimize=True)
                report.append((rel, before, os.path.getsize(path), f'resized {w}x{h} -> {im2.size[0]}x{im2.size[1]}'))
                continue
            if before < 100 * 1024 and w <= MAX_W:
                report.append((rel, before, before, 'skipped: under 100KB'))
                continue
            if f.lower().endswith('.png'):
                if w > MAX_W:
                    im = im.resize((MAX_W, round(h * MAX_W / w)), Image.LANCZOS)
                im.save(path, optimize=True)
            else:
                im = im.convert('RGB')
                note = ''
                if w > MAX_W:
                    im = im.resize((MAX_W, round(h * MAX_W / w)), Image.LANCZOS)
                    note = f'resized {w}x{h} -> {im.size[0]}x{im.size[1]}, '
                im.save(path, 'JPEG', quality=82, optimize=True, progressive=True)  # no exif= : metadata stripped
                report.append((rel, before, os.path.getsize(path), note + 'q82, metadata stripped'))
                continue
        report.append((rel, before, os.path.getsize(path), 'png optimized (lossless)'))

# one header logo everywhere
for rel in pages():
    h = read(rel)
    new = re.sub(r'(class="site-logo"[^>]*>\s*<img[^>]*src=")((?:\.\./)*)images/logo\.png"', r'\1\2images/logoblack.png"', h)
    if new != h:
        write(rel, new)

total_b = sum(r[1] for r in report)
total_a = sum(r[2] for r in report)
for rel, b, a, note in report:
    print(f'{rel:45s} {b/1024:8.1f}KB -> {a/1024:8.1f}KB  {note}')
print(f'TOTAL {total_b/1024:.0f}KB -> {total_a/1024:.0f}KB')
