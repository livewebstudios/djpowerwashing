// S2 T6 (dev time): screenshots and a layout sweep against the local preview server.
//   node scripts/s2_shots.cjs shots  http://localhost:8765  _handoff/session2/screenshots
//   node scripts/s2_shots.cjs sweep  http://localhost:8765
// "shots": full-page PNGs at 390 and 1440 for the pages listed in SHOTS (the fixed header is
// pinned to the top for capture only; Playwright's stitching would otherwise repeat it).
// "sweep": every page in the sitemap at 320, 375, 768, 1024, 1440, 1920: horizontal scroll,
// <img> without width/height, and (phones) tap targets under 44px.
const path = require('path');
const fs = require('fs');
const { chromium, devices } = require('playwright');

const [mode, base, outDir] = process.argv.slice(2);
// SHOTS env var (JSON [[url, name], ...]) overrides the default list (Session 3).
const SHOTS = process.env.SHOTS ? JSON.parse(process.env.SHOTS) : [
  ['service-areas.html', 'hub-map'],
  ['service-areas/monmouth-county-nj.html', 'monmouth-county'],
  ['service-areas/union-beach-nj.html', 'union-beach'],
  ['blog/how-often-power-wash-home-new-jersey.html', 'blog-post'],
];

async function settle(page) {
  await page.evaluate(async () => {
    await document.fonts.ready;
    document.querySelectorAll('.reveal-up, .blog-card').forEach((e) => e.classList.add('in'));
    document.querySelectorAll('canvas').forEach((c) => c.remove());
  });
  await page.waitForTimeout(300);
}

(async () => {
  const browser = await chromium.launch();
  if (mode === 'shots') {
    fs.mkdirSync(outDir, { recursive: true });
    for (const w of [390, 1440]) {
      const ctx = await browser.newContext(w < 768
        ? { ...devices['iPhone 13'], viewport: { width: w, height: 844 } }
        : { viewport: { width: w, height: 900 } });
      const page = await ctx.newPage();
      for (const [url, name] of SHOTS) {
        await page.goto(`${base}/${url}`, { waitUntil: 'networkidle' });
        await settle(page);
        await page.addStyleTag({ content: '.site-header{position:absolute!important}' });
        const file = path.join(outDir, `${name}-${w}.png`);
        await page.screenshot({ path: file, fullPage: true });
        console.log('wrote', file);
      }
      await ctx.close();
    }
  } else {
    const sm = await (await fetch(`${base}/sitemap.xml`)).text();
    const urls = [...sm.matchAll(/<loc>https:\/\/djpowerwashing\.net\/([^<]*)<\/loc>/g)].map((m) => m[1]);
    let problems = 0;
    for (const w of [320, 375, 768, 1024, 1440, 1920]) {
      const phone = w < 768;
      const ctx = await browser.newContext(phone
        ? { viewport: { width: w, height: 800 }, isMobile: true, hasTouch: true }
        : { viewport: { width: w, height: 900 } });
      const page = await ctx.newPage();
      for (const u of urls) {
        await page.goto(`${base}/${u || 'index.html'}`, { waitUntil: 'load' });
        const r = await page.evaluate((phone) => {
          const out = [];
          const docW = document.documentElement.scrollWidth;
          if (docW > innerWidth + 1) {
            const wide = [...document.querySelectorAll('body *')].filter((e) => {
              const b = e.getBoundingClientRect();
              return b.right > innerWidth + 1 && getComputedStyle(e).position !== 'fixed' && !e.closest('.mobile-drawer, .nav-dropdown');
            }).slice(0, 3).map((e) => e.tagName + '.' + [...e.classList].join('.'));
            out.push(`horizontal scroll ${docW}px: ${wide.join(', ')}`);
          }
          const noWH = [...document.images].filter((i) => !i.getAttribute('width') || !i.getAttribute('height')).length;
          if (noWH) out.push(`${noWH} img without width/height`);
          if (phone) {
            const small = [...document.querySelectorAll('main a, main button, footer a')].filter((a) => {
              const b = a.getBoundingClientRect();
              if (!b.width || !b.height || a.closest('p, li p, .answer, .post-body p, .post-body li')) return false;
              if (a.matches('.hp-field')) return false;
              return b.height < 44 && getComputedStyle(a).display !== 'inline';
            }).map((a) => `${a.tagName}.${[...a.classList].join('.')}"${a.textContent.trim().slice(0, 24)}"${Math.round(a.getBoundingClientRect().height)}`);
            if (small.length) out.push(`tap targets <44px: ${small.slice(0, 4).join(' | ')}${small.length > 4 ? ` (+${small.length - 4})` : ''}`);
          }
          return out;
        }, phone);
        if (r.length) { problems += r.length; console.log(`${w}px ${u || '/'}: ${r.join(' ; ')}`); }
      }
      await ctx.close();
    }
    console.log('sweep problems:', problems);
  }
  await browser.close();
})();
