"""FA-02 foot sources: one part frame per id, the placeholder GLB and the
game's copies of the model GLBs.

    python3 game/workshop/tools/author_foot_sources.py [--check] [--overlaps]

The first step of the author chain (design/game/fa02-identity-switch-plan.md
§2, §3.1). Writes game/workshop/assets/foot-fa02/: sources.json, pending.glb
and a byte copy of every FOOT_GLBS model GLB, which the game loads
(workshop_world.gd load_foot). --check rebuilds all of them in memory and
fails if any differs. Every foot author reads sources.json through
tools/foot_sources.py.

Inputs:
- FOOT_GLBS in models/foot-fa02/output/: frame, shells and actuators, plus the
  model GLBs (core, mounts, hardware) listed in fa02_identity_map.py
  ACCEPTED_MODEL_GLBS. A model GLB that is present but not listed is ignored,
  with a one-line note;
- models/foot-fa02/identity-map.csv (fa02_identity_map.py): the pending ids,
  their owners and stack partners, and each FA-02 id's FA-01 uid and rule;
- models/foot-fa01/output/parts-manifest.json for FA-01 origins;
- the FA-01 meshes of the pending ids: pending.glb itself, which keeps each
  node's FA-01 translation in its extras (game/workshop/assets/foot-fa01.glb,
  the source of the first build, is gone since Phase 1).

Part frame per id (plan §3.1), in Godot source space (the GLBs' space:
metres, X robot right, Y up, -Z forward):
- basis: the node's, except the roll and forefoot bench roots (BENCH_BASES),
  which take FA-01's identity basis so their homes stay valid;
- origin: the node origin when it lies inside the part's bounds (measured in
  that basis); otherwise, for ids that keep their FA-01 id and part (rule
  `same`, or pending), the FA-01 origin if that lies inside; otherwise the
  bounds centre. Every frame origin lies inside its part's bounds.

pending.glb holds the pending ids not yet supplied by a model GLB: FA-01
meshes and materials, nodes named by bare id, each pose baked into the node
translation (plan §2): the forefoot group +140 mm Y with H, and the pitch
cradle eye stack by the FA-02 eye less the FA-01 eye. Everything else stays
where FA-01 put it.

A fastener's `axis` points out of its hole, toward the head (FA-02 extras;
for a pending fastener, FA-01's insertion axis reversed where the manifest
has one: the pitch clevis and keeper stacks).

Each actuator record carries its actuator (P, R or F), and `actuators` holds
each barrel's base eye, rod eye and pin axis, so the authors can pair the
roll and forefoot pieces with their pitch twins in each actuator's frame.

A normal run also prints the overlap report (or --overlaps alone): pending
parts against FA-02 parts wherever one reaches more than 5 mm inside the
other. It never fails.
"""
import argparse
import json
import math
import sys
from array import array
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fa02_identity_map as idmap  # noqa: E402
from glb_io import read as read_glb, encode as encode_glb  # noqa: E402

ROOT = idmap.ROOT
ASSETS = ROOT / 'game/workshop/assets'
OUT_DIR = ASSETS / 'foot-fa02'
SOURCES_JSON = OUT_DIR / 'sources.json'
PENDING_GLB = OUT_DIR / idmap.PENDING_GLB
FA01_GLB = ASSETS / 'foot-fa01.glb'
FOOT_GLBS = idmap.FOOT_GLBS
EPS = 1e-6           # metres: an origin on a face is inside
ROUND = 7
IDENTITY_Q = [0.0, 0.0, 0.0, 1.0]

# Bench roots with an explicit basis: the roll and forefoot roots carry 32.5°
# and 85.3° node rotations and take FA-01's identity basis, so the current
# homes (`home_rotation_degrees`) stay valid. The pitch root keeps its node
# basis (the 6.2° tilt the pose overlay used to ship).
BENCH_BASES = {'FA-513__002': IDENTITY_Q, 'FA-513__003': IDENTITY_Q,
               'FA-510__002': IDENTITY_Q, 'FA-510__003': IDENTITY_Q}

# FA-103-L crane points, measured once from the FA-02 mesh (2026-12-22; foot
# mm: centre, then flat size in X and Y). These are the two cheek-top pads over
# the pitch pins, flat 122 x 142 faces at Z 1150 like FA-01's two cheek-top
# pads (X ±440, Z 1470). The plan named "post-top pads", but FA-103-L has four
# posts and their tops at Z 1476 are open 150 x 48 channel sections (about
# 1.8-3.2k mm² of wall each), not pads; Phase 1 confirms the choice.
# Checked against the mesh on every run.
CRANE_POINTS = {'FA-103__001': {'cradle_outer': ((-515.0, 0.0, 1150.0), (122.0, 142.0)),
                                'cradle_inner': ((515.0, 0.0, 1150.0), (122.0, 142.0))}}

# Pending poses (plan §2), foot mm. Members: these parts and the fasteners
# they own.
FOREFOOT_PARTS = {'FA-220__005', 'FA-220__006', 'FA-230__005', 'FA-230__006',
                  'FA-221__005', 'FA-221__006', 'FA-222__005', 'FA-222__006'}
PITCH_EYE_PARTS = {'FA-220__001', 'FA-221__001', 'FA-222__001'}
FA01_PITCH_EYE, FA02_PITCH_EYE = (-540, 800, 480), (-540, 850, 540)   # author_pitch_actuator.py OLD_EYE, BASE_EYE
POSES = {'forefoot': (0.0, 140.0, 0.0),                                 # +140 Y with H (dimensions.md)
         'pitch-eye': tuple(b - a for a, b in zip(FA01_PITCH_EYE, FA02_PITCH_EYE))}
OVERLAP_MM = 5.0


# ----------------------------------------------------------------- math
sub, add, mul, dot, cross, dist = idmap.sub, idmap.add, idmap.mul, idmap.dot, idmap.cross, idmap.dist
def godot(p): return [p[0], p[2], -p[1]]                 # foot frame -> Godot axes (same units)
def godot_m(p): return [c / 1000 for c in godot(p)]      # foot mm -> Godot metres
def foot_mm(g): return idmap.foot_mm(g)


q_mul = idmap.quat_mul
def q_conj(q): return [-q[0], -q[1], -q[2], q[3]]
def q_unit(q): return mul(q, 1 / math.sqrt(sum(c * c for c in q)))
def q_rot(q, v): return idmap.apply(idmap.quat_matrix(q), v)
def q_canonical(q): return [-c for c in q] if q[3] < 0 else list(q)
def rnd(v, n=ROUND): return [round(c, n) + 0.0 for c in v]


def box_corners(lo, hi):
    return [[a, b, c] for a in (lo[0], hi[0]) for b in (lo[1], hi[1]) for c in (lo[2], hi[2])]


def box_of(points):
    return [min(p[k] for p in points) for k in range(3)], [max(p[k] for p in points) for k in range(3)]


def inside(p, lo, hi, eps=EPS):
    return all(lo[k] - eps <= p[k] <= hi[k] + eps for k in range(3))


# ----------------------------------------------------------------- GLB data
class Glb:
    """A GLB's JSON, binary, and its mesh nodes by id with their world poses."""

    def __init__(self, path, name=None, data=None, binary=None):
        self.path, self.name = Path(path), name or Path(path).name
        self.data, self.binary = (data, binary) if data is not None else read_glb(self.path)
        self.nodes, self.poses = {}, {}
        world = idmap.world_poses(self.data)
        for index, node in enumerate(self.data['nodes']):
            if 'mesh' not in node:
                continue
            self.nodes[idmap.node_id(node)] = node
            self.poses[idmap.node_id(node)] = world[index]

    def pose(self, uid):
        """World (unit quaternion, translation) of a node in source space."""
        q, t = self.poses[uid]
        return list(q), list(t)

    def bounds(self, uid):
        return idmap.mesh_bounds(self.data, self.nodes[uid]['mesh'])

    def accessor_floats(self, index):
        accessor = self.data['accessors'][index]
        view = self.data['bufferViews'][accessor['bufferView']]
        width = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}[accessor['type']]
        assert accessor['componentType'] == 5126 and view.get('byteStride', 4 * width) == 4 * width, self.name
        start = view.get('byteOffset', 0) + accessor.get('byteOffset', 0)
        values = array('f')
        values.frombytes(self.binary[start:start + 4 * width * accessor['count']])
        if sys.byteorder != 'little':
            values.byteswap()
        return values

    def accessor_ints(self, index):
        accessor = self.data['accessors'][index]
        view = self.data['bufferViews'][accessor['bufferView']]
        code, size = {5121: ('B', 1), 5123: ('H', 2), 5125: ('I', 4)}[accessor['componentType']]
        start = view.get('byteOffset', 0) + accessor.get('byteOffset', 0)
        values = array(code)
        values.frombytes(self.binary[start:start + size * accessor['count']])
        if sys.byteorder != 'little':
            values.byteswap()
        return values

    def vertices(self, uid):
        """Mesh-local vertex positions."""
        out = []
        for primitive in self.data['meshes'][self.nodes[uid]['mesh']]['primitives']:
            f = self.accessor_floats(primitive['attributes']['POSITION'])
            out += [(f[i], f[i + 1], f[i + 2]) for i in range(0, len(f), 3)]
        return out

    def triangles(self, uid):
        """Triangles in source space."""
        node = self.nodes[uid]
        q, t = self.pose(uid)
        m = idmap.quat_matrix(q)
        out = []
        for primitive in self.data['meshes'][node['mesh']]['primitives']:
            assert primitive.get('mode', 4) == 4, (self.name, uid)
            f = self.accessor_floats(primitive['attributes']['POSITION'])
            pts = [add(idmap.apply(m, (f[i], f[i + 1], f[i + 2])), t) for i in range(0, len(f), 3)]
            idx = self.accessor_ints(primitive['indices'])
            out += [(pts[idx[i]], pts[idx[i + 1]], pts[idx[i + 2]]) for i in range(0, len(idx), 3)]
        return out


def present_glbs(output=idmap.FA02_OUTPUT):
    """The FOOT_GLBS (accepted ones only); each must exist."""
    for name in FOOT_GLBS:
        if not (Path(output) / name).exists():
            raise FileNotFoundError(f'{Path(output) / name} is listed in FOOT_GLBS but missing')
    return [Glb(Path(output) / name) for name in FOOT_GLBS]


# ----------------------------------------------------------------- frames
def part_frame(glb, uid, fa01_origin=None):
    """(frame rule, frame position, frame quaternion, local box, source box)."""
    q_node, t_node = glb.pose(uid)
    if uid in BENCH_BASES:
        q_frame = BENCH_BASES[uid]
        verts = [add(q_rot(q_node, v), t_node) for v in glb.vertices(uid)]
        lo, hi = box_of([q_rot(q_conj(q_frame), v) for v in verts])
        to_box = lambda p: q_rot(q_conj(q_frame), p)
        from_box = lambda p: q_rot(q_frame, p)
    else:
        q_frame = q_node
        lo, hi = glb.bounds(uid)
        to_box = lambda p: q_rot(q_conj(q_node), sub(p, t_node))
        from_box = lambda p: add(q_rot(q_node, p), t_node)
    centre = from_box([(a + b) / 2 for a, b in zip(lo, hi)])
    candidates = [('node', list(t_node))]
    if fa01_origin is not None:
        candidates.append(('fa01-origin', list(fa01_origin)))
    candidates.append(('bounds-centre', centre))
    rule, origin = next((r, p) for r, p in candidates if inside(to_box(p), lo, hi))
    shift = to_box(origin)
    local = (sub(lo, shift), sub(hi, shift))
    source = box_of([from_box(c) for c in box_corners(lo, hi)])
    return rule, origin, q_frame, local, source


def node_offset(glb, uid, origin, q_frame):
    """frame⁻¹ · node: the mesh's transform inside its part frame (an exact
    identity rotation when the frame takes the node's basis)."""
    q_node, t_node = glb.pose(uid)
    inv = q_conj(q_frame)
    rotation = IDENTITY_Q if q_frame is q_node or q_frame == q_node else q_canonical(q_unit(q_mul(inv, q_node)))
    return q_rot(inv, sub(t_node, origin)), rotation


# ----------------------------------------------------------------- pending.glb
def pending_members(rows):
    """Pending id -> pose name (or None)."""
    pending = {u: r for u, r in rows.items() if r['rule'] == 'pending'}
    poses = {}
    for u, r in pending.items():
        anchor = u if not idmap.is_hardware(u) else r['owner']
        poses[u] = 'forefoot' if anchor in FOREFOOT_PARTS else 'pitch-eye' if anchor in PITCH_EYE_PARTS else None
    return poses


def posed_translation(t01, pose):
    if pose is None:
        return list(t01)
    return rnd(add(t01, godot_m(POSES[pose])))


def mesh_sources(ids):
    """FA-01 node, mesh source and FA-01 translation for each pending id."""
    if FA01_GLB.exists():
        glb = Glb(FA01_GLB)
        missing = set(ids) - set(glb.nodes)
        assert not missing, sorted(missing)
        return glb, {u: list(glb.nodes[u].get('translation', [0.0, 0.0, 0.0])) for u in ids}
    if PENDING_GLB.exists():
        return pending_self_source(ids)
    raise FileNotFoundError(f'Need {FA01_GLB.name} or an existing {PENDING_GLB.name} for the placeholder meshes')


def pending_self_source(ids):
    glb = Glb(PENDING_GLB)
    missing = set(ids) - set(glb.nodes)
    assert not missing, f'{PENDING_GLB.name} lacks {sorted(missing)}; pending ids only shrink'
    return glb, {u: list(glb.nodes[u]['extras']['fa01_translation']) for u in ids}


def build_pending_glb(ids, poses, source):
    """pending.glb (JSON, binary): the FA-01 meshes of `ids`, posed, named by bare id."""
    glb, fa01_translation = source
    src = glb.data
    out = dict(asset=dict(version='2.0', generator='author_foot_sources.py'), scene=0,
               scenes=[dict(name='pending', nodes=list(range(len(ids))))],
               nodes=[], meshes=[], materials=[], accessors=[], bufferViews=[], buffers=[])
    binary = bytearray()
    cache, materials = {}, {}

    def copy(kind, index):
        key = (kind, index)
        if key in cache:
            return cache[key]
        item = json.loads(json.dumps(src[kind][index]))
        if kind == 'bufferViews':
            start = item.pop('byteOffset', 0)
            binary.extend(b'\0' * (-len(binary) % 4))
            item['buffer'], item['byteOffset'] = 0, len(binary)
            binary.extend(glb.binary[start:start + item['byteLength']])
        elif kind == 'accessors':
            assert 'sparse' not in item
            item['bufferView'] = copy('bufferViews', item['bufferView'])
        elif kind == 'meshes':
            for primitive in item['primitives']:
                assert 'targets' not in primitive
                primitive['attributes'] = {k: copy('accessors', v) for k, v in sorted(primitive['attributes'].items())}
                if 'indices' in primitive:
                    primitive['indices'] = copy('accessors', primitive['indices'])
                if 'material' in primitive:
                    primitive['material'] = copy('materials', primitive['material'])
        elif kind == 'materials':
            canonical = json.dumps(item, sort_keys=True)
            if canonical in materials:
                cache[key] = materials[canonical]
                return cache[key]
            materials[canonical] = len(out['materials'])
        cache[key] = len(out[kind])
        out[kind].append(item)
        return cache[key]

    for uid in ids:
        node = glb.nodes[uid]
        assert 'rotation' not in node and glb.pose(uid)[1] == list(node.get('translation', [0.0, 0.0, 0.0])), \
            f'{uid}: placeholder source nodes are flat and carry translation only'
        t01 = fa01_translation[uid]
        out['nodes'].append(dict(name=uid, mesh=copy('meshes', node['mesh']),
                                 translation=posed_translation(t01, poses[uid]),
                                 extras=dict(instance_id=uid, fa01_translation=t01, pose=poses[uid] or 'fa01')))
    binary.extend(b'\0' * (-len(binary) % 4))
    out['buffers'] = [dict(byteLength=len(binary))]
    return out, bytes(binary)


def check_pitch_eye(poses, translations):
    """The pitch eye stack sits on the FA-02 base eye: the FA-221 pin's node 5 mm
    outboard of it (its head), as the pose overlay shipped it."""
    if 'FA-221__001' not in translations or poses.get('FA-221__001') != 'pitch-eye':
        return 0
    pin = foot_mm(translations['FA-221__001'])
    assert dist(add(pin, [5, 0, 0]), FA02_PITCH_EYE) < 1e-3, pin
    return sum(1 for u, p in poses.items() if p == 'pitch-eye' and u in translations)


# ----------------------------------------------------------------- crane pads
def check_crane_points(glb, uid, points):
    """Each pad's centre and inset corners lie on one upward flat face height."""
    faces = []
    for a, b, c in (([foot_mm(v) for v in t]) for t in glb.triangles(uid)):
        n = cross(sub(b, a), sub(c, a))
        size = idmap.length(n)
        if size and n[2] / size > 0.999:
            faces.append((a, b, c))
    def on_face(x, y, z):
        for a, b, c in faces:
            if abs(a[2] - z) > 0.5:
                continue
            d = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
            if d == 0:
                continue
            l1 = ((b[1] - c[1]) * (x - c[0]) + (c[0] - b[0]) * (y - c[1])) / d
            l2 = ((c[1] - a[1]) * (x - c[0]) + (a[0] - c[0]) * (y - c[1])) / d
            if l1 >= -1e-9 and l2 >= -1e-9 and l1 + l2 <= 1 + 1e-9:
                return True
        return False
    for name, ((x, y, z), (sx, sy)) in points.items():
        # The centre, the edge midpoints 5 mm in, and the corners 15 mm in
        # (the pads' corners are chamfered).
        for dx, dy, inset in ((0, 0, 0), (-1, 0, 5), (1, 0, 5), (0, -1, 5), (0, 1, 5),
                              (-1, -1, 15), (-1, 1, 15), (1, -1, 15), (1, 1, 15)):
            px, py = x + dx * (sx / 2 - inset), y + dy * (sy / 2 - inset)
            if not on_face(px, py, z):
                raise AssertionError(f'{uid} crane point {name}: no upward face at ({px}, {py}, {z}) mm')


# ----------------------------------------------------------------- build
def fa01_origins():
    parts = json.loads(idmap.MANIFEST.read_text())['parts']
    return {p['instance_id']: godot(p['assembled_position_m']) for p in parts}, {p['instance_id']: p for p in parts}


def build(rows=None, glbs=None, mesh_source=None):
    """(sources dict, pending.glb bytes, summary, GLBs by name, the placeholder Glb)."""
    rows = rows or idmap.read_map()
    glbs = glbs if glbs is not None else present_glbs()
    origins01, manifest = fa01_origins()
    by_fa02 = {r['fa02_id']: r for r in rows.values()}
    harness = idmap.clip_harnesses()
    poses = pending_members(rows)
    by_name = {g.name: g for g in glbs}
    for name in idmap.ACCEPTED_GLBS:
        assert name in by_name, f'{name} is missing'
    # FA-02 instances: one GLB each (fa02_identity_map --check holds the rest).
    owner_glb = {}
    for g in glbs:
        for uid in g.nodes:
            assert uid not in owner_glb, f'{uid} is in {owner_glb[uid]} and {g.name}'
            owner_glb[uid] = g.name
    model_ids = {u for u, name in owner_glb.items() if name in idmap.MODEL_GLBS}
    unknown = set(owner_glb) - set(by_fa02)
    assert not unknown, f'GLB ids not in the identity map: {sorted(unknown)[:10]}'
    pending_left = sorted((u for u in poses if u not in model_ids), key=idmap.natural)
    source = mesh_source or mesh_sources(pending_left)
    pending_data, pending_binary = build_pending_glb(pending_left, poses, source)
    pending_bytes = encode_glb(pending_data, pending_binary)
    placeholder = Glb(PENDING_GLB, data=pending_data, binary=pending_binary)
    eye_stack = check_pitch_eye(poses, {u: placeholder.nodes[u]['translation'] for u in pending_left})

    stacks = idmap.fa02_stacks({u: dict(owner=g.nodes[u]['extras'].get('owner'), seat=idmap.extra_mm(g.nodes[u]['extras']['seat']),
                                        axis=idmap.unit(g.nodes[u]['extras']['axis']))
                                for g in glbs for u in g.nodes if idmap.is_hardware(u)})
    partner = dict(stacks)
    partner.update({w: b for b, w in stacks.items()})

    records = {}
    for g in glbs + [placeholder]:
        for uid in sorted(g.nodes, key=idmap.natural):
            row = by_fa02[uid]
            is_pending = row['rule'] == 'pending'
            extras = g.nodes[uid].get('extras', {}) if not is_pending or g is not placeholder else {}
            # Ids that keep their FA-01 id and part fall back to the FA-01 origin
            # (a pending id's as posed in pending.glb).
            fa01_origin = (posed_translation(origins01[uid], poses[uid]) if is_pending
                           else origins01[row['fa01_uid']] if row['rule'] == 'same' else None)
            rule, origin, q_frame, local, src_box = part_frame(g, uid, fa01_origin)
            offset_t, offset_q = node_offset(g, uid, origin, q_frame)
            seat = extras.get('seat')
            holes = extras.get('holes') or []
            assert len(holes) % 8 == 0, (uid, len(holes))
            manifest_part = manifest[row['fa01_uid']]
            records[uid] = dict(
                glb=g.name, pending=is_pending, fa01=row['fa01_uid'], rule=row['rule'],
                frame=dict(position=rnd(origin), quaternion=rnd(q_canonical(q_frame))), frame_rule=rule,
                node_offset=dict(position=rnd(offset_t), quaternion=rnd(offset_q)),
                part_id=extras.get('part_id', manifest_part['part_id'] if is_pending else None),
                part_name=extras.get('part_name', manifest_part['label'] if is_pending else None),
                owner=extras.get('owner') or row['owner'] or None,
                partner=partner.get(uid) or row['partner'] or None,
                seat=rnd(godot(seat)) if seat else None,
                axis=(rnd(godot(extras['axis'])) if seat else
                      rnd(godot([-c for c in manifest_part['insertion_axis']])) if is_pending and 'insertion_axis' in manifest_part
                      else None),
                motion_group=extras.get('motion_group'), merge_group=extras.get('merge_group'),
                bench_step=extras.get('bench_step'), harness=harness.get(uid) if idmap.fam(uid) == 'FA-607' else None,
                holes=[rnd(godot(holes[i:i + 3]) + godot(holes[i + 3:i + 6]) + holes[i + 6:i + 8]) for i in range(0, len(holes), 8)],
                bounds=dict(local=[rnd(local[0]), rnd(local[1])], source=[rnd(src_box[0]), rnd(src_box[1])]))
            if extras.get('assembly') in idmap.ASSEMBLY_ACTUATOR:
                records[uid]['actuator'] = idmap.ASSEMBLY_ACTUATOR[extras['assembly']]
            assert inside([0, 0, 0], *local), (uid, local)
    assert set(records) == set(by_fa02), sorted(set(records) ^ set(by_fa02))[:10]
    assert len(records) == 745

    crane = {}
    for uid, points in CRANE_POINTS.items():
        g = by_name[records[uid]['glb']]
        check_crane_points(g, uid, points)
        frame = records[uid]['frame']
        crane[uid] = {name: dict(source=rnd(godot_m(centre)),
                                 local=rnd(q_rot(q_conj(frame['quaternion']), sub(godot_m(centre), frame['position']))),
                                 size_mm=list(size))
                      for name, (centre, size) in points.items()}
    # Each barrel's eyes and pin axis (FA-510 extras, foot metres) in source space.
    actuators = {}
    for uid, r in records.items():
        if idmap.fam(uid) == 'FA-510' and 'actuator' in r:
            e = by_name[r['glb']].nodes[uid]['extras']
            actuators[r['actuator']] = dict(base_eye=rnd(godot(e['base_eye'])), rod_eye=rnd(godot(e['rod_eye'])),
                                            pin_axis=rnd(godot(e['pin_axis'])))
    assert sorted(actuators) == ['F', 'P', 'R'], sorted(actuators)
    sources = dict(
        about='FA-02 foot sources (tools/author_foot_sources.py; design/game/fa02-identity-switch-plan.md §3.1). '
              'Per id: the part frame (position, quaternion), the mesh transform inside it (node_offset = '
              'frame⁻¹·node), FA-02 extras, and bounds in the frame (local) and in source space.',
        space='Godot source space: metres, X robot right, Y up, -Z forward; quaternions x, y, z, w',
        glbs=[g.name for g in glbs] + ([PENDING_GLB.name] if pending_left else []),
        bench_bases={u: list(q) for u, q in sorted(BENCH_BASES.items())},
        crane_points=crane,
        actuators=actuators,
        sources={u: records[u] for u in sorted(records, key=idmap.natural)})
    summary = dict(frame_rules=count(r['frame_rule'] for r in records.values()),
                   pending=len(poses), placeholders=len(pending_left), modelled=len(model_ids & set(poses)),
                   posed=count(p for u, p in poses.items() if p and u in pending_left), eye_stack=eye_stack,
                   placeholder_source=Path(source[0].path).name)
    return sources, pending_bytes, summary, by_name, placeholder


def count(values):
    out = defaultdict(int)
    for v in values:
        out[v] += 1
    return dict(sorted(out.items()))


def to_json(sources):
    """One record per line, so diffs show which ids changed."""
    head = {k: v for k, v in sources.items() if k != 'sources'}
    lines = ['{']
    for k, v in head.items():
        lines.append(f' {json.dumps(k)}: {json.dumps(v, ensure_ascii=False, sort_keys=True)},')
    lines.append(' "sources": {')
    items = list(sources['sources'].items())
    for i, (u, r) in enumerate(items):
        lines.append(f'  {json.dumps(u)}: {json.dumps(r, ensure_ascii=False, sort_keys=True)}' + (',' if i < len(items) - 1 else ''))
    lines += [' }', '}', '']
    return '\n'.join(lines)


# ----------------------------------------------------------------- overlaps
class Solid:
    """Ray-parity inside test over a mesh's triangles (rays along +X), with a
    YZ grid so each ray tests only nearby triangles."""
    CELL = 0.01

    def __init__(self, triangles):
        self.grid = defaultdict(list)
        for tri in triangles:
            ys, zs = [p[1] for p in tri], [p[2] for p in tri]
            for iy in range(math.floor(min(ys) / self.CELL), math.floor(max(ys) / self.CELL) + 1):
                for iz in range(math.floor(min(zs) / self.CELL), math.floor(max(zs) / self.CELL) + 1):
                    self.grid[(iy, iz)].append(tri)

    def contains(self, p):
        hits = 0
        for a, b, c in self.grid.get((math.floor(p[1] / self.CELL), math.floor(p[2] / self.CELL)), ()):
            d = (b[1] - a[1]) * (c[2] - a[2]) - (c[1] - a[1]) * (b[2] - a[2])
            if abs(d) < 1e-14:
                continue
            u = ((p[1] - a[1]) * (c[2] - a[2]) - (c[1] - a[1]) * (p[2] - a[2])) / d
            v = ((b[1] - a[1]) * (p[2] - a[2]) - (p[1] - a[1]) * (b[2] - a[2])) / d
            if u < 0 or v < 0 or u + v > 1:
                continue
            if a[0] + u * (b[0] - a[0]) + v * (c[0] - a[0]) > p[0]:
                hits += 1
        return hits % 2 == 1

    def deep(self, p, depth):
        """p and its six neighbours `depth` away along each axis are inside."""
        if not self.contains(p):
            return False
        return all(self.contains([p[0] + dx, p[1] + dy, p[2] + dz])
                   for dx, dy, dz in ((depth, 0, 0), (-depth, 0, 0), (0, depth, 0), (0, -depth, 0), (0, 0, depth), (0, 0, -depth)))


def overlaps(sources, glbs, placeholder):
    """[(pending id, FA-02 id, box overlap mm, deep vertices one way, other way)]."""
    depth = OVERLAP_MM / 1000
    records = sources['sources']
    pending = [u for u, r in records.items() if r['glb'] == placeholder.name]
    others = [u for u, r in records.items() if r['glb'] != placeholder.name]
    def box(u): return records[u]['bounds']['source']
    def glb_of(u): return placeholder if records[u]['glb'] == placeholder.name else glbs[records[u]['glb']]
    tri_cache, solid_cache = {}, {}
    def tris(u):
        if u not in tri_cache:
            tri_cache[u] = glb_of(u).triangles(u)
        return tri_cache[u]
    def solid(u):
        if u not in solid_cache:
            solid_cache[u] = Solid(tris(u))
        return solid_cache[u]
    def deep_count(a, b):
        lo, hi = box(b)
        pts = {tuple(round(c, 4) for c in p) for t in tris(a) for p in t}
        pts = [p for p in pts if inside(p, [x + depth for x in lo], [x - depth for x in hi], 0)]
        return sum(solid(b).deep(p, depth) for p in pts)
    out = []
    for u in pending:
        ulo, uhi = box(u)
        for v in others:
            vlo, vhi = box(v)
            overlap = min(min(uhi[k], vhi[k]) - max(ulo[k], vlo[k]) for k in range(3))
            if overlap <= depth:
                continue
            a, b = deep_count(u, v), deep_count(v, u)
            if a or b:
                out.append((u, v, round(overlap * 1000, 1), a, b))
    return out


def print_overlaps(sources, glbs, placeholder):
    found = overlaps(sources, glbs, placeholder)
    print(f'Overlap report: {len(found)} pending/FA-02 pairs reach more than {OVERLAP_MM:g} mm inside each other '
          '(box overlap mm; vertices of the pending part deep inside the FA-02 part, and the reverse):')
    for u, v, box_mm, a, b in sorted(found, key=lambda x: (idmap.natural(x[0]), idmap.natural(x[1]))):
        print(f'  {u:14s} {v:16s} box {box_mm:7.1f} mm   deep vertices {a:5d} / {b:5d}')
    return found


# ----------------------------------------------------------------- main
def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--check', action='store_true', help='fail if sources.json or pending.glb is out of date')
    parser.add_argument('--overlaps', action='store_true', help='print only the overlap report')
    args = parser.parse_args()
    if idmap.ignored_note():
        print(idmap.ignored_note())
    sources, pending_bytes, summary, glbs, placeholder = build()
    text = to_json(sources)
    # The game loads its own byte copies of the model GLBs.
    copies = {OUT_DIR / g.name: g.path.read_bytes() for g in glbs.values()}
    if args.overlaps:
        print_overlaps(sources, glbs, placeholder)
        return 0
    if args.check:
        stale = [p.name for p, want in ((SOURCES_JSON, text.encode()), (PENDING_GLB, pending_bytes), *copies.items())
                 if not p.exists() or p.read_bytes() != want]
        extra = sorted(p.name for p in OUT_DIR.glob('*.glb') if p not in copies and p != PENDING_GLB)
        if extra:
            print(f'Not a foot source: {", ".join(extra)} in {OUT_DIR.name}/; run {Path(__file__).name}', file=sys.stderr)
            return 1
        if stale:
            print(f'Out of date: {", ".join(stale)}; run {Path(__file__).name}', file=sys.stderr)
            return 1
        if summary['placeholder_source'] != PENDING_GLB.name:
            # Phase 1 deletes foot-fa01.glb: the placeholders must rebuild from themselves.
            ids = [u for u in sources['sources'] if sources['sources'][u]['glb'] == PENDING_GLB.name]
            again = encode_glb(*build_pending_glb(ids, pending_members(idmap.read_map()), pending_self_source(ids)))
            assert again == pending_bytes, 'pending.glb does not rebuild from itself'
    else:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        SOURCES_JSON.write_text(text)
        PENDING_GLB.write_bytes(pending_bytes)
        for path, data in copies.items():
            if not path.exists() or path.read_bytes() != data:
                path.write_bytes(data)
        for path in OUT_DIR.glob('*.glb'):
            if path not in copies and path != PENDING_GLB:
                path.unlink()
                Path(str(path) + '.import').unlink(missing_ok=True)
    print(f'foot sources OK: {len(sources["sources"])} ids, frames {summary["frame_rules"]}; '
          f'{summary["placeholders"]} placeholders in {PENDING_GLB.name} from {summary["placeholder_source"]} '
          f'(posed {summary["posed"]}; pitch eye stack on the FA-02 eye: {summary["eye_stack"]}), '
          f'{summary["modelled"]} pending ids modelled; {len(copies)} model GLBs copied')
    if not args.check:
        print_overlaps(sources, glbs, placeholder)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
