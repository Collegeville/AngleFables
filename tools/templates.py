"""AngleFables puzzle templates.

Each template draws a few values from a seeded random stream and returns one multiple-choice
puzzle: the right answer, worked out by the usual rule, and three wrong choices, each the exact
result of a named, common mistake. Nothing here is trusted on its own: tools/check.py works out
every right answer again in a different way (with sympy: coordinates, distances, its own trig
values and solvers), and rejects a draw if the two disagree, if a wrong choice is secretly right,
or if two choices coincide.

Labels are written here in plain Unicode (°, π, √3/2), never by sympy's printer.

A template returns a dict:
  title, prompt          what the player reads
  right                  (label, value)
  reason                 why the right answer is right (the start of the explanation)
  wrongs                 three (label, value, mistake); value is a number (sympy) or text
  moral                  one line
  params                 the drawn values, which check.py uses to work the answer out itself
  figure                 optional {svg, alt}, drawn to scale from the same values
  steps, size            difficulty inputs: reasoning steps, and the size of the numbers
"""
from fractions import Fraction
from math import gcd

import sympy as sp

import figures as FIG

pi = sp.pi
WORDS = {2: 'two', 3: 'three', 4: 'four', 5: 'five', 6: 'six', 7: 'seven', 8: 'eight', 9: 'nine', 10: 'ten', 12: 'twelve'}


class Skip(Exception):
    """This draw can't make a clear puzzle; draw again."""


def need(cond, why):
    if not cond:
        raise Skip(why)


# ---------------------------------------------------------------- labels, in plain Unicode

def frac(x):
    x = sp.Rational(x)
    s = '−' if x < 0 else ''
    x = abs(x)
    return s + (str(x.p) if x.q == 1 else f'{x.p}/{x.q}')


def deg(x):
    x = sp.Rational(x)
    if x.q == 1:
        return f'{frac(x)}°'
    return f'{float(x):g}°'.replace('-', '−')


def pi_label(c):
    """c·π for a rational c: 9π, π/2, 3π/4, −π/6, 0."""
    c = sp.Rational(c)
    if c == 0:
        return '0'
    s = '−' if c < 0 else ''
    c = abs(c)
    num = '' if c.p == 1 else str(c.p)
    return f'{s}{num}π' + (f'/{c.q}' if c.q != 1 else '')


def surd(v):
    """A number a√m/q (or a rational) in plain Unicode: 5√3/2, √2/2, 13, −1/2."""
    v = sp.nsimplify(v)
    if v.is_Rational:
        return frac(v)
    neg = bool(v < 0)
    sq = sp.Rational(sp.nsimplify(v ** 2))
    n = sq.p * sq.q
    a, m = 1, 1
    for prime, e in sp.factorint(n).items():
        a *= prime ** (e // 2)
        m *= prime ** (e % 2)
    num, den = a, sq.q
    g = gcd(num, den)
    num, den = num // g, den // g
    need(sp.simplify((-1 if neg else 1) * sp.Integer(num) * sp.sqrt(m) / den - v) == 0, 'not a simple surd')
    s = '−' if neg else ''
    return f'{s}{"" if num == 1 and m != 1 else num}{"√" + str(m) if m != 1 else ""}' + (f'/{den}' if den != 1 else '')


def times(k):
    return f'×{frac(k)}'


def w(n):
    return WORDS.get(n, str(n))


TRIPLES = [(3, 4, 5), (5, 12, 13), (8, 15, 17), (7, 24, 25), (6, 8, 10), (9, 12, 15), (20, 21, 29), (9, 40, 41), (12, 16, 20), (15, 20, 25)]


# ---------------------------------------------------------------- triangles

def tri_third_angle(r):
    a = r.randrange(20, 95, 5)
    b = r.randrange(20, 95, 5)
    c = 180 - a - b
    need(c >= 15 and c != 90 and a != b, 'a thin, right or isosceles triangle')
    from math import radians, sin as msin
    # Law of sines gives the drawing: A=(0,0), B=(1,0), C from the angle at A.
    ac = msin(radians(b)) / msin(radians(c))
    from math import cos as mcos
    pts = [(0, 0), (1, 0), (ac * mcos(radians(a)), ac * msin(radians(a)))]
    return {
        'title': 'The third angle',
        'prompt': f'Two angles of a triangle are {a}° and {b}°. What is the third?',
        'right': (deg(c), sp.Integer(c)),
        'reason': f'A triangle\'s angles add up to 180°: 180 − {a} − {b} = {c}.',
        'wrongs': [
            (deg(a + b), sp.Integer(a + b), 'added the two given angles.'),
            ('90°', sp.Integer(90), 'assumed a right angle.'),
            (deg(360 - a - b), sp.Integer(360 - a - b), 'used 360°, the total for a four-sided shape.'),
        ],
        'moral': 'Triangles: 180°. Four-sided shapes: 360°.',
        'figure': FIG.triangle(pts, f'A triangle with angles {a}° and {b}°; the third angle is marked with a question mark.', angles=[(0, f'{a}°', False), (1, f'{b}°', False), (2, '?', True)]),
        'params': {'a': a, 'b': b}, 'steps': 1, 'size': 1,
    }


def tri_isosceles(r):
    x = r.randrange(20, 160, 2)
    need(x != 60, 'equilateral')
    base = sp.Rational(180 - x, 2)
    from math import radians, tan as mtan
    h = 0.5 / mtan(radians(x / 2))
    pts = [(0, 0), (1, 0), (0.5, h)]
    return {
        'title': 'Two equal sides',
        'prompt': f'A triangle has two equal sides, and the angle between them is {x}°. What is each of the other two angles?',
        'right': (deg(base), base),
        'reason': f'The angles opposite the equal sides are equal, and all three add up to 180°: (180 − {x}) ÷ 2 = {deg(base)}.',
        'wrongs': [
            (deg(180 - x), sp.Integer(180 - x), 'forgot to split what\'s left between the two equal angles.'),
            (deg(sp.Rational(x, 2)), sp.Rational(x, 2), 'halved the angle between the equal sides.'),
            ('60°', sp.Integer(60), 'assumed all three angles are equal, as in an equilateral triangle.'),
        ],
        'moral': 'Equal sides face equal angles.',
        'figure': FIG.triangle(pts, f'An isosceles triangle with top angle {x}°; one base angle is marked with a question mark.', angles=[(2, f'{x}°', False), (0, '?', True)]),
        'params': {'x': x}, 'steps': 2, 'size': 1,
    }


def tri_area(r):
    p, h, s = r.choice([(3, 4, 5), (4, 3, 5), (5, 12, 13), (6, 8, 10), (8, 6, 10), (9, 12, 15), (8, 15, 17)])
    k = r.choice([1, 1, 2])
    p, h, s = p * k, h * k, s * k
    b = p + r.randint(2, 12)
    right = sp.Rational(b * h, 2)
    return {
        'title': 'A triangle\'s area',
        'prompt': f'A triangle has a base of {b}, a height of {h}, and a slanted side of {s}. What is its area?',
        'right': (frac(right), right),
        'reason': f'Area is half of base times height: ½ × {b} × {h} = {frac(right)}. The height is measured straight up from the base, not along the slanted side.',
        'wrongs': [
            (frac(b * h), sp.Integer(b * h), 'forgot the half: base times height is a rectangle.'),
            (frac(sp.Rational(b * s, 2)), sp.Rational(b * s, 2), 'used the slanted side instead of the height.'),
            (frac(b + h + s), sp.Integer(b + h + s), 'added the lengths, which isn\'t an area.'),
        ],
        'moral': 'Triangle area: half the base times the straight-up height.',
        'figure': FIG.triangle([(0, 0), (b, 0), (p, h)], f'A triangle with base {b}, a slanted side {s} and a dashed height of {h}.', sides=[(0, 1, str(b)), (0, 2, str(s))], lines=[((p, 0), (p, h), str(h))]),
        'params': {'b': b, 'p': p, 'h': h}, 'steps': 1, 'size': 2,
    }


def tri_hypotenuse(r):
    a, b, c = r.choice(TRIPLES)
    if r.random() < 0.5:
        a, b = b, a
    need(b * b - a * a != 0, 'equal legs')
    diff = sp.sqrt(abs(b * b - a * a))
    return {
        'title': 'The long side',
        'prompt': f'A right triangle has legs {a} and {b}. How long is the hypotenuse?',
        'right': (str(c), sp.Integer(c)),
        'reason': f'a² + b² = c²: {a * a} + {b * b} = {c * c}, and √{c * c} = {c}.',
        'wrongs': [
            (str(a + b), sp.Integer(a + b), 'added the legs.'),
            (surd(diff), diff, f'subtracted the squares, as if {max(a, b)} were the hypotenuse.'),
            (str(abs(b - a)), sp.Integer(abs(b - a)), 'subtracted the legs.'),
        ],
        'moral': 'Pythagoras adds the squares, then takes the root.',
        'figure': FIG.triangle([(0, 0), (a, 0), (0, b)], f'A right triangle with legs {a} and {b}; the hypotenuse is marked with a question mark.', sides=[(0, 1, str(a)), (0, 2, str(b)), (1, 2, '?')], right=0),
        'params': {'a': a, 'b': b}, 'steps': 2, 'size': 2,
    }


def tri_leg(r):
    a, b, c = r.choice(TRIPLES)
    if r.random() < 0.5:
        a, b = b, a
    plus = sp.sqrt(c * c + a * a)
    return {
        'title': 'The missing leg',
        'prompt': f'A right triangle has a hypotenuse of {c} and one leg of {a}. How long is the other leg?',
        'right': (str(b), sp.Integer(b)),
        'reason': f'The hypotenuse is the longest side: {a}² + b² = {c}², so b² = {c * c} − {a * a} = {b * b}, and b = {b}.',
        'wrongs': [
            (surd(plus), plus, 'added the squares, as if both given sides were legs.'),
            (str(c - a), sp.Integer(c - a), 'subtracted the sides instead of their squares.'),
            (str(c + a), sp.Integer(c + a), 'added the sides.'),
        ],
        'moral': 'Find the hypotenuse first: it\'s the c in a² + b² = c².',
        'figure': FIG.triangle([(0, 0), (a, 0), (0, b)], f'A right triangle with one leg {a} and hypotenuse {c}; the other leg is marked with a question mark.', sides=[(0, 1, str(a)), (0, 2, '?'), (1, 2, str(c))], right=0),
        'params': {'a': a, 'c': c}, 'steps': 2, 'size': 2,
    }


def tri_exterior(r):
    a = r.randrange(25, 90, 5)
    b = r.randrange(25, 90, 5)
    need(a != b and a + b < 165 and a + b != 90, 'too wide, or a right angle')
    from math import radians, sin as msin, cos as mcos
    c = 180 - a - b
    ac = msin(radians(b)) / msin(radians(c))
    pts = [(0, 0), (1, 0), (ac * mcos(radians(a)), ac * msin(radians(a)))]
    return {
        'title': 'Outside the triangle',
        'prompt': f'Two angles of a triangle are {a}° and {b}°. One side next to the third angle is extended past the corner. What angle does the extension make with the other side at that corner (the exterior angle)?',
        'right': (deg(a + b), sp.Integer(a + b)),
        'reason': f'The third angle is 180 − {a} − {b} = {c}°, and the exterior angle makes a straight line with it: 180 − {c} = {a + b}°, the sum of the two far angles.',
        'wrongs': [
            (deg(c), sp.Integer(c), 'gave the angle inside the triangle.'),
            (deg(180 - a), sp.Integer(180 - a), f'used only the {a}° angle.'),
            (deg(360 - a - b), sp.Integer(360 - a - b), 'went all the way around: 360° is a full turn, but a straight line is 180°.'),
        ],
        'moral': 'An exterior angle equals the two far interior angles added.',
        'figure': FIG.triangle(pts, f'A triangle with angles {a}° and {b}°, one side extended past the third corner; the exterior angle is marked.', angles=[(0, f'{a}°', False), (1, f'{b}°', False), (2, '?', True)], extend=(0, 2)),
        'params': {'a': a, 'b': b}, 'steps': 2, 'size': 1,
    }


def tri_polygon(r):
    n = r.choice([5, 6, 8, 9, 10, 12, 15, 18, 20])
    right = sp.Rational((n - 2) * 180, n)
    names = {5: 'pentagon', 6: 'hexagon', 8: 'octagon', 9: 'nonagon', 10: 'decagon', 12: 'dodecagon'}
    shape = f'regular {names[n]} ({n} equal sides)' if n in names else f'regular polygon with {n} equal sides'
    return {
        'title': 'Corners of a polygon',
        'prompt': f'What is each interior angle of a {shape}?',
        'right': (deg(right), right),
        'reason': f'A polygon with {n} sides splits into {n - 2} triangles, so its angles add up to {n - 2} × 180 = {(n - 2) * 180}°. Shared equally: {(n - 2) * 180} ÷ {n} = {deg(right)}.',
        'wrongs': [
            (deg(sp.Rational(360, n)), sp.Rational(360, n), 'gave the exterior angle, the turn at each corner.'),
            (deg((n - 2) * 180), sp.Integer((n - 2) * 180), 'gave the total of all the angles, not each one.'),
            (deg(sp.Rational(n * 180, n) - sp.Rational(180, n)), sp.Rational((n - 1) * 180, n), f'split it into {n - 1} triangles instead of {n - 2}.'),
        ],
        'moral': 'A polygon\'s angles add up to (n − 2) × 180°.',
        'params': {'n': n}, 'steps': 3, 'size': 2,
    }


def tri_special(r):
    h = r.choice([2, 4, 6, 8, 10, 12, 14, 16, 20])
    long = sp.Integer(h) * sp.sqrt(3) / 2
    return {
        'title': 'A 30-60-90 triangle',
        'prompt': f'A right triangle has angles of 30° and 60° and a hypotenuse of {h}. How long is the side opposite the 60° angle?',
        'right': (surd(long), long),
        'reason': f'In a 30-60-90 triangle the sides are in the ratio 1 : √3 : 2. The hypotenuse is {h}, so the short side is {h // 2} and the side opposite 60° is {"√3" if h == 2 else f"{h // 2}√3"}.',
        'wrongs': [
            (str(h // 2), sp.Integer(h // 2), 'gave the short side, which is opposite 30°.'),
            (surd(sp.Integer(h) * sp.sqrt(2) / 2), sp.Integer(h) * sp.sqrt(2) / 2, 'used the 45-45-90 ratio.'),
            (surd(sp.Integer(h) * sp.sqrt(3)), sp.Integer(h) * sp.sqrt(3), 'multiplied the hypotenuse by √3 instead of the short side.'),
        ],
        'moral': 'A 30-60-90 triangle is half an equilateral one: sides 1, √3, 2.',
        'figure': FIG.triangle([(0, 0), (h * 3 ** 0.5 / 2, 0), (h * 3 ** 0.5 / 2, h / 2)], f'A right triangle with a 30° angle and hypotenuse {h}; the side opposite the 60° angle is marked with a question mark.', sides=[(0, 2, str(h)), (0, 1, '?')], right=1, angles=[(0, '30°', False), (2, '60°', True)]),
        'params': {'h': h}, 'steps': 2, 'size': 1,
    }


# ---------------------------------------------------------------- circles

def circ_area(r):
    rad = r.randint(2, 12)
    given = r.choice(['radius', 'radius', 'diameter'])
    if given == 'radius':
        prompt = f'What is the area of a circle of radius {rad}?'
        wrongs = [
            (pi_label(2 * rad), 2 * rad * pi, 'used 2πr, the circumference.'),
            (pi_label(rad), rad * pi, 'forgot to square the radius.'),
            (pi_label(4 * rad * rad), 4 * rad * rad * pi, f'squared the diameter, {2 * rad}.'),
        ]
    else:
        prompt = f'What is the area of a circle with diameter {2 * rad}?'
        wrongs = [
            (pi_label(4 * rad * rad), 4 * rad * rad * pi, 'squared the diameter instead of the radius.'),
            (pi_label(2 * rad), 2 * rad * pi, 'gave πd, the circumference.'),
            (pi_label(2 * rad * 2 * rad // 2), 2 * rad * rad * pi, 'halved the diameter after squaring it, not before.'),
        ]
    return {
        'title': 'A circle\'s area',
        'prompt': prompt,
        'right': (pi_label(rad * rad), rad * rad * pi),
        'reason': f'Area is πr² with the radius {rad}: π · {rad}² = {pi_label(rad * rad)}.',
        'wrongs': wrongs,
        'moral': 'Area squares the radius; circumference doesn\'t.',
        'params': {'r': rad}, 'steps': 1, 'size': 1,
    }


def circ_circumference(r):
    rad = r.randint(2, 15)
    return {
        'title': 'Around a circle',
        'prompt': f'A circle has radius {rad}. How far is it around (its circumference)?',
        'right': (pi_label(2 * rad), 2 * rad * pi),
        'reason': f'Circumference is 2πr = 2 · π · {rad} = {pi_label(2 * rad)}, or π times the diameter, {2 * rad}.',
        'wrongs': [
            (pi_label(rad * rad), rad * rad * pi, 'used πr², the area.'),
            (pi_label(rad), rad * pi, 'used π times the radius: it\'s π times the diameter.'),
            (pi_label(4 * rad), 4 * rad * pi, 'put the diameter into 2πr, which already doubles the radius.'),
        ],
        'moral': 'Around is 2πr; inside is πr².',
        'params': {'r': rad}, 'steps': 1, 'size': 1,
    }


def circ_radius_from_area(r):
    rad = r.randint(2, 12)
    k = rad * rad
    return {
        'title': 'Back to the radius',
        'prompt': f'A circle has area {pi_label(k)}. What is its radius?',
        'right': (str(rad), sp.Integer(rad)),
        'reason': f'πr² = {pi_label(k)}, so r² = {k} and r = √{k} = {rad}.',
        'wrongs': [
            (frac(sp.Rational(k, 2)), sp.Rational(k, 2), 'used 2πr, the circumference formula, instead of πr².'),
            (str(k), sp.Integer(k), 'forgot to take the square root.'),
            (str(2 * rad), sp.Integer(2 * rad), 'gave the diameter.'),
        ],
        'moral': 'To undo a square, take the square root.',
        'params': {'k': k}, 'steps': 2, 'size': 1,
    }


def circ_arc(r):
    rad = r.choice([2, 3, 4, 5, 6, 8, 9, 10, 12])
    th = r.choice([30, 40, 45, 60, 72, 90, 120, 135, 150, 180, 240, 270])
    right = sp.Rational(2 * rad * th, 360) * pi
    return {
        'title': 'Part of the way around',
        'prompt': f'A circle has radius {rad}. How long is the arc cut off by a central angle of {th}°?',
        'right': (pi_label(sp.Rational(2 * rad * th, 360)), right),
        'reason': f'The arc is {th}/360 of the circumference: {frac(sp.Rational(th, 360))} × 2π · {rad} = {pi_label(sp.Rational(2 * rad * th, 360))}.',
        'wrongs': [
            (pi_label(sp.Rational(rad * rad * th, 360)), sp.Rational(rad * rad * th, 360) * pi, 'found the area of the slice, not the length of its edge.'),
            (str(rad * th), sp.Integer(rad * th), 'multiplied the radius by the angle in degrees; that rule needs radians.'),
            (pi_label(2 * rad), 2 * rad * pi, 'gave the whole circumference.'),
        ],
        'moral': 'An arc is its angle\'s share of the circumference.',
        'figure': FIG.circle(f'A circle with a central angle of {th}°; the arc it cuts off is highlighted.', points=[(0, 'A'), (th, 'B')], chords=[('O', 'A'), ('O', 'B')], angles=[('O', 'A', 'B', '', False)] if th < 180 else [], arc=(0, th)),
        'params': {'r': rad, 'th': th}, 'steps': 2, 'size': 2,
    }


def circ_sector(r):
    rad = r.choice([2, 3, 4, 5, 6, 8, 9, 10, 12])
    th = r.choice([30, 40, 45, 60, 72, 90, 120, 135, 150, 240, 270])
    c = sp.Rational(rad * rad * th, 360)
    return {
        'title': 'A slice of a circle',
        'prompt': f'A circle has radius {rad}. What is the area of the slice (sector) with a central angle of {th}°?',
        'right': (pi_label(c), c * pi),
        'reason': f'The slice is {th}/360 of the whole area: {frac(sp.Rational(th, 360))} × π · {rad}² = {pi_label(c)}.',
        'wrongs': [
            (pi_label(sp.Rational(2 * rad * th, 360)), sp.Rational(2 * rad * th, 360) * pi, 'found the length of the curved edge, not the area.'),
            (pi_label(rad * rad), rad * rad * pi, 'gave the whole circle\'s area.'),
            (pi_label(sp.Rational(rad * rad * th, 180)), sp.Rational(rad * rad * th, 180) * pi, 'took the angle out of 180°, but a full turn is 360°.'),
        ],
        'moral': 'A sector is its angle\'s share of πr².',
        'figure': FIG.circle(f'A circle with a shaded slice of {th}°.', points=[(0, 'A'), (th, 'B')], chords=[('O', 'A'), ('O', 'B')], sector=(0, th)),
        'params': {'r': rad, 'th': th}, 'steps': 2, 'size': 2,
    }


def circ_thales(r):
    rad = r.choice([3, 4, 5, 6, 7, 8, 10, 12])
    p = r.choice([25, 35, 40, 50, 65, 70, 110, 120, 140, 155])
    names = r.choice([('A', 'B', 'P'), ('X', 'Y', 'Z'), ('R', 'S', 'T')])
    A, B, P = names
    return {
        'title': 'An angle in a semicircle',
        'prompt': f'A circle has radius {rad}. {A}{B} is a diameter, and {P} is another point on the circle. What is angle {A}{P}{B}?',
        'right': ('90°', sp.Integer(90)),
        'reason': f'An angle drawn from the two ends of a diameter to any other point on the circle is always a right angle (Thales\' theorem). The radius and where {P} sits don\'t matter.',
        'wrongs': [
            ('180°', sp.Integer(180), f'confused the angle at {P} with the straight diameter.'),
            ('60°', sp.Integer(60), 'assumed an equilateral triangle.'),
            (f'It depends on where {P} is', 'depends', f'it\'s the same for every {P} on the circle.'),
        ],
        'moral': 'An angle in a semicircle is always 90°.',
        'figure': FIG.circle(f'A circle with diameter {A}{B} and a point {P} on the circle; angle {A}{P}{B} is marked.', points=[(180, A), (0, B), (p, P)], chords=[(A, B), (A, P), (B, P)], angles=[(P, A, B, '?', True)]),
        'params': {'r': rad, 'p': p}, 'steps': 2, 'size': 1,
    }


def circ_inscribed(r):
    c = r.randrange(40, 170, 10)
    p = r.choice([200, 230, 250, 270, 300])
    return {
        'title': 'At the center, at the edge',
        'prompt': f'Two points A and B on a circle make an angle of {c}° at the center O. A third point P is on the circle, on the far side from the arc AB. What is angle APB?',
        'right': (deg(sp.Rational(c, 2)), sp.Rational(c, 2)),
        'reason': f'An angle at the edge is half the angle at the center on the same arc: {c} ÷ 2 = {deg(sp.Rational(c, 2))}.',
        'wrongs': [
            (deg(c), sp.Integer(c), 'assumed the angle at the edge equals the angle at the center.'),
            (deg(2 * c), sp.Integer(2 * c), 'doubled it instead of halving: the center angle is the bigger one.'),
            (deg(180 - c), sp.Integer(180 - c), 'took the center angle from 180°, as if the two angles made a straight line.'),
        ],
        'moral': 'The angle at the center is twice the angle at the edge.',
        'figure': FIG.circle(f'A circle with center O, points A and B making {c}° at O, and a point P on the far side; angle APB is marked.', points=[(90 - c / 2, 'A'), (90 + c / 2, 'B'), (p, 'P')], chords=[('O', 'A'), ('O', 'B'), ('P', 'A'), ('P', 'B')], angles=[('O', 'A', 'B', f'{c}°', False), ('P', 'A', 'B', '?', True)]),
        'params': {'c': c, 'p': p}, 'steps': 2, 'size': 1,
    }


# ---------------------------------------------------------------- trigonometry

SPECIAL = {
    'sin': {0: 0, 30: sp.Rational(1, 2), 45: sp.sqrt(2) / 2, 60: sp.sqrt(3) / 2, 90: 1},
    'cos': {0: 1, 30: sp.sqrt(3) / 2, 45: sp.sqrt(2) / 2, 60: sp.Rational(1, 2), 90: 0},
    'tan': {0: 0, 30: sp.sqrt(3) / 3, 45: 1, 60: sp.sqrt(3)},
}


def trig_special(r):
    fn = r.choice(['sin', 'cos', 'tan'])
    th = r.choice([30, 45, 60])
    right = sp.nsimplify(SPECIAL[fn][th])
    if fn == 'tan':
        flip = 1 / right
        wrongs = [
            (surd(flip), flip, 'flipped it: that\'s cos ÷ sin, not sin ÷ cos.'),
            (surd(SPECIAL['sin'][th]), sp.nsimplify(SPECIAL['sin'][th]), 'gave the sine and forgot to divide by the cosine.'),
            (frac(sp.Rational(th, 45)), sp.Rational(th, 45), 'assumed tangent grows evenly with the angle, from tan 45° = 1.'),
        ]
    else:
        other = 'cos' if fn == 'sin' else 'sin'
        wrongs = [
            (surd(SPECIAL[other][th]), sp.nsimplify(SPECIAL[other][th]), f'gave {other} {th}°: sine and cosine swap between 30° and 60°.'),
            (surd(SPECIAL['tan'][th]), sp.nsimplify(SPECIAL['tan'][th]), f'gave tan {th}°.'),
            (frac(sp.Rational(th, 90) if fn == 'sin' else 1 - sp.Rational(th, 90)), sp.Rational(th, 90) if fn == 'sin' else 1 - sp.Rational(th, 90), f'assumed {fn} changes evenly from 0° to 90°, so {fn} {th}° = {frac(sp.Rational(th, 90) if fn == "sin" else 1 - sp.Rational(th, 90))}.'),
        ]
    picture = {30: 'In a 30-60-90 triangle with hypotenuse 2, the sides are 1 (opposite 30°) and √3 (opposite 60°).',
               45: 'In a 45-45-90 triangle with legs 1, the hypotenuse is √2.',
               60: 'In a 30-60-90 triangle with hypotenuse 2, the sides are 1 (opposite 30°) and √3 (opposite 60°).'}[th]
    ratio = {'sin': 'opposite ÷ hypotenuse', 'cos': 'adjacent ÷ hypotenuse', 'tan': 'opposite ÷ adjacent'}[fn]
    return {
        'title': 'A special angle',
        'prompt': f'What is {fn} {th}°?',
        'right': (surd(right), right),
        'reason': f'{picture} {fn} is {ratio}, so {fn} {th}° = {surd(right)}.',
        'wrongs': wrongs,
        'moral': 'Picture the triangle: 30-60-90 or 45-45-90.',
        'params': {'fn': fn, 'th': th}, 'steps': 2, 'size': 1,
    }


def trig_radians(r):
    d = r.choice([30, 45, 60, 90, 120, 135, 150, 180, 210, 225, 240, 270, 300, 315, 330, 360])
    c = sp.Rational(d, 180)
    return {
        'title': 'Degrees to radians',
        'prompt': f'How many radians is {d}°?',
        'right': (pi_label(c), c * pi),
        'reason': f'180° is π radians, so {d}° is {d}/180 of π: {pi_label(c)}.',
        'wrongs': [
            (pi_label(sp.Rational(d, 360)), sp.Rational(d, 360) * pi, 'used 360° = π, but a full turn is 2π.'),
            (pi_label(sp.Rational(d, 90)), sp.Rational(d, 90) * pi, 'used 90° = π, but π is a half turn.'),
            (pi_label(d), d * pi, 'multiplied by π without dividing by 180.'),
        ],
        'moral': 'π radians is a half turn: 180°.',
        'params': {'d': d}, 'steps': 1, 'size': 1,
    }


def trig_sohcahtoa(r):
    a, b, c = r.choice(TRIPLES)
    if r.random() < 0.5:
        a, b = b, a
    fn = r.choice(['sin', 'cos', 'tan'])
    # Right angle at C; angle A at (0, 0); side a = BC opposite A, b = AC adjacent, c hypotenuse.
    vals = {'sin': sp.Rational(a, c), 'cos': sp.Rational(b, c), 'tan': sp.Rational(a, b)}
    flips = {'sin': sp.Rational(c, a), 'cos': sp.Rational(c, b), 'tan': sp.Rational(b, a)}
    others = [f for f in ('sin', 'cos', 'tan') if f != fn]
    ratio = {'sin': 'opposite ÷ hypotenuse', 'cos': 'adjacent ÷ hypotenuse', 'tan': 'opposite ÷ adjacent'}
    return {
        'title': 'SOH CAH TOA',
        'prompt': f'In right triangle ABC, the right angle is at C. Side BC = {a}, AC = {b} and AB = {c}. What is {fn} A?',
        'right': (frac(vals[fn]), vals[fn]),
        'reason': f'From A, BC = {a} is opposite, AC = {b} is adjacent and AB = {c} is the hypotenuse. {fn} is {ratio[fn]}: {frac(vals[fn])}.',
        'wrongs': [
            (frac(vals[others[0]]), vals[others[0]], f'used {others[0]}, {ratio[others[0]]}.'),
            (frac(vals[others[1]]), vals[others[1]], f'used {others[1]}, {ratio[others[1]]}.'),
            (frac(flips[fn]), flips[fn], 'turned the ratio upside down.'),
        ],
        'moral': 'SOH CAH TOA: name the sides from the angle you\'re asked about.',
        'figure': FIG.triangle([(0, 0), (b, a), (b, 0)], f'Right triangle ABC with the right angle at C; BC = {a}, AC = {b}, AB = {c}.', sides=[(0, 2, str(b)), (1, 2, str(a)), (0, 1, str(c))], right=2, angles=[(0, '', True)], names=['A', 'B', 'C']),
        'params': {'a': a, 'b': b, 'fn': fn}, 'steps': 2, 'size': 2,
    }


def trig_height(r):
    th = r.choice([30, 45, 60])
    d = r.choice([6, 9, 10, 12, 15, 20, 24, 30, 40, 50])
    right = d * SPECIAL['tan'][th]
    return {
        'title': 'How tall?',
        'prompt': f'From {d} meters away on level ground, the top of a tower is {th}° above the horizontal. How tall is the tower?',
        'right': (f'{surd(right)} m', sp.nsimplify(right)),
        'reason': f'The height is opposite the {th}° angle and the {d} m is adjacent, so height = {d} × tan {th}° = {surd(right)} m.',
        'wrongs': [
            (f'{surd(d * SPECIAL["sin"][th])} m', sp.nsimplify(d * SPECIAL['sin'][th]), f'used sine, but {d} m is the ground, not the line of sight.'),
            (f'{surd(d * SPECIAL["cos"][th])} m', sp.nsimplify(d * SPECIAL['cos'][th]), 'used cosine.'),
            (f'{surd(d / SPECIAL["tan"][th])} m', sp.nsimplify(d / SPECIAL['tan'][th]), 'divided by tan instead of multiplying.'),
        ],
        'moral': 'Opposite and adjacent: that\'s tangent.',
        'figure': FIG.triangle([(0, 0), (d, 0), (d, float(right))], f'A right triangle: ground {d} m, a {th}° angle at the observer, and the tower\'s height marked with a question mark.', sides=[(0, 1, f'{d} m'), (1, 2, '?')], right=1, angles=[(0, f'{th}°', True)]),
        'params': {'th': th, 'd': d}, 'steps': 2, 'size': 2,
    }


def trig_identity(r):
    a, b, c = r.choice([(3, 4, 5), (5, 12, 13), (8, 15, 17), (7, 24, 25), (20, 21, 29), (9, 40, 41)])
    if r.random() < 0.5:
        a, b = b, a
    fn, other = r.choice([('sin', 'cos'), ('cos', 'sin')])
    s = sp.Rational(a, c)
    right = sp.Rational(b, c)
    return {
        'title': 'From one to the other',
        'prompt': f'The angle θ is between 0° and 90°, and {fn} θ = {frac(s)}. What is {other} θ?',
        'right': (frac(right), right),
        'reason': f'sin²θ + cos²θ = 1, so {other}²θ = 1 − ({frac(s)})² = {frac(1 - s * s)}, and {other} θ = {frac(right)} (positive, since θ is acute).',
        'wrongs': [
            (frac(1 - s), 1 - s, f'used sin θ + cos θ = 1; it\'s the squares that add to 1.'),
            (frac(1 / s), 1 / s, f'flipped {fn} θ upside down.'),
            (frac(s), s, f'assumed {other} θ equals {fn} θ, which is true only at 45°.'),
        ],
        'moral': 'sin²θ + cos²θ = 1: it\'s Pythagoras on the unit circle.',
        'params': {'a': a, 'c': c}, 'steps': 3, 'size': 2,
    }


def trig_mode(r):
    d = r.choice([20, 30, 40, 45, 50, 60, 70, 80])
    fn = r.choice(['sin', 'cos'])
    shown = sp.N(getattr(sp, fn)(d), 3)
    need(shown < 0, 'a positive reading would not look wrong')
    true = sp.N(getattr(sp, fn)(sp.rad(d)), 3)
    return {
        'title': 'A strange reading',
        'prompt': f'A calculator says {fn} {d} = {float(shown):.3f}, but {fn} {d}° should be about {float(true):.3f}. What went wrong?'.replace('-', '−'),
        'right': ('It is set to radians, not degrees', 'radians'),
        'reason': f'Read as {d} radians (about {d * 180 / 3.14159:.0f}°, far past a full turn), {fn} {d} really is {float(shown):.3f}.'.replace('-', '−') + f' Switch the calculator to degrees, or enter {pi_label(sp.Rational(d, 180))}.',
        'wrongs': [
            (f'{fn} {d}° is really negative', 'negative', f'{fn} is positive for every angle between 0° and 90°.'),
            ('It rounded badly', 'rounding', 'rounding can\'t turn a positive number negative.'),
            (f'{d}° is too large for {fn}', 'too large', f'{fn} works for any angle.'),
        ],
        'moral': 'Check degrees or radians before you trust a trig value.',
        'params': {'d': d, 'fn': fn}, 'steps': 2, 'size': 1,
    }


# ---------------------------------------------------------------- similarity

SHAPES = ['square', 'triangle', 'circle', 'map of a park', 'photo']


def sim_area_scale(r):
    k = r.choice([sp.Integer(2), sp.Integer(3), sp.Integer(4), sp.Integer(5), sp.Rational(1, 2), sp.Rational(1, 3)])
    shape = r.choice(SHAPES)
    how = {2: 'doubles', 3: 'triples', 4: 'becomes 4 times as long', 5: 'becomes 5 times as long', sp.Rational(1, 2): 'halves', sp.Rational(1, 3): 'shrinks to a third'}[k]
    length = 'Every length' if shape != 'circle' else 'The radius'
    return {
        'title': 'Scaling up',
        'prompt': f'{length} of a {shape} {how}, and the shape stays the same. What happens to its area?',
        'right': (times(k * k), k * k),
        'reason': f'Area grows with the square of the scale: ({frac(k)})² = {frac(k * k)}. A 1 × 1 square becomes {frac(k)} × {frac(k)}.',
        'wrongs': [
            (times(k), k, 'scaled area like length.'),
            (times(k ** 3), k ** 3, 'used the cube, which is for volume.'),
            (times(2 * k), 2 * k, 'doubled the scale factor instead of squaring it.'),
        ],
        'moral': 'Scale lengths by k: areas by k², volumes by k³.',
        'params': {'k': [k.p, k.q]}, 'steps': 1, 'size': 1,
    }


def sim_area_value(r):
    k = r.randint(2, 5)
    a = r.randint(2, 12)
    shape = r.choice(['triangles', 'rectangles', 'hexagons'])
    return {
        'title': 'A bigger copy',
        'prompt': f'Two {shape} are similar: every side of the larger is {k} times the matching side of the smaller. The smaller has area {a}. What is the larger one\'s area?',
        'right': (str(a * k * k), sp.Integer(a * k * k)),
        'reason': f'Areas scale by the square of the length ratio: {a} × {k}² = {a * k * k}.',
        'wrongs': [
            (str(a * k), sp.Integer(a * k), 'scaled the area like a length.'),
            (str(a * k ** 3), sp.Integer(a * k ** 3), 'used the cube, which is for volume.'),
            (str(a + k * k), sp.Integer(a + k * k), 'added the square of the scale instead of multiplying.'),
        ],
        'moral': 'Similar shapes: areas grow by the scale squared.',
        'params': {'k': k, 'a': a}, 'steps': 2, 'size': 2,
    }


def sim_missing_side(r):
    a = r.randint(2, 9)
    b = r.randint(2, 12)
    k = r.choice([2, 3, 4, sp.Rational(3, 2), sp.Rational(5, 2)])
    A = a * k
    need(sp.Rational(A).q == 1 and a != b, 'not whole')
    B = b * k
    need(sp.Rational(B).q == 1, 'not whole')
    return {
        'title': 'Similar triangles',
        'prompt': f'Two triangles are similar. The smaller has sides {a} and {b}; the matching sides of the larger are {A} and x. What is x?',
        'right': (frac(B), sp.Rational(B)),
        'reason': f'Every side is multiplied by the same factor, {A} ÷ {a} = {frac(k)}, so x = {b} × {frac(k)} = {frac(B)}.',
        'wrongs': [
            (frac(b + A - a), sp.Rational(b + A - a), f'added the difference, {A} − {a}, instead of multiplying by the scale.'),
            (frac(sp.Rational(b * a, A)), sp.Rational(b * a, A), 'used the scale factor upside down.'),
            (frac(sp.Rational(A * a, b)), sp.Rational(A * a, b), 'matched the wrong sides.'),
        ],
        'moral': 'Similar means multiplied by the same factor, not added to.',
        'params': {'a': a, 'b': b, 'A': int(A)}, 'steps': 2, 'size': 1,
    }


def sim_volume(r):
    k = r.choice([2, 3, 4, 5])
    thing = r.choice(['cube', 'ball', 'statue', 'box'])
    v = r.choice([1, 2, 3, 5, 10])
    return {
        'title': 'A bigger model',
        'prompt': f'A {thing} holds {v} liter{"s" if v != 1 else ""}. A copy is made with every length {k} times as long. How much does the copy hold?',
        'right': (f'{v * k ** 3} liters', sp.Integer(v * k ** 3)),
        'reason': f'Volume grows with the cube of the scale: {v} × {k}³ = {v * k ** 3} liters.',
        'wrongs': [
            (f'{v * k * k} liters', sp.Integer(v * k * k), 'used the square, which is for area.'),
            (f'{v * k} liters', sp.Integer(v * k), 'scaled volume like length.'),
            (f'{v * 3 * k} liters', sp.Integer(v * 3 * k), 'multiplied the scale by 3 instead of cubing it.'),
        ],
        'moral': 'Scale lengths by k: volumes by k³.',
        'params': {'k': k, 'v': v}, 'steps': 2, 'size': 2,
    }


def sim_scale_from_area(r):
    k = r.randint(2, 6)
    shape = r.choice(['similar triangles', 'similar rectangles', 'two maps of the same town'])
    return {
        'title': 'From area back to length',
        'prompt': f'For {shape}, the larger has {k * k} times the area of the smaller. How many times as long is each side of the larger?',
        'right': (times(k), sp.Integer(k)),
        'reason': f'Areas scale by the square of the length factor, so the length factor is √{k * k} = {k}.',
        'wrongs': [
            (times(k * k), sp.Integer(k * k), 'used the area factor for lengths.'),
            (times(sp.Rational(k * k, 2)), sp.Rational(k * k, 2), 'halved the area factor instead of taking its square root.'),
            (times(k ** 4), sp.Integer(k ** 4), 'squared it again instead of taking the root.'),
        ],
        'moral': 'Areas grow by k²: to get back to k, take the square root.',
        'params': {'k': k}, 'steps': 2, 'size': 1,
    }


# ---------------------------------------------------------------- the unit circle

QUADRANT = {1: 'first', 2: 'second', 3: 'third', 4: 'fourth'}


def quadrant(d):
    return 1 + (d % 360) // 90


def uc_sign(r):
    d = r.choice([d for d in range(95, 360, 5) if d % 90])
    fn = r.choice(['sin', 'cos', 'tan'])
    val = getattr(sp, fn)(sp.rad(d))
    sign = 'Positive' if val > 0 else 'Negative'
    other = 'Negative' if sign == 'Positive' else 'Positive'
    q = quadrant(d)
    point = {1: 'right and up', 2: 'left and up', 3: 'left and down', 4: 'right and down'}[q]
    why = {'sin': 'sin is the height (y)', 'cos': 'cos is the left-right position (x)', 'tan': 'tan is y ÷ x'}[fn]
    return {
        'title': 'Which sign?',
        'prompt': f'Is {fn} {d}° positive, negative or zero?',
        'right': (sign, sign.lower()),
        'reason': f'{d}° is in the {QUADRANT[q]} quarter of the unit circle, where the point is {point}. {why}, so it\'s {sign.lower()}.',
        'wrongs': [
            (other, other.lower(), f'used the signs of the first quarter, or mixed up which of x and y {fn} uses.'),
            ('Zero', 'zero', f'{fn} is zero only at {"0° and 180°" if fn != "cos" else "90° and 270°"}.'),
            ('It has no value', 'undefined', 'only tan has no value, at 90° and 270°.'),
        ],
        'moral': 'On the unit circle, cos is x and sin is y: their signs follow the quarter.',
        'params': {'d': d, 'fn': fn}, 'steps': 1, 'size': 1,
    }


def uc_reference(r):
    d = r.choice([d for d in range(100, 360, 5) if d % 90])
    q = quadrant(d)
    end = 180 if q in (2, 3) else 360
    ref = abs(end - d)
    to_y = min(abs(d - 90), abs(d - 270))
    wrong_end = abs((360 if end == 180 else 180) - d) if q != 2 else 360 - d
    return {
        'title': 'The reference angle',
        'prompt': f'What is the reference angle of {d}°, the acute angle its line makes with the x-axis?',
        'right': (deg(ref), sp.Integer(ref)),
        'reason': f'{d}° is in the {QUADRANT[q]} quarter. Measure to the nearest part of the x-axis, which is at {end}°: {ref}°.',
        'wrongs': [
            (deg(to_y), sp.Integer(to_y), 'measured to the y-axis instead of the x-axis.'),
            (deg(wrong_end), sp.Integer(wrong_end), 'measured to the far end of the x-axis.'),
            (deg(-ref), sp.Integer(-ref), 'subtracted the wrong way round: a reference angle is never negative.'),
        ],
        'moral': 'The reference angle is measured to the x-axis, never the y-axis.',
        'figure': FIG.unit_angle(d, f'The unit circle with a line at {d}° from the positive x-axis.'),
        'params': {'d': d}, 'steps': 2, 'size': 1,
    }


def uc_value(r):
    d = r.choice([120, 135, 150, 210, 225, 240, 300, 315, 330])
    fn = r.choice(['sin', 'cos'])
    val = sp.nsimplify(getattr(sp, fn)(sp.rad(d)))
    other = 'cos' if fn == 'sin' else 'sin'
    oval = sp.nsimplify(getattr(sp, other)(sp.rad(d)))
    q = quadrant(d)
    ref = {2: 180 - d, 3: d - 180, 4: 360 - d}[q]
    return {
        'title': 'Around the circle',
        'prompt': f'What is {fn} {d}°?',
        'right': (surd(val), val),
        'reason': f'The reference angle is {ref}°, so the size is {fn} {ref}° = {surd(abs(val))}. In the {QUADRANT[q]} quarter {fn} is {"positive" if val > 0 else "negative"}: {surd(val)}.',
        'wrongs': [
            (surd(-val), -val, f'got the size right but not the sign for the {QUADRANT[q]} quarter.'),
            (surd(oval), oval, f'gave {other} {d}°.'),
            (surd(-oval), -oval, f'mixed up {fn} and {other}, and the sign.'),
        ],
        'moral': 'Find the reference angle for the size, then the quarter for the sign.',
        'figure': FIG.unit_angle(d, f'The unit circle with a line at {d}° from the positive x-axis.'),
        'params': {'d': d, 'fn': fn}, 'steps': 3, 'size': 1,
    }


def uc_coterminal(r):
    if r.random() < 0.5:
        d = r.choice([x for x in range(375, 715, 5) if x % 90])
        right = d - 360
        wrongs = [
            (deg(d - 180), sp.Integer(d - 180), 'took away a half turn instead of a full turn.'),
            (deg(720 - d), sp.Integer(720 - d), 'went the wrong way round.'),
            (deg(d - 90 - 180), sp.Integer(d - 270), 'took away 270°, three quarter turns.'),
        ]
        prompt = f'Which angle from 0° up to 360° points the same way as {d}°?'
    else:
        a = r.choice([x for x in range(15, 345, 5) if x % 90])
        d = -a
        right = 360 - a
        wrongs = [
            (deg(a), sp.Integer(a), 'dropped the minus sign: −θ turns the other way.'),
            (deg(180 - a), sp.Integer(180 - a), 'added a half turn instead of a full turn.'),
            (deg(360 + a), sp.Integer(360 + a), 'added 360° to the size of the angle, ignoring its sign.'),
        ]
        prompt = f'Which angle from 0° up to 360° points the same way as {deg(d)}?'
    return {
        'title': 'The same direction',
        'prompt': prompt,
        'right': (deg(right), sp.Integer(right)),
        'reason': f'Adding or taking away full turns of 360° doesn\'t change the direction: {deg(d)} {"−" if d > 0 else "+"} 360° = {deg(right)}.',
        'wrongs': wrongs,
        'moral': 'A full turn, 360°, brings you back where you started.',
        'params': {'d': d}, 'steps': 1, 'size': 1,
    }


def uc_solve(r):
    fn, v, base = r.choice([('sin', sp.Rational(1, 2), 30), ('sin', sp.sqrt(2) / 2, 45), ('sin', sp.sqrt(3) / 2, 60),
                            ('cos', sp.Rational(1, 2), 60), ('cos', sp.sqrt(2) / 2, 45), ('cos', sp.sqrt(3) / 2, 30),
                            ('sin', -sp.Rational(1, 2), 30), ('cos', -sp.Rational(1, 2), 60)])
    if fn == 'sin':
        sols = sorted({base, 180 - base} if v > 0 else {180 + base, 360 - base})
        other = sorted({base, 360 - base} if v > 0 else {180 - base, 180 + base})
    else:
        sols = sorted({base, 360 - base} if v > 0 else {180 - base, 180 + base})
        other = sorted({base, 180 - base} if v > 0 else {180 + base, 360 - base})
    one = [sols[0]]
    swap = sorted({(x + 180) % 360 for x in sols})
    fmt = lambda s: ' and '.join(deg(x) for x in s)  # noqa: E731
    need(len({tuple(sols), tuple(other), tuple(swap), tuple(one)}) == 4, 'two answers coincide')
    return {
        'title': 'Every solution',
        'prompt': f'Find every angle θ from 0° up to 360° with {fn} θ = {surd(v)}.',
        'right': (fmt(sols), sols),
        'reason': f'{fn} θ = {surd(v)} at a reference angle of {base}°, in the two quarters where {fn} is {"positive" if v > 0 else "negative"}: {fmt(sols)}.',
        'wrongs': [
            (fmt(one), one, 'stopped at the first solution: there are two in a full turn.'),
            (fmt(other), other, f'used the symmetry of {"cos" if fn == "sin" else "sin"}, which mirrors across the other axis.'),
            (fmt(swap), swap, 'added 180° to each, which flips the sign.'),
        ],
        'moral': 'In a full turn, sin and cos hit most values twice.',
        'params': {'fn': fn, 'v': sp.srepr(sp.nsimplify(v))}, 'steps': 3, 'size': 1,
    }


# ---------------------------------------------------------------- Sunday capstones: several ideas at once

def cap_ladder(r):
    L = r.choice([4, 6, 8, 10, 12, 14, 16, 20])
    th = r.choice([30, 45, 60])
    right = sp.nsimplify(L * SPECIAL['sin'][th])
    return {
        'title': 'A ladder against a wall',
        'prompt': f'A {L} m ladder leans against a vertical wall, making a {th}° angle with the level ground. How high up the wall does it reach?',
        'right': (f'{surd(right)} m', right),
        'reason': f'The ladder is the hypotenuse and the height is opposite the {th}° angle: {L} × sin {th}° = {surd(right)} m.',
        'wrongs': [
            (f'{surd(L * SPECIAL["cos"][th])} m', sp.nsimplify(L * SPECIAL['cos'][th]), 'used cosine: that\'s how far the foot is from the wall.'),
            (f'{surd(L * SPECIAL["tan"][th])} m', sp.nsimplify(L * SPECIAL['tan'][th]), 'used tangent, but the ladder is the hypotenuse, not the ground.'),
            (f'{surd(sp.Rational(L * th, 90))} m', sp.Rational(L * th, 90), f'assumed the height grows evenly with the angle, {th}/90 of the ladder.'),
        ],
        'moral': 'Name the sides from the angle, then pick sin, cos or tan.',
        'figure': FIG.triangle([(0, 0), (L * float(SPECIAL['cos'][th]), 0), (L * float(SPECIAL['cos'][th]), float(right))], f'A {L} m ladder at {th}° to the ground, reaching up a wall; the height is marked with a question mark.', sides=[(0, 2, f'{L} m'), (1, 2, '?')], right=1, angles=[(0, f'{th}°', True)]),
        'params': {'L': L, 'th': th}, 'steps': 3, 'size': 2,
    }


def cap_square_in_circle(r):
    rad = r.randint(2, 12)
    return {
        'title': 'A square in a circle',
        'prompt': f'A square fits exactly inside a circle of radius {rad}, with all four corners on the circle. What is the square\'s area?',
        'right': (str(2 * rad * rad), sp.Integer(2 * rad * rad)),
        'reason': f'The square\'s diagonal is a diameter, {2 * rad}. A square with diagonal d has area d²/2: {(2 * rad) ** 2}/2 = {2 * rad * rad}. (Or: the side is {rad}√2, and ({rad}√2)² = {2 * rad * rad}.)',
        'wrongs': [
            (str(4 * rad * rad), sp.Integer(4 * rad * rad), 'took the diameter as the side, but the diameter is the diagonal.'),
            (str(rad * rad), sp.Integer(rad * rad), 'took the radius as the side.'),
            (pi_label(rad * rad), rad * rad * pi, 'gave the circle\'s area.'),
        ],
        'moral': 'A square in a circle has the diameter as its diagonal.',
        'figure': FIG.circle(f'A square with its four corners on a circle of radius {rad}.', points=[(45, ''), (135, ' '), (225, '  '), (315, '   ')], chords=[('', ' '), (' ', '  '), ('  ', '   '), ('   ', ''), ('O', '')]),
        'params': {'r': rad}, 'steps': 3, 'size': 2,
    }


def cap_circle_scale(r):
    c = r.randint(2, 10)
    k = r.choice([2, 3])
    rad = sp.Rational(c, 2)
    new = (k * rad) ** 2
    return {
        'title': 'A bigger circle',
        'prompt': f'A circle\'s circumference is {pi_label(c)}. Its radius is made {"twice" if k == 2 else "three times"} as long. What is the new circle\'s area?',
        'right': (pi_label(new), new * pi),
        'reason': f'Circumference 2πr = {pi_label(c)} gives r = {frac(rad)}. The new radius is {frac(k * rad)}, so the area is π · ({frac(k * rad)})² = {pi_label(new)}.',
        'wrongs': [
            (pi_label(k * rad * rad), k * rad * rad * pi, f'scaled the old area by {k}, like a length, instead of by {k * k}.'),
            (pi_label(k * c), k * c * pi, 'gave the new circumference.'),
            (pi_label((k * c) ** 2), (k * c) ** 2 * pi, 'squared the circumference\'s number instead of the radius.'),
        ],
        'moral': 'Find the radius first; then scale lengths by k and areas by k².',
        'params': {'c': c, 'k': k}, 'steps': 3, 'size': 2,
    }


def cap_clock(r):
    h = r.randint(1, 11)
    m = r.choice([10, 15, 20, 30, 40, 45, 50])
    hour = (h % 12) * 30 + sp.Rational(m, 2)
    minute = 6 * m
    diff = abs(hour - minute)
    right = min(diff, 360 - diff)
    naive = abs(30 * h - minute)
    naive = min(naive, 360 - naive)
    need(right != naive, 'the hour hand\'s move doesn\'t matter here')
    return {
        'title': 'The hands of a clock',
        'prompt': f'What is the smaller angle between the hour and minute hands of a clock at {h}:{m:02d}?',
        'right': (deg(right), right),
        'reason': f'The minute hand is at {m} × 6 = {minute}°. The hour hand moves too: {h} × 30 + {m} × 0.5 = {deg(hour)}. The gap is {deg(diff)}{f", and the smaller angle is 360 − {deg(diff)[:-1]} = {deg(right)}" if diff > 180 else ""}.',
        'wrongs': [
            (deg(naive), naive, f'left the hour hand pointing straight at the {h}, but it moves toward the next hour.'),
            (deg(360 - right), 360 - right, 'gave the larger angle, the long way round.'),
            (deg(hour), hour, 'gave where the hour hand points, measured from 12, not the angle between the hands.'),
        ],
        'moral': 'Both hands move: the hour hand turns half a degree a minute.',
        'params': {'h': h, 'm': m}, 'steps': 3, 'size': 2,
    }


def cap_shadow(r):
    h = r.choice([1, 2, 3, 4, 5])
    s = r.choice([2, 3, 4, 5, 6, 8])
    S = r.choice([12, 15, 18, 20, 24, 30, 36, 40])
    need(h != s, 'same')
    H = sp.Rational(h * S, s)
    need(H.q in (1, 2), 'awkward fraction')
    return {
        'title': 'Shadows',
        'prompt': f'At the same moment, a {h} m pole casts {"an" if s == 8 else "a"} {s} m shadow and a tree casts {"an" if S == 18 else "a"} {S} m shadow on level ground. How tall is the tree?',
        'right': (f'{float(H):g} m', H),
        'reason': f'The sun\'s rays make the same angle for both, so the two triangles are similar: height ÷ shadow is the same. Tree = {S} × {h}/{s} = {float(H):g} m.',
        'wrongs': [
            (f'{float(sp.Rational(s * S, h)):g} m', sp.Rational(s * S, h), 'used shadow ÷ height, the ratio upside down.'),
            (f'{h + S - s} m', sp.Integer(h + S - s), 'added the extra shadow length to the pole\'s height instead of scaling.'),
            (f'{S} m', sp.Integer(S), 'assumed things are as tall as their shadows.'),
        ],
        'moral': 'Same sun, same angle: similar triangles.',
        'params': {'h': h, 's': s, 'S': S}, 'steps': 3, 'size': 2,
    }


# ---------------------------------------------------------------- the catalog

TEMPLATES = {
    # key: (concept, level, make)
    'tri-third-angle': ('triangles', 1, tri_third_angle),
    'tri-isosceles': ('triangles', 1, tri_isosceles),
    'tri-area': ('triangles', 1, tri_area),
    'tri-hypotenuse': ('triangles', 2, tri_hypotenuse),
    'tri-leg': ('triangles', 2, tri_leg),
    'tri-exterior': ('triangles', 2, tri_exterior),
    'tri-polygon': ('triangles', 3, tri_polygon),
    'tri-special': ('triangles', 3, tri_special),
    'circ-area': ('circles', 1, circ_area),
    'circ-circumference': ('circles', 1, circ_circumference),
    'circ-radius': ('circles', 2, circ_radius_from_area),
    'circ-arc': ('circles', 2, circ_arc),
    'circ-sector': ('circles', 3, circ_sector),
    'circ-thales': ('circles', 3, circ_thales),
    'circ-inscribed': ('circles', 3, circ_inscribed),
    'trig-radians': ('trigonometry', 1, trig_radians),
    'trig-special': ('trigonometry', 2, trig_special),
    'trig-sohcahtoa': ('trigonometry', 2, trig_sohcahtoa),
    'trig-identity': ('trigonometry', 2, trig_identity),
    'trig-height': ('trigonometry', 3, trig_height),
    'trig-mode': ('trigonometry', 3, trig_mode),
    'sim-area-scale': ('similarity', 1, sim_area_scale),
    'sim-missing-side': ('similarity', 1, sim_missing_side),
    'sim-area-value': ('similarity', 2, sim_area_value),
    'sim-volume': ('similarity', 3, sim_volume),
    'sim-scale-from-area': ('similarity', 3, sim_scale_from_area),
    'uc-sign': ('unitcircle', 1, uc_sign),
    'uc-reference': ('unitcircle', 1, uc_reference),
    'uc-value': ('unitcircle', 2, uc_value),
    'uc-coterminal': ('unitcircle', 2, uc_coterminal),
    'uc-solve': ('unitcircle', 3, uc_solve),
    # Sunday capstones mix several ideas; in Unlimited they are filed as "mixed", level 3.
    'cap-ladder': ('mixed', 4, cap_ladder),
    'cap-square-in-circle': ('mixed', 4, cap_square_in_circle),
    'cap-circle-scale': ('mixed', 4, cap_circle_scale),
    'cap-clock': ('mixed', 4, cap_clock),
    'cap-shadow': ('mixed', 4, cap_shadow),
}
