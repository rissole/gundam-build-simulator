"""One inspection camera at each hip; fixtures and pin travel shown in cyan."""
from pathlib import Path
path=Path(__file__).resolve().parent
exec((path/'views.py').read_text().split('shot(\'hero\'')[0])
import json
sys.dont_write_bytecode=True
sys.path.insert(0,str(path))
from placement import frames
from bpy_extras.object_utils import world_to_camera_view
for o in items.values():o.hide_render=True
def line(pts,rad=.003):
 cu=D.curves.new('tube edge','CURVE')
 cu.dimensions='3D'
 cu.bevel_depth=rad
 cu.bevel_resolution=1
 spline=cu.splines.new('POLY')
 spline.points.add(len(pts)-1)
 for p,x in zip(spline.points,pts):p.co=(*x,1)
 cu.materials.append(guide)
 return add(cu)
guide=D.materials.new('Service clearance')
guide.diffuse_color=(.02,.47,.8,1)
report={}
for hand in 'LR':
 copies=[]
 refs=[]
 for label,A,B,rot,f in frames():
  if label[0]!=hand:continue
  refs.append((label,A,B,f))
  for k in body:
   ob=items[k].copy()
   copies.append(ob)
   S.collection.objects.link(ob)
   ob.hide_render=False
   if k in ('204','205'):
    ob.data=ob.data.copy()
    pivot=V((0,0,-1.323 if k=='204' else 0))
    swivel=V((0,1,0)).rotation_difference(rot.transposed()@V((0,f,0)))
    for v in ob.data.vertices:
     if v.groups:v.co=pivot+swivel@(v.co-pivot)
   ob.matrix_world=Matrix.Translation(A)@rot.to_4x4()
  for eye in [A,B]:
   def point(y,t):return eye+V((.08*cos(t),y*f,.08*sin(t)))
   for y in [.097,.437]:copies.append(line([point(y,i*pi/24) for i in range(49)]))
   for i in range(6):copies.append(line([point(y,i*pi/3) for y in (.097,.437)],.0018))
 # look slightly down, outer on the outer edge
 shot('hip'+hand,1140,1180,2.87,(.14 if hand=='R' else -.14,0,-1.18),(-.35 if hand=='R' else .35,1,.86),(0,0,1))
 b.context.view_layer.update()
 def proj(p):
  x,y,_=world_to_camera_view(S,cam,p)
  return [round(x*1140),round((1-y)*1180)]
 for label,A,B,f in refs:report[label]=[proj(A),proj(B),proj(A+V((0,.437*f,0)))]
 for o in copies:o.hide_render=True
(root/'work/clock.json').write_text(json.dumps(report,indent=2))
