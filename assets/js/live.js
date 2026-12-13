/* Live content from the shared Google Sheet.
   Reads the tabs 소식, 세미나, 구성원, 교수정보, 메인사진, 메인숫자, 연혁, 산하센터, 협력기관, 교육프로그램 and updates the matching parts of the page.
   If the sheet is not connected or cannot be read, the content already in the page stays as it is. */
(function () {
  'use strict';
  var C = window.FMRI_CONFIG || {};
  if (!C.sheetId || !window.fetch) return;

  var BASE = 'https://docs.google.com/spreadsheets/d/' + encodeURIComponent(C.sheetId) + '/gviz/tq?tqx=out:csv&headers=1&sheet=';
  var LABS = C.labs || {};
  var MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
  var MONTHS_LONG = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];

  /* ---------- helpers ---------- */
  function esc(s) {
    return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }
  function bi(ko, en) {
    ko = esc(ko); en = esc(en || '') || ko;
    return '<span class="ko">' + ko + '</span><span class="en">' + en + '</span>';
  }
  function safeUrl(u) {
    u = String(u || '').trim();
    return /^https?:\/\//i.test(u) ? u : '';
  }
  function imgUrl(u) {
    var raw = String(u || '').trim();
    if (/^[\w.-]+\.(jpe?g|png|webp|gif)$/i.test(raw)) return 'assets/img/' + raw; // file already in the site
    u = safeUrl(raw); if (!u) return '';
    // Google Drive share links -> directly viewable image
    var m = u.match(/drive\.google\.com\/(?:file\/d\/|open\?id=|uc\?(?:export=\w+&)?id=)([\w-]{20,})/);
    return m ? 'https://lh3.googleusercontent.com/d/' + m[1] : u;
  }
  function yes(v) { return /^(true|y|yes|o|1|예|게시|v|✓|✔)$/i.test(String(v || '').trim()); }
  function num(v) { var n = parseInt(String(v || '').replace(/[^\d]/g, ''), 10); return isNaN(n) ? 0 : n; }
  function labKey(v) {
    var s = String(v || '').trim().toLowerCase().replace(/\s+/g, ' ');
    var map = { 'em lab': 'em', 'em': 'em', 'ipcl': 'ipcl', 'eccc': 'eccc', 'hpp lab': 'hpp', 'hpp': 'hpp', 'ecsl': 'ecsl', '연구소': 'inst', 'institute': 'inst' };
    return map[s] || '';
  }
  function parseDate(s) {
    s = String(s || '').trim(); var m;
    if ((m = s.match(/^(\d{4})(?:\D+(\d{1,2}))?(?:\D+(\d{1,2}))?/))) {
      return { y: +m[1], m: m[2] ? +m[2] : 0, d: m[3] ? +m[3] : 0 };
    }
    if ((m = s.match(/^(\d{1,2})\/(\d{1,2})\/(\d{4})/))) return { y: +m[3], m: +m[1], d: +m[2] }; // M/D/YYYY
    return null;
  }
  function dkey(d) { return d ? d.y * 10000 + d.m * 100 + d.d : 0; }
  function fmtDate(d) {
    if (!d) return '';
    var ko = d.y + '년' + (d.m ? ' ' + d.m + '월' : '') + (d.d ? ' ' + d.d + '일' : '');
    var en = d.m ? (MONTHS_LONG[d.m - 1] + (d.d ? ' ' + d.d + ',' : '') + ' ' + d.y) : String(d.y);
    return bi(ko, en);
  }
  function phoneEn(p) {
    p = String(p || '').trim();
    return /^0\d/.test(p) ? '+82-' + p.slice(1) : p;
  }

  /* ---------- CSV ---------- */
  function parseCSV(text) {
    var rows = [], row = [], cur = '', q = false;
    for (var i = 0; i < text.length; i++) {
      var c = text[i];
      if (q) {
        if (c === '"') { if (text[i + 1] === '"') { cur += '"'; i++; } else q = false; }
        else cur += c;
      } else if (c === '"') q = true;
      else if (c === ',') { row.push(cur); cur = ''; }
      else if (c === '\n') { row.push(cur); rows.push(row); row = []; cur = ''; }
      else if (c !== '\r') cur += c;
    }
    if (cur !== '' || row.length) { row.push(cur); rows.push(row); }
    return rows;
  }
  function objects(rows, required) {
    if (!rows.length) return null;
    var head = rows[0].map(function (h) { return h.trim(); });
    for (var r = 0; r < required.length; r++) if (head.indexOf(required[r]) < 0) return null; // wrong tab
    return rows.slice(1).map(function (cells) {
      var o = {}; head.forEach(function (h, i) { o[h] = (cells[i] || '').trim(); }); return o;
    }).filter(function (o) { return Object.keys(o).some(function (k) { return o[k]; }); });
  }
  function load(tab, required) {
    return fetch(BASE + encodeURIComponent(tab), { cache: 'no-store' })
      .then(function (r) { if (!r.ok) throw new Error(r.status); return r.text(); })
      .then(function (t) { var o = objects(parseCSV(t), required); if (!o) throw new Error('bad tab'); return o; });
  }
  function each(sel, fn) { Array.prototype.forEach.call(document.querySelectorAll(sel), fn); }

  /* ---------- 소식 (news) ---------- */
  function renderNews(rows) {
    var items = rows.filter(function (r) { return yes(r['게시']) && r['제목']; })
      .map(function (r) { r._d = parseDate(r['날짜']); return r; })
      .sort(function (a, b) { return dkey(b._d) - dkey(a._d); });
    each('[data-live="news"]', function (el) {
      var lim = +el.getAttribute('data-limit') || 0;
      var list = lim ? items.slice(0, lim) : items;
      if (!list.length) { el.innerHTML = '<li><p class="none">' + bi('새 소식이 없습니다.', 'No news yet.') + '</p></li>'; return; }
      el.innerHTML = list.map(function (r) {
        var lab = LABS[labKey(r['연구실'])] || LABS.inst || {};
        var src = imgUrl(r['사진 링크']) || lab.img || '';
        var link = safeUrl(r['관련 링크']);
        var title = bi(r['제목'], r['제목(영문)']);
        if (link) title = '<a href="' + esc(link) + '" target="_blank" rel="noopener">' + title + '</a>';
        return '<li>' + (src ? '<img src="' + esc(src) + '" alt="" loading="lazy" onerror="this.onerror=null;this.src=\'' + esc(lab.img || '') + '\'">' : '<span></span>') +
          '<div><h3>' + title + '</h3>' + (r['요약'] ? '<p>' + bi(r['요약'], r['요약(영문)']) + '</p>' : '') +
          '<span class="date">' + fmtDate(r._d) + '</span></div></li>';
      }).join('');
    });
  }

  /* ---------- 세미나 (seminars) ---------- */
  function renderSeminars(rows) {
    var now = new Date(), today = now.getFullYear() * 10000 + (now.getMonth() + 1) * 100 + now.getDate();
    var all = rows.filter(function (r) { return yes(r['게시']) && r['제목']; })
      .map(function (r) { r._d = parseDate(r['날짜']); return r; })
      .filter(function (r) { return r._d && r._d.m && r._d.d; });
    var up = all.filter(function (r) { return dkey(r._d) >= today; }).sort(function (a, b) { return dkey(a._d) - dkey(b._d); });
    var past = all.filter(function (r) { return dkey(r._d) < today; }).sort(function (a, b) { return dkey(b._d) - dkey(a._d); });
    function detail(r) {
      var who = r['연사'] ? r['연사'] + (r['연사 소속'] ? ' (' + r['연사 소속'] + ')' : '') : '';
      var ko = [r['시간'], r['장소'], who].filter(Boolean).join(' · ');
      var en = [r['시간'], r['장소(영문)'] || r['장소'], who].filter(Boolean).join(' · ');
      return bi(ko, en);
    }
    function title(r) {
      var t = bi(r['제목'], r['제목(영문)']), link = safeUrl(r['안내 링크']);
      return link ? '<a href="' + esc(link) + '" target="_blank" rel="noopener">' + t + '</a>' : t;
    }
    each('[data-live="seminars-upcoming"]', function (el) {
      var lim = +el.getAttribute('data-limit') || 0, list = lim ? up.slice(0, lim) : up;
      el.innerHTML = list.length ? '<ul class="ev">' + list.map(function (r) {
        return '<li><div class="d"><small>' + bi(r._d.m + '월', MONTHS[r._d.m - 1]) + '</small><b>' + r._d.d + '</b></div>' +
          '<div><h3>' + title(r) + '</h3><p>' + detail(r) + '</p></div></li>';
      }).join('') + '</ul>' : '<p class="none">' + bi('예정된 세미나가 없습니다.', 'No upcoming events found.') + '</p>';
    });
    each('[data-live="seminars-past"]', function (el) {
      el.innerHTML = past.length ? '<ul class="prog">' + past.map(function (r) {
        return '<li><b>' + title(r) + '</b><span>' + fmtDate(r._d) + ' · ' + detail(r) + '</span></li>';
      }).join('') + '</ul>' : '<p class="none">' + bi('지난 세미나 기록이 없습니다.', 'No past seminars yet.') + '</p>';
    });
  }

  /* ---------- 구성원 (members) ---------- */
  function renderMembers(rows) {
    rows.forEach(function (r) {
      var k = labKey(r['연구실']); if (!k || k === 'inst') return;
      var phd = num(r['박사과정']), ms = num(r['석사과정']), ug = num(r['학부연구생']), sr = num(r['학생연구원']);
      var total = phd + ms + ug + sr;
      var ko = [], en = [];
      [[phd, '박사과정', 'Ph.D.'], [ms, '석사과정', 'M.S.'], [ug, '학부연구생', 'undergraduate researchers'], [sr, '학생연구원', 'student researchers']]
        .forEach(function (x) { if (x[0]) { ko.push(x[1] + ' ' + x[0] + '명'); en.push(x[0] + ' ' + x[2]); } });
      var k1 = ko.join(', '), e1 = en.join(', ');
      if (r['비고']) k1 += ' (' + r['비고'] + ')';
      if (r['비고(영문)']) e1 += ' (' + r['비고(영문)'] + ')';
      each('[data-live-lab="' + k + '"][data-live-field="total"]', function (el) { el.innerHTML = bi(total + '명', String(total)); });
      each('[data-live-lab="' + k + '"][data-live-field="comp"]', function (el) { el.innerHTML = bi(k1, e1); });
    });
  }

  /* ---------- 교수정보 (faculty) ---------- */
  function renderFaculty(rows) {
    rows.forEach(function (r) {
      var k = labKey(r['연구실']); if (!k || k === 'inst') return;
      var sel = function (f) { return '[data-live-lab="' + k + '"][data-live-field="' + f + '"]'; };
      if (r['이름']) each(sel('name'), function (el) { el.innerHTML = bi(r['이름'] + ' 교수', 'Prof. ' + (r['이름(영문)'] || r['이름'])); });
      if (r['직위']) each(sel('title'), function (el) { el.innerHTML = bi(r['직위'], r['직위(영문)']); });
      if (r['약력']) each(sel('bio'), function (el) { el.innerHTML = bi(r['약력'], r['약력(영문)']); });
      if (r['위치']) each(sel('loc'), function (el) { el.innerHTML = bi(r['위치'], r['위치(영문)']); });
      if (r['전화']) each(sel('phone'), function (el) { el.innerHTML = bi(r['전화'], phoneEn(r['전화'])); });
      if (/^[^@\s]+@[^@\s]+$/.test(r['이메일'])) each(sel('email'), function (el) { el.textContent = r['이메일']; el.href = 'mailto:' + r['이메일']; });
      var web = safeUrl(r['웹사이트']);
      if (web) each(sel('web'), function (el) { el.textContent = web.replace(/^https?:\/\//, '').replace(/\/$/, ''); el.href = web; });
      var photo = imgUrl(r['사진 링크']);
      if (photo) each(sel('photo'), function (el) {
        var old = el.getAttribute('src');
        el.onerror = function () { el.onerror = null; el.src = old; };
        el.src = photo;
      });
    });
  }

  /* ---------- 메인사진 (home-page slideshow) ---------- */
  function driveId(u) {
    var m = String(u || '').match(/(?:drive|docs)\.google\.com\/(?:file\/d\/|open\?id=|uc\?(?:export=\w+&)?id=|thumbnail\?id=)([\w-]{20,})/);
    return m ? m[1] : '';
  }
  function renderHero(rows) {
    if (!window.FMRIHero) return;
    var sec = 0;
    var list = rows.filter(function (r) {
      var v = num(r['전환 간격(초)']); if (v && !sec) sec = v;
      return yes(r['게시']) && r['사진 링크'];
    }).map(function (r, i) { r._o = num(r['순서']) || 1000 + i; return r; })
      .sort(function (a, b) { return a._o - b._o; })
      .map(function (r) {
        var id = driveId(r['사진 링크']), alt = r['설명'] ? r['설명'] + (r['설명(영문)'] ? ' (' + r['설명(영문)'] + ')' : '') : '';
        if (id) return { src: 'https://lh3.googleusercontent.com/d/' + id + '=w2400', fallback: 'https://drive.google.com/thumbnail?id=' + id + '&sz=w2400', alt: alt };
        var u = imgUrl(r['사진 링크']);
        return u ? { src: u, alt: alt } : null;
      }).filter(Boolean);
    window.FMRIHero.set(list, sec);
  }

  /* ---------- 메인숫자 (home figures) ---------- */
  function renderFigs(rows) {
    var list = rows.filter(function (r) { return r['숫자'] && r['설명']; }).slice(0, 4);
    if (!list.length) return;
    each('[data-live="figs"]', function (el) {
      el.innerHTML = list.map(function (r, i) {
        var n = String(r['숫자']).trim(), sx = String(r['뒤에 붙는 글자'] || '').trim(), isNum = /^\d+$/.test(n);
        return '<li class="f' + i + '"><b' + (isNum ? ' data-count="' + esc(n) + '" data-suffix="' + esc(sx) + '"' : '') + '>' + esc(n + sx) + '</b>' +
          '<span>' + bi(r['설명'], r['설명(영문)']) + '</span></li>';
      }).join('');
    });
  }

  /* ---------- 연혁 (history) ---------- */
  function renderHistory(rows) {
    var list = rows.filter(function (r) { return r['날짜'] && r['내용']; });
    if (!list.length) return;
    each('[data-live="history"]', function (el) {
      el.innerHTML = list.map(function (r) {
        return '<li><b>' + bi(r['날짜'], r['날짜(영문)']) + '</b><span>' + bi(r['내용'], r['내용(영문)']) + '</span></li>';
      }).join('');
    });
  }

  /* ---------- 산하센터 (affiliated centers) ---------- */
  function renderCenters(rows) {
    var list = rows.filter(function (r) { return r['센터명']; });
    if (!list.length) return;
    each('[data-live="centers"]', function (el) {
      el.innerHTML = list.map(function (r) {
        var ind = /민간|산업|기업|ind/i.test(r['구분'] || '');
        return '<tr><td><strong>' + bi(r['센터명'], r['센터명(영문)']) + '</strong></td><td>' + bi(r['지원기관'], r['지원기관(영문)']) + '</td>' +
          '<td>' + bi(r['역할'], r['역할(영문)']) + '</td><td><span class="tag tag-' + (ind ? 'ind' : 'gov') + '">' +
          (ind ? bi('민간지원', 'Industry') : bi('정부지원', 'Government')) + '</span></td></tr>';
      }).join('');
    });
  }

  /* ---------- 협력기관 (sponsors and partners, grouped by 구분 in sheet order) ---------- */
  function renderPartners(rows) {
    var groups = [], byKey = {};
    rows.forEach(function (r) {
      if (!r['기관명']) return;
      var k = r['구분'] || '기타';
      if (!byKey[k]) { byKey[k] = { ko: k, en: r['구분(영문)'], items: [] }; groups.push(byKey[k]); }
      if (!byKey[k].en && r['구분(영문)']) byKey[k].en = r['구분(영문)'];
      byKey[k].items.push(r);
    });
    if (!groups.length) return;
    each('[data-live="partners"]', function (el) {
      el.innerHTML = groups.map(function (g) {
        return '<h3>' + bi(g.ko, g.en) + '</h3><ul>' + g.items.map(function (r) { return '<li>' + bi(r['기관명'], r['기관명(영문)']) + '</li>'; }).join('') + '</ul>';
      }).join('');
    });
  }

  /* ---------- 교육프로그램 (education programs) ---------- */
  function renderPrograms(rows) {
    var list = rows.filter(function (r) { return r['프로그램명']; });
    if (!list.length) return;
    each('[data-live="programs"]', function (el) {
      el.innerHTML = list.map(function (r) {
        return '<li><b>' + bi(r['프로그램명'], r['프로그램명(영문)']) + '</b>' + (r['설명'] ? '<span>' + bi(r['설명'], r['설명(영문)']) + '</span>' : '') + '</li>';
      }).join('');
    });
  }

  var T = C.tabs || {};
  function run(tab, required, fn, needed) {
    if (needed && !document.querySelector(needed)) return;
    load(tab, required).then(fn).catch(function (e) { if (window.console) console.info('[FMRI] ' + tab + ': page content kept (' + e.message + ')'); });
  }
  run(T.news || '소식', ['게시', '날짜', '제목'], renderNews, '[data-live="news"]');
  run(T.seminars || '세미나', ['게시', '날짜', '제목'], renderSeminars, '[data-live^="seminars"]');
  run(T.members || '구성원', ['연구실', '박사과정', '석사과정'], renderMembers, '[data-live-field="total"],[data-live-field="comp"]');
  run(T.faculty || '교수정보', ['연구실', '이름'], renderFaculty, '[data-live-lab]');
  run(T.hero || '메인사진', ['게시', '사진 링크'], renderHero, '.hero .slides');
  run(T.figs || '메인숫자', ['숫자', '설명'], renderFigs, '[data-live="figs"]');
  run(T.history || '연혁', ['날짜', '내용'], renderHistory, '[data-live="history"]');
  run(T.centers || '산하센터', ['센터명', '지원기관'], renderCenters, '[data-live="centers"]');
  run(T.partners || '협력기관', ['구분', '기관명'], renderPartners, '[data-live="partners"]');
  run(T.programs || '교육프로그램', ['프로그램명'], renderPrograms, '[data-live="programs"]');
})();
