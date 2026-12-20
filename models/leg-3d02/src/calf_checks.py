"""05L geometric measurements in mm. Run on the saved assembly in Blender."""
import bpy, math, numpy as np, ctypes as ct, json
from pathlib import Path
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from collections import Counter
root=Path(__file__).resolve().parents[1]
lib=ct.CDLL(str(root/'work/q2/mesh.so'))
ptr=ct.c_void_p
lib.index_mesh.argtypes=[ptr,ct.c_int]
lib.index_mesh.restype=ptr
lib.distance_mm.argtypes=[ptr,ptr,ct.c_int,ptr]
lib.distance_mm.restype=ct.c_double
lib.release_mesh.argtypes=[ptr]
D=bpy.data
def objects(name):return list(D.collections[name].objects)
A=objects('calf_armour')
K=objects('knee')
T=objects('thigh_armour')
C=objects('calf_context')
guards=[o for o in objects('foot_context') if o.name.startswith(('FA-403','FA-404'))]
deps=bpy.context.evaluated_depsgraph_get()
def mesh(o):
 m=o.evaluated_get(deps).data
 p=np.array([o.matrix_world@v.co for v in m.vertices])*1000
 return p[np.array([tuple(t.vertices) for t in m.loop_triangles])]
meshes={o:mesh(o) for o in A+T+K+C+guards}
def join(obs):return np.concatenate([meshes[o] for o in obs])
def rot(a,axis='X'):
 t=math.radians(a);s,c=math.sin(t),math.cos(t)
 return np.array(dict(X=[[1,0,0],[0,c,s],[0,-s,c]],Y=[[c,0,-s],[0,1,0],[s,0,c]],Z=[[c,s,0],[-s,c,0],[0,0,1]])[axis])
class Gap:
 def __init__(self,m):
  self.m=np.ascontiguousarray(m,dtype='d')
  self.idx=lib.index_mesh(self.m.ctypes.data,len(m))
 def __call__(self,m):
  q=np.ascontiguousarray(m,dtype='d')
  p=np.empty((2,3))
  d=lib.distance_mm(self.idx,q.ctypes.data,len(q),p.ctypes.data)
  return (round(d,4),p.round(2).tolist())
 def close(self):lib.release_mesh(self.idx)
results={}
def log(k,v):
 results[k]=v;print(k,v,flush=True)
arm=join(A)
def section(z):
 t=arm[(arm[:,:,2].min(1)<=z+.001)&(arm[:,:,2].max(1)>=z-.001)]
 u,v=t.reshape(-1,3),np.roll(t,1,axis=1).reshape(-1,3)
 a=u[(abs(u[:,2]-z)<.001),0]
 mask=(u[:,2]-z)*(v[:,2]-z)<0
 u,v=u[mask],v[mask]
 return float(abs(np.r_[a,u[:,0]+(v[:,0]-u[:,0])*(z-u[:,2])/(v[:,2]-u[:,2])]).max())
slices={z:round(section(z),3) for z in range(1650,2051,10)}
log('chamfer',[slices[1650],slices[2050],min((400+.875*(z-1650)-x,z) for z,x in slices.items())])
ankle=np.array([0,0,1000])
gap=Gap(arm[arm[:,:,2].min(1)<2400])
for x in (680,710):
 g=join(guards)-ankle
 g[:,:,0]+=np.sign(g[:,:,0])*(x-680)
 log('ankle'+str(x),min((d,r,p,pts) for r in range(-10,11) for p in range(-20,21) for d,pts in [gap(g@rot(r,'Y')@rot(p)+ankle)]))
gap.close()
pivot=np.array([0,0,5100])
gap=Gap(arm[arm[:,:,2].max(1)>3500])
def flex(q):
 top=pivot+np.array([0,-600,1900])@rot(q)
 axes=np.array([[[s*210,-290,4598],[s*210,top[1],top[2]],[s*210+.001,top[1],top[2]]] for s in (-1,1)])
 return gap(axes)
def sweep(label,obs,limit):
 moving=join(obs)-pivot
 vals=[]
 for q in range(121):
  d,pts=gap(moving@rot(q)+pivot)
  vals.append((d,q,pts))
  if q>=75 and d<limit:break
 end=next((q-1 for d,q,_ in vals if d<limit),120)
 log(label,[min(vals[:76]),end,vals[max(0,end)][0]])
 return end
k=sweep('knee',[o for o in K if o.name.startswith(('LG-32','LG-330'))],5)
t=sweep('thigh',T,25)
log('cylinders',min((d,q,pts) for q in range(min(k,t,75)+1) for d,pts in [flex(q)]))
gap.close()
def hatch(o,a):
 s=-1 if o.name.startswith('LG-460-A') else 1
 pivot=np.array(o['hinge_origin'])*1000
 return (meshes[o]-pivot)@rot(-s*a,'Z')+pivot
for o in A:
 if not o.name.startswith('LG-460'):continue
 shell=next(a for a in A if a.name.startswith('LG-410' if '-A' in o.name else 'LG-415'))
 gap=Gap(join([a for a in A+C+K+T if a not in [o,shell] and not a.name.startswith(('LG-461','W-12','H-12'))]))
 local=Gap(meshes[shell])
 tests=[]
 for a in range(121):
  q=hatch(o,a);d,pts=gap(q);l,_=local(q)
  tests.append((d,a,l,pts))
  if d<25 or l<.001:break
 log(o.name,[a-int(d<25 or l<.001),min(tests[:-1] or tests),min(x[2] for x in tests),tests[-1]])
 local.close();gap.close()

def project(angle):
 verts=[];faces=[];tags=[]
 for o in A+C:
  q=hatch(o,angle) if o.name.startswith('LG-460') else meshes[o]
  m=o.evaluated_get(deps).data
  tags.extend([o.name[:6] if o in C else m.materials[t.material_index].name for t in m.loop_triangles])
  verts.append(q.reshape(-1,3)*.001)
 points=np.concatenate(verts)
 tree=BVHTree.FromPolygons(points,np.arange(len(points)).reshape(-1,3),all_triangles=True)
 for name,direction in [('front',(0,1,0)),('back',(0,-1,0)),('inner',(1,0,0)),('outer',(-1,0,0)),('quarter',(-1,1,0))]:
  if angle and name not in ('inner','outer'):continue
  n=Vector(direction).normalized();right=n.cross(Vector((0,0,1)))
  counts=Counter();exposed={}
  for i in range(-160,160):
   ray=n*3+right*(i*.01)
   for j in range(165,461):
    ray.z=j*.01
    p,_,idx,_=tree.ray_cast(ray,-n)
    if idx is None:continue
    tag=tags[idx];counts[tag]+=1
    if tag.startswith('LG-'):
     if tag=='LG-450' and p.y<-1.20:tag='bell'
     if tag=='LG-100' and p.x<-.79 and abs(p.y)<.175 and abs(p.z-2.8)<.15:tag='pad'
     exposed.setdefault(tag,[]).append(tuple(p))
  log(name+str(angle),[round(100*counts['K.Ochre']/sum(counts.values()),2),{k:[len(v),np.min(v,axis=0).round(2).tolist(),np.max(v,axis=0).round(2).tolist()] for k,v in exposed.items()}])
project(0);project(100)
(root/'work/q5L/checks.json').write_text(json.dumps(results,indent=2))
