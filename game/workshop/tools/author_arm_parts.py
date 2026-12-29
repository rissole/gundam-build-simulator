"""Run author_finger_meshes.py in background Blender first. Then run this with Python.
Keep the whole design in its unit frames, separate from the one playable finger.
--complete requires saved model deliveries for every playable seat.
"""
import argparse
from collections import Counter, defaultdict
import csv
import json
from pathlib import Path
import sys

sys.dont_write_bytecode = True
GAME = Path(__file__).resolve().parents[1]
ROOT = GAME.parents[1]
OUT = GAME/"assets/arms"
DESIGN = ROOT/"design/arms/parts"
from author_core_parts import godot, to_quaternion
from parts_models import Mesh, box_miss, flat
from glb_io import read, subset, encode
sys.path.insert(0,str(DESIGN))
import whole
import finger
import kit


def ledger():
    units = whole.load()
    stock = {r["part_no"]:r for r in csv.DictReader((DESIGN/"whole-stock.csv").open())}
    pieces, pages, count = {}, [], Counter()
    for support,key in whole.sequence():
        row = dict(key=key,support=support,slots=[])
        pages.append(row)
        if key in whole.MOVES:
            row["control"],row["release"] = whole.MOVES[key]
            continue
        unit, leaf = key.split(".")
        page,group,_ = whole.page_step(key,units[unit],int(leaf.rstrip("ab"))-1,leaf[-1] if leaf[-1].isalpha() else "")
        row.update(title=page.title,page=page.id,control=page.control)
        for p in group:
            for q in p.placed:
                number = kit.short(p.pn)
                if number not in stock:
                    number += "-R" if kit._dot(q.rot[0],kit._cross(*q.rot[1:]))>0 else "-L"
                count[number] += 1
                uid = f"{number}__AR{count[number]:03}"
                row["slots"].append(uid)
                pieces[uid] = dict(family=number,name=stock[number]["name"],unit=unit,seat=q.key,
                                   centre=flat(godot([(a+b)/2 for a,b in zip(q.lo,q.hi)])),
                                   rotation=q.rot,offset=q.off,way=[flat(godot(q.turn(v))) for v in p.way])
    assert count == Counter({n:int(v["count"]) for n,v in stock.items()})
    assert (len(count),len(pieces),sum(len(u.pages) for u in units.values())) == (520,2431,496)
    return dict(frame="Design unit. Rotation and offset in design axes. Centre and approach in Godot axes.",order=pages,pieces=pieces)


def stock(files):
    meshes = defaultdict(list)
    for path in sorted((ROOT/"models/arms/output").glob("arms_finger_*.glb")):
        data,blob = read(path)
        for n in data["nodes"]:
            mesh = Mesh(path.stem,data,blob,n)
            meshes[mesh.number].append(mesh)
    data,blob = read(OUT/"drawings.glb")
    # Blender booleans can leave the first material slot empty. Assign the
    # drawing finish to every face, including the inside of every bore.
    paint = dict(dark="Frame", brass="Bronze", green="MotorGreen", rubber="Rubber",
                 frame="Steel", yellow="Ochre", ochre="Ochre")
    data["materials"] = [dict(name="K."+name) for name in paint.values()]
    drawings = {n["name"]:n for n in data["nodes"]}
    used = defaultdict(dict)
    doc = dict(version=1,models={},parts={},sources={},shared_kinds={},items=[],ways={},order=[],floor=[],drawer_cards=True,drawings=[])
    counts = Counter()
    for page in finger.SUB.pages[:-1]:
        slots = []
        doc["order"].append(dict(page=page.id,title=page.title,slots=slots))
        for p in finger.SUB.on(page):
            number = kit.short(p.pn)
            kind = number.lower()
            for i,q in enumerate(p.placed):
                counts[number] += 1
                uid = f"{number}__FG{counts[number]:03}"
                slots.append(uid)
                if number in meshes:
                    m = min(meshes[number],key=lambda m:box_miss(m,m.A,m.at,q))
                    assert box_miss(m,m.A,m.at,q)<.012, uid
                    used[m.model][m.node] = m.node
                else:
                    name = p.pn.replace("@","_")+"__"+str(i)
                    node = drawings.pop(name)
                    node["translation"] = flat(godot([(a+b)/2 for a,b in zip(q.lo,q.hi)]))
                    for face in data["meshes"][node["mesh"]]["primitives"]:
                        face["material"] = list(paint).index(p.mat)
                    m = Mesh("drawings",data,blob,node)
                    assert box_miss(m,m.A,m.at,q)<.0001, (uid,m.low,m.high,q.lo,q.hi)
                    if number not in doc["drawings"]:doc["drawings"].append(number)
                size = flat([b-a for a,b in zip(m.low,m.high)])
                shapes = [dict(type="box",size=size,position=flat([(a+b)/2 for a,b in zip(m.low,m.high)]))]
                doc["models"][m.model] = "res://assets/arms/"+m.model+".glb"
                doc["sources"][uid] = dict(family=number,model=m.model,node=m.node,position=flat(m.at),
                                          quaternion=to_quaternion(m.A),segment=finger.segment(p.pn),seat=p.pn,
                                          collision_shapes=shapes)
                doc["ways"][uid] = [flat(godot(q.turn(v))) for v in p.way]
                doc["items"].append(dict(instance_id=uid,source_id=uid,part_id=number,kind=kind))
                if number.startswith("H-"):
                    doc["shared_kinds"][number] = kind
                elif kind not in doc["parts"]:
                    kg = round(kit.weight(p),4)
                    carry = "hand" if kg>3.5 or number=="AR-541" else p.carry
                    doc["parts"][kind] = dict(family=number,variant="arm",title=number+" · "+p.name,
                        short_title=p.name,finish=p.mat,carry_class=carry,carry=carry,kg=kg,collision_shapes=shapes)
    assert not drawings and len(doc["items"])==105
    files[OUT/"drawings.glb"] = encode(data,blob)
    for model,nodes in used.items():
        files[OUT/(model+".glb")] = subset(ROOT/"models/arms/output"/(model+".glb"),nodes,stand=True)
    return doc


def write(path,raw,check):
    if check:
        assert path.read_bytes()==raw,path
    else:
        path.parent.mkdir(exist_ok=True,parents=True)
        path.write_bytes(raw)


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for flag in ("check","complete","finger-only"):parser.add_argument("--"+flag,action="store_true")
    args = parser.parse_args()
    files = {}
    doc = stock(files)
    files[OUT/"finger-parts.json"] = (json.dumps(doc,ensure_ascii=False,indent=2)+"\n").encode()
    print("Design solids:",*doc["drawings"],flush=True)
    if not args.finger_only:
        files[OUT/"rest/arm-rest.json"] = (json.dumps(ledger(),ensure_ascii=False,separators=(",",":"))+"\n").encode()
    for path,raw in files.items():write(path,raw,args.check)
    if args.complete and doc["drawings"]:raise SystemExit("Missing saved finger models")
