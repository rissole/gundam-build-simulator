"""Checks for the 08a/08b Opus ankle hardware that the shared scripts don't cover (never saves).

  blender --background models/foot-fa02/foot-fa02.blend --python-exit-code 1 \
      -P models/foot-fa02/src/ankle_hardware_check.py

1 Seats and threads: every washer lies on its land (probe 0.5 mm under the seat hits the
  owner or the part it threads into) and every screw tip stays inside its tapped depth. The
  FA-222-B keeper screws (08b) stop >= 4 mm short of the inner ear face: their O12.4 x 30
  drills break through the 25 mm ears into the eye gap.
2 Envelope: |X| <= 570 (plate notch 590) and |Y| <= 405, except FA-208's spot-faced 30 lands
  and their recessed heads (<= 580).
3 Pulls fit_check can't do, in the brief's removal order (armour on, everything not yet
  removed in place): FA-220-A -Y 150 then +Z 1200; adapter + both FA-205 as one unit +Z
  1200; ring + both FA-204 as one unit +Z 1200.
4 Eye-pin service with armour off: pitch keepers, their screws and the pins straight -X 1200
  (A's through the O92 longeron port). Roll and forefoot sets (08b), actuators in place: screw,
  washer, keeper, pin along the withdrawal, >= 500 mm clear; E's pull -X 120 (clear of its ears)
  then lift +Z. C's set leaves along -axis (its pin is reversed); the roll branch FA-606__002,
  which crosses that path, is left out (it comes off first, as in 6).
5 Pitch actuator service with armour off (review 08a r1): A's pin set and B's bolts out, B riding
  on the rod eye. Tilt 0.74 deg about the base eye with a 7.7 mm slide along the actuator axis
  (B rises 12 mm off its 10 mm key, no Y motion), +160 along the axis, then +Z: clear >= 500 mm.
6 Roll actuator service with armour off, C's and D's pin sets and FA-606__002 out. Slide -Y 80,
  lift >= 500, then unbolt C, drop 15 and slide -Y 1200.
7 Forefoot actuator service with armour off, E's and F's pin sets, FA-606__003 and its clip out:
  lift >= 500, then each fork unbolted and lifted 1200.
World mm in reports. Exits 1 on any failure.
"""
import math, sys
import bpy
import numpy as np
from mathutils import Vector as V, Matrix
from mathutils.bvhtree import BVHTree

D, O = bpy.data, bpy.data.objects


def include(layer):
    layer.exclude = False
    for child in layer.children:
        include(child)


include(bpy.context.view_layer.layer_collection.children['context-actuators'])
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
fails = []


def need(label, ok, text=''):
    print('%-58s %s %s' % (label, text, 'ok' if ok else 'FAIL'), flush=True)
    if not ok:
        fails.append(label)


class Skin:
    def __init__(self, o):
        me = o.evaluated_get(dg).to_mesh()
        me.calc_loop_triangles()
        W = o.matrix_world
        self.p = np.array([tuple(W @ v.co) for v in me.vertices])
        self.t = [tuple(t.vertices) for t in me.loop_triangles]
        o.evaluated_get(dg).to_mesh_clear()
        self.lo, self.hi = self.p.min(0), self.p.max(0)
        self.tree = self.at(np.zeros(3))

    def at(self, off):
        return BVHTree.FromPolygons((self.p + off).tolist(), self.t, all_triangles=True)


def meshes(*cols):
    return [o for c in cols for o in D.collections[c].all_objects if o.type == 'MESH']


hw = meshes('ankle-hardware')
core = meshes('ankle-core')
mounts = meshes('ankle-mounts')
context = meshes('rear-frame', 'forefoot-frame', 'rear-fittings', 'junction-box')
shells = meshes('shells')
actuators = meshes('roll-actuator', 'forefoot-actuator')
S = {o.name: Skin(o) for o in hw + core + mounts + context + shells + actuators}
by_id = {o.name: o for o in hw + core + mounts}


def cast(names, p, d, far):
    best = (far, None)
    for n in names:
        h = S[n].tree.ray_cast(V(p), V(d).normalized(), far)
        if h[0] is not None and h[3] < best[0]:
            best = (h[3], n)
    return best


def root(o):
    while o.get('owner') in by_id and 'seat' in o:
        o = by_id[o['owner']]
    return o


# ---------------------------------------------------------------- 1 seats and threads
TAPS = {  # bolt kind -> (shank length m, threaded part's tap depth below its face m)
    'H-24060': .060, 'H-24070': .070, 'H-12030': .030}
WASHER_T = {'W-24': .004, 'W-12': .0025}
everything = [o.name for o in hw + core + mounts + context]
worst_seat, worst_tip = 0.0, 1.0
for w in [o for o in hw if o['part_id'] in WASHER_T]:
    seat, axis = V(w['seat']), V(w['axis'])
    side = axis.orthogonal().normalized() * (.017 if w['part_id'] == 'W-24' else .0095)   # on the washer ring
    worst = 0.0
    for k in range(4):
        q = Matrix.Rotation(k * 1.5708, 3, axis) @ side
        d, n = cast([x for x in everything if x != w.name], seat + q + axis * .0002, -axis, .0007)
        worst = max(worst, d - .0002 if n else 1)
    worst_seat = max(worst_seat, worst)
    if worst > .0005:
        print('  washer %s: %s under its seat' % (w.name, 'nothing' if worst == 1 else '%.2f mm' % (worst * 1000)))
need('%d washers on their lands' % len([o for o in hw if o['part_id'] in WASHER_T]), worst_seat < .0005,
     'worst %.2f mm' % (worst_seat * 1000))
for b in [o for o in hw if o['part_id'] in TAPS]:
    seat, axis = V(b['seat']), V(b['axis'])
    tip = seat + axis * WASHER_T['W-' + b['part_id'][2:4]] - axis * TAPS[b['part_id']]
    # the tip must be inside metal on both sides of the shank's radius... probe: the hole continues past it
    d, n = cast([x for x in everything if x != b.name and by_id.get(x) is not O.get(b['owner'])
                 and x != b['owner']], tip + axis * .0005, -axis, .1)
    margin = d - .0005 if n else None
    worst_tip = min(worst_tip, margin if margin is not None else 1)
    if margin is None or margin < .002:
        print('  %s tip at %s: hole bottom %s' % (b.name, tuple(round(c * 1000, 1) for c in tip),
                                                  'open' if margin is None else '%.1f mm on' % (margin * 1000)))
need('screw tips short of the hole bottom (>= 2 mm)', worst_tip >= .002, 'least %.1f mm' % (worst_tip * 1000))


def eye_frame(clevis):
    """Eye centre and withdrawal axis of an 08b clevis from its O40 and keeper-tap records."""
    h = list(O[clevis]['holes'])
    rec = [(V(h[i:i + 3]), V(h[i + 3:i + 6]), h[i + 6]) for i in range(0, len(h), 8)]
    eyes = [r for r in rec if abs(r[2] - .040) < 1e-4]
    tap = next(r for r in rec if abs(r[2] - .0124) < 1e-4)
    return (eyes[0][0] + eyes[1][0]) / 2, tap[1].normalized(), tap[0]


KEEPERS = {'003': ('H-12030__039', 'W-12__087'), '004': ('H-12030__040', 'W-12__088'),
           '005': ('H-12030__049', 'W-12__121'), '006': ('H-12030__050', 'W-12__122')}
least = 1.0
for n, (screw, _) in KEEPERS.items():
    centre, axis, tap = eye_frame('FA-220__' + n)
    b = O[screw]
    tip = V(b['seat']) + axis * WASHER_T['W-12'] - axis * TAPS['H-12030']
    u = (tap - centre) - axis * (tap - centre).dot(axis)
    side = u.normalized().cross(axis) * .009
    inner = min(cast(['FA-220__' + n], centre + u + k * side, axis, .1)[0] for k in (-1, 1))
    margin = (tip - centre).dot(axis) - inner
    least = min(least, margin)
    print('  %s tip %.1f into the %.1f mm ear, %.1f short of its inner face' % (
        screw, ((tap - centre).dot(axis) - (tip - centre).dot(axis)) * 1000, ((tap - centre).dot(axis) - inner) * 1000,
        margin * 1000))
need('FA-222-B keeper screw tips inside the ears (>= 4 mm)', least >= .004, 'least %.1f mm' % (least * 1000))

# ---------------------------------------------------------------- 2 envelope
stacks = [o for o in hw if root(o)['part_id'] in ('FA-202', 'FA-203', 'FA-204', 'FA-205', 'FA-206', 'FA-207', 'FA-208', 'FA-209')]
caps = [o for o in stacks if root(o)['part_id'] == 'FA-208']
cap_bolts = [o for o in caps if 'seat' in o]
rest = [o for o in stacks if o not in caps]
xmax = max(np.abs(S[o.name].p[:, 0]).max() for o in rest)
ymax = max(np.abs(S[o.name].p[:, 1]).max() for o in stacks)
need('pitch/roll stacks |X| <= 570 (FA-208 lands apart)', xmax <= .5701, '%.1f mm' % (xmax * 1000))
need('pitch/roll stacks |Y| <= 405', ymax <= .4051, '%.1f mm' % (ymax * 1000))
land = max(np.abs(S[n].p[:, 0]).max() for n in ('FA-208__001', 'FA-208__002'))
cb = max(np.abs(S[o.name].p[:, 0]).max() for o in cap_bolts)
need('FA-208 heads recessed in their 30 lands (<= 580)', cb < land <= .5801,
     'heads |X| %.1f, land faces %.1f mm' % (cb * 1000, land * 1000))
top = max(S[n].p[:, 2].max() for n in ('FA-208__001', 'FA-208__002'))
over = cast(['FA-103__001'], (.560, 0, top), (0, 0, 1), .2)
need('pitch cap top to the FA-103 overhang', over[0] > .008, 'cap top Z %.1f, %.1f mm free above' % (top * 1000, over[0] * 1000))

# ---------------------------------------------------------------- 3 pulls
SAMPLES = [0.1, *range(1, 91), *range(95, 301, 5), *range(310, 1201, 10)]


def sweep(unit, d, travel, obstacles, start=np.zeros(3)):
    d = np.array(d, float)
    for mm in [s for s in SAMPLES if s <= travel]:
        off = start + d * mm / 1000
        for m in unit:
            sk = S[m]
            for p in obstacles:
                q = S[p]
                if (sk.lo + off > q.hi).any() or (sk.hi + off < q.lo).any():
                    continue
                if sk.at(off).overlap(q.tree):
                    return p, mm
    return None


SEQ = ['FA-222-A', 'FA-221-A', 'FA-220-A', 'FA-209', 'FA-203', 'FA-220-D', 'FA-201', 'FA-205', 'FA-207',
       'FA-220-B', 'FA-208', 'FA-202', 'FA-206', 'FA-200', 'FA-204']


def removed_before(pid):
    k = SEQ.index(pid)
    return {o.name for o in hw + core if root(o).get('part_id') in SEQ[:k]}


fixed = [o.name for o in context + shells]


def present(pid, unit):
    own = {o.name for o in hw if 'seat' in o and root(o).name in unit}   # its fasteners come out first
    gone = removed_before(pid) | set(unit) | own
    return fixed + [o.name for o in hw + core if o.name not in gone]


obst = present('FA-220-A', ['FA-220__001'])
r1 = sweep(['FA-220__001'], (0, -1, 0), 150, obst)
r2 = sweep(['FA-220__001'], (0, 0, 1), 1200, obst, start=np.array((0, -.150, 0))) if not r1 else None
need('FA-220-A -Y 150 then +Z 1200', not r1 and not r2, 'hits %s at %g mm' % (r1 or r2) if (r1 or r2) else 'clear')
unit = ['FA-201__001', 'FA-205__001', 'FA-205__002']
r = sweep(unit, (0, 0, 1), 1200, present('FA-201', unit))
need('adapter + FA-205 x2 as a unit +Z 1200', not r, 'hits %s at %g mm' % r if r else 'clear')
unit = ['FA-200__001', 'FA-204__001', 'FA-204__002']
r = sweep(unit, (0, 0, 1), 1200, present('FA-200', unit))
need('ring + FA-204 x2 as a unit +Z 1200', not r, 'hits %s at %g mm' % r if r else 'clear')

# ---------------------------------------------------------------- 4 eye-pin service, armour off
print('pitch eye pins, armour off (shells out), straight -X 1200 mm:')
base = [o.name for o in context] + [o.name for o in hw + core]
order = ['H-12030__029', 'W-12__053', 'FA-222__001', 'FA-221__001', 'H-12030__030', 'W-12__054', 'FA-222__002', 'FA-221__002']
gone = set()
for n in order:
    r = sweep([n], (-1, 0, 0), 1200, [x for x in base if x not in gone and x != n])
    need('  %s -X 1200 (armour off)' % n, not r, 'hits %s at %g mm' % r if r else 'clear')
    gone.add(n)
eye = V((-.540, .850, .540))
reach = max(np.hypot(S[n].p[:, 1] - eye.y, S[n].p[:, 2] - eye.z).max()
            for n in ('FA-221__001', 'FA-222__001', 'H-12030__029', 'W-12__053'))
port = min(cast(['FA-103__001'], (-.655, eye.y, eye.z), (0, math.cos(a), math.sin(a)), .1)[0]
           for a in [k * math.pi / 8 for k in range(16)])
need('A pin set passes the longeron port', reach < port, 'reaches r %.1f, port r %.1f mm' % (reach * 1000, port * 1000))
print('roll and forefoot eye pins, armour off, actuators in place:')
base = [o.name for o in context + hw + core + mounts + actuators]
gone = set()
for n, (screw, washer) in KEEPERS.items():
    centre, axis, _ = eye_frame('FA-220__' + n)
    for part in (screw, washer, 'FA-222__' + n, 'FA-221__' + n):
        obst = [x for x in base if x not in gone and x != part]
        if n == '005':             # E: clear of its ears (pin tip 52.5 past the eye), then lift
            r = sweep([part], axis, 120, obst)
            r2 = None if r else sweep([part], (0, 0, 1), 1200, obst, start=np.array(axis * .120))
            ok = not r and (not r2 or r2[1] >= 500)
            text = ('-X hits %s at %g mm' % r) if r else ('then +Z hits %s at %g mm' % r2 if r2 else 'clear')
            need('  %s -X 120 then +Z (>= 500)' % part, ok, text)
        else:
            r = sweep([part], axis, 1200, obst)
            need('  %s along %s (>= 500)' % (part, tuple(round(c, 3) for c in axis)), not r or r[1] >= 500,
                 'hits %s at %g mm' % r if r else 'clear 1200')
        gone.add(part)

# ---------------------------------------------------------------- 5 pitch actuator service, armour off
UNIT = meshes('pitch-actuator_base', 'pitch-actuator_rod') + [O[n] for n in (
    'FA-220__002', 'FA-221__002', 'FA-222__002', 'H-12030__030', 'W-12__054')]
OUT = {'FA-221__001', 'FA-222__001', 'H-12030__029', 'W-12__053', 'H-24070__015', 'H-24070__016',
       'W-24__025', 'W-24__026', 'FA-606__001'}
names = {o.name for o in UNIT} | OUT
ENV = {o.name: o for o in meshes('rear-frame', 'forefoot-frame', 'rear-fittings', 'junction-box', 'harnesses',
                                 'ankle-core', 'ankle-hardware', 'ankle-mounts', 'lg01_calf', 'roll-actuator_base',
                                 'roll-actuator_rod', 'forefoot-actuator_base', 'forefoot-actuator_rod')
       if o.name not in names}


def pack(objs):
    vs, fs, own, n = [], [], [], 0
    for o in objs:
        me = o.evaluated_get(dg).to_mesh()
        W = np.array(o.matrix_world)
        v = np.array([tuple(x.co) for x in me.vertices])
        vs.append(v @ W[:3, :3].T + W[:3, 3])
        for p in me.polygons:
            fs.append(tuple(i + n for i in p.vertices))
            own.append(o.name)
        n += len(me.vertices)
        o.evaluated_get(dg).to_mesh_clear()
    return np.vstack(vs), fs, own


uv, uf, uo = pack(UNIT)
ev, ef, eo = pack(ENV.values())
T_env = BVHTree.FromPolygons(ev.tolist(), ef)
bar = next(o for o in UNIT if o.get('part_id') == 'FA-510-A')
Pe, Re = V(bar['base_eye']), V(bar['rod_eye'])
U = (Re - Pe).normalized()


def touching(M, uv=uv, uf=uf, uo=uo, eo=eo, T_env=T_env):
    m = np.array(M)
    t = BVHTree.FromPolygons((uv @ m[:3, :3].T + m[:3, 3]).tolist(), uf)
    return {(uo[i], eo[j]) for i, j in t.overlap(T_env)}


def swing(deg):
    return Matrix.Translation(Pe) @ Matrix.Rotation(math.radians(deg), 4, 'X') @ Matrix.Translation(-Pe)


rise = .012                                  # B's key is 10 deep
a = rise * abs(U.y)                     # vertical lift = a along the swing normal + b along U
b = rise * U.z
beta = -math.degrees(a / (Re - Pe).length)
steps = [(beta * k / 12, U * b * k / 12) for k in range(1, 13)]
steps += [(beta, U * (b + .160 * k / 32)) for k in range(1, 33)]
lift = [(beta, U * (b + .160) + V((0, 0, k / 100))) for k in range(1, 121)]
h0 = touching(Matrix.Identity(4))
blocked = None
for i, (bt, d) in enumerate(steps):
    h = touching(Matrix.Translation(d) @ swing(bt)) - (h0 if i < 2 else set())
    if h:
        blocked = (i, sorted(h)[:3])
        break
clear = 0
if not blocked:
    for bt, d in lift:
        h = touching(Matrix.Translation(d) @ swing(bt))
        if h:
            print('  lift stops at %d mm: %s' % (round(d.z * 1000), sorted(h)[:3]))
            break
        clear = round(d.z * 1000)
need('pitch actuator out with B: key lift (tilt %.2f deg, slide %.1f), +u 160' % (beta, b * 1000),
     not blocked, 'blocked at step %d by %s' % blocked if blocked else 'clear')
need('  then +Z (>= 500 mm)', not blocked and clear >= 500, '%d mm clear' % clear)
# ---------------------------------------------------------------- 6 roll actuator and C, armour off
# Leave pitch, forefoot and their plumbing installed. Release the roll
# branch, both eye pins and their retainers. The C bolts come off after R.
roll = meshes('roll-actuator')
clevis = O['FA-220__003']
fixed = meshes('rear-frame', 'forefoot-frame', 'rear-fittings', 'junction-box', 'harnesses',
               'ankle-core', 'ankle-hardware', 'ankle-mounts', 'lg01_calf',
               'forefoot-actuator', 'pitch-actuator')
PIN_SETS = {n: {'FA-221__' + n, 'FA-222__' + n, *KEEPERS[n]} for n in KEEPERS}
fixed = [o for o in fixed if o.name != 'FA-606__002' and o != clevis
         and o.name not in PIN_SETS['003'] | PIN_SETS['004']]


def walk(label, unit, neighbours, legs):
    uv, uf, uo = pack(unit)
    ev, ef, eo = pack(neighbours)
    T_env = BVHTree.FromPolygons(ev.tolist(), ef)
    pos = V((0, 0, 0))
    for direction, distance, required in legs:
        clear = 0
        for mm in [s for s in SAMPLES if s <= distance]:
            hits = touching(Matrix.Translation(pos + direction * (mm / 1000)), uv, uf, uo, eo, T_env)
            if hits:
                break
            clear = mm
        need(label + ' ' + str(tuple(direction)), clear >= required,
             '%g mm clear' % clear + (' then %s' % sorted(hits)[:3] if hits else ''))
        if clear < distance:
            return clear >= required
        pos += direction * (distance / 1000)
    return True


back, up = V((0, -1, 0)), V((0, 0, 1))
if walk('roll actuator', roll, fixed + [clevis], [(back, 80, 80), (up, 1200, 500)]):
    walk('C', [clevis], [o for o in fixed if root(o) != clevis], [(-up, 15, 15), (back, 1200, 1200)])
# ---------------------------------------------------------------- 7 forefoot service
# Pull the unpinned cylinder with both forks still bolted, then release
# each mounting pair separately. Retain the pitch and roll branches.
forks = [O['FA-220__005'], O['FA-220__006']]
fixed = meshes('rear-frame', 'forefoot-frame', 'rear-fittings', 'junction-box', 'harnesses',
               'ankle-core', 'ankle-hardware', 'ankle-mounts', 'lg01_calf',
               'pitch-actuator', 'roll-actuator')
fixed = [o for o in fixed if o.name not in ('FA-606__003', 'FA-607__012')
         and o.name not in PIN_SETS['005'] | PIN_SETS['006']]
if walk('forefoot actuator', meshes('forefoot-actuator'), fixed, [(up, 1200, 500)]):
    for fork in forks:
        walk(fork['part_id'], [fork], [o for o in fixed if root(o) != fork], [(up, 1200, 1200)])
print('FAIL %s' % fails if fails else 'PASS')
sys.exit(1 if fails else 0)
