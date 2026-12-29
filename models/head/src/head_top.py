"""Lifting beam stock, cut from the machined outlines with a single edge break."""
import sys
sys.path.insert(0,'models/head/src')
from head import *

r=Run('head_top')


def bevel(o):
    if number==577:
        section=[(0,9.55),(.35,9.9),(15.8,9.9),(15.8,5.3),(5.5,5.3),(5.5,8.2),(0,8.2)]
        r.swap(o,build(('turn',(.075,0,17.5241),(0,0,1),
                        [(z/1000,radius/1000) for z,radius in section],18),r.parts[o.name].home))
        r.holes(o)
        return
    r.body(o)
    bm=bmesh.new()
    bm.from_mesh(o.data)
    bm.normal_update()
    edges=[e for e in bm.edges if e.is_manifold and e.calc_face_angle_signed(0)>.65]
    bmesh.ops.bevel(bm,geom=edges,offset=width*.001,segments=1,affect='EDGES',clamp_overlap=True)
    bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>3])
    bm.to_mesh(o.data)
    bm.free()
    o.data.update()
    r.holes(o)
    limit=r.parts[o.name].piece
    target=D.budget(limit)
    if triangles(o.data)>target:
        mod=o.modifiers.new('Stock curves','DECIMATE')
        mod.ratio=(target-4)/triangles(o.data)
        bpy.context.view_layer.objects.active=o
        bpy.ops.object.modifier_apply(modifier=mod.name)


for number,width,why in [(575,2,'drilled lifting beam cheeks'),(576,3,'lifting block bearing faces'),(577,.35,'pressed bronze seat')]:
    r.as_drawn(number,why)
    r.plain(number,why,'+X -X +Y -Y +Z -Z')
    r.shape(number,bevel)
r.finish()
