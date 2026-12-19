"""Render the New Delhi night banner (desktop + mobile) and the link buttons. Python 3 only, no packages."""
from pathlib import Path
from random import Random

from lettering import Pen, svg

ASSETS = Path(__file__).resolve().parents[1] / 'assets'
TEAL, CYAN, AMBER, INK = '#5eead4', '#67e8f9', '#fbbf24', '#04060f'
FAR, MID, NEAR = '#1c2152', '#05071a', '#04050f'
BASE = 300   # ground line of the skyline


def sky(w, h, rng, horizon):
    out = [f'''<defs>
<linearGradient id="sky" x2="0" y2="1"><stop stop-color="#02030c"/><stop offset=".38" stop-color="#0b1034"/>
<stop offset=".56" stop-color="#2a1f5c"/><stop offset=".68" stop-color="#7a2f63"/><stop offset=".76" stop-color="#ea580c"/><stop offset="1" stop-color="#ea580c"/></linearGradient>
<radialGradient id="halo"><stop stop-color="#fef3c7" stop-opacity=".22"/><stop offset="1" stop-color="#fef3c7" stop-opacity="0"/></radialGradient>
<filter id="rim" x="-10%" y="-10%" width="120%" height="120%"><feDropShadow dx="0" dy="0" stdDeviation="1.4" flood-color="#5eead4" flood-opacity=".75"/></filter>
<radialGradient id="cityglow" cx=".5" cy="1" r=".6"><stop stop-color="{AMBER}" stop-opacity=".35"/><stop offset="1" stop-color="{AMBER}" stop-opacity="0"/></radialGradient>
<linearGradient id="river" x2="0" y2="1"><stop stop-color="#1c1846"/><stop offset="1" stop-color="#03040f"/></linearGradient>
<linearGradient id="veil"><stop stop-color="#02030a" stop-opacity=".8"/><stop offset=".42" stop-color="#02030a" stop-opacity=".35"/><stop offset=".62" stop-color="#02030a" stop-opacity="0"/></linearGradient>
<radialGradient id="flame"><stop stop-color="#fde68a"/><stop offset=".4" stop-color="{AMBER}" stop-opacity=".7"/><stop offset="1" stop-color="{AMBER}" stop-opacity="0"/></radialGradient>
<mask id="crescent"><rect width="{w}" height="{h}" fill="#fff"/><circle cx="{w - 80}" cy="62" r="25" fill="#000"/></mask>
</defs>
<rect width="{w}" height="{horizon}" fill="url(#sky)"/>
<ellipse cx="{w * .62:.0f}" cy="{horizon}" rx="{w * .55:.0f}" ry="120" fill="url(#cityglow)"/>''']
    for i in range(int(w * horizon / 1500)):
        x, y = rng.uniform(0, w), rng.uniform(0, horizon * .62)
        out.append(f'<circle class="tw" style="animation-delay:-{i % 41 / 10}s" cx="{x:.0f}" cy="{y:.0f}" r="{rng.choice([.5, .7, .9, 1.2])}" fill="#fff" opacity="{rng.uniform(.3, .95):.2f}"/>')
    # crescent moon with a soft halo
    out.append(f'<circle cx="{w - 92}" cy="70" r="70" fill="url(#halo)"/><circle cx="{w - 92}" cy="70" r="27" fill="#fef3c7" mask="url(#crescent)"/>')
    out.append(f'<path class="meteor" d="M{w * .5:.0f} 30l130 -36 -128 39Z" fill="#fff" opacity="0"/>')
    return ''.join(out)


def windows(rng, x0, x1, top, base, density=.5):
    out = []
    for x in range(int(x0) + 4, int(x1) - 4, 7):
        for y in range(int(top) + 6, base - 6, 9):
            if rng.random() < density:
                colour = rng.choice([AMBER, AMBER, '#fde68a', '#fed7aa', TEAL])
                cls = ' class="win"' if rng.random() < .25 else ''
                out.append(f'<rect{cls} style="animation-delay:-{rng.uniform(0, 7):.1f}s" x="{x}" y="{y}" width="3" height="4" fill="{colour}" opacity="{rng.uniform(.45, .95):.2f}"/>')
    return out


def skyline(rng):
    out = []
    add = out.append
    # far city: towers with lit windows and a few aviation lights
    x = 430
    while x < 1200:
        bw, bh = rng.randint(22, 50), rng.randint(18, 72)
        add(f'<rect x="{x}" y="{BASE - bh}" width="{bw}" height="{bh}" fill="{FAR}"/>')
        out += windows(rng, x, x + bw, BASE - bh, BASE, .32)
        if bh > 62:
            add(f'<circle class="blink" style="animation-delay:-{rng.uniform(0, 2):.1f}s" cx="{x + bw / 2:.0f}" cy="{BASE - bh - 3}" r="1.8" fill="#f87171"/>')
        x += bw + rng.randint(2, 10)

    add('<g filter="url(#rim)">')
    # Qutub Minar: tapered, fluted tower with balconies
    cx, top = 640, 88
    def half(y):
        return 8 + 9 * (y - top) / (BASE - top)
    add(f'<path fill="{MID}" d="M{cx - half(BASE):.1f} {BASE}L{cx - half(top):.1f} {top}h{2 * half(top):.1f}L{cx + half(BASE):.1f} {BASE}Z"/>')
    for y in (248, 200, 158, 122):
        hw = half(y) + 4
        add(f'<rect x="{cx - hw:.1f}" y="{y}" width="{2 * hw:.1f}" height="4" fill="{MID}"/>')
        add(f'<path d="M{cx - hw + 2:.1f} {y + 6}h{2 * hw - 4:.1f}" stroke="{AMBER}" stroke-opacity=".35" stroke-dasharray="1.5 2.5"/>')
    for k in (-1, 0, 1):  # flutes
        add(f'<path d="M{cx + k * 5} {BASE}L{cx + k * 2.6:.1f} {top + 4}" stroke="#1d2260" stroke-width="1"/>')
    add(f'<path fill="{MID}" d="M{cx - 9} {top}q9 -16 18 0Z"/><path d="M{cx} {top - 8}v-8" stroke="{MID}" stroke-width="2"/>')

    # India Gate: arch with attic and the eternal flame
    gx = 840
    add(f'<path fill="{MID}" fill-rule="evenodd" d="M{gx - 60} {BASE}V{BASE - 108}H{gx + 60}V{BASE}Z'
        f'M{gx - 21} {BASE}V{BASE - 66}A21 21 0 0 1 {gx + 21} {BASE - 66}V{BASE}Z"/>')
    add(f'<rect x="{gx - 66}" y="{BASE - 116}" width="132" height="9" fill="{MID}"/>')
    add(f'<rect x="{gx - 44}" y="{BASE - 132}" width="88" height="16" fill="{MID}"/>')
    add(f'<rect x="{gx - 26}" y="{BASE - 142}" width="52" height="10" fill="{MID}"/>')
    add(f'<path fill="{MID}" d="M{gx - 16} {BASE - 142}a16 7 0 0 1 32 0Z"/>')
    add(f'<path d="M{gx - 52} {BASE - 96}h104" stroke="#1d2260"/><path d="M{gx - 52} {BASE - 82}h104" stroke="#1d2260"/>')
    add(f'<circle class="flame" cx="{gx}" cy="{BASE - 6}" r="12" fill="url(#flame)"/>')

    # Lotus Temple: overlapping marble petals
    lx = 1010
    for layer, (shade, lift) in enumerate([('#0b0e2a', 0), (MID, 8)]):
        for i in range(-3, 4):
            px = lx + i * 19
            tip = BASE - 64 + abs(i) * 7 + lift
            add(f'<path fill="{shade}" stroke="#2a3078" stroke-opacity=".7" d="M{px - 24} {BASE}Q{px - 10} {tip + 18} {px + i * 2} {tip}Q{px + 10} {tip + 18} {px + 24} {BASE}Z"/>')
    add(f'<rect x="{lx - 86}" y="{BASE - 8}" width="172" height="8" fill="{MID}"/>')

    # Humayun's Tomb style dome with chhatris, far right
    hx = 1150
    add(f'<rect x="{hx - 40}" y="{BASE - 40}" width="80" height="40" fill="{MID}"/>')
    add(f'<path fill="{MID}" d="M{hx - 22} {BASE - 40}v-12q0 -30 22 -38q22 8 22 38v12Z"/><path d="M{hx} {BASE - 90}v-9" stroke="{MID}" stroke-width="2"/>')
    for k in (-1, 1):
        add(f'<path fill="{MID}" d="M{hx + k * 32 - 7} {BASE - 40}v-6q7 -9 14 0v6Z"/>')
    for k in (-24, -8, 8, 24):
        add(f'<path fill="#05071a" d="M{hx + k - 4} {BASE}v-16a4 4 0 0 1 8 0v16Z"/>')

    add('</g>')
    # elevated flyover with streaming headlights and tail lights
    add(f'<rect x="400" y="{BASE + 6}" width="800" height="9" fill="{NEAR}"/>')
    for px in range(430, 1200, 64):
        add(f'<rect x="{px}" y="{BASE + 15}" width="6" height="14" fill="{NEAR}"/>')
    for k, (colour, y, speed, gap) in enumerate([(f'#fef3c7', BASE + 8, 7, 37), (AMBER, BASE + 9.5, 9, 53),
                                                  ('#ef4444', BASE + 12, 8, 41), ('#f87171', BASE + 13.5, 11, 61)]):
        direction = 'lane-r' if k < 2 else 'lane-l'
        add(f'<path class="{direction}" style="animation-duration:{speed}s" d="M400 {y}H1200" stroke="{colour}" stroke-width="1.6" stroke-linecap="round" stroke-dasharray="{rng.randint(9, 18)} {gap} {rng.randint(5, 12)} {gap + 20}"/>')
    return ''.join(out)


def river(rng, y0, h):
    out = [f'<rect x="0" y="{y0}" width="1200" height="{h - y0}" fill="url(#river)"/>']
    # reflections: light streaks below the lit skyline, brightest under the monuments
    for i in range(190):
        x = rng.uniform(420, 1200)
        y = rng.uniform(y0 + 3, h - 4)
        near = min(abs(x - 640), abs(x - 840), abs(x - 1010)) < 40
        colour = AMBER if rng.random() < .7 else TEAL
        op = rng.uniform(.25, .6) if near else rng.uniform(.06, .22)
        out.append(f'<path class="ripple" style="animation-delay:-{i % 9 / 2}s" d="M{x:.0f} {y:.0f}h{rng.randint(4, 26)}" stroke="{colour}" stroke-opacity="{op:.2f}" stroke-width="1.2"/>')
    return ''.join(out)


def kites(spots):
    out = []
    for i, (x, y, colour, size) in enumerate(spots):
        s = size
        out.append(f'<g class="kite" style="animation-delay:-{i * 1.7:.1f}s;animation-duration:{5 + i}s">'
                   f'<path d="M{x} {y + s * 1.2}q-{s * 3} {s * 4} -{s * 1.5} {s * 9}t-{s * 2} {s * 8}" fill="none" stroke="#cbd5e1" stroke-opacity=".35" stroke-width=".8"/>'
                   f'<path d="M{x} {y - s * 1.3}L{x + s} {y}L{x} {y + s * 1.3}L{x - s} {y}Z" fill="{colour}"/>'
                   f'<path d="M{x} {y - s * 1.3}V{y + s * 1.3}M{x - s} {y}H{x + s}" stroke="#0a0d27" stroke-opacity=".5" stroke-width=".8"/>'
                   f'<path d="M{x} {y + s * 1.3}l-3 6 6 0Z" fill="{colour}" opacity=".8"/></g>')
    return ''.join(out)


def plane(w):
    return (f'<g class="plane"><path d="M0 0h14l3 -2h3l-2 2h4" stroke="#94a3b8" stroke-width="1.2" fill="none"/>'
            f'<circle class="blink" cx="0" cy="0" r="1.6" fill="#f87171"/><circle class="blink2" cx="20" cy="-1" r="1.4" fill="#fff"/></g>')


STYLE = """@keyframes tw{50%{opacity:.15}}
@keyframes win{0%,40%{opacity:.9}45%,70%{opacity:.1}75%,100%{opacity:.9}}
@keyframes blink{0%,60%{opacity:0}65%,80%{opacity:1}85%,100%{opacity:0}}
@keyframes flame{50%{transform:scale(1.25);opacity:.75}}
@keyframes laneR{to{stroke-dashoffset:-400}}
@keyframes laneL{to{stroke-dashoffset:400}}
@keyframes ripple{50%{transform:translateX(8px);opacity:.4}}
@keyframes kite{0%,100%{transform:rotate(-7deg) translate(0,0)}50%{transform:rotate(7deg) translate(6px,-5px)}}
@keyframes fly{from{transform:translate(1260px,46px)}to{transform:translate(380px,22px)}}
@keyframes fall{0%,72%{opacity:0;transform:none}74%{opacity:.9}84%,100%{opacity:0;transform:translate(-320px,90px)}}
@keyframes blinkc{50%{opacity:0}}
.tw{animation:tw 3.9s ease-in-out infinite}
.win{animation:win 7s steps(1) infinite}
.blink{animation:blink 1.6s infinite}.blink2{animation:blink 1.6s .8s infinite}
.flame{transform-box:fill-box;transform-origin:center;animation:flame 1.4s ease-in-out infinite}
.lane-r{animation:laneR linear infinite}.lane-l{animation:laneL linear infinite}
.ripple{animation:ripple 3.2s ease-in-out infinite}
.kite{transform-box:fill-box;transform-origin:50% 0;animation:kite ease-in-out infinite}
.plane{animation:fly 26s linear infinite}
.meteor{animation:fall 11s linear infinite}
.cursor{animation:blinkc 1.1s steps(1) infinite}
"""


def scene(w, h, transform, text, seed, veil=True, horizon=None):
    rng = Random(seed)
    horizon = horizon or h
    parts = [sky(w, h, rng, horizon), plane(w)]
    city = skyline(rng) + river(rng, BASE + 15, BASE + 100)
    spots = [(760, 52, '#f472b6', 9), (955, 84, AMBER, 8), (1075, 150, TEAL, 7), (560, 40, '#a78bfa', 7)]
    city = kites(spots) + city
    parts.append(f'<g transform="{transform}">{city}</g>' if transform else city)
    if veil:
        parts.append(f'<rect width="{w}" height="{h}" fill="url(#veil)"/>')
    parts.append(text)
    return ''.join(parts)

def text_block(x, y, scale=1.0, center=False):
    """Just the name and role: no prompt line, no sub-line."""
    s = scale
    anchor = 'middle' if center else 'start'
    return (PEN.text(x, y + 92 * s, 'Vishesh Arora', 'display', 88 * s, '#ffffff', anchor, spacing=-12)
            + PEN.text(x, y + 150 * s, 'Backend & AI engineer', 'body', 32 * s, '#e0e7ff', anchor))

PEN = Pen('b')
desktop = scene(1200, 400, '', text_block(72, 104), 7)
(ASSETS / 'banner.svg').write_text(svg(1200, 400, desktop, PEN, STYLE, 'Vishesh Arora — Backend & AI engineer, New Delhi'), encoding='utf8')

PEN = Pen('m')
# mobile: text on top, the skyline (x 430-1200) scaled to fit below it
k = 646 / 770
mobile = scene(646, 560, f'translate({-430 * k:.1f} {560 - 400 * k:.1f}) scale({k:.4f})', text_block(323, 70, .78, center=True), 11, veil=False, horizon=560)
(ASSETS / 'banner-mobile.svg').write_text(svg(646, 560, mobile, PEN, STYLE, 'Vishesh Arora — Backend & AI engineer, New Delhi'), encoding='utf8')


def button(name, label, icon):
    pen = Pen('k')
    tw = pen.width(label, 'body', 15)
    w = int(tw + 58)
    body = (f'<rect x=".5" y=".5" width="{w - 1}" height="35" rx="18" fill="#070b1a" stroke="{TEAL}" stroke-opacity=".55"/>'
            f'<g transform="translate(15 9)" fill="{TEAL}">{icon}</g>'
            + pen.text(41, 23.5, label, 'body', 15, '#e2e8f0'))
    (ASSETS / f'{name}.svg').write_text(svg(w, 36, body, pen, '', label), encoding='utf8')


# 18x18 icons drawn by hand
button('linkedin', 'LinkedIn', '<rect width="18" height="18" rx="3"/><path fill="#070b1a" d="M4 7h2.6v7H4zM5.3 3.4a1.5 1.5 0 1 1 0 3 1.5 1.5 0 0 1 0-3zM8.2 7h2.5v1c.4-.7 1.3-1.2 2.4-1.2 2.2 0 2.7 1.4 2.7 3.3V14h-2.6v-3.4c0-.9 0-1.9-1.2-1.9s-1.3.9-1.3 1.8V14H8.2z"/>')
button('email', 'Email', '<rect y="2" width="18" height="14" rx="2.5" fill="none" stroke="currentColor" stroke-width="2" style="color:#5eead4"/><path d="M1.5 4.5 9 10l7.5-5.5" fill="none" stroke="#5eead4" stroke-width="2"/>')
button('projects', 'Projects', '<circle cx="9" cy="9" r="3.2"/><ellipse cx="9" cy="9" rx="8.3" ry="3.4" fill="none" stroke="#5eead4" stroke-width="1.6" transform="rotate(-25 9 9)"/>')
print('banner + buttons written')
