import bpy,bmesh,sys,os,math,csv
from math import *
from mathutils import Matrix,Vector
D=os.path.abspath('models/leg-3d03')
sys.path[:0]=[D+'/src',os.path.abspath('models/kit/src')]
from finish import finish
b=bpy.data
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
with b.libraries.load(os.path.abspath('models/kit/kit.blend')) as (src,dst):
 dst.materials=[m for m in src.materials if m.startswith('K.')]
from service_routes import X,W,TT,Cs,ROUTES,RADIUS,fillet
Y=Vector((0,1,0));Z=Vector((0,0,1))
cols='shin stays spar cradle drive cylinder_1 cylinder_2 knee calf_armour rings unit_1 unit_2'.split()
with b.libraries.load(D+'/thruster.blend') as (src,dst):
 assert not set(cols)-set(src.collections)
 dst.collections=cols
for c in dst.collections:scene.collection.children.link(c)
b.objects.remove(b.collections['shin'].objects['LG-513__001'],do_unlink=True)
def group(n):
 c=b.collections.new(n);scene.collection.children.link(c);return c
with b.libraries.load(os.path.abspath('models/foot-fa02/foot-fa02.blend')) as (src,dst):dst.objects=['FA-605__001']
group('foot').objects.link(dst.objects[0])
socket=group('socket');services=group('services');parked=group('parked')
drive=socket
bpy.context.view_layer.update()
def save():
 for m in list(b.materials):
  if m.name.startswith('K.') and m.name[-4:-3]=='.' and m.name[-3:].isdigit():m.user_remap(b.materials[m.name[:-4]])
 bpy.ops.outliner.orphans_purge(do_recursive=True)
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=D+'/shin-services.blend',compress=True)
def raw(v,f,steel=0,bev=0):
 m=b.meshes.new('casting');m.from_pydata([Vector(p)*.001 for p in v],[],f)
 for mat in ['K.Frame','K.Steel','K.Chrome','K.Rubber','K.Gap','K.Bronze']:m.materials.append(b.materials[mat])
 bm=bmesh.new();bm.from_mesh(m);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
 if bev:bmesh.ops.bevel(bm,geom=list(bm.edges)+list(bm.verts),offset=bev*.001,segments=1,affect='EDGES',clamp_overlap=True)
 bm.to_mesh(m);bm.free()
 for p in m.polygons:p.material_index=steel
 o=b.objects.new('cast',m);drive.objects.link(o);return o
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
 # Preserve planar shading across the triangulated webs of the forgings.
 if o.name.startswith(('LG-345','LG-346')):
  normals=[x.vector[:] for x in m.corner_normals]
  for f in m.polygons:
   if max(abs(v) for v in f.normal)>.999999:
    for l in f.loop_indices:normals[l]=f.normal[:]
  m.normals_split_custom_set(normals)
 print(o.name,len(m.loop_triangles))
def ident(p,i):return p+'__%03d'%i
rows=list(csv.DictReader(open('design/legs/leg-components-detailed.csv')))
shin='LG-100-L__001'
def put(o,p,i,d,owner=shin,kind='',seat=None):
 sub='shin-frame' if drive==socket else 'services'
 row=next(r for r in rows if r['part_id']==p and r['subassembly']==sub and kind in r['name'])
 name=ident(p,i)+('_parked' if drive==parked else '')
 o.name=name
 assert o.name==name,(name,o.name)
 merge='flex' if p.startswith(('LG-506','LG-512')) else 'shin_frame'
 for k,v in dict(instance_id=name,part_id=p,part_name=row['name'],finish=row['finish'],category=row['category'],subassembly=sub,armor=False,provisional=True,motion_group='shin',merge_group=merge,withdrawal=list(d),owner=owner).items():o[k]=v
 if seat is not None:o['seat']=list(seat);o['axis']=list(d)
 elif o.data.users==1:
  o.data.name=name;skin(o)
 return name
def bolt(j,seat,d,owner):
 for p,n,c in [('H-12030',33,'calf_armour'),('W-12',85,'knee')]:
  o=b.objects.new('copy',b.collections[c].objects[ident(p,1)].data)
  drive.objects.link(o);o.location=seat;o.rotation_euler=d.to_track_quat('Z','Y').to_euler()
  put(o,p,n+j,d,owner,'shin socket' if j<4 else 'shin harness clamps',seat)
def combine(parts):
 bpy.ops.object.select_all(action='DESELECT')
 for o in parts:o.select_set(True)
 bpy.context.view_layer.objects.active=parts[0]
 bpy.ops.object.join()
 return parts[0]
o=extr(rect(-66,28,1481,1589,9),150,166,0,bev=2)
outline=[(1500,152),(1575,152),(1575,176),(1440,330),(1392,330),(1392,306)]
join(o,extr(outline,-30,-8,1,bev=5))
for h in [[(1500,152),(1514,152),(1406,310),(1392,326),(1392,306)],[(1559,156),(1575,156),(1575,176),(1440,330),(1422,330)]]:
 join(o,extr(h,-33.5,-4.5,1,bev=3))
join(o,turn(1,[(-75,28),(-72,31),(-66,31),(-65,29),(-61,29),(-58,32),(-9,32),(-6,29),(-2,29)],32,u=1410,v=343))
holes=[(y,z) for z in (1495,1565) for y in (-49,11)]
for y,z in holes:cut(o,cyl(0,y,z,7,145,180,24))
cut(o,cyl(1,1410,343,17,-80,-48,32),cyl(1,1410,343,17,-40,1,32))
for f in o.data.polygons:
 x,y,z=f.center*1000
 if x>300 and (y<-65 or y>-6):f.material_index=1
pins=[cyl(1,1410+u,343+v,1.65,l,h,10,steel=5) for u,v in ring(0,0,8,6)+[(0,0)] for l,h in [(-49.5,-47),(-41,-23)]]
name=put(combine([o]+pins),'LG-513',1,X)
for j,(y,z) in enumerate(holes):bolt(j,Vector((166,y,z))*.001,X,name)
drive=services
def pieces(**groups):
 parts=[]
 for name,objects in groups.items():
  q=combine(objects) if len(objects)>1 else objects[0]
  q.vertex_groups.new(name=name).add(list(range(len(q.data.vertices))),1,'REPLACE')
  parts.append(q)
 return combine(parts)
# Local axes n,b,z
def arch(r,R):
 return [(1,30-r)]+[(22+r*cos(a),30+r*sin(a)) for a in [-pi/2+i*pi/16 for i in range(17)]]+[(1,30+r),(1,30+R)]+[(22+R*cos(a),30+R*sin(a)) for a in [pi/2-i*pi/16 for i in range(17)]]+[(1,30-R)]
foot=cut(extr(rect(-18,16,-30,30,5),0,10,0,bev=1.5),cyl(0,0,0,7,-2,14,16))
body=[foot,extr(arch(15,18),-29,29),extr(arch(13.5,15),-30,30,steel=3),
 box(0,24,46,54,-29,29,2,bev=2),box(36,46,22,42,-22,21,2,bev=2)]
for z in [-25,21]:body.append(extr(arch(18,19.5),z,z+4,steel=1))
for shell in body[1:3]+body[5:]:
 cut(shell,box(9.9,40,-10,15.15,-33,33))
for y in [17,42]:body.append(box(34,54,y,y+5,-21,-9,2,bev=1))
lever=extr([(-16,46), (27,46),(34,48),(45,56),(43,62),(32,55),(26,53),(-16,54)],22,42,1,bev=1.5)
latch=[lever,cyl(1,-15,50,6,21,43,16),turn(1,[(15,3),(16,4),(49,4),(50,3)],12,1,-15,50)]
for z in (8,14,20):latch.append(box(52,54.5,24,40,z,z+2,steel=1))
clamp=pieces(body=body,latch=latch)
for j,z in enumerate([1640,1980,3000,3800]):
 d=-Y if j<2 else X
 base=Vector((100,-100,z) if j<2 else (450,-260,z))*.001
 obj=clamp if not j else clamp.copy()
 if j:drive.objects.link(obj)
 obj.location=base;obj.rotation_euler.z=-pi/2 if j<2 else 0
 obj['latch_pivot']=[.050,.032,-.015];obj['latch_axis']=[0.,1.,0.];obj['latch_open_deg']=90
 bolt(4+j,base+d*.010,d,put(obj,'LG-521',j+1,d))

# Sample each circular bend independently at up to eight degrees per span.
def smooth(points,r):
 p=list(map(Vector,points));out=[p[0]]
 for i in range(1,len(p)-1):
  a,b,c=p[i-1:i+2]
  count=max(1,ceil((b-a).angle(c-b)/radians(8)))
  q=fillet([a if i==1 else a.lerp(b,.5),b,c if i==len(p)-2 else c.lerp(b,.5)],r,count)[0]
  out.extend(q[1:-1])
 return out+[p[-1]]
def path(k):
 pts,r=ROUTES[k]
 # Run lower across the engine so the pair can lift off its noses below the feed manifold.
 if k.startswith('506A'):pts=[pts[0],Vector(pts[1])-TT*.015,(pts[2][0],pts[2][1],4.415),*pts[3:]]
 return smooth([(.472 if k in ('512','512x','ignL') and abs(x-.468)<1e-6 else x,y,z) for x,y,z in pts],r)
def sweep(points,r,n=16,mat=3):
 verts=[];faces=[];t=None
 for j,p in enumerate(points):
  a=(p-points[j-1]).normalized() if j else Vector()
  b=(points[j+1]-p).normalized() if j+1<len(points) else Vector()
  d=(a+b).normalized()
  u=d.orthogonal().normalized() if t is None else t.rotation_difference(d)@u
  v=d.cross(u);t=d
  for i in range(n):
   verts.append(p*1000+(u*cos(tau*i/n)+v*sin(tau*i/n))*(r[j] if isinstance(r,list) else r))
   if j:
    l=(j-1)*n+i;m=(j-1)*n+(i+1)%n
    faces.append((l,m,m+n,l+n))
 return raw(verts,[list(reversed(range(n))),*faces,list(range(len(verts)-n,len(verts)))],steel=mat)
def profile(p,d,pr,mat=0,n=16):
 return sweep([p+d*(x*.001) for x,r in pr],[r for x,r in pr],n,mat)
def length(q):return sum((b-a).length for a,b in zip(q,q[1:]))
def station(q,l):
 for a,b in zip(q,q[1:]):
  d=b-a
  if l<=d.length:return a+d.normalized()*l,d.normalized()
  l-=d.length
 return q[-1],d.normalized()
def cable(k):
 q=path(k);r=RADIUS[k]*1000
 parts=[sweep(q,r)]
 l=.15
 while l<length(q)-.055:
  p,d=station(q,l)
  if k!='512' or min(abs(p.z-z) for z in (1.64,1.98,3,3.8))>.045:
   parts.append(profile(p,d,[(-6,r+1.3),(6,r+1.3)],0,12))
  l+=.15
 return parts
def boot(p,d,r):
 return [profile(p,d,[(0,r+4),(9,r+4),(28,r+1)],3,12)]+[profile(p,d,[(i,r+5-i*.1),(i+3,r+5-i*.1)],0,12) for i in (4,11,18)]
def tee(k,h,r):
 p,d=station(path(k),0)
 return [profile(p,h,[(-31,r),(-20,r+3),(20,r+3),(31,r)],3,12),profile(p,d,[(0,r+2),(23,r+2),(36,RADIUS[k]*1000)],3,12)]
def trunk():
 p=Vector((.343,-.0755,1.41))
 return cable('512')+tee('ignL',Z,13)+tee('512x',Z,13)+[
  box(319,367,-131,-76,1386,1434,8,bev=3),
  profile(p,Y,[(0,15),(25.5,15)],1),
  profile(p,-Y,[(0,22),(6,22),(7,21)],1),
  profile(Vector((.472,-.23,3.86)),-Z,[(0,12),(3,15),(21,15)],0)]+boot(p-Y*.052,-Y,13)
def frame(i,s,w,t):return Cs[i]+(X*s+W*w+TT*(t if not i else -t))*.001
def plug(p,d,r,L):
 return [profile(p,d,[(0,r-2),(2,r),(L-4,r),(L,r-3)],0,12),
         profile(p,d,[(4,r+1),(10,r+1)],1,12)]+boot(p+d*(L*.001-.005),d,r-5)
xbranch=cable('512x')+tee('ignU',Z,11)+plug(path('512x')[-1],Y,15,46)
# The upper igniter cable leaves the plug's side, so the grip ends in a cap and a gland, not a boot.
p=frame(0,0,-205,283.3);q=path('ignU');g,d=station(q,length(q)-.071)
upper=cable('ignU')+[profile(p,TT,[(0,12),(2,14),(80,14),(84,11)],0,12),profile(p,TT,[(4,15),(10,15)],1,12),
 profile(g,d,[(-7,9),(-5,11),(5,11),(7,9)],3,12)]+[profile(p,TT,[(l,15),(l+4,15)],3,12) for l in (56,64,72)]+[profile(frame(0,0,-205,265),TT,[(0,11),(19,11)],1)]
lower=cable('ignL')+plug(frame(1,85,-240,435),X,13,70)+[profile(frame(1,69,-240,435),X,[(0,8),(17,8)],1)]
wait=smooth([(.14,-.42,4.10),(.09,-.42,4.07),(.09,-.42,3.55)],.03)
put(pieces(trunk=trunk(),x=xbranch,ign_u=upper,ign_l=lower,ign_u_wait=[sweep(wait,7)]+plug(wait[-1],Z,11,64)),'LG-512',1,X,'LG-513__001')
drive=parked
hank=[]
for j,(y,r) in enumerate([(-251,8),(-231,7),(-212,7)]):
 q=[(.472,-.23,3.24),(.499,y*.001,3.32),(.499,y*.001,3.70),(.534,y*.001,3.70),(.534,y*.001,3.11+j*.036)]
 hank+=[sweep(smooth(q,.017),r)]+plug(Vector(q[-1]),Z,10,48)
for z in [3380,3590]:
 hank.append(box(488,547,-262,-202,z,z+18,10,bev=2))
 hank.append(box(543,548,-243,-221,z+2,z+16,2,steel=1,bev=1))
put(pieces(trunk=trunk(),hank=hank),'LG-512',1,X,'LG-513__001')
def block(i,slide):
 # Forge in s,w,t millimetres, then orient the whole rigid assembly.
 parts=[]
 for s in [-32,32]:
  parts.extend([cyl(2,s,-260,15,265,285,16,steel=1),
   turn(2,[(285,17),(288,20),(296,20),(298,17),(312,17),(320,21)] if not i else
          [(285,18),(288,21),(297,21),(301,17),(359,17),(379,22),(395,22)],16,0,s,-260),
   cyl(2,s,-260,19,303,315,6,steel=1)])
  if i:parts.append(cyl(2,s,-260,18,343,351,16,steel=1))
 if i:
  grip=loft([(385,rect(-52,54,-286,-185,12)),(402,rect(-53,55,-290,-180,12)),
             (450,rect(-53,55,-290,-180,12)),(466,rect(-48,48,-283,-187,12))],bev=4)
  join(grip,turn(0,[(47,23),(60,23),(64,19),(77,19),(80,16)],16,u=-240,v=435))
  cut(grip,cyl(0,-240,435,10,66,83,16))
  for f in grip.data.polygons:
   if f.center.x>.074:f.material_index=1
  parts.extend([grip,cyl(2,0,-205,11,265,386,16,steel=1),
   turn(2,[(323,12),(363,12),(381,17),(392,17)],16,0,0,-205)])
  for w in range(-270,-194,12):
   parts.append(box(-40,40,w,w+7,462,470,3,steel=3))
  # Raised traction ribs wrap across the exposed flank.
  for t in range(398,455,10):
   parts.append(extr([(t-3,-49),(t-3,-54),(t-2,-55),(t+2,-55),(t+3,-54),(t+3,-49)],-270,-202,1,steel=3))
  for s in [-1,1]:
   for t in range(402,451,16):
    parts.append(box(s*46-9,s*46+9,-290,-274,t,t+6,2,steel=1))
 else:
  plate=extr(rect(-53,55,-290,-183,10),320,364,bev=5)
  cut(plate,box(-65,65,-310,-227,356,410,4),box(-19,19,-300,-186,310,410,2))
  parts.append(plate)
  # Finger ribs on the exposed face, either side of the igniter slot.
  for s in [-37,37]:
   for t in [327,338,349]:parts.append(box(s-11,s+11,-187,-180,t,t+6,2,steel=1))
 M=Matrix((X,W,-TT if i else TT)).transposed().to_4x4()
 M.translation=frame(i,0,0,slide)
 for part in parts:
  part.data.transform(M)
  if M.determinant()<0:part.data.flip_normals()
 return parts
def ferrule(p,d):
 return [profile(p,d,[(0,14),(4,17),(11,17),(13,14),(40,14),(43,12)],1),
         profile(p,d,[(13,18),(25,18)],0,6),profile(p,d,[(33,15),(40,15)],0)]
def hose(i,j,slide):
 k='506'+'AB'[i]+str(j+1);q=path(k)
 s=(-1,1)[j]
 if slide:
  pts,r=ROUTES[k]
  # Find the lowest return bend that takes up the slack.
  def ease(z):
   return smooth([*pts[:-3],(s*.0288,-.430,2.70),(s*.0288,-.430,z),Vector(pts[-1])-TT*(slide*.001)],r)
  lo,hi=2.44,2.58
  for _ in range(18):
   z=(lo+hi)/2
   if length(ease(z))>length(q):lo=z
   else:hi=z
  new=ease(z)
  print(k,'length mm',1000*length(q),1000*length(new),'bend',z)
  assert abs(length(q)-length(new))<.005
  q=new
 if not i:q[-1].x=.15*s
 parts=[sweep(q,10)]
 for l in [.33,.68]:
  p,d=station(q,length(q)*l)
  parts.append(profile(p,d,[(-10,11),(-8,13),(8,13),(10,11)],0))
 if i:
  parts+=ferrule(q[0],Y)
  p,d=station(q,length(q)-.038)
  parts+=ferrule(p,-d)
 else:
  parts+=ferrule(q[-1],s*X)
  p,d=station(q,.084)
  parts+=ferrule(p,d)
 return parts
for i,slide in [(0,0),(1,0),(1,80)]:
 drive=parked if slide else services
 parts=block(i,slide)
 rigid=sum(len(o.data.vertices) for o in parts)
 for j in range(2):parts+=hose(i,j,slide)
 parts[0]['rigid_vertices']=rigid
 put(combine(parts),'LG-506-'+'AB'[i],1,-TT if i else TT,ident('LG-454',1+i))
for col,count in [(socket,9),(services,15),(parked,2)]:
 assert len(col.objects)==count
 for o in col.objects:
  if o.vertex_groups:assert all(len(v.groups)==1 for v in o.data.vertices)
  if o.name.startswith("LG-"):assert len(o.data.loop_triangles)<={"LG-512":9000,"LG-521":1500,"LG-506":6000,"LG-513":4000}[o.name[:6]]
save()
