#!/usr/bin/env python3
"""The tall boosters, trimmed to fit and split into the parts the player builds (Pillow only).

Shared by booster_checks.py and booster_pictures.py. Robot metres: X to its right, Y forward, Z up, sole 0.
s is +1 for the robot's right booster, -1 for its left.
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "images"))
from bp1_guides import BRONZE, DARK, METAL, OCHRE, ROD, SHELL, Solid, X, Y, Z, add, at, cross, octagon, unit  # noqa: E402,F401

HINGE = (2.45, -1.62)                                       # upright hinge line of each swing arm (|X|, Y)
OPEN = 48                                                   # degrees each arm swings
SWIVEL = 14                                                 # degrees the bells swing back in flight
POST = .08                                                  # hinge post radius
BEAM_LIFT = .62
LOW = .10                                                   # the bells wait this far under their places; a quarter turn takes it up
BELL_R, BELL_L, KICK = .86, 1.26, 6                         # mouth radius, length, degrees raked back (was 23)
PIVOT = lambda s: (s * 1.92, -2.32, 14.25)
AXIS = lambda s: unit((s * .215, .075, 1))
STEEL, RIG = "#9aa3ab", "#e0a526"


def frame(s):
    """Origin, axis up the booster, sideways, forwards."""
    a = AXIS(s)
    v = unit(cross(a, X))
    f = v if v[1] > 0 else tuple(-c for c in v)
    return PIVOT(s), a, cross(v, a), f


def spine():
    c = Solid()
    c.stack([(12.72, -.46, .46, -2.10, -1.52, .10), (13.1, -.58, .58, -2.35, -1.52, .14), (14.80, -.58, .58, -2.35, -1.52, .14), (14.90, -.42, .42, -2.1, -1.55, .12)], METAL)
    c.plate((0, -2.36, 0), X, Z, [(-.46, 13.4), (-.3, 13.1), (.3, 13.1), (.46, 13.4), (.46, 14.70), (.3, 14.86), (-.3, 14.86), (-.46, 14.70)], 0, .16, SHELL, .05)
    c.stack([(z, -2.50, 2.50, -1.70, -1.51, .03) for z in (12.70, 13.00)], METAL)      # cross pieces: hook on the chest's pads, carry the posts
    up = [(1.05, 14.02), (2.50, 13.85), (2.50, 14.05), (1.05, 14.24)]                  # the upper one droops outward, as the waist does
    c.plate((0, -1.51, 0), X, Z, up + [(-x, z) for x, z in reversed(up)], 0, .19, METAL, .02)
    for s in (-1, 1):
        for x, w, z0, z1, y, col in ((.87, .26, 14.20, 14.62, -1.66, METAL),            # lugs that hook over the upper pads
                                     (.81, .42, 13.02, 14.00, -1.57, SHELL), (.65, .12, 14.26, 14.62, -1.57, SHELL)):     # fills the chest's open middle
            c.stack([(z, s * x - w / 2, s * x + w / 2, y, -1.51, .02) for z in (z0, z1)], col)
    c.round((0, -2.60, 13.62), (0, -1, 0), [(0, .07), (.10, .07)], STEEL, 12)
    return c


def posts():
    c = Solid()
    for s in (-1, 1):
        c.round((s * HINGE[0], HINGE[1], 12.60), Z, [(0, POST), (1.42, POST)], STEEL, 14)
    return c


def neck():
    """The neck plate: closes the chest's back above the pads, leaning forward with it to its top edge."""
    c = Solid()
    y = lambda z: -1.50 + .4 * (z - 14.5) / .7               # the chest's own slope
    lean = lambda x0, x1, z0, z1: c.loft([[(x0, y(z), z), (x1, y(z), z), (x1, y(z) + .06, z), (x0, y(z) + .06, z)] for z in (z0, z1)], SHELL)
    lean(-1.02, 1.02, 14.93, 15.20)
    for x0, x1 in ((-1.02, -.62), (.62, 1.02)):
        lean(x0, x1, 14.64, 14.93)
    c.stack([(z, -.56, .56, -1.78, -1.24, .02) for z in (14.91, 14.95)], SHELL)            # shelf that sits on the spine
    return c


def wheel():
    c = Solid()
    o, n = (0, -2.72, 13.62), 24
    for i in range(n):
        p, q = [at(o, (X, .30 * math.cos(2 * math.pi * k / n)), (Z, .30 * math.sin(2 * math.pi * k / n))) for k in (i, i + 1)]
        c.round(p, add(q, p, -1), [(0, .035), (.09, .035)], RIG, 6)
    for i in range(3):
        d = (math.cos(2.1 * i + .5), 0, math.sin(2.1 * i + .5))
        c.round(o, d, [(0, .022), (.30, .022)], RIG, 6)
    return c


def beam(dz=0.0):
    """The bar that holds the boosters shut: drops into an open hook on each swing arm."""
    c = Solid()
    c.beam((0, -2.78, 14.20 + dz), X, Z, [(-.86, .34, .30, .05), (-.78, .46, .40, .08), (.78, .46, .40, .08), (.86, .34, .30, .05)], METAL)
    for x in (-1, 1):                                        # tongues that lie in the hooks
        c.beam((x * .86, -2.78, 14.35 + dz), (x, 0, 0), Z, [(0, .14, .32, .03), (.11, .14, .32, .03)], STEEL)
    for x in (-.30, .30):
        c.round((x - .14, -3.06, 14.20 + dz), X, [(0, .03), (.28, .03)], OCHRE, 8)
    return c


def arm(s):
    """Swing arm: a fork that lies in the booster's waist, tilted with it, and an open hook for the beam.

    Everything near the axle stays between the two planes the armour sweeps when it swivels.
    """
    o, a, u, f = frame(s)
    w = tuple(s * k for k in u)                              # outward
    c = Solid()
    def brick(w0, w1, f0, f1, a0, a1):
        c.loft([[at(o, (w, p), (f, q), (a, k)) for p, q in ((w0, f0), (w1, f0), (w1, f1), (w0, f1))] for k in (a0, a1)], METAL)
    def box(x0, x1, y0, y1, z0, z1):
        x0, x1 = sorted((s * x0, s * x1))
        c.stack([(z, x0, x1, y0, y1, .02) for z in (z0, z1)], METAL)
    brick(-.90, .90, .48, .60, -.28, .04)                    # across the front of the waist
    for w0, w1 in ((-.90, -.76), (.76, .90)):                # a cheek each side: cup under the axle, cap over it
        brick(w0, w1, .155, .60, -.28, .04)
        brick(w0, w1, -.20, .20, -.30, -.16)
        for f0 in (-.20, .155):
            brick(w0, w1, f0, f0 + .045, -.30, .19)
        brick(w0, w1, -.16, .16, .155, .19)
    brick(-.92, -.78, -.70, -.20, -.15, .10)                 # back along the inner side to the hook
    box(.89, 1.00, -2.98, -2.58, 14.19, 14.265)              # the hook: a seat with a lip in front and behind
    for y in (-3.02, -2.60):
        box(.89, 1.02, y, y + .05, 14.19, 14.48)
    box(2.59, 2.84, -1.83, -1.58, 13.04, 14.00)              # upright, outside the frame's ends
    box(2.45, 2.60, -1.71, -1.53, 13.04, 13.60)              # to the sleeve on the hinge post
    c.round((s * HINGE[0], HINGE[1], 13.04), Z, [(0, .11), (.56, .11)], METAL, 16)
    c.round(at(o, (w, .92)), w, [(0, .50), (.05, .50), (.07, .44)], METAL)
    c.round(at(o, (w, .99)), w, [(0, .26), (.05, .26)], OCHRE)
    return c


def engine(s):
    o, a, u, f = frame(s)
    c = Solid()
    c.round(at(o, (a, -2.01)), a, [(0, .50), (.32, .50), (.72, .36), (1.32, .44), (2.19, .44)], DARK, 20)
    c.round(at(o, (a, -.40)), a, [(0, .46), (.12, .46)], STEEL, 20)
    for g in (-1, 1):
        c.round(at(o, (u, g * .50)), tuple(g * k for k in u), [(0, .15), (.40, .15)], STEEL, 14)
    return c


def shell(s, k0, levels):
    c = Solid()
    o, a, u, f = frame(s)
    if levels:
        c.beam(o, a, X, levels, SHELL)
    c.beam(at(o, (f, k0[2])), a, X, [(k0[0], .16, .05, .02), (k0[1], .16, .05, .02)], DARK)
    return c


def lower(s):
    o, a, u, f = frame(s)
    c = shell(s, (-1.6, -.7, -.76), [(-2.30, 1.24, 1.05, .28), (-1.55, 1.62, 1.18, .36), (-.42, 1.78, 1.38, .36), (-.36, 1.64, 1.28, .34)])
    return c


def fin(s):
    o, a, u, f = frame(s)
    c = Solid()
    side = lambda pts, t, col, b: c.plate(at(o), tuple(s * k for k in u), a, pts, -t, t, col, b)
    side([(.76, -.62), (1.02, -.80), (1.48, -1.9), (1.48, -2.85), (1.28, -2.85), (.60, -2.10)], .13, SHELL, .05)
    side([(1.26, -2.42), (1.50, -2.32), (1.50, -2.88), (1.26, -2.88)], .145, OCHRE, .03)
    return c


def bell(s, low=0.0):
    """The bell; low is how far it still hangs under its place. Its neck screws up inside the armour's mouth."""
    o, a, u, f = frame(s)
    c = Solid()
    d = unit((-s * .06, -math.tan(math.radians(KICK)), -1))
    g = at(o, (a, -2.28), (d, low))
    c.round(g, d, [(-.16, .46), (.13, .46), (.14, .56), (.22, .56), (.24, .48), (.3, .48)], METAL)
    c.bell(at(g, (d, .24)), d, .46, BELL_R, BELL_L)
    return c


def cradle(s):
    """Stands on one hip arm and carries the waiting bell on three rollers. It hugs its own arm and touches nothing else."""
    o, a, u, f = frame(s)
    c = Solid()
    d = unit((-s * .06, -math.tan(math.radians(KICK)), -1))
    m = at(o, (a, -2.28), (d, LOW + .24 + BELL_L + .03))     # middle of the waiting bell's rim
    p = unit(cross(d, X))
    q = cross(p, d)
    def box(x0, x1, y0, y1, z0, z1):
        x0, x1 = sorted((s * x0, s * x1))
        c.stack([(z, x0, x1, y0, y1, .02) for z in (z0, z1)], RIG)
    box(.62, 2.18, -3.30, -2.00, 9.59, 9.71)
    for x in (1.56, 2.12):                                   # cheeks down both sides of the arm
        box(x, x + .08, -3.10, -2.20, 9.27, 9.60)
    for t in (90, 210, 330):
        r = at(m, (p, .80 * math.sin(math.radians(t))), (q, .80 * math.cos(math.radians(t))), (d, .06))
        c.round((r[0], r[1], 9.70), Z, [(0, .07), (r[2] - 9.76, .07)], RIG, 10)
        c.round(at(r, (q, -.05)), q, [(0, .045), (.10, .045)], STEEL, 10)
    return c


def waist(s):
    """The clamp band and the engine's end under it. The joint is flat: the band's V pulls the two flanges together."""
    o, a, u, f = frame(s)
    c = Solid()
    c.beam(at(o, (f, -.06)), a, X, [(-.38, 1.46, 1.02, .28), (.23, 1.46, 1.02, .28)], METAL)
    return c


def top(s):
    o, a, u, f = frame(s)
    c = shell(s, (.62, 1.75, -.80), [])
    c.loft([[at(o, (a, k), (u, p), (f, min(q, front))) for p, q in octagon(w, d, ch)]          # the foot is cut back in front, so it can swivel past the chest
            for k, w, d, ch, front in ((.24, 1.66, 1.34, .34, .56), (.30, 1.80, 1.46, .36, .60), (.95, 1.82, 1.52, .36, .60), (2.02, 1.84, 1.62, .36, .81), (2.08, 1.70, 1.50, .34, .75))], SHELL)
    c.beam(o, a, X, [(2.0, 1.5, 1.34, .3), (2.30, 1.5, 1.34, .3)], METAL)
    rise = lambda p: .30 * s * p / .8
    v = unit(cross(a, X))
    ring = lambda k, w, d, ch, sl=0: [at(o, (a, k + sl * rise(p)), (u, p), (v, q)) for p, q in octagon(w, d, ch)]
    c.loft([ring(2.26, 1.72, 1.52, .34), ring(2.32, 1.86, 1.62, .36), ring(3.68, 1.86, 1.60, .36, .6), ring(4.12, 1.50, 1.20, .34, 1)], SHELL)
    c.loft([[at(o, (a, k), (u, s * p), (v, q)) for p, q in ((e, -g), (e, g), (h, g), (h, -g))] for k, e, h, g in ((2.95, .955, .70, .50), (3.98, .955, .66, .50), (4.46, .78, .30, .40))], OCHRE)
    f0 = at(o, (a, 3.03), (f, .79))
    for w, h, t, col in ((1.34, 1.16, .10, OCHRE), (1.06, .88, .13, DARK)):
        c.plate(f0, u, a, [(-w / 2, -h / 2 + .12), (-w / 2 + .12, -h / 2), (w / 2 - .12, -h / 2), (w / 2, -h / 2 + .12), (w / 2, h / 2 - .12), (w / 2 - .12, h / 2), (-w / 2 + .12, h / 2), (-w / 2, h / 2 - .12)],
                -t if cross(u, a)[1] < 0 else t, 0, col, .03)
    for i in (-.32, 0, .32):
        c.beam(at(f0, (u, i), (f, .12)), a, X, [(-.40, .10, .12, .02), (.40, .10, .12, .02)], METAL)
    c.beam(at(o, (f, -.79), (a, 3.05)), a, X, [(-.42, 1.0, .10, .06), (.42, 1.0, .10, .06)], DARK)
    return c


ALL = ("arm", "engine", "lower", "bell", "waist", "top", "fin")
PARTS = dict(arm=arm, fin=fin, engine=engine, lower=lower, bell=bell, waist=waist, top=top)


def swung(solid, s, deg):
    return solid.turn((s * HINGE[0], HINGE[1], 14), Z, s * deg)


def booster(s, parts=ALL, swivel=0):
    b, fixed = Solid(), Solid()
    for p in parts:
        (fixed if p == "arm" else b).join(PARTS[p](s))
    if swivel:
        b.turn(PIVOT(s), frame(s)[2], -swivel)
    return fixed.join(b)


def pack(deg=0, dz=0.0, swivel=0, parts=ALL):
    out = spine().join(posts(), wheel(), beam(dz), *((neck(),) if "fin" in parts else ()))
    for s in (-1, 1):
        out.join(swung(booster(s, parts, swivel), s, deg))
    return out


def points(solid, step=.10):
    """The solid's faces as a cloud of points."""
    out = []
    for pts, _, _ in solid.faces:
        a = pts[0]
        for b, c in zip(pts[1:], pts[2:]):
            n = max(1, math.ceil(max(math.dist(a, b), math.dist(a, c)) / step))
            for i in range(n + 1):
                for j in range(n + 1 - i):
                    out.append(tuple(a[k] + (b[k] - a[k]) * i / n + (c[k] - a[k]) * j / n for k in range(3)))
    return out


def bounds(solid):
    p = [q for f, _, _ in solid.faces for q in f]
    return [(min(q[i] for q in p), max(q[i] for q in p)) for i in range(3)]
