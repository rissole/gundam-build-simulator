"""Audit installed interfaces, removal and the unpowered hinge in the saved Blender scene."""

import csv
import hashlib
import json
import math
import sys
from collections import Counter
from itertools import combinations
from pathlib import Path

import bmesh
import bpy
import numpy as np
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
    master = part["owner"] if part.get("axis") else part["part_id"]
    expected = "shin" if master in {"LG-300", "LG-310", "LG-130", "LG-135"} else "thigh"
    assert part["rigid_body"] == expected, part.name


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
ids = Counter(o["part_id"] for o in knee)
print(ids, flush=True)
with (root.parents[1] / "design/legs/leg-components.csv").open() as f:
    for row in csv.DictReader(f):
        if "lug carrier" in row["name"]:
            continue
        if row["part_id"] in (
            "LG-110",
            "LG-130",
            "LG-135",
            "LG-140",
            "LG-150",
            "LG-300",
            "LG-310",
            "LG-320",
            "LG-325",
            "LG-330",
            "H-12050",
            "LG-H24100",
        ):
            pid = row["part_id"] + ("-L" if row["handed"] == "yes" else "")
            assert ids[pid] == int(row["qty_per_leg"]), pid
            assert all(
                o["part_name"].replace("×", "x") == row["name"]
                and o["finish"] == row["finish"]
                for o in knee
                if o["part_id"] == pid
            ), pid
assert len(knee) == 49 and ids["W-24"] == 16 and ids["W-12"] == 2
assert ids["LG-H24090-A"] == 8 and ids["LG-H24090"] == 4
assert sum(o["provisional"] for o in knee) == 24
for o in knee:
    proposed = o["part_id"] in ("LG-H24090-A", "LG-H24090") or (
        o["part_id"] == "W-24" and o["owner"] != "LG-110-L"
    )
    assert o["provisional"] == proposed, o.name
assert len({o.name for o in knee + thigh}) == len(knee + thigh)
for o in knee:
    bm = bmesh.new()
    bm.from_mesh(o.data)
    assert (
        all(e.is_manifold and e.is_contiguous for e in bm.edges)
        and bm.calc_volume(signed=True) > 0
    ), o.name
    bm.free()
    if o["armor"]:
        assert bpy.data.meshes[o["trace_mesh"]].use_fake_user
    if o.get("axis") and not o.name.startswith("W-"):
        seat = np.array(o["seat_m"])
        axis = np.array(o["axis"])
        (washer,) = [
            w
            for w in knee
            if w.name.startswith("W-")
            and w["owner"] == o["owner"]
            and np.linalg.norm(seat - w["seat_m"]) < 1e-6
        ]
        thickness = 2.5 if washer["part_id"] == "W-12" else 4
        length = {"LG-H24100": 100, "H-12050": 50}.get(o["part_id"], 90)
        assert np.allclose(axis, washer["axis"])
        projection = (skins[washer].p + pivot - seat) @ axis * 1000
        assert np.allclose(
            [projection.min(), projection.max()], [0, thickness], atol=0.002
        )
        assert (
            abs(((skins[o].p + pivot - seat) @ axis).min() * 1000 + length - thickness)
            < 0.002
        )
report["inventory"] = dict(ids)


def normal(o):
    if o.name.startswith("LG-110"):
        return (0, 0, -1)
    if o.name.startswith("LG-135"):
        return (1 if "002" in o.name else -1, 0, 0)
    return o.get("withdrawal", o.get("axis"))


contacts = []
for a, b in combinations(all_parts, 2):
    if a not in knee:
        continue
    if not skins[a].tree.overlap(skins[b].tree):
        continue
    for u, v in [(a, b), (b, a)]:
        if normal(u) and not skins[u].overlaps(skins[v], np.array(normal(u)) * 0.0001):
            break
    else:
        raise AssertionError((a.name, b.name))
    contacts.append([a.name, b.name])
report["contacts_separating_at_0.1_mm"] = contacts
print("Seats", len(contacts), flush=True)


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
for pid in ["LG-300", "LG-320-L", "LG-325-L"]:
    group = [o for o in knee if o["part_id"] == pid or o["owner"] == pid]
    direction = np.array(bpy.data.objects[pid + "__001"]["withdrawal"])
    for o in group:
        lift = 34 if o.name.startswith("LG-H") else 0
        if lift:
            check_path(o, [p for p in all_parts if p != o], direction, steps[:35])
        check_path(
            o,
            [p for p in all_parts if p not in group],
            direction,
            [mm + lift for mm in steps],
        )
    print(pid, "withdrawal OK", flush=True)
for o in knee:
    if o["part_id"] == "LG-330":
        sign = 1 if "002" in o.name else -1
        removed = "LG-325-L" if sign == 1 else "LG-320-L"
        check_path(
            o,
            [
                p
                for p in all_parts
                if p != o and p.get("owner") != removed and p["part_id"] != removed
            ],
            np.array([sign, 0, 0]),
            steps,
        )
# The end of the axle that passes through the bore must clear both journals.
shaft = bpy.data.objects["LG-140__001"]
check_path(
    shaft,
    [
        o
        for o in all_parts
        if o["part_id"]
        not in ["LG-140", "LG-150", "H-12050", "W-12", "LG-320-L", "LG-330"]
        and o.get("owner") != "LG-320-L"
    ],
    np.array([-1, 0, 0]),
    steps,
)
print("axle OK", flush=True)
# With the guards and caps off, remove the two retaining screws, their
# washers, and then the cap. Check the bracket similarly after the shield.
for pid, removed, axis in [
    ("LG-150", {"LG-325-L", "LG-330"}, [1, 0, 0]),
    ("LG-310", {"LG-300"}, [0, 1, 0]),
]:
    axis = np.array(axis)
    fixed = [
        o
        for o in all_parts
        if o["part_id"] not in removed and o.get("owner") not in removed
    ]
    for piece in ("bolt", "washer", "body"):
        group = [
            o
            for o in fixed
            if o.get("owner") == pid
            and o.get("axis")
            and o.name.startswith("W-") == (piece == "washer")
        ]
        if piece == "body":
            group = [o for o in fixed if o["part_id"] == pid]
        for o in group:
            fixed.remove(o)
            if pid == "LG-310" and piece != "body":
                # The broad forward land blocks a full straight pull. Once
                # clear of the base plate, take each part out to its own side.
                check_path(o, fixed, axis, [mm for mm in steps if mm <= 110])
                side = np.array([np.sign(o["seat_m"][0]), 0, 0])
                check_path(o, fixed, side, steps, start=0.110 * axis)
            else:
                check_path(o, fixed, axis, steps)
    print(pid, "withdrawal OK", flush=True)
report["bracket_hardware_path_mm"] = [
    "+Y 110",
    "outward along corresponding X axis 1200",
]
report["withdrawal_checked"] = [
    "LG-300",
    "LG-320-L",
    "LG-325-L",
    "LG-330 x2",
    "LG-310",
    "LG-150",
    "LG-140",
]


# Triangle distances. Test vertex/face candidates with Blender's BVH and
# interior edge pairs on successively smaller boxes. Distances in metres.
def edges(p, tri):
    indices = np.sort(
        np.vstack([tri[:, [0, 1]], tri[:, [1, 2]], tri[:, [2, 0]]]), axis=1
    )
    return p[np.unique(indices, axis=0)]


def boxdist(a, b):
    return np.linalg.norm(np.maximum(0, np.maximum(a[0] - b[1], b[0] - a[1])))


class EdgeBox:
    def __init__(self, e):
        self.e = e
        self.bound = (e.min((0, 1)), e.max((0, 1)))
        self.children = None

    def split(self):
        if not self.children:
            mid = self.e.mean(1)
            order = np.argsort(mid[:, np.ptp(mid, axis=0).argmax()])
            self.children = [EdgeBox(self.e[i]) for i in np.array_split(order, 2)]
        return self.children


def edge_min(a, b, d):
    if boxdist(a.bound, b.bound) >= d:
        return d
    if len(a.e) < len(b.e):
        a, b = b, a
    if len(a.e) > 48:
        for node in a.split():
            d = edge_min(node, b, d)
        return d

    # Closest points of two lines that both fall within the segments.
    def dot(x, y):
        return np.einsum("...i,...i->...", x, y)

    x, y = a.e[:, None, 0], b.e[None, :, 0]
    u, v = a.e[:, None, 1] - x, b.e[None, :, 1] - y
    w = x - y
    uu, vv, uv = dot(u, u), dot(v, v), dot(u, v)
    uw, vw = dot(u, w), dot(v, w)
    den = uu * vv - uv * uv
    s = uv * vw - vv * uw
    t = uu * vw - uv * uw
    inside = (den > 0) & (s > 0) & (s < den) & (t > 0) & (t < den)
    if inside.any():
        delta = (
            s[inside, None] * np.broadcast_to(u, (*s.shape, 3))[inside]
            - t[inside, None] * np.broadcast_to(v, (*t.shape, 3))[inside]
        ) / den[inside, None]
        return min(d, np.linalg.norm(w[inside] + delta, axis=1).min())
    return d


def clearance(a, b, angle):
    x = a.p @ turn(angle)
    tree = BVHTree.FromPolygons(x.tolist(), a.t, all_triangles=True)
    assert not tree.overlap(b.tree), angle
    d = 10.0
    for points, target in [(x, b.tree), (b.p, tree)]:
        for q in points:
            r = target.find_nearest(q, d)[3]
            if r is not None:
                d = min(d, r)

    def near(p, ids, other):
        e = edges(p, ids)
        gap = np.maximum(
            0, np.maximum(e.min(1) - other.max(0), other.min(0) - e.max(1))
        )
        return EdgeBox(e[np.linalg.norm(gap, axis=1) <= d + 0.00001])

    return round(1000 * edge_min(near(x, a.ids, b.p), near(b.p, b.ids, x), d), 3)


def group(numbers):
    return Skin(
        [
            o
            for o in knee
            if o["part_id"] in numbers or o["owner"] in numbers and o.get("axis")
        ]
    )


shield = group(["LG-300"])
guard = group(["LG-320-L", "LG-325-L", "LG-330"])
plates = Skin(thigh)
fork = group(["LG-110-L", "LG-140", "LG-150"])
ram = Skin([o for o in context if o.name.startswith(("LG-340", "LG-345", "LG-346"))])
moving = group(["LG-300", "LG-310"])
stub = skins[next(o for o in context if o.name.startswith("LG-100"))]


# Bound motion between samples. A triangle turns by at most the largest
# vertex radius times half the sample interval. Reject distant triangle
# boxes, then subdivide unresolved angular intervals at their midpoint.
def sweep(a, b):
    radius = np.linalg.norm(a.p[:, 1:], axis=1).max()
    bt = b.p[b.ids]
    blo = bt.min(1)
    bhi = bt.max(1)
    count = 0

    def segment(lo, hi):
        nonlocal count
        mid = (lo + hi) * 0.5
        points = a.p @ turn(mid)
        count += 1
        d = radius * math.radians((hi - lo) * 0.5) + 0.00001
        tr = points[a.ids]
        low = tr.min(1) - d
        high = tr.max(1) + d
        mask = ((low <= b.hi) & (high >= b.lo)).all(1)
        if not mask.any():
            return
        nearby = ((blo <= high[mask].max(0)) & (bhi >= low[mask].min(0))).all(1)
        if not nearby.any():
            return
        low = low[mask]
        high = high[mask]
        al = blo[nearby]
        ah = bhi[nearby]
        overlap = any(
            np.any(np.all((al <= u) & (ah >= l), axis=1)) for l, u in zip(low, high)
        )
        if not overlap:
            return
        if hi - lo <= 2:
            # Even where long triangle boxes overlap, exact surface
            # separation greater than the arc bound certifies this interval.
            gap = clearance(a, b, mid) / 1000
            if gap > d + 0.00001:
                return
            assert hi - lo > 0.02, (lo, hi, gap, d)
        segment(lo, mid)
        segment(mid, hi)

    segment(0, 120)
    return count


results = {}
for name, a, b, rotates in [
    ("guard_thigh", guard, plates, False),
    ("guard_drive_context", guard, ram, False),
    ("shield_thigh", shield, plates, True),
    ("shield_guard", shield, guard, True),
    ("shield_bracket_fork", moving, fork, True),
    ("bracket_thigh", group(["LG-310"]), plates, True),
    ("bracket_guard", group(["LG-310"]), guard, True),
    ("upper_shin_thigh", stub, plates, True),
    ("upper_shin_guard", stub, guard, True),
    ("upper_shin_fork", stub, skins[bpy.data.objects["LG-110-L__001"]], True),
]:
    low = clearance(a, b, 0)
    high = clearance(a, b, 120) if rotates else low
    if name == "guard_drive_context":
        high = None  # disconnected during flex
    print(name, low, high, flush=True)
    count = sweep(a, b) if rotates else 0
    results[name] = {"neutral_mm": low, "flexed_mm": high, "intervals": count}
report["provisional_flex_degrees"] = [0, 120]
report["clearances"] = results


def span(deg):
    return np.linalg.norm(
        np.array([0.46, -0.46, 1.3]) - np.array([0.44, -0.50, -0.80]) @ turn(deg)
    )


report["eye_span_m"] = {str(deg): span(deg) for deg in [0, 40, 41, 120]}
out = Path(sys.argv[-1]) if "--" in sys.argv else root / "work/knee/fit.json"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(report, indent=2) + "\n")
