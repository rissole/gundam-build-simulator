import bpy,bmesh,sys,os
from mathutils import Vector,Matrix
from math import *
from pathlib import Path
D=Path(__file__).resolve().parents[1]
sys.dont_write_bytecode=True
sys.path.insert(0,str(D.parent/'kit/src'))
from finish import finish
B=bpy.data
V=Vector
def collection(name,parent=None):
 c=B.collections.new(name);(parent or bpy.context.scene.collection).children.link(c);return c
def init():
 bpy.ops.wm.read_factory_settings(use_empty=True)
 with B.libraries.load(str(D.parent/'leg-3d02/leg-3d02.blend')) as (_,l):
  l.collections=['calf_armour','knee','calf_context','context']
  l.objects=['H-24090__001','W-24__001']
 for c in l.collections:bpy.context.scene.collection.children.link(c)
 for o in l.objects:o.use_fake_user=True
 bpy.context.view_layer.update()
 return collection('shin')
def active(o):
 bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
def apply(o,m):
 active(o);bpy.ops.object.modifier_apply(modifier=m.name)
def mesh(v,f,b=0):
 d=B.meshes.new('casting');d.from_pydata([V(t)*.001 for t in v],[],f);d.update()
 o=B.objects.new('blank',d);C.objects.link(o)
 for k in ['K.Frame','K.Steel']:d.materials.append(B.materials[k])
 m=bmesh.new();m.from_mesh(d);bmesh.ops.recalc_face_normals(m,faces=list(m.faces));m.to_mesh(d);m.free()
 if b:
  mod=o.modifiers.new('break','BEVEL');mod.width=b*.001;mod.segments=1;mod.angle_limit=.2;apply(o,mod)
 return o
def loft(r,b=0):
 n=len(r[0]);h=n*(len(r)-1)
 return mesh(sum(r,[]),[list(range(n)),list(range(h,h+n))]+[(i,i+1 if (i+1)%n else i+1-n,(i+1)%n+i//n*n+n,i+n) for i in range(h)],b)
def prism(a,l,h,p,b=0):
 def pt(t,u,v):
  q=[u,v];q.insert(a,t);return q
 return loft([[pt(t,*x) for x in p] for t in [l,h]],b)
def box(x,X,y,Y,z,Z,b=0):
 return prism(2,z,Z,[(x,y),(X,y),(X,Y),(x,Y)],b)
def cyl(a,l,h,u,v,r,n=32,b=0):
 return prism(a,l,h,[(u+r*cos(t*tau/n),v+r*sin(t*tau/n)) for t in range(n)],b)
def op(o,p,cut=False):
 m=o.modifiers.new('mill','BOOLEAN');m.operation='DIFFERENCE' if cut else 'UNION';m.solver='EXACT';m.object=p;apply(o,m);B.objects.remove(p,do_unlink=True)
def move(p,M):
 p.data.transform(M)
 if M.determinant()<0:p.data.flip_normals()
 p.data.update();return p
def mirror(p,s):return move(p,Matrix.Diagonal((s,1,1,1)))
def solids(o):
 m=bmesh.new();m.from_mesh(o.data);m.transform(o.matrix_world);vs=set(m.verts)
 while vs:
  q=[vs.pop()]
  for v in q:
   for e in v.link_edges:
    w=e.other_vert(v)
    if w in vs:vs.remove(w);q.append(w)
  ids={v:i for i,v in enumerate(q)}
  yield [v.co*1000 for v in q],[[ids[w] for w in f.verts] for f in {f for v in q for f in v.link_faces}]
 m.free()
def meta(o,name,title,axis,owner=None,seat=None):
 o.name=name
 for k,v in dict(instance_id=name,part_id=name.split('__')[0],part_name=title,finish='steel' if seat else 'gunmetal',subassembly='calf-armor' if owner else 'shin-frame',category='hardware' if seat else 'structure',armor=False,provisional=bool(owner),motion_group='shin',merge_group='shin_frame',withdrawal=axis).items():o[k]=v
 if owner:o['owner']=owner
 if seat:o['seat']=list(o.location);o['axis']=axis
def done(o):
 d=o.data;d.name=o.name
 m=bmesh.new();m.from_mesh(d)
 bad=sum(not e.is_contiguous for e in m.edges);m.free()
 print(o.name,'tris',sum(len(f.vertices)-2 for f in d.polygons),'bad edges',bad,'shells',len(list(solids(o))))
 for f in d.polygons:f.use_smooth=True
 d.set_sharp_from_angle(angle=radians(32))
 mod=o.modifiers.new('Face weighting','WEIGHTED_NORMAL')
 mod.keep_sharp=True
 if d.users>1:o.data=d.copy()
 apply(o,mod)
 if d.users:d.user_remap(o.data)
 finish(o.data)
def save():
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(D/'shin.blend'))
def measure(o,holes,lands):
 vs=[o.matrix_world@v.co*1000 for v in o.data.vertices]
 for a,t,u,v,r in holes:
  i,j=[k for k in range(3) if k!=a]
  ring=[p for p in vs if abs(p[a]-t)<.48 and abs(hypot(p[i]-u,p[j]-v)-r)<.25]
  assert len(ring)>=12,(a,t,u,v,r,len(ring))
  center=[(min(c)+max(c))/2 for c in zip(*ring)]
  print('hole mm',*[round(x,3) for x in center], 'D',2*r)
  assert abs(center[i]-u)<.5 and abs(center[j]-v)<.5
 for a,t,u,v in lands:
  i,j=[k for k in range(3) if k!=a]
  faces=[p for p in o.data.polygons if abs(p.normal[a])>.9999 and abs(p.center[a]*1000-t)<.48]
  f=min(faces,key=lambda p:hypot(p.center[i]*1000-u,p.center[j]*1000-v))
  print('XYZ'[a],'land mm',round(f.center[a]*1000,3),'near',u,v)
def pocket(a,start,end,u,U,z,Z):
 # Stepped cutter with a flared mouth and a chamfer at the floor.
 def ring(t,d):
  l,r,b,h=u-d,U+d,z-d,Z+d
  c=24+d*(2-sqrt(2))
  return [(t,x,y) if a==0 else (x,t,y) for x,y in
          [(l+c,b),(r-c,b),(r,b+c),(r,h-c),(r-c,h),(l+c,h),(l,h-c),(l,b+c)]]
 sign=copysign(1,end-start)
 return loft([ring(start,-9),ring(start+9*sign,0),ring(end-9*sign,0),
              ring(end,9),ring(end+20*sign,9)])

def brace(o):
 # The ankle brace's pads close at |X| 265, |Y| <= 80, Z 1680-1920, and slide
 # there from the front: clip triangles to that band and print the side faces.
 vs=[v.co*1000 for v in o.data.vertices]
 extent=[0,0]
 for tri in o.data.loop_triangles:
  poly=[vs[i] for i in tri.vertices]
  for a,t,s in [(2,1660,1),(2,1970,-1),(1,-540,1),(1,540,-1)]:
   out=[]
   for i,q in enumerate(poly):
    p=poly[i-1]
    if ((p[a]-t)*s>=0)!=((q[a]-t)*s>=0):
     out.append(p.lerp(q,(t-p[a])/(q[a]-p[a])))
    if (q[a]-t)*s>=0:out.append(q)
   poly=out
  for p in poly:
   k=int(p.x>0);extent[k]=max(extent[k],abs(p.x))
 gap=round(265-max(extent),4)
 print('Brace gap mm',gap,'side extents mm',extent)
 assert gap>=0 and min(extent)>264.999
 for side in (-1,1):
  for y in (-70,0,70):
   for z in range(1690,1921,10):
    hit,pt,_,_=o.ray_cast(V((side*400,y,z))*.001,V((-side,0,0)))
    assert hit and abs(abs(pt.x)-.265)<1e-5,(side,y,z,pt)
 print('Brace pads flat')

def socket():
 # Stand-in for the electrical socket LG-513 (brief 6 designs the real one): the
 # sleeve the foot's hose plug FA-605-L enters from +Y, on its four-hole land.
 o=box(150,160,-66,28,1483,1587,2)
 op(o,prism(1,-36,-2,[(152,1500),(152,1575),(176,1575),(330,1440),(330,1392),(306,1392)],4))
 op(o,cyl(1,-35,-3,343,1410,30,32,2))
 op(o,cyl(1,-40,2,343,1410,17,32),True)
 for y in (-49,11):
  for z in (1495,1565):op(o,cyl(0,158,167,y,z,9,6))
 for p in o.data.polygons:
  if p.center.x*1000>162 and abs(p.center.y*1000+19)>20:p.material_index=1
 meta(o,'LG-513__001','Shin electrical socket (foot input bulkhead)',[1,0,0],'LG-100-L__001')
 o['subassembly']='shin-frame';o['category']='electrical'
 done(o)

def beam():
 global C
 C=init()
 old=next(o for o in B.collections['calf_context'].objects if o.name.startswith('LG-100.'))
 def section(x,y,z,c):
  return [(u,v,z) for u,v in [(x-c,y),(-x+c,y),(-x,y-c),(-x,c-y),(c-x,-y),(x-c,-y),(x,c-y),(x,y-c)]]
 o=loft([section(*q) for q in [(150,100,1400,10),(150,100,2100,10),(192.5,100,2180,18),(320,310,2420,45),(320,310,4680,45),(240,150,4920,25)]])
 # Break the flare transitions without rounding the magnet or receiver.
 m=bmesh.new();m.from_mesh(o.data)
 edges=[e for e in m.edges if all(abs(v.co.z-2.420)<1e-5 for v in e.verts)]
 bmesh.ops.bevel(m,geom=edges,offset=.009,segments=2,affect='EDGES')
 m.to_mesh(o.data);m.free()
 add=lambda p:op(o,p)
 cut=lambda p:op(o,p,True)
 add(box(-270,270,-220,220,1380,1410,6))
 cut(box(-91,91,-51,51,1370,1410))
 for side in (-1,1):
  # Out to the ankle brace's grip at |X| 265: from the flange on -X, above the
  # hose socket's land on +X.
  foot=[(125,1405),(255,1405),(265,1440)] if side<0 else [(125,1660),(245,1660),(265,1680)]
  add(mirror(prism(1,-80,80,foot+[(265,2278),(320,2420),(125,2440)],8),side))
 add(prism(0,-149,50,[(-60,1406),(-155,1406),(-210,1461),(-210,2115),(-145,2195),(-60,2195)],8))
 holes=[];lands=[(2,1380,0,0),(0,150,-19,1535),(1,326,0,4634)]
 def drill(a,t,end,u,v,r,n=32):
  h=t+copysign(4,t-end);cut(cyl(a,min(h,end),max(h,end),u,v,r,n));holes.append((a,t,u,v,r))
 for v,f in solids(old):
  if 650<max(abs(p.x) for p in v)<730 and min(p.z for p in v)>2500 and max(p.z for p in v)<2900:
   print('strut',len(v));add(mesh(v,f))
 B.objects.remove(old,do_unlink=True)
 upper=B.objects['LG-100-L | upper receiver only']
 # Preserve the machined rim, closing the four pockets temporarily before drilling.
 for v,f in sorted(solids(upper),key=lambda pair:-len(pair[0])):
  if len(v)==288:
   rims={}
   for s in (-1,1):
    for z in (4550,4718):
     rims[s,z]=sorted([(p.x,p.z) for p in v if abs(p.y-326)<.01 and hypot(p.x-s*163,p.z-z)<14],key=lambda q:atan2(q[1]-z,q[0]-s*163))
   keep=[i for i,p in enumerate(v) if not any(hypot(p.x-s*163,p.z-z)<14 for s,z in rims)]
   f=[[keep.index(i) for i in face] for face in f if all(i in keep for i in face)]
   v=[v[i] for i in keep]
   p=mesh(v,f);m=bmesh.new();m.from_mesh(p.data);bmesh.ops.holes_fill(m,edges=[e for e in m.edges if e.is_boundary]);bmesh.ops.recalc_face_normals(m,faces=list(m.faces));m.to_mesh(p.data);m.free();add(p)
  else:add(mesh(v,f))
 for (s,z),rim in rims.items():
  cut(prism(1,268,340,rim));holes.append((1,326,s*163,z,13))
 add(box(-150,150,294,325,2460,4420,12))
 for x in (-108,108):
  for z in (2510,2870,3230,3590,3950,4370):
   add(cyl(1,319,336,x,z,18,24,2))
   cut(cyl(1,329,340,x,z,8,6))
 for s in (-1,1):
  put=lambda p:add(mirror(p,s))
  for y in [-150,150]:drill(2,1410,1370,s*200,y,19)
  put(box(665,795,-170,170,2660,2940,12));put(box(790,800,-140,140,2690,2910,3))
  put(prism(1,-117,117,[(300,2650),(430,2710),(430,2890),(300,2950)],9))
  # The land flares out over its own height; above and below it a blunt-ended
  # rib within the box's width carries it, so no spike stands off the box.
  put(loft([[(x,y,z) for x,z in [(l,3040),(r,3040),(r,3410),(l,3410)]]
            for y,l,r in [(209,250,315),(304,290,450),(350,290,450)]],9))
  put(prism(0,293,317,[(250,2940),(330,2940),(345,3046),(345,3404),(330,3510),(250,3510)],5))
  put(prism(1,-140,60,[(305,3230),(320,3230),(406,3330),(450,3330),
                        (450,3670),(406,3670),(320,3770),(305,3770)],9))
  put(prism(1,-320,-60,[(294,3960),(320,3960),(405,4100),(450,4100),
                         (450,4460),(405,4460),(320,4500),(294,4500)],10))
  lands.extend([(0,s*800,0,2800),(1,350,s*370,3225),(0,s*450,-40,3500),(0,s*450,-190,4280)])
  for z in [2700,3850]:
   put(box(160,330,-350,-268,z,z+360,8));lands.append((1,-350,s*240,z+180))
   for h in [z+76,z+276]:drill(1,-350,-290,s*240,h,18.25)
  for x,z in [(364.8,3138),(373.2,3312)]:drill(1,350,300,s*x,z,12.25)
  for z in [3413,3587]:drill(0,s*450,s*400,-40,z,12.25)
  for z,Z in [(3020,3200),(3810,4440)]:
   cut(mirror(pocket(0,255,320,96,205,z,Z),s))
  for z,Z in [(2510,2890),(3560,4340)]:
   cut(mirror(pocket(1,250,310,180,253,z,Z),s))
 for z,Z in [(2500,3210),(3310,4390)]:cut(pocket(1,-230,-310,-110,110,z,Z))
 drill(0,-800,-735,0,2800,50,48)
 for z in (3000,3800):
  add(cyl(0,290,450,-260,z,30));drill(0,450,425,-260,z,6.25);lands.append((0,450,-260,z))
 for z in (1640,1980):
  add(cyl(1,-100,-90,100,z,30));drill(1,-100,-75,100,z,6.25);lands.append((1,-100,100,z))
 add(box(142,150,-69,31,1480,1590))
 for y in (-49,11):
  for z in (1495,1565):drill(0,150,125,y,z,6.25)
 # Split flush machined patches from the surrounding frame skin.
 for p in o.data.polygons:
  x,y,z=p.center*1000
  if y>325.1 and abs(x)<149 and z<4420:p.material_index=1
  if abs(x-150)<.01 and -69<=y<=31 and 1480<=z<=1590 and all(1479.9<=o.data.vertices[i].co.z*1000<=1590.1 for i in p.vertices):p.material_index=1
  if abs(y+100)<.01 and any(all(hypot(o.data.vertices[i].co.x*1000-100,o.data.vertices[i].co.z*1000-h)<30.1 for i in p.vertices) for h in (1640,1980)):p.material_index=1
  if any(abs(p.normal[a])>.999 and abs(p.center[a]*1000-t)<.05 for a,t,_,_ in lands if abs(t)!=150 and t!=-100):p.material_index=1
 meta(o,'LG-100-L__001','Structural shin beam with integral transport pads',[0,0,1])
 done(o);measure(o,holes,lands)
 for x in (-90,-45,0,45,90):
  for z in range(1411,2181,1):
   hit,pt,_,_=o.ray_cast(V((x,400,z))*.001,V((0,-1,0)))
   assert hit and abs(pt.y-.1)<.00001,(x,z,pt)
 print("Magnet strip flat Y 100 mm")
 brace(o)
 socket()
 save()
if __name__=='__main__':beam()
