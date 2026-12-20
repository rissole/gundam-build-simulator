"""Measure the exposed rear return in each thigh profile in the saved scene."""

import json
from pathlib import Path
from statistics import median

import bpy
from mathutils.bvhtree import BVHTree

g = bpy.context.evaluated_depsgraph_get()
report = {
    "method": "Side rays at 1 mm in -Y, every 10 mm in Z through both meshes, from X +/-2 m. Count the run of exposed dark return immediately forward of the cover paint. Includes folded transitions, excludes crown and hem beyond the round 7 lap range."
}


def measure(sign, offset):
    pair = [bpy.data.objects[f"LG-2{i + offset}-L__001"] for i in (10, 20)]
    ts = [(BVHTree.FromObject(o, g), o.evaluated_get(g).data) for o in pair]

    def hit(d, z):
        hits = []
        for i, (t, m) in enumerate(ts):
            _, _, f, dep = t.ray_cast(
                (sign * 2, -d * 0.001, z * 0.001), (-sign, 0, 0), 2
            )
            if f is not None:
                hits.append((dep, i, m.materials[m.polygons[f].material_index].name))
        return min(hits, default=(5, None, None))[1:]

    widths = []
    for z in range(6070, 8351, 10):
        ray = [hit(d, z) for d in range(560, 1001)]
        j = next(i for i, r in enumerate(ray) if r == (1, "K.Ivory"))
        k = j
        while k and ray[k - 1][1] in ("K.Gap", "K.Frame"):
            k -= 1
        widths.append([z, j - k])
    data = sorted(w for z, w in widths)
    report[pair[0].name] = {
        "min_mm": min(data),
        "max_mm": max(data),
        "median_mm": median(data),
        "p10_mm": data[len(data) // 10],
        "p90_mm": data[9 * len(data) // 10],
    }
    print(pair[0].name, report[pair[0].name])


measure(-1, 0)
measure(1, 5)
(Path(__file__).resolve().parents[1] / "output/detail/round-10/reveal.json").write_text(
    json.dumps(report, indent=2) + "\n"
)
