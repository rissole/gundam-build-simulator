"""Films and shut pockets in the saved runs, read only: blender -b --factory-startup --python models/chest/src/films.py -- [RUN ...]     (no name: every models/chest/*.blend)
The same search as in chest.py's check, with every find over 4 mm2 printed; the check refuses more than FILM."""
import glob, os, sys, time
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chest import *
ask = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sorted(os.path.basename(p)[:-6] for p in glob.glob(ROOT+'/models/chest/*.blend'))
for run in ask:
    r = Run(run) if run in D.RUN else None; spent = 0
    with bpy.data.libraries.load(f'{ROOT}/models/chest/{run}.blend') as (src, dst): dst.collections = ['types']
    parts = list(dst.collections[0].objects)
    for o in parts:
        pn = o.name.split('.')[0]; t0 = time.time(); film, q = films(o.data, tree(o.data)); shut = shells(o.data)[1]; spent += time.time()-t0; was = shells(r.parts[pn].solid)[1] if r and pn in r.parts else []
        if film > 4e-6 or len(shut) > len(was): print('FILM' if film > FILM or len(shut) > len(was) else 'small', run, pn, f'{1e6*film:.0f} mm2 at', q and [round(1000*v) for v in q+o.location], f'shut pockets {len(shut)}, design {len(was)}')
    print('SCAN', run, len(parts), 'parts,', round(spent, 1), 's')
