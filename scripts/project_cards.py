"""Render the project cards as animated SVGs: 4 real screenshots flip through a browser frame.

Screenshots live in scripts/shots/<key>-1.png ... <key>-4.png (cropped captures of the running apps).
Run: python scripts/project_cards.py   (needs Pillow)
"""
import base64
import io
from pathlib import Path

from PIL import Image

from lettering import Pen, svg

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / 'assets' / 'projects'
TEAL, AMBER = '#5eead4', '#fbbf24'
SLIDE = 4.0          # seconds per screenshot
FLIP = .45           # seconds for the flip

PROJECTS = [
    dict(key='civic', no='01', kind='CIVIC-TECH PLATFORM', title='Civic Pulse',
         desc='Citizens report street problems with a photo and a pin. AI classifies and de-duplicates reports, and city staff get a prioritised, SLA-tracked work queue. I led development as top contributor.',
         metrics=[('94.7%', 'photo classification'), ('134', 'API operations'), ('1,100+', 'automated tests')],
         chips=['FastAPI', 'PostGIS', 'Celery', 'CLIP', 'Next.js'], url='civic-pulse'),
    dict(key='insure', no='02', kind='MULTIMODAL RAG', title='Insure AI',
         desc='Ask questions about insurance policies and medical bills. Multimodal RAG over OCR-scanned PDFs with hybrid retrieval, guardrails, LLM failover and built-in evaluation.',
         metrics=[('11', 'API endpoints'), ('Hybrid', 'BM25 + vector search'), ('K8s', 'autoscaled deploy')],
         chips=['FastAPI', 'ChromaDB', 'Groq', 'Docker', 'Kubernetes'], url='insure-ai.hf.space'),
    dict(key='astro', no='03', kind='ML · FULL STACK', title='Astro Shield',
         desc='Predicts space-debris size, orbital decay and collision risk from Keplerian orbital elements, with a 3D orbit dashboard, real-time alerts and a PuLP route optimiser.',
         metrics=[('0.97', 'ROC AUC on risk'), ('14K+', 'Space-Track records'), ('3', 'ML models served')],
         chips=['Flask', 'scikit-learn', 'Socket.IO', 'Three.js', 'React'], url='astro-shield'),
]


def edge_colour(path):
    im = Image.open(path).convert('RGB')
    w, h = im.size
    px = [im.getpixel((x, y)) for x, y in ((2, 2), (w - 3, 2), (2, h - 3), (w - 3, h - 3), (w // 2, 2), (w // 2, h - 3))]
    return '#%02x%02x%02x' % tuple(sorted(c[i] for c in px)[len(px) // 2] for i in range(3))


def jpeg(path, width=1100):
    im = Image.open(path).convert('RGB')
    im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, 'JPEG', quality=80, optimize=True, progressive=True)
    return 'data:image/jpeg;base64,' + base64.b64encode(buf.getvalue()).decode()


def wrap(pen, text, font, size, width):
    lines, line = [], ''
    for word in text.split():
        trial = f'{line} {word}'.strip()
        if pen.width(trial, font, size) > width and line:
            lines.append(line)
            line = word
        else:
            line = trial
    return lines + [line]


def frame(pen, p, x, y, w, h):
    """Browser window with the 4 screenshots flipping in turn."""
    bar = 30
    out = [f'<g transform="translate({x} {y})">',
           f'<rect width="{w}" height="{h}" rx="14" fill="#0d1117" stroke="{TEAL}" stroke-opacity=".35"/>',
           f'<path d="M0 {bar}H{w}" stroke="#ffffff" stroke-opacity=".08"/>']
    for k, c in enumerate(('#f87171', AMBER, '#34d399')):
        out.append(f'<circle cx="{18 + k * 16}" cy="{bar / 2}" r="5" fill="{c}" opacity=".85"/>')
    out.append(f'<rect x="{w / 2 - 120}" y="7" width="240" height="16" rx="8" fill="#161b22"/>')
    out.append(pen.text(w / 2, 19, p['url'], 'mono', 10.5, '#8b949e', 'middle'))
    iw, ih = w - 16, h - bar - 8
    out.append(f'<clipPath id="clip-{p["key"]}"><rect x="8" y="{bar}" width="{iw}" height="{ih}" rx="8"/></clipPath>')
    out.append(f'<g clip-path="url(#clip-{p["key"]})"><rect x="8" y="{bar}" width="{iw}" height="{ih}" fill="#0b0e14"/>')
    total = SLIDE * 4
    for i in range(4):
        shot = HERE / 'shots' / f'{p["key"]}-{i + 1}.png'
        src, bg = jpeg(shot), edge_colour(shot)
        delay = i * SLIDE - total
        out.append(f'<g class="slide" style="animation-delay:{delay:.2f}s;transform-origin:{w / 2:.0f}px {bar + ih / 2:.0f}px">'
                   f'<rect x="8" y="{bar}" width="{iw}" height="{ih}" fill="{bg}"/>'
                   f'<image x="14" y="{bar + 6}" width="{iw - 12}" height="{ih - 12}" preserveAspectRatio="xMidYMid meet" href="{src}" xlink:href="{src}"/></g>')
    out.append('</g>')
    # progress dots
    for i in range(4):
        cx = w / 2 + (i - 1.5) * 18
        out.append(f'<circle cx="{cx:.1f}" cy="{h + 18}" r="4" fill="#334155"/>'
                   f'<circle class="dot" style="animation-delay:{i * SLIDE - total:.2f}s" cx="{cx:.1f}" cy="{h + 18}" r="4" fill="{TEAL}"/>')
    out.append('</g>')
    return ''.join(out)


def text_side(pen, p, x, y, width, title_size=50):
    out = [pen.text(x, y, f'{p["no"]}  ·  {p["kind"]}', 'mono', 13, TEAL, spacing=60)]
    out.append(pen.text(x, y + 56, p['title'], 'display', title_size, '#fff', spacing=-14))
    tw = pen.width(p['title'], 'display', title_size, -14)
    out.append(pen.text(x + tw + 10, y + 46, '↗', 'body', 26, AMBER))
    yy = y + 98
    for line in wrap(pen, p['desc'], 'body', 17, width):
        out.append(pen.text(x, yy, line, 'body', 17, '#a5b4cb'))
        yy += 26
    yy += 22
    mx = x
    for value, label in p['metrics']:
        out.append(pen.text(mx, yy, value, 'display', 26, '#fff', spacing=-8))
        out.append(pen.text(mx, yy + 22, label, 'body', 13, '#94a3b8'))
        mx += max(pen.width(value, 'display', 26, -8), pen.width(label, 'body', 13)) + 30
    yy += 52
    cx = x
    for chip in p['chips']:
        cw = pen.width(chip, 'mono', 12) + 24
        if cx + cw > x + width:
            cx, yy = x, yy + 36
        out.append(f'<rect x="{cx:.1f}" y="{yy:.1f}" width="{cw:.1f}" height="26" rx="13" fill="{TEAL}" fill-opacity=".07" stroke="{TEAL}" stroke-opacity=".3"/>')
        out.append(pen.text(cx + 12, yy + 17.5, chip, 'mono', 12, '#cbd5e1'))
        cx += cw + 8
    return ''.join(out), yy + 26


STYLE = f'''@keyframes flip{{0%{{transform:scaleX(0)}}{FLIP / SLIDE / 4 * 100:.2f}%{{transform:scaleX(1)}}
{(SLIDE - FLIP) / (SLIDE * 4) * 100:.2f}%{{transform:scaleX(1)}}{SLIDE / (SLIDE * 4) * 100:.2f}%,100%{{transform:scaleX(0)}}}}
@keyframes dot{{0%,{SLIDE / (SLIDE * 4) * 100 - .5:.2f}%{{opacity:1}}{SLIDE / (SLIDE * 4) * 100:.2f}%,100%{{opacity:0}}}}
.slide{{animation:flip {SLIDE * 4}s ease-in-out infinite}}.dot{{opacity:0;animation:dot {SLIDE * 4}s linear infinite}}
#still:target .slide{{transform:none}}#still:target .slide~.slide{{display:none}}'''


def background(w, h):
    return (f'<defs><linearGradient id="cbg" x2=".3" y2="1"><stop stop-color="#04060f"/><stop offset="1" stop-color="#121035"/></linearGradient>'
            f'<radialGradient id="cneb" cx="1" cy="0" r=".8"><stop stop-color="#6d28d9" stop-opacity=".22"/><stop offset="1" stop-color="#6d28d9" stop-opacity="0"/></radialGradient></defs>'
            f'<rect x=".75" y=".75" width="{w - 1.5}" height="{h - 1.5}" rx="20" fill="url(#cbg)" stroke="{TEAL}" stroke-opacity=".3" stroke-width="1.5"/>'
            f'<rect x=".75" y=".75" width="{w - 1.5}" height="{h - 1.5}" rx="20" fill="url(#cneb)"/>')


def desktop(p):
    pen = Pen('c' + p['key'][0])
    w, h = 1200, 440
    text, _ = text_side(pen, p, 46, 62, 500)
    body = background(w, h) + frame(pen, p, 580, 30, 590, 360) + text
    return svg(w, h, body, pen, STYLE, f'{p["title"]}: {p["desc"]}')


def mobile(p):
    pen = Pen('m' + p['key'][0])
    w = 646
    fh = 400
    text, end = text_side(pen, p, 34, fh + 110, 578, 46)
    h = int(end + 34)
    body = background(w, h) + frame(pen, p, 20, 22, 606, fh) + text
    return svg(w, h, body, pen, STYLE, f'{p["title"]}: {p["desc"]}')


if __name__ == '__main__':
    import sys
    keys = sys.argv[1:] or [p['key'] for p in PROJECTS]
    for p in PROJECTS:
        if p['key'] not in keys:
            continue
        (OUT / f'{p["key"]}.svg').write_text(desktop(p), encoding='utf8')
        (OUT / f'{p["key"]}-mobile.svg').write_text(mobile(p), encoding='utf8')
        print('wrote', p['key'], round((OUT / f'{p["key"]}.svg').stat().st_size / 1024), 'KB')
