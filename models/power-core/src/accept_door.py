"""Acceptance of 01-door and 03-latch, from the GLBs the game gets, apart and together through their motion.

  /opt/homebrew/bin/blender --background --factory-startup --python-exit-code 1 --python models/power-core/src/accept_door.py

The design is door_checks.py, which knows nothing of the generators; the ring is core_checks.py's, the heart its GLB.
"""
import math
import sys

import numpy as np

sys.dont_write_bytecode = True
sys.path[:0] = ['models/power-core/src', 'design/torso/core']
import accept as A
import core_checks as K
import door_checks as D
import manifold3d as mf

door, latch = A.load('models/power-core/output/01-door.glb'), A.load('models/power-core/output/03-latch.glb')
print('-- 01-door'); A.table(door); A.solids(door, 45000)
print('-- 03-latch'); A.table(latch); A.solids(latch, 35000)
parts = door+latch
own = {i for i in D.S}
A.ok({p.pid for p in parts} == own, 'the two files hold every number of the door but the plain screws %s' % (own ^ {p.pid for p in parts} or ''))

# groups and pivots as the briefs give them
want = {}
for p in parts:
    k = int(p.name[-3:]); n = int(p.pid[3:])
    g = 'hinge_pin_%d' % k if n in (508, 510) else 'latch_%d' % k if n in (522, 524, 525) else 'latch_spring_%d' % k if n == 523 else 'lever' if n in (531, 532, 533, 534, 540, 541) or n >= 550 else 'door'
    if (p.x['motion_group'], p.x['merge_group']) != (g, 'PC-150 '+g): want[p.name] = (p.x['motion_group'], p.x['merge_group'], g)
A.ok(not want, 'motion and merge groups are the briefs\' %s' % (want or ''))
at = lambda i: next(p for p in parts if p.name == i).T
polar = lambda r, a, d: np.array([r*math.cos(math.radians(a)), -1060-d, r*math.sin(math.radians(a))])/1000
off = [p.name for p in parts if p.x['motion_group'] == 'lever' and p.pid not in ('PC-552', 'PC-553', 'PC-554') and math.hypot(p.T[0], p.T[2]) > 1e-5]
A.ok(not off, 'the lever\'s pieces turn about the axis, the grip\'s own excepted %s' % (off or ''))
A.ok(all(np.linalg.norm(at('PC-523__%03d' % (k+1))-polar(288, 22.5+45*k, 40)) < 1e-5 for k in range(8)), 'each return spring has its origin at its guide, so it stretches from there')
k_of = {k: np.linalg.norm(at('PC-522__%03d' % (k+1))-polar(325.5, 22.5+45*k, 40)) for k in range(8)}
A.ok(max(k_of.values()) < 1e-5, 'latch k stands at 22.5 + 45(k-1) degrees')
zs = [round(at('PC-508__%03d' % k)[2], 4) for k in (1, 2, 3, 4)]
A.ok(zs == sorted(zs, reverse=True), 'hinge pins are numbered from the top down %s' % zs)

# shape, both ways
rnd = np.random.default_rng(7)
P0 = D.pieces(0)
to_world = lambda p, u, w, d: np.array([*(v/1000 for v in D.world(p, u, w)), 0])[[0, 2, 1]]+np.array([0, -1.06-d/1000, 0])
print('-- shape against door_checks, mm deep: hole = metal missing, extra = metal too much')
for i in sorted(own):
    mine, group, q = [p for p in P0 if p[0] == i], [p for p in parts if p.pid == i], []
    for j, p in enumerate(mine):
        b = np.array(p[4], float); n = 5000 if j == 0 else 250
        for u, w, d in rnd.uniform(b[::2]-1.5, b[1::2]+1.5, (n, 3)): q.append(to_world(p, u, w, d))
    holds = lambda x, y, z: any(D.within(p, 1000*x, 1000*z, -1000*y-1060) for p in mine)
    r = A.shape(group, holds, q)
    if i in ('PC-509', 'PC-523', 'PC-544'): r['hole'] = ('a coil',)
    r = {k: v for k, v in r.items() if not isinstance(v[0], str)}
    A.judge(i, r, {'PC-506': {'hole': (4.1, 'hex socket')}, 'PC-525': {'hole': (2.6, 'hex socket')}}.get(i))
A.ok(not [b for b in A.bad if b.startswith('shape')], '%d numbers have the design\'s shape, both ways' % len(own))

# motion
R2 = lambda a: np.array([[math.cos(a), 0, -math.sin(a)], [0, 1, 0], [math.sin(a), 0, math.cos(a)]])
def placed(p, t):
    n, k, m = int(p.pid[3:]), int(p.name[-3:]), p.x['motion_group']
    if m == 'lever': return p.solid(turn=R2(math.radians(t)))
    if m.startswith('latch_spring'): return p.solid(stretch=np.diag([(56+D.draw(t))/56, 1, 1]))
    if m.startswith('latch'):
        a = math.radians(22.5+45*(k-1)); return p.solid(shift=-D.draw(t)/1000*np.array([math.cos(a), 0, math.sin(a)]))
    if n in (542, 543, 544):
        def frame(t):                                      # angle and origin of this strut's own frame
            half = 180 if math.cos(math.radians(67.5))*p.T[0]+math.sin(math.radians(67.5))*p.T[2] < 0 else 0
            c = math.radians(t-D.DEAD); pin = np.array([D.PIN*math.cos(c), D.PIN*math.sin(c)])
            a = math.atan2(-pin[1], D.ANCHOR-pin[0]); o = np.array([D.ANCHOR, 0.]) if n == 543 else pin
            h = math.radians(67.5+half); return a+h, np.array([o[0]*math.cos(h)-o[1]*math.sin(h), 0, o[0]*math.sin(h)+o[1]*math.cos(h)])/1000, D.strut(t)[0]
        a0, o0, L0 = frame(0); a1, o1, L1 = frame(t); turn = R2(a1-a0)
        if n == 544:                                       # squeeze about the rod's collar, 12 from the pin
            ax = np.array([math.cos(a0), 0, math.sin(a0)]); s = (L1-23.5)/(L0-23.5); G = np.eye(3)+(s-1)*np.outer(ax, ax)
            v = p.points(); keep = Moved(p, (v-o0-ax*.012)@G.T+ax*.012); return keep.solid(turn=turn, shift=o1)
        return p.solid(turn=turn, shift=o1-turn@o0)
    return p.solid()
class Moved(A.Part):
    def __init__(self, p, v): self.name, self.v, self.f, self.R, self.T = p.name, v, p.f, np.eye(3), np.zeros(3)

def plain(t):
    """The screws, washers and dowels that go with these pieces, 0.15 mm thinner than life so a thread or a press fit doesn't count."""
    out, e = [], .15
    cyl = lambda r, a, b: mf.Manifold.cylinder(b-a, r-e, r-e, 32).translate((0, 0, a))
    cone = lambda r, a, b: mf.Manifold.cylinder(b-a, r-e, max(.1, r-e-(b-a)), 32).translate((0, 0, a))
    for q in D.pieces(t):
        i, a, s, y, b = q[:5]
        if i in D.S: continue
        if i == 'PC-D12X25': m = cyl(6, b[4], b[5]).translate(((b[0]+b[1])/2, 0, 0))
        elif i == 'PC-F8X16': m = (cone(8, b[4], b[4]+4)+cyl(4, b[4]+1, b[5])).translate(((b[0]+b[1])/2, 0, 0))
        elif i == 'PC-F12X25': m = cone(12, 0, 7)+cyl(6, 1, 25)
        elif i == 'PC-H8X20': m = (cyl(6.5, 28, 36)+cyl(4, 8, 28)).translate((310, 0, 0))
        elif i == 'H-12050': m = (cyl(9, 116, 128)+cyl(6, 128, 178)).translate((57, 0, 0))
        else:                                              # along u: the hinge's and grab bar's screws and washers
            x0, dd = b[0], (b[4]+b[5])/2; head = x0+12
            m = (cyl(9, x0, head)+cyl(6, head, b[1])) if i == 'H-12040' else cyl(12, b[0], b[1])-mf.Manifold.cylinder(50, 6.2, 6.2, 32).translate((0, 0, b[0]-9))
            m = m.rotate((0, 90, 0)).translate((0, 0, dd))
        m = m.translate((s, y, 0)).rotate((0, 0, a))
        out.append((i, m.transform(np.array([[1., 0, 0, 0], [0, 0, -1, -1060], [0, 1, 0, 0]]))))      # u, w, d to Blender mm: right-handed, so no mirror
    return out

fixed = {p.name: p.solid() for p in parts}
def clash(t, everything):
    S = [(p, placed(p, t)) for p in parts]; H = plain(t); hits = {}
    moves = lambda p: p.x['motion_group'] != 'door' or p.pid in ('PC-542', 'PC-543', 'PC-544')
    for a, (p, m) in enumerate(S):
        for q, o in S[a+1:]:
            if not everything and not moves(p) and not moves(q): continue
            v = A.overlap(m, o)
            if v: k = tuple(sorted((p.pid, q.pid))); hits[k] = max(hits.get(k, 0), round(v, 2))
        for i, o in H:
            v = A.overlap(m, o)
            if v: hits[(p.pid, i)] = max(hits.get((p.pid, i), 0), round(v, 2))
    return hits
print('-- door and latch together, mm3 shared')
seen = {}
for t in (0, 5, 10, 12.5, 15, 20, 25, 30, 35, 40, 45, 51, 55, 60, 65, 70, 75, 80, 85, 90, 95, 100, 105, 110, 112.5):
    for k, v in clash(t, t in (0, 112.5)).items(): seen.setdefault(k, []).append((t, v))
A.ok(not seen, 'no two pieces share metal at 25 places of the lever, plain screws and dowels in their holes')
for k, v in seen.items(): print('    ', k, 'lever', v[0][0], 'to', v[-1][0], 'most', max(x[1] for x in v), 'mm3')

# the hinge pins pinched
hits = {}
pins = [p for p in door if p.pid in ('PC-508', 'PC-510')]
for s in np.linspace(0, .008, 9):
    for p in pins:
        side = 83.5 if p.T[2] > 0 else -83.5; way = -1 if p.T[2]*1000 > side else 1
        m = p.solid(shift=np.array([0, 0, way*s]))
        for q in door:
            if q.pid not in ('PC-508', 'PC-509', 'PC-510'):
                v = A.overlap(m, fixed[q.name])
                if v: hits[p.pid, q.pid] = round(v, 2)
A.ok(not hits, 'the hinge pins and their studs travel 8 mm free of the barrels %s' % (hits or ''))
m = {p.name: p.points() for p in pins if p.pid == 'PC-508'}
ends = sorted(round(1000*v[:, 2].max()) for v in m.values())+sorted(round(1000*v[:, 2].min()) for v in m.values())
A.ok(ends == sorted([130, 69, -37, -98])+sorted([98, 37, -69, -130]), 'pins stand 8 mm out of each barrel end; pinched in, they are flush %s' % ends)

# against the ring and the heart
def surface(p, n, solid=None):
    v, f = p.points(), p.f
    a, b, c = (v[f[:, k]] for k in range(3)); area = np.linalg.norm(np.cross(b-a, c-a), axis=1)
    i = rnd.choice(len(f), n, p=area/area.sum()); s, t = rnd.random((2, n, 1)); flip = s+t > 1; s, t = np.where(flip, 1-s, s), np.where(flip, 1-t, t)
    return np.vstack([v, a[i]+s*(b[i]-a[i])+t*(c[i]-a[i])])
ring = K.rear(); rig = lambda q: (3.25+q[0], 1.30+q[2], 13-q[1])
def drawn(p, q):
    if p.pid in ('PC-522', 'PC-524', 'PC-525'):
        a = math.radians(22.5+45*(int(p.name[-3:])-1)); return q-.05*np.array([math.cos(a), 0, math.sin(a)])
    return q@R2(math.radians(112.5)).T if p.x['motion_group'] == 'lever' else q
cloud = {p.name: surface(p, 400) for p in parts if p.pid not in ('PC-506', 'PC-511', 'PC-512', 'PC-513', 'PC-541', 'PC-540', 'PC-542', 'PC-543', 'PC-544')}
who = {p.name: p for p in parts}
bite = sorted({who[n].pid for n, c in cloud.items() if who[n].pid not in ('PC-508', 'PC-514') for q in c if ring(rig(q*np.array([1, 1, 1])+np.array([0, -2e-5, 0])))})
A.ok(not [b for b in bite if b != 'PC-515'], 'shut and latched, nothing bites the ring, the rubber and the pins in their sockets excepted %s' % (bite or ''))
nose = max(np.hypot(c[:, 0], c[:, 2]).max() for n, c in cloud.items() if who[n].pid == 'PC-522')
A.ok(abs(nose-.437) < .0005, 'the thrown bolts reach r %.1f mm, 37 into the ring\'s wall' % (1000*nose))
def swing(q, deg):
    a = math.radians(deg); x, y = q[:, 0]+.42, q[:, 1]+1.12
    return np.column_stack([-.42+x*math.cos(a)+y*math.sin(a), -1.12-x*math.sin(a)+y*math.cos(a), q[:, 2]])
bite = {}
for deg in [0, .5, 1, 1.5, 2, 3, 4]+list(range(5, 101, 3))+[100]:
    for n, c in cloud.items():
        i = who[n].pid
        if i in ('PC-514', 'PC-515') and deg < 1.5 or i == 'PC-508': continue
        c = swing(drawn(who[n], c)+np.array([0, -2e-5, 0]), deg)
        for q in c[np.hypot(c[:, 0], c[:, 2]) < .48]:
            if ring(rig(q)): bite.setdefault(i, []).append(deg); break
A.ok(not bite, 'swings 0 to 100 degrees clear of the ring with the bolts drawn %s' % ({k: (v[0], v[-1]) for k, v in bite.items()} or ''))
heart = [p.solid() for p in A.load('models/power-core/output/heart.glb')]
Rz = lambda a: np.array([[math.cos(a), math.sin(a), 0], [-math.sin(a), math.cos(a), 0], [0, 0, 1]])
H = np.array([-.42, -1.12, 0]); hits = {}
for deg in (0, .5, 1, 1.5, 2, 4, 8, 15, 25, 40, 60, 80, 100):
    r = Rz(math.radians(deg))
    for p in door:
        if p.pid in ('PC-508', 'PC-507', 'PC-509', 'PC-510'): continue
        m = p.solid(turn=r, shift=H-r@H)
        for h in heart:
            v = A.overlap(m, h)
            if v: hits.setdefault(p.pid, []).append((deg, round(v)))
A.ok(set(hits) <= {'PC-515'} and max([d for d, _ in hits.get('PC-515', [(0, 0)])]) <= 1.1, 'only the heart\'s rubber touches the heart, and lets go by 1.1 degrees %s' % hits)
rear = min(p.points()[:, 1].min() for p in latch); tip = max(np.hypot(p.points()[:, 0], p.points()[:, 2]).max() for p in latch if p.x['motion_group'] == 'lever')
A.ok(abs(rear+1.28) < 2e-4 and tip < .4166, 'rearmost Y %.4f, lever\'s tip r %.4f' % (rear, tip))
A.done()
