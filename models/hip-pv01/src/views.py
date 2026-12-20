"""Studio negatives from the saved cartridge. Never save this session."""
import bpy as b, bmesh, os, math, sys
from mathutils import Matrix,Vector
from pathlib import Path
from math import pi,sin,cos
root=Path(__file__).resolve().parents[1]
D=b.data
S=b.context.scene
S.world=D.worlds.new('Soft grey')
S.world.use_nodes=True
S.world.node_tree.nodes.get('Background').inputs[1].default_value=.42
S.render.engine='CYCLES'
S.cycles.samples=int(os.getenv('SPP',6))
S.cycles.use_denoising=True
S.cycles.max_bounces=4
r=S.render
r.pixel_aspect_x=r.pixel_aspect_y=1
r.film_transparent=True
r.image_settings.file_format='PNG'
r.image_settings.color_mode='RGBA'
r.resolution_percentage=100
S.view_settings.view_transform='Khronos PBR Neutral'
S.view_settings.look='None'
S.view_settings.exposure=-.78
def add(d):
 o=D.objects.new(d.name,d)
 S.collection.objects.link(o)
 return o
V=Vector
for n,vec,w,h,p,c in [('Key',(2,-2.4,1),2,1.2,370,(1,.85,.69)),('Fill',(-1.8,2,1),1.5,3,280,(.64,.81,1)),('Strip',(-2,-1,-.6),.46,4,190,(.87,.95,1)),('Rim',(1,1,-2),.7,3,300,(1,.96,.91)),('Top',(3,0,-1),.42,3,155,(1,.96,.87))]:
 l=D.lights.new(n,'AREA')
 l.shape='RECTANGLE'
 l.size=w
 l.size_y=h
 l.energy=p
 l.color=c
 o=add(l)
 o.location=V(vec)+V((0,0,-.66))
 o.rotation_euler=V(vec).to_track_quat('Z','Y').to_euler()
cam=S.camera=add(D.cameras.new('Plate'))
cam.data.type='ORTHO'
def shot(name,w,h,scale,center,direction=(0,-1,0),up=(1,0,0),roll=0):
 if os.getenv('ONLY') and name not in os.getenv('ONLY').split():return
 z=V(direction).normalized()
 x=V(up).cross(z).normalized()
 y=z.cross(x)
 cam.matrix_world=Matrix.Translation(V(center)+z*6)@Matrix([x,y,z]).transposed().to_4x4()@Matrix.Rotation(roll,4,'Z')
 cam.data.ortho_scale=scale
 r.resolution_x=w
 r.resolution_y=h
 r.filepath=str(root/'work'/(name+'.png'))
 b.ops.render.render(write_still=True)
items={o.name[3:6] if 'P60' not in o.name else 'p'+o.name[-1]:o for o in D.collections['pv200'].objects}
def show(*ids):
 for k,o in items.items():o.hide_render=k not in ids
body=[k for k in items if k.isdigit()]
show(*body)
mid=(0,0,-.66)
shot('hero',2000,900,1.72,mid,(.44,-1,.48),roll=-.22)
shot('side',1860,350,1.59,mid)
shot('end',520,520,.32,(0,0,0),(0,0,1))
show('205')
shot('lugs',850,630,.29,(0,0,-.015),(.05,-1,.12),(0,0,1))
show('p1')
shot('pin',1040,570,.33,(0,0,0),(.8,.52,.67),(0,0,1))
shot('tail',680,540,.16,(0,-.09,0),(1,-.45,.55),(0,0,1))
show(*body)
offsets={'205':(0,0,.32),'209':(.29,0,.16),'206':(.286,0,-.01),'207':(-.335,0,0),'208':(-.47,-.18,-.39),'203':(0,0,-.557),'202':(0,0,-1.04),'204':(0,0,-.86),'402':(.48,0,-.48)}
for k,p in offsets.items():items[k].location=V(p)
shot('parts',2000,1190,2.88,(.09,0,-.934),(.40,-1,.5),roll=-.08)
for k in offsets:items[k].location=(0,0,0)
# Jig context exists only for these shots
def cube(p,size,mat):
 b.ops.mesh.primitive_cube_add(size=1,location=p)
 ob=b.context.object
 ob.dimensions=size
 b.ops.object.transform_apply(location=False,rotation=False,scale=True)
 ob.data.materials.append(D.materials['K.'+mat])
 mod=ob.modifiers.new('Edge','BEVEL')
 mod.width=.004
 mod.segments=2
 return ob
def shift(k,tag,off):
 o=items[k]
 for v in o.data.vertices:
  if not tag or any(g.group==o.vertex_groups[tag].index for g in v.groups):v.co+=V(off)
def stroke(delta):
 for k in ('203','204'):items[k].location.z+=delta
 shift('207','rod',(0,0,delta))
jig=[cube((-.20,0,-.66),(.045,.18,1.62),'Frame')]
for t in (.22,.73,1.08):
 jig.append(cube((-.15,.055,-t),(.08,.1,.07),'Grey'))
 for side in (-1,1):
  ob=cube((-.067 if t<1 else -.043,.070*side,-t),(.034,.115,.046),'Frame')
  ob.rotation_euler.z=side*.785
  jig.append(ob)
jig.append(cube((-.129,0,-.1),(.102,.084,.045),'Ochre'))
clamp=cube((.095,0,-.59),(.04,.27,.047),'Ochre')
jig.append(clamp)
b.ops.mesh.primitive_torus_add(major_radius=.083,minor_radius=.012,location=(0,0,.139))
wheel=b.context.object
wheel.data.materials.append(D.materials['K.Ochre'])
jig.extend([wheel,cube((0,0,.139),(.17,.016,.02),'Steel'),cube((-.10,0,.144),(.20,.027,.03),'Frame')])
stroke(.043)
for j in range(1,13):
 if j==9:
  stroke(-.043)
  jig[-2].rotation_euler.z=1.24
 if j==12:clamp.location.x+=.077
 show(*(k for k in body if int(items[k]['bench_step'][-2:])<=j),*(o.name for o in []))
 shot('j%02d'%j,860,268,1.90,(-.03,0,-.62),(.42,-1,.25))
for o in jig:o.hide_render=True
show(*body)
# Cut away individual solids. Highlight the newly exposed cut faces.
for k in body:
 o=items[k]
 o.modifiers.clear()
 bm=bmesh.new()
 bm.from_mesh(o.data)
 cut=bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),dist=1e-7,plane_co=(0,.00023,0),plane_no=(0,-1,0),clear_outer=True)
 boundary=[e for e in cut['geom_cut'] if isinstance(e,bmesh.types.BMEdge) and e.is_boundary]
 o.data.materials.append(D.materials['K.'+('Ochre' if k in ('203','208') else 'Steel' if k in ('201','204','205') else 'Bronze')])
 while boundary:
  e=boundary.pop()
  loop=[e]
  for a in loop:
   for v in a.verts:
    for i in v.link_edges:
     if i in boundary:boundary.remove(i);loop.append(i)
  fill=bmesh.ops.triangle_fill(bm,edges=loop,use_beauty=True,normal=V((0,-1,0)))
  for f in fill['geom']:
   if isinstance(f,bmesh.types.BMFace):f.material_index=len(o.data.materials)-1
 bm.to_mesh(o.data)
 bm.free()
for span,ds in [(1323,0),(1020,.303),(1680,-.66)]:
 stroke(ds)
 if span==1020:items['208'].location.y=.033
 S.view_settings.exposure=.26;shot('cut'+str(span),2100,320,1.94,(0,0,-.84))
