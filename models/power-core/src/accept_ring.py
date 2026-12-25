"""Acceptance of 07-ring.glb: the rear ring, front contact and pads, and the whole core with all nine models in it.
Run in Blender from the repository root, as accept_door.py. The design is core_checks.rear() and the brief's sizes."""
import math
import sys

import numpy as np

sys.dont_write_bytecode = True
sys.path[:0] = ['models/power-core/src', 'design/torso/core']
import accept as A
import core_checks as K

G = lambda n: A.load('models/power-core/output/%s.glb' % n)
ring = G('07-ring'); mm = lambda *v: np.array(v)/1000
FIN = {**A.FINISH, 'copper': 'Copper', 'dark rubber': 'Rubber'}
WANT = {241: 4, 242: 8, 243: 4, 'H16-CAPTIVE': 4, 244: 4, 251: 1, 252: 1, 253: 4, 254: 4, 255: 4, 256: 1, 257: 1, 258: 1, 281: 2, 282: 2}
A.table(ring, {'PC-%s' % i: n for i, n in WANT.items()}, FIN); A.solids(ring, 30000)
split = {}
for p in ring: split.setdefault(p.x['merge_group'], []).append(p.x.get('motion_group') or '')
at = lambda k, c: abs((math.degrees(math.atan2(c[2], c[0]))-90*(k-1)+180) % 360-180) < 45
A.copies(ring, 'PC-120', 4, at); A.copies(ring, 'PC-120.bolt', 4, at); A.copies(ring, 'PC-160', 2, lambda k, c: (c[0] > 0) == (k == 1))
A.ok(len(split) == 12 and {'PC-170', 'PC-170.pin'} <= split.keys() and all(v[0] == 'dock_bolt_'+g[-1] for g, v in split.items() if '.bolt' in g) and all(len(set(v)) == 1 for v in split.values()), 'groups: %s' % {k: (len(v), v[0]) for k, v in split.items()})

quarters = [p for p in ring if p.pid == 'PC-241']; rnd = np.random.default_rng(11)
f = K.rear(); rig = lambda x, y, z: f((3.25+x, 1.30+z, 13-y))
pts = np.array([v for v in rnd.uniform((-.475, -1.142, -.475), (.475, -1.028, .475), (30000, 3)) if .185 < math.hypot(v[0], v[2]) < .475][:14000])
A.sizes(ring, {241: (190, 470, -1140, -1030), 242: (400, 439, None, None), 243: (None, None, -1034, -1030), 'H16-CAPTIVE': (433, 457, -1136, -1010), 244: (None, None, -1131, -1109), 251: (None, None, 262, 290),
               252: (None, 394.5, 290, 400), 253: (None, None, 262, 330), 254: (None, None, 239, 312), 255: (None, None, 265, 267), 256: (None, 261, 290, 424), 257: (None, None, 290, 485), 258: (260, None, 346, 424),
               281: (420, None, 50, 250), 282: (None, None, 70, 230)})
top = {(p.pid, a): round(1000*(p.points()@np.array([math.cos(math.radians(a)), 0, math.sin(math.radians(a))])).max(), 1) for p in ring if p.pid in ('PC-281', 'PC-282') for a in (46.8, 133.2) if abs(math.degrees(math.atan2(p.T[2], p.T[0]))-a) < 5}
foot = 1000*min(p.points()[:, 2].min() for p in ring if p.pid == 'PC-251')
A.ok(len(top) == 4 and all(abs(v-455) < .6 for v in top.values()) and abs(foot+352) < .6, 'pads and their faces are flush at 455 over each seam, the contact plate reaches Z %.1f %s' % (foot, top))
holes = [(.33, a, .0141) for a in (45, 135, 225, 315)]+[(.29, a, .0061) for a in (45, 135, 225, 315)]+[(.36, a+s*22, .0141) for a in (0, 90, 180, 270) for s in (1, -1)]+[(.445, a, .0151) for a in (0, 90, 180, 270)]
seat = lambda v: any(math.hypot(abs(a)-.42, v[1]+1.12) < .0115 and (.0345 < abs(b) < .0435 or .1235 < abs(b) < .1325) for a, b in ((v[0], v[2]), (v[2], v[0])))     # the bushes' seats, empty in three quarters
bolted = lambda v: seat(v) or any(math.hypot(v[0]-r*math.cos(math.radians(a)), v[2]-r*math.sin(math.radians(a))) < w for r, a, w in holes)
if A.judge('the ring', A.shape([p for p in ring if p.pid in ('PC-241', 'PC-242', 'PC-244')], rig, [v for v in pts if not bolted(v)]), {'hole': (2.6, 'edges broken 2 to 4')}): print('ok  the ring has the design\'s shape, both ways, bolt holes and bush seats left out')

def deep(m, o):
    v = A.overlap(m, o)
    if not v: return 0
    d = 2*v/(m ^ o).surface_area(); return d if d > .2 else 0
SOFT = {'PC-218', 'PC-272', 'PC-211', 'PC-514', 'PC-515'}
def clashes(one, two, note, fine=()):
    hits, soft = {}, set()
    for p, m in one:
        for q, o in two:
            if p is q: continue
            d = deep(m, o); k = tuple(sorted((p.pid, q.pid)))
            if not d: continue
            if {p.pid, q.pid} & SOFT or k in fine: soft.add(k)
            else: hits[k] = round(max(hits.get(k, 0), d), 2)
    A.ok(not hits, note+' %s' % (hits or '')); soft and print('    pressed on purpose:', sorted(soft))
r = [(p, p.solid()) for p in ring]
clashes(r, r, 'ring, contact and pads: no two pieces share metal')
hits = {}
for a, p in enumerate(quarters):
    c = p.points(); c = (c.max(0)+c.min(0))/2; u = np.array([c[0], 0, c[2]])/math.hypot(c[0], c[2])
    for k in (1, 5, 20, 60, 120, 200):
        for q in quarters:
            if q is not p and deep(p.solid(shift=u*k/1000), q.solid()): hits[p.name, k] = q.name
A.ok(not hits, 'each quarter slides out along its own middle %s' % (hits or ''))
nose, shell = G('06b-nose-catches'), G('06-shell')
nuts = [p for p in nose if p.pid == 'PC-214' and p.points()[:, 1].min() < .35]; bars = [p for p in ring if p.pid in ('PC-256', 'PC-257')]
gap = []
for p in nuts:
    c = p.points(); c = (c.max(0)+c.min(0))/2
    gap.append(min((k/10 for k in range(0, 30) if any(A.overlap(p.solid(shift=mm(0, -k/10-.1, 0)), q.solid()) > 5 for q in bars)), default=9))
A.ok(max(gap) < .15, 'the four contact nuts sit down on the copper bars (gaps %s mm)' % gap)
hits = {}
for p in ring:
    if p.pid in ('PC-254', 'PC-243', 'PC-H16-CAPTIVE'):
        for k in ((2, 4, 6) if p.pid == 'PC-254' else (-5, -10, -20)):
            for q, o in r:
                if q.pid != p.pid and q.x['merge_group'] != p.x['merge_group'] and deep(p.solid(shift=mm(0, k, 0)), o): hits[p.name, k] = q.pid
A.ok(not hits, 'contact pins push 6 mm, dock bolts draw back 20 mm %s' % (hits or ''))

lift = [p for p in ring if p.x['merge_group'].startswith('PC-170')]
rest = [x for x in r if not x[0].x['merge_group'].startswith('PC-170')]
A.ok(not [1 for p in lift for k in (1, 20, 100, 300, 500, 800) for q, o in rest if not q.x['merge_group'].startswith('PC-160') and deep(p.solid(shift=mm(0, 0, k)), o)], 'the front contact lifts 800 mm past the ring')
near = [p for p in shell+nose if p.x['merge_group'] == 'PC-110_1']; lid = [p for p in shell+nose if p.x['merge_group'].startswith('PC-112') and p.pid != 'PC-234']
bolts = [p for p in ring if p.pid in ('PC-H16-CAPTIVE', 'PC-243')]
hit = {(n, back): any(deep(p.solid(shift=way*k), b.solid(shift=mm(0, -back, 0))) for p in ps for k in (5, 20, 40, 60, 120) for b in bolts) for n, ps, way in (('near panel', near, mm(1, 0, 0)), ('lid', lid, mm(0, 0, 1))) for back in (0, 20)}
for n, ps, way in (('near panel', near, mm(1, 0, 0)), ('lid', lid, mm(0, 0, 1))):
    print('    thrown bolts in the way of the %s:' % n, sorted({b.x['motion_group'] for b in bolts if any(deep(p.solid(shift=way*k), b.solid()) for p in ps for k in (5, 20, 40, 60, 120))}))
A.ok(not hit['near panel', 20] and not hit['lid', 20], 'near panel and lid come off past dock bolts drawn back 20 mm; with the bolts thrown: %s' % {n: 'blocked' if hit[n, 0] else 'free' for n in ('near panel', 'lid')})
print('-- the whole core')
S = lambda ps, d=0: [(p, p.solid(shift=mm(0, d, 0))) for p in ps]
lead3 = lambda p: p.pid in ('PC-318', 'PC-319', 'PC-320') and p.name.endswith('003')
coil = []
for k in range(4): coil += S([p for p in G('coil') if (p.pid not in ('PC-321', 'PC-322') and not lead3(p)) or k == 3], -320*k)
heart, door, latch = G('heart'), G('01-door'), G('03-latch')
clashes(r, S(shell+nose), 'ring, contact and pads in the shell')
clashes(r, coil, 'with the four coils and leads'); clashes([x for x in r if x[0].pid != 'PC-254']+S([p for p in ring if p.pid == 'PC-254'], 6), S(heart), 'with the heart home, its face pushing the pins in 6 mm')
for y in (-300, -845): clashes(r, S(heart, y), 'with the heart drawn back %d' % -y)
D = [p for p in door+latch]
clashes(r, S(D), 'door shut and latched: bolts in their sleeves, pins in their bushes')
R2 = lambda a: np.array([[math.cos(a), 0, -math.sin(a)], [0, 1, 0], [math.sin(a), 0, math.cos(a)]])
Rz = lambda a: np.array([[math.cos(a), math.sin(a), 0], [-math.sin(a), math.cos(a), 0], [0, 0, 1]]); H = np.array([-.42, -1.12, 0]); hits = {}
for deg in (0, .5, 1, 1.5, 2, 3, 5, 8, 12, 18, 25, 35, 45, 55, 65, 75, 85, 100):
    for p in D:
        shift, turn = np.zeros(3), np.eye(3); g = p.x['motion_group']
        if g.startswith('latch_spring') or p.pid in ('PC-508', 'PC-511', 'PC-512', 'PC-513', 'PC-540', 'PC-541', 'PC-542', 'PC-543', 'PC-544', 'PC-506', 'PC-509'): continue
        if g.startswith('latch'): a = math.radians(22.5+45*(int(p.name[-3:])-1)); shift = -.05*np.array([math.cos(a), 0, math.sin(a)])
        if g == 'lever': turn = R2(math.radians(112.5))
        z = Rz(math.radians(deg)); m = p.solid(turn=z@turn, shift=z@shift+H-z@H)
        for q, o in r:
            d = deep(m, o)
            if d and not (p.pid in SOFT and deg <= 1.1): hits.setdefault((p.pid, q.pid), []).append((deg, round(d, 2)))
A.ok(not hits, 'the door swings 0 to 100 degrees in the real ring, bolts drawn %s' % ({k: (v[0], v[-1]) for k, v in hits.items()} or ''))
A.done()
