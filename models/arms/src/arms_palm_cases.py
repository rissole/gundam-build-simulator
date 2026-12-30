"""Folded skins of the left palm."""
import sys
sys.path.insert(0, 'models/arms/src')
from arms import *

r = Run('arms_palm_cases')


def skin(o):
    profiles = {
        'AR-643': (-542,-530,[(-350,-5862),(436,-5862),(436,-6344),(287,-6344),(287,-6408),
                              (43,-6408),(43,-6344),(-202,-6344),(-350,-6180)]),
        'AR-644': (480,492,[(210,-5862),(436,-5862),(436,-6344),(-214,-6344),
                             (-214,-6140),(210,-6140)]),
        'AR-645': (-430,414,[(-80,-6404),(-92,-6404),(-92,-6342),(-342,-6198),
                              (-336,-6187),(-80,-6335)])
    }
    a,b,section = profiles[o.name]
    bm = bmesh.new()
    rings = [[bm.verts.new(r.local(o,(x/1000,y/1000,z/1000))) for x,z in section]
             for y in (a,b)]
    for ring in rings:
        bm.faces.new(ring)
    for i in range(len(section)):
        bm.faces.new([rings[j][k] for j,k in [(0,i-1),(0,i),(1,i),(1,i-1)]])
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bm.normal_update()
    edges = [e for e in bm.edges if e.is_convex and e.calc_face_angle(0) > .4]
    bmesh.ops.bevel(bm, geom=edges, offset=.0025 if o.name == "AR-645" else .0016, segments=1, affect="EDGES", clamp_overlap=False)
    bmesh.ops.triangulate(bm, faces=list(bm.faces))
    o.data.clear_geometry()
    bm.to_mesh(o.data)
    bm.free()
    o.data.update()
    # The pressings rise out of the original flat blank. Keep the
    # peripheral screw lands and machine the inside after joining.
    if o.name != 'AR-645':
        part = r.parts[o.name]
        for shape in D.solids(part.piece)[0][2:]:
            die = build(shape, part.at)
            bm = bmesh.new()
            bm.from_mesh(die)
            # Increase draft on the sloping faces. Preserve the crown height.
            sign = -1 if o.name == 'AR-643' else 1
            high = max(sign*v.co.y for v in bm.verts)
            ring = [v for v in bm.verts if high-sign*v.co.y < .0001]
            centre = sum((v.co for v in ring),Vector())/len(ring)
            for v in ring:
                for axis in (0,2):
                    v.co[axis] += .009 if v.co[axis] < centre[axis] else -.009
            bm.normal_update()
            edges = [e for e in bm.edges if e.calc_face_angle(0) > .4]
            bmesh.ops.bevel(bm,geom=edges,offset=.002,segments=1,affect='EDGES')
            bmesh.ops.triangulate(bm,faces=list(bm.faces))
            bm.to_mesh(die)
            bm.free()
            r.join(o,die)
    else:
        r.cut(o,r.solid('prism',[(-.31,-6.197),(-.31,-6.207),(-.12,-6.317),
                                  (-.12,-6.307)],'y',-.405,.389,on=o))
    r.holes(o)


for number in (643,644,645):
    r.plain(number, 'unbroken dark faces against the posts and grip', '+Y -Y +X -X +Z -Z')
    r.shape(number, skin)
r.finish()
