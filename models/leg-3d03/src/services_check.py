import bpy,sys,os,json
D=os.path.abspath('models/leg-3d03')
sys.path.insert(0,D+'/src')
from knee_motion import Skin,kind,pose,Matrix,Vector
from services_geometry import *
b=bpy.data
parts=[o for c in ['block','channel','crossover'] for o in b.collections[c].objects]
env=[o for o in bpy.context.scene.objects if o.type=='MESH' and o not in parts]
skins={o:Skin(o) for o in parts+env}
if 'hits' in sys.argv:
 for a,c in json.load(open(D+'/output/thigh-services-fit.json'))['interference']:
  u,v=[skins[b.objects[x]] for x in (a,c)]
  hits=u.bvh().overlap(v.bvh())
  print(a,c,len(hits))
  for s,i in [(u,0),(v,1)]:
   p=s.xyz[[s.faces[h[i]] for h in hits]].reshape(-1,3)*1000
   print(p.min(0).round(1),p.max(0).round(1))
 for n in ['501a','501b','503a','503b','510']:
  p,q=split(n);print(n,len(q),p[-2:],q[:3],lengths(q)[-1])
from mathutils.bvhtree import BVHTree
def geometry(chunks):
 v=[];f=[]
 for pts,faces,*_ in chunks:
  k=len(v);v.extend(pts)
  f.extend([[k+j for j in face] for face in faces])
 return np.array(v)*.001,f
def tree(p,f):return BVHTree.FromPolygons(p.tolist(),f)
failed=set()
def fail(tag,a,c,t):
 key=tag,a,c
 if key not in failed:print('HIT',*key,t,flush=True);failed.add(key)
def test(tag,name,p,f,obs,t):
 lo=p.min(0);hi=p.max(0);mesh=None
 for c in obs:
  s=skins[c]
  if (s.hi<lo).any() or (s.lo>hi).any() or (tag,name,c.name) in failed:continue
  if mesh is None:mesh=tree(p,f)
  if mesh.overlap(s.bvh()):fail(tag,name,c.name,t)
if 'pull' in sys.argv:
 hidden={o for n in ['unit_1','unit_2','thigh_armour','calf_armour'] for o in b.collections[n].objects}
 fixed=set(env+parts)-hidden
 def pull(o,limit):
  fixed.remove(o)
  d=np.array(o['withdrawal']);d=d/np.linalg.norm(d)
  s=skins[o];at=np.zeros(3)
  # LG-255's tail hangs behind the block's pipes: off the port, up past them, then away.
  for v,far in [(d,25),((0,0,1),260),(d,limit)] if o['part_id']=='LG-255' else [(d,limit)]:
   for t in range(5,far+1,5):
    test('pull',o.name,s.xyz+(at+np.array(v)*t)*.001,s.faces,fixed,(*(at+np.array(v)*t).round().tolist(),))
   at=at+np.array(v)*far
  if 'seat' in o and not o.name.startswith(('W-','H-24')):
   p,f=geometry([sleeve(Vector(o['seat'])*1000,d,[(10.3,15),(310.3,15)],48)])
   test('tool',o.name,p,f,fixed,0)
 def remove(n,travel):
  o=b.objects[n]
  bolts=[q for q in parts if 'seat' in q and q['owner']==n]
  for q in sorted(bolts,key=lambda q:q.name):pull(q,300)
  pull(o,travel)
 for p in ['LG-230__001','LG-255__001','LG-256__001','LG-256__002','LG-511__001','LG-504__001','LG-520-A__001','LG-520-B__001','LG-520-C__001','LG-502-B__001','LG-510__001','LG-502-A__001','LG-503-L__001','LG-501-L__001','LG-250-L__001','LG-500__001','LG-505__001']:
  remove(p,800 if p.startswith(('LG-501','LG-503','LG-510','LG-250','LG-255')) else 300)
 print('pull',len(failed),'failures')
if 'bend' in sys.argv:
 groups=[[o for o in parts+env if kind(o)==k and o['part_id'] not in ('LG-354','LG-504','LG-511','LG-502-A','LG-502-B','LG-510')] for k in range(4)]
 radii=[];errors=[]
 # Hoses and sensor branches: each vertex follows the barrel by its 'follow' share.
 bent={}
 for p in ('LG-502-A','LG-502-B','LG-510'):
  o=b.objects[p+'__001'];w=np.array([x.value for x in o.data.attributes['follow'].data])
  names=np.array([o.vertex_groups[v.groups[0].group].name for v in o.data.vertices])
  for side in ('outer','inner'):
   use=np.char.find(names,side)>=0
   if side=='outer':use|=names=='harness'
   f=[t for t in skins[o].faces if use[t[0]]]
   if f:bent[p+' '+side]=(skins[o].xyz,w,f)
 runs={n:(run(n),follow(n)) for n in FLEX};shape={n:[9e9,0,0] for n in runs}
 for i in range(151):
  deg=i*.5;trans=[Matrix.Identity(4),*pose(deg)[:3]]
  others={}
  a=np.array(trans[2])
  for n,(x,w,f) in bent.items():
   p=x+w[:,None]*(x@a[:3,:3].T+a[:3,3]-x);use=np.unique([j for t in f for j in t])
   lut=np.zeros(len(p),int);lut[use]=range(len(use));p=p[use];g=[tuple(lut[list(t)]) for t in f]
   tr=tree(p,g)
   for m,ob in others.items():
    if m.split()[0]!=n.split()[0] and tr.overlap(ob):fail('bend',n,m,deg)
   others[n]=tr
   for mat,group in zip(trans,groups):
    c=np.array(mat.inverted());test('bend',n,p@c[:3,:3].T+c[:3,3],g,group,deg)
  for n,(P,w) in runs.items():
   Q=[p+(trans[2]@(p*.001)*1000-p)*k for p,k in zip(P,w)];l0=lengths(P)[-1];L=lengths(Q)
   q=[point(Q,L,t) for t in np.arange(0,L[-1],12)]
   R=min((y-x).length*(z-y).length*(z-x).length/max(1e-9,2*(y-x).cross(z-x).length) for x,y,z in zip(q,q[1:],q[2:]))
   e=shape[n];e[0]=min(e[0],R);e[1]=min(e[1],L[-1]/l0-1);e[2]=max(e[2],L[-1]/l0-1)
  # The rigid services against the shin, barrels and rods.
  for mat,group in zip(trans[1:],groups[1:]):
   a=np.array(mat)
   for o in group:
    s=skins[o];test('bend',o.name,s.xyz@a[:3,:3].T+a[:3,3],s.faces,[q for q in groups[0] if q in parts],deg)
  for n in LOOPS:
   chunks,r,e=crossover(n,trans[1]);radii.append(r);errors.append(abs(e))
   if i in (0,150):
    A,B,L,*_=LOOPS[n]
    path=np.array(s_loop(A,trans[1]@Vector(B),L)[0])*1000
    print(deg,n,'centreline X mm',path[:,0].min().round(2),path[:,0].max().round(2),'R mm',round(r*1000,3),'length mm',round(L*1000+e,3))
   p,f=geometry(chunks)
   tr=tree(p,f)
   for m,ob in others.items():
    if tr.overlap(ob):fail('bend',n,m,deg)
   others[n]=tr
   for mat,group in zip(trans,groups):
    a=np.array(mat.inverted())
    test('bend',n,p@a[:3,:3].T+a[:3,3],f,group,deg)
 for n,(R,u,v) in shape.items():print(n,'least radius mm',round(R,1),'length change %',round(100*u,2),round(100*v,2))
 print('bend 151 samples, min R',min(radii),'max length error mm',max(errors),'hits',len(failed))
 assert min(radii)>=.120 and max(errors)<=1
if failed:print('FAIL',len(failed));sys.exit(1)
print('PASS')
