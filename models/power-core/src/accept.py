"""What the acceptance checks of the power core share: read an exported GLB back as solids, without Blender's importer.

  sys.path.insert(0, 'models/power-core/src'); import accept as A        (inside Blender: it needs numpy and mathutils)
  parts = A.load('models/power-core/output/01-door.glb')   # one Part per object; children are folded into their instance
  A.table(parts, 'PC-150')                                 # counts, names, finishes and groups against the CSV
  A.solids(parts)                                          # closed, wound outwards, triangles and wear per number
  A.shape(parts, holds, points)                            # two ways: is the metal where the design says, and only there?
  A.overlap(a, b)                                          # mm3 two placed solids share

manifold3d is not kept in git. Once: python3 -m pip install --target models/power-core/work/01-door/lib --no-deps \
    --only-binary=:all: --python-version 3.13 manifold3d==4.0.0
Points are Blender's: metres, Z up. The mesh is read from the file the game gets, not from the generator.
"""
import csv
import json
import os
import re
import struct
import sys

import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../..'))
for lib in ('01-door', '06-shell', 'coil'):
    p = os.path.join(ROOT, 'models/power-core/work', lib, 'lib')
    if os.path.isdir(p):
        sys.path.insert(0, p)
        break
import manifold3d as mf
from mathutils import Vector
from mathutils.bvhtree import BVHTree

FLIP = np.array([[1., 0, 0], [0, 0, -1], [0, 1, 0]])       # glTF's Y-up to Blender's Z-up
bad = []


def ok(good, text):
    print(('ok  ' if good else 'NO  ')+text)
    if not good:
        bad.append(text)
    return good


class Part:
    """One object in place. v, f: welded mesh in its own frame (metres); R, T: where it stands."""
    def __init__(self, name, extras, mesh, v, f, colour, R, T, material):
        self.name, self.x, self.mesh, self.v, self.f = name, extras, mesh, v, f
        self.colour, self.R, self.T, self.material = colour, R, T, material
        self.pid = extras.get('part_id')

    def points(self):
        return self.v@self.R.T+self.T

    def solid(self, turn=None, shift=None, stretch=None):
        """In millimetres, moved by turn (3x3 about the world's origin) and then shift (metres)."""
        p = self.v if stretch is None else self.v@stretch.T
        p = p@self.R.T+self.T
        if turn is not None:
            p = p@turn.T
        if shift is not None:
            p = p+shift
        m = mf.Manifold(mf.Mesh64(np.ascontiguousarray(p*1000, dtype=np.float64), np.ascontiguousarray(self.f, dtype=np.uint64)))
        assert m.status() == mf.Error.NoError, (self.name, m.status())
        return m


def load(path):
    raw = open(os.path.join(ROOT, path), 'rb').read()
    n = struct.unpack('<I', raw[12:16])[0]
    j = json.loads(raw[20:20+n])
    blob = raw[28+n:]
    kinds = {5121: 'u1', 5123: '<u2', 5125: '<u4', 5126: '<f4'}

    def get(i):
        a = j['accessors'][i]
        b = j['bufferViews'][a['bufferView']]
        w = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}[a['type']]
        t = np.dtype(kinds[a['componentType']])
        at = b.get('byteOffset', 0)+a.get('byteOffset', 0)
        step = b.get('byteStride') or w*t.itemsize
        out = np.ndarray((a['count'], w), t, blob, at, (step, t.itemsize)).astype(np.float64)
        return out/{'u1': 255, '<u2': 65535}[kinds[a['componentType']]] if a.get('normalized') else out
    meshes = {}
    for i, m in enumerate(j['meshes']):
        V, F, C, at = [], [], [], 0
        for p in m['primitives']:
            v = get(p['attributes']['POSITION'])
            V.append(v)
            F.append(get(p['indices']).astype(np.int64).reshape(-1, 3)+at)
            C.append(get(p['attributes']['COLOR_0'])[:, :3])
            at += len(v)
        v, f, c = np.vstack(V)@FLIP.T, np.vstack(F), np.vstack(C)
        _, first, back = np.unique(np.round(v, 7), axis=0, return_index=True, return_inverse=True)
        f2 = back.reshape(-1)[f]
        keep = (f2[:, 0] != f2[:, 1]) & (f2[:, 1] != f2[:, 2]) & (f2[:, 0] != f2[:, 2])
        meshes[i] = (v[first], f2[keep], c[f][keep], [j['materials'][p['material']]['name'] for p in m['primitives']])
    parts = []

    def walk(i, R, T, inherited):
        o = j['nodes'][i]
        x, y, z, w = o.get('rotation', (0, 0, 0, 1))
        r = np.array([[1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)], [2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)],
                      [2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)]])@np.diag(o.get('scale', (1, 1, 1)))
        T = R@np.array(o.get('translation', (0, 0, 0)))+T
        R = R@r
        extras = {**inherited, **o.get('extras', {})}
        if 'mesh' in o:
            v, f, c, mat = meshes[o['mesh']]
            parts.append(Part(o['name'], extras, o['mesh'], v, f, c, FLIP@R@FLIP.T, FLIP@T, mat))
        for k in o.get('children', ()):
            walk(k, R, T, extras)
    for i in j['scenes'][0]['nodes']:
        walk(i, np.eye(3), np.zeros(3), {})
    return parts


def rows():
    with open(os.path.join(ROOT, 'design/torso/core/core-components.csv')) as f:
        found = {r['part_id']: r for r in csv.DictReader(f)}
    return {**found, 'PC-H16-CAPTIVE': found['PC-H16']}  # the dock bolt's model keeps its working name


def keys(text):
    """The merge groups a CSV cell stands for: 'PC-100+PC-110_1..2' is three, 'PC-131 lock_1..2 or PC-321 lock_3' too."""
    out = set()
    for k in re.split(r'\+| or ', text):
        m = re.fullmatch(r'(.*?)(\d+)\.\.(\d+)', k)
        out |= {m[1]+str(i).zfill(len(m[2])) for i in range(int(m[2]), int(m[3])+1)} if m else {k}
    return out


FINISH = {'gunmetal': 'Frame', 'dark steel': 'Frame', 'bright steel': 'Chrome', 'ochre': 'Ochre', 'black rubber': 'Rubber',
          'dark amber glass': 'CoreGlass', 'bronze': 'Bronze'}


def table(parts, want=None, finish=FINISH):
    """want: {part_id: count}, else the CSV's own quantities for the numbers present."""
    t, got = rows(), {}
    for p in parts:
        if p.x.get('instance_id') == p.name:
            got[p.pid] = got.get(p.pid, 0)+1
    want = want or {i: int(t[i]['qty']) for i in got}
    ok(got == want, '%d pieces of %d numbers, counts as asked %s' % (sum(got.values()), len(got),
       {i: (got.get(i), want.get(i)) for i in {*got, *want} if got.get(i) != want.get(i)} or ''))
    off = [p.name for p in parts if p.x['part_name'] != t[p.pid]['name'] or p.x['finish'] != t[p.pid]['finish']]
    ok(not off, 'names and finishes are the CSV\'s %s' % (off[:5] or ''))
    off = sorted({(p.pid, t[p.pid]['finish'], *p.material) for p in parts if ['K.'+finish.get(t[p.pid]['finish'], '?')] != p.material})
    ok(not off, 'materials follow the finish %s' % (off or ''))
    held = {}
    for p in parts:
        held.setdefault(p.pid, set()).add(p.x['merge_group'])
    off = {i: sorted(g ^ keys(t[i]['merge_group'])) for i, g in held.items() if g != keys(t[i]['merge_group'])}
    ok(not off, 'merge groups are the CSV\'s %s' % (off or ''))
    off = [p.name for p in parts if p.x['armor'] is not False or p.x['provisional'] is not False]
    ok(not off, 'armor and provisional are false %s' % (off[:5] or ''))


def solids(parts, budget=None, count=None, narrow=None):
    """count: {part_id: how many times it counts in the budget} where that isn't once. narrow: {part_id: why} for pieces that are mostly edge."""
    seen, total, worst, thin = set(), 0, [], []
    for p in parts:
        if p.mesh in seen:
            continue
        seen.add(p.mesh)
        edges = np.sort(np.vstack([p.f[:, [0, 1]], p.f[:, [1, 2]], p.f[:, [2, 0]]]), axis=1)
        _, uses = np.unique(edges, axis=0, return_counts=True)
        a, b, c = (p.v[p.f[:, k]] for k in range(3))
        volume = float(np.einsum('ij,ij->i', a, np.cross(b, c)).sum()/6)
        if (uses != 2).any() or volume <= 0:
            worst.append((p.name, int((uses != 2).sum()), volume))
        area = np.linalg.norm(np.cross(b-a, c-a), axis=1)/2
        worn = area[p.colour[:, :, 0].max(1) > .5].sum()/area.sum()
        if worn > .25 and p.material not in (['K.Chrome'], ['K.Copper']) and p.pid not in (narrow or ()):       # bare bright steel and copper have no paint to lose: their wear gain is 0
            thin.append((p.pid, round(worn, 2)))
        total += len(p.f)*(count or {}).get(p.pid, 1)
    ok(not worst, '%d meshes, all closed and wound outwards %s' % (len(seen), worst or ''))
    ok(not thin, 'no piece is worn over more than a quarter of its face %s' % (thin or ''))
    if budget:
        ok(total <= budget, '%d triangles of %d' % (total, budget))
    shared = {}
    for p in parts:
        shared.setdefault(p.pid, set()).add(p.mesh)
    print('    numbers with more than one mesh: %s' % ({i: len(m) for i, m in shared.items() if len(m) > 1} or 'none'))


RAY = Vector((.2061, .4193, .8841)).normalized()


def inside(tree, q):
    n = tree.ray_cast(Vector(q), RAY)[1]
    return n is not None and n.dot(RAY) > 0


def shape(group, holds, points, slack=.0005):
    """group: the placed parts that together should fill holds(x, y, z). Returns the deepest hole and the deepest extra, mm.
    Points within slack of the design's own surface don't count."""
    trees = [BVHTree.FromPolygons(p.points().tolist(), p.f.tolist(), all_triangles=True) for p in group]
    near = [np.array(v)*slack for v in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))]
    worst = {'hole': (0, None), 'extra': (0, None)}
    for q in points:
        want = bool(holds(*q))
        if want == any(inside(t, q) for t in trees) or any(bool(holds(*(q+v))) != want for v in near):
            continue
        depth = 1000*min(t.find_nearest(Vector(q))[3] for t in trees)
        kind = 'hole' if want else 'extra'
        if depth > worst[kind][0]:
            worst[kind] = (round(depth, 2), (q*1000).round(1).tolist())
    return worst


def judge(name, r, known=None, edge=1.7):
    """known: {'hole' or 'extra': (mm, why)} where the design's test is simpler than the brief. edge: a broken edge's depth."""
    known = known or {}
    off = {k: v for k, v in r.items() if v[0] > (known[k][0] if k in known else edge if k == 'hole' else .6)}
    if off:
        ok(False, 'shape of %s %s' % (name, off))
    return not off


def sizes(parts, want, slack=.6):
    """want: {number: (r from, r to, y from, y to)}, mm, None where the brief gives none. Over all pieces of the number."""
    off = {}
    for i, limits in want.items():
        v = 1000*np.vstack([p.points() for p in parts if p.pid == 'PC-%s' % i])
        r = np.hypot(v[:, 0], v[:, 2])
        got = (r.min(), r.max(), v[:, 1].min(), v[:, 1].max())
        if any(w is not None and abs(g-w) > slack for g, w in zip(got, limits)):
            off[i] = ([round(float(g), 1) for g in got], limits)
    ok(not off, '%d numbers measured against the briefs, radius and length within %.1f mm %s' % (len(want), slack, off or ''))


def turned(parts, number, places, steps, slack=.3):
    """For small round pieces. places: one (middle, axis) a piece, mm; steps: (from, to, r inside or None, r outside) along that axis."""
    mine, off = [p for p in parts if p.pid == number], []
    for at, u in places:
        at, u = np.array(at, float), np.array(u, float)/np.linalg.norm(u)
        near = [p for p in mine if np.linalg.norm(500*(p.points().min(0)+p.points().max(0))-at) < 3]
        if len(near) != 1:
            off.append((at.round(1).tolist(), '%d pieces there' % len(near)))
            continue
        q = 1000*near[0].points()-at
        t = q@u
        r = np.linalg.norm(q-np.outer(t, u), axis=1)
        got = [(t.min(), min(s[0] for s in steps)), (t.max(), max(s[1] for s in steps))]
        for lo, hi, small, big in steps:
            here = r[(t > lo+.4) & (t < hi-.4)]
            got += [(here.max(), big)]+([(here.min(), small)] if small else [])
        if any(abs(g-w) > slack for g, w in got):
            off.append((near[0].name, [(round(float(g), 2), w) for g, w in got]))
    ok(not off and len(mine) == len(places), '%s: %d pieces in place, length and radii within %.1f mm %s' % (number, len(places), slack, off[:3] or ''))


def copies(parts, key, count, belongs):
    """Pieces the player fits a copy at a time carry that copy's own key, KEY_1 on: belongs(k, middle in metres) says whether a piece is at copy k."""
    got = {}
    for p in parts:
        g = p.x['merge_group']
        if g.startswith(key+'_') or g == key:
            got.setdefault(g, []).append(p)
    want = {'%s_%d' % (key, k): k for k in range(1, count+1)}
    off = [p.name for g, ps in got.items() if g in want for p in ps if not belongs(want[g], (p.points().min(0)+p.points().max(0))/2)]
    ok(got.keys() == want.keys() and not off, '%s: %d copies, each with its own key %s %s' % (key, count, {g: len(v) for g, v in sorted(got.items())}, off[:5] or ''))


def overlap(a, b):
    p, q = a.bounding_box(), b.bounding_box()
    if any(min(p[i+3], q[i+3])-max(p[i], q[i]) < 1e-4 for i in range(3)):
        return 0.
    hit = a ^ b
    v = hit.volume()
    return v if v > max(1e-3, hit.surface_area()*1e-4) else 0.


def done():
    print('PASS' if not bad else 'FAIL %d' % len(bad))
    sys.exit(bool(bad))
