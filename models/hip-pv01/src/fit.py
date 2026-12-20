"""Check the neutral source solids, disassembly, stroke and six dock frames."""
import bpy,bmesh,csv,json,math
import numpy as np
from itertools import combinations
from pathlib import Path
from mathutils.bvhtree import BVHTree
from mathutils import Vector,Matrix
root=Path(__file__).resolve().parents[1]
out=root/'output/pv200'
design=root.parents[1]/'design/torso'
inventory={o.name:o for o in bpy.data.collections['pv200'].objects}
spec={r['part_id']:r for r in csv.DictReader((design/'hip-components.csv').open())}
steps={r['step_id']:r for r in csv.DictReader((design/'hip-build-steps.csv').open())}
assert len(inventory)==12
pieces={}
def split(o):
 bm=bmesh.new()
 bm.from_mesh(o.data)
 assert all(e.is_contiguous for e in bm.edges),o.name
 bm.free()
 name=o['part_id'][3:]
 if name=='P60220':name='P'+o.name[-1]
 pts=np.array([o.matrix_world @ v.co for v in o.data.vertices])*1000
 tags=np.array([o.vertex_groups[v.groups[0].group].name if v.groups else '' for v in o.data.vertices])
 tris=np.array([tuple(f.vertices) for f in o.data.loop_triangles])
 for tag in set(tags):
  indices=np.where(tags==tag)[0]
  remap=np.full(len(tags),-1)
  remap[indices]=np.arange(len(indices))
  faces=remap[tris[tags[tris[:,0]]==tag]]
  assert np.min(faces)>=0
  pieces[name+('.'+tag if tag else '')]=(pts[indices],faces.tolist())
for o in inventory.values():
 r=spec[o['part_id']]
 assert r['name']==o['part_name'] and r['finish']==o['finish']
 assert int(r['qty'])==(12 if o.get('owner') else 6)
 if not o.get('owner'):
  s=steps[o['bench_step']]
  assert s['parts']==o['part_id']+'×3'
  assert s['merge_after'].split(':')[1]==(o['merge_group'] or 'separate')
 split(o)
def pid(k):return k.split('.')[0]
def obj(k):return inventory['PV-P60220__00'+k[1] if k.startswith('P') else 'PV-'+pid(k)+'__001']
def step(k):return int(obj(k).get('bench_step','XX-X1'+('2' if '1' in k else '3'))[-2:]) if not k.startswith('P') else 12+int(k[1])
class Solid:
 def __init__(self,k,p=None):
  self.k=k
  self.p=pieces[k][0] if p is None else p
  self.lo=self.p.min(0)
  self.hi=self.p.max(0)
  self._tree=None
 @property
 def tree(self):
  if self._tree is None:self._tree=BVHTree.FromPolygons(self.p.tolist(),pieces[self.k][1],all_triangles=True)
  return self._tree
 def hit(self,b):
  if np.any(self.lo>b.hi+.001) or np.any(self.hi<b.lo-.001):return False
  return bool(self.tree.overlap(b.tree))
base={k:Solid(k) for k in pieces}
def move(k,off):return Solid(k,base[k].p+off)
def pull(k,d):
 if k.startswith('209.'):
  return move(k,(0,(1 if k.endswith('plus') else -1)*min(d,125),max(d-125,0)))
 if k.endswith('keeper'):return move(k,(-17,d,0))
 return move(k,np.asarray(obj(k)['withdrawal'])*d)
contact=[];fail=[]
for a,b in combinations(sorted(base,key=step),2):
 if pid(a)==pid(b) and not a.startswith('207'):continue
 if base[a].hit(base[b]):
  if pull(b,.1).hit(base[a]):fail.append([a,b])
  else:contact.append([a,b])
print('contacts',contact,'FAIL',fail,flush=True)
for a,b in fail:
 hits=np.array([base[b].p[pieces[b][1][j]].mean(0) for i,j in base[a].tree.overlap(base[b].tree)])
 print(a,b,len(hits),hits.min(0).round(2),hits.max(0).round(2))
withdraw={}
samples=[.1,.5,1,2,3,5,7,10,*range(12,142,2),*range(142,945,5)]
for k,s in base.items():
 others=[b for a,b in base.items() if step(a)<step(k)]
 hits={}
 for d in samples:
  u=pull(k,d)
  for other in others:
   if other.k not in hits and u.hit(other):hits[other.k]=d
  if not any(np.all(other.lo<=u.hi+.001) and np.all(other.hi>=u.lo-.001) for other in others) and d>130:break
 withdraw[k]=[d,hits]
 if hits:print('pull',k,hits,flush=True)
rod=['203','204','204.ball','207.rod']
static=[base[k] if k!='208' else move('208',(0,33,0)) for k in base if k not in rod and not k.startswith('P')]
stroke={}
for L in sorted(set(range(1020,1681,5))|{1323}):
 for k in rod:
  u=move(k,(0,0,1323-L))
  for other in static:
   if u.hit(other):stroke.setdefault(k+' / '+other.k,[]).append(L)
print('stroke',[(k,min(v),max(v)) for k,v in stroke.items()],flush=True)
import sys
sys.path.insert(0,str(root/'src'))
sys.dont_write_bytecode=True
from placement import frames
def tube(r,y0,y1):
 t=np.arange(96)*2*np.pi/96
 p=np.array([(r*np.cos(q),y,r*np.sin(q)) for y in (y0,y1) for q in t])
 f=[]
 for i in range(96):
  j=(i+1)%96
  f.extend([(i,j,j+96),(i,j+96,i+96)])
  if i in range(1,95):f.extend([(0,i,j),(96,i+96,j+96)])
 return BVHTree.FromPolygons(p.tolist(),f,all_triangles=True)
def conflicts(tree,rot,L):
 hits=[]
 for k,s in base.items():
  if k.endswith('.ball') or k.startswith('P'):continue
  if L==0 and s.hi[2]<-160 or L and s.lo[2]>-1160:continue
  p=(s.p+[0,0,L])@rot.T
  if tree.overlap(Solid(k,p).tree):hits.append(k)
 return hits
art={}
for r in (55,50,45,42):
 cheek=tube(r,47,97)
 bad=set()
 for L in (0,1323):
  for angle in (-30,30):
   for side in (0,180):
    rot=Matrix.Rotation(math.radians(side),3,'Z')@Matrix.Rotation(math.radians(angle),3,'X')
    bad.update(conflicts(cheek,np.array(rot),L))
 art[r]=sorted(bad)
print('cheeks',art,flush=True)
docks={}
access=tube(80,97,437)
for label,A,B,rot,f in frames():
 d={}
 d['A']=list(A);d['B']=list(B);d['basis_rows']=[list(row) for row in rot]
 d['swing_deg']=math.degrees(math.acos(f*rot[1][1]))
 d['rounding_mm']=1000*((B-A).length-1.323)
 d['hits']=[conflicts(access,np.array(Matrix.Rotation(math.pi if f<0 else 0,3,'Z')@rot),L) for L in (0,1323)]
 print(label,round(d['swing_deg'],2),d['hits'],flush=True)
 docks[label]=d
# Rotate a solid cheek blank instead of each part for a full cone sample.
def cone(r):
 p=np.array([(r*math.cos(q),y,r*math.sin(q)) for y in (47,97) for q in np.arange(64)*math.pi/32])
 faces=[tuple(range(64)),tuple(range(64,128))]
 for i in range(64):
  j=(i+1)%64
  faces.append((i,j,j+64,i+64))
 bad={}
 for polar in (0,5,10,15,20,25,27,28,29,30):
  for azi in range(0,360,10):
   rot=Matrix.Rotation(math.radians(azi),3,'Y')@Matrix.Rotation(math.radians(polar),3,'X')
   for end in (0,1323):
    for sign in (-1,1):
     pts=sign*(p@np.array(rot).T)-[0,0,end]
     tree=BVHTree.FromPolygons(pts.tolist(),faces)
     for k,s in base.items():
      if k.endswith('.ball') or k.startswith('P'):continue
      if s.hi[2]<-end-108 or s.lo[2]>-end+108:continue
      if tree.overlap(s.tree):bad.setdefault(k,[end,sign,polar,azi])
 return bad
cone_hits=cone(42)
print('cone R42',cone_hits,flush=True)
carried={k:s for k,s in base.items() if not k.startswith('P')}
cloud=np.vstack([s.p for s in carried.values()])
size=cloud.max(0)-cloud.min(0)
print('carry',size,cloud.min(0),cloud.max(0),flush=True)
# Maximum over each 50 mm band, including clipped edge endpoints.
def radial(k,s,z):
 p=s.p
 f=np.array(pieces[k][1])
 radii=[0.]
 for plane in (z-25,z+25):
  a,b=p[f],p[f[:,[1,2,0]]]
  mask=(a[:,:,2]<plane)&(b[:,:,2]>=plane)
  if mask.any():
   q=a[mask];v=b[mask]-q
   xy=q[:,:2]+v[:,:2]*((plane-q[:,2])/v[:,2])[:,None]
   radii.append(np.linalg.norm(xy,axis=1).max())
 q=p[abs(p[:,2]-z)<=25,:2]
 if q.size:radii.append(np.linalg.norm(q,axis=1).max())
 return max(radii)
with (out/'radius-by-station.csv').open('w') as file:
 w=csv.writer(file,lineterminator='\n')
 w.writerow(('z','r_max','what_sets_it'))
 for z in range(100,-1401,-50):
  r,k=max((radial(k,s,z),k) for k,s in carried.items() if s.lo[2]<=z+25 and s.hi[2]>=z-25)
  w.writerow((f'{z/1000:.3f}',f'{math.ceil(r*1000)/1e6:.6f}','PV-'+k))
assert np.all(size<=[240,240,1490])
assert np.linalg.norm(base['201'].p[:,:2],axis=1).max()<80.01
assert all(not any(d['hits']) for d in docks.values())
assert not stroke and not fail and not any(v[1] for v in withdraw.values())
assert len(set(step(k) for k in carried))==10
assert all(steps['HC-A%02d'%n]['action']=='bench' for n in (9,12))
assert steps['HL-06']['hardware']=='PV-P60220×2'
assert obj('P1').data==obj('P2').data
# Confirm piston endpoints from the actual rod and guide mesh.
lengths={}
for L in (1020,1323,1680):
 p=base['203'].p
 start=-p[:,2].max()+L-1323
 stop=147+L-1020
 guide=-base['202'].p[:,2]
 rail=-base['207.rod'].p[:,2]+L-1323
 overlap=min(914,rail.max())-max(110,rail.min())
 assert abs(start-(119+L-1020))<.01 and start>117 and stop<guide.min()
 assert abs(guide.max()-guide.min()-105)<.01 and overlap>0
 lengths[L]=dict(piston_mm=[round(start,3),stop],guide_mm=round(guide.max()-guide.min(),3),rail_overlap_mm=round(overlap,3))
# Near neutral, distinguish the single drilled position from the ends.
lock={}
for L in (1020,1322,1323,1324,1680):
 lock[L]=base['208'].hit(move('207.rod',(0,0,1323-L)))
assert lock=={1020:True,1322:True,1323:False,1324:True,1680:True}
report=dict(lengths=lengths,locked_pin_interference=lock,frames=docks,contacts=contact,pulls_mm=withdraw,stroke_hits=stroke,cheek_tips=art,cone_hits=cone_hits,carrying_mm=size.round(3).tolist())
(out/'fit.json').write_text(json.dumps(report,indent=2,default=float)+'\n')
assert not cone_hits
