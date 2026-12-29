"""Pressed brow. Dimensions in mm above the 16.500 m datum."""
import sys
sys.path.insert(0, 'models/head/src')
from head import *
from math import hypot

r = Run('head_brow')
r.plain(221, 'calm band', '+Y -Y +X -X')
r.plain(222, 'flat vinyl marker', '+Y -Y')
r.as_drawn(222, 'a flat marker')

# Intersect offset planes at each station. The corner runs from the
# drawn side seam to the exact front plane at the foot.
k = 75 / (935.956 - 814.5)
length = hypot(1, k)


def point(station, depth, z):
    side = 930 - .12*z
    front = 1000 - .30*z - depth
    corner = side + k*(810 - .30*z) - length*depth
    if isinstance(station, int) and station <= 130:
        x = station
        y = front - .08*x
    elif station in ('front', 'cheek'):
        x = (corner - k*front)/(1 - .08*k)
        y = front - .08*x
        if station == 'front':
            x -= 4.12
            y += .08*4.12
        else:
            x += k*4.12/length
            y -= 4.12/length
    else:
        x = side - depth
        y = (corner - x)/k
        if station == 'temple':
            x -= k*4.16/length
            y += 4.16/length
        elif station == 'side':
            y -= 4.16
        else:
            y = station
    return x, y, z


def section(s):
    rise = 1 - s/856.8 if isinstance(s, int) and s <= 130 else 0
    bottom = -15 + 26*rise
    top = 375 + 4*rise
    outer, inner = (0, 0) if s in (0, 80) else (8, 2)
    end = {501: 5, 503: 3}.get(s, 0)
    lip = 45
    if s in (501, 503, 506, 515):
        lip = 30
    # Keep the two mitres on their respective bevel planes even at
    # the last station, where the end bevel takes away 5 mm.
    return [point(s, d, z) for d, z in [
        (18, bottom), (end, bottom + (18-end)*.96),
        (end, top - (outer-end)*.96), (outer, top),
        (14-inner, top), (14, top-inner),
        (14, 120), (14, bottom+14), (lip, bottom+14),
        (lip, bottom+4), (lip-4, bottom)]]


def mesh(o, strips, caps=()):
    vertices, faces, indices = [], [], {}

    def index(p):
        x, y, z = p
        if p not in indices:
            indices[p] = len(vertices)
            vertices.append(r.local(r['221'], (x/1000, y/1000, 16.5 + z/1000)))
        return indices[p]

    def add(points):
        face = tuple(dict.fromkeys(index(p) for p in points))
        if len(face) >= 3:
            faces.append(face)

    for rings in strips:
        for a, b in zip(rings, rings[1:]):
            for i in range(len(a)):
                add((a[i-1], a[i], b[i], b[i-1]))
    for cap in caps:
        add(cap)
    o.clear_geometry()
    o.from_pydata(vertices, [], faces)
    bm = bmesh.new()
    bm.from_mesh(o)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    bm.to_mesh(o)
    bm.free()


def shell(o):
    strips, caps = [], []
    for sign in (-1, 1):
        def mirror(points):
            return [(sign*x, y, z) for x, y, z in points]

        main = [mirror(section(s)) for s in
                (0, 80, 115, 'front', 'cheek', 'temple', 'side', 601, 515)]
        strips.append(main)
        # The last 14 mm of the foot turns up to the arm clearance.
        rear = []
        for station in (515, 506, 503, 501):
            profile = section(station)
            if station == 501:
                profile[5] = profile[4]
                profile[6] = point(station, 12, 120)
            profile[7] = point(station, 30, 120)
            rear.append(mirror(profile))
        strips.append(rear)
        caps.extend([rear[-1], [main[-1][6], main[-1][7], main[-1][8], rear[0][7]]])
    mesh(o.data, strips, caps)


def window(o, sections):
    # Follow both planes across the centre fold. Each section gives
    # depth into the wall, half width and half height.
    tool = r.solid('box', -.1, .1, .88, .96, 16.7, 16.8, on=o)
    rings = []
    for d, w, h in sections:
        rings.append([(x, 1000-.08*abs(x)-.30*z-d, z)
                      for x, z in ((-w, 240-h), (0, 240-h), (w, 240-h),
                                   (w, 240+h), (0, 240+h), (-w, 240+h))])
    mesh(tool, [rings], [rings[0], rings[-1]])
    return tool


def brow(o):
    shell(o)
    r.join(o, window(o, [(12, 102, 30), (22, 102, 30)]))
    r.holes(o)
    r.cut(o, window(o, [(-3, 96, 24), (4, 89, 17)]))
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
    bm.to_mesh(o.data)
    bm.free()
    for side in (-1, 1):
        r.row(o, (.740*side, .933, 16.527), (.050*side, .982, 16.547), step=.14)
        r.row(o, (.720*side, .839, 16.845), (.200*side, .880, 16.847), step=.14)
        r.row(o, (.927*side, .550, 16.525), (.927*side, .760, 16.525), step=.10)
        r.row(o, (.889*side, .550, 16.845), (.889*side, .660, 16.845), step=.10)


def marker(o):
    bm = bmesh.new()
    bm.from_mesh(o.data)
    outer = max(bm.faces, key=lambda f: f.normal.y)
    bmesh.ops.bevel(bm, geom=list(outer.edges), offset=.0003, segments=1,
                    affect='EDGES')
    bm.to_mesh(o.data)
    bm.free()


r.shape(221, brow)
r.shape(222, marker)
r.finish(grow={'HD-221': .034})
