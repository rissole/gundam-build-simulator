"""Head A on the stand. Run python3 game/workshop/tools/author_head_parts.py.

Read the design and finished exports again after a modelling delivery. Use
--check for byte currency, --complete to additionally require every model.
Rebuild changed fastener drawings first with
blender -b --factory-startup -P models/hardware/src/hardware.py -- head

Metres, Godot axes, origin on the stand seat. Add robot_y to Y to mount.
Only real meshes enter sources. An unmodelled slot has its design box in
missing instead. Stand pages and the parked crest fitting are outside order.
"""
import argparse
import csv
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.dont_write_bytecode = True
GAME = Path(__file__).resolve().parents[1]
ROOT = GAME.parents[1]
OUT = GAME / "assets/head"
REST = OUT / "rest"
MODELS = ROOT / "models/head"
DATUM = 15.40
STOCK = {("camera", page) for page in "foot table worm saddle lens leaves iris irismotor barrel sensor rods focus housing lamps signal cap".split()}
STOCK.update(("range", page) for page in "foot hinge catch mast sender receiver aim prism house window join".split())
with (ROOT/"design/head/parts/build.csv").open() as stream:
    for row in csv.DictReader(stream):
        if int(row["step"]) <= 22 or 39 <= int(row["step"]) <= 58 or 70 <= int(row["step"]) <= 98:
            STOCK.add((row["file"], row["page"]))
from author_core_parts import godot, text, to_quaternion
from glb_io import read, refinish, subset
from part_numbers import PART_NUMBERS
from parts_models import CARRY, Mesh, POCKET_KG, box_miss, flat, publish

sys.path.insert(0, str(MODELS / "src"))
import design as D
args = sys.argv[:]
import build
sys.argv[:] = args  # the design's command consumes its own switches
kit = D.kit
MODULES = build.load()
MODULES["stand"] = D.stand
# HM6's modelling list omits the finder. Its counter springs are handed too.
with open(Path(D.DESIGN)/"range.csv") as stream:
    FINDER_PAIRS = {r["part_no"][:-2] for r in csv.DictReader(stream) if r["part_no"].endswith("-R")}


def drawing(q):
    number = kit.short(q.key)
    if number in FINDER_PAIRS:
        number += "-R" if D.models.det(q.rot) > 0 else "-L"
    return number



# Same drawing number, different interface. Keep the drawing number on the slot.
LOCAL = {"H-10020": "hd-flange-m10", "OR-150": "hd-seal-150"}
NAMES = {
    "HD-507": "Winged collar half", "HD-512": "Short taper pin", "HD-513": "Long taper pin",
    "HD-552": "Sliding heel", "HD-572": "Double front arm", "HD-574": "Double rear arm",
    "HD-589": "Long brow arm", "HD-590": "Short brow arm", "HD-591": "Middle brow arm",
    "HD-602": "Main cable", "HD-626": "14-tooth gear", "HD-643": "32-tooth gear",
    "HD-644": "20-tooth gear", "HD-688": "Prism gear", "HD-699": "Finder cap",
    "HD-701": "Bridge plate", "HD-756": "Connector board", "HD-786": "Fan core",
    "H-10020F": "M10 flanged bolt", "H-10020": "M10 flanged bolt", "R-5012": "Flat rivet", "P-3016": "Spring pin",
    "B-008": "Steel ball", "G-10008": "M10 set screw",
}


def shared():
    kinds = {"W-24": "washer", "H-12050": "h-12050"}
    for name in ("chest/chest-parts", "leg-engine/engine-parts", "boosters/band",
                 "boosters/pump", "boosters/chamber", "chest/rest/chest-rest", "boosters/rest/booster-rest"):
        doc = json.loads((GAME / f"assets/{name}.json").read_text())
        for key, row in doc["parts"].items():
            if row["family"] not in LOCAL and row["family"] not in ("N-16", "N-20"):
                kinds.setdefault(row["family"], key)
    return kinds


def title(number, p):
    base = D.both(number)
    if base in NAMES:
        return NAMES[base]
    if re.fullmatch("[HCL]-[0-9]+", base):
        label = {"H": "screw", "L": "low screw", "C": "socket screw"}[base[0]]
        return f"M{int(base[2:4])}×{int(base[4:])} {label}"
    if base.startswith("D-"):
        return f"{int(base[2:4])}×{int(base[4:])} pin"
    return p.name


def local(v):
    x, y, z = v
    return flat([x, y-DATUM, z])


def models():
    files, meshes = {}, defaultdict(list)
    # Joined exports own their drawings. The separate hardware set still
    # supplies drawings absent from the joined set.
    for path in [*sorted((MODELS / "output").glob("*.glb")), ROOT / "models/hardware/output/head.glb"]:
        name = "head_hardware" if path.stem == "head" else path.stem
        files[name] = path
        data, blob = read(path)
        for node in data["nodes"]:
            if "mesh" in node and not node["name"].endswith("__home"):
                mesh = Mesh(name, data, blob, node)
                if name == "head_hardware" and mesh.number not in {"L-08050","L-10030","L-08070","HD-208","L-12100"}:
                    continue
                meshes["HD-693" if mesh.number in D.CABLE_ROUTES.values() else mesh.number].append(mesh)
    return files, meshes


def match(meshes):
    """Match each drawing once before duplicating the camera. Use seat proximity
    because export copy order and the order on a page can differ."""
    seats, errors = {}, Counter()
    for m in MODULES.values():
        for p in m.SUB.pieces:
            for q in p.placed:
                number = drawing(q)
                options = meshes.get(number)
                if not options:
                    continue
                bounds = q
                # The lamp branch is appended after the iris cable was placed.
                if number == "HD-645":
                    bounds = kit.Placed(p, q.off, q.rot, q.key)
                if number == "HD-734":
                    # Placed measures the uncut cone. The split plane removes
                    # one side, including the clearance between the halves.
                    import copy
                    bounds = copy.copy(q)
                    cut = p.cut[0]
                    points = [q.put(v) for f in cut.faces for v in (f[1] if f[0] == "soft" else f)]
                    low, high = list(q.lo), list(q.hi)
                    for i in range(3):
                        start, end = min(v[i] for v in points), max(v[i] for v in points)
                        if low[i] < start < high[i]:high[i] = start
                        if low[i] < end < high[i]:low[i] = end
                    bounds.lo, bounds.hi = low, high
                def miss(mesh):
                    return box_miss(mesh, mesh.A, mesh.at, bounds)
                mesh = min(options, key=miss)
                errors[number] = max(errors[number], round(1000*miss(mesh), 2))
                seats[id(q)] = mesh
                options.remove(mesh)
    extra = [m.node for group in meshes.values() for m in group]
    if extra:
        raise ValueError(("Unmatched model nodes", extra))
    return seats, errors


def kind(number, p, mesh):
    name = title(number, p)
    if mesh:
        size = [b-a for a, b in zip(mesh.low, mesh.high)]
        center = [(a+b)/2 for a, b in zip(mesh.low, mesh.high)]
        density = next((d for k, d in kit.DENSITY if k in p.made), 7800)
        kg = mesh.solid()[0] * density
    else:
        size, center = list(p.size), [0, 0, 0]
        kg = kit.weight(p)
    carry = "hand" if p.carry == "pocket" and kg > POCKET_KG else p.carry
    if carry == "crane" and p.tool == "floor hoist":
        carry = "hoist"
    number = PART_NUMBERS.get(number, number)  # the flanged bolt's model and pieces keep the working name
    return dict(family=number, variant="head", title=f"{number} · {name}", short_title=name,
                finish=D.finish(p)[0], carry_class=CARRY[carry], carry=carry, kg=float("%.3g" % kg),
                collision_shapes=[dict(type="box", position=flat(center), size=flat(size))])


def joints():
    def joint(point, axis, limits, unit="degrees"):
        return dict(pivot=local(godot(point)), axis=godot(axis), limits=limits, unit=unit, sources=[])
    up = (0, 0, 1)
    cam, finder = D.camera, MODULES["range"]
    return {
        "faceplate": joint((*D.face.HINGE, DATUM), up, [-D.face.OPEN, 0]),
        "mask": joint((*D.face.HINGE, DATUM), up, [-D.face.OPEN, 0]),
        "roof": joint((0, 0, DATUM), up, [0, next(p.way[0][2] for p in D.bowl.pieces if p.pn == "HD-206")], "m"),
        "finder": joint(*finder.HINGE, [0, finder.SWING(0)]),
        **{f"camera_{i}": joint((x, cam.AY, DATUM), up, [-cam.TURN_END, cam.TURN_END])
           for i, x in enumerate((cam.AX, -cam.AX), 1)},
    }


def moving(sub, p, unit):
    if sub == "face":
        return "faceplate" if p.pn in D.face.FACE_SET else "mask"
    if sub == "camera" and p.pn not in D.camera.NOTURN:
        return f"camera_{unit}"
    if sub == "range" and p.pn in MODULES["range"].SWINGS:
        return "finder"
    if sub == "bowl" and p.page == "roof" and p.pn.startswith("HD-"):
        return "roof"


def pages():
    rows, bad, _ = build.order()
    if bad:
        raise ValueError(bad)
    with open(Path(D.DESIGN)/"build.csv") as stream:
        for row, (sub, g, on) in zip(csv.DictReader(stream), rows, strict=True):
            assert (sub, g.id, g.title) == (row["file"], row["page"], row["title"])
            numbers = [n for token in row["parts"].split() for n, count in [token.split("x")] for _ in range(int(count))]
            yield "order", sub, g, on, numbers
    for sub, m in MODULES.items():
        for g in m.SUB.pages:
            if sub == "stand" or (sub, g.id) in build.PARKED:
                yield "stand" if sub == "stand" else "parked", sub, g, m.SUB.on(g), None


def author():
    files, meshes = models()
    seats, errors = match(meshes)
    existing, count, made, motions = shared(), Counter(), {}, joints()
    def packet():
        return dict(version=1, about="Generated by author_head_parts.py", robot_y=DATUM,
                    models={}, shared_kinds={}, parts={}, sources={}, missing={}, ways={}, order=[], fits=[])
    stock, rest = packet(), packet()
    rest.update(gear={}, stand=[], parked=[], motions=motions)
    stock.update(stand=[], drawer_cards=True, items=[], floor=[], motions={key: motions[key] for key in ("camera_1", "camera_2", "finder")})
    # The chest and boosters reserve these numbers but have no live drawer yet.
    for number in ("L-06020", "L-06016", "L-06012",
                   "R-16", "H-10100", "C-12030", "W-08", "L-08020", "H-06012", "L-08040"):
        existing.pop(number, None)
    nodes = defaultdict(set)
    for section, sub, g, on, numbers in pages():
        doc = stock if sub == 'stand' or (sub, g.id) in STOCK else rest
        unit = 2 if g.id.startswith("again") else 1
        dx = -2*D.camera.AX if unit == 2 else 0
        slots = []
        for p in on:
            for q in p.placed:
                number = drawing(q)
                key = existing.get(number, LOCAL.get(number, number.lower()))
                prefix = f"{number}__HD_{sub}_{unit}_"
                count[prefix] += 1
                uid = prefix + f"{count[prefix]:03}"
                slots.append(uid)
                mesh = seats.get(id(q))
                if number not in made:
                    made[number] = kind(number, p, mesh)
                if number in existing or number in LOCAL:
                    doc["shared_kinds"][number] = key
                if number not in existing:
                    (rest if sub == 'stand' else doc)["parts"][key] = made[number]
                rec = dict(family=number, sub=sub, kg=made[number]["kg"], carry=made[number]["carry"])
                if number == "HD-693" and mesh:
                    # Three installed routes cut from one reel, each with its own envelope.
                    route = kind(number, p, mesh)
                    route["collision_shapes"][0]["size"] = flat([q.hi[i]-q.lo[i] for i in (0, 2, 1)])
                    rec.update(collision_shapes=route["collision_shapes"], kg=route["kg"])
                if mesh:
                    rec.update(model=mesh.model, node=mesh.node,
                               position=local([mesh.at[0]+dx, *mesh.at[1:]]), quaternion=to_quaternion(mesh.A))
                    doc["sources"][uid] = rec
                    nodes[id(doc), mesh.model].add(mesh.node)
                else:
                    rec.update(low=local([q.lo[0]+dx, q.lo[2], -q.hi[1]]),
                               high=local([q.hi[0]+dx, q.hi[2], -q.lo[1]]))
                    doc["missing"][uid] = rec
                if doc is stock and sub != 'stand':
                    item = dict(instance_id=uid, source_id=uid, part_id=PART_NUMBERS.get(number, number), kind=key)
                    if number in ("HD-501", "HD-502", "HD-747"):
                        item["location"] = "support:head_" + number[-3:]
                    if number in ("HD-578-R", "HD-578-L") or (
                            sub in ("guards", "bowl") and rec["carry"] in ("hoist", "two-hand")):
                        item["location"] = "support:head_" + number[3:].lower().replace("-", "_")
                    # Flat parts wider than the aisle drawers use the indexed bench supply.
                    if sub == "bridge" and number in ("HD-701", "HD-702", "HD-703", "HD-705", "HD-723"):
                        item["location"] = "support:head_" + number[3:] + "_" + uid[-3:]
                    stock["items"].append(item)
                way = [flat(godot(q.turn(w))) for w in p.way[:-1]]
                if way:
                    doc["ways"][uid] = way
                joint = moving(sub, p, unit)
                if joint:
                    motions[joint]["sources"].append(uid)
        if numbers is not None:
            # The kit interleaves the two sides of a row of shoes. The build
            # table finishes the right row before starting the left.
            groups = defaultdict(list)
            for uid in slots:
                groups[uid.split("__")[0]].append(uid)
            assert Counter(numbers) == Counter({k: len(v) for k, v in groups.items()}), g.id
            slots = [groups[n].pop(0) for n in numbers]
        waits = []
        if sub in MODULES and g.id in [page.id for page in MODULES[sub].SUB.pages]:
            group = MODULES[sub].SUB
            waits = group.waits([page.id for page in group.pages].index(g.id))
        elif unit == 2 and g.id != "again1":
            waits = [f"again{int(g.id[-1])-1}"]
        page = dict(sub=sub, page=g.id, title=g.title, control=g.control, where=g.where, waits=waits, slots=slots)
        if sub == "camera":
            page["unit"] = [unit]
        doc[section].append(page)
    # Try the actual lid stud, leaving its stock item on the bowl page.
    stud = "HD-208__HD_bowl_1_001"
    if ("top", "beams") in STOCK and stud in rest["sources"]:
        pin = stock["sources"][stud] = rest["sources"].pop(stud)
        nodes[id(rest), pin["model"]].remove(pin["node"])
        nodes[id(stock), pin["model"]].add(pin["node"])
    # Page 43 uses the left faceplate pin before the faceplate is built.
    # Export that exact mesh once. Its inventory slot still belongs to hangf.
    loan = "HD-303__HD_face_1_002"
    if ("latch", "pawl") in STOCK and loan in rest["sources"]:
        pin = stock["sources"][loan] = rest["sources"].pop(loan)
        nodes[id(rest), pin["model"]].remove(pin["node"])
        nodes[id(stock), pin["model"]].add(pin["node"])
    if STOCK != {(g["sub"], g["page"]) for g in stock["order"]}:
        raise ValueError("STOCK must name build pages")
    if stock["missing"]:
        raise ValueError(("No model for stock", list(stock["missing"])))
    # Open shelves must not load the camera or finder drawer hardware.
    for model, path in list(files.items()):
        records = [r for r in stock["sources"].values() if r["model"] == model]
        drawer = [r for r in records if r["sub"] in ("camera", "range")]
        if drawer and len(drawer) < len(records):
            key = model + "_optics"
            files[key] = path
            for r in drawer:
                r["model"] = key
                nodes[id(stock), key].add(r["node"])
            nodes[id(stock), model] = {r["node"] for r in records if r["model"] == model}
    out = {}
    for doc, folder in ((stock, OUT), (rest, REST)):
        for model, path in files.items():
            keep = nodes[id(doc), model]
            if keep:
                dest = folder / (model.removeprefix("head_") + ".glb")
                out[dest] = subset(path, {n: n for n in keep}, stand=True)
                # The workshop has one emissive amber finish. Keep the source
                # model's bright centre on the same lit shader as the ring.
                if model == "head_face":
                    out[dest] = refinish(out[dest], {f"HD-306-{side}": {"K.CoreHot": "K.CoreGlow"} for side in "RL"})
                doc["models"][model] = "res://" + dest.relative_to(GAME).as_posix()
        doc["fits"] = sorted({tuple(sorted(map(kit.short, fit[:2]))) for m in MODULES.values() for fit in m.SUB.fits})
    if STOCK:
        out[OUT/"head-parts.json"] = text(stock).encode()
        for key in stock["parts"]:
            rest["parts"].pop(key, None)
    out[REST/"head-rest.json"] = text(rest).encode()
    return out, rest, errors


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--complete", action="store_true")
    options = parser.parse_args()
    files, rest, errors = author()
    if not STOCK and (OUT/"head-parts.json").exists():
        if options.check:
            raise SystemExit("Stale head stock")
        (OUT/"head-parts.json").unlink()
    wrong = {n: mm for n, mm in errors.items() if mm > 13}
    publish(files, (OUT, REST), options.check, Path(__file__).name)
    if wrong:
        raise ValueError(("Mesh outside design box tolerance (mm)", wrong))
    print("Largest box differences (mm)", errors.most_common(12))
    missing = sorted({r["family"] for r in rest["missing"].values()})
    print(len(rest["sources"]), "modelled,", len(rest["missing"]), "missing pieces in", len(missing), "numbers")
    if missing:
        print("INCOMPLETE", *missing)
        if options.complete:
            raise SystemExit(1)
    else:
        print("Complete")
