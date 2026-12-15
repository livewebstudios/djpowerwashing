// Renders the 1200x630 share cards in public/images/og/ from scripts/og/card.html.
// Dev-time only. Needs Playwright: `npm i --no-save playwright@1.65` (any version whose
// Chromium build is installed), then from the repo root: node scripts/og/render.cjs
// Render only some cards by naming them: node scripts/og/render.cjs og-christmas-light-installation
// Cards are brand graphics on purpose: no AI or stock photos of work (truth rule).
// When Danielle sends real job photos, add a photo layer to card.html and re-run.
const path = require('path');
const { chromium } = require('playwright');

const ROOT = path.resolve(__dirname, '..', '..');
const TEMPLATE = 'file://' + path.join(__dirname, 'card.html');
const EYEBROW = 'Based in Saddle Brook. Serving all of NJ.';

const CARDS = [
  { file: 'og-default', title: 'Power Washing Across', accent: 'All of New Jersey' },
  { file: 'og-soft-house-wash', title: 'Soft House Wash', accent: 'Across New Jersey' },
  { file: 'og-driveway-patio-cleaning', title: 'Driveway, Patio & Sidewalk Cleaning', accent: 'Across NJ' },
  { file: 'og-deck-paver-cleaning', title: 'Deck & Paver Cleaning', accent: 'Across New Jersey' },
  { file: 'og-gutter-cleaning', title: 'Gutter Cleaning', accent: 'Across New Jersey' },
  { file: 'og-window-cleaning', title: 'Exterior Window Cleaning', accent: 'Across New Jersey' },
  { file: 'og-solar-panel-cleaning', title: 'Solar Panel Cleaning', accent: 'Across New Jersey' },
  { file: 'og-commercial-building-wash', title: 'Commercial Building Wash', accent: 'Across New Jersey' },
  { file: 'og-dryer-vent-cleaning', title: 'Dryer Vent Cleaning', accent: 'Across New Jersey' },
  { file: 'og-awning-cleaning', title: 'Awning Cleaning', accent: 'Across New Jersey' },
  { file: 'og-downspout-jetting', title: 'Perimeter Downspout Jetting', accent: 'Across NJ' },
  // Session 0 (December push). After the season, drop eyebrow and lights and re-render.
  { file: 'og-christmas-light-installation', title: 'Christmas Light Installation', accent: 'Across New Jersey', eyebrow: 'Call for open December dates', lights: true },
  { file: 'og-snow-removal', title: 'Snow Removal', accent: 'Across New Jersey' },
];

(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1200, height: 630 }, deviceScaleFactor: 1 });
  const only = process.argv.slice(2);
  for (const c of CARDS.filter((x) => !only.length || only.includes(x.file))) {
    const q = new URLSearchParams({ title: c.title, accent: c.accent, eyebrow: c.eyebrow || EYEBROW });
    if (c.lights) q.set('lights', '1');
    await page.goto(`${TEMPLATE}?${q}`, { waitUntil: 'networkidle' });
    await page.evaluate(() => document.fonts.ready);
    const out = path.join(ROOT, 'public', 'images', 'og', `${c.file}.jpg`);
    await page.screenshot({ path: out, type: 'jpeg', quality: 82 });
    console.log('wrote', path.relative(ROOT, out));
  }
  await browser.close();
})();
