"""Welded chest members. Dimensions and station coordinates below are robot mm."""
import sys
sys.path.insert(0, 'models/chest/src')
from chest import *
from curved import *


r = Run('chest_beams')
r.relieve(111, 202, 221, 231, 251)
r.plain(111, 'the inside of a rolled box section', '-X +X')
r.plain(251, 'the floor of the notch is where the next frame is bolted on', '+Y')


def blank(u, U, v, V, corners):
    return clipped([(u, v), (U, v), (U, V), (u, V)], corners)


def eased(line, radius):
    """Small tangent radii at the ends of the long diagonal flats."""
    out = []
    for i, (x, y) in enumerate(line):
        def ray(p):
            d = math.hypot(p[0]-x, p[1]-y)
            return (p[0]-x)/d, (p[1]-y)/d, d
        a, b, left = ray(line[i-1])
        c, d, right = ray(line[(i+1) % len(line)])
        angle = math.acos(max(-1, min(1, -a*c-b*d)))
        run = min(radius*math.tan(angle/2), .34*min(left, right))
        rad = run/math.tan(angle/2)
        cx, cy = x+a*run+b*rad, y+b*run-a*rad
        start = math.atan2(a, -b)
        n = math.ceil(angle/math.radians(16))
        for j in range(n+1):
            t = start+angle*j/n
            out.append((cx+rad*math.cos(t), cy+rad*math.sin(t)))
    return out


def point(axis, w, u, v):
    xyz = [u, v]
    xyz.insert('xyz'.index(axis), w)
    return tuple(a/1000 for a in xyz)


def die(o, axis, face, depth, line, slope=None, radius=0):
    """A closed, drafted die. Signed depth runs from the mouth to the floor
    (or the crown of a weld). Continue the draft 2 mm through the stock face.
    """
    line = turned(line)
    if radius:
        line = eased(line, radius)
    n = len(line)
    if slope is None:
        slope = abs(depth)/2
    # Offset along both incident normals, keeping the same vertex correspondence
    # on both loops even through the short arcs of a milled corner.
    normals = []
    for i, (u, v) in enumerate(line):
        x, y = line[i-1]
        length = math.hypot(u-x, v-y)
        normals.append(((y-v)/length, (u-x)/length))
    def section(h):
        ring = []
        for i, (u, v) in enumerate(line):
            a, b = normals[i]
            c, d = normals[(i+1) % n]
            k = slope*h/abs(depth)/(1+a*c+b*d)
            w = face + (h if depth > 0 else -h)
            ring.append(point(axis, w, u+(a+c)*k, v+(b+d)*k))
        return ring
    lo, hi = section(-2), section(abs(depth))
    # XZ is left-handed about Y. The last cap must face away from the plate.
    if (depth < 0) != (axis == 'y'):
        lo, hi = hi, lo
    faces = [lo[::-1], hi]
    faces += [[lo[i-1], lo[i], hi[i], hi[i-1]] for i in range(n)]
    return build(('faces', faces), r.parts[o.name].at)


def pocket(o, axis, face, depth, u, U, v, V, corners, **kw):
    return die(o, axis, face, depth, blank(u, U, v, V, corners), **kw)


def fillet(o, axis, start, stop, u, v, du, dv):
    """9 x 9 inside weld. The triangular section overlaps each plate by 3.
    Its diagonal runs down into the root at both ends, clear of the bolts.
    """
    pts = []
    for w, width in [(start-3, -3), (start+9, 9), (stop-9, 9), (stop+3, -3)]:
        for a, b in [(-3, -3), (width+3, -3), (-3, width+3)]:
            pts.append(point(axis, w, u+du*a, v+dv*b))
    return build(('hull', pts), r.parts[o.name].at)


def ends(o, bottom, top):
    r.paint(o, 'K.Steel', lambda p, n: abs(n.z) > .9999 and
            min(abs(1000*p.z-bottom), abs(1000*p.z-top)) < .05)


def beam_channel(o):
    r.body(o)
    # Outside of the main web. Leave full depth above each diaphragm,
    # and a land for the magnet at 1240 on either side.
    def span(s, a, b):
        return (a, b) if s > 0 else (-b, -a)

    tools = []
    for s in (-1, 1):
        for a, b, near, far in [(50, 560, 60, 44), (640, 840, 42, 42),
                                (920, 1190, 42, 58), (1290, 1400, 36, 25)]:
            outline = blank(a, b, 14240, 14560, [near, far, far, near])
            tools.append(die(o, 'y', -650, -10, [(s*x, z) for x, z in outline]))
    r.cut(o, *tools)
    broken(o, .004)
    r.holes(o)

    # Broad feet line up with the internal webs. The crests fall away at
    # both flanges (8 rise in 12 run), with a steeper weld down either side.
    ribs = []
    for x in (-880, -600, 0, 600, 880):
        pts = []
        for h in (-2, 8):
            for a in (-1, 1):
                for b in (-1, 1):
                    pts.append(point('y', -650+h, x+a*(15-.75*h), 14400+b*(195-1.5*h)))
        ribs.append(build(('hull', pts), r.parts[o.name].at))
    r.join(o, *ribs)

    # All remaining rims stay sharp. Split the inside at the web seats,
    # the outside at the clip seats. The centre slot leaves only 10 above
    # the inside of the roof, so the narrow central field stops at -765.
    tools = [pocket(o, 'z', 14590, 6, -440, 440, -765, -700, 22),
             pocket(o, 'z', 14180, 8, -230, 230, -805, -710, 35),
             pocket(o, 'z', 14210, -7, -230, 230, -805, -710, 35)]
    for s in (-1, 1):
        for a, b, k in [(60, 570, 56), (630, 850, 40), (910, 1360, 52)]:
            tools.append(pocket(o, 'y', -680, 7, *span(s, a, b), 14245, 14555, k))
        tools.append(pocket(o, 'z', 14620, -10, *span(s, 530, 1060), -1000, -690, 60))
        for a, b, k in [(472, 572, 32), (630, 850, 40), (910, 1080, 48)]:
            tools.append(pocket(o, 'z', 14590, 7, *span(s, a, b), -1020, -715, k))
        for a, b, k in [(290, 565, 44), (640, 815, 42), (900, 1215, 55), (1290, 1395, 32)]:
            edge = -830 if a == 290 else -690
            tools.append(pocket(o, 'z', 14180, 10, *span(s, a, b), -1015, edge, k))
        for a, b, k in [(290, 570, 44), (630, 850, 40), (910, 1360, 52)]:
            tools.append(pocket(o, 'z', 14210, -7, *span(s, a, b), -1020, -715, k))
    r.cut(o, *tools)
    # Two more unbroken octagonal steps cost 2 x 2 loops x 8 verts x 2 tris.
    if triangles(o.data) + 64 <= int(.95*3612):
        r.cut(o, *(pocket(o, 'z', 14610, -5, *span(s, 572, 1018), -960, -730, 56)
                   for s in (-1, 1)))


def header_half(o):
    r.body(o)
    r.join(o, fillet(o, 'x', 262, 1215, -1075, 12730, 1, 1),
           fillet(o, 'x', 262, 1215, -845, 12730, -1, 1))
    tools = []
    for outside, inside, sign in [(-1100, -1075, 1), (-820, -845, -1)]:
        # The full-height socket ring, rail bolts and rib screws divide
        # the wall. Both halves need the same clearance on both cheeks.
        for a, b, corners in [(445, 745, [56, 35, 35, 56]), (1015, 1145, [32, 43, 43, 32])]:
            tools.append(pocket(o, 'y', outside, 8*sign, a, b, 12735, 12895, corners))
            tools.append(pocket(o, 'y', inside, -7*sign, a, b, 12765, 12900, corners))
        tools.append(pocket(o, 'y', outside, 5*sign, 40, 250, 12722, 12800, 25))
        tools.append(pocket(o, 'y', outside, 5*sign, 850, 910, 12735, 12895, 18))
    for a, b, k in [(40, 240, 40), (290, 740, 55), (790, 1062, 45)]:
        tools.append(pocket(o, 'z', 12700, 10, a, b, -1060, -860, k))
    tools += [pocket(o, 'z', 12730, -5, 45, 240, -1040, -880, 38),
              pocket(o, 'z', 12730, -8, 290, 740, -1050, -870, 48),
              pocket(o, 'z', 12730, -8, 790, 1075, -1050, -870, 42),
              pocket(o, 'x', 1320, -8, -1060, -860, 12738, 12892, [30, 30, 46, 46]),
              pocket(o, 'x', 1295, 7, -1045, -875, 12765, 12895, 34)]
    r.cut(o, *tools)
    # The broadest underside bay has a second draw. 30 - 10 - 5 - 8 = 7.
    r.cut(o, pocket(o, 'z', 12710, 5, 338, 692, -1027, -893, 40))
    broken(o, .004)
    r.holes(o)


def front_rib_post(o):
    r.body(o)
    # The two cheek plates spread the pin load without standing proud
    # of either end of the through pin.
    r.join(o, *(pocket(o, 'x', x, h, 912, 1088, 13728, 13845, [18, 18, 38, 38], radius=14)
                for x, h in [(1410, -8), (1670, 8)]))
    taper = [(1475, 13880), (1605, 13880), (1637, 13925), (1610, 14660),
             (1595, 14685), (1485, 14685), (1470, 14660), (1443, 13925)]
    tools = [die(o, 'y', 890, 12, taper, radius=21),
             pocket(o, 'y', 1110, -10, 1445, 1635, 13895, 14248, 28, radius=20),
             pocket(o, 'y', 1110, -10, 1465, 1615, 14352, 14685,
                    [30, 52, 30, 30], radius=20)]
    for x, depth, top in [(1410, 12, 14610), (1670, -12, 14690)]:
        tools.append(pocket(o, 'x', x, depth, 935, 1065, 13885, 14270,
                            [48, 48, 28, 28], radius=18))
        tools.append(pocket(o, 'x', x, depth, 935, 1065, 14320, top,
                            [28, 28, 44, 44], radius=18))
    r.cut(o, *tools)
    # Carry the upper diagonals farther down on the second draw. A uniform
    # inset here would leave almost no straight between the two corner radii.
    inner = [(1490, 13912), (1590, 13912), (1607, 13942), (1582, 14625),
             (1564, 14653), (1516, 14653), (1498, 14625), (1473, 13942)]
    r.cut(o, die(o, 'y', 902, 7, inner, radius=14))
    # The crane's magnet stands on the plate across the tube, inside its weld.
    r.join(o, *(fillet(o, 'x', 1440, 1640, y, 14585, s, 1) for y, s in [(920, 1), (1080, -1)]),
           *(fillet(o, 'y', 920, 1080, x, 14585, s, 1) for x, s in [(1440, 1), (1640, -1)]))
    broken(o, .005)
    r.holes(o)
    ends(o, 13720, 14740)


def leg_post(o):
    r.body(o)
    tools = [pocket(o, 'x', x, depth, 930, 1070, 11610, 12200, 45, radius=24)
             for x, depth in [(1020, 8), (1180, -8)]]
    for y, depth, top in [(890, 6, 12330), (1110, -6, 12205)]:
        # The hook rods just miss the left edge of these lands. Keep the
        # short return under the spacer on the side with the two M20 holes.
        for a, b, k in [(11480, 11800, [37, 37, 24, 24]),
                        (11850, 12080, 30), (12130, top, 20 if y == 1110 else 35)]:
            tools.append(pocket(o, 'y', y, depth, 1050, 1150, a, b, k, radius=16))
    r.cut(o, *tools)
    # Pair of rolled toes. The weld crowns are 4 below the mating planes.
    r.join(o, *(pocket(o, 'x', x, h, 992, 1008, 11626, 12184, 4.6, slope=6)
                for x, h in [(1028, -4), (1172, 4)]))
    broken(o, .004)
    r.holes(o)
    ends(o, 11420, 12370)


def rail_channel(o):
    r.body(o)
    r.join(o, fillet(o, 'z', 12704, 14646, 785, -1130, 1, -1),
           fillet(o, 'z', 12704, 14646, 975, -1130, -1, -1))
    tools = []
    # The blocks run right out to the open edge. On the inside the first
    # three draws therefore have a much narrower throat than on the outside.
    bays = [(12728, 12842, 26), (12880, 13580, [55, 30, 30, 50]),
            (13660, 14290, [50, 30, 30, 58]), (14400, 14610, 43)]
    for outside, inside, sign in [(760, 785, 1), (1000, 975, -1)]:
        for i, (a, b, k) in enumerate(bays):
            tools.append(pocket(o, 'x', outside, 8*sign, -1248 if i == 0 else -1300,
                                -1135, a, b, k))
            tools.append(pocket(o, 'x', inside, -6*sign, -1300 if i == 3 else -1238,
                                -1148, 14425 if i == 3 else a, b, k))
    for a, b in [(12965, 13580), (13660, 14140)]:
        tools.append(pocket(o, 'y', -1100, -10, 795, 965, a, b, 52))
    tools.append(pocket(o, 'y', -1100, -6, 850, 910, 12728, 12912, 20))
    # Leave a spine for the central screw heads, a cross band for the
    # two through bolts and a full land around the return at the head.
    for x, X in [(785, 855), (905, 975)]:
        tools.append(pocket(o, 'y', -1100, -6, x, X, 14215, 14350, [25, 25, 16, 16]))
        tools.append(pocket(o, 'y', -1100, -6, x, X, 14445, 14600, [16, 16, 27, 27]))
    for a, b, depth, k in [(12880, 13580, 7, 52), (13660, 14140, 7, 42),
                           (14215, 14350, 6, 32), (14450, 14590, 6, 40)]:
        tools.append(pocket(o, 'y', -1130, depth, 803, 957, a, b, k))
    r.cut(o, *tools)
    # Leave 7 in the cheeks, 8 in the back at the deepest overlaps.
    r.cut(o, pocket(o, 'x', 768, 4, -1269, -1166, 12942, 13518, 38, slope=6),
          pocket(o, 'x', 992, -4, -1269, -1166, 12942, 13518, 38, slope=6),
          pocket(o, 'y', -1110, -5, 829, 931, 13024, 13521, 38))
    broken(o, .004)
    r.holes(o)


def front_rail_half(o):
    r.body(o)
    # Mill down to the central web. The back of the rail carries two posts
    # and a screw close to the skin at 1510. Leave their full bearing strips.
    tools = []
    for a, b, k in [(185, 594, [26, 30, 30, 26]), (686, 1390, 30)]:
        tools.append(pocket(o, 'y', 960, 32, a, b, 14985, 15095, k, slope=6, radius=20))
    tools.append(pocket(o, 'y', 960, 14, 1430, 1536, 15002, 15078, 22))              # the end, 40 thinner, between the riser's jaws
    tools.append(pocket(o, 'y', 1120, -10, 1426, 1482, 15002, 15078, 20))
    for a, b, k in [(185, 540, 30), (745, 1262, [26, 42, 42, 26]), (1328, 1394, 26)]:
        tools.append(pocket(o, 'y', 1120, -32, a, b, 14985, 15095, k, slope=6,
                            radius=20 if a < 1328 else 0))
    for y, depth in [(960, 14), (1120, -14)]:
        tools.append(pocket(o, 'y', y, depth, -125, 130, 15062, 15100, 12))
    for z, sign, start in [(15120, -1, 125), (14960, 1, 180)]:
        tools.append(pocket(o, 'z', z, sign*10, start, 540, 990, 1090, 34))
        tools.append(pocket(o, 'z', z, sign*8, 580, 700, 985, 1028, 14))
        # A crosswise tool runout separates the shoe lands from the lap.
        # Both edges clear the notch at 722 and the first shoe at 809.
        tools.append(pocket(o, 'z', z, sign*5, 739, 752, 945, 1135, 0))
        tools.append(pocket(o, 'z', z, sign*6, 765, 1254, 1008, 1072, 0, radius=24))
    tools += [pocket(o, 'z', 15120, -8, -55, 55, 990, 1090, 26),
              pocket(o, 'z', 15040, 6, -55, 55, 990, 1090, 26),
              # Keep lands on both sides of the relief between the M16 and lap shoulder.
              pocket(o, 'z', 15040, 6, 114, 135, 985, 1095, 7),
              pocket(o, 'x', 1555, -12, 990, 1080, 15004, 15076, 22),
              pocket(o, 'x', -150, 5, 990, 1090, 15060, 15100, 13),
              pocket(o, 'x', 150, 5, 990, 1090, 14980, 15020, 13)]
    r.cut(o, *tools)
    broken(o, .004)
    r.holes(o)
    r.paint(o, 'K.Steel', lambda p, n: p.x > .752 and abs(n.z) > .9999 and
            min(abs(p.z-z) for z in (15.120, 14.960, 15.100, 14.980)) < .00005)


r.shape(221, beam_channel)
r.shape(202, header_half)
r.shape(206, front_rib_post)
r.shape(111, leg_post)
r.shape(231, rail_channel)
r.shape(251, front_rail_half)
r.finish(budgets={'CH-202': 3500, 'CH-206': 2975, 'CH-221': 3612, 'CH-231': 3012, 'CH-251': 3125})
