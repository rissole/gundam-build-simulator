#!/usr/bin/env python3
"""True-proportion guide pages for the CH-01 chest sheets (Pillow only, no Blender).

    python3 design/torso/images/ch01_guides.py [assembled|armour|structure|side|vents ...]

`side` compares the approved turnaround with the chest sheet; remeasure its numbers when the sheet changes.
`vents` draws the two back-vent choices.

Shapes are plain blocks built from ../upper-body-interfaces.md and ../chest-and-cockpit.md.
They fix size, place and count, never surface detail. Robot axes, metres: X right, Y forward, Z up.
"""
import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
SS, W, H = 2, 1536, 1024
IV, GM, GD, OC, HOLE = (214, 205, 194), (112, 112, 111), (84, 84, 84), (212, 134, 29), (34, 34, 36)
BLUE, NAVY = (20, 105, 235), (18, 18, 92)
FONT = "/System/Library/Fonts/Supplemental/DIN Alternate Bold.ttf"
U = (math.sin(math.radians(15)), 0, -math.cos(math.radians(15)))  # down the right arm


# --- solids: lists of (points, colour); faces are planar and convex -------------------------
def mirror(fs):
    return [([(-x, y, z) for x, y, z in f[0]], *f[1:]) for f in fs]


def both(fs):
    return fs + mirror(fs)


def loft(rings, c, caps=True):
    fs = [([a[i], a[(i + 1) % len(a)], b[(i + 1) % len(a)], b[i]], c)
          for a, b in zip(rings, rings[1:]) for i in range(len(a))]
    return fs + ([(rings[0], c), (rings[-1], c)] if caps else [])


def box(x0, x1, y0, y1, z0, z1, c, k=0.0):
    def ring(z):
        return [(x0 + k, y0, z), (x1 - k, y0, z), (x1, y0 + k, z), (x1, y1 - k, z),
                (x1 - k, y1, z), (x0 + k, y1, z), (x0, y1 - k, z), (x0, y0 + k, z)]
    if k:
        return loft([ring(z0), ring(z1)], c)
    return loft([[(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)] for z in (z0, z1)], c)


def slab(xz, y0, y1, c):
    return loft([[(x, y, z) for x, z in xz] for y in (y0, y1)], c)


def beam(a, b, wx, wy, c):
    """Upright-ish member from a to b with a rectangular level section."""
    return loft([[(p[0] - wx, p[1] - wy, p[2]), (p[0] + wx, p[1] - wy, p[2]),
                  (p[0] + wx, p[1] + wy, p[2]), (p[0] - wx, p[1] + wy, p[2])] for p in (a, b)], c)


def tube(o, d, stations, c, n=24, end=None):
    """Rings of (distance along d, radius) round axis d through o."""
    s = (0, 1, 0) if abs(d[1]) < .9 else (1, 0, 0)
    e = (d[1] * s[2] - d[2] * s[1], d[2] * s[0] - d[0] * s[2], d[0] * s[1] - d[1] * s[0])
    m = math.hypot(*e)
    e = [v / m for v in e]
    f = (d[1] * e[2] - d[2] * e[1], d[2] * e[0] - d[0] * e[2], d[0] * e[1] - d[1] * e[0])
    rings = [[tuple(o[i] + t * d[i] + r * (math.cos(2 * math.pi * k / n) * e[i] + math.sin(2 * math.pi * k / n) * f[i])
                    for i in range(3)) for k in range(n)] for t, r in stations]
    return [(*f, "soft") for f in loft(rings, c, False)] + [(rings[0], c), (rings[-1], end or c)]


def socket():
    c = (2.45, 0, 14.40)
    cup = [(-.43 * math.cos(math.radians(a)), max(.02, .43 * math.sin(math.radians(a)))) for a in range(0, 91, 15)]
    return tube(c, U, cup, GM) + tube(c, U, [(0, .48), (.26, .48), (.26, .345)], GM, end=HOLE)


def root():
    return box(1.53, 2.10, -.52, .30, 14.10, 14.72, GM, .05)


def bands():
    fs = []
    for z0, z1 in ((10.40, 10.70), (10.86, 11.25)):
        fs += box(-1.10, 1.10, -.80, .80, z0, z1, GD, .08)
    fs += both(loft([[(1.0, y, 10.86) for y in (-.7, .7)] + [(1.0, .18, 10.75), (1.0, -.18, 10.75)],
                     [(1.1, y, 10.86) for y in (-.7, .7)] + [(1.1, .18, 10.75), (1.1, -.18, 10.75)]], GD))
    fs += both([([(1.102, y, z) for y, z in ((-.28, 10.80), (.28, 10.80), (.28, 11.22), (-.28, 11.22))], HOLE)])
    return fs + [([(x, .802, z) for x, z in ((-.15, 10.44), (.15, 10.44), (.15, 10.67), (-.15, 10.67))], HOLE)]


def core():
    """Dark body behind the armour: taper, open shoulder bays, deck, rear frame corners."""
    def ring(x, y0, y1, z, k=.12):
        return [(a, b, z) for a, b in ((-x + k, y0), (x - k, y0), (x, y0 + k), (x, y1 - k),
                                       (x - k, y1), (-x + k, y1), (-x, y1 - k), (-x, y0 + k))]
    fs = loft([ring(1.03, -.98, .84, 11.30), ring(1.42, -1.09, 1.00, 12.30), ring(2.03, -1.09, 1.10, 13.10),
               ring(2.06, -1.09, 1.10, 13.25)], GM)
    fs += box(-1.70, 1.70, -1.09, 1.10, 13.25, 14.85, GM) + box(-1.58, 1.58, -1.09, 1.10, 14.85, 15.35, GM)
    fs += loft([ring(1.58, -1.0, 1.10, 15.35), ring(1.10, -.85, .95, 15.47)], GD)
    fs += box(-.62, .62, 1.10, 1.48, 12.80, 14.60, GD)
    fs.append(([(x, 1.485, z) for x, z in ((-.56, 12.90), (.56, 12.90), (.56, 14.50), (-.56, 14.50))], HOLE))
    return fs + both(box(1.08, 1.32, -1.10, -.82, 11.38, 12.50, GM))


def collar():
    o = [(-.75, -.80), (.75, -.80), (1.05, -.50), (1.05, .60), (.75, .90), (-.75, .90), (-1.05, .60), (-1.05, -.50)]
    i = [(-.55, -.70), (.55, -.70), (.80, -.45), (.80, .45), (.55, .70), (-.55, .70), (-.80, .45), (-.80, -.45)]
    fs = loft([[(x, y, z) for x, y in o] for z in (15.35, 15.62)], GD, False)
    fs += loft([[(x, y, z) for x, y in i] for z in (15.35, 15.62)], HOLE, False)
    return fs + [([(*o[k], 15.62), (*o[(k + 1) % 8], 15.62), (*i[(k + 1) % 8], 15.62), (*i[k], 15.62)], GD) for k in range(8)]


FY = lambda z: 1.58 + (z - 13.10) * .07 / 1.70 if z < 14.8 else 1.65 - (z - 14.8) * .15


def pectoral():
    f = [(.68, 13.10), (1.98, 13.22), (2.30, 14.74), (1.98, 15.10), (.68, 15.10)]
    o = [(.62, 12.60), (1.60, 12.60), (2.05, 13.10), (2.40, 14.80), (2.05, 15.35), (.62, 15.35)]
    front = [(x, FY(z), z) for x, z in f]
    ry = [1.32, 1.30, 1.40, 1.45, 1.42, 1.45]
    rim = [(x, y, z) for (x, z), y in zip(o, ry)]
    back = [(x, 1.10, z) for x, z in o]
    fs = [(front, IV), ([rim[0], rim[1], front[1], front[0]], IV), ([rim[1], rim[2], front[1]], IV)]
    fs += [([rim[2], rim[3], front[2], front[1]], IV), ([rim[3], rim[4], front[3], front[2]], IV),
           ([rim[4], rim[5], front[4], front[3]], IV), ([rim[5], rim[0], front[0], front[4]], IV)]
    return fs + loft([rim, back], IV)


IN_O = [(1.36, 13.50), (1.98, 13.64), (2.18, 14.70), (1.46, 14.54)]
IN_I = [(1.46, 13.62), (1.90, 13.72), (2.06, 14.58), (1.55, 14.44)]


def intake():
    o0, o1 = [[(x, FY(z) + d, z) for x, z in IN_O] for d in (-.02, .05)]
    i1 = [(x, FY(z) + .05, z) for x, z in IN_I]
    fs = loft([o0, o1], OC, False) + [([o1[k], o1[(k + 1) % 4], i1[(k + 1) % 4], i1[k]], OC) for k in range(4)]
    fs += [([(x, y - .03, z) for x, y, z in i1], HOLE)]
    for t in (.25, .5, .75):
        a, b = [(p[0] + (q[0] - p[0]) * t, p[2] + (q[2] - p[2]) * t) for p, q in ((i1[0], i1[1]), (i1[3], i1[2]))]
        fs.append(([(a[0] - .04, FY(a[1]) + .035, a[1]), (a[0] + .04, FY(a[1]) + .035, a[1]),
                    (b[0] + .04, FY(b[1]) + .035, b[1]), (b[0] - .04, FY(b[1]) + .035, b[1])], GM))
    return fs


def hatch():
    o = [(-.60, 12.86), (.60, 12.86), (.60, 14.56), (-.60, 14.56)]
    i = [(-.50, 12.96), (.50, 12.96), (.50, 14.46), (-.50, 14.46)]
    fs = loft([[(x, y, z) for x, z in p] for p, y in ((o, 1.50), (o, 1.58), (i, 1.65))], GD)
    for z in (12.98, 14.30):
        for x, dz, y, c in ((.28, 0, 1.655, OC), (.22, .035, 1.66, HOLE)):
            fs.append(([(-x, y, z + dz), (x, y, z + dz), (x, y, z + .15 - dz), (-x, y, z + .15 - dz)], c))
    return fs + tube((-.40, 1.55, 14.59), (1, 0, 0), [(0, .05), (.80, .05)], GM)


def collar_plate():
    return slab([(-.58, 14.64), (.58, 14.64), (.60, 15.35), (-.60, 15.35)], 1.10, 1.50, IV)


def under_panel():
    return loft([[(-.80, y, 12.12), (.80, y, 12.12), (1.05, y + .16, 12.58), (-1.05, y + .16, 12.58)] for y in (.98, 1.08)], GD)


SEG = ((11.68, 12.10, .85, .95, 1.03, 1.12), (11.28, 11.74, .74, .86, .98, 1.02), (10.90, 11.34, .65, .76, .94, .97))


def segment(k):
    z0, z1, w0, w1, y0, y1 = SEG[k]
    return loft([[(-w0, y0 - t, z0), (w0, y0 - t, z0), (w1, y1 - t, z1), (-w1, y1 - t, z1)] for t in (.12, 0)], IV)


def rear_centre():
    return slab([(-.60, 12.60), (.60, 12.60), (.60, 15.35), (-.60, 15.35)], -1.09, -1.18, IV)


VENT_LOW = [(1.36, 12.60), (1.10, 12.30), (.78, 11.50), (1.06, 11.50), (1.38, 12.30), (1.64, 12.60)]   # choice B, inside the taper


def rear_side(low=False):
    p = [(.62, 12.45), (1.60, 12.45), (2.05, 13.10), (2.40, 14.80), (2.30, 15.20), (2.05, 15.35), (.62, 15.35)]
    fs = slab(p, -1.09, -1.18, IV)
    if low:                                                  # a tail on the plate carries the vent over the frame post
        fs += slab([(.62, 11.40), (1.12, 11.40), (1.44, 12.30), (1.60, 12.45), (.62, 12.45)], -1.09, -1.18, IV)
        a, b, c, d, e, f = [(x, -1.185, z) for x, z in VENT_LOW]
        fs += [([a, b, e, f], HOLE), ([b, c, d, e], HOLE)]
    return fs + [([(x, -1.185, z) for x, z in ((1.36, 12.60), (1.64, 12.60), (1.64, 13.95), (1.36, 13.95))], HOLE)]


def backpack():
    s = [(-1.20, 11.30), (-1.72, 11.30), (-1.98, 11.80), (-2.05, 13.70), (-1.90, 14.10), (-1.20, 14.10)]
    fs = loft([[(x, y, z) for y, z in s] for x in (-1.20, 1.20)], IV)
    for x in (-.50, .50):
        fs += tube((x, -1.55, 11.85), (0, -.80, -.60), [(0, .22), (.55, .31), (.55, .25)], OC, end=HOLE)
    return fs + tube((-.90, -1.20, 14.14), (1, 0, 0), [(0, .07), (1.80, .07)], GM)


def assembled(pack=True, low=False):
    fs = bands() + core() + collar() + both(pectoral() + intake() + socket() + root() + rear_side(low))
    fs += hatch() + collar_plate() + under_panel() + rear_centre()
    return fs + segment(0) + segment(1) + segment(2) + (backpack() if pack else [])


def structure():
    side = []
    for y in (-.71, 1.00):                                       # rear and front posts of one side frame
        side += beam((.86, y, 11.40), (1.12, y, 12.45), .13, .11, GM) + beam((1.12, y, 12.45), (1.54, y, 13.60), .13, .11, GM)
        side += beam((1.54, y, 13.60), (1.54, y, 14.85), .13, .11, GM)
    side += box(.73, .99, -.82, 1.11, 11.40, 11.55, GM) + box(1.41, 1.67, -.82, 1.11, 14.74, 14.90, GM)
    side += loft([[(1.02 + d, y, 12.40), (1.28 + d, y, 12.40), (1.33 + d, y, 12.58), (1.07 + d, y, 12.58)] for y, d in ((-.70, 0), (1.0, 0))], GM)
    side += beam((1.10, -.96, 11.38), (1.10, -.96, 11.40), .01, .01, GM)
    side += box(1.08, 1.32, -1.10, -.82, 11.38, 12.95, GM) + box(.72, 1.32, -1.10, -.44, 11.30, 11.38, GM)
    side += beam((1.15, 1.16, 12.45), (.60, 1.16, 14.98), .07, .04, GM)      # front tie
    side += box(1.02, 1.30, 1.04, 1.18, 12.36, 12.60, GD) + socket() + root() + box(1.53, 1.70, -.88, -.50, 14.18, 14.62, GM)
    side += box(.82, .98, -1.32, -1.10, 13.98, 14.22, GD) + box(1.02, 1.18, -1.28, -1.10, 11.45, 11.69, GD)
    for x in (1.57, 1.66):
        for z in (14.27, 14.53):
            side += tube((x, -1.10, z), (0, -1, 0), [(0, .04), (.05, .04)], GD, 8)
    side += tube((.86, .55, 11.40), (0, 0, 1), [(0, .08), (.09, .08)], GD, 8) + tube((.86, -.55, 11.40), (0, 0, 1), [(0, .08), (.09, .08)], GD, 8)
    fs = both(side) + box(-1.0, 1.0, -.75, .75, 11.30, 11.40, GM, .08) + box(-1.32, 1.32, -1.10, -.82, 12.70, 12.95, GM)
    fs += box(-.25, .25, -1.10, -.82, 12.95, 14.18, GM) + box(-1.53, 1.53, -1.10, -.65, 14.18, 14.62, GM) + both(box(1.53, 1.70, -1.10, -.88, 14.18, 14.62, GM))
    fs += box(-.25, .25, -1.10, -.82, 14.62, 14.90, GM) + box(-.48, .48, -.95, .48, 14.86, 15.34, GM, .06)
    fs += box(-1.67, 1.67, .92, 1.11, 14.88, 15.04, GM)       # rail above the capsule opening; the ties need an upper landing
    fs += tube((0, 0, 15.34), (0, 0, 1), [(0, .44), (.06, .44)], GM) + tube((0, 0, 15.40), (0, 0, 1), [(0, .16), (.18, .16)], GD)
    return fs + [f for f in bands() if min(p[2] for p in f[0]) > 10.74]


# --- camera, z-buffer, page -----------------------------------------------------------------
class View:
    def __init__(self, az, el, scale, at, target=(0, 0, 13.0), dist=None):
        a, e = math.radians(az), math.radians(el)        # az 0 = from the front, 90 = from the robot's right
        self.d = (math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e))
        self.r = (-math.cos(a), math.sin(a), 0)
        self.u = (-math.sin(a) * math.sin(e), -math.cos(a) * math.sin(e), math.cos(e))
        self.s, self.at, self.t, self.dist = scale, at, target, dist

    def __call__(self, p):
        q = [p[i] - self.t[i] for i in range(3)]
        x, y, z = (sum(a * b for a, b in zip(q, v)) for v in (self.r, self.u, self.d))
        k = self.s * (self.dist / (self.dist - z) if self.dist else 1)
        return (self.at[0] + x * k) * SS, (self.at[1] - y * k) * SS, z


class Page:
    def __init__(self, title, sub):
        self.im = Image.new("RGB", (W * SS, H * SS), "white")
        self.d = ImageDraw.Draw(self.im)
        self.d.rectangle([14 * SS, 12 * SS, (W - 14) * SS, (H - 12) * SS], outline=NAVY, width=3)
        self.text((36, 18), title, 58)
        self.text((36, 78), sub, 26)

    def text(self, at, s, size=22, fill=NAVY, anchor="la"):
        self.d.multiline_text((at[0] * SS, at[1] * SS), s, fill=fill, font=ImageFont.truetype(FONT, size * SS), anchor=anchor, spacing=2 * SS)

    def draw(self, faces, view):
        zb, px = {}, self.im.load()
        light = [a * .5 + b * .55 + c * .45 for a, b, c in zip(view.d, (0, 0, 1), view.r)]
        lines = []
        for f in faces:
            pts, col = f[0], f[1]
            n = [0, 0, 0]
            for a, b in zip(pts, pts[1:] + pts[:1]):
                n = [n[0] + (a[1] - b[1]) * (a[2] + b[2]), n[1] + (a[2] - b[2]) * (a[0] + b[0]), n[2] + (a[0] - b[0]) * (a[1] + b[1])]
            m = math.hypot(*n) or 1
            n = [v / m for v in n]
            if sum(a * b for a, b in zip(n, view.d)) < 0:
                n = [-v for v in n]
            k = .52 + .48 * max(0, sum(a * b for a, b in zip(n, light)))
            c = tuple(min(255, int(v * k * 1.05)) for v in col)
            q = [view(p) for p in pts]
            for i in range(1, len(q) - 1):
                self.tri(zb, px, q[0], q[i], q[i + 1], c)
            if len(f) == 2:
                lines += list(zip(q, q[1:] + q[:1]))
        for a, b in lines:
            n = int(max(abs(a[0] - b[0]), abs(a[1] - b[1]))) + 1
            for i in range(n + 1):
                t = i / n
                x, y, z = (a[j] + (b[j] - a[j]) * t for j in range(3))
                for ox, oy in ((0, 0), (1, 0), (0, 1)):
                    X, Y = int(x) + ox, int(y) + oy
                    if 0 <= X < W * SS and 0 <= Y < H * SS and z > zb.get((X, Y), -99) - .03:
                        px[X, Y] = (26, 26, 28)

    @staticmethod
    def tri(zb, px, a, b, c, col):
        den = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
        if abs(den) < 1e-6:
            return
        for y in range(max(0, int(min(a[1], b[1], c[1]))), min(H * SS - 1, int(max(a[1], b[1], c[1])) + 1) + 1):
            for x in range(max(0, int(min(a[0], b[0], c[0]))), min(W * SS - 1, int(max(a[0], b[0], c[0])) + 1) + 1):
                p = ((b[1] - c[1]) * (x - c[0]) + (c[0] - b[0]) * (y - c[1])) / den
                q = ((c[1] - a[1]) * (x - c[0]) + (a[0] - c[0]) * (y - c[1])) / den
                if p >= -1e-6 and q >= -1e-6 and p + q <= 1 + 1e-6:
                    z = p * a[2] + q * b[2] + (1 - p - q) * c[2]
                    if z > zb.get((x, y), -99):
                        zb[x, y], px[x, y] = z, col

    def dash(self, pts, w=3, arrow=False):
        for a, b in zip(pts, pts[1:]):
            n = max(1, int(math.dist(a[:2], b[:2]) / (11 * SS)))
            for i in range(n):
                p, q = [[a[j] + (b[j] - a[j]) * t for j in (0, 1)] for t in (i / n, (i + .6) / n)]
                self.d.line(p + q, fill=BLUE, width=w)
        if arrow:
            (x0, y0), (x1, y1) = pts[-2][:2], pts[-1][:2]
            m = math.hypot(x1 - x0, y1 - y0) / (9 * SS)
            dx, dy = (x1 - x0) / m, (y1 - y0) / m
            self.d.polygon([(x1 + dx, y1 + dy), (x1 - dy * .6, y1 + dx * .6), (x1 + dy * .6, y1 - dx * .6)], fill=BLUE)

    def label(self, at, s, targets, anchor="la", size=22):
        self.text(at, s, size, anchor=anchor)
        x0, y0, x1, y1 = [v / SS for v in self.d.multiline_textbbox((at[0] * SS, at[1] * SS), s, anchor=anchor, font=ImageFont.truetype(FONT, size * SS))]
        for t in targets:
            sx = x1 + 5 if t[0] > x1 else x0 - 5 if t[0] < x0 else (x0 + x1) / 2
            sy = (y0 + y1) / 2 if t[0] > x1 or t[0] < x0 else (y1 + 4 if t[1] > y1 else y0 - 4)
            self.d.line([sx * SS, sy * SS, t[0] * SS, t[1] * SS], fill=BLUE, width=4)
            self.d.ellipse([(t[0] - 4) * SS, (t[1] - 4) * SS, (t[0] + 4) * SS, (t[1] + 4) * SS], fill=BLUE)

    def dim(self, a, b, s, y0a, y0b):
        """Level dimension a..b (page points at the arrow line) with extension lines down to y0a / y0b."""
        for p, y in ((a, y0a), (b, y0b)):
            self.d.line([p[0] * SS, (p[1] - 8) * SS, p[0] * SS, y * SS], fill=BLUE, width=3)
        self.d.line([a[0] * SS, a[1] * SS, b[0] * SS, b[1] * SS], fill=BLUE, width=3)
        for p, k in ((a, 1), (b, -1)):
            self.d.polygon([(p[0] * SS, p[1] * SS), ((p[0] + 12 * k) * SS, (p[1] - 5) * SS), ((p[0] + 12 * k) * SS, (p[1] + 5) * SS)], fill=BLUE)
        self.text(((a[0] + b[0]) / 2, a[1] - 6), s, 24, BLUE, "ms")

    def save(self, name):
        self.im.resize((W, H), Image.LANCZOS).save(HERE / name, quality=92)


PAUL = [(1.95, 13.55), (3.10, 13.30), (3.62, 13.45), (3.62, 14.95), (3.10, 15.40), (1.95, 15.50), (1.95, 13.55)]
HEAD = [(1.0, 16.15), (1.0, 15.68), (.72, 15.68), (.72, 15.52), (-.72, 15.52), (-.72, 15.68), (-1.0, 15.68), (-1.0, 16.15)]
PAUL_S = [(-.95, 13.50), (-.75, 13.30), (.75, 13.30), (.95, 13.50), (.95, 15.25), (.75, 15.45), (-.75, 15.45), (-.95, 15.25), (-.95, 13.50)]


def pt(v, *p):
    q = v(p)
    return q[0] / SS, q[1] / SS


def page_assembled():
    g = Page("CHEST", "CH-01 | CONCEPT REFERENCE")
    hero = View(38, -6, 112, (375, 535), (0, 0, 13.02), 22)
    s = 65
    fv, sv, bv = View(0, 0, s, (1130, 292)), View(90, 0, s, (975, 748)), View(180, 0, s, (1310, 748))
    a = assembled()
    for v in (hero, fv, sv, bv):
        g.draw(a, v)
    for m in (1, -1):
        g.dash([fv((m * x, 0, z)) for x, z in PAUL])
    g.dash([fv((x, 0, z)) for x, z in HEAD])
    g.dash([sv((0, y, z)) for y, z in PAUL_S])
    g.dash([sv((0, x * .9, z)) for x, z in HEAD])
    g.dim(pt(fv, 2.4, 0, 16.6), pt(fv, -2.4, 0, 16.6), "4800", pt(fv, 0, 0, 14.9)[1], pt(fv, 0, 0, 14.9)[1])
    g.dim(pt(sv, 0, -1.2, 16.5), pt(sv, 0, 1.65, 16.5), "2850", pt(sv, 0, 0, 15.0)[1], pt(sv, 0, 0, 15.0)[1])
    for z, y, s_ in ((15.62, -.80, "COLLAR 15620"), (14.40, -.43, "SHOULDER 14400"), (11.30, -.95, "CHEST SEAT 11300")):
        t = pt(sv, 0, y, z)
        g.label((826, t[1]), s_, [t], anchor="rm", size=17)
    for v, name, z in ((fv, "FRONT", 10.1), (sv, "SIDE", 10.1), (bv, "BACK", 10.1)):
        g.text(pt(v, 0, 0, z), name, 26, anchor="ma")
    g.text((375, 930), "ASSEMBLED", 26, anchor="ma")
    g.label((560, 150), "COLLAR", [pt(hero, -.3, .9, 15.58)])
    g.label((40, 140), "CHEST\nINTAKE", [pt(hero, 1.75, 1.7, 14.2)])
    g.label((36, 690), "SHOULDER\nSOCKET", [pt(hero, 2.55, .2, 14.12)])
    g.label((36, 790), "PECTORAL\nPLATE", [pt(hero, 1.5, 1.6, 13.3)])
    g.label((618, 585), "STERNUM\nHATCH", [pt(hero, -.2, 1.65, 13.4)])
    g.label((590, 710), "ABDOMEN\nSEGMENTS", [pt(hero, -.4, 1.05, z) for z in (11.9, 11.5, 11.1)])
    g.label((590, 805), "WAIST\nBANDS", [pt(hero, -.95, .8, z) for z in (11.05, 10.55)])
    g.label((1462, 905), "BACKPACK", [pt(bv, -.7, -2, 12.6)], anchor="ma")
    g.text((36, 975), "DIMENSIONS IN mm", 18)
    g.save("ch01-guide-assembled.jpg")


def page_armour():
    g = Page("CHEST ARMOUR", "CH-01 | EXPLODED CONCEPT REFERENCE")
    AZ, EL, S = 28, 12, 88

    def put(fs, at, c):
        """Draw a part alone, its own centre c at page point at."""
        g.draw(fs, View(AZ, EL, S, at, c))

    v = View(AZ, EL, S, (270, 560), (0, 0, 13.3))
    g.draw(core() + both(socket() + root()), v)
    put(collar(), (270, 235), (0, .05, 15.5))
    put(collar_plate(), (800, 205), (0, 1.3, 15.0))
    empty = pectoral() + [([(x, FY(z) + .004, z) for x, z in IN_O], HOLE)]
    put(empty, (640, 420), (1.5, 1.4, 14.0))
    put(hatch(), (800, 400), (0, 1.55, 13.7))
    put(mirror(empty), (960, 420), (-1.5, 1.4, 14.0))
    put(intake(), (640, 685), (1.77, 1.6, 14.1))
    put(mirror(intake()), (960, 685), (-1.77, 1.6, 14.1))
    put(under_panel(), (800, 585), (0, 1.1, 12.35))
    for k, y in enumerate((690, 780, 870)):
        put(segment(k), (800, y), (0, 1.0, sum(SEG[k][:2]) / 2))
    rv = lambda x, c: View(180 - 24, 8, S, (x, 520), c)
    g.draw(rear_side(), rv(1425, (1.5, -1.1, 13.9)))
    g.draw(rear_centre(), rv(1275, (0, -1.1, 13.9)))
    g.draw(mirror(rear_side()), rv(1125, (-1.5, -1.1, 13.9)))
    for q in (((270, 345), (270, 285)), ((475, 500), (545, 515)), ((400, 725), (700, 790)),
              ((640, 550), (640, 615)), ((960, 550), (960, 615))):
        g.dash([(x * SS, y * SS) for x, y in q], 4, True)
    g.label((60, 180), "COLLAR RING", [(210, 235)])
    g.label((900, 150), "COLLAR PLATE", [(830, 200)])
    g.label((520, 175), "PECTORAL\nPLATE ×2", [(620, 330)])
    g.label((1010, 215), "STERNUM\nHATCH", [(830, 345)])
    g.label((500, 830), "INTAKE\nFRAME ×2", [(618, 725)])
    g.label((478, 585), "UNDER-CHEST\nPANEL", [(732, 590)])
    g.label((940, 800), "ABDOMEN\nSEGMENT ×3", [(872, 690), (865, 780), (858, 870)])
    g.label((1215, 800), "REAR CENTRE\nPLATE", [(1275, 625)])
    g.label((1365, 230), "REAR SIDE\nPLATE ×2", [(1425, 400)])
    g.save("ch01-guide-armour.jpg")


def page_structure():
    g = Page("CHEST STRUCTURE", "CH-01 | CONCEPT REFERENCE")
    v = View(30, 14, 142, (468, 590), (0, 0, 13.3), 24)
    r = View(180 - 22, 10, 88, (1236, 545), (0, 0, 13.3), 24)
    a = structure()
    g.d.rectangle([958 * SS, 160 * SS, 1514 * SS, 936 * SS], outline=NAVY, width=3)
    g.draw(a, v)
    g.draw(a, r)
    X, Y0, Y1, Z0, Z1 = .70, -.55, 1.00, 12.55, 14.75
    for y in (Y0, Y1):
        g.dash([v(p) for p in ((-X, y, Z0), (X, y, Z0), (X, y, Z1), (-X, y, Z1), (-X, y, Z0))], 5)
    for x in (-X, X):
        for z in (Z0, Z1):
            g.dash([v((x, Y0, z)), v((x, Y1, z))], 5)
    p, q = pt(v, 2.45, 0, 14.4), pt(v, -2.45, 0, 14.4)
    g.dim((p[0], 165), (q[0], 165), "4900", p[1], q[1])
    g.label((36, 330 - 90), "SHOULDER\nSOCKET ×2", [pt(v, 2.6, .3, 14.3)])
    g.label((250, 190), "NECK BRIDGE", [pt(v, .3, .48, 15.1)])
    g.label((770, 215), "FRONT\nRAIL", [pt(v, -.15, 1.11, 14.96)])
    g.label((975, 250), "SHOULDER\nCROSSMEMBER", [pt(r, -1.2, -1.10, 14.4)])
    g.label((40, 760), "SIDE\nFRAME ×2", [pt(v, 1.32, 1.1, 13.0)])
    g.label((790, 600), "FRONT\nTIE ×2", [pt(v, -.95, 1.2, 13.3)])
    g.label((800, 730), "COCKPIT\nSPACE", [pt(v, -.70, 1.0, 13.0)])
    g.label((40, 620), "REAR\nSPINE", [pt(v, 1.25, -.86, 12.2)])
    g.label((740, 895), "WAIST\nFLANGE", [pt(v, -.5, .75, 11.36)])
    g.label((1240, 180), "BACKPACK\nHINGE ROOT ×2", [pt(r, .9, -1.32, 14.1), pt(r, -.9, -1.32, 14.1)], anchor="ma")
    g.label((1180, 860), "BACKPACK\nLATCH ROOT ×2", [pt(r, 1.1, -1.28, 11.57), pt(r, -1.1, -1.28, 11.57)], anchor="ma")
    g.label((1400, 850), "CORE\nPORTAL", [pt(r, .4, -.9, 12.0)])
    g.save("ch01-guide-structure.jpg")


def page_vents():
    """Back view, two ways to end the rear vents."""
    g = Page("BACK VENTS", "CH-01 | TWO CHOICES")
    for low, cx, name, note in ((False, 395, "A", "SHORT VENT\n1350"), (True, 1141, "B", "LONG VENT\n2100 SHOWING")):
        v = View(180, 0, 120, (cx, 510))
        g.draw(assembled(low=low), v)
        g.label((cx - 360, 640), note, [pt(v, -1.50, -1.2, 12.70)])
        g.text((cx, 930), name, 44, anchor="ma")
        if low:
            edge = [(1.20, 12.415), *VENT_LOW[1:4], (1.20, 11.85)]
            for m in (1, -1):
                g.dash([v((m * x, -2.1, z)) for x, z in edge], 4)
    g.text((36, 975), "DIMENSIONS IN mm", 18)
    g.save("ch01-vent-options.jpg")


def clean(im, upright):
    """Fill blue leaders from the clean pixels up and down, or sideways in the `upright` columns."""
    px = im.load()
    blue = {(x + a, y + b) for x in range(im.width) for y in range(im.height) if px[x, y][2] - px[x, y][0] > 12
            for a in (-1, 0, 1) for b in (-1, 0, 1) if 0 <= x + a < im.width and 0 <= y + b < im.height}
    fill = {}
    for x, y in blue:
        dx, dy = (1, 0) if any(a <= x <= b for a, b in upright) else (0, 1)
        ends = []
        for k in (-1, 1):
            n = next((n for n in range(1, 40) if (x + k * n * dx, y + k * n * dy) not in blue), 40)
            q = (x + k * n * dx, y + k * n * dy)
            if 0 <= q[0] < im.width and 0 <= q[1] < im.height:
                ends.append((n, px[q]))
        (n, p), (m, q) = min(ends), max(ends)
        same = max(abs(a - b) for a, b in zip(p, q)) < 60       # blend within a surface, keep the edge between two
        fill[x, y] = tuple(round((a * m + b * n) / (n + m)) for a, b in zip(p, q)) if same else p
    for (x, y), c in fill.items():
        px[x, y] = c


def page_side():
    """Turnaround and sheet side views at one scale. Boxes and pixels per metre are measured by hand."""
    M = 110                                             # page pixels per metre
    im = Image.new("RGB", (1240, 800), "white")
    d = ImageDraw.Draw(im)
    for src, crop, ppm, top, back, front, left, name, size, blank in (
            (HERE / "../../visual-design/turnaround/turnaround-v3.jpg", (612, 128, 890, 424), 53.4, 148, 667, 871, 60, "APPROVED PICTURE", "3.8 m", ()),
            (HERE / "ch01-assembled.jpg", (828, 568, 1096, 926), 65.9, 577, 899, 1088, 740, "CHEST SHEET", "2.85 m",
             ((828, 568, 920, 587), (912, 568, 1040, 576), (828, 568, 898, 664), (828, 858, 920, 926)))):   # stray labels
        k = M / ppm
        part = Image.open(src).convert("RGB")
        for b in blank:
            part.paste("white", b)
        part = part.crop(crop)
        if blank:
            clean(part, ((66, 72), (252, 260)))
            px = part.load()
            for y in range(2, 19):                          # the label dot hid the collar's rear corner: mirror the front one
                for x in range(91, 109):
                    px[x, y] = px[303 - x, y]
            ImageDraw.Draw(part).line((40, 289, 70, 289), fill=(40, 36, 32))   # backpack foot, under a leader
        at = (left, round(130 - (top - crop[1]) * k))
        im.paste(part.resize((round(part.width * k), round(part.height * k)), Image.LANCZOS), at)
        x0, x1 = [left + (x - crop[0]) * k for x in (back, front)]
        d.text((x0 + (x1 - x0) / 2, 62), size, fill=BLUE, font=ImageFont.truetype(FONT, 34), anchor="ms")
        d.line([x0, 76, x1, 76], fill=BLUE, width=3)
        for x in (x0, x1):
            d.line([x, 66, x, 300], fill=BLUE, width=2)
        d.text((x0 + (x1 - x0) / 2, 750), name, fill=NAVY, font=ImageFont.truetype(FONT, 30), anchor="ms")
    im.save(HERE / "ch01-side-comparison.jpg", quality=92)


if __name__ == "__main__":
    for name in sys.argv[1:] or ("assembled", "armour", "structure"):
        globals()["page_" + name]()
