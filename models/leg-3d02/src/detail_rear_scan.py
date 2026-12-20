"""Scan each rear lap independently on a 1 mm grid in leg-local coordinates.

Run with Blender --background <scene> -P src/detail_rear_scan.py -- <report.json>.
Use --baseline after the filename to record the round 6 failure with the same rays.
"""

import hashlib
import json
import sys
from pathlib import Path

import bpy
from mathutils.bvhtree import BVHTree

graph = bpy.context.evaluated_depsgraph_get()
plates = {
    o["part_id"]: o
    for o in bpy.data.collections["thigh_armour"].objects
    if o.get("quad_cage")
}
source = Path(bpy.data.filepath)
out = Path(sys.argv[sys.argv.index("--") + 1])
report = {
    "scene_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
    "units": "mm",
    "pitch_yz": [1, 1],
    "method": "Cast from X +/-2000 to X 0, testing only the indicated pair. "
    "Scan from solid cheek to the aft limit of the cover at each height. "
    "Exclude the silhouette above the trailing corner and below the lower bevel.",
    "start_y_by_z_inclusive": [[6062, 6349, -240], [6350, 8249, -675], [8250, 8353, -580]],
}


def scan(sign, side, rear, top):
    flank, cover = [BVHTree.FromObject(plates[key], graph) for key in (side, rear)]
    direction = (-sign, 0, 0)

    def hit(tree, depth, height):
        origin = (2 * sign, -depth / 1000, height / 1000)
        return tree.ray_cast(origin, direction, 2)[0] is not None

    samples = misses = 0
    rows = []
    for low, high, y in report["start_y_by_z_inclusive"]:
        for z in range(low, min(top, high) + 1):
            # Start aft of the inset and tray except below the drive cutaway.
            start = -y
            assert hit(flank, start, z), (side, z, start)
            end = next(d for d in range(1001, start, -1) if hit(cover, d, z))
            missing = [
                d for d in range(start, end + 1)
                if not (hit(flank, d, z) or hit(cover, d, z))
            ]
            samples += end - start + 1
            misses += len(missing)
            if missing:
                rows.append([z, -max(missing), -min(missing)])
    probe = [
        -d for d in range(844, 829, -1)
        if not (hit(flank, d, 7000) or hit(cover, d, 7000))
    ]
    return {
        "cover": rear,
        "z_inclusive": [6062, top],
        "rays": samples,
        "daylight": misses,
        "affected_rows": len(rows),
        "example_rows_z_min_y_max_y": rows[:3] + rows[-3:] if len(rows) > 6 else rows,
        "missing_y_at_z7000_minus844_to_minus830": probe,
    }


# Last complete height of the side plate's trailing edge on the round 7 cage.
# Use the same height limits for the comparison scene.
report["LG-210-L"] = scan(-1, "LG-210-L", "LG-220-L", 8353)
report["LG-215-L"] = scan(1, "LG-215-L", "LG-225-L", 8351)
out.write_text(json.dumps(report, indent=2) + "\n")
for side in ("LG-210-L", "LG-215-L"):
    result = report[side]
    print(side, result["rays"], "rays,", result["daylight"], "misses")
    if "--baseline" not in sys.argv:
        assert result["daylight"] == 0, result
