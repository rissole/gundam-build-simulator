"""Calf poses for the shared knee_render studio, on an unsaved scene."""
from pathlib import Path
import bpy,os,runpy,math,json
from mathutils import Vector as V,Matrix as M
root=Path(__file__).resolve().parents[1]
os.environ['SHOTS']='calf'
studio=runpy.run_path(str(root/'src/knee_render.py'))
del os.environ['SHOTS']
g=studio['study'].__globals__
r=g['r'];cam=g['cam'];scene=g['scene']
r.pixel_aspect_x=r.pixel_aspect_y=1
g['bay'].hide_render=True
cam.data.type='ORTHO';cam.data.dof.use_dof=False
r.film_transparent=True
scene.view_settings.exposure=0
g['world'].node_tree.nodes['Background'].inputs[1].default_value=.62
study=g['study']
D=bpy.data
def group(n):return list(D.collections[n].objects)
A=group('calf_armour');C=group('calf_context');K=group('knee');T=group('thigh_armour');F=group('foot_context');H=group('context')
objects=A+C+K+T+F+H+group('adapter_context')
poses={o:o.matrix_world.copy() for o in objects}
def reset(obs):
 for o,p in poses.items():
  o.matrix_world=p
  o.hide_render=o not in obs or o.name.startswith('LG-100-L |')
def turn(o,p,angle,axis='X'):
 o.matrix_world=M.Translation(p)@M.Rotation(math.radians(angle),4,axis)@M.Translation(-V(p))@o.matrix_world
final='round-1' not in os.environ['CAPTURE_DIR']
reset(A+C)
for name,d in [('front',(0,1,0)),('outer',(-1,0,0)),('back',(0,-1,0)),('oblique',(-1,.96,.33))]:
 study(name,d,(0,-.54,3.13),3.5,(850,1080))
reset(A+C)
for o in A:
 if o.name.startswith('LG-460'):
  turn(o,o['hinge_origin'],100 if '-A' in o.name else -100,'Z')
for tag,sign in [('hatch_a',-1),('hatch_b',1)]:study(tag,(sign,.047,.065),(sign*.48,-.58,3.346),2.51,(1140,1080))
reset(A+C+K)
study('window',(-1,.14,.08),(-.89,.006,2.801),.88,(1152,960))
reset(A+C)
for o in A:
 part=D.objects[o.get('owner',o.name)]
 direction=V(part['withdrawal'])
 length={'LG-400':1.21,'LG-420':1.13,'LG-430':1.87,'LG-470':1.32,'LG-460-A':1.66,'LG-460-B':1.66}.get(part['part_id'],.68)
 if part.name.startswith('LG-461'):o.location.x+=.68*(1 if o.location.x>0 else -1)
 o.location+=direction*length
 if 'owner' in o:o.location+=V(o['axis'])*(.19 if o.name[0]=='W' else .36)
study('exploded',(-1,.60,.46),(0,-.82,3.18),5.92,(1910,1380))
if final:
 checks=json.loads((root/'work/q5L/checks.json').read_text())
 reset(A+C+F+group('adapter_context'))
 _,roll,pitch,pts=checks['ankle680']
 for o in F:
  turn(o,(0,0,1),roll,'Y');turn(o,(0,0,1),pitch)
 study('ankle_worst',(-.42 if roll>0 else .42,-1,-.10),(0,0,1.695),2.49,(1344,1080))
 reset(A+C+T+K+H)
 for o in T+K+H:
  if o in T or o.get('motion_group')=='thigh' or o.name.startswith(('LG-120','LG-230','LG-24','LG-250','LG-345')):turn(o,(0,0,5.10),75)
  if o.name.startswith(('LG-340','LG-346')):o.hide_render=True
 study('flex_worst',(-1,.14,.08),(0,-.653,4.82),3.54,(1540,1200))
 reset(objects)
 study('leg',(-.70,1,.18),(0,-.06,4.83),11.35,(516,1024))
 reset(objects)
 cam.data.type='PERSP';cam.data.lens=35
 g['aim']((-6.0,-9.45,2.245),(0,-.2,4.83))
 g['rig']((0,0,4.6),[(2550,4,(-4,-4.8,8.4),(1,.91,.83)),(1800,4,(3,-3.6,4.3),(.70,.85,1)),(3000,3,(-1,2,6.1),(.78,.88,1))])
 r.resolution_x,r.resolution_y=1232,1680
 g['render']('leg_hero')
