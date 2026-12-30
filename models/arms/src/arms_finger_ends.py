import sys
sys.path.insert(0, 'models/arms/src')
from arms import *
import math

r = Run('arms_finger_ends')
r.plain(555, 'the sole that lies on the palm', '+Z')
r.plain(550, 'the quadrant bears there', '-Z')


def split(o):
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
    bm.to_mesh(o.data)
    bm.free()


def recess(o, axis, loops, closed=False):
    """Loft section rings in mm. Close the profile itself for a turned groove."""
    bm = bmesh.new()
    rings = []
    for w, outline in loops:
        ring = []
        for u, v in outline:
            xyz = (u, w, v) if axis == 'y' else (u, v, w)
            ring.append(bm.verts.new(r.local(o, Vector(xyz)*.001)))
        rings.append(ring)
    if closed:
        rings.append(rings[0])
    else:
        bm.faces.new(rings[0])
        bm.faces.new(rings[-1])
    for a, b in zip(rings, rings[1:]):
        for i in range(len(a)):
            bm.faces.new((a[i-1], a[i], b[i], b[i-1]))
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    mesh = bpy.data.meshes.new('core')
    bm.to_mesh(mesh)
    bm.free()
    tool = bpy.data.objects.new('core', mesh)
    bpy.context.collection.objects.link(tool)
    split(o)
    r.cut(o, tool)


def field(o, axis, face, depth, x0, x1, v0, v1, radius, steps=6):
    def outline(shrink):
        for k, (x, v) in enumerate(((x1-radius, v1-radius), (x0+radius, v1-radius),
                                    (x0+radius, v0+radius), (x1-radius, v0+radius))):
            for i in range(steps+1):
                a = (k + i/steps)*math.pi/2
                yield x+(radius-shrink)*math.cos(a), v+(radius-shrink)*math.sin(a)
    recess(o, axis, [(face-math.copysign(1, depth), outline(-2/abs(depth))),
                     (face+depth, outline(2))])


def groove(o, face, side):
    def circle(radius):
        for i in range(24):
            a = math.tau*i/24
            yield 60+radius*math.cos(a), -6600+radius*math.sin(a)
    profile = [(-1, 41), (1.5, 43.5), (6, 43.5),
               (6, 68.5), (1.5, 68.5), (-1, 71)]
    recess(o, 'y', [(face-side*d, circle(rad)) for d, rad in profile], True)


def bevel(o, width, select):
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bm.normal_update()
    bmesh.ops.dissolve_limit(bm, angle_limit=.0005, verts=list(bm.verts), edges=list(bm.edges))
    bm.normal_update()
    origin = Vector(r.local(o, (0, 0, 0)))
    edges = [e for e in bm.edges if e.calc_face_angle_signed(0) > .45
             and select(*(((e.verts[0].co+e.verts[1].co)/2-origin)*1000))]
    bmesh.ops.bevel(bm, geom=edges, offset=width*.001, segments=1, affect='EDGES')
    bm.to_mesh(o.data)
    bm.free()


def wedge(o, axis, lo, hi, u, v, du, dv):
    split(o)
    points = [(u-du, v-dv), (u+2*du, v-dv), (u-du, v+2*dv)]
    r.cut(o, r.solid('prism', [(x*.001, y*.001) for x, y in points],
                     axis, lo*.001, hi*.001, on=o))


def drill(o):
    r.holes(o)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bm.normal_update()
    bmesh.ops.dissolve_limit(bm, angle_limit=.0005, verts=list(bm.verts), edges=list(bm.edges))
    bm.to_mesh(o.data)
    bm.free()
    split(o)


def foot(o):
    r.body(o)
    bevel(o, 1.6, lambda x,y,z: z < -6499)
    bevel(o, 3, lambda x,y,z: -6499 < z < -6451)
    for axis, lo, hi, start, width in [('x', -5, 125, 80, 4), ('x', -5, 125, 200, -2),
                                       ('y', 70, 210, 0, 4), ('y', 70, 210, 120, -4)]:
        wedge(o, axis, lo, hi, start, -6450, width, -abs(width))
    groove(o, 8, -1)
    groove(o, 272, 1)
    field(o, 'z', -6512.5, 3.5, 155, 240, 80, 200, 12, 3)
    field(o, 'y', 80, 10, 14, 106, -6492, -6462, 7, 3)
    field(o, 'y', 200, -10, 14, 58, -6492, -6462, 7, 3)
    split(o)
    drill(o)
    r.paint(o, 'K.Steel', lambda p,n: abs(n.y) > .999 and abs(p.y-.14) > .1319
            and math.hypot(p.x-.06, p.z+6.6) < .0421)


def fingertip(o):
    r.body(o)
    # Break the shoulders up to the rubber rail. The deep hollow is
    # unchanged and both pad lands remain flat through the last stud.
    bevel(o, 2, lambda x,y,z: True)
    for y, sign in ((12, 1), (268, -1)):
        wedge(o, 'x', -40, 170, y, -7800, sign*38, 51)
    split(o)
    drill(o)


def bridge(o):
    r.body(o)
    bevel(o, 1.5, lambda x,y,z: True)
    for z, depth, end in ((-7370, -8, 114), (-7400, 8, 104)):
        for x, y0, y1 in ((5, 48, end), (74, 48, end), (5, 280-end, 232)):
            field(o, 'z', z, depth, x, x+41, y0, y1, 10, 2)
    split(o)
    drill(o)


r.shape(555, foot)
r.shape(562, fingertip)
r.shape(550, bridge)
r.finish()
