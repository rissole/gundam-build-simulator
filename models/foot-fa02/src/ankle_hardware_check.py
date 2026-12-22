"""Checks for the 08a Opus ankle hardware that the shared scripts don't cover (never saves).

  blender --background models/foot-fa02/foot-fa02.blend --python-exit-code 1 \
      -P models/foot-fa02/src/ankle_hardware_check.py

1 Seats and threads: every washer lies on its land (probe 0.5 mm under the seat hits the
  owner or the part it threads into) and every screw tip stays inside its tapped depth.
2 Envelope: |X| <= 570 (plate notch 590) and |Y| <= 405, except the pitch-cap bolt heads
  (reported against the notch and the spec's 595 hardware limit).
3 Pulls fit_check can't do, in the brief's removal order (armour on, everything not yet
  removed in place): FA-220-A -Y 150 then +Z 1200; adapter + both FA-205 as one unit +Z
  1200; ring + both FA-204 as one unit +Z 1200.
4 Pitch eye-pin service with armour off: pins -X; keepers and their screws -X (A's leave
  through the O76 longeron bore, which they can't do with the tap 32 below the pin axis).
World mm in reports. Exits 1 on a failure in 1-3 (4 reports the known A-keeper limit).
"""
import sys
import bpy
import numpy as np
from mathutils import Vector as V, Matrix
from mathutils.bvhtree import BVHTree

D, O = bpy.data, bpy.data.objects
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
context = meshes('rear-frame', 'forefoot-frame', 'rear-fittings', 'junction-box')
shells = meshes('shells')
S = {o.name: Skin(o) for o in hw + core + context + shells}
by_id = {o.name: o for o in hw + core}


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
everything = [o.name for o in hw + core + context]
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

# ---------------------------------------------------------------- 2 envelope
stacks = [o for o in hw if root(o)['part_id'] in ('FA-202', 'FA-203', 'FA-204', 'FA-205', 'FA-206', 'FA-207', 'FA-208', 'FA-209')]
cap_bolts = [o for o in stacks if o.get('owner', '').startswith('FA-208')]
rest = [o for o in stacks if o not in cap_bolts]
xmax = max(np.abs(S[o.name].p[:, 0]).max() for o in rest)
ymax = max(np.abs(S[o.name].p[:, 1]).max() for o in stacks)
need('pitch/roll stacks |X| <= 570 (pitch-cap bolts apart)', xmax <= .5701, '%.1f mm' % (xmax * 1000))
need('pitch/roll stacks |Y| <= 405', ymax <= .4051, '%.1f mm' % (ymax * 1000))
cb = max(np.abs(S[o.name].p[:, 0]).max() for o in cap_bolts)
need('pitch-cap bolt heads inside the plate notch 590 / spec 595', cb <= .590, '|X| %.1f mm (proud)' % (cb * 1000))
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
    print('  %-14s %s' % (n, 'clear' if not r else 'hits %s at %g mm' % r))
    if n.startswith('FA-221'):
        need('%s -X past the outer guard (armour off)' % n, not r, 'hits %s at %g mm' % r if r else 'clear')
    gone.add(n)
# A's pin head and keeper against the O76 bore (r 38) through the longeron
eye = V((-.540, .850, .540))
for n in ('FA-221__001', 'FA-222__001', 'H-12030__029', 'W-12__053'):
    p = S[n].p
    rr = np.hypot(p[:, 1] - eye.y, p[:, 2] - eye.z).max()
    print('  %-14s max radius about the A pin axis %.1f mm (bore 38, brief 36)' % (n, rr * 1000))
d, hit = cast(['FA-103__001'], (S['H-12030__029'].p[:, 0].min() - .0001, .850, .508 - .0095), (-1, 0, 0), .1)
print('  A keeper screw head (flat down, r 41.5) to the longeron along -X: %.1f mm' % (d * 1000))
print('FAIL %s' % fails if fails else 'PASS')
sys.exit(1 if fails else 0)
