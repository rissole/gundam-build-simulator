"""Chamber screw and wedge rings at Workbench 4. Run after author_booster_parts.py."""
import argparse
import json
import math
import struct
import sys
from collections import defaultdict
from itertools import product

sys.dont_write_bytecode = True
from author_core_parts import act, mul, flip, about, from_quaternion
from author_pump import HERE, ROOT, ASSETS, OUT, SHARED, text
from glb_io import read, refinish, subset

# Both seats are in the wedge frame, including the left unit's nine-hole
# offset. Only turn them into the engine frame when mating to the flare.
LEVEL = from_quaternion([.0075085, .0970332, -.0767842, .9922864])
PIVOT = [-.01379301044, -2.07269506809, -.00272361296]
TITLE = "Booster chamber rings"
# K.Steel mirrors the dark hall and reads as black on the bench; this shows its own colour there and on the shelf.
BRIGHT = {"BP-151": {"K.Steel": "K.Machined"}}


def vec(v):
    return [round(x, 7) for x in v]


def angles(m):
    # Godot YXZ in degrees
    y, z = math.atan2(m[0][2], m[2][2]), math.atan2(m[1][0], m[1][1])
    result = vec(map(math.degrees, (math.asin(-m[1][2]), y, z)))
    x, y, z = result
    check = mul(mul(about(1, y), about(0, x)), about(2, z))
    assert max(math.dist(a,b) for a,b in zip(m,check)) < .000001
    return result


def minus(a,b):
    return [x-y for x,y in zip(a,b)]


def level(source):
    return act(LEVEL, minus(source["position"], PIVOT)), mul(LEVEL, from_quaternion(source["quaternion"]))


def clip(points, distance):
    result = []
    if not points:
        return result
    a, u = points[-1], distance(points[-1])
    for b in points:
        v = distance(b)
        if (u >= 0) != (v >= 0):
            result.append([x+(y-x)*u/(u-v) for x,y in zip(a,b)])
        if v >= 0:
            result.append(b)
        a, u = b, v
    return result


def triangles(reg, source):
    data, binary = read(ROOT / reg["models"][source["model"]])
    node = next(n for n in data["nodes"] if n["name"] == source["node"])
    centre, rotation = level(source)
    def rows(index, fmt):
        entry = data["accessors"][index]
        view = data["bufferViews"][entry["bufferView"]]
        start = view.get("byteOffset",0) + entry.get("byteOffset",0)
        stride = view.get("byteStride", struct.calcsize(fmt))
        return [struct.unpack_from(fmt,binary,start+i*stride) for i in range(entry["count"])]
    for p in data["meshes"][node["mesh"]]["primitives"]:
        points = [[v+c for v,c in zip(act(rotation,point),centre)] for point in rows(p["attributes"]["POSITION"],"<3f")]
        fmt = {5123:"<H",5125:"<I"}[data["accessors"][p["indices"]]["componentType"]]
        order = iter(rows(p["indices"], fmt))
        for a,b,c in zip(order,order,order):
            yield points[a[0]], points[b[0]], points[c[0]]


def sectors(reg, source):
    """Clip the mesh to 18 degree sectors, split the high face of the
    wedge and bound each piece in its radial frame (WB4). Keep the bore open."""
    centre, rotation = level(source)
    faces = list(triangles(reg, source))
    solids = []
    tangent = math.tan(math.radians(9))
    for angle in range(9,360,18):
        frame = about(1,angle)
        inverse = flip(frame)
        polygons = []
        for triangle in faces:
            points = [act(inverse, [x+.018,y,z]) for x,y,z in triangle]
            points = clip(points, lambda p:p[0]*tangent+p[2])
            points = clip(points, lambda p:p[0]*tangent-p[2])
            if points:
                polygons.append(points)
        split = source["family"]=="BP-156" and 135<=angle<=225
        for sign in [-1,1] if split else [0]:
            kept = [point for poly in polygons for point in (clip(poly, lambda p:sign*(p[1]-.123)) if sign else poly)]
            spans = [(min(column)-.00025,max(column)+.00025) for column in zip(*kept)]
            assert max(math.dist(act(frame, v), [.018,0,0]) for v in product(*spans)) < .55
            mid = minus(act(frame,[sum(span)/2 for span in spans]), [.018,0,0])
            solids.append(dict(type="box", size=vec(b-a for a,b in spans),
                               position=vec(act(flip(rotation), minus(mid,centre))),
                               rotation_degrees=angles(mul(flip(rotation), frame))))
    return solids


def ring(reg, unit, pages, profiles):
    name, task = "booster_ring_"+str(unit), "wedge_"+str(unit)
    ids = [slot for page in pages for slot in page["slots"]]
    groups = defaultdict(list)
    for uid in ids:
        groups[reg["sources"][uid]["seat"]].append(uid)
    root, wedge = ids[0], ids[8]
    assert len(set(ids)) == 13 and groups["BP-156"] == [wedge]
    requires = {"BP-151":[], "BP-152":["BP-151"], "BP-153":["BP-152"], "BP-154":["BP-153"],
                "H-06016@catch":["BP-154"], "BP-155":["H-06016@catch"], "D-10030":["BP-151"],
                "BP-156":["D-10030","BP-155"], "H-12035@track":["BP-156"]}
    slots = {}
    for uid in ids:
        s = reg["sources"][uid]
        kind = reg["shared_kinds"].get(s["family"],s["family"].lower())
        position, rotation = level(s)
        label = SHARED[kind] if kind in SHARED else reg["parts"][kind]["title"]
        spec = dict(accepts=kind,label=label,pose_source=uid,
                    requires=[sid for key in requires[s["seat"]] for sid in groups[key]],
                    snap_position=vec(position), snap_rotation_degrees=angles(rotation),
                    collision_shapes=profiles.get(s["family"],[]))
        if uid == wedge:
            spec.update(support_required=True,source_supports=["crane_rigging"])
        slots[uid] = spec

    def fit(key):
        return dict(op="fit",slots=groups[key])

    def test(work):
        return dict(op="operate",machine="ring_catch",command=work,
                    completed_by=dict(machine="ring_catch", owner="@self", turned=work))

    done = dict(machine="service_crane", task=task, phase="released")
    def ride(command):
        return dict(op="operate", machine="service_crane",command="ride_"+command,task=task,completed_by=done)

    first = ("Hang the screw ring on stand G. Fit the catch, pull the knob and press in the dowel."
             if unit==1 else "Hang the screw ring on stand H. Swap for a tested catch or fit and test the catch and dowel.")
    catch = [fit(key) for key in ["BP-152","BP-153","BP-154","H-06016@catch","BP-155"]]
    catch += [test("pull"),fit("D-10030")]
    trip = [test("level"),ride("call"),ride("pickup"),ride("engage"),ride("carry"),
            dict(op="seat",slot=wedge,task=task,via=dict(machine="service_crane",command="ride_seat"),
                 requires_state=dict(machine="service_crane",task=task,phase="arrived"),completed_by=done),
            ride("release"),fit("H-12035@track")]
    diagram = dict(up=[0,1,0],context_padding=.04)
    outward = [.80,.12,-.58]
    offsets = {sid:vec(d*k for d in outward) for k,sid in zip((.065,.115,.165,.215,.215,.270),ids[1:7])}
    manual = [
        dict(title="Screw ring",goal=first,slots=ids[1:8],view="components",objectives=catch,
             diagram_views=[dict(title="Screw ring",sources=ids[:8],context=[],direction=[1,.6,.3],offsets=offsets,**diagram)]),
        dict(title="Wedge ring",goal="Seat the wedge ring on the dowel. Lift the crane clear and drive the four screws.",
             slots=ids[8:],view="components",objectives=trip,machine_scope=dict(service_crane=dict(task=task)),
             completed_by=dict(all=[dict(owner=name,slot=wedge),done,test("level")["completed_by"]]),
             diagram_views=[dict(title="Wedge ring",sources=ids[8:],context=ids[:8],direction=[.30,1,.4],
                                 offsets={sid:[0,.12,0] for sid in ids[9:]},**diagram)])]
    build = dict(id=name,definition=name,label="Chamber rings",base=root,home=[0,0,0],home_rotation_degrees=[0,0,0],
                 home_shelf=True,home_forward=.19*(2-unit))
    if unit == 2:
        build["behind"] = "booster_ring_1"
        build["draw_forward"] = True
    assembly = dict(title=build["label"],carry_class="two_hand",interaction="components",
                    root_slot=root,frame_source=root,work_locations=["station"],only_station="prep"+str(8+unit),
                    milestones=dict(pilot=ids[:8],ready=ids),slots=slots,manual=manual,
                    station_hold=dict(rotation_degrees=[90,0,0],position=[0,0,0]),handling=dict(distance=1.1),
                    ring_catch=dict(groups=groups,task=task))
    return build,assembly


def generate():
    import chamber_crane
    reg = json.loads((OUT/"rest/booster-rest.json").read_text())
    files, models, profiles, sources, parts, assemblies = {},{},{},{},{},{}
    items, builds, steps = [],[],[]
    keep = defaultdict(dict)
    for unit in (1,2):
        pages = [p for p in reg["order"] if p["sub"]=="chamber" and p["unit"]==unit and p["page"] in ("c1","c2")]
        for page in pages:
            for uid in page["slots"]:
                s = sources[uid] = reg["sources"][uid]
                keep[s["model"]][s["node"]] = s["node"]
                family = s["family"]
                kind = reg["shared_kinds"].get(family,family.lower())
                if kind not in SHARED:
                    parts[kind] = reg["parts"][kind]
                if family in ("BP-151","BP-156") and family not in profiles:
                    profiles[family] = sectors(reg,s)
                location = "support:wedge_stand_"+str(unit) if family=="BP-156" else "bin"
                items.append(dict(instance_id=uid,source_id=uid,part_id=family,kind=kind,location=location))
        build,assembly = ring(reg,unit,pages,profiles)
        builds.append(build)
        assemblies[build["id"]] = assembly
        steps.extend([[build["id"],i] for i in range(2)])
    for key,wanted in keep.items():
        path = ROOT / reg["models"][key]
        game_path = path
        if key not in ("chest_hardware","engine_hardware"):
            game_path = OUT / (("chamber_fasteners" if key=="boosters" else key)+".glb")
            files[game_path] = refinish(subset(path,wanted,stand=True),BRIGHT)
        models[key] = "res://"+game_path.relative_to(HERE.parent).as_posix()
    doc = dict(version=1,about="Generated by tools/author_chamber.py",parts=parts,models=models,sources=sources,
               items=items,supports={},assemblies=assemblies,builds=builds)
    # Loose crane loads use the part profile before the receiving slot takes over.
    parts["bp-156"]["collision_shapes"] = profiles["BP-156"]
    chamber_crane.register(doc)
    files[OUT/"chamber.json"] = text(doc).encode()
    path = ASSETS/"manual-chapters.json"
    lines = path.read_text().splitlines()
    prefix = '    {"id": "booster_rings"'
    for i,line in enumerate(lines):
        if line.startswith(prefix):
            del lines[i:i+2]
            break
    i = next(i for i,l in enumerate(lines) if l.startswith('    {"id": "backpack"'))
    lines[i] = lines[i].replace('["booster_pumps"]','["booster_rings"]')
    lines[i:i] = [prefix+', "title": "'+TITLE+'", "after": ["booster_pumps"],','     "steps": '+json.dumps(steps)+'},']
    files[path] = ("\n".join(lines)+"\n").encode()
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
    print("CHAMBER 2 × 13 ring pieces, 4 pages", "OK" if args.check else "written")
