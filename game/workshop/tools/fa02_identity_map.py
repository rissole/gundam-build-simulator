"""FA-01 -> FA-02 foot identity map (design/game/fa02-identity-switch-plan.md §1).

    python3 game/workshop/tools/fa02_identity_map.py [--check | --audit]

Builds models/foot-fa02/identity-map.csv from the FA-01 manifest
(models/foot-fa01/output/parts-manifest.json) and the node extras of the
FA-02 GLBs in FOOT_GLBS (models/foot-fa02/output/): the frame, shells and
actuators, plus each model GLB listed in ACCEPTED_MODEL_GLBS. A model GLB
that is present but not listed is ignored, with a one-line note.

--check (routine, through tests/test_foot_sources.py) is the pending-id
contract, since every model GLB was accepted (Phase 5, 2026-12-23): the
checked-in table is the id contract. Every id a FOOT_GLBS GLB supplies is in
it once, in the GLB its row names, with its row's owner and stack partner; no
row's id is missing from its GLB; and the ids no GLB supplies yet are exactly
STILL_PENDING, drawn by pending.glb. It doesn't read the FA-01 manifest.

--audit is the transition audit the routine check ran until Phase 5: it
rebuilds the table in memory from the FA-01 manifest, runs the asserts below
and fails if the checked-in table differs. A run without a flag rebuilds and
writes the table.

Rules, in order (plan §1):
- pending: the ankle core, clevises, pins, keepers and stops FA-02 has not
  modelled, and every fastener they own, keep their FA-01 ids. Their `glb` is
  the model GLB that will supply them (plan §2), or pending.glb.
- same: same id, same part.
- plate-position: FA-107 nut plates by rail side and Y station.
- clip-harness: FA-607 clips by harness, in route order; FA-02's from
  models/foot-fa02/src/wiring_fix.py `ORDER`, FA-01's from the clip labels.
- letter-swap: FA-524 halves by function (clearance or threaded), FA-529
  gaskets by end (rear or front). Pitch FA-529 comes out `same`.
- renamed: FA-401/403/404 -> FA-401-L/403-L/404-L.
- sleeve-hole: FA-305 sleeves follow their pad bolt's hole.
- collar-stack: FA-405 collars follow the shell screw stack whose axis they
  lie on (FA-02 collars share that stack's owner).
- Hardware goes by stack, holes first: an FA-01 bolt and its washer
  (`paired_instance_id`) map to one FA-02 bolt-and-washer stack (one owner,
  seats <= 10 mm apart, axes parallel), and the two fasteners follow it.
  - same: both ids exist in FA-02 and form one stack there.
  - stack-owner: the FA-01 owner, after the part rules above (and FA-517 ->
    FA-518 for the nut-to-rod screws), owns the FA-02 stack.
  - stack-twin: FA-01's ownerless roll and forefoot fasteners take their pitch
    twin's FA-02 owner (twin by use and rank), carried to the twin part of the
    same family and role in their own actuator.
  Within one (owner, bolt kind, washer kind) group, stacks pair by nearest
  hole (least total distance): the washer position (FA-01) against the washer
  seat (FA-02), in the actuator's frame for actuator fasteners, in foot space
  otherwise.

Columns: fa01_uid, fa02_id, rule, owner (FA-02 owner of a fastener, or of a
captive collar), partner (the other half of a fastener stack), glb, and
residual_mm: millimetres from the FA-01 manifest position to the FA-02 seat
(hardware) or bounds centre (parts); blank for pending ids.

The generators don't read this table: it is the transition audit, the guide
for test fixtures and the model runs' id contract (plan §1-2).
"""
import argparse
import ast
import csv
import io
import json
import math
import struct
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
MANIFEST = ROOT / 'models/foot-fa01/output/parts-manifest.json'
FA02_OUTPUT = ROOT / 'models/foot-fa02/output'
WIRING_FIX = ROOT / 'models/foot-fa02/src/wiring_fix.py'
MAP_CSV = ROOT / 'models/foot-fa02/identity-map.csv'
COLUMNS = ['fa01_uid', 'fa02_id', 'rule', 'owner', 'partner', 'glb', 'residual_mm']

# The accepted FA-02 GLBs, and the model GLBs that replace the pending ids
# (plan §2: 08a Astra core, 08b Astra mounts, the Opus passes' hardware).
ACCEPTED_GLBS = ['foot-fa02-frame.glb', 'foot-fa02-shells.glb', 'foot-fa02-actuators.glb']
MODEL_GLBS = ['foot-fa02-core.glb', 'foot-fa02-mounts.glb', 'foot-fa02-hardware.glb']
# Model GLBs accepted into the foot's sources. A model run commits its GLB
# before review; until a reviewed commit adds it here and reruns
# author_foot_sources.py, every check ignores it (plan §2 "When a model lands").
ACCEPTED_MODEL_GLBS = ['foot-fa02-core.glb', 'foot-fa02-mounts.glb', 'foot-fa02-hardware.glb']
assert set(ACCEPTED_MODEL_GLBS) <= set(MODEL_GLBS), ACCEPTED_MODEL_GLBS
FOOT_GLBS = ACCEPTED_GLBS + ACCEPTED_MODEL_GLBS
PENDING_GLB = 'pending.glb'
# The pending ids no model GLB supplies (plan §2): the leg-owned shin flange
# washers and bolts, which wait for a leg-owned Opus pass. Every other pending
# id is modelled since Phase 5 (08b accepted, 2026-12-23).
STILL_PENDING = {f'H-36090__{n:03d}' for n in range(1, 5)} | {f'W-36__{n:03d}' for n in range(21, 25)}

# Plan §1 "Pending, ids kept": these parts and every fastener they own.
PENDING_PARTS = {'FA-200', 'FA-201', 'FA-202', 'FA-203', 'FA-204', 'FA-205', 'FA-206', 'FA-207',
                 'FA-208', 'FA-209', 'FA-220', 'FA-221', 'FA-222', 'FA-230'}
# Plan §2 "Who models what": 08a Astra (core) and 08b Astra (mounts) parts;
# the other pending parts and the hardware of all of them come from the Opus
# passes (hardware), except the leg-owned shin flange set, which stays pending.
CORE_IDS = {'FA-200__001', 'FA-201__001', 'FA-220__001', 'FA-220__002', 'FA-220__004'}
MOUNTS_IDS = {'FA-220__003', 'FA-220__005', 'FA-220__006'} | {f'FA-230__{n:03d}' for n in range(1, 7)}
LEG_OWNED_USE = 'Shin flange'
# FA-01's nut-to-rod screws are owned by FA-517; FA-02's by FA-518.
OWNER_MOVES = {'Travelling nut to output rod': ('FA-517', 'FA-518')}
RENAMED = {'FA-401': 'FA-401-L', 'FA-403': 'FA-403-L', 'FA-404': 'FA-404-L'}
KINDS = {'H-12050-C': 'S-12050'}   # FA-01 shell screw -> FA-02 captive screw
# FA-01 collar halves by function: the pitch titles name half 1 the receiver
# (threaded) half and half 2 the clearance half (author_pitch_actuator.py
# `shared_titles`); FA-01 labels all three actuators the same way.
FA01_COLLAR_FUNCTION = {'half 1': 'threaded', 'half 2': 'clearance'}
# FA-01 eyes in foot mm (base, rod). Pitch: author_pitch_actuator.py OLD_EYE and
# ROD_EYE. Roll: 06b moved no eye. Forefoot: FA-02's less 140 Y (the forefoot
# line moved +140 Y with H). Asserted against the FA-01 eye pins below.
FA01_EYES = {'P': ((-540, 800, 480), (-540, 300, 1000)),
             'R': ((500, -450, 850), (200, -450, 1320)),
             'F': ((0, 650, 520), (0, 1260, 570))}
ASSEMBLY_ACTUATOR = {'FA-500-P': 'P', 'FA-500-R': 'R', 'FA-500-F': 'F'}
ACTUATOR_WORD = {'P': 'Pitch', 'R': 'Roll', 'F': 'Forefoot'}
# Plan §1 group counts, measured on the committed GLBs (2026-12-22).
EXPECTED_RULES = {'same': 188, 'plate-position': 10, 'sleeve-hole': 24, 'collar-stack': 20, 'clip-harness': 12,
                  'letter-swap': 10, 'renamed': 3, 'stack-owner': 256, 'stack-twin': 96, 'pending': 126}
STACK_SEAT_MM = 10.0


# ----------------------------------------------------------------- geometry
def sub(a, b): return [a[i] - b[i] for i in range(3)]
def add(a, b): return [a[i] + b[i] for i in range(3)]
def mul(a, s): return [x * s for x in a]
def dot(a, b): return sum(a[i] * b[i] for i in range(3))
def cross(a, b): return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]
def length(a): return math.sqrt(dot(a, a))
def unit(a): return mul(a, 1 / length(a))
def dist(a, b): return length(sub(a, b))


def quat_matrix(q):
    x, y, z, w = q
    return [[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
            [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
            [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]


def apply(m, v): return [dot(m[i], v) for i in range(3)]
def foot_mm(g): return [g[0] * 1000, -g[2] * 1000, g[1] * 1000]   # Godot metres -> foot mm (+X inner, +Y fwd, +Z up)
def extra_mm(v): return [c * 1000 for c in v]                       # extras are foot-frame metres


def fam(uid): return uid.split('__')[0]
def num(uid): return int(uid.split('__')[1])
def is_hardware(uid): return uid[:2] in ('H-', 'W-', 'S-')
def is_washer(uid): return uid.startswith('W-')
def base_family(f): return f[:-2] if f.endswith('-L') else f
def kind(f): return KINDS.get(f, f)
def natural(uid): return (fam(uid), num(uid))


# ----------------------------------------------------------------- inputs
def glb_json(path):
    """The JSON chunk of a GLB (node extras, transforms and accessor bounds)."""
    with open(path, 'rb') as f:
        head = f.read(20)
        if len(head) < 20 or struct.unpack_from('<III', head)[:2] != (0x46546C67, 2):
            raise ValueError(f'{path}: not a GLB 2.0 file')
        size, chunk = struct.unpack_from('<II', head, 12)
        assert chunk == 0x4E4F534A, path
        return json.loads(f.read(size))


def node_id(node):
    return node.get('extras', {}).get('instance_id') or '__'.join(node.get('name', '').split('__')[:2])


def mesh_bounds(data, mesh):
    """Local AABB of a mesh from its POSITION accessors' min/max."""
    lo, hi = [math.inf] * 3, [-math.inf] * 3
    for primitive in data['meshes'][mesh]['primitives']:
        accessor = data['accessors'][primitive['attributes']['POSITION']]
        lo = [min(a, b) for a, b in zip(lo, accessor['min'])]
        hi = [max(a, b) for a, b in zip(hi, accessor['max'])]
    return lo, hi


def quat_mul(a, b):
    ax, ay, az, aw = a
    bx, by, bz, bw = b
    return [aw * bx + ax * bw + ay * bz - az * by, aw * by - ax * bz + ay * bw + az * bx,
            aw * bz + ax * by - ay * bx + az * bw, aw * bw - ax * bx - ay * by - az * bz]


def world_poses(data):
    """Node index -> (unit quaternion, translation) in GLB space, through any
    parents (a model may hang its parts under empties). No scale."""
    parent = {c: i for i, n in enumerate(data['nodes']) for c in n.get('children', [])}
    poses = {}
    def pose(i):
        if i not in poses:
            node = data['nodes'][i]
            if 'matrix' in node or any(abs(s - 1) > 1e-6 for s in node.get('scale', [1, 1, 1])):
                raise AssertionError(f'Node {node.get("name")} is scaled; the foot sources take rigid nodes only')
            q = node.get('rotation', [0, 0, 0, 1])
            q = mul(q, 1 / math.sqrt(sum(c * c for c in q)))
            t = list(node.get('translation', [0, 0, 0]))
            if i in parent:
                pq, pt = pose(parent[i])
                q, t = quat_mul(pq, q), add(apply(quat_matrix(pq), t), pt)
            poses[i] = (q, t)
        return poses[i]
    for i in range(len(data['nodes'])):
        pose(i)
    return poses


def ignored_glbs(output=FA02_OUTPUT):
    """foot-fa02-*.glb files present but not in FOOT_GLBS (not yet accepted)."""
    return sorted(p.name for p in Path(output).glob('foot-fa02-*.glb') if p.name not in FOOT_GLBS)


def ignored_note(output=FA02_OUTPUT):
    names = ignored_glbs(output)
    return f'note: ignoring {", ".join(names)} (present, not in ACCEPTED_MODEL_GLBS)' if names else ''


def load_fa02(output=FA02_OUTPUT, glbs=FOOT_GLBS):
    """FA-02 instances by id from the listed GLBs, each of which must exist:
    extras, glb, and centre, seat and axis in foot mm."""
    instances = {}
    for glb in glbs:
        path = Path(output) / glb
        if not path.exists():
            raise FileNotFoundError(f'{path} is listed in FOOT_GLBS but missing')
        data = glb_json(path)
        poses = world_poses(data)
        for index, node in enumerate(data['nodes']):
            if 'mesh' not in node:
                continue
            uid = node_id(node)
            if uid in instances:
                raise AssertionError(f'{uid} is in both {instances[uid]["glb"]} and {glb}')
            extras = node.get('extras', {})
            assert extras.get('instance_id') == uid, (glb, node.get('name'))
            lo, hi = mesh_bounds(data, node['mesh'])
            q, t = poses[index]
            centre = add(apply(quat_matrix(q), [(a + b) / 2 for a, b in zip(lo, hi)]), t)
            record = dict(id=uid, glb=glb, extras=extras, centre=foot_mm(centre),
                          owner=extras.get('owner'), part_id=extras.get('part_id', ''),
                          part_name=extras.get('part_name', ''),
                          actuator=ASSEMBLY_ACTUATOR.get(extras.get('assembly', '')))
            if 'seat' in extras:
                record['seat'] = extra_mm(extras['seat'])
                record['axis'] = unit(extras['axis'])
            instances[uid] = record
    return instances


def load_fa01(path=MANIFEST):
    parts = json.loads(Path(path).read_text())['parts']
    out = {}
    for p in parts:
        uid = p['instance_id']
        owner = p.get('owner_instance')
        out[uid] = dict(id=uid, label=p['label'], pos=[v * 1000 for v in p['assembled_position_m']],
                        owner='__'.join(owner.split('__')[:2]) if owner else None,
                        partner=p.get('paired_instance_id'), use=p.get('hardware_use'),
                        actuator=p.get('actuator'), role=p['source_role'])
    assert len(out) == len(parts) == 745, len(parts)
    return out


def clip_harnesses(path=WIRING_FIX):
    """FA-02 clip id -> harness id, numbered along `ORDER` by each route's
    clip list (wiring_fix.py is a Blender script, so it is parsed, not run)."""
    tree = ast.parse(Path(path).read_text())
    values = {}
    for node in tree.body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
            values[node.targets[0].id] = node.value
    order = ast.literal_eval(values['ORDER'])
    objects = ast.literal_eval(values['HARNESS_OBJ'])
    routes = {ast.literal_eval(k): v for k, v in zip(values['ROUTES'].keys, values['ROUTES'].values)}
    result, clip = {}, 0
    for harness in order:
        for _ in routes[harness].elts[4].elts:   # (port, points, radii, end, clips, codes, stock)
            clip += 1
            result[f'FA-607__{clip:03d}'] = objects[harness]
    return result


def harness_route(harness, path=WIRING_FIX):
    """One harness's centreline as wiring_fix.py forms it (parsed, not run),
    in foot mm: `points` run from the box port's face, 49 mm straight out of
    the port, through the route's points to the plug elbow's end; `radii` are
    the bend radii at the interior points (0 where the run is straight); the
    parked plug is (face, axis from the face along the plug, length)."""
    text = Path(path).read_text()
    values = {}
    for node in ast.parse(text).body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
            values[node.targets[0].id] = node.value
    routes = {ast.literal_eval(k): v for k, v in zip(values['ROUTES'].keys, values['ROUTES'].values)}
    port, points, radii, end = routes[harness].elts[:4]   # (port, points, radii, end, clips, codes, stock)
    unit = {'X': (1, 0, 0), 'Y': (0, 1, 0), 'Z': (0, 0, 1)}
    def vector(node):
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
            return tuple(-c for c in vector(node.operand))
        return unit[node.id] if isinstance(node, ast.Name) else tuple(ast.literal_eval(node))
    assert isinstance(end, ast.Call) and end.func.id == 'elbow', ast.dump(end)
    face, axis, length, bend = tuple(ast.literal_eval(end.args[0])), vector(end.args[1]), ast.literal_eval(end.args[2]), vector(end.args[3])
    # The script's own constants: the port face Y, the straight run out of the
    # port, and how far the elbow's end drops from the plug.
    import re
    face_y = int(re.search(r'P = V\(\(u, (\d+), hgt\)\)', text).group(1))
    lead = int(re.search(r'path\(\[P - (\d+) \* Y, \*points, last\], radii\)', text).group(1))
    drop = int(re.search(r'return bits, e \+ V\(B\) \* (\d+)', text).group(1))
    u, height = ast.literal_eval(values['PORTS'])[ast.literal_eval(port)]
    elbow = [f + a * length for f, a in zip(face, axis)]
    radii = ast.literal_eval(radii)
    points = ast.literal_eval(points)
    radii = radii if isinstance(radii, list) else [radii] * len(points)
    route = [(u, face_y, height), (u, face_y - lead, height), *points, tuple(e + b * drop for e, b in zip(elbow, bend))]
    return dict(points=route, radii=[0, *radii], plug=dict(face=face, axis=axis, length=length))


# ----------------------------------------------------------------- helpers
def nearest(sources, targets, metric):
    """Greedy global nearest pairing of two equal lists; deterministic ties."""
    assert len(sources) == len(targets), (sources, targets)
    pairs = sorted((metric(s, t), s, t) for s in sources for t in targets)
    used_s, used_t, out = set(), set(), {}
    for d, s, t in pairs:
        if s in used_s or t in used_t:
            continue
        out[s] = (t, d)
        used_s.add(s)
        used_t.add(t)
    return out


def assign(sources, targets, metric):
    """Nearest pairing as a minimum-total-distance assignment (Kuhn-Munkres).
    Costs are rounded to 0.1 mm, so a re-export's float noise can't flip a
    tie: FA-02 turned several 4-bolt patterns 45°, which leaves each FA-01
    hole equidistant from two FA-02 holes, and a greedy pass then splits the
    pattern instead of turning it. Exact ties go to the first in sorted order."""
    sources, targets = sorted(sources, key=natural), sorted(targets, key=natural)
    n = len(sources)
    assert n == len(targets), (sources, targets)
    cost = [[round(metric(s, t) * 10) for t in targets] for s in sources]
    u, v, p, way = [0] * (n + 1), [0] * (n + 1), [0] * (n + 1), [0] * (n + 1)
    for i in range(1, n + 1):
        p[0], j0 = i, 0
        minv, used = [math.inf] * (n + 1), [False] * (n + 1)
        while True:
            used[j0] = True
            i0, delta, j1 = p[j0], math.inf, 0
            for j in range(1, n + 1):
                if not used[j]:
                    cur = cost[i0 - 1][j - 1] - u[i0] - v[j]
                    if cur < minv[j]:
                        minv[j], way[j] = cur, j0
                    if minv[j] < delta:
                        delta, j1 = minv[j], j
            for j in range(n + 1):
                if used[j]:
                    u[p[j]] += delta
                    v[j] -= delta
                else:
                    minv[j] -= delta
            j0 = j1
            if p[j0] == 0:
                break
        while j0:
            j1 = way[j0]
            p[j0] = p[j1]
            j0 = j1
    return {sources[p[j] - 1]: (targets[j - 1], metric(sources[p[j] - 1], targets[j - 1])) for j in range(1, n + 1)}


def actuator_frame(base, rod, pin_axis):
    z = unit(sub(rod, base))
    x = unit(sub(pin_axis, mul(z, dot(pin_axis, z))))
    y = cross(z, x)
    return lambda p: [dot(x, sub(p, base)), dot(y, sub(p, base)), dot(z, sub(p, base))]


def fa02_stacks(fa02, ids=None):
    """FA-02 bolt-and-washer stacks: one owner, seats <= 10 mm apart, axes
    parallel. Returns {bolt: washer}; every fastener must sit in one."""
    groups = defaultdict(lambda: ([], []))
    for uid, r in fa02.items():
        if not is_hardware(uid) or (ids is not None and uid not in ids):
            continue
        for key in ('owner', 'seat', 'axis'):
            if r.get(key) is None:
                raise AssertionError(f'FA-02 fastener {uid} has no {key}')
        groups[r['owner']][is_washer(uid)].append(uid)
    stacks = {}
    for owner, (bolts, washers) in sorted(groups.items()):
        if len(bolts) != len(washers):
            raise AssertionError(f'{owner}: {len(bolts)} bolts but {len(washers)} washers')
        def metric(b, w):
            d = dist(fa02[b]['seat'], fa02[w]['seat'])
            parallel = abs(dot(fa02[b]['axis'], fa02[w]['axis'])) > 0.999
            return d if parallel and d <= STACK_SEAT_MM else math.inf
        for b, (w, d) in nearest(bolts, washers, metric).items():
            if d == math.inf:
                raise AssertionError(f'{owner}: {b} has no washer within {STACK_SEAT_MM} mm on a parallel axis')
            stacks[b] = w
    return stacks


def on_axis(point, seat, axis, reach):
    """(off-axis, along) distance of a point from a hole line, or None."""
    d = sub(point, seat)
    along = dot(d, axis)
    off = math.sqrt(max(0.0, dot(d, d) - along * along))
    return (off, abs(along)) if off <= 1.0 and abs(along) <= reach else None


def stack_on_axis(point, stacks, seat_of, axis_of, reach, what):
    hits = sorted((hit[1], b) for b in stacks if (hit := on_axis(point, seat_of(b), axis_of(b), reach)))
    if not hits or (len(hits) > 1 and hits[1][0] - hits[0][0] < 1.0):
        raise AssertionError(f'{what}: expected one stack axis through it, found {hits[:3]}')
    return hits[0][1]


def pending_glb(uid, fa01):
    if uid in CORE_IDS:
        return 'foot-fa02-core.glb'
    if uid in MOUNTS_IDS:
        return 'foot-fa02-mounts.glb'
    if fa01[uid]['use'] == LEG_OWNED_USE:
        return PENDING_GLB
    return 'foot-fa02-hardware.glb'


# ----------------------------------------------------------------- build
def build(fa01=None, fa02=None, harnesses=None):
    """Rows by FA-01 uid. Raises AssertionError on any rule the data breaks."""
    fa01 = fa01 or load_fa01()
    fa02 = fa02 if fa02 is not None else load_fa02()
    harnesses = harnesses or clip_harnesses()
    accepted = {uid: r for uid, r in fa02.items() if r['glb'] in ACCEPTED_GLBS}
    rows = {}

    def row(uid, fa02_id, rule, **extra):
        assert uid not in rows, uid
        rows[uid] = dict(fa01_uid=uid, fa02_id=fa02_id, rule=rule, owner=extra.get('owner', ''),
                         partner=extra.get('partner', ''), glb=extra.get('glb', ''),
                         residual_mm=extra.get('residual', ''))

    # Pending: the unmodelled parts and every fastener they own.
    pending = {u for u in fa01 if not is_hardware(u) and fam(u) in PENDING_PARTS}
    pending |= {u for u in fa01 if is_hardware(u) and fa01[u]['owner'] and fam(fa01[u]['owner']) in PENDING_PARTS}
    for uid in pending:
        if is_hardware(uid):
            assert fa01[uid]['partner'] in pending, uid
        row(uid, uid, 'pending', owner=fa01[uid]['owner'] or '', partner=fa01[uid]['partner'] or '',
            glb=pending_glb(uid, fa01))
    for uid, r in accepted.items():
        if uid in pending or fam(uid) in PENDING_PARTS:
            raise AssertionError(f'{r["glb"]} carries pending id or family {uid}')

    def part_row(uid, fa02_id, rule):
        r = fa02[fa02_id]
        row(uid, fa02_id, rule, owner=r['owner'] or '', glb=r['glb'], residual=dist(fa01[uid]['pos'], r['centre']))

    parts01 = sorted((u for u in fa01 if not is_hardware(u) and u not in pending), key=natural)
    parts02 = {u for u in accepted if not is_hardware(u)}
    by_fam01, by_fam02 = defaultdict(list), defaultdict(list)
    for u in parts01:
        by_fam01[fam(u)].append(u)
    for u in sorted(parts02, key=natural):
        by_fam02[base_family(fam(u))].append(u)

    # FA-107 nut plates: rail side, then Y station.
    for side in (-1, 1):
        a = sorted((u for u in by_fam01['FA-107'] if math.copysign(1, fa01[u]['pos'][0]) == side), key=lambda u: fa01[u]['pos'][1])
        b = sorted((u for u in by_fam02['FA-107'] if math.copysign(1, fa02[u]['centre'][0]) == side), key=lambda u: fa02[u]['centre'][1])
        assert len(a) == len(b) == 5, (side, a, b)
        for u, v in zip(a, b):
            part_row(u, v, 'plate-position')

    # FA-607 clips: k-th clip of a harness -> k-th clip of the same harness.
    harness01 = {fa01[u]['label']: u for u in by_fam01['FA-605'] + by_fam01['FA-606']}
    clips01, clips02 = defaultdict(list), defaultdict(list)
    for u in by_fam01['FA-607']:
        clips01[harness01[fa01[u]['label'].rsplit(' clip ', 1)[0]]].append(u)
    for u in by_fam02['FA-607']:
        clips02[harnesses[u]].append(u)
    assert set(clips01) == set(clips02), (clips01, clips02)
    for h in clips01:
        assert len(clips01[h]) == len(clips02[h]), (h, clips01[h], clips02[h])
        for u, v in zip(sorted(clips01[h], key=natural), sorted(clips02[h], key=natural)):
            part_row(u, v, 'clip-harness')

    # FA-524 halves by function, FA-529 gaskets by end.
    eyes02 = {fa02[u]['actuator']: fa02[u]['extras'] for u in by_fam02['FA-510']}
    def actuator01(u):
        return fa01[u]['label'].split()[0]
    def function01(u):
        if fam(u) == 'FA-524':
            return FA01_COLLAR_FUNCTION[fa01[u]['label'].split('collar ')[1]]
        base, rod = FA01_EYES[actuator01(u)]
        return 'rear' if dist(fa01[u]['pos'], base) < dist(fa01[u]['pos'], rod) else 'front'
    def function02(u):
        words = fa02[u]['part_name'].lower()
        found = [w for w in ('clearance', 'threaded', 'rear', 'front') if w in words]
        assert len(found) == 1, (u, words)
        return found[0]
    for f in ('FA-524', 'FA-529'):
        target = {(fa02[v]['actuator'], function02(v)): v for v in by_fam02[f]}
        assert len(target) == len(by_fam02[f]) == len(by_fam01[f]) == 6, f
        for u in by_fam01[f]:
            v = target[(actuator01(u), function01(u))]
            part_row(u, v, 'same' if u == v else 'letter-swap')

    # Renamed shells.
    for f, g in RENAMED.items():
        for u in by_fam01[f]:
            part_row(u, f'{g}__{num(u):03d}', 'renamed')

    # Every other part keeps its id, except the sleeves and collars, which
    # follow the hardware below.
    for u in parts01:
        if u in rows or fam(u) in ('FA-305', 'FA-405'):
            continue
        if u not in parts02:
            raise AssertionError(f'FA-01 part {u} has no FA-02 instance and no rule')
        part_row(u, u, 'same')
    part_map = {u: rows[u]['fa02_id'] for u in rows if not is_hardware(u)}

    # ---- hardware, stack by stack
    stacks02 = fa02_stacks(accepted)
    washer_of = dict(stacks02)
    stacks01 = {u: fa01[u]['partner'] for u in fa01 if is_hardware(u) and not is_washer(u) and u not in pending}
    for b, w in stacks01.items():
        assert fa01[w]['partner'] == b and is_washer(w), (b, w)
        assert fa01[w]['owner'] == fa01[b]['owner'] and fa01[w]['use'] == fa01[b]['use'], (b, w)
    used02 = set()
    effective, rule_of = {}, {}

    def owner01(b):
        """FA-01 owner carried into FA-02 ids (None when FA-01 has none)."""
        o = fa01[b]['owner']
        if not o:
            return None
        move = OWNER_MOVES.get(fa01[b]['use'])
        if move and fam(o) == move[0]:
            o = f'{move[1]}__{num(o):03d}'
        return part_map.get(o, o)

    # Same ids: both halves exist in FA-02 as one stack.
    for b, w in stacks01.items():
        if b in accepted or w in accepted:
            if washer_of.get(b) != w:
                raise AssertionError(f'FA-01 stack {b}/{w} keeps an id but is not one FA-02 stack')
            o = owner01(b)
            if o is not None and o != accepted[b]['owner']:
                raise AssertionError(f'{b}: FA-01 owner {o} but FA-02 owner {accepted[b]["owner"]}')
            effective[b] = accepted[b]['owner']
            rule_of[b] = 'same'
            used02 |= {b, w}

    # Pitch twins of the ownerless roll and forefoot stacks, by use and rank.
    ranked = defaultdict(list)
    for b in sorted(stacks01, key=natural):
        if fa01[b]['actuator'] and not fa01[b]['owner']:
            ranked[(fa01[b]['actuator'], fa01[b]['use'])].append(b)
    def twin_part(owner_p, actuator):
        role = fa02[owner_p]['part_name'].replace(ACTUATOR_WORD['P'], '', 1).strip()
        hits = [u for u in by_fam02[fam(owner_p)]
                if fa02[u]['actuator'] == actuator and fa02[u]['part_name'].replace(ACTUATOR_WORD[actuator], '', 1).strip() == role]
        assert len(hits) == 1, (owner_p, actuator, hits)
        return hits[0]
    for b in stacks01:
        if b in effective:
            continue
        o = owner01(b)
        if o is None:
            act = fa01[b]['actuator']
            assert act in ('R', 'F'), b
            rank = ranked[(act, fa01[b]['use'])].index(b)
            twin = ranked[('P', fa01[b]['use'])][rank]
            assert fa01[twin]['role'] == fa01[b]['role'].replace(f'/{act}/', '/P/', 1), (b, twin)
            o = twin_part(accepted[twin]['owner'], act)
            rule_of[b] = 'stack-twin'
        else:
            rule_of[b] = 'stack-owner'
        effective[b] = o

    # Pair the remaining stacks within (owner, bolt kind, washer kind), holes first.
    frames01 = {}
    frames02 = {}
    for act, (base, rod) in FA01_EYES.items():
        # FA-01's eye pins sit on these eyes (their nodes a few mm off along the pin).
        pins = sorted((u for u in fa01 if fam(u) == 'FA-221' and actuator01(u) == act), key=natural)
        assert len(pins) == 2 and dist(fa01[pins[0]]['pos'], base) < 10 and dist(fa01[pins[1]]['pos'], rod) < 10, (act, pins)
        pin_axis = eyes02[act]['pin_axis']
        frames01[act] = actuator_frame(list(base), list(rod), pin_axis)
        frames02[act] = actuator_frame(extra_mm(eyes02[act]['base_eye']), extra_mm(eyes02[act]['rod_eye']), pin_axis)
    groups01, groups02 = defaultdict(list), defaultdict(list)
    for b in sorted(stacks01, key=natural):
        if rule_of[b] != 'same':
            groups01[(effective[b], kind(fam(b)), fam(stacks01[b]))].append(b)
    for b, w in stacks02.items():
        if b not in used02:
            groups02[(accepted[b]['owner'], fam(b), fam(w))].append(b)
    if set(groups01) != set(groups02) or any(len(groups01[k]) != len(groups02[k]) for k in groups01):
        bad = sorted((k, len(groups01.get(k, [])), len(groups02.get(k, []))) for k in set(groups01) | set(groups02)
                     if len(groups01.get(k, [])) != len(groups02.get(k, [])))
        raise AssertionError(f'Stack counts per (owner, kinds) differ: {bad}')
    stack_map = {}
    for key, bolts01 in groups01.items():
        act = fa02[key[0]]['actuator']
        assert all(fa01[b]['actuator'] == act for b in bolts01), (key, bolts01)
        def point01(b):
            p = fa01[stacks01[b]]['pos']
            return frames01[act](p) if act else p
        def point02(b):
            p = accepted[washer_of[b]]['seat']
            return frames02[act](p) if act else p
        for b, (v, _) in assign(bolts01, groups02[key], lambda s, t: dist(point01(s), point02(t))).items():
            stack_map[b] = v
    for b, w in stacks01.items():
        v = b if rule_of[b] == 'same' else stack_map[b]
        x = washer_of[v]
        for u, t, partner in ((b, v, x), (w, x, v)):
            r = accepted[t]
            row(u, t, rule_of[b], owner=r['owner'], partner=partner, glb=r['glb'], residual=dist(fa01[u]['pos'], r['seat']))

    # Sleeves follow their pad bolt's hole; collars their shell screw stack.
    def follow(f, uses, reach):
        hole01 = {b: w for b, w in stacks01.items() if fa01[b]['use'] in uses}
        seat01 = lambda b: fa01[hole01[b]]['pos']
        axis01 = lambda b: unit(sub(fa01[hole01[b]]['pos'], fa01[b]['pos']))
        mapped = {rows[b]['fa02_id'] for b in hole01}
        seat02 = lambda b: accepted[washer_of[b]]['seat']
        axis02 = lambda b: accepted[washer_of[b]]['axis']
        on02 = {}
        for v in by_fam02[f]:
            b = stack_on_axis(fa02[v]['seat'] if 'seat' in fa02[v] else fa02[v]['centre'], mapped, seat02, axis02, reach, v)
            if fa02[v]['owner'] and fa02[v]['owner'] != accepted[b]['owner']:
                raise AssertionError(f'{v} is owned by {fa02[v]["owner"]} but sits on {b}')
            assert b not in on02, (v, on02[b])
            on02[b] = v
        for u in by_fam01[f]:
            b = stack_on_axis(fa01[u]['pos'], hole01, seat01, axis01, reach, u)
            part_row(u, on02[rows[b]['fa02_id']], 'sleeve-hole' if f == 'FA-305' else 'collar-stack')
    follow('FA-305', {'Sole pad mounts'}, 100.0)
    follow('FA-405', {'Armor captive bolts'}, 50.0)
    return rows


def check(rows, fa01=None, fa02=None):
    """Plan §1's asserts over a built map. Returns a summary dict."""
    fa01 = fa01 or load_fa01()
    fa02 = fa02 if fa02 is not None else load_fa02()
    model_ids = {u for u, r in fa02.items() if r['glb'] in MODEL_GLBS}
    accepted = {u for u, r in fa02.items() if r['glb'] in ACCEPTED_GLBS}
    pending = {u for u, r in rows.items() if r['rule'] == 'pending'}
    # Bijection: every FA-01 uid once, every FA-02 instance (or pending id) once.
    assert set(rows) == set(fa01) and len(rows) == 745, len(rows)
    targets = [r['fa02_id'] for r in rows.values()]
    assert len(set(targets)) == 745, [t for t, n in Counter(targets).items() if n > 1]
    assert set(targets) == accepted | pending, sorted((accepted | pending) ^ set(targets))[:10]
    assert not accepted & pending
    # Pending rows are exactly plan §1's families.
    parts = Counter(fam(u) for u in pending if not is_hardware(u))
    fasteners = Counter((fam(u), fa01[u]['use']) for u in pending if is_hardware(u))
    assert set(parts) == PENDING_PARTS and sum(parts.values()) == 42, parts
    assert fasteners == Counter({('H-24070', 'Actuator clevis mounts'): 12, ('W-24', 'Actuator clevis mounts'): 12,
                                 ('H-24070', 'Mechanical stops'): 12, ('W-24', 'Mechanical stops'): 12,
                                 ('H-24060', 'Ankle pin caps'): 8, ('W-24', 'Ankle pin caps'): 8,
                                 ('H-12030', 'Actuator attachment pin keepers'): 6,
                                 ('W-12', 'Actuator attachment pin keepers'): 6,
                                 ('H-36090', LEG_OWNED_USE): 4, ('W-36', LEG_OWNED_USE): 4}), fasteners
    # Normalised family is the same on both sides.
    for u, r in rows.items():
        assert kind(fam(u)) == base_family(fam(r['fa02_id'])), (u, r['fa02_id'])
    # Hardware: owners, counts per (owner, kind), one stack per FA-01 stack.
    for u, r in rows.items():
        if is_hardware(u) and r['rule'] != 'pending':
            o = fa01[u]['owner']
            if o:
                move = OWNER_MOVES.get(fa01[u]['use'])
                if move and fam(o) == move[0]:
                    o = f'{move[1]}__{num(o):03d}'
                assert rows[o]['fa02_id'] == fa02[r['fa02_id']]['owner'], (u, o, fa02[r['fa02_id']]['owner'])
            assert r['owner'] == fa02[r['fa02_id']]['owner'], u
    count01 = Counter((r['owner'], kind(fam(u))) for u, r in rows.items() if is_hardware(u) and r['rule'] != 'pending')
    count02 = Counter((fa02[u]['owner'], fam(u)) for u in accepted if is_hardware(u))
    assert count01 == count02, (count01 - count02, count02 - count01)
    stacks02 = fa02_stacks({u: fa02[u] for u in accepted})
    for u, r in rows.items():
        if is_hardware(u) and not is_washer(u) and r['rule'] != 'pending':
            w = fa01[u]['partner']
            assert stacks02.get(r['fa02_id']) == rows[w]['fa02_id'], f'FA-01 stack {u}/{w} splits across FA-02 holes'
            assert r['partner'] == rows[w]['fa02_id'] and rows[w]['partner'] == r['fa02_id'], u
    # Model GLBs supply only pending ids, each in the GLB its row names, with
    # FA-01's owner and stack partner.
    for u in model_ids:
        if u not in pending:
            raise AssertionError(f'{fa02[u]["glb"]} adds {u}, which is not a pending id in the map (plan §2)')
        if fa02[u]['glb'] != rows[u]['glb']:
            raise AssertionError(f'{u} is in {fa02[u]["glb"]}, but the map names {rows[u]["glb"]}')
        if is_hardware(u):
            assert fa02[u]['owner'] == rows[u]['owner'], (u, fa02[u]['owner'], rows[u]['owner'])
        else:
            # Parts carry hole records, never a bare seat (fit_check.py treats
            # anything with `seat` as hardware): 8 numbers per bore, tap or land.
            assert 'seat' not in fa02[u]['extras'], f'{fa02[u]["glb"]}: part {u} carries `seat`; use `holes`'
            holes = fa02[u]['extras'].get('holes', [])
            assert isinstance(holes, list) and len(holes) % 8 == 0, f'{u}: `holes` must be 8 numbers per hole'
    model_stacks = fa02_stacks(fa02, {u for u in model_ids if is_hardware(u) and fa01[u]['partner'] in model_ids})
    for u in model_ids:
        if is_hardware(u) and not is_washer(u) and fa01[u]['partner'] in model_ids:
            assert model_stacks.get(u) == fa01[u]['partner'], f'{u} and {fa01[u]["partner"]} are not one stack'
    rules = Counter(r['rule'] for r in rows.values())
    assert rules == Counter(EXPECTED_RULES), (rules, EXPECTED_RULES)
    hardware_residuals = sorted(float(r['residual_mm']) for u, r in rows.items() if is_hardware(u) and r['rule'] != 'pending')
    return dict(rules=dict(rules), pending=len(pending), modelled=len(model_ids),
                still_pending=len(pending - model_ids),
                hardware_residual_median=hardware_residuals[len(hardware_residuals) // 2],
                hardware_residual_max=hardware_residuals[-1])


def contract(rows, fa02=None):
    """The pending-id contract over the checked-in table (plan §1, after
    Phase 5): the GLBs' ids stay the table's, and the pending ids that remain
    are STILL_PENDING. Raises AssertionError; returns a summary dict."""
    fa02 = fa02 if fa02 is not None else load_fa02()
    by_id = {r['fa02_id']: r for r in rows.values()}
    if len(by_id) != len(rows) or len(rows) != 745:
        raise AssertionError(f'identity map: {len(rows)} rows, {len(by_id)} FA-02 ids (745 each)')
    for uid, r in fa02.items():
        row = by_id.get(uid)
        if row is None:
            raise AssertionError(f'{r["glb"]} adds {uid}, which is not in the identity map (plan §2)')
        if row['glb'] != r['glb']:
            raise AssertionError(f'{uid} is in {r["glb"]}, but the map names {row["glb"]}')
        if is_hardware(uid) and r['owner'] != row['owner']:
            raise AssertionError(f'{uid}: owner {r["owner"]} in {r["glb"]}, {row["owner"]} in the map')
    for glb in FOOT_GLBS:
        lost = sorted((u for u, row in by_id.items() if row['glb'] == glb and u not in fa02), key=natural)
        if lost:
            raise AssertionError(f'{glb} no longer supplies {", ".join(lost[:5])} (the map names it)')
    left = set(by_id) - set(fa02)
    if left != STILL_PENDING:
        raise AssertionError(f'Ids no GLB supplies: {sorted(left, key=natural)}; STILL_PENDING lists '
                             f'{sorted(STILL_PENDING, key=natural)}')
    for uid in left:
        if by_id[uid]['rule'] != 'pending' or by_id[uid]['glb'] != PENDING_GLB:
            raise AssertionError(f'{uid} is still pending but the map names {by_id[uid]["glb"]} ({by_id[uid]["rule"]})')
    for b, w in fa02_stacks(fa02).items():
        if by_id[b]['partner'] != w or by_id[w]['partner'] != b:
            raise AssertionError(f'{b}/{w} form one stack, but the map pairs {by_id[b]["partner"]}/{by_id[w]["partner"]}')
    return dict(ids=len(fa02), glbs=len(FOOT_GLBS), still_pending=sorted(left, key=natural))


def to_csv(rows):
    out = io.StringIO()
    writer = csv.DictWriter(out, COLUMNS, lineterminator='\n')
    writer.writeheader()
    for u in sorted(rows, key=natural):
        r = dict(rows[u])
        if r['residual_mm'] != '':
            r['residual_mm'] = f'{r["residual_mm"]:.1f}'
        writer.writerow(r)
    return out.getvalue()


def read_map(path=MAP_CSV):
    """The checked-in table: {fa01_uid: row}."""
    with open(path, newline='') as f:
        return {r['fa01_uid']: r for r in csv.DictReader(f)}


def pending_ids(path=MAP_CSV):
    return {u: r for u, r in read_map(path).items() if r['rule'] == 'pending'}


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--check', action='store_true', help='the pending-id contract over identity-map.csv (routine)')
    mode.add_argument('--audit', action='store_true', help='rebuild from the FA-01 manifest; fail if identity-map.csv differs')
    args = parser.parse_args()
    if ignored_note():
        print(ignored_note())
    if args.check:
        summary = contract(read_map())
        print(f'identity contract OK: {summary["ids"]} ids in {summary["glbs"]} GLBs keep their map rows; '
              f'still pending in {PENDING_GLB}: {", ".join(summary["still_pending"])}')
        return 0
    fa01, fa02 = load_fa01(), load_fa02()
    rows = build(fa01, fa02)
    text = to_csv(rows)
    summary = check(rows, fa01, fa02)
    if args.audit:
        if not MAP_CSV.exists() or MAP_CSV.read_text() != text:
            print(f'{MAP_CSV.relative_to(ROOT)} is out of date; run {Path(__file__).name}', file=sys.stderr)
            return 1
    else:
        MAP_CSV.write_text(text)
    contract(rows, fa02)
    print(f'identity map OK: 745 <-> 745, rules {summary["rules"]}; pending {summary["pending"]} '
          f'({summary["modelled"]} modelled, {summary["still_pending"]} in {PENDING_GLB}); hardware residual '
          f'median {summary["hardware_residual_median"]:.1f} mm, max {summary["hardware_residual_max"]:.1f} mm')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
