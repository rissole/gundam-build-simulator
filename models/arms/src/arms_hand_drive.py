import sys
sys.path.insert(0, 'models/arms/src')
from arms import *
from math import cos, sin, pi, hypot

r = Run('arms_hand_drive')


def machine(mesh, operation):
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bm.normal_update()
    operation(bm)
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()


def simplify(bm):
    bmesh.ops.dissolve_limit(bm, angle_limit=.0001, verts=list(bm.verts), edges=list(bm.edges))


def prepare(o, width):
    r.body(o)

    def bevel(bm):
        bmesh.ops.dissolve_limit(bm, angle_limit=.001, verts=list(bm.verts), edges=list(bm.edges))
        bm.normal_update()
        edges = [e for e in bm.edges if e.is_convex and e.calc_face_angle(0) > .6]
        bmesh.ops.bevel(bm, geom=edges, offset=width/1000, segments=1, affect='EDGES')
        bmesh.ops.triangulate(bm, faces=list(bm.faces))

    machine(o.data, bevel)


def cutter(o, axis, sections, closed=False):
    vertices, faces = [], []
    n = len(sections[0][1])
    for w, loop in sections:
        for u, v in loop:
            xyz = [u, v]
            xyz.insert(axis, w)
            vertices.append(r.local(o, tuple(a/1000 for a in xyz)))
    last = len(vertices)-n
    for j in range(0 if closed else n, len(vertices), n):
        prev = j-n if j else last
        for i in range(n):
            k = (i+1) % n
            faces.append((prev+i, prev+k, j+k, j+i))
    if not closed:
        faces.extend([list(range(n)), list(range(last, last+n))])
    mesh = bpy.data.meshes.new('tool')
    mesh.from_pydata(vertices, [], faces)
    machine(mesh, lambda bm: bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces)))
    r.cut(o, mesh)


def field(o, axis, face, direction, a, b, low, high, depth, radius, steps):
    sections = []
    for t in (-1, depth):
        loop = []
        size = radius - 2*t/depth
        for i, (u, v) in enumerate(((b-radius, high-radius), (a+radius, high-radius),
                                    (a+radius, low+radius), (b-radius, low+radius))):
            for j in range(steps+1):
                angle = (i+j/steps)*pi/2
                loop.append((u+size*cos(angle), v+size*sin(angle)))
        sections.append((face+direction*t, loop))
    cutter(o, axis, sections)


def plate(o):
    prepare(o, 1.5)
    for x, side, end in ((135.5, -1, 114), (120.5, 1, 105)):
        field(o, 0, x, side, 79, end, -7668, -7612, 3, 4, 1)
        field(o, 0, x, side, 280-end, 201, -7668, -7575, 3, 4, 1)
    r.holes(o)
    machine(o.data, simplify)


def hub_edges(o, centre, ends, width, flange=False):
    r.body(o)
    origin = r.local(o, (0, 0, 0))

    def bevel(bm):
        bmesh.ops.dissolve_limit(bm, angle_limit=.0005, verts=list(bm.verts), edges=list(bm.edges))
        bm.normal_update()
        rim, lip = [], []
        for e in bm.edges:
            if not e.is_convex or e.calc_face_angle(0) < .6:
                continue
            points = [(v.co-origin)*1000 for v in e.verts]
            if flange and min(p.z for p in points) > -7414.1:
                lip.append(e)
            elif any(all(abs(p.y-y) < .01 for p in points) for y in ends):
                # Only the cylinder, never the tooth profile.
                if all(abs(hypot(p.x-centre[0], p.z-centre[1])-30) < .35 for p in points):
                    rim.append(e)
        if lip:
            bmesh.ops.bevel(bm, geom=lip, offset=.002, segments=1, affect='EDGES')
        bmesh.ops.bevel(bm, geom=rim, offset=width/1000, segments=1, affect='EDGES')
        bmesh.ops.triangulate(bm, faces=list(bm.faces))

    machine(o.data, bevel)


def quadrant(o):
    hub_edges(o, (60, -7520), (126, 154), 1.5, True)
    # Stop each long chamfer just clear of the helical sector and flange.
    for x, dx in ((32, 1), (88, -1)):
        for y, dy in ((126, 1), (154, -1)):
            profile = [(x+dx*u, y+dy*v) for u, v in ((-1, -1), (2.5, -1), (-1, 2.5))]
            cutter(o, 2, [(-7505, profile), (-7414.1, profile)])
    for y, side in ((126, 1), (154, -1)):
        field(o, 1, y, side, 42, 78, -7478, -7424, 5, 7, 5)
    r.holes(o)
    machine(o.data, simplify)


def grooves(o, axis, centre, ends, inner, outer, depth, count):
    u, v = centre
    circle = [(cos(2*pi*i/count), sin(2*pi*i/count)) for i in range(count)]
    for face, side in zip(ends, (1, -1)):
        sections = []
        for t, radius in ((-1, inner-.5/depth), (depth, inner+.5),
                          (depth, outer-.5), (-1, outer+.5/depth)):
            sections.append((face+side*t, [(u+radius*c, v+radius*s) for c, s in circle]))
        cutter(o, axis, sections, True)


def worm_gear(o):
    r.body(o)
    machine(o.data, simplify)
    grooves(o, 0, (140, -7592), (139, 150), 17, 23, 2.5, 24)
    r.holes(o)
    machine(o.data, simplify)


def pinion(o):
    r.body(o)
    machine(o.data, simplify)
    grooves(o, 0, (140, -7654), (139, 150), 8, 12.5, 2.5, 24)
    r.holes(o)
    machine(o.data, simplify)


def sweep(o):
    hub_edges(o, (-40, -6000), (346, 440), 1.3)
    grooves(o, 1, (-40, -6000), (346, 440), 20.5, 26, 4, 24)
    r.holes(o)
    machine(o.data, simplify)


r.shape(541, plate)
r.shape(548, quadrant)
r.shape(547, worm_gear)
r.shape(546, pinion)
r.shape(591, sweep)
r.as_drawn(545, 'a worm: all thread')
r.finish()
