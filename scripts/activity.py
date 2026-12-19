"""Render the last year of GitHub contributions as two SVGs (desktop + mobile).

A satellite sweeps the calendar week by week and collects each active day as it passes.
Needs the `gh` CLI with a token (GH_TOKEN in Actions). Run: python scripts/activity.py
"""
import json
import os
import subprocess
from datetime import date
from pathlib import Path

from lettering import Pen, svg

LOGIN = os.getenv('GITHUB_REPOSITORY_OWNER', 'aroravishesh')
QUERY = '''query($login:String!){user(login:$login){contributionsCollection{contributionCalendar{
totalContributions weeks{contributionDays{date contributionCount}}}}}}'''
ASSETS = Path(__file__).resolve().parents[1] / 'assets'
LEVELS = ('#141a33', '#134e4a', '#0f766e', '#14b8a6', '#5eead4')
TEAL, AMBER = '#5eead4', '#fbbf24'
MONTHS = 'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split()
STEP = 0.06    # seconds per cell
TRAVEL = 0.9   # share of the loop spent moving; the rest is a pause before it starts again


def fetch():
    raw = subprocess.check_output(['gh', 'api', 'graphql', '-f', f'query={QUERY}', '-f', f'login={LOGIN}'], timeout=60)
    data = json.loads(raw)
    if data.get('errors'):
        raise RuntimeError(data['errors'])
    cal = data['data']['user']['contributionsCollection']['contributionCalendar']
    days = [(date.fromisoformat(d['date']), d['contributionCount']) for w in cal['weeks'] for d in w['contributionDays']]
    if len(days) < 360 or sum(n for _, n in days) != cal['totalContributions']:
        raise ValueError('Incomplete calendar from GitHub; keeping the previous image.')
    return days


def streaks(counts):
    run = best = 0
    for n in (counts if counts[-1] else counts[:-1]):  # nothing yet today keeps the streak alive
        run = run + 1 if n else 0
        best = max(best, run)
    cur = 0
    for n in reversed(counts if counts[-1] else counts[:-1]):
        if not n:
            break
        cur += 1
    return cur, best


def thresholds(counts):
    """Upper bounds for levels 1-3 from quartiles of active days, so the legend can show real ranges."""
    nz = sorted(n for n in counts if n)
    if not nz:
        return [1, 2, 3]
    q = [nz[min(len(nz) - 1, int(len(nz) * f))] for f in (.25, .5, .75)]
    out = []
    for v in q:
        out.append(max(v, (out[-1] + 1) if out else 1))
    return out


def level(n, cuts):
    if n == 0:
        return 0
    return 1 + sum(n > c for c in cuts)


def legend_labels(cuts):
    a, b, c = cuts
    rng = lambda lo, hi: str(lo) if lo == hi else f'{lo}–{hi}'
    return ['0', rng(1, a), rng(a + 1, b), rng(b + 1, c), f'{c + 1}+']


# 26x26 line icons
ICONS = {
    'commits': '<circle cx="13" cy="13" r="5"/><path d="M0 13h8M18 13h8"/>',
    'days': '<rect x="2" y="4" width="22" height="20" rx="3"/><path d="M2 10h22M8 1v6M18 1v6M7 15h3M12 15h3M17 15h3M7 19h3M12 19h3"/>',
    'streak': '<path d="M13 2c1 5 7 7 7 14a7 7 0 0 1-14 0c0-4 3-5 3-9 2 2 2 4 2 5 2-2 2-6 2-10z"/>',
    'best': '<path d="M7 3h12v7a6 6 0 0 1-12 0zM7 6H2c0 4 2 6 5 6M19 6h5c0 4-2 6-5 6M13 16v5M8 24h10"/>',
}


def satellite():
    return (f'<g class="sat"><circle r="9" fill="{TEAL}" opacity=".18"/>'
            f'<rect x="-11" y="-2.5" width="7" height="5" fill="#93c5fd"/><rect x="4" y="-2.5" width="7" height="5" fill="#93c5fd"/>'
            f'<rect x="-3.5" y="-3.5" width="7" height="7" rx="1.5" fill="#f8fafc"/><circle r="1.6" fill="{AMBER}"/></g>')


def render(days, mobile=False):
    pen = Pen('a')
    counts = [n for _, n in days]
    cuts = thresholds(counts)
    current, best = streaks(counts)
    active = sum(n > 0 for n in counts)
    total = sum(counts)
    start = days[0][0]
    offset = (start.weekday() + 1) % 7          # GitHub weeks start on Sunday
    weeks = (offset + len(days) + 6) // 7
    blocks = 2 if mobile else 1
    cols = (weeks + blocks - 1) // blocks
    w = 646 if mobile else 1200
    pitch = 19.5 if mobile else 1040 / weeks
    cell = pitch - 4
    gx = 66 if mobile else 108
    gy0 = 300 if mobile else 196
    block_h = 7 * pitch + 44
    foot = (110 if mobile else 64)
    h = int(gy0 + blocks * block_h + foot)
    steps = weeks * 7
    dur = steps * STEP / TRAVEL
    out = []
    add = out.append

    add(f'''<defs><linearGradient id="bg" x2=".3" y2="1"><stop stop-color="#04060f"/><stop offset="1" stop-color="#121035"/></linearGradient>
<radialGradient id="neb" cx=".85" cy="0" r=".7"><stop stop-color="#6d28d9" stop-opacity=".22"/><stop offset="1" stop-color="#6d28d9" stop-opacity="0"/></radialGradient></defs>
<rect x=".75" y=".75" width="{w - 1.5}" height="{h - 1.5}" rx="20" fill="url(#bg)" stroke="#ffffff" stroke-opacity=".12" stroke-width="1.5"/>
<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="18" fill="url(#neb)"/>''')

    stats = [('commits', f'{total:,}', 'Contributions'), ('days', str(active), 'Active days'),
             ('streak', f'{current}', 'Current streak'), ('best', f'{best}', 'Longest streak')]
    for i, (key, value, label) in enumerate(stats):
        if mobile:
            sx, sy = 60 + (i % 2) * 300, 64 + (i // 2) * 102
        else:
            sx, sy = 58 + i * 280, 72
            if i:
                add(f'<path d="M{sx - 30} 52v76" stroke="#fff" stroke-opacity=".1"/>')
        add(f'<g transform="translate({sx} {sy}) scale(1.6)" fill="none" stroke="{TEAL}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">{ICONS[key]}</g>')
        add(pen.text(sx + 62, sy + 30, value, 'display', 44, '#f8fafc', spacing=-10))
        if key in ('streak', 'best'):
            vx = sx + 62 + pen.width(value, 'display', 44, -10) + 8
            add(pen.text(vx, sy + 30, 'day' if value == '1' else 'days', 'body', 20, '#cbd5e1'))
        add(pen.text(sx + 62, sy + 62, label, 'body', 18, '#94a3b8'))
    line_y = gy0 - 52
    add(f'<path d="M36 {line_y}H{w - 36}" stroke="#fff" stroke-opacity=".1"/>')

    def pos(col, row):
        b = col // cols
        return gx + (col % cols) * pitch, gy0 + b * block_h + row * pitch

    # months and weekday labels
    seen = set()
    for i, (d, _) in enumerate(days):
        col = (i + offset) // 7
        if d.day <= 7 and (d.month, d.year) not in seen and col % cols < cols - 1:
            seen.add((d.month, d.year))
            x, y = pos(col, 0)
            add(pen.text(x, y - 12, MONTHS[d.month - 1], 'mono', 13, '#94a3b8'))
    for b in range(blocks):
        for row, name in ((1, 'Mon'), (3, 'Wed'), (5, 'Fri')):
            x, y = pos(b * cols, row)
            add(pen.text(gx - 12, y + cell - 3, name, 'mono', 12, '#64748b', 'end'))

    cells, flashes = [], []
    for i, (d, n) in enumerate(days):
        col, row = divmod(i + offset, 7)
        x, y = pos(col, row)
        cells.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{cell:.1f}" height="{cell:.1f}" rx="3" fill="{LEVELS[level(n, cuts)]}"/>')
        if n:
            step = col * 7 + (row if col % 2 == 0 else 6 - row)
            delay = step * STEP - dur
            flashes.append(f'<rect class="hit" style="animation-delay:{delay:.2f}s" x="{x - 2:.1f}" y="{y - 2:.1f}" width="{cell + 4:.1f}" height="{cell + 4:.1f}" rx="4" fill="none" stroke="{AMBER}" stroke-width="2"/>')
    add(''.join(cells))
    add(''.join(flashes))
    # dashed outline on the days of the current streak
    last = len(days) - 1 if counts[-1] else len(days) - 2
    for i in range(last - current + 1, last + 1):
        col, row = divmod(i + offset, 7)
        x, y = pos(col, row)
        add(f'<rect x="{x - 1.5:.1f}" y="{y - 1.5:.1f}" width="{cell + 3:.1f}" height="{cell + 3:.1f}" rx="4" fill="none" stroke="{TEAL}" stroke-width="1.4" stroke-dasharray="3 2.4"/>')
    hit_times = sorted(((divmod(i + offset, 7)[0] * 7 + (divmod(i + offset, 7)[1] if divmod(i + offset, 7)[0] % 2 == 0 else 6 - divmod(i + offset, 7)[1])) * STEP)
                       for i, n in enumerate(counts) if n)

    # satellite path: down even weeks, up odd weeks
    frames = []
    for col in range(weeks):
        for row in ((0, 6) if col % 2 == 0 else (6, 0)):
            x, y = pos(col, row)
            t = (col * 7 + (row if col % 2 == 0 else 6 - row)) * STEP / dur * 100
            frames.append(f'{t:.3f}%{{transform:translate({x + cell / 2:.1f}px,{y + cell / 2:.1f}px);opacity:1}}')
    end_x, end_y = pos(weeks - 1, 6 if (weeks - 1) % 2 == 0 else 0)
    frames.append(f'{TRAVEL * 100:.1f}%,100%{{transform:translate({end_x + cell / 2:.1f}px,{end_y + cell / 2:.1f}px);opacity:0}}')
    add(f'<g class="path">{satellite()}</g>')

    # footer: date range · live "collected" counter · legend with real ranges
    fy = gy0 + blocks * block_h - 8
    add(f'<path d="M36 {fy}H{w - 36}" stroke="#fff" stroke-opacity=".1"/>')
    ty = fy + (34 if not mobile else 32)
    span = f"{days[0][0].day} {MONTHS[days[0][0].month - 1]} {days[0][0].year} – {days[-1][0].day} {MONTHS[days[-1][0].month - 1]} {days[-1][0].year}"
    labels = legend_labels(cuts)
    # counter: a column of numbers 0..active that steps up at each collection time
    lh = 22
    nums = ''.join(pen.text(0, k * lh, str(k), 'display', 18, '#f8fafc', 'end') for k in range(active + 1))
    stops = ''.join(f'{t / dur * 100:.3f}%{{transform:translateY(-{(k + 1) * lh}px)}}' for k, t in enumerate(hit_times))
    stops = f'0%{{transform:translateY(0)}}{stops}{TRAVEL * 100 + 6:.1f}%{{transform:translateY(-{active * lh}px)}}100%{{transform:translateY(0)}}'
    def counter(cx, cy):
        return (f'<g transform="translate({cx - 30} {cy - 5}) scale(1.2)">{satellite().replace('class="sat"', "")}</g>'
                f'<clipPath id="cc"><rect x="{cx - 4}" y="{cy - 18}" width="60" height="{lh}"/></clipPath>'
                f'<g clip-path="url(#cc)"><g class="count" transform="translate({cx + 34} {cy})"><g class="countin">{nums}</g></g></g>'
                + pen.text(cx + 40, cy, f'/ {active}', 'body', 18, '#94a3b8'))
    if mobile:
        add(pen.text(w / 2, ty, span, 'body', 15, '#94a3b8', 'middle'))
        add(counter(w / 2 - 30, ty + 34))
        lx = w / 2 - 5 * 58 / 2
        ly = ty + 62
    else:
        add(pen.text(40, ty, span, 'body', 16, '#94a3b8'))
        add(counter(w / 2 - 40, ty))
        lx, ly = w - 40 - 5 * 66, ty - 13
    for k, (c, lab) in enumerate(zip(LEVELS, labels)):
        step = 58 if mobile else 66
        add(f'<rect x="{lx + k * step:.1f}" y="{ly}" width="15" height="15" rx="3" fill="{c}" stroke="#ffffff" stroke-opacity=".08"/>')
        add(pen.text(lx + k * step + 22, ly + 13, lab, 'body', 15, '#94a3b8'))

    style = (f'@keyframes fly{{{"".join(frames)}}}'
             f'@keyframes hit{{0%{{opacity:1}}4%{{opacity:0}}100%{{opacity:0}}}}'
             f'.path{{animation:fly {dur:.2f}s linear infinite}}'
             f'.hit{{opacity:0;animation:hit {dur:.2f}s linear infinite}}'
             f'@keyframes count{{{stops}}}.countin{{animation:count {dur:.2f}s step-end infinite}}'
             f'#still:target .path{{opacity:0}}#still:target .countin{{transform:translateY(-{active * lh}px)}}')
    title = f'{total:,} contributions in the last year, {active} active days, current streak {current} days, longest streak {best} days'
    return svg(w, h, ''.join(out), pen, style, title)


if __name__ == '__main__':
    days = fetch()
    (ASSETS / 'activity.svg').write_text(render(days), encoding='utf8')
    (ASSETS / 'activity-mobile.svg').write_text(render(days, mobile=True), encoding='utf8')
    print('activity written')
