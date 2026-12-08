"""Small inline SVG figures for AngleFables, drawn from the same values as the puzzle.

Every figure is drawn to scale from real coordinates. Lines and text use currentColor, so they
follow the page's light or dark theme; the one thing to look at is drawn with class "hl", which
game.css colors with the game's accent.
"""
from math import atan2, cos, sin, pi, hypot

W, H, PAD = 240, 170, 30


def _frame(points):
    xs = [p[0] for p in points]
    ys = [p[1] for p in points]
    minx, maxx, miny, maxy = min(xs), max(xs), min(ys), max(ys)
    dx, dy = max(maxx - minx, 1e-9), max(maxy - miny, 1e-9)
    s = min((W - 2 * PAD) / dx, (H - 2 * PAD) / dy)
    ox = (W - s * dx) / 2
    oy = (H - s * dy) / 2

    def to(p):
        return (ox + (p[0] - minx) * s, H - oy - (p[1] - miny) * s)
    return to, s


def _n(v):
    return f'{v:.1f}'.rstrip('0').rstrip('.')


def _text(p, t, cls='', anchor='middle'):
    c = f' class="{cls}"' if cls else ''
    return f'<text x="{_n(p[0])}" y="{_n(p[1] + 4.5)}" text-anchor="{anchor}"{c}>{t}</text>'


def _arc(V, A, B, r=18, cls='hl'):
    """An arc at V between rays VA and VB (screen coordinates), inside the smaller angle."""
    a1 = atan2(A[1] - V[1], A[0] - V[0])
    a2 = atan2(B[1] - V[1], B[0] - V[0])
    d = (a2 - a1) % (2 * pi)
    if d > pi:
        a1, a2, d = a2, a1, 2 * pi - d
    p1 = (V[0] + r * cos(a1), V[1] + r * sin(a1))
    p2 = (V[0] + r * cos(a2), V[1] + r * sin(a2))
    mid = a1 + d / 2
    path = f'<path class="{cls}" d="M{_n(p1[0])} {_n(p1[1])} A{_n(r)} {_n(r)} 0 0 1 {_n(p2[0])} {_n(p2[1])}"/>'
    # A narrow angle needs its label farther out, where the wedge is wide enough to hold it.
    dist = min(60, max(r + 13, 19 / max(sin(d / 2), 0.05)))
    return path, (V[0] + dist * cos(mid), V[1] + dist * sin(mid))


def _right_mark(V, A, B, size=10):
    ua = ((A[0] - V[0]) / hypot(A[0] - V[0], A[1] - V[1]), (A[1] - V[1]) / hypot(A[0] - V[0], A[1] - V[1]))
    ub = ((B[0] - V[0]) / hypot(B[0] - V[0], B[1] - V[1]), (B[1] - V[1]) / hypot(B[0] - V[0], B[1] - V[1]))
    p1 = (V[0] + size * ua[0], V[1] + size * ua[1])
    p3 = (V[0] + size * ub[0], V[1] + size * ub[1])
    p2 = (p1[0] + size * ub[0], p1[1] + size * ub[1])
    return f'<path d="M{_n(p1[0])} {_n(p1[1])} L{_n(p2[0])} {_n(p2[1])} L{_n(p3[0])} {_n(p3[1])}"/>'


def _svg(body, alt):
    return {
        'svg': f'<svg class="an-fig" viewBox="0 0 {W} {H}" role="img" aria-label="{alt}"><g fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round">{body}</g></svg>',
        'alt': alt,
    }


def triangle(pts, alt, angles=(), sides=(), right=None, names=None, extend=None, lines=()):
    """pts: three (x, y). angles: (vertex index, text, highlight). sides: (i, j, text).
    right: vertex index with a right-angle mark. extend: (i, j) extends side i→j past j (exterior angle)."""
    allpts = list(pts)
    if extend:
        i, j = extend
        ex = (pts[j][0] + 0.35 * (pts[j][0] - pts[i][0]), pts[j][1] + 0.35 * (pts[j][1] - pts[i][1]))
        allpts.append(ex)
    to, _ = _frame(allpts)
    P = [to(p) for p in pts]
    body = [f'<polygon points="{" ".join(f"{_n(x)},{_n(y)}" for x, y in P)}"/>']
    labels = []
    cx = sum(p[0] for p in P) / 3
    cy = sum(p[1] for p in P) / 3
    if extend:
        i, j = extend
        E = to(allpts[-1])
        body.append(f'<line x1="{_n(P[j][0])}" y1="{_n(P[j][1])}" x2="{_n(E[0])}" y2="{_n(E[1])}"/>')
    for k, text, hl in angles:
        others = [P[m] for m in range(3) if m != k]
        if extend and k == extend[1]:
            # The exterior angle: between the extension and the third side.
            third = [m for m in range(3) if m not in extend][0]
            others = [to(allpts[-1]), P[third]]
        near = min(hypot(o[0] - P[k][0], o[1] - P[k][1]) for o in others)
        path, lp = _arc(P[k], others[0], others[1], r=min(18, 0.3 * near), cls='hl' if hl else 'mark')
        body.append(path)
        labels.append(_text(lp, text, 'hl' if hl else ''))
    if right is not None:
        others = [P[m] for m in range(3) if m != right]
        body.append(_right_mark(P[right], *others))
    for p, q, text in lines:
        A, B = to(p), to(q)
        body.append(f'<line x1="{_n(A[0])}" y1="{_n(A[1])}" x2="{_n(B[0])}" y2="{_n(B[1])}" stroke-dasharray="4 3" stroke-width="1.5"/>')
        labels.append(_text(((A[0] + B[0]) / 2 + 10, (A[1] + B[1]) / 2), text, anchor='start'))
    for i, j, text in sides:
        mx, my = (P[i][0] + P[j][0]) / 2, (P[i][1] + P[j][1]) / 2
        vx, vy = mx - cx, my - cy
        d = hypot(vx, vy) or 1
        ux = vx / d
        anchor = 'end' if ux < -0.35 else 'start' if ux > 0.35 else 'middle'
        labels.append(_text((mx + 9 * vx / d, my + 12 * vy / d), text, anchor=anchor))
    if names:
        for k, nm in enumerate(names):
            vx, vy = P[k][0] - cx, P[k][1] - cy
            d = hypot(vx, vy) or 1
            labels.append(_text((P[k][0] + 13 * vx / d, P[k][1] + 13 * vy / d), nm))
    return _svg(''.join(body) + f'<g fill="currentColor" stroke="none" font-size="13">{"".join(labels)}</g>', alt)


def circle(alt, chords=(), points=(), angles=(), arc=None, sector=None, center_dot=True):
    """A unit circle centered at 0. points: (angle in degrees, name). chords: pairs of names or 'O'.
    angles: (vertex name, name, name, text, highlight). arc: (from°, to°) highlighted arc.
    sector: (from°, to°) highlighted sector."""
    pos = {'O': (0.0, 0.0)}
    for a, nm in points:
        pos[nm] = (cos(a * pi / 180), sin(a * pi / 180))
    to, s = _frame([(-1, -1), (1, 1)])
    C = to((0, 0))
    r = s
    body = [f'<circle cx="{_n(C[0])}" cy="{_n(C[1])}" r="{_n(r)}"/>']
    labels = []
    if sector:
        a1, a2 = sector
        p1, p2 = to((cos(a1 * pi / 180), sin(a1 * pi / 180))), to((cos(a2 * pi / 180), sin(a2 * pi / 180)))
        large = 1 if (a2 - a1) % 360 > 180 else 0
        body.append(f'<path class="hl-fill" d="M{_n(C[0])} {_n(C[1])} L{_n(p1[0])} {_n(p1[1])} A{_n(r)} {_n(r)} 0 {large} 0 {_n(p2[0])} {_n(p2[1])} Z"/>')
    if arc:
        a1, a2 = arc
        p1, p2 = to((cos(a1 * pi / 180), sin(a1 * pi / 180))), to((cos(a2 * pi / 180), sin(a2 * pi / 180)))
        large = 1 if (a2 - a1) % 360 > 180 else 0
        body.append(f'<path class="hl" stroke-width="4" d="M{_n(p1[0])} {_n(p1[1])} A{_n(r)} {_n(r)} 0 {large} 0 {_n(p2[0])} {_n(p2[1])}"/>')
    for a, b in chords:
        A, B = to(pos[a]), to(pos[b])
        body.append(f'<line x1="{_n(A[0])}" y1="{_n(A[1])}" x2="{_n(B[0])}" y2="{_n(B[1])}"/>')
    for v, a, b, text, hl in angles:
        path, lp = _arc(to(pos[v]), to(pos[a]), to(pos[b]), r=16, cls='hl' if hl else 'mark')
        body.append(path)
        labels.append(_text(lp, text, 'hl' if hl else ''))
    if center_dot:
        body.append(f'<circle cx="{_n(C[0])}" cy="{_n(C[1])}" r="2.5" fill="currentColor"/>')
        labels.append(_text((C[0] + 9, C[1] + 11), 'O'))
    for a, nm in points:
        P = to(pos[nm])
        body.append(f'<circle cx="{_n(P[0])}" cy="{_n(P[1])}" r="2.5" fill="currentColor"/>')
        vx, vy = P[0] - C[0], P[1] - C[1]
        d = hypot(vx, vy) or 1
        labels.append(_text((P[0] + 13 * vx / d, P[1] + 13 * vy / d), nm))
    return _svg(''.join(body) + f'<g fill="currentColor" stroke="none" font-size="13">{"".join(labels)}</g>', alt)


def unit_angle(deg, alt):
    """Axes, the unit circle and a ray at deg degrees, with its angle from the positive x-axis."""
    to, s = _frame([(-1.25, -1.25), (1.25, 1.25)])
    C = to((0, 0))
    r = s
    body = [f'<line x1="{_n(to((-1.25, 0))[0])}" y1="{_n(C[1])}" x2="{_n(to((1.25, 0))[0])}" y2="{_n(C[1])}" stroke-width="1"/>',
            f'<line x1="{_n(C[0])}" y1="{_n(to((0, -1.25))[1])}" x2="{_n(C[0])}" y2="{_n(to((0, 1.25))[1])}" stroke-width="1"/>',
            f'<circle cx="{_n(C[0])}" cy="{_n(C[1])}" r="{_n(r)}" stroke-width="1.5"/>']
    P = to((cos(deg * pi / 180), sin(deg * pi / 180)))
    body.append(f'<line x1="{_n(C[0])}" y1="{_n(C[1])}" x2="{_n(P[0])}" y2="{_n(P[1])}"/>')
    rr = 16
    p1 = (C[0] + rr, C[1])
    end = (C[0] + rr * cos(deg * pi / 180), C[1] - rr * sin(deg * pi / 180))
    large = 1 if deg % 360 > 180 else 0
    body.append(f'<path class="hl" d="M{_n(p1[0])} {_n(p1[1])} A{rr} {rr} 0 {large} 0 {_n(end[0])} {_n(end[1])}"/>')
    body.append(f'<circle cx="{_n(P[0])}" cy="{_n(P[1])}" r="3" fill="currentColor"/>')
    labels = [_text((8, 18), f'θ = {deg}°', 'hl', anchor='start'),
              _text((to((1.25, 0))[0] - 4, C[1] + 14), 'x', anchor='end'), _text((C[0] + 9, to((0, 1.25))[1] + 6), 'y', anchor='start')]
    return _svg(''.join(body) + f'<g fill="currentColor" stroke="none" font-size="13">{"".join(labels)}</g>', alt)
