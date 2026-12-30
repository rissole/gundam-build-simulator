"""Visible fittings behind the faceplate. All stock and bores in robot metres."""
import sys
sys.path.insert(0, 'models/head/src')
from head import *

r = Run('head_inside')


def break_edges(o, width, length, select):
    r.body(o)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bm.normal_update()
    edges = [e for e in bm.edges if e.is_manifold and e.calc_face_angle_signed(0) > .65
             and e.calc_length() > length and select((e.verts[0].co+e.verts[1].co)*.5 + Vector(r.parts[o.name].at))]
    bmesh.ops.bevel(bm, geom=edges, offset=width, segments=1, affect='EDGES', clamp_overlap=True)
    bm.to_mesh(o.data)
    bm.free()
    o.data.update()
    r.holes(o)


def lug(o):
    break_edges(o, .002, .018, lambda p: p.x < .713 and p.y > .411)
    mod = o.modifiers.new("Simplify the cast curves", 'DECIMATE')
    mod.ratio = .76
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.modifier_apply(modifier=mod.name)
    r.paint(o, 'K.Steel', lambda p,n: abs(n.z) > .99 and p.x > .733)


def seat(o):
    break_edges(o, .002, .015, lambda p: p.y > .416)


def lever(o):
    # One forged web with the same split clamp and two round bosses.
    z = 16.3348
    def at(u,v,h):
        a=math.radians(118)
        return (-.6855+.001*(u*math.cos(a)-v*math.sin(a)),.4585+.001*(v*math.cos(a)+u*math.sin(a)),z+h*.001)
    def boss(u,rad):
        pieces=[]
        for a,b,x,y in [(0,1.6,rad-1.6,rad),(1.6,10.4,rad,rad),(10.4,12,rad,rad-1.6)]:
            pieces.append(r.solid('rod',at(u,0,a),(0,0,1),(b-a)*.001,x*.001,r2=y*.001,on=o,m=20))
        return pieces
    tools=boss(0,13.5)+boss(46,9.5)
    section=[(-3,0),(3,0),(7,4),(7,8),(4,12),(-4,12),(-7,8),(-7,4)]
    def hull(verts):
        bm=bmesh.new()
        points=[bm.verts.new(r.local(o,v)) for v in verts]
        bmesh.ops.convex_hull(bm,input=points)
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        m=bpy.data.meshes.new("Lever")
        bm.to_mesh(m)
        bm.free()
        m.update()
        return m
    r.swap(o,hull([at(u,v,h) for u in (6,46) for v,h in section]))
    ears=r.parts[o.name].piece.add[3:]
    r.join(o,*tools,*[hull(set(v for face in a.faces for v in face)) for a in ears])
    r.holes(o)
    mod = o.modifiers.new("Simplify lever", 'DECIMATE')
    mod.ratio = .81
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.modifier_apply(modifier=mod.name)


def tube(o):
    break_edges(o, .0004, .001, lambda p: p.z > 16.351)


def knob(o):
    a = r.parts[o.name].piece.add[0]
    x,y = [(l+h)/2 for l,h in zip(a.lo,a.hi)][:2]
    z = a.lo[2]
    # A flared finger grip on a straight threaded stud.
    profile = [(-10.6,2.6),(-10.2,3),(0,3),(0,6.5),(1.6,8.1),
               (11,7.58),(22,8.5),(26,7.45),(29.4,4.2),(30.5,1.8)]
    n = 16
    verts = [r.local(o,(x+d*.001*math.cos(math.tau*i/n), y+d*.001*math.sin(math.tau*i/n), z+h*.001))
             for h,d in profile for i in range(n)]
    faces = [tuple(reversed(range(n))),tuple(range(len(verts)-n,len(verts)))]
    for k in range(0,len(verts)-n,n):
        for i in range(n):
            a,b = k+i,k+(i+1)%n
            faces.append((a,b,b+n,a+n))
    m=bpy.data.meshes.new('Grip')
    m.from_pydata(verts,[],faces)
    m.update()
    r.swap(o,m)
    r.paint(o,'K.Steel',lambda p,n: p.z<z-.0001)


for number, reason in [(541,'forged hinge eye with exact bearing faces'),
                       (561,'ground sliding catch seat'),(564,'turned concentric release tube')]:
    r.as_drawn(number,reason)
r.plain(541,'flat lug foot against the front post','-Y +Y -X')
r.plain(561,'flat mounting face of the slide','-Y +Y')
for number, shape_part in [(541,lug),(561,seat),(564,tube),(565,lever),(567,knob)]:
    r.shape(number,shape_part)
r.finish()
