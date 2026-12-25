"""CH-908 to CH-917. Folded front armour, in robot metres."""
import sys
sys.path.insert(0, 'models/chest/src')
from chest import *
from curved import *
from curved import _safe
import math


r = Run('chest_front')
r.relieve(908, 909, 910, 911, 912, 913, 914, 915, 916, 917)
limits = {908: 2260, 909: 1660, 910: 1660, 911: 1660, 912: 1660,
          913: 1840, 914: 1840, 915: 1660, 916: 1660, 917: 2320}


def front_y(x, z):
    return 2.22 - .20*(x-.62) + .05*(z-14.2)


F = [(x, front_y(x, z), z) for x, z in
     ((.68, 13.10), (1.98, 13.22), (2.30, 14.62), (1.98, 14.78), (.68, 14.78))]
R = [(.62, 1.95, 12.60), (1.60, 1.82, 12.60), (2.05, 1.66, 13.10),
     (2.40, 1.45, 14.80), (2.05, 1.17, 15.33), (.62, 1.17, 15.33)]


def back(p):
    return (p[0], 1.135, p[2])


def on(*points):
    return Face(*points, inside=(1.4, 1.5, 14))


face = on(*F)
chin = on(R[0], R[1], F[1], F[0])
floor = on(R[0], R[1], back(R[1]), back(R[0]))
corner = on(R[1], R[2], F[1])
cornerw = on(R[1], R[2], back(R[2]), back(R[1]))
side = on(R[2], R[3], F[2], F[1])
sidew = on(R[2], R[3], back(R[3]), back(R[2]))
sh = on(R[3], R[4], F[3], F[2])
shw = on(R[3], R[4], back(R[4]), back(R[3]))
brow = on(R[4], R[5], F[4], F[3])
cheek = on(R[0], F[0], F[4], R[5])


def start(o):
    r.body(o)
    # Break the perimeter before the field dies subdivide the broad faces.
    broken(o, .004)


def complete(o, number):
    r.holes(o)
    m = o.data
    bm = bmesh.new()
    bm.from_mesh(m)
    bm.normal_update()
    # Keep both arrises of the slopes, including the shallower top facet.
    for e in bm.edges:
        if e.is_manifold and e.calc_face_angle(0) > math.radians(10):
            e.smooth = False
    bm.to_mesh(m)
    bm.free()
    tris = sum(len(p.vertices)-2 for p in m.polygons)
    print(f'    CH-{number}  {tris} / {limits[number]} triangles before export')


def round_bay(line, steps, run=.030):
    """Circular mill returns, tangent to both rails even at a raked corner."""
    line = turned(line)
    out = []
    for i, (x, y) in enumerate(line):
        a, b = line[i-1], line[(i+1) % len(line)]
        u, v = math.dist(a, (x, y)), math.dist(b, (x, y))
        ax, ay = (a[0]-x)/u, (a[1]-y)/u
        bx, by = (b[0]-x)/v, (b[1]-y)/v
        turn = math.atan2(ay*bx-ax*by, -ax*bx-ay*by)
        if turn < .05:
            out.append((x, y))
            continue
        t = min(run, .4*u, .4*v)
        radius = t / math.tan(turn/2)
        cx, cy = x+t*ax+radius*ay, y+t*ay-radius*ax
        angle = math.atan2(ax, -ay)
        n = max(2, round(steps*turn/(math.pi/2)))
        for j in range(n+1):
            q = angle + turn*j/n
            out.append((cx+radius*math.cos(q), cy+radius*math.sin(q)))
    return out


def pad(o, f, line, clip=.050):
    # 9 rise over 14. Ease the last 2 into the crown with a second flat
    # facet. Both press tools meet on the very same diagonal at a fold.
    rim = turned(clipped(line, clip))
    rows = [(rim, .003), (rim, 0), (inset(rim, .009), -.007),
            (inset(rim, .014), -.009)]
    _safe(o, 'UNION', lambda: f._tools(r, o, rows))


def bay(o, f, line, steps=5):
    rim = round_bay(line, steps)
    if steps < 8:
        # One taper from 1 mm outside the plate. A ring exactly in its back
        # left a film of no thickness over a pocket of 913.
        rows = [(rim, .021), (inset(rim, .010), .008)]
        _safe(o, 'DIFFERENCE', lambda: f._tools(r, o, rows, .0001))
        return
    # A second cut eases the wall into the floor of the broad bays.
    # The same 10 mm run and 8 mm remaining skin as the shorter cuts.
    rows = [(rim, .021), (rim, .020), (inset(rim, .006), .011),
            (inset(rim, .010), .008)]
    _safe(o, 'DIFFERENCE', lambda: f._tools(r, o, rows, .0001))


def low_first(f, lines):
    def height(line):
        return sum(f.at(*p, 0)[2] for p in line)/len(line)
    return sorted((l for l in lines if len(l) >= 3), key=height)


def cutz(f, line, z, gap, axis='y', span=(1, 2)):
    ends = f.seen(axis, [(x, z) for x in span])
    return low_first(f, parted(line, *ends, gap))


def level(p, q):
    k = (14-p[2])/(q[2]-p[2])
    return tuple(a+(b-a)*k for a, b in zip(p, q))


def half(f, upper):
    other = (F[1], F[2]) if f is side else (back(R[2]), back(R[3]))
    a, b = f.uv(level(R[2], R[3])), f.uv(level(*other))
    return low_first(f, parted(f.line, a, b, .0001))[upper]


def weld(o, f, axes, edge, lo, hi, reach=0, sign=1):
    """One free side of a lug. Axes are thickness, insertion, bead run.

    Intersect the ray along the lug with the inner skin, offset by 20
    normal to each facet. This keeps the bead seated on a slant or fold.
    The optional tapered knee dies into the lug short of the cam.
    """
    i, j, k = ('xyz'.index(c) for c in axes)
    planes = []
    for a, b, c in f.planes:
        normal = [n-a*u-b*v for n, u, v in zip(f.n, f.u, f.v)]
        d = sum(p*q for p, q in zip(f.o, normal)) + c + .020*math.hypot(*normal)
        planes.append((normal, d))
    direction = 1 if f.n[j] > 0 else -1

    def point(t, w, length):
        p = [0., 0., 0.]
        p[i], p[k] = edge+sign*w, t
        p[j] = direction*(length + max(
            direction*(d-n[i]*p[i]-n[k]*p[k])/n[j] for n, d in planes))
        return tuple(p)

    def add(profile, ends):
        pts = [point(t, w, length) for t in ends for w, length in profile]
        _safe(o, 'UNION', lambda: [build(('hull', pts), r.parts[o.name].at)])

    # A 4 mm fillet with a slightly convex crown, buried on both legs.
    add([(-.0014, -.0014), (.004, -.0014), (.004, .0006),
         (.0032, .0021), (.0021, .0032), (.0006, .004),
         (-.0014, .004)], (lo, hi))
    if reach:
        mid = (lo+hi)/2
        add([(-.001, -.001), (.009, -.001), (.009, .005),
             (.002, reach), (-.001, reach)], (mid-.008, mid+.008))


def web_lug(o, f, x, z, reach=0):
    # The opposite side is only 1 mm from the upright.
    weld(o, f, 'xyz', x, z-.027, z+.027, reach)


def front_fields(o, pads, bays):
    start(o)
    for outline in pads:
        pad(o, face, face.seen('y', outline))
    for outline in bays:
        bay(o, face, face.seen('y', outline), 4)


def lower_face(o):
    # The arm ends at x 2.156, inside the intake surround. Mill its back
    # only, following the outside of the rebated opening up to the seam.
    front_fields(o, [
        [(.735, 13.155), (1.31, 13.208), (1.31, 13.52), (.735, 13.52)],
        [(.735, 13.58), (1.31, 13.58), (1.31, 13.945), (.735, 13.945)],
        [(1.38, 13.215), (1.93, 13.265), (1.99, 13.47), (1.38, 13.47)],
    ], [
        [(.765, 13.165), (1.25, 13.212), (1.25, 13.275), (.765, 13.275)],
        [(.765, 13.35), (1.25, 13.35), (1.25, 13.63), (.765, 13.63)],
        [(.765, 13.67), (1.25, 13.67), (1.25, 13.935), (.765, 13.935)],
        [(1.345, 13.35), (1.80, 13.35), (1.80, 13.60), (1.345, 13.515)],
        [(1.948, 13.55), (1.979, 13.55), (2.098, 13.94), (2.025, 13.94)],
    ])
    web_lug(o, face, .751, 13.60, .055)
    web_lug(o, face, 1.326, 13.88)
    weld(o, face, 'zyx', 13.336, 1.848, 1.892, .026)
    complete(o, 913)


def upper_face(o):
    front_fields(o, [
        [(.735, 14.055), (1.31, 14.055), (1.31, 14.36), (.735, 14.36)],
        [(.735, 14.42), (1.31, 14.42), (1.31, 14.725), (.735, 14.725)],
    ], [
        [(.765, 14.065), (1.25, 14.065), (1.25, 14.37), (.765, 14.37)],
        [(.765, 14.41), (1.25, 14.41), (1.25, 14.725), (.765, 14.725)],
        [(1.345, 14.55), (1.48, 14.55), (1.95, 14.665), (1.95, 14.725), (1.345, 14.725)],
        [(2.048, 14.06), (2.123, 14.06), (2.238, 14.57), (2.145, 14.57)],
    ])
    web_lug(o, face, .751, 14.30, .065)
    web_lug(o, face, 1.326, 14.22, .024)
    web_lug(o, face, 1.326, 14.66, .042)
    complete(o, 914)


def chin_plate(o):
    start(o)
    for line in parted(inset(chin.line, .045), *chin.seen('y', [(1.345, 12.7), (1.345, 13.1)]), .070):
        pad(o, chin, line)
    for line in parted(inset(floor.line, .045), *floor.seen('z', [(1.345, 1.2), (1.345, 1.8)]), .070):
        for panel in parted(line, *floor.seen('z', [(.7, 1.50), (1.6, 1.50)]), .070):
            pad(o, floor, panel)
    # Use robot x to choose the retained side, independent of UV winding.
    def split(x, line, gap):
        return parted(line, *chin.seen('y', [(x, 12.7), (x, 13.1)]), gap)
    land = max(split(.770, inset(chin.line, .070), 0),
               key=lambda l: max(chin.at(*p, 0)[0] for p in l))
    for line in split(1.295, land, .100):
        bay(o, chin, line, 7)
    bay(o, floor, floor.seen('z', [(.765, 1.17), (1.25, 1.17), (1.25, 1.78), (.765, 1.84)]), 8)
    bay(o, floor, floor.seen('z', [(1.34, 1.17), (1.53, 1.17), (1.53, 1.74), (1.34, 1.76)]), 8)
    web_lug(o, chin, .751, 12.86)
    web_lug(o, chin, 1.326, 12.80, .075)
    complete(o, 908)


def brow_plate(o):
    start(o)
    for line in parted(inset(brow.line, .045), *brow.seen('z', [(1.345, 1.2), (1.345, 1.9)]), .070):
        for panel in cutz(brow, line, 15.10, .060):
            pad(o, brow, panel)
    bay(o, brow, brow.seen('z', [(.775, 1.23), (1.245, 1.23), (1.245, 1.80), (.775, 1.95)]), 10)
    # The two halves of a rear cutter used to intersect the inside mitre
    # near (1.855, 1.311), leaving doubled faces along it to the rim.
    # Keep a 50 mm rib centred on the fold. Each die now lies wholly on
    # one plane, with 20 - 12 = 8 mm of plate even outside the raised pads.
    outer = brow.seen('z', [(1.345, 1.23), (1.88, 1.23), (1.72, 1.80), (1.345, 1.88)])
    for panel in parted(outer, *brow.fold, .050):
        bay(o, brow, panel, 8)
    # The inboard lug meets the skin only above the clipped end at 14.9988.
    weld(o, brow, 'xyz', .751, 15.001, 15.010)
    web_lug(o, brow, 1.326, 14.88, .078)
    web_lug(o, brow, 1.326, 14.98, .072)
    complete(o, 917)


def shoulder_plate(o):
    start(o)
    pad(o, sh, inset(sh.line, .045))
    for line in cutz(shw, inset(shw.line, .045), 15.06, .060, 'x', (1.15, 1.4)):
        pad(o, shw, line, .040)
    bay(o, sh, cutz(sh, inset(sh.line, .075), 14.80, .080, 'y', (2.05, 2.3))[1], 8)
    bay(o, shw, inset(shw.line, .080), 8)
    # End the first weld before the mitre between the wall and the shoulder.
    weld(o, shw, 'zxy', 14.796, 1.407, 1.433, .052)
    weld(o, sh, 'zxy', 14.796, 1.628, 1.682, .031)
    complete(o, 912)


def corner_plate(o):
    start(o)
    pad(o, corner, inset(corner.line, .045))
    for line in cutz(cornerw, inset(cornerw.line, .045), 12.86, .060, 'x', (1.2, 1.6)):
        pad(o, cornerw, line, .040)
    # Only the long wall has enough metal behind the fold for a full bay.
    bay(o, cornerw, cutz(cornerw, inset(cornerw.line, .075), 12.735, .090, 'x', (1.2, 1.6))[1], 12)
    weld(o, cornerw, 'zxy', 12.716, 1.438, 1.492, .023)
    weld(o, cornerw, 'zxy', 12.716, 1.668, 1.722, .048)
    complete(o, 909)


def flank(o, upper, belt, shelf):
    if upper:
        start(o)
    else:
        # At the lower mitre the first folded union lost the bevelled
        # shell. Press into the original planar faces, then break the
        # perimeter while the 9:14 slopes are below broken's 35 degrees.
        r.body(o)
    recesses = []
    for f in (side, sidew):
        outline = half(f, upper)
        for line in cutz(f, inset(outline, .045), belt, .060, 'x', (1.2, 1.5)):
            if upper:
                pad(o, f, line)
            else:
                f.proud(r, o, clipped(line, .050), .009, .014)
        inner = inset(outline, .075)
        if f is sidew:
            # The lug spans y 1.201 to 1.216. Leave a full root and weld.
            ends = f.seen('x', [(1.235, 13.1), (1.235, 14.8)])
            inner = max(parted(inner, *ends, 0), key=lambda l: max(f.at(*p, 0)[1] for p in l))
        panel = cutz(f, inner, shelf, .080, 'x', (1.2, 1.5))[1-upper]
        if upper:
            bay(o, f, panel, 8)
        else:
            recesses.append((f, panel))
    if not upper:
        broken(o, .004)
        for f, panel in recesses:
            bay(o, f, panel, 8)


def lower_side(o):
    flank(o, 0, 13.50, 13.31)
    weld(o, sidew, 'zxy', 13.336, 1.408, 1.462, .024)
    weld(o, sidew, 'yxz', 1.216, 13.873, 13.927)
    complete(o, 910)


def upper_side(o):
    flank(o, 1, 14.36, 14.77)
    weld(o, sidew, 'yxz', 1.216, 14.123, 14.177)
    weld(o, sidew, 'zxy', 14.744, 1.288, 1.342, .025, sign=-1)
    complete(o, 911)


def strip(o, outlines):
    start(o)
    for outline in outlines:
        line = cheek.seen('x', outline)
        rim = clipped(line, .030)
        cheek.sunk(r, o, rim, .007, .010)
        # Keep 7 through the web. Round the inside of the smaller recess.
        inner = inset(rim, .012)
        cheek.sunk(r, o, round_bay(inner, 7, .012), .006, .004, back=.020)


def lower_strip(o):
    strip(o, [
        [(1.89, 12.65), (1.935, 12.65), (2.06, 12.96), (2.06, 13.05), (1.89, 13.05)],
        [(1.89, 13.11), (2.00, 13.11), (2.00, 13.50), (1.89, 13.50)],
        [(1.89, 13.56), (2.01, 13.56), (2.01, 13.95), (1.89, 13.95)],
    ])
    weld(o, cheek, 'zxy', 13.385, 2.109, 2.128)
    weld(o, cheek, 'zxy', 13.835, 2.124, 2.147)
    complete(o, 915)


def upper_strip(o):
    strip(o, [
        [(1.89, 14.05), (2.05, 14.05), (2.05, 14.34), (1.89, 14.34)],
        [(1.89, 14.40), (2.05, 14.40), (2.05, 14.68), (1.89, 14.68)],
        [(1.89, 14.74), (2.12, 14.74), (2.12, 14.78), (1.89, 14.885)],
    ])
    weld(o, cheek, 'zxy', 14.155, 2.134, 2.161)
    weld(o, cheek, 'zxy', 14.585, 2.134, 2.149)
    complete(o, 916)


r.shape(913, lower_face)
r.shape(914, upper_face)
r.shape(908, chin_plate)
r.shape(917, brow_plate)
r.shape(912, shoulder_plate)
r.shape(909, corner_plate)
r.shape(910, lower_side)
r.shape(911, upper_side)
r.shape(915, lower_strip)
r.shape(916, upper_strip)
r.finish()
