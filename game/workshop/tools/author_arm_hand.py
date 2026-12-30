"""From the root run blender -b -P game/workshop/tools/author_arm_hand.py."""
import json
import math
import sys
from pathlib import Path

import bpy

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from author_arm_elbow import xyz, casting
import finger
import kit
import palm
import thumb

root = Path("game/workshop/assets/arms")
ledger = json.loads((root/"rest/arm-rest.json").read_text())
groups = ("finger_armour finger_bones finger_ends finger_electrics finger_fittings "
          "finger_hardware finger_rings hand_drive hand_grip hand_armour palm_plate "
          "palm_frame palm_cases thumb")
for group in groups.split():
    path = Path(f"models/arms/output/arms_{group}.glb")
    bpy.ops.import_scene.gltf(filepath=str(path.resolve()))
pool = list(bpy.context.scene.objects)
units = {"palm": palm.SUB, "thumb": thumb.SUB, "finger+140": finger.SUB,
         "finger+420": finger.sub(True)}


def export(name, start, end):
    rows = []
    for page in ledger["order"][start:end]:
        if not page["slots"]:
            continue
        unit = page["key"].split(".")[0]
        parts = [
            (p, q) for p in units[unit].pieces if p.page == page["page"] for q in p.placed]
        assert len(parts) == len(page["slots"])
        for uid, (p, q) in zip(page["slots"], parts):
            seat = ledger["pieces"][uid]
            assert seat["family"] == kit.short(p.pn) and seat["seat"] == q.key
            centre = seat["centre"]
            row = dict(uid=uid, page=page["key"], name=seat["name"], centre=centre,
                       way=seat["way"][0], finish=p.mat)
            if unit != "palm":
                row["link"] = (thumb if unit == "thumb" else finger).segment(p.pn)
            # The short kit was modelled on the +420 row, the ledger uses +140.
            shift = .28 if unit == "finger+420" else 0
            target = [centre[0], centre[1], centre[2]-shift]
            matches = [o for o in pool if o.name.startswith(seat["family"]+"__")]
            obj = min(matches, key=lambda o: math.dist(xyz(o.location), target), default=None)
            if obj and math.dist(xyz(obj.location), target) < .012:
                def vertex(v):
                    x, y, z = xyz(obj.matrix_world @ v.co)
                    return [x, y, round(z+shift, 7)]
                row["points"] = [vertex(v) for v in obj.data.vertices]
                row["faces"] = [list(reversed(f.vertices[:])) for f in obj.data.loop_triangles]
            else:
                print("Casting", uid)
                casting(row, p, q)
            # Set the flexible lead's strain relief below the cover lip.
            # Leave the socket and the fixed plug collar on their seats.
            if seat["family"] == "AR-635":
                for v in row["points"]:
                    if -6.34 < v[1] < -6.30:
                        v[2] = round(v[2]+.004, 7)
            assert row["faces"], uid
            rows.append(row)
    (root/name).write_text(json.dumps(rows, ensure_ascii=False, separators=(",", ":"))+"\n")


export("palm.json", 356, 368)
export("finger-long.json", 368, 380)
export("finger-short.json", 392, 404)
export("thumb-and-first-grip.json", 416, 434)
