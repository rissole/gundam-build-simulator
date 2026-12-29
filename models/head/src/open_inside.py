"""Two views of the head on its pilot, without the outer bowl and guards.
Run from the repository root with blender -b --factory-startup -P models/head/src/open_inside.py
"""
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, 'models/head/src')
from head import D, Matrix, bpy
from studio import Studio

folder = Path('models/head')
work = folder/'work'/'HD8'
work.mkdir(exist_ok=True, parents=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
with bpy.data.libraries.load('models/kit/kit.blend') as (src, dest):
    dest.materials = [k for k in src.materials if k.startswith('K.')]
finishes = {m.name:m for m in dest.materials}


def matrix(t):
    R, offset = t
    return Matrix.Translation(offset) @ Matrix(R).to_4x4()


def include(path, door=False):
    bpy.ops.import_scene.gltf(filepath=str(path.resolve()))
    objects = list(bpy.context.selected_objects)
    for o in objects:
        if o.type!='MESH':
            continue
        for slot in o.material_slots:
            n = slot.material.name.split('.')
            mat = finishes.get('.'.join(n[:2]))
            if mat:
                slot.material = mat
        page = o.get('page','').split('.')[0]
        pn = o.get('part_id','')
        if door:
            o.matrix_world = matrix(D.face.swing(0)) @ o.matrix_world
        elif page in ('bowl','face','guards','crest','stand'):
            bpy.data.objects.remove(o, do_unlink=True)
        elif page=='camera':
            other = o.copy()
            scene.collection.objects.link(other)
            other.location.x -= .6
        elif page=='latch' and pn=='HD-554':
            o.matrix_world = matrix(D.latch.JAW(0)) @ o.matrix_world


for run in D.RUN:
    if run in ('head_bowl','head_guards','head_stand','head_brow','head_rings','head_crest'):
        continue
    path = folder/'output'/(run+'.glb')
    if run in ('head_face','head_mask'):
        temporary = work/path.name
        try:
            temporary.write_bytes(subprocess.check_output(['git','show','swarm/HM2:'+str(path)]))
            include(temporary, True)
        finally:
            temporary.unlink(missing_ok=True)
    elif path.exists():
        include(path)
    else:
        print('Missing export',run,flush=True)

parts = [o for o in scene.objects if o.type=='MESH']
studio = Studio(scene, work, samples=12)
# A pale studio sweep like sheet A separates the dark mast and lower
# wiring from the space around them without changing any kit finish.
scene.view_settings.exposure = .85
for node in scene.world.node_tree.nodes:
    if node.type=='MIX_RGB':
        node.inputs[2].default_value = (.83,.855,.86,1)
for lamp,_,_ in studio.lamps:
    lamp.data.shape='DISK'

for name, eye in [('front',(0,1,0)),('quarter',(-.72,1,.36))]:
    studio.view(name,(800,780),eye,parts,padding=1.06)
studio.board(str(folder/'output'/'head_open.jpg'), [('front',0,0),('quarter',800,0)], (1600,780))
