"""Home-page cover image of the INU Future Mobility Research Institute.

Glowing line icons of mobility platforms linked to a small electrification node on a dark-navy
perspective grid. Pure SVG, original drawing. Run from the repository root:

    python3 tools/cover/cover.py            # writes assets/img/hero.svg, hero.jpg (2400x1000), hero-1600.jpg

PNG/JPG output needs Python packages `playwright` (with Chromium) and `Pillow`; the SVG is written without them.
To change the picture, edit the LAYOUT section below (positions, sizes, which platforms appear) and run it again.
"""
import math, sys, pathlib, asyncio
W, H = 2400, 1000
ROOT = pathlib.Path(__file__).resolve().parents[2] if len(pathlib.Path(__file__).resolve().parents) > 2 else pathlib.Path('.')
OUT = ROOT / 'assets' / 'img'

# ============================ LAYOUT (edit here) ============================
NODE = (1650, 556)          # centre of the electrification node (x, y) in a 2400 x 1000 picture
# Platforms: (icon, x, y, scale, on_floor, link colour)
#   icon: 'ev' | 'humanoid' | 'amr' | 'drone' | 'sat'
#   x, y: where the icon stands on the floor (on_floor=True) or the bottom of a flying one
#   Keep x above about 1250 so the text box on the left of the page stays clear.
PLACE = [
    ('humanoid', 1330, 700, 0.95, True,  'blue'),
    ('ev',       2050, 712, 1.05, True,  'gold'),
    ('amr',      1770, 872, 0.80, True,  'blue'),
    ('drone',    1395, 250, 0.90, False, 'blue'),
    ('sat',      2010, 205, 0.90, False, 'gold'),
]
# ===========================================================================
LINE = '#CFE2FF'; BLUE = '#5FA8FF'; GOLD = '#F2B705'

def icon_ev(sw):
    return f'''<g fill="none" stroke="{LINE}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round">
<path d="M16,118 C14,104 22,97 42,93 L74,87 C90,68 108,60 130,60 L152,60 C172,60 188,71 200,87 L216,91 C228,94 234,101 234,112 L234,118"/>
<path d="M16,118 H44 M90,118 H158 M204,118 H234"/>
<path d="M88,87 C99,74 112,70 128,70 L150,70 C163,70 173,77 182,87 Z"/>
<circle cx="67" cy="118" r="21"/><circle cx="181" cy="118" r="21"/>
</g><path d="M200,101 H226" stroke="{GOLD}" stroke-width="{sw}" stroke-linecap="round"/>
<circle cx="67" cy="118" r="6" fill="{GOLD}"/><circle cx="181" cy="118" r="6" fill="{GOLD}"/>'''

def icon_humanoid(sw):
    return f'''<g fill="none" stroke="{LINE}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round">
<rect x="82" y="14" width="36" height="34" rx="11"/>
<path d="M90,30 H110"/>
<rect x="74" y="58" width="52" height="58" rx="14"/>
<path d="M74,66 L56,98 L60,124 M126,66 L144,96 L156,112"/>
<path d="M88,116 L84,170 L78,182 M112,116 L118,170 L126,182"/>
</g><circle cx="100" cy="82" r="7" fill="{GOLD}"/>'''

def icon_amr(sw):
    return f'''<g fill="none" stroke="{LINE}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round">
<rect x="20" y="92" width="176" height="40" rx="12"/>
<rect x="44" y="50" width="96" height="42" rx="6"/>
<path d="M44,64 H140"/>
<path d="M162,92 V78 H182 V92"/>
<circle cx="52" cy="140" r="9"/><circle cx="164" cy="140" r="9"/>
<path d="M206,100 a20,20 0 0 1 0,24 M216,92 a32,32 0 0 1 0,40"/>
</g><path d="M34,112 H120" stroke="{GOLD}" stroke-width="{sw}" stroke-linecap="round"/>'''

def icon_drone(sw):
    rot = ''.join(f'<ellipse cx="{x}" cy="{y}" rx="34" ry="9"/><path d="M{x},{y} V{y+12}"/>' for x, y in ((34, 52), (206, 52), (64, 30), (176, 30)))
    return f'''<g fill="none" stroke="{LINE}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round">
<path d="M34,64 L96,82 M206,64 L144,82 M64,42 L98,72 M176,42 L142,72"/>
{rot}
<path d="M92,72 C92,62 104,58 120,58 C136,58 148,62 148,72 L144,96 C140,104 100,104 96,96 Z"/>
<path d="M112,104 V114 M128,104 V114"/>
</g><circle cx="120" cy="84" r="7" fill="{GOLD}"/>'''

def icon_sat(sw):
    def panel(x0):
        return f'<rect x="{x0}" y="62" width="74" height="40" rx="3"/><path d="M{x0+25},62 V102 M{x0+49},62 V102 M{x0},82 H{x0+74}"/>'
    return f'''<g fill="none" stroke="{LINE}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round">
{panel(6)}{panel(160)}
<path d="M80,82 H96 M144,82 H160"/>
<rect x="96" y="58" width="48" height="48" rx="6"/>
<path d="M104,124 a16,16 0 0 0 32,0 Z M120,106 V118"/>
<path d="M120,58 V40"/>
</g><circle cx="120" cy="36" r="6" fill="{GOLD}"/><path d="M106,82 H134" stroke="{GOLD}" stroke-width="{sw}" stroke-linecap="round"/>'''

def node(cx, cy, r):
    """Electrification node: echoes the emblem centre (AC wave through a rotating ring)."""
    s = []
    s.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{LINE}" stroke-width="5"/>')
    for k in range(2):
        a0, a1 = math.radians(-58 + 180 * k), math.radians(58 + 180 * k); rr = r * 0.62
        x0, y0, x1, y1 = cx + rr * math.cos(a0), cy + rr * math.sin(a0), cx + rr * math.cos(a1), cy + rr * math.sin(a1)
        s.append(f'<path d="M{x0:.1f},{y0:.1f} A{rr:.1f},{rr:.1f} 0 0 1 {x1:.1f},{y1:.1f}" fill="none" stroke="{LINE}" stroke-width="6" stroke-linecap="round"/>')
        tx, ty, nx, ny, h = -math.sin(a1), math.cos(a1), math.cos(a1), math.sin(a1), r * 0.16
        s.append(f'<path d="M{x1 - tx*h*0.35 + nx*h*0.8:.1f},{y1 - ty*h*0.35 + ny*h*0.8:.1f} L{x1 + tx*h*0.7:.1f},{y1 + ty*h*0.7:.1f} L{x1 - tx*h*0.35 - nx*h*0.8:.1f},{y1 - ty*h*0.35 - ny*h*0.8:.1f} Z" fill="{LINE}"/>')
    pts = ' '.join(f'{cx + (-r*0.78 + i*r*0.039):.1f},{cy - r*0.26*math.sin(2*math.pi*i/40):.1f}' for i in range(41))
    s.append(f'<polyline points="{pts}" fill="none" stroke="{GOLD}" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/>')
    # stator teeth ring
    for i in range(36):
        a = 2 * math.pi * i / 36
        s.append(f'<line x1="{cx + (r+12)*math.cos(a):.1f}" y1="{cy + (r+12)*math.sin(a):.1f}" x2="{cx + (r+22)*math.cos(a):.1f}" y2="{cy + (r+22)*math.sin(a):.1f}" stroke="{BLUE}" stroke-width="4" stroke-linecap="round" opacity=".8"/>')
    return ''.join(s)

# ---------- floor (perspective grid) and placement helpers
HZ, VPX = 360, 1560                 # horizon line and vanishing point
def floor_y(depth):                 # depth 0 (far) .. 1 (near) -> screen y
    return HZ + (H + 260 - HZ) * depth ** 2

def ring(cx, cy, rx, col=BLUE, op=0.9, sw=3):
    return f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{rx*0.24:.1f}" fill="none" stroke="{col}" stroke-width="{sw}" opacity="{op}"/>'

def build():
    b = []
    b.append('''<defs>
<radialGradient id="sky" cx="0.66" cy="0.45" r="0.75"><stop offset="0" stop-color="#16367a"/><stop offset="0.45" stop-color="#0a1d48"/><stop offset="1" stop-color="#030a1e"/></radialGradient>
<linearGradient id="fade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset="0.25" stop-color="#fff" stop-opacity=".55"/><stop offset="1" stop-color="#fff" stop-opacity="1"/></linearGradient>
<mask id="gridmask"><rect x="0" y="%d" width="%d" height="%d" fill="url(#fade)"/></mask>
<filter id="glow" x="-50%%" y="-50%%" width="200%%" height="200%%"><feGaussianBlur stdDeviation="7" result="b1"/><feGaussianBlur in="SourceGraphic" stdDeviation="2.2" result="b2"/><feMerge><feMergeNode in="b1"/><feMergeNode in="b1"/><feMergeNode in="b2"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<filter id="soft" x="-50%%" y="-50%%" width="200%%" height="200%%"><feGaussianBlur stdDeviation="22"/></filter>
</defs>''' % (HZ, W, H - HZ))
    b.append(f'<rect width="{W}" height="{H}" fill="url(#sky)"/>')
    # stars (upper part only)
    import random; rnd = random.Random(5)
    for _ in range(260):
        x, y = rnd.uniform(0, W), rnd.uniform(0, HZ - 20) ** 1.0 * rnd.uniform(0.3, 1)
        b.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{rnd.choice((0.8, 1, 1.2, 1.8))}" fill="#cfe0ff" opacity="{rnd.uniform(.15, .65):.2f}"/>')
    # perspective grid
    g = []
    for k in range(-30, 31):
        xb = VPX + k * 150
        g.append(f'<line x1="{VPX}" y1="{HZ}" x2="{xb}" y2="{H + 260}"/>')
    for i in range(1, 16):
        y = floor_y(i / 15)
        if y < H: g.append(f'<line x1="0" y1="{y:.1f}" x2="{W}" y2="{y:.1f}"/>')
    b.append(f'<g stroke="#3d64a8" stroke-width="1.4" opacity=".35" mask="url(#gridmask)">{"".join(g)}</g>')
    # soft light pool behind the node
    NX, NY = NODE
    b.append(f'<ellipse cx="{NX}" cy="{NY + 110}" rx="560" ry="160" fill="#2d6fe0" opacity=".18" filter="url(#soft)"/>')

    # ---- layout (edit here) -------------------------------------------------------
    ICON = {  # icon -> (centre x, base y) inside its own 240-wide drawing
        'ev': (icon_ev, 125, 139), 'humanoid': (icon_humanoid, 100, 184), 'amr': (icon_amr, 115, 149),
        'drone': (icon_drone, 120, 116), 'sat': (icon_sat, 120, 140)}
    NFY = NY + 112                       # floor level under the node
    links, rings, icons = [], [], []
    for name, x, y, sc, floor, col in PLACE:
        col = GOLD if col == 'gold' else BLUE
        fn, ox, oy = ICON[name]
        icons.append(f'<g transform="translate({x - ox*sc:.1f},{y - oy*sc:.1f}) scale({sc})" filter="url(#glow)">{fn(5.2)}</g>')
        if floor:
            rings.append(f'<g filter="url(#glow)">{ring(x, y, 150*sc, BLUE, .85)}{ring(x, y, 196*sc, BLUE, .3, 2)}</g>')
            mx, my = (NX + x) / 2, (NFY + y) / 2 + 26
            links.append(f'<path d="M{NX},{NFY} Q{mx:.0f},{my:.0f} {x},{y}" fill="none" stroke="{col}" stroke-width="3.4" stroke-linecap="round" opacity=".95" filter="url(#glow)"/>')
        else:
            rings.append(f'<g filter="url(#glow)">{ring(x, y + 26*sc, 118*sc, BLUE, .45, 2)}</g>')
            cx1, cy1 = NX + (x - NX) * 0.15, NY - 260
            links.append(f'<path d="M{NX + (25 if x > NX else -25)},{NY - 92} C{cx1:.0f},{cy1:.0f} {x:.0f},{y + 170:.0f} {x},{y + 30*sc:.0f}" fill="none" stroke="{col}" stroke-width="3" stroke-dasharray="2 12" stroke-linecap="round" filter="url(#glow)"/>')
    b.extend(links)
    b.append(f'<g filter="url(#glow)">{ring(NX, NFY, 165, BLUE, .6)}{ring(NX, NFY, 215, GOLD, .8, 2.6)}{ring(NX, NFY, 270, BLUE, .22, 2)}</g>')
    b.append(f'<path d="M{NX},{NY + 92} V{NFY}" stroke="{BLUE}" stroke-width="3" stroke-dasharray="2 9" stroke-linecap="round" filter="url(#glow)"/>')
    b.extend(rings)
    b.append(f'<g filter="url(#glow)">{node(NX, NY, 64)}</g>')
    b.extend(icons)
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">{"".join(b)}</svg>'

if __name__ == '__main__':
    svg = build()
    (OUT / 'hero.svg').write_text(svg, encoding='utf-8')
    print('wrote', OUT / 'hero.svg')
    try:
        from playwright.async_api import async_playwright
        from PIL import Image
    except ImportError:
        print('playwright/Pillow not installed: hero.jpg not regenerated (the SVG was written).'); sys.exit(0)
    png = OUT / '_hero_tmp.png'
    async def main():
        async with async_playwright() as p:
            br = await p.chromium.launch(); pg = await br.new_page(viewport={'width': W, 'height': H})
            await pg.goto((OUT / 'hero.svg').as_uri()); await pg.wait_for_timeout(500)
            await pg.screenshot(path=str(png)); await br.close()
    asyncio.run(main())
    im = Image.open(png).convert('RGB'); png.unlink()
    im.save(OUT / 'hero.jpg', quality=88, progressive=True)
    im.resize((1600, 667), Image.LANCZOS).save(OUT / 'hero-1600.jpg', quality=86, progressive=True)
    print('wrote', OUT / 'hero.jpg', 'and hero-1600.jpg')
