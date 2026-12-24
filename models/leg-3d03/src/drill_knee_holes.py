"""Run in the open scene. Does not save. Dimensions in mm."""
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
    bpy.ops.mesh.primitive_cylinder_add(vertices=32,radius=.01225,depth=.052,location=Vector(p)*.001-axis*.024,rotation=axis.to_track_quat('Z','Y').to_euler())
    q=bpy.context.object
    mod=o.modifiers.new('Tap','BOOLEAN');mod.operation='DIFFERENCE';mod.solver='MANIFOLD';mod.object=q
    bpy.context.view_layer.objects.active=o
    bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.data.objects.remove(q,do_unlink=True)
  finish(o.data)
  o['knee_drilled']=True
if __name__=='__main__':drill(bpy.data.collections.get('hosts'))
