"""Knee cylinder bracket holes, Ø24.5 x 50, in the shin's sides and the spar's rear. Dimensions in mm.
On shin.blend or spar.blend it drills, keeps the accepted shading and saves; a second run does nothing.
knee_build.py calls drill() on its own copies, which it does not reshade."""
import bpy,os,sys
from mathutils import Vector
sys.path.insert(0,os.path.abspath('models/kit/src'))
from finish import finish

def pattern(upper,s):
 if upper:
  return [(s*x,-360,z) for x in (185,285) for z in (6285,6515)]
 return [(450*s,y,z) for y in (-265,-115) for z in (4150,4410)]

def drill(hosts=None):
 for upper,name in enumerate(('LG-100-L__001','LG-120-L__001')):
  o=bpy.context.scene.objects.get(name)
  if not o:continue
  if hosts and hosts not in o.users_collection:
   for c in list(o.users_collection):c.objects.unlink(o)
   hosts.objects.link(o)
  if o.get('knee_drilled'):continue
  for s in (-1,1):
   axis=Vector((0,-1,0) if upper else (s,0,0))
   for p in pattern(upper,s):
    bpy.ops.mesh.primitive_cylinder_add(calc_uvs=False,vertices=32,radius=.01225,depth=.052,location=Vector(p)*.001-axis*.024,rotation=axis.to_track_quat('Z','Y').to_euler())
    q=bpy.context.object
    q.data.materials.append(o.data.materials[0])  # else the walls get an empty material slot
    mod=o.modifiers.new('Tap','BOOLEAN');mod.operation='DIFFERENCE';mod.solver='MANIFOLD';mod.object=q
    bpy.context.view_layer.objects.active=o
    bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.data.objects.remove(q,do_unlink=True)
  finish(o.data)
  o['knee_drilled']=True
if __name__=='__main__':
 sys.path.insert(0,os.path.abspath('models/leg-3d03/src'));import shading
 upper={'shin.blend':0,'spar.blend':1}[os.path.basename(bpy.data.filepath)]
 o=bpy.data.objects[('LG-100-L__001','LG-120-L__001')[upper]]
 if o.get('knee_drilled'):print('already drilled');sys.exit(0)
 assert o.matrix_world.is_identity
 kept=shading.keep(o.data);n=len(o.data.materials);tris=len(o.data.loop_triangles)
 drill()
 assert len(o.data.materials)==n
 holes=[(Vector(p)*.001,Vector((0,-1,0) if upper else (s,0,0)),.01225) for s in (-1,1) for p in pattern(upper,s)]
 count=shading.restore(o.data,kept,holes)
 assert not count['other'],count
 print(o.name,'triangles',tris,'to',len(o.data.loop_triangles))
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_mainfile(compress=True);print('SAVED')
