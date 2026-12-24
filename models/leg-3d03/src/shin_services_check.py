import bpy,sys,os
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
sys.path.insert(0,os.path.abspath('models/leg-3d03/src'))
from service_routes import Cs,X,W,TT
import numpy as np
ROOT=os.path.abspath('models/leg-3d03')
B=bpy.data;O=B.objects
def objs(*cols):return [o for c in cols for o in B.collections[c].objects if o.type=='MESH']
def points(o):return np.array([o.matrix_world@v.co for v in o.data.vertices])
class Shape:
 def __init__(self,o,groups=None,verts=None,faces=None):
  if isinstance(o,str):o=O[o]
  self.name=o.name
  self.v=points(o) if verts is None else verts
  if groups:
   idx=[o.vertex_groups[g].index for g in groups]
   ok={v.index for v in o.data.vertices if v.groups[0].group in idx}
   self.f=[tuple(t.vertices) for t in o.data.loop_triangles if t.vertices[0] in ok]
  else:self.f=faces if faces is not None else [tuple(t.vertices) for t in o.data.loop_triangles]
  self.lo=self.v.min(0);self.hi=self.v.max(0)
  self.tree=self.at(np.zeros(3))
 def at(self,d):return BVHTree.FromPolygons((self.v+d).tolist(),self.f,all_triangles=False)
fail=[]
def test(a,others,steps):
 hits=set()
 for d in steps:
  d=np.array(d);tree=None
  for b in others:
   if b.name in hits or (a.lo+d>b.hi).any() or (a.hi+d<b.lo).any():continue
   if tree is None:tree=a.at(d)
   h=tree.overlap(b.tree)
   if h:
    hits.add(b.name)
    p=np.array([a.v[list(a.f[i])].mean(0)+d for i,j in h])
    print('HIT',a.name,b.name,'offset',d.round(4),'world',p.min(0).round(4),p.max(0).round(4),'upper swt',((p-Cs[0])@np.array([X,W,TT]).T).mean(0).round(4))
    fail.append((a.name,b.name))
def run(d,n,start=Vector(),first=1):return [start+d*(j*.01) for j in range(first,n+1)]
# The feed manifold and the knee crossovers are in place before either engine (build steps C04, V10, V12).
thigh=os.environ.get('THIGH_SERVICES',ROOT+'/thigh-services.blend')
manifold=os.path.exists(thigh)
if manifold:
 with B.libraries.load(thigh) as (src,dst):dst.collections=['crossover']
 bpy.context.scene.collection.children.link(dst.collections[0]);bpy.context.view_layer.update()
else:print('WARNING no thigh-services.blend: LG-506-A and LG-512 not checked against LG-505')
a='LG-506-A__001';b='LG-506-B__001';h='LG-512__001';park='_parked'
test(Shape(h),[Shape(a)],[Vector()])
base=[Shape('LG-100-L__001'),Shape('FA-605__001')]
for o in objs('socket','services'):
 if o.name.startswith(('LG-512','LG-506')):continue
 d=Vector(o['withdrawal'])
 test(Shape(o),base,run(d,30))
 if o.name.startswith('H-'):
  p=Vector(o['seat']);u=d.orthogonal().normalized();v=d.cross(u)
  from math import sin,cos,tau
  verts=np.array([p+d*t+.015*(u*cos(tau*j/32)+v*sin(tau*j/32)) for t in [.012,.312] for j in range(32)])
  faces=[(j,(j+1)%32,(j+1)%32+32,j+32) for j in range(32)]
  tool=Shape(o,verts=verts,faces=faces)
  tool.name+=' tool'
  test(tool,base+[Shape(o['owner'])],[Vector()])
test(Shape(h+park),base,run(-Vector((0,1,0)),6)+run(X,50,Vector((0,-.06,0))))
test(base[1],[Shape('LG-513__001')],[Vector((0,-.034,0))])
rear=Vector((0,-1,0))
waiting=Shape(h,['x','ign_u_wait'])
for i in [1,2]:
 obstacles=[Shape(h+park),Shape(b+park),waiting]
 for o in objs('unit_'+str(i),'rings'):
  if o in list(objs('rings')) and not (o.name==f'LG-441__00{i}' or o.get('owner')==f'LG-441__00{i}'):continue
  test(Shape(o),obstacles,run(rear,100,first=0))
ctx=[Shape(o) for o in objs('shin','spar','drive','cradle','cylinder_1','cylinder_2','knee','rings','unit_1','unit_2','socket','foot','services') if o.name not in (a,b,h)]
trunk=Shape(h,['trunk','x','ign_u_wait','ign_l'])
# Seated port faces touch: ease the two manifold ends by 0.5 mm.
pair=Shape(a)
for v in pair.v:
 if .1499<abs(v[0])<.1505 and v[2]>4.48 and v[1]<-.77:v[0]+=.0005 if v[0]>0 else -.0005
pair.lo=pair.v.min(0);pair.hi=pair.v.max(0)
joined=[Shape(o) for o in objs('crossover')] if manifold else []
front=Vector((0,1,0))
# Off the noses, forward toward the knee, then out of either side of the leg, sloping 1 in 5 toward the foot.
for side in (X,-X):
 for hose in (b,b+park):
  test(pair,ctx+joined+[trunk,Shape(hose)],[Vector()]+[TT*(.0029*j) for j in range(1,11)]+run(front,13,TT*.029)+run((side-.2*Vector((0,0,1))).normalized(),100,TT*.029+front*.13))
ign=Shape(h,['ign_u']);test(ign,joined+[Shape(a),Shape(b)],[TT*(.002*j) for j in range(13)])
home=Shape(b);end=Shape(b+park)
print('B topology',len(home.v),len(end.v))
# Only the rigid end moves as one. Select its connected shells below the hose entries.
fixed=ctx+[Shape(a),Shape(h,['trunk','x','ign_u'])]
home.f=[f for f in home.f if max(f)<O[b]["rigid_vertices"]]
test(home,fixed,run(-TT,8))
print('Travel failures',fail)
assert not fail
n=O[b]['rigid_vertices']
assert np.max(np.abs(end.v[:n]-home.v[:n]+np.array(TT)*.08))<.00001
print('PASS travel at 10 mm increments ')
def circle(name,feature,center,axis,r):
 # Measure the rim by fitting its plane coordinate and a circle in that plane.
 p=points(O[name])*1000
 d=np.array(axis);u=np.array(axis.orthogonal().normalized());v=np.cross(d,u)
 delta=p-center
 q=p[(abs(delta@d)<.51)&(abs(np.hypot(delta@u,delta@v)-r)<.51)]
 assert len(q)>=6,(name,feature,center,len(q))
 x,y=q@u,q@v
 k,l,c=np.linalg.lstsq(np.column_stack([2*x,2*y,np.ones(len(q))]),x*x+y*y,rcond=None)[0]
 measured=k*u+l*v+(q@d).mean()*d
 radius=(c+k*k+l*l)**.5
 print(name,feature,'mm',measured.round(3),'diameter',round(radius*2,3))
 assert np.linalg.norm(measured-center)<.5 and abs(radius-r)*2<.5
for j in range(8):
 bolt=O['H-12030__%03d'%(33+j)];washer=O['W-12__%03d'%(85+j)]
 if j<4:
  seat=np.array([166,[-49,11][j%2],[1495,1565][j//2]])
  axis=X;thickness=16
 else:
  seat=np.array([100,-110,0] if j<6 else [460,-260,0])+[0,0,[1640,1980,3000,3800][j-4]]
  axis=-Vector((0,1,0)) if j<6 else X;thickness=10
 circle(bolt['owner'],'seat',seat,axis,7)
 circle(bolt['owner'],'hole',seat-np.array(axis)*thickness,axis,7)
 for ob,depth in [(bolt,27.5),(washer,0)]:
  p=points(ob)*1000
  face=p[(p@axis)<(p@axis).min()+.01]
  pos=(face.min(0)+face.max(0))/2+np.array(axis)*depth
  print(ob.name,'seat mm',pos.round(3))
  assert np.linalg.norm(pos-seat)<.5
Y=Vector((0,1,0))
for y in (-75,-48,-40,-2):circle('LG-513__001','bore',[343,y,1410],Y,17)
for name in (h,h+park):
 for y in (-75.5,-50):circle(name,'nose',[343,y,1410],Y,15)
for name,i,slide in [(a,0,0),(b,1,0),(b+park,1,80)]:
 t=-TT if i else TT
 def center(x,w,z):return np.array(Cs[i]*1000+X*x+W*w+t*(z+slide))
 for x in (-32,32):
  for z in (265,285):circle(name,'nose',center(x,-260,z),t,15)
 for z in (265,386 if i else 284):circle(name if i else h,'contact',center(0,-205,z),t,11)
 if i:
  for x in (66,80):circle(name,'socket',center(x,-240,435),X,10)
  if not slide:
   for x in (69,86):circle(h,'ign_l',center(x,-240,435),X,8)
print('PASS measured interfaces')
