/* Home-page photo slideshow: photos cross-fade at a fixed interval.
   The photos written into the page are shown first; live.js can replace them with the list
   from the sheet's "메인사진" tab by calling window.FMRIHero.set(list, seconds). */
(function () {
  'use strict';
  var box = document.querySelector('.hero .slides');
  if (!box) return;
  var ctl = document.querySelector('.hero .slide-ctl');
  var dots = ctl && ctl.querySelector('.dots');
  var pauseBtn = ctl && ctl.querySelector('.pause');
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var seconds = Math.max(3, +box.getAttribute('data-interval') || 6);
  var idx = 0, timer = null, paused = reduce;

  function slides() { return box.querySelectorAll('img'); }

  function show(n) {
    var s = slides(); if (!s.length) return;
    idx = (n + s.length) % s.length;
    var next = s[(idx + 1) % s.length];
    if (next && next.loading === 'lazy') next.loading = 'eager'; // fetch the next photo ahead of time
    for (var i = 0; i < s.length; i++) s[i].classList.toggle('on', i === idx);
    if (dots) for (var j = 0; j < dots.children.length; j++) dots.children[j].setAttribute('aria-current', j === idx ? 'true' : 'false');
  }
  function stop() { if (timer) { clearInterval(timer); timer = null; } }
  function start() {
    stop();
    if (paused || slides().length < 2) return;
    timer = setInterval(function () { show(idx + 1); }, seconds * 1000);
  }
  function setPaused(p) {
    paused = p;
    if (pauseBtn) {
      pauseBtn.setAttribute('aria-pressed', p ? 'true' : 'false');
      pauseBtn.setAttribute('aria-label', p ? '사진 넘김 재생' : '사진 넘김 멈춤');
    }
    start();
  }
  function buildControls() {
    var n = slides().length;
    if (!ctl) return;
    ctl.hidden = n < 2;
    if (!dots) return;
    dots.innerHTML = '';
    for (var i = 0; i < n; i++) {
      var b = document.createElement('button');
      b.type = 'button';
      b.setAttribute('aria-label', '사진 ' + (i + 1) + ' / ' + n);
      b.addEventListener('click', (function (k) { return function () { show(k); start(); }; })(i));
      dots.appendChild(b);
    }
  }

  if (pauseBtn) pauseBtn.addEventListener('click', function () { setPaused(!paused); });
  document.addEventListener('visibilitychange', function () { if (document.hidden) stop(); else start(); });

  window.FMRIHero = {
    /* list: [{src, alt, fallback}]; photos that fail to load are skipped, and the page's photos stay if none load. */
    set: function (list, sec) {
      if (sec) seconds = Math.max(3, sec);
      if (!list || !list.length) { start(); return; }
      var ok = new Array(list.length), left = list.length, firstShown = false;
      function finish() {
        var good = ok.filter(Boolean);
        if (!good.length) { start(); return; }
        stop();
        box.innerHTML = '';
        good.forEach(function (im, i) { if (i === 0) im.className = 'on'; box.appendChild(im); });
        idx = 0; buildControls(); show(0); start();
      }
      list.forEach(function (it, i) {
        var im = new Image(), tried = false;
        im.alt = it.alt || '';
        im.decoding = 'async';
        im.onload = function () { ok[i] = im; if (--left === 0) finish(); };
        im.onerror = function () {
          if (!tried && it.fallback) { tried = true; im.src = it.fallback; return; }
          if (--left === 0) finish();
        };
        im.src = it.src;
      });
    }
  };

  buildControls(); show(0); setPaused(paused);
})();
