"""Fan windings, retainer and guard, and the three layers of the intake drawer."""
import sys
sys.path.insert(0, 'models/chest/src')
from chest import *
from curved import *
from mathutils.geometry import tessellate_polygon

r = Run('chest_filter')
r.relieve('878-C', '879-G', '879-H')
r.as_drawn('879-G', 'a sheet 4 mm thick: its form is its holes, which the check cannot count')
r.together('879-J', 'laid into the drawer from behind, on the bench, before the drawer slides in')

# Draw in robot millimetres, converting just at the mesh boundary.
IN = [(1510.8, 13723.5), (1876.2, 13806.6), (2011.7, 14534.9), (1587.1, 14418.3)]


def metres(x, y, z):
    return x / 1000, y / 1000, z / 1000


def quad(frame, u, v):
    return tuple((1-v)*((1-u)*a + u*b) + v*((1-u)*d + u*c)
                 for a, b, c, d in zip(*frame))


def across(line, y):
    return [(x, y, z) for x, z in line]


def polar(radius, q, y, a=0):
    c, s = math.cos(rad(q)), math.sin(rad(q))
    return 1760 + radius*c - a*s, y, 14230 + radius*s + a*c


def lathe(o, section, count):
    return build(('turn', (1.760, 0, 14.230), (0, 1, 0),
                  [(y/1000, ra/1000) for y, ra in section], count), r.parts[o.name].at)


def strip(bm, a, b):
    for i in range(len(a)):
        bm.faces.new((a[i-1], a[i], b[i], b[i-1]))


def closed_mesh(bm):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if bm.calc_volume(signed=True) < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    m = bpy.data.meshes.new('formed')
    bm.to_mesh(m)
    bm.free()
    return m


def filter_card(o):
    r.body(o)
    # Fold the edges back on both sides. Two rebates leave a central sealing
    # bead at the original outside dimensions, clear of the drawer slides.
    edge = [(0, .72), (.72, 0), (7, 0), (7.5, .48), (15, .48), (15.5, 0)]
    rows = [across((inset(IN, e) if e else IN), 1738+d) for d, e in edge]
    rows += [across((inset(IN, e) if e else IN), 1781.4-d) for d, e in reversed(edge)]
    r.swap(o, rings(r, o, rows, metres))

    frame = inset(IN, 14)
    dies = []
    for y, sign, count in [(1781.4, -1, 12), (1738, 1, 11)]:
        # Alternating crests. Continue the entry slope past the face, and
        # soften the last bend into the narrow flat at the root of the fold.
        for i in range(count):
            u = (i + (.5 if sign < 0 else 1))/12
            rows = []
            for depth, half in [(-2, .352), (22.6, .0814), (25.4, .04)]:
                outline = [quad(frame, u+t*half/12, v)
                           for t, v in [(-1, 0), (1, 0), (1, 1), (-1, 1)]]
                rows.append(across(outline, y + sign*depth))
            dies.append(rings(r, o, rows, metres))
        # The four short mitre seams stop inside the lip on either end.
        for a, b in zip(inset(IN, 4.5), inset(IN, 11.2)):
            start, end = Vector(a), Vector(b)
            dx, dz = (end-start).normalized()
            side = Vector((-dz, dx))
            rows = [across([p + t*width*side for p, t in
                            [(start, -1), (end, -1), (end, 1), (start, 1)]],
                           y + sign*depth) for depth, width in [(-2, 2.2), (2.4, .65)]]
            dies.append(rings(r, o, rows, metres))
    r.cut(o, *dies)
    r.holes(o)


def nose(o):
    r.body(o)
    # One pressing from the bore out over the crown and the rolled lip,
    # then back under the dish to the central screw land.
    section = [(1697.3, 4.5), (1697.3, 11.5), (1702.9, 16), (1702.6, 24),
               (1697.3, 46), (1699, 50.5), (1697.3, 54), (1693.3, 54),
               (1693.3, 38.32), (1697.6, 27),
               (1698.6, 18.5), (1693.3, 17.58), (1693.3, 4.5)]
    r.swap(o, lathe(o, section, 28))
    slots = []
    for k in range(7):
        q = 90/7 + k*360/7
        rows = [[polar(ra, q, y, side*w) for ra, side in
                 [(47, -1), (58, -1), (58, 1), (47, 1)]]
                for y, w in [(1695.8, 3), (1702, 5.5)]]
        slots.append(rings(r, o, rows, metres))
    r.cut(o, *slots)
    r.holes(o)


def guard(o):
    r.body(o)
    r.cut(o, r.solid('box', 1.55, 1.97, 1.570, 1.5785, 14.02, 14.44, on=o))

    def crown(ra):
        return 1576 - 8*(1-((ra-85)/103)**2)

    hoops = []
    for ra in (85, 119, 153, 188):
        wire = 2.2 if ra == 188 else 2
        profile = [(crown(ra) + wire*math.cos(rad(j)), ra + wire*math.sin(rad(j)))
                   for j in range(0, 360, 60)]
        hoops.append(lathe(o, profile, 36 if ra == 188 else 30))

    # Bent bridge from the two middle hoops to the existing bayonet stop.
    # Only the original hook projects forwards into the path of the arms.
    straps, spokes = [], []
    strap = [(118, crown(119)-1.5), (156, crown(153)-1.5),
             (156, 1579.5), (146, 1579.5), (118, crown(119)+1.5)]
    for q in range(0, 360, 90):
        straps.append(rings(r, o, [[polar(ra, q+52, y, a) for ra, y in strap]
                                   for a in (-4, 4)], metres))
        rows = [[polar(ra, q, crown(ra)-3 + 2*math.cos(rad(j)), 2*math.sin(rad(j)))
                 for j in range(0, 360, 60)] for ra in (81, 102, 119, 136, 153, 170, 189.5)]
        spokes.append(rings(r, o, rows, metres))
    r.join(o, *straps)
    r.join(o, *hoops)
    r.join(o, *spokes)
    r.holes(o)


def coil(o):
    r.body(o)
    # Four turns with a full-width final shoulder against the iron tooth.
    turns = [(36.5, .9), (37.24, 0), (37.88, .86), (38.48, 0),
             (39.15, 0), (39.86, .93), (40.72, 0),
             (41.55, .95), (42.2, 0), (43.3, 0), (44.7, 1)]
    rows = []
    for ra, e in turns:
        corner = 2.4 - .7*e
        row = []
        for k, (sy, sz) in enumerate([(1, 1), (-1, 1), (-1, -1), (1, -1)]):
            for j in range(4):
                t = rad(90*k + 30*j)
                row.append((1760+ra, 1535 + sy*(28-e-corner) + corner*math.cos(t),
                            14230 + sz*(11-e-corner) + corner*math.sin(t)))
        rows.append(row)
    r.swap(o, rings(r, o, rows, metres))
    r.holes(o)


def stone_mesh(o):
    r.body(o)
    # Clip alternate rows on the boundary to leave half diamonds at the rim.
    frame = inset(IN, 17)
    holes = []
    for j in range(27):
        for i in range(15):
            if (i+j) % 2:
                holes.append([quad(frame, u/14, v/26)
                              for u, v in [(i-1,j), (i,j-1), (i+1,j), (i,j+1)]
                              if 0 <= u <= 14 and 0 <= v <= 26])

    bm = bmesh.new()

    def loop(line, y):
        return [bm.verts.new(r.local(o, metres(x, y, z))) for x, z in line]

    # The perforated field and its frame share vertices at both faces.
    # Turn the edge in without extending into either neighbour's clearance.
    faces = []
    for y, e in [(1781.8, 3.9), (1785.8, 3.2)]:
        outlines = [inset(IN, 12)] + [inset(h, e) for h in holes]
        vertices = [loop(line, y) for line in outlines]
        faces.append(vertices)
        flat = [p for line in vertices for p in line]
        for tri in tessellate_polygon([[Vector((x, z, 0)) for x, z in line]
                                       for line in outlines]):
            bm.faces.new([flat[k] for k in tri])
    for a, b in zip(faces[0][1:], faces[1][1:]):
        strip(bm, a, b)
    hem = [(11.2, 1782.35), (10.4, 1781.8), (1.2, 1781.8), (0, 1783),
           (0, 1784.6), (1.2, 1785.8), (10.4, 1785.8), (11.2, 1785.25)]
    edge = [faces[0][0]] + [loop((inset(IN, e) if e else IN), y) for e, y in hem] + [faces[1][0]]
    for a, b in zip(edge, edge[1:]):
        strip(bm, a, b)
    r.swap(o, closed_mesh(bm))
    r.holes(o)


def spring(o):
    r.body(o)
    path = [Vector(p) for p in inset(IN, 2.05)]

    def section(p, normal, wire, sides):
        row = []
        for j in range(sides):
            angle = 2*math.pi*(j+.5)/sides
            if sides == 8:
                # Flatten the bearing faces equally about the drawer midplane.
                flat = 1.22
                side, depth = [(flat, wire), (wire, flat), (wire, -flat), (flat, -wire),
                               (-flat, -wire), (-wire, -flat), (-wire, flat), (-flat, wire)][j]
            else:
                side, depth = wire*math.sin(angle), wire*math.cos(angle)
            x, z = p + normal*side
            row.append((x, 1735.55 + depth, z))
        return row

    # Each bend has concentric inner and outer arcs. Close the last straight
    # run directly into the first bend so the spring has no cut ends.
    bm = bmesh.new()
    rows = []
    for i, p in enumerate(path):
        prev = (p-path[i-1]).normalized()
        after = (path[(i+1)%4]-p).normalized()
        n = Vector((-prev.y, prev.x))
        angle = math.acos(prev.dot(after))
        bend = min(5, 5/math.tan(angle/2))
        centre = p - prev*(bend*math.tan(angle/2)) + bend*n
        for k in range(6):
            t = math.atan2(n.y, n.x) + k*angle/5
            inward = Vector((math.cos(t), math.sin(t)))
            cross = section(centre-bend*inward, inward, 2.05, 8)
            rows.append([bm.verts.new(r.local(o, metres(*v))) for v in cross])
    for i, row in enumerate(rows):
        strip(bm, rows[i-1], row)
    r.swap(o, closed_mesh(bm))

    tabs = []
    for i, u in [(2, .25), (2, .75), (1, .5), (3, .5)]:
        a, b = path[i], path[(i+1)%4]
        along = (b-a).normalized()
        inward = Vector((-along.y, along.x))
        line = [a.lerp(b, u) + s*along + d*inward for s, d in
                [(-27, .4), (-19, 3), (-14, 14), (-6, 19),
                 (6, 19), (14, 14), (19, 3), (27, .4)]]
        rows = []
        for j, p in enumerate(line):
            tangent = (line[min(j+1, 7)]-line[max(j-1, 0)]).normalized()
            rows.append(section(p, Vector((-tangent.y, tangent.x)), 1.7, 6))
        tabs.append(rings(r, o, rows, metres))
    r.join(o, *tabs)
    r.holes(o)


r.shape('879-H', filter_card)
r.shape('878-C', nose)
r.shape('879-B', guard)
r.shape(871, coil)
r.shape('879-G', stone_mesh)
r.shape('879-J', spring)
r.finish(budgets={'CH-878-C': 1000, 'CH-879-G': 4600, 'CH-879-H': 1100, 'CH-879-J': 1100},
         grow={'CH-879-B': .012, 'CH-879-J': .024})
