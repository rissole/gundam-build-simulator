"""S2 workshop holders. Detail profiles use millimetres in the part's local frame."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from workshop import *
import bmesh


def millimetres(build):
    def model(*args):
        p = Part()
        with p.frame(Matrix.Scale(.001, 4)):
            build(p, *args)
        return p
    model.__name__ = build.__name__
    return model


def rectangle(a, b, cut=0):
    if not cut:
        return [(-a, -b), (a, -b), (a, b), (-a, b)]
    return [(-a+cut, -b), (a-cut, -b), (a, -b+cut), (a, b-cut),
            (a-cut, b), (-a+cut, b), (-a, b-cut), (-a, -b+cut)]


def cap(p, paint, profiles, cx=0, closed=False):
    """Successive horizontal outlines, from the underside around the lip."""
    p.loft([[(x+cx, y, z) for x, z in rectangle(a, b, cut)]
            for y, a, b, cut in profiles], paint, closed=closed)


@millimetres
def stand_foot(p):
    cap(p, "deck", [(0, 160, 160, 0), (15, 154, 154, 0)])
    p.span("deep_slate", (-150, 14, -150), (150, 40, 150), 3)
    # Open sleeve. The four tapered webs bear against its full height.
    cap(p, "slate", [(39, 71, 71, 0), (146, 71, 71, 0),
                     (146, 60.2, 60.2, 0), (39, 60.2, 60.2, 0)], closed=True)
    for i in range(4):
        with p.frame(rot((0, 1, 0), 90*i)):
            p.prism("slate", [(70, 39), (141, 39), (141, 54), (70, 145)], "x", -7, 7)
            stud = (116, 0, 116)
            p.lathe("steel", stud, (0, 1, 0), [(39, 26), (45, 26)], 8, False)
            p.lathe("steel", stud, (0, 1, 0), [(44, 21), (63, 21), (66, 18)], 6, False, pi/6)
            p.lathe("steel", stud, (0, 1, 0), [(65, 11), (73, 11)], 8)


@millimetres
def stand_head(p, stop=False):
    # A short socket flares to the underside of the pan. The inner step of the
    # rim traps the lower edge of the pad, leaving the working face proud.
    cap(p, "slate", [(-70, 66, 66, 10), (-67, 69, 69, 12),
                     (-55, 69, 69, 12), (-41, 105, 105, 15)])
    cap(p, "slate", [(-42, 114, 114, 11), (-36, 120, 120, 15), (-15, 120, 120, 15),
                     (-15, 112, 112, 12), (-29, 112, 112, 12)])
    # Trim only the stop side of the pad.
    dx = 12 if stop else 0
    pad = [(-30, 111-dx, 111, 12), (-7, 111-dx, 111, 12)]
    if not stop:
        pad.append((-2, 109, 109, 11))
    cap(p, "rubber", pad+[(0, 105-dx, 105, 9)], -dx)


def stand_lip():
    p = stand_head(True)
    with p.frame(Matrix.Scale(.001, 4)):
        # The heel folds out over the rim. The triangular webs bear on
        # the return and the top corners are cropped clear of the load.
        p.loft([[(a, y, -z), (b, y, -z), (b, y, z), (a, y, z)]
                for y, a, b, z in [(-20, 101, 119, 103), (-16, 97, 119, 103),
                                   (-9, 97, 119, 103), (-9, 97, 107, 103),
                                   (50, 97, 107, 103), (70, 97, 107, 83)]], "slate")
        p.prism("rubber", [(-98, -16), (98, -16), (98, 43), (80, 61),
                           (-80, 61), (-98, 43)], "x", 86, 98)
        for z in (-67, 67):
            p.prism("slate", [(106, -10), (118, -10), (106, 60)], "z", z-5, z+5)
    return p


@millimetres
def stand_cup(p):
    cap(p, "slate", [(-110, 66, 66, 9), (-95, 66, 66, 9), (-92, 63, 63, 8)])
    # The ball centre is at -50. Leave the bore straight through the swept
    # clearance, with the annular seat at the mouth of the socket.
    p.lathe("slate", (0, 0, 0), (0, 1, 0),
            [(-93, 57), (-75, 54), (-62.5, 46), (-62.5, 32.3), (-81, 32.3)], 16, False)


@millimetres
def stand_tilt(p):
    # Truncate the sphere where it disappears inside the pan.
    r = 33.5
    p.lathe("steel", (0, 0, 0), (0, 1, 0),
            [(r*sin(a*pi/180), r*cos(a*pi/180)) for a in (-80, -56, -32, -8, 16, 45)], 12)
    for angle in (0, 90):
        with p.frame(rot((0, 1, 0), angle)):
            p.prism("slate", [(-94, 26), (-40, 14.5), (40, 14.5), (94, 26),
                              (94, 29), (-94, 29)], "x", -8, 8)
    cap(p, "slate", [(25, 101, 101, 10), (29, 105, 105, 12), (39, 105, 105, 12),
                     (39, 98, 98, 9), (33, 98, 98, 9)])
    cap(p, "rubber", [(32, 97, 97, 10), (46, 97, 97, 10), (50, 93, 93, 9)])


@millimetres
def stand_end(p):
    p.loft([[(x, y-70, z) for z, y in rectangle(a, b)]
            for x, a, b in [(0, 59.5, 95), (14, 59.5, 95), (17, 56.5, 92)]], "slate")
    # Fillet follows both flanges and both sides of the web.
    def weld(x, k):
        side = [(45+k, k), (45+k, -13-k), (7+k, -17-k),
                (7+k, -123+k), (45+k, -127+k), (45+k, -140-k)]
        return [(x, y, z) for z, y in side+[(-z, y) for z, y in reversed(side)]]
    p.loft([weld(16, 5), weld(22, 0)], "slate")
    for z in (-43, 43):
        for y in (-153, 13):
            p.hexa("steel", (17, y, z), (1, 0, 0), 9, 9, embed=1)


@millimetres
def stand_beam(p):
    half = [(43, 0), (45, -2), (45, -11), (12, -14), (7, -19),
            (7, -121), (12, -126), (45, -129), (45, -138), (43, -140)]
    p.prism("slate", half+[(-z, y) for z, y in reversed(half)], "x", 0, 1000)


@millimetres
def stand_post(p):
    # Square bore, clipped outside corners. Merge the two points at each
    # inside corner to make a single open section with square-cut ends.
    outer = rectangle(60, 60, 10)
    inner = [(51 if x > 0 else -51, 51 if z > 0 else -51) for x, z in outer]
    p.loft([[(x, y, z) for x, z in loop] for y, loop in
            [(0, outer), (1000, outer), (1000, inner), (0, inner)]], "slate", closed=True)
    bmesh.ops.remove_doubles(p.bm, verts=list(p.bm.verts), dist=.00001)


STANDS = (stand_foot, stand_head, stand_lip, stand_cup, stand_tilt, stand_end, stand_beam, stand_post)


@millimetres
def rack_arm(p):
    # Inverted channel with short inward returns on both tapered cheeks.
    length = ARM*1000
    def channel(z, depth):
        side = [(17, -3), (20, -6), (20, -depth+3), (17, -depth),
                (11, -depth), (11, -depth+3), (16.5, -depth+3), (16.5, -7)]
        return [(x, y, z) for x, y in side+[(-x, y) for x, y in reversed(side)]]
    p.loft([channel(5, 58), channel(48, 58), channel(length-5, 19)], "slate")
    p.prism("rubber", [(-17.5, -4), (17.5, -4), (17.5, -2), (15.5, 0),
                       (-15.5, 0), (-17.5, -2)], "z", 9, length-13)

    # Bent-up nose folds back over itself under the spring clip.
    p.prism("slate", [(length-13, -7), (length-13, 9), (length-10, 12), (length-3, 12),
                      (length, 9), (length, -14), (length-8, -19),
                      (length-8, -7)], "x", -21.5, 21.5)
    p.prism("steel", [(x, y-31) for x, y in rectangle(22, 29, 4)], "z", 0, 6)
    for y in (-.5, -40):
        p.prism("steel", [(.8, y), (-7, y), (-10, y-3), (-10, y-18),
                          (-6, y-20), (-4, y-12), (.8, y-12)], "x", -5, 5)
    # Cross-pin through the heels of the cheeks.
    p.rod("steel", (-21.8, -31, 25), (21.8, -31, 25), 8, 8, False)


@millimetres
def rack_strip(p):
    back, front = BACK*1000, STRIP*1000
    low, high = LOW*1000, HIGH*1000
    # Recess the fixing lands so the arms seat against the full height of
    # the two inner rails. The bottom slot breaks through the lower end.
    for side in (-1, 1):
        profile = [(6, back+3), (6, front), (11, front), (13, front-3.5),
                   (22, front-3.5), (25, front-6.5), (25, back), (21, back),
                   (21, back+6), (10, back+6), (10, back+3)]
        p.prism("slate", [(side*x, z) for x, z in profile], "y", low, high)
        for y in (low+30, (low+high)/2, high-31):
            p.hexa("steel", (side*17.5, y, front-3.5), (0, 0, 1), 4.4, 3.3, embed=1)
    p.span("deep_slate", (-11, low, back), (11, high, back+4))
    for i, y in enumerate(ARM_SLOTS):
        end = ARM_SLOTS[i+1]*1000-12 if i+1 < len(ARM_SLOTS) else high
        p.span("slate", (-6.5, y*1000+12, back+8), (6.5, end, front))


@millimetres
def clip_arm(p):
    # A shallow draw around the card, and a folded spring that clears the nose.
    p.prism("deep_slate", [(x, y-26) for x, y in rectangle(59, 21, 1.5)], "z", 0, 2)
    p.loft([[(x, y-26, z) for x, y in rectangle(a, b)]
            for z, a, b in [(.6, 61.5, 23), (5, 61.5, 23), (6, 60.5, 22),
                            (6, 57.5, 19.5), (.6, 57.5, 19.5)]], "steel", closed=True)
    p.prism("steel", [(.3, -5), (3, -5), (3, 13), (0, 16.3), (-15, 16.3),
                      (-18, 13.3), (-18, 3), (-15, 3), (-15, 12.6), (.3, 12.6)], "x", -17, 17)


RACK = (rack_arm, rack_strip, clip_arm)


@millimetres
def divider(p, name):
    h, back = DIVIDERS[name]*1000, BACK*1000
    # Punch the windows up to the inside edge of the rear stile. Two facets
    # per corner on the tall blank and finer rounding on the shorter ones.
    count = 2 if h > 1000 else 1
    segments = 2 if count == 2 else 4
    pitch = (h-72)/count
    left, right, r = back+63, 195, 47
    outline = [(left, 6), (275, 6)]
    outline += [(175+100*cos(i*pi/8), h-100+100*sin(i*pi/8)) for i in range(5)]
    outline.append((left, h))
    for j in reversed(range(count)):
        lo, hi = 70+j*pitch, (j+1)*pitch-4
        for k, (z, y) in enumerate([(left+r, hi-r), (right-r, hi-r),
                                    (right-r, lo+r), (left+r, lo+r)]):
            for i in range(segments+1):
                a = pi-(k+i/segments)*pi/2
                outline.append((z+r*cos(a), y+r*sin(a)))
    p.prism("slate", outline, "x", -1.9, 1.9)
    p.span("slate", (-1.9, 6, back), (1.9, h, left))
    # A round-nosed rubber welt over the rolled edge, butted against the foot.
    nose = [(-3.5, 265), (3.5, 265), (3.5, 277.5), (1, 280), (-1, 280), (-3.5, 277.5)]
    p.loft([[(x, 0, z) for x, z in nose],
            [(x, h-100+(280-z), z) for x, z in nose]], "rubber")
    p.span("rubber", (-3.5, 0, back+1), (3.5, 14, 265))


@millimetres
def bar(p, name):
    half = (BARS[name]*PITCH/4-POST)*1000
    p.prism("slate", [(290, -18), (296, -18), (299, -14), (299, 14),
                      (296, 18), (290, 18), (288, 16), (288, -16)], "x", -half+9, half-9)
    p.prism("rubber", [(285, -15), (287, -17), (291, -17), (291, 17),
                       (287, 17), (285, 15)], "x", -half+19, half-19)
    for s in (-1, 1):
        # End ferrule and a four-millimetre strap, folded back into just
        # the near half of the shared post slot.
        p.prism("steel", [(286, -21), (297, -21), (300, -18), (300, 18),
                          (297, 21), (286, 21)], "x", *sorted([s*(half-16), s*half]))
        hook = [(-11, 299.6), (-11, 303), (-8, 305.5), (20.5, 305.5),
                (24.3, 301.7), (24.3, 290), (20.3, 290), (20.3, 300.4), (0, 300.4)]
        p.prism("steel", [(s*(half+x), z) for x, z in hook], "y", -15.5, 15.5)


@millimetres
def saddle(p, name):
    r, y, wide, high, deep = (v*1000 for v in SADDLES[name])
    a, d, low = wide/2, deep/2, y-r*2**.5
    t = 5 if r < 50 else 9
    # Rolled sole and a pressed V, carried by a centre rib under each wing.
    sole = [(d-2, 0), (d, 2), (d, t), (d-2, t+2)]
    p.prism("deep_slate", sole+[(-z, h) for z, h in reversed(sole)], "x", -a, a)
    edge = d-3
    bend = edge-t-2
    wing = [(bend, low+bend-t), (edge-3, high), (edge, high),
            (edge, low+edge-2*t), (2*t+4-low, 4)]
    p.prism("slate", [(0, low-t)]+wing+[(-z, h) for z, h in reversed(wing)], "x", -a+2, a-2)
    for s in (-1, 1):
        # Spread each rib into the sole and taper its outer edge back
        # under the bend. The top follows the underside of the V.
        p.loft([[(-w, y0, s*t), (w, y0, s*t), (w, y1, s*z), (-w, y1, s*z)]
                for w, y0, y1, z in [(.48*a, t, t, edge), (.26*a, t+4, t+4, edge-1),
                                     (.26*a, low, low+edge-2*t-4, edge-5)]], "slate")
        # The working face is tangent at z = +/-r/sqrt(2). Both ends of
        # each rubber strip break away below that plane.
        inner = .32*r
        pad = [(inner, low+inner-2), (inner+2, low+inner+2), (bend-2, low+bend-2),
               (bend, low+bend-2), (bend, low+bend-t-1), (inner, low+inner-t-1)]
        p.prism("rubber", [(s*z, h) for z, h in pad], "x", -a+1, a-1)


S2 = {**{f.__name__: f for f in STANDS+RACK},
      **{n: (lambda n=n: divider(n)) for n in DIVIDERS},
      **{n: (lambda n=n: bar(n)) for n in BARS},
      **{n: (lambda n=n: saddle(n)) for n in SADDLES}}

sys.exit(not finish("S2", S2))
