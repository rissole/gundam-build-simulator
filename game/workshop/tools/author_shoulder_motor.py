"""From the repository root run blender -b -P game/workshop/tools/author_shoulder_motor.py."""
import json
import sys
from pathlib import Path
import bpy

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from author_bone import casting
import kit
import motor


def xyz(point):
    return [round(x, 7) for x in (point[0], point[2], -point[1])]


def model(row, obj):
    mesh = obj.data
    row["points"] = [xyz(obj.matrix_world @ v.co) for v in mesh.vertices]
    row["faces"] = [list(reversed(f.vertices[:])) for f in mesh.loop_triangles]


root = Path("game/workshop/assets/arms")
ledger = json.loads((root/"rest/arm-rest.json").read_text())
for path in sorted(Path("models/arms/output").glob("arms_motor_*.glb")):
    bpy.ops.import_scene.gltf(filepath=str(path.resolve()))
pool = list(bpy.context.scene.objects)
rows = []
for i, page in enumerate(ledger["order"][20:33]):
    placements = [(p,q) for p in motor.P if p.page==page["page"] for q in p.placed]
    assert len(placements)==len(page["slots"])
    for j, (piece,part) in enumerate(placements):
        ids = [ledger["order"][20+i+k*14]["slots"][j] for k in range(3)]
        seat = ledger["pieces"][ids[0]]
        assert seat["family"]==kit.short(piece.pn) and seat["seat"]==part.key
        row = dict(ids=ids, page=i+1, name=seat["name"], centre=seat["centre"],
                   way=seat["way"], moving=part.key in motor.ROD, finish=piece.mat)
        matches = [o for o in pool if o.name.startswith(seat["family"]+"__")]
        if matches:
            import math
            obj = min(matches, key=lambda o:math.dist(xyz(o.location), row["centre"]))
            pool.remove(obj)
            model(row, obj)
        else:
            casting(row, piece, part)
        rows.append(row)
assert len(rows)==112 and not pool
mounts = []
for g in range(3):
    R, A, out, *_ = motor.seat(g, drop=motor.DELIVERY_DROP)
    mounts.append(dict(at=xyz(A), axes=[xyz(kit._mv(R,v)) for v in [motor.X,motor.Z,motor.neg(motor.Y)]],
                       out=out, pins=[xyz(axis) for _,axis in motor.ball_seats(g,(0,0,0),R,A,out)]))
(root/"shoulder-motor.json").write_text(json.dumps(dict(rows=rows,mounts=mounts),ensure_ascii=False,separators=(",",":"))+"\n")
