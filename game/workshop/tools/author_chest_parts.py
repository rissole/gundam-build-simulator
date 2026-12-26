"""The chest's parts data, stage by stage: assets/chest/chest-parts.json, and the game's copies of its models.

    python3 game/workshop/tools/author_chest_parts.py [--check]

Every piece of the sub-assemblies in STAGE gets its own item, seat, way in and place in
the build order. Inputs: the design's own pieces and default order (design/torso/chest/parts:
kit.py, whole.py), and the models (models/chest/output), whose copies already stand in the
finished chest. A number without a model is listed under `waiting` and printed, and a plain
box or cylinder of its size stands in for it (standins.glb). The pages and sub-assembly definitions come with the manual's packet.

Metres in the robot's frame, Godot axes: design (X, Y, Z) is (X, Z, -Y).

- `models`: the GLBs, only those this stage uses; `sources`: a piece's model, node and finished pose.
- `parts`: kinds, with `kg` and the design's way to carry them (`carry`); `shared_kinds` the game had already.
- `items`: stock; `floor`: the numbers that stand on the open floor in the workshop's plan, with no place in the game yet. `ways`: a piece's way in, offsets from its seat, from where it starts to the last before the seat; straight between them. Nothing in the game reads them yet.
- `order`: the design's pages in its default order, each with its pieces in the order they go on.
  `unit` tells the four cockpit mounts apart. `fits`: numbers meant to overlap (press fits, seals).
- `waiting`: numbers still without a model.
"""
import argparse
import json
import math
import re
import struct
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
DESIGN = ROOT / "design" / "torso" / "chest" / "parts"
MODELS = ROOT / "models" / "chest" / "output"
sys.path[:0] = [str(HERE), str(DESIGN)]
import author_chest_hardware as hardware  # noqa: E402
from author_core_parts import IDENTITY, about, act, from_quaternion, godot, mul, neat, text, to_quaternion, upright  # noqa: E402
from glb_io import read  # noqa: E402
from standard_hardware import audit_standard_hardware  # noqa: E402
import kit  # noqa: E402
import whole  # noqa: E402

OUT = HERE.parent / "assets" / "chest"
PATH = OUT / "chest-parts.json"

# The stage: these sub-assemblies, in the default order up to this page.
STAGE = ("base", "mounts", "neck", "skeleton")
LAST = ("neck", "land")
# The four mounts, in the order they are built: (side, Y of its middle). The design draws the
# first; the left ones are the same thing turned round, its ring away from the track.
MOUNTS = [(1, -.30), (1, .70), (-1, -.30), (-1, .70)]
# Numbers whose kind the game has already, and the catalogue's own.
SHARED = {"W-12": "w-12", "W-24": "washer", "W-36": "lg-w36"}
CARRY = {"pocket": "pocket", "hand": "hand", "two-hand": "two_hand", "trolley": "equipment", "hoist": "equipment", "crane": "equipment"}
FINISH = {"rubber": ("black rubber", "K.Rubber")}      # hardware is bare steel but for the seals


STANDINS = {}                                          # number -> (size, round axis), as plain() meets them
SQUARE = {"CH-303", "CH-139", "CH-366", "CH-261", "OR-280"}        # whatever two of its sides say


def flat(v): return [neat(c, 6) for c in v]


def models():
    """{number: [node records in the file's order]} of every chest model, with its mesh's box."""
    found, files = defaultdict(list), {}
    for path in sorted(MODELS.glob("*.glb")):
        data, blob = read(path)
        for node in data["nodes"]:
            info = node.get("extras", {})
            if "part_id" not in info: continue
            boxes = [data["accessors"][p["attributes"]["POSITION"]] for p in data["meshes"][node["mesh"]]["primitives"]]
            assert "scale" not in node and not node.get("children"), node["name"]
            found[info["part_id"]].append(dict(model=path.stem, node=node["name"], litres=lambda data=data, blob=blob, node=node: litres(data, blob, node["mesh"]), finish=info["finish"], A=from_quaternion(node.get("rotation", [0, 0, 0, 1])), at=node.get("translation", [0, 0, 0]),
                                               low=[min(b["min"][i] for b in boxes) for i in range(3)], high=[max(b["max"][i] for b in boxes) for i in range(3)]))
        files[path.stem] = path
    return found, files


def litres(data, blob, mesh):
    """A closed mesh's volume in cubic metres."""
    def values(index, form, many):
        a = data["accessors"][index]; view = data["bufferViews"][a["bufferView"]]; step = view.get("byteStride", many * struct.calcsize(form)); start = view.get("byteOffset", 0) + a.get("byteOffset", 0)
        return [struct.unpack_from(f"<{many}{form}", blob, start + i * step) for i in range(a["count"])]
    total = 0
    for p in data["meshes"][mesh]["primitives"]:
        at = values(p["attributes"]["POSITION"], "f", 3); i = [v[0] for v in values(p["indices"], {5123: "H", 5125: "I"}[data["accessors"][p["indices"]]["componentType"]], 1)]
        for a, b, c in zip(i[::3], i[1::3], i[2::3]):
            a, b, c = at[a], at[b], at[c]
            total += a[0] * (b[1] * c[2] - b[2] * c[1]) + a[1] * (b[2] * c[0] - b[0] * c[2]) + a[2] * (b[0] * c[1] - b[1] * c[0])
    return total / 6


def weight(piece, node=None):
    """Kilograms to two digits: the model's volume, or the design's solids on a coarse grid."""
    return float("%.2g" % (node["litres"]() * kit.density(piece) if node and "litres" in node else kit.kg(piece, 12000)))


def plain(number, q):
    """The stand-in for a piece without a model: (its size, its round axis or None, how it is turned) in Godot axes."""
    size = [neat(q.hi[0] - q.lo[0], 4), neat(q.hi[2] - q.lo[2], 4), neat(q.hi[1] - q.lo[1], 4)]
    if number not in STANDINS:
        alike = [i for i in range(3) if abs(size[i - 1] - size[i - 2]) < .02 * size[i - 1]]
        STANDINS[number] = size, None if number in SQUARE or not alike else max(alike, key=lambda i: abs(size[i] - size[i - 1]))
    own, axis = STANDINS[number]
    turns = [IDENTITY, about(1, 90), about(0, 90), about(2, 90), mul(about(1, 90), about(0, 90)), mul(about(0, 90), about(1, 90))]
    return own, axis, min(turns, key=lambda A: sum(abs(sum(abs(A[i][k]) * own[k] for k in range(3)) - size[i]) for i in range(3)))


def standins():
    """standins.glb: a plain box or cylinder a number, its middle at the origin."""
    doc = dict(asset=dict(version="2.0", generator="author_chest_parts.py"), scene=0, scenes=[dict(nodes=[])], nodes=[], meshes=[], materials=[], accessors=[], bufferViews=[], buffers=[{}]); blob = bytearray(); paints = {}
    def add(raw, **entry):
        doc["bufferViews"].append(dict(buffer=0, byteOffset=len(blob), byteLength=len(raw))); blob.extend(raw); blob.extend(b"\0" * (-len(blob) % 4))
        doc["accessors"].append(dict(bufferView=len(doc["bufferViews"]) - 1, **entry)); return len(doc["accessors"]) - 1
    for number, (size, axis) in STANDINS.items():
        k = 1 if axis is None else axis; i, j = (k + 1) % 3, (k + 2) % 3; n = 4 if axis is None else 24
        rim = [(1, 1), (-1, 1), (-1, -1), (1, -1)] if n == 4 else [(math.cos(math.tau * t / n), math.sin(math.tau * t / n)) for t in range(n)]
        def at(p, end): v = [0] * 3; v[i], v[j], v[k] = p[0] * size[i] / 2, p[1] * size[j] / 2, end * size[k] / 2; return v
        faces = [[at(p, 1) for p in rim], [at(p, -1) for p in reversed(rim)]] + [[at(rim[t], -1), at(rim[(t + 1) % n], -1), at(rim[(t + 1) % n], 1), at(rim[t], 1)] for t in range(n)]
        points, normals, index = [], [], []
        for face in faces:
            a, b = ([face[m][c] - face[0][c] for c in range(3)] for m in (1, 2)); out = [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]; long = math.hypot(*out)
            index += [len(points) + v for t in range(1, len(face) - 1) for v in (0, t, t + 1)]; points += face; normals += [[c / long for c in out]] * len(face)
        paint = "K.Rubber" if number.startswith("OR") or number in ("CH-302", "CH-303") else "K.Steel"
        if paint not in paints: paints[paint] = len(doc["materials"]); doc["materials"].append(dict(name=paint))
        pack = lambda rows, form: b"".join(struct.pack(form, *r) for r in rows)  # noqa: E731
        doc["meshes"].append(dict(name=number, primitives=[dict(attributes=dict(POSITION=add(pack(points, "<3f"), componentType=5126, count=len(points), type="VEC3", min=[min(p[c] for p in points) for c in range(3)], max=[max(p[c] for p in points) for c in range(3)]), NORMAL=add(pack(normals, "<3f"), componentType=5126, count=len(normals), type="VEC3")),
                                                                 indices=add(struct.pack(f"<{len(index)}H", *index), componentType=5123, count=len(index), type="SCALAR"), material=paints[paint])]))
        doc["scenes"][0]["nodes"].append(len(doc["nodes"])); doc["nodes"].append(dict(name=number, mesh=len(doc["meshes"]) - 1, extras=dict(instance_id=number, part_id=number)))
    doc["buffers"][0]["byteLength"] = len(blob); head = json.dumps(doc, separators=(",", ":")).encode(); head += b" " * (-len(head) % 4)
    return struct.pack("<4s2I", b"glTF", 2, 28 + len(head) + len(blob)) + struct.pack("<I4s", len(head), b"JSON") + head + struct.pack("<I4s", len(blob), b"BIN\0") + bytes(blob)


def in_unit(n, A, at, way):
    """A mount's piece in the n-th mount, Godot axes: slid along, and turned round on the left."""
    side, y = MOUNTS[n]; pivot = [.82, 0, .30]; T = IDENTITY if side > 0 else about(1, 180)
    at = act(T, [at[i] - pivot[i] for i in range(3)])
    return mul(T, A), [at[0] + .82 * side, at[1], at[2] - y], [act(T, w) for w in way]


def box_miss(piece, A, at, q):
    """How far the model's box is from the design's piece, metres."""
    low, high = [1e9] * 3, [-1e9] * 3
    for n in range(8):
        p = act(A, [piece["high" if n >> i & 1 else "low"][i] for i in range(3)])
        low = [min(a, b + c) for a, b, c in zip(low, p, at)]; high = [max(a, b + c) for a, b, c in zip(high, p, at)]
    own = [q.lo[0], q.lo[2], -q.hi[1]], [q.hi[0], q.hi[2], -q.lo[1]]
    return max(abs(a - b) for x, y in zip(own, (low, high)) for a, b in zip(x, y))


def pages():
    """The design's default order up to LAST, this stage's sub-assemblies only: (sub, page, units done now)."""
    out, done = [], Counter()
    for entry in whole.ORDER:
        if entry[0] not in STAGE: continue
        sub = SUBS[entry[0]]; ids = [g.id for g in sub.pages]; a, b = (ids.index(i) for i in entry[1].split(".."))
        for page in sub.pages[a:b + 1]:
            n = entry[2] if len(entry) > 2 else sub.units
            out.append((entry[0], page, list(range(done[entry[0], page.id], done[entry[0], page.id] + n)))); done[entry[0], page.id] += n
            if (entry[0], page.id) == LAST: return out


SUBS = {name: sub for name, sub in whole.subs().items() if name in STAGE}


def author():
    found, files = models(); profiles, kinds, sources, ways, order, waiting = {}, {}, {}, {}, [], {}
    used, count, miss = set(), Counter(), []; first = {}
    placed = defaultdict(list)                       # as models/chest/src/design.py numbers the copies: those standing as drawn first
    for name in STAGE:
        for piece in SUBS[name].pieces:
            for q in piece.placed: placed[kit.short(piece.pn)].append(q)
    for number in placed: placed[number].sort(key=lambda q: q.flip != (1, 1, 1))
    made = {}

    def pose(piece, q):
        number = kit.short(piece.pn)
        if number in found:
            node = found[number][next(i for i, o in enumerate(placed[number]) if o is q)]
            return node, node["A"], node["at"]
        if number not in made:
            spec = hardware.spec(number, piece) if re.match(r"(H|C|L|W|N|D|R|P|OR)-", number) else None; made[number] = spec
            if spec:
                seal = "rubber" in piece.made; profiles[number] = (spec[1], "K.Rubber" if seal else "K.Steel", 72 if number.startswith("OR") else 24)
        if not made[number]: return None
        at, axis = hardware.pose(made[number][0], piece)
        at = [at[i] * q.flip[i] + q.off[i] for i in range(3)]; axis = [a * f for a, f in zip(axis, q.flip)]
        rings = [(r, y) for r, y, _ in made[number][1]]; radius = max(r for r, _ in rings)
        return dict(model="hardware", node=number, finish="black rubber" if number.startswith("OR") else "machined steel", low=[-radius, min(y for _, y in rings), -radius], high=[radius, max(y for _, y in rings), radius]), upright(godot(axis)), godot(at)

    for name, page, units in pages():
        slots = []
        for unit in units:
            for piece in SUBS[name].on(page):
                number = kit.short(piece.pn); first.setdefault(number, (name, piece))
                for q in piece.placed:
                    if number not in found and (not re.match(r"(H|C|L|W|N|D|R|P|OR)-", number) or pose(piece, q) is None):
                        waiting.setdefault(number, [piece.name, 0, name])[1] += 1
                        own, _, A = plain(number, q); half = [v / 2 for v in own]; at = [(a + b) / 2 for a, b in zip(q.lo, q.hi)]
                        node, at = dict(model="standins", node=number, finish="black rubber" if number.startswith("OR") else "machined steel", low=[-v for v in half], high=half), godot(at)
                    else:
                        node, A, at = pose(piece, q)
                        miss.append((round(1000 * box_miss(node, A, at, q), 1), number))
                    way = [godot([w[i] * q.flip[i] for i in range(3)]) for w in piece.way[:-1]]
                    if name == "mounts": A, at, way = in_unit(unit, A, at, way)
                    count[number] += 1
                    # The game's own washers keep their stock numbers: the chest's copies are __CH001.
                    uid = f'{number}__{"" if number.startswith("CH-") else "CH"}{count[number]:03}'
                    sources[uid] = dict(family=number, model=node["model"], node=node["node"], position=flat(at), quaternion=to_quaternion(A), sub=name)
                    if way: ways[uid] = [flat(w) for w in way]
                    slots.append(uid); used.add(node["model"])
                    if number in kinds or number in SHARED: continue
                    size = [b - a for a, b in zip(node["low"], node["high"])]; spec = made.get(number); title = re.sub(r"(?<=\d) x (?=\d)", " \u00d7 ", piece.name)
                    kinds[number] = dict(family=number, variant="chest", title=f"{number} \u00b7 {title}", short_title=title, finish=node["finish"], carry_class=CARRY[piece.carry], carry=piece.carry, kg=weight(piece, node),
                                         collision_shapes=[dict(type="box", position=[neat((a + b) / 2) for a, b in zip(node["low"], node["high"])], size=[neat(v) for v in size])],
                                         **({"standard_hardware": spec[2]} if spec and spec[2] else {}))
        order.append(dict(sub=name, page=page.id, title=page.title, control=page.control, where=page.where, waits=SUBS[name].waits(next(i for i, g in enumerate(SUBS[name].pages) if g is page)), **({"unit": [u + 1 for u in units]} if name == "mounts" else {}), slots=slots))
    parts = {k.lower(): v for k, v in kinds.items()}; audit_standard_hardware(parts)
    fits = sorted({tuple(sorted(kit.short(v) for v in f[:2])) for s in SUBS.values() for f in s.fits})
    doc = dict(version=1, about="Generated by game/workshop/tools/author_chest_parts.py; do not edit.",
               models={m: f"res://assets/chest/{m if m in ('hardware', 'standins') else m.replace('chest_', '')}.glb" for m in sorted(used)}, shared_kinds=SHARED, parts=parts,
               items=[dict(instance_id=u, source_id=u, part_id=s["family"], kind=SHARED.get(s["family"], s["family"].lower())) for u, s in sources.items()],
               floor=sorted({f[0] for f in json.loads((ROOT / "design/game/workshop-upper-body/aisle-6.json").read_text())["floor"]} & {s["family"] for s in sources.values()}),
               sources=sources, ways=ways, order=order, fits=[list(f) for f in fits],
               waiting=[dict(number=k, name=v[0], count=v[1], sub=v[2], kg=weight(first[k][1]), carry=first[k][1].carry, size=[neat(s, 3) for s in first[k][1].size]) for k, v in waiting.items()])
    return doc, sorted(miss, reverse=True), {OUT / (m.replace("chest_", "") + ".glb"): files[m].read_bytes() for m in used if m not in ("hardware", "standins")} | {OUT / "hardware.glb": hardware.build(profiles)} | ({OUT / "standins.glb": standins()} if STANDINS else {})


def main():
    check = argparse.ArgumentParser(); check.add_argument("--check", action="store_true"); check = check.parse_args().check
    doc, miss, files = author(); files[PATH] = text(doc).encode(); OUT.mkdir(exist_ok=True)
    stale = [p.name for p, raw in files.items() if not p.exists() or p.read_bytes() != raw] + [p.name for p in OUT.glob("*.glb") if p not in files]
    if check:
        if stale: raise SystemExit("Stale, run author_chest_parts.py: " + ", ".join(stale))
    else:
        for p, raw in files.items(): p.write_bytes(raw)
    print(f"{len(doc['items'])} pieces of {len({i['part_id'] for i in doc['items']})} numbers on {len(doc['order'])} pages; model against design: {miss[0][0]} mm at worst ({miss[0][1]})")
    if doc["waiting"]: print(f"No model yet, {sum(w['count'] for w in doc['waiting'])} pieces: " + ", ".join(f"{w['number']} {w['name']} \u00d7{w['count']}" for w in doc["waiting"]))


if __name__ == "__main__":
    main()
