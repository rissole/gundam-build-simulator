"""Both booster turbopumps. Run after author_booster_parts.py.

The first impeller must go on before the spacer and second impeller. The
register groups by drawing, so change their order in the bench recipe only.
"""
import argparse
import json
import math
import sys
from collections import defaultdict
from pathlib import Path

sys.dont_write_bytecode = True
from author_core_build import text
from glb_io import subset

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
ASSETS = HERE.parent / "assets"
OUT = ASSETS / "boosters"
TITLE = "Booster pumps"
GOALS = [
    "Hang the turbine disc on stand E. Slide in twenty blades and snap on the blade ring.",
    "Pin the shaft to the turbine disc and drive the six screws.",
    "Fit the exhaust ring, shield and sleeve. Lower the frame over the shaft and fasten the feet.",
    "Press the spacers and spring between the bearings. Fit the spring ring and speed sensor.",
    "Stack the cold seal and screw down the cover against the spring.",
    "Slide the spacer between the impellers. Key the inducer to the shaft and tighten the locknut over the tab washer.",
    "Spin the inducer one full turn.",
    "Seat the seal and the dowels, then lower the volute around the impellers.",
    "Fit the seal and pin the return ring halves between the impellers.",
    "Fit the seal and bolt the upper housing through the volute.",
    "Seat the seal and inlet elbow. Swing the pipe over the front foot and fit the lock screw.",
    "Turn the pump over until the turbine faces up. Pin the nozzle ring and fit the copper ring.",
    "Bolt the hot scroll to the exhaust ring.",
    "Fit the outlet seal and pipe. Screw the clamp halves together.",
]
SECOND = "Hang the disc on stand F. Swap for a finished pump or sweep in the blades and snap on the ring."
SHARED = {"h-06016":"H-06016 · M6 × 16 screw", "h-08025":"H-08025 · M8 × 25 screw"}
ROTOR = {"BP-101", "BP-102", "BP-103", "BP-104", "D-08020@shaft", "H-06016@shaft",
         "BP-105", "BP-110", "BP-114", "BP-117", "BP-118", "BP-119", "BP-120", "BP-121", "BP-122"}


def frame_boxes():
    """Three separate feet and a bearing housing with an open axial bore."""
    boxes = []
    def box(x,y,z,a,b,c,angle=0):
        boxes.append(dict(type="box", size=[a,b,c],
                          position=[round(x,6),round(y+.6855,6),round(z+.0752,6)],
                          rotation_degrees=[0,angle,0]))
    for angle in (90,210,330):
        axis = math.radians(angle)
        for r,y,w,h,depth in [(.138,-.707,.196,.024,.030),(.274,-.662,.092,.110,.030),(.335,-.610,.070,.020,.080)]:
            box(r*math.cos(axis),y,-r*math.sin(axis),w,h,depth,angle)
    for angle in range(0,360,30):
        axis = math.radians(angle)
        for r,y,w,h,depth in [(.097,-.764,.142,.014,.050),(.038,-.718,.014,.080,.020),(.085,-.669,.100,.018,.045)]:
            box(r*math.cos(axis),y,-r*math.sin(axis),w,h,depth,angle)
    return boxes


def operate(move):
    return dict(op="operate", machine="pump_drive", command=move,
                completed_by=dict(machine="pump_drive", owner="@self", turned=move))


def product(reg, unit, sources, kinds, parts):
    pages = [p for p in reg["order"] if p["sub"] == "pump" and p["unit"] == unit]
    assert [p["page"] for p in pages] == ["p"+str(i) for i in range(1,15)]
    pieces = [s for page in pages for s in page["slots"]]
    assert len(pieces) == len(set(pieces)) == 108
    root = pieces[0]
    assert sources[root]["position"] == [0,-.8215,0] and sources[root]["quaternion"] == [0,0,0,1]
    groups = defaultdict(list)
    for sid in pieces:
        groups[sources[sid]["seat"]].append(sid)
    impellers = groups["BP-117"]
    assert sources[impellers[0]]["position"][1] < sources[impellers[1]]["position"][1]
    pages[5]["slots"][1:3] = [groups["BP-118"][0],impellers[1]]
    # Each branch names the real seats that must already be occupied.
    # Symmetric seats remain independent, as do the two bearing spacers.
    needs = {}
    def need(key, *previous):
        needs[key] = [s for name in previous for s in groups[name]]
    need("BP-101")
    need("BP-102", "BP-101")
    need("BP-103", "BP-102")
    need("BP-104", "BP-103")
    need("D-08020@shaft", "BP-104")
    need("H-06016@shaft", "D-08020@shaft")
    need("BP-106", "H-06016@shaft")
    need("BP-107", "BP-106")
    need("BP-105", "H-06016@shaft")
    need("BP-108", "BP-107", "BP-105")
    need("D-08020@frame", "BP-108")
    need("H-08025@frame", "D-08020@frame")
    need("BP-109", "H-08025@frame")
    need("B-30062", "BP-109")
    need("BP-110", "B-30062")
    need("BP-111", "B-30062")
    need("BP-112", "BP-111")
    need("B-30062@upper", "BP-110", "BP-112")
    need("R-62", "B-30062@upper")
    need("BP-113", "BP-110")
    need("BP-114", "R-62")
    need("BP-115", "BP-114")
    need("BP-132", "BP-115")
    need("OR-072", "R-62")
    need("BP-116", "OR-072", "BP-132")
    need("H-06016@seal", "BP-116")
    need("BP-117", "H-06016@seal")
    needs["BP-118"] = [impellers[0]]
    needs["BP-119"] = [impellers[1]]
    need("BP-120", "BP-119")
    need("BP-121", "BP-120")
    need("BP-122", "BP-121")
    need("OR-218", "BP-122", "BP-113")
    need("D-08020@volute", "BP-122", "BP-113")
    need("BP-123", "OR-218", "D-08020@volute")
    need("OR-218@return", "BP-123")
    need("BP-124", "OR-218@return")
    need("D-08020@return", "BP-124")
    need("OR-218@first", "D-08020@return")
    need("BP-125", "OR-218@first")
    need("H-08100", "BP-125")
    need("OR-098", "H-08100")
    need("BP-126", "OR-098")
    need("H-06016@elbow", "BP-126")
    need("BP-127", "H-06016@elbow")
    need("D-08020@nozzle", "BP-127")
    need("BP-128", "BP-127")
    need("BP-129", "BP-128", "D-08020@nozzle")
    need("H-08025@scroll", "BP-129")
    need("OR-072@pipe", "H-08025@scroll")
    need("BP-130", "OR-072@pipe")
    need("BP-131", "BP-130")
    need("H-08025@clamp", "BP-131")
    assert set(groups) == set(needs)
    slots = {}
    for sid in pieces:
        key = sources[sid]["seat"]
        kind = kinds[sid]
        label = SHARED[kind] if kind in SHARED else parts[kind]["title"]
        requires = groups["BP-118"] if sid == impellers[1] else needs[key]
        spec = dict(accepts=kind,label=label,pose_source=sid,requires=requires,merge_group="pump")
        if kind in SHARED or parts[kind]["carry_class"] == "pocket":
            spec["collision_shapes"] = []
        if key == "BP-104":
            spec["collision_shapes"] = [dict(type="box",size=[.084,.010,.084],position=[0,-.1405,0]),
                                        dict(type="box",size=[.030,.300,.030],position=[0,.0145,0])]
        if key == "BP-108":
            spec["collision_shapes"] = frame_boxes()
        if key == "BP-123":
            # The outlet flange is 76 mm lower than the volute. The space
            # beside its neck must stay clear to drive the clamp screws.
            spec["collision_shapes"] = [dict(type="box",size=[.332,.072,.332],position=[-.0133,.0205,.0112]),
                                        dict(type="box",size=[.080,.080,.080],position=[.1667,-.0165,-.1688])]
            spec["target_offset"] = [0,.046,.13]
        if key == "BP-124":
            spec["target_offset"] = [.055,.005,.055]
        if key == "BP-125":
            spec["target_offset"] = [0,.016,.085]
        if key == "BP-130":
            spec["collision_shapes"] = [dict(type="box",size=[.072,.149,.072],position=[0,.008,0]),
                                        dict(type="box",size=[.108,.016,.108],position=[0,-.0745,0])]
        if key == "BP-131":
            spec["target_offset"] = [.025,0,.025]
            spec["collision_shapes"] = [dict(type="box",size=[.095,.018,.048],position=[.011,0,.011],
                                             rotation_degrees=[0,45,0])]
        # Aim at the rim, not the shaft inside each concentric seat.
        radius = {"BP-103":.096,"BP-106":.160,"BP-107":.128,"BP-109":.024,"B-30062":.022,
                  "BP-110":.019,"BP-111":.026,"BP-112":.026,"B-30062@upper":.022,"R-62":.030,
                  "BP-114":.018,"BP-115":.025,"BP-132":.025,"OR-072":.035,"BP-116":.048,
                  "BP-117":.060,"BP-118":.020,"OR-218":.108,"OR-218@return":.108,
                  "OR-218@first":.108,"OR-098":.048,"BP-127":-.138,"BP-128":-.145}.get(key)
        if radius:
            spec["target_offset"] = [0,0,radius]
        if key in ["BP-109","B-30062","BP-110","BP-111","BP-112","B-30062@upper","R-62"]:
            # Reach down through the frame's 88 mm bearing pocket.
            spec["sight_depth"] = .095
        slots[sid] = spec
    manual, shown = [], []
    for n, page in enumerate(pages):
        wanted = [u for u in page["slots"] if u != root]
        does = []
        if n == 6:
            does.append(operate("spin"))
        if n == 11:
            does.append(operate("invert"))
        for sid in wanted:
            if sid == groups["H-06016@elbow"][0]:
                does.append(operate("lock"))
            if does and does[-1]["op"] == "fit" and kinds[does[-1]["slots"][-1]] == kinds[sid]:
                does[-1]["slots"].append(sid)
            else:
                does.append(dict(op="fit",slots=[sid]))
        goal = SECOND if unit == 2 and n == 0 else GOALS[n]
        picture = list(page["slots"])
        view = dict(direction=[.23,1,.22],up=[0,0,-1]) if n < 11 else dict(direction=[.4,-1,-.25],up=[0,0,1])
        offsets = {}
        if n in (1,2,3,4,5,7,9,10):
            view = dict(direction=[.6,.6,1],up=[0,1,0])
            height = .03
            for obj in does:
                for sid in obj.get("slots",[]):
                    offsets[sid] = [0,round(height,3),0]
                height += .045
        context = list(shown)
        if n == 6:
            picture = groups["BP-120"]+impellers+groups["BP-113"]+groups["BP-101"]
            context = [uid for uid in shown if uid not in picture]
            view = dict(direction=[-.8,.35,-.7],up=[0,1,0])
        manual.append(dict(title=page["title"],goal=goal,slots=wanted,view="components",objectives=does,
                           diagram_views=[dict(title=page["title"],sources=picture,context=context,
                                               offsets=offsets,context_padding=.05,**view)]))
        shown += page["slots"]
    name = "booster_pump_"+str(unit)
    motion = dict(groups=groups,rotor=[sid for sid in pieces if sources[sid]["seat"] in ROTOR])
    hold = dict(rotation_degrees=[90,0,0],position=[0,-.071,-.1515])
    d = dict(title="Booster pump",carry_class="two_hand",interaction="components",root_slot=root,frame_source=root,
             work_locations=["station"],milestones=dict(ready=pieces),only_station="prep"+str(6+unit),
             render_groups=True,merge_after="ready",station_hold=hold,handling=dict(distance=1.1,rotation_degrees=[-90,0,0]),
             slots=slots,manual=manual,pump=motion)
    b = dict(id=name,definition=name,label=d["title"],base=root,home=[0,0,0],home_rotation_degrees=[0,0,0],
             home_shelf=True,home_forward=.04*(2-unit))
    if unit == 2:
        b["behind"] = "booster_pump_1"
    return d,b


def generate():
    reg = json.loads((OUT / "rest/booster-rest.json").read_text())
    sources, models, files = {}, {}, {}
    keep = defaultdict(dict)
    kinds, items = {}, []
    for page in reg["order"]:
        if page["sub"] != "pump":
            continue
        for uid in page["slots"]:
            s = reg["sources"][uid]
            sources[uid] = s
            stock = uid
            keep[s["model"]][s["node"]] = s["node"]
            for tag in ["stock","insertion"]:
                if tag+"_node" in s:
                    node = s[tag+"_node"]
                    keep[s["model"]][node] = node
                    sources[uid+"__"+tag] = dict(s,node=node)
                    if tag == "stock":
                        stock = uid+"__stock"
            kind = reg["shared_kinds"].get(s["family"],s["family"].lower())
            kinds[uid] = kind
            items.append(dict(instance_id=uid,source_id=stock,part_id=s["family"],kind=kind,location="bin"))
    for key,wanted in keep.items():
        path = ROOT / reg["models"][key]
        if key in ("chest_hardware","engine_hardware"):
            game_path = path
        else:
            game_path = OUT / (("pump_fasteners" if key == "boosters" else key)+".glb")
            files[game_path] = subset(path,wanted,stand=True)
        models[key] = "res://"+game_path.relative_to(HERE.parent).as_posix()
    parts = {k:v for k,v in reg["parts"].items() if k in kinds.values()}
    assert len(kinds) == len(items) == 216 and len(parts) == 39
    for part in parts.values():
        if part["carry_class"] == "pocket":
            continue
        size = part["collision_shapes"][0]["size"]
        handling = dict(distance=1.1)
        if size[2] > .18:
            handling["rotation_degrees"] = [-90,0,0]
        part["handling"] = handling
    assemblies, builds, steps = {},[],[]
    for unit in [1,2]:
        d,b = product(reg,unit,sources,kinds,parts)
        assemblies[b["definition"]] = d
        builds.append(b)
        steps += [[b["id"],i] for i in range(14)]
    doc = dict(version=1,about="Generated by tools/author_pump.py",parts=parts,models=models,sources=sources,
               items=items,supports={},assemblies=assemblies,builds=builds)
    files[OUT/"pump.json"] = text(doc).encode()
    path = ASSETS/"manual-chapters.json"
    lines = path.read_text().splitlines()
    prefix = '    {"id": "booster_pumps"'
    for i,line in enumerate(lines):
        if line.startswith(prefix):
            del lines[i:i+2]
            break
    i = next(i for i,l in enumerate(lines) if l.startswith(('    {"id": "booster_rings"','    {"id": "backpack"')))
    lines[i] = lines[i].replace('["booster_bands"]','["booster_pumps"]')
    lines[i:i] = [prefix+', "title": "'+TITLE+'", "after": ["booster_bands"],','     "steps": '+json.dumps(steps)+'},']
    files[path] = ("\n".join(lines)+"\n").encode()
    json.loads(files[path])
    return files


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check",action="store_true")
    args = parser.parse_args()
    for path,data in generate().items():
        if args.check:
            assert path.exists() and path.read_bytes() == data, path
        else:
            path.write_bytes(data)
    print("PUMP 2 × 108 bench pieces, 28 pages", "OK" if args.check else "written")
