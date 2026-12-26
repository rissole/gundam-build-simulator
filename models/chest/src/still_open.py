"""Which of the chest's part numbers have no finished mesh yet, by family, read from the exported models and the design.

    python3 models/chest/src/still_open.py            one line a family, then the numbers
    python3 models/chest/src/still_open.py FAMILY     each open number of one family: name, how many, size, finish
"""
import glob, json, os, re, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import design as D

MIRROR = 'Mirrored lefts'


def meshes(path):
    """Names of a GLB's meshes and nodes that carry one."""
    with open(path, 'rb') as f:
        f.read(12); n, _ = struct.unpack('<II', f.read(8)); g = json.loads(f.read(n))
    return {(o.get('extras') or {}).get('part_id') or o['name'] for o in g['nodes'] if 'mesh' in o}


def made():
    """Part number to the files that hold it: the chest's own runs, then the shared hardware."""
    out = {}
    for path in sorted(glob.glob(os.path.join(D.ROOT, 'models/chest/output/*.glb')))+[os.path.join(D.ROOT, 'models/hardware/output/chest.glb')]:
        for pn in meshes(path): out.setdefault(re.sub(r'__home$', '', pn), []).append(os.path.basename(path))
    return out


def still_open():
    """Family to its rows without a mesh. A left whose right is modelled waits for nothing: the game mirrors it."""
    have = made(); out = {}
    for pn, r in D.rows().items():
        r['mirror'] = pn.endswith('-L') and (pn in D.TWIN or D.both(pn) != pn)
        if pn in have or r['mirror'] and any(k in have for k in (D.both(pn), pn[:-2]+'-R')): continue
        if D.both(pn) != pn and D.both(pn) in have: continue
        out.setdefault(r['run'], []).append(r)
    return out


if __name__ == '__main__':
    todo = still_open()
    if sys.argv[1:]:
        for r in todo[sys.argv[1]]: print(r['part_id'], r['name'], '|', r['qty'], r['size_mm'], r['finish'], r['carry'], '|', r['made_of'][:60])
    else:
        print(sum(map(len, todo.values())), 'of', len(D.rows()), 'numbers have no mesh')
        for k, v in sorted(todo.items(), key=lambda t: -len(t[1])): print(f'{k} {len(v)}:', ' '.join(r['part_id'].removeprefix('CH-') for r in v))
