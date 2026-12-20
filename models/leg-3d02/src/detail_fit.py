"""Audit the saved pilot in its neutral pose. No changes to the source scene."""

import csv
import json
from collections import Counter
from itertools import combinations
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Vector, geometry
from mathutils.bvhtree import BVHTree

root = Path(__file__).resolve().parents[1]
graph = bpy.context.evaluated_depsgraph_get()
inventory = list(bpy.data.collections["thigh_armour"].objects)
context = list(bpy.data.collections["context"].objects)
plates = {o["part_id"]: o for o in inventory if o.get("trace_mesh")}
if "knee" in bpy.data.collections:
    context += list(bpy.data.collections["knee"].objects)
assert len(plates) == 5 and len(inventory) == 99
assert sum(o["part_id"] == "LG-340" for o in context) == 2
assert sum(o["part_id"].startswith("LG-110") for o in context) == 1
with (root.parents[1] / "design/legs/leg-components-detailed.csv").open() as file:
    spec = {
        r["part_id"]: r
        for r in csv.DictReader(file)
        if r["subassembly"] == "thigh-armor" and r["category"] == "armor"
    }
assert set(spec) == set(plates)
for pid, plate in plates.items():
    assert plate["armor"] and plate["part_name"] == spec[pid]["name"]
    assert plate["finish"] == spec[pid]["finish"]
    assert bpy.data.meshes[plate["trace_mesh"]].use_fake_user
baseline = json.loads((root / "output/silhouette-r2/fit.json").read_text())
steps = [
    0.1,
    1,
    3,
    6,
    10,
    15,
    20,
    25,
    30,
    35,
    40,
    45,
    50,
    55,
    58,
    59,
    60,
    65,
    70,
    80,
    90,
    100,
    *range(110, 401, 10),
    *range(420, 1201, 20),
]
report = {
    "instances": len(inventory),
    "pull_samples_mm": steps,
    "hip": {},
    "knee": {},
    "paths": {},
}


class Surface:
    def __init__(self, o):
        self.name = o.name
        m = o.evaluated_get(graph).data
        m.calc_loop_triangles()
        self.p = [o.matrix_world @ v.co for v in m.vertices]
        self.t = [tuple(t.vertices) for t in m.loop_triangles]
        self.tree = self.at(Vector())
        self.edges = list(
            {
                tuple(sorted((i, j)))
                for tri in self.t
                for i, j in zip(tri, tri[1:] + tri[:1])
            }
        )
        self.points = np.array(self.p)
        ends = self.points[self.edges]
        self.lo = ends.min(axis=1)
        self.hi = ends.max(axis=1)
        if o in inventory:
            bm = bmesh.new()
            bm.from_mesh(m)
            assert all(e.is_manifold and e.is_contiguous for e in bm.edges), o.name
            assert bm.calc_volume(signed=True) > 0, o.name
            bm.free()

    def at(self, v):
        return BVHTree.FromPolygons([p + v for p in self.p], self.t, all_triangles=True)


def crossed(a, b, c, d):
    # Nearest interior pair on two finite edges. Endpoints are checked separately.
    pair = geometry.intersect_line_line(a, b, c, d)
    if pair:
        p, q = pair
        if (p - a).dot(p - b) <= 0 and (q - c).dot(q - d) <= 0:
            return (q - p).length
    return float("inf")


def clearance(a, b, limit):
    if max(np.maximum(a.lo.min(0) - b.hi.max(0), b.lo.min(0) - a.hi.max(0))) > limit:
        return limit
    for first, second in ((a, b), (b, a)):
        for p in first.p:
            _, _, _, d = second.tree.find_nearest(p, limit)
            if d is not None:
                limit = min(limit, d)
    near = ((a.lo <= b.hi.max(0) + limit) & (a.hi >= b.lo.min(0) - limit)).all(axis=1)
    for i in np.flatnonzero(near):
        choices = ((b.lo <= a.hi[i] + limit) & (b.hi >= a.lo[i] - limit)).all(axis=1)
        u, v = a.edges[i]
        for j in np.flatnonzero(choices):
            k, l = b.edges[j]
            limit = min(limit, crossed(a.p[u], a.p[v], b.p[k], b.p[l]))
    return limit


def corridor(a, x, y):
    assert not a.tree.ray_cast(x, (y - x).normalized(), (y - x).length)[0]
    d = min(a.tree.find_nearest(q)[3] for q in (x, y))
    for p in a.p:
        q, t = geometry.intersect_point_line(p, x, y)
        if 0 <= t <= 1:
            d = min(d, (p - q).length)
    for i, j in a.edges:
        d = min(d, crossed(a.p[i], a.p[j], x, y))
    return d


surfaces = {o: Surface(o) for o in inventory + context}
xyz = np.concatenate([surfaces[o].points for o in inventory])
report["dimensions_m"] = np.ptp(xyz, axis=0).tolist()
report["mirrored_gap_mm"] = round(2000 * (1.1 - float(xyz[:, 0].max())), 2)
assert report["mirrored_gap_mm"] >= 200
for key, ref in baseline["hip"].items():
    x, y = Vector(ref["lower"]), Vector(ref["upper"])
    d, name = min((corridor(surfaces[o], x, y), o.name) for o in inventory)
    report["hip"][key] = {"nearest": name, "spare_mm": round(d * 1000 - 80, 2)}
    assert d * 1000 - 80 >= ref["spare_mm"] - 0.02
for drive in [o for o in context if o["part_id"] == "LG-340"]:
    limit = 0.15
    for o in sorted(inventory, key=lambda o: o.name):
        d = clearance(surfaces[o], surfaces[drive], limit)
        if d < limit:
            limit, name = d, o.name
    report["knee"][drive.name] = {"nearest": name, "gap_mm": round(limit * 1000, 2)}
    old = min(m["mm"] for pair, m in baseline["pairs_mm"].items() if drive.name in pair)
    assert limit * 1000 >= old - 0.02
print(report["hip"], report["knee"], flush=True)


# Only co-seated bearing pairs are allowed to touch. Check separation by a
# tenth of a millimetre on their local extraction axes for each contact.
def bracket(o):
    return (
        o["part_id"].startswith("LG-2") and not o.get("trace_mesh") and o in inventory
    )


def lifted(a, b):
    if a.name.startswith("W-") and (b.get("part_id") in plates or bracket(b)):
        assert a["owner"] in (b.name, b["part_id"])
        return a, b, Vector(a["axis"])
    if a.name.startswith(("H-", "S-")) and b.name.startswith("W-"):
        assert (Vector(a["seat_m"]) - Vector(b["seat_m"])).length < 1e-6
        return a, b, Vector(a["axis"])
    if a.get("trace_mesh") and bracket(b):
        return a, b, Vector(a["withdrawal"])
    if bracket(a) and b["part_id"] == "LG-120":
        return (
            a,
            b,
            Vector(next(p["axis"] for p in inventory if p.get("owner") == a.name)),
        )


contacts = 0
for a, b in combinations(inventory + context, 2):
    if a in context or not surfaces[a].tree.overlap(surfaces[b].tree):
        continue
    pair = lifted(a, b) or lifted(b, a)
    assert pair, (a.name, b.name)
    u, v, n = pair
    assert not surfaces[u].at(n * 0.0001).overlap(surfaces[v].tree), (u.name, v.name)
    contacts += 1
report["bearing_contacts"] = contacts


# Precompute envelopes for straight pulls. A separating axis between the
# swept bounds and an obstacle excludes that obstacle at every sample.
def bounds(t):
    return t.points.min(0), t.points.max(0)


def obstacles(moving, delta, fixed):
    lo, hi = bounds(moving)
    lo = np.minimum(lo, lo + delta)
    hi = np.maximum(hi, hi + delta)
    for p in fixed:
        a, b = bounds(surfaces[p])
        if (a <= hi).all() and (b >= lo).all():
            yield p


# Conservative test throughout straight withdrawal. Bound each swept triangle
# by its box, then measure to points spaced at most 10 mm on each corridor.
# Every point of the axis is within 5 mm of a sample. Subdivide any ambiguous
# triangle into four and retest with smaller boxes.
def clear_of_hip(points, delta, axis_points, depth=0):
    near = points
    for coord in (2, 0, 1):
        if len(near) == 0:
            return
        a = near[:, :, coord].min(axis=1) + min(0, delta[coord])
        b = near[:, :, coord].max(axis=1) + max(0, delta[coord])
        near = near[
            (b >= axis_points[:, coord].min() - 0.086)
            & (a <= axis_points[:, coord].max() + 0.086)
        ]
    if not len(near):
        return
    lo = near.min(axis=1) + np.minimum(delta, 0)
    hi = near.max(axis=1) + np.maximum(delta, 0)
    gap = np.maximum(
        0, np.maximum(lo[:, None, :] - axis_points, axis_points - hi[:, None, :])
    )
    near = near[(gap**2).sum(axis=-1).min(axis=1) < 0.086**2]
    if not len(near):
        return
    assert depth < 8, "unresolved hip bound"
    mid = (near + np.roll(near, -1, axis=1)) * 0.5
    sub = [mid]
    for i in range(3):
        sub.append(np.stack((near[:, i], mid[:, i], mid[:, i - 1]), axis=1))
    clear_of_hip(np.concatenate(sub), delta, axis_points, depth + 1)


# A bolt and washer must share their bearing plane, size and owner.
washers = [o for o in inventory if o.name.startswith("W-")]
bolts = [o for o in inventory if o.name.startswith(("H-", "S-"))]
assert len(washers) == len(bolts) == 44
for bolt in bolts:
    seat = Vector(bolt["seat_m"])
    axis = Vector(bolt["axis"])
    (washer,) = [o for o in washers if (Vector(o["seat_m"]) - seat).length < 1e-5]
    washers.remove(washer)
    assert washer["owner"] == bolt["owner"]
    assert (Vector(washer["axis"]) - axis).length < 1e-6
    large = bolt["part_id"] == "S-36140"
    assert washer["part_id"] == ("W-36" if large else "W-24")
    heights = [(p - seat).dot(axis) for p in surfaces[washer].p]
    assert (
        abs(min(heights)) < 1e-5
        and abs(max(heights) - (0.006 if large else 0.004)) < 1e-5
    )
    tail = min((p - seat).dot(axis) for p in surfaces[bolt].p)
    assert abs(tail + (0.134 if large else 0.086)) < 1e-5
    if bolt["part_id"] == "H-24090":
        spar = next(o for o in context if o["part_id"] == "LG-120")
        assert surfaces[spar].tree.ray_cast(seat, -axis, 0.086)[0] is None
report["matched_pairs"] = len(bolts)
for pid, plate in plates.items():
    axis = Vector(plate["withdrawal"])
    group = [plate] + [o for o in inventory if o.get("owner") == plate.name]
    off = {"LG-210-L": {"LG-200", "LG-220-L"}, "LG-215-L": {"LG-200", "LG-225-L"}}.get(
        pid, set()
    )
    fixed = [
        p
        for p in inventory + context
        if p not in group
        and p.get("owner", "").split("__")[0] not in off
        and p["part_id"] not in off
    ]
    bolts = [o for o in group if o["part_id"] == "S-36140"]
    assert len(bolts) == 4
    for o in group:
        t = surfaces[o]
        lift = 0.059 if o in bolts else 0
        for ref in baseline["hip"].values():
            axis_points = np.linspace(ref["lower"], ref["upper"], 161)
            assert np.linalg.norm(axis_points[1] - axis_points[0]) < 0.01
            clear_of_hip(t.points[t.t], np.array(axis) * (1.2 + lift), axis_points)
        if lift:
            check = list(
                obstacles(
                    t, np.array(axis) * lift, [p for p in inventory + context if p != o]
                )
            )
            for mm in [0.1, *range(1, 60)]:
                tree = t.at(axis * (mm * 0.001))
                assert not any(tree.overlap(surfaces[p].tree) for p in check), (
                    o.name,
                    mm,
                )
        candidates = list(obstacles(t, np.array(axis) * (1.2 + lift), fixed))
        if candidates:
            for mm in steps:
                tree = t.at(axis * (lift + mm * 0.001))
                for p in candidates:
                    assert not tree.overlap(surfaces[p].tree), (o.name, mm, p.name)
    report["paths"][pid] = {
        "axis": list(axis),
        "off_first": sorted(off),
        "moving": [o.name for o in group],
        "retract_59_mm": [o.name for o in bolts],
        "sampled_crossings": 0,
        "hip_swept_boxes_clear": True,
    }
    print(pid, len(group), "clear", flush=True)

# Measure the actual exposed return on horizontal scan lines, independent
# of lighting. Report the axis-projected width including the sloping crown.
cages = {}
for pid, plate in plates.items():
    cage = bpy.data.meshes[plate["quad_cage"]]
    assert cage.use_fake_user and all(len(f.vertices) == 4 for f in cage.polygons)
    warp = max(
        abs((cage.vertices[i].co - f.center).dot(f.normal))
        for f in cage.polygons
        for i in f.vertices
    )
    cages[pid] = {
        "quads": len(cage.polygons),
        "max_plane_error_mm": round(1000 * warp, 4),
    }
    assert warp < 0.0005, (pid, warp)
report["plate_cages"] = cages
report["front_joints"] = {}
front = surfaces[plates["LG-200"]]
for pid, sign in [("LG-210-L", -1), ("LG-215-L", 1)]:
    cheek = surfaces[plates[pid]]
    mesh = plates[pid].evaluated_get(graph).data
    mesh.calc_loop_triangles()
    gap = {
        i
        for i, t in enumerate(mesh.loop_triangles)
        if mesh.materials[t.material_index].name == "K.Gap"
    }
    widths = []
    missed = []
    # First vertex of each four-point cheek station lies 11 mm aft of centre.
    rail = bpy.data.meshes[plates[pid]["quad_cage"]].vertices
    direction = (-sign, 0, 0)
    for z in range(5760, 8510, 10):
        # Fork pad windows interrupt this seam. The knee audit tests each pad face.
        if 5969 <= z <= 6243:
            continue
        for i in range(0, len(rail) - 4, 4):
            a, b = rail[i].co, rail[i + 4].co
            if a.z <= z / 1000 < b.z:
                point = a.lerp(b, (z / 1000 - a.z) / (b.z - a.z))
                centre = round(1000 * point.y) + 11
                break
        else:
            raise ValueError(z)
        hits = 0
        for y in range(centre - 20, centre + 21):
            origin = (2 * sign, y / 1000, z / 1000)
            x = cheek.tree.ray_cast(origin, direction, 2)
            w = front.tree.ray_cast(origin, direction, 2)
            if x[0] is None and w[0] is None:
                missed.append((z, y))
            if x[2] in gap and (w[0] is None or x[3] < w[3]):
                hits += 1
        widths.append(hits)
    report["front_joints"][pid] = {
        "rows": len(widths),
        "daylight_samples": len(missed),
        "min_median_max_mm": np.percentile(widths, [0, 50, 100]).tolist(),
    }
    assert not missed, (pid, missed[:3])
    assert 20 <= np.median(widths) <= 30, (pid, np.median(widths))
    print(pid, report["front_joints"][pid], flush=True)

# Count first-hit finish on the exported inventory alone on a 10 mm grid.
points, polys, materials = [], [], []
for obj in inventory:
    mesh = obj.evaluated_get(graph).data
    offset = len(points)
    points.extend(surfaces[obj].p)
    for face in mesh.polygons:
        polys.append(tuple(offset + i for i in face.vertices))
        materials.append(mesh.materials[face.material_index].name)
tree = BVHTree.FromPolygons(points, polys)
report["projected_ochre_pct"] = {}
for name, direction in [
    ("front", (0, 1, 0)),
    ("back", (0, -1, 0)),
    ("inner", (1, 0, 0)),
    ("outer", (-1, 0, 0)),
    ("three_quarter", (-1, 1, 0)),
]:
    n = Vector(direction).normalized()
    right = n.cross(Vector((0, 0, 1)))
    counts = Counter()
    for i in range(-160, 160):
        for j in range(572, 852):
            ray = n * 3 + right * (i * 0.01) + Vector((0, 0, j * 0.01))
            index = tree.ray_cast(ray, -n)[2]
            if index is not None:
                counts[materials[index]] += 1
    report["projected_ochre_pct"][name] = round(
        counts["K.Ochre"] / counts.total() * 100, 2
    )
(root / "output/detail/fit.json").write_text(json.dumps(report, indent=2) + "\n")
