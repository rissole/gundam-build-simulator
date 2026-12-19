"""Neutral fit on evaluated meshes. Nearest feature pairs in metres."""

import csv
import json
from itertools import combinations, pairwise
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Vector, geometry
from mathutils.bvhtree import BVHTree

root = Path(__file__).resolve().parents[1]
graph = bpy.context.evaluated_depsgraph_get()


class Surface:
    def __init__(self, obj):
        self.name = obj.name
        evaluated = obj.evaluated_get(graph)
        mesh = evaluated.data
        mesh.calc_loop_triangles()
        self.p = [obj.matrix_world @ v.co for v in mesh.vertices]
        self.t = [tuple(t.vertices) for t in mesh.loop_triangles]
        self.bvh = BVHTree.FromPolygons(self.p, self.t, all_triangles=True)
        self.edges = list(
            {tuple(sorted((i, j))) for t in self.t for i, j in zip(t, t[1:] + t[:1])}
        )
        self.segments = np.array(self.p)[self.edges]
        self.lo = self.segments.min(axis=1)
        self.hi = self.segments.max(axis=1)
        if obj.get("armor"):
            bm = bmesh.new()
            bm.from_mesh(mesh)
            bad = sum(not e.is_manifold or not e.is_contiguous for e in bm.edges)
            hits = [
                (i, j)
                for i, j in self.bvh.overlap(self.bvh)
                if i < j and set(self.t[i]).isdisjoint(self.t[j])
            ]
            print(
                obj.name,
                len(self.t),
                "tris",
                bad,
                "bad edges",
                len(hits),
                "self contacts",
                "volume",
                round(bm.calc_volume(signed=True), 5),
            )
            if hits:
                print(
                    "self at",
                    *[
                        tuple(round(v, 3) for v in self.p[self.t[i][0]])
                        for i, j in hits[:4]
                    ],
                )
            self.stats = {
                "triangles": len(self.t),
                "bad_edges": bad,
                "self_contacts": len(hits),
                "volume_m3": bm.calc_volume(signed=True),
            }
            bm.free()


def edge_min(a, b, best):
    # A closest pair in the interiors of two edges projects onto their
    # infinite lines. Endpoint cases are already covered by vertex-face.
    limit = best[0]
    for i, (u, v) in enumerate(a.edges):
        possible = ((b.lo <= a.hi[i] + limit) & (b.hi >= a.lo[i] - limit)).all(axis=1)
        x, y = a.p[u], a.p[v]
        for j in np.flatnonzero(possible):
            m, n = b.edges[j]
            s, t = b.p[m], b.p[n]
            pair = geometry.intersect_line_line(x, y, s, t)
            if not pair:
                continue
            p, q = pair
            if (p - x).dot(p - y) > 0 or (q - s).dot(q - t) > 0:
                continue
            d = (p - q).length
            if d < best[0]:
                best = (d, p, q)
    return best


def separation(a, b):
    overlap = a.bvh.overlap(b.bvh)
    if overlap:
        i, j = overlap[0]
        return (0, a.p[a.t[i][0]], b.p[b.t[j][0]])
    best = (100, None, None)
    for first, second in ((a, b), (b, a)):
        for p in first.p:
            q, _, _, d = second.bvh.find_nearest(p, best[0])
            if q is not None and d < best[0]:
                best = (d, p, q)
    # For separated bounding boxes a positive axis gap is a conservative
    # lower bound. Use exact feature checks for close pairs.
    lower = max(np.maximum(a.lo.min(0) - b.hi.max(0), b.lo.min(0) - a.hi.max(0)))
    if lower > 0.15:
        return (float(lower), None, None)
    return edge_min(a, b, best)


def line_distance(a, start, end):
    x, y = Vector(start), Vector(end)
    direction = (y - x).normalized()
    hit = a.bvh.ray_cast(x, direction, (y - x).length)[0]
    if hit is not None:
        return (0, hit, hit)
    best = (100, None, None)
    for p in (x, y):
        q, _, _, d = a.bvh.find_nearest(p)
        if d < best[0]:
            best = (d, p, q)
    for p in a.p:
        q, u = geometry.intersect_point_line(p, x, y)
        if 0 <= u <= 1 and (p - q).length < best[0]:
            best = ((p - q).length, p, q)
    for i, j in a.edges:
        s, t = a.p[i], a.p[j]
        pair = geometry.intersect_line_line(x, y, s, t)
        if not pair:
            continue
        p, q = pair
        if (
            (p - x).dot(p - y) <= 0
            and (q - s).dot(q - t) <= 0
            and (p - q).length < best[0]
        ):
            best = ((p - q).length, p, q)
    return best


plates = sorted(bpy.data.collections["thigh_armour"].objects, key=lambda o: o.name)
context = list(bpy.data.collections["context"].objects)
assert len(plates) == 5 and len(context) == 9
assert sorted(o["part_id"] for o in context) == [
    "LG-" + n for n in ("110", "120", "230", "240", "242", "244", "250", "340", "340")
]
assert all(o["exclude_from_export"] for o in context)
assert all(bpy.data.meshes[o["trace_mesh"]].use_fake_user for o in plates)
with (root.parents[1] / "design/legs/leg-components.csv").open() as f:
    spec = {
        r["part_id"] + ("-L" if r["handed"] == "yes" else ""): r
        for r in csv.DictReader(f)
        if r["category"] == "armor" and r["subassembly"] == "thigh"
    }
assert set(spec) == {o["part_id"] for o in plates}
for o in plates:
    row = spec[o["part_id"]]
    assert (
        o.name == o["instance_id"] == o["part_id"] + "__001"
        and o["part_name"] == row["name"]
    )
    assert (
        o["armor"]
        and o["finish"] == row["finish"]
        and o["merge_group"] == "thigh_armour_shell"
    )
    assert o.matrix_world.is_identity and o.evaluated_get(graph).data.has_custom_normals
assert bpy.data.collections["context"]["exclude_from_export"]
A = [Surface(o) for o in plates]
C = [Surface(o) for o in context]
xyz = np.concatenate([np.array(o.p) for o in A])
low = xyz[:, 2].min()


def bounds_in_band(bottom, top):
    # Include cuts through the triangles, even in bands with no vertices.
    slab = list(xyz[(xyz[:, 2] >= bottom) & (xyz[:, 2] <= top)])
    for a in A:
        for x, y in a.segments:
            for h in (bottom, top):
                if (x[2] - h) * (y[2] - h) < 0:
                    slab.append(x + (y - x) * ((h - x[2]) / (y[2] - x[2])))
    points = np.array(slab)
    return {
        "z_m": [float(bottom), float(top)],
        "x_m": [float(points[:, 0].min()), float(points[:, 0].max())],
        "width_m": float(np.ptp(points[:, 0])),
        "depth_m": float(np.ptp(points[:, 1])),
    }


edges = [float(low), *np.arange(5.75, 8.51, 0.25), float(xyz[:, 2].max())]
dims = {
    "min_m": xyz.min(0).tolist(),
    "max_m": xyz.max(0).tolist(),
    "span_m": np.ptp(xyz, axis=0).tolist(),
    "lowest_300_width_m": bounds_in_band(low, low + 0.3)["width_m"],
    "mirrored_gap_m": float(2 * (1.1 - xyz[:, 0].max())),
    "bands": [bounds_in_band(a, b) for a, b in pairwise(edges)],
}
print({k: v for k, v in dims.items() if k != "bands"})
report = {
    "plates": {a.name: a.stats for a in A},
    "bounds": dims,
    "pairs_mm": {},
    "hip": {},
    "context_axis_hits": {},
}
for a, b in combinations(A + C, 2):
    if a in C:
        continue
    d, p, q = separation(a, b)
    key = a.name + " / " + b.name
    report["pairs_mm"][key] = {"mm": round(d * 1000, 2), "lower_bound": p is None}
    if d < 0.008 or b in A or b.name.startswith("LG-340") and d < 0.15:
        print(key, round(d * 1000, 2), p, q)
for carrier, x, y in [
    ("LG-240", (-0.339, 0.339, 7.4), (-0.780, 0, 8.6)),
    ("LG-242", (0.464, 0.124, 7.4), (0.390, 0.6755, 8.6)),
    ("LG-244", (-0.124, -0.464, 7.4), (0.390, -0.6755, 8.6)),
]:
    (d, p, q), name = min((line_distance(a, x, y), a.name) for a in A)
    print(carrier, "spare beyond R80", round(1000 * d - 80, 2), name, p, q)
    report["hip"][carrier] = {
        "spare_mm": round(1000 * d - 80, 2),
        "nearest": name,
        "lower": x,
        "upper": y,
    }
    for c in C:
        if c.name.startswith(carrier):
            continue
        dist, u, v = line_distance(c, x, y)
        if dist < 0.08:
            print(carrier, "existing", c.name, round(dist * 1000, 2), u, v)
            report["context_axis_hits"][carrier + " / " + c.name] = {
                "axis_distance_mm": round(dist * 1000, 2),
                "axis_point_m": [round(value, 5) for value in u],
            }
(root / "output/silhouette-r2/fit.json").write_text(json.dumps(report, indent=2) + "\n")

assert all(
    a.stats["bad_edges"] == a.stats["self_contacts"] == 0 and a.stats["volume_m3"] > 0
    for a in A
)
assert min(pair["mm"] for pair in report["pairs_mm"].values()) > 0
assert min(check["spare_mm"] for check in report["hip"].values()) > 0
assert (
    abs(dims["span_m"][0] - 2.15) <= 0.05
    and abs(dims["span_m"][1] - 2.00) <= 0.05
    and abs(dims["lowest_300_width_m"] - 1.55) <= 0.05
    and dims["max_m"][0] <= 1.00
)
