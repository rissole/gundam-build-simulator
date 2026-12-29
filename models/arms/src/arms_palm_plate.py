"""Palm forgings. Layout and cutter dimensions in arm millimetres."""
import sys
import math
sys.path.insert(0, 'models/arms/src')
from arms import *

r = Run('arms_palm_plate')


def forging(o, width, widen=()):
    r.body(o)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.dissolve_limit(bm, angle_limit=.001, verts=list(bm.verts), edges=list(bm.edges))
    bm.normal_update()
    edges = [e for e in bm.edges if e.is_convex and e.calc_face_angle() > .1]
    bmesh.ops.bevel(bm, geom=edges, offset=width*.001, segments=1, affect='EDGES')
    # Widen selected facets by extending their setbacks along the original faces.
    origin = r.local(o, Vector((0, 0, 0)))
    for v in bm.verts:
        x, y, z = (v.co-origin)*1000
        for axis, planes, extra, region in widen:
            if region(x, y, z):
                for plane in planes:
                    d = (x, y, z)[axis]-plane
                    if abs(abs(d)-width) < .01:
                        v.co[axis] += math.copysign(extra*.001, d)
    bmesh.ops.triangulate(bm, faces=list(bm.faces))
    bm.to_mesh(o.data)
    bm.free()
    o.data.update()


def cutter(o, axis, sections, closed=False):
    bm = bmesh.new()
    loops = []
    for plane, contour in sections:
        loop = []
        for u, v in contour:
            xyz = [u, v]
            xyz.insert(axis, plane)
            loop.append(bm.verts.new(r.local(o, Vector(xyz)*.001)))
        loops.append(loop)
    if closed:
        loops.append(loops[0])
    else:
        bm.faces.new(loops[0])
        bm.faces.new(loops[-1])
    for a, b in zip(loops, loops[1:]):
        for i in range(len(a)):
            bm.faces.new((a[i-1], a[i], b[i], b[i-1]))
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    mesh = bpy.data.meshes.new('Draft')
    bm.to_mesh(mesh)
    bm.free()
    tool = bpy.data.objects.new('Draft', mesh)
    bpy.context.collection.objects.link(tool)
    r.cut(o, tool)


def field(o, axis, face, depth, a, b, c, d, radius=12, boss=0):
    steps = 4 if face in (-5800, -5824) else 6
    def profile(t):
        points = []
        for i, (u, v) in enumerate(((b-radius, d-radius), (a+radius, d-radius),
                                    (a+radius, c+radius), (b-radius, c+radius))):
            for j in range(steps+1):
                angle = (i+j/steps)*math.pi/2
                points.append((u+(radius-t)*math.cos(angle), v+(radius-t)*math.sin(angle)))
            # Tangencies where the rib wraps the blind tapped hole.
            if (boss == 1 and i == 2) or (boss == -1 and i == 0):
                for j in range(9):
                    angle = math.pi/2 + boss*(4-j)*math.pi/12
                    points.append((321+(20+t)*math.cos(angle), 39+boss*(20+t)*math.sin(angle)))
        return points
    cutter(o, axis, [(face-depth/2, profile(-1)), (face+depth, profile(2))])


def ring(o, face, depth, inner, outer, count):
    def circle(radius):
        return [(radius*math.cos(i*math.tau/count), radius*math.sin(i*math.tau/count))
                for i in range(count)]
    cutter(o, 2, [(face-depth/2, circle(inner-1)), (face-depth/2, circle(outer+1)),
                  (face+depth, circle(outer-2)), (face+depth, circle(inner+2))], True)


def wrist(o):
    all_edges = lambda x,y,z: True
    forging(o, 3, [
        (0, (-355, -320, -220, 405), 2, all_edges),
        (1, (480, -470, 420), 2, all_edges),
        (2, (-5800, -5824), 2, lambda x,y,z: x < 436 and y > -546),
        (2, (-5865,), 2, lambda x,y,z: -499 < y < 449)])
    ring(o, -5800, -5, 230, 248, 80)
    ring(o, -5824, 5, 50, 110, 48)
    for lo, hi, sign in [(-236, 29, -1), (49, 240, 1)]:
        field(o, 2, -5800, -7, 262, 404, lo, hi, boss=sign)
    for face, depth, a, b, c, d in [(-5800,-7,-338,-262,-240,330),
                                    (-5824,5,-335,-225,-225,335)]:
        for lo, hi in [(c,37), (53,d)]:
            field(o, 2, face, depth, a, b, lo, hi)
    for start, lo, hi in [(-330,-512,-446), (-205,402,462)]:
        for a, b in [(start,-98), (-82,172), (188,410)]:
            field(o, 2, -5800, -5, a, b, lo, hi)
    for a, b in [(110,247), (263,400)]:
        field(o, 2, -5824, 5, a, b, 108, 240)
    r.holes(o)
    r.paint(o, 'K.Steel', lambda p,n: (n.z > .999 and p.z > -5.8001 and
                                       math.hypot(p.x,p.y) < .231) or
            (abs(n.z) < .01 and math.hypot(p.x,p.y) < .031) or
            (p.z < -5.8241 and abs(n.y) > .999 and (p.y < -.4999 or p.y > .4499)))


def post_seats(p, n):
    return ((n.z > .999 and p.z > -5.8241) or
            (n.z < -.999 and p.z < -6.3499) or
            (n.x > .999 and p.x > .4399))


def thumb(o):
    # The three edges meeting at the bench shoe retain the smaller break.
    forging(o, 3, [
        (0, (-235,440), 1, lambda x,y,z: y >= 449),
        (1, (450,480), 1, lambda x,y,z: True),
        (2, (-6350,-5824), 1, lambda x,y,z: True),
        (0, (-230,210), 1, lambda x,y,z: y < 449 and (x < 0 or (y > 265 and z > -6128))),
        (1, (260,), 1, lambda x,y,z: x < 205 and z > -6128),
        (2, (-6132,-5868), 1, lambda x,y,z: z > -6000 or (x < 205 and y > 265))])
    for face, depth in [(450,6)]:
        field(o, 1, face, depth, 389,426,-6230,-5975,7)
        field(o, 1, face, depth, 225,395,-5946,-5876)
        field(o, 1, face, depth, 268,395,-6316,-6262)
    field(o, 1, 450, 6, -221,-189,-6320,-6150,7)
    for a, b in [(-212,-10), (6,192)]:
        field(o, 2, -6132, 10, a,b,298,438)
        field(o, 2, -5868, -5, a,b,275,412)
    for lo, hi in [(-6095,-6008), (-5992,-5892)]:
        field(o, 1, 260, 8, -8,120,lo,hi)
    for lo, hi in [(-6112,-6008), (-5992,-5888)]:
        field(o, 0, 210, -12, 298,438,lo,hi)
    r.holes(o)
    r.paint(o, 'K.Steel', lambda p,n: post_seats(p,n) or
            (abs(n.y) < .01 and math.hypot(p.x+.040,p.z+6) < .018 and p.y < .286))


def heel(o):
    forging(o, 4)
    # The cover beds against the entire outside rim of the post.
    field(o, 1, -500, -6, -196,280,-6314,-6284,7)
    for lo, hi in [(-6170,-6033), (-6017,-5880)]:
        field(o, 1, -500, -7, -322,-150,lo,hi)
    for lo, hi in [(-6280,-6113), (-6097,-5930)]:
        field(o, 1, -500, -7, 318,424,lo,hi)
    field(o, 0, -335, -5, -486,-449,-6170,-5880,7)
    r.holes(o)
    r.paint(o, 'K.Steel', lambda p,n: post_seats(p,n) or (n.x < -.999 and p.x < -.3649))


r.shape(621, wrist)
r.shape(623, thumb)
r.plain(622, 'AR-643 bears on the post rim', '-Y')
r.plain(623, 'AR-644 and the thumb flange bear on the post', '+Y')
r.shape(622, heel)
r.finish()
