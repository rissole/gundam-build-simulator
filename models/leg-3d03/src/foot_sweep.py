"""The shin beam and its socket against the whole foot at full ankle travel (at least 10 mm).
  blender --background models/foot-fa02/foot-fa02.blend --python-exit-code 1 -P models/leg-3d03/src/foot_sweep.py
Foot bodies move as in foot-fa02/src/ankle_sweep.py: pitch -20..20, roll -10..10,
forefoot 0..30 degrees. Needs a Python 3 with numpy (Blender's own)."""
import bpy,sys
from pathlib import Path
R=Path(__file__).resolve().parents[2]
sys.dont_write_bytecode=True
sys.path.insert(0,str(R/'foot-fa02/src'))
import ankle_sweep as A
from look_sweep import Surface,gap
A.prepare()
with bpy.data.libraries.load(str(R/'leg-3d03/shin.blend')) as (_,dst):
 dst.objects=['LG-100-L__001','LG-513__001']
for o in dst.objects:bpy.context.scene.collection.objects.link(o)
bpy.context.view_layer.update()
beam=Surface(dst.objects)
def meshes(c):return [o for o in bpy.data.collections[c].all_objects if o.type=='MESH']
bodies={}
for c in [c.name for c in bpy.data.collections['shells'].children]+['rear-frame','forefoot-frame','rear-fittings','junction-box','pitch-actuator','roll-actuator','forefoot-actuator','ankle-hardware','ankle-mounts']:
 if c not in bpy.data.collections:continue
 for o in meshes(c):
  g=o.get('motion_group','rear') if c in ('ankle-hardware','ankle-mounts') else 'rear'
  g={'ring':'pitch','adapter':'roll'}.get(g,g)
  if c in('forefoot-frame','toe-cap','forefoot-sole'):g='forefoot'
  if c.endswith('actuator'):g=c[0].upper()+o['motion_group'].split('_')[-1]
  bodies.setdefault((c,g),[]).append(o)
bodies['ring','pitch']=[bpy.data.objects['FA-200__001']]
poses=[(p,r,0) for p in range(-20,21,2) for r in range(-10,11,2)]+[(p,0,30) for p in (-20,0,20)]
bad=0
for (c,g),objs in sorted(bodies.items()):
 if g=='roll':continue
 s=Surface(objs);best=(1.,None)
 for p in poses:
  m=A.matrices(*p)[0]
  if g not in m:print('SKIP',c,g,sorted(m));break
  d=gap(beam,s,m['roll'].inverted()@m[g],best[0])
  if d<best[0]:best=(d,p)
 print('shin to',c,g,'%.1f mm'%(best[0]*1000),best[1]);bad+=best[0]<.010
print('FAIL' if bad else 'PASS',len(poses),'poses')
sys.exit(1 if bad else 0)
