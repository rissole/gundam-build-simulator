"""Acceptance of coil.glb: one coil, one lead, the earth cap. Run in Blender from the repository root, as accept_door.py.
The design is coil_checks.py; y there runs from the coil's own middle, 100 mm ahead of the core's origin."""
import math
import sys

import numpy as np

sys.dont_write_bytecode = True
sys.path[:0] = ['models/power-core/src', 'design/torso/core']
import accept as A
import coil_checks as C

parts = A.load('models/power-core/output/coil.glb')
FIN = {**A.FINISH, 'copper': 'Copper', 'off-white': 'Ivory', 'dark board': 'Gap'}
turns = [p for p in parts if p.pid in ('PC-307', 'PC-309')]; rest = [p for p in parts if p not in turns]
want = {}
for P, k in ((C.coil(), 1), (C.lead(), 1), (C.cap(), 1)):
    for p in P: want[p['part']] = want.get(p['part'], 0)+k
del want['PC-F8016']
got = {}
for p in parts:
    if p.x.get('instance_id') == p.name: got[p.pid] = got.get(p.pid, 0)+1
A.table(rest, {i: n for i, n in want.items() if i not in ('PC-307', 'PC-309')}, FIN)
A.ok(sum(got.values()) == 31 and len(got) == 22, '%d pieces of %d numbers' % (sum(got.values()), len(got)))
A.ok(len(turns) == 24 and {tuple(sorted(p.material)) for p in turns} == {('K.Copper', 'K.Rubber')}, '24 turns, each copper with its dark tape')
A.solids(parts)
own = {p.mesh: p for p in parts}; tris = sum(len(p.f) for p in own.values()); per = sum(len(p.f) for p in turns)
first = {}
for p in rest: first.setdefault(p.pid, len(p.f))
A.ok(per+sum(first.values()) <= 32000, '%d triangles, %d of them the 24 turns' % (per+sum(first.values()), per))
bad = []
for p in parts:
    k, n = int(p.name.split('__')[1][:3]), int(p.pid[3:]); t = int(p.name[-2:]) if '.turn_' in p.name else 1
    g = {307: 'PC-130 inner_turn_%02d' % t, 309: 'PC-130 outer_turn_%02d' % t}.get(n) or (('PC-321 lock_3' if k == 3 else 'PC-131 lock_%d' % k) if n in (319, 320) else ('PC-321' if k == 3 else 'PC-131') if n == 318 else 'PC-130' if n <= 314 else 'PC-131' if n <= 317 else 'PC-321')
    m = g.split(' ')[1] if ' ' in g else ''
    if (p.x['merge_group'], p.x.get('motion_group') or '') != (g, m): bad.append((p.name, p.x['merge_group'], p.x.get('motion_group')))
A.ok(not bad, 'merge and motion groups are the brief\'s %s' % (bad[:4] or ''))

line = np.array([1, 0, 1])/math.sqrt(2); off = {}
for p in rest:
    if p.pid in ('PC-318', 'PC-319', 'PC-320'):
        y = (.135, .385, .065)[int(p.name[-3:])-1]; d = p.T-np.array([0, y, 0]); off[p.name] = np.linalg.norm(d-line*d.dot(line))
A.ok(max(off.values()) < 1e-5, 'pins, rods and knobs have their origins on their plug\'s line')
first_y = {(p.pid, int(p.name[-2:]) if '.turn_' in p.name else 1): p.points()[:, 1].mean() for p in turns}
y = lambda i: [first_y[i, k] for k in range(1, 13)]
A.ok(all(a < b for a, b in zip(y('PC-307'), y('PC-307')[1:])) and all(a > b for a, b in zip(y('PC-309'), y('PC-309')[1:])), 'the inner turns run forwards, the outer ones back')

print('-- shape against coil_checks, mm deep')
KNOWN = {'PC-304': {'hole': (20, 'the snap ring\'s gap')}, 'PC-306': {'extra': (3, 'countersink, not a counterbore')}, 'PC-310': {'extra': (4.1, 'blind hole ends at y -44')},
         'PC-312': {'extra': (4, 'closer round the long tail, 0.3 clear')}, 'PC-316': {'extra': (3.1, 'cam ramps')}, 'PC-321': {'extra': (3.1, 'cam ramps')},
         'PC-318': {'hole': (2.1, 'the pin\'s 2 wide cuts')}, 'PC-320': {'hole': (3, 'knurl, rounded grip')}, 'PC-322': {'hole': (3.1, 'corners rounded 3'), 'extra': (1.1, 'the bend is slices in the test')}}
rnd = np.random.default_rng(3); groups = {}
for P in (C.coil(), C.lead(), C.cap()):
    for q in P: groups.setdefault(q['part'], []).append(q)
del groups['PC-F8016']
for i, qs in sorted(groups.items()):
    mine = [p for p in parts if p.pid == i]
    pts = np.vstack([p.points() for p in mine]); q = []
    for p in mine[:14]:
        v = p.points(); lo, hi = v.min(0)-.0015, v.max(0)+.0015; q.append(rnd.uniform(lo, hi, (9000 if len(mine) < 4 else 1500, 3)))
    holds = lambda x, y, z: any(C.inside(s, (1000*x, 1000*y-100, 1000*z), 0) for s in qs)
    r = A.shape(mine, holds, np.vstack(q))
    A.judge(i, r, KNOWN.get(i))
A.ok(not [b for b in A.bad if b.startswith('shape')], '%d numbers have the design\'s shape, both ways' % len(groups))

S = [(p, p.solid()) for p in parts]
import manifold3d as mf
def shared(S, note):
    hits = {}
    for a, (p, m) in enumerate(S):
        for q, o in S[a+1:]:
            v = A.overlap(m, o)
            if v: k = (p.pid, q.pid); hits[k] = max(hits.get(k, 0), round(v, 2))
    A.ok(not hits, note+' %s' % (hits or ''))
shared(S, 'no two pieces share metal, plugged in and locked')
# unlocked: knob and rod turned a quarter about their line and 3 mm down it
def turned(p, deg, up):
    y = (.135, .385, .065)[int(p.name[-3:])-1]; k = line; c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg)); X = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
    R = np.eye(3)*c+s*X+(1-c)*np.outer(k, k); o = np.array([0, y, 0]); return p.solid(turn=R, shift=o-R@o+k*up/1000)
clear = {}
for way in (90, -90):
    hits = {}
    for f in (0, .25, .5, .75, 1):
        for p in rest:
            if p.pid not in ('PC-319', 'PC-320'): continue
            m = turned(p, way*f, -3*f)
            for q, o in S:
                if q.pid in ('PC-319', 'PC-320'): continue
                v = A.overlap(m, o)
                if v: hits.setdefault((p.pid, q.pid), []).append((f, round(v, 1)))
    clear[way] = hits
    print('    unlocking %+d deg about the line outwards: %s' % (way, hits or 'free'))
A.ok(not clear[-90] and clear[90], 'a lock opens by -90 degrees about the line outwards (clockwise, seen by the player) and 3 mm in; +90 cuts the ramps')
# four coils and leads in line, 320 apart; the lead of one plugs into the next ahead
mv = lambda p, d: p.solid(shift=np.array([0, d, 0]))
hits = {}
lead = [p for p in rest if p.pid in ('PC-315', 'PC-316', 'PC-317') or p.pid in ('PC-318', 'PC-319', 'PC-320') and not p.name.endswith('3')]
coil = [p for p in parts if int(p.pid[3:]) <= 314]
for p in lead:
    for q in coil+lead:
        v = A.overlap(mv(p, -.320), q.solid())
        if v: hits[p.pid, q.pid] = round(v, 1)
A.ok(not hits, 'the next coil\'s lead plugs into this coil\'s rear socket, clear of its lead %s' % (hits or ''))
A.done()
