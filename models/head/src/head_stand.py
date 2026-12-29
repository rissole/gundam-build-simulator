"""The head stand, feet on Z14.65. Chamfers and turned shoulders in mm."""
import sys
sys.path.insert(0, 'models/head/src')
from head import *

r = Run('head_stand')


def bevel(o,mm,select,profile=None):
    if profile is None:
        r.body(o)
    else:
        r.swap(o,r.solid("prism",profile,"x",-.04,.04,on=o))
    bm=bmesh.new()
    bm.from_mesh(o.data)
    bm.normal_update()
    origin=Vector(r.parts[o.name].at)
    edges=[e for e in bm.edges if e.is_manifold and e.calc_face_angle_signed(0)>.7
           and select(origin+(e.verts[0].co+e.verts[1].co)*.5,e.calc_length())]
    bmesh.ops.bevel(bm,geom=edges,offset=mm*.001,segments=1,affect='EDGES',clamp_overlap=True)
    bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>3])
    bm.to_mesh(o.data)
    bm.free()
    o.data.update()
    r.holes(o)


def turned_stock(o,axis,profile,n):
    r.swap(o,build(('turn',axis,(0,0,1),[(u/1000,v/1000) for u,v in profile],n),r.parts[o.name].home))
    r.holes(o)


def floor(o):
    bevel(o,4,lambda p,l:p.z>14.661)


def column(o):
    bevel(o,4,lambda p,l:l>.05 and p.z>14.663)


def anchor(o):
    turned_stock(o,(.4,.4,14.47),[(0,10),(2,12),
                 (260,12),(262,10),(262,0),(0,0)],20)


def flange(o):
    turned_stock(o,(0,0,15.36),[(-6,420),(0,430),(10,440),(36,440),(40,436),
                   (40,100.2),(0,100.2),(0,329)],96)
    r.paint(o,'K.Steel',lambda p,n: n.z<-.4 and math.hypot(p.x,p.y)>.430)


def pilot(o):
    turned_stock(o,(0,0,15.4),[(-80,97),(-77,100),(0,100),(0,157),(3,160),
                  (165,160),(180,145),(180,74),(35,70),(-75,70),(-80,75)],64)


def edge_trim(o):
    # The heel remains flat on the floor. A second slope blunts the toe.
    section=[(.4505,14.662),(.510,14.662),(.490,14.683),(.457,14.702),(.4505,14.697)]
    ends=[(.454,14.665),(.503,14.665),(.488,14.680),(.457,14.698),(.454,14.695)]
    corners=[r.local(o,(sign*x,y,z)) for sign in (-1,1) for x,line in ((.297,section),(.30,ends)) for y,z in line]
    bm=bmesh.new()
    bmesh.ops.convex_hull(bm,input=[bm.verts.new(p) for p in corners])
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    m=bpy.data.meshes.new("Edge")
    bm.to_mesh(m)
    bm.free()
    m.update()
    r.swap(o,m)


def key(o):
    # Keep both vertical lands. Ease into the keyway on the free end
    # above the screw heads, inside the hub's 10 mm headroom.
    profile = [(.1402,15.4202),(.200,15.4202),(.200,15.5464),
               (.180,15.5664),(.1684,15.570),(.1402,15.570)]
    bevel(o,3.4,lambda p,l:p.y>.175 and abs(p.x)>.039 and p.z<15.54,profile)


for number,why in [(901,'flat floor stock'),(902,'welded column and cable port'),(903,'straight M24 foundation stud')]:
    r.as_drawn(number,why)
for number,reason in [(901,'flat tread plate'),(902,'flat welded webs and foot'),(904,'flat bearing lands')]:
    r.plain(number,reason,'+Z -Z +X -X +Y -Y')
for n,fn in enumerate((floor,column,anchor,flange,pilot,edge_trim,key),901):
    r.shape(n,fn)
r.finish()
