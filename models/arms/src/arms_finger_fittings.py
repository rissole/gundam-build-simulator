"""Turned parts of the finger. All stations and radii in mm in arm axes."""
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, 'models/arms/src')
from arms import *


def turn(run, number, axis, centre, profile, sides, tube=False, socket=False):
    """Join consecutive circular sections. Use fewer sides on the small shaft."""
    o = run[number]
    bm = bmesh.new()

    def vertex(h, a, b):
        p = [centre[0]+a, centre[1]+b]
        p.insert(axis, h)
        return bm.verts.new(run.local(o, Vector(p)*.001))

    loops = []
    for i, (h, radius) in enumerate(profile):
        count = sides if isinstance(sides, int) else sides[i]
        angles = [math.tau*j/count for j in range(count)]
        loops.append([vertex(h, radius*math.cos(a), radius*math.sin(a)) for a in angles])
    if tube:
        loops.append(loops[0])
    else:
        bm.faces.new(loops[0])
        bm.faces.new(loops[-1])
    for k, (left, right) in enumerate(zip(loops, loops[1:])):
        m, n = len(left), len(right)
        i = j = 0
        while i < m or j < n:
            points = [left[i % m], right[j % n]]
            step = (i+1)*n - (j+1)*m
            if step >= 0:
                j += 1
                points.append(right[j % n])
            if step <= 0:
                i += 1
                points.append(left[i % m])
            if socket and k == 1 and i in (1, m):
                continue
            bm.faces.new(points)
    if socket:
        # Extrude only the two barrel facets behind the lead connector.
        a, b = loops[1:3]
        root = [a[-1], a[0], a[1], b[1], b[0], b[-1]]
        end = [vertex(x, 34.5, z) for x, z in
               [(38,-12), (38,0), (38,12), (64,12), (64,0), (64,-12)]]
        for i in range(6):
            bm.faces.new((root[i-1], root[i], end[i], end[i-1]))
        bm.faces.new(end)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bmesh.ops.triangulate(bm, faces=list(bm.faces))
    mesh = bpy.data.meshes.new('turned')
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    run.swap(o, mesh)
    return o


def build_fittings():
    run = Run('arms_finger_fittings')
    # Allow for the chord across each bore so the shaft still clears the flats.
    turn(run, 542, 0, (140,-7592), [(116.5,10.21), (116.5,19), (120.4,19),
                                   (120.4,14), (135.5,14), (135.5,10.21)], 16, True)
    turn(run, 554, 1, (60,-7520), [(210,16.35), (210,22), (239.2,22),
                                   (239.2,30), (243.2,30), (243.2,16.35)], 16, True)
    for i in (542,554):
        run.as_drawn(i, 'press-fit bronze, full bearing face and straight bore')
    pin = turn(run, 556, 1, (60,-7520), [(9,22), (15.5,22), (15.5,16),
                                          (265.5,16), (265.5,14.6), (267.2,14.6),
                                          (267.2,16), (270.5,16)], [12,12,16,16,10,10,12,12])
    run.paint(pin, 'K.Steel', lambda p,n: p.y > .0156)
    run.as_drawn(556, 'straight journal, shoulder and retaining groove')
    return run


if __name__ == '__main__':
    build_fittings().finish(sheet=False)
