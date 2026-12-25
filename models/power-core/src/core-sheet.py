"""The whole core from its nine models, for the eye: output/power-core.png. Plain screws are not modelled, so their holes show.

  /opt/homebrew/bin/blender --background --factory-startup --python-exit-code 1 --python models/power-core/src/core-sheet.py
"""
import os
import sys

import bpy
from mathutils import Vector

sys.dont_write_bytecode = True
sys.path.insert(0, 'models/power-core/src')
from studio import Studio

bpy.ops.wm.read_factory_settings(use_empty=True)
scene, parts = bpy.context.scene, []
for file, name in (('06-shell', '06-shell'), ('06b-nose-catches', '06b-nose-catches'), ('heart', 'heart'), ('heart-works', 'heart-works'), ('coil', 'coil'), ('07-ring', '07-ring'), ('01-door', '01-door'), ('03-latch', '03-latch')):
    with bpy.data.libraries.load('models/power-core/%s.blend' % file) as (_, there):
        there.collections = [name]
    c = there.collections[0]
    scene.collection.children.link(c)
    for o in c.objects:
        o['from'] = name
        parts.append(o)
bpy.context.view_layer.update()
for o in [o for o in parts if o['from'] == 'coil']:        # four coils and leads; the cap on the last
    n, cap = int(o['part_id'][3:]), o['part_id'] in ('PC-321', 'PC-322') or o['part_id'] in ('PC-318', 'PC-319', 'PC-320') and '__003' in o.name
    if o.parent:
        continue
    for k in range(1, 4):
        if cap:
            continue
        for q in (o, *o.children):
            twin = q.copy()
            twin.parent = None
            twin.matrix_world = q.matrix_world.copy()
            twin.location = q.matrix_world.translation+Vector((0, -.32*k, 0))
            scene.collection.objects.link(twin)
            parts.append(twin)
    if cap:
        o.location.y -= .96
s = Studio(scene, 'models/power-core/work/power-core')
seen = lambda f: [o for o in parts if not o.hide_render and f(o)]
s.view('shut', (800, 620), (1, -1.25, .5), parts)
s.view('nose', (800, 620), (.8, 1.2, .35), parts)
for o in parts:                                            # near panel, lid, nose cover and what they carry
    p = o.matrix_world.translation
    o.hide_render = o['from'] in ('06-shell', '06b-nose-catches') and (o['merge_group'].startswith(('PC-112', 'PC-115', 'PC-110_1'))) or o['merge_group'].startswith('PC-160')
s.view('open', (1000, 640), (1, -.9, .62), seen(lambda o: True))
for o in parts:
    if o['from'] not in ('06-shell', '06b-nose-catches'):
        o.hide_render = True
s.view('cradles', (600, 640), (.7, -.5, .9), parts, target=(.02, -.38, -.30), scale=.62)
s.board('models/power-core/output/power-core.png', [('shut', 0, 0), ('nose', 800, 0), ('open', 0, 620), ('cradles', 1000, 620)], (1600, 1260))
