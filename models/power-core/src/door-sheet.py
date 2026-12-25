"""Door and latch together, for the eye: output/pressure-door.png. Nothing is saved.

  /opt/homebrew/bin/blender --background models/power-core/01-door.blend --python-exit-code 1 --python models/power-core/src/door-sheet.py
"""
import sys
from math import cos, radians, sin

import bpy
from mathutils import Matrix, Vector

sys.dont_write_bytecode = True
sys.path.insert(0, 'models/power-core/src')
from studio import Studio

with bpy.data.libraries.load('models/power-core/03-latch.blend') as (_, there):
    there.collections = ['03-latch']
bpy.context.scene.collection.children.link(there.collections[0])
parts = [*bpy.data.collections['01-door'].objects, *there.collections[0].objects]
s = Studio(bpy.context.scene, 'models/power-core/work/pressure-door')
s.view('shut', (900, 800), (.55, -1, .42), parts, scale=1.02, target=(0, -1.15, 0))
s.view('springs', (700, 800), (.4, -1, .7), parts, target=(.20, -1.12, .13), scale=.40)
s.view('front', (800, 700), (.3, 1, .2), parts)
axis = Matrix.Translation((0, -1.06, 0))
for o in parts:                                            # lever up: bolts 50 mm in, springs 106 long
    group = o['motion_group']
    if group == 'lever':
        o.matrix_world = axis@Matrix.Rotation(radians(-112.5), 4, 'Y')@axis.inverted()@o.matrix_world
    elif group.startswith('latch_spring'):
        o.scale.x = 106/56
    elif group.startswith('latch'):
        a = radians(22.5+45*(int(o.name[-3:])-1))
        o.location -= Vector((cos(a), 0, sin(a)))*.05
s.view('open', (800, 700), (0, -1, 0), parts)
s.board('models/power-core/output/pressure-door.png', [('shut', 0, 0), ('springs', 900, 0), ('open', 0, 800), ('front', 800, 800)], (1600, 1500))
