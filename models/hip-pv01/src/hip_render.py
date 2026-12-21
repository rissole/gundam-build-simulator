"""Blender background review views. SHOTS=front,side,... CAPTURE_DIR=... SIZE=... SPP=..."""
from pathlib import Path
import os,sys,math,bpy as b,bmesh
from mathutils import Vector as V,Matrix as M
sys.path.insert(0,str(Path(__file__).resolve().parent))
from thigh_sweep import attitude
D=b.data
S=b.context.scene
root=Path(__file__).resolve().parents[1]
rear=os.getenv('HIP_REAR')=='1'
default_dir='output/armour-rear/round-1' if rear else 'output/armour-front/round-1'
CAPTURE_DIR=Path(os.environ.get('CAPTURE_DIR',root/default_dir))
CAPTURE_DIR.mkdir(parents=True,exist_ok=True)
SIZE=int(os.getenv('SIZE','1440'))
S.world=D.worlds.new('Soft grey')
S.world.use_nodes=True
bg=S.world.node_tree.nodes.get('Background')
bg.inputs[0].default_value=(.68,.70,.77,1)
bg.inputs[1].default_value=.29
S.render.engine='CYCLES'
S.cycles.samples=int(os.getenv('SPP',10))
S.cycles.use_denoising=True
S.cycles.max_bounces=4
S.render.pixel_aspect_x=S.render.pixel_aspect_y=1
S.render.resolution_percentage=100
S.render.film_transparent=True
S.render.image_settings.file_format='PNG'
S.render.image_settings.color_mode='RGBA'
S.view_settings.view_transform='Khronos PBR Neutral'
S.view_settings.look='None'
S.view_settings.exposure=-.78
def add(d):
 o=D.objects.new(d.name,d);S.collection.objects.link(o);return o
# views.py rectangular lights, rotated to place the key forward of the hip
rig=[]
for n,vec,w,h,p,c in [('Key',(2,-2.4,1),2,1.2,370,(1,.85,.69)),('Fill',(-1.8,2,1),1.5,3,280,(.64,.81,1)),('Strip',(-2,-1,-.6),.46,4,190,(.87,.95,1)),('Rim',(1,1,-2),.7,3,300,(1,.96,.91)),('Top',(3,0,-1),.42,3,155,(1,.96,.87))]:
 l=D.lights.new(n,'AREA');l.shape='RECTANGLE';l.color=c
 o=add(l);rig.append((o,V(vec),w,h,p))
cam=S.camera=add(D.cameras.new('13L'))
cam.data.type='ORTHO'
arm=list(D.collections['armour_front'].all_objects)
legs=list(D.collections['context_legs'].objects)
context=list(D.collections['context_hip'].objects)
for o in D.collections['keep_clear'].objects:o.hide_render=True
# split only in-memory for showing the catch moving with the plate
for o in list(arm):
 if o['part_id']!='PV-511':continue
 latch=o.copy();S.collection.objects.link(latch);arm.append(latch)
 latch['motion_group']='outer_plate_'+('L' if o.location.x<0 else 'R')
 raw=o.data
 for q in (o,latch):
  q.data=raw.copy();bm=bmesh.new();bm.from_mesh(raw)
  bmesh.ops.delete(bm,geom=[v for v in bm.verts if (raw.vertices[v.index].groups[0].group==o.vertex_groups['hinge'].index)==(q==latch)],context='VERTS')
  bm.to_mesh(q.data);bm.free()
b.context.view_layer.update()
rest={o:o.matrix_world.copy() for o in arm+legs if not o.parent}
def rotate(o,p,axis,deg):
 o.matrix_world=M.Translation(p)@M.Rotation(math.radians(deg),4,axis)@M.Translation(-V(p))@rest[o]
views={
 'front':((0,0,9.04),(0,1,0),4.94,1.48),
 'side':((0,.06,9.04),(1,0,0),3.24,.97),
 'low':((0,0,9.05),(.68,1,-.43),5.00,1.24),
 'exploded':((0,.55,9.27),(.53,1,.48),8.43,1.72),
 'guards':((0,.80,9.17),(-.27,1,.20),3.97,1.29),
 'worst':((0,.18,8.87),(1,.36,-.12),3.93,1.10),
 'service':((0,.8,9.38),(.53,1,.44),7.4,1.62),
 'hook':((1.044,.85,10.17),(-.49,-1,.70),1.64,1.79)}
if rear:
 views={
  'back':((0,0,9.08),(0,-1,0),4.96,370/340),
  'side':((0,.06,9.04),(1,0,0),3.48,274/293),
  'exploded':((0,-.56,10.04),(.36,-1,.51),6.4,1.44),
  'cap-eye':((1.40,-.12,10.07),(-.28,-1,1.28),1.90,1.04),
  'cover-off':((.965,-.54,9.45),(.24,-1,.22),2.87,1.05),
  'horn-window':((1.64,-.69,9.71),(.055,-1,.085),1.46,.82),
  'hero':((0,0,8.46),(.63,-1,.4),6.08,1.08)}
 panels=list(D.collections['hip_armour_rear'].all_objects)
 rest.update({o:o.matrix_world.copy() for o in panels})
SHOTS=os.getenv('SHOTS',','.join(views)).replace(',',' ').split()
for name in SHOTS:
 center,direction,scale,aspect=views[name]
 for q,m in rest.items():q.matrix_world=m
 for q in legs+context:q.hide_render=name in ('guards','exploded','hook')
 if name=='worst':
  for s,h in [(-1,'L'),(1,'R')]:
   D.objects['thigh_'+h].rotation_euler=M(attitude(s,15,3,10)).to_euler()
 for o in arm:
  s=1 if rest[o].translation.x>0 else -1
  id=o['part_id'];owner=o.get('owner',o.name).split('__')[0]
  motion=o['motion_group']
  o.hide_render=False
  if name=='guards':o.hide_render=not (motion.startswith('guard') or owner=='PV-505')
  if name=='hook':o.hide_render=s<0 or not owner.startswith(('PV-50','H-12')) or owner=='PV-505'
  if name in ('worst','service'):
   if motion.startswith('guard'):rotate(o,(0,.86,10.29),'X',70 if name=='service' else 10.203)
   if name=='service' and motion.startswith('outer_plate'):rotate(o,(s*1.9,0,10.25),'Y',-s*65)
  if name=='exploded' and not rear:
   extra=0 if 'owner' not in o else (.18 if id.startswith('W') else .36)
   delta=(0,0,0)
   if owner.startswith('PV-500'):delta=(s*.18,.42,0)
   if owner=='PV-501':delta=(s*.18,1.10+extra,-.11)
   if owner=='PV-505':delta=(0,1.16+extra,-.98)
   if owner=='PV-502':delta=(0,-.42+extra,.49)
   if owner=='PV-503':delta=(s*1.24,0,.70)
   if owner.startswith('PV-510'):delta=(s*1.40,0,.18)
   if owner=='PV-511':delta=(s*(.55-extra),0,-.25)
   o.location+=V(delta)
  if name=='hook' and owner=='PV-503':o.location.x+=.15
 if rear:
  S.view_settings.exposure=-.26 if name=='cap-eye' else -.78
  for q in arm:q.hide_render=name=='exploded'
  for q in context:q.hide_render=False
  for o in panels:
   owner=o.get('owner',o.name).split('__')[0]
   o.hide_render=name in ('cover-off','cap-eye') and owner=='PV-521-R'
   if name=='exploded':
    side=1 if owner.endswith('-R') else -1 if owner.endswith('-L') else 0
    pull={'S-24090':.24,'W-24':.135}.get(o['part_id'],0)
    if owner.startswith('PV-530'):
     o.location+=V((side*.39,0,.93+pull))
    else:
     o.location+=V((side*.66,-(.97 if side else 1.58)-pull,0))
 center=V(center);d=V(direction).normalized()
 cam.location=center+d*10;cam.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler()
 cam.data.ortho_scale=scale
 S.render.resolution_x=round(SIZE*min(1,aspect));S.render.resolution_y=round(SIZE*min(1,1/aspect))
 for l,v,w,h,p in rig:
  k=max(.47,scale/3.45)
  delta=M.Rotation(math.atan2(d.y,d.x)+math.pi/2,3,'Z')@v
  l.location=center+k*delta;l.rotation_euler=delta.to_track_quat('Z','Y').to_euler()
  l.data.size=w*k;l.data.size_y=h*k;l.data.energy=p*k*k*.82
 S.render.filepath=str(CAPTURE_DIR/(name+'.png'))
 b.ops.render.render(write_still=True)
 # Flatten on warm paper. Match the sheet crops by guard height, scaling
 # both image axes together. Keep the other five views at native resolution.
 import subprocess,shutil
 magick=shutil.which('magick') or '/opt/homebrew/bin/magick'
 path=S.render.filepath
 crop={'front':'436x295+905+145','side':'274x293+821+591','low':'681x549+10+135'}
 if rear:crop['back']='370x340+1080+579'
 cmd=[magick,path,'-background','#f6f5f2','-alpha','remove','-alpha','off']
 if name in crop:
  source=root.parents[1]/'design/torso/images/pv01-assembled.jpg'
  cmd+=['(',str(source),'-crop',crop[name],'+repage','-resize',f'x{S.render.resolution_y}',')','+append']
 subprocess.run(cmd+[path],check=True)
