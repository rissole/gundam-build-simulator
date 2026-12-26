"""Parts of a saved run enlarged, from four sides: python3 models/chest/src/run.py RUN look 423 427 (without numbers: all). The .blend is only read."""
import os, sys
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chest import *
from studio import Studio
run, *pick = sys.argv[sys.argv.index('--')+1:]; work = os.path.join(ROOT, D.FOLDER, 'work', run); bpy.ops.wm.open_mainfile(filepath=os.path.join(ROOT, D.FOLDER, run+'.blend'))
scene = bpy.context.scene; s = Studio(scene, work, samples=16); types = bpy.data.collections['types']; types.hide_render = False; tiles = []; pick = [full(k) for k in pick]
for o in scene.objects:
    if o.type == 'MESH': o.hide_render = True
names = [o.name for o in types.objects if not pick or o.name in pick]; w, h = (520, 400) if len(names) < 5 else (400, 300)
for i, n in enumerate(names):
    o = types.objects[n]; o.hide_render = False; scene.view_settings.exposure = LIGHT.get(o.data.materials[0].name, .55)
    for j, eye in enumerate(((.75, 1, .7), (-.75, -1, -.55), (-.9, .5, .8), (.6, -.6, -1))): s.view(f'look-{n}-{j}', (w, h), eye, [o], padding=1.08); tiles.append((f'look-{n}-{j}', j*w, i*(h+4)))
    o.hide_render = True
s.board(os.path.join(work, 'look.jpg'), tiles, (4*w, len(names)*(h+4))); print('LOOK', ' '.join(names))
