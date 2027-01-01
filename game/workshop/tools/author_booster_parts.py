"""Register the tall boosters from the design and checked exports.

    python3 game/workshop/tools/author_booster_parts.py [--check]

assets/boosters/rest/booster-rest.json is offline. Model paths are relative to
the repository. To stock a page, take its nodes from those GLBs. A drawing
without an export has reserved slots in 'missing', never a stand-in mesh.

A source has a pose in its own assembly frame and an insertion path in the
same axes. A frame has a pose on the closed robot. Coordinates are metres,
Godot axes (design X, Z, -Y). Both sides share drawings, never instance IDs.
'seat' retains the design's @ qualifier for fits and moving groups.
"""
import argparse
import csv
import math
import struct
import sys
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
MODELS = ROOT / "models"
OUT = HERE.parent / "assets/boosters/rest"
PATH = OUT / "booster-rest.json"
sys.path[:0] = [str(HERE), str(MODELS / "boosters/src")]
from author_core_parts import IDENTITY, about, act, flip, from_quaternion, godot, mul, neat, text, to_quaternion, upright  # noqa: E402
from glb_io import read  # noqa: E402
import design  # noqa: E402  # installs the booster kit before it reads the pieces
from design import kit, whole  # noqa: E402

# Reuse stock hardware checked against the band, pump and chamber seats.
# Nominal stock numbers elsewhere still need an interface decision before
# promotion. For example the gear bridge takes a 21 mm high N-36 and the
# chest's nut is 29 mm high. Preserve the actual booster drawing for now.
SHARED = {"W-24": "washer", "H-08025": "h-08025", "H-06016": "h-06016"}
# The mesh includes any shift to the groove floor. Keep the stock pose.
FITTED_SEALS = {
    ("pump", "OR-072@pipe"): "OR-072__pipe",
    ("pump", "OR-218@return"): "OR-218__return",
    ("chamber", "OR-327@cover"): "OR-327__cover",
}
INSERTION_NODES = {("bell", "R-16"): "R-16__spread", ("pump", "R-62"): "R-62__squeezed", ("chamber", "OR-410"): "OR-410__turn"}
CARRY = {"pocket": "pocket", "hand": "hand", "two-hand": "two_hand", "crane": "equipment"}
PIN = "P-03025"


def flat(v):
    return [neat(c, 6) for c in v]


def pose(A, at):
    return dict(position=flat(at), quaternion=to_quaternion(A))


def mesh_data(data, blob, index):
    result = set()
    volume = 0.0
    for face in data["meshes"][index]["primitives"]:
        a = data["accessors"][face["attributes"]["POSITION"]]
        assert a["componentType"] == 5126 and a["type"] == "VEC3"
        view = data["bufferViews"][a["bufferView"]]
        start = view.get("byteOffset", 0) + a.get("byteOffset", 0)
        step = view.get("byteStride", 12)
        vertices = [struct.unpack_from("<3f", blob, start + i * step) for i in range(a["count"])]
        result.update(vertices)
        indices = data["accessors"][face["indices"]]
        view = data["bufferViews"][indices["bufferView"]]
        start = view.get("byteOffset", 0) + indices.get("byteOffset", 0)
        code = {5121: "B", 5123: "H", 5125: "I"}[indices["componentType"]]
        order = struct.unpack_from(f'<{indices["count"]}{code}', blob, start)
        assert face.get("mode", 4) == 4 and len(order) % 3 == 0
        for i, j, k in zip(order[::3], order[1::3], order[2::3]):
            volume += kit._dot(vertices[i], kit._cross(vertices[j], vertices[k]))
    assert result and all(math.isfinite(c) for p in result for c in p)
    lo, hi = ([f(col) for col in zip(*result)] for f in (min, max))
    size = flat(b-a for a, b in zip(lo, hi))
    middle = flat((b+a)/2 for a, b in zip(lo, hi))
    assert min(size) > 0
    return dict(points=result, volume=abs(volume)/6, box=dict(type="box", size=size, position=middle))


def read_models():
    files, found, review = {}, defaultdict(dict), {}
    paths = {p.stem: p for p in sorted((MODELS / "boosters/output").glob("*.glb"))}
    paths.update(boosters=MODELS / "hardware/output/boosters.glb",
                 booster_pin=MODELS / "hardware/output/booster_pin.glb",
                 chest_hardware=HERE.parent / "assets/chest/hardware.glb",
                 engine_hardware=HERE.parent / "assets/leg-engine/hardware.glb")
    for name, path in paths.items():
        shared = name in ("chest_hardware", "engine_hardware")
        files[name] = path.relative_to(ROOT).as_posix()
        data, blob = read(path)
        meshes = {}
        for node in data["nodes"]:
            assert not node.get("children") and "matrix" not in node and "scale" not in node
            if "mesh" not in node:
                continue
            uid, number, index = node["name"], node["extras"]["part_id"], node["mesh"]
            # Keep the same part in the drawer, in the hand and in the
            # mount. For example the leg's M8 screw has a 12 mm head.
            if shared and number not in SHARED and number in found:
                review[number] = name
            # Keep the booster screw on its existing engine mesh after the seat adds a copy.
            if name == "chest_hardware" and number == "H-08025":
                continue
            if (number in SHARED) != shared:
                continue
            assert uid not in found[number], uid
            if index not in meshes:
                meshes[index] = mesh_data(data, blob, index)
            found[number][uid] = dict(model=name, node=uid, **meshes[index],
                                      page=node["extras"].get("page"),
                                      A=from_quaternion(node.get("rotation", [0, 0, 0, 1])),
                                      at=node.get("translation", [0, 0, 0]))
    assert SHARED.keys() <= found.keys()
    return files, found, review


def assigned(found, rows):
    """Use the exporter's ordering within each handed drawing, independent of page order."""
    seats = {}
    for number, group in found.items():
        assert number in rows, number
        if not number.startswith("BP-"):
            assert number in group and (number != PIN or number + "__home" in group), number
            continue
        copies = [(s, q) for s, q in design.of(number) if kit.short(q.key) == number]
        assert len(copies) == len(group) == int(rows[number]["drawn"]), number
        for i, (sub, q) in enumerate(copies, 1):
            mesh = group[f"{number}__{i:03}"]
            assert mesh["page"] == f"{sub}.{q.piece.page}", mesh["node"]
            seats[q] = mesh
    return seats


def miss(mesh, A, at, q):
    """Largest discrepancy between the transformed mesh and the uncut design box, mm."""
    # beam.py shortens the lower strut pin after placing it. Rebuild the
    # cached box from its actual solids, including the corrected seat.
    if q.key == "D-12045@low":
        q = kit.Placed(q.piece, q.off, q.rot)
    low, high = (q.lo[0], q.lo[2], -q.hi[1]), (q.hi[0], q.hi[2], -q.lo[1])
    diffs = []
    for row, origin, lo, hi in zip(A, at, low, high):
        a, b, c = row
        values = [a*x + b*y + c*z for x, y, z in mesh["points"]]
        diffs.extend((abs(origin + min(values) - lo), abs(origin + max(values) - hi)))
    return round(1000 * max(diffs), 2)


def profile(shape):
    """Centre line of a turned solid, including nuts in the arms' tilted frame."""
    if shape[0] == "cut":
        return profile(shape[1])
    if shape[0] == "moved":
        _, body, R, t = shape
        origin, axis, line = profile(body)
        return act(flip(R), [a-b for a, b in zip(origin, t)]), act(flip(R), axis), line
    assert shape[0] == "turn", shape[0]
    return shape[1:4]


@lru_cache(None)
def hardware(piece):
    """Axis and end of a dowel, nut or washer, or the seat under a screw's head."""
    profiles = [profile(s) for s in design.solids(piece)[0]]
    o, axis, _ = profiles[0]
    ends = []
    for origin, direction, line in profiles:
        delta = sum((a-b)*c for a, b, c in zip(origin, o, axis))
        sign = sum(a*b for a, b in zip(direction, axis))
        assert abs(abs(sign)-1) < 1e-6, piece.pn
        ends.extend((delta + sign*x, r) for x, r in line)
    lo, hi = min(ends)[0], max(ends)[0]
    if piece.pn.startswith("H-"):
        radius = max(r for x, r in ends)
        head = [x for x, r in ends if r > .98 * radius]
        if min(head) + max(head) < lo + hi:
            axis, lo = [-a for a in axis], -max(head)
        else:
            lo = min(head)
    elif piece.pn.startswith("P-"):
        lo = (lo + hi) / 2
    return [a + b*lo for a, b in zip(o, axis)], axis


def hardware_pose(q, mesh):
    origin, axis = hardware(q.piece)
    at = godot(q.put(origin))
    if kit.short(q.key) == PIN:
        # The eye is on +X. The cradle's pin enters from the other side.
        return (about(1, 180) if q.key.endswith("@cradle") else IDENTITY), at
    A = upright(godot(q.turn(axis)))
    if q.key.startswith("N-"):
        A = min((A, mul(A, about(1, 90))), key=lambda B: miss(mesh, B, at, q))
    return A, at


def pages():
    done = set()
    for entry in whole.ORDER:
        if len(entry) != 2:
            continue  # machine operations, no new stock
        name, selected = entry
        sub = design.SUBS[name]
        indices = {page.id: i for i, page in enumerate(sub.pages)}
        for key in selected or indices:
            if (name, key) in done:
                assert not selected
                continue
            done.add((name, key))
            i = indices[key]
            yield name, sub, sub.pages[i], sub.waits(i)
    assert len(done) == sum(len(s.pages) for s in design.SUBS.values())


def frame(name, q, unit):
    """Ask the design for the exact local-to-robot transform, including the left drive and wedges."""
    ref = kit.Placed(q.piece, (0, 0, 0))
    there = whole.in_place(name, ref, 1 if unit == 1 else -1)
    B = [godot(v) for v in IDENTITY]
    local = pose(mul(mul(flip(B), there.rot), B), godot(there.off))
    if name not in whole.AXES:
        key = "robot"
    else:
        key = whole.AXES[name] + (".right" if unit == 1 else ".left")
        if unit == 2 and q.piece.page in ("c1", "c2") and name == "chamber":
            key += ".wedge"
        elif unit == 2 and name in ("swivel", "fins"):
            key += ".turned"
    return key, local


def author():
    with (MODELS / "boosters/parts.csv").open(encoding="utf-8") as f:
        rows = {r["part_id"]: r for r in csv.DictReader(f)}
    with (ROOT / "design/torso/backpack/parts/storage.csv").open(encoding="utf-8") as f:
        inventory = {r["part_no"]: r for r in csv.DictReader(f)}
    files, found, review = read_models()
    seats = assigned(found, rows)
    unavailable = {k: "No export" for k in sorted(rows.keys()-found.keys())}
    # The early export of the top guide omits the leading taper. Never
    # promote a shortened dowel to a playable slot.
    if "D-24040" in found and found["D-24040"]["D-24040"]["box"]["size"][1] < .03999:
        unavailable["D-24040"] = "Missing 10 mm tapered nose"
    counts, errors = Counter(), Counter()
    frames, sources, missing, ways, parts, order = {}, {}, {}, {}, {}, []
    for name, sub, page, waits in pages():
        for unit in range(1, sub.units+1):
            slots = []
            frame_id = None
            for piece in sub.on(page):
                for q in piece.placed:
                    number = kit.short(q.key)
                    counts[number] += 1
                    prefix = "" if number.startswith("BP-") else "BP"
                    uid = f"{number}__{prefix}{counts[number]:03}"
                    slots.append(uid)
                    if frame_id is None:
                        frame_id, transform = frame(name, q, unit)
                        assert frames.setdefault(frame_id, transform) == transform, frame_id
                    slot = dict(family=number, seat=q.key, sub=name, unit=unit, frame=frame_id)
                    if q.piece.way[:-1]:
                        ways[uid] = [flat(godot(q.turn(w))) for w in q.piece.way[:-1]]
                    if number in unavailable:
                        missing[uid] = slot
                        continue
                    if q in seats:
                        mesh = seats[q]
                        A, at = mesh["A"], mesh["at"]
                    else:
                        mesh = found[number][number]
                        A, at = hardware_pose(q, mesh)
                    seal = FITTED_SEALS.get((name, q.key))
                    fitted = found[number][seal] if seal else mesh
                    if unit == 1:
                        errors[number] = max(errors[number], miss(fitted, A, at, q))
                    sources[uid] = dict(**slot, model=fitted["model"], node=fitted["node"], **pose(A, at))
                    if number == PIN:
                        sources[uid]["home_node"] = PIN + "__home"
                    if fitted is not mesh:
                        assert fitted["model"] == mesh["model"]
                        sources[uid]["stock_node"] = mesh["node"]
                    insertion = INSERTION_NODES.get((name, number))
                    if insertion:
                        squeezed = found[number][insertion]
                        assert squeezed["model"] == mesh["model"]
                        sources[uid]["insertion_node"] = squeezed["node"]
                    if number not in SHARED and number.lower() not in parts:
                        row = rows[number]
                        density = next((d for key, d in kit.DENSITY if key in piece.made), 7800)
                        kg = mesh["volume"] * density
                        assert kg > 0, number
                        parts[number.lower()] = dict(family=number, variant="booster", short_title=row["name"],
                            title=f'{number} · {row["name"]}', carry=piece.carry, carry_class=CARRY[piece.carry],
                            finish=row["finish"], kg=float("%.3g" % kg), collision_shapes=[mesh["box"]])
            order.append(dict(sub=name, unit=unit, page=page.id, title=page.title, control=page.control,
                              where=page.where, waits=waits, slots=slots))
    assert counts == {n: int(r["qty"]) for n, r in rows.items()}
    assert counts == {n: int(r["count"]) for n, r in inventory.items()}
    assert len(sources) + len(missing) == sum(counts.values())
    assert set(unavailable) == {s["family"] for s in missing.values()}
    for unit in (1, 2):
        pump = [r for r in order if r["sub"] == "pump" and r["unit"] == unit]
        assert len(pump) == 14 and sum(len(r["slots"]) for r in pump) == 108
        assert all(uid in sources for r in pump for uid in r["slots"])
        chamber = [r for r in order if r["sub"] == "chamber" and r["unit"] == unit]
        assert len(chamber) == 15 and sum(len(r["slots"]) for r in chamber) == 159
        assert all(uid in sources for r in chamber for uid in r["slots"])
        band = [r for r in order if r["sub"] == "band" and r["unit"] == unit]
        assert [len(r["slots"]) for r in band] == [18, 15, 8, 11, 1, 16, 0]
        assert all(uid in sources for r in band for uid in r["slots"])
        for uid in band[2]["slots"]:
            pin = sources[uid]
            if pin["family"] == PIN:
                direction = act(from_quaternion(pin["quaternion"]), [1, 0, 0])
                assert math.dist(ways[uid][0], [.045*x for x in direction]) < 1e-6
                assert pin["position"][1] == .157
                hinge_positions = [sources[t]["position"] for t in band[2]["slots"] if sources[t]["family"] == "BP-305"]
                assert [pin["position"][0], .191, pin["position"][2]] in hinge_positions
    # BP-457 starts as a round blank. The lower 43 mm are milled off.
    assert 42.9 <= errors["BP-457"] <= 43.1
    for number, mm in errors.items():
        if number == "BP-457":
            continue
        limit = 14 if number.startswith("BP-") else 7 if number == PIN else 3
        assert mm <= limit, (number, mm)
    fits = {name: [list(pair[:2]) for pair in sub.fits] for name, sub in design.SUBS.items() if sub.fits}
    fits["joins"] = sorted(whole.JOINS)
    doc = dict(version=1, about="Generated by game/workshop/tools/author_booster_parts.py",
               models=files, shared_kinds=SHARED, check_before_sharing=review, parts=parts, frames=frames,
               sources=sources, ways=ways, order=order, fits=fits, unavailable=unavailable, missing=missing)
    return doc, errors


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    doc, errors = author()
    print("Largest box differences (mm)", errors.most_common(15))
    raw = text(doc).encode()
    if args.check:
        if not (OUT / ".gdignore").exists() or not PATH.exists() or PATH.read_bytes() != raw:
            raise SystemExit("Stale booster data. Run author_booster_parts.py")
    else:
        OUT.mkdir(parents=True, exist_ok=True)
        (OUT / ".gdignore").touch()
        PATH.write_bytes(raw)
    for key in ("sources", "missing"):
        entries = doc[key]
        print(key, len({s["family"] for s in entries.values()}), "numbers,", len(entries), "pieces")


if __name__ == "__main__":
    main()
