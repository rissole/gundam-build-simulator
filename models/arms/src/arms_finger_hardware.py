"""Give shared drawer hardware the finger's installed transforms and node names.
Run with blender -b --factory-startup -P models/arms/src/arms_finger_hardware.py
"""
import sys
from collections import Counter
sys.dont_write_bytecode = True
sys.path[:0] = ['models/arms/src', 'models/hardware/src']
from arms import *
import hardware

NAME = 'arms_finger_hardware'


def assemble():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    group = bpy.data.collections.new(NAME)
    bpy.context.scene.collection.children.link(group)
    with bpy.data.libraries.load('models/kit/kit.blend') as (_, kit):
        kit.materials = ['K.Steel', 'K.Chrome']
    meshes, counts = {}, Counter()
    for p in D.finger.SUB.pieces:
        pn = D.kit.short(p.pn)
        if pn == 'R-32':
            # Shared spring_ring starts on the lower face, axis +Z.
            seat = Vector((.060, .2657, p.placed[0].lo[2]+.022))
            axis = Vector((0, 1, 0))
            if pn not in meshes:
                meshes[pn] = hardware.ring(D, p, pn)
        elif pn in ('H-10030', 'H-08050', 'H-10040'):
            spec = hardware.measure(D, p)
            seat, axis = spec['at'], -spec['way']
            if pn not in meshes:
                meshes[pn] = hardware.make(dict(spec, at=Vector((0, 0, 0)), way=Vector((0, 0, -1))), pn)
        else:
            continue
        m = meshes[pn]
        if not counts[pn]:
            assert is_closed(m) and volume(m) > 0 and not folded(m), pn
            m.name = pn
            m.materials.append(bpy.data.materials[D.finish(p)[1]])
        for q in p.placed:
            counts[pn] += 1
            obj = bpy.data.objects.new(f'{pn}__{counts[pn]:03}', m)
            group.objects.link(obj)
            obj.location = q.put(seat)
            obj.rotation_mode = 'QUATERNION'
            obj.rotation_quaternion = Vector(q.turn(axis)).to_track_quat('Z', 'Y')
            obj['instance_id'], obj['part_id'] = obj.name, pn
            obj['finish'], obj['page'] = D.finish(p)[0], 'finger.'+p.page
            if counts[pn] == 1:
                skin(obj, fine=True, chips=False)
    bpy.context.view_layer.update()
    return group


if __name__ == '__main__':
    group = assemble()
    path = os.path.abspath('models/arms/'+NAME+'.blend')
    glb = os.path.abspath('models/arms/output/'+NAME+'.glb')
    save(path)
    bpy.ops.export_scene.gltf(filepath=glb, export_format='GLB', export_extras=True,
                              export_image_format='NONE', export_texcoords=False)
    want = {'H-10030': 6, 'H-08050': 16, 'H-10040': 12, 'R-32': 3}
    # Shared full meshes set the cost ceiling, including the plier holes.
    limits = {}
    for family in ('chest', 'arms'):
        data, _ = accept.read('models/hardware/output/'+family+'.glb')
        for node in data['nodes']:
            if node['name'] in want:
                limits[node['name']] = sum(data['accessors'][f['indices']]['count']//3
                                           for f in data['meshes'][node['mesh']]['primitives'])
    bad = accept.judge(*accept.read(glb), want, limits, 160)
    assert not bad, bad
    print('PASS', NAME, limits)
