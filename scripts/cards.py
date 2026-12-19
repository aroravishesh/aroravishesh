"""Render the tech-stack strip to PNG (desktop + mobile) with headless Chrome.

Run: python scripts/cards.py      (set CHROME if Chrome/Edge isn't found)
Fonts: Space Grotesk + JetBrains Mono (OFL, see FONT-LICENSE.txt). Icons: Simple Icons (CC0, icons/LICENSE.md).
"""
import json
import os
import subprocess
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / 'assets' / 'projects'
CHROME = os.getenv('CHROME') or next((p for p in (
    r'C:\Program Files\Google\Chrome\Application\chrome.exe',
    r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe',
    '/usr/bin/google-chrome', '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome') if Path(p).exists()), 'chrome')
ICONS = json.loads((HERE / 'icons' / 'icons.json').read_text(encoding='utf8'))
TEAL, AMBER = '#5eead4', '#fbbf24'

FONTS = ''.join(
    f"@font-face{{font-family:'{name}';src:url('{(HERE / 'fonts' / file).as_uri()}');font-weight:100 900}}"
    for name, file in (('Grotesk', 'SpaceGrotesk.ttf'), ('Mono', 'JetBrainsMono.ttf')))

BASE = f"""{FONTS}*{{margin:0;box-sizing:border-box}}html,body{{background:transparent}}
body{{font-family:Grotesk,sans-serif;-webkit-font-smoothing:antialiased;color:#f8fafc}}
.card{{position:relative;overflow:hidden;border-radius:20px;height:100%;
 background:radial-gradient(70% 90% at 100% 0%,rgba(109,40,217,.25),transparent 60%),linear-gradient(160deg,#04060f,#0d0f2c 70%,#14103a);
 box-shadow:inset 0 0 0 1.5px rgba(94,234,212,.32)}}
.kicker{{font-family:Mono;font-size:14px;letter-spacing:.12em;color:{TEAL};text-transform:uppercase}}
.title{{font-weight:700;letter-spacing:-.03em;line-height:1}}
.title span{{color:{AMBER};font-weight:500;font-size:.62em;margin-left:.25em;vertical-align:.15em}}
.desc{{color:#a5b4cb;line-height:1.5}}
.metrics{{display:flex;gap:30px}}
.metric b{{display:block;font-weight:700;letter-spacing:-.02em;color:#fff}}
.metric i{{font-style:normal;color:#94a3b8;font-size:14px}}
.chips{{display:flex;gap:8px;flex-wrap:wrap}}
.chip{{font-family:Mono;font-size:13px;color:#cbd5e1;background:rgba(94,234,212,.07);border:1px solid rgba(94,234,212,.25);border-radius:999px;padding:5px 12px}}
.art{{position:absolute}}
"""

STACK = ['python', 'typescript', 'javascript', 'nodedotjs', 'express', 'fastapi', 'react', 'nextdotjs',
         'postgresql', 'mongodb', 'redis', 'langchain', 'scikitlearn', 'docker', 'kubernetes', 'githubactions']


def stack_html(mobile):
    """Clean strip: single-colour icons with quiet labels on one glossy panel. No heading, no tiles."""
    cols = 4 if mobile else 8
    items = []
    for key in STACK:
        ic = ICONS[key]
        items.append(f'<div class="it"><svg viewBox="0 0 24 24"><path fill="#e6edf3" d="{ic["path"]}"/></svg><span>{ic["title"]}</span></div>')
    w = 646 if mobile else 1200
    rows = (len(STACK) + cols - 1) // cols
    cell = 112 if mobile else 118
    h = rows * cell + 48
    css = (f'.panel{{position:relative;overflow:hidden;width:{w}px;height:{h}px;border-radius:22px;'
           'background:linear-gradient(135deg,#060814 0%,#0b0f22 60%,#151a33 100%);box-shadow:inset 0 0 0 1.5px rgba(255,255,255,.12)}'
           '.panel::before{content:"";position:absolute;inset:0;background:linear-gradient(180deg,rgba(255,255,255,.05),transparent 35%)}'
           '.panel::after{content:"";position:absolute;inset:0;background:linear-gradient(110deg,transparent 40%,rgba(255,255,255,.05) 47%,rgba(255,255,255,.09) 50%,rgba(255,255,255,.05) 53%,transparent 60%)}'
           f'.grid{{position:absolute;inset:24px 12px;display:grid;grid-template-columns:repeat({cols},1fr);grid-auto-rows:{cell}px}}'
           '.it{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:14px}'
           f'.it svg{{width:{34 if mobile else 38}px;height:{34 if mobile else 38}px}}'
           f'.it span{{font-family:Grotesk;font-weight:500;font-size:{15 if mobile else 16.5}px;color:#9198a1;letter-spacing:-.01em}}')
    body = f'<div class="panel"><div class="grid">{"".join(items)}</div></div>'
    return w, h, css, body


def render(name, size_css_body):
    w, h, css, body = size_css_body
    html = f'<!doctype html><html><head><meta charset="utf-8"><style>{BASE}{css}body{{width:{w}px;height:{h}px}}</style></head><body>{body}</body></html>'
    with tempfile.TemporaryDirectory() as tmp:
        page = Path(tmp) / 'card.html'
        page.write_text(html, encoding='utf8')
        subprocess.run([CHROME, '--headless=new', '--disable-gpu', '--hide-scrollbars', '--allow-file-access-from-files',
                        '--force-device-scale-factor=2', '--default-background-color=00000000', f'--window-size={w},{h + 120}',
                        '--virtual-time-budget=3000', f'--screenshot={OUT / name}', page.as_uri()],
                       check=True, capture_output=True, timeout=120)
    from PIL import Image  # crop the extra room away (headless Chrome paints a stray block at the window corner)
    im = Image.open(OUT / name)
    im.crop((0, 0, w * 2, h * 2)).save(OUT / name)
    print('wrote', name)


if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True)
    render('tools.png', stack_html(False))
    render('tools-mobile.png', stack_html(True))
