/* =====================================================================
   D&J POWER WASHING — main.js
   Season bar, sticky header, mobile drawer, active state, reveal-on-scroll,
   form (with ?service= prefill), GA4 events (generate_lead, click_call, click_email)
   ===================================================================== */
(function () {
  'use strict';

  const header  = document.querySelector('.site-header');
  const toggle  = document.querySelector('.mobile-toggle');
  const drawer  = document.querySelector('.mobile-drawer');
  const navLinks = document.querySelectorAll('.nav-link, .nav-dropdown a, .mobile-drawer a');

  /* ---------- Season (Christmas lights): bar, Home band, Booking Now pill ----------
     Every element with data-until="YYYY-MM-DD" hides itself after that day (local time).
     The inline guard after the bar already did this before first paint; this covers any
     element with its own date. The bar scrolls away with the page (the header slides up
     over it) and its close button keeps it closed for the rest of the browser session. */
  const seasonBar = document.getElementById('season-bar');
  (function () {
    const d = new Date();
    const today = d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0');
    document.querySelectorAll('[data-until]').forEach(function (el) {
      if (today > el.getAttribute('data-until')) el.hidden = true;
    });
    if (!seasonBar || seasonBar.hidden) return;
    document.body.classList.add('sb-js');
    const close = seasonBar.querySelector('.sb-close');
    if (close) close.addEventListener('click', function () {
      seasonBar.hidden = true;
      document.body.classList.remove('sb-js', 'bar-passed');
      try { sessionStorage.setItem('dj-season-bar', seasonBar.getAttribute('data-until')); } catch (e) { /* private mode */ }
      const next = document.querySelector('.site-header .site-logo');
      if (next) next.focus();
    });
  })();

  /* ---------- Sticky header ---------- */
  let lastScroll = 0;
  function onScroll() {
    const y = window.scrollY || window.pageYOffset;
    if (header) header.classList.toggle('scrolled', y > 60);
    if (seasonBar && !seasonBar.hidden) document.body.classList.toggle('bar-passed', y > 4);
    lastScroll = y;
  }
  window.addEventListener('scroll', onScroll, { passive: true });
  onScroll();

  /* ---------- Mobile drawer ---------- */
  function setDrawer(open) {
    if (!toggle || !drawer) return;
    toggle.classList.toggle('open', open);
    drawer.classList.toggle('open', open);
    toggle.setAttribute('aria-expanded', String(open));
    document.body.style.overflow = open ? 'hidden' : '';
  }
  if (toggle && drawer) {
    toggle.addEventListener('click', function () {
      setDrawer(!drawer.classList.contains('open'));
    });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape') setDrawer(false);
    });
    drawer.addEventListener('click', function (e) {
      if (e.target.tagName === 'A') setDrawer(false);
    });
  }

  /* ---------- Desktop dropdowns (disclosure buttons) ----------
     Hover opens a menu with CSS. The caret button next to each link opens it for keyboard
     and touch users; aria-expanded tracks both. Escape or leaving the menu closes it. */
  const navItems = document.querySelectorAll('.nav-item.has-dropdown');
  function setMenu(item, open) {
    const btn = item.querySelector('.nav-caret');
    item.classList.toggle('open', open);
    if (btn) btn.setAttribute('aria-expanded', String(open));
  }
  navItems.forEach(function (item) {
    const btn = item.querySelector('.nav-caret');
    if (!btn) return;
    btn.addEventListener('click', function () {
      const open = !item.classList.contains('open');
      navItems.forEach(function (other) { if (other !== item) setMenu(other, false); });
      setMenu(item, open);
    });
    item.addEventListener('mouseenter', function () { btn.setAttribute('aria-expanded', 'true'); });
    item.addEventListener('mouseleave', function () {
      if (!item.classList.contains('open')) btn.setAttribute('aria-expanded', 'false');
    });
    item.addEventListener('focusout', function (e) {
      if (!item.contains(e.relatedTarget)) setMenu(item, false);
    });
    item.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && item.classList.contains('open')) {
        setMenu(item, false);
        btn.focus();
      }
    });
  });
  document.addEventListener('click', function (e) {
    navItems.forEach(function (item) { if (!item.contains(e.target)) setMenu(item, false); });
  });

  /* ---------- Mobile menu: service-area accordion ---------- */
  document.querySelectorAll('.mobile-drawer .acc-btn').forEach(function (btn) {
    const panel = document.getElementById(btn.getAttribute('aria-controls'));
    if (!panel) return;
    btn.addEventListener('click', function () {
      const open = btn.getAttribute('aria-expanded') !== 'true';
      btn.setAttribute('aria-expanded', String(open));
      panel.hidden = !open;
    });
  });

  /* ---------- Active page highlight ---------- */
  const path = window.location.pathname.replace(/\/index\.html?$/, '/');
  navLinks.forEach(function (a) {
    const href = a.getAttribute('href');
    if (!href || href === '#' || href.startsWith('http') || href.startsWith('tel:') || href.startsWith('mailto:')) return;
    const linkPath = new URL(href, window.location.href).pathname.replace(/\/index\.html?$/, '/');
    if (linkPath === path) a.classList.add('active');
  });

  /* ---------- Reveal-on-scroll ---------- */
  // window.LWS.observe(el) is the one entry point for reveals, including content
  // inserted later by JS (blog cards, blog post). Reduced motion: show at once.
  const reduceMotion = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const io = (!reduceMotion && 'IntersectionObserver' in window)
    ? new IntersectionObserver(function (entries) {
        entries.forEach(function (entry) {
          if (entry.isIntersecting) {
            entry.target.classList.add('in');
            io.unobserve(entry.target);
          }
        });
      }, { rootMargin: '0px 0px -80px 0px', threshold: 0.05 })
    : null;
  window.LWS = window.LWS || {};
  window.LWS.observe = function (el) {
    if (!el) return;
    if (io) io.observe(el); else el.classList.add('in');
  };
  document.querySelectorAll('.reveal-up, .blog-card').forEach(window.LWS.observe);

  /* ---------- Smooth scroll for #anchors ---------- */
  document.querySelectorAll('a[href^="#"]').forEach(function (a) {
    a.addEventListener('click', function (e) {
      const id = this.getAttribute('href');
      if (id.length < 2) return;
      const target = document.querySelector(id);
      if (!target) return;
      e.preventDefault();
      const offset = (header ? header.offsetHeight : 90) + 16; // clear the fixed header
      const top = target.getBoundingClientRect().top + window.scrollY - offset;
      window.scrollTo({ top: top, behavior: reduceMotion ? 'auto' : 'smooth' });
    });
  });

  /* ---------- GA4 events ---------- */
  function track(name, params) {
    if (typeof window.gtag === 'function') window.gtag('event', name, params || {});
  }
  // One delegated listener covers every tel: and mailto: link, including ones added later.
  document.addEventListener('click', function (e) {
    const a = e.target.closest ? e.target.closest('a[href^="tel:"], a[href^="mailto:"]') : null;
    if (!a) return;
    const href = a.getAttribute('href');
    if (href.indexOf('tel:') === 0) {
      const zone = a.closest('[data-link-location]'); // season_bar, season_band, season_callout
      track('click_call', { phone_number: href.slice(4), link_location: zone ? zone.getAttribute('data-link-location') : (a.closest('footer') ? 'footer' : (a.closest('header, .mobile-drawer') ? 'header' : 'body')) });
    } else {
      track('click_email', { email_address: href.slice(7).split('?')[0] });
    }
  });

  /* ---------- Formspree forms (any form posting to formspree.io) ---------- */
  document.querySelectorAll('form[action*="formspree.io"]').forEach(function (form) {
    const msgEl = form.querySelector('.form-msg');
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      if (!form.reportValidity()) return;

      const submitBtn = form.querySelector('button[type="submit"]');
      const original = submitBtn.innerHTML;
      submitBtn.disabled = true;
      submitBtn.innerHTML = 'Sending...';

      const data = new FormData(form);
      const service = String(data.get('service') || '');
      fetch(form.action, {
        method: 'POST',
        headers: { 'Accept': 'application/json' },
        body: data
      })
      .then(function (r) {
        if (r.ok) {
          track('generate_lead', { form_id: form.getAttribute('id') || form.className || 'formspree', page_path: window.location.pathname, service: service });
          form.reset();
          if (msgEl) {
            msgEl.className = 'form-msg success';
            msgEl.textContent = "Thanks! John or Danielle will be in touch within 24 hours.";
          }
          submitBtn.innerHTML = '✓ Sent';
          setTimeout(function () { submitBtn.innerHTML = original; submitBtn.disabled = false; }, 3500);
        } else {
          throw new Error('Server error');
        }
      })
      .catch(function () {
        if (msgEl) {
          msgEl.className = 'form-msg error';
          msgEl.textContent = 'Something went wrong. Please call us at (201) 917-8510 or (732) 766-6975.';
        }
        submitBtn.innerHTML = original;
        submitBtn.disabled = false;
      });
    });
  });

  /* ---------- Contact: ?service=christmas preselects the service and scrolls to the form ----------
     Matches the start of an option's slug, so ?service=christmas, ?service=snow-removal
     and ?service=gutter all work. Unknown values are ignored. */
  (function () {
    const sel = document.querySelector('form[action*="formspree.io"] select[name="service"]');
    if (!sel) return;
    let want = '';
    try { want = new URLSearchParams(window.location.search).get('service') || ''; } catch (e) { return; }
    const slug = function (s) { return String(s).toLowerCase().replace(/&/g, ' and ').replace(/[^a-z0-9]+/g, '-').replace(/^-+|-+$/g, ''); };
    const key = slug(want);
    if (!key) return;
    const opt = Array.prototype.find.call(sel.options, function (o) { return o.value && slug(o.value).indexOf(key) === 0; });
    if (!opt) return;
    sel.value = opt.value;
    const form = sel.form;
    let landed = -1;
    function go() {
      const offset = (header ? header.offsetHeight : 90) + 16;
      landed = Math.max(0, Math.round(form.getBoundingClientRect().top + window.scrollY - offset));
      window.scrollTo({ top: landed, behavior: 'auto' });
    }
    go();
    // Fonts and images can move the form after the first jump; land again unless the visitor scrolled.
    window.addEventListener('load', function () {
      if (Math.abs((window.scrollY || 0) - landed) < 4) go();
    }, { once: true });
  })();

  /* ---------- Year stamp ---------- */
  const yr = document.querySelector('[data-year]');
  if (yr) yr.textContent = new Date().getFullYear();

})();
