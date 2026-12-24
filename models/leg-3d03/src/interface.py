import bpy,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
b=bpy.data
def points(o):return np.array([o.matrix_world@v.co for v in o.data.vertices])
def tree(o,d=(0,0,0)):
 return BVHTree.FromPolygons((points(o)+d).tolist(),[tuple(t.vertices) for t in o.data.loop_triangles],all_triangles=True)
s=b.objects['LG-120-L__001'];S=tree(s)
def gap(o):
 T=tree(o)
 return min(min(t.find_nearest(p)[3] for p in points(q)) for q,t in ((o,S),(s,T)))*1000
bolts=0
for o in b.collections['thigh_armour'].all_objects:
 if o['category']=='hardware':
  if o.get('owner','').startswith('LG-26') or o.get('owner','').startswith('LG-27'):
   if not o.name.startswith('W') and S.overlap(tree(o)):print('hit',o.name)
  continue
 g=gap(o);print(o.name,round(g,4),len(S.overlap(tree(o))))
 assert not S.overlap(tree(o))
 assert g>=20 if o.name.startswith(('LG-20','LG-21','LG-22')) else 0.49<g<.6
for o in b.collections['thigh_armour'].all_objects:
 if o.name.startswith('H-24') and o.get('owner','').startswith(('LG-26','LG-27')):
  d=np.array(o['axis']);p=np.array(o['seat']);q=points(o)
  t=(q-p)@d
  if t.min()>-.05:continue
  end=p+d*t.min()
  dist=S.find_nearest(end)[3]
  print(o.name,round(dist*1000,2))
  assert not S.overlap(tree(o)) and .0001<dist<.013
  bolts+=1
print('bolts',bolts)
fork=b.objects['LG-110-L__001']
print('fork',gap(fork),len(S.overlap(tree(fork))))
assert not S.overlap(tree(fork)) and gap(fork)<.61
for i in range(1,5):
 o=b.objects['LG-H24100__%03d'%i];h=np.sign(o['seat'][1])
 for k in range(106):
  assert not S.overlap(tree(o,(0,0,k*.001)))
 for k in range(0,501,4):assert not S.overlap(tree(o,(0,h*k*.001,.105)))
print('fork bolts clear')
trees={o.name:tree(o) for o in b.collections['spar'].all_objects}
for i,(x,y,X,Y) in enumerate([(-339,339,-780,0),(464,124,390,675.5),(-124,-464,390,-675.5)]):
 name='LG-%d-L__001'%(240+i*2)
 path=np.linspace([x,y,7400],[X,Y,8600],501)*.001
 g,n=min((min(T.find_nearest(p)[3] for p in path)*1000,n) for n,T in trees.items() if n!=name)
 print(name,'hip',round(g,2),n)
 assert g>151.5
 h=-1 if i==2 else 1
 path=np.linspace([x,y+h*97,7400],[x,y+h*437,7400],171)*.001
 g,n=min((min(T.find_nearest(p)[3] for p in path)*1000,n) for n,T in trees.items() if n!=name)
 print('pin',round(g,2),n);assert g>81
assert bolts==16
for o in b.collections['fittings'].objects:
 if o.name.startswith('LG-H24100'):
  d=np.array(o['axis']);p=np.array(o['seat'])
  path=p+np.linspace(.031,1.2,600)[:,None]*d
  g,n=min((min(T.find_nearest(q)[3] for q in path)*1000,n) for n,T in trees.items() if not n.startswith(('W-','LG-H','H-')))
  print(o.name,'tool',round(g,3),n);assert g>=30.99
for o in b.collections['thigh_armour'].all_objects:
 T=tree(o)
 for n,t in trees.items():
  assert not t.overlap(T),(o.name,n)
for n,T in trees.items():
 if n.startswith(('LG-24','LG-125')):
  o=b.objects[n];p=points(o)*1000
  if n.startswith('LG-24'):
   x,y={'LG-240':(-339,339),'LG-242':(464,124),'LG-244':(-124,-464)}[n[:6]]
   for h in [-1,1]:
    q=p[(abs(np.hypot(p[:,0]-x,p[:,2]-7400)-31)<.01)&(abs(p[:,1]-y-h*49)<.01)]
    centre=(q.min(0)+q.max(0))/2
    print('pin bore',centre.round(3));assert np.max(abs(centre-[x,y+h*49,7400]))<.5
  else:
   h=1 if n.endswith('001') else -1
   for a,y,r in [(31,186,13),(1,-186,12.25)]:
    for z in (8217,8269):
     q=p[(abs(p[:,0]-h*a)<.01)&(abs(np.hypot(p[:,1]-h*y,p[:,2]-z)-r)<.01)]
     centre=(q.min(0)+q.max(0))/2
     print('clamp',centre.round(3));assert np.max(abs(centre-[h*a,h*y,z]))<.5
import os
D=os.path.abspath('models/leg-3d03')
for line in open(D+'/work/build.log'):
 if not line.startswith('hole XYZ'):continue
 p=np.fromstring(line.split('[')[1].split(']')[0],sep=' ')
 if p[2]==5960:continue
 a=0 if abs(p[0]) in (419.5,235,300,420) else 1
 r=30 if abs(p[a]) in (300,420,360,160) else 60 if abs(p[a]) in (235,172) else 50
 d=np.eye(3)[a]*-np.sign(p[a])
 pt,_,_,dist=S.ray_cast(p*.001,d)
 if p[1]==490:
  assert dist is None or dist>.0495
  q=points(s)*1000
  rim=q[(abs(q[:,1]-440)<.1)&(abs(np.hypot(q[:,0]-p[0],q[:,2]-p[2])-12.25)<.1)]
  assert len(rim)>=12
  print('service exit',p,round(float(rim[:,1].mean()),3))
 else:assert dist is not None and abs(dist*1000-r)<.5,(p,dist,r)
print('PASS')
