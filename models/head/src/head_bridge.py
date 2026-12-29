"""Sliding camera deck. All places use the home position in bridge.py."""
import sys
sys.path.insert(0,'models/head/src')
from head import *

r = Run('head_bridge')


def machine(o, width, limit, select=lambda p: True):
    r.body(o)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bm.normal_update()
    centre = Vector(r.parts[o.name].at)
    edges = [e for e in bm.edges if e.is_manifold
             and e.calc_face_angle_signed(0) > .7
             and select(centre+(e.verts[0].co+e.verts[1].co)*.5)]
    bmesh.ops.bevel(bm, geom=edges, offset=width*.001, segments=1,
                    affect='EDGES', clamp_overlap=True)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts)>3])
    bm.to_mesh(o.data)
    bm.free()
    o.data.update()
    # Square holes and camera slots are cut after the edge break.
    r.holes(o)
    if triangles(o.data)>limit:
        m=o.modifiers.new('Small holes','DECIMATE')
        m.ratio=(limit-4)/triangles(o.data)
        bpy.context.view_layer.objects.active=o
        bpy.ops.object.modifier_apply(modifier=m.name)


def deck(o):
    # Flat dark tread finish like the stand. Leave the runner lands square.
    machine(o,1.6,2300,lambda p:p.y>.49 and p.z>16.203)


def rib(o):
    machine(o,.75,1080,lambda p:p.z<16.195)


def formed(o, widths):
    # Machine each rectangular blank before joining it to the wall.
    # The small overlap at the joint would clamp a common bevel to zero.
    p = r.parts[o.name]
    blanks = []
    for spec,width in zip(D.solids(p.piece)[0],widths):
        m = build(spec,p.home)
        bm = bmesh.new()
        bm.from_mesh(m)
        bm.normal_update()
        edges = [e for e in bm.edges if e.is_manifold and e.calc_face_angle_signed(0)>.7]
        bmesh.ops.bevel(bm,geom=edges,offset=width*.001,segments=1,affect='EDGES',clamp_overlap=True)
        bm.to_mesh(m)
        bm.free()
        m.update()
        blanks.append(m)
    r.swap(o,blanks[0])
    r.join(o,*blanks[1:])
    r.holes(o)


def flange(o, x, w, y0, y1, returns):
    # Cut the rolled profile in one piece. Only bevel the underside
    # and free corners. The broad upper face lies against the deck.
    section = [(y0,16.2),(y1,16.2)]
    if returns:
        section += [(y1,16.176),(y1-.0118,16.176),(y1-.0118,16.192)]
    else:
        section += [(y1,16.192)]
    section += [(y0+.012 if returns else y0+.0118,16.192),
                (y0+.012 if returns else y0+.0118,16.176),(y0,16.176)]
    # The section is concave. Extrude its complete perimeter.
    m = bpy.data.meshes.new('Channel')
    vertices = [r.local(o,(a,y,z)) for a in (x-w,x+w) for y,z in section]
    n = len(section)
    faces = [list(range(n)),list(reversed(range(n,2*n)))]
    faces += [(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)]
    m.from_pydata(vertices,[],faces)
    bm = bmesh.new()
    bm.from_mesh(m)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bm.normal_update()
    origin = Vector(r.parts[o.name].at)
    weights = bm.edges.layers.float.new("bevel_weight_edge")
    for e in bm.edges:
        if e.calc_face_angle_signed(0)<.8:
            continue
        a,b = (v.co+origin for v in e.verts)
        front = min(a.y,b.y)>y1-.0001
        if max(a.z,b.z)>16.1999 and not (front and not returns and min(a.z,b.z)>16.1999):
            continue
        seat = max(a.y,b.y)<y0+.0001 or front
        e[weights] = (.68 if front and not returns else .1) if seat else 1
        if not returns and min(a.z,b.z)>16.191 and abs(a.y-b.y)>.1:
            e[weights] = .30
    bm.to_mesh(m)
    bm.free()
    m.update()
    r.swap(o,m)
    bevel=o.modifiers.new('Flange edges','BEVEL')
    bevel.limit_method='WEIGHT'
    bevel.width=.0056
    bevel.segments=1
    bpy.context.view_layer.objects.active=o
    bpy.ops.object.modifier_apply(modifier=bevel.name)
    if not returns:
        # Taper the two free underside edges into the nose. The four
        # mast threads and the central socket stay full depth.
        for sign in (-1,1):
            corners=[(sign*a,z) for a,z in [(.059,16.192),(.095,16.198),
                                             (.095,16.19),(.059,16.19)]]
            r.cut(o,r.solid('prism',corners,'y',.503,.623,on=o))
    r.holes(o)


def pad(o):
    flange(o,.30,.072,.3372,.4863,True)


def foot(o):
    flange(o,0,.086,.4897,.618,False)


def handle(o):
    machine(o,1.6,740,lambda p:p.z>16.21)


def wing(o):
    formed(o,[2.1,3.9])
    if triangles(o.data)>360:
        m=o.modifiers.new('Wing boss','DECIMATE')
        m.ratio=356/triangles(o.data)
        bpy.context.view_layer.objects.active=o
        bpy.ops.object.modifier_apply(modifier=m.name)


for k,why in [(701,'flat deck along both runners'),(702,'thin folded rib'),(705,'bent lifting bar')]:
    r.as_drawn(k,why)
for k,fn in [(701,deck),(702,rib),(703,pad),(704,foot),(705,handle),(714,wing)]:
    r.plain(k,'machined mounting faces','+X -X +Y -Y +Z -Z')
    r.shape(k,fn)
r.finish()
