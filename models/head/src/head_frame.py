"""Dark frame stock, cut from the machined outlines with a single edge break."""
import sys
sys.path.insert(0,'models/head/src')
from head import *

r=Run('head_frame')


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
    if number==501:
        r.paint(o,'K.Steel',lambda p,n: .45<n.z<.9)
    limit=r.parts[o.name].piece
    target=D.budget(limit)
    if triangles(o.data)>target:
        mod=o.modifiers.new('Stock curves','DECIMATE')
        mod.ratio=(target-4)/triangles(o.data)
        # Prioritise the close pitch holes round the feet. Do not collapse
        # their seats when simplifying the rest of the plate.
        fixed=o.vertex_groups.new(name='Feet')
        fixed.add([v.index for v in o.data.vertices if abs(v.co.x)>.56 and abs(v.co.y)>.30],1,'REPLACE')
        mod.vertex_group=fixed.name
        mod.invert_vertex_group=True
        mod.vertex_group_factor=100
        bpy.context.view_layer.objects.active=o
        bpy.ops.object.modifier_apply(modifier=mod.name)


for number,width,why in [(501,4,'turned pilot fit'),(502,4,'drilled load plate'),(503,1,'pressed cable liner')]:
    r.as_drawn(number,why)
    r.plain(number,why,'+X -X +Y -Y +Z -Z')
    r.shape(number,bevel)
r.finish()
