"""From the root run blender -b -P game/workshop/tools/author_arm_lines.py."""
import json
import math
from pathlib import Path
import sys

import bpy

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from author_bone import casting
import kit
import lines
import lines_move
import ram
import shells

ROOT = Path("game/workshop/assets/arms")
LEDGER = json.loads((ROOT/"rest/arm-rest.json").read_text())


def write(file, data):
    (ROOT/file).write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":"))+"\n")


def xyz(v):
    return [round(c, 7) for c in (v[0], v[2], -v[1])]


def export(file, pages, groups):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for group in groups:
        bpy.ops.import_scene.gltf(filepath=str(Path(f"models/arms/output/arms_{group}.glb").resolve()))
    pool = list(bpy.context.scene.objects)
    rows = []
    for page in LEDGER["order"][pages]:
        if not page["slots"]:
            continue
        family = page["key"].split(".")[0]
        sub = {"lines": lines, "shells": shells, "ramIn": ram, "ramOut": ram}[family].SUB
        parts = [(p,q) for p in sub.pieces if p.page == page["page"] for q in p.placed]
        assert len(parts) == len(page["slots"])
        for uid,(p,q) in zip(page["slots"],parts):
            seat = LEDGER["pieces"][uid]
            assert seat["seat"] == q.key
            row = dict(uid=uid, page=page["key"], name=seat["name"], centre=seat["centre"],
                       way=next(iter(seat["way"]),[0,0,.08]), finish=p.mat)
            rows.append(row)
            if page["key"] in ("lines.24","lines.25","lines.26","ramIn.18","ramOut.18"):
                continue
            matches = [o for o in pool if o.name.startswith(seat["family"]+"__")]
            # Repeated stock has one source mesh. Spring payout and the
            # follower lengths are different on each installed pin.
            if matches and not uid.startswith(("AR-363__", "AR-377-B__")):
                obj = min(matches, key=lambda o: math.dist(xyz(o.location), row["centre"]))
                pool.remove(obj)
                row["points"] = [xyz(obj.matrix_world @ v.co) for v in obj.data.vertices]
                row["faces"] = [list(reversed(f.vertices[:])) for f in obj.data.loop_triangles]
            else:
                print("casting",uid,flush=True)
                casting(row,p,q)
            assert row["faces"],uid
    write(file,rows)


def sample(i, angle):
    path = lines.run(i,angle)
    s = lines_move.along(path)
    # Keep every corner. Sampling across a corner shortens the installed
    # cut and moves the jacket off the design's bearing surface.
    stations = [0]
    for distance in s[1:]:
        stations.append(max(stations[-1]+1,round(distance*480/s[-1])))
    assert stations[-1] == 480
    points = []
    for a,b,p,q in zip(stations,stations[1:],path,path[1:]):
        for k in range(b-a):
            points.append(xyz(tuple(x+(y-x)*k/(b-a) for x,y in zip(p,q))))
    return points+[xyz(path[-1])]


def motion(angle):
    # Matched stations down each cut give matching vertices between degrees.
    paths = [sample(i,angle) for i in (2,0,1)]
    paths += [[xyz(v) for v in ram.hoses(side,angle,i)] for side in (1,-1) for i in (0,1)]
    pins = [round(lines.anchor(i,angle)[0],7) for i in range(3)]
    return dict(paths=paths,pins=pins)


export("elbow-lines.json",slice(173,199),["lines_simple"])
export("forearm-shells.json",slice(199,210),["shells_upper","shells_frame","shells_simple"])
write("elbow-travel.json",[motion(a) for a in range(101)])
