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
for file,cols in [('shin',['shin','stays']),('spar',['spar']),('cradle',['cradle']),('../leg-3d02/leg-3d02',['knee','calf_armour','thigh_armour'])]:
 with b.libraries.load(os.path.abspath(D+'/'+file+'.blend')) as (src,dst):dst.collections=cols
 for c in dst.collections:scene.collection.children.link(c)
bpy.context.view_layer.update()
from drill_knee_holes import drill,pattern
def group(n):
 c=b.collections.new(n);scene.collection.children.link(c);return c
drill(group('hosts'))
drive=group('drive')
c1=group('cylinder_1')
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
def put(o,p,i,d,owner,kind='',seat=None):
 sub='knee-drive' if col==drive else 'knee-cylinder'
 row=next(r for r in rows if r['part_id']==p and r['subassembly']==sub and kind in r['name'])
 if col not in o.users_collection:
  col.objects.link(o)
  if col!=drive and drive in o.users_collection:drive.objects.unlink(o)
 name=ident(p,i);o.name=name
 assert o.name==name,name
 for k,v in dict(instance_id=name,part_id=p,part_name=row['name'],finish=row['finish'],category=row['category'],subassembly=sub,armor=False,provisional=True,motion_group=motion,merge_group=merge,withdrawal=list(d),owner=owner).items():o[k]=v
 if seat is not None:o['seat']=list(seat);o['axis']=list(d)
 elif o.data.users==1:
  o.data.name=p;skin(o)
 return name
def copy_mesh(o):
 return b.objects.new('copy',o.data)
def bolt(p,i,w,seat,d,owner,kind):
 for part,num in [(p,i),('W-24' if p=='H-24070' else 'W-12',w)]:
  o=copy_mesh(b.objects[ident(part,25 if part=='W-24' else 1)])
  o.location=seat;o.rotation_euler=Vector(d).to_track_quat('Z','Y').to_euler()
  put(o,part,num,d,owner,kind,seat)
rear=(0,-1,0)
col=drive
for upper in (True,False):
 motion='thigh' if upper else 'shin';merge=motion+'_frame'
 y,z=(-560,6550) if upper else (-380,4780)
 h=1 if upper else -1
 for j,s in enumerate((-1,1)):
  out=(s,0,0);idx=1+j+2*(not upper)
  if upper:
   o=extr(rect(6245,6575,145,404.5,22),-405,-360.5,1,bev=8)
   join(o,box(360,565,-454.5,-390,6430,6575,bev=8),
        loft([(-442,rect(6420,6575,435,580,18)),(-400,rect(6420,6575,435,580,18)),(-200,rect(6455,6540,435,540,18))],1,bev=9),
        extr([(-400,6359),(-400,6460),(-481,6460),(-481,6440)],345,395,0,bev=8))
  else:
   o=extr(rect(-315,-65,4105,4600,25),450.5,495.5,0,bev=8)
   join(o,extr([(-274.5,4500),(-155,4500),(-105,4550),(-105,4700),(-145,4740),(-274.5,4740)],345,580,0,bev=9),
        extr([(4500,440),(4500,485),(4575,485),(4640,405),(4640,366),(4574,366)],-308,-258,1,bev=7))
  for l,r in [(345,405),(515,580)]:
   prof=[(-610,6470),(-540,6400),(-395,6400),(-395,6575),(-485,6575),(-552,6642)] if upper else [(-460,4720),(-240,4500),(-150,4500),(-150,4740),(-296,4740),(-397,4841)]
   join(o,extr(prof,l,r,0,bev=8),turn(0,[(l,97),(l+8,105),(r-8,105),(r,97)],u=y,v=z))
  cut(o,cyl(0,y,z,48,330,590,64),cyl(0,y,z,65.5,572,590,64),cyl(0,y+55,z+55*h,6.25,558,590,32))
  for x0,y0,z0 in pattern(upper,1):
   cut(o,cyl(1,z0,x0,13,-420,-350,32) if upper else cyl(0,y0,z0,13,440,510,32))
  if s<0:
   o.data.transform(Matrix.Diagonal((-1,1,1,1)));o.data.flip_normals()
  br=put(o,('LG-345-' if upper else 'LG-346-')+'AB'[j],1,rear if upper else (s*.7071,-.7071,0),'LG-120-L__001' if upper else 'LG-100-L__001')
  for k,p in enumerate(pattern(upper,s)):
   n=4*(idx-1)+k;d=rear if upper else out
   bolt('H-24070',25+n,87+n,Vector(p)*.001+Vector(d)*(.045 if upper else .0455),d,br,'upper' if upper else 'lower')
  if idx==1:
   pin=turn(0,[(335,44),(338.5,47.5),(572.2,47.5),(572.2,64),(573.2,65),(579,65),(580,64),(580,47.5),(597,47.5),(600,44.5),(600,30),(612,30),(615,27)],mat=1)
   key=extr([(27,43),(43,27),(72,47),(72,61),(61,72),(47,72)],580.5,588.5,0,steel=1,bev=1.5)
   cut(key,cyl(0,55,55,7,578,591,32))
  else:pin=copy_mesh(pin);key=copy_mesh(key)
  for obj in (pin,key):
   obj.location=(0,y*.001,z*.001)
   obj.rotation_euler=Matrix.Diagonal((s,s*h,h)).to_euler()
  # Keep the tongue on the forward diagonal for both hands.
  if s*h<0:key.rotation_euler=(Matrix.Rotation(-h*pi/2,3,'X')@Matrix.Diagonal((s,s*h,h))).to_euler()
  put(pin,'LG-P95280',idx,out,br)
  keep=put(key,'LG-K95',idx,out,br)
  bolt('H-12030',idx+2,idx+16,Vector((s*588.5,y+55,z+h*55))*.001,out,keep,'keeper')
# Cylinder-local X outboard, Y transverse, Z along stroke.
col=c1
origin=Vector((-.46,-.56,6.55))
down=Vector((0,.18,-1.77)).normalized()
R=Matrix(((-1,0,0),(0,-down.z,down.y),down)).transposed()
X=Vector((1,0,0));Z=Vector((0,0,1))
def part(o,n,d,parent,i=1):
 global motion,merge
 side='rod' if n in (343,344,350,353,354) or i==2 else 'barrel'
 merge='knee_cylinder_'+side;motion='knee_'+side+'_1'
 o.rotation_euler=R.to_euler();o.location=origin+R@o.location
 return put(o,'LG-'+str(n),i,R@d if d!=rear else rear,parent)
def screw(i,w,p,d,owner,kind,long=False):
 bolt('H-12040' if long else 'H-12030',i,w,origin+R@(Vector(p)*.001),R@d,owner,kind)
def eye(o,a):
 join(o,turn(0,[(-50,97),(-42,105),(42,105),(50,97)],v=a))
 cut(o,cyl(0,0,a,75,-35.5,60,64),cyl(0,0,a,66,-60,-34,64))
def land(l,r,t,T,w,k):
 return extr([(t+k,l),(t,l+k),(t,r-k),(t+k,r),(T-k,r),(T,r-k),(T,l+k),(T-k,l)],-w,w,1,bev=3)
o=turn(2,[(170,73),(177,80),(392,80),(396,84),(418,84),(422,80),(887,80),(891,84),(913,84),(917,80),(921,80),(925,76)])
join(o,turn(2,[(50,44),(56,50),(122,50),(128,44),(145,44),(170,50),(180,50)]))
eye(o,0)
join(o,land(-100,-36,190,390,60,10),land(60,115,800,880,23,12))
for a in (455,855):join(o,land(-84,-56,a-23,a+23,20,7))
cut(o,cyl(2,0,0,62,190,940,64),cyl(0,0,840,10.5,84,125,32))
for a in (215,365):
 for y in (-45,45):cut(o,cyl(0,y,a,6.25,-110,-79,32))
for a in (455,855):cut(o,cyl(0,0,a,6.25,-90,-68,32))
bar=part(o,341,rear,'LG-345-A__001')
o=turn(2,[(875.5,59),(878,61.5),(936,61.5)])
join(o,turn(2,[(935,82),(941,88),(979,88),(985,82)],8,1))
cut(o,cyl(2,0,0,45.5,870,990,64),cyl(2,0,0,55,970,990,64))
gland=part(o,342,Z,bar)
part(cut(turn(2,[(970.5,54.5),(983,54.5),(985,52.5)],mat=3),cyl(2,0,0,45.5,967,990,64)),351,Z,gland)
o=turn(2,[(795,58),(798.5,61.5),(861.5,61.5),(865,58),(865,45),(1629,45),(1629,35),(1677,35),(1680,32)],mat=2)
for f in o.data.polygons:
 if f.center.z<.865 or f.center.z>1.629:f.material_index=1
rod=part(o,343,Z,bar)
o=turn(2,[(1629.5,81),(1633.5,85),(1645,85),(1650,80),(1668,50),(1730,50)])
eye(o,1779)
cut(o,cyl(2,0,0,35.5,1625,1683,64))
for y in (-66,66):cut(o,cyl(2,0,y,6.25,1620,1647,32))
end=part(o,344,Z,rod)
for i,parent in enumerate((bar,end),1):
 if i==1:
  bearing=turn(0,[(-49.5,53),(-46,56),(-41,59.78),(-35,63.48),(-35,65),(-33.5,66),(-35,67),(-35,71.5),(-32,74.5),(32,74.5),(35,71.5),(35,67),(33.5,66),(35,65),(35,63.48),(41,59.78),(46,56),(49.5,53)],mat=1)
  cut(bearing,cyl(0,0,0,48,-55,55,64))
  ret=cut(cyl(0,0,0,74.5,35.5,40,64,steel=1),cyl(0,0,0,66,34,42,64),box(62,80,-2,2,34,42))
 else:
  bearing=copy_mesh(bearing);ret=copy_mesh(ret)
  bearing.location.z=ret.location.z=1.779
 part(bearing,347,X,parent,i);part(ret,348,X,parent,i)
o=extr(rect(-60,60,200,380,10),-119.5,-100.5,0,bev=3)
join(o,extr(rect(-52,52,234,346,12),-165,-114,0,bev=5))
for a in (265,315):
 cut(o,cyl(0,0,a,16,-170,-161,24))
 join(o,cyl(0,0,a,15,-165,-160,24,steel=1,bev=1))
 cut(o,cyl(0,0,a,7,-170,-162,6))
for a in (215,365):
 for y in (-45,45):cut(o,cyl(0,y,a,7,-125,-95,32))
val=part(o,349,-X,bar)
for k,(a,y) in enumerate((a,y) for a in (215,365) for y in (-45,45)):
 screw(13+k,21+k,(-119.5,y,a),-X,val,'valve',True)
o=extr(rect(-20,20,440,870,6),-98.5,-84.5,0,bev=3)
join(o,box(-120,-95,-18,18,475,814,5,bev=3),box(-120,-95,-20,20,816,826,4,steel=1,bev=2),cyl(2,-109,0,6,824,840,24,steel=3))
for a in (455,855):cut(o,cyl(0,0,a,7,-105,-80,32))
sensor=part(o,352,-X,bar)
for k,a in enumerate((455,855)):screw(7+k,25+k,(-98.5,0,a),-X,sensor,'sensor')
o=cyl(2,0,0,85,1617,1629,64,bev=3)
join(o,box(60,115,-28,28,1617,1629,6,bev=3),box(93,115,-28,28,1535,1629,5,bev=4))
cut(o,cyl(2,0,0,46.5,1610,1635,64),box(-100,0,-46.5,46.5,1610,1635))
for y in (-66,66):cut(o,cyl(2,0,y,7,1610,1635,32))
for a in (1555,1595):cut(o,cyl(0,0,a,6.25,90,120,32))
collar=part(o,350,X,end)
for k,y in enumerate((-66,66)):screw(9+k,27+k,(0,y,1617),-Z,collar,'collar')
o=extr(rect(-30,30,805,1620,14),115.5,129.5,0,steel=1,bev=3)
for a in (840,1555,1595):cut(o,cyl(0,0,a,10.5 if a==840 else 7,110,135,32))
rail=part(o,353,X,collar)
for k,a in enumerate((1555,1595)):screw(17+k,29+k,(129.5,0,a),X,rail,'rail',True)
o=turn(0,[(86.5,8),(88.5,10),(135,10),(135,16),(137,18),(148,18),(150,16)],48,1,0,840)
for v in o.data.vertices:
 x,y,z=v.co
 if .136<x<.149 and round(atan2(z-.84,y)*48/tau)%2:v.co=(x,y*.93,.84+(z-.84)*.93)
part(o,354,X,rail)
for m in list(b.materials):
 if m.name.startswith('K.') and m.name[-4:-3]=='.' and m.name[-3:].isdigit():
  m.user_remap(b.materials[m.name[:-4]])
def save():
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=D+'/knee-drive.blend')
assert len(drive.objects)==52 and len(c1.objects)==34
if '--first' not in sys.argv:
 c2=group('cylinder_2')
 pivot2=Vector((.46,-.56,6.55))
 spin=Matrix.Translation(pivot2)@Matrix.Rotation(pi,4,down)@Matrix.Translation(-origin)
 names={'LG-345-A__001':'LG-345-B__001'}
 bpy.context.view_layer.update()
 for o in c1.objects:
  p=o['part_id']
  n={'LG-347':2,'LG-348':2,'H-12030':4,'H-12040':6,'W-12':10}.get(p,1)
  names[o.name]=ident(p,int(o.name[-3:])+n)
 for o in c1.objects:
  q=o.copy();c2.objects.link(q);q.name=names[o.name];q['instance_id']=q.name
  q.matrix_world=spin@o.matrix_world
  q['owner']=names[o['owner']]
  q['motion_group']=o['motion_group'][:-1]+'2'
  for key in ('withdrawal','axis','seat'):
   if key in o:q[key]=list((spin if key=='seat' else spin.to_3x3())@Vector(o[key]))
 b.objects['LG-341__002']['withdrawal']=list(rear)
 assert len(c2.objects)==34
save()
