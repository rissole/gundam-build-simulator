"""Checks for the 07c wiring fix (wiring_fix.py, pitch_plug_fix.py). Exits 1 on a miss.

  blender --background models/foot-fa02/foot-fa02.blend --python-exit-code 1 \
      -P models/foot-fa02/src/wiring_check.py
Reads the actuators from actuators.blend read-only and the harness centrelines from the
blend's wiring_routes.json text block. Distances in mm (vertex + face-centre samples to
BVHs, both ways; overlap from BVH triangle tests). Flexed runs are rebuilt as a dense tube
(10 mm stations, harness radius) on the flexed centreline; the plugs and elbows at either
end keep their mesh and move rigidly with their end.

1 Pitch branch flex, pitch -20..+20 step 5: free run from clip 3 to the plug turns with the
  actuator body about the base pin (smoothstep weight along the run). >= 10 to the plate,
  frame (cradle, rails, outrigger) and sole, >= 10 to actuator parts other than FA-530.
2 Roll branch flex, pitch -20..+20 step 5 x roll -10/0/+10: clip 5 -> clip 6 blends the ring
  rotation in; past clip 6 it rides the ring and blends the roll body's turn toward the
  socket. >= 10 to cradle, plate, heel cover, ring, adapter, roll actuator (socket end
  excluded within 70 mm) and the pitch actuator.
3 Parked shin plug >= 10 from the LG-01 shin beam.
4 Junction box service pull, armour off, plugs out, reverse build order: each part along its
  withdrawal against everything still in place (frame, fittings, clips, actuators, ring,
  adapter), then the released box as a unit.
"""
import bpy, json, math, sys
from pathlib import Path
from mathutils import Vector as V, Matrix, Quaternion
from mathutils.bvhtree import BVHTree

HERE = Path(__file__).resolve().parents[1]
D = bpy.data
O = D.objects
def include(layer):
    layer.exclude = False
    for child in layer.children:
        include(child)


include(bpy.context.view_layer.layer_collection.children['context-actuators'])
actuator_collections = D.collections['context-actuators'].children
bpy.context.view_layer.update()
ACT = {c.name.split('-')[0]: [o for o in c.all_objects if o.type == 'MESH'] for c in actuator_collections}
ROUTES = json.loads(D.texts['wiring_routes.json'].as_string())
C = V((0, 0, 1))
fails = []


def geo(objs, M=lambda o: Matrix.Identity(4), vmap=None):
    pts, fs, smp = [], [], []
    for o in objs:
        W = M(o) @ o.matrix_world
        n = len(pts)
        vv = [W @ v.co for v in o.data.vertices]
        if vmap:
            vv = [vmap(p) for p in vv]
        pts.extend(vv)
        fs.extend([n + i for i in p.vertices] for p in o.data.polygons)
        smp.extend(sum((vv[i] for i in p.vertices), V()) / len(p.vertices) for p in o.data.polygons)
    return BVHTree.FromPolygons(pts, fs), pts + smp


def dist(a, b, skip=None, cut=.12):
    ta, pa = a
    tb, pb = b
    ov = ta.overlap(tb)
    if ov and not skip:
        return 0.
    best = cut
    for p, t in [(q, tb) for q in pa] + [(q, ta) for q in pb]:
        if skip and skip(p):
            continue
        h = t.find_nearest(p, best)
        if h[0] is not None and h[3] < best:
            best = h[3]
    return best * 1000


def need(label, value, limit):
    ok = value >= limit - .01
    shown = '  >120' if value >= 119.99 else '%6.1f' % value
    print('%-62s %s mm (>= %g) %s' % (label, shown, limit, 'ok' if ok else 'FAIL'))
    if not ok:
        fails.append(label)


def smooth(t):
    t = min(1., max(0., t))
    return t * t * (3 - 2 * t)


def station(route):
    """Map a mm point to its arc station on the route centreline."""
    q = [V(p) for p in route['points']]

    def f(p):
        best, L, out = 1e9, 0, 0
        for a, b in zip(q, q[1:]):
            t = (b - a)
            l = t.length
            t = t / l
            s = max(0, min(l, t.dot(p - a)))
            d = (a + t * s - p).length
            if d < best:
                best, out = d, L + s
            L += l
        return out
    return f


def dense(route, step=10):
    q = [V(p) for p in route['points']]
    out, L = [(q[0], 0.)], 0.
    for a, b in zip(q, q[1:]):
        l = (b - a).length
        n = max(1, math.ceil(l / step))
        for i in range(1, n + 1):
            out.append((a.lerp(b, i / n), L + l * i / n))
        L += l
    return out


def flexed(harn, route, flex):
    """geo() of the harness under flex(p_metres, station_mm): dense tube + rigid end fittings."""
    st = station(route)
    end = route['length']
    W = harn.matrix_world
    me = harn.data
    S = [st(W @ v.co * 1000) for v in me.vertices]
    ends = [p for p in me.polygons if all(S[i] < 1 or S[i] > end - 1 for i in p.vertices)]
    used = sorted({i for p in ends for i in p.vertices})
    remap = {i: k for k, i in enumerate(used)}
    pts = [flex(W @ me.vertices[i].co, S[i]) for i in used]
    fs = [[remap[i] for i in p.vertices] for p in ends]
    smp = [sum((pts[remap[i]] for i in p.vertices), V()) / len(p.vertices) for p in ends]
    # dense tube
    r = route['radius'] / 1000
    cl = [(flex(p / 1000, s), s) for p, s in dense(route)]
    u = V((1, 0, 0))
    n = 12
    base = len(pts)
    for j, (c, s) in enumerate(cl):
        t = ((c - cl[j - 1][0]).normalized() if j else V()) + ((cl[j + 1][0] - c).normalized() if j + 1 < len(cl) else V())
        t.normalize()
        if abs(t.dot(u)) > .999:
            u = t.orthogonal().normalized()
        h = t.cross(u).normalized()
        u = h.cross(t).normalized()
        for i in range(n):
            a = i * 2 * math.pi / n
            pts.append(c + r * (u * math.cos(a) + h * math.sin(a)))
        if j:
            for i in range(n):
                k = base + j * n + i
                l = base + j * n + (i + 1) % n
                fs.append([k - n, l - n, l, k])
                smp.append((pts[k - n] + pts[l - n] + pts[l] + pts[k]) / 4)
    return BVHTree.FromPolygons(pts, fs), pts + smp


def ring_m(phi):
    return Matrix.Translation(C) @ Matrix.Rotation(math.radians(-phi), 4, 'X') @ Matrix.Translation(-C)


def pose(objs, Mbase, B, E0, E1):
    """Actuator pose: rigid base Mbase, then rod extended to E1. Returns (mapper, body turn quaternion)."""
    b1 = Mbase @ B
    r0 = Mbase.to_3x3() @ (E0 - B)
    r1 = E1 - b1
    q = r0.rotation_difference(r1)
    R = Matrix.Translation(b1) @ q.to_matrix().to_4x4() @ Matrix.Translation(-b1) @ Mbase
    Rr = Matrix.Translation(r1.normalized() * (r1.length - r0.length)) @ R
    return (lambda o: Rr if o['motion_group'].endswith('rod') else R), q


def eyes(fam):
    b = next(o for o in ACT[fam] if o['part_id'].startswith('FA-510'))
    return V(b['base_eye']), V(b['rod_eye'])


frame = [O[n] for n in ('FA-103__001', 'FA-100__001', 'FA-100__002', 'FA-101__001', 'FA-102__001')]
# 08a/08b Opus hardware and the 08b mounts by motion: rear joins the frame, ring/adapter ride with
# their parts; the forefoot ones (F, its pin set and bolts) join the frame at neutral toe (no branch
# runs to the forefoot here).
HW = [o for o in D.collections['ankle-hardware'].objects if o.type == 'MESH'] if 'ankle-hardware' in D.collections else []
MOUNTS = [o for o in D.collections['ankle-mounts'].objects if o.type == 'MESH'] if 'ankle-mounts' in D.collections else []
HW_REAR, HW_RING, HW_ADAPTER, HW_FORE = ([o for o in HW + MOUNTS if o['motion_group'] == g]
                                         for g in ('rear', 'ring', 'adapter', 'forefoot'))
plate = O['FA-401-L__001']
G_plate = geo([plate])
G_cradle = geo([O['FA-103__001']])
G_frame = geo(frame + HW_REAR + HW_FORE)
G_sole = geo([O['FA-300__001']])

# ---------------------------------------------------------------- 1 pitch branch
Bp, Ep = eyes('pitch')
harn = O['FA-606__001']
rt = ROUTES['FA-606-A']
s3, sE = rt['stations'][2], rt['length']
worst = {}
for phi in range(-20, 21, 5):
    mv, q = pose(ACT['pitch'], Matrix.Identity(4), Bp, Ep, ring_m(phi) @ Ep)
    axis, ang = q.to_axis_angle()

    def flex(p, s, axis=axis, ang=ang):
        w = smooth((s - s3) / (sE - s3))
        return Matrix.Translation(Bp) @ Matrix.Rotation(ang * w, 4, axis) @ Matrix.Translation(-Bp) @ p
    g = flexed(harn, rt, flex)
    act_body = geo([o for o in ACT['pitch'] if o['part_id'] != 'FA-530'], mv)
    for name, other in (('plate', G_plate), ('frame', G_frame), ('sole', G_sole), ('actuator (not FA-530)', act_body)):
        d = dist(g, other)
        if d < worst.get(name, (1e9,))[0]:
            worst[name] = (d, phi)
    plugbox = geo([o for o in ACT['pitch'] if o['part_id'] == 'FA-530'], mv)
    d = dist(plugbox, G_plate)
    if d < worst.get('FA-530 socket vs plate', (1e9,))[0]:
        worst['FA-530 socket vs plate'] = (d, phi)
for name, (d, phi) in worst.items():
    label = 'pitch socket FA-530 vs plate' if name.startswith('FA-530') else 'pitch branch vs ' + name
    need('%s (worst %+d deg)' % (label, phi), d, 10)

# ---------------------------------------------------------------- 2 roll branch
Br, Er = eyes('roll')
harn = O['FA-606__002']
rt = ROUTES['FA-606-B']
s5, s6, sE = rt['stations'][1], rt['stations'][2], rt['length']
sock = V((.426549, -.45, 1.083095))
ring, adapter = O['FA-200__001'], O['FA-201__001']
static = {'cradle': G_cradle, 'plate': G_plate, 'heel cover': geo([O['FA-402__001']])}
if HW_REAR:
    static['rear ankle hardware and mounts'] = geo(HW_REAR)
worst = {}
for phi in range(-20, 21, 5):
    for rho in (-10, 0, 10):
        M = ring_m(phi)
        Ma = M @ Matrix.Translation(C) @ Matrix.Rotation(math.radians(rho), 4, 'Y') @ Matrix.Translation(-C)
        mv, q = pose(ACT['roll'], M, Br, Er, Ma @ Er)
        # roll body turn in the ring frame (pose without pitch), blended toward the socket
        _, qr = pose(ACT['roll'], Matrix.Identity(4), Br, Er,
                     Matrix.Translation(C) @ Matrix.Rotation(math.radians(rho), 4, 'Y') @ Matrix.Translation(-C) @ Er)

        def flex(p, s, M=M, qr=qr, phi=phi):
            if s <= s5:
                return p
            if s < s6:
                w = smooth((s - s5) / (s6 - s5))
                return Matrix.Translation(C) @ Matrix.Rotation(math.radians(-phi * w), 4, 'X') @ Matrix.Translation(-C) @ p
            w = smooth((s - s6) / (sE - s6))
            R = Quaternion().slerp(qr, w).to_matrix().to_4x4()
            return M @ Matrix.Translation(Br) @ R @ Matrix.Translation(-Br) @ p
        g = flexed(harn, rt, flex)
        near_sock = lambda p, M=M: (p - (M @ sock)).length < .07
        others = dict(static)
        others['ring'] = geo([ring] + HW_RING, lambda o, M=M: M)
        others['adapter'] = geo([adapter] + HW_ADAPTER, lambda o, Ma=Ma: Ma)
        others['pitch actuator'] = geo(ACT['pitch'], pose(ACT['pitch'], Matrix.Identity(4), Bp, Ep, M @ Ep)[0])
        for name, other in others.items():
            d = dist(g, other)
            if d < worst.get(name, (1e9,))[0]:
                worst[name] = (d, phi, rho)
        d = dist(g, geo(ACT['roll'], mv), skip=near_sock)
        if d < worst.get('roll actuator (socket end excluded)', (1e9,))[0]:
            worst['roll actuator (socket end excluded)'] = (d, phi, rho)
for name, (d, phi, rho) in worst.items():
    need('roll branch vs %s (worst %+d / %+d deg)' % (name, phi, rho), d, 10)

# ---------------------------------------------------------------- 3 shin plug
need('main harness (parked shin plug) vs LG-01 shin beam',
     dist(geo([O['FA-605__001']]), geo([O['LG-100.structural-shin-beam.01 Structural shin beam']])), 10)

# ---------------------------------------------------------------- 4 service pull
jb = list(D.collections['junction-box'].objects)
mounts = [o for o in D.collections['rear-fittings'].objects if o.get('owner') == 'FA-600__001']
context = [o for c in ('rear-frame', 'forefoot-frame', 'rear-fittings') for o in D.collections[c].objects if o.type == 'MESH' and o not in mounts]
context += [o for o in D.collections['harnesses'].objects if o['part_id'][:2] in ('FA',) and o['part_id'] == 'FA-607'] + \
    [o for o in D.collections['harnesses'].objects if o.get('owner', '').startswith('FA-607')]
context += ACT['pitch'] + ACT['roll'] + ACT['forefoot'] + [ring, adapter] + HW + MOUNTS
G_ctx = geo(context)
by = {o.name: o for o in jb + mounts}
SEQ = [['H-12040__%d' % i for i in range(3005, 3009)], ['W-12__%d' % i for i in range(3025, 3029)], ['FA-601__001'], ['FA-602__001'],
       ['H-12040__%d' % i for i in range(3001, 3005)], ['W-12__%d' % i for i in range(3021, 3025)], ['FA-603__001'],
       ['FA-604__%03d' % i for i in range(1, 5)], ['H-12040__%d' % i for i in range(3009, 3013)], ['W-12__%d' % i for i in range(3029, 3033)],
       ['FA-600__001']]


def pull(o, remaining, travel):
    d = V(o['withdrawal']).normalized()
    others = geo([r for r in remaining if r is not o])
    t = .1
    while t <= travel:
        g = geo([o], lambda _o, t=t: Matrix.Translation(d * t / 1000))
        if g[0].overlap(G_ctx[0]) or g[0].overlap(others[0]):
            return t
        t += 5 if t > 1 else 4.9
    return None


# the released box as a unit first (plugs out, mount screws out, everything else in place)
d = V((0, 0, 1))
hit = next((t for t in range(1, 801, 10) if geo(jb, lambda o, t=t: Matrix.Translation(d * t / 1000))[0].overlap(G_ctx[0])), None)
print('box as a unit +Z (mount screws out): %s' % ('clear 800 mm' if hit is None else 'hits at %d mm' % hit))
if hit is not None:
    fails.append('box unit')
remaining = jb + mounts
clear = 0
for step in SEQ:
    for name in step:
        o = by[name]
        travel = 150 if name[:2] in ('H-', 'W-') or name.startswith('FA-604') else 400
        hit = pull(o, remaining, travel)
        clear += hit is None
        if hit is not None:
            print('  service pull %s along %s: hits at %.1f mm' % (name, tuple(round(c, 2) for c in o['withdrawal']), hit))
            fails.append('pull ' + name)
        remaining = [r for r in remaining if r is not o]
print('service pull, armour off, reverse build order: %d/%d clear (hardware 150 mm, parts 400 mm)' % (clear, sum(map(len, SEQ))))
print('FAIL %s' % fails if fails else 'PASS')
sys.exit(1 if fails else 0)
