"""Read annular edges directly from the finished meshes. Units: mm."""
import os,sys,bpy,traceback,numpy as np
sys.path.insert(0,os.path.dirname(__file__))
from services_geometry import *
b=bpy.data
errors=[]
def stop(*a):
 traceback.print_exception(*a);print('FAIL');sys.stdout.flush();sys.stderr.flush();os._exit(1)
sys.excepthook=stop
def xyz(o):
 return np.array([o.matrix_world@v.co for v in o.data.vertices])*1000
def measure(name,label,p,a,r):
 p=np.array(p);uv=[i for i in range(3) if i!=a]
 v=xyz(b.objects[name])
 dr=np.linalg.norm(v[:,uv]-p[uv],axis=1)-r
 edge=v[(abs(dr)<.5)&(abs(v[:,a]-p[a])<.51)]
 assert len(edge)>=6,(name,label,p,len(edge))
 x=edge[:,uv]-p[uv]
 u,w,k=np.linalg.lstsq(np.column_stack([2*x,np.ones(len(x))]),(x*x).sum(1),rcond=None)[0]
 radius=np.sqrt(k+u*u+w*w)
 actual=p.astype(float);actual[uv]+=[u,w];actual[a]=np.median(edge[:,a])
 errors.extend([np.linalg.norm(actual-p),abs(radius-r)])
 print(name,label,actual.round(3),'diameter',round(2*radius,3))
for col,count in [('block',20),('channel',42),('crossover',11)]:
 objects=b.collections[col].objects
 assert len(objects)==count
 print(col,count,'triangles',sum(len(o.data.loop_triangles) for o in objects))
 for o in objects:
  limit=9000 if o['part_id'] in ('LG-250-L','LG-255') else 6000 if o['part_id'] in ('LG-501-L','LG-502-A','LG-502-B','LG-503-L','LG-504','LG-510','LG-511') else 3000
  assert len(o.data.loop_triangles)<=limit
  if 'seat' not in o or o.name.startswith('W-'):continue
  d=np.array(o['axis']);a=np.argmax(abs(d));p=np.array(o['seat'])*1000
  depth=-(xyz(o)-p)@d
  errors.append(abs(depth.max()-{'H-24070':66,'H-12040':37.5,'H-12030':27.5,'LG-H12230':227.5}[o['part_id']]))
  washer,=[q for q in objects if q.name.startswith('W-') and np.linalg.norm(np.array(q['seat'])*1000-p)<.1]
  seat=(xyz(washer)@d).min()*d[a]
  errors.append(abs(seat-p[a]))
  measure(o['owner'],o.name+' hole, seat '+str(round(seat,3)),p,a,13 if o.name.startswith('H-24') else 7)
measure('LG-250-L__001','front',(-80,690,8300),1,35)
for n in ('501a','501b','503a','503b','510'):
 measure('LG-250-L__001',n+' socket',split(n)[0][-1],1,17)
for n in ('501a','501b','502o1','502o2','502i1','502i2'):
 measure('LG-500__001',n,route(n)[-1 if n.startswith('501') else 0],0,11)
for n,(A,B,*_) in LOOPS.items():
 measure('LG-505__001',n,Vector(B)*1000,0,11)
 measure('LG-510__001' if n=='511' else 'LG-503-L__001',n+' upper',Vector(A)*1000,0,17)
for s in (-1,1):
 measure('LG-505__001','front',(29*s,-700,4560),1,11)
 measure('LG-505__001','side',(150*s,-790,4500),0,11)
measure('LG-505__001','turret',(140,-700,4600),1,11)
from mathutils.bvhtree import BVHTree
def gap(a,c):
 t=[BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[p.vertices[:] for p in o.data.polygons]) for o in (b.objects[a],b.objects[c])]
 assert not t[0].overlap(t[1]),(a,c)
 return min(t[1].find_nearest(b.objects[a].matrix_world@v.co)[3] for v in b.objects[a].data.vertices)*1000
for a,c in [('LG-510__001','LG-352__001'),('LG-510__001','LG-352__002'),('LG-502-A__001','LG-349__001'),('LG-502-B__001','LG-349__002')]:
 g=gap(a,c);print(a,c,'gap',round(g,3));assert g<=.5,(a,c,g)
print('max error mm',max(errors))
assert max(errors)<=.5
print('PASS')
