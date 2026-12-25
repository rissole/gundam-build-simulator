"""Acceptance of 06-shell.glb and 06b-nose-catches.glb, apart, together and with four coils, the heart and the door in them.
Run in Blender from the repository root, as accept_door.py. The design is shell_checks.py (rig axes) and the two briefs' sizes."""
import math
import sys

import numpy as np

sys.dont_write_bytecode = True
sys.path[:0] = ['models/power-core/src', 'design/torso/core']
import accept as A
import shell_checks as S

G = lambda n: A.load('models/power-core/output/%s.glb' % n)
shell, nose = G('06-shell'), G('06b-nose-catches')
FIN = {**A.FINISH, 'off-white': 'Ivory', 'red': 'Red', 'copper': 'Copper', 'dark rubber': 'Rubber'}
SHELL = {201: 1, 202: 1, 203: 1, 204: 1, 205: 1, 206: 16, 215: 8, 216: 4, 222: 16, 217: 4, 218: 18, 219: 3, 220: 3, 221: 1, 225: 2, 226: 4, 227: 6, 223: 12, 231: 1, 232: 2}
NOSE = {207: 1, 208: 1, 209: 1, 210: 1, 211: 2, 212: 1, 213: 1, 214: 5, 271: 1, 272: 1, 228: 8, 233: 8, 234: 8, 235: 12}
for name, parts, want, budget in (('06-shell', shell, SHELL, 40000), ('06b-nose-catches', nose, NOSE, 25000)):
    print('--', name); A.table(parts, {'PC-%d' % i: n for i, n in want.items()}, FIN); A.solids(parts, budget)
split = {}
for p in shell+nose: split.setdefault(p.x['merge_group'], set()).add(p.x.get('motion_group') or '')
A.ok(all(len(v) == 1 for v in split.values()), 'merge groups hold one motion each: %s' % {k: (sum(p.x['merge_group'] == k for p in shell+nose), *v) for k, v in split.items()})
hooks = [p for p in nose if p.pid == 'PC-234']
side = lambda k, c: (c[0] > 0) == (k == 1)
SECTOR = {'PC-110_1': (-39.6, 46.8), 'PC-112': (46.8, 133.2), 'PC-112.hook_1': (46.8, 90), 'PC-112.hook_2': (90, 133.2), 'PC-110_2': (133.2, 219.6)}
def strays():
    for p in shell+nose:
        if p.x['merge_group'] in SECTOR:
            v = p.points(); c = (v.min(0)+v.max(0))/2; lo, hi = SECTOR[p.x['merge_group']]
            if not lo < (math.degrees(math.atan2(c[2], c[0]))+90) % 360-90 < hi: yield p.name, p.x['merge_group']
A.ok(not list(strays()), 'every piece of a side panel or the lid stands in its own sector %s' % (list(strays()) or ''))
A.copies(shell+nose, 'PC-110', 2, side); A.copies(nose, 'PC-112.hook', 2, side)
A.ok(all(p.x['motion_group'] == 'catch_'+p.x['merge_group'][-1] for p in hooks), 'the near four hooks move as catch_1, the far four as catch_2')
A.ok(all(abs(abs(p.T[0])-.2252) < 1e-5 and abs(p.T[2]-.3030) < 1e-5 for p in hooks), 'the eight hooks turn about their pins')

A.sizes(shell, {201: (410, 447, -1030, 570), 202: (410, 448, -1030, 570), 203: (390, 420, -1030, 570), 204: (300, 398, -1030, -1000), 205: (300, 398, 540, 570), 206: (352, 416, None, None),
                215: (270, 390, -960, 200), 216: (302, 397, -958, 198), 217: (292, None, -880, 120), 219: (378, 390, -810, 350), 220: (366, 390, -810, 350), 221: (None, 420, 100, 220),
                222: (284, None, -958, 198), 223: (366, 403, None, None), 225: (390, 420, -1030, 570), 226: (300, 398, -1030, 570), 227: (362, 398, -593, 133), 231: (390, 420, -1030, 570), 232: (300, 398, -1030, 570)})
A.sizes(nose, {207: (None, 335, 528, 570), 208: (22.2, 90, 515, 650), 209: (None, None, 540, 650), 210: (56, 125, 515, 540), 211: (16.2, 30, 505, 650), 212: (None, 22, 478, 650), 213: (None, None, 440, 505),
               271: (None, 299, 540, 570), 272: (None, None, 548.2, 561.8), 228: (None, 398, -860, 400), 233: (366, 390, None, None), 234: (None, None, -836, 376), 214: (None, None, 300, 495)})
least = min(1000*np.hypot(p.points()[:, 0], p.points()[:, 2]).min() for p in hooks); foot = min(1000*p.points()[:, 2].min() for p in nose if p.pid == 'PC-271')
A.ok(least >= 365 and abs(foot-150) < .6, 'hooks stay outside r 365 (%.1f), the nose cover stands on Z 150 (%.1f)' % (least, foot))
polar = lambda a, r, y: (r*math.cos(math.radians(a)), y, r*math.sin(math.radians(a)))
COILS = (100, -220, -540, -860)
A.turned(shell, 'PC-218', [((0, y+69.5*s, -288), (0, -s, 0)) for y in COILS for s in (1, -1)]+[(polar(a, 310, y), polar(a, -1, 0)) for y in COILS for a in (250, 290)]
         +[(polar(a, 291.5, 555), polar(a, 1, 0)) for a in (70, 110)], [(-10, 0, None, 6), (0, 10, None, 11)])
A.turned(nose, 'PC-235', [(polar(a, 396.5, y), polar(a, 1, 0)) for y in (370, -30, -430, -830) for a in (56.7, 123.3)]
         +[(polar(a, r, 311.5), (0, 1, 0)) for r, a in ((0, 0), (110, 45), (110, 165), (110, 285))], [(-12.5, 12.5, 5, 7)])
print('-- shape against shell_checks, mm deep')
rnd = np.random.default_rng(5)
def test(ids, f, name, n=9000, only=lambda q: True):
    mine = [p for p in shell+nose if int(p.pid[3:]) in ids]; pts = np.vstack([p.points() for p in mine])
    q = np.array([v for v in rnd.uniform(pts.min(0)-.001, pts.max(0)+.001, (n*6, 3)) if only(v)][:n])
    r = A.shape(mine, lambda x, y, z: f(S.rig(x, y, z)), q); A.judge(name, r, {'upstands': {'hole': (13, 'bolt holes and seats are not in the test')}}.get(name)) and print('ok  %s have the design\'s shape, both ways' % name)
low = lambda v: v[2] < 0 and .26 < math.hypot(v[0], v[2]) < .40
test((215,), S.walls, 'cradle walls', only=low); test((216, 217), S.saddles, 'saddles, dogs', only=low); test((219, 220), S.upstands, 'upstands', only=lambda v: .36 < math.hypot(v[0], v[2]) < .40)
test((222,), S.wedges, 'wedges', 6000, lambda v: any(abs(abs(v[1]-c)-.09) < .009 for c in S.SLOTS) and .28 < math.hypot(v[0], v[2]) < .34)

s = [(p, p.solid()) for p in shell+nose]; box = {p.name: m.bounding_box() for p, m in s}
SOFT = {'PC-218', 'PC-272', 'PC-211'}                          # rubber gives; the earth tongue is a spring, pressed 4 mm by the near rim
def clashes(one, two, note):
    """Round faces cut into different numbers of facets dip into each other by hundredths: only a mean depth over 0.2 mm counts."""
    hits, soft = {}, set()
    for p, m in one:
        for q, o in two:
            if p is q: continue
            v = A.overlap(m, o)
            if not v or 2*v/(m ^ o).surface_area() < .2: continue
            k = tuple(sorted((p.pid, q.pid)))
            if {p.pid, q.pid} & SOFT or k == ('PC-226', 'PC-322'): soft.add(k); continue
            hits[k] = (hits.get(k, (0, 0))[0]+1, round(max(hits.get(k, (0, 0))[1], v), 1))
    A.ok(not hits, note+' %s' % ({k: '%d places, %s mm3' % (n//(2 if one is two else 1) or 1, v) for k, (n, v) in hits.items()} or ''))
    if soft: print('    pressed on purpose: %s' % sorted(soft))
clashes(s, s, 'shell, nose and catches: no two pieces share metal')
MM = lambda *v: np.array(v)/1000
def near(ps, at, r): return [p for p in ps if np.linalg.norm((p.points().max(0)+p.points().min(0))/2-np.array(at)) < r]
# the way each fixing works, from the meshes
hits = {}
others = lambda *skip: [(q, o) for q, o in s if q.pid not in skip]
for p in [p for p in shell if p.pid == 'PC-222'][:4]:
    c = (p.points().max(0)+p.points().min(0))/2; u = np.array([c[0], 0, c[2]])/math.hypot(c[0], c[2])
    a = round(math.degrees(math.atan2(c[2], c[0])) % 360); u = np.array([math.cos(math.radians({True: 243, False: 297}[a < 270])), 0, math.sin(math.radians({True: 243, False: 297}[a < 270]))])
    for k in (2, 8, 20, 40, 60):
        for q, o in others('PC-222'):
            v = A.overlap(p.solid(shift=-u*k/1000), o)
            if v: hits['wedge drawn %d' % k, q.pid] = round(v, 1)
wall = sorted((p for p in shell if p.pid == 'PC-215'), key=lambda p: -p.points()[:, 1].mean())[0]
for k in (2, 10, 20, 30, 36.5):
    for q, o in others('PC-222', 'PC-215'):
        v = A.overlap(wall.solid(shift=MM(0, k, 0)), o)
        if v and q.pid != 'PC-218': hits['front wall slid %s' % k, q.pid] = round(v, 1)
for p in [p for p in shell if p.pid == 'PC-223']:
    c = p.T; u = np.array([c[0], 0, c[2]])/math.hypot(c[0], c[2]); X = np.array([[0, -u[2], u[1]], [u[2], 0, -u[0]], [-u[1], u[0], 0]])
    free = {}
    for way in (90, -90):
        for f, out in ((.25, 0), (.5, 0), (.75, 0), (1, 0), (1, 4), (1, 10), (1, 25), (1, 45)):
            g = math.radians(way*f); R = np.eye(3)*math.cos(g)+math.sin(g)*X+(1-math.cos(g))*np.outer(u, u); m = p.solid(turn=R, shift=c-R@c-u*out/1000)
            for q, o in others('PC-223'):
                v = A.overlap(m, o)
                if v and 2*v/(m ^ o).surface_area() > .1: free.setdefault(way, {})[f, out, q.pid] = round(v, 1)
    if len(free) > 1: hits['stud', p.name] = free
    ways = globals().setdefault('ways', set()); ways.add(tuple({90, -90}-set(free)))
print('    a stud frees by turning about its line outwards:', ways)
A.ok(not hits, 'wedges draw out, the front wall slides off, studs turn a quarter and draw out %s' % (hits or ''))
bottom = {i: [x for x in s if x[0].pid == 'PC-%d' % i] for i in (201, 202, 203, 204, 205, 216, 231)}
lift = lambda ids, against, note: A.ok(not [1 for i in ids for p, _ in bottom[i] for k in (1, 3, 8, 20, 60, 150, 300) for j in against for q, o in bottom[j] if A.overlap(p.solid(shift=MM(0, 0, k)), o)], note)
lift((203,), (201, 202), 'the bottom skin lifts straight off both rails'); lift((204, 205, 216), (203,), 'rims and saddles lift straight out of the bottom skin')
# catches: raised with the lid, hook turned 8 degrees in; home, under its lip
hits = {}
keep = [x for x in s if x[0].pid in ('PC-228', 'PC-225')]
for p in hooks[:]:
    side = 1 if p.T[0] > 0 else -1
    for k in range(0, 61, 3):
        a = math.radians(-8*side*(1 if k else 0)); R = np.array([[math.cos(a), 0, -math.sin(a)], [0, 1, 0], [math.sin(a), 0, math.cos(a)]])
        for sign in (1,):
            m = p.solid(turn=R, shift=p.T-R@p.T+MM(0, 0, k))
            for q, o in keep:
                v = A.overlap(m, o)
                if v: hits[p.name, k] = round(v, 1)
A.ok(not hits, 'a hook turned 8 degrees in lifts past its keeper %s' % (dict(list(hits.items())[:4]) or ''))
held = [any(A.overlap(p.solid(shift=MM(0, 0, 1)), o) for q, o in keep) for p in hooks]
A.ok(all(held), 'unturned, all eight catch under their lips within 1 mm')
cover = [x for x in s if x[0].pid in ('PC-271',)]
A.ok(not [1 for p, _ in cover for k in (1, 5, 20, 60, 150) for q, o in s if q.pid in ('PC-207', 'PC-205', 'PC-225', 'PC-226') and A.overlap(p.solid(shift=MM(0, 0, k)), o)], 'the nose cover lifts straight up its notch')
r = max(np.hypot(p.points()[:, 0], p.points()[:, 2]).max() for p in shell if p.pid not in ('PC-201', 'PC-202'))
A.ok(r < .42005, 'nothing but the rails stands outside r 420 (%.2f)' % (1000*r))

print('-- with the rest of the core')
coil = [(p, p.solid(shift=MM(0, -320*k, 0))) for k in range(4) for p in G('coil') if int(p.pid[3:]) < 315 or (int(p.pid[3:]) < 321 and not p.name.endswith('003')) or k == 3]
coil = [x for x in coil if not (x[0].pid in ('PC-321', 'PC-322') or x[0].pid in ('PC-318', 'PC-319', 'PC-320') and x[0].name.endswith('003')) or x[1].bounding_box()[1] < -800]
clashes(s, coil, 'four coils, leads and the earth cap')
clashes(s, [(p, p.solid()) for p in G('heart')], 'the heart at home')
clashes([(p, p.solid(shift=MM(0, y, 0))) for y in (-200, -500, -845) for p in G('heart')], s+[x for x in coil], 'the heart sliding out, at three places')
clashes(s, [(p, p.solid()) for p in G('01-door')+G('03-latch')], 'the shut door')
A.done()
