"""Run 21. Chest front hardware, dimensioned in robot millimetres."""
import sys
sys.path.insert(0, 'models/chest/src')
from chest import *
from curved import *
import math


r = Run('chest_front_fittings')
r.relieve(907, '918-A', '919-F', 920)


def sections(o, axis, rows, loop=False):
    """Skin corresponding outlines. Only the lathe's hollow profile wraps."""
    k = 'xyz'.index(axis)
    n = len(rows[0][1])
    verts, faces = [], []
    # CCW in YZ and XY looks down the positive axis. XZ is left handed.
    line = rows[0][1]
    area = sum(a*d-b*c for (a, b), (c, d) in zip(line, line[1:] + line[:1]))
    flip = (area < 0) != (k == 1)
    if not loop:
        assert rows[-1][0] != rows[0][0]
        flip ^= rows[-1][0] < rows[0][0]
    for w, outline in rows:
        assert len(outline) == n
        for a, b in outline:
            xyz = [a, b]
            xyz.insert(k, w)
            verts.append(r.local(o, tuple(v * .001 for v in xyz)))
    for j in range(0, len(verts) if loop else len(verts)-n, n):
        h = (j+n) % len(verts)
        for i in range(n):
            t = (i+1) % n
            faces.append((j+i, j+t, h+t, h+i))
    if not loop:
        faces.extend((tuple(reversed(range(n))), tuple(range(len(verts)-n, len(verts)))))
    m = bpy.data.meshes.new('section')
    m.from_pydata(verts, [], [f[::-1] for f in faces] if flip else faces)
    m.update()
    return m


def push(o, axis, start, end, line):
    return sections(o, axis, [(start, line), (end, line)])


def arc(a, b, radius, start, end, count=6):
    angles = [math.radians(start + (end-start)*i/count) for i in range(count+1)]
    return [(a + radius*math.cos(t), b + radius*math.sin(t)) for t in angles]


def rim(a, b, radius, count):
    return arc(a, b, radius, 0, 360, count)[:-1]


def rectangle(a, b, c, d, radius, steps=1):
    return (arc(b-radius, c+radius, radius, -90, 0, steps) +
            arc(b-radius, d-radius, radius, 0, 90, steps) +
            arc(a+radius, d-radius, radius, 90, 180, steps) +
            arc(a+radius, c+radius, radius, 180, 270, steps))


def mill(o, axis, face, depth, profile, extra=()):
    # Continue the first draft outside the stock. No coplanar cutter cap.
    s = 1 if depth > 0 else -1
    mouth, first = profile(0), profile(extra[0] if extra else 1)
    f = 2 / (abs(depth) * (extra[0] if extra else 1))
    outside = [(a + f*(a-c), b + f*(b-d)) for (a, b), (c, d) in zip(mouth, first)]
    rows = [(face-2*s, outside)] + [(face+t*depth, profile(t)) for t in (*extra, 1)]
    r.cut(o, sections(o, axis, rows))


def relief(o, axis, face, depth, a, b, c, d, corner, draft=4, steps=1):
    def wall(t):
        u = t*draft
        return rectangle(a+u, b-u, c+u, d-u, corner-u*.58, steps)
    mill(o, axis, face, depth, wall)


def crisp(o, shoulders=()):
    # Keep the flats independent of the round stock, including concave roots.
    planes = [r.local(o, (x*.001, 1.980, 12.860))[0] for x in shoulders]
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bm.normal_update()
    for edge in bm.edges:
        ring = any(all(abs(v.co.x-x) < .000001 for v in edge.verts) for x in planes)
        if ring or (edge.is_manifold and edge.calc_face_angle() > math.radians(17)):
            edge.smooth = False
    bm.to_mesh(o.data)
    bm.free()


def rail_hook(o):
    r.body(o)
    for x, hand in ((800, 1), (940, -1)):
        # The two mitres stop short of the plug's countersink.
        r.cut(o, push(o, 'y', 885, 945, [(x-5*hand, 15015), (x+35*hand, 15015),
                                         (x-5*hand, 15055)]))
    # Leave 6.5 below the slot even at the very end of the ramp.
    r.cut(o, push(o, 'x', 795, 945, [(1262.5, 15126), (1307.5, 15126),
                                     (1307.5, 15150)]))

    def nose(t):
        # The lower flange follows the ramp instead of breaking through it.
        u = 4*t
        line = rectangle(1126+u, 1288-u, 15137+u, 15173-u, 10-u, 6)
        return [(1258-u, 15137+u), (1288-u, 15153+u)] + line[7:]

    for x, depth in ((800, 8), (940, -8)):
        relief(o, 'x', x, depth, 955, 1112, 15137, 15173, 13, steps=6)
        mill(o, 'x', x, depth, nose)

    # Roll the two shoulders away from the barrel. No tool approaches the
    # 6 mm ligament on the axis. The rail side stops below the inside corner.
    for face, depth, high in ((890, 8, 15146), (940, -8, 15122)):
        for hand in (-1, 1):
            def cheek(t):
                u = 4*t
                roll = 10*t if t <= .25 else 2+2*t
                line = rectangle(24+roll, 59-u, 15052+u, high-u, 9-.58*u)
                return [(870+hand*a, z) for a, z in line]
            mill(o, 'y', face, depth, cheek, (.25,))

    # Matching flutes flanking the lead cover, before the shelf begins.
    for x in (815, 900):
        relief(o, 'z', 15180, -8, x, x+25, 946, 1106, 9)
    # The shoe keeps 36 mm rails, 12 mm end lands and both locating holes.
    relief(o, 'z', 15130, 4, 846, 894, 972, 1108, 12, draft=3)
    relief(o, 'z', 15130, 8, 853, 887, 1136, 1261, 10)
    # Already drafted at the mouths. Break only the square stock edges.
    broken(o, .003, angle=70)
    r.holes(o)
    crisp(o)


def hinge_lug(o):
    r.body(o)
    for x, hand in ((420, 1), (560, -1)):
        def toward_fork(line):
            return [(x+hand*a, z) for a, z in line]

        # Forging runs flush down the outside. Roll the inboard toe onto
        # the plate and carry the same section under the higher arm.
        root = arc(15.4, 14580.4, 2.4, 180, 270, 5)
        ribs = []
        # Run the heel past the diagonal trim, so the mitre cuts through
        # the whole root instead of leaving a short vertical end face.
        for y, top in ((1851, 14582.5), (1945, 14594), (2100, 14606)):
            outline = [(0, 14576), (15.4, 14576)] + root[::-1] + [(13, top), (0, top)]
            ribs.append((y, toward_fork(outline)))
        r.join(o, sections(o, 'y', ribs))
        # A second, larger washout at the change in height of the flange.
        bend = arc(17, 14592, 4, 180, 270, 5)
        fillet = [(11, 14586), (17, 14586)] + bend[::-1] + [(11, 14592)]
        r.join(o, push(o, 'y', 1942, 2100, toward_fork(fillet)))
        r.cut(o, push(o, 'z', 14554, 14610,
                      [(x-hand*4.5, 1845), (x+hand*22.5, 1845), (x-hand*4.5, 1875)]))

    # Keep a full crossbar between the screw pair and the radiused window.
    r.cut(o, push(o, 'z', 14554, 14586, rectangle(462, 518, 1922, 1958, 11, 4)))
    relief(o, 'z', 14560, 5, 470, 510, 1866, 1904, 10, draft=3)
    broken(o, .002)
    r.holes(o)
    crisp(o)


def cam(o):
    r.body(o)
    # Seven 32-point rings, including the lead and both rim breaks. Full
    # diameter on the back, four shallow finger scallops towards the front.
    stock = [(696, 9.4), (696.6, 10), (751, 10), (751, 23.4), (751.6, 24)]
    rows = [(x, rim(1980, 12860, radius, 32)) for x, radius in stock]
    for x, outer in ((755, 24), (756, 23)):
        edge = []
        for i in range(32):
            a = i*math.pi/16
            radius = outer - .75*(1-math.cos(4*a))
            edge.append((1980 + radius*math.cos(a), 12860 + radius*math.sin(a)))
        rows.append((x, edge))
    r.swap(o, sections(o, 'x', rows))

    # One end runs out on a long rake. The thumb face has its own 1 mm
    # edge break, so a global bevel cannot run down the grip flutes.
    grip = []
    for x, inset_mm, end in ((755, 0, 12881.5), (757.75, 0, 12881.5),
                             (762, 0, 12873), (763, 1, 12871)):
        grip.append((x, rectangle(1973+inset_mm, 1987-inset_mm, 12838.5+inset_mm,
                                  end, 3.5-.58*inset_mm)))
    r.join(o, sections(o, 'x', grip))
    r.holes(o)
    crisp(o, (751.6, 755))


def striker(o):
    r.body(o)
    for x, hand in ((265, 1), (335, -1)):
        # The 7 mm straps wrap the ends of the original 16 mm crossbar.
        # The hook's path between the eyes stays completely open.
        eye = r.solid('rod', (x*.001, 1.985, 12.935), (hand, 0, 0), .007, .011, on=o)
        gusset = push(o, 'x', x, x+hand*7,
                      [(1934, 12902), (1978, 12902), (1978, 12930), (1934, 12908)])
        r.join(o, eye, gusset)

        # Convex weld crown along the inner toe. Each bead bites into both
        # the sloping strap and the plate, and stops short of the upright.
        bead = [(5.8, 12905), (10.4, 12905)]
        bead += arc(7, 12906, 3.4, 0, 90) + [(5.8, 12909.4)]
        r.join(o, push(o, 'y', 1940, 1976, [(x+hand*a, z) for a, z in bead]))

    r.cut(o, push(o, 'x', 260, 340, [(1901, 12899.5), (1917, 12913.5),
                                      (1901, 12913.5)]))
    # Relieve the sill contact inside the two feet. Keep a broad annulus
    # behind the M10 head and at least 3 mm of web above the relief.
    relief(o, 'z', 12900, 3, 283, 317, 1942, 1980, 8, draft=2)
    broken(o, .0015)
    r.holes(o)
    crisp(o)


def rain_bar(o):
    r.body(o)
    # Walk the entire annular section from the bore, around one lip and
    # across the outside, then back down the other lip. 22 x 28 x 2 = 1232
    # triangles before the gutter, drip and screw bores.
    end = [(-398, 30), (-400, 32), (-400, 44), (-399, 45),
           (-372, 45), (-372, 48), (-370, 50), (-362, 50),
           (-360, 46), (-352, 46), (-350, 50)]
    profile = end + [(-x, radius) for x, radius in reversed(end)]
    rows = [(x, rim(2060, 14600, radius, 28)) for x, radius in profile]
    r.swap(o, sections(o, 'x', rows, loop=True))

    # Flat-bottomed gutter, with a short broken edge down each side of
    # the bed. Even the reduced lands carry the channel out to open air.
    gutter = [(2046, 14640), (2074, 14640), (2075.8, 14641),
              (2082.8, 14656), (2037.2, 14656), (2044.2, 14641)]
    r.cut(o, push(o, 'x', -405, 405, gutter))

    # A capillary break under the front quadrant, running out into the
    # two turned grooves. Its mouth fits within one longitudinal facet.
    drip = []
    for reach, across in ((46.8, -2), (55, -8), (55, 8), (46.8, 2)):
        drip.append((2060+(reach+across)/math.sqrt(2), 14600+(across-reach)/math.sqrt(2)))
    r.cut(o, push(o, 'x', -356, 356, drip))
    # The supplied stock bottoms at 14550. Keep the design's lower trim
    # and both vertical M8 cuts as specified, without shifting the tube.
    r.holes(o)
    crisp(o)


r.shape(907, rail_hook)
r.shape(920, hinge_lug)
r.shape('918-A', cam)
r.shape('919-F', striker)
r.shape('919-H', rain_bar)
r.finish(budgets={'CH-918-A': 560, 'CH-919-F': 1000, 'CH-920': 1500},
         grow={'CH-919-F': .02, 'CH-920': .02})
