#!/usr/bin/env python3
"""Generates every page of the site from tools/content.py.   Usage:  python3 tools/build.py"""
import html, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from content import *

ROOT = pathlib.Path(__file__).resolve().parent.parent
import hashlib, math
def ver(rel):
    """Short content hash appended to css/js links so browsers fetch a changed file at once."""
    p = ROOT / rel
    return hashlib.md5(p.read_bytes()).hexdigest()[:8] if p.exists() else '0'
IMG = 'assets/img/'
BUILT = []

def ul(items, cls='dash'):
    return f'<ul class="{cls}">' + ''.join(f'<li>{t(k, e)}</li>' for k, e in items) + '</ul>'

def img(name, alt='', cls='', lazy=True):
    c = f' class="{cls}"' if cls else ''
    return f'<img{c} src="{IMG}{name}" alt="{html.escape(alt, quote=True)}"{" loading=\"lazy\"" if lazy else ""}>'

def lab(i): return next(x for x in LABS if x['id'] == i)
def lf(lab, field, inner, tag='span', attrs=''):
    """Element the live script may update from the Google Sheet."""
    return f'<{tag} data-live-lab="{lab}" data-live-field="{field}"{attrs}>{inner}</{tag}>'

def members_total(i):
    m = MEMBERS[i]; n = m['phd'] + m['ms'] + m['ug']
    return t(f'{n}명', str(n))

def members_comp(i):
    m = MEMBERS[i]
    ko = [f'{l} {m[k]}명' for k, l in [('phd', '박사과정'), ('ms', '석사과정'), ('ug', '학부연구생')] if m[k]]
    en = [f'{m[k]} {l}' for k, l in [('phd', 'Ph.D.'), ('ms', 'M.S.'), ('ug', 'undergraduate researchers')] if m[k]]
    k, e = ', '.join(ko), ', '.join(en)
    if m['note'][0]: k += f' ({m["note"][0]})'
    if m['note'][1]: e += f' ({m["note"][1]})'
    return t(k, e)

def pimg(f, alt, lid):
    return img(f, alt).replace('<img ', f'<img data-live-lab="{lid}" data-live-field="photo" ')

def f_name(L): return lf(L['id'], 'name', t(*L['pi']))
def f_title(L): return lf(L['id'], 'title', t(*L['pit']))
def f_mail(L): return lf(L['id'], 'email', L['mail'], 'a', f' href="mailto:{L["mail"]}"')
def f_phone(L): return lf(L['id'], 'phone', t(f"032-835-{L['tel']}", f"+82-32-835-{L['tel']}"))
def f_loc(L): return lf(L['id'], 'loc', t(*L['loc']))
def f_web(L): return lf(L['id'], 'web', L['web'][0], 'a', f' href="{L["web"][1]}" target="_blank" rel="noopener"')
def f_total(L): return lf(L['id'], 'total', members_total(L['id']))
def f_comp(L): return lf(L['id'], 'comp', members_comp(L['id']))

# ---- sheet-editable text: kv() marks a text the "<메뉴>_기본정보" style tabs (항목 / 내용 / 내용(영문)) can replace.
SEED = {}          # tab -> list of rows, written to tools/sheet-seed.json (first fill of the sheet)
def seed(tab, head, row):
    d = SEED.setdefault(tab, {'head': head, 'rows': []})
    if row not in d['rows']: d['rows'].append(row)
def kv(tab, key, ko, en, tag='span', attrs=''):
    seed(tab, ['항목', '내용', '내용(영문)'], [key, ko, en])
    return f'<{tag} data-kv="{tab}:{key}"{attrs}>{t(ko, en)}</{tag}>'
def kvp(tab, key, ko, en):            # a plain value (email, phone) that is the same in both languages
    seed(tab, ['항목', '내용', '내용(영문)'], [key, ko, en])
    return ko
def lname(L): return lf(L['id'], 'labname', t(*L['name']))
def lshort(L): return lf(L['id'], 'short', t(*L['short']))
def lsum(L, tag='span'): return lf(L['id'], 'sum', t(*L['sum']), tag)
def lhero(L, alt='', cls=''):
    return img(L['hero'], alt, cls).replace('<img ', f'<img data-live-lab="{L["id"]}" data-live-field="hero" ')

def lablinks(ids): return ', '.join(f'<a href="lab-{i}.html">{lab(i)["abbr"]}</a>' for i in ids)

EMBLEM_MARK = '<img class="emblem" src="assets/img/emblem/mark-color.svg?v=' + ver("assets/img/emblem/mark-color.svg") + '" alt="" width="64" height="64">'
EMBLEM_SEAL = '<img class="emblem" src="assets/img/emblem/seal-color.svg?v=' + ver("assets/img/emblem/seal-color.svg") + '" alt="퓨처모빌리티연구소 엠블럼" width="320" height="320">'
EMBLEM_SEAL_REV = '<img class="emblem" src="assets/img/emblem/seal-color.svg?v=' + ver("assets/img/emblem/seal-color.svg") + '" alt="" width="320" height="320">'
CHEV = '<svg class="chev" viewBox="0 0 10 10" aria-hidden="true"><path d="M1.5 3.5 5 7 8.5 3.5" fill="none" stroke="currentColor" stroke-width="1.6"/></svg>'

NAV = [
 ('join', 'join.html', ('참여 안내', 'Join'), []),
 ('research', 'research.html', ('연구', 'Research'),
  [('research.html', ('연구 분야', 'Research areas')), ('labs.html', ('연구실', 'Laboratories')), ('research.html#facilities', ('연구 인프라', 'Facilities')), ('research.html#capabilities', ('산학 협력 역량', 'Capabilities for partners'))]),
 ('events', 'events.html', ('행사', 'Events'),
  [('events.html#seminars', ('세미나', 'Seminars')), ('events.html#programs', ('교육 프로그램', 'Education programs'))]),
 ('news', 'news.html', ('소식', 'News'), []),
 ('about', 'about.html', ('연구소 소개', 'About Us'),
  [('about.html#mission', ('미션', 'Mission')), ('people.html', ('교수진', 'Faculty')), ('people.html#researchers', ('연구원', 'Researchers')),
   ('centers.html', ('산하 센터·협력 기관', 'Centers and Partners')), ('about.html#history', ('연혁', 'History')), ('contact.html', ('연락처·오시는 길', 'Contact and Directions'))]),
]

def nav_html(active):
    out = ''
    for key, href, label, subs in NAV:
        cls = 'top active' if key == active else 'top'
        sub = ('<ul class="sub">' + ''.join(f'<li><a href="{h}">{t(*l)}</a></li>' for h, l in subs) + '</ul>') if subs else ''
        out += f'<li><a class="{cls}" href="{href}">{t(*label)}{CHEV if subs else ""}</a>{sub}</li>'
    return out

DESC = ('인천대학교 퓨처모빌리티연구소: 전기차·로봇·UAM을 위한 전동기, 구동, 전력변환, 전자기 보호 기술. '
        'Future Mobility Research Institute, Incheon National University.')

def header(active):
    return f'''<a class="skip" href="#main">{t("본문으로 건너뛰기", "Skip to main content")}</a>
<header class="head"><div class="head-in">
  <a class="brand" href="index.html">{EMBLEM_MARK}
    <span><span class="site-name">{t("퓨처모빌리티연구소", "Future Mobility Research Institute")}</span>
    <span class="site-sub">{t("인천대학교", "Incheon National University")}</span></span></a>
  <nav class="nav" id="nav" aria-label="Main menu"><ul>{nav_html(active)}</ul></nav>
  <div class="head-r">
    <div class="lang" role="group" aria-label="Language">
      <button type="button" data-set-lang="ko" aria-pressed="true" lang="ko">KOR</button>
      <button type="button" data-set-lang="en" aria-pressed="false" lang="en">ENG</button>
    </div>
    <button class="menu-btn" type="button" aria-expanded="false" aria-controls="nav" aria-label="Menu"><span></span><span></span><span></span></button>
  </div>
</div></header>'''

FOOTER = f'''<footer class="foot"><div class="wrap foot-grid">
  <div class="fb">
    <p class="fw">Future Mobility<br>Research Institute</p>
    <p class="fk">{t("인천대학교 퓨처모빌리티연구소", "Incheon National University")}</p>
  </div>
  <div class="fc">
    <ul class="fl">
      <li><a href="https://www.inu.ac.kr" target="_blank" rel="noopener">{t("인천대학교", "Incheon National University")}</a></li>
      <li><a href="https://elec.inu.ac.kr" target="_blank" rel="noopener">{t("전기공학과", "Electrical Engineering")}</a></li>
      <li><a href="join.html#industry">{t("산학협력 문의", "Partner with us")}</a></li>
      <li><a href="contact.html">{t("오시는 길", "Directions")}</a></li>
    </ul>
    <p data-kv="연구소소개_연락처:바닥글 주소">{t("(22012) 인천광역시 연수구 아카데미로 119 인천대학교 전기공학과", "Dept. of Electrical Engineering, Incheon National University, 119 Academy-ro, Yeonsu-gu, Incheon 22012, Korea")}</p>
    <p>{t("전화", "Phone")} <span data-kv="연구소소개_연락처:전화">{t("032-835-8432", "+82-32-835-8432")}</span> <span class="dot">|</span> <a href="mailto:jinhur@inu.ac.kr" data-kv="연구소소개_연락처:이메일">jinhur@inu.ac.kr</a></p>
    <p class="copy">&copy; 2026 {t("인천대학교 퓨처모빌리티연구소", "Future Mobility Research Institute, Incheon National University")}</p>
  </div>
  <ul class="fn">{''.join(f'<li><a href="{h}">{t(*l)}</a></li>' for _, h, l, _s in NAV)}</ul>
</div></footer>'''

import json as _json
# Google Sheet tab names, in menu order (the sheet's tabs use these names)
TABS = {'home': '홈_기본정보', 'hero': '홈_메인사진', 'figs': '홈_메인숫자',
        'join': '참여안내_기본정보', 'models': '참여안내_협력방식', 'strengths': '참여안내_강점',
        'research': '연구_기본정보', 'chain': '연구_연구분야', 'domains': '연구_적용분야', 'facilities': '연구_연구인프라', 'caps': '연구_산학협력역량',
        'labs': '연구_연구실', 'labdetail': '연구_연구실상세',
        'events': '행사_기본정보', 'seminars': '행사_세미나', 'programs': '행사_교육프로그램',
        'news': '소식_소식',
        'about': '연구소소개_기본정보', 'mission': '연구소소개_미션', 'history': '연구소소개_연혁', 'faculty': '연구소소개_교수진',
        'members': '연구소소개_구성원', 'centers': '연구소소개_산하센터', 'partners': '연구소소개_협력기관', 'contact': '연구소소개_연락처'}
SITECFG_V = hashlib.md5((SHEET_ID + _json.dumps([L['id'] for L in LABS])).encode()).hexdigest()[:8]

import re as _re
def _plain(s): return _re.sub(r'\s+', ' ', html.unescape(_re.sub(r'<[^>]+>', ' ', s))).strip()
def _url(fn): return SITE_URL + '/' + ('' if fn == 'index.html' else fn)

def seo_head(fn, tk, title, crumbs, intro):
    """Tags that let search portals (Naver, Google, Daum) index the page: description, canonical address, preview card, structured data."""
    home = fn == 'index.html'
    desc = DESC if home or not intro else _plain(f'{title[0]}: {intro[0]} 인천대학교 퓨처모빌리티연구소(퓨처모빌리티 연구소).')
    e = lambda s: html.escape(s, quote=True)
    image = f'{SITE_URL}/assets/img/{HERO_SLIDES[0][0]}'
    if home:
        ld = [{'@context': 'https://schema.org', '@type': 'ResearchOrganization', '@id': SITE_URL + '/#org',
               'name': '인천대학교 퓨처모빌리티연구소',
               'alternateName': ['퓨처모빌리티연구소', '퓨처모빌리티 연구소', '인천대 퓨처모빌리티연구소', 'INU Future Mobility Research Institute', 'Future Mobility Research Institute'],
               'url': SITE_URL + '/', 'logo': SITE_URL + '/assets/img/apple-touch-icon.png', 'image': image, 'description': DESC,
               'parentOrganization': {'@type': 'CollegeOrUniversity', 'name': '인천대학교', 'alternateName': 'Incheon National University', 'url': 'https://www.inu.ac.kr'},
               'address': {'@type': 'PostalAddress', 'streetAddress': '아카데미로 119 인천대학교 전기공학과', 'addressLocality': '연수구', 'addressRegion': '인천광역시', 'postalCode': '22012', 'addressCountry': 'KR'}},
              {'@context': 'https://schema.org', '@type': 'WebSite', 'name': '인천대학교 퓨처모빌리티연구소', 'alternateName': 'INU Future Mobility Research Institute',
               'url': SITE_URL + '/', 'inLanguage': ['ko', 'en'], 'publisher': {'@id': SITE_URL + '/#org'}}]
    else:
        trail = [('index.html', ('홈', 'Home'))] + list(crumbs or []) + [(fn, title)]
        ld = [{'@context': 'https://schema.org', '@type': 'BreadcrumbList',
               'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'name': l[0], 'item': _url(h.split('#')[0])} for i, (h, l) in enumerate(trail)]}]
    verify = ''
    if NAVER_VERIFY: verify += f'<meta name="naver-site-verification" content="{e(NAVER_VERIFY)}">\n'
    if GOOGLE_VERIFY: verify += f'<meta name="google-site-verification" content="{e(GOOGLE_VERIFY)}">\n'
    return f'''<meta name="description" content="{e(desc)}">
<meta name="robots" content="index, follow, max-image-preview:large">
<link rel="canonical" href="{_url(fn)}">
{verify}<meta property="og:type" content="website">
<meta property="og:site_name" content="인천대학교 퓨처모빌리티연구소">
<meta property="og:locale" content="ko_KR">
<meta property="og:url" content="{_url(fn)}">
<meta property="og:title" content="{e(tk)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:image" content="{image}">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">{_json.dumps(ld, ensure_ascii=False)}</script>'''

def page(fn, title, body, active='', crumbs=None, intro=None, introkv=None, introkey='소개 문구', labid=None):
    tk = '인천대학교 퓨처모빌리티연구소 | Future Mobility Research Institute' if fn == 'index.html' else f'{title[0]} | 인천대학교 퓨처모빌리티연구소'
    te = 'Future Mobility Research Institute | Incheon National University' if fn == 'index.html' else f'{title[1]} | INU Future Mobility Research Institute'
    top = ''
    if fn != 'index.html':
        cr = [('index.html', ('홈', 'Home'))] + list(crumbs or [])
        trail = '<span class="sep">/</span>'.join(f'<a href="{h}">{t(*l)}</a>' for h, l in cr) + f'<span class="sep">/</span>{t(*title)}'
        top = (f'<section class="banner"><div class="wrap"><nav class="crumbs" aria-label="Breadcrumb">{trail}</nav>'
               f'<h1>{lf(labid, "labname", t(*title)) if labid else t(*title)}</h1>' +
               ((kv(introkv, introkey, *intro, 'p') if introkv else (lf(labid, 'sum', t(*intro), 'p') if labid else f'<p>{t(*intro)}</p>')) if intro else '') + '</div></section>')
    doc = f'''<!DOCTYPE html>
<html lang="ko" data-lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<script>document.documentElement.classList.add("js")</script>
<title data-ko="{tk}" data-en="{te}">{tk}</title>
{seo_head(fn, tk, title, crumbs, intro)}
<meta name="theme-color" content="#123E8C">
<link rel="icon" href="assets/img/favicon.ico?v={ver("assets/img/favicon.ico")}" sizes="any">
<link rel="icon" href="assets/img/favicon.svg?v={ver("assets/img/favicon.svg")}" type="image/svg+xml">
<link rel="apple-touch-icon" href="assets/img/apple-touch-icon.png?v={ver("assets/img/apple-touch-icon.png")}">
<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css">
<link rel="stylesheet" href="assets/css/style.css?v={ver("assets/css/style.css")}">
</head>
<body class="{"is-home" if fn == "index.html" else "is-inner"}">
{header(active)}
<main id="main">
{top}{body}
</main>
{FOOTER}
<script src="assets/js/site-config.js?v={SITECFG_V}"></script>
<script src="assets/js/main.js?v={ver("assets/js/main.js")}"></script>
<script src="assets/js/hero.js?v={ver("assets/js/hero.js")}"></script>
<script src="assets/js/live.js?v={ver("assets/js/live.js")}"></script>
</body>
</html>
'''
    (ROOT / fn).write_text(doc, encoding='utf-8'); BUILT.append(fn)

def news_list(items, limit=0):
    items = items[:limit] if limit else items
    return f'<ul class="news" data-live="news" data-limit="{limit}">' + ''.join(
        f'<li>{img(f, "")}<div><h3>{t(*ti)}</h3><p>{t(*su)}</p><span class="date">{t(*d)}</span></div></li>' for f, d, ti, su in items) + '</ul>'

def seminars(limit=0):
    return f'<div data-live="seminars-upcoming" data-limit="{limit}">' + seminars_inner() + '</div>'

def seminars_inner():
    if not SEMINARS:
        return f'<p class="none">{t("예정된 세미나가 없습니다.", "No upcoming events found.")}</p>'
    return '<ul class="ev">' + ''.join(
        f'<li><div class="d"><small>{t(*m)}</small><b>{d}</b></div><div><h3>{t(*ti)}</h3><p>{t(*w)}</p></div></li>' for m, d, ti, w in SEMINARS) + '</ul>'

def programs():
    return '<ul class="prog" data-live="programs">' + ''.join(f'<li><b>{t(*n)}</b><span>{t(*d)}</span></li>' for n, d in PROGRAMS) + '</ul>'

def partners():
    return '<div class="partner-line" data-live="partners">' + ''.join(f'<h3>{t(*g)}</h3><ul>' + ''.join(f'<li>{t(*p)}</li>' for p in ps) + '</ul>' for g, ps in PARTNERS) + '</div>'

# ======================================================================== HOME
lab_cards = ''.join(
    f'<a class="lab" href="lab-{L["id"]}.html">{lhero(L, L["name"][1])}<b>{L["abbr"]}</b><span>{lname(L)}</span><small>{f_name(L)}</small></a>' for L in LABS)

hero_slides = ''.join(
    f'<img src="{IMG}{f}?v={ver("assets/img/" + f)}" alt="{ko} ({en})"' + (' class="on"' if i == 0 else ' loading="lazy"') + '>'
    for i, (f, (ko, en)) in enumerate(HERO_SLIDES))

def stator_dots(size=760):
    """Decorative ring of dots in the shape of a motor stator (36 slots), for the dark figures section."""
    c = size / 2; out = []
    for r, n, op in ((360, 180, .35), (338, 160, .5), (316, 150, .6)):           # yoke
        for i in range(n):
            a = 2 * math.pi * i / n
            out.append(f'<circle cx="{c + r*math.cos(a):.1f}" cy="{c + r*math.sin(a):.1f}" r="2.1" opacity="{op}"/>')
    for k in range(36):                                                           # teeth
        a0 = 2 * math.pi * k / 36
        for r in range(296, 226, -12):
            for j in (-1, 0, 1):
                a = a0 + j * 0.022 * 300 / r
                out.append(f'<circle cx="{c + r*math.cos(a):.1f}" cy="{c + r*math.sin(a):.1f}" r="1.9" opacity="{.25 + (r - 226) / 70 * .5:.2f}"/>')
    for r, n in ((196, 90), (150, 70)):                                           # rotor
        for i in range(n):
            a = 2 * math.pi * i / n
            out.append(f'<circle cx="{c + r*math.cos(a):.1f}" cy="{c + r*math.sin(a):.1f}" r="1.6" opacity=".22"/>')
    return f'<svg class="stator" viewBox="0 0 {size} {size}" aria-hidden="true" fill="#4F8BFF">{"".join(out)}</svg>'

import random as _r
_r.seed(7)
_pts = [(_r.uniform(0, 1440), _r.uniform(40, 200)) for _ in range(34)]
NET_SVG = ''.join(f'<line x1="{x1:.0f}" y1="{y1:.0f}" x2="{x2:.0f}" y2="{y2:.0f}"/>' for i, (x1, y1) in enumerate(_pts)
                  for (x2, y2) in _pts[i + 1:] if (x1 - x2) ** 2 + (y1 - y2) ** 2 < 190 ** 2) + \
          ''.join(f'<line class="drop" x1="{x:.0f}" y1="0" x2="{x:.0f}" y2="{y:.0f}"/>' for x, y in _pts[::3]) + \
          ''.join(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{3.2 if i % 3 == 0 else 2}"/>' for i, (x, y) in enumerate(_pts))

RING = [('설계·해석', 'Design & analysis'), ('구동·제어', 'Drive & control'), ('전력변환', 'Power conversion'), ('펄스·보호', 'Pulse & protection')]  # clockwise from top-left
def chain_ring():
    """Electrification-chain ring: four arc segments with labels on the arcs, research areas in the middle."""
    c, ro, ri = 250, 238, 168; parts = []
    for k, (ko, en) in enumerate(RING):
        a0 = math.radians(-180 + 90 * k + 1.2); a1 = math.radians(-180 + 90 * (k + 1) - 1.2)
        p = lambda r, a: f'{c + r*math.cos(a):.2f},{c + r*math.sin(a):.2f}'
        parts.append(f'<path class="seg seg{k}" d="M{p(ro, a0)} A{ro},{ro} 0 0 1 {p(ro, a1)} L{p(ri, a1)} A{ri},{ri} 0 0 0 {p(ri, a0)} Z"/>')
        rm = (ro + ri) / 2 - 7; bottom = k in (2, 3)
        if bottom:   # text on the lower half reads left to right along a reversed arc
            parts.append(f'<path id="arc{k}" d="M{p(rm + 14, a1)} A{rm + 14},{rm + 14} 0 0 0 {p(rm + 14, a0)}" fill="none"/>')
        else:
            parts.append(f'<path id="arc{k}" d="M{p(rm, a0)} A{rm},{rm} 0 0 1 {p(rm, a1)}" fill="none"/>')
        for cls, txt in (('ko', ko), ('en', en)):
            parts.append(f'<text class="{cls}"><textPath href="#arc{k}" startOffset="50%" text-anchor="middle">{txt}</textPath></text>')
    return f'<svg class="ring-svg" viewBox="0 0 500 500" aria-hidden="true">{"".join(parts)}</svg>'

# each lab sits beside its ring segment; EM Lab (design and drive) sits on top between the two
LAB_POS = {'em': (50, 11), 'ecsl': (12, 40), 'eccc': (88, 40), 'hpp': (21, 86), 'ipcl': (79, 86)}
orbit_labs = ''.join(
    f'<a class="orb" href="lab-{L["id"]}.html" style="--x:{LAB_POS[L["id"]][0]}%;--y:{LAB_POS[L["id"]][1]}%">'
    f'<span class="ph">{lhero(L)}</span><b>{L["abbr"]}</b>{lf(L["id"], "short", t(*L["short"]), "span", ' class="d"')}</a>' for L in LABS)

FIGS = [('5', '', ('교수 연구실', 'Laboratories')), ('5', '', ('산하 센터', 'Affiliated centers')),
        ('50', '+', ('참여 연구 인력', 'Researchers')), ('21', '', ('참여 기업', 'Partner companies'))]
figs = ''.join(f'<li class="f{i}"><b data-count="{n}" data-suffix="{sx}">{n}{sx}</b><span>{t(*lb)}</span></li>' for i, (n, sx, lb) in enumerate(FIGS))

page('index.html', ('홈', 'Home'), f'''
<section class="hero">
  <div class="slides" data-interval="{HERO_INTERVAL}" aria-roledescription="carousel" aria-label="연구소 사진">{hero_slides}</div>
  <div class="hero-shade" aria-hidden="true"></div>
  <div class="wrap hero-txt">
    <h1>{kv("홈_기본정보", "첫 화면 소제목", "미래 모빌리티의 최첨단 전동화 기술을 선도하는", "Leading advanced electrification technology for future mobility", attrs=' class="l1"')}
        {kv("홈_기본정보", "첫 화면 제목", "인천대학교<br>퓨처모빌리티연구소", "INU Future Mobility<br>Research Institute", attrs=' class="l2"')}</h1>
    {kv("홈_기본정보", "첫 화면 설명", "전동기 설계부터 구동·제어, 전력변환, 전자기 보호까지 전기차·로봇·UAM을 움직이는 전동화 기술을 연구합니다.",
          "From machine design to drive control, power conversion and electromagnetic protection: the electrification technology that moves EVs, robots and UAM.", "p")}
  </div>
  <div class="slide-ctl" hidden><span class="dots"></span><button type="button" class="pause" aria-label="사진 넘김 멈춤" aria-pressed="false"></button></div>
  <a class="scroll-cue" href="#about-inst" aria-label="아래로 스크롤 / Scroll down"><span></span></a>
</section>

<section class="dark" id="about-inst"><div class="wrap">
  {kv("홈_기본정보", "소개 문장", "전동기 설계부터 구동·제어, 전력변환, <br>고전력 펄스·전자기 보호까지 <br>전동화 전주기를 함께 연구합니다.",
    "From machine design to drive and control, <br>power conversion, high-power pulse and electromagnetic protection, <br>we research the full electrification chain together.", "p", ' class="statement" data-reveal')}
  <div class="figs-wrap" data-reveal>
    {stator_dots()}
    <ul class="figs2" data-live="figs">{figs}</ul>
  </div>
</div></section>

<section class="volt"><div class="wrap">
  <div class="volt-head" data-reveal>
    {kv("홈_기본정보", "전주기 제목", "하나의 연구소에서 잇는<br>전동화 전주기", "The full electrification chain,<br>in one institute", "h2")}
    {kv("홈_기본정보", "전주기 설명", 
      "2024년 12월 정부와 산업계의 지원으로 개소한 전동 구동·미래 모빌리티 대학 연구거점입니다. 전기차, 자율주행차, PAV, UAM, 로봇을 위한 기술을 개발해 산업계로 이전하고, 학부부터 박사과정까지 미래차 R&D 인재를 양성합니다.",
      "Opened in December 2024 with government and industry support, the Institute is a university hub for electric drive systems and future mobility. We develop and transfer technology for EVs, autonomous vehicles, PAV, UAM and robots, and train R&D talent from the undergraduate level through the Ph.D.", "p")}
  </div>
  <div class="orbit" data-reveal>
    <div class="ring">{chain_ring()}
      <div class="ring-c"><b>{t("전동화 전주기", "Electrification chain")}</b>
        <span>{t("전동기", "Electric machines")}</span><span>{t("인버터·구동 제어", "Inverters and drive control")}</span>
        <span>{t("컨버터·충전기", "Converters and chargers")}</span><span>{t("낙뢰·EMP 보호", "Lightning and EMP protection")}</span>
        <a href="research.html">{t("연구 분야 보기", "Research areas")}</a></div>
    </div>
    {orbit_labs}
  </div>
</div>
<svg class="net" viewBox="0 0 1440 220" preserveAspectRatio="none" aria-hidden="true">{NET_SVG}</svg>
</section>

<section class="whats"><div class="wrap whats-grid">
  <div class="whats-side">
    <h2>{t("소식", "What’s new")}</h2>
    <ul class="whats-nav">
      <li><a href="news.html">{t("연구소 소식", "News")}</a></li>
      <li><a href="events.html#seminars">{t("세미나", "Seminars")}</a></li>
      <li><a href="events.html#programs">{t("교육 프로그램", "Education programs")}</a></li>
    </ul>
    <a class="pill" href="news.html">{t("더 보기", "View more")} <span aria-hidden="true">+</span></a>
  </div>
  <div class="whats-main">
    {news_list(NEWS, 5).replace('class="news"', 'class="news feature"')}
    <div class="whats-two">
      <div><h3 class="mini-h">{t("예정된 세미나", "Upcoming seminars")}</h3>{seminars(3)}</div>
      <div><h3 class="mini-h">{t("교육 프로그램", "Education programs")}</h3>{programs()}</div>
    </div>
  </div>
</div></section>

<section class="partners"><div class="wrap">
  <h2 class="mini-h center">{t("지원·협력 기관", "Sponsors and partners")}</h2>
  {partners()}
</div></section>

<section class="closing"><div class="closing-bg" style="background-image:url('{IMG}{HERO_SLIDES[1][0]}')" aria-hidden="true"></div><div class="wrap" data-reveal>
  <div class="close-lock">
    {EMBLEM_SEAL}
    <p class="big" aria-label="Future Mobility Research Institute"><span><b>F</b>uture <b>M</b>obility</span><span><b>R</b>esearch <b>I</b>nstitute</span></p>
  </div>
  {kv("홈_기본정보", "마무리 문구", "전동화 기술로 미래 모빌리티를 앞당기는 인천대학교 퓨처모빌리티연구소가 함께합니다.", "Bringing future mobility closer through electrification, at Incheon National University.", "p", ' class="tagline"')}
  <div class="close-btns">
    <a class="pill light" href="join.html#students">{t("학생 지원", "Become a student")}</a>
    <a class="pill light" href="join.html#industry">{t("기업 협력", "Become a partner")}</a>
    <a class="pill light" href="contact.html#visit">{t("방문 안내", "Visit us")}</a>
  </div>
</div></section>
''')

# ======================================================================== JOIN
models = ''.join(f'<div><h3>{t(*h)}</h3>{ul(pts)}</div>' for h, pts in MODELS)
for h, pts in MODELS:
    for k, e in pts: seed('참여안내_협력방식', ['구분', '구분(영문)', '내용', '내용(영문)'], [h[0], h[1], k, e])
STRENGTHS = [(('전주기 역량', 'Full-chain coverage'), ('전동기, 구동, 변환, 보호 전문성을 한 연구소에서 확보하고 있습니다.', 'Motor, drive, converter and protection expertise within one institute.')),
             (('산업계 검증', 'Industry-proven'), ('자동차·전력전자 기업과 공동연구센터를 운영하고 수탁과제를 수행하고 있습니다.', 'Existing joint centers and funded projects with automotive and power-electronics companies.')),
             (('리더십과 경력', 'Leadership credentials'), ('IEEE Fellow 연구소장과 현대, LG, 삼성, Siemens, KERI, KETI 경력의 교수진이 참여합니다.', 'An IEEE Fellow director, and principal investigators with Hyundai, LG, Samsung, Siemens, KERI and KETI backgrounds.'))]
for h, d in STRENGTHS: seed('참여안내_강점', ['제목', '제목(영문)', '설명', '설명(영문)'], [h[0], h[1], d[0], d[1]])
strengths = ''.join(f'<div><h3>{t(*h)}</h3><p>{t(*d)}</p></div>' for h, d in STRENGTHS)
pi_rows = ''.join(f'<tr><td><strong><a href="lab-{L["id"]}.html">{L["abbr"]}</a></strong></td><td>{lshort(L)}</td><td>{f_name(L)}</td><td>{f_mail(L)}</td></tr>' for L in LABS)
page('join.html', ('참여 안내', 'Join'), f'''
<div class="page"><div class="wrap">
  <section id="students">
    <h2 class="bar-h">{t("학생 지원", "Become a student")}</h2>
    {kv("참여안내_기본정보", "학생 지원 안내", "학부연구생, 석사, 박사, 석박통합 과정으로 참여할 수 있습니다. 관심 있는 연구실 책임교수에게 직접 연락해 주세요.", "Students join as undergraduate researchers or as M.S., Ph.D. and combined-program students. Please contact the principal investigator of the laboratory you are interested in.", "p", ' class="lead" style="margin-top:14px"')}
    <div class="tbl-wrap"><table class="tbl">
      <thead><tr><th>{t("연구실", "Laboratory")}</th><th>{t("분야", "Field")}</th><th>{t("책임교수", "Principal investigator")}</th><th>{t("이메일", "Email")}</th></tr></thead>
      <tbody>{pi_rows}</tbody></table></div>
    <p style="margin-top:18px">{kv("참여안내_기본정보", "학생 추가 안내", "학부 3·4학년과 대학원생은 참여기업 현장캠퍼스 교육과 미래차 인력양성 프로그램에도 참여할 수 있습니다.", "Undergraduates in years 3–4 and graduate students can also take part in company field-campus education and the future-mobility talent programs.")} <a href="events.html#programs">{t("교육 프로그램 보기", "See education programs")}</a></p>
  </section>
  <section id="industry">
    <h2 class="bar-h">{t("기업 협력", "Become a partner")}</h2>
    {kv("참여안내_기본정보", "기업 협력 안내", "공동연구센터, 정부과제, 위탁·공동 R&D, 인재양성 등 검증된 방식으로 협력합니다. 연구실 구성이 서로 보완적이어서 전동기, 구동, 변환, 보호에 걸친 과제를 하나의 연구소에서 대응할 수 있습니다.", "We work with industry and government through proven formats: joint research centers, funded programs, contract and joint R&D, and talent programs. Because the laboratories complement one another, one partner can address machine, drive, converter and protection questions within a single institute.", "p", ' class="lead" style="margin-top:14px"')}
    <div class="boxes" data-live="models">{models}</div>
    <div class="three" style="margin-top:32px" data-live="strengths">{strengths}
    </div>
    <p style="margin-top:28px"><a class="btn" href="mailto:{kvp("참여안내_기본정보", "협력 문의 이메일", "jinhur@inu.ac.kr", "")}" data-kv-mail="참여안내_기본정보:협력 문의 이메일">{t("연구소장에게 협력 문의", "Email the Institute Director")}</a> &nbsp; <a class="arrow-link" href="research.html#capabilities">{t("산학 협력 역량 보기", "See our capabilities")}</a></p>
  </section>
</div></div>
''', active='join', intro=('학생, 기업, 방문자를 위한 참여 안내입니다.', 'How students, industry partners and visitors can work with the Institute.'), introkv='참여안내_기본정보')

# ======================================================================== RESEARCH
for title, ids, pts in CHAIN:
    for n_, (k, e) in enumerate(pts):
        seed('연구_연구분야', ['분야', '분야(영문)', '연구실', '내용', '내용(영문)', '사진 링크'],
             [title[0], title[1], ', '.join(lab(i)['abbr'] for i in ids), k, e, STAGE_IMG[CHAIN.index((title, ids, pts))] if n_ == 0 else ''])
for k, e in DOMAINS: seed('연구_적용분야', ['내용', '내용(영문)'], [k, e])
for f, n, d, lid in FACILITIES: seed('연구_연구인프라', ['제목', '제목(영문)', '설명', '설명(영문)', '연구실', '사진 링크'], [n[0], n[1], d[0], d[1], lab(lid)['abbr'], f])
for need, ids, what in CAPS: seed('연구_산학협력역량', ['협력 수요', '협력 수요(영문)', '연구실', '제공 역량', '제공 역량(영문)'], [need[0], need[1], ', '.join(lab(i)['abbr'] for i in ids) or '연구소', what[0], what[1]])
stages = ''.join(
    f'<div class="stage">{img(STAGE_IMG[n-1], title[1])}<div><h3>{t(*title)}</h3>{ul(pts)}<p class="who">{t("담당 연구실", "Laboratories")}: {lablinks(ids)}</p></div></div>'
    for n, (title, ids, pts) in enumerate(CHAIN, 1))
caps = ''.join(f'<tr><td><strong>{t(*need)}</strong></td><td style="white-space:nowrap">{lablinks(ids) if ids else t("연구소", "Institute")}</td><td>{t(*what)}</td></tr>' for need, ids, what in CAPS)
facs = ''.join(f'<div>{img(f, n[1])}<h3>{t(*n)}</h3><p>{t(*d)}</p><a href="lab-{lid}.html">{lab(lid)["abbr"]}</a></div>' for f, n, d, lid in FACILITIES)
page('research.html', ('연구 분야', 'Research areas'), f'''
<div class="page"><div class="wrap">
  <section data-live="chain">{stages}</section>
  <section id="domains"><h2 class="bar-h">{t("적용 분야", "Application domains")}</h2><div style="margin-top:16px"><ul class="pills" data-live="domains">{"".join(f"<li>{t(k, e)}</li>" for k, e in DOMAINS)}</ul></div></section>
  <section id="facilities"><h2 class="bar-h">{t("연구 인프라", "Facilities")}</h2><div class="fac" style="margin-top:20px" data-live="facilities">{facs}</div></section>
  <section id="capabilities"><h2 class="bar-h">{t("산학 협력 역량", "Capabilities for partners")}</h2>
    <div class="tbl-wrap" style="margin-top:16px"><table class="tbl">
      <thead><tr><th>{t("협력 수요", "Partner need")}</th><th>{t("담당", "Laboratories")}</th><th>{t("제공 역량", "What we bring")}</th></tr></thead>
      <tbody data-live="caps">{caps}</tbody></table></div></section>
</div></div>
''', active='research', crumbs=[('research.html', ('연구', 'Research'))], introkv='연구_기본정보', introkey='연구 분야 소개',
     intro=('전동화 시스템은 전동기, 구동 회로, 전력변환, 보호가 하나로 이어져야 완성됩니다. 다섯 연구실이 이 전주기를 네 분야로 나누어 연구합니다.',
            'An electrified system works only when the machine, its drive, the power converter and its protection are designed together. Our five laboratories cover this chain in four areas.'))

# ======================================================================== LABS
lablist = ''.join(
    f'<li><a href="lab-{L["id"]}.html">{lhero(L, L["name"][1])}</a><div><p class="ab">{L["abbr"]}</p>'
    f'<h3><a href="lab-{L["id"]}.html">{lname(L)}</a></h3>{lsum(L, "p")}<p class="pi">{f_name(L)}, {f_title(L)}</p></div></li>' for L in LABS)
page('labs.html', ('연구실', 'Laboratories'), f'<div class="page"><div class="wrap"><ul class="lablist">{lablist}</ul></div></div>',
     active='research', crumbs=[('research.html', ('연구', 'Research'))], introkv='연구_기본정보', introkey='연구실 소개',
     intro=('각 연구실은 산업계 또는 국책연구소 경력을 가진 책임교수가 이끌며, 기업 과제를 활발히 수행하고 있습니다.', 'Each laboratory is led by a professor with industry or national-laboratory experience and an active portfolio of partner-funded projects.'))

for L in LABS:
    work = ''.join(f'<div><h5>{t(*ti)}</h5><p class="m">{t(*me) if me else ""}</p>{ul(pts)}</div>' for ti, me, pts in L['work'])
    gal = ''.join(f'<figure>{img(f, c[1])}<figcaption>{t(*c)}</figcaption></figure>' for f, c in L['gallery'])
    i_ = L['id']; A = L['abbr']; DH = ['연구실', '구분', '묶음', '묶음(영문)', '부제', '부제(영문)', '내용', '내용(영문)', '사진 링크']
    seed('연구_연구실', ['연구실', '연구실명', '연구실명(영문)', '분야', '분야(영문)', '소개', '소개(영문)', '대표 사진'],
         [A, L['name'][0], L['name'][1], L['short'][0], L['short'][1], L['sum'][0], L['sum'][1], L['hero']])
    for k, e in L['focus']: seed('연구_연구실상세', DH, [A, '연구 방향', '', '', '', '', k, e, ''])
    for ti, me, pts in L['work']:
        for k, e in pts: seed('연구_연구실상세', DH, [A, '대표 연구', ti[0], ti[1], me[0] if me else '', me[1] if me else '', k, e, ''])
    for f, c in L['gallery']: seed('연구_연구실상세', DH, [A, '사진', '', '', '', '', c[0], c[1], f])
    for v, ti in L.get('pubs', []): seed('연구_연구실상세', DH, [A, '주요 논문', v, v, '', '', ti, ti, ''])
    for n_, l_ in L.get('stats', []): seed('연구_연구실상세', DH, [A, '연구 성과', n_, n_, L.get('statnote', ('', ''))[0], L.get('statnote', ('', ''))[1], l_[0], l_[1], ''])
    if 'extra' in L:
        for k, e in L['extra'][1]: seed('연구_연구실상세', DH, [A, '기타', L['extra'][0][0], L['extra'][0][1], '', '', k, e, ''])
    for k, e in L.get('fac', []): seed('연구_연구실상세', DH, [A, '연구 인프라', '', '', '', '', k, e, ''])
    blk = lambda sec, inner: f'<div class="blk" data-labblock="{sec}" data-lab="{i_}"{"" if inner else " hidden"}>{inner}</div>'
    b = [blk('연구 방향', f'<h4>{t("연구 방향", "Research focus")}</h4>{ul(L["focus"])}'),
         blk('대표 연구', f'<h4>{t("대표 연구", "Representative research")}</h4><div class="work">{work}</div>'),
         blk('사진', f'<div class="gal">{gal}</div>')]
    if 'pubs' in L: b.append(blk('주요 논문', f'<h4>{t("주요 논문", "Selected publications")}</h4><ul class="pubs">' + ''.join(f'<li lang="en">{ti}<span>{v}</span></li>' for v, ti in L['pubs']) + '</ul>'))
    if 'stats' in L:
        note = f' ({t(*L["statnote"])})' if 'statnote' in L else ''
        b.append(blk('연구 성과', f'<h4>{t("연구 성과", "Research output")}{note}</h4><div class="stats">' + ''.join(f'<div><b>{n}</b><span>{t(*l)}</span></div>' for n, l in L['stats']) + '</div>'))
    b.append(blk('기타', f'<h4>{t(*L["extra"][0])}</h4>{ul(L["extra"][1])}' if 'extra' in L else ''))
    b.append(blk('연구 인프라', f'<h4>{t("연구 인프라", "Facilities")}</h4>{ul(L["fac"])}' if 'fac' in L else ''))
    for sec_ in ('주요 논문', '연구 성과'):
        if not any(sec_ in x for x in b): b.append(blk(sec_, ''))
    side = f'''<div class="side-card"><h4>{t("연구책임자", "Principal investigator")}</h4>{img(L["photo"], L["pi"][1]).replace("<img ", f'<img data-live-lab="{L["id"]}" data-live-field="photo" ')}<strong>{f_name(L)}</strong><span class="t">{f_title(L)}</span></div>
      <div class="side-card"><h4>{t("연구실 정보", "Lab details")}</h4><dl class="kv">
        <div><dt>{t("구성원", "Members")}</dt><dd>{f_total(L)}<br><span style="color:var(--muted)">{f_comp(L)}</span></dd></div>
        <div><dt>{t("위치", "Location")}</dt><dd>{f_loc(L)}</dd></div>
        <div><dt>{t("전화", "Phone")}</dt><dd>{f_phone(L)}</dd></div>
        <div><dt>{t("이메일", "Email")}</dt><dd>{f_mail(L)}</dd></div>
        <div><dt>{t("웹사이트", "Website")}</dt><dd>{f_web(L)}</dd></div></dl></div>'''
    labnav = '<div class="labnav">' + ''.join(f'<a href="lab-{x["id"]}.html"{" class=\"here\"" if x is L else ""}>{x["abbr"]}</a>' for x in LABS) + '</div>'
    page(f'lab-{L["id"]}.html', L['name'], f'''
<div class="page"><div class="wrap">{labnav}{lhero(L, L["name"][1], "lab-hero")}
  <div class="labgrid"><div>{"".join(b)}</div><aside>{side}</aside></div></div></div>''',
         active='research', crumbs=[('research.html', ('연구', 'Research')), ('labs.html', ('연구실', 'Laboratories'))], intro=L['sum'], labid=L['id'])

# ======================================================================== EVENTS
page('events.html', ('행사', 'Events'), f'''
<div class="page"><div class="wrap">
  <section id="seminars"><h2 class="bar-h">{t("세미나", "Seminars")}</h2><div style="margin-top:16px">{seminars()}</div>
    <h3 style="margin-top:36px;font-size:1.1rem">{t("지난 세미나", "Past seminars")}</h3>
    <div data-live="seminars-past" style="margin-top:10px"><p class="none">{t("지난 세미나 기록이 없습니다.", "No past seminars yet.")}</p></div>
    {kv("행사_기본정보", "세미나 안내", "연구소 세미나와 기술 강연 일정은 이곳에 공지됩니다.", "Institute seminars and technical talks are announced here.", "p", ' style="margin-top:14px"')}</section>
  <section id="programs"><h2 class="bar-h">{t("교육 프로그램", "Education programs")}</h2><div style="margin-top:16px;max-width:760px">{programs()}</div>
    {kv("행사_기본정보", "교육 프로그램 안내", "이론교육을 바탕으로 참여기업 현장캠퍼스에서 실무와 연계하는 교육 모델을 운영합니다.", "Our education model links a theory-based curriculum with practice at partner-company field campuses.", "p", ' style="margin-top:18px"')}</section>
</div></div>''', active='events', intro=('세미나와 교육 프로그램 안내입니다.', 'Seminars and education programs.'), introkv='행사_기본정보')

# ======================================================================== NEWS
page('news.html', ('소식', 'News'), f'<div class="page"><div class="wrap" style="max-width:860px;margin-left:0">{news_list(NEWS)}</div></div>'.replace('margin-left:0', 'margin-left:auto;margin-right:auto'), active='news')

# ======================================================================== ABOUT
MISSION = [(('기술', 'Technology'), ('전기차·자율주행차·PAV·UAM을 대상으로 전동 구동 및 자율주행 기술을 개발하고 이전합니다.', 'Develop and transfer electric-drive and autonomous-driving technologies for EVs, autonomous vehicles, PAV and UAM.')), (('인재', 'Talent'), ('학부 3~4학년부터 석·박사까지 R&D 전문인력을 양성하고, 참여기업 현장캠퍼스 교육을 병행합니다.', 'Train R&D professionals from undergraduate years 3–4 through M.S. and Ph.D. level, with field-campus education at partner companies.')), (('네트워크', 'Network'), ('국내 미래자동차 네트워크를 강화하고, 연구와 정책 프로그램 운영으로 글로벌 선도를 지향합니다.', 'Strengthen the domestic future-mobility network and operate research and policy programs toward global leadership.')), (('거점', 'Regional hub'), ('인천 지역 혁신 거점이자 산·학·연 협력 허브 역할을 수행합니다.', 'Serve as a regional innovation base and an industry–academia–research collaboration hub in Incheon.'))]
for h, d in MISSION: seed('연구소소개_미션', ['제목', '제목(영문)', '설명', '설명(영문)'], [h[0], h[1], d[0], d[1]])
mission = ''.join(f'<li><b>{t(*h)}</b><p>{t(*d)}</p></li>' for h, d in MISSION)
page('about.html', ('연구소 소개', 'About Us'), f'''
<div class="page"><div class="wrap">
  <section id="mission"><div class="two">
    <div><h2 class="bar-h">{t("미션", "Mission")}</h2>
      {kv("연구소소개_기본정보", "미션", "정부·민간 협력을 기반으로 전동 구동과 미래 모빌리티 기술을 연구하고, 그 기술을 이끌 인재를 길러 냅니다.", "We research electric drive and future mobility technology on a foundation of government and industry partnership, and train the people who will lead it.", "p", ' class="lead" style="margin-top:14px"')}</div>
    <figure class="figure">{img("opening.jpg", "Joint opening ceremony, December 10, 2024")}{kv("연구소소개_기본정보", "사진 설명", "2024년 12월 10일 연구소 및 산하 센터 합동 개소식", "Joint opening ceremony of the Institute and its centers, December 10, 2024", "figcaption")}</figure>
  </div>
  <ul class="mission" style="margin-top:28px" data-live="mission">{mission}  </ul></section>
  <section id="director"><h2 class="bar-h">{t("연구소장 인사말", "From the Director")}</h2>
    <div class="two" style="margin-top:18px;grid-template-columns:200px 1fr">
      {img("pi-hur.jpg", "Prof. Jin Hur")}
      <div>{kv("연구소소개_기본정보", "인사말", "퓨처모빌리티연구소는 인천을 대표하는 연구기관이자 산학연 협력의 허브로 성장하는 것을 목표로 합니다. 인천대학교도 미래차 지역 혁신 거점 육성을 위해 학교 차원의 지원을 약속했습니다.",
        "The Institute aims to grow into a representative research institution of Incheon and a hub of industry–academia–research collaboration. The University has pledged its support for building a regional innovation base in future mobility.", "p")}
      <p><b>{kv("연구소소개_기본정보", "연구소장", "허진 교수", "Prof. Jin Hur")}</b><br>{kv("연구소소개_기본정보", "연구소장 직함", "연구소장, 인천대학교 대학원장, IEEE Fellow", "Institute Director; Dean of the Graduate School; IEEE Fellow")}</p></div>
    </div></section>
  <section id="history"><h2 class="bar-h">{t("연혁", "History")}</h2>
    <ul class="timeline" data-live="history" style="margin-top:16px">{"".join(f"<li><b>{t(*d)}</b><span>{t(*e)}</span></li>" for d, e in reversed(HISTORY))}</ul></section>
</div></div>''', active='about', crumbs=[], intro=('정부·민간 협력 기반의 전동 구동·미래 모빌리티 대학 연구거점', 'A university research hub for electric drive systems and future mobility'), introkv='연구소소개_기본정보')

# ======================================================================== PEOPLE
people = ''.join(
    f'<div class="person">{pimg(p, n[1], lid)}<h3>{f_name(lab(lid))}</h3><p class="r">{f_title(lab(lid))}<br><a href="lab-{lid}.html">{lab(lid)["abbr"]}</a></p>'
    f'{lf(lid, "bio", t(*bio), "p")}<p class="c">{f_mail(lab(lid))}<br>{f_phone(lab(lid))}<br>{f_loc(lab(lid))}</p></div>'
    for p, n, r, bio, m, lid in FACULTY)
rows = ''.join(f'<tr><td><strong><a href="lab-{L["id"]}.html">{L["abbr"]}</a></strong></td><td>{f_name(L)}</td><td>{f_total(L)}</td><td>{f_comp(L)}</td><td>{f_web(L)}</td></tr>' for L in LABS)
page('people.html', ('교수진', 'Faculty'), f'''
<div class="page"><div class="wrap">
  <section><h2 class="bar-h center">{t("참여 교수", "Institute Faculty")}</h2><div class="people">{people}</div></section>
  <section id="researchers"><h2 class="bar-h center">{t("연구원", "Researchers")}</h2>
    {kv("연구소소개_기본정보", "연구원 안내", "연구실별 구성원 현황입니다. 개별 소개는 각 연구실 웹사이트에서 볼 수 있습니다.", "Members by laboratory. Individual profiles are on each laboratory's website.", "p", ' style="text-align:center;margin:14px auto 20px"')}
    <div class="tbl-wrap"><table class="tbl"><thead><tr><th>{t("연구실", "Laboratory")}</th><th>{t("연구책임자", "Principal investigator")}</th><th>{t("인원", "Members")}</th><th>{t("구성", "Composition")}</th><th>{t("웹사이트", "Website")}</th></tr></thead><tbody>{rows}</tbody></table></div></section>
</div></div>''', active='about', crumbs=[('about.html', ('연구소 소개', 'About Us'))])

# ======================================================================== CENTERS
centers = ''.join(
    f'<tr><td><strong>{t(*name)}</strong></td><td>{fund}</td><td>{t(*role)}</td><td><span class="tag tag-{typ}">{t("정부지원", "Government") if typ == "gov" else t("민간지원", "Industry")}</span></td></tr>'
    for fund, name, role, typ in CENTERS)
page('centers.html', ('산하 센터·협력 기관', 'Centers and Partners'), f'''
<div class="page"><div class="wrap">
  <section><h2 class="bar-h">{t("산하 센터", "Affiliated centers")}</h2>
    <div class="tbl-wrap" style="margin-top:16px"><table class="tbl"><thead><tr><th>{t("센터", "Center")}</th><th>{t("지원기관", "Funding body")}</th><th>{t("역할", "Role")}</th><th>{t("구분", "Type")}</th></tr></thead><tbody data-live="centers">{centers}</tbody></table></div></section>
  <section><h2 class="bar-h center">{t("지원·협력 기관", "Sponsors and partners")}</h2>{partners()}</section>
</div></div>''', active='about', crumbs=[('about.html', ('연구소 소개', 'About Us'))],
     intro=('정부지원 인력양성 센터와 민간지원 연구개발 센터를 운영합니다.', 'Government-funded talent centers and industry-funded R&D centers.'), introkv='연구소소개_기본정보', introkey='센터 소개 문구')

# ======================================================================== CONTACT
C = '연구소소개_연락처'
seed(C, ['항목', '내용', '내용(영문)'], ['바닥글 주소', '(22012) 인천광역시 연수구 아카데미로 119 인천대학교 전기공학과', 'Dept. of Electrical Engineering, Incheon National University, 119 Academy-ro, Yeonsu-gu, Incheon 22012, Korea'])
directory = ''.join(
    f'<tr><td><strong><a href="lab-{L["id"]}.html">{L["abbr"]}</a></strong></td><td>{f_name(L)}</td><td>{f_mail(L)}</td>'
    f'<td style="white-space:nowrap">{f_phone(L)}</td><td>{f_loc(L)}</td><td>{f_web(L)}</td></tr>' for L in LABS)
page('contact.html', ('연락처·오시는 길', 'Contact and Directions'), f'''
<div class="page"><div class="wrap">
  <section><div class="three">
    <div><h3>{t("연구소장", "Institute Director")}</h3><p>{kv(C, "연구소장", "허진 교수", "Prof. Jin Hur")}<br><a href="mailto:jinhur@inu.ac.kr" data-kv="연구소소개_연락처:이메일">{kvp(C, "이메일", "jinhur@inu.ac.kr", "")}</a><br>{kv(C, "전화", "032-835-8432", "+82-32-835-8432")}</p></div>
    <div><h3>{t("주소", "Address")}</h3>{kv(C, "주소", "(22012) 인천광역시 연수구 아카데미로 119<br>인천대학교 전기공학과", "Dept. of Electrical Engineering<br>Incheon National University<br>119 Academy-ro, Yeonsu-gu, Incheon 22012, Republic of Korea", "p")}</div>
    <div><h3>{t("전기공학과 사무실", "Department office")}</h3><p>{kv(C, "학과 사무실", "8호관 216호<br>032-835-8430 / 8922 / 8958", "Bldg. 8, Rm 216<br>+82-32-835-8430 / 8922 / 8958")}<br><a href="https://elec.inu.ac.kr" target="_blank" rel="noopener">elec.inu.ac.kr</a></p></div>
  </div></section>
  <section><h2 class="bar-h">{t("연구실별 연락처", "Laboratory directory")}</h2>
    <div class="tbl-wrap" style="margin-top:16px"><table class="tbl"><thead><tr><th>{t("연구실", "Lab")}</th><th>{t("연구책임자", "Principal investigator")}</th><th>{t("이메일", "Email")}</th><th>{t("전화", "Phone")}</th><th>{t("위치", "Location")}</th><th>{t("웹사이트", "Website")}</th></tr></thead><tbody>{directory}</tbody></table></div></section>
  <section id="visit"><h2 class="bar-h">{t("오시는 길", "Directions")}</h2>
    {kv(C, "오시는 길", "연구실은 인천대학교 송도캠퍼스 8호관(EM Lab, IPCL, ECCC)과 9호관(HPP Lab, ECSL)에 있습니다. 방문 전에 해당 연구실로 미리 연락해 주세요.", "The laboratories are in Building 8 (EM Lab, IPCL, ECCC) and Building 9 (HPP Lab, ECSL) on the INU Songdo campus. Please contact the laboratory before your visit.", "p", ' style="margin-top:14px"')}
    <p><a class="arrow-link" href="https://www.google.com/maps/search/?api=1&query=Incheon+National+University" target="_blank" rel="noopener">{t("지도에서 보기", "Open in Google Maps")}</a></p></section>
</div></div>''', active='about', crumbs=[('about.html', ('연구소 소개', 'About Us'))])

# favicon files (favicon.svg / .ico / apple-touch-icon.png) are copies of the final emblem mark
import json
cfg = {'sheetId': SHEET_ID, 'tabs': TABS,
       'labs': {L['id']: {'abbr': L['abbr'], 'img': IMG + L['hero']} for L in LABS} | {'inst': {'abbr': '연구소', 'img': IMG + HERO_SLIDES[0][0]}}}
(ROOT / 'assets/js/site-config.js').write_text('/* generated by tools/build.py: edit SHEET_ID in tools/content.py */\nwindow.FMRI_CONFIG = ' + json.dumps(cfg, ensure_ascii=False, indent=1) + ';\n', encoding='utf-8')
GUIDE = [['탭', '홈페이지 위치', '작성 방법'], ['홈_기본정보', '홈 첫 화면 문구, 검은 영역 문장, 전주기 설명, 마무리 문구', '내용(국문)과 내용(영문)만 고칩니다. 줄바꿈은 셀 안에서 Alt+Enter(맥은 Option+Enter).'], ['홈_메인사진', '홈 첫 화면 사진 슬라이드', '게시가 Y인 사진만 순서대로 보입니다. 사진은 구글 드라이브 공유 링크.'], ['홈_메인숫자', '홈 검은 영역의 숫자 4개', '숫자, 뒤에 붙는 글자, 설명.'], ['참여안내_기본정보', '참여 안내 페이지 문구, 협력 문의 이메일', ''], ['참여안내_협력방식', '참여 안내 > 기업 협력의 협력 방식 상자', '같은 구분끼리 한 상자로 묶입니다. 한 행이 한 항목입니다.'], ['참여안내_강점', '참여 안내 > 기업 협력 아래 세 칸', '제목과 설명.'], ['연구_기본정보', '연구 분야·연구실 페이지 첫 소개 문구', ''], ['연구_연구분야', '연구 분야 페이지의 네 분야', '같은 분야끼리 묶이고, 한 행이 한 항목입니다. 연구실·사진 링크는 분야의 첫 행에 씁니다.'], ['연구_적용분야', '연구 분야 > 적용 분야', ''], ['연구_연구인프라', '연구 분야 > 연구 인프라', '사진 링크는 드라이브 공유 링크 또는 facility.jpg 같은 파일 이름.'], ['연구_산학협력역량', '연구 분야 > 산학 협력 역량 표', '연구실은 EM Lab, IPCL처럼 약칭을 쉼표로 구분합니다.'], ['연구_연구실', '연구실 이름·분야·소개·대표 사진 (홈, 연구실 목록, 연구실 페이지)', '연구실 칸은 약칭(EM Lab, IPCL, ECCC, HPP Lab, ECSL)을 그대로 둡니다.'], ['연구_연구실상세', '각 연구실 페이지의 연구 방향, 대표 연구, 사진, 주요 논문, 연구 성과, 기타, 연구 인프라', '구분 칸으로 영역을 정하고 한 행에 한 항목을 씁니다. 대표 연구는 묶음(과제명)·부제로, 연구 성과는 묶음에 숫자를 씁니다.'], ['행사_기본정보', '행사 페이지 안내 문구', ''], ['행사_세미나', '홈·행사 페이지의 세미나', '게시가 TRUE인 행만 보입니다.'], ['행사_교육프로그램', '홈·행사 페이지의 교육 프로그램', ''], ['소식_소식', '홈(최신 5건)과 소식 페이지', '게시가 TRUE인 행만 보입니다.'], ['연구소소개_기본정보', '연구소 소개 미션 문장, 인사말, 연구소장, 사진 설명 등', ''], ['연구소소개_미션', '연구소 소개 > 미션 네 칸', ''], ['연구소소개_연혁', '연구소 소개 > 연혁', '위에서부터 순서대로 보입니다.'], ['연구소소개_교수진', '교수진 페이지, 연구실 페이지, 연락처 표', '이름, 직위, 이메일, 전화, 위치, 웹사이트, 사진, 약력.'], ['연구소소개_구성원', '연구실별 인원 수', '박사과정·석사과정·학부연구생 숫자.'], ['연구소소개_산하센터', '산하 센터 표', '구분: 정부지원 또는 민간지원.'], ['연구소소개_협력기관', '홈과 센터 페이지의 지원·협력 기관', '같은 구분끼리 묶입니다.'], ['연구소소개_연락처', '연락처 페이지와 모든 페이지 바닥글의 주소·전화·이메일', ''], [''], ['공통', '(영문) 칸', '영어 화면(ENG)에 나옵니다. 비워 두면 국문이 보입니다.'], ['공통', '탭 이름과 1행 제목', '바꾸지 마세요. 홈페이지가 이 이름으로 내용을 찾습니다.'], ['공통', '빈 탭', '행이 하나도 없으면 홈페이지에 들어 있는 기본 내용이 보입니다.']]
SEED = {'사용 안내': {'head': GUIDE[0], 'rows': GUIDE[1:]}, **SEED}
(ROOT / 'tools/sheet-seed.json').write_text(json.dumps(SEED, ensure_ascii=False, indent=1), encoding='utf-8')

# ---- files search portals read first: robots.txt (crawling allowed) and sitemap.xml (list of every page)
import subprocess
def _lastmod(fn):
    """Date of the page's last committed change, so the sitemap does not change on every build."""
    try:
        d = subprocess.run(['git', 'log', '-1', '--format=%cs', '--', fn], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    except OSError:
        d = ''
    return d
def _sm(fn):
    d = _lastmod(fn)
    pr = '1.0' if fn == 'index.html' else ('0.6' if fn.startswith('lab-') else '0.8')
    return f'  <url><loc>{_url(fn)}</loc>' + (f'<lastmod>{d}</lastmod>' if d else '') + f'<priority>{pr}</priority></url>'
(ROOT / 'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                                  + '\n'.join(_sm(fn) for fn in BUILT) + '\n</urlset>\n', encoding='utf-8')
(ROOT / 'robots.txt').write_text(f'User-agent: *\nAllow: /\n\nSitemap: {SITE_URL}/sitemap.xml\n', encoding='utf-8')
print('built', len(BUILT), 'pages + sitemap.xml, robots.txt')
