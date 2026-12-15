"""Session 1 QA, UI/UX Pro Max follow-ups. Safe to re-run.
- "Skip to main content" link on every page (keyboard users skip the mega menus).
- <main id="main"> as its target.
"""
import re
from sitelib import pages, read, write

for rel in pages():
    h = orig = read(rel)
    if 'class="skip-link"' not in h:
        h = re.sub(r'(<body[^>]*>)', r'\1\n<a class="skip-link" href="#main">Skip to main content</a>', h, count=1)
    if not re.search(r'<main\b[^>]*\bid=', h):
        h = re.sub(r'<main\b', '<main id="main"', h, count=1)
    if h != orig:
        write(rel, h)
print('done')
