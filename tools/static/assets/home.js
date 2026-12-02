// Alra Intelligence: the rotating example screens on the home page.
// Without this file the examples still scroll sideways and the tabs still jump to each one.
(function () {
  'use strict';
  var root = document.querySelector('.examples');
  if (!root || !('IntersectionObserver' in window)) return;
  var track = root.querySelector('.ex-track');
  var slides = Array.prototype.slice.call(root.querySelectorAll('.ex-slide'));
  var tabList = root.querySelector('.ex-tabs');
  var tabs = Array.prototype.slice.call(tabList.querySelectorAll('a'));
  var ctrl = root.querySelector('.ex-ctrl');
  var count = root.querySelector('.ex-count');
  var pauseBtn = root.querySelector('.ex-pause');
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var current = 0;
  var playing = !reduce;
  var hover = false;

  function show(n, smooth) {
    current = (n + slides.length) % slides.length;
    track.scrollTo({ left: slides[current].offsetLeft, behavior: smooth && !reduce ? 'smooth' : 'auto' });
  }

  function mark(n) {
    current = n;
    tabs.forEach(function (t, k) {
      if (k === n) t.setAttribute('aria-current', 'true'); else t.removeAttribute('aria-current');
    });
    count.textContent = (n + 1) + ' / ' + slides.length;
    var tab = tabs[n];
    var left = tab.offsetLeft - (tabList.clientWidth - tab.offsetWidth) / 2;
    tabList.scrollTo({ left: Math.max(0, left), behavior: reduce ? 'auto' : 'smooth' });
  }

  function stop() {
    playing = false;
    pauseBtn.textContent = 'Play';
    count.setAttribute('aria-live', 'polite');   // announce the slide only once the reader is steering
  }

  var io = new IntersectionObserver(function (entries) {
    entries.forEach(function (e) {
      if (e.isIntersecting) mark(slides.indexOf(e.target));
    });
  }, { root: track, threshold: 0.6 });
  slides.forEach(function (sl) { io.observe(sl); });

  tabs.forEach(function (t, k) {
    t.addEventListener('click', function (e) { e.preventDefault(); stop(); show(k, true); });
  });
  root.querySelector('.ex-prev').addEventListener('click', function () { stop(); show(current - 1, true); });
  root.querySelector('.ex-next').addEventListener('click', function () { stop(); show(current + 1, true); });
  pauseBtn.addEventListener('click', function () {
    playing = !playing;
    pauseBtn.textContent = playing ? 'Pause' : 'Play';
    count.setAttribute('aria-live', playing ? 'off' : 'polite');
  });
  ['pointerdown', 'touchstart', 'wheel', 'keydown'].forEach(function (ev) {
    track.addEventListener(ev, stop, { passive: true });
  });
  root.addEventListener('mouseenter', function () { hover = true; });
  root.addEventListener('mouseleave', function () { hover = false; });

  ctrl.hidden = false;
  if (reduce) pauseBtn.hidden = true;
  mark(0);
  window.setInterval(function () {
    if (playing && !hover && !document.hidden && !root.contains(document.activeElement)) show(current + 1, true);
  }, 5000);
})();
