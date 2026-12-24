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
    color={'K.Frame':(.063,.07,.086),'K.Steel':(.34,.32,.285),'K.Gap':(.025,.024,.03),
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
core=group('cradle')
bare={o for o in core if o.name.startswith('LG-440')}
shin=group('shin')
engines={o for o in group('calf_context') if o.name.startswith('LG-450')}
armour=group('calf_armour')
shroud={o for o in armour if o.name.startswith('LG-420') or o.get('owner')=='LG-420__001'}
open_side=armour-{o for o in armour if '410-L' in o.name or o.get('owner')=='LG-410-L__001'}
def view(i,parts,offset,span,target=(0,-.8,3.34)):
    for o in scene.objects:
        if o.type=='MESH':o.hide_render=o not in parts
    cam.location=V(target)+V(offset).normalized()*6
    cam.rotation_euler=(-V(offset)).to_track_quat('-Z','Y').to_euler()
    cam.data.ortho_scale=span
    path=D+'work/panel.png'
    scene.render.filepath=path
    b.ops.render.render(write_still=True)
    im=b.data.images.load(path,check_existing=False)
    pix=np.array(im.pixels[:]).reshape(height,width,4)
    b.data.images.remove(im)
    y=(1-i//3)*(height+6)
    x=i%3*(width+6)
    rgb=pix[:,:,:3]*pix[:,:,3:]+(1-pix[:,:,3:])*np.linspace(.76,.92,height)[:,None,None]
    out[y:y+height,x:x+width,:3]=rgb
view(0,bare,(-1,-.78,-.28),2.95)
view(1,core,(1,-1.55,.64),2.95)
view(2,core|shin,(0,-1,0),2.94)
view(3,core|shin|engines,(0,-1,0),2.94)
view(4,core|shin|engines|open_side,(-1,-.73,.24),3.72,(0,-.45,3.11))
cam.data.clip_start=5.939
view(5,core|shroud,(-1,.12,.14),.244,(-.627,-1.157,3.775))
im=b.data.images.new('montage',out.shape[1],out.shape[0],float_buffer=True)
im.pixels.foreach_set(out.ravel())
scene.render.image_settings.file_format='JPEG'
scene.render.image_settings.quality=88
im.save_render(D+'output/cradle.jpg',scene=scene)
