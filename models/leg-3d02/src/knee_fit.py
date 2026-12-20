"""Audit installed interfaces, removal and the unpowered hinge in the saved Blender scene."""

import copy
import csv
import hashlib
import json
import math
import sys
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

root = Path(__file__).resolve().parents[1]
scene = Path(bpy.data.filepath)
report = {"scene_sha256": hashlib.sha256(scene.read_bytes()).hexdigest()}
graph = bpy.context.evaluated_depsgraph_get()


def collection(name):
    return list(bpy.data.collections[name].objects)


knee = collection("knee")
thigh = collection("thigh_armour")
context = collection("context")
all_parts = knee + thigh + context
pivot = np.array(bpy.data.collections["knee"]["pivot_m"])
assert np.allclose(pivot, [0, 0, 5.1])
assert len(thigh) == 99 and len(context) == 13
assert all(o["part_id"] not in ("LG-260-L", "LG-260-R") for o in thigh)
assert {o["part_id"] for o in thigh if o["part_id"].startswith("LG-260")} == {
    "LG-260-A",
    "LG-260-B",
}
for part in knee:
    master = part["owner"].split("__")[0] if part.get("axis") else part["part_id"]
    expected = "shin" if master in {"LG-300", "LG-310", "LG-130"} else "thigh"
    assert part["rigid_body"] == part["motion_group"] == expected, part.name
    required = {
        "LG-130": "shin_frame",
        "LG-310": "shin_frame",
        "LG-300": "calf_armour_shell",
        "LG-330": "knee_guards",
        "LG-320-L": "knee_guards",
        "LG-325-L": "knee_guards",
    }.get(master, "thigh_frame")
    assert part["merge_group"] == required, part.name


def turn(angle):
    c, s = math.cos(math.radians(angle)), math.sin(math.radians(angle))
    return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])  # row vectors, minus X


class Skin:
    def __init__(self, objs):
        points = []
        faces = []
        offset = 0
        for obj in objs:
            m = obj.evaluated_get(graph).data
            points.extend([obj.matrix_world @ v.co for v in m.vertices])
            faces.extend(
                [tuple(i + offset for i in t.vertices) for t in m.loop_triangles]
            )
            offset = len(points)
        self.p = np.array(points) - pivot
        self.t = faces
        self.ids = np.array(faces)
        self.tree = self.at()
        self.lo = self.p.min(0)
        self.hi = self.p.max(0)

    def at(self, offset=0):
        return BVHTree.FromPolygons(
            (self.p + offset).tolist(), self.t, all_triangles=True
        )

    def overlaps(self, other, offset):
        if (self.lo + offset > other.hi).any() or (self.hi + offset < other.lo).any():
            return False
        return bool(self.at(offset).overlap(other.tree))


skins = {o: Skin([o]) for o in all_parts}
D = bpy.data
items = knee + thigh
inv = defaultdict(list)
for o in items:
    inv[o["part_id"]].append(o)
assert len(knee) == 75 and len(set(o.name for o in items)) == 174
sources = {
    p["source_id"]
    for p in json.loads(
        (
            root.parents[1] / "game/workshop/assets/leg-prototype-content.json"
        ).read_text()
    )["parts"]
}
matched = [o["source_id"] for o in knee if o.get("source_id")]
assert len(set(matched)) == len(matched) == 19 and set(matched) <= sources
# External mounts use the handed CSV instance. Bare source IDs are only game aliases.
for o in items:
    if o.get("owner"):
        assert o["owner"] in D.objects or o["owner"] in {
            "LG-120-L__001",
            "LG-100-L__001",
        }, o.name
    if o["part_id"] == "LG-110-L" or (
        not o.get("axis") and o["merge_group"] == "thigh_armour_brackets"
    ):
        assert o["owner"] == "LG-120-L__001", o.name
for family in inv.values():
    assert len({o.data for o in family}) == 1
spec = list(
    csv.DictReader((root.parents[1] / "design/legs/leg-components-detailed.csv").open())
)
expected = Counter()
for row in spec:
    if (
        row["subassembly"] in ("thigh-armor", "knee-joint", "knee-armor")
        or row["subassembly"] == "thigh-frame"
        and "knee fork" in row["name"].lower()
    ):
        expected[
            row["part_id"],
            row["name"],
            row["finish"],
            row["status"].startswith("provisional"),
            row["category"] == "armor",
        ] += int(row["qty_per_leg"])
actual = Counter(
    (o["part_id"], o["part_name"], o["finish"], o["provisional"], o["armor"])
    for o in items
)
assert actual == expected, (actual - expected, expected - actual)
for folder, group in [("knee", knee), ("detail", thigh)]:
    mapping = {"H-24090": "LG-H24090", "S-24090": "LG-H24090-A", "S-36140": "LG-H36140"}
    pairs = {
        mapping[o["part_id"]] + o.name[-5:]: o.name
        for o in group
        if o["part_id"] in mapping
    }
    with (root / "output" / folder / "renames.csv").open() as f:
        rows = list(csv.reader(f))[1:]
        assert len(rows) == len(pairs) and pairs == dict(rows)
report["inventory"] = dict(Counter(o["part_id"] for o in knee))
report["hardware"] = {}
receivers = {p.name: p for p in items}
for prefix in ("LG-100", "LG-120"):
    receivers[prefix] = next(o for o in context if o.name.startswith(prefix))
for o in items:
    assert np.isclose(np.linalg.norm(o["withdrawal"]), 1)
    assert (
        len({p["motion_group"] for p in items if p["merge_group"] == o["merge_group"]})
        == 1
    )
    if o in knee:
        bm = bmesh.new()
        bm.from_mesh(o.data)
        assert (
            all(e.is_manifold and e.is_contiguous for e in bm.edges)
            and bm.calc_volume(signed=True) > 0
        ), o.name
        bm.free()
        if o["armor"]:
            assert D.meshes[o["trace_mesh"]].use_fake_user
    if not o.get("axis") or o.name.startswith("W-"):
        continue
    mount = receivers[o["owner"]]
    axis = np.array(o["axis"])
    seat = np.array(o["seat"]) - pivot
    assert (
        np.allclose(axis, o["withdrawal"]) and abs(np.linalg.norm(axis) - 1) < 0.00001
    )
    (w,) = [
        p
        for p in items
        if p.name.startswith("W-")
        and p["owner"] == o["owner"]
        and np.allclose(p["seat"], o["seat"], rtol=0, atol=1e-6)
    ]
    assert np.allclose(w["axis"], axis)
    size = int(w["part_id"][2:])
    thickness = {12: 2.5, 24: 4, 36: 6}[size]
    height = (skins[w].p - seat) @ axis * 1000
    assert np.allclose([height.min(), height.max()], [0, thickness], atol=0.003)
    length = int(o["part_id"][-3:])
    p = (skins[o].p - seat) * 1000
    depths = p @ axis
    assert abs(depths.min() + length - thickness) < 0.003, o.name
    # First outboard flange of the bolt and the broad ring of the washer.
    radial = np.linalg.norm(p - depths[:, None] * axis, axis=1)
    assert (
        abs(depths[(radial > size * 0.55) & (depths >= -0.002)].min() - thickness)
        < 0.004
    ), o.name
    pid = mount["part_id"]
    land = mount
    if pid == "LG-110-L":
        land = receivers["LG-120"]
    unit = np.array(Vector(axis).orthogonal().normalized())
    cross = np.cross(axis, unit)

    def directions():
        for ang in np.arange(8) * math.pi / 4:
            yield unit * math.cos(ang) + cross * math.sin(ang)

    # Probe bearing planes and the actual coaxial bore, including the receiver.
    for u in directions():
        at = seat + u * size * 0.717e-3
        distance = skins[land].tree.ray_cast(at + axis * 0.0002, -axis, 0.0004)[3]
        assert distance is not None and abs(distance - 0.0002) < 0.00001, (
            o.name,
            land.name,
            distance,
        )
    start = {"LG-330": 21, "LG-155": 30, "LG-150": 35, "LG-110-L": 40}.get(
        pid, 78 if size == 36 else 54 if o.name.startswith("S-") else 46
    )
    target = receivers.get(
        {
            "LG-150": "LG-140__001",
            "LG-310": "LG-100",
            "LG-300": "LG-310__001",
            "LG-110-L": "LG-110-L__001",
            "LG-330": "LG-110-L__001",
            "LG-155": "LG-110-L__001",
            "LG-320-L": "LG-110-L__001",
            "LG-325-L": "LG-110-L__001",
        }.get(pid, "LG-120")
    )
    if o.name.startswith("S-") and o in thigh:
        if size == 24:
            target = mount
        else:
            bracket = {
                "LG-200": "260-B" if seat[0] > 0 else "260-A",
                "LG-210-L": "265-L",
                "LG-215-L": "266-L",
                "LG-220-L": "270-L",
                "LG-225-L": "271-L",
            }[pid]
            target = receivers["LG-" + bracket + "__001"]
    tail = length - thickness

    def bore(part, d):
        c = seat - axis * d * 0.001
        ds = [skins[part].tree.ray_cast(c, u, size * 0.00085)[3] for u in directions()]
        return all(r is not None and size * 0.485 < 1000 * r < size * 0.84 for r in ds)

    assert bore(land, 1), (o.name, land.name)
    depths = np.arange(start + 0.25, tail, 0.5)
    engaged = [d for d in depths if bore(target, d)]
    assert engaged and len(engaged) * 0.5 >= size * 0.45, (o.name, target.name, engaged)
    assert (
        skins[target].tree.ray_cast(seat - axis * 0.0001, -axis, tail * 0.001 - 0.0001)[
            0
        ]
        is None
    ), (o.name, target.name)
    report["hardware"][o.name] = dict(
        washer=w.name,
        land=land.name,
        receiver=target.name,
        grip_mm=start,
        tail_mm=tail,
        engaged_mm=len(engaged) * 0.5,
        washer_mm=thickness,
    )
assert len(report["hardware"]) == 74
print("Hardware pairs", len(report["hardware"]), flush=True)
contacts = []


def normal(o):
    return (0, 0, 1) if o.name.startswith("LG-120.") else o.get("withdrawal")


for a, b in combinations(all_parts, 2):
    if a not in knee or not skins[a].tree.overlap(skins[b].tree):
        continue
    if a.name.startswith("LG-155") and b.name.startswith("LG-100"):
        assert not skins[a].overlaps(skins[b], np.array([0, 0, 0.0001]))
    else:
        assert any(
            normal(u) and not skins[u].overlaps(skins[v], np.array(normal(u)) * 0.0001)
            for u, v in ((a, b), (b, a))
        ), (a.name, b.name)
    contacts.append([a.name, b.name])
report["contacts_separating_at_0.1_mm"] = contacts
print("Contacts", len(contacts), flush=True)
fork = D.objects["LG-110-L__001"]
for s in [-1, 1]:
    for y in range(-110, 171, 2):
        for z in range(5980, 6221, 2):
            start = (
                s * 1.5,
                np.clip(y, -109.99, 169.99) * 0.001,
                np.clip(z, 5980.01, 6219.99) * 0.001 - 5.1,
            )
            d = skins[fork].tree.ray_cast(start, (-s, 0, 0))[3]
            assert d and abs(d - 0.7) < 0.00001, (s, y, z, d)
    for obst in all_parts:
        if obst == fork:
            continue
        # Conservative rejection using the swept prism of the entire pad.
        xyz = skins[obst].p[skins[obst].ids] * [s, 1, 1]
        mask = (xyz.max(1) >= [0.8, -0.110, 0.880]).all(1) & (
            xyz.min(1) <= [2, 0.170, 1.120]
        ).all(1)
        for i in range(8):
            if not mask.any():
                break
            q = xyz[mask]
            mid = (q + np.roll(q, -1, 1)) * 0.5
            xyz = np.concatenate(
                [mid]
                + [np.stack([q[:, j], mid[:, j], mid[:, j - 1]], 1) for j in range(3)]
            )
            mask = (xyz.max(1) >= [0.8, -0.110, 0.880]).all(1) & (
                xyz.min(1) <= [2, 0.170, 1.120]
            ).all(1)
        assert not mask.any(), (s, obst.name)
report["pad_rays"] = 2 * 141 * 121
print("Pads clear", flush=True)


def check_path(o, obstacles, direction, distances, start=None):
    if start is None:
        start = np.zeros(3)
    t = skins[o]
    delta = direction * max(distances) / 1000
    a = start + t.lo + np.minimum(delta, 0)
    b = start + t.hi + np.maximum(delta, 0)
    candidates = [
        v for v in obstacles if (skins[v].hi >= a).all() and (skins[v].lo <= b).all()
    ]
    for mm in distances:
        if not candidates:
            break
        move = start + direction * mm / 1000
        tree = t.at(move)
        for v in candidates:
            assert not tree.overlap(skins[v].tree), (o.name, v.name, mm)


steps = [0.1, *range(1, 91), *range(95, 301, 5), *range(310, 1201, 10)]
report["withdrawal_samples_mm"] = steps


# Reverse fitting stations. Separate each closure as a unit with its hardware.
# A24 has a two-leg exit after clearing its bore. Unload S16 by 0.1 degree.
def family(o):
    return o["owner"].split("__")[0] if o.get("axis") else o["part_id"]


def pieces(body):
    return [body] + [o for o in items if o.get("axis") and o["owner"] == body.name]


remaining = all_parts.copy()
paths = {}


def pull(part, obstacles, travel=1200, lift=0):
    direction = np.array(part["withdrawal"])
    check_path(part, obstacles, direction, [d + lift for d in steps if d <= travel])
    paths[part.name] = [travel, lift]


def remove(body, obstacles):
    kit = pieces(body)
    others = [o for o in obstacles if o not in kit]
    for o in kit:
        lift = 34 if o.name.startswith("S-") else 0
        if lift:
            check_path(
                o, [p for p in obstacles if p != o], np.array(o["axis"]), steps[:35]
            )
        pull(o, others, lift=lift)
    return others


for name in ["LG-300", "LG-320-L", "LG-325-L"]:
    remove(inv[name][0], remaining)
remaining = [
    o for o in remaining if family(o) not in {"LG-300", "LG-320-L", "LG-325-L"}
]
print("Shield and guards clear", flush=True)
for body in inv["LG-330"]:
    remaining = remove(body, remaining)
# Only the bracket hardware needs a dogleg, with the shield off.
body = inv["LG-310"][0]
for o in sorted(pieces(body)[1:], key=lambda p: p.name):
    remaining.remove(o)
    pull(o, remaining, 110)
    axis = np.array(o["axis"])
    side = np.array([np.sign(o["seat"][0]), 0, 0])
    check_path(o, remaining, side, steps, start=0.110 * axis)
    paths[o.name].append(side.tolist())
remaining = remove(body, remaining)
print("Covers and bracket clear", flush=True)
# Check structural stations without later closure steps or legacy drives.
boss = receivers["LG-100"]
spar = receivers["LG-120"]
remaining = [o for o in remaining if o in knee] + [boss, spar]
neutral = skins[boss]
unloaded = copy.copy(neutral)
unloaded.p = neutral.p @ turn(0.1)
unloaded.tree = unloaded.at()
unloaded.lo = unloaded.p.min(0)
unloaded.hi = unloaded.p.max(0)
skins[boss] = unloaded
for o in inv["LG-155"]:
    remaining = remove(o, remaining)
skins[boss] = neutral
# Actual S14 approach on the unmodified predecessor. Keep failures separate
# from the proposed relief below. No changes to the saved spar context.
flange = sorted(pieces(fork)[1:], key=lambda p: p.name)
s14 = {}
for o in flange:
    try:
        pull(o, [p for p in remaining if p != o and p not in flange])
    except AssertionError as err:
        part, blocker, first = err.args[0]
        assert blocker == spar.name
        s14[o.name] = first
report["S14_blocked_first_mm"] = s14
report["withdrawal_status"] = "blocked at inherited S14 spar" if s14 else "clear"
if s14:
    print("FAIL: inherited S14 access", s14, flush=True)
    # Evaluate a local pocket in the next spar, ceiling 6.10 m, leaving
    # the existing seat and through bore intact. Test each leg of the exit.
    cutters = []
    for x in (-0.25, 0.25):
        for s in (-1, 1):
            bpy.ops.mesh.primitive_cube_add(size=1, location=(x, s * 0.385, 6.055))
            cutter = bpy.context.object
            cutter.dimensions = (0.064, 0.45, 0.090)
            cutters.append(cutter)
            mod = spar.modifiers.new("S14 proposal", "BOOLEAN")
            mod.operation = "DIFFERENCE"
            mod.solver = "MANIFOLD"
            mod.object = cutter
    bpy.context.view_layer.update()
    baseline = skins[spar]
    skins[spar] = Skin([spar])
    # Confirm that the test has an intact seat and original rail and that
    # it did not accidentally discard the entire casting.
    assert np.allclose(skins[spar].hi, baseline.hi) and np.allclose(
        skins[spar].lo, baseline.lo
    )
    for o in flange:
        remaining.remove(o)
        start = np.array([0, 0, 0.105])
        side = np.array([0, np.sign(o["seat"][1]), 0])
        check_path(o, remaining, np.array(o["axis"]), [mm for mm in steps if mm <= 105])
        check_path(o, remaining, side, steps, start=start)
        paths[o.name] = dict(
            proposal_only=True, up_mm=105, lateral_mm=(side * 1200).tolist()
        )
        seat = np.array(o["seat"]) - pivot
        assert (
            skins[spar].tree.ray_cast(seat + [0.017, 0, 0.001], (0, 0, -1), 0.002)[0]
            is not None
        )
    for c in cutters:
        spar.modifiers.remove(
            next(m for m in spar.modifiers if m.type == "BOOLEAN" and m.object == c)
        )
        bpy.data.objects.remove(c, do_unlink=True)
    skins[spar] = baseline
    bpy.context.view_layer.update()
    print("Proposed S14 access clear", flush=True)
else:
    for o in flange:
        remaining.remove(o)
remaining.remove(spar)
check_path(spar, remaining, np.array([0, 0, 1]), steps)
for p in ["LG-150", "LG-140", "LG-110-L", "LG-135", "LG-130"]:
    for o in inv[p]:
        remaining = remove(o, remaining)
assert remaining == [boss]
print("Axle, fork, spacers and journals clear", flush=True)
# Bracket feet, before the corresponding plates. The joint and drive seats
# are installed, the covers and the front wrap are off.
stays = [o for o in thigh if o["merge_group"] == "thigh_armour_brackets"]
for body in stays:
    if body.get("axis"):
        continue
    remove(
        body, stays + context + [o for o in knee if o["merge_group"] == "thigh_frame"]
    )
assert all(o.name in paths for o in knee)
report["withdrawals_mm"] = paths
report["bracket_hardware_side_exit_mm"] = 1200
report["stop_unload_deg"] = 0.1
out = Path(sys.argv[-1]) if "--" in sys.argv else root / "output/knee/fit.json"
out.write_text(json.dumps(report, indent=2) + "\n")
print("Checked", len(paths), "paths")
