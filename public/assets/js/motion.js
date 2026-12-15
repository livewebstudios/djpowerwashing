/* D&J Power Washing: motion.js (media and motion pass). Built by Live Web Studios.
   Vanilla, no dependencies. Replaces inner.js. Three jobs:
     observeSurface()  [data-surface] rises once; children of [data-surface-group] rise by row
     drawOnce()        [data-draw] lines draw once
     chapterRail()     county and town pages: the sticky chapter rail, built from the H2s
   Both one-shot patterns use window.LWS.observe (main.js), which adds .in on entry. Start states
   live in CSS under html.mo only, so without this file, with reduced motion or with JavaScript off
   everything is already in its final state. drift and the progress lines are pure CSS. */
(function () {
  'use strict';
  window.__mo = true;   // the head script keeps html.mo only if this file ran
  var doc = document.documentElement;
  var each = function (sel, fn, root) { Array.prototype.forEach.call((root || document).querySelectorAll(sel), fn); };
  var observe = (window.LWS && window.LWS.observe) || function (el) { el.classList.add('in'); };
  // Anything already scrolled past (a reload mid-page, an anchor jump) is shown at once, unanimated.
  function show(el) {
    var r = el.getBoundingClientRect();
    if (r.bottom < 0) { el.classList.add('in', 'mo-now'); return; }
    observe(el);
  }

  function observeSurface() {
    each('[data-surface-group]', function (g) {
      // Stagger by row: an item's delay is its place in its row (same top edge), capped at 6.
      var top = null, i = 0;
      each(':scope > *', function (el) {
        var t = Math.round(el.getBoundingClientRect().top);
        if (top === null || Math.abs(t - top) > 8) { top = t; i = 0; }
        el.style.setProperty('--i', String(Math.min(i++, 5)));
        el.setAttribute('data-surface', '');
      }, g);
    });
    each('[data-surface]', show);
  }

  function drawOnce() {
    each('[data-draw]', function (p) {
      if (!p.hasAttribute('pathLength')) p.setAttribute('pathLength', '1');
      show(p);
    });
  }

  function chapterRail() {
    var rail = document.querySelector('.chapter-rail');
    if (!rail) return;
    var heads = Array.prototype.filter.call(document.querySelectorAll('main h2[id]'), function (h) {
      return !h.closest('.cta-banner') && !h.closest('.chapter-rail');
    });
    if (heads.length < 3) return;
    var list = rail.querySelector('.rail-chips');
    var links = heads.map(function (h) {
      var li = document.createElement('li');
      var a = document.createElement('a');
      a.href = '#' + h.id;
      a.className = 'rail-chip';
      a.textContent = h.textContent.replace(/\s+/g, ' ').trim();
      li.appendChild(a);
      list.appendChild(li);
      return a;
    });
    var est = document.querySelector('main .aside-card .btn-primary');
    if (est) {
      var b = document.createElement('a');
      b.className = 'rail-cta';
      b.href = est.getAttribute('href');
      b.textContent = 'Free Estimate';
      rail.querySelector('.rail-inner').appendChild(b);
    }
    rail.hidden = false;
    doc.classList.add('has-rail');
    doc.style.setProperty('--rail-h', rail.offsetHeight + 'px');

    var dock = rail.parentNode, hero = document.querySelector('main .page-hero');
    var current = null, queued = false;
    function update() {
      queued = false;
      // The rail shows once the hero has scrolled up under the header (instantly: no animation).
      var head = document.querySelector('.site-header');
      var on = !hero || hero.getBoundingClientRect().bottom < (head ? head.getBoundingClientRect().bottom : 0) + 8;
      dock.classList.toggle('rail-on', on);
      // The current chapter: the last heading above the upper third of the screen.
      var line = window.innerHeight * 0.33, pick = 0;
      heads.forEach(function (h, i) { if (h.getBoundingClientRect().top <= line) pick = i; });
      if (current === pick) return;
      if (current !== null) links[current].removeAttribute('aria-current');
      current = pick;
      var a = links[pick];
      a.setAttribute('aria-current', 'true');
      // Keep the current chip in view inside the rail (phones scroll it sideways). Never scrolls the page.
      var box = list.getBoundingClientRect(), r = a.getBoundingClientRect();
      if (r.left < box.left || r.right > box.right) list.scrollLeft += r.left - box.left - 24;
    }
    window.addEventListener('scroll', function () {
      if (!queued) { queued = true; requestAnimationFrame(update); }
    }, { passive: true });
    window.addEventListener('resize', function () { doc.style.setProperty('--rail-h', rail.offsetHeight + 'px'); }, { passive: true });
    update();
  }

  chapterRail();      // first: the rail changes the layout above the chapters
  observeSurface();
  drawOnce();
})();
