/* D&J Power Washing: inner pages (Session 3). Built by Live Web Studios.
   The county and town jump list: fills the empty <nav class="jump-list"> in the aside column with
   one chip per H2 in <main> (the H2s carry ids from the build), and marks the section in view.
   Without JavaScript the nav stays hidden and the page reads top to bottom as before. */
(function () {
  'use strict';
  var nav = document.querySelector('.jump-list');
  if (!nav) return;
  var heads = Array.prototype.filter.call(document.querySelectorAll('main h2[id]'), function (h) {
    return !h.closest('.cta-banner');
  });
  if (heads.length < 3) return;
  var label = document.createElement('p');
  label.className = 'jump-label';
  label.textContent = 'On this page';
  var list = document.createElement('ul');
  var links = heads.map(function (h) {
    var li = document.createElement('li');
    var a = document.createElement('a');
    a.href = '#' + h.id;
    a.className = 'jump-chip';
    a.textContent = h.textContent.replace(/\s+/g, ' ').trim();
    li.appendChild(a);
    list.appendChild(li);
    return a;
  });
  nav.appendChild(label);
  nav.appendChild(list);
  nav.hidden = false;
  document.documentElement.classList.add('has-jump');

  var current = null, queued = false;
  function update() {
    queued = false;
    // The current section is the last heading above the upper third of the screen.
    var line = window.innerHeight * 0.33, pick = 0;
    heads.forEach(function (h, i) { if (h.getBoundingClientRect().top <= line) pick = i; });
    if (current === pick) return;
    if (current !== null) links[current].removeAttribute('aria-current');
    current = pick;
    links[pick].setAttribute('aria-current', 'true');
  }
  window.addEventListener('scroll', function () {
    if (!queued) { queued = true; requestAnimationFrame(update); }
  }, { passive: true });
  update();
})();
