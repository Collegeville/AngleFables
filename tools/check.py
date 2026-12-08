#!/usr/bin/env python3
"""The AngleFables checker: python3 -E tools/check.py < jobs.json > puzzles.json

Nothing in a puzzle is trusted until it is checked here. For every draw from tools/templates.py:

1. The right answer is worked out again, independently, with sympy: angles are measured from
   coordinates, lengths and areas come from sympy's geometry, equations are solved by sympy's
   solvers, and trig values are sympy's own. The template's answer must match it.
2. Each wrong choice must be wrong: its value differs from the right one.
3. No two choices may be equal, in words or in value.

A draw that fails any check is thrown away and drawn again with the next seed. The counts of
rejected draws, by reason, come back with the puzzles.

Input:  {"seed": "...", "slots": [{"template": "tri-leg", "label": "w0-1"}, ...]}
Output: {"puzzles": [...], "rejected": {"tri-leg": {"reason": count}}}
Slots are made in order, and no two puzzles anywhere in one run may be alike.
"""
import itertools
import json
import os
import random
import sys

import sympy as sp

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import templates as T  # noqa: E402

ATTEMPTS = 200
x = sp.Symbol('x', positive=True)
Pt = sp.Point


# ---------------------------------------------------------------- independent answers

DIGITS = 50


def num(v):
    return sp.Matrix([sp.N(c, DIGITS) for c in v])


def angle_at(V, A, B):
    """The angle AVB in degrees, measured from coordinates (to 50 digits)."""
    V, A, B = num(V), num(A), num(B)
    u, v = A - V, B - V
    c = u.dot(v) / (sp.sqrt(u.dot(u)) * sp.sqrt(v.dot(v)))
    return sp.N(sp.acos(c) * 180 / sp.pi, DIGITS)


def unit(d):
    return sp.Matrix([sp.cos(sp.rad(d)), sp.sin(sp.rad(d))])


def triangle_from_angles(a, b):
    """A at the origin, B at (1, 0), and C where the rays at angle a from A and 180 − b from B meet."""
    da, db = num(unit(a)), num(unit(180 - b))
    # s·da = (1, 0) + t·db: two linear equations in s and t.
    M = sp.Matrix([[da[0], -db[0]], [da[1], -db[1]]])
    s, _ = M.LUsolve(sp.Matrix([1, 0]))
    return sp.Matrix([0, 0]), sp.Matrix([1, 0]), s * da


def positive_root(expr):
    roots = [r for r in sp.solve(expr, x) if r.is_positive]
    assert len(roots) == 1, roots
    return roots[0]


def truth(key, p):
    if key == 'tri-third-angle':
        A, B, C = triangle_from_angles(p['a'], p['b'])
        return angle_at(C, A, B)
    if key == 'tri-isosceles':
        V = sp.Matrix([0, 0])
        A, B = unit(90 - sp.Rational(p['x'], 2)), unit(90 + sp.Rational(p['x'], 2))
        return angle_at(A, V, B)
    if key == 'tri-area':
        return sp.Triangle(Pt(0, 0), Pt(p['b'], 0), Pt(p['p'], p['h'])).area
    if key == 'tri-hypotenuse':
        return Pt(p['a'], 0).distance(Pt(0, p['b']))
    if key == 'tri-leg':
        return positive_root(x ** 2 + p['a'] ** 2 - p['c'] ** 2)
    if key == 'tri-exterior':
        A, B, C = triangle_from_angles(p['a'], p['b'])
        return angle_at(C, C + (C - A), B)
    if key == 'tri-polygon':
        return sp.deg(sp.RegularPolygon(Pt(0, 0), 1, p['n']).interior_angle)
    if key == 'tri-special':
        h = p['h']
        A, B, C = sp.Matrix([0, 0]), sp.Matrix([h * sp.cos(sp.pi / 6), 0]), h * unit(30)
        assert abs(angle_at(C, A, B) - 60) < 1e-20
        return (B - A).norm()
    if key == 'circ-area':
        return sp.Circle(Pt(0, 0), p['r']).area
    if key == 'circ-circumference':
        return sp.Circle(Pt(0, 0), p['r']).circumference
    if key == 'circ-radius':
        return positive_root(sp.pi * x ** 2 - p['k'] * sp.pi)
    if key == 'circ-arc':
        t = sp.Symbol('t')
        return sp.integrate(p['r'], (t, 0, sp.rad(p['th'])))
    if key == 'circ-sector':
        t = sp.Symbol('t')
        return sp.integrate(sp.Rational(p['r'] ** 2, 2), (t, 0, sp.rad(p['th'])))
    if key == 'circ-thales':
        r = p['r']
        return angle_at(r * unit(p['p']), sp.Matrix([-r, 0]), sp.Matrix([r, 0]))
    if key == 'circ-inscribed':
        c = sp.Rational(p['c'])
        return angle_at(unit(p['p']), unit(90 - c / 2), unit(90 + c / 2))
    if key == 'trig-radians':
        return sp.rad(p['d'])
    if key == 'trig-special':
        return getattr(sp, p['fn'])(sp.rad(p['th']))
    if key == 'trig-sohcahtoa':
        A = sp.atan2(p['a'], p['b'])
        return sp.simplify(getattr(sp, p['fn'])(A))
    if key == 'trig-height':
        return p['d'] * sp.tan(sp.rad(p['th']))
    if key == 'trig-identity':
        return positive_root(x ** 2 + sp.Rational(p['a'], p['c']) ** 2 - 1)
    if key == 'trig-mode':
        f = getattr(sp, p['fn'])
        as_radians, as_degrees = sp.N(f(p['d'])), sp.N(f(sp.rad(p['d'])))
        return 'radians' if as_radians < 0 < as_degrees else 'something else'
    if key == 'sim-area-scale':
        k = sp.Rational(*p['k'])
        square = sp.Polygon(Pt(0, 0), Pt(1, 0), Pt(1, 1), Pt(0, 1))
        return square.scale(k, k).area / square.area
    if key == 'sim-area-value':
        side = sp.sqrt(p['a'])
        square = sp.Polygon(Pt(0, 0), Pt(side, 0), Pt(side, side), Pt(0, side))
        return sp.simplify(square.scale(p['k'], p['k']).area)
    if key == 'sim-missing-side':
        return sp.solve(sp.Symbol('X') / p['b'] - sp.Rational(p['A'], p['a']))[0]
    if key == 'sim-volume':
        X, Y, Z = sp.symbols('X Y Z')
        k = p['k']
        return p['v'] * sp.integrate(1, (X, 0, k), (Y, 0, k), (Z, 0, k))
    if key == 'sim-scale-from-area':
        return positive_root(x ** 2 - p['k'] ** 2)
    if key == 'uc-sign':
        v = getattr(sp, p['fn'])(sp.rad(p['d']))
        return 'positive' if v > 0 else 'negative' if v < 0 else 'zero'
    if key == 'uc-reference':
        return sp.N(sp.deg(sp.acos(abs(sp.cos(sp.rad(p['d']))))), 50)
    if key == 'uc-value':
        return getattr(sp, p['fn'])(sp.rad(p['d']))
    if key == 'uc-coterminal':
        return sp.Mod(p['d'], 360)
    if key == 'uc-solve':
        X = sp.Symbol('X', real=True)
        v = sp.sympify(p['v'])
        sols = sp.solveset(getattr(sp, p['fn'])(X) - v, X, sp.Interval.Ropen(0, 2 * sp.pi))
        return sorted(sp.deg(s) for s in sols)
    if key == 'cap-ladder':
        return p['L'] * sp.sin(sp.rad(p['th']))
    if key == 'cap-square-in-circle':
        r = p['r']
        return sp.Polygon(*[Pt(*(r * unit(a))) for a in (45, 135, 225, 315)]).area
    if key == 'cap-circle-scale':
        r = positive_root(2 * sp.pi * x - p['c'] * sp.pi)
        return sp.Circle(Pt(0, 0), p['k'] * r).area
    if key == 'cap-clock':
        # Turn both hands from 12:00, minute by minute: the minute hand 6° a minute, the hour hand 0.5°.
        hour = minute = sp.Integer(0)
        for _ in range(60 * p['h'] + p['m']):
            hour += sp.Rational(1, 2)
            minute = (minute + 6) % 360
        d = abs(hour % 360 - minute)
        return min(d, 360 - d)
    if key == 'cap-shadow':
        return sp.solve(sp.Symbol('X') / p['S'] - sp.Rational(p['h'], p['s']))[0]
    raise KeyError(f'no independent check for {key}')


# ---------------------------------------------------------------- comparisons

def same(a, b):
    """Two answers are equal: numbers (exact or to 25 digits), lists of numbers, or text."""
    if isinstance(a, (list, tuple)) or isinstance(b, (list, tuple)):
        return isinstance(a, (list, tuple)) and isinstance(b, (list, tuple)) and len(a) == len(b) and all(same(p, q) for p, q in zip(a, b))
    if isinstance(a, str) or isinstance(b, str):
        return a == b
    return abs(sp.N(sp.sympify(a) - sp.sympify(b), 50)) < sp.Float('1e-25')


def problems(key, d):
    """Every reason this draw can't be used, or none."""
    out = []
    t = truth(key, d['params'])
    label, value = d['right']
    if not same(value, t):
        out.append('right answer disagrees with the check')
    if len(d['wrongs']) != 3:
        out.append('needs three wrong choices')
    for wl, wv, why in d['wrongs']:
        if same(wv, t):
            out.append('a wrong choice is actually right')
        if not why:
            out.append('a wrong choice names no mistake')
    labels = [label] + [x[0] for x in d['wrongs']]
    if len(set(labels)) != 4:
        out.append('two choices read the same')
    values = [value] + [x[1] for x in d['wrongs']]
    for i, j in itertools.combinations(range(4), 2):
        if same(values[i], values[j]):
            out.append('two choices are equal')
    return sorted(set(out))


# ---------------------------------------------------------------- making puzzles

def make(seed, slot, seen, rejected):
    key = slot['template']
    concept, level, maker = T.TEMPLATES[key]
    for attempt in range(ATTEMPTS):
        r = random.Random(f'{seed}:{slot["label"]}:{attempt}')
        try:
            d = maker(r)
        except T.Skip as e:
            reason = f'no clear puzzle ({e})'
        else:
            bad = problems(key, d)
            if not bad:
                order = r.sample(range(4), 4)
                options = [d['right']] + [(wl, wv) for wl, wv, _ in d['wrongs']]
                choices = [options[i][0] for i in order]
                fingerprint = json.dumps([d['prompt'], sorted(choices)])
                if fingerprint not in seen:
                    seen.add(fingerprint)
                    why = {wl: m for wl, _, m in d['wrongs']}
                    # A choice that has its own colon is quoted, so its mistake still reads clearly.
                    notes = ' '.join(f'{"“" + c + "”" if ":" in c else c}: {why[c]}' for c in choices if c != d['right'][0])
                    out = {
                        'template': key, 'concept': concept, 'level': level,
                        'title': d['title'], 'prompt': d['prompt'], 'choices': choices, 'answer': choices.index(d['right'][0]),
                        'explanation': f'{d["reason"]} {notes}', 'moral': d['moral'],
                        'steps': d['steps'], 'size': d['size'], 'seed': f'{seed}:{slot["label"]}:{attempt}',
                    }
                    if d.get('figure'):
                        out['figure'] = d['figure']
                    return out
                reason = 'the same as an earlier puzzle'
            else:
                reason = '; '.join(bad)
        rejected.setdefault(key, {})
        rejected[key][reason] = rejected[key].get(reason, 0) + 1
    raise SystemExit(f'{key} ({slot["label"]}): no puzzle passed the checks in {ATTEMPTS} draws: {rejected.get(key)}')


def main():
    req = json.load(sys.stdin)
    seen, rejected = set(), {}
    puzzles = [make(req['seed'], s, seen, rejected) for s in req['slots']]
    json.dump({'puzzles': puzzles, 'rejected': rejected}, sys.stdout, ensure_ascii=False)


if __name__ == '__main__':
    main()
