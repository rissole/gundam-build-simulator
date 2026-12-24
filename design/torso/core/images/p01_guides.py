#!/usr/bin/env python3
"""True-proportion guide pages for the two power core sheets (Pillow only, no Blender).

    python3 design/torso/core/images/p01_guides.py [power_core|heart ...]

The shapes come from ../core_pictures.py and ../core_checks.py. This file adds only what those leave
plain: the heart's cage, dished back and pins, the light slots in the rear ring, the panels' ribs and
where the glow falls. Guides fix size, place and count, never surface detail.
World metres as core_checks.py: x towards the player, y up, z towards the rear ring.
"""
import math
import sys
from array import array
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.dont_write_bytecode = True
import core_checks as K  # noqa: E402
import core_pictures as C  # noqa: E402

SS, W, H = 2, 1536, 1024
C.SHELL, C.METAL, C.COPPER, C.LEAD, C.RIG = "#d6cdc2", "#6c6c6c", "#b9743f", "#303236", "#56585b"
OCHRE, GLOW, DIM, HOLE, BOLT = "#d4861d", "#ffb23c", "#c4772a", "#1c1c1e", "#3a3a3c"
BLUE, NAVY, PALE, SKY, ROOM = (20, 105, 235), (18, 18, 92), (226, 221, 212), (120, 170, 245), (44, 45, 48)
FONT = "/System/Library/Fonts/Supplemental/DIN Alternate Bold.ttf"
AX, AY = K.AX, K.AY
rad = math.radians


def rgb(c):
    return [int(c[i:i + 2], 16) for i in (1, 3, 5)]


class Cam(C.View):
    """core_pictures' camera with perspective, true hidden surfaces and the heart's own light."""

    def __init__(s, at, scale, target, az, el, dist=7, room=False, arc=5, step=.1):
        super().__init__(at[0] * SS, at[1] * SS, scale * SS, target, az, el, arc, step)
        s.D, s.room, s.lamp, s.lines, s.key = dist, room, None, [], .75 if room else .45

    def q(s, q):
        d = [q[i] - s.at[i] for i in range(3)]
        w = 1 / (s.D - sum(a * b for a, b in zip(d, s.f)))
        k = s.k * s.D * w
        return s.cx + k * sum(a * b for a, b in zip(d, s.r)), s.cy - k * sum(a * b for a, b in zip(d, s.u)), w

    def at_page(s, x, y, z):
        """Page point of a place given from the core's axis: x, y from the axis, z in the world."""
        return [v / SS for v in s.q((AX + x, AY + y, z))[:2]]

    def face(s, pts, colour, glow=False):
        a, b, c = pts[0], pts[1], pts[2]
        u, v = [b[i] - a[i] for i in range(3)], [c[i] - a[i] for i in range(3)]
        n = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])
        m = math.sqrt(sum(k * k for k in n)) or 1
        n = [k / m for k in n]
        eye = [s.at[i] + s.f[i] * s.D - a[i] for i in range(3)]
        if sum(p * q for p, q in zip(n, eye)) <= 0:
            return
        sun = max(0, sum(n[i] * (s.key * s.f[i] + .62 * (i == 1) + .35 * s.r[i]) for i in range(3)))
        if glow:                                           # hottest where the glass faces you
            t = max(0, sum(p * q for p, q in zip(n, s.f))) ** 2
            col = tuple(int(c * (.80 + .20 * t)) for c in rgb(colour))
        else:
            k = .22 + .52 * sun if s.room else .55 + .48 * sun
            warm = s.warm([sum(p[i] for p in pts) / len(pts) for i in range(3)], n) if s.lamp else 0
            col = tuple(min(255, int(c * (k + warm * t))) for c, t in zip(rgb(colour), (1.35, .84, .40)))
        s.items.append((pts, col))

    def warm(s, c, n):
        """Light from the cell, stopped by the coils."""
        z0, z1, coils = s.lamp
        total = 0
        for i in range(7):
            v = (AX - c[0], AY - c[1], z0 + (z1 - z0) * (i + .5) / 7 - c[2])
            d = math.sqrt(sum(k * k for k in v))
            cos = sum(p * q for p, q in zip(n, v)) / d
            if cos <= 0:
                continue
            for j in range(1, 11):
                x, y, z = (c[m] + v[m] * j / 11 for m in range(3))
                if .19 < math.hypot(x - AX, y - AY) < .30 and any(abs(z - o) < .06 for o in coils):
                    break
            else:
                total += cos / (d * d + .02)
        return min(.95, .015 * total)

    def edge(s, pts, w=1.1, colour=None):
        s.lines += zip(pts, pts[1:])

    def rod(s, a, b, r, colour, n=10):
        """A round bar from a to b."""
        d = [q - p for p, q in zip(a, b)]
        m = math.sqrt(sum(k * k for k in d))
        d = [k / m for k in d]
        h = (0, 1, 0) if abs(d[1]) < .9 else (1, 0, 0)
        e = (d[1] * h[2] - d[2] * h[1], d[2] * h[0] - d[0] * h[2], d[0] * h[1] - d[1] * h[0])
        m = math.sqrt(sum(k * k for k in e))
        e = [k / m for k in e]
        g = (d[1] * e[2] - d[2] * e[1], d[2] * e[0] - d[0] * e[2], d[0] * e[1] - d[1] * e[0])
        P = [[tuple(o[i] + r * (math.cos(t) * e[i] + math.sin(t) * g[i]) for i in range(3)) for t in (2 * math.pi * k / n for k in range(n + 1))] for o in (a, b)]
        for i in range(n):
            s.face([P[0][i], P[0][i + 1], P[1][i + 1], P[1][i]], colour)
        s.face(P[1][:-1], colour)
        s.face(P[0][:-1][::-1], colour)
        s.edge(P[0])
        s.edge(P[1])

    def cube(s, c, h, colour, roll=0):
        s.box(c, h, colour, roll)
        co, si = math.cos(roll), math.sin(roll)
        w = lambda x, y, z: (c[0] + co * x * h[0] - si * y * h[1], c[1] + si * x * h[0] + co * y * h[1], c[2] + z * h[2])
        for i in (-1, 1):
            for j in (-1, 1):
                for e in ([(t, i, j) for t in (-1, 1)], [(i, t, j) for t in (-1, 1)], [(i, j, t) for t in (-1, 1)]):
                    s.edge([w(*p) for p in e])


# --- parts the proposal leaves plain ---------------------------------------------------------
def panel(v, k, d=(0, 0, 0)):
    """k: 0 near panel, 1 lid, 2 far panel. One part, three places."""
    a0 = K.SEAM_LOW + k * K.PANEL
    C.panel(v, a0, a0 + K.PANEL, d)
    m = a0 + K.PANEL / 2
    for z in K.COILS:
        v.ring(K.LIP, K.RI, z - .03, z + .03, C.SHELL, m - 30, m + 30, d)


def bottom(v, d=(0, 0, 0)):
    """The proposal's shell, with its nose rim (core_checks.py has it) and walls either side of each coil slot."""
    C.bottom(v, d)
    v.ring(K.LIP, K.RI, K.Z0, K.Z0 + .03, C.SHELL, 270 - K.BOTTOM, 270 + K.BOTTOM, d)
    for z in K.COILS:
        for a, b in ((-.085, -.062), (.062, .085)):
            v.ring(.255, K.RI, z + a, z + b, C.SHELL, 232, 308, d)


def quarters(v, d=(0, 0, 0), apart=0, light=None):
    """Rear ring: four equal quarters, a notch at each diagonal, two light slots and one big bolt in each."""
    S0, S1 = .225, .275
    for a in (0, 90, 180, 270):
        o = (d[0] + apart * math.cos(rad(a)), d[1] + apart * math.sin(rad(a)), d[2])
        arc = lambda r, b0, b1, z: [(AX + o[0] + r * math.cos(rad(b0 + (b1 - b0) * i / 24)), AY + o[1] + r * math.sin(rad(b0 + (b1 - b0) * i / 24)), z + o[2]) for i in range(25)]
        v.ring(K.BORE, S0, K.Z1, K.Z2, C.METAL, a - 45, a + 45, o, lines=False)
        v.ring(S1, .42, K.Z1, K.Z2, C.METAL, a - 45, a + 45, o, lines=False)
        for b0, b1 in ((-45, -41), (-19, 19), (41, 45)):
            v.ring(S0, S1, K.Z1, K.Z2, C.METAL, a + b0, a + b1, o, lines=False)
        v.ring(.42, K.RF, K.Z1, K.Z2, C.METAL, a - 38, a + 38, o)
        for z in (K.Z1, K.Z2):
            v.edge(arc(K.BORE, a - 45, a + 45, z))
            v.edge(arc(.42, a - 45, a - 38, z))
            v.edge(arc(.42, a + 38, a + 45, z))
            for e in (-45, 45):
                v.edge([arc(r, a + e, a + e, z)[0] for r in (K.BORE, .42)])
            for b0, b1 in ((-41, -19), (19, 41)):
                p = arc(S0, a + b0, a + b1, z)
                v.edge(p + arc(S1, a + b0, a + b1, z)[::-1] + p[:1])
        for r in (K.BORE, .42):
            for e in (-45, 45):
                v.edge([arc(r, a + e, a + e, z)[0] for z in (K.Z1, K.Z2)])
        x, y = o[0] + .445 * math.cos(rad(a)), o[1] + .445 * math.sin(rad(a))
        v.rod((AX + x, AY + y, K.Z2 + o[2]), (AX + x, AY + y, K.Z2 + .02 + o[2]), .024, BOLT, 6)
    if light:
        v.ring(.20, .30, K.Z1 + .03, K.Z1 + .05, light, d=d, glow=True, lines=False)


def heart(v, back=K.HEART_IN, d=(0, 0, 0), apart=0, pins="out", turn=30, glow=GLOW):
    """Contact end, caged cell, lock end. The cage is flush with the ends; the cell sits inside it."""
    z = back - K.HEART[1]
    R, cell = K.HEART[0], .148
    f, e = (d[0], d[1], d[2] - apart), (d[0], d[1], d[2] + apart)
    v.ring(0, R, z, z + .22, C.METAL, d=f)
    v.ring(0, cell, z + .22, z + 1.02, glow, d=d, glow=True, lines=False)
    for a, b in ((.22, .26), (.60, .64), (.98, 1.02)):
        v.ring(cell, R, z + a, z + b, C.METAL, d=d)
    for a in range(0, 360, 60):
        v.ring(cell, R, z + .24, z + 1.0, C.METAL, a + turn - 6, a + turn + 6, d)
    v.ring(0, .15, z + 1.02, back - .07, C.METAL, d=e, lines=False)
    v.ring(.15, R, z + 1.02, back, C.METAL, d=e)
    v.ring(0, .03, back - .07, back - .03, BOLT, d=e)
    for a in range(0, 360, 60):
        t = rad(a + turn)
        p = lambda r, h: (AX + e[0] + r * math.cos(t), AY + e[1] + r * math.sin(t), back + h + e[2])
        if pins == "out":
            v.rod(p(.135, -.005), p(.275, .040), .023, OCHRE)
            v.rod(p(.275, .040), p(.40, .080), .015, OCHRE)
        else:
            v.rod(p(.148, -.035), p(.052, -.035), .023, OCHRE)


def rearpad(v, d=(0, 0, 0)):
    v.cube((AX + d[0], AY + .255 + d[1], K.Z2 + .01 + d[2]), (.08, .105, .01), OCHRE)
    for x in (-.05, .05):
        v.rod((AX + d[0] + x, AY + .335 + d[1], K.Z2 + .02 + d[2]), (AX + d[0] + x, AY + .335 + d[1], K.Z2 + .024 + d[2]), .013, BOLT, 6)


def pads(v, d=(0, 0, 0)):
    for a in (K.SEAM_TOP, 180 - K.SEAM_TOP):
        v.ring(K.R, K.PAD_R, 12.75, 12.95, OCHRE, a - 7.5, a + 7.5, d)


def nose_cover(v, d=(0, 0, 0)):
    v.ring(0, K.LIP, K.Z0, K.Z0 + .03, C.SHELL, 30, 150, d)


def closed(v, light=DIM):
    bottom(v)
    nose_cover(v)
    for k in range(3):
        panel(v, k)
    quarters(v, light=light)
    heart(v, pins="in", turn=0)                             # a quarter turn on from 30
    pads(v)
    rearpad(v)


# --- page ------------------------------------------------------------------------------------
class Page:
    def __init__(self, title, sub):
        self.im = Image.new("RGB", (W * SS, H * SS), "white")
        self.d = ImageDraw.Draw(self.im)
        self.d.rectangle([14 * SS, 12 * SS, (W - 14) * SS, (H - 12) * SS], outline=NAVY, width=3)
        self.text((36, 18), title, 58)
        self.text((36, 78), sub, 26)
        self.w = array("f", [0]) * (W * SS * H * SS)

    def font(self, size):
        return ImageFont.truetype(FONT, size * SS)

    def text(self, at, s, size=22, fill=NAVY, anchor="la"):
        self.d.multiline_text((at[0] * SS, at[1] * SS), s, fill=fill, font=self.font(size), anchor=anchor, spacing=2 * SS)

    def room(self, box):
        self.d.rectangle([k * SS for k in box], fill=ROOM, outline=NAVY, width=3)

    def draw(self, v, clip=(15, 13, W - 15, H - 13)):
        """Hidden surfaces by 1/distance, one buffer per page."""
        px, wb, wide = self.im.load(), self.w, W * SS
        cx0, cy0, cx1, cy1 = [int(k * SS) for k in clip]
        for pts, col in v.items:
            q = [v.q(p) for p in pts]
            for i in range(1, len(q) - 1):
                a, b, c = q[0], q[i], q[i + 1]
                den = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
                if abs(den) < 1e-6:
                    continue
                gx = ((b[1] - c[1]) * (a[2] - c[2]) + (c[1] - a[1]) * (b[2] - c[2])) / den
                gy = ((c[0] - b[0]) * (a[2] - c[2]) + (a[0] - c[0]) * (b[2] - c[2])) / den
                for y in range(max(cy0, math.ceil(min(a[1], b[1], c[1]) - .02)), min(cy1, math.floor(max(a[1], b[1], c[1]) + .02)) + 1):
                    xs = []
                    for p, r in ((a, b), (b, c), (c, a)):
                        if p[1] != r[1] and min(p[1], r[1]) - .02 <= y <= max(p[1], r[1]) + .02:
                            xs.append(p[0] + (r[0] - p[0]) * (y - p[1]) / (r[1] - p[1]))
                    if len(xs) < 2:
                        continue
                    lo, hi = max(cx0, math.ceil(min(xs) - .02)), min(cx1, math.floor(max(xs) + .02))
                    w, row = c[2] + gx * (lo - c[0]) + gy * (y - c[1]), y * wide
                    for x in range(lo, hi + 1):
                        if w > wb[row + x]:
                            wb[row + x] = w
                            px[x, y] = col
                        w += gx
        ink = (12, 12, 14) if v.room else (34, 34, 38)
        for a, b in v.lines:
            a, b = v.q(a), v.q(b)
            n = int(max(abs(a[0] - b[0]), abs(a[1] - b[1]))) + 1
            for i in range(n + 1):
                x, y, w = (a[j] + (b[j] - a[j]) * i / n for j in range(3))
                for X, Y in ((int(x), int(y)), (int(x) + 1, int(y)), (int(x), int(y) + 1)):
                    if cx0 <= X <= cx1 and cy0 <= Y <= cy1 and w * (1 + .010 * w) > wb[Y * wide + X]:
                        px[X, Y] = ink

    def label(self, at, s, targets, anchor="la", size=22, fill=NAVY, line=BLUE):
        self.text(at, s, size, fill, anchor)
        x0, y0, x1, y1 = [k / SS for k in self.d.multiline_textbbox((at[0] * SS, at[1] * SS), s, anchor=anchor, font=self.font(size))]
        for t in targets:
            sx = x1 + 6 if t[0] > x1 else x0 - 6 if t[0] < x0 else (x0 + x1) / 2
            sy = (y0 + y1) / 2 if t[0] > x1 or t[0] < x0 else (y1 + 5 if t[1] > y1 else y0 - 5)
            self.d.line([sx * SS, sy * SS, t[0] * SS, t[1] * SS], fill=line, width=4)
            self.d.ellipse([(t[0] - 4) * SS, (t[1] - 4) * SS, (t[0] + 4) * SS, (t[1] + 4) * SS], fill=line)

    def dim(self, a, b, s, off, side=1):
        """Dimension between page points a and b, moved off by `off`, with the number beside it."""
        m = math.dist(a, b)
        t = [(b[i] - a[i]) / m for i in (0, 1)]
        p, q = [(e[0] + off[0], e[1] + off[1]) for e in (a, b)]
        for e, f in ((a, p), (b, q)):
            self.d.line([k * SS for k in (e[0] + off[0] * .15, e[1] + off[1] * .15, e[0] + off[0] * 1.15, e[1] + off[1] * 1.15)], fill=BLUE, width=3)
        self.d.line([k * SS for k in (*p, *q)], fill=BLUE, width=3)
        for e, g in ((p, 1), (q, -1)):
            self.d.polygon([(k[0] * SS, k[1] * SS) for k in (e, (e[0] + g * 11 * t[0] - 4.5 * t[1], e[1] + g * 11 * t[1] + 4.5 * t[0]), (e[0] + g * 11 * t[0] + 4.5 * t[1], e[1] + g * 11 * t[1] - 4.5 * t[0]))], fill=BLUE)
        n = math.hypot(*off)
        self.text(((p[0] + q[0]) / 2 + off[0] / n * 20 * side, (p[1] + q[1]) / 2 + off[1] / n * 16 * side), s, 22, BLUE, "mm")

    def save(self, name):
        self.im.resize((W, H), Image.LANCZOS).save(HERE / name, quality=92)


def dock(v):
    """The chest round the docked core: an opening, and in it the dark block that carries the ring."""
    z0, z1, r = K.Z2 - .12, K.Z2, .482
    P = lambda x, y, z: (AX + x, AY + y, z)
    def out(a):
        c, t = math.cos(rad(a)), math.sin(rad(a))
        k = min(.56 / abs(c) if abs(c) > 1e-6 else 9, (.50 if t > 0 else .52) / abs(t) if abs(t) > 1e-6 else 9)
        return c * k, t * k
    v.ring(.425, r, K.Z1 - .08, K.Z1, C.RIG)               # the receiving ring, seen through the notches
    A = sorted({*range(0, 361, 5), *(math.degrees(math.atan2(y, x)) % 360 for x in (-.56, .56) for y in (-.52, .50))})
    for a, b in zip(A, A[1:]):
        i, j = [(r * math.cos(rad(k)), r * math.sin(rad(k))) for k in (a, b)]
        o, p = out(a), out(b)
        v.face([P(*i, z1), P(*o, z1), P(*p, z1), P(*j, z1)], "#3f4144")
        v.face([P(*j, z0), P(*i, z0), P(*i, z1), P(*j, z1)], C.RIG)
        v.edge([P(*i, z1), P(*j, z1)])
        v.edge([P(*o, z1), P(*p, z1)])
    for x0, x1, y0, y1 in ((-1.4, -.72, -1.6, 1.6), (.72, 1.4, -1.6, 1.6), (-.72, .72, .60, 1.6), (-.72, .72, -1.6, -.55)):
        v.cube(P((x0 + x1) / 2, (y0 + y1) / 2, z1 - .08), ((x1 - x0) / 2, (y1 - y0) / 2, .10), C.METAL)
    v.face([P(-.72, -.55, z0 - .2), P(.72, -.55, z0 - .2), P(.72, .60, z0 - .2), P(-.72, .60, z0 - .2)], HOLE)


def page_power_core():
    g = Page("POWER CORE", "CONCEPT REFERENCE")
    v = Cam((716, 556), 212, (AX, AY, 13.3), 38, 22, 14)
    bottom(v, (0, -.50, 0))
    panel(v, 2, (-1.15, .34, 0))
    panel(v, 1, (0, 1.14, 0))
    panel(v, 0, (.98, -.90, 0))
    for z in K.COILS:
        C.coil(v, z, (0, .26, 0))
    C.leads(v, (.22, .60, 0))
    quarters(v, (0, -.05, .50), .09)
    heart(v, 15.88, (0, -.05, .50), .14)
    pads(v, (0, 1.31, 0))
    rearpad(v, (0, .72, 1.02))
    nose_cover(v, (.05, .05, -.46))
    g.draw(v)
    p = v.at_page
    g.label((590, 232), "LID", [p(-.05, 1.14 + .42, 13.5)], "rs")
    g.label((905, 150), "FRONT PAD ×2", [p(.31, 1.31 + .33, 12.85), p(-.31, 1.31 + .335, 12.82)])
    g.label((250, 330), "FAR PANEL", [p(-1.15 - .33, .34 + .22, 13.85)], "rs")
    g.label((205, 440), "REAR PAD", [p(-.04, .72 + .28, K.Z2 + 1.04)], "rs")
    g.label((960, 335), "LEADS ×4", [p(.22 + .24, .60 + .25, 12.60)])
    g.label((985, 415), "NOSE COVER", [p(.05 + .08, .05 + .20, 11.98)])
    g.label((925, 520), "COILS ×4", [p(.29, .26 - .06, 12.90)])
    g.label((985, 620), "BOTTOM\nSHELL", [p(.10, -.50 - .20, 12.47)])
    g.label((1010, 940), "NEAR PANEL", [p(.98 + .42, -.90, 12.75)])
    g.label((470, 880), "RING QUARTER ×4", [p(.02, -.05 - .09 - .37, K.Z2 + .50)], "ma")
    g.label((225, 560), "HEART", [p(.05, -.05 + .12, 15.55)], "rs")
    g.label((150, 930), "LOCK RING", [p(.14, -.05 - .10, 16.35)], "la")
    for y, az, name in ((352, -40, "FRONT"), (742, 48, "REAR")):
        c = Cam((1298, y), 160, (AX, AY, 13.25), az, 17, 8)
        closed(c)
        g.draw(c)
        p = c.at_page
        g.text((1298, y + 176), name, 22, anchor="ma")
        if az < 0:
            g.dim(p(.32, -.32, K.Z1), p(.32, -.32, K.Z0), "1600", (-9, 34))
            g.dim(p(0, .42, K.Z0), p(0, -.42, K.Z0), "Ø840", (50, 0), 1.6)
        else:
            g.dim(p(0, .47, K.Z2), p(0, -.47, K.Z2), "Ø940", (-52, 0), 1.75)
    g.save("guide-power-core.jpg")


def page_heart():
    g = Page("HEART", "POWER CORE | CONCEPT REFERENCE")
    big, small = (36, 126, 1076, 940), (1100, 126, 1500, 940)
    g.room(big)
    g.room(small)
    say = lambda at, s, to, anchor="la": g.label(at, s, to, anchor, 24, PALE, SKY)
    back = 14.62                                           # as in core-build.svg: over half of it past the ring
    v = Cam((612, 575), 412, (AX, AY - .08, 13.46), 27, 11, 5.5, True, 4, .04)
    v.lamp = (back - 1.08, back - .28, K.COILS)
    for i, c, h, a in K.rig("aside"):
        if "insert_core" in i:
            v.cube(c, h, HOLE if "pad" in i else C.RIG, a)
    bottom(v)
    panel(v, 2)
    quarters(v)
    for z in K.COILS:
        C.coil(v, z)
    C.leads(v)
    nose_cover(v)
    heart(v, back)
    g.draw(v, (38, 128, 1074, 938))
    p = v.at_page
    say((56, 190), "PINS ×6", [p(.36 * math.cos(rad(150)), .36 * math.sin(rad(150)), back + .07)])
    say((300, 190), "HEART", [p(.146, .03, 14.25)])
    say((690, 190), "COILS ×4", [p(.06, .29, 13.22)])
    g.text((556, 954), "HALF IN", 24, anchor="ma")
    r = Cam((1300, 520), 350, (AX, AY, K.Z2), 76, 11, 5, True, 4, .05)
    r.key = .95
    dock(r)
    closed(r)
    g.draw(r, (1102, 128, 1498, 938))
    p = r.at_page
    say((1130, 190), "REAR RING", [p(-.30, .24, K.Z2)])
    say((1470, 190), "BOLTS ×4", [p(0, .445, K.Z2 + .02)], "ra")
    say((1170, 850), "HEART", [p(-.075, -.148, K.Z2 - .04)], "ma")
    g.text((1300, 954), "DOCKED", 24, anchor="ma")
    g.save("guide-heart.jpg")


if __name__ == "__main__":
    for name in sys.argv[1:] or ("power_core", "heart"):
        globals()["page_" + name]()
