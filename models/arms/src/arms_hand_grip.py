import sys
import math
sys.path.insert(0, 'models/arms/src')
from arms import *

r = Run('arms_hand_grip')


def break_edges(o, width, back=None):
    r.body(o)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    # Exclude studs from the broad edge breaks on the rubber.
    edges = [e for e in bm.edges if e.calc_length() > .012 and
             e.calc_face_angle(0) > .5]
    bmesh.ops.bevel(bm, geom=edges, offset=width / 1000, segments=1,
                    affect='EDGES', profile=.5)
    if back:
        x, small, y, z, half_y, half_z = back
        origin = Vector(r.local(o, (0, 0, 0)))
        # Reduce the rear facet on the rubber without shifting its seat.
        for v in bm.verts:
            p = (v.co - origin) * 1000
            if abs(p.x - x) < .01 or abs(p.x - x + width) < .01:
                for axis, mid, half in ((1, y, half_y), (2, z, half_z)):
                    if abs(abs(p[axis] - mid) - half + width) < .01:
                        v.co[axis] += math.copysign((width - small) / 1000, p[axis] - mid)
            if abs(p.x - x + width) < .01:
                v.co.x += (width - small) / 1000
    if back and back[0] == -105:
        tip = origin.x - .092
        rims = [e for e in bm.edges if all(abs(v.co.x - tip) < .00001 for v in e.verts)
                and e.calc_face_angle(0) > .5]
        bmesh.ops.bevel(bm, geom=rims, offset=.00135, segments=1, affect='EDGES')
    bmesh.ops.triangulate(bm, faces=list(bm.faces))
    bm.to_mesh(o.data)
    bm.free()


def pocket(o, centre, normal, span, height, depth, radius, steps, draft=2):
    # Local axes in the mouth plane. Continue the draft through the surface.
    n = Vector(normal).normalized()
    u = Vector((1, 0, 0) if n.y else (0, 1, 0))
    v = n.cross(u)
    points = []
    for d in (-1, depth):
        rad = radius - draft * d / depth
        for i, (a, b) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
            if not steps:
                p = Vector(centre) + a * (span/2 + rad) * u + b * (height/2 + rad) * v - d * n
                points.append(r.local(o, p / 1000))
                continue
            for j in range(steps + 1):
                angle = math.pi / 2 * (i + j / steps)
                s = a * (span / 2 - radius) + rad * math.cos(angle)
                t = b * (height / 2 - radius) + rad * math.sin(angle)
                p = Vector(centre) + s * u + t * v - d * n
                points.append(r.local(o, p / 1000))
    count = len(points) // 2
    faces = [list(range(count)), list(reversed(range(count, count * 2)))]
    for i in range(count):
        j = (i + 1) % count
        faces.append((i, i + count, j + count, j))
    mesh = bpy.data.meshes.new('draft')
    mesh.from_pydata(points, [], faces)
    tool = bpy.data.objects.new('field', mesh)
    bpy.context.collection.objects.link(tool)
    r.cut(o, tool)


def liner(o):
    break_edges(o, 3)
    for lo, hi in ((-420, -345), (-295, -150), (-84, 67), (117, 185)):
        for z in (-6100, -5960):
            pocket(o, (-365, (lo + hi) / 2, z), (1, 0, 0),
                   hi - lo, 124, 8, 12, 4)
    for y in (-217, -11):
        pocket(o, (-390, y, -6030), (-1, 0, 0), 14, 272, 5, 6, 3)
    r.holes(o)


def palm(o):
    break_edges(o, 5, (-390, 2, -320, -6030, 90, 125))
    for y in (-365, -320, -275):
        pocket(o, (-420, y, -6030), (-1, 0, 0), 9, 218, 7, 4, 1, .5)
    for z in (-6092.5, -6030, -5967.5):
        pocket(o, (-420, -320, z), (-1, 0, 0), 148, 9, 7, 4, 1, .5)
    r.holes(o)


def strip(o):
    break_edges(o, 3, (-105, 1, 140, -6856, 122, 30))
    for y in range(60, 221, 40):
        pocket(o, (-130, y, -6856), (-1, 0, 0), 8, 40, 6, 0, 0, .5)
    r.holes(o)


def sides(o, x, z, width, height, radius):
    for sign in (-1, 1):
        pocket(o, (x, 140 + sign * 125, z), (0, sign, 0),
               width, height, 5, radius, 4)


def slopes(o, lo, hi, mid, half, depth, radius):
    x = (lo + hi) / 2
    for sign in (-1, 1):
        z = mid + sign * (half + x + 41)
        pocket(o, (x, 140, z), (-1, 0, sign),
               156, (hi - lo) * math.sqrt(2), depth, radius, 4)


def first(o):
    break_edges(o, 3)
    sides(o, -72, -6845, 40, 110, 9)
    pocket(o, (-105, 140, -6802), (-1, 0, 0), 208, 32, 4, 7, 4)
    slopes(o, -74, -51, -6844, 135, 4, 7)
    r.holes(o)


def middle(o):
    break_edges(o, 2)
    sides(o, -58.5, -7320, 17, 90, 5)
    slopes(o, -68, -52, -7320, 91, 5, 6)
    r.holes(o)


def thumb(o):
    break_edges(o, 2)
    for sign in (-1, 1):
        pocket(o, (101, 730, -6461 + sign * 48.5), (15, 0, sign * 18),
               216, 8, 3, 3.5, 5, 1)
    r.holes(o)


r.shape(624, liner)
r.plain(624, 'the pads lie on it', '-X')
r.shape(625, palm)
r.plain(625, 'its back lies on the liner', '+X')
r.shape(559, strip)
r.shape(558, first)
r.shape(560, middle)
r.shape(598, thumb)
r.plain(598, 'the thumb cheek bears on -X and the pad covers +X', '-X +X')
r.finish()
