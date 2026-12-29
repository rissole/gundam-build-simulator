"""The chest's parts data and the game's copies of its models: what stands in the game, and the rest of the chest ready for it.

    python3 game/workshop/tools/author_chest_parts.py [--check]

Two files of one form. assets/chest/chest-parts.json holds the pages named in STOCK: the game loads it and
their models at the start. assets/chest/rest/chest-rest.json holds every other page of the chest: nothing of
it is loaded or goes into the web build (export_presets.cfg leaves rest/ out). To bring pieces into the game,
name their pages in STOCK and run this again: records and models change over, and no piece changes its name.

Inputs: the design's own pieces and default order (design/torso/chest/parts: kit.py, whole.py) and the models
(models/chest/output, whose copies already stand in the finished chest, and models/hardware/output/chest.glb,
one of each). A number without a model stops the run.

Metres in the robot's frame, Godot axes: design (X, Y, Z) is (X, Z, -Y).

- `models`: the GLBs, only those the file uses; `sources`: a piece's model, node and finished pose.
- `parts`: kinds, with `kg`, the design's way to carry them (`carry`) and how many screws hold what the hoist or crane keeps until then (`held`); `shared_kinds` the game had already.
- `items`: stock; `floor`: the numbers that stand on the open floor in the workshop's plan. The rest has neither.
- `ways`: a piece's way in, offsets from its seat, from where it starts to the last before the seat; straight between them.
- `order`: the design's pages in its default order, each with its pieces in the order they go on.
  `unit` tells the ones of a set apart (UNITS). `fits`: numbers meant to overlap (press fits, seals).
- `gear`: lifting eyes: workshop tools, no pieces of the chest. `hang` is where the hook bears.
"""
import argparse
import copy
import csv
import json
import math
import re
import struct
import sys
from collections import Counter, defaultdict
from functools import cached_property
from itertools import permutations, product
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
DESIGN = ROOT / "design" / "torso" / "chest" / "parts"
MODELS = ROOT / "models" / "chest" / "output"
LIST = {r["part_id"]: r for r in csv.DictReader(open(ROOT / "models" / "chest" / "parts.csv", encoding="utf-8"))}
SCREWS = ROOT / "models" / "hardware" / "output" / "chest.glb"
sys.path[:0] = [str(HERE), str(DESIGN)]
import author_chest_hardware as hardware  # noqa: E402
from author_core_parts import IDENTITY, about, act, from_quaternion, godot, mul, neat, text, to_quaternion, upright  # noqa: E402
from glb_io import read, subset  # noqa: E402
from standard_hardware import audit_standard_hardware  # noqa: E402
import kit  # noqa: E402
import whole  # noqa: E402

OUT = HERE.parent / "assets" / "chest"
REST = OUT / "rest"

# What stands in the game: a sub-assembly up to and with this page, None for all of it.
# NOT TESTED: the way in of every piece that still waits in REST. After adding a page here, run
# `python3 game/workshop/tools/chest_assembly_check.py` before its step is built. A waiting piece is
# not in the web pack either: no step may ask for one that isn't in STOCK.
STOCK = {"base": None, "mounts": None, "neck": None, "skeleton": "lids"}
# Numbers whose kind the game has already, and the catalogue's own.
SHARED = {"W-12": "w-12", "W-24": "washer", "W-36": "lg-w36"}
POCKET_KG = 3.5                 # the design pockets by size; heavier than this goes in the hand
CARRY = {"pocket": "pocket", "hand": "hand", "two-hand": "two_hand", "trolley": "equipment", "hoist": "equipment", "crane": "equipment"}
# One number in the design, but its right one is no left one and wouldn't fit there: -R and -L here.
# The other mirrored pairs are cables, wires and straps, which bend either way: one kind, each place with its own mesh.
HANDED = {"CH-337-B", "CH-571", "CH-937-A", "CH-957"}
# Leads of a sub-assembly whose second one is mirrored: they bend the other way there. The file gets each as its mirror image too.
BENT = {"CH-824", "CH-829", "CH-846", "CH-847", "CH-879-D"}
# Their boxes are further than 30 mm from the design's: the web is cut back at one end, the spring was drawn as a stub.
APART = {"CH-901", "CH-957-R", "CH-957-L"}
TWICE = {("chest_rings", "OR-828")}                 # chest_small_shapes has the better one

# --- the ones of a set: the design draws one -------------------------------------------------------
HALF = about(1, 180)
# The four mounts, in the order they are built: (side, Y of its middle). The left ones are the
# same thing turned round, its ring away from the track.
MOUNTS = [(1, -.30), (1, .70), (-1, -.30), (-1, .70)]
# The four side screens: the lower ones first. The upper one stands .567 higher (screens.py); a left one is turned round.
PANELS = [(1, 0), (-1, 0), (1, .567), (-1, .567)]
# The left stick is turned round; its tube goes in the other way, so what is on it only moves across (sticks.md).
TUBE = {"tube", "trigger", "grip"}


def round_(x, y):
    """Turned half round about the upright line through the design's X, Y."""
    return HALF, [2 * x, 0, -2 * y]


def moved(sub, page, piece, unit):
    """Where a set's further ones stand, seen from the drawn one: (turn, shift) in Godot axes, or None for its mirror image."""
    if sub == "mounts":
        side, y = MOUNTS[unit]; T = IDENTITY if side > 0 else HALF; pivot = act(T, [.82, 0, .30])
        return T, [.82 * side - pivot[0], 0, -y - pivot[2]]
    if sub == "screens":
        if page.startswith("m-"): return about(1, 90), [1.40, 0, -.32]          # drawn on its bench, 1.40 aside; its place is on the door
        side, up = PANELS[unit]; T, shift = (IDENTITY, [0, 0, 0]) if side > 0 else round_(0, .225)
        return T, [shift[0], up, shift[2]]
    if unit == 0: return IDENTITY, [0, 0, 0]
    if sub == "hubmotor": return round_(0, 0)
    if sub == "sticks": return (IDENTITY, [-.80, 0, 0]) if page in TUBE or piece.pn == "CH-778-A" else round_(0, .15)
    assert SUBS[sub].second == "mirror", sub


def share(sub, page, piece, unit):
    """A screen's cable stays with a lower panel; the upper one is linked to it."""
    return piece.share == 1 or unit < piece.share * whole.times(sub, SUBS[sub], page)


# --- models ------------------------------------------------------------------------------------------

def flat(v): return [neat(c, 6) for c in v]


def values(data, blob, index, form, many):
    a = data["accessors"][index]; view = data["bufferViews"][a["bufferView"]]; step = view.get("byteStride", many * struct.calcsize(form)); start = view.get("byteOffset", 0) + a.get("byteOffset", 0)
    return [struct.unpack_from(f"<{many}{form}", blob, start + i * step) for i in range(a["count"])]


class Mesh:
    """A node of a model: its name, how it stands in the finished chest, its mesh's box."""
    def __init__(s, model, data, blob, node):
        s.model, s.node, s.data, s.blob, s.faces = model, node["name"], data, blob, data["meshes"][node["mesh"]]["primitives"]
        s.all = None; s.number, s.finish, s.mirrored = node["extras"]["part_id"], node["extras"].get("finish"), "-mirrored" in data["meshes"][node["mesh"]]["name"]
        s.A, s.at = from_quaternion(node.get("rotation", [0, 0, 0, 1])), node.get("translation", [0, 0, 0])
        boxes = [data["accessors"][p["attributes"]["POSITION"]] for p in s.faces]
        s.low, s.high = [min(b["min"][i] for b in boxes) for i in range(3)], [max(b["max"][i] for b in boxes) for i in range(3)]
        assert "scale" not in node, s.node

    @cached_property
    def middle(s): return s.solid()[1]

    def points(s):
        if s.all is None: s.all = sorted({p for f in s.faces for p in values(s.data, s.blob, f["attributes"]["POSITION"], "f", 3)})
        return s.all

    def solid(s):
        """A closed mesh's volume in cubic metres, and its middle."""
        total, middle = 0, [0, 0, 0]
        for p in s.faces:
            at = values(s.data, s.blob, p["attributes"]["POSITION"], "f", 3); i = [v[0] for v in values(s.data, s.blob, p["indices"], {5123: "H", 5125: "I"}[s.data["accessors"][p["indices"]]["componentType"]], 1)]
            for a, b, c in zip(i[::3], i[1::3], i[2::3]):
                a, b, c = at[a], at[b], at[c]
                part = a[0] * (b[1] * c[2] - b[2] * c[1]) + a[1] * (b[2] * c[0] - b[0] * c[2]) + a[2] * (b[0] * c[1] - b[1] * c[0])
                total += part; middle = [m + part * (u + v + w) / 4 for m, u, v, w in zip(middle, a, b, c)]
        return abs(total) / 6, [m / total for m in middle]


def models():
    """({number: its meshes, in the order of their copies}, {model: path}, the lifting eyes)."""
    found, files, gear = defaultdict(list), {}, {}
    for path in [*sorted(MODELS.glob("*.glb")), SCREWS]:
        data, blob = read(path); name = "hardware" if path == SCREWS else "chest_rings" if path.stem == "chest_hardware" else path.stem; files[name] = path
        for node in data["nodes"]:
            if "mesh" not in node or node["name"].endswith("__home"): continue      # a screw driven home without its shank: nothing draws it yet
            mesh = Mesh(name, data, blob, node)
            if (name, mesh.number) in TWICE: continue
            if node.get("children"): gear[mesh.number] = dict(title=node["extras"]["part_name"], model=name, node=mesh.node, hang=flat(data["nodes"][node["children"][0]]["translation"]))
            else: found[mesh.number].append(mesh)
    for number in found: found[number].sort(key=lambda m: m.node)
    return found, files, gear


FACING = [[[s if k == j else 0 for k in range(3)] for j, s in zip(order, signs)] for order in permutations(range(3)) for signs in product((1, -1), repeat=3)]
FACING = [S for S in FACING if sum(S[0][i] * (S[1][i - 2] * S[2][i - 1] - S[1][i - 1] * S[2][i - 2]) for i in range(3)) < 0]      # what only a mirror does


def own_image(mesh, q):
    """A piece's mirror image is the piece itself, laid some other way: (that way S about the mesh's middle c, how much further than the drawn one it stands out of the design's piece in metres)."""
    all_ = mesh.points(); c = mesh.middle; near = {tuple(round(v / .001) for v in p) for p in all_}; some = all_[::max(1, len(all_) // 120)]; round_c = lambda S, v: [a + b for a, b in zip(act(S, [a - b for a, b in zip(v, c)]), c)]
    proud = lambda S: max(0, max(-q.depth((p[0], -p[2], p[1])) for p in ([a + b for a, b in zip(act(mesh.A, round_c(S, v)), mesh.at)] for v in some)))
    meet = lambda S, some: sum(any((round(p[0] / .001) + i, round(p[1] / .001) + j, round(p[2] / .001) + k) in near for i in (0, -1, 1) for j in (0, -1, 1) for k in (0, -1, 1)) for p in (round_c(S, v) for v in some)) / len(some)
    drawn = proud(IDENTITY); best = lambda ways: min(((round(max(0, proud(S) - drawn), 4), -round(meet(S, some), 2), S) for S in ways), key=lambda t: t[:2])
    plain = best(sorted(FACING, key=lambda S: -meet(S, some[::6]))[:6])
    if plain[0] < .0005 and plain[1] < -.9: return plain[2], c, plain[0]
    out = sorted((math.dist(p, c), p) for p in all_); ways = set()                # a mirror takes a corner to one as far from the middle: each such pair names one
    for i in range(len(out) - 1, max(0, len(out) - 300), -29):
        for far, p in out[max(0, i - 40):i + 40]:
            d = [a - b for a, b in zip(out[i][1], p)]; long = math.hypot(*d)
            if long > .004 and abs(far - out[i][0]) < .0003: n = [round(v / long, 4) for v in d]; ways.add(tuple(tuple((j == k) - 2 * n[j] * n[k] for k in range(3)) for j in range(3)))
    got = min([plain, best(sorted(ways, key=lambda S: -meet(S, some[::6]))[:6])] if ways else [plain], key=lambda t: t[:2])
    return got[2], c, got[0]


# --- the design's pieces on the models --------------------------------------------------------------

SUBS = whole.subs()
IMAGES = {}                                            # number -> what own_image said


class Seats:
    """Which copy of which model stands where."""
    def __init__(s, found):
        s.found, s.copy = found, {}
        placed = defaultdict(list); late = defaultdict(list)          # as models/chest/src/design.py numbers the copies: those standing as drawn first
        for sub in SUBS.values():
            for p in sub.pieces: placed[kit.short(p.pn)] += p.placed
            for p in sub.lefts: late[kit.short(p.pn)] += p.placed
        for number in {*placed, *late}:
            if number in found and found[number][0].model == "hardware": continue
            all_ = sorted(placed[number], key=lambda q: q.flip != (1, 1, 1)) + late[number]
            if len(found[number]) < len(all_): s.beside(number, all_)
            assert len(all_) == len(found[number]), (number, "copies in the model and in the design", len(found[number]), len(all_))
            for q, mesh in zip(all_, found[number]): s.copy[id(q)] = mesh
        s.twins = {name: {p.twin: p for p in sub.lefts} for name, sub in SUBS.items()}
        s.second = {name: dict(zip((id(p) for p in sub.pieces), kit.other(sub).pieces)) for name, sub in SUBS.items() if sub.second == "mirror"}

    def beside(s, number, all_):
        """The model lacks a copy: one that stands the same way, moved along."""
        found = s.found[number]; s.found[number] = kept = []
        for q in all_:
            mesh = min(found, key=lambda m: box_miss(m, m.A, m.at, q)); mesh, own = copy.copy(mesh), godot([(a + b) / 2 for a, b in zip(q.lo, q.hi)])
            here = act(mesh.A, [(a + b) / 2 for a, b in zip(mesh.low, mesh.high)]); mesh.at = [a - b for a, b in zip(own, here)]; kept.append(mesh)

    def stand(s, sub, page, piece, unit):
        """[(its number, mesh, turn, place, the design's piece there or None, its way in)] of a piece's copies in one of the set."""
        go = moved(sub, page, piece, unit); out = []
        for k, q in enumerate(piece.placed):
            number, own = kit.short(piece.pn), q.piece      # of a ring of screws each has its own piece
            way = [godot([w[i] * q.flip[i] for i in range(3)]) for w in own.way[:-1]]
            if go is None:                               # the mirrored second one
                z = s.second[sub][id(piece)].placed[k]; there = kit.Placed(own, (-z.off[0], *z.off[1:]), (-z.flip[0], *z.flip[1:]))
                way = [godot([w[i] * there.flip[i] for i in range(3)]) for w in own.way[:-1]]; twin = s.twins[sub].get(piece.pn)
                if twin: there = twin.placed[k]; number = kit.short(twin.pn); mesh = s.copy[id(there)]; A, at = mesh.A, mesh.at
                else: mesh, A, at = s.across(number, q, there)
            else:
                mesh, A, at = s.drawn(number, q); there = q if go == (IDENTITY, [0, 0, 0]) else None
                T, shift = go; A, at, way = mul(T, A), [a + b for a, b in zip(act(T, at), shift)], [act(T, w) for w in way]
            if number in HANDED: number += "-R" if at[0] > 0 else "-L"
            out.append((number, mesh, A, at, there, way))
        return out

    def drawn(s, number, q):
        mesh = s.copy.get(id(q))
        if mesh: return mesh, mesh.A, mesh.at
        mesh = s.found[number][0]; form = "screw" if number[0] in "HCL" else "pin" if number[0] == "D" else "ring"
        at, axis = hardware.pose(form, q.piece); at = [at[i] * q.flip[i] + q.off[i] for i in range(3)]; axis = [a * f for a, f in zip(axis, q.flip)]
        if form != "screw":                               # the model stands on its end
            assert mesh.low[1] == 0, number
            at = [a - b * mesh.high[1] / 2 for a, b in zip(at, axis)]
        A, at = upright(godot(axis)), godot(at)
        # A nut's corners as drawn; everything else is round.
        return min(((mesh, B, at) for B in ([A, mul(A, about(1, 90))] if number[0] == "N" else [A])), key=lambda t: round(box_miss(*t, q), 4))

    def across(s, number, q, there):
        """The mirrored second one's piece of the same number: moved, turned or, where the design mirrors it, turned to look like its own mirror image."""
        if id(q) not in s.copy: return s.drawn(number, there)
        mesh = s.copy[id(q)]; f = [a * b for a, b in zip(q.flip, there.flip)]
        D = [[f[0], 0, 0], [0, f[2], 0], [0, 0, f[1]]]; o, p = godot(q.off), godot(there.off); shift = [b - a for a, b in zip(act(D, o), p)]
        A, at = mul(D, mesh.A), [a + b for a, b in zip(act(D, mesh.at), shift)]
        if f[0] * f[1] * f[2] < 0 and number in BENT:
            assert mesh.node.endswith("__001"), mesh.node; mesh = copy.copy(mesh); mesh.node = f"{number}__mirrored"; A = mul(A, [[-1, 0, 0], [0, 1, 0], [0, 0, 1]])
        elif f[0] * f[1] * f[2] < 0:
            if (number, mesh.mirrored) not in IMAGES: IMAGES[number, mesh.mirrored] = own_image(mesh, q)
            S, c, _ = IMAGES[number, mesh.mirrored]
            at = [a + b for a, b in zip(at, act(A, [a - b for a, b in zip(c, act(S, c))]))]; A = mul(A, S)
        return mesh, A, at


def box_miss(mesh, A, at, q):
    """How far the model's box is from the design's piece, metres. The design's box knows nothing of what is cut away."""
    square = all(min(abs(v), abs(abs(v) - 1)) < 1e-6 for row in A for v in row)
    points = [[a + b for a, b in zip(act(A, p), at)] for p in (product(*zip(mesh.low, mesh.high)) if square else mesh.points())]
    return max(abs(f(p[i] for p in points) - side) for f, box in ((min, (q.lo[0], q.lo[2], -q.hi[1])), (max, (q.hi[0], q.hi[2], -q.lo[1]))) for i, side in enumerate(box))


def pages():
    """The design's default order: (sub, page, the ones of the set done now, whether it is in the game)."""
    done = Counter()
    for entry in whole.ORDER:
        if entry[0] not in SUBS: continue
        sub = SUBS[entry[0]]; ids = [g.id for g in sub.pages]; a, b = (ids.index(i) for i in entry[1].split("..")); last = STOCK.get(entry[0], "")
        for i, page in enumerate(sub.pages[a:b + 1], a):
            n = entry[2] if len(entry) > 2 else whole.times(entry[0], sub, page); first = done[entry[0], page.id]; done[entry[0], page.id] += n
            yield entry[0], page, list(range(first, first + n)), last is None or last != "" and i <= ids.index(last)


def author():
    found, files, gear = models(); seats = Seats(found); count, miss = Counter(), Counter(); made, places = {}, {}
    game = {name: dict(kinds={}, sources={}, ways={}, order=[]) for name in ("stock", "rest")}
    for sub, page, units, stocked in pages():
        slots = []; mine = game["stock" if stocked else "rest"]
        for unit in units:
            for piece in SUBS[sub].on(page):
                if not share(sub, page, piece, unit): continue
                for number, mesh, A, at, there, way in seats.stand(sub, page.id, piece, unit):
                    if there: miss[number] = max(miss[number], round(1000 * box_miss(mesh, A, at, there), 1))
                    count[number] += 1
                    # The game's own washers keep their stock numbers: the chest's copies are __CH001.
                    uid = f'{number}__{"" if number.startswith("CH-") else "CH"}{count[number]:03}'; slots.append(uid)
                    mine["sources"][uid] = dict(family=number, model=mesh.model, node=mesh.node, position=flat(at), quaternion=to_quaternion(A), sub=sub); places[uid] = mesh
                    if way: mine["ways"][uid] = [flat(w) for w in way]
                    if number not in made: made[number] = kind(number, piece, mesh)
                    if number not in SHARED: mine["kinds"][number] = made[number]
        sets = max(whole.times(sub, SUBS[sub], g) for g in SUBS[sub].pages)
        mine["order"].append(dict(sub=sub, page=page.id, title=page.title, control=page.control, where=page.where, waits=SUBS[sub].waits(next(i for i, g in enumerate(SUBS[sub].pages) if g is page)), **({"unit": [u + 1 for u in units]} if sets > 1 else {}), slots=slots))
    return found, files, gear, game, places, miss


def kind(number, piece, mesh):
    spec = hardware.spec(kit.short(piece.pn), piece) if mesh.model == "hardware" else None; row = LIST[mesh.number]; name = re.sub(r"(?<=\d) x (?=\d)", " \u00d7 ", row["name"])
    size = [b - a for a, b in zip(mesh.low, mesh.high)]
    kg = mesh.solid()[0] * kit.density(piece) if mesh.model != "hardware" else kit.kg(piece, 12000)
    carry = "hand" if piece.carry == "pocket" and kg > POCKET_KG else piece.carry
    return dict(family=number, variant="chest", title=f"{number} \u00b7 {name}", short_title=name, finish=row["finish"], carry_class=CARRY[carry], carry=carry, kg=float("%.2g" % kg),
                collision_shapes=[dict(type="box", position=[neat((a + b) / 2) for a, b in zip(mesh.low, mesh.high)], size=[neat(v) for v in size])],
                **({"held": held} if (held := held_by_screws(piece)) else {}), **({"standard_hardware": spec} if spec else {}))


def held_by_screws(piece):
    """How many of its screws have to be in before the hoist or crane that brings a piece may let it go, from the design's words; 0 where it holds by itself."""
    until = re.search(r"\bthe (?:floor hoist|crane)\b.*\buntil (?:its )?(two|three|four)(?: of its)? screws are in", piece.holds or "")
    return {"two": 2, "three": 3, "four": 4}[until[1]] if until else 0


def write(found, files, gear, game, places):
    """The two data files and their models: {path: bytes}."""
    out = {}; stock, rest = game["stock"], game["rest"]; at_hand = {places[u].number for u in stock["sources"]}
    rest["kinds"] = {k: v for k, v in rest["kinds"].items() if k not in stock["kinds"]}
    for name, path in files.items():
        nodes = {n["name"]: n["extras"].get("part_id") for n in read(path)[0]["nodes"] if "mesh" in n}
        used = {m.node for number in found for m in found[number] if m.model == name} | {g["node"] for g in gear.values() if g["model"] == name}
        for folder, keep in ((OUT, {n for n in used if nodes[n] in at_hand}), (REST, {n for n in used if nodes[n] not in at_hand})):
            bent = {f"{n}__001": f"{n}__mirrored" for n in BENT if f"{n}__001" in keep}
            if keep: out[folder / f'{name.removeprefix("chest_")}.glb'] = path.read_bytes() if keep == set(nodes) and name not in ("hardware", "chest_eyes") and not bent else subset(path, {n: n for n in keep}, stand=True, mirror=bent)
    def model(number, name): return name if number in at_hand else f"rest_{name}"
    for mine in (stock, rest):
        for uid, s in mine["sources"].items(): s["model"] = model(places[uid].number, s["model"])
    for number, g in gear.items(): g["model"] = model(number, g["model"])
    where = {**{n: f"res://assets/chest/{n.removeprefix('chest_')}.glb" for n in files}, **{f"rest_{n}": f"res://assets/chest/rest/{n.removeprefix('chest_')}.glb" for n in files}}
    plan = {f[0] for f in json.loads((ROOT / "design/game/workshop-upper-body/aisle-6.json").read_text())["floor"]}
    for name, mine in game.items():
        parts = {k.lower(): v for k, v in mine["kinds"].items()}; audit_standard_hardware(parts)
        subs = {o["sub"] for o in mine["order"]} - ({o["sub"] for o in stock["order"]} if name == "rest" else set())
        fits = sorted({tuple(sorted(kit.short(v) for v in f[:2])) for n in subs for f in SUBS[n].fits})
        used = {s["model"] for s in mine["sources"].values()} | ({g["model"] for g in gear.values()} if name == "rest" else set())
        doc = dict(version=1, about="Generated by game/workshop/tools/author_chest_parts.py; do not edit.", models={m: where[m] for m in sorted(used)}, shared_kinds=SHARED, parts=parts)
        if name == "stock":
            doc.update(items=[dict(instance_id=u, source_id=u, part_id=s["family"], kind=SHARED.get(s["family"], s["family"].lower())) for u, s in mine["sources"].items()],
                       floor=sorted(plan & {s["family"] for s in mine["sources"].values()}))
        doc.update(sources=mine["sources"], ways=mine["ways"], order=mine["order"], fits=[list(f) for f in fits], **({"gear": gear} if name == "rest" else {}))
        out[(OUT / "chest-parts.json") if name == "stock" else REST / "chest-rest.json"] = text(doc).encode()
    return out


def main():
    check = argparse.ArgumentParser(); check.add_argument("--check", action="store_true"); check = check.parse_args().check
    *made, miss = author(); files = write(*made); old = [p for d in (OUT, REST) for p in d.glob("*.glb") if p not in files]
    if check:
        stale = [p.name for p, raw in files.items() if not p.exists() or p.read_bytes() != raw] + [p.name for p in old]
        if stale: raise SystemExit("Stale, run author_chest_parts.py: " + ", ".join(stale))
    else:
        REST.mkdir(parents=True, exist_ok=True)
        for p in old: p.unlink(); p.with_name(p.name + ".import").unlink(missing_ok=True)
        for p, raw in files.items():
            if not p.exists() or p.read_bytes() != raw: p.write_bytes(raw)
    game = made[3]; off = {n: v for n, v in miss.items() if v > 30 and n not in APART}; assert not off, ("Stands somewhere else than the design's piece, mm", off)
    for name, mine in game.items(): print(f'{name}: {len(mine["sources"])} pieces, {len(mine["kinds"])} kinds of its own, {len(mine["order"])} pages')
    print("Model against design, by their boxes, mm: " + ", ".join(f"{n} {v}" for n, v in sorted(miss.items(), key=lambda t: -t[1])[:12]))
    print("A mirrored one that isn't quite its own mirror image, mm: " + ", ".join(f"{n} {1000 * p:.1f}" for (n, _), (*_, p) in IMAGES.items() if p > .001))


if __name__ == "__main__":
    main()
