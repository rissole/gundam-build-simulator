import bpy,bmesh,sys
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from math import hypot,ceil
B=bpy.data
def points(o):return [o.matrix_world@v.co*1000 for v in o.data.vertices]
def tree(o):
 o.data.calc_loop_triangles()
 return BVHTree.FromPolygons(points(o),[t.vertices[:] for t in o.data.loop_triangles],all_triangles=True)
beam=B.objects['LG-100-L__001']
m=bmesh.new();m.from_mesh(beam.data)
assert all(e.is_contiguous for e in m.edges)
seen={m.verts[:][0]};q=list(seen)
for v in q:
 for e in v.link_edges:
  w=e.other_vert(v)
  if w not in seen:seen.add(w);q.append(w)
assert len(q)==len(m.verts)
bt=tree(beam);original=B.objects["LG-100-L | upper receiver only"];upper=tree(original)
errors=[]
for o in B.collections['knee'].all_objects:
 t=tree(o);hits=bt.overlap(t)
 if hits:
  print('knee',o.name,len(hits))
  verts=points(beam);dist=max(upper.find_nearest(p)[3] for i in set(a for a,b in hits) for tri in [[verts[k] for k in beam.data.loop_triangles[i].vertices]] for p in tri)
  print("contact surface deviation mm",dist)
  if dist>.01:errors.append(o.name)
def land_area(o):return sum(f.area for f in o.data.polygons if abs((o.matrix_world@f.center).y-.326)<.000001)
assert abs(land_area(beam)-land_area(original))<1e-7
print('closed beam, knee checked')
calf=B.collections['calf_armour'].all_objects
plates=[(p,tree(p)) for p in calf if p.name.startswith('LG-')]
count=0
for o in B.collections['stays'].objects:
 if not o.name.startswith('LG-'):continue
 a=int(o.name.startswith('LG-480'));s=1 if o.name in ('LG-480__002','LG-483-L__001') else -1
 faces=[(543.55,s*322,2245),(543.55,s*416,4205)] if a else [(x,y,z) for x,z in [(798,2427),(849.5,4166)] for y in (-810,35)]
 t=tree(o);v=points(o);near={};gaps=[100]*len(faces)
 for p in calf:
  if t.overlap(tree(p)):errors.append((o.name,p.name,'intersection'))
 for j,(f,u,h) in enumerate(faces):
  screw=B.objects['S-36140__%03d'%((21 if a else 25)+(s>0)*len(faces)+j)]
  shaft=[hypot(p[1-a]-u,p.z-h) for p in points(screw) if abs(p[a])<f]
  assert shaft and max(shaft)<18.5
  count+=1
 # Check edges of both surfaces, including the boss shoulders and lip bevels.
 def sample(p,target):
  pt,n,i,d=target.find_nearest(p,10)
  if pt is None:return
  if target==t:p=pt
  x,y,z=p;x=abs(x)
  zone='body'
  if not a and y>298 and x>=779.99 and (3159.99<=z<=3240.01 or 4009.99<=z<=4090.01):zone='rest'
  for j,(f,u,h) in enumerate(faces):
   if hypot(p[1-a]-u,z-h)<=60.01:
    zone='boss'
    if abs(p[a])>=f-3.01:
     gaps[j]=min(gaps[j],d);return
  if zone not in near or d<near[zone][0]:near[zone]=(round(d,4),tuple(round(k,2) for k in p))
 def edges(obj,vs,target):
  for e in obj.data.edges:
   x,y=(vs[k] for k in e.vertices)
   n=max(1,ceil((x-y).length/3))
   for k in range(n):sample(x.lerp(y,k/n),target)
 for p,pt in plates:
  edges(o,v,pt);edges(p,points(p),t)
 print(o.name,'gaps',gaps,'clearance',near)
 if max(gaps)>.5 or any(d<dict(body=8,boss=2,rest=1)[zone]-.001 for zone,(d,_) in near.items()):errors.append(o.name)
print(count,'screws checked',errors)
assert not errors and count==12
print('PASS')
