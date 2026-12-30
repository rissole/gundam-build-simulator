"""Cantilever neck box. Shop dimensions and robot coordinates below are in mm."""
import sys
sys.path.insert(0, 'models/chest/src')
from chest import *
from neck_index import index_mark
from curved import broken
from math import acos, atan2, cos, hypot, pi, sin


r = Run('chest_neck_box')
r.relieve(361, 353, 354, 363)
r.as_drawn(368, 'a turned pin')
r.as_drawn(374, 'a strip cut from sheet')

budgets = {'CH-361': 2700, 'CH-367': 2700, 'CH-365': 2000, 'CH-364': 2000,
           'CH-354': 2000, 'CH-363': 1800, 'CH-351': 2000, 'CH-352': 1600,
           'CH-353': 1600, 'CH-368': 700, 'CH-374': 300}


def triangles(o):
    return sum(len(p.vertices) - 2 for p in o.data.polygons)


def blank(o, fields, reserve=40):
    # Charge the original mesh (including all drills) and the edge breaks first.
    # Each field adds two loops, ~4 corners + 4 quarter arcs per loop.
    # On a closed surface each new vertex costs two triangles.
    room = int(.90 * budgets[o.name]) - triangles(o) - reserve
    steps = max(2, min(10, room // (16 * fields) - 1))
    r.body(o)
    return steps


def drilled(o):
    r.holes(o)
    # Keep both boundaries of the draft and each shoulder crisp, including the
    # bottoms of the counterbores. Leave tangent subdivisions of a radius alone.
    mesh = o.data
    mesh.update()
    normals = {}
    sharp = set()
    for face in mesh.polygons:
        for key in face.edge_keys:
            if key in normals and normals[key].dot(face.normal) < cos(pi / 7):
                sharp.add(key)
            normals[key] = face.normal.copy()
    for edge in mesh.edges:
        if edge.key in sharp:
            edge.use_edge_sharp = True
    print(f'    {o.name}: {triangles(o)} / {budgets[o.name]} triangles')


def plate(o, edge=.003):
    # The sloped mill cuts already have a broken lip. Only break the perimeter.
    broken(o, edge, angle=78)
    drilled(o)


def bearing(o, test):
    r.paint(o, 'K.Steel', lambda p, v: test(Vector(p), Vector(v)))


def rect(a, b, c, d):
    return [(a, c), (b, c), (b, d), (a, d)]


def pair(a, b):
    return [(-b, -a), (a, b)]


def braced(a, b, c, d, reverse=False):
    # Offset both walls by 9 normal to the diagonal, independent of bay aspect.
    w, h = b - a, d - c
    u, v = 9 * hypot(w, h) / h, 9 * hypot(w, h) / w
    halves = [[(a + u, c), (b, c), (b, d - v)],
              [(a, c + v), (b - u, d), (a, d)]]
    if reverse:
        return [[(a + b - x, z) for x, z in line] for line in halves]
    return halves


def rounded(outline, radius, steps, inset=0):
    # A common centre at mouth and floor keeps even acute corners concentric.
    line = []
    for i, (x, y) in enumerate(outline):
        def unit(p):
            dx, dy = p[0] - x, p[1] - y
            length = hypot(dx, dy)
            return dx / length, dy / length
        ax, ay = unit(outline[i - 1])
        bx, by = unit(outline[(i + 1) % len(outline)])
        half = acos(max(-1, min(1, ax * bx + ay * by))) / 2
        scale = radius / (2 * sin(half) * cos(half))
        cx, cy = x + (ax + bx) * scale, y + (ay + by) * scale
        tangent = radius * cos(half) / sin(half)
        start = atan2(y + ay * tangent - cy, x + ax * tangent - cx)
        turn = (pi - 2 * half) * (1 if bx * ay > by * ax else -1)
        count = max(2, round(steps * abs(turn) * 2 / pi))
        for j in range(count + 1):
            t = start + turn * j / count
            line.append((cx + (radius - inset) * cos(t),
                         cy + (radius - inset) * sin(t)))
    return line


def die(o, axis, sections):
    points = []
    for station, line in sections:
        for a, b in line:
            xyz = [a, b]
            xyz.insert('xyz'.index(axis), station)
            points.append(tuple(k / 1000 for k in xyz))
    return build(('hull', points), r.parts[o.name].at)


def bay(o, axis, face, depth, outline, steps, boss=None):
    # Positive depth enters the low face, negative enters the high face.
    mouth = rounded(outline, 14, steps)
    floor = rounded(outline, 14, steps, 4)
    outside = face - (20 if depth > 0 else -20)
    cutter = die(o, axis, [(outside, mouth), (face, mouth), (face + depth, floor)])
    if boss:
        # Keep the original start of the blind drill, with an 8 mm annular land.
        x, y = boss
        def circle(radius):
            return [(x + radius * cos(i * pi / 12), y + radius * sin(i * pi / 12))
                    for i in range(24)]
        # Extend the cone past both faces. Radii at 0 and -6 are 14 and 18.
        core = die(o, 'z', [(face + 3, circle(12)), (face - 7.5, circle(19))])
        boolean(cutter, [core], 'DIFFERENCE')
    r.cut(o, cutter)


def split_outline(mesh):
    # Split the re-entrant outlines before another boolean crosses them.
    # Keep planar convex caps and the quads of the radii intact.
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bm.normal_update()
    concave = [f for f in bm.faces if len(f.verts) > 3 and
               any(not loop.is_convex for loop in f.loops)]
    if concave:
        bmesh.ops.triangulate(bm, faces=concave, ngon_method='BEAUTY')
    bm.normal_update()
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()


def forging(o, axis, lo, hi, outline):
    # Extrude a concave section with triangulated ends. A hull here would
    # bridge the two horns above the tie instead of following the radii.
    vertices = []
    for station in (lo, hi):
        for u, v in outline:
            xyz = [u, v]
            xyz.insert('xyz'.index(axis), station)
            vertices.append(r.local(o, tuple(k / 1000 for k in xyz)))
    n = len(outline)
    faces = [list(reversed(range(n))), list(range(n, 2 * n))]
    for i in range(n):
        j = (i + 1) % n
        faces.append((i, j, j + n, i + n))
    mesh = bpy.data.meshes.new('root')
    mesh.from_pydata(vertices, [], faces)
    split_outline(mesh)
    r.join(o, mesh)


def feet_radii(o):
    # R10, six chords per quadrant. Carry the first chord 1 mm into the
    # horn, so the end of the radius is cut exactly at its vertical face.
    arc = [(10 * (1 - cos(i * pi / 12)), 10 * (1 - sin(i * pi / 12)))
           for i in range(1, 7)]
    slope = (10 - arc[0][1]) / arc[0][0]
    roll = [(-1, 10 + slope)] + arc
    tie = ([(-861, 14657), (-729, 14657)] +
           [(-730 - u, 14695 + v) for u, v in roll] +
           [(-860 + u, 14695 + v) for u, v in reversed(roll)])
    for a, b in pair(413, 442.5):
        forging(o, 'x', a, b, tie)

    # Forward inboard roots only. Extend the final chord 0.6 into the
    # deck, stopping at X 396.44, clear of the recess at 395. The aft
    # inboard faces stay square beside the M24 washers.
    toe = [(412, 14659.4)] + [(411 - u, 14660 + v) for u, v in roll[:-1]]
    toe.append((401 - .6 * slope, 14659.4))
    # XZ wound clockwise for extrusion in +Y.
    forging(o, 'y', -730, -650, list(reversed(toe)))
    forging(o, 'y', -730, -650, [(-x, z) for x, z in toe])


def foot(o):
    n = blank(o, 7, reserve=460)
    for a, b in [(-395, -175), (-150, 150), (175, 395)]:
        bay(o, 'z', 14660, -14, rect(a, b, -766, -672), n)
    for a, b in pair(45, 215) + pair(265, 395):
        bay(o, 'z', 14620, 4, rect(a, b, -764, -668), n)

    feet_radii(o)
    # The rib overlaps the ties by 3, and clears the cable bore by 14.
    r.join(o, r.solid('box', -.416, .416, -.846, -.830, 14.657, 14.669, on=o))
    for sign in (-1, 1):
        # Forward of the recess, clear of the M8 drill. Run 2 into the horn.
        cheek = [(sign * x, z) for x, z in
                 [(386, 14657), (413, 14657), (413, 14735),
                  (411, 14735), (386, 14667)]]
        r.join(o, die(o, 'y', [(-669, cheek), (-655, cheek)]))
    broken(o, .004, angle=78)
    split_outline(o.data)
    drilled(o)
    bearing(o, lambda p, v:
            (v.z < -.999 and abs(p.z - 14.620) < .0001) or
            (abs(v.x) > .999 and abs(abs(p.x) - .4545) < .0001))


def side(o):
    n = blank(o, 14, reserve=60)
    for a, b in [(-905, -645), (-612, -250), (-218, 150), (182, 442)]:
        for triangle in braced(a, b, 14892, 15300):
            bay(o, 'x', 480, -8, triangle, n)
        bay(o, 'x', 455, 5, rect(a, b, 14892, 15300), n)
    bay(o, 'x', 480, -8, rect(-868, -755, 14700, 14862), n)
    # Inside, keep 6 past the rear lug at -860 and 14.5 to the tooth notch.
    bay(o, 'x', 455, 5, rect(-854, -755, 14700, 14862), n)
    plate(o, .002)


def rear(o):
    n = blank(o, 4)
    for face, depth in [(-950, 7), (-925, -7)]:
        for a, b in pair(278, 405):
            bay(o, 'y', face, depth, rect(a, b, 14980, 15305), n)
    plate(o)


def front(o):
    n = blank(o, 10)
    for face, depth in [(480, -7), (455, 7)]:
        for a, b in pair(278, 405):
            bay(o, 'y', face, depth, rect(a, b, 14895, 15295), n)
        for a, b in pair(14, 222):
            # A chevron to the top rail outside, plain webs on the inside.
            fields = (braced(a, b, 14895, 15295, reverse=a > 0)
                      if face == 480 else [rect(a, b, 14895, 15295)])
            for field in fields:
                bay(o, 'y', face, depth, field, n)
    plate(o)


def long_web(o):
    n = blank(o, 14)
    for face, depth in [(238, 7), (262, -7)]:
        for a, b in [(-872, -580), (-550, -265)]:
            for triangle in braced(a, b, 14915, 15275):
                bay(o, 'x', face, depth, triangle, n)
        for a, b in pair(12, 195):
            bay(o, 'x', face, depth, rect(a, b, 15040, 15275), n)
        bay(o, 'x', face, depth, rect(265, 402, 14915, 15275), n)
    plate(o)
    for y in (-.427, -.043):                    # no bevel beside the lifting threads: the edge is narrower than an eye's foot
        r.join(o, r.solid('box', .238, .262, y-.025, y+.025, 15.311, 15.315, on=o))
    # Bed and cap, bolted ends and the horizontal half-lap seats.
    bearing(o, lambda p, v:
            (abs(v.z) > .9999 and
             min(abs(p.z - h) for h in (14.875, 15.095, 15.315)) < .0001) or
            (abs(v.y) > .9999 and (p.y < -.9249 or p.y > .4549)))


def cross_web(o):
    n = blank(o, 8)
    for face, depth in [(218, 7), (242, -7)]:
        for a, b in pair(12, 215):
            bay(o, 'y', face, depth, rect(a, b, 15040, 15275), n)
        for a, b in pair(286, 412):
            bay(o, 'y', face, depth, rect(a, b, 14915, 15275), n)
    plate(o)
    # No bevel beside the lifting thread: the edge is narrower than an eye's foot.
    r.join(o, r.solid('box', -.025, .025, .218, .242, 15.311, 15.315, on=o))
    # The short clearance notch over the cable tray does not bear.
    bearing(o, lambda p, v: abs(v.z) > .9999 and
            min(abs(p.z - h) for h in (14.875, 15.095, 15.315)) < .0001)


def carrier(o):
    n = blank(o, 8, reserve=240)
    for face, depth in [(15000, -6), (14960, 6)]:
        for sx in (-1, 1):
            for sy in (-1, 1):
                corner = [(sx * x, sy * y) for x, y in
                          [(222, 96), (222, 202), (74, 202)]]
                boss = (190 * sx, 170 * sy) if face == 15000 and sx == sy else None
                bay(o, 'z', face, depth, corner, n, boss)
    plate(o)
    bearing(o, lambda p, v:
            (abs(v.x) > .9999 and abs(abs(p.x) - .238) < .0001) or
            (abs(v.y) > .9999 and abs(abs(p.y) - .218) < .0001))


def top(o):
    n = blank(o, 8)
    for a, b in pair(150, 405) + [(-120, 120)]:
        bay(o, 'z', 15340, -7, rect(a, b, -890, -465), n)
    for a, b in pair(278, 405):
        for c, d in [(-890, -260), (258, 420)]:
            bay(o, 'z', 15315, 7, rect(a, b, c, d), n)
    bay(o, 'z', 15315, 7, rect(-222, 222, -890, -400), n)
    plate(o)


def bottom(o):
    n = blank(o, 8)
    for a, b in pair(28, 222) + pair(250, 405):
        bay(o, 'z', 14850, 7, rect(a, b, -615, -255), n)
    for a, b in pair(170, 405):
        bay(o, 'z', 14850, 7, rect(a, b, 250, 420), n)
    for a, b in pair(64, 222):
        bay(o, 'z', 14875, -7, rect(a, b, -615, -262), n)
    plate(o)
    index_mark(r, o, .203)


def pin(o):
    r.body(o)
    # Keep the shaft's exact clocking in the two mating bores. A single convex
    # turned profile gives a level 1 mm edge break all round the screw end.
    origin = Vector(r.parts[o.name].at)
    rim = []
    for vertex in o.data.vertices:
        x, y, z = (vertex.co + origin) * 1000
        if abs(x - 480) < .01 and abs(hypot(y + 905, z - 14745) - 20) < .01:
            rim.append((y + 905, z - 14745))
    assert len(rim) >= 12
    stations = [(420, 14.4), (420.8, 15.5), (428, 20), (479, 20), (480, 19)]
    r.swap(o, die(o, 'x', [(x, [(-905 + y * radius / 20, 14745 + z * radius / 20)
                                  for y, z in rim]) for x, radius in stations]))
    drilled(o)


def strap(o):
    # Small sheared corners keep the rear plate and lug seats right to the ends.
    holes = triangles(o) - 12
    n = min(6, (budgets[o.name] - holes + 4) // 32 - 1)
    r.body(o)
    edge = rect(415, 455, 14680, 14970)
    full = rounded(edge, 2, n)
    inset = rounded(edge, 2, n, .4)
    r.swap(o, die(o, 'y', [(-954, inset), (-953.6, full),
                            (-950.4, full), (-950, inset)]))
    drilled(o)


r.shape(361, foot)
r.shape(367, side)
r.shape(365, rear)
r.shape(364, front)
r.shape(351, long_web)
r.shape(352, cross_web)
r.shape(353, carrier)
r.shape(354, top)
r.shape(363, bottom)
r.shape(368, pin)
r.shape(374, strap)
r.finish(budgets=budgets, grow={'CH-361': .085})
