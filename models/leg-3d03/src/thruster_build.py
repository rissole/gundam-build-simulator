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
for file,cols in [('shin',['shin','stays']),('spar',['spar']),('cradle',['cradle']),('knee-drive',['drive','cylinder_1','cylinder_2']),('../leg-3d02/leg-3d02',['knee','calf_armour','thigh_armour'])]:
 with b.libraries.load(os.path.abspath(D+'/'+file+'.blend')) as (src,dst):
  assert set(cols)<=set(src.collections),file
  dst.collections=cols
 for c in dst.collections:scene.collection.children.link(c)
bpy.context.view_layer.update()
def group(n):
 c=b.collections.new(n);scene.collection.children.link(c);return c
import raise_ring_bolts as mesh
from raise_ring_bolts import raw,turn,extr,rect,cyl,join,cut,skin,studs
for m in list(b.materials):
 if m.name.startswith('K.') and m.name[-4]=='.' and m.name[-3:].isdigit():
  m.user_remap(b.materials[m.name[:-4]]);b.materials.remove(m)
rows=list(csv.DictReader(open('design/legs/leg-components-detailed.csv')))
def ident(p,i):return p+'__%03d'%i
R=Matrix.Rotation(radians(102),3,'X')
S,Y,Z=Matrix.Identity(3).col
C=[Vector((0,-.865296,z)) for z in (4.025538,2.875538)]
rings=group('rings')
one=group('unit_1')
def put(o,p,i,d,owner,kind='',seat=None,rot=None):
 sub='thruster-cradle' if col==rings else 'thruster-unit'
 row=next(r for r in rows if r['part_id']==p and r['subassembly']==sub and kind in r['name'])
 if col not in o.users_collection:col.objects.link(o)
 name=ident(p,i);o.name=name
 assert o.name==name,o.name
 axis=R@d
 for k,v in dict(instance_id=name,part_id=p,part_name=row['name'],finish=row['finish'],category=row['category'],subassembly=sub,armor=False,provisional=True,motion_group='shin',merge_group='calf_internal' if col==rings else 'thruster_unit',withdrawal=list(axis),owner=owner).items():o[k]=v
 o.location=C[level]
 o.rotation_euler=(R@(rot if rot is not None else Matrix.Identity(3))).to_euler()
 if seat is not None:
  o.location+=R@Vector(seat)*.001
  o['seat']=list(o.location);o['axis']=list(axis)
 elif col==one and o.data.users==1:
  o.data.name=p;skin(o)
 print(name,len(o.data.loop_triangles))
 return name
def bolt(p,i,j,pos,d,owner,kind):
 for part,num in [(p,i),('W-24' if col==rings else 'W-12',j)]:
  data=washer if part=='W-24' else b.objects[ident(part,1)].data
  put(b.objects.new('fastener',data),part,num,d,owner,kind,pos,d.to_track_quat('Z','Y').to_matrix())
col=rings
washer=b.objects['W-24__061'].data
orig=b.objects['LG-441__001'].data
for p,start,count in [('LG-441',1,2),('H-24070',9,12),('W-24',61,12)]:
 for i in range(start,start+count):b.objects.remove(b.objects[ident(p,i)],do_unlink=True)
ring=mesh.raise_seats(orig,col)
for level in range(2):
 owner=put(ring if not level else b.objects.new('copy',ring.data),'LG-441',level+1,Z,'LG-440__001')
 for j,(x,y) in enumerate(studs):
  bolt('LG-H24100',11+6*level+j,61+6*level+j,(x,y,115),Z,owner,'engine retaining rings')
level=0
mesh.col=col=one
mounts=[(x,z) for x in (-88,88) for z in (-285,-185)]
o=turn(2,[(-320,187),(-317,195),(-310,200),(-165,200),(-156,204),(-144,221),(-122,280),(-112,299),(-105,307),(-100,310),(-86,312),(-65,312),(-61,318),(-39,318),(-35,312),(34,312),(45,304),(49,304),(51.5,308),(51.5,349),(54.5,352),(93.5,352),(96.5,349),(96.5,300),(101,300),(108,293),(115,265),(118,262),(127.5,262),(127.5,290),(139.5,290),(139.5,206),(120,206)],96)
join(o,extr(rect(-305,-150,-110,110,9),153,214.9,1,bev=4))
for x,z in mounts:cut(o,cyl(1,z,x,6.25,174.9,218,16))
for i in range(6):
 x,y=159*cos(i*pi/3),159*sin(i*pi/3)
 join(o,turn(2,[(-326,10),(-324,12),(-319,12)],12,u=x,v=y))
 cut(o,cyl(2,x,y,6,-328,-322,6))
# Injector face at the bottom of the throat, below the joint flange's rear face.
join(o,turn(2,[(119,172),(126,172),(129,169),(129,153),(126,150),(119,150)],48),
 turn(2,[(119,46),(127,46),(131,42),(134,30),(134.5,12)],24))
for i in range(8):
 x,y=99*cos(i*pi/4),99*sin(i*pi/4)
 join(o,turn(2,[(119,18),(129,18),(132,15)],12,u=x,v=y))
 cut(o,cyl(2,x,y,9,122,133,8))
for f in o.data.polygons:
 z=f.center.z*1000
 if -65<z<-35 or z<-320.1 or 51<z<97:f.material_index=1
 if 119<z<121:f.material_index=4
 if 121<z<136 and f.center.xy.length<.18:f.material_index=1
body=put(o,'LG-451',1,Z,'LG-440__001')
# The head's front is a few large faces: even masks, or the screw-hole grime spreads
# across it in triangles.
for f in o.data.polygons:
 if f.area>.0005 and f.center.z<-.3199:
  for l in f.loop_indices:o.data.color_attributes['COLOR_0'].data[l].color=(.08,0,.17,1)
o=extr(rect(-300,-170,-108,108,10),215.5,235,1,bev=3)
join(o,extr(rect(-297,-175,-62,62,12),231,267,1,bev=5),
 extr(rect(-294,-230,-61,61,9),261,275,1,bev=3))
for x,z in mounts:cut(o,cyl(1,z,x,7,213,240,16))
for x,z,r in [(-32,-260,17),(32,-260,17),(0,-205,12)]:
 join(o,turn(1,[(260,r+8),(280,r+8),(283,r+5)],24,u=z,v=x))
 cut(o,cyl(1,z,x,r,263,286,24))
for f in o.data.polygons:
 if f.center.y>.275:f.material_index=1
 if abs(f.center.y-.263)<.0001:f.material_index=4
valve=put(o,'LG-454',1,Y,body)
for j,(x,z) in enumerate(mounts):bolt('H-12040',27+j,43+j,(x,235,z),Y,valve,'valve and igniter')
# Annular wall, with a continuous return around the rolled bronze edge.
outer=[(126,205),(140.5,205),(140.5,290),(152.5,290),(152.5,264),(158,246),(170,225),(180,216),(190,211),(200,210),(215,211.5),(230,215),(245,219.7),(260,225),(300,240),(340,255),(380,270),(420,284.5),(460,298),(495,309),(520,316),(530,322),(590,322),(595,325),(605,350),(610,356),(670,356),(675,363),(683,376),(691,383),(696,385),(700,385)]
inner=[(700,373),(692,361),(682,350),(676,346),(670,344),(660,343),(645,333),(625,322),(610,315),(595,309),(560,305),(520,300),(480,289),(440,275),(400,258),(360,240),(320,222),(280,205),(250,194),(225,187),(200,185),(170,186),(126,188)]
profile=outer+inner
v=[(r*cos(i*tau/96),r*sin(i*tau/96),z) for z,r in profile for i in range(96)]
o=raw(v,[(i,j,(j+96)%len(v),(i+96)%len(v)) for i in range(len(v)) for j in [i-i%96+(i+1)%96]])
for f in o.data.polygons:
 k=f.index//96
 if k>=outer.index((670,356)):f.material_index=4 if f.center.z<.252 else 5
nozzle=put(o,'LG-452',1,Z,body)
def clamp(p,hole,z,height,end,section):
 # Start each arc on the exact split plane, including the recessed groove.
 v=[]
 for r,dz in section:
  a=asin(6/r)
  for i in range(49):
   angle=a+(pi-2*a)*i/48
   v.append((r*cos(angle),r*sin(angle),z+dz))
 faces=[]
 for j in range(len(section)):
  a=j*49;c=(a+49)%len(v)
  faces.extend((a+i,a+i+1,c+i+1,c+i) for i in range(48))
 faces.extend(range(i,len(v),49) for i in (0,48))
 o=raw(v,faces,1)
 outer=max(r for r,dz in section)
 width=20.5 if height==20 else 25
 for sign in (1,-1):
  outline=[(outer-6,6),(end,6),(end,height),(outer+4,height),(outer+2,height+0.6),(outer,height+2),(outer-2,height+6),(outer-6,height+11)]
  join(o,extr([(x*sign,y) for x,y in outline],z-width,z+width,steel=1))
  cut(o,cyl(1,z,sign*hole,7 if sign==1 else 6.25,4,height+2,20))
 for f in o.data.polygons:f.material_index=1
 for j,sign in enumerate((1,-1)):
  parent=body if height==20 else nozzle
  name=put(o if not j else b.objects.new('copy',o.data),p,1+j,Y*sign,parent,rot=Matrix.Rotation(pi*j,3,'Z'))
  if height==20:bolt('H-12040',25+j,41+j,(hole*sign,height*sign,z),Y*sign,name,'V-band')
  else:
   k=j+2*(p.endswith('B'))
   bolt('H-12030',15+k,47+k,(hole*sign,height*sign,z),Y*sign,name,'collar bands')
clamp('LG-453',350,140,20,372,[(266,-21.5),(320,-21.5),(330,-11.5),(330,11.5),(320,21.5),(266,21.5),(266,13),(290.5,13),(290.5,-13),(266,-13)])
for suffix,r,z in [('A',322.5,560),('B',356.5,640)]:
 clamp('LG-455-'+suffix,r+46,z,16,r+64.5,[(r,-25),(r+24.5,-25),(r+29.5,-20),(r+29.5,20),(r+24.5,25),(r,25)])
# Index each family independently so the lower hardware still owns its local half.
two=group('unit_2')
def lower_id(name):
 if name=='LG-440__001':return name
 part,index=name.split('__')
 shift={'LG-453':2,'LG-455-A':2,'LG-455-B':2,'W-12':10,'H-12030':4,'H-12040':6}
 return ident(part,int(index)+shift.get(part,1))
flip=R@Matrix.Rotation(pi,3,'Z')@R.transposed()
for source in one.objects:
 o=source.copy()
 two.objects.link(o)
 o.name=lower_id(source.name)
 assert o.name==lower_id(source.name)
 o['instance_id']=o.name
 o['owner']=lower_id(source['owner'])
 o.location=C[1]+flip@(source.location-C[0])
 o.rotation_euler=(flip@source.rotation_euler.to_matrix()).to_euler()
 o['withdrawal']=list(flip@Vector(source['withdrawal']))
 if 'seat' in source:
  o['seat']=list(o.location)
  o['axis']=list(o['withdrawal'])
assert len(one.objects)==len(two.objects)==29 and len(rings.objects)==26
assert not any(m.name.startswith('K.') and m.name[-4:][:1]=='.' and m.name[-3:].isdigit() for m in b.materials)
bpy.context.view_layer.update()
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=D+'/thruster.blend',compress=True)
