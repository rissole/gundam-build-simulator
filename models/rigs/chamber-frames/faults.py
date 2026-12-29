"""Run the affected check for each variant exported by rough.py -- FOLDER all.

Run check.py on the clean directory separately to exercise the entire assembly.
"""
import json
import sys
from pathlib import Path

import check as c


def test(folder, name, node):
    bad = c.Faults()
    path = folder/name
    files = [file for file in c.FILES if (path/(file+".glb")).read_bytes() != (folder/(file+".glb")).read_bytes()]
    assert len(files) == 1, (name, files)
    file, = files
    # Structural faults exercise the loader itself. For the other variants
    # read the GLB directly and call the relevant geometry check once.
    if name in {"wrong_name", "moved_origin", "forbidden_paint", "too_many_triangles",
                "floating_solid", "open_solid", "coplanar_paints"}:
        c.load(path, bad, files)
        return list(bad.lines())
    m = {key: c.Mesh(data["faces"], data["painted"])
         for key, data in c.read(path/(file+".glb")).items()}
    if name == "heavy_collar":
        mass, centre = c.F.balance("body")
        parts = [c.finger_at(m[key], b, pin) for b in c.FINGERS
                 for key, pin in (("Upper", c.UPPER_PIN), ("Lower", c.LOWER_PIN))]
        c.balance(bad, node, mass, (centre[0], centre[2]+1.36, -centre[1]), [m["Collar"]]+parts)
    elif name == "drive_in_finger_way":
        c.fingers(bad, m, c.Mesh([]))
    elif name == "hook_swing_blocked":
        c.hooks(bad, m, c.Mesh([]))
    elif node in ("Bridge", "Yoke", "Index", "Pad", "Tooth") and node in m:
        getattr(c, node.lower())(bad, m[node])
    elif node.endswith(" Collar"):
        (c.rim_collar if file == "frame_rim" else c.ring_collar)(bad, m["Collar"])
    elif node in ("Upper", "Lower", "Hook"):
        getattr(c, node.lower())(bad, m[node], {})
    elif file == "flare_marks":
        c.marks(bad, node, m[node], c.flare(), c.GAME["marks"]["engine_"+node[-1]])
    return list(bad.lines())


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    cases = json.loads((folder/"faults.json").read_text())
    missed = []
    for name, (node, words) in cases.items():
        lines = test(folder, name, node)
        if not any(line.startswith(node+": ") and words in line for line in lines):
            print("MISSED", name, lines[:3], flush=True)
            missed.append(name)
    print(len(cases)-len(missed), "of", len(cases), "refused", missed)
    sys.exit(bool(missed))
