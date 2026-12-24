import bpy,bmesh,sys,os,math,csv
from math import *
from mathutils import Matrix,Vector
D=os.path.abspath('models/leg-3d03')
sys.path[:0]=[D+'/src',os.path.abspath('models/kit/src')]
from finish import finish
b=bpy.data
def raw(v,f,steel=0,bev=0):
 m=b.meshes.new('casting');m.from_pydata([Vector(p)*.001 for p in v],[],f)
 for mat in ['K.Frame','K.Steel','K.Chrome','K.Rubber','K.Gap','K.Bronze']:m.materials.append(b.materials.get(mat,b.materials['K.Frame']))
 bm=bmesh.new();bm.from_mesh(m);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
 if bev:bmesh.ops.bevel(bm,geom=list(bm.edges)+list(bm.verts),offset=bev*.001,segments=1,affect='EDGES',clamp_overlap=True)
 bm.to_mesh(m);bm.free()
 for p in m.polygons:p.material_index=steel
 o=b.objects.new('cast',m);col.objects.link(o);return o
def loft(rows,a=2,**kw):
 v=[];f=[];n=len(rows[0][1])
 for t,ps in rows:
  for u,w in ps:v.append([(t,u,w),(w,t,u),(u,w,t)][a])
 for j in range(0,len(v)-n,n):
  for i in range(n):
   k=j+i;l=j+(i+1)%n;f.append((k,l,l+n,k+n))
 return raw(v,[list(range(n)),list(range(len(v)-n,len(v)))]+f,**kw)
def rect(x,X,y,Y,c=0):
 if not c:return [(x,y),(X,y),(X,Y),(x,Y)]
 return [(x+c,y),(X-c,y),(X,y+c),(X,Y-c),(X-c,Y),(x+c,Y),(x,Y-c),(x,y+c)]
def extr(p,z,Z,a=2,**kw):return loft([(z,p),(Z,p)],a,**kw)
def box(x,X,y,Y,z,Z,c=0,**kw):return extr(rect(x,X,y,Y,c),z,Z,**kw)
def ring(u,v,r,n=24):return [(u+r*cos(i*tau/n),v+r*sin(i*tau/n)) for i in range(n)]
def cyl(a,u,v,r,t,T,n=24,**kw):return extr(ring(u,v,r,n),t,T,a,**kw)
def op(o,q,cut=False):
 mod=o.modifiers.new('forge','BOOLEAN');mod.operation='DIFFERENCE' if cut else 'UNION';mod.object=q;mod.solver='MANIFOLD'
 bpy.context.view_layer.objects.active=o;bpy.ops.object.modifier_apply(modifier=mod.name)
 b.objects.remove(q,do_unlink=True);assert len(o.data.vertices)
def join(o,*qs):
 for q in qs:op(o,q)
 return o
def cut(o,*qs):
 for q in qs:op(o,q,True)
 return o
def turn(a,profile,n=64,mat=0,u=0,v=0):
 return loft([(t,ring(u,v,r,n)) for t,r in profile],a,steel=mat)
def skin(o):
 m=o.data
 for f in m.polygons:f.use_smooth=True
 bm=bmesh.new();bm.from_mesh(m);bm.normal_update()
 for e in bm.edges:e.smooth=e.is_manifold and e.calc_face_angle()<.53
 bm.to_mesh(m);bm.free()
 mod=o.modifiers.new('Weighted','WEIGHTED_NORMAL');mod.keep_sharp=True;mod.weight=75;mod.mode='FACE_AREA_WITH_ANGLE'
 bpy.context.view_layer.objects.active=o
 bpy.ops.object.modifier_apply(modifier=mod.name)
 finish(m)
 # Long narrow facets of a round are not edges: no wear on them.
 bm=bmesh.new();bm.from_mesh(m);bm.normal_update();lay=bm.loops.layers.float_color['COLOR_0']
 for f in bm.faces:
  es=sorted(f.edges,key=lambda e:-e.calc_length())
  if len(es)==4 and es[0].calc_length()>.02 and all(e.is_manifold and abs(e.calc_face_angle_signed(0))<.12 for e in es[:2]):
   for l in f.loops:
    q=l[lay];l[lay]=(.08,q[1],q[2]-.21*(q[0]-.08),1)
 bm.to_mesh(m);bm.free()

studs=[(385*cos(pi/6+i*pi/3),385*sin(pi/6+i*pi/3)) for i in range(6)]
def raise_seats(source,collection):
 global col
 col=collection
 o=b.objects.new('raised',source.copy());col.objects.link(o)
 if max(v.co.z for v in o.data.vertices)>.114:return o
 # Remove the cylindrical walls, then close the two openings at each station.
 bm=bmesh.new();bm.from_mesh(o.data)
 for x,y in studs:
  vs={v for v in bm.verts if hypot(v.co.x*1000-x,v.co.y*1000-y)<14}
  walls=[f for f in bm.faces if all(v in vs for v in f.verts)]
  bmesh.ops.delete(bm,geom=walls,context='FACES')
  edges=[e for e in bm.edges if e.is_boundary and e.verts[0] in vs]
  bmesh.ops.holes_fill(bm,edges=edges)
 bmesh.ops.dissolve_limit(bm,angle_limit=.0001,verts=list(bm.verts),edges=list(bm.edges))
 bm.to_mesh(o.data);bm.free()
 for x,y in studs:
  # Flared root and a short bridge merge the boss into the inner lip.
  a=atan2(y,x)
  root=extr([(r*cos(a)-s*sin(a),r*sin(a)+s*cos(a)) for r,s in [(357,-26),(380,-20),(380,20),(357,26)]],78,110,bev=2)
  # Trim bridge to avoid the flange recess below the lip.
  for v in root.data.vertices:
   if v.co.z<.098 and v.co.xy.length<.357:v.co.z=.099
  join(o,turn(2,[(77,30),(81,30),(87,26),(112,26),(115,23)],24,u=x,v=y),root)
  cut(o,cyl(2,x,y,13,44,120,20))
 for f in o.data.polygons:
  if f.center.z>.113:f.material_index=1
 skin(o)
 print('Raised ring',len(o.data.loop_triangles))
 return o

def change_bolts():
 # The raised seats take the leg's own M24 x 100 bolt, 35 mm further out (audit F22).
 for i in range(12):
  for name,new in (('H-24070__%03d'%(9+i),'LG-H24100__%03d'%(11+i)),('W-24__%03d'%(61+i),None)):
   o=b.objects[name]
   d=Vector(o['axis'])*.035
   o.location+=d;o['seat']=list(Vector(o['seat'])+d)
   if new:
    assert new not in b.objects
    o.data=b.objects['LG-H24100__001'].data
    o.name=o['instance_id']=new
    o['part_id']='LG-H24100';o['part_name']='M24x100 bolt (engine retaining rings)'

if __name__=='__main__':
 # On cradle.blend: raises both rings, changes their bolts and saves. A second run does nothing.
 if 'H-24070__009' not in b.objects:print('already raised');sys.exit(0)
 obj=b.objects['LG-441__001'];was=obj.data
 raised=raise_seats(was,obj.users_collection[0])
 mesh=raised.data;b.objects.remove(raised,do_unlink=True)
 for i in (1,2):b.objects['LG-441__%03d'%i].data=mesh
 b.meshes.remove(was);mesh.name='LG-441__001'
 change_bolts()
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_mainfile(compress=True);print('SAVED')
