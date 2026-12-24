import bpy,sys,math
import numpy as np
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
T=Matrix.Translation
pivot=Vector((0,0,5.1))
top=Vector((0,-.56,6.55));bottom=Vector((0,-.38,4.78))
def pose(deg):
 shin=T(pivot)@Matrix.Rotation(-math.radians(deg),4,'X')@T(-pivot)
 v=shin@bottom-top
 barrel=T(top)@(bottom-top).rotation_difference(v).to_matrix().to_4x4()@T(-top)
 rod=T(v.normalized()*(v.length-(bottom-top).length))@barrel
 return shin,barrel,rod,v.length
def kind(o):
 g=o.get('motion_group','')
 return 2 if 'barrel' in g else 3 if 'rod' in g else int(g!='thigh')
class Skin:
 def __init__(self,o):
  self.name=o.name
  self.xyz=np.array([o.matrix_world@v.co for v in o.data.vertices])
  self.faces=[tuple(t.vertices) for t in o.data.loop_triangles]
  self.lo=self.xyz.min(0);self.hi=self.xyz.max(0)
  self.tree=None
 def bvh(self,p=None):
  if p is not None:return BVHTree.FromPolygons(p.tolist(),self.faces,all_triangles=True)
  if self.tree is None:self.tree=self.bvh(self.xyz)
  return self.tree
def run():
 objects=[o for o in bpy.context.scene.objects if o.type=='MESH']
 skin={o:Skin(o) for o in objects}
 drive=set(bpy.data.collections['drive'].objects)
 cyl=[o for o in objects if kind(o)>1]
 env=[o for o in objects if kind(o)<2]
 failed=set()
 def sweep(moving,fixed,transforms):
  if not fixed:return
  lo=np.array([skin[o].lo for o in fixed]);hi=np.array([skin[o].hi for o in fixed])
  for step,m in transforms:
   r=np.array(m)[:3,:]
   for o in moving:
    a=skin[o];p=a.xyz@r[:,:3].T+r[:,3]
    ids=np.flatnonzero(np.all((lo<=p.max(0))&(hi>=p.min(0)),axis=1))
    tree=None
    for i in ids:
     q=fixed[i]
     if (o,q) in failed:continue
     if tree is None:tree=a.bvh(p)
     if tree.overlap(skin[q].bvh()):
      print('HIT',step,o.name,q.name,flush=True);failed.add((o,q))
 args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
 if not args or 'pull' in args or 'open' in args:
  if 'open' in args:env=[o for o in env if o.get('part_id') not in ('LG-220-L','LG-225-L')]
  sweep(cyl,[o for o in env if o.get('part_id')!='LG-P95280'],[(i,T((0,-i*.01,0))) for i in range(151)])
 if not args or 'bend' in args:
  poses=[(Matrix.Identity(4),*pose(i*.5)[:3]) for i in range(151)]
  print('eye lengths',pose(0)[3],pose(75)[3])
  for u,v in ((2,0),(2,1),(3,0),(3,1),(3,2),(0,1),(1,0)):
   moving=[o for o in objects if kind(o)==u and (u>=2 or o in drive) and o.get('part_id')!='LG-354']
   fixed=[o for o in objects if kind(o)==v and o.get('part_id')!='LG-354']
   sweep(moving,fixed,[(i*.5,p[v].inverted()@p[u]) for i,p in enumerate(poses)])
 print('FAIL' if failed else 'PASS',args,len(cyl),'parts, 151 samples per test',flush=True)
if __name__=='__main__':run()
