"""The two clamp bands on Workbenches 2 and 1. Run after author_booster_parts.py.

Take the first five band pages from the full register. Page six goes on the
engine, so its keepers stay offline until there is an engine to take them.
"""
import argparse
import json
import math
import sys
from collections import defaultdict
from pathlib import Path

sys.dont_write_bytecode = True
from glb_io import subset

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
ASSETS = HERE.parent / "assets"
OUT = ASSETS / "boosters"

# WB1. Keep the three keeper drawers free until the lower assembly is stocked.
BAYS = [("L", ["BP-301", "BP-309"]),
        ("m", [None]*3 + ["BP-302", "D-08060", "BP-306", "BP-307", "BP-308", "N-24",
                           "BP-303", "BP-304", "BP-305", "P-03025", "D-20055", "BP-310",
                           "BP-311", "BP-312"] + [None]*6)]
STOCK = [pn for _, names in BAYS for pn in names if pn]
TITLE = "Booster clamp bands"
GOALS = [
    "Hang the strap on Workbench %d and fit the other half. Turn the band to pin four shoes to each half.",
    "Slide the cup and ten springs onto the pull rod, then lock the nuts against the washer.",
    "Join the straps and fit the cradle and claw. Secure each hinge pin with a split pin.",
    "Fit the rails around the pull rod. Turn the band to drive the crank pin, fit both pivots and screw on the grips.",
    "Swing the handle open and shut, then push in the safety pin.",
]


def xyz(p):
    return [round(n, 7) for n in p]


def minus(a, b):
    return xyz(x-y for x, y in zip(a, b))


def strap_boxes(origin):
    # Keep the centre hollow. Use chords of each bend, not the mesh bounds.
    points = band.path()
    boxes = []
    for a, b in zip(points, points[1:]):
        dx, dy = b[0]-a[0], b[1]-a[1]
        boxes.append(dict(type="box", size=xyz([math.hypot(dx,dy), .048, .003]),
                          position=minus([(a[0]+b[0])/2, .19, -(a[1]+b[1])/2], origin),
                          rotation_degrees=[0, round(math.degrees(math.atan2(dy, dx)), 5), 0]))
    return boxes


def mechanism(groups, origin):
    # Pulling the handle moves the crank pin on a circle. The peg at the other end
    # slides along the line of pull, releasing the disc stack by 9.8 mm.
    point = lambda xy: minus([xy[0], .19, -xy[1]], origin)  # noqa: E731
    opened = band.rear_eye(band.OPEN)
    def path(g, eye): return [point(p) for p in band.path(g, eye)]
    return dict(pivot=point(band.PIV), crank=point(band.CRANK), hook=point(band.HOOK),
                travel=band.TURN, release=.0098, spread=band.OPEN, draw=round(opened[0]-band.EYE1[0], 7),
                closed_path=path(0, band.EYE1), open_path=path(band.OPEN, opened),
                groups=groups, centre=point((0, 0)))


def product(reg, unit, sources, kinds, parts):
    pages = [p for p in reg["order"] if p["sub"] == "band" and p["unit"] == unit and p["page"] in ("d1","d2","d3","d4","d5")]
    assert [len(p["slots"]) for p in pages] == [18,15,8,11,1]
    pieces = [s for page in pages for s in page["slots"]]
    root = pieces[0]
    origin = sources[root]["position"]
    groups = defaultdict(list)
    for sid in pieces: groups[sources[sid]["family"]].append(sid)
    straps, shoes, pins = (groups[n] for n in ["BP-301","BP-302","BP-305"])
    rails, grips = groups["BP-309"], groups["BP-311"]
    slots = {}
    # Mechanical prerequisites within each group, including the nested
    # washers and individual hinges, are separate from the guided order.
    needs = {
        "BP-301": [[], []],
        "BP-302": [[straps[i%2]] for i in range(8)],
        "D-08060": [[shoe] for shoe in shoes],
        "BP-306": [[]],
        "BP-307": [groups["BP-306"]],
        "BP-308": [[sid] for sid in groups["BP-307"]+groups["BP-308"][:-1]],
        "W-24": [[groups["BP-308"][-1]]],
        "N-24": [groups["W-24"], [groups["N-24"][0]]],
        "BP-303": [[straps[1]]],
        "BP-304": [[straps[0]]],
        "BP-305": [straps, groups["BP-304"], groups["BP-303"]],
        "P-03025": [[pin] for pin in pins],
        "BP-309": [groups["P-03025"]+groups["N-24"]]*2,
        "D-20055": [rails],
        "BP-310": [[rail] for rail in rails],
        "BP-311": [rails]*2,
        "H-08025": [[grip] for grip in grips for _ in range(2)],
        "BP-312": [pages[3]["slots"]+groups["D-08060"]],
    }
    assert {k:len(v) for k,v in needs.items()} == {k:len(v) for k,v in groups.items()}
    for sid in pieces:
        source, kind = sources[sid], kinds[sid]
        family = source["family"]
        i = groups[family].index(sid)
        label = parts[kind]["title"] if kind in parts else {"washer":"W-24 · Washer M24","h-08025":"H-08025 · Screw M8×25"}[kind]
        spec = dict(accepts=kind, label=label, pose_source=sid, requires=needs[family][i], merge_group="band")
        if family == "BP-301":
            spec["collision_shapes"] = strap_boxes(origin)
            spec["target"] = minus([.714 if not i else -.714,.19,.06], origin)
        if family == "P-03025":
            spec["pose_source"] = sid+"__bent"
            sources[spec["pose_source"]] = dict(source,node=source["home_node"])
        if kind in parts and parts[kind]["carry_class"] == "pocket":spec["collision_shapes"] = []
        slots[sid] = spec
    bench = 3-unit
    manual, shown = [], []
    for n, page in enumerate(pages):
        wanted = [u for u in page["slots"] if u != root]
        does = []
        if n == 4:
            for move in ["open","shut"]:
                does.append(dict(op="operate", machine="band_handle", command=move,
                                 completed_by=dict(machine="band_handle", owner="@self", turned=move)))
        for sid in wanted:
            if does and does[-1]["op"]=="fit" and kinds[does[-1]["slots"][-1]]==kinds[sid]:does[-1]["slots"].append(sid)
            else:does.append(dict(op="fit", slots=[sid]))
        goal = GOALS[n] % bench if not n else GOALS[n]
        if n==0 and unit==2:goal = "Hang the strap on Workbench 1. Swap for a finished band or fit the other half and pin on the shoes."
        picture = [slots[u]["pose_source"] for u in page["slots"]]
        view = dict(direction=[.3,1,.2], up=[0,0,-1]) if n in (0,2) else dict(direction=[.2,.45,1], up=[0,1,0])
        manual.append(dict(title=page["title"],goal=goal,slots=wanted,view="components",objectives=does,
                           diagram_views=[dict(title=page["title"],sources=picture,context=list(shown),offsets={},context_padding=.06,**view)]))
        shown += picture
    name = "booster_band_"+str(unit)
    # Registered sources have Godot axes (P,A,-Q). The build origin is the first
    # strap. At zero roll, world axes at the long hold are (Q+.39,A-.19,P).
    hold = dict(rotation_degrees=[0,-90,-90],position=xyz([.39-origin[2],-origin[0],origin[1]-.19]),turns=False)
    title = "Booster clamp band"
    definition = dict(title=title,carry_class="two_hand",interaction="components",root_slot=root,frame_source=root,
                      work_locations=["station"],milestones=dict(ready=pieces),bench_span=True,only_station="bench_%d_span"%bench,
                      render_groups=True,merge_after="ready",station_hold=hold,handling=dict(distance=1.1),slots=slots,manual=manual,band=mechanism(groups,origin))
    build = dict(id=name,definition=name,label=title,base=root,home=[0,0,0],home_rotation_degrees=[0,0,0],
                 home_shelf=True,home_forward=.062*(3-unit))
    if unit == 2:build["behind"] = "booster_band_1"
    return definition, build


def generate():
    global band
    sys.path.insert(0, str(ROOT / "design/torso/backpack/parts"))
    import band
    from author_core_build import text
    reg = json.loads((OUT / "rest/booster-rest.json").read_text())
    sources, models, files = {}, {}, {}
    keep = defaultdict(dict)
    for page in reg["order"]:
        if page["sub"]!="band" or page["page"] in ("d6","d7"):continue
        for uid in page["slots"]:
            s = reg["sources"][uid]
            sources[uid] = s
            for node in {s["node"],s.get("home_node",s["node"])}:keep[s["model"]][node]=node
    for key, wanted in keep.items():
        path = ROOT / reg["models"][key]
        if key.endswith("_hardware"):
            game_path=path
        else:
            game_path = OUT / (key+".glb")
            # Keep the exporter's seated poses for comparison with the register.
            # Core.pieces extracts mesh data in the node's own frame.
            files[game_path]=subset(path,wanted,stand=True)
        models[key]="res://"+game_path.relative_to(HERE.parent).as_posix()
    kinds = {u:reg["shared_kinds"].get(s["family"],s["family"].lower()) for u,s in sources.items()}
    parts = {k:v for k,v in reg["parts"].items() if k in kinds.values()}
    assert {v["family"] for v in parts.values()} == set(STOCK)
    parts["bp-301"]["handling"] = dict(distance=1.1,rotation_degrees=[-90,0,0])
    items = [dict(instance_id=u,source_id=u,part_id=sources[u]["family"],kind=k,location="bin") for u,k in kinds.items()]
    assert len(kinds)==len(items)==106
    assemblies,builds,steps = {},[],[]
    for unit in [1,2]:
        d,b = product(reg,unit,sources,kinds,parts)
        assemblies[b["definition"]] = d
        builds.append(b)
        steps += [[b["id"],i] for i in range(5)]
    doc = dict(version=1,about="Generated by tools/author_band.py",parts=parts,models=models,sources=sources,
               items=items,supports={},assemblies=assemblies,builds=builds)
    files[OUT/"band.json"]=text(doc).encode()
    path=ASSETS/"manual-chapters.json"
    lines=path.read_text().splitlines()
    prefix='    {"id": "booster_bands"'
    for i,line in enumerate(lines):
        if line.startswith(prefix):del lines[i:i+2];break
    i=next(i for i,l in enumerate(lines) if l.startswith(('    {"id": "booster_pumps"','    {"id": "backpack"')))
    lines[i]=lines[i].replace('["core"]','["booster_bands"]')
    lines[i:i]=[prefix+', "title": "'+TITLE+'", "after": ["core"],','     "steps": '+json.dumps(steps)+'},']
    files[path]=("\n".join(lines)+"\n").encode()
    json.loads(files[path])
    return files


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check",action="store_true")
    args=parser.parse_args()
    for path,data in generate().items():
        if args.check:assert path.exists() and path.read_bytes()==data, path
        else:path.write_bytes(data)
    print("BAND 2 × 53 bench pieces, 10 pages", "OK" if args.check else "written")
