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
from services_geometry import *
for file,cols in [('thruster','shin stays spar cradle drive cylinder_1 cylinder_2 knee calf_armour thigh_armour rings unit_1 unit_2'.split())]:
 with b.libraries.load(D+'/'+file+'.blend') as (src,dst):
  assert set(cols)<=set(src.collections)
  dst.collections=cols
 for c in dst.collections:scene.collection.children.link(c)
bpy.context.view_layer.update()
for m in list(b.materials):
 if m.name.startswith('K.') and m.name[-4]=='.' and m.name[-3:].isdigit():
  m.user_remap(b.materials[m.name[:-4]]);b.materials.remove(m)
def group(n):
 c=b.collections.new(n);scene.collection.children.link(c);return c
drive=col=group('block')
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
front=(0,1,0);rear=(0,-1,0);inner=(1,0,0);up=(0,0,1);diag=(.707,-.707,0)
spar='LG-120-L__001'
def pack(parts):
 o,*others=parts
 bm=bmesh.new()
 for q in parts:bm.from_mesh(q.data)
 bm.to_mesh(o.data);bm.free()
 for q in others:b.objects.remove(q,do_unlink=True)
 return o
def put(o,p,i,d,owner,kind='',seat=None):
 row=next(r for r in rows if r['part_id']==p and r['subassembly']=='services' and kind in r['name'])
 if col not in o.users_collection:
  col.objects.link(o)
  if col!=drive and drive in o.users_collection:drive.objects.unlink(o)
 name=ident(p,i);o.name=name
 assert o.name==name,(name,o.name)
 shin=p=='LG-505' or owner.startswith('LG-505') and seat is not None
 merge='calf_internal' if shin else 'flex' if p in ('LG-255','LG-502-A','LG-502-B','LG-504','LG-511') else 'thigh_services'
 for k,v in dict(instance_id=name,part_id=p,part_name=row['name'],finish=row['finish'],category=row['category'],subassembly=row['subassembly'],armor=False,provisional=True,motion_group='shin' if shin else 'thigh',merge_group=merge,withdrawal=list(d),owner=owner).items():o[k]=v
 if seat is not None:o['seat']=list(seat);o['axis']=list(d)
 else:o.data.name=name;skin(o)
 return name
def pieces(name,tags):
 """Vertex groups for export pieces, and each vertex's share of the barrel's motion."""
 o=b.objects[name];assert sum(len(t[2]) for t in tags)==len(o.data.vertices),name
 at=o.data.attributes.new('follow','FLOAT','POINT');k=0
 for g,_,w in tags:
  vg=o.vertex_groups.get(g) or o.vertex_groups.new(name=g)
  vg.add(range(k,k+len(w)),1,'REPLACE')
  for i,x in enumerate(w):at.data[k+i].value=x
  k+=len(w)
def flex(o,g,n):
 return g,o,follow(n,[v.co*1000 for v in o.data.vertices])
def rigid(o,g,w):return g,o,[w]*len(o.data.vertices)
def mount(parts,p,i,d,points,bolt,bi,wi,kind,owner=spar):
 big=bolt=='H-24070';a=next(j for j,v in enumerate(d) if v)
 name=put(pack(parts),p,i,d,owner)
 for j,pt in enumerate(points):
  for part,num in [(bolt,bi+j),('W-24' if big else 'W-12',wi+j)]:
   template='H-12040' if part=='LG-H12230' else part
   mesh=b.objects[ident(template,25 if part=='W-24' else 1)].data
   if part=='LG-H12230':
    mesh=mesh.copy()
    for v in mesh.vertices:
     if v.co.z<0:v.co.z-=.19
    finish(mesh);mesh.name='LG-H12230__001'
   o=b.objects.new('copy',mesh)
   o.location=Vector(pt)*.001;o.rotation_euler=Vector(d).to_track_quat('Z','Y').to_euler()
   put(o,part,num,d,name,kind,o.location)
 return name
def drill(o,a,points,r=7,depth=250):
 for p in points:cut(o,cyl(a,p[(a+1)%3],p[(a+2)%3],r,p[a]-depth,p[a]+depth,24))
 return o
def save():
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=D+'/thigh-services.blend',compress=True)
def tube(P,r,m=1,**kw):return raw(*sweep(P,r,**kw),m)
def collar(p,d,prof,m=1,n=16):return raw(*sleeve(p,d,prof,n),m)
# Recessed backbone and three tiered dry-break castings.
pts=[(x,532,z) for x in (-205,45) for z in (8055,8325)]
parts=[drill(box(-230,70,490.5,532,8030,8350,10,bev=4),1,pts,13),
 box(-172,12,525,640,8040,8340,8,steel=4,bev=4)]
for x in (-230,70):
 cut(parts[0],box(x-30,x+30,480,545,8095,8285,bev=9))
for z,Z,y in [(8030,8112,672),(8118,8170,681),(8176,8350,690)]:
 q=box(-177,17,531,y,z,Z,14,bev=8)
 if y==690:cut(q,cyl(1,8230,-80,35,658,700,32))
 parts.append(q)
 for x in (-153,-7):
  for h in ([z+22,Z-22] if y==690 else [(z+Z)/2]):
   parts.extend([cyl(1,h,x,10,y-2,y+1,10,steel=4),cyl(1,h,x,7,y,y+4,6,steel=1,bev=1)])
parts.append(cut(cyl(1,8230,-80,44,682,690,32,steel=1,bev=2),cyl(1,8230,-80,35,670,700,32)))
lines=['501a','501b','503a','503b','510']
sockets=[]
for n in lines:
 P,_=split(n);r=RADIUS[n]*1000
 if n.startswith('501'):P=P[:-2]+P[-1:]
 parts.append(tube(P,r,3 if n=='510' else 1,end=rear))
 if n!='510':
  parts.extend([collar(P[0],(0,0,-1),[(-1,18),(12,18),(15,16),(34,16),(38,12)]),
   collar(P[0],(0,0,-1),[(15,18),(27,18)],0,6)])
 else:parts.append(collar(P[0],(0,0,-1),[(0,15),(24,15)],0))
 if n.startswith('501'):
  # The run is still bending here: the socket follows it, or the pipe leaves through its side.
  back=split(n)[0][::-1];L=lengths(back);prof=[(0,17),(8,17),(11,15),(18,14.8),(25,14.7),(36,14.5),(40,12)]
  sockets.append(raw(*sweep([point(back,L,t) for t,_ in prof],[q for _,q in prof],start=front),1))
 else:sockets.append(collar(P[-1],front,[(0,17),(8,17),(11,15),(36,14.5),(40,12)]))
parts.extend(sockets[:2]+[join(*sockets[2:])])
block=mount(parts,'LG-250-L',1,front,pts,'H-24070',41,103,'service block')
P=route('255_parked');L=lengths(P)
ts=np.arange(70,L[-1]-48,6)
parts=[tube([point(P,L,t) for t in ts],[25 if i%2 else 22 for i in range(len(ts))],3),
 collar(P[0],front,[(.5,33),(13,33),(17,30),(53,30),(62,27),(71,24)],1,24),
 collar(P[0],front,[(16,33),(39,33)],0,6),
 collar(P[-1],up,[(0,25),(3,28),(18,28),(24,25),(56,24)]),
 collar(P[-1],up,[(5,28.6),(14,28.6)],0,12)]
put(pack(parts),'LG-255',1,front,block)
for j,z in enumerate((8050,7750)):
 pts=[(x,180,z) for x in (150,210)]
 foot=drill(box(130,230,160.5,180,z-20,z+20,5,bev=3),1,pts)
 hook=cut(box(147,213,195,231,z-22,z+22,4,bev=3),cyl(2,180,225,26, z-30,z+30,32))
 drill(hook,1,pts,15.5)
 parts=[foot,hook,box(166,194,178,199,z-16,z+16,bev=2)]
 mount(parts,'LG-256',j+1,front,pts,'H-12030',23+2*j,61+2*j,'U-loop clips')
# The clips and guard screws are repeated stock.
clip=b.objects['LG-256__002']
clip.data=b.objects['LG-256__001'].data
clip.location.z=-.300
if 'block' in sys.argv:save();sys.exit(0)
col=group('channel')
# Knee distributor with four open seats, two inspection plugs.
pts=[(x,-380,z) for x in (-110,110) for z in (6790,6990)]
q=box(-145,145,-424,-360.5,6750,7095,8,bev=8)
for x,y,z in pts:
 cut(q,box(min(x*2,x*.77),max(x*2,x*.77),-450,y,z-23,z+23,bev=4))
parts=[drill(q,1,pts),extr(rect(6788,6980,-75,75,14),-435,-422,1,bev=4)]
for z in (6825,6940):
 parts.extend([cyl(1,z,0,27,-435,-430,20,steel=1),cyl(1,z,0,18,-435,-432,6,bev=2)])
def port(q,p,d,r=11,depth=10):
 # Counterbore and dark blank at its floor
 p=Vector(p);d=Vector(d)
 cut(q,collar(p,d,[(-depth,r),(6,r)]))
 parts.append(collar(p,d,[(-depth-1,r-.5),(-depth+1,r-.5)],4))
for n in ['501a','501b','502i1','502i2','502o1','502o2']:
 p=route(n)[-1 if n.startswith('501') else 0]
 d=(1 if p.x>0 else -1,0,0)
 port(q,p,d)
 cut(q,collar(p,d,[(-3,14),(1,14)]))
 parts.append(cut(collar(p,d,[(-5,14),(0,14)],1),collar(p,d,[(-7,11),(2,11)])))
man=mount(parts,'LG-500',1,rear,pts,'H-12040',37,65,'knee manifold')
for names,pid in [(lines[:2],'LG-501-L'),(lines[2:4],'LG-503-L'),(lines[4:],'LG-510')]:
 parts=[];tags=[]
 for n in names:
  _,P=split(n)
  if n.startswith('501'):P=P[:1]+P[2:]
  if n.startswith('503'):
   P=[v for v in P if v.z>6070 or v.x<-120]+[P[-1]-Vector((16,0,0)),P[-1]-Vector((12,0,0)),P[-1]]
   parts.append(tube(P,[10]*(len(P)-2)+[17,17],start=rear,end=inner))
   continue
  parts.append(tube(P,RADIUS[n]*1000,3 if n=='510' else 1,start=rear))
  parts.append(collar(P[0],rear,[(0,14),(9,14),(12,11)],0,6))
  if n=='510':parts.extend(raw(*a) for a in bands(P,10,True))
  if n.startswith('501'):
   parts.append(collar(P[-1],inner,[(.4,14),(15,14),(19,11)]))
  else:
   parts.append(collar(P[-1],(-1,0,0),[(0,17),(9,17),(13,13),(19,13)]))
 if pid=='LG-510':
  for s,n in [(-1,'510o'),(1,'510i')]:
   P=run(n);r=RADIUS[n]*1000;h=[tube(P,r,3,n=12),*(raw(*a) for a in bands(P,r,True))]
   if not tags:tags.extend(rigid(q,'harness',0) for q in parts)
   side='outer' if s<0 else 'inner'
   parts.extend(h);tags.extend(flex(q,'branch_'+side,n) for q in h)
   grip=GRIP(s);C=ELBOW(s);d=(C-grip).normalized();A=C-d*14;B=C+Vector((12*s,0,0))
   new=[collar(grip,d,[(0,10),(84,10),(90,13),(106,13),(110,10),(123,9)],0,12),
        collar(grip,d,[(0,14),(24,14)],1,8),
        tube([A.lerp(C,t).lerp(C.lerp(B,t),t) for t in (0,.25,.5,.75,1)]+[C+Vector(((340-318-.4)*s,0,0))],9,1,n=12,start=d,end=(s,0,0))]
   parts.extend(new);tags.extend(rigid(q,'plug_'+side,1) for q in new)
 name=put(pack(parts),pid,1,diag if pid=='LG-501-L' else rear,block)
 if tags:pieces(name,tags)
for s,h,pid,side in [(-1,'o','LG-502-A','outer'),(1,'i','LG-502-B','inner')]:
 parts=[];tags=[]
 for k in ('1','2'):
  n='502'+h+k;P=route(n);r=RADIUS[n]*1000
  d=(s,0,0);gap=Vector(d)*.4;P[0]+=gap;P[-1]-=gap
  hose=[tube(P,r,3,start=d,end=d),*(raw(*a) for a in bands(P,r,False))]
  ends=([collar(P[0],d,[(.5,14),(6,14),(9,12),(24,12)]),
   collar(P[0],d,[(6,14),(17,14)],0,6),
   collar(P[-1],(-s,0,0),[(.5,14),(10,14),(13,12),(82,12),(85,10)]),
   collar(P[-1],(-s,0,0),[(62,12),(84,12)],0,6)])
  parts.extend(hose+ends)
  tags.extend([*(flex(q,'hose_'+side,n) for q in hose),*(rigid(q,'hose_'+side,0) for q in ends[:2]),*(rigid(q,'valve_'+side,1) for q in ends[2:])])
 pieces(put(pack(parts),pid,1,rear,man),tags)
# One-piece saddles, fitted over the runs: every bore opens towards the spar.
def slot(n,d,lo,hi,r=12.3,k=12):
 """Convex cutters covering run n and the way it leaves the saddle along d."""
 P=split(n)[1];P=P[:1]+P[1:-1:2]+P[-1:];out=[]
 for p,q in zip(P,P[1:]):
  if any(max(p[a],q[a])<lo[a]-20 or min(p[a],q[a])>hi[a]+20 for a in range(3)):continue
  t=(q-p).normalized();v,_=sweep([p-t*2,q+t*2],r,k)
  bm=bmesh.new()
  for w in [*v,*[w+Vector(d)*70 for w in v]]:bm.verts.new(w*.001)
  h=bmesh.ops.convex_hull(bm,input=list(bm.verts))
  bmesh.ops.delete(bm,geom=list({g for g in h['geom_interior']+h['geom_unused'] if isinstance(g,bmesh.types.BMVert)}),context='VERTS')
  m=b.meshes.new('slot');bm.to_mesh(m);bm.free()
  for mat in ['K.Frame','K.Steel','K.Chrome','K.Rubber','K.Gap','K.Bronze']:m.materials.append(b.materials[mat])
  o=b.objects.new('slot',m);drive.objects.link(o);out.append(o)
 return out
for j in range(3):
 if j==0:
  pts=[(320,y,7900) for y in (-20,80)];runs=lines[2:];out=inner
  foot=box(300.5,320,-125,100,7888.5,7920,4,bev=3)
  lo,hi=(300.5,-210,7800),(360,-105,7920)
  pad=box(358,370,-192,-123,7818,7902,6,bev=1)
 elif j==1:
  pts=[(440,y,7050) for y in (110,230)];runs=lines[:2];out=inner
  foot=box(420.5,440,90,241,7038,7068,4,bev=3)
  lo,hi=(420.5,128,7002),(480,211,7100)
  pad=box(478,490,142,197,7018,7084,6,bev=1)
 else:
  pts=[(x,-379.7,7130) for x in (170,290)];runs=lines[2:];out=rear
  foot=box(150,310,-379.7,-360.5,7110,7158,4,bev=3)
  lo,hi=(150,-440,7150),(310,-360.5,7250)
  pad=box(170,290,-450,-438,7166,7234,6,bev=1)
 q=cut(join(box(lo[0],hi[0],lo[1],hi[1],lo[2],hi[2],6,bev=4),foot),pad)
 for n in runs:cut(q,*slot(n,[-v for v in out],lo,hi))
 drill(q,int(j==2),pts)
 bm=bmesh.new();bm.from_mesh(q.data)
 bmesh.ops.dissolve_limit(bm,angle_limit=.01,verts=bm.verts,edges=bm.edges)
 bm.to_mesh(q.data);bm.free()
 mount([q],'LG-520-'+'ABC'[j],1,out,pts,'H-12030',27+2*j,73+2*j,'run clamp blocks')
pts=[(x,-566,z) for x in (-60,60) for z in (6180,6660,7120)]
# Pressed panel, 3 thick: the outer form less the same form set back.
def tray(z,Z,x,X,y,Y,s,c):return loft([(y,rect(z+s,Z-s,x+s,X-s,c)),(Y,rect(z,Z,x,X,c))],1)
beads=[(x-13,x+13,*r) for x in (-60,60) for r in ((6224,6616),(6704,7076))]+[(-17,17,6190,7076)]
q=join(extr(rect(6100,7120,-185,185,10),-559,-548,1,bev=1),tray(6122,7200,-136,136,-568,-557,11,18))
back=join(extr(rect(6104,7200,-181,181,8),-556,-530,1),tray(6123.5,7200,-134.5,134.5,-565,-554,11,18))
for x,X,z,Z in beads:
 cut(q,loft([(-569,rect(z,Z,x,X,8)),(-563.5,rect(z+6,Z-6,x+6,X-6,5))],1))
 cut(back,loft([(-566,rect(z-2,Z+2,x-2,X+2,8)),(-560.5,rect(z+4,Z-4,x+4,X-4,5))],1))
for x,y,z in pts:
 cut(q,turn(1,[(-569,28),(-563.5,23)],16,0,z,x))
 cut(back,turn(1,[(-566,30),(-560.5,25)],8,0,z,x))
cut(q,back,box(-200,200,-600,-500,7120,7300))
# Exits below for the harness, at both sides for its branches and the moving hoses.
cut(q,box(-172,-128,-556,-530,6090,6106),*[extr(rect(6200,6430,*sorted((152*s,210*s)),16),-600,-500,1) for s in (-1,1)])
parts=[q]
for x,y,z in pts:
 cut(q,cyl(1,z,x,17,-580,-550,16))
 parts.append(turn(1,[(-566,16.5),(-564.5,18),(-360.5,18)],16,0,z,x))
 drill(parts[-1],1,[(x,y,z)])
mount(parts,'LG-230',1,rear,pts,'LG-H12230',1,79,'cable guard')
for j in range(2,7):
 b.objects[ident('LG-H12230',j)].data=b.objects['LG-H12230__001'].data
col=group('crossover')
pts=[(x,y,4480) for x in (-100,100) for y in (-930,-830)]
q=box(-150,150,-960,-815,4460.5,4525,8,bev=6)
for x,y,z in pts:
 cut(q,box(min(x*.8,x*2),max(x*.8,x*2),y-20,y+20,z,4550,bev=3))
drill(q,2,pts)
step=box(-150,150,-815,-700,4460.5,4580,7,bev=5)
turret=box(100,160,-815,-700,4580,4625,4,bev=3)
# Relieved faces leave the port bosses, a stepped shoulder and two feet at full height.
def relieve(o,c,*bosses):cut(o,cut(c,*bosses))
relieve(step,box(-170,170,-704.5,-690,4440,4600),*[cyl(1,4560,29*s,19,-720,-680,14) for s in (-1,1)])
relieve(turret,box(90,170,-704.5,-690,4570,4640),cyl(1,4600,140,17,-720,-680,14))
for s in (-1,1):
 relieve(step,box(*sorted((145.5*s,170*s)),-830,-690,4440,4600),cyl(0,-790,4500,18,130*s,180*s,14) if s>0 else cyl(0,-790,4500,18,-180,-130,14))
cut(step,box(-170,92,-830,-786,4553,4600),box(-170,-124,-830,-690,4553,4600))
relieve(q,box(-170,170,-980,-800,4519,4540),loft([(4510,rect(-56,56,-944,-836,10)),(4540,rect(-50,50,-938,-842,10))]))
for o in (q,step):cut(o,box(-64,64,-990,-690,4440,4468.5))
parts=[q,step,turret]
for y in (-912,-868):
 cut(q,cyl(2,0,y,13,4520,4540,12));parts.extend([cyl(2,0,y,12,4515,4522,8,steel=1),cyl(2,0,y,7,4520,4524,6,steel=1)])
for _,B,*_ in LOOPS.values():
 p=Vector(B)*1000
 port(turret,p,(-1,0,0),11)
 cut(turret,collar(p,inner,[(-1,12.8),(3,12.8)]))
 parts.append(cut(collar(p,inner,[(0,12.8),(4,12.8)]),collar(p,inner,[(-1,11),(6,11)])))
for s in (-1,1):
 port(step,(29*s,-700,4560),front)
 port(step,(150*s,-790,4500),(s,0,0))
port(turret,(140,-700,4600),front)
mount(parts,'LG-505',1,up,pts,'H-12040',41,69,'feed manifold','LG-440__001')
for p,names,host in [('LG-504',['504a','504b'],'LG-503-L'),('LG-511',['511'],'LG-510')]:
 put(pack([raw(*a) for n in names for a in crossover(n,Matrix.Identity(4))[0]]),p,1,rear,ident(host,1))
save()
