"""Upper beam. Dimensions in robot mm, with height on the two dies measured outwards."""
import sys
sys.path.insert(0, 'models/boosters/src')
from boosters import *
from math import acos, atan2, cos, sin, pi, sqrt, hypot, tan

r = Run('boosters_upper_a')
r.relieve(341, 347, 342, 343, 344)


def loft(o, at, sections):
    """A single closed die in parallel sections, including the two ends."""
    verts, faces = [], []
    n = len(sections[0][1])
    for h, line in sections:
        assert len(line) == n
        j = len(verts)
        for u, v in line:
            verts.append(r.local(o, tuple(c / 1000 for c in at(u, v, h))))
        if j:
            for i in range(n):
                k = (i + 1) % n
                faces.append((j-n+i, j-n+k, j+k, j+i))
    faces.extend((list(range(n)), list(range(j, j+n))))
    mesh = bpy.data.meshes.new('die')
    mesh.from_pydata(verts, [], faces)
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.to_mesh(mesh)
    bm.free()
    return mesh


def rect(x, X, z, Z):
    return [(x, z), (X, z), (X, Z), (x, Z)]


def rounded(line, radius, steps, out=0, follow=False):
    """Use concentric arcs for a lip, parallel tangents for long rib returns."""
    area = sum(x*v - z*u for (x, z), (u, v) in zip(line, line[1:]+line[:1]))
    result = []
    for i, (x, z) in enumerate(line):
        def unit(point):
            u, v = point[0]-x, point[1]-z
            d = hypot(u, v)
            return u/d, v/d

        a, b = unit(line[i-1])
        c, d = unit(line[(i+1) % len(line)])
        angle = acos(max(-1, min(1, a*c+b*d)))
        sign = 1 if b*c-a*d > 0 else -1
        rad = radius[i] if isinstance(radius, tuple) else radius
        count = steps[i] if isinstance(steps, tuple) else steps
        # On a long acute corner, a concentric arc would leave a large
        # triangular mass at the knot. Slide the centre along the bisector.
        if follow and sign*area > 0:
            rad -= min(out, 14.6)
        t = rad / tan(angle/2)
        cx, cz = x + a*t + sign*b*rad, z + b*t - sign*a*rad
        start = atan2(sign*a, -sign*b)
        size = rad + (out if sign*area > 0 else -out)
        for k in range(count+1):
            f = start + sign*(pi-angle)*k/count
            result.append((cx+size*cos(f), cz+size*sin(f)))
    return result


def recess(o, at, line, face, floor, radius=12, steps=1, lip=1.25, inset=0):
    # Carry the last facet out beyond the face, so the die never ends on it.
    side = 1 if face > floor else -1
    return loft(o, at, [(floor, rounded(line, radius, steps, -lip-inset)),
                        (face-side*lip, rounded(line, radius, steps, -inset)),
                        (face+side, rounded(line, radius, steps, lip+1-inset))])


def bottom(x):
    return 14020 - 170*max(0, abs(x)-1050)/1450


def top(x):
    return 14240 - 190*max(0, abs(x)-1050)/1450


def band(a, b, margin, clip=0):
    # One vertex on each edge at the change of slope.
    bends = [x for x in (-1050, 1050) if a < x < b]
    xs = [a+clip] + bends + [b-clip]
    points = [(x, bottom(x)+margin) for x in xs]
    if clip:
        points += [(b, bottom(b)+margin+clip), (b, top(b)-margin-clip)]
    points += [(x, top(x)-margin) for x in reversed(xs)]
    if clip:
        points += [(a, top(a)-margin-clip), (a, bottom(a)+margin+clip)]
    return points


def rails(o, at, crest):
    """Break the inner and outer arrises on the two raised rail lands.
    Cut straight along each leg of the fold, including across the gaps
    between the drawn runs. The posts end four below these cuts.
    """
    dies = [loft(o, at, [(crest+1.5, band(-2360, 2360, 40.2)),
                         (crest+5, band(-2360, 2360, 36.7))])]
    for edge, sign in [(top, -1), (bottom, 1)]:
        def bevel(margin):
            xs = [-2360, -1050, 1050, 2360]
            return ([(x, edge(x)+sign*margin) for x in xs] +
                    [(x, edge(x)-sign*25) for x in reversed(xs)])
        dies.append(loft(o, at, [(crest+1.5, bevel(17.8)),
                                 (crest+5, bevel(21.3))]))
    r.cut(o, *dies)


def cell(o, at, line, crest, floor, radius=11, steps=2):
    # Quarter-circle return at the foot, followed by draft and a 2.4 mm break.
    root = 11
    profile = [(floor, 0), (floor+root*(1-sqrt(.5)), root*sqrt(.5)),
               (floor+root, root), (crest-2.6, 14.6), (crest+1, 18.2)]
    return loft(o, at, [(h, rounded(line, radius, steps, d, follow=True)) for h, d in profile])


def inside(o, at, front):
    half = 195 if front else 130
    face, floor = (-20, -16) if front else (-12, -9)
    lines = [rect(-half, half, 14050, 14210)]
    spans = [(235, 565)] + ([(640, 800), (960, 1030)] if front else [(640, 1030)])
    bays = [rect(a, b, 14050, 14210) for a, b in spans]
    bays += [band(1075, 1590, 26), band(1650, 2080, 26)]
    for side in (1, -1):
        lines.extend([[(side*x, z) for x, z in line] for line in bays])
    r.cut(o, *[loft(o, at, [(floor, rounded(line, 14, 1, -1.5)),
                            (face-1, rounded(line, 14, 1))]) for line in lines])


def outer_bays(o, at, front):
    h, floor = (20, -5) if front else (16, -3)
    dies = []
    if front:
        dies.append(cell(o, at, [(1078, 14181), (1078, 14088), (1246, 14159)], h, floor))
    else:
        # Flatten the shoulder below the rubber stop. Leave a bridge of full
        # plate between the two small fields in the foot of this bay.
        saddle = [(1076, 14181), (1076, 14087), (1100, 14096),
                  (1188, 14096), (1246, 14159)]
        # The inside return shrinks as the die opens. Keep its radius
        # greater than the 18.2 mm total offset, even above the part.
        stop = cell(o, at, saddle, h, 0, (11, 11, 26, 16, 11))
        bm = bmesh.new()
        bm.from_mesh(stop)
        bmesh.ops.triangulate(bm, faces=list(bm.faces))
        bm.to_mesh(stop)
        bm.free()
        dies.append(stop)
        dies.append(recess(o, at, rect(1084, 1121, 14104, 14169), 0, -3, 10))
        dies.append(recess(o, at, [(1182, 14158), (1182, 14105), (1227, 14153)],
                           0, -3, 10))
    dies.append(cell(o, at, [(1510, 14021), (1332, 14139), (1153, 14063)], h, floor))
    left = [(1433, 14135), (1594, 14028), (1594, 14113)]
    right = [(1955, 13969), (1646, 14091), (1646, 14005)]
    if front:
        # Leave the nut seat and the breaks between the two short posts.
        dies += [recess(o, at, poly, 0, floor, 12, 2) for poly in (left, right)]
    else:
        dies += [cell(o, at, poly, h, floor) for poly in (left, right)]
    dies.append(cell(o, at, [(1799, 14087), (2099, 13968), (2099, 14047)], h, floor))
    # The two eye dowels land on the same broad face.
    dies.append(recess(o, at, rect(2194, 2246, 13938, 14032), 0, floor, 11, 2))
    r.cut(o, *dies)


def remove_chips(o):
    """Discard any detached swarf left by the cuts across the diagonal feet."""
    bm = bmesh.new()
    bm.from_mesh(o.data)
    unseen = set(bm.verts)
    chips = []
    while unseen:
        first = unseen.pop()
        group, stack = [first], [first]
        while stack:
            v = stack.pop()
            for edge in v.link_edges:
                w = edge.other_vert(v)
                if w in unseen:
                    unseen.remove(w)
                    stack.append(w)
                    group.append(w)
        if max(v.co.x for v in group) - min(v.co.x for v in group) < .05:
            chips.extend(group)
    if chips:
        bmesh.ops.delete(bm, geom=chips, context='VERTS')
        bm.to_mesh(o.data)
    bm.free()


def rear(o):
    r.body(o)
    rails(o, lambda x, z, h: (x, -1700-h, z), 16)
    for side in (1, -1):
        def at(x, z, h):
            return side*x, -1700-h, z

        bays = [
            [(303, 14185), (303, 14098), (442, 14185)],
            [(504, 14075), (504, 14162), (365, 14075)],
            [(647, 14185), (647, 14099), (759, 14185)],
            [(966, 14075), (833, 14176), (702, 14075)],
            [(908, 14185), (1024, 14096), (1024, 14185)]]
        r.cut(o, *[cell(o, at, line, 16, -3) for line in bays])
        outer_bays(o, at, False)
        r.cut(o, recess(o, at, rect(26, 103, 14075, 14185), 0, -3, 12, 2))
        # Narrow tool runout around the cleat, outside its bearing area.
        pad = rect(130, 210, 14060, 14200)
        groove = loft(o, at, [(-1, rounded(pad, 6, 1, 3)), (1, rounded(pad, 6, 1, 5))])
        boolean(groove, [loft(o, at, [(-2, rounded(pad, 6, 1, 2)),
                                     (1, rounded(pad, 6, 1, -1))])], 'DIFFERENCE')
        r.cut(o, groove)
    inside(o, at, False)
    remove_chips(o)
    r.holes(o)
    r.paint(o, 'K.Steel', lambda p, n: n.y < -.999 and .130 <= abs(p.x) <= .210
            and 14.060 <= p.z <= 14.200 and abs(p.y+1.7) < .0001)


def front(o):
    r.body(o)
    rails(o, lambda x, z, h: (x, -1510+h, z), 20)
    for side in (1, -1):
        def at(x, z, h):
            return side*x, -1510+h, z

        bays = [
            [(140, 14075), (26, 14162), (26, 14075)],
            [(82, 14185), (196, 14098), (196, 14185)],
            [(388, 14075), (248, 14165), (248, 14075)],
            [(314, 14185), (454, 14095), (454, 14185)]]
        r.cut(o, *[cell(o, at, line, 20, -5) for line in bays])
        r.cut(o, *[recess(o, at, rect(a, b, 14075, 14185), 0, -5, 12, 2)
                   for a, b in [(506, 572), (628, 682)]])
        outer_bays(o, at, True)
    inside(o, at, True)
    r.holes(o)
    # Mill the post feet back to the hook bearing limits.
    for a, b in [(.720, 1.040), (-1.040, -.720)]:
        r.cut(o, r.solid('box', a, b, -1.510, -1.480, 14.01, 14.25, on=o))
    # Split just the bearing face at the limits of the milled hook seats.
    bm = bmesh.new()
    bm.from_mesh(o.data)
    for x in (-1040, -720, 720, 1040):
        point = r.local(o, (x/1000, -1.51, 14.13))
        flat = [f for f in bm.faces if f.normal.y > .999 and
                abs(f.verts[0].co.y - point[1]) < .00001]
        edges = {edge for f in flat for edge in f.edges}
        bmesh.ops.bisect_plane(bm, geom=flat+list(edges), dist=.000001,
                              plane_co=point, plane_no=(1, 0, 0))
    bm.to_mesh(o.data)
    bm.free()
    o.data.update()
    r.paint(o, 'K.Steel', lambda p, n: n.y > .999 and .720 <= abs(p.x) <= 1.040
            and abs(p.y+1.510) < .0001)


def middle_flange(o):
    r.body(o)
    def at(x, y, z):
        return x, y, z

    lines = [rect(-195, 195, -1675, -1568)]
    for s in (1, -1):
        for x, X, end in [(245, 535, -1568), (590, 672, -1580),
                          (728, 818, -1580), (942, 1035, -1580)]:
            lines.append(rect(s*x, s*X, -1675, end))
    for face, floor in [(14032, 14029), (14020, 14023)]:
        sign = 1 if face > floor else -1
        r.cut(o, *[loft(o, at, [(floor, rounded(line, 13, 1, -1)),
                                (face+sign, rounded(line, 13, 1))]) for line in lines])
    r.holes(o)


def outer_flange(o):
    r.body(o)
    angle = atan2(190, 1450)
    c, s = cos(angle), sin(angle)

    def at(t, y, h):
        return 1056+c*t+s*h, y, top(1056)-s*t+c*h

    # The upper ledge takes the cable clips. Keep it continuous at the tabs.
    for face, floor, y in [(0, -3, -1632), (-12, -9, -1672)]:
        dies = []
        for a, b in [(35, 335), (365, 675), (705, 1010)]:
            line = rect(a, b, y, -1546)
            sign = 1 if face == 0 else -1
            dies.append(loft(o, at, [(floor, rounded(line, 14, 5, -1.2)),
                                     (face-sign*0.4, rounded(line, 14, 5, -.4)),
                                     (face+sign, rounded(line, 14, 5, 1))]))
        r.cut(o, *dies)
    r.holes(o)


def diaphragm(o):
    # One outline around both webs and the circular barrel. The centre of
    # the R2.6 return is 21.5 from the bore. Ease the barrel into the web
    # within the diameter of the drawn ends, including the approach to the plate.
    def profile(trim):
        side = [(8-trim, -75+trim), (10-trim, -73+trim)]
        rise = sqrt(21.5**2 - 12.6**2)
        theta = atan2(rise, 12.6)
        for j in range(4):
            f = pi-theta*j/3
            side.append((12.6+(2.6+trim)*cos(f), -rise+(2.6+trim)*sin(f)))
        for j in range(1, 10):
            f = theta*(j/5-1)
            side.append(((18.9-trim)*cos(f), (18.9-trim)*sin(f)))
        side.extend([(x, -z) for x, z in reversed(side[:6])])
        return side + [(-x, -z) for x, z in side]

    def along(x, z, y):
        return 600+x, y, 14130+z

    r.swap(o, loft(o, along, [(-1688, profile(.9)), (-1687.1, profile(0)),
                              (-1530.9, profile(0)), (-1530, profile(.9))]))
    for direction in (1, -1):
        def across(y, z, x):
            return x, y, 14130+direction*z
        window = [(-1672, 32), (-1546, 32), (-1572, 62), (-1646, 62)]
        r.cut(o, loft(o, across, [(x, rounded(window, 8, (4, 4, 2, 2), d))
                                  for x, d in [(588, 3.6), (591.6, 0),
                                               (608.4, 0), (612, 3.6)]]))
    r.holes(o)
    r.paint(o, 'K.Steel', lambda p, n: abs(n.y) > .999 and
            (p.y < -1.6879 or p.y > -1.5301))


r.shape(341, rear)
r.shape(347, front)
r.shape(342, middle_flange)
r.shape(343, outer_flange)
r.shape(344, diaphragm)
r.finish()
