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
import lines
import bone
sys.path.insert(0, str(Path("models/arms").resolve()))
import centre_plug


def xyz(v):
    return [round(c, 7) for c in (v.x, v.z, -v.y)]


def export():
    root = Path("game/workshop/assets/arms")
    ledger = json.loads((root/"rest/arm-rest.json").read_text())
    for group in ("ring_simple", "bone_simple", "lines_simple"):
        bpy.ops.import_scene.gltf(filepath=str(Path(f"models/arms/output/arms_{group}.glb").resolve()))
    pool = list(bpy.context.scene.objects)
    rows = []
    for page in ledger["order"][63:89]:
        if not page["slots"]:
            continue
        family, suffix = page["key"].split(".")
        number = int(suffix) if family == "ring" else {"lines.2": 22, "bone.15b": 23, "bone.16": 24}[page["key"]]
        sub = {"ring": ring, "bone": bone, "lines": lines}[family].SUB
        parts = [(p, q) for p in sub.pieces if p.page == page["page"] for q in p.placed]
        if number == 23:
            parts = parts[-6:]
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
    assert len(rows) == 120
    rows[106]["route"] = [[x, z, -y] for x, y, z in lines.ROLL]
    rows.append(centre_plug.model())
    (root/"roll-ring.json").write_text(json.dumps(rows, ensure_ascii=False, separators=(",", ":"))+"\n")


export()
