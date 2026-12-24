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
    color={'K.Chrome':(.65,.65,.64),'K.Rubber':(.018,.018,.021),'K.Frame':(.095,.101,.115),'K.Steel':(.34,.32,.285),'K.Gap':(.025,.024,.03),
        'K.Ivory':(.71,.69,.62),'K.Ochre':(.67,.34,.09),'K.Red':(.46,.04,.02)}.get(m.name,(.112,.099,.088))
    m.diffuse_color=(*color,1)
b.ops.object.camera_add()
cam=scene.camera=b.context.object
cam.data.type='ORTHO'
cam.data.clip_start=.001
D=os.path.abspath('models/leg-3d03/')+'/'
os.makedirs(D+'work',exist_ok=True)
width,height=528,650
scene.render.resolution_x=width
scene.render.resolution_y=height
scene.render.resolution_percentage=100
out=np.ones((height*2+6,width*3+12,4),np.float32)
def group(name):return set(b.data.collections[name].all_objects)
def view(i,parts,offset,span,target=(0,-.8,3.34)):
    for o in scene.objects:
        if o.type=='MESH':o.hide_render=o not in parts
    cam.location=V(target)+V(offset).normalized()*6
    cam.rotation_euler=(-V(offset)).to_track_quat('-Z','Y').to_euler()
    cam.data.ortho_scale=span
    path=D+'work/knee-panel.png'
    scene.render.filepath=path
    b.ops.render.render(write_still=True)
    im=b.data.images.load(path,check_existing=False)
    pix=np.array(im.pixels[:]).reshape(height,width,4)
    b.data.images.remove(im)
    y=(1-i//3)*(height+6)
    x=i%3*(width+6)
    rgb=pix[:,:,:3]*pix[:,:,3:]+(1-pix[:,:,3:])*np.linspace(.76,.92,height)[:,None,None]
    out[y:y+height,x:x+width,:3]=rgb
import sys
sys.path.insert(0,D+'src')
from knee_motion import pose,kind
drive=group('drive')
one=group('cylinder_1')
core=one|group('cylinder_2')|drive|group('hosts')|group('knee')|group('cradle')|group('shin')|group('spar')
view(0,core,(-.65,-1,-.24),2.95,(0,-.29,5.52))
view(1,one,(.9,-1,.16),2.24,(-.46,-.47,5.67))
orig={o:o.matrix_world.copy() for o in core}
for o in one:
    parent=b.data.objects[o['owner']] if 'seat' in o else o
    p=parent['part_id']
    x,z={341:(0,0),342:(0,-.12),351:(0,-.22),343:(0,-.52),344:(0,-.80),349:(.36,0),350:(-.46,-.62),352:(.36,0),353:(-.65,-.32),354:(-.94,-.32)}.get(int(p[3:]),(-.42 if p=='LG-347' else -.64,-.8 if kind(o)==3 else 0))
    o.location+=V((x,0,z))
    if 'seat' in o:o.location+=V(o['axis'])*(.18 if o.name.startswith('H') else .09)
view(2,one,(-.28,-1,.20),3.13,(-.61,-.46,5.27))
for o in one:o.matrix_world=orig[o]
view(3,drive|one|group('hosts')|group('spar'),(-1,-.8,.55),.79,(-.42,-.45,6.48))
view(4,core,(-.68,-1,-.15),1.34,(-.47,-.37,4.48))
trans=pose(75)
for o in core:
    if kind(o):o.matrix_world=trans[kind(o)-1]@orig[o]
view(5,{o for o in core if o.get('part_id')!='LG-354'},(-1,-.56,.24),2.76,(0,-.40,5.73))
im=b.data.images.new('montage',out.shape[1],out.shape[0],float_buffer=True)
im.pixels.foreach_set(out.ravel())
scene.render.image_settings.file_format='JPEG'
scene.render.image_settings.quality=88
im.save_render(D+'output/knee-drive.jpg',scene=scene)
