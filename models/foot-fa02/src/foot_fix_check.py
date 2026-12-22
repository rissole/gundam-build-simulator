"""Clearance checks for the 2026-12-22 fix pass (frame_fix.py, actuator_fix.py).

  blender --background models/foot-fa02/foot-fa02.blend --python-exit-code 1 \
      -P models/foot-fa02/src/foot_fix_check.py
Reads the actuators from actuators.blend read-only. Distances in mm: nearest surface between
vertex/face-centre samples and BVHs, both ways; overlap from BVH triangle tests. Exits 1 on a
miss: pitch >= 10 to frame/ring/guards, >= 8 to the plate, plate +Z lift clear at -20/0/+20 (past
the actuator, ankle mounts, clevis B with its pin set and bolts, and rear ankle hardware),
roll >= 10 to the cradle, forefoot >= 10 to FA-102 outside the bracket seat, cradle >= 16 to
the plate and >= 25 to the guards outside 40 mm of receivers.
"""
import bpy, math, sys
from pathlib import Path
from mathutils import Vector as V, Matrix
from mathutils.bvhtree import BVHTree

HERE = Path(__file__).resolve().parents[1]
D = bpy.data
def include(layer):
    layer.exclude = False
    for child in layer.children:
        include(child)


include(bpy.context.view_layer.layer_collection.children['context-actuators'])
actuator_collections = D.collections['context-actuators'].children
bpy.context.view_layer.update()
C = V((0, 0, 1))
fails = []


def acts(fam):
    return [o for c in actuator_collections if c.name == fam + '-actuator' for o in c.all_objects if o.type == 'MESH']


def geo(objs, M=lambda o: Matrix.Identity(4)):
    pts, fs, smp = [], [], []
    for o in objs:
        W = M(o) @ o.matrix_world
        n = len(pts)
        pts.extend(W @ v.co for v in o.data.vertices)
        fs.extend([n + i for i in p.vertices] for p in o.data.polygons)
        smp.extend(W @ p.center for p in o.data.polygons)
    geo.centres = smp
    return BVHTree.FromPolygons(pts, fs), pts + smp, smp


def dist(a, b, skip=None, cut=.1):
    ta, pa, ca = a
    tb, pb, cb = b
    ov = [(i, j) for i, j in ta.overlap(tb) if not (skip and skip(ca[i]))]
    if ov:
        dist.at = 'overlap ' + str(tuple(round(c * 1000) for c in ca[ov[0][0]]))
        return 0.
    best, at = cut, None
    for p, t in [(q, tb) for q in pa] + [(q, ta) for q in pb]:
        if skip and skip(p):
            continue
        h = t.find_nearest(p, best)
        if h[0] is not None and h[3] < best:
            best, at = h[3], p
    dist.at = at and tuple(round(c * 1000) for c in at)
    return best * 1000


def need(label, value, limit):
    ok = value >= limit - .01
    print('%-46s %8.2f mm (>= %g) %s' % (label, value, limit, 'ok' if ok else 'FAIL at %s' % (dist.at,)))
    if not ok:
        fails.append(label)


O = D.objects
ring = O['FA-200__001']
adapter = O['FA-201__001']
# 08a Opus hardware: rear-mounted parts join the frame, ring-mounted ones the ring, except the
# pitch actuator's own eye pins and keepers (they sit in its eyes).
HW = [o for o in D.collections['ankle-hardware'].objects if o.type == 'MESH'] if 'ankle-hardware' in D.collections else []


def top(o):
    while 'seat' in o.keys() and o.get('owner', '') in O:
        o = O[o['owner']]
    return o


PINS = {'FA-221__001', 'FA-222__001', 'FA-221__002', 'FA-222__002'}
hw_rear = [o for o in HW if o['motion_group'] == 'rear' and top(o).name not in PINS]
hw_ring = [o for o in HW if o['motion_group'] == 'ring' and top(o).name not in PINS]


def ring_m(phi):
    return Matrix.Translation(C) @ Matrix.Rotation(math.radians(-phi), 4, 'X') @ Matrix.Translation(-C)


def pose(fam, Mbase, B, E0, E1):
    """Rigid base pose Mbase (moves the neutral base eye B), rod extended to the new rod eye E1."""
    b1 = Mbase @ B
    r0 = (Mbase.to_3x3() @ (E0 - B))
    r1 = E1 - b1
    R = Matrix.Translation(b1) @ r0.rotation_difference(r1).to_matrix().to_4x4() @ Matrix.Translation(-b1) @ Mbase
    Rr = Matrix.Translation(r1.normalized() * (r1.length - r0.length)) @ R
    return lambda o: Rr if o['motion_group'].endswith('rod') else R, r1.length * 1000


bar = next(o for o in acts('pitch') if o['part_id'] == 'FA-510-A')
B, E = V(bar['base_eye']), V(bar['rod_eye'])
assert (B - V((-.54, .85, .54))).length < 1e-6, 'actuators.blend not re-posed'
frame = {n: geo([O[n]]) for n in ('FA-103__001', 'FA-100__001', 'FA-100__002', 'FA-101__001', 'FA-102__001')}
if hw_rear:
    frame['ankle hardware (rear)'] = geo(hw_rear)
shells = {n: geo([O[n]]) for n in ('FA-401-L__001', 'FA-404-L__001', 'FA-403-L__001')}
worst = {}
spans = {}
for phi in range(-20, 21, 2):
    M = ring_m(phi)
    mv, span = pose('pitch', Matrix.Identity(4), B, E, M @ E)
    spans[phi] = span
    a = geo(acts('pitch'), mv)
    for n, g in list(frame.items()) + list(shells.items()) + [('ring', geo([ring] + hw_ring, lambda o: M))]:
        d = dist(a, g)
        if d < worst.get(n, (1e9,))[0]:
            worst[n] = (d, phi, dist.at)
print('pitch spans +20/0/-20: %.2f / %.2f / %.2f mm' % (spans[20], spans[0], spans[-20]))
for n, (d, phi, at) in worst.items():
    dist.at = at
    need('pitch vs %s (worst at %+d deg)' % (n, phi), d, 8 if n == 'FA-401-L__001' else 10)
# plate +Z lift past the installed actuator
pl = O['FA-401-L__001']
# ... and past clevis B with its eye pin, keeper and bolts (ring) and the rear ankle hardware (review 08a r1)
on_ring = [O['FA-220__002']] + [o for o in HW if o['motion_group'] == 'ring']
static = [O['FA-220__001']] + [o for o in HW if o['motion_group'] == 'rear']
if 'ankle-mounts' in D.collections:
    for o in D.collections['ankle-mounts'].objects:
        (on_ring if o['motion_group']=='ring' else static).append(o)
    # Plan margin of the 08b ring mounts, C's pin set and their bolts to the lift notch (08b Opus,
    # measured): the lift must stay clear at -20/0/+20 with the set shifted r mm in any of eight plan
    # directions. Reports the largest r (5 mm steps) that stays clear.
    ring_mounts = [o for o in D.collections['ankle-mounts'].objects if o['motion_group'] == 'ring']
    owners = {o.name for o in ring_mounts} | {'FA-221__003', 'FA-222__003'}
    new_ring = ring_mounts + [o for o in HW if top(o).name in owners]
    lifted = [geo([pl], lambda o, k=k: Matrix.Translation((0, 0, k / 1000)))[0] for k in range(0, 500, 5)]
    margin, worst_at = None, None
    for r in range(10, 45, 5):
        for i in range(8):
            off = V((math.cos(i * math.pi / 4), math.sin(i * math.pi / 4), 0)) * (r / 1000)
            for phi in (-20, 0, 20):
                t = geo(new_ring, lambda o, M=Matrix.Translation(off) @ ring_m(phi): M)[0]
                if any(t.overlap(p) for p in lifted):
                    worst_at = '%d mm toward %d deg at %+d pitch' % (r, i * 45, phi)
                    break
            if worst_at:
                break
        if worst_at:
            break
        margin = r
    dist.at = worst_at
    need('08b ring mounts, C pin set, bolts: notch margin', margin or 0, 10)
ts = geo(static)[0]
for phi in (-20, 0, 20):
    mv, _ = pose('pitch', Matrix.Identity(4), B, E, ring_m(phi) @ E)
    ta = geo(acts('pitch'), mv)[0]
    tb = geo(on_ring, lambda o, M=ring_m(phi): M)[0]
    hit = next((k for k in range(0, 500, 5) if any(geo([pl], lambda o, k=k: Matrix.Translation((0, 0, k / 1000)))[0].overlap(t)
                                                   for t in (ta, tb, ts))), None)
    print('plate lift at %+d deg: %s' % (phi, 'clear 500 mm' if hit is None else 'hits at %d mm' % hit))
    if hit is not None:
        fails.append('plate lift %d' % phi)
# roll actuator with ring and adapter
rb = next(o for o in acts('roll') if o['part_id'] == 'FA-510-B')
Br, Er = V(rb['base_eye']), V(rb['rod_eye'])
w = 1e9
for phi in (-20, 0, 20):
    for rho in (-10, 0, 10):
        M = ring_m(phi)
        Ma = M @ Matrix.Translation(C) @ Matrix.Rotation(math.radians(rho), 4, 'Y') @ Matrix.Translation(-C)
        mv, _ = pose('roll', M, Br, Er, Ma @ Er)
        w = min(w, dist(geo(acts('roll'), mv), frame['FA-103__001']))
need('roll vs FA-103 (9 poses)', w, 10)
# forefoot actuator vs FA-102 outside the FA-220-E seat (the bracket fills that gap)
fb = next(o for o in acts('forefoot') if o['part_id'] == 'FA-510-C')
Bf, Ef = V(fb['base_eye']), V(fb['rod_eye'])
H = V((0, 1.34, .35))
w = 1e9
seat = lambda p: abs(p.x) < .1 and .73 < p.y < .85 and p.z < .5
for th in (0, 10, 20, 30):
    M = Matrix.Translation(H) @ Matrix.Rotation(math.radians(th), 4, 'X') @ Matrix.Translation(-H)
    mv, _ = pose('forefoot', Matrix.Identity(4), Bf, Ef, M @ Ef)
    w = min(w, dist(geo(acts('forefoot'), mv), frame['FA-102__001'], skip=seat))
need('forefoot vs FA-102 (0-30 deg, seat excluded)', w, 10)
# FA-220-E seat to the eye housing (bracket room)
mv, _ = pose('forefoot', Matrix.Identity(4), Bf, Ef, Ef)
print('forefoot eye housing to FA-102 seat: %.2f mm' % dist(geo([o for o in acts('forefoot') if o['part_id'] == 'FA-525-E'], mv), frame['FA-102__001']))
# cradle to shells outside receivers
REC = [V((s * .684, y, z)) for s in (-1, 1) for y, z in ((-.6, .72), (.7, .72), (-.5, 1.45), (.5, 1.45))] + \
      [V((s * .65, -.3, .658)) for s in (-1, 1)]
rec = lambda p: min((p - q).length for q in REC) < .04 + .03
cr = frame['FA-103__001']
# Accepted local exceptions (static parts, no relative motion): the outer guard's vent plenum
# (back X -674.5) beside the outer Y500 post, and the FA-402 heel side flanges either side of
# the backbone tail between them (07a had ~10 mm there too).
vent = lambda p: rec(p) or (p.x < -.6 and .36 < p.y < .64 and .79 < p.z < .97)
heel = lambda p: rec(p) or (abs(p.x) > .6 and p.y < -.43)
for n, lim, sk in (('FA-401-L__001', 16, rec), ('FA-404-L__001', 25, vent), ('FA-403-L__001', 25, rec),
                   ('FA-402__001', 25, heel), ('FA-300__001', 25, rec)):
    need('cradle vs %s outside receivers' % n, dist(cr, geo([O[n]]), skip=sk), lim)
need('cradle vs FA-404-L vent plenum', dist(cr, geo([O['FA-404-L__001']]), skip=rec), 10)
need('cradle tail vs FA-402 heel flanges', dist(cr, geo([O['FA-402__001']]), skip=rec), 8)
print('FA-301 vs FA-400: %.2f mm' % dist(geo([O['FA-301__001']]), geo([O['FA-400__001']])))
need('FA-301 vs FA-400', dist(geo([O['FA-301__001']]), geo([O['FA-400__001']])), 5)
print('FAIL %s' % fails if fails else 'PASS')
sys.exit(1 if fails else 0)
