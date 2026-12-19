"""One-off: turn OFL fonts into SVG glyph outlines (lettering.json) so SVGs render without web fonts.

Usage: python scripts/make_lettering.py <SpaceGrotesk[wght].ttf> <JetBrainsMono[wght].ttf>
Fonts: Space Grotesk and JetBrains Mono, both SIL Open Font License 1.1 (see FONT-LICENSE.txt).
"""
import json
import string
import sys
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

CHARS = string.ascii_letters + string.digits + " .,:;!?'\"-_/\\|@#$%&*+=()[]<>~^·•→↗—–"


def outlines(path, weight):
    font = instantiateVariableFont(TTFont(path), {'wght': weight})
    upm = font['head'].unitsPerEm
    scale = 1000 / upm
    cmap, glyphs = font.getBestCmap(), font.getGlyphSet()
    out = {}
    for ch in CHARS:
        name = cmap.get(ord(ch))
        if not name:
            continue
        pen = SVGPathPen(glyphs)
        # flip y so glyphs sit on a baseline at y=0 with the cap height going up (negative y)
        glyphs[name].draw(TransformPen(pen, (scale, 0, 0, -scale, 0, 0)))
        d = pen.getCommands()
        out[ch] = [round(glyphs[name].width * scale), d]
    return out


grotesk, mono = sys.argv[1], sys.argv[2]
data = {
    'display': outlines(grotesk, 700),
    'body': outlines(grotesk, 500),
    'mono': outlines(mono, 500),
}
Path(__file__).with_name('lettering.json').write_text(json.dumps(data, separators=(',', ':')), encoding='utf8')
print({k: len(v) for k, v in data.items()})
