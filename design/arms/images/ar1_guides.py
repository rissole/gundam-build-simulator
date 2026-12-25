#!/usr/bin/env python3
"""True-scale guide pages for the three arm directions (Pillow only, no Blender).

    python3 design/arms/images/ar1_guides.py [closed|rams|gauntlet|outlines ...]
    python3 design/arms/images/ar1_guides.py parts          round 2's guides: hero-, views- and (B) close-
    python3 design/arms/images/ar1_guides.py sheet          joins the painted round 2 pictures into arm-<name>.jpg, to scale;
                                                            ELBOW and HAND of A and C are cropped from arm-<name>-v1.jpg.
                                                            Also C with B's shoulder, joined from their two paintings (hero-mix,
                                                            views-mix, arm-mix), and arm-heroes.jpg, all four side by side

FRONT, SIDE and BACK are the approved turnaround's own pixels with its arms taken off, the approved tall boosters put on,
and the new arms drawn on as blocks. SIDE is mirrored, so it shows the robot's left. LEFT ARM, ELBOW and HAND are blocks only.
Guides fix size, place and count, never surface. Robot metres: X to its right, Y forward, Z up, sole 0.
Along an arm: t down from the shoulder ball, e outboard, f forward. Elbow t 3.0, wrist t 5.6.
"""
import math
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter

HERE = Path(__file__).resolve().parent
PACK = HERE.parents[1] / "torso/backpack/images"
sys.path.insert(0, str(PACK))
import bp1_guides as g                                      # noqa: E402  the backpack guides' solids, cameras and art
from bp1_guides import DARK, METAL, NAVY, OCHRE, ROD, SHELL, SS, X, Y, Z, Cam, Solid, add, at, cross, dot, octagon, unit  # noqa: E402

W, H = 1536, 1024
SPLAY = 18.5                                                # degrees the finished arm hangs out from the ball at |X| 2.45 (build lead, A1)


class Arm(Solid):
    """Blocks placed along one arm. side: +1 the robot's right, -1 its left."""

    def __init__(s, side, splay=SPLAY):
        super().__init__()
        a = math.radians(splay)
        s.reach = 4.20                                      # how far out the pauldron goes; its outlines are drawn to 4.00
        s.side, s.C = side, (side * 2.45, 0, 14.40)
        s.u, s.e, s.f = (side * math.sin(a), 0, -math.cos(a)), (side * math.cos(a), 0, math.sin(a)), (0, 1, 0)

    def p(s, t, e=0, f=0):
        return at(s.C, (s.u, t), (s.e, e), (s.f, f))

    def box(s, levels, colour):
        """Chamfered sections down the arm: (t, e0, e1, f0, f1, chamfer[, extra t per metre forward])."""
        s.loft([[s.p(t + (k[0] if k else 0) * ((f0 + f1) / 2 + q), (e0 + e1) / 2 + p, (f0 + f1) / 2 + q) for p, q in octagon(e1 - e0, f1 - f0, c)]
                for t, e0, e1, f0, f1, c, *k in levels], colour)

    def slab(s, n, a, b, pts, d0, d1, colour, bevel=.04, o=None):
        k = 1 if dot(cross(unit(a), unit(b)), n) > 0 else -1
        s.plate(o or s.C, a, b, pts, k * d0, k * d1, colour, bevel)

    def outer(s, pts, d0, d1, colour, bevel=.04):
        """Outline in (f, t), from e = d0 to d1."""
        s.slab(s.e, s.f, s.u, pts, d0, d1, colour, bevel)

    def front(s, pts, d0, d1, colour, bevel=.04):
        """Outline in (e, t), from f = d0 to d1."""
        s.slab(s.f, s.e, s.u, pts, d0, d1, colour, bevel)

    def world(s, pts, y0, y1, colour, bevel=.08):
        """Outline in (|X|, Z), from Y y0 to y1: the pauldron sits level."""
        k = (s.reach - 2.6) / 1.4                  # the outer part stretches, the part over the joint stays
        s.slab(Y, X, Z, [(s.side * (x if x < 2.6 else 2.6 + (x - 2.6) * k), z) for x, z in pts], y0, y1, colour, bevel, (0, 0, 0))

    def hoop(s, x0, x1, r0, r1, a0, a1, colour, n=22):
        """Part of a drum about the ball, axis along X; 0 degrees forward, 90 up."""
        for i in range(n):
            q = [math.radians(a0 + (a1 - a0) * k / n) for k in (i, i + 1)]
            a, b, c, d = ([(s.side * x, r * math.cos(k), 14.40 + r * math.sin(k)) for k in q] for x, r in ((x0, r1), (x1, r1), (x1, r0), (x0, r0)))
            for u, v in ((a, b), (b, c), (c, d), (d, a)):
                s.face([u[0], u[1], v[1], v[0]], colour)
                s.lines.append((u[0], u[1]))

    def rod(s, a, b, levels, colour, n=20):
        """Round bar from a to b; levels are (share of the length, radius)."""
        d = add(b, a, -1)
        m = math.sqrt(dot(d, d))
        s.round(a, d, [(k * m, r) for k, r in levels], colour, n)

    def ram(s, a, b, r, body=.58, pin=None):
        s.rod(a, b, [(0, r * .7), (.04, r), (body, r), (body + .03, r * .8)], METAL)
        s.rod(a, b, [(body, r * .52), (1, r * .52)], ROD)
        for q in (a, b):
            s.round(at(q, (pin or s.e, -r * .9)), pin or s.e, [(0, r * .8), (r * 1.8, r * .8)], METAL, 18)

    def cut(s, f0, f1, t0, t1, deep):
        """Open a window in the outer armour already drawn, so what sits deeper shows."""
        def ft(p):
            d = add(p, s.C, -1)
            return dot(d, s.f), dot(d, s.u), dot(d, s.e)

        def mix(p, q, k):
            return add(p, add(q, p, -1), k)

        def inside(p):
            f, t, e = ft(p)
            return f0 < f < f1 and t0 < t < t1 and e > deep
        faces, lines, n = [], [], 60
        for pts, c, lit in s.faces:
            f, t, e = zip(*(ft(p) for p in pts))
            if len(pts) != 4 or min(e) < deep or max(f) < f0 or min(f) > f1 or max(t) < t0 or min(t) > t1:
                faces.append((pts, c, lit))
                continue
            for i in range(n):
                for j in range(n):
                    q = [mix(mix(pts[0], pts[1], u), mix(pts[3], pts[2], u), v) for u, v in ((i / n, j / n), ((i + 1) / n, j / n), ((i + 1) / n, (j + 1) / n), (i / n, (j + 1) / n))]
                    if not inside(mix(q[0], q[2], .5)):
                        faces.append((q, c, lit))
        for p, q in s.lines:
            if min(ft(p)[2], ft(q)[2]) < deep:
                lines.append((p, q))
                continue
            for i in range(n):
                a, b = mix(p, q, i / n), mix(p, q, (i + 1) / n)
                if not inside(mix(a, b, .5)):
                    lines.append((a, b))
        s.faces, s.lines = faces, lines


def edge(a, f, t0, t1, half, w=.17):
    """An ochre bar on a forearm's outer corner. f: +1 front, -1 rear."""
    n, m = unit(add(a.e, a.f, f)), unit(add(a.e, a.f, -f))
    a.slab(n, m, a.u, [(-w, t0), (w, t0), (w, t1), (-w * .7, t1)], 0, .05, OCHRE, .03, at(a.C, (a.e, half - .16), (a.f, f * (half - .16))))


def shoulder(a, low=48):
    """Fixed root, cup, clamp ring, the bridge and its three motors, the pauldron's round neck, the cover cap at Z 13.36 and the ring the arm turns on."""
    a.world([(1.45, 13.7), (2.2, 13.7), (2.2, 14.75), (1.45, 14.95)], -.60, .45, DARK)
    a.round(a.p(-.44), a.u, [(0, .2), (.12, .36), (.36, .45), (.52, .45)], DARK, 28)
    a.round(a.p(.08), a.u, [(0, .48), (.18, .48)], METAL, 32)
    a.box([(.26, -.15, .15, -.15, .15, .06), (1.04, -.15, .15, -.15, .15, .06), (1.10, -.21, .21, -.21, .21, .06), (1.60, -.21, .21, -.21, .21, .06)], DARK)
    a.round(a.p(1.07, .12), a.e, [(0, .30), (.38, .30), (.44, .22)], METAL, 32)
    for x0, x1, k in ((1.95, 2.10, 1.02), (2.10, 2.44, .97), (2.44, 2.62, 1.02)):
        a.hoop(x0, x1, .88, k, -low, 180 + low, METAL)
    a.round(a.p(1.58), a.u, [(0, .54), (.04, .58), (.12, .58), (.16, .54)], METAL, 32)       # the upper arm turns here
    a.round(a.p(1.70), a.u, [(0, .38), (.24, .38)], DARK, 28)
    c = Arm(a.side, 15)                                     # the bridge is the chest's (sockets.py CH-831 to 835): it stays at 15 degrees

    def q(o, t, r, k):
        return o.p(t, r * math.cos(math.radians(k)), r * math.sin(math.radians(k)))
    a.round(c.p(0, -.58, -.48), c.u, [(0, .05), (.60, .05)], METAL, 16)                      # the post behind the socket
    a.rod(q(c, .59, .75, 219.6), q(c, .59, .44, 219.6), [(0, .05), (1, .05)], METAL, 12)
    arc = [96 + 168 * i / 16 for i in range(17)]
    for k0, k1 in zip(arc, arc[1:]):                        # a C, open on the outer side
        lo, hi = ([q(c, t, r, k) for k in (k0, k1) for r in (.40, .46)] for t in (.61, .67))
        for w, x, y, z in ((*lo[:2], lo[3], lo[2]), (*hi[:2], hi[3], hi[2]), (lo[0], lo[2], hi[2], hi[0]), (lo[1], lo[3], hi[3], hi[1])):
            a.face([w, x, y, z], METAL)
        a.lines += [(lo[0], lo[2]), (lo[1], lo[3]), (hi[0], hi[2]), (hi[1], hi[3])]
    for d in (100, 180, 260):
        o, e = q(c, .64, .46, d), q(a, 1.50, .34, d + 45)
        v = add(e, o, -1)
        n = math.sqrt(dot(v, v))
        a.rod(o, e, [(0, .04), (.10 / n, .04), (.12 / n, .08), (1 - .24 / n, .08), (1 - .22 / n, .045)], METAL)
        a.rod(o, e, [(1 - .22 / n, .045), (1, .045)], ROD)
        g_ = unit(add(q(a, 1.50, 1, d + 45), a.p(1.50), -1))
        a.beam(at(a.p(1.50), (g_, .14)), g_, a.u, [(0, .16, .16, .03), (.26, .11, .12, .03)], DARK)      # a lug on the bone
        for z, x in ((o, c.u), (e, cross(g_, a.u))):
            a.round(at(z, (unit(x), -.07)), unit(x), [(0, .06), (.14, .06)], METAL, 14)


def elbow(a, half, r=.25, ring=None, core=2.4):
    """Two geared axles 0.50 apart, 0.20 ahead of the arm's middle, joined by a link plate each side."""
    a.box([(core, -.34, .34, -.32, .34, .08), (3.6, -.34, .34, -.32, .34, .08)], DARK)
    link = [(-.05, 2.62), (.07, 2.50), (.33, 2.50), (.45, 2.62), (.45, 3.38), (.33, 3.50), (.07, 3.50), (-.05, 3.38)]
    for e in (-half + .02, half - .12):
        a.outer(link, e, e + .10, DARK, .03)
    for t in (2.75, 3.25):
        a.round(a.p(t, -half, .20), a.e, [(0, r * .78), (.05, r), (2 * half - .05, r), (2 * half, r * .78)], METAL, 24)
        for e in (-half - .03, half - .02):
            if ring:
                a.round(a.p(t, e, .20), a.e, [(0, r * .70), (.05, r * .70)], ring, 24)
            a.round(a.p(t, e - .02, .20), a.e, [(0, r * .42), (.09, r * .42)], DARK, 20)


def boot(a, t):
    """Soft dark boot over the two wrist rams, from the cuff to the wrist ball, then the slim neck."""
    a.round(a.p(t), a.u, [((5.60 - t) * k / 6, .43 if k % 2 == 0 else .39) for k in range(7)] + [(5.63 - t, .33)], DARK, 32)
    a.round(a.p(5.58), a.u, [(0, .18), (.22, .18)], DARK, 24)


def digits(a, kind, curl, fist):
    """Four fingers of three segments and a two-segment thumb. curl: angles at the three joints."""
    wide, thick = {"closed": (.26, .36), "rams": (.23, .30), "gauntlet": (.27, .38)}[kind]

    def seg(o, d, L, w, h, plate):
        n = cross(a.f, d)
        n = tuple(k * a.side for k in n)                    # back of the finger
        a.beam(o, d, a.f, [(.02, w, h, .05), (L - .02, w * .94, h * .92, .05)], METAL)
        if plate:
            a.beam(at(o, (n, -h * .52)), d, a.f, [(.07, w * .9, .07, .02), (L - .08, w * .84, .07, .02)], plate)
        k, r, c = (.62, .56, ROD) if kind == "rams" else (.48, .50, DARK)
        a.round(at(o, (a.f, -w * k)), a.f, [(0, h * r), (w * 2 * k, h * r)], c, 18)
        return at(o, (d, L))

    for i in range(4):
        o, b = a.p(6.60, .10, -.42 + .28 * i), 0
        for j, L in enumerate((.52, .40, .28)):
            b += math.radians(curl[j])
            d = at((0, 0, 0), (a.u, math.cos(b)), (a.e, -math.sin(b)))
            o = seg(o, d, L * (.94 if i in (0, 3) else 1), wide, thick, {"closed": None, "rams": SHELL if j == 0 else None, "gauntlet": (SHELL, SHELL, None)[j]}[kind])
    o = a.p(6.00, -.04, .48)
    for L, d in ((.42, (.62, -.45, .50)), (.36, (.45, -.85, -.35) if fist else (.80, -.60, .05))):
        d = unit(at((0, 0, 0), (a.u, d[0]), (a.e, d[1]), (a.f, d[2])))
        a.beam(o, d, a.f, [(.0, .28, .30, .06), (L, .25, .27, .06)], METAL)
        a.round(at(o, (a.e, -.17)), a.e, [(0, .17), (.34, .17)], ROD if kind == "rams" else DARK, 18)
        o = at(o, (d, L))


def hand(a, kind, fist=True):
    if kind == "rams":
        a.box([(5.74, -.26, .28, -.40, .40, .08), (5.92, -.36, .31, -.56, .56, .08), (6.56, -.32, .17, -.56, .56, .08)], METAL)
    else:
        a.box([(5.74, -.26, .32, -.40, .40, .1), (5.92, -.36, .38, -.56, .56, .12), (6.50, -.32, .36, -.56, .56, .1)], DARK)
    if kind == "closed":
        a.outer([(-.54, 5.84), (.50, 5.84), (.56, 5.98), (.56, 6.48), (-.56, 6.48), (-.56, 5.98)], .36, .50, SHELL, .06)
    elif kind == "rams":
        a.outer([(-.42, 5.98), (.40, 5.98), (.46, 6.24), (-.48, 6.24)], .34, .45, SHELL, .05)
        for f in (-.42, -.14, .14, .42):
            a.rod(a.p(6.02, .30, f * .85), a.p(6.60, .17, f), [(0, .065), (.45, .065), (.47, .045), (1, .045)], ROD, 14)
    else:
        a.outer([(-.56, 5.80), (.54, 5.80), (.62, 6.02), (.62, 6.44), (-.62, 6.44), (-.62, 6.02)], .34, .51, SHELL, .07)
        a.outer([(-.62, 6.42), (.62, 6.42), (.60, 6.62), (-.60, 6.62)], .34, .51, OCHRE, .04)
    digits(a, kind, (66, 84, 84) if fist else (16, 30, 26), fist)


# --- the three arms --------------------------------------------------------------------------
def closed(side, fist=True):
    """A: the approved picture's arm. One solid box on the shoulder; machinery only in the gaps."""
    a = Arm(side)
    shoulder(a)
    a.world([(2.60, 15.40), (3.34, 15.41), (3.95, 14.68), (3.95, 13.72), (2.60, 13.72)], -.90, .90, SHELL, .10)
    for f in (-1, 1):
        a.world([(2.62, 13.86), (3.95, 13.86), (3.95, 13.46), (3.45, 13.10), (2.62, 13.24)], f * .46, f * .90, SHELL, .07)
        a.world([(3.18, 15.45), (3.38, 15.45), (4.0, 14.72), (4.0, 14.38), (3.74, 14.52), (3.36, 15.04)], f * .46, f * .95, OCHRE, .04)
        a.world([(4.0, 13.50), (3.48, 13.06), (3.32, 13.10), (3.38, 13.34), (3.74, 13.50), (4.0, 13.72)], f * .46, f * .95, OCHRE, .04)
        a.world([(3.50, 13.95), (3.60, 13.95), (3.60, 14.55), (3.50, 14.55)], f * .88, f * .92, DARK, .01)
    a.slab(X, Y, Z, [(-.42, 13.88), (.42, 13.88), (.42, 14.54), (-.42, 14.54)], side * (a.reach - .06), side * (a.reach - .01), SHELL, .03, (0, 0, 0))
    a.box([(1.78, -.50, .52, -.50, .50, .12), (1.90, -.65, .65, -.60, .60, .16), (2.36, -.60, .60, -.58, .58, .16), (2.58, -.52, .52, -.50, .50, .14, -.18)], SHELL)
    elbow(a, .60)
    a.box([(3.48, -.64, .64, -.62, .62, .2, .335), (3.88, -.925, .925, -.925, .925, .33), (4.30, -.925, .925, -.925, .925, .33), (5.15, -.68, .68, -.70, .70, .25), (5.36, -.56, .56, -.58, .58, .2)], SHELL)
    for f in (-1, 1):
        edge(a, f, 3.86, 4.70, .925)
        a.front([(-.60, 4.1), (-.48, 4.1), (-.48, 4.80), (-.60, 4.80)], f * .86, f * .94, DARK, .01)
    boot(a, 5.32)
    hand(a, "closed", fist)
    return a


def rams(side, fist=True):
    """B: the same bulk, cut open wherever something works: shoulder drives, elbow rams, wrist rods."""
    a = Arm(side)
    shoulder(a, 15)
    face = [(2.60, 15.40), (3.34, 15.41), (3.95, 14.68), (3.95, 14.28), (3.20, 14.44), (2.60, 14.80)]
    leg = [(3.36, 14.44), (3.95, 14.30), (3.95, 13.34), (3.76, 13.10), (3.52, 13.28)]
    for f in (-1, 1):
        a.world(face, f * .74, f * .90, SHELL, .06)
        a.world(leg, f * .48, f * .90, SHELL, .06)
        a.world([(4.0, 13.66), (4.0, 13.32), (3.77, 13.05), (3.58, 13.12), (3.66, 13.40)], f * .46, f * .95, OCHRE, .04)
        a.world([(3.18, 15.45), (3.38, 15.45), (4.0, 14.72), (4.0, 14.38), (3.74, 14.52), (3.36, 15.04)], f * .46, f * .95, OCHRE, .04)
        a.world([(2.60, 14.78), (2.80, 14.66), (3.46, 13.98), (3.46, 13.72), (3.28, 13.74), (2.60, 14.44)], f * .56, f * .68, METAL, .03)
    a.world([(2.60, 15.40), (3.34, 15.41), (3.28, 15.16), (2.60, 15.18)], -.76, .76, SHELL, .03)
    a.world([(3.34, 15.41), (3.95, 14.68), (3.74, 14.58), (3.24, 15.16)], -.76, .76, SHELL, .03)
    a.world([(3.95, 14.70), (3.95, 14.28), (3.76, 14.28), (3.76, 14.70)], -.76, .76, SHELL, .03)
    a.box([(1.72, -.36, .36, -.40, .30, .08), (2.06, -.36, .36, -.38, .30, .08)], DARK)
    a.box([(2.04, -.11, .11, -.36, .30, .03), (2.74, -.11, .11, -.32, .28, .03)], METAL)    # a blade: the rams swing in across it at full bend
    a.box([(1.78, -.52, .54, -.06, .50, .12), (1.90, -.65, .65, -.12, .60, .16), (2.32, -.62, .62, -.10, .58, .16), (2.50, -.54, .54, -.04, .50, .12, -.18)], SHELL)
    for e in (-.32, .32):
        a.ram(a.p(1.86, e, -.44), a.p(3.02, e, -.68), .185, .78)    # 1.18 long here, 1.90 at full bend
        for q in (-.24, .16):
            a.outer([(-.86, 2.98), (-.72, 2.84), (-.52, 2.86), (.05, 2.62), (.30, 2.72), (.30, 3.28), (-.10, 3.30), (-.74, 3.18)], e + q, e + q + .08, METAL, .02)
    elbow(a, .68, .27, OCHRE, 2.70)
    a.box([(3.52, -.68, .68, -.64, .64, .2, .30), (3.90, -.925, .925, -.925, .925, .33), (4.36, -.925, .925, -.925, .925, .33), (4.84, -.76, .76, -.76, .76, .28)], SHELL)
    for f in (-1, 1):
        edge(a, f, 3.88, 4.42, .925)
    a.cut(-.24, .24, 3.96, 4.80, .60)                       # a window on the outer wrist ram, which starts at t 4.15
    a.box([(3.7, -.60, .28, -.60, .60, .1), (4.78, -.55, .28, -.55, .55, .1)], DARK)
    for f in (-.27, .24):                                   # the window's dark sides
        a.outer([(f, 3.92), (f + .03, 3.92), (f + .03, 4.80), (f, 4.80)], .28, .84, DARK, .004)
    a.round(a.p(4.82), a.u, [(0, .62), (.05, .64), (.13, .64), (.17, .60), (.18, .34), (.46, .28)], METAL, 32)    # turns, and carries both rams
    a.round(a.p(5.24), a.u, [(0, .24), (.56, .24)], ROD, 28)
    a.ram(a.p(4.15, 0, -.46), a.p(5.60, 0, -.50), .12, .66)
    a.ram(a.p(4.15, .46), a.p(5.60, .50), .12, .66, a.f)
    for k in (-.17, .12):                                   # ears on the palm, level with the wrist ball
        a.outer([(-.60, 5.50), (-.42, 5.50), (-.34, 5.94), (-.56, 5.94)], k, k + .05, METAL, .01)
        a.front([(.42, 5.50), (.60, 5.50), (.42, 5.94), (.24, 5.94)], k, k + .05, METAL, .01)
    hand(a, "rams", fist)
    return a


def gauntlet(side, fist=True):
    """C: the weight goes to the forearm: a great wedge that rises behind the elbow. Three lapped plates on the shoulder."""
    a = Arm(side)
    a.reach = 4.0                                           # already drawn full size: its tails reach 4.24
    shoulder(a)
    a.world([(2.60, 15.42), (3.20, 15.45), (3.86, 15.04), (3.96, 14.52), (2.60, 14.52)], -.93, .93, SHELL, .09)
    a.world([(2.70, 14.60), (3.84, 14.60), (3.84, 14.42), (2.70, 14.42)], -.80, .80, DARK, .01)
    a.world([(2.62, 14.46), (4.00, 14.46), (4.12, 13.82), (4.0, 13.72), (2.62, 13.72)], -.88, .88, SHELL, .08)
    a.world([(2.90, 13.80), (3.98, 13.80), (3.98, 13.62), (2.90, 13.62)], -.76, .76, DARK, .01)
    for f in (-1, 1):
        k = .11 if f > 0 else 0                             # the front tail stops at Z 13.05
        a.world([(3.22, 13.66), (4.14, 13.66), (4.20, 13.24 + k), (4.0, 13.02 + k), (3.36, 13.10 + k)], f * .42, f * .84, SHELL, .07)
        a.world([(4.12, 13.54 + k), (4.24, 13.20 + k), (4.02, 12.94 + k), (3.72, 13.0 + k), (3.94, 13.22 + k)], f * .40, f * .88, OCHRE, .04)
        a.world([(3.10, 15.45), (3.26, 15.49), (3.92, 15.08), (4.02, 14.62), (3.76, 14.70), (3.66, 14.96)], f * .50, f * .95, OCHRE, .04)
    a.box([(1.78, -.50, .52, -.50, .50, .12), (1.90, -.62, .62, -.60, .60, .16), (2.32, -.58, .58, -.56, .56, .16), (2.52, -.50, .50, -.48, .48, .14, -.18)], SHELL)
    elbow(a, .66)
    a.box([(3.515, -.72, .84, -.78, .64, .2, .32), (3.90, -.925, 1.075, -.925, .925, .34), (4.60, -.925, 1.075, -.925, .925, .34), (5.20, -.76, .86, -.78, .80, .28), (5.36, -.62, .66, -.64, .68, .22)], SHELL)
    a.front([(-.80, 2.94), (-.52, 2.52), (.62, 2.52), (.92, 2.94), (1.02, 3.9), (-.90, 3.9)], -.925, -.64, SHELL, .10)
    a.front([(-.60, 2.66), (-.48, 2.42), (.58, 2.42), (.72, 2.66)], -.945, -.62, OCHRE, .04)
    for e0, e1 in ((-.90, -.70), (.80, 1.02)):              # cheeks beside the elbow, cut round the caps
        a.outer([(-.90, 2.96), (-.64, 2.88), (-.40, 3.30), (.06, 3.60), (.14, 3.70), (-.90, 3.70)], e0, e1, SHELL, .05)
    a.cut(-.42, .42, 3.78, 4.64, .70)                       # the oil cooler's intake, sunk into the shell
    a.outer([(-.46, 3.76), (.46, 3.76), (.40, 4.66), (-.40, 4.66)], .74, .84, DARK, .01)
    for f in (-.21, 0, .21):
        a.outer([(f - .05, 3.80), (f + .05, 3.80), (f * .85 + .05, 4.62), (f * .85 - .05, 4.62)], .86, 1.02, METAL, .01)
    for col, d0, d1, w in ((DARK, .80, 1.02, .0), (OCHRE, 1.0, 1.10, .02)):
        p, q = [(-.48, 3.72), (.48, 3.72), (.41, 4.70), (-.41, 4.70)], [(-.38 + w, 3.82 - w), (.38 - w, 3.82 - w), (.32 - w, 4.60 + w), (-.32 + w, 4.60 + w)]
        for k in range(4):
            a.outer([p[k], p[(k + 1) % 4], q[(k + 1) % 4], q[k]], d0, d1, col, .008)
    a.round(a.p(5.30), a.u, [(0, .60), (.06, .60), (.07, .56), (.12, .56), (.13, .60), (.20, .60)], METAL, 36)
    a.round(a.p(5.42), a.u, [(0, .61), (.05, .61)], OCHRE, 36)
    boot(a, 5.48)
    hand(a, "gauntlet", fist)
    return a


ARMS = {"closed": (closed, "ARM A", "CLOSED ARMOUR"), "rams": (rams, "ARM B", "OPEN RAMS"), "gauntlet": (gauntlet, "ARM C", "GREAT GAUNTLET")}


# --- the approved robot without its arms --------------------------------------------------------
CUT = [(16.0, 2.02), (15.02, 2.12), (14.62, 2.44), (13.3, 2.24), (12.5, 2.12), (12.2, 2.2), (11.0, 2.42), (10.4, 2.5), (9.3, 2.85), (8.9, 3.05), (7.0, 3.2)]
OLD = [[(-1.02, 13.12), (1.14, 13.12), (1.14, 15.27), (-1.02, 15.27)], [(-.74, 11.3), (.66, 11.3), (.66, 13.2), (-.74, 13.2)], [(-.92, 8.95), (1.02, 8.95), (1.02, 11.5), (-.92, 11.5)], [(-.72, 7.5), (.80, 7.5), (.80, 9.05), (-.72, 9.05)]]
SHEET = {"front": (972, 1000 + 9.15 * 41), "back": (972, 540 + 9.15 * 41), "side": (1228 + 284 * .6, 540 + 9.15 * 41)}
BOX = {"front": (730, 575, 1214, 998), "back": (730, 118, 1214, 538), "side": (1230, 120, 1510, 538)}


def bay():
    """The dark shoulder bay seen between chest and pauldron."""
    r = Solid()
    for s in (-1, 1):
        r.plate((0, -1.2, 0), X, Z, [(s * x, z) for x, z in ((1.4, 12.9), (2.2, 12.9), (2.42, 14.7), (2.2, 15.0), (1.4, 15.1))], 0, .15, DARK, .02)
    return r


def flat(name, make, k, size, z0, cx, paint=None):
    """One orthographic view at k px per metre with the new arms on both sides."""
    ground = size[1] + z0 * k
    cam = Cam(name, k, cx, ground)
    robot = g.view(None, name, k, size, z0, cx)

    def pt(x, z):
        return cx + x * k, ground - z * k

    packs = g.draw(g.boosters(), cam, size)
    mask = packs.getchannel("A").filter(ImageFilter.MaxFilter(5))
    sheet = Image.open(PACK / "backpack-boosters.jpg").convert("RGB")
    (sx, sg), b, f = SHEET[name], BOX[name], k / 41
    crop = sheet.crop(b)
    crop = crop.resize((round(crop.width * f), round(crop.height * f)), Image.LANCZOS)
    clear = Image.new("RGBA", size, (0, 0, 0, 0))
    painted = clear.copy()
    painted.paste(crop, (round(cx + (b[0] - sx) * f), round(ground + (b[1] - sg) * f)))
    if name == "front":                                     # behind the shoulders only the tops are painted
        ImageDraw.Draw(mask).rectangle([0, pt(0, 15.42)[1], size[0], size[1]], fill=0)
    pack = Image.composite(painted, clear, mask)
    px = pack.load()
    for y in range(size[1]):                                # the sheet's white paper isn't booster
        for x in range(size[0]):
            if px[x, y][3] and min(px[x, y][:3]) > 238:
                px[x, y] = (0, 0, 0, 0)
    if name == "side":
        m = Image.new("L", size, 0)
        for poly in OLD:
            ImageDraw.Draw(m).polygon([pt(*q) for q in poly], fill=255)
        robot = Image.composite(g.draw(g.robot(arms=False), cam, size), robot, m)
        return Image.alpha_composite(Image.alpha_composite(robot, pack), painted_arms(paint, name, k, size, ground, cx) if paint else g.draw(make(1), cam, size)).transpose(Image.FLIP_LEFT_RIGHT)
    a = robot.getchannel("A")
    d = ImageDraw.Draw(a)
    for s in (-1, 1):
        d.polygon([pt(s * w, z) for z, w in CUT] + [pt(s * 9, 7.0), pt(s * 9, 16.0)], fill=0)
    robot.putalpha(a)
    arms = make(1).join(make(-1), *([bay()] if name == "front" else []))
    drawn = g.draw(arms, cam, size)
    if paint:
        drawn = Image.alpha_composite(g.draw(bay(), cam, size), painted_arms(paint, name, k, size, ground, cx))
    layers = [packs, pack, drawn, robot] if name == "front" else [drawn, robot, pack]
    out = clear
    for layer in layers:
        out = Image.alpha_composite(out, layer)
    return out


def body():
    """The robot in blocks for LEFT ARM: chest front, hatch, intakes and hips on the backpack guide's own robot."""
    r = g.robot(arms=False).join(bay())
    r.plate((0, 2.30, 0), X, Z, [(-.60, 12.86), (.60, 12.86), (.60, 14.54), (-.60, 14.54)], -.02, .30, DARK, .06)
    r.plate((0, 1.0, 0), X, Z, [(-1.0, 12.1), (1.0, 12.1), (.8, 11.55), (-.8, 11.55)], 0, -.35, SHELL, .05)
    r.plate((0, .9, 0), X, Z, [(-.8, 11.5), (.8, 11.5), (.62, 10.7), (-.62, 10.7)], 0, -.3, SHELL, .05)
    for s in (-1, 1):
        r.plate((0, 2.36, 0), X, Z, [(s * x, z) for x, z in ((1.02, 13.45), (1.72, 13.62), (1.86, 14.72), (1.20, 14.62))], 0, .2, OCHRE, .04)
        r.plate((0, 2.38, 0), X, Z, [(s * x, z) for x, z in ((1.16, 13.62), (1.62, 13.74), (1.72, 14.56), (1.31, 14.48))], 0, .1, DARK, .01)
        r.plate((0, 1.35, 0), X, Z, [(s * x, z) for x, z in ((.55, 10.3), (1.85, 10.3), (1.7, 8.0), (.85, 8.0))], 0, .3, SHELL, .06)
        r.plate((0, 1.40, 0), X, Z, [(s * x, z) for x, z in ((.62, 10.3), (1.80, 10.3), (1.75, 9.85), (.68, 9.85))], 0, .1, OCHRE, .02)
    return r


# --- pages -------------------------------------------------------------------------------------
SCALE, FLOOR = 38, 7.05                                     # px per metre and lowest height in FRONT, SIDE and BACK
PANELS = {"LEFT ARM": (24, 92, 560, 1000), "FRONT": (572, 92, 1036, 540), "BACK": (1048, 92, 1512, 540),
          "SIDE": (572, 552, 852, 1000), "ELBOW": (864, 552, 1182, 1000), "HAND": (1194, 552, 1512, 1000)}


def looking(eye, target, size, k):
    return Cam(None, k * SS, size[0] / 2, size[1] / 2, eye, target)


VIEW, VTOP = 104, 15.75                                     # round 2: the left arm alone, px per metre and the height at y 80
VX = {"front": (-103, 1), "side": (765, 0), "back": (1630, -1)}    # page x of the robot's middle; which way outboard goes


def parts(name):
    """Round 2's guides. The backpack stays out of these: painters took the tower behind the shoulder for the pauldron."""
    make, title, _ = ARMS[name]
    size = (1024 * SS, 1536 * SS)
    im = Image.new("RGB", size, "white")
    pic = g.draw(body().join(make(-1), make(1)), looking((-10.5, 14.5, 8.6), (-2.50, 0, 11.9), size, 142), size)
    im.paste(pic, (0, 0), pic)
    im.resize((1024, 1536), Image.LANCZOS).save(HERE / f"guide-hero-{name}.jpg", quality=92)
    size = (W * SS, H * SS)
    im = Image.new("RGB", size, "white")
    d = ImageDraw.Draw(im)
    for view, (cx, way) in VX.items():
        a = make(1 if view == "side" else -1)
        x0 = 1.84 if name == "rams" else 1.94               # the root belongs to the chest; B shows the motors' post
        a.faces = [f for f in a.faces if min(abs(p[0]) for p in f[0]) > x0 and not all(abs(abs(p[0]) - 2.2) < .09 and f[1] == DARK for p in f[0])]
        a.lines = [q for q in a.lines if min(abs(q[0][0]), abs(q[1][0])) > x0 and not all(abs(abs(p[0]) - 2.2) < .01 for p in q)]
        ground = (80 + VTOP * VIEW) * SS
        pic = g.draw(a, Cam(view, VIEW * SS, (cx if view != "side" else W - cx) * SS, ground), size)
        pic = pic.transpose(Image.FLIP_LEFT_RIGHT) if view == "side" else pic
        im.paste(pic, (0, 0), pic)
        mid = cx + way * 3.4 * VIEW
        d.text((mid * SS, 14 * SS), view.upper(), fill=NAVY, font=g.font(28), anchor="mt")
    im.resize((W, H), Image.LANCZOS).save(HERE / f"guide-views-{name}.jpg", quality=92)
    if name == "rams":
        im = Image.new("RGB", size, "white")
        half = (W * SS // 2, H * SS)
        a, b = make(-1), make(-1, False)
        for i, pic in enumerate((g.draw(a, looking((-12.6, -7.2, 13.4), a.p(3.25, 0, -.05), half, 262), half), g.draw(b, looking((-11.4, 7.2, 8.6), b.p(6.05, -.12, .05), half, 300), half))):
            im.paste(pic, (i * half[0], 0), pic)
        ImageDraw.Draw(im).line([half[0], 0, half[0], half[1]], fill=NAVY, width=3)
        im.resize((W, H), Image.LANCZOS).save(HERE / f"guide-close-{name}.jpg", quality=92)


def cutout(im):
    """White paper made clear: from the page's edges inward, then the pockets between parts (paint is never this white)."""
    key = im.convert("RGB")
    for q in [(1, 1), (key.width - 2, 1), (1, key.height - 2), (key.width - 2, key.height - 2)]:
        ImageDraw.floodfill(key, q, (255, 0, 255), thresh=26)
    m = Image.new("L", key.size, 255)
    raw = key.tobytes()
    m.putdata([0 if raw[i:i + 3] == b"\xff\x00\xff" or min(raw[i:i + 3]) > 246 else 255 for i in range(0, len(raw), 3)])
    out = im.convert("RGBA")
    out.putalpha(m.filter(ImageFilter.MinFilter(3)))
    return out


def painted_arms(name, view, k, size, ground, cx):
    """The painted left arm from views-<name>.jpg, scaled into a flat view, and mirrored for the right arm."""
    page_ = Image.open(HERE / f"views-{name}.jpg").resize((W, H), Image.LANCZOS)
    px, way = VX[view]
    lo, hi = sorted((px + way * 1.9 * VIEW, px + way * 5.15 * VIEW)) if way else (px - 1.5 * VIEW, px + 1.5 * VIEW)
    lo, hi = max(0, int(lo)), min(W, int(hi))
    arm = cutout(page_.crop((lo, 60, hi, H - 4)))
    f = k / VIEW
    arm = arm.resize((round(arm.width * f), round(arm.height * f)), Image.LANCZOS)
    layer = Image.new("RGBA", size, (0, 0, 0, 0))
    y = round(ground + (60 - 80 - VTOP * VIEW) * f)
    x = round((size[0] - cx if view == "side" else cx) + (lo - px) * f)
    layer.paste(arm, (x, y), arm)
    if view == "side":
        return layer.transpose(Image.FLIP_LEFT_RIGHT)       # flat() turns the whole side view round at the end
    other = Image.new("RGBA", size, (0, 0, 0, 0))
    flip = arm.transpose(Image.FLIP_LEFT_RIGHT)
    other.paste(flip, (round(2 * cx - x - arm.width), y), flip)
    return Image.alpha_composite(layer, other)


def mix():
    """C with B's shoulder: the painted pictures joined along the ring the arm turns on, which both have in the same place."""
    cuts = {"hero": [[(432, 0), (1024, 0), (1024, 640), (700, 630), (657, 614), (640, 603), (600, 603), (560, 610), (520, 623), (494, 642), (400, 642), (384, 440), (384, 310), (432, 310)]],
            "views": [[(0, 0), (512, 0), (512, 388), (285, 388), (264, 367), (150, 404), (0, 404)], [(512, 0), (1024, 0), (1024, 374), (512, 374)],
                      [(1024, 0), (1536, 0), (1536, 404), (1378, 404), (1264, 367), (1243, 388), (1024, 388)]]}
    for part, polys in cuts.items():
        top, low = (Image.open(HERE / f"{part}-{n}.jpg").convert("RGB") for n in ("rams", "gauntlet"))
        m = Image.new("L", low.size, 0)
        for poly in polys:
            ImageDraw.Draw(m).polygon(poly, fill=255)
        Image.composite(top, low, m.filter(ImageFilter.GaussianBlur(1.2))).save(HERE / f"{part}-mix.jpg", quality=92)


def page(name, final=False):
    if name == "mix":
        mix()
        make, title, sub = gauntlet, "ARM C+B", "GREAT GAUNTLET, OPEN SHOULDER"
    else:
        make, title, sub = ARMS[name]
    im = Image.new("RGB", (W * SS, H * SS), "white")
    d = ImageDraw.Draw(im)
    d.rectangle([12 * SS, 10 * SS, (W - 12) * SS, (H - 10) * SS], outline=NAVY, width=3)
    d.text((26 * SS, 16 * SS), title, fill=NAVY, font=g.font(50))
    d.text((28 * SS, 64 * SS), sub, fill=NAVY, font=g.font(20))
    left, spread = make(-1), make(-1, False)
    for label, box in PANELS.items():
        size = ((box[2] - box[0]) * SS, (box[3] - box[1]) * SS)
        if final and label in ("LEFT ARM", "ELBOW", "HAND"):
            if label == "LEFT ARM":
                src = Image.open(HERE / f"hero-{name}.jpg")
                n = src.height * size[0] / size[1]
                src = src.crop((round((src.width - n) / 2), 0, round((src.width + n) / 2), src.height))
            elif name == "rams":
                src = Image.open(HERE / f"close-{name}.jpg")
                w, h = src.width / 2, src.height
                n = h * size[0] / size[1]
                x = (0 if label == "ELBOW" else w) + (w - n) / 2
                src = src.crop((round(x), 0, round(x + n), h))
            else:
                src = Image.open(HERE / f"arm-{'gauntlet' if name == 'mix' else name}-v1.jpg").resize((W, H), Image.LANCZOS)
                y = 62 if label == "ELBOW" else 0           # v1's seam sat higher; its top strip goes
                x = y * size[0] / size[1] / 2
                src = src.crop((round(box[0] + 2 + x), box[1] + 2 + y, round(box[2] - 2 - x), box[3] - 2))
            pic = src.resize(size, Image.LANCZOS).convert("RGBA")
        elif label == "LEFT ARM":
            pic = g.draw(body().join(g.boosters(), left, make(1)), looking((-10.5, 14.5, 8.6), (-2.50, 0, 11.9), size, 84), size)
        elif label == "ELBOW":                              # from behind, outboard and a little above
            pic = g.draw(left, looking((-12.6, -7.2, 13.4), left.p(3.12, 0, -.05), size, 118), size)
        elif label == "HAND":                               # opened, from in front and outboard
            pic = g.draw(spread, looking((-11.4, 7.2, 8.6), spread.p(6.36, -.12, .05), size, 146), size)
        else:
            pic = flat(label.lower(), make, SCALE * SS, size, FLOOR, size[0] * (.59 if label == "SIDE" else .5), name if final else None)
        im.paste(pic, (box[0] * SS, box[1] * SS), pic)
        d.rectangle([k * SS for k in box], outline=NAVY, width=3)
        if not (final and label == "HAND" and name != "rams"):      # v1's HAND brings its own label
            d.text(((box[0] + 10) * SS, (box[1] + 8) * SS), label, fill=NAVY, font=g.font(18))
    im.resize((W, H), Image.LANCZOS).save(HERE / (f"arm-{name}.jpg" if final else f"guide-{name}.jpg"), quality=92)


def heroes():
    """The four big pictures side by side."""
    box, w, h = (385, 150, 925, 1450), 480, 1156
    im = Image.new("RGB", (4 * w, h + 60), "white")
    d = ImageDraw.Draw(im)
    for i, (n, title, sub) in enumerate((("closed", "A", "CLOSED ARMOUR"), ("rams", "B", "OPEN RAMS"), ("gauntlet", "C", "GREAT GAUNTLET"), ("mix", "C+B", "GAUNTLET, OPEN SHOULDER"))):
        im.paste(Image.open(HERE / f"hero-{n}.jpg").convert("RGB").crop(box).resize((w, h), Image.LANCZOS), (i * w, 60))
        d.text((i * w + 14, 8), title, fill=NAVY, font=g.font(20))
        d.text((i * w + (94 if i == 3 else 54), 18), sub, fill=NAVY, font=g.font(10))
        if i:
            d.line([i * w, 0, i * w, h + 60], fill=NAVY, width=2)
    im.save(HERE / "arm-heroes.jpg", quality=90)


def outlines():
    """Arms on the robot in black; the ochre line is the approved picture."""
    k, size = 36 * SS, (420 * SS, 440 * SS)
    cells = list(ARMS.values())
    im = Image.new("RGB", (len(cells) * size[0], size[1]), "white")
    d = ImageDraw.Draw(im)
    was = g.view(None, "front", k, size, 7.0, size[0] / 2).getchannel("A").point(lambda a: 255 * (a > 110))
    line = ImageChops.subtract(was.filter(ImageFilter.MaxFilter(5)), was.filter(ImageFilter.MinFilter(3)))
    for i, (make, title, sub) in enumerate(cells):
        pic = g.black(flat("front", make, k, size, 7.0, size[0] / 2))
        im.paste(pic, (i * size[0], 0), pic)
        im.paste(Image.new("RGB", size, OCHRE), (i * size[0], 0), line)
        d.text((i * size[0] + 8 * SS, 6 * SS), f"{title[-1]}  {sub}", fill=NAVY, font=g.font(16))
    im.resize((im.width // SS, im.height // SS), Image.LANCZOS).save(HERE / "arm-outlines.jpg", quality=92)


if __name__ == "__main__":
    for job in sys.argv[1:] or [*ARMS, "outlines"]:
        if job in ARMS:
            page(job)
        elif job in ("parts", "sheet"):
            for n in [*ARMS, *(["mix"] if job == "sheet" else [])]:
                parts(n) if job == "parts" else page(n, True)
            if job == "sheet":
                heroes()
        else:
            outlines()
        print(job)
