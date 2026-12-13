/* INU Future Mobility Research Institute: language switch, menu, header, scroll reveal, number count-up */
(function () {
  var root = document.documentElement;

  function stored() { try { return localStorage.getItem('fmri-lang'); } catch (e) { return null; } }
  function store(v) { try { localStorage.setItem('fmri-lang', v); } catch (e) {} }

  function setLang(lang, remember) {
    if (lang !== 'ko' && lang !== 'en') lang = 'ko';
    root.setAttribute('data-lang', lang);
    root.setAttribute('lang', lang);
    var t = document.querySelector('title');
    if (t && t.getAttribute('data-' + lang)) document.title = t.getAttribute('data-' + lang);
    var btns = document.querySelectorAll('.lang button');
    for (var i = 0; i < btns.length; i++) {
      btns[i].setAttribute('aria-pressed', btns[i].getAttribute('data-set-lang') === lang ? 'true' : 'false');
    }
    if (remember) store(lang);
  }
  window.fmriSetLang = setLang;

  var q = /[?&]lang=(ko|en)/.exec(location.search);
  var initial = (q && q[1]) || stored() ||
    ((navigator.language || 'ko').toLowerCase().indexOf('ko') === 0 ? 'ko' : 'en');
  setLang(initial, !!q);

  document.addEventListener('click', function (e) {
    var b = e.target.closest ? e.target.closest('[data-set-lang]') : null;
    if (b) setLang(b.getAttribute('data-set-lang'), true);
  });

  var menuBtn = document.querySelector('.menu-btn');
  var nav = document.getElementById('nav');
  if (menuBtn && nav) {
    menuBtn.addEventListener('click', function () {
      var open = nav.classList.toggle('open');
      menuBtn.setAttribute('aria-expanded', open ? 'true' : 'false');
    });
  }

  /* header turns solid once the page scrolls past the top of the home hero */
  var head = document.querySelector('.head');
  if (head && document.body.classList.contains('is-home')) {
    var onScroll = function () { head.classList.toggle('solid', window.scrollY > 40 || (nav && nav.classList.contains('open'))); };
    window.addEventListener('scroll', onScroll, { passive: true });
    if (menuBtn) menuBtn.addEventListener('click', onScroll);
    onScroll();
  }
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape' && nav && nav.classList.contains('open')) { nav.classList.remove('open'); menuBtn.setAttribute('aria-expanded', 'false'); menuBtn.focus(); }
  });

  /* scroll reveal and count-up */
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  function countUp(el) {
    var end = +el.getAttribute('data-count'), sx = el.getAttribute('data-suffix') || '';
    if (reduce || !end) return;
    var t0 = null, dur = 1400;
    function step(ts) {
      if (!t0) t0 = ts;
      var k = Math.min(1, (ts - t0) / dur), v = Math.round(end * (1 - Math.pow(1 - k, 3)));
      el.textContent = v + sx;
      if (k < 1) requestAnimationFrame(step);
    }
    el.textContent = '0' + sx; requestAnimationFrame(step);
  }
  var items = document.querySelectorAll('[data-reveal]');
  if (!('IntersectionObserver' in window)) {
    for (var i = 0; i < items.length; i++) items[i].classList.add('in');
    return;
  }
  var io = new IntersectionObserver(function (entries) {
    entries.forEach(function (en) {
      if (!en.isIntersecting) return;
      en.target.classList.add('in');
      var nums = en.target.querySelectorAll('[data-count]');
      for (var j = 0; j < nums.length; j++) countUp(nums[j]);
      io.unobserve(en.target);
    });
  }, { threshold: 0.18, rootMargin: '0px 0px -40px 0px' });
  for (var k = 0; k < items.length; k++) io.observe(items[k]);
})();
