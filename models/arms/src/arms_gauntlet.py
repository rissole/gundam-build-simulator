"""Folded leaves and elbow guard from the accepted silhouette."""
import sys
sys.path.insert(0, 'models/arms/src')
from arms import *


r = Run('arms_gauntlet')
r.plain(735, 'continuous front and inner folds in the painting', '-X +Y -Y +Z -Z')
r.plain(736, 'the intake alone breaks the outer fold', '+X +Y -Y +Z -Z')
r.plain(729, 'the heel cover runs across the rear stamping', '-Y +Y')
r.plain(730, 'single rear shield under the brow', '-Y +Y')
r.plain(731, 'continuous ochre brow', '-Y +Y +Z -Z +X -X')
r.plain(732, 'one uninterrupted cheek beside the drums', '-X +X -Y')
r.plain(733, 'one uninterrupted cheek beside the drums', '+X -X -Y')
r.plain(739, 'single mitred ochre frame', '+X')
r.plain(740, 'the blade is flat between its feet', '-X +X')
r.as_drawn(740, 'the blade angle and full feet define the air passage')
r.as_drawn(759, 'flush runner lid with sliding tongues')
r.plain(759, 'flush runner lid over the seam', '+X +Y -X -Y')
r.plain(760, 'the heel cover hides the fastener rows', '-Y +Y')


def skin(o):
    r.body(o)
    if o.name == 'AR-735':
        trim_rims(o,.0018)
        r.parts[o.name].track(o.data)
        return
    if o.name in ('AR-731','AR-739'):
        trim_rims(o,.002)
    elif o.name in ('AR-729','AR-732','AR-733','AR-736','AR-760'):
        dressed(o,.002)
    else:
        fold_edges(o, .003 if o.name in ('AR-740','AR-759') else .006)
    r.holes(o)
    if o.name == 'AR-729':
        split_faces(o.data)


def fasteners(o, axis, points):
    """Dark annular seat and flush hex centre, integral with the panel."""
    d = Vector(axis)
    for pos in points:
        p = Vector(pos)/1000
        r.cut(o,r.solid('rod',p-d*.005,axis,.008,.041,r0=.025,m=16,on=o))
        r.cut(o,r.solid('rod',p-d*.002,axis,.004,.014,m=6,on=o))
        r.paint(o,'K.Frame',lambda q,n: (q-p).length < .042 and (q-p).dot(d) < -.0001)


def inner(o):
    skin(o)
    fasteners(o,(0,1,0),[(x,925,z) for x in (-486,510) for z in (-4120,-4520)])
    fasteners(o,(-1,0,0),[(-925,y,-4040) for y in (-475,475)])
    split_faces(o.data)
    # Ease the short step where the guide track meets the taper.
    cuts = [build(('hull',[(x,y,z) for x in (-.255,.255) for y,z in
          ((.874,-4.597),(.874,-4.601),(.878,-4.601))]),r.parts[o.name].home)]
    boolean(o.data,cuts,'DIFFERENCE')
    split_faces(o.data)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.000012)
    bmesh.ops.dissolve_degenerate(bm,edges=list(bm.edges),dist=.00001)
    bm.to_mesh(o.data)
    bm.free()
    o.data.update()
    # Collapse coplanar splits made by the individual drills. Keep the
    # boundaries of the dark fasteners and all changes in surface normal.
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bm.normal_update()
    bmesh.ops.dissolve_limit(bm,angle_limit=.002,verts=list(bm.verts),
                             edges=list(bm.edges),delimit={'MATERIAL'})
    bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>3])
    bm.to_mesh(o.data)
    bm.free()
    o.data.update()

    # The installed export has a 5,200 triangle cap, tighter than the
    # block-out allowance. Collapse short splits after drilling.
    mod = o.modifiers.new('Leaf', 'DECIMATE')
    mod.ratio = .83
    mod.use_collapse_triangulate = True
    bpy.context.view_layer.update()
    mesh = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    o.modifiers.remove(mod)
    o.data = mesh


def shield(o):
    skin(o)
    fasteners(o,(0,-1,0),[(x,-925,z) for x in (-677,790) for z in (-2990,-3600)])


r.shape(735,inner)
r.shape(730,shield)
for number in (736,729,732,733,731,739,740,759,760):
    r.shape(number,skin)
r.finish()
