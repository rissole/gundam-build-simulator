"""Both knee cylinders in one GLB, their meshes shared: run on knee-drive.blend before
blender_export.py --collection cylinder_1, in one Blender call. Saves nothing."""
import bpy
one,two=(bpy.data.collections['cylinder_%d'%n] for n in (1,2))
for n,collection in ((1,one),(2,two)):
 for o in list(collection.objects):
  o['merge_group']='%s_%d'%(o['merge_group'],n)
  if n==2:one.objects.link(o)
