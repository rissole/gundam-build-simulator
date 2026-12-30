import sys
sys.path.insert(0, 'models/arms/src')
from arms import *
import math

r = Run('arms_finger_bones')


def forge(o, offset):
    r.body(o)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    origin = r.local(o, (0, offset*.001, 0))
    bm.normal_update()
    bmesh.ops.dissolve_limit(bm, angle_limit=.001, verts=list(bm.verts), edges=list(bm.edges))
    for size in (6, 3, 1.5):
        bm.normal_update()
        group = []
        for e in bm.edges:
            if e.calc_face_angle_signed(0) < 1.5:
                continue
            a, b = [(v.co-origin)*1000 for v in e.verts]
            x, y, z = (a+b)/2
            width = 1.5
            if abs(y-272) < .01 and abs(abs(x-60)-100) < .01:
                width = 6
            elif abs(y-272) < .01 or abs(a.y-b.y) > 10 or (
                    abs(y-244) < .01 and abs(abs(x-60)-100) < .01):
                width = 3
            if width == size:
                group.append(e)
        bmesh.ops.bevel(bm, geom=group, offset=size*.001, segments=1, profile=.5,
                        affect='EDGES', clamp_overlap=False)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts)>3])
    bm.to_mesh(o.data)
    bm.free()
    o.data.update()


def cutter(o, layers, closed=False):
    """Sections in X and distance down the arm, at successive Y stations."""
    bm = bmesh.new()
    loops = [[bm.verts.new(r.local(o, (x*.001, y*.001, -t*.001)))
              for x, t in points] for y, points in layers]
    if closed:
        loops.append(loops[0])
    else:
        bm.faces.new(loops[0])
        bm.faces.new(loops[-1])
    for a, b in zip(loops, loops[1:]):
        for i in range(len(a)):
            bm.faces.new((a[i-1], a[i], b[i], b[i-1]))
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    tool = bpy.data.objects.new('die', bpy.data.meshes.new('die'))
    bpy.context.collection.objects.link(tool)
    bm.to_mesh(tool.data)
    bm.free()
    return tool


def oval(t, end, radius, n=24):
    def arc(center, start, stop):
        return [(60+radius*math.cos(i*math.tau/n), center+radius*math.sin(i*math.tau/n))
                for i in range(start, stop)]
    if t == end:
        return arc(t, 0, n)
    return arc(end, 0, n//2+1) + arc(t, n//2, n+1)


def groove(o, y, depth, t, inner, outer):
    def circle(radius):
        return oval(t, t, radius, 24 if depth < 0 else 28 if inner == 42 else 32)
    flare = 1.5/abs(depth)
    start = y+math.copysign(1, depth)
    r.cut(o, cutter(o, [(start, circle(inner-flare)), (y-depth, circle(inner+1.5)),
                        (y-depth, circle(outer-1.5)), (start, circle(outer+flare))], True))


def field(o, y, depth, l, h, a, b, frames=()):
    def outline(inset):
        points = []
        for k, (x, t) in enumerate(((h-8,b-8), (l+8,b-8), (l+8,a+8), (h-8,a+8))):
            for i in range(4):
                angle = (3*k+i)*math.pi/6
                points.append((x+(8-inset)*math.cos(angle), t+(8-inset)*math.sin(angle)))
        return points
    die = cutter(o, [(y+math.copysign(1, depth), outline(-2/abs(depth))),
                     (y-depth, outline(2))])
    for t, end, radius in frames:
        boss = cutter(o, [(y+2, oval(t,end,radius-.5)), (y-10, oval(t,end,radius+2.5))])
        r.cut(die, boss)
    r.cut(o, die)


def cheek(o, near, pockets, far=None, plate=None, frames=(), offset=0):
    forge(o, offset)
    groove(o, offset+239.5, 5, near, 36, 66)
    field(o, offset+210, -4, 14, 106, near+45, near+185)
    for left, right in pockets:
        field(o, offset+272, 14, left, right, near+106, near+188)
    if far:
        field(o, offset+272, 8, -22, 142, *plate, frames)
        groove(o, offset+272, 6, far, 42, 70)
        groove(o, offset+244, -4, far, 42, 66)
    r.holes(o)
    if far:
        r.paint(o, 'K.Steel', lambda p, n: n.y > .999 and
                abs(p.y*1000-offset-272) < .01 and math.hypot(p.x*1000-60, p.z*1000+far) < 42.1)


def first(o):
    cheek(o, 6600, [(12,108)], 7120, (6812,6962), [(6843,6843,36), (6911,6911,36)])


def short(o):
    cheek(o, 6600, [(12,108)], 7088.8, (6812,6930), [(6838,6890,30)], 280)


def middle(o):
    cheek(o, 7120, [(12,53), (67,108)], 7520, (7322,7362))


def tip(o):
    cheek(o, 7520, [(12,38), (50,70), (82,108)])


r.shape(551, first)
r.shape(561, short)
r.shape(552, middle)
r.shape(553, tip)
r.finish()
