"""Draw text as SVG paths from lettering.json, so it looks the same everywhere GitHub shows the image."""
import json
from html import escape
from pathlib import Path

FONTS = json.loads(Path(__file__).with_name('lettering.json').read_text(encoding='utf8'))


class Pen:
    """Collects glyph <path> defs once and reuses them with <use>."""

    def __init__(self, prefix='t'):
        self.prefix = prefix
        self.defs = {}

    def width(self, value, font='body', size=20, spacing=0):
        f = FONTS[font]
        return sum(f.get(c, f[' '])[0] + spacing for c in str(value)) * size / 1000

    def text(self, x, y, value, font='body', size=20, fill='#fff', anchor='start', spacing=0, extra=''):
        f = FONTS[font]
        w = self.width(value, font, size, spacing)
        if anchor == 'middle':
            x -= w / 2
        elif anchor == 'end':
            x -= w
        pen, uses = 0, []
        for ch in str(value):
            adv, d = f.get(ch, f[' '])
            if d:
                key = f'{self.prefix}{font[0]}{ord(ch)}'
                self.defs[key] = f'<path id="{key}" d="{d}"/>'
                uses.append(f'<use href="#{key}" xlink:href="#{key}" x="{pen}"/>')
            pen += adv + spacing
        return f'<g transform="translate({x:.1f} {y:.1f}) scale({size / 1000:.4f})" fill="{fill}" {extra}>{"".join(uses)}</g>'

    def defs_svg(self):
        return ''.join(self.defs.values())


def svg(w, h, body, pen, style='', title=''):
    """Wrap a scene. Adding #still to the URL (or reduced-motion) freezes every animation."""
    title = escape(title)
    return (f'<svg id="still" xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
            f'viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{title}">'
            f'<title>{title}</title>'
            f'<style>{style}#still:target *{{animation:none!important}}'
            f'@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>'
            f'<defs>{pen.defs_svg()}</defs>{body}</svg>')
