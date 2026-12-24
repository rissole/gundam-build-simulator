import bpy,os
from mathutils import Vector
b=bpy.data;sc=bpy.context.scene
D=os.path.abspath('models/leg-3d03/work/')
sc.render.engine='CYCLES';sc.cycles.samples=5;sc.cycles.use_denoising=True
sc.render.resolution_percentage=100;sc.render.image_settings.file_format='PNG'
sc.world=b.worlds.new('Studio');sc.world.color=(.21,.245,.30)
sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
cam=b.objects.new('cam',b.cameras.new('cam'));sc.collection.objects.link(cam);sc.camera=cam;cam.data.type='ORTHO'
def light(p,w,size,color):
 l=b.lights.new('softbox','AREA');l.energy=w;l.shape='DISK';l.size=size;l.color=color
 o=b.objects.new('softbox',l);sc.collection.objects.link(o);o.location=p
 o.rotation_euler=(Vector((0,0,7.6))-o.location).to_track_quat('-Z','Y').to_euler()
light((-3,4,11),650,4,(1,.93,.83));light((3,-2,10),880,3,(.78,.88,1))
light((-2,-4,7),390,3,(1,.9,.8));light((3,4,6),340,3,(.8,.9,1))
def objs(n):return set(b.collections[n].all_objects)
frame=objs('spar');knee=objs('knee');plates=objs('thigh_armour')
brackets={o for o in plates if o.name.startswith(('LG-26','LG-27')) or o.get('owner','').startswith(('LG-26','LG-27'))}
for c in b.collections:c.hide_render=False
for i,(view,focus,size,group) in enumerate([
 ((-.54,1,.27),(0,0,7.78),4.25,frame),
 ((.7,-1,.29),(0,0,7.78),4.25,frame),
 ((-.47,1,.26),(0,0,7.18),5.85,frame|brackets|knee),
 ((-.47,1,.26),(0,0,7.18),5.85,frame|knee|{o for o in plates if not o.name.startswith('LG-200') and o.get('owner')!='LG-200__001'}),
 ((1,.68,.53),(0,0,8.33),.86,{o for o in frame if o.name.startswith('LG-125') or o['owner'].startswith('LG-125')}),
 ((1,1.55,.84),(.382,.069,7.428),.978,{o for o in frame if o.name.startswith('LG-242') or o['owner'].startswith('LG-242')})]):
 for o in sc.objects:
  if o.type=='MESH':o.hide_render=o not in group
 cam.location=Vector(focus)+Vector(view)*8;cam.rotation_euler=(-Vector(view)).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=size
 sc.render.resolution_x,sc.render.resolution_y=(400,928) if i<4 else (800,480)
 sc.render.filepath=D+'/v%d.png'%i;bpy.ops.render.render(write_still=True)
