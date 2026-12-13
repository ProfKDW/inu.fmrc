/* INU Future Mobility Research Institute: language switch and mobile menu */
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
})();
