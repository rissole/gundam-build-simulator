"""The chest's flat and straight parts, made from the design by plain.py, a group at a time, and checked, saved, exported and drawn like a run.

    blender --background --factory-startup --python models/chest/src/plain_flat.py -- GROUP          models/chest/chest_flat_GROUP.blend, output/chest_flat_GROUP.glb and .jpg
    blender --background --factory-startup --python models/chest/src/plain_flat.py -- only 101 102   those alone, nothing saved: models/chest/work/chest_flat_try/only.png
"""
import sys
sys.path.insert(0, 'models/chest/src')
from plain import *

BEAM = How(truss=True, most=.018, bay=1.25)
PLATE = How(bay=1.35, most=.012)
BAR = How(bay=4.5, most=.009, margin=.17)
PANEL = How(bay=1.7, most=.005, clip=.2, margin=.09, deep=.24)
BLOCK = How(bay=1.6, most=.008)
RAIL = How(bay=9, most=.006, seats=False, margin=.2)                # what slides stays smooth where it slides
WAFFLE = How(bay=1, rows=4, deep=.3, clip=.1, margin=.06, draft=.8)
GROOVE = How(bay=14, deep=.28, margin=.2, draft=.8)
MILL = How(bay=5, split=3, few=.3, share=.12, round=True, corner=.12, most=.008, margin=.16)                # one long field between two bolts, on the faces with most room
SHEET = MILL.but(bay=2.4, most=.004, deep=.3, corner=.14, margin=.14)
LONG = MILL.but(bay=5, split=4, corner=0, share=.2, most=.010)
GROUP = {
    'beams': (BEAM, '101 102 104 203'),                     # 212 and 227, still in its GLB, are made again in chest_plates_02: run this group once more when that one is accepted
    'lift': (MILL, '103 114 119 124 126'),
}
# All other flat parts are Astra's: chest_plates_01 to 19 in design/torso/chest/parts/model_runs.py, brief model-briefs/30-flat.md.


if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--')+1:]; ids = [full(k) for k in a[1:]] if a[0] == 'only' else [full(k) for k in GROUP[a[0]][1].split()]; how = {full(k): h for h, v in GROUP.values() for k in v.split()}
    r = Run('chest_flat_'+('try' if a[0] == 'only' else a[0]), ids); weak = {}
    for pn in ids:
        try: says = shape(r, r[pn], how.get(pn, How()))
        except Exception as e:
            import traceback; traceback.print_exc(); r.swap(r[pn], r.parts[pn].solid.copy()); says = [f'{pn}: broke: {type(e).__name__}: {e}']
        if says: weak[pn] = says
    for pn, says in weak.items(): print('WEAK', *(t[:230] for t in says[:4]), sep=' | ')
    r.finish(budgets=r.most)
