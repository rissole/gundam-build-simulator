"""The FA-02 foot sources, as every foot author reads them.

assets/foot-fa02/sources.json (written by author_foot_sources.py) is the
contract (design/game/fa02-identity-switch-plan.md §3): one record per id with
its part frame (position, quaternion in Godot source space: metres, X robot
right, Y up, -Z forward), the mesh's offset inside that frame, the FA-02
extras (part_id, part_name, owner, seat, axis, stack partner, bench_step,
harness, holes) and bounds. Authors read ids, part numbers, owners, stacks,
frames and bounds from here, never from the FA-01 manifest or a GLB.
"""
import json
import math
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
ASSETS = ROOT / 'game/workshop/assets'
DIR = ASSETS / 'foot-fa02'
RES_DIR = 'res://assets/foot-fa02/'
DATA = json.loads((DIR / 'sources.json').read_text())
RECORDS = DATA['sources']
GLBS = list(DATA['glbs'])
ACTUATORS = DATA.get('actuators', {})


def fam(uid): return uid.split('__')[0]
def num(uid): return int(uid.split('__')[1])
def base_family(family): return family[:-2] if family.endswith('-L') else family
def natural(uid): return (fam(uid), num(uid))
def is_hardware(uid): return uid[:2] in ('H-', 'W-', 'S-')
def is_washer(uid): return uid.startswith('W-')
def record(uid): return RECORDS[uid]
def part_id(uid): return RECORDS[uid]['part_id']
def part_name(uid): return RECORDS[uid]['part_name']
def owner(uid): return RECORDS[uid]['owner']
def partner(uid): return RECORDS[uid]['partner']
def pending(uid): return RECORDS[uid]['pending']                  # an id FA-02 had not modelled at the switch (identity map)
def placeholder(uid): return RECORDS[uid]['glb'] == 'pending.glb'  # still drawn by its FA-01 placeholder
def position(uid): return list(RECORDS[uid]['frame']['position'])
def quaternion(uid): return list(RECORDS[uid]['frame']['quaternion'])
def seat(uid): return RECORDS[uid]['seat']
def axis(uid): return RECORDS[uid]['axis']
def bounds_source(uid): return [list(c) for c in RECORDS[uid]['bounds']['source']]
def bounds_local(uid): return [list(c) for c in RECORDS[uid]['bounds']['local']]
def ids(): return sorted(RECORDS, key=natural)
def family_ids(family): return sorted((u for u in RECORDS if fam(u) == family), key=natural)


def quat_matrix(q):
    x, y, z, w = q
    return [[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
            [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
            [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]


def rotate(q, v):
    m = quat_matrix(q)
    return [sum(m[i][k] * v[k] for k in range(3)) for i in range(3)]


def to_frame(uid, point):
    """A source-space point in the part frame of `uid`."""
    q = quaternion(uid)
    d = [a - b for a, b in zip(point, position(uid))]
    return rotate([-q[0], -q[1], -q[2], q[3]], d)


def from_frame(uid, point):
    """A point in the part frame of `uid`, in source space."""
    return [a + b for a, b in zip(rotate(quaternion(uid), point), position(uid))]


def frame_vector(uid, vector):
    """A source-space direction in the part frame of `uid`."""
    q = quaternion(uid)
    return rotate([-q[0], -q[1], -q[2], q[3]], vector)


def _stacks():
    by_owner = defaultdict(list)
    for uid, r in RECORDS.items():
        if is_hardware(uid) and not is_washer(uid):
            washer = r['partner']
            assert washer and RECORDS[washer]['partner'] == uid, uid
            assert RECORDS[washer]['owner'] == r['owner'], (uid, washer)
            by_owner[r['owner']].append((uid, washer))
    return {o: sorted(pairs, key=lambda p: natural(p[0])) for o, pairs in by_owner.items()}


STACKS = _stacks()


def stacks(owner_uid):
    """[(bolt, washer)] fastening `owner_uid`, in bolt id order."""
    pairs = STACKS.get(owner_uid, [])
    assert pairs, f'{owner_uid} owns no fasteners'
    return list(pairs)


def dist(a, b): return math.dist(a, b)


def actuator_frame(act):
    """Source point -> (pin, radial, axis) coordinates of actuator `act` (P, R
    or F), from its barrel's base and rod eyes and pin axis."""
    eyes = ACTUATORS[act]
    base, rod, pin = eyes['base_eye'], eyes['rod_eye'], eyes['pin_axis']
    z = [b - a for a, b in zip(base, rod)]
    n = math.sqrt(sum(c * c for c in z)); z = [c / n for c in z]
    d = sum(a * b for a, b in zip(pin, z))
    x = [a - d * b for a, b in zip(pin, z)]
    n = math.sqrt(sum(c * c for c in x)); x = [c / n for c in x]
    y = [z[1] * x[2] - z[2] * x[1], z[2] * x[0] - z[0] * x[2], z[0] * x[1] - z[1] * x[0]]
    def local(p):
        q = [a - b for a, b in zip(p, base)]
        return [sum(a * b for a, b in zip(e, q)) for e in (x, y, z)]
    return local


_GLB_CACHE = {}
_TRIANGLES = {}
_SOURCE_TRIANGLES = {}


def frame_triangles(uid):
    """The source's mesh triangles in its part frame (metres), read from the
    game's copy of its GLB."""
    if uid not in _TRIANGLES:
        from author_foot_sources import Glb
        name = RECORDS[uid]['glb']
        if name not in _GLB_CACHE:
            _GLB_CACHE[name] = Glb(DIR / name)
        _TRIANGLES[uid] = [tuple(to_frame(uid, p) for p in tri) for tri in _GLB_CACHE[name].triangles(uid)]
    return _TRIANGLES[uid]


def source_triangles(uid):
    """The source's mesh triangles in foot source space (metres)."""
    if uid not in _SOURCE_TRIANGLES:
        q, origin = quaternion(uid), position(uid)
        m = quat_matrix(q)
        def place(p):
            return tuple(sum(m[i][k] * p[k] for k in range(3)) + origin[i] for i in range(3))
        _SOURCE_TRIANGLES[uid] = [tuple(place(p) for p in tri) for tri in frame_triangles(uid)]
    return _SOURCE_TRIANGLES[uid]


def _clip(polygon, k, limit, keep_below):
    """One Sutherland-Hodgman pass: the polygon's part on one side of a plane."""
    out = []
    for i, p in enumerate(polygon):
        q = polygon[i - 1]
        p_in = p[k] <= limit if keep_below else p[k] >= limit
        q_in = q[k] <= limit if keep_below else q[k] >= limit
        if p_in != q_in:
            t = (limit - q[k]) / (p[k] - q[k])
            out.append([q[j] + (p[j] - q[j]) * t for j in range(3)])
        if p_in:
            out.append(p)
    return out


def fitted_box(uid, lo, hi, source=False):
    """The tight box of the source's own surface inside the region lo..hi of its
    part frame (or, with `source`, of the foot's source space): each triangle is
    clipped to the region, so the region's faces cut the part. None when
    nothing lies inside."""
    found_lo, found_hi = [math.inf] * 3, [-math.inf] * 3
    triangles = source_triangles(uid) if source else frame_triangles(uid)
    for tri in triangles:
        if any(max(p[k] for p in tri) < lo[k] or min(p[k] for p in tri) > hi[k] for k in range(3)):
            continue
        polygon = [list(p) for p in tri]
        for k in range(3):
            polygon = _clip(_clip(polygon, k, lo[k], False), k, hi[k], True) if polygon else polygon
        for p in polygon:
            for k in range(3):
                found_lo[k] = min(found_lo[k], p[k])
                found_hi[k] = max(found_hi[k], p[k])
    return None if found_lo[0] == math.inf else (found_lo, found_hi)
