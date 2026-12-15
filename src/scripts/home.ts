// Home (Session 2): quote bar sync, the docking quote bar (desktop), the bottom Call / Free Estimate
// bar (phones), and the scroll motion. Bundled by Astro as one module; GSAP and ScrollTrigger load
// after first paint and only when the visitor allows motion.
//
// Motion is opt-in twice: the inline head script adds html.mo only when prefers-reduced-motion is
// not "reduce" (and drops it again after 4s if this file never runs), and every reveal below is a
// no-op without it. Reduced motion: no parallax, drifting circles, drawn lines, count-up or docking
// animation; everything is visible and laid out (home.css).

const html = document.documentElement;
const motion = html.classList.contains('mo');
(window as unknown as { __hbMotion: boolean }).__hbMotion = true;

const $ = <T extends Element = HTMLElement>(s: string, root: ParentNode = document) => root.querySelector<T>(s);
const $$ = <T extends Element = HTMLElement>(s: string, root: ParentNode = document) => Array.from(root.querySelectorAll<T>(s));

/* ---------- Quote bar: the docked copy mirrors the main bar ---------- */
$$<HTMLSelectElement>('select[data-sync]').forEach((sel) => {
  sel.addEventListener('change', () => {
    $$<HTMLSelectElement>(`select[data-sync="${sel.dataset.sync}"]`).forEach((o) => { if (o !== sel) o.value = sel.value; });
  });
});

/* ---------- Docking bar (desktop) and bottom bar (phones) ---------- */
const bar = $('#quote-bar');
const hero = $('[data-hero]');
const cta = $('#cta-band');
const foot = $('.site-footer');
const dock = $('#quote-dock');
const mbar = $('#mobile-bar');
const sheet = $('#call-sheet');
const callBtn = $<HTMLButtonElement>('.mb-call');
const wide = window.matchMedia('(min-width: 1024px)');

let barGone = false, heroGone = false, ctaOn = false, footOn = false;
function setShown(el: HTMLElement | null, on: boolean) {
  if (!el || el.classList.contains('is-on') === on) return;
  el.classList.toggle('is-on', on);
  el.setAttribute('aria-hidden', String(!on));
  el.querySelectorAll<HTMLElement>('select, button, a').forEach((c) => { if (on) c.removeAttribute('tabindex'); else c.setAttribute('tabindex', '-1'); });
  if (!on && el === mbar) closeSheet();
}
function update() {
  const quiet = ctaOn || footOn;
  setShown(dock, wide.matches && barGone && !quiet);
  setShown(mbar, !wide.matches && heroGone && !quiet);
}
if ('IntersectionObserver' in window) {
  const above = (e: IntersectionObserverEntry) => !e.isIntersecting && e.boundingClientRect.top < 0;
  const io = new IntersectionObserver((entries) => {
    for (const e of entries) {
      if (e.target === bar) barGone = above(e);
      else if (e.target === hero) heroGone = above(e);
      else if (e.target === cta) ctaOn = e.isIntersecting;
      else if (e.target === foot) footOn = e.isIntersecting;
    }
    update();
  });
  [bar, hero, cta, foot].forEach((el) => el && io.observe(el));
  wide.addEventListener('change', update);
}

function closeSheet() {
  if (!sheet || sheet.hidden) return;
  sheet.hidden = true;
  callBtn?.setAttribute('aria-expanded', 'false');
}
callBtn?.addEventListener('click', () => {
  if (!sheet) return;
  const open = sheet.hidden;
  sheet.hidden = !open;
  callBtn.setAttribute('aria-expanded', String(open));
  if (open) sheet.querySelector<HTMLElement>('a')?.focus();
});
document.addEventListener('keydown', (e) => { if (e.key === 'Escape' && sheet && !sheet.hidden) { closeSheet(); callBtn?.focus(); } });
document.addEventListener('click', (e) => { if (sheet && !sheet.hidden && !mbar?.contains(e.target as Node)) closeSheet(); });

/* ---------- Motion ---------- */
type GSAP = typeof import('gsap').gsap;

function countUp(gsap: GSAP, el: HTMLElement) {
  const n = el.querySelector<HTMLElement>('.n');
  if (!n) return;
  const to = Number(el.dataset.count), dec = Number(el.dataset.dec || 0);
  const final = n.textContent;
  const o = { v: 0 };
  n.textContent = (0).toFixed(dec);
  gsap.to(o, {
    v: to, duration: to > 50 ? 1.8 : 1.3, ease: 'power2.out',
    onUpdate: () => { n.textContent = o.v.toFixed(dec); },
    onComplete: () => { n.textContent = final; },
  });
}

async function startMotion() {
  const [{ gsap }, { ScrollTrigger }] = await Promise.all([import('gsap'), import('gsap/ScrollTrigger')]);
  gsap.registerPlugin(ScrollTrigger);

  // Reveal helper. Elements already scrolled past (a jump: anchor link, reload mid-page) appear at
  // once; only the ones on screen animate, and their stagger is capped so nothing waits long.
  const FINAL = { autoAlpha: 1, y: 0, scale: 1 };
  const reveal = (els: Element[], vars: Record<string, unknown>, each: number) => {
    const passed = els.filter((e) => e.getBoundingClientRect().bottom < 0);
    if (passed.length) gsap.set(passed, FINAL);
    const live = els.filter((e) => !passed.includes(e));
    if (live.length) gsap.to(live, { ...FINAL, ...vars, stagger: Math.min(each, 0.6 / live.length) });
  };
  const play = (tl: gsap.core.Timeline, trigger: Element, start: string) => ScrollTrigger.create({
    trigger, start, once: true,
    onEnter: () => (trigger.getBoundingClientRect().bottom < 0 ? tl.progress(1) : tl.play()),
  });

  // Rises: section heads, paragraphs, buttons, cards (one after another inside each batch)
  ScrollTrigger.batch('[data-rise]', { start: 'top 88%', once: true, onEnter: (els) => reveal(els, { duration: 0.8, ease: 'power3.out' }, 0.08) });
  // Trust tiles pop in one after another
  ScrollTrigger.batch('[data-pop]', { start: 'top 95%', once: true, onEnter: (els) => reveal(els, { duration: 0.6, ease: 'back.out(1.4)' }, 0.12) });
  // Service cards rise in by row
  ScrollTrigger.batch('[data-card]', { start: 'top 90%', once: true, onEnter: (els) => reveal(els, { duration: 0.8, ease: 'power3.out' }, 0.1) });
  // Why: the checks tick in one at a time
  const ticks = $$('[data-tick]');
  const checks = $('.why-checks');
  if (ticks.length && checks) {
    const tl = gsap.timeline({ paused: true });
    ticks.forEach((li, i) => {
      tl.to(li, { autoAlpha: 1, y: 0, duration: 0.55, ease: 'power3.out' }, i * 0.22)
        .fromTo(li.querySelector('.ck'), { scale: 0 }, { scale: 1, duration: 0.45, ease: 'back.out(2.2)' }, i * 0.22 + 0.12);
    });
    play(tl, checks, 'top 82%');
  }
  // Why: the photo card moves a little slower than the text
  const drift = $('[data-drift]');
  if (drift) gsap.fromTo(drift, { yPercent: 6 }, { yPercent: -6, ease: 'none', scrollTrigger: { trigger: '.hb-why', start: 'top bottom', end: 'bottom top', scrub: true } });
  // Stats count up once
  $$('[data-count]').forEach((el) => ScrollTrigger.create({ trigger: el, start: 'top 90%', once: true, onEnter: () => countUp(gsap, el) }));
  // How It Works: the dashed line draws across (down, on phones) as the three cards appear
  const how = $('.how-wrap');
  if (how) {
    const tl = gsap.timeline({ paused: true });
    tl.to('.how-line', { '--draw': 1, duration: 1.4, ease: 'power2.inOut' }, 0.15)
      .to('[data-step]', { autoAlpha: 1, y: 0, duration: 0.7, ease: 'power3.out', stagger: 0.35 }, 0);
    play(tl, how, 'top 80%');
  }
  // Service areas: region tiles fade up in order
  ScrollTrigger.batch('[data-tile]', {
    start: 'top 92%', once: true,
    onEnter: (els) => reveal(els, { duration: 0.6, ease: 'power3.out' }, 0.12),
  });
  // Reviews: stars fill left to right
  $$('.rev .stars').forEach((s, i) => ScrollTrigger.create({
    trigger: s, start: 'top 90%', once: true,
    onEnter: () => gsap.fromTo(s, { '--fill': '0%' }, { '--fill': '100%', duration: 1.1, delay: i * 0.18, ease: 'power1.inOut' }),
  }));
  // Hero photo drifts inside its frame as you scroll (about 8% travel)
  const photo = $('.hero-photo img');
  if (photo && hero) gsap.fromTo(photo, { yPercent: 0 }, { yPercent: 8, ease: 'none', scrollTrigger: { trigger: hero, start: 'top top', end: 'bottom top', scrub: true } });
  // Pale teal circles behind the page move at their own speed
  $$('.hb-orbs .orb').forEach((o, i) => gsap.to(o, { y: [-260, -420, -180][i] ?? -200, ease: 'none', scrollTrigger: { trigger: document.body, start: 'top top', end: 'bottom bottom', scrub: 1 } }));

  // Positions are measured now; measure again once late images and fonts have settled.
  if (document.readyState === 'complete') ScrollTrigger.refresh();
  else window.addEventListener('load', () => ScrollTrigger.refresh(), { once: true });
}

if (motion) {
  html.classList.add('mo-ready');
  const go = () => startMotion().catch(() => html.classList.remove('mo'));
  // After first paint: the next frame after the module runs, or once the page is idle.
  if ('requestIdleCallback' in window) (window as Window & typeof globalThis).requestIdleCallback(go, { timeout: 600 });
  else requestAnimationFrame(() => setTimeout(go, 0));
}
