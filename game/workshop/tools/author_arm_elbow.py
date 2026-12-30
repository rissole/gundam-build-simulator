"""From the root run blender -b -P game/workshop/tools/author_arm_elbow.py."""
import json
import math
import sys
from pathlib import Path

import bpy

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from author_bone import casting
import kit
import elbow
import frame
import lines
import ram


def xyz(v):
    return [round(c, 7) for c in (v.x, v.z, -v.y)]


def export(name, pages, groups, modules=None):
    modules = modules or {"elbow": elbow, "lines": lines, "frame": frame, "ramIn": ram, "ramOut": ram}
    root = Path("game/workshop/assets/arms")
    ledger = json.loads((root/"rest/arm-rest.json").read_text())
    for group in groups:
        bpy.ops.import_scene.gltf(filepath=str(Path(f"models/arms/output/arms_{group}.glb").resolve()))
    pool = list(bpy.context.scene.objects)
    rows = []
    for page in ledger["order"][pages]:
        if not page["slots"]:
            continue
        family = page["key"].split(".")[0]
        sub = modules[family].SUB
        parts = [(p, q) for p in sub.pieces if p.page == page["page"] for q in p.placed]
        assert len(parts) == len(page["slots"])
        for uid, (p, q) in zip(page["slots"], parts):
            seat = ledger["pieces"][uid]
            assert seat["family"] in (kit.short(p.pn), kit.short(p.pn)+"-L", kit.short(p.pn)+"-R") and seat["seat"] == q.key
            row = dict(uid=uid, page=page["key"], name=seat["name"], centre=seat["centre"],
                       way=seat["way"][0], finish=p.mat)
            matches = [o for o in pool if o.name.startswith(seat["family"]+"__")]
            if family in ("ramOut", "wramOuter"):
                source = rows[-46 if family == "ramOut" else -52]
                assert source["centre"] == row["centre"] and source["name"] == row["name"]
                row["points"], row["faces"] = source["points"], source["faces"]
            elif matches:
                obj = min(matches, key=lambda o: math.dist(xyz(o.location), row["centre"]))
                pool.remove(obj)
                row["points"] = [xyz(obj.matrix_world @ v.co) for v in obj.data.vertices]
                row["faces"] = [list(reversed(f.vertices[:])) for f in obj.data.loop_triangles]
            else:
                casting(row, p, q)
            assert row["faces"], uid
            rows.append(row)
    (root/name).write_text(json.dumps(rows, ensure_ascii=False, separators=(",", ":"))+"\n")


if __name__ == "__main__":
    if "--joint" not in sys.argv and "--rams" not in sys.argv:
        export("upper-elbow.json", slice(90, 98), ["elbow_simple", "elbow_forged", "lines_simple"])
        bpy.ops.wm.read_factory_settings(use_empty=True)
        export("forearm-frame.json", slice(98, 124), ["frame", "frame_simple", "lines_simple"])

    if "--rams" not in sys.argv:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        export("elbow-joint.json", slice(124, 137), ["axle", "elbow_forged", "elbow_simple"])

    if "--joint" not in sys.argv:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        export("elbow-rams.json", slice(137, 173), ["ram_simple", "elbow_simple"])
