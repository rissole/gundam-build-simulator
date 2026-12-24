"""Lower the spar's front service arm, and the service block on it, clear of hip ring PV-130.

  blender --background models/leg-3d03/spar.blend --python models/leg-3d03/src/lower_service_arm.py
  blender --background models/leg-3d03/thigh-services.blend --python models/leg-3d03/src/lower_service_arm.py

Run on spar.blend first: thigh-services.blend takes its copy of the spar from there. Saves the
open file; does nothing on a second run. The block's pipes shorten in their straight drop,
so their far ends stay where they were."""
import bpy,os,sys
import numpy as np
D=os.path.abspath('models/leg-3d03');sys.path.insert(0,D+'/src');sys.dont_write_bytecode=True
import shading
DROP=.070
b=bpy.data;services=bpy.data.filepath.endswith('thigh-services.blend')
def shift(o,test):
    m=o.data;assert m.users==1 and o.matrix_world.is_identity,o.name
    before=[c.vector.copy() for c in m.corner_normals],[f.normal.copy() for f in m.polygons]
    ids={v.index for v in m.vertices if test(v.co)};assert ids
    for i in ids:m.vertices[i].co.z-=DROP
    m.update();faces=[f.index for f in m.polygons if ids&set(f.vertices)]
    shading.follow(m,before,faces);print(o.name,'moved',len(ids),'of',len(m.vertices),'vertices,',len(faces),'faces')
if services:
    block=b.objects['LG-250-L__001']
    if max(v.co.z for v in block.data.vertices)<8.40:print('already lowered');sys.exit(0)
    shift(block,lambda p:p.z>8.0)
    for v in b.objects['LG-255__001'].data.vertices:v.co.z-=DROP
    for o in b.collections['block'].objects:
        if o.get('owner')=='LG-250-L__001' and 'seat' in o:
            o.location.z-=DROP;s=list(o['seat']);s[2]-=DROP;o['seat']=s
    kept={k:set(getattr(b,k)) for k in ('images','node_groups','materials','meshes')}
    with b.libraries.load(D+'/spar.blend') as (src,dst):dst.objects=['LG-120-L__001']
    new=dst.objects[0];old=b.objects['LG-120-L__001'];mesh=new.data;gone=old.data
    for i,m in enumerate(mesh.materials):
        if m.name not in ('K.Frame','K.Steel'):mesh.materials[i]=b.materials[m.name.split('.0')[0]]
    old.data=mesh;b.objects.remove(new,do_unlink=True)
    if not gone.users:b.meshes.remove(gone)
    mesh.name='LG-120-L'
    for k in ('materials','node_groups','images'):
        for x in set(getattr(b,k))-kept[k]:
            if not x.users:getattr(b,k).remove(x)
else:
    o=b.objects['LG-120-L__001']
    arm=lambda p:p.y>.24 and 7.95<p.z<8.5
    if max(v.co.z for v in o.data.vertices if arm(v.co))<8.40:print('already lowered');sys.exit(0)
    shift(o,arm)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_mainfile(compress=services);print('SAVED')
