"""Every copy in the saved runs against the design, read only: blender -b --factory-startup --python models/chest/src/placed.py -- [RUN ...]     (no name: every models/chest/*.blend)
Two things for each: no metal of the finished part stands in a hole the design gives this copy, and the design's own part, laid as the file lays it, is this copy hole for hole.
It reads the places from the files and asks nothing of `places` in chest.py, which put them there."""
import collections, glob, os, sys, time
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chest import *
import chest
ask = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sorted(os.path.basename(p)[:-6] for p in glob.glob(ROOT+'/models/chest/*.blend')); all_ = 0
for run in ask:
    began = time.time(); found = copies = 0
    with bpy.data.libraries.load(f'{ROOT}/models/chest/{run}.blend') as (src, dst): dst.collections = ['types', run]
    types, whole = dst.collections; have = {o.name.split('.')[0]: o for o in whole.objects}; bpy.context.scene.collection.children.link(whole); bpy.context.view_layer.update()
    for o in types.objects:
        pn = o.name.split('.')[0]; p = Part.__new__(Part); p.placed = D.of(pn); p.sub, p.q = D.first(p.placed); p.piece = p.q.piece; p.at = np.array(o.location); n = collections.Counter()
        for _, q in p.placed:
            no = D.kit.short(q.key); n[no] += 1; c = have.pop(f'{no}__{n[no]:03d}', None); copies += 1
            if c is None: print('NO ', run, no, n[no], 'is not in the file'); found += 1; continue
            W = np.array(c.matrix_world); R, at = W[:3, :3], W[:3, 3]; mirror = c.data != o.data; shut = plugged(tree(c.data), q, R, at, False); same = p.alike(q, R@np.diag((-1., 1, 1)) if mirror else R, at)
            if shut or not same: found += 1; print('NO ', run, c.name, q.key, f'metal in {len(shut)} of {len(gaps(q))} holes: {shut[:3]}' if shut else 'holes open', '' if same else '; the design part laid so is not this copy')
    if have: print('NO ', run, 'not in the design:', *sorted(have)); found += len(have)
    all_ += found; print('COPIES', run, copies, 'copies,', found, 'wrong,', round(time.time()-began, 1), 's', flush=True)
print('ok' if not all_ else f'FAIL {all_}')
