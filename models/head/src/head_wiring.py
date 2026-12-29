"""Test plug stock, cut from the machined outlines with a single edge break."""
import sys
sys.path.insert(0,'models/head/src')
from head import *

r=Run('head_wiring')


def bevel(o):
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
    if number == 739 and triangles(o.data)>target:
        mod=o.modifiers.new('Stock curves','DECIMATE')
        mod.ratio=(target-4)/triangles(o.data)
        bpy.context.view_layer.objects.active=o
        bpy.ops.object.modifier_apply(modifier=mod.name)


for number,width,why in [(739,.45,'bayonet coupling ring'),(741,.6,'plug grip and tongue'),(732,.3,'flexible cable boot')]:
    r.as_drawn(number,why)
    r.plain(number,why,'+X -X +Y -Y +Z -Z')
    r.shape(number,bevel)
r.finish()
