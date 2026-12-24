import os,sys,bpy,math
sys.path.insert(0,os.path.abspath('models/leg-3d03/src'))
from knee_motion import Skin,pose,kind,T,Vector,Matrix,np
def group(n):return set(bpy.data.collections[n].all_objects) if n in bpy.data.collections else set()
units=[group('unit_1'),group('unit_2')]
rings=group('rings')
new=rings.union(*units)
world={o for o in bpy.context.scene.objects if o.type=='MESH'}
skin={o:Skin(o) for o in world}
failed=set()
def sweep(label,moving,fixed,transforms):
 fixed=list(fixed)
 lo=np.array([skin[o].lo for o in fixed]);hi=np.array([skin[o].hi for o in fixed])
 for step,m in enumerate(transforms):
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
     print('HIT',label,step,o.name,q.name);failed.add((o,q))
def slide(o,n):return [T(Vector(o['withdrawal'])*(.01*i)) for i in range(1,n+1)]
for j,u in enumerate(units):
 ring=bpy.data.objects['LG-441__%03d'%(1+j)]
 if u:
  for o in u:
   if o.name.startswith(('LG-453','LG-455')):
    fixed={q for q in u if q!=o and not q['owner'].startswith(o['part_id'])}
    sweep('half',[o],fixed|{ring},slide(o,60))
  sweep('bare',[ring],{o for o in u if o['part_id']=='LG-451'},slide(ring,50))
  moving=u|{ring}
  fixed=world-moving-group('calf_armour')-{q for q in rings if q['owner']==ring.name}
  sweep('unit',moving,fixed,slide(ring,150))
for o in rings:
 if not o.name.startswith('LG-H'):continue
 fixed=world-{q for q in rings if 'seat' in q and Vector(q['seat'])==Vector(o['seat'])}
 sweep('bolt',[o],fixed,slide(o,45))
 # Circumscribe the required tool volume from the washer out past the head.
 bpy.ops.mesh.primitive_cylinder_add(vertices=96,radius=.023/math.cos(math.pi/96),depth=.466)
 tool=bpy.context.object;tool.name='tool '+o.name
 tool.matrix_world=o.matrix_world@T((0,0,.2371))
 bpy.context.view_layer.update();skin[tool]=Skin(tool)
 sweep('tool',[tool],fixed,[Matrix.Identity(4)])
 bpy.data.objects.remove(tool,do_unlink=True)
for k in (0,2,3):
 moving={o for o in world-new if kind(o)==k or (k==0 and o in group('thigh_armour'))}
 matrices=[]
 for i in range(151):
  shin,barrel,rod,_=pose(i*.5)
  matrices.append(shin.inverted()@[Matrix.Identity(4),shin,barrel,rod][k])
 sweep('bend',moving,new,matrices)
 print('bend group',k,len(moving))
assert not failed,len(failed)
print('PASS',len(new),'parts, 10 mm withdrawals, 12 tool volumes, 151 poses')
