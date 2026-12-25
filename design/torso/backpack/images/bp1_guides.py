#!/usr/bin/env python3
"""True-scale guide pages for the three backpack directions (Pillow only, no Blender).

    python3 design/torso/backpack/images/bp1_guides.py [boosters|wings|engine|silhouettes|moves ...]

BACK, SIDE, FRONT and the black figure are the approved turnaround's own pixels with today's backpack
taken off and the new one drawn on as blocks, so the 3.8 m deep chest and every proportion are the approved ones.
REAR has no approved picture, so there the robot is blocks too. Guides fix size, place and count, never surface.
Robot metres: X to its right, Y forward, Z up, sole 0.
"""
import math
import sys
from array import array
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ART = HERE.parents[2] / "visual-design/turnaround/turnaround-v3.jpg"
SS, W, H = 2, 1536, 1024
PPM, GROUND = 53.4, 975                                    # turnaround: px per metre, sole line
CENTRE = {"front": 303, "side": 744, "back": 1200}         # page x of the robot's centre line in each view
SHELL, METAL, DARK, OCHRE, RED = "#d2c8bc", "#5a5b5d", "#37383a", "#d4861d", "#c2332a"
BRONZE, GLOW, ROD = "#a8691f", "#ffae35", "#8d8f92"
NAVY = (18, 18, 92)
FONT = "/System/Library/Fonts/Supplemental/DIN Alternate Bold.ttf"
rad = math.radians


# --- vectors and solids ----------------------------------------------------------------------
def add(a, b, k=1.0):
    return tuple(p + k * q for p, q in zip(a, b))


def dot(a, b):
    return sum(p * q for p, q in zip(a, b))


def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def unit(a):
    m = math.sqrt(dot(a, a)) or 1
    return tuple(p / m for p in a)


def at(o, *steps):
    """o moved by each (direction, distance)."""
    for d, k in steps:
        o = add(o, d, k)
    return o


def octagon(w, d, c):
    a, b, c = w / 2, d / 2, min(c, w / 2.01, d / 2.01)
    return [(a, -b + c), (a, b - c), (a - c, b), (-a + c, b), (-a, b - c), (-a, -b + c), (-a + c, -b), (a - c, -b)]


class Solid:
    """Faces (points, colour, lit) and ink lines."""

    def __init__(s):
        s.faces, s.lines = [], []

    def face(s, pts, colour, lit=False):
        s.faces.append((pts, colour, lit))

    def ink(s, pts, closed=True):
        s.lines += zip(pts, pts[1:] + (pts[:1] if closed else []))

    def loft(s, rings, colour, caps=True, ribs=True):
        n = len(rings[0])
        for p, q in zip(rings, rings[1:]):
            for i in range(n):
                s.face([p[i], p[(i + 1) % n], q[(i + 1) % n], q[i]], colour)
                if ribs:
                    s.lines.append((p[i], q[i]))
        for r in rings:
            s.ink(r)
        if caps:
            s.face(rings[0], colour)
            s.face(rings[-1], colour)

    def stack(s, levels, colour):
        """Chamfered rectangles in XY at rising heights: (z, x0, x1, y0, y1, chamfer)."""
        s.loft([[((x0 + x1) / 2 + p, (y0 + y1) / 2 + q, z) for p, q in octagon(x1 - x0, y1 - y0, c)] for z, x0, x1, y0, y1, c in levels], colour)

    def beam(s, o, axis, u, levels, colour):
        """Chamfered rectangles along an axis: (distance, width along u, depth, chamfer)."""
        axis = unit(axis)
        v = unit(cross(axis, u))
        u = cross(v, axis)
        s.loft([[at(o, (axis, k), (u, p), (v, q)) for p, q in octagon(w, d, c)] for k, w, d, c in levels], colour)

    def plate(s, o, u, v, pts, t0, t1, colour, bevel=.07):
        """A flat outline in the u, v plane from depth t0 to t1 along its normal, edges bevelled."""
        u, v = unit(u), unit(v)
        n = unit(cross(u, v))
        cx, cy = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
        def ring(k, t):
            out = []
            for x, y in pts:
                m = math.hypot(x - cx, y - cy) or 1
                f = 1 - k * 1.3 / m
                out.append(at(o, (u, cx + (x - cx) * f), (v, cy + (y - cy) * f), (n, t)))
            return out
        g = 1 if t1 > t0 else -1
        s.loft([ring(bevel, t0), ring(0, t0 + g * bevel), ring(0, t1 - g * bevel), ring(bevel, t1)], colour)

    def round(s, o, axis, levels, colour, n=28, caps=True, lit=False):
        """Circles along an axis: (distance, radius)."""
        axis = unit(axis)
        u = unit(cross(axis, (0, 0, 1) if abs(axis[2]) < .9 else (1, 0, 0)))
        v = cross(axis, u)
        rings = [[at(o, (axis, k), (u, r * math.cos(2 * math.pi * i / n)), (v, r * math.sin(2 * math.pi * i / n))) for i in range(n)] for k, r in levels]
        for p, q in zip(rings, rings[1:]):
            for i in range(n):
                s.face([p[i], p[(i + 1) % n], q[(i + 1) % n], q[i]], colour, lit)
        if not lit:
            for r in rings:
                s.ink(r)
        if caps:
            s.face(rings[0], colour, lit)
            s.face(rings[-1], colour, lit)

    def bell(s, o, axis, r0, r1, length):
        """Engine bell: ribbed dark outside, bronze inside and lip, ember deep in the throat."""
        k = r1 - r0
        s.round(o, axis, [(0, r0), (.22 * length, r0 + .42 * k), (.24 * length, r0 + .50 * k), (.55 * length, r0 + .76 * k), (.57 * length, r0 + .83 * k), (length, r1)], METAL, caps=False)
        s.round(o, axis, [(length, r1), (length + .03, r1 * .96), (length, r1 * .88)], OCHRE, caps=False)
        s.round(o, axis, [(length, r1 * .88), (.5 * length, r0 + .45 * k)], BRONZE, caps=False)
        s.round(o, axis, [(.5 * length, r0 + .45 * k), (.14 * length, r0 * .8), (.13 * length, r0 * .56)], DARK, caps=False)
        s.round(o, axis, [(.13 * length, r0 * .56), (.14 * length, .01)], GLOW, caps=False, lit=True)

    def turn(s, o, axis, deg):
        """Everything so far, turned about an axis through o."""
        a, c, n = unit(axis), math.cos(rad(deg)), math.sin(rad(deg))
        def f(p):
            d = add(p, o, -1)
            k = dot(a, d) * (1 - c)
            x = cross(a, d)
            return tuple(o[i] + d[i] * c + x[i] * n + a[i] * k for i in range(3))
        s.faces = [([f(p) for p in pts], col, lit) for pts, col, lit in s.faces]
        s.lines = [(f(p), f(q)) for p, q in s.lines]
        return s

    def join(s, *others):
        for o in others:
            s.faces += o.faces
            s.lines += o.lines
        return s


X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)


# --- the three backpacks ---------------------------------------------------------------------
def boosters(pose="flight"):
    """A: two tall boosters leaning out in a V, one great bell each, intakes looking forward past the head."""
    out = Solid()
    for s in (-1, 1):
        b = Solid()
        o, a = (s * 1.92, -2.32, 14.25), unit((s * .215, .075, 1))
        out_, u = (s, 0, 0), (1, 0, 0)
        b.beam(o, a, u, [(-2.30, 1.24, 1.15, .28), (-1.55, 1.62, 1.50, .36), (-.42, 1.78, 1.62, .36), (-.36, 1.64, 1.48, .34)], SHELL)
        b.beam(o, a, u, [(-.38, 1.46, 1.32, .3), (.26, 1.46, 1.32, .3)], METAL)
        b.beam(o, a, u, [(.24, 1.66, 1.50, .34), (.30, 1.80, 1.64, .36), (2.02, 1.84, 1.68, .36), (2.08, 1.70, 1.54, .34)], SHELL)
        b.beam(o, a, u, [(2.0, 1.5, 1.36, .3), (2.30, 1.5, 1.36, .3)], METAL)
        # nose: slanted top, high on the outside like the crest
        v = unit(cross(a, u))
        ua = cross(v, a)
        rise = lambda p: .30 * s * p / .8
        ring = lambda k, w, d, c, sl=0: [at(o, (a, k + sl * rise(p)), (ua, p), (v, q)) for p, q in octagon(w, d, c)]
        b.loft([ring(2.26, 1.72, 1.56, .34), ring(2.32, 1.86, 1.70, .36), ring(3.68, 1.86, 1.66, .36, .6), ring(4.12, 1.50, 1.24, .34, 1)], SHELL)
        # ochre outer corner, as on the pauldrons
        b.loft([[at(o, (a, k), (ua, s * p), (v, q)) for p, q in ((e, -g), (e, g), (f, g), (f, -g))] for k, e, f, g in ((2.95, .955, .70, .50), (3.98, .955, .66, .50), (4.46, .78, .30, .40))], OCHRE)
        fwd = at((0, 0, 0), (v, 1 if v[1] > 0 else -1))
        f0 = at(o, (a, 3.03), (fwd, .82))
        for (w, h, t, col) in ((1.34, 1.16, .10, OCHRE), (1.06, .88, .13, DARK)):
            b.plate(f0, ua, a, [(-w / 2, -h / 2 + .12), (-w / 2 + .12, -h / 2), (w / 2 - .12, -h / 2), (w / 2, -h / 2 + .12), (w / 2, h / 2 - .12), (w / 2 - .12, h / 2), (-w / 2 + .12, h / 2), (-w / 2, h / 2 - .12)], -t if cross(ua, a)[1] < 0 else t, 0, col, .03)
        for i in (-.32, 0, .32):
            b.beam(at(f0, (ua, i), (fwd, .12)), a, u, [(-.40, .10, .12, .02), (.40, .10, .12, .02)], METAL)
        # trunnion, bell, fin
        b.round(at(o, (a, -.06), (ua, s * .66)), (s, 0, 0), [(0, .50), (.32, .50), (.36, .43)], METAL)
        b.round(at(o, (a, -.06), (ua, s * 1.02)), (s, 0, 0), [(0, .26), (.06, .26)], OCHRE)
        kick = unit((-s * .10, -.42, -1))
        g = at(o, (a, -2.28))
        b.round(g, kick, [(-.1, .56), (.22, .56), (.24, .48), (.3, .48)], METAL)
        b.bell(at(g, (kick, .24)), kick, .46, .86, 1.26)
        b.plate(at(o, (v, 0)), at((0, 0, 0), (ua, s)), a, [(.76, -.62), (1.02, -.80), (1.48, -1.9), (1.48, -2.85), (1.28, -2.85), (.60, -2.10)], -.13, .13, SHELL, .05)
        b.plate(at(o, (v, 0)), at((0, 0, 0), (ua, s)), a, [(1.26, -2.42), (1.50, -2.32), (1.50, -2.88), (1.26, -2.88)], -.145, .145, OCHRE, .03)
        # recessed slots on the back
        for k0, k1 in ((-1.6, -.7), (.62, 1.75)):
            b.beam(at(o, (fwd, -.83), (ua, s * .30)), a, u, [(k0, .16, .05, .02), (k1, .16, .05, .02)], DARK)
        b.beam(at(o, (fwd, -.82), (a, 3.05)), a, u, [(-.42, 1.0, .10, .06), (.42, 1.0, .10, .06)], DARK)
        # ram from the spine to the booster's foot
        p, q = (s * .42, -2.25, 13.35), at(o, (a, -2.05), (fwd, -.1), (ua, -s * .5))
        d = unit(add(q, p, -1))
        b.round(p, d, [(0, .13), (.55, .13)], METAL, 14)
        b.round(p, d, [(.5, .08), (1.0, .08)], ROD, 14)
        if pose == "open":
            b.turn((s * 2.45, -1.50, 14), Z, s * 62)
        elif pose == "moves":
            b.turn(o, X, -14)
        out.join(b)
    c = Solid()
    c.stack([(12.75, -.42, .42, -2.10, -1.35, .12), (13.1, -.56, .56, -2.35, -1.35, .16), (15.1, -.62, .62, -2.35, -1.35, .16), (15.34, -.45, .45, -2.1, -1.45, .14)], METAL)
    c.plate((0, -2.36, 0), X, Z, [(-.46, 13.4), (-.3, 13.1), (.3, 13.1), (.46, 13.4), (.46, 14.95), (.3, 15.15), (-.3, 15.15), (-.46, 14.95)], 0, .16, SHELL, .05)
    if pose != "open":
        c.beam((0, -2.35, 14.2), X, Z, [(-1.3, .66, .66, .14), (1.3, .66, .66, .14)], METAL)
    return out.join(c)


def wings(pose="flight"):
    """B: four slab wings that hang like a cape and swing up over the shoulders, above a row of four engines."""
    out = Solid()
    out.stack([(13.55, -.95, .95, -2.35, -1.38, .2), (13.9, -1.28, 1.28, -2.62, -1.38, .28), (15.2, -1.36, 1.36, -2.62, -1.38, .3), (15.75, -.85, .85, -2.25, -1.42, .24)], SHELL)
    out.plate((0, -2.62, 0), X, Z, [(-.62, 14.0), (.62, 14.0), (.80, 14.9), (.5, 15.25), (-.5, 15.25), (-.80, 14.9)], 0, .10, METAL, .04)
    out.plate((0, -2.70, 0), X, Z, [(-.44, 14.12), (.44, 14.12), (.56, 14.85), (.36, 15.1), (-.36, 15.1), (-.56, 14.85)], 0, .10, SHELL, .04)
    for s in (-1, 1):
        o = (s * 1.52, -2.10, 14.75)
        out.round(at(o, (Y, .62)), (0, -1, 0), [(0, .50), (1.22, .50), (1.28, .42)], METAL)
        out.round(at(o, (Y, -.66)), (0, -1, 0), [(0, .27), (.08, .27)], OCHRE)
        up, low = {"flight": (56, 27), "moves": (-84, -73), "open": (-84, -73)}[pose]
        for el, y, L, k in ((up, .16, 5.35, 1.0), (low, -.26, 4.35, .92)):
            sw = .20 if pose == "flight" else .05
            d = unit((s * math.cos(rad(el)), -sw, math.sin(rad(el))))
            n = unit(cross(d, (0, 1, 0)))
            n = n if (n[2] > 0) == (math.cos(rad(el)) > 0) else tuple(-c for c in n)
            if abs(el) > 60:
                n = (s * 1.0, 0, 0) if n[0] * s < 0 else n
            r = at(o, (Y, y))
            t = .17
            b = Solid()
            b.plate(r, d, n, [(.1, -.24), (.1, .24), (1.35, .36), (1.35, -.36)], -.15, .15, METAL, .04)
            b.plate(r, d, n, [(1.0, -.32 * k), (.95, .36 * k), (1.75, .74 * k), (L - 1.52, 1.06 * k), (L - 1.52, -.50 * k), (1.7, -.56 * k)], -t, t, SHELL, .07)
            b.plate(r, d, n, [(L - 1.50, -.50 * k), (L - 1.50, 1.06 * k), (L - .84, 1.16 * k), (L, .34 * k), (L - .16, .06 * k), (L - .86, -.46 * k)], -t * .85, t * .85, SHELL, .07)
            b.plate(r, d, n, [(L - 1.02, 1.17 * k), (L - .82, 1.21 * k), (L + .05, .35 * k), (L - .12, .04 * k), (L - .30, .24 * k), (L - .98, .90 * k)], -t, t, OCHRE, .04)
            b.plate(r, d, n, [(1.55, -.48 * k), (L - 1.0, -.40 * k), (L - 1.25, -.78 * k), (1.95, -.88 * k)], -.09, .09, METAL, .03)
            for g in (-1, 1):
                b.plate(at(r, (cross(d, n), g * t)), d, n, [(1.9, .26 * k), (L - 1.85, .40 * k), (L - 1.85, .20 * k), (1.9, .06 * k)], -.02, .02, DARK, .005)
            out.join(b)
    e = Solid()
    for s in (-1, 1):
        a = unit((s, 0, .20))
        e.beam((0, -2.02, 12.92), a, Y, [(.02, 1.20, 1.20, .30), (2.20, 1.20, 1.20, .30), (2.46, .84, .84, .24)], SHELL)
        for x in (.63, 1.84):
            p, d = (s * x, -2.22, 12.80 + .20 * x), unit((0, -.80, -.60))
            e.round(p, d, [(.1, .60), (.42, .60), (.46, .52)], METAL)
            e.bell(at(p, (d, .42)), d, .42, .60, .86)
        e.beam((0, -2.02, 12.92), a, Y, [(1.12, 1.24, 1.24, .30), (1.32, 1.24, 1.24, .30)], METAL)
        e.plate((s * 2.30, -2.02, 13.38), Y, Z, [(-.40, -.30), (.40, -.30), (.40, .30), (-.40, .30)], s * .02, s * .22, OCHRE, .05)
    e.plate((0, -1.30, 0), X, Z, [(-1.02, 12.5), (1.02, 12.5), (.88, 11.55), (.55, 11.2), (-.55, 11.2), (-.88, 11.55)], 0, .42, SHELL, .08)
    e.plate((0, -1.70, 0), X, Z, [(-.5, 11.98), (.5, 11.98), (.42, 11.5), (-.42, 11.5)], 0, .05, DARK, .02)
    if pose == "open":
        e.turn((0, -2.62, 13.75), X, -88)
    return out.join(e)


def engine(pose="flight"):
    """C: one vast engine high on the back, in two armour shells that flare up into a second pair of shoulders."""
    out = Solid()
    n = unit((0, -1, -.16))
    c = (0, -1.42, 14.55)
    # frame behind everything
    out.plate((0, -1.42, 0), X, Z, [(-1.1, 12.75), (1.1, 12.75), (1.9, 13.6), (2.15, 15.6), (1.2, 16.2), (-1.2, 16.2), (-2.15, 15.6), (-1.9, 13.6)], 0, .62, METAL, .1)
    out.plate((0, -1.50, 0), X, Z, [(-1.02, 16.02), (1.02, 16.02), (.86, 16.42), (-.86, 16.42)], 0, .95, SHELL, .1)
    for s in (-1, 1):
        b, h = Solid(), Solid()
        m = lambda pts: [(s * x, z) for x, z in pts]
        h.plate((0, -1.45, 0), X, Z, m([(1.22, 15.98), (1.66, 17.45), (2.80, 17.95), (3.62, 16.85), (3.50, 15.72), (1.92, 15.36)]), 0, 1.25, SHELL, .2)
        b.plate((0, -1.45, 0), X, Z, m([(1.92, 15.24), (3.48, 15.60), (3.30, 14.55), (2.58, 13.45), (1.80, 13.70)]), 0, 1.50, SHELL, .24)
        b.plate((0, -1.45, 0), X, Z, m([(1.72, 13.58), (2.50, 13.34), (2.02, 12.45), (1.06, 12.18), (.98, 12.80)]), 0, 1.36, SHELL, .2)
        h.plate((0, -1.40, 0), X, Z, m([(2.62, 17.92), (2.86, 18.00), (3.68, 16.90), (3.62, 16.45), (3.36, 16.62), (2.74, 17.45)]), 0, 1.36, OCHRE, .1)
        b.plate((0, -1.55, 0), X, Z, m([(1.75, 15.0), (3.2, 15.2), (3.2, 15.9), (1.75, 15.9)]), 0, 1.0, METAL, .06)
        b.plate((0, -1.55, 0), X, Z, m([(1.75, 13.2), (2.4, 13.2), (2.5, 14.0), (1.75, 14.0)]), 0, 1.0, METAL, .06)
        for x in (1.95, 2.35, 2.75):                        # upright slots, front and back of the raised shoulder
            for y in (-1.41, -2.68):
                h.plate((0, y, 0), X, Z, m([(x, 16.15), (x + .17, 16.18), (x + .17, 17.0), (x, 16.9)]), 0, .06, DARK, .01)
        b.plate((0, -2.93, 0), X, Z, m([(2.25, 14.15), (2.42, 14.25), (2.72, 15.0), (2.5, 15.0)]), 0, .05, DARK, .01)
        b.join(h.turn((0, -1.45, 15.5), X, 15))
        if pose == "moves":
            b.turn((s * 3.30, -1.45, 14), Z, s * 55)
        out.join(b)
    out.round(c, n, [(.5, 1.62), (.78, 1.62), (.84, 1.50)], METAL, 40)
    out.round(c, n, [(.7, 1.18), (.94, 1.18)], METAL, 36)
    for t in (45, 135, 225, 315):                           # rams that swing the bell
        w = (math.cos(rad(t)), 0, math.sin(rad(t)))
        p, q = at(c, (n, .80), (w, 1.44)), at(c, (n, 1.42), (w, 1.44))
        out.round(p, add(q, p, -1), [(0, .17), (.34, .17)], METAL, 14)
        out.round(p, add(q, p, -1), [(.3, .10), (.66, .10)], ROD, 14)
    out.bell(at(c, (n, .86)), n, 1.02, 1.62, 1.06)
    if pose != "open":                                      # the cover under the engine lifts off the core's door
        out.plate((0, -1.16, 0), X, Z, [(-.72, 12.62), (.72, 12.62), (.92, 12.3), (.86, 11.5), (.6, 11.22), (-.6, 11.22), (-.86, 11.5), (-.92, 12.3)], 0, .22, SHELL, .07)
    return out


# --- the robot in blocks, for REAR only --------------------------------------------------------
def robot(yaw=0, arms=True):
    r = Solid()
    r.stack([(11.3, -1.05, 1.05, -.90, 1.0, .2), (12.5, -1.62, 1.62, -1.15, 1.5, .3), (13.2, -1.85, 1.85, -1.2, 1.7, .3), (15.15, -2.0, 2.0, -1.2, 1.7, .3), (15.42, -1.3, 1.3, -.9, 1.1, .3)], DARK)
    r.plate((0, -1.0, 0), X, Z, [(-.6, 12.5), (.6, 12.5), (.6, 15.12), (-.6, 15.12)], 0, .42, SHELL)
    for s in (-1, 1):
        m = lambda pts: [(s * x, z) for x, z in pts]
        r.plate((0, -1.0, 0), X, Z, m([(.65, 15.12), (2.12, 15.12), (2.40, 14.6), (2.20, 13.2), (1.70, 12.5), (.65, 12.5)]), 0, .42, SHELL)
        r.plate((0, 2.3, 0), X, Z, m([(.65, 15.2), (2.0, 15.2), (2.4, 14.7), (2.2, 13.3), (1.6, 12.6), (.65, 12.9)]), 0, 1.0, SHELL, .2)
        if arms:
            r.round((s * 1.7, 0, 14.3), (s, 0, 0), [(0, .8), (1.0, .8)], DARK)
            r.plate((0, 1.07, 0), X, Z, m([(2.2, 15.3), (3.6, 15.37), (4.25, 14.6), (4.25, 13.4), (3.7, 13.08), (2.75, 13.25), (2.85, 14.5), (2.2, 14.9)]), 0, 2.06, SHELL, .09)
            for q in ([(3.42, 15.42), (3.63, 15.42), (4.31, 14.62), (4.31, 14.38), (4.0, 14.5), (3.6, 15.0)], [(4.31, 13.38), (3.72, 13.02), (3.55, 13.05), (3.62, 13.3), (4.0, 13.45), (4.31, 13.62)]):
                r.plate((0, 1.10, 0), X, Z, m(q), 0, 2.12, OCHRE, .05)
            r.beam((s * 2.98, 0, 13.3), (s * .30, 0, -1), X, [(0, 1.05, 1.15, .22), (.15, 1.2, 1.25, .25), (1.35, 1.1, 1.15, .22)], SHELL)
            r.round((s * 3.42, -.45, 11.62), Y, [(0, .34), (.9, .34)], DARK, 18)
            r.beam((s * 3.42, 0, 12.1), (s * .1, 0, -1), X, [(0, .7, .75, .15), (.8, .7, .75, .15)], DARK)
            r.beam((s * 3.62, 0, 11.35), (s * .22, 0, -1), X, [(0, 1.05, 1.2, .26), (.5, 1.45, 1.6, .32), (1.6, 1.3, 1.5, .3), (2.2, 1.0, 1.15, .24)], SHELL)
            r.beam((s * 4.20, 0, 11.0), (s * .30, 0, -1), X, [(0, .40, .9, .05), (1.1, .40, .9, .05)], OCHRE)
            r.beam((s * 4.18, 0, 9.05), (s * .1, 0, -1), X, [(0, .95, 1.0, .16), (.75, .9, 1.0, .16)], SHELL)
            r.beam((s * 4.12, .05, 8.35), (s * .02, 0, -1), X, [(0, .95, 1.05, .2), (.75, .85, .95, .2)], DARK)
        r.stack([(8.35 - 2.3, s * 1.2 - .75, s * 1.2 + .75, -.8, .95, .3), (7.3, s * 1.3 - 1.1, s * 1.3 + 1.1, -1.1, 1.2, .4), (8.4, s * 1.3 - 1.05, s * 1.3 + 1.05, -1.0, 1.1, .4), (8.8, s * 1.25 - .7, s * 1.25 + .7, -.7, .8, .3)], SHELL)
        r.plate((0, -.6, 0), X, Z, m([(1.9, 10.15), (2.38, 10.15), (2.38, 9.0), (2.1, 8.9), (1.9, 9.2)]), 1.2, 0, SHELL)
        r.plate((0, -1.0, 0), X, Z, m([(1.60, 10.42), (1.88, 10.35), (1.88, 9.4), (1.60, 9.25)]), 0, .47, OCHRE, .05)
    r.stack([(8.7, -1.7, 1.7, -.8, .8, .2), (10.4, -1.7, 1.7, -.9, .9, .2), (10.45, -1.42, 1.42, -.8, .9, .2), (11.3, -1.35, 1.35, -.8, .95, .2)], DARK)
    r.plate((0, -1.0, 0), X, Z, [(-1.6, 10.42), (-.75, 10.42), (-.6, 10.2), (.6, 10.2), (.75, 10.42), (1.6, 10.42), (1.6, 9.25), (.85, 8.8), (-.85, 8.8), (-1.6, 9.25)], 0, .47, SHELL)
    h = Solid()
    h.stack([(15.2, -.55, .55, -.6, .6, .15), (15.6, -.55, .55, -.6, .6, .15)], DARK)
    h.stack([(15.48, -.86, .86, -1.12, .55, .2), (15.7, -.92, .92, -1.18, .6, .2), (16.55, -.80, .80, -1.10, .78, .24), (16.85, -.62, .62, -.95, .80, .24), (17.12, -.38, .38, -.75, .45, .14)], SHELL)
    h.stack([(15.42, -.40, .40, .3, .85, .12), (15.9, -.55, .55, .3, 1.06, .16), (16.35, -.62, .62, .3, .98, .12)], DARK)
    h.stack([(16.32, -.72, .72, .3, 1.12, .16), (16.62, -.66, .66, .3, 1.14, .16)], SHELL)
    h.stack([(16.45, -.2, .2, .7, 1.24, .06), (16.95, -.16, .16, .7, 1.10, .06)], OCHRE)
    for s in (-1, 1):
        h.plate((s * .92, 0, 0), Y, Z, [(-1.0, 15.62), (.5, 15.55), (.62, 16.5), (-.98, 16.62)], 0, s * .26, SHELL, .05)
        h.plate((s * .92, 0, 0), Y, Z, [(-.86, 15.62), (-.62, 15.62), (-.55, 16.6), (-.79, 16.6)], 0, s * .28, OCHRE, .02)
        h.plate((s * .34, .98, 16.24), X, Z, [(-.22, -.05), (.22, -.05), (.24, .06), (-.20, .03)], 0, -.12, GLOW, .01)
        h.faces[-9:] = [(p, c, True) for p, c, _ in h.faces[-9:]]
        h.loft([[at((s * .10, 1.12, 16.72), (Z, a), (Y, b)) for a, b in ((-.20, -.1), (-.20, .08), (.16, .08), (.16, -.1))], [at((s * .75, .92, 17.25), (Z, a), (Y, b)) for a, b in ((-.16, -.07), (-.16, .06), (.14, .06), (.14, -.07))], [at((s * 1.42, .60, 17.95), (Z, a), (Y, b)) for a, b in ((-.03, -.03), (-.03, .03), (.03, .03), (.03, -.03))]], OCHRE)
    return r.join(h.turn((0, 0, 0), Z, yaw))


# --- cameras and hidden surfaces ---------------------------------------------------------------
class Cam:
    """Orthographic from front, side (robot's right) or back, or a perspective eye. Pixels are already supersampled."""

    def __init__(s, view, k, cx, cy, eye=None, target=None):
        s.k, s.cx, s.cy, s.eye = k, cx, cy, eye
        if eye:
            s.f = unit(add(eye, target, -1))
            s.t = target
            s.r = unit(cross(Z, s.f))
            s.u = cross(s.f, s.r)
            s.D = math.dist(eye, target)
        else:
            s.f, s.r, s.u = {"front": (Y, (-1, 0, 0), Z), "back": ((0, -1, 0), X, Z), "side": (X, Y, Z)}[view]

    def q(s, p):
        if not s.eye:
            return s.cx + s.k * dot(p, s.r), s.cy - s.k * dot(p, s.u), dot(p, s.f)
        d = add(p, s.t, -1)
        w = 1 / (s.D - dot(d, s.f))
        return s.cx + s.k * s.D * w * dot(d, s.r), s.cy - s.k * s.D * w * dot(d, s.u), w


def shade(pts, colour, lit, cam):
    c = [int(colour[i:i + 2], 16) for i in (1, 3, 5)]
    if lit:
        return tuple(c)
    a = pts[0]
    n = (0, 0, 0)
    for i in range(1, len(pts) - 1):
        n = add(n, cross(add(pts[i], a, -1), add(pts[i + 1], a, -1)))
    n = unit(n)
    look = unit(add(cam.eye, a, -1)) if cam.eye else cam.f
    if dot(n, look) < 0:
        n = tuple(-k for k in n)
    sun = max(0, .55 * dot(n, cam.f) + .55 * n[2] + .28 * dot(n, cam.r))
    return tuple(min(255, int(k * (.50 + .55 * sun))) for k in c)


def draw(solid, cam, size):
    """RGBA picture of a solid, nearest surface wins."""
    wide, high = size
    im = Image.new("RGBA", size, (0, 0, 0, 0))
    px, wb = im.load(), array("f", [-1e9]) * (wide * high)
    for pts, colour, lit in solid.faces:
        col = (*shade(pts, colour, lit, cam), 255)
        q = [cam.q(p) for p in pts]
        for i in range(1, len(q) - 1):
            a, b, c = q[0], q[i], q[i + 1]
            den = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
            if abs(den) < 1e-6:
                continue
            gx = ((b[1] - c[1]) * (a[2] - c[2]) + (c[1] - a[1]) * (b[2] - c[2])) / den
            gy = ((c[0] - b[0]) * (a[2] - c[2]) + (a[0] - c[0]) * (b[2] - c[2])) / den
            for y in range(max(0, math.ceil(min(a[1], b[1], c[1]) - .02)), min(high - 1, math.floor(max(a[1], b[1], c[1]) + .02)) + 1):
                xs = []
                for p, r in ((a, b), (b, c), (c, a)):
                    if p[1] != r[1] and min(p[1], r[1]) - .02 <= y <= max(p[1], r[1]) + .02:
                        xs.append(p[0] + (r[0] - p[0]) * (y - p[1]) / (r[1] - p[1]))
                if len(xs) < 2:
                    continue
                lo, hi = max(0, math.ceil(min(xs) - .02)), min(wide - 1, math.floor(max(xs) + .02))
                w, row = c[2] + gx * (lo - c[0]) + gy * (y - c[1]), y * wide
                for x in range(lo, hi + 1):
                    if w > wb[row + x]:
                        wb[row + x] = w
                        px[x, y] = col
                    w += gx
    for a, b in solid.lines:
        a, b = cam.q(a), cam.q(b)
        n = int(max(abs(a[0] - b[0]), abs(a[1] - b[1]))) + 1
        for i in range(n + 1):
            x, y, w = (a[j] + (b[j] - a[j]) * i / n for j in range(3))
            near = w + .02 if not cam.eye else w * (1 + .03 * w)
            for u, v in ((int(x), int(y)), (int(x) + 1, int(y)), (int(x), int(y) + 1)):
                if 0 <= u < wide and 0 <= v < high and near > wb[v * wide + u] and px[u, v][3]:
                    px[u, v] = (34, 34, 38, 255)
    return im


# --- the approved art --------------------------------------------------------------------------
def art(view):
    """The approved view, cut out, today's backpack taken off. Returns the picture and its centre x."""
    c = CENTRE[view]
    x0, x1 = {"front": (30, 575), "side": (605, 910), "back": (930, 1472)}[view]
    im = Image.open(ART).convert("RGB").crop((x0, 0, x1, 990))
    d = ImageDraw.Draw(im)
    p = lambda pts: [(c - x0 + PPM * a, GROUND - PPM * z) for a, z in pts]
    if view == "side":
        d.polygon(p([(-3, 14.2), (-1.44, 14.2), (-1.44, 13.05), (-1.17, 12.72), (-.98, 12.6), (-.90, 11.12), (-.90, 10.75), (-3, 10.75)]), fill="white")
    if view == "back":
        d.polygon(p([(-1.2, 14.0), (1.2, 14.0), (1.2, 12.5), (-1.2, 12.5)]), fill="#c9bfb3")
        d.polygon(p([(-1.25, 12.5), (1.25, 12.5), (1.12, 11.25), (-1.12, 11.25)]), fill="#3c3d3f")
        d.polygon(p([(-1.12, 11.27), (1.12, 11.27), (1.12, 10.95), (-1.12, 10.95)]), fill="#333436")
        for a in (-.62, .62):
            d.line(p([(a, 14.02), (a, 12.5)]), fill="#2c2c2e", width=2)
    key = im.copy()
    seeds = [(1, 1), (key.width - 2, 1)] + {"front": p([(-2.3, 11.6), (2.3, 11.6), (0, 5)]), "back": p([(-2.3, 11.6), (2.3, 11.6), (0, 5)]), "side": p([(-1.2, 12.0)])}[view]
    for q in seeds:
        ImageDraw.floodfill(key, tuple(int(k) for k in q), (255, 0, 255), thresh=30)
    r, g, b = key.split()
    hole = ImageChops.multiply(ImageChops.multiply(r.point(lambda k: 255 * (k == 255)), g.point(lambda k: 255 * (k == 0))), b.point(lambda k: 255 * (k == 255)))
    im.putalpha(ImageChops.invert(hole))
    return im, c - x0


def view(pack, name, k, size, z0, cx):
    """One flat view at k px per metre (supersampled), z0 at the bottom edge."""
    im, c = art(name)
    f = k / PPM
    im = im.resize((round(im.width * f), round(im.height * f)), Image.LANCZOS)
    layer = Image.new("RGBA", size, (0, 0, 0, 0))
    ground = size[1] + z0 * k
    layer.paste(im, (round(cx - c * f), round(ground - GROUND * f)), im)
    if not pack:
        return layer
    blocks = draw(pack, Cam(name, k, cx, ground), size)
    return Image.alpha_composite(blocks, layer) if name == "front" else Image.alpha_composite(layer, blocks)


def black(im):
    flat = Image.new("RGBA", im.size, (12, 12, 14, 255))
    flat.putalpha(im.getchannel("A").point(lambda a: 255 * (a > 110)))
    return flat


# --- pages -------------------------------------------------------------------------------------
PACKS = {"boosters": (boosters, "BACKPACK A", "TALL BOOSTERS"), "wings": (wings, "BACKPACK B", "FOLDING WINGS"), "engine": (engine, "BACKPACK C", "ONE BIG ENGINE")}
SCALE, FLOOR = 41, 9.15                                     # px per metre and lowest height in BACK, SIDE and FRONT
PANELS = {"REAR": (24, 92, 716, 1000), "BACK": (728, 92, 1216, 540), "SIDE": (1228, 92, 1512, 540), "FRONT": (728, 552, 1216, 1000), "SILHOUETTE": (1228, 552, 1512, 1000)}
EYE, TARGET = (8.2, -15.4, 7.0), (.25, -1.2, 13.75)


def font(size):
    return ImageFont.truetype(FONT, size * SS)


def rear(pack, size, k=65, yaw=0, cx=.5, cy=.525):
    return draw(robot(yaw).join(pack), Cam(None, k * SS, size[0] * cx, size[1] * cy, EYE, TARGET), size)


def page(name):
    make, title, sub = PACKS[name]
    pack = make()
    im = Image.new("RGB", (W * SS, H * SS), "white")
    d = ImageDraw.Draw(im)
    d.rectangle([12 * SS, 10 * SS, (W - 12) * SS, (H - 10) * SS], outline=NAVY, width=3)
    d.text((26 * SS, 16 * SS), title, fill=NAVY, font=font(50))
    d.text((28 * SS, 64 * SS), sub, fill=NAVY, font=font(20))
    for label, box in PANELS.items():
        size = ((box[2] - box[0]) * SS, (box[3] - box[1]) * SS)
        if label == "REAR":
            pic = rear(pack, size)
        elif label == "SILHOUETTE":
            pic = black(view(pack, "front", 20 * SS, size, -.7, size[0] / 2))
        else:
            pic = view(pack, label.lower(), SCALE * SS, size, FLOOR, size[0] * (.60 if label == "SIDE" else .5))
        im.paste(pic, (box[0] * SS, box[1] * SS), pic)
        d.rectangle([k * SS for k in box], outline=NAVY, width=3)
        d.text(((box[0] + 10) * SS, (box[1] + 8) * SS), label, fill=NAVY, font=font(18))
    im.resize((W, H), Image.LANCZOS).save(HERE / f"guide-{name}.jpg", quality=92)


def silhouettes():
    """Today's robot and the three, in black from the front and back, for judging and for the user's page."""
    k, cell = 24 * SS, (290 * SS, 500 * SS)
    names = [None, *PACKS]
    im = Image.new("RGB", (len(names) * cell[0], 2 * cell[1]), "white")
    d = ImageDraw.Draw(im)
    for i, n in enumerate(names):
        for j, side in enumerate(("front", "back")):
            pic = black(view(PACKS[n][0]() if n else None, side, k, cell, -.9, cell[0] / 2))
            im.paste(pic, (i * cell[0], j * cell[1]), pic)
        d.text((i * cell[0] + cell[0] / 2, 2 * cell[1] - 8 * SS), PACKS[n][2] if n else "TODAY", fill=NAVY, font=font(16), anchor="mb")
    im.resize((im.width // SS, im.height // SS), Image.LANCZOS).save(HERE / "silhouettes.jpg", quality=92)


def moves():
    """Blocks only: top row what moves on each pack, bottom row each one open to the power core's round door."""
    size = (430 * SS, 470 * SS)
    im = Image.new("RGB", (3 * size[0], 2 * size[1]), "white")
    d = ImageDraw.Draw(im)
    door = Solid()
    door.round((0, -1.14, 12.0), (0, -1, 0), [(0, .52), (.10, .52), (.14, .46)], ROD, 32)
    door.round((0, -1.28, 12.0), (0, -1, 0), [(0, .16), (.08, .16)], OCHRE, 20)
    says = (("BOOSTERS SWIVEL", "WINGS HANG LIKE A CAPE", "SHELLS OPEN ROUND THE ENGINE"), ("BOOSTERS SWING APART", "ENGINE ROW LIFTS", "COVER COMES OFF"))
    for i, (make, title, _) in enumerate(PACKS.values()):
        for j, pose in enumerate(("moves", "open")):
            pic = rear(make(pose).join(door if j else Solid()), size, 33)
            im.paste(pic, (i * size[0], j * size[1]), pic)
            d.text((i * size[0] + 10 * SS, j * size[1] + 8 * SS), f"{title[-1]}  {says[j][i]}", fill=NAVY, font=font(17))
    im.resize((im.width // SS, im.height // SS), Image.LANCZOS).save(HERE / "moves.jpg", quality=90)


if __name__ == "__main__":
    for job in sys.argv[1:] or [*PACKS, "silhouettes", "moves"]:
        page(job) if job in PACKS else {"silhouettes": silhouettes, "moves": moves}[job]()
        print(job)
