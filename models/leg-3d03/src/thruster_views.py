import bpy as b, numpy as np, os
from mathutils import Vector as V
scene=b.context.scene
scene.render.engine='BLENDER_WORKBENCH'
s=scene.display.shading
s.light='STUDIO'
s.studio_light='rim.sl'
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
os.makedirs(D+'work',exist_ok=True)
width,height=528,560
scene.render.resolution_x=width
scene.render.resolution_y=height
scene.render.resolution_percentage=100
out=np.ones((height*2+6,width*3+12,4),np.float32)
def group(name):return set(b.data.collections[name].all_objects)
def view(i,parts,offset,span,target=(0,-.8,3.34)):
    for o in scene.objects:
        if o.type=='MESH':o.hide_render=o not in parts
    cam.location=V(offset) if i==5 else V(target)+V(offset).normalized()*6
    cam.rotation_euler=(V(target)-cam.location).to_track_quat('-Z','Y').to_euler()
    if i==5:cam.data.type='PERSP';cam.data.lens=127
    if i==2:cam.rotation_euler.rotate_axis('Z',1.02)
    cam.data.ortho_scale=span
    path=D+'work/thruster-panel.png'
    scene.render.filepath=path
    b.ops.render.render(write_still=True)
    im=b.data.images.load(path,check_existing=False)
    pix=np.array(im.pixels[:]).reshape(height,width,4)
    b.data.images.remove(im)
    y=(1-i//3)*(height+6)
    x=i%3*(width+6)
    rgb=pix[:,:,:3]*pix[:,:,3:]+(1-pix[:,:,3:])*np.linspace(.76,.92,height)[:,None,None]
    out[y:y+height,x:x+width,:3]=rgb
one=group('unit_1')
core=one|group('unit_2')|group('rings')|group('cradle')
C=V((0,-.865296,4.025538))
w=V((0,-.978148,-.207912))
t=V((0,-.207912,.978148))
view(0,core,(-.86,-1,.28),2.72,(0,-.89,3.34))
view(1,one,(1,-.17,.09),1.46,C+w*.225)
orig={o:o.location.copy() for o in one}
for o in one:
    parent=b.data.objects[o['owner']] if 'seat' in o else o
    shift,split={'LG-451':(0,0),'LG-454':(0,.17),'LG-453':(.25,.13),
        'LG-452':(.57,0),'LG-455-A':(.57,.29),'LG-455-B':(.57,.29)}[parent['part_id']]
    if o!=parent:split+=.12 if o.name.startswith('H') else .06
    o.location+=w*shift+V(parent['withdrawal'])*split
view(2,one,(1,-.52,.32),2.48,C+w*.51)
for o in one:o.location=orig[o]
view(3,one,w+t*.105,1.085,C+w*.64)
view(4,one,t+V((.46,.32,0)),.36,C-w*.235+t*.247)
view(5,core,(1.95,-1.20,3.50),1,(0,-1.005,3.52))
im=b.data.images.new('montage',out.shape[1],out.shape[0],float_buffer=True)
im.pixels.foreach_set(out.ravel())
scene.render.image_settings.file_format='JPEG'
scene.render.image_settings.quality=88
im.save_render(D+'output/thruster.jpg',scene=scene)
