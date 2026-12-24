import bpy as b, numpy as np, os
from mathutils import Vector as V
scene=b.context.scene
scene.render.engine='BLENDER_WORKBENCH'
s=scene.display.shading
s.light='STUDIO'
s.studio_light='paint.sl'
s.color_type='MATERIAL'
s.show_cavity=True
s.cavity_type='BOTH'
s.curvature_ridge_factor=1.7
s.curvature_valley_factor=1.5
s.cavity_ridge_factor=1.25
s.cavity_valley_factor=1.5
s.show_specular_highlight=True
scene.display.render_aa='16'
scene.render.film_transparent=True
scene.view_settings.view_transform='Standard'
for m in b.data.materials:
    color={'K.Bronze':(.52,.24,.085),'K.Chrome':(.65,.65,.64),'K.Rubber':(.018,.018,.021),'K.Frame':(.095,.101,.115),'K.Steel':(.34,.32,.285),'K.Gap':(.025,.024,.03),
        'K.Ivory':(.71,.69,.62),'K.Ochre':(.67,.34,.09),'K.Red':(.46,.04,.02)}.get(m.name,(.112,.099,.088))
    m.diffuse_color=(*color,1)
b.ops.object.camera_add()
cam=scene.camera=b.context.object
cam.data.type='ORTHO'
cam.data.clip_start=.001
D=os.path.abspath('models/leg-3d03/')+'/'
import bmesh
from mathutils import Matrix
from math import radians
O=b.data.objects
def group(name):return set(b.data.collections[name].all_objects)
def only(*names):return {O[n] for n in names}
out=np.full((1288,1584,4),.065,np.float32);out[:,:,3]=1
scene.render.resolution_percentage=100
scene.view_settings.exposure=.22
def panel(x,y,parts,target,offset,span,w=524,h=640):
 for o in scene.objects:
  if o.type=='MESH':o.hide_render=o not in parts
 cam.location=V(target)+V(offset).normalized()*6
 cam.rotation_euler=(-V(offset)).to_track_quat('-Z','Y').to_euler()
 cam.data.ortho_scale=span
 scene.render.resolution_x=w;scene.render.resolution_y=h
 path=D+'work/services-panel.png'
 scene.render.filepath=path
 b.ops.render.render(write_still=True)
 im=b.data.images.load(path,check_existing=False)
 pix=np.array(im.pixels[:]).reshape(h,w,4)
 b.data.images.remove(im)
 dest=out[1288-y-h:1288-y,x:x+w]
 dest[:,:,:3]=pix[:,:,:3]+(1-pix[:,:,3:])*.26
O['FA-605__001'].location.y-=.034
panel(2,2,group('socket')|group('foot')|group('shin'),(.273,-.012,1.48),(1,-1.6,.72),.425)
cl=O['LG-521__003']
for i in range(2):
 if i:
  cl.data=cl.data.copy()
  pivot=V(cl['latch_pivot'])
  for v in cl.data.vertices:
   if v.groups[0].group==cl.vertex_groups['latch'].index:
    v.co=pivot+Matrix.Rotation(radians(90),3,'Y')@(v.co-pivot)
 panel(530,2+i*322,only(cl.name,'H-12030__039','W-12__091','LG-512__001_parked'),(.491,-.239,3.0),(1,-1.4,.6),.163,h=318)
h='LG-512__001';a='LG-506-A__001';lo='LG-506-B__001'
obj=O[h];bm=bmesh.new();bm.from_mesh(obj.data)
bm.verts.ensure_lookup_table()
bmesh.ops.delete(bm,geom=[bm.verts[v.index] for v in obj.data.vertices if v.groups[0].group==obj.vertex_groups['ign_u_wait'].index],context='VERTS')
bm.to_mesh(obj.data);bm.free()
ctx=group('shin')|group('socket')
for i in range(2):
 parts=group('services') if i else (group('services')-only(h,lo,a))|group('parked')
 panel(2+1056*(1-i),2+i*644,ctx|parts,(.20,-.42,3.03),(1,-.56,.09),3.61)
 panel(530,646+i*322,only(lo if i else lo+'_parked','LG-454__002'),(0,-.56,2.536),(-1.9,-1.34,-.48),.62,h=318)
panel(1058,646,only(a,'LG-454__001'),(0,-.70,4.43),(-.45,-1,.78),.72)
im=b.data.images.new('Services',width=1584,height=1288,alpha=True,float_buffer=True)
im.pixels.foreach_set(out.ravel());scene.view_settings.exposure=0
im.save_render(D+'output/shin-services.png',scene=scene)
