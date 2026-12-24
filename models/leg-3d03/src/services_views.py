import bpy,sys,os
import numpy as np
D=os.path.abspath('models/leg-3d03');sys.path.insert(0,D+'/src')
from knee_motion import pose,kind,Matrix,Vector
from services_geometry import *
b=bpy.data;scene=bpy.context.scene;out=sys.argv[-1]
scene.render.engine='BLENDER_WORKBENCH';s=scene.display.shading
s.light='STUDIO';s.studio_light='rim.sl';s.color_type='MATERIAL';s.show_cavity=True;s.cavity_type='BOTH';s.show_shadows=True;s.shadow_intensity=.3
scene.display.render_aa='16';scene.render.film_transparent=False;scene.view_settings.view_transform='Standard'
s.background_type='VIEWPORT';s.background_color=(.62,.64,.68)
for m in b.materials:
 m.diffuse_color=(*{'K.Bronze':(.52,.24,.085),'K.Chrome':(.65,.65,.64),'K.Rubber':(.06,.06,.065),'K.Frame':(.26,.27,.3),'K.Steel':(.42,.4,.36),'K.Gap':(.02,.02,.025),'K.Ivory':(.71,.69,.62)}.get(m.name,(.2,.18,.16)),1)
bpy.ops.object.camera_add();cam=scene.camera=bpy.context.object;cam.data.type='ORTHO';cam.data.clip_start=.001
W,H=530,450;scene.render.resolution_x=W;scene.render.resolution_y=H;scene.render.resolution_percentage=100
G=lambda *n:{o for k in n for o in b.collections[k].all_objects if o.type=='MESH'}
cy=G('cylinder_1','cylinder_2');full=G('spar','drive','knee','shin','block','channel','crossover')|cy
guard={o for o in full if o.name=='LG-230__001' or o.get('owner')=='LG-230__001'}
fm={o for o in full if o.name=='LG-505__001' or o.get('owner')=='LG-505__001'}
ims=[]
def shot(parts,off,span,tgt):
 for o in scene.objects:
  if o.type=='MESH':o.hide_render=o not in parts
 cam.location=Vector(tgt)+Vector(off).normalized()*6;cam.rotation_euler=(Vector(tgt)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=span
 scene.render.filepath=out+'.tmp.png';bpy.ops.render.render(write_still=True)
 im=b.images.load(out+'.tmp.png',check_existing=False);ims.append(np.array(im.pixels[:]).reshape(H,W,4));b.images.remove(im)
shot(full,(-.6,1,.25),1.5,(0,.2,8.0))
shot(full,(1,.15,.15),1.7,(.3,0,7.5))
shot(full-guard,(.35,-1,.2),1.15,(0,-.4,6.85))
shot(full,(-.45,-1,.25),1.3,(0,-.56,6.6))
shot(guard,(.75,-1,-.45),.62,(0,-.56,6.33))
shot(fm,(-.6,-1,.75),.42,(0,-.83,4.53))
base={o:o.matrix_world.copy() for o in full}
rest={}
for deg,off,span,t in [(0,(.35,-1,.35),.42,(.27,-.52,6.17)),(35,(.35,-1,.35),.42,(.27,-.52,6.17)),(75,(.12,-1,.12),1.95,(0,-.7,5.4))]:
 T=[Matrix.Identity(4),*pose(deg)[:3]];vis=set()
 for o in full-guard if deg<75 else full:
  if o['part_id'] in('LG-354','LG-504','LG-511','LG-440'):continue
  vis.add(o)
  if 'follow' in o.data.attributes:
   x=rest.setdefault(o,[v.co.copy() for v in o.data.vertices])
   for v,p,w in zip(o.data.vertices,x,o.data.attributes['follow'].data):v.co=p+(T[2]@p-p)*w.value
  else:o.matrix_world=T[kind(o)]@base[o]
 for n in LOOPS:
  for v,f,m in crossover(n,T[1])[0]:
   me=b.meshes.new('f');me.from_pydata([p*.001 for p in v],[],f);me.materials.append(b.materials[['K.Frame','K.Steel','K.Chrome','K.Rubber'][m]])
   for q in me.polygons:q.use_smooth=len(q.vertices)==4
   ob=b.objects.new(n,me);scene.collection.objects.link(ob);vis.add(ob)
 shot(vis,off,span,t)
rows=[np.concatenate(ims[i:i+3],1) for i in range(0,len(ims),3)]
A=np.concatenate(rows[::-1],0);im=b.images.new('m',A.shape[1],A.shape[0]);im.pixels.foreach_set(A.astype(np.float32).ravel());im.filepath_raw=out;im.file_format='PNG';im.save();os.remove(out+'.tmp.png');print('montage',A.shape)
