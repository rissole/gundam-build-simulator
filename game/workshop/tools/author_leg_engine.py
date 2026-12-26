"""The calf engine's parts data: assets/leg-engine/engine-parts.json, and the game's copies of its models.

    python3 game/workshop/tools/author_leg_engine.py [--check]

Every piece of the two engines in one calf gets its own item. Inputs: the design's own pieces and
pages (design/legs/engine: kit.py, engine.py, bell pages before e10 as in engine.csv), and the models:
models/leg-engine/output, the clamp halves, collar bands and retaining ring from models/leg-3d03/output,
the hardware from models/hardware/output/leg-engine.glb. Seals, spring rings and the bearing have no
model and are turned here from the design's own sizes.

Metres in the engine's own frame, Godot axes: design (s, t, w) is (s, w, -t), so the bell opens to +Y.

- `models`, `sources`, `parts`, `items`, `ways`, `fits`: as in chest-parts.json (author_chest_parts.py).
- Copies are __EA001... for the first engine and __EB001... for the second: the same digits are the
  same seat, so `order` lists the first engine's only.
- `solids`: number -> what stops looks and parts once the piece is on the engine, in its model's frame
  (SolidHandling.authored_shapes): rings are hollow, and bolt holes aren't there. In the hand it is the box in `parts`.
- `throttle`: the pieces the crank turns, swings and slides, and how.
- `shared_kinds`: numbers whose kind the game had already. Those the chest brought draw its own model.

`dress` gives the game's copies the finishes a bench needs: the works bright, the faces they work on
between, the castings a step lighter.
"""
import argparse
import json
import math
import re
import struct
import sys
import tempfile
from collections import Counter, defaultdict
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
MODELS = ROOT / "models"
sys.path[:0] = [str(HERE), str(ROOT / "design/legs/engine")]
import author_chest_hardware as turned  # noqa: E402
from author_core_parts import IDENTITY, about, act, from_quaternion, godot, mul, neat, text, to_quaternion, upright  # noqa: E402
from glb_io import encode, read  # noqa: E402
from standard_hardware import audit_standard_hardware  # noqa: E402
import kit  # noqa: E402


def _rod(o, d, n, r, r0=0, r2=None, m=20, plain=kit.rod):
    """The kit's round bar with its sizes left on it, as author_chest_hardware.py reads them."""
    out = plain(o, d, n, r, r0, r2, m); long = math.hypot(*d)
    out.rod, out.bore, out.far = (o, tuple(c / long for c in d), n, r), r0, r if r2 is None else r2
    return out


kit.rod = _rod                                       # before the engine, which takes it by name
import engine  # noqa: E402

OUT = HERE.parent / "assets" / "leg-engine"
PATH = OUT / "engine-parts.json"
ENGINES = "AB"                                       # the two in one calf
# Numbers whose kind the game has already: the leg's own three, and the chest's four.
SHARED = {n: n.lower() for n in ("W-12", "H-12030", "H-12040", "N-36", "H-06016", "H-08030", "H-10025")}
CHEST = {"W-12", "N-36", "H-06016", "H-08030", "H-10025"}          # drawn with the chest's own model
# "trolley": the chamber and the retaining ring go by hand like the finished engine, which the leg's step carries in both.
CARRY = {"pocket": "pocket", "hand": "hand", "two-hand": "two_hand", "trolley": "two_hand", "crane": "equipment"}
POCKET = {"H-24050", "LG-638"}                       # by hand in the design; eight and six on a page, and lighter than the M24 screws the game pockets
OLD = {"thruster-unit": ("LG-453", "LG-455-A", "LG-455-B"), "engine-rings": ("LG-441",)}      # models/leg-3d03, the first copy
HARDWARE = re.compile(r"(H|W|N|D|R|B|OR)-\d")
TURNED = re.compile(r"(R|B|OR)-\d")

# What the crank moves, and what carries it: bright all over. Bolts, bands, belt and hoop keep K.Steel.
WORKS = ("LG-607", "LG-608", "LG-610", "LG-611", "LG-612", "LG-614", "LG-619", "B-20042")
BRIGHT = {"K.Steel": "K.Machined", "K.Chrome": "K.Machined"}
CAST = {"K.Frame": "K.Cast", "K.Steel": "K.Milled"}                         # a casting, and the faces cut on it: the works stand out on them
CASTINGS = ("cast titanium", "machined aluminium")


def flat(v): return [neat(c, 6) for c in v]


def subset(path, keep):
    """A GLB with only the nodes `keep` names (node -> instance id), at the origin, and only their data."""
    data, blob = read(path); out = dict(asset=data["asset"], scene=0, scenes=[dict(nodes=[])], nodes=[], meshes=[], materials=[], accessors=[], bufferViews=[], buffers=[{}]); raw = bytearray(); paints = {}

    def accessor(index):
        a = dict(data["accessors"][index]); view = dict(data["bufferViews"][a["bufferView"]]); start = view.get("byteOffset", 0)
        raw.extend(b"\0" * (-len(raw) % 4)); view["byteOffset"] = len(raw); raw.extend(blob[start:start + view["byteLength"]])
        out["bufferViews"].append(view); a["bufferView"] = len(out["bufferViews"]) - 1; out["accessors"].append(a); return len(out["accessors"]) - 1

    for node in data["nodes"]:
        if node["name"] not in keep: continue
        mesh = data["meshes"][node["mesh"]]; faces = []
        for p in mesh["primitives"]:
            if p["material"] not in paints:
                paint = {k: v for k, v in data["materials"][p["material"]].items() if k != "pbrMetallicRoughness"}
                plain = data["materials"][p["material"]].get("pbrMetallicRoughness", {}); assert not any("Texture" in k for k in plain), path
                paints[p["material"]] = len(out["materials"]); out["materials"].append(dict(paint, pbrMetallicRoughness=plain))
            faces.append(dict(p, attributes={k: accessor(v) for k, v in p["attributes"].items()}, indices=accessor(p["indices"]), material=paints[p["material"]]))
        out["meshes"].append(dict(name=mesh["name"], primitives=faces)); out["scenes"][0]["nodes"].append(len(out["nodes"]))
        out["nodes"].append(dict(name=keep[node["name"]], mesh=len(out["meshes"]) - 1, extras=dict(node["extras"], instance_id=keep[node["name"]])))
    assert len(out["nodes"]) == len(keep), (path, keep)
    out["buffers"][0]["byteLength"] = len(raw) + -len(raw) % 4
    return encode(out, bytes(raw))


def dress(raw, made):
    """The GLB with its finishes changed as BRIGHT and CAST say; `made` is number -> what the design makes it of."""
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "model.glb"; path.write_bytes(raw); data, blob = read(path)
    names = [m["name"] for m in data["materials"]]; changed = False
    for node in data["nodes"]:
        if "mesh" not in node: continue
        number = node["extras"]["part_id"]; new = BRIGHT if number in WORKS else CAST if made.get(number) in CASTINGS else {}
        for p in data["meshes"][node["mesh"]]["primitives"]:
            if not (want := new.get(names[p["material"]])): continue
            if want not in names: data["materials"].append(dict(data["materials"][p["material"]], name=want)); names.append(want)
            p["material"] = names.index(want); changed = True
    if not changed: return raw
    used = sorted({p["material"] for m in data["meshes"] for p in m["primitives"]}); data["materials"] = [data["materials"][i] for i in used]
    for m in data["meshes"]:
        for p in m["primitives"]: p["material"] = used.index(p["material"])
    return encode(data, blob)


def shape(data, blob, mesh):
    """(points, cubic metres) of a mesh."""
    def values(index, form, many):
        a = data["accessors"][index]; view = data["bufferViews"][a["bufferView"]]; step = view.get("byteStride", many * struct.calcsize(form)); start = view.get("byteOffset", 0) + a.get("byteOffset", 0)
        return [struct.unpack_from(f"<{many}{form}", blob, start + i * step) for i in range(a["count"])]
    points, total = set(), 0
    for p in data["meshes"][mesh]["primitives"]:
        at = values(p["attributes"]["POSITION"], "f", 3); i = [v[0] for v in values(p["indices"], {5121: "B", 5123: "H", 5125: "I"}[data["accessors"][p["indices"]]["componentType"]], 1)]; points.update(at)
        for a, b, c in zip(i[::3], i[1::3], i[2::3]):
            a, b, c = at[a], at[b], at[c]
            total += a[0] * (b[1] * c[2] - b[2] * c[1]) + a[1] * (b[2] * c[0] - b[0] * c[2]) + a[2] * (b[0] * c[1] - b[1] * c[0])
    return sorted(points), abs(total) / 6


def bearing(outer, bore, thick):
    """A sealed ball bearing: two rings with the shield let in between them, on both faces."""
    h, edge, deep, a, b = thick / 2, .0006, .0009, bore + (outer - bore) * .27, outer - (outer - bore) * .27
    half = [(bore, h - edge, 0), (bore + edge, h, 0), (a, h, 0), (a, h - deep, 0), (b, h - deep, 0), (b, h, 0), (outer - edge, h, 0), (outer, h - edge, 0)]
    return half + [(r, -y, s) for r, y, s in reversed(half)] + half[:1]


def profile(number, piece):
    outer, bore, thick = piece.add[0].rod[3], piece.add[0].bore, piece.add[0].rod[2]
    assert len(piece.add) == 1 and bore, number
    if number.startswith("OR-"): return turned.seal(outer, bore, thick), "K.Rubber", 72 if outer > .1 else 32
    if number.startswith("B-"): return bearing(outer, bore, thick), "K.Steel", 48
    return turned.ring(outer, bore, thick, edge=.0002), "K.Steel", 48


def spread(node, A, at, q):
    """How far the model's own box is from the design's piece, metres. The design's box knows nothing of what is cut away."""
    points = [[a + b for a, b in zip(act(A, p), at)] for p in node["points"]]
    return max(abs(f(p[i] for p in points) - side) for f, box in ((min, (q.lo[0], q.lo[2], -q.hi[1])), (max, (q.hi[0], q.hi[2], -q.lo[1]))) for i, side in enumerate(box))


def proud(node, A, at, q, many=400):
    """How far the model reaches out of the design's solid, metres, by its own corners."""
    step = max(1, len(node["points"]) // many)
    return max(-q.depth((p[0], -p[2], p[1])) for p in ([a + b for a, b in zip(act(A, v), at)] for v in node["points"][::step]))


def turn(q):
    """The design's rotation of a copy in Godot axes."""
    return [list(r) for r in zip(*(godot(q.turn(v)) for v in ((1, 0, 0), (0, 0, 1), (0, -1, 0))))]


SIDES = 16                                           # of a ring, as scripts/solid_handling.gd _ring() cuts it
SMOOTH = .003                                        # metres a merged slice may stray from the design's profile


def merged(slices):
    """The slices of a turned piece run together while one straight side follows them all, outside and in."""
    out = []
    for o, d, *cut in slices:
        a = sum((x - y) * z for x, y, z in zip(o, out[-1][0][0], d)) if out else 0
        if out and out[-1][0][1] == d and abs(cut[0] + a - out[-1][-1][3]) < .0002 and math.dist(o, [x + a * y for x, y in zip(out[-1][0][0], d)]) < .0002:
            run = out[-1] + [[out[-1][0][0], d, cut[0] + a, cut[1] + a, *cut[2:]]]; first, last = run[0], run[-1]
            def off(at, value, near, far): return abs(near + (far - near) * (at - first[2]) / (last[3] - first[2]) - value)  # noqa: B023
            if bool(first[6]) == bool(last[6]) and all(max(off(c[2], c[4], first[4], last[5]), off(c[3], c[5], first[4], last[5]), off(c[2], c[6], first[6], last[7]), off(c[3], c[7], first[6], last[7])) < SMOOTH for c in run):
                out[-1] = run; continue
        out.append([[o, d, *cut]])
    return [[*run[0][:3], run[-1][3], run[0][4], run[-1][5], run[0][6], run[-1][7]] for run in out]


def arc(ring, inside, A, at):
    """The sides of a ring that the piece really fills, for half shells: {} for all of them, else first side and how many."""
    x, y = (math.radians(v) for v in ring.get("rotation_degrees", [0, 0, 0])[:2]); half = ring["height"] / 2; full = []
    for side in range(SIDES):
        hit = False
        for u, v, w in ((u, v, w) for u in (.2, .5, .8) for v in (-.6, 0, .6) for w in (.25, .5, .75)):
            k = (v + 1) / 2; out, bore = ring["radius"] + (ring["far"] - ring["radius"]) * k, ring["bore"] + (ring.get("bore_far", ring["bore"]) - ring["bore"]) * k
            r = bore + (out - bore) * w; t = math.tau * (side + u) / SIDES; p = (math.cos(t) * r, v * half, math.sin(t) * r)
            p = (p[0], p[1] * math.cos(x) - p[2] * math.sin(x), p[1] * math.sin(x) + p[2] * math.cos(x)); p = (p[0] * math.cos(y) + p[2] * math.sin(y), p[1], -p[0] * math.sin(y) + p[2] * math.cos(y))
            if inside([a + b for a, b in zip(act(A, [a + b for a, b in zip(p, ring["position"])]), at)]): hit = True; break
        full.append(hit)
    if all(full) or not any(full): return {}
    first = next(i for i in range(SIDES) if full[i] and not full[i - 1]); count = next(n for n in range(1, SIDES) if not full[(first + n) % SIDES])
    return dict(arc=[first, count]) if count == sum(full) else {}


def solids(piece, q, A, at):
    """The piece's solids in its model's own frame, the round ones hollow where the design bores them out."""
    def local(p, way=False): return act([list(r) for r in zip(*A)], godot(q.turn(p)) if way else [a - b for a, b in zip(godot(q.put(p)), at)])

    out, slices = [], []
    for s in piece.add:
        if not hasattr(s, "rod"):
            points = sorted({tuple(neat(c, 4) for c in local(v)) for f in s.faces for v in (f[1] if f[0] == "soft" else f)}); sides = [sorted({p[i] for p in points}) for i in range(3)]
            if len(points) == 8 and all(len(v) == 2 for v in sides): out.append(dict(type="box", position=[neat((a + b) / 2) for a, b in sides], size=[neat(b - a) for a, b in sides]))
            else: out.append(dict(type="convex", points=[list(p) for p in points]))
            continue
        o, d, n, r = s.rod; far = s.far; bores = []
        for c in piece.cut:
            if not hasattr(c, "rod") or c.bore: continue        # a groove leaves the middle
            u, v, m, a = c.rod; gap = [y - x for x, y in zip(o, u)]; t = kit._dot(gap, d); same = kit._dot(v, d)
            if abs(same) > .9999 and math.dist(gap, [t * x for x in d]) < .0005: bores.append((t, a, t + same * m, c.far) if same > 0 else (t + same * m, c.far, t, a))
        stops = sorted({0, n} | {t for a, _, b, _ in bores for t in (a, b) if 0 < t < n})
        for a, b in zip(stops, stops[1:]):
            wide = lambda t: max([s.bore] + [x + (y - x) * (t - u) / (v - u) for u, x, v, y in bores if u <= (a + b) / 2 <= v]); near, end = (r + (far - r) * t / n for t in (a, b))  # noqa: B023,E731
            if b - a < .0004 or wide((a + b) / 2) > min(near, end) - .0004: continue
            hollow = wide((a + b) / 2) > max(.3 * max(near, end), .006)
            slices.append([o, d, a, b, near, end, wide(a) * hollow, wide(b) * hollow])
    for o, d, a, b, near, end, bore, wide in merged(slices):
        axis = local(d, True); turn_x, turn_y = math.degrees(math.acos(max(-1, min(1, axis[1])))), math.degrees(math.atan2(axis[0], axis[2])) if math.hypot(axis[0], axis[2]) > 1e-6 else 0
        shape = dict(type="ring", position=flat(local([x + y * (a + b) / 2 for x, y in zip(o, d)])), height=neat(b - a), radius=neat(near), far=neat(end), bore=neat(bore))
        if neat(wide) != neat(bore): shape["bore_far"] = neat(wide)
        if turn_x > .01: shape["rotation_degrees"] = [neat(turn_x, 2), neat(turn_y, 2), 0]
        if bore: shape.update(arc(shape, lambda p: q.depth((p[0], -p[2], p[1])) > 0, A, at))
        out.append(shape)
    return out


def throttle(seats):
    """What the crank moves and how (engine.py `pose`), in the engine's frame: it turns about `axis` through `shaft`, the
    connecting rod hangs between its own `pin` and the crank's, a `throw` off the shaft; `open` degrees from shut."""
    named = lambda pns: [uid for pn in pns for uid in seats[pn]]  # noqa: E731
    return dict(axis=godot((0, 1, 0)), shaft=flat(godot((0, 0, engine.SHAFT / 1000))), pin=[0, -.207, 0], throw=engine.THROW / 1000, open=engine.OPEN, crank=named(engine.CRANK), rod=named(engine.CON), slide=named(engine.SLIDE))


def pages():
    """The build's pages, the bell's before e10: (sub, page)."""
    out = [("engine", p) for p in engine.SUB.pages]; i = next(n for n, (_, p) in enumerate(out) if p.id == "e10")
    out[i:i] = [("bell", p) for p in engine.BELL.pages]
    return out


def author():
    subs = {"engine": engine.SUB, "bell": engine.BELL}; pieces = [p for s in subs.values() for p in s.pieces]; numbers = {kit.short(p.pn) for p in pieces}
    files, found = {}, defaultdict(list)               # what goes into the game; number -> its models
    for path in sorted((MODELS / "leg-engine/output").glob("*.glb")): files[path.stem.removeprefix("engine_")] = path.read_bytes()
    for name, own in OLD.items(): files[name] = subset(MODELS / f"leg-3d03/output/{name}.glb", {f"{n}__001": n for n in own})
    steel = sorted(n for n in numbers - CHEST if HARDWARE.match(n) and not TURNED.match(n))
    files["hardware"] = subset(MODELS / "hardware/output/leg-engine.glb", {n: n for n in steel})
    first = {}
    for p in pieces: first.setdefault(kit.short(p.pn), p)
    files["turned"] = turned.lathe.build(**dict(zip(("turn", "finish", "sides"), ({n: v[i] for n, v in spun.items()} for i in range(3)))) if (spun := {n: profile(n, first[n]) for n in sorted(numbers) if TURNED.match(n)}) else {}, taken={}, generator="author_leg_engine.py")
    files = {m: dress(raw, {n: p.made for n, p in first.items()}) for m, raw in files.items()}
    places = {m: OUT / f"{m}.glb" for m in files}; places["chest_hardware"] = HERE.parent / "assets/chest/hardware.glb"
    for model, path in places.items():
        with tempfile.TemporaryDirectory() as folder:
            if model in files: path = Path(folder) / "model.glb"; path.write_bytes(files[model])
            data, blob = read(path)
        for node in data["nodes"]:
            info = node["extras"]; number = info["part_id"]
            if number not in numbers or model == "chest_hardware" and number not in CHEST: continue
            assert "scale" not in node and not node.get("children"), node["name"]
            points, litres = shape(data, blob, node["mesh"])
            found[number].append(dict(model=model, node=info["instance_id"], finish=info.get("finish"), points=points, volume=litres, A=from_quaternion(node.get("rotation", [0, 0, 0, 1])), at=node.get("translation", [0, 0, 0]),
                                      low=[min(p[i] for p in points) for i in range(3)], high=[max(p[i] for p in points) for i in range(3)]))
    missing = numbers - set(found); assert not missing, missing

    def pose(number, piece, q):
        """The model, how it is turned and where it stands for one piece of the design."""
        if HARDWARE.match(number):
            node = found[number][0]; rods = [s.rod for s in piece.add]
            if number.startswith("H-"): at, axis = turned.pose("screw", piece)
            else: at, axis = turned.pose("ring", piece)
            if number.startswith(("W-", "D-", "N-")) and node["low"][1] == 0: at = [a - b * rods[0][2] / 2 for a, b in zip(at, axis)]      # the model stands on its end
            A = upright(godot(q.turn(axis)))
            return node, mul(A, about(1, 90)) if number == "N-36" else A, godot(q.put(at))      # the nut's corners as drawn
        if len(found[number]) == len(placed[number]):
            free = [n for n in found[number] if id(n) not in taken]
            node = min(free, key=lambda n: (round(spread(n, n["A"], n["at"], q), 4), proud(n, n["A"], n["at"], q))); taken.add(id(node)); return node, node["A"], node["at"]
        node = found[number][0]                     # one model for all: a half's other half is it turned round
        return min(((node, mul(T, turn(q)), [0, 0, 0]) for T in (IDENTITY, about(1, 180))), key=lambda t: proud(*t, q))

    placed, taken = defaultdict(list), set()
    for p in pieces: placed[kit.short(p.pn)] += p.placed
    kinds, sources, ways, order, count, miss, hard, seats = {}, {}, {}, [], Counter(), [], {}, defaultdict(list)
    for sub, page in pages():
        slots = []
        for piece in subs[sub].on(page):
            number = kit.short(piece.pn)
            for q in piece.placed:
                node, A, at = pose(number, piece, q); miss.append((round(1000 * max(proud(node, A, at, q), 0 if piece.cut else spread(node, A, at, q)), 1), number)); count[number] += 1
                uid = f"{number}__EA{count[number]:03}"; slots.append(uid); seats[piece.pn].append(uid)
                sources[uid] = dict(family=number, model=node["model"], node=node["node"], position=flat(at), quaternion=to_quaternion(A), sub=sub)
                if piece.way[:-1]: ways[uid] = [flat(godot(q.turn(w))) for w in piece.way[:-1]]
            if number not in hard and max(piece.size) > .03: hard[number] = solids(piece, q, A, at)
            if number in kinds or number in SHARED: continue
            size = [b - a for a, b in zip(node["low"], node["high"])]; dense = next((d for k, d in kit.DENSITY if k in piece.made), 7800)
            spec = steel_spec(number, piece)
            kinds[number] = dict(family=number, variant="leg-engine", title=f"{number} \u00b7 {named(piece)}", short_title=named(piece), finish=node["finish"] or ("black rubber" if number.startswith("OR-") else "machined steel"), carry_class="pocket" if number in POCKET else CARRY[piece.carry], carry=piece.carry,
                                 kg=float("%.2g" % (node["volume"] * dense)), collision_shapes=[dict(type="box", position=[neat((a + b) / 2) for a, b in zip(node["low"], node["high"])], size=[neat(v) for v in size])], **({"standard_hardware": spec} if spec else {}))
        order.append(dict(sub=sub, page=page.id, title=page.title, control=page.control, where=page.where, waits=subs[sub].waits(next(i for i, g in enumerate(subs[sub].pages) if g is page)), slots=slots))
    parts = {k.lower(): v for k, v in kinds.items()}; audit_standard_hardware(parts)
    every = {uid.replace("__EA", f"__E{e}"): dict(s) for e in ENGINES for uid, s in sources.items()}
    ways = {uid.replace("__EA", f"__E{e}"): w for e in ENGINES for uid, w in ways.items()}
    doc = dict(version=1, about="Generated by game/workshop/tools/author_leg_engine.py; do not edit.",
               models={m: "res://" + str(p.relative_to(HERE.parent)) for m, p in sorted(places.items())}, shared_kinds=SHARED, parts=parts,
               items=[dict(instance_id=u, source_id=u, part_id=s["family"], kind=SHARED.get(s["family"], s["family"].lower())) for u, s in every.items()],
               sources=every, ways=ways, solids=dict(sorted(hard.items())), throttle=throttle(seats), order=order, fits=sorted({tuple(sorted(kit.short(v) for v in f[:2])) for s in subs.values() for f in s.fits}))
    miss.sort(reverse=True); assert miss[0][0] <= 5, f"{miss[0][1]}'s model is {miss[0][0]} mm off the design"
    return doc, miss, {places[m]: raw for m, raw in files.items()}


def named(piece):
    """The part's name; hardware goes by the game's own form: M10 × 50 screw."""
    name = re.sub(r"(?<=\d)×(?=\d)", " × ", piece.name)
    if found := re.fullmatch(r"(?:Bolt|Screw) (M.+)", name): return found[1] + " screw"
    if found := re.fullmatch(r"Dowel (.+)", name): return f"Ø{found[1]} pin"
    if found := re.fullmatch(r"(Washer|Nut) (.+)", name): return f"{found[2]} {found[1].lower()}"
    return name


def steel_spec(number, piece):
    """The `standard_hardware` record of a bolt, washer, nut or dowel."""
    if not HARDWARE.match(number) or TURNED.match(number): return None
    return turned.spec(number, piece)[2]


def main():
    check = argparse.ArgumentParser(); check.add_argument("--check", action="store_true"); check = check.parse_args().check
    doc, miss, files = author(); files[PATH] = text(doc).encode(); OUT.mkdir(exist_ok=True)
    stale = [p.name for p, raw in files.items() if not p.exists() or p.read_bytes() != raw] + [p.name for p in OUT.glob("*.glb") if p not in files]
    if check:
        if stale: raise SystemExit("Stale, run author_leg_engine.py: " + ", ".join(stale))
    else:
        for p, raw in files.items(): p.write_bytes(raw)
    worst = {}
    for v, n in miss: worst.setdefault(n, v)
    print(f"{len(doc['items'])} pieces of {len({i['part_id'] for i in doc['items']})} numbers on {len(doc['order'])} pages; model against design, mm: " + ", ".join(f"{n} {v}" for n, v in list(worst.items())[:12]))


if __name__ == "__main__":
    main()
