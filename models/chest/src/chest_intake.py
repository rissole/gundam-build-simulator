"""Intake castings and operating gear. All construction coordinates in mm."""
import sys
import math

sys.path.insert(0, 'models/chest/src')
from chest import *
from curved import *

r = Run('chest_intake')
r.relieve(981, 982, 983, 984, 873, 862, 857)

E = (.969697, -.200891, -.139037)
U = (.146011, .020252, .989076)
N = (.195881, .979404, -.04897)


def V(a, b, c):
    return tuple(p + a*x + b*y + c*z
                 for p, x, y, z in zip((1680, 1981.5, 13670), E, U, N))


def rect(x, X, y, Y):
    return [(x, y), (X, y), (X, Y), (x, Y)]


def round_rect(x, X, y, Y, radius, diagonal=False):
    # In the long rails alternate two circular fillets and two broad flats.
    out = []
    for i, (a, b) in enumerate(rect(x+radius, X-radius, y+radius, Y-radius)):
        count = 1 if diagonal and i % 2 else 6
        for j in range(count+1):
            theta = (i+2+j/count)*math.pi/2
            out.append((a+radius*math.cos(theta), b+radius*math.sin(theta)))
    return out


def shell(o, rows, loop=False):
    """Join corresponding edges. Keep distinct vertices even at close corners."""
    bm = bmesh.new()
    bands = [[bm.verts.new(r.local(o, tuple(v/1000 for v in p))) for p in row]
             for row in rows]
    n = len(bands[0])
    assert all(len(row) == n for row in bands)
    for a, b in zip(bands, bands[1:] + (bands[:1] if loop else [])):
        for j in range(n):
            bm.faces.new((a[j-1], a[j], b[j], b[j-1]))
    if not loop:
        bm.faces.new(bands[0][::-1])
        bm.faces.new(bands[-1])
    # The drawer, vane and rail frames have different handedness. Reverse the
    # entire closed surface together, including the two opposing caps.
    bm.normal_update()
    vol = bm.calc_volume(signed=True)
    assert abs(vol) > 1e-12
    if vol < 0:
        bmesh.ops.reverse_faces(bm, faces=list(bm.faces))
    mesh = bpy.data.meshes.new('intake die')
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    return mesh


def loft(o, place, *sections):
    return shell(o, [[place(x, y, d) for x, y in line] for d, line in sections])


def push(o, place, line, start, end):
    return loft(o, place, (start, line), (end, line))


def mend_needles(bm):
    # Where the groove's cutters meet on a mitre a triangle can be left a few
    # microns high, and the export drops it. Join its two near corners, or
    # turn its long edge into the neighbour.
    for _ in range(12):
        for f in bm.faces:
            e = max(f.edges, key=lambda e: e.calc_length())
            if 2*f.calc_area() < .00003*e.calc_length():
                break
        else:
            break
        short = min(f.edges, key=lambda e: e.calc_length())
        if short.calc_length() < .0001:
            u, v = short.verts
            bmesh.ops.weld_verts(bm, targetmap={v: u})
            # Two triangles left back to back on the same corners go together.
            seen = {}
            for g in list(bm.faces):
                seen.setdefault(frozenset(g.verts), []).append(g)
            for pair in seen.values():
                if len(pair) == 2:
                    edges = {e for g in pair for e in g.edges}
                    for g in pair:
                        bm.faces.remove(g)
                    for e in edges:
                        if not e.link_faces:
                            bm.edges.remove(e)
            for v in list(bm.verts):
                if not v.link_faces:
                    bm.verts.remove(v)
        else:
            bmesh.ops.rotate_edges(bm, edges=[e])
    bm.normal_update()
    bad = [(len(e.link_faces), [tuple(round(c*1000, 2) for c in v.co) for v in e.verts]) for e in bm.edges if len(e.link_faces) != 2]
    assert not bad, f'open rail mitre {bad[:3]}'


def triangulate(mesh, clean_rail=False):
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3],
                          quad_method='BEAUTY', ngon_method='BEAUTY')
    if clean_rail:
        mend_needles(bm)
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()


def finish_part(o, budget, edge=0, least=0):
    if edge:
        broken(o, edge/1000, least=least/1000)
    r.holes(o)
    if o.name in ('CH-981', 'CH-983'):
        triangulate(o.data, clean_rail=True)
    elif o.name == 'CH-864':
        # Also split the new concave outlines left by the four pin bores.
        triangulate(o.data)
    # Include the feet of recesses, shallow draft breaks and the vane's long
    # shoulders. Keep successive facets of cylinders smooth.
    mesh = o.data
    mesh.update()
    normals = {}
    triangles = 0
    for face in mesh.polygons:
        triangles += len(face.vertices)-2
        for key in face.edge_keys:
            normals.setdefault(key, []).append(face.normal.copy())
    for e in mesh.edges:
        pair = normals.get(e.key, ())
        if len(pair) == 2:
            limit = 4 if (mesh.vertices[e.vertices[0]].co -
                          mesh.vertices[e.vertices[1]].co).length > .30 else 16
            if pair[0].dot(pair[1]) < math.cos(rad(limit)):
                e.use_edge_sharp = True
    target = int(.95*budget)
    print(f'    {o.name}: {triangles} tris, target {target}, budget {budget}',
          'CHECK MARGIN' if triangles > target else '')


opening = [(1460, 13620), (1900, 13720), (2060, 14580), (1550, 14440)]
outside = [(1360, 13500), (1980, 13640), (2180, 14700), (1460, 14540)]


def direction(a, b):
    return tuple((y-x)/math.dist(a, b) for x, y in zip(a, b))


def offsets(line, widths):
    # Intersect the translated sides, preserving the index of each mitre.
    sides = []
    for i, (x, y) in enumerate(line):
        u, v = direction((x, y), line[(i+1) % len(line)])
        sides.append((-v, u, y*u-x*v+widths[i]))
    out = []
    for i, (a, b, c) in enumerate(sides):
        d, e, f = sides[i-1]
        det = a*e-b*d
        out.append(((c*e-b*f)/det, (a*f-c*d)/det))
    return out


def rail(o):
    r.body(o)
    i = int(o.name[-3:])-981
    j = (i+1) % 4
    x0, z0 = opening[i]
    dx, dz = direction(opening[i], opening[j])
    length = math.dist(opening[i], opening[j])

    def lk(p):
        x, z = p[0]-x0, p[1]-z0
        return (x*dx+z*dz, x*dz-z*dx)

    def pt(l, k, h):
        x, z = x0+dx*l+dz*k, z0+dz*l-dx*k
        return (x, 2220-.2*(x-620)+.05*(z-14200)+h, z)

    a, b = lk(outside[i]), lk(outside[j])
    u, v = direction(a, b)
    inner = lambda k, h, l: pt(l, k, h)
    outer = lambda k, h, l: pt(a[0]+u*l+v*k, a[1]+v*l-u*k, h)
    # Extend the two planes right through both mitres, clear of the h18 lip.
    tools = [push(o, inner, [(-10, 29), (30, 57), (30, 63), (-10, 63)],
                  -200, length+200),
             push(o, outer, [(-10, 26), (22, 58), (22, 64), (-10, 64)],
                  -30, math.dist(a, b)+30)]

    # Clipped ends echo the front armour. The shelf and floor are successive
    # sections of one cutter. Even above a core h42 - h24 leaves 18 mm.
    border = [(0, 0), (length, 0), b, a]

    def panel(d):
        return clipped(offsets(border, [31+d, 44+d, 20+d, 44+d]), 11-.45*d)

    tools.append(loft(o, pt, (53, panel(-1)), (46.5, panel(1.4)),
                      (46.5, panel(6)), (42, panel(7.5))))
    if i == 0:
        # A spillway through the downhill sill, open on the outer chamfer.
        tools.append(push(o, pt, [(44, 65), (57, 65), (61, 101), (40, 101)], 41, 55))

    count = (3, 6, 4, 6)[i]
    pitch = (length-10+12)/count
    for q in range(count):
        l = 5+pitch*q
        end = l+pitch-12
        # At the narrow ends of 983 and 984 leave a full 10 mm land.
        k = min(82, a[1]+(min(l*v, end*v)-a[0]*v)/u-10)
        def core(d):
            return round_rect(l+d, end-d, 36+d, k-d, 11-d, count == 6)
        tools.append(loft(o, pt, (1, core(0)), (24, core(2))))
    r.cut(o, *tools)
    finish_part(o, 1800, 2)


for number in (981, 982, 983, 984):
    r.shape(number, rail)


def vane(o):
    r.body(o)

    def blade(w, b, t):
        return V(-120+.8192*w-.5736*t, b+.2*w, -20+.5736*w+.8192*t)

    section = lambda w, t, b: blade(w, b, t)
    # Two cheeks engage the round shaft under its crown. Stop the taper
    # inside the 6 mm sheet so there is no tangent seam along the toe.
    cheeks, ribs, beads, tools = [], [], [], []
    for s in (-1, 1):
        cheek = [(2.5, -5.8), (5, -6.98), (31, -2.48),
                 (31, 2.48), (5, 6.98), (2.5, 5.8)]
        cheeks.append(push(o, section, [(s*w, t) for w, t in cheek], 13.4, 747.7))
        for face in (-1, 1):
            tip = [(44, 3.675), (59, .3), (59, 6), (44, 6)]
            tools.append(push(o, section, [(s*w, face*t) for w, t in tip], 5, 760))
        # The rear face has continuous stiffening beads with sloping ends.
        # These stand proud opposite the flutes, preserving the thin web.
        def bead(d):
            return [(s*w, b) for w, b in clipped(rect(32+d, 45-d, 40+3*d, 720-3*d), 3)]
        beads.append(loft(o, blade, (-2, bead(0)), (-5.6, bead(2.6))))
        for lo, hi in ((60, 280), (300, 520), (540, 700)):
            def flute(d):
                return [(s*w, b) for w, b in round_rect(31+d, 46-d, lo+d, hi-d, 5.5-d)]
            tools.append(loft(o, blade, (4, flute(-.4)), (.4, flute(1.2))))
    for lo, hi in ((14.2, 25), (736, 746.9)):
        ribs.append(push(o, blade, clipped(rect(-40, 40, lo, hi), 4), -5.5, 5.5))
    r.join(o, *cheeks)
    r.join(o, *ribs)
    r.join(o, *beads)
    r.cut(o, *tools)
    finish_part(o, 1600)


r.shape(858, vane)


def drawer(o):
    r.body(o)
    tools = []
    bottom = ((1493.9, 13704.6), (1888.9, 13794.4))
    top = ((1575.1, 14443.8), (2033.1, 14569.5))
    # Trace the same six boundaries as the eight original plates in one
    # closed sweep. Each mitre now shares a single edge, including the turn
    # onto the 3.8 mm filter ledge. No internal plate ends at the corners.
    outer = [bottom[0], bottom[1], top[1], top[0]]
    inner = [(1510, 13722.6), (1876.8, 13806), (2012.6, 14535.9), (1586.4, 14418.9)]
    lip = [(1517.5, 13731.5), (1871.3, 13811.9), (2004.2, 14526.3), (1592.3, 14413.2)]
    path = [(outer, 1726.5), (outer, 1790), (lip, 1790), (lip, 1786.2),
            (inner, 1786.2), (inner, 1726.5)]
    r.swap(o, shell(o, [[(x, y, z) for x, z in line] for line, y in path], loop=True))

    for (a, b), sign, depth, spans in [
            (top, 1, 12, [(30, 160), (312, 445)]),
            (bottom, -1, 6, [(22, 140), (150, 255), (265, 382)])]:
        dx, dz = direction(a, b)

        def bar(l, y, d):
            return (a[0]+dx*l+sign*dz*d, y, a[1]+dz*l-sign*dx*d)

        for left, right in spans:
            mouth = round_rect(left, right, 1735, 1781, 12)
            base = round_rect(left+2, right-2, 1737, 1779, 10)
            tools.append(loft(o, bar, (-2, mouth), (depth, base)))
        r.cut(o, *tools)
        tools.clear()

    # The design cuts the through slot vertically. Sink just its entry bevel
    # now, using the same X and Y planes as the final through cutter.
    def grip(x, y, h):
        return (x, y, top[0][1]+(x-top[0][0])*125.7/458+h)

    r.cut(o, loft(o, grip, (3, rect(1750, 1860, 1730, 1780)),
                  (-4, rect(1757, 1853, 1737, 1773))))

    # Stopped edge breaks on the Y faces leave the 14 mm runner with flat
    # bearing pads at each end and in the middle. Stay clear of the inner lip.
    for i, sign in ((0, 1), (1, -1)):
        a, b = bottom[i], top[i]
        dx, dz = direction(a, b)
        length = math.dist(a, b)
        for y, inward in ((1726.5, 1), (1790, -1)):
            def runner(l, k, d):
                return (a[0]+dx*l+sign*dz*k, y+inward*d, a[1]+dz*l-sign*dx*k)

            for left, right in ((54, length/2-20), (length/2+20, length-64)):
                def runout(d):
                    # Fixed slope along the two end planes through the die.
                    inset_end = d+1.5*(6.5-d)
                    return [(left+d, -2), (right-d, -2),
                            (right-inset_end, 4.5-d), (left+inset_end, 4.5-d)]
                tools.append(loft(o, runner, (-1, runout(-1)), (5.5, runout(5.5))))
            r.cut(o, *tools)
            tools.clear()
    finish_part(o, 1630, 1.5)


r.shape(873, drawer)


def duct(o):
    r.body(o)
    # One spun shell. Even halfway along a facet the valley lies outside
    # R200 (201.4*cos(5 degrees) > 200.6). Both returns lap the tube by 3.
    # Eight exposed circles at 72 triangles each plus the two root seams.
    section = [(1600, 197), (1600, 204), (1602, 206), (1610, 206),
               (1612, 201.4), (1630, 201.4), (1631.5, 205),
               (1636.5, 205), (1638, 201.4), (1638, 197)]
    angles = [rad(10*i) for i in range(36)]
    band_mesh = shell(o, [[(1760+radius*math.cos(t), y, 14230+radius*math.sin(t))
                            for t in angles] for y, radius in section], loop=True)
    r.join(o, band_mesh)

    # Each pair straddles a screw path. The ribs bite into both the tube
    # and the flange but never enter the fan bore or the six driver lanes.
    gussets = []
    for angle in range(15, 360, 30):
        x, z = math.cos(rad(angle)), math.sin(rad(angle))
        def radial(y, radius, side):
            return (1760+x*radius-z*side, y, 14230+z*radius+x*side)
        gussets.append(push(o, radial, [(1657, 198), (1657, 201), (1698, 210),
                                        (1705, 210), (1705, 198)], -2.5, 2.5))
    r.join(o, *gussets)
    finish_part(o, 2600)


r.shape(868, duct)


def link(o):
    r.body(o)
    folds = []
    # The diagonals have different rises. Fold only their forward edges,
    # leaving the flat pin lands and the entire short motor leg untouched.
    for a, b, end, high in [(-93.5, 2, -17, 43), (14, 47, 103, 88)]:
        def fold(l, h, c):
            return V(a+l, b+(high-b)*l/(end-a)+h, c)
        span = end-a
        def flange(d):
            return [(0, 2), (span, 2), (span, 5), (span-6, 10),
                    (span-8+2*d, 11-d), (8-2*d, 11-d), (6, 10), (0, 5)]
        # Keep the 1:2 runouts planar through the crown chamfer.
        die = loft(o, fold, (-98, flange(.6)), (-97.4, flange(0)),
                   (-96.2, flange(0)), (-95.6, flange(.6)))
        triangulate(die)
        folds.append(die)
    r.join(o, *folds)
    finish_part(o, 1080)


r.shape(864, link)


def bracket(o):
    r.body(o)
    cap = lambda a, c, b: V(a, b, c)
    # The counterbores are at b90.4, the two motor screws at b32.4 and
    # b62.4. Retain the land at the sloping wall and a 3 mm web between
    # the back pocket (c -138) and the underside (c -135).
    tools = [
        push(o, V, [(-172, 43), (-138, 43), (-138, 73), (-145, 80),
                    (-172, 80)], -100, -112),
        push(o, V, [(-168, 30), (-138, 30), (-138, 53), (-161, 53),
                    (-168, 46)], -150, -138),
        push(o, cap, rect(-172, -155, -137, -113), 114, 102.4),
        push(o, cap, rect(-172, -138, -135, -121), 22, 32.9),
        push(o, V, [(-159, 114.95), (-126, 96.8), (-126, 117), (-159, 117)],
             -151, -99),
    ]
    r.cut(o, *tools)
    finish_part(o, 630, 1.5)


r.shape(862, bracket)


def lever(o):
    r.body(o)
    # Keep the full 8 mm thickness under both eyes. Neck the web and the
    # slot together, maintaining 2 mm flanges all the way to their roots.
    def across(c, x, b):
        return V(-120+x, b, c)

    slot = [(-89, -3), (-61.5, -2.2), (-34, -3),
            (-34, 3), (-61.5, 2.2), (-89, 3)]
    tools = [push(o, across, slot, 2, -3.18)]
    for s in (-1, 1):
        waist = [(-90, 5.03), (-61.5, 4.2), (-33, 5.03),
                 (-33, 8), (-90, 8)]
        tools.append(push(o, across, [(c, s*x) for c, x in waist], -11, 2))
    r.cut(o, *tools)
    # Break the long forged edges, leaving the short eye facets sharp.
    finish_part(o, 640, .8, least=3.2)


r.shape(857, lever)


def corner_key(o):
    r.body(o)
    start, end = (-245.1, -183.9), (-296.6, -152.9)
    x, y = direction(start, end)
    length = math.dist(start, end)

    def key(l, w, c):
        return V(start[0]+x*l-y*w, start[1]+y*l+x*w, c)

    # One stepped mill. The broad first pass runs through both flanks,
    # just inboard of the R12 bosses. Only the narrow floor goes deeper.
    wide = rect(12.5, length-12.5, -8, 8)
    slot = round_rect(15, length-15, -3, 3, 2.5, diagonal=True)
    r.cut(o, push(o, key, wide, 4, 8.4))
    r.cut(o, push(o, key, slot, 7, 11.4))
    # The R12 boss facets are at most 3.14 mm. Keep their full turned
    # outlines and spend the edge breaks on the milled flats.
    finish_part(o, 800, .6, least=3.5)


r.shape(852, corner_key)


def strap(o):
    r.body(o)
    def foot(a, h, c):
        return V(.93602*a-.35195*h, 30.04+.35195*a+.93602*h, c)
    def tab(a, c, h):
        return foot(a, h, c)

    # Two compressed welts with clipped ends, flat crowns and sloping sides.
    welts = []
    for c in (20, 26.5):
        def rib(d):
            return clipped(rect(-26+d, 26-d, c+d, c+4-d), 1.35-.55*d)
        welts.append(loft(o, tab, (20, rib(-.25)), (22, rib(.25)), (22.8, rib(.95))))
    r.join(o, *welts)
    tools = []
    for s in (-1, 1):
        tools.append(push(o, tab, [(s*24, 43), (s*43, 24), (s*43, 43)], 15, 25))
        def recess(d):
            return [(s*a, h) for a, h in clipped(rect(10+d, 32-d, 4+d, 14-d), 2.5-.5*d)]
        tools.append(loft(o, foot, (5, recess(-.35)), (9.5, recess(.7))))
    r.cut(o, *tools)
    finish_part(o, 450)


r.shape(853, strap)
r.as_drawn(859, 'a turned nose')
r.as_drawn(869, 'a moulded bobbin')
r.as_drawn('879-K', 'a moulded strip, both faces alike')

r.finish(budgets={'CH-981': 1800, 'CH-982': 1800, 'CH-983': 1800, 'CH-984': 1800,
                  'CH-868': 2600, 'CH-857': 640, 'CH-852': 800})
