"""Run blender -b -P game/workshop/tools/author_arm_ring.py from the root."""
import json
import math
import sys
from pathlib import Path

import bpy

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from author_bone import casting
import kit
import ring


def xyz(v):
    return [round(c, 7) for c in (v.x, v.z, -v.y)]


def export():
    root = Path("game/workshop/assets/arms")
    ledger = json.loads((root/"rest/arm-rest.json").read_text())
    bpy.ops.import_scene.gltf(filepath=str(Path("models/arms/output/arms_ring_simple.glb").resolve()))
    pool = list(bpy.context.scene.objects)
    rows = []
    for number, page in enumerate(ledger["order"][63:76], 1):
        if page["key"] == "clearPad":
            continue
        number = int(page["key"].split(".")[1])
        parts = [(p, q) for p in ring.P if p.page == page["page"] for q in p.placed]
        assert len(parts) == len(page["slots"])
        for uid, (p, q) in zip(page["slots"], parts):
            seat = ledger["pieces"][uid]
            assert seat["family"] == kit.short(p.pn) and seat["seat"] == q.key
            row = dict(uid=uid, page=number, name=seat["name"], centre=seat["centre"],
                       way=seat["way"], moving=p.pn in ring.MOVING, finish=p.mat)
            matches = [o for o in pool if o.name.startswith(seat["family"]+"__")]
            if matches:
                obj = min(matches, key=lambda o: math.dist(xyz(o.location), row["centre"]))
                pool.remove(obj)
                row["points"] = [xyz(obj.matrix_world @ v.co) for v in obj.data.vertices]
                row["faces"] = [list(reversed(f.vertices[:])) for f in obj.data.loop_triangles]
            else:
                casting(row, p, q)
            rows.append(row)
    assert len(rows) == 65
    (root/"roll-ring.json").write_text(json.dumps(rows, ensure_ascii=False, separators=(",", ":"))+"\n")


export()
