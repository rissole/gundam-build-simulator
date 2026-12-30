"""Palm frame. Layouts in arm millimetres, depths positive into the stock."""
import sys
import math
sys.path.insert(0, 'models/arms/src')
from arms import *

r = Run('arms_palm_frame')


def stock(o, width, bracket=False):
    r.body(o)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bm.normal_update()
    bmesh.ops.dissolve_limit(bm, angle_limit=0.0001, verts=list(bm.verts),
                             edges=list(bm.edges))
    bm.normal_update()
    corners = [v.co.copy() for v in bm.verts]
    edges = [e for e in bm.edges if e.is_convex and e.calc_face_angle(0) > .4]
    bmesh.ops.bevel(bm, geom=edges, offset=width/1000, segments=1, affect="EDGES", clamp_overlap=False)
    if bracket:
        # Keep the shoe land at 3, then flare to 4 over the next 10 mm.
        y0 = r.local(o, (0, .245, 0))[1]
        for y in (y0, y0+.01):
            bmesh.ops.bisect_plane(bm, geom=list(bm.edges)+list(bm.faces),
                                   plane_co=(0,y,0), plane_no=(0,1,0), dist=1e-7)
        for v in bm.verts:
            if v.co.y < y0+.005:
                continue
            corner = min(corners, key=lambda p: (v.co-p).length_squared)
            delta = v.co-corner
            if abs(v.co.y-y0-.01) < .00001:
                delta.y = 0
            v.co += delta/3
    bmesh.ops.triangulate(bm, faces=list(bm.faces))
    bm.to_mesh(o.data)
    o.data.update()
    bm.free()


def rectangle(a, b, c, d):
    return [(a, c), (b, c), (b, d), (a, d)]


def pocket(o, side, level, outline, depth, radius=10, steps=3, draft=2):
    """Round each vertex about a fixed centre. Extend the taper past the face."""
    if callable(side):
        project = side
    else:
        axis = 'XYZ'.index(side[1])
        def project(u, v, h):
            point = [u, v]
            point.insert(axis, level + (h if side[0] == '-' else -h))
            return point

    points = list(map(Vector, outline))
    rings = [[], []]
    for i, point in enumerate(points):
        a = (points[i-1] - point).normalized()
        b = (points[(i+1) % len(points)] - point).normalized()
        sign = 1 if a.cross(b) < 0 else -1
        center = point + (a+b).normalized() * (sign*radius/math.sin(a.angle(b)/2))
        angle = math.atan2(a.x, -a.y) if sign > 0 else math.atan2(-a.x, a.y)
        for j in range(steps+1):
            theta = angle + sign*(math.pi-a.angle(b))*j/steps
            ray = Vector((math.cos(theta), math.sin(theta)))
            for ring, h in zip(rings, (-1, depth)):
                u, v = center + ray*(radius-sign*draft*h/depth)
                ring.append(r.local(o, tuple(t/1000 for t in project(u, v, h))))

    n = len(rings[0])
    faces = [list(reversed(range(n))), list(range(n, 2*n))]
    for i in range(n):
        k = (i+1) % n
        faces.append((i, k, k+n, i+n))
    mesh = bpy.data.meshes.new('Draft')
    mesh.from_pydata(rings[0]+rings[1], [], faces)
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bmesh.ops.triangulate(bm, faces=list(bm.faces))
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    r.cut(o, mesh)


def rail(o, back):
    stock(o, 3)
    left, right = (290, 440) if back else (-80, 40)
    span = (314, 412) if back else (-58, 18)
    for lo, hi in [(-490,-396), (-364,-198), (-182,-16), (16,182),
                   (198,364), (396,432), (494,546)]:
        pocket(o, '+Z', -6350, rectangle(*span, lo, hi), 16 if lo < 396 else 4)
    for side, x in [('-X', left), ('+X', right)]:
        if not back and side == '-X':
            continue  # the palm fold beds on this face
        guard = back and side == '+X'
        bays = ([(-335,-198), (-182,-45), (45,182), (198,335)] if guard else
                [(-484,-206), (-190,-45), (45,190), (206,434)])
        for lo, hi in bays:
            pocket(o, side, x, rectangle(lo, hi, -6396, -6364), 12 if guard else 8, 6, 2)
    ends = (306, 424) if back else (-66, 26)
    pocket(o, '+Y', 560, rectangle(*ends, -6396, -6364), 8, 6)
    if back:
        for lo, hi in [(-490,-396), (-364,-198), (-182,-32),
                       (32,182), (198,364), (396,432)]:
            pocket(o, '-Z', -6410, rectangle(396,426,lo,hi), 4, 6, 2)
    r.holes(o)
    r.paint(o, 'K.Steel', lambda at, n: n[2] < -.999 and abs(at[2]+6.410) < .0001)


def back_rail(o):
    rail(o, True)


def inner_rail(o):
    rail(o, False)


def knuckle(o):
    stock(o, 4)
    for lo, hi in [(-545,-428), (-412,-295)]:
        pocket(o, '+Z', -6410, rectangle(136,276,lo,hi), 14, 12, 4)
    for lo, hi in [(-545,-488), (-438,-402)]:
        pocket(o, '+Z', -6410, rectangle(43,120,lo,hi), 12, 9)
    pocket(o, '+Z', -6410, rectangle(-106,-83,-545,-295), 4, 6)
    foot = [(252,-545), (310,-545), (310,-466), (350,-466),
            (350,-374), (310,-374), (310,-295), (252,-295)]
    pocket(o, '-Z', -6500, foot, 12)
    for side, y in [('-Y',-559), ('+Y',-281)]:
        for lo, hi in [(10,182), (198,350)]:
            pocket(o, side, y, rectangle(lo,hi,-6478,-6434), 12)
    for lo, hi in [(-535,-428), (-412,-305)]:
        pocket(o, '+X', 380, rectangle(lo,hi,-6488,-6424), 12)
    k = math.sqrt(2)
    def nose(u, y, h):
        return ((u+h)/k, y, -6530+(h-u)/k)
    pocket(o, nose, None, rectangle(-100*k,-44*k,-540,-300), 8)
    r.holes(o)
    r.paint(o, 'K.Steel', lambda p,n: n[2] < -.999 and abs(p[2]+6.500) < .0001)


def gusset(o):
    stock(o, 3, bracket=True)
    panel = [(-350,259), (-247,259), (-247,422), (-350,319)]
    for side, z in [('+Z',-5870), ('-Z',-6164)]:
        pocket(o, side, z, panel, 10, 10, 6)
    k = math.sqrt(2)
    def slope(u, z, h):
        return ((u+h)/k, 690+(u-h)/k, z)
    for lo, hi in [(-5940,-5896), (-6138,-6026)]:
        pocket(o, slope, None, rectangle(-340*k,-258*k,lo,hi), 10, 10, 6)
    pocket(o, '-X', -365, rectangle(259,314,-6048,-5953), 8, 10, 6)
    r.holes(o)
    r.paint(o, 'K.Steel', lambda p,n: n[0] > .999 and abs(p[0]+.230) < .0001)


def socket_bar(o):
    stock(o, 2.5)
    for side, x, depth in [('+X',296,8), ('-X',245,6)]:
        for y in (-292.5,-237.5,-72.5,-17.5):
            pocket(o, side, x, rectangle(y-7,y+7,-5924,-5876), depth, 4, 3)
    pocket(o, '+X', 296, rectangle(-300,-5,-5848,-5834), 4, 4)
    pocket(o, '+X', 343, rectangle(20,55,-5900,-5840), 6, 6)
    for side, y in [('+Y',65), ('-Y',10)]:
        pocket(o, side, y, rectangle(306,331,-5900,-5840), 8, 6)
    r.holes(o)


r.plain(627, 'the knuckle blocks bear here', '-Z')
r.shape(627, back_rail)
r.plain(626, 'knuckle blocks and palm fold bear here', '-Z -X')
r.shape(626, inner_rail)
r.plain(628, 'the finger foot bears here', '-Z')
r.shape(628, knuckle)
r.plain(640, 'the thumb post bears here', '+X')
r.plain(640, 'the bench holds the sole', '-Y')
r.shape(640, gusset)
r.plain(629, 'the bench holds this flank', '-X')
r.shape(629, socket_bar)
r.finish(budgets={627:3200, 626:2600, 628:2200, 640:1400, 629:3000})
