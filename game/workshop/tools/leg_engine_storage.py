"""Where the calf engines' loose parts stand: aisle 1's new half, aisle 5's west side and the hardware bank.

The Workshop lead's plan (design/game/handoff/swarm/W5.md) with the kit's furniture (core_storage.KINDS).
Every number has one place, where the player takes it; W5's further places for the same number stay
empty until more than one calf's engines are stocked. Aisle 1's cabinet of small drawers and the
narrow ones by it follow the pages, so the parts of one page lie side by side.
"""
import json
import math
import struct
from collections import Counter
from functools import lru_cache
from itertools import permutations

import core_storage
from glb_io import read
from workshop_zones import euler_basis


def lg(text): return [None if n == "-" else "LG-" + n if n[0].isdigit() else n for n in text.split()]


# From the knee cylinders' cabinet's place back stays as it is: the bays before it are 4.0 m.
# Over 25 kg on the lower deck. h: two rows of empty drawers below, for the lowest are hard to see into.
WEST = [("L", lg("601 626")), ("L", lg("604 627")),
        ("h", [None] * 10 + lg("603 606 607 608 609   D-06018 610 611 612 B-20042   613 614 615 617 616   OR-024 H-08140 618 619 H-24050"
                               "   624 D-12025 630 632 633   634 638 H-16040 640 641") + [None] * 20)]
WEST_BACK = [("L", lg("628 OR-590"))]
EAST = [("L", lg("644 453")), ("L", lg("621 631")), ("L", lg("- 629")), ("L", lg("- 455-A")), ("P", lg("441")), ("P", lg("455-B")),
        ("m", [None] * 9 + lg("602 620 454") + [None] * 11), ("s", lg("639 605 -"))]
# The end wall: the 24 carbon bricks and the stiff looms, which no drawer takes, then the thin rings.
BACK = [("k", lg("- - 625 635 - -")), ("s", [None] * 3), ("w", lg("OR-412 OR-470 OR-536 622 623   645 OR-374 - - -"))]
LEGS = [("L", lg("643 -")), ("L", [None, None]), ("P", lg("642"))]
# New drawers in the hardware bank. What the bank has already stays there.
BANK = dict(medium=["H-08025", "H-10050"], small=["H-06050", "H-10030", "W-10", "R-12", "R-44", "OR-026"])
RACK = (1590, 1540, 560)                             # the clear room of an upright panel rack, P
# Not all four bell shells stand on one deck; W5 keeps the lower decks beside it for the others.
FEW = {"LG-644": 2}
# The bronze liner lies on its side, its wide end at the back: 574 mm in a rack of 576, with no keeper bar.
ON_ITS_SIDE = {"LG-642": [-90, 0, 0]}
# Half rings stand on their two ends, not on their round backs.
ARCHES = ("LG-453", "LG-455-A", "LG-455-B")


@lru_cache(None)
def data():
    return json.loads((core_storage.ASSETS / "leg-engine/engine-parts.json").read_text())


def bays(): return WEST + WEST_BACK + EAST + BACK + LEGS


def stocked():
    """The numbers with a place on these shelves; every number of the engine is here, in the bank, or both have it."""
    placed = [f for _, fams in bays() for f in fams if f]; bank = [f for size in BANK.values() for f in size]
    assert len(placed + bank) == len(set(placed + bank)), "a number has two places"
    assert set(placed + bank) | set(data()["shared_kinds"]) == {i["part_id"] for i in data()["items"]}, "a number without a place"
    return sorted(placed)


def size(family): return [1000 * v for v in data()["parts"][family.lower()]["collision_shapes"][0]["size"]]


def triangles(family, doc=None):
    """The drawn part's faces, metres in its model's frame."""
    doc = doc or data()
    seat = next(s for s in doc["sources"].values() if s["family"] == family)
    parts, blob = read(core_storage.ASSETS.parent / doc["models"][seat["model"]].removeprefix("res://"))
    node = next(n for n in parts["nodes"] if n["extras"]["instance_id"] == seat["node"])

    def values(index, form, many):
        a = parts["accessors"][index]; view = parts["bufferViews"][a["bufferView"]]; step = view.get("byteStride", many * struct.calcsize(form)); start = view.get("byteOffset", 0) + a.get("byteOffset", 0)
        return [struct.unpack_from(f"<{many}{form}", blob, start + i * step) for i in range(a["count"])]
    for p in parts["meshes"][node["mesh"]]["primitives"]:
        points = values(p["attributes"]["POSITION"], "f", 3); i = [v[0] for v in values(p["indices"], {5121: "B", 5123: "H", 5125: "I"}[parts["accessors"][p["indices"]]["componentType"]], 1)]
        yield from ([points[k] for k in i[n:n + 3]] for n in range(0, len(i), 3))


def bearing(family, stands, doc=None):
    """The rail a leaning part rests on, [up, back of its middle]: two thirds up, its face where the drawn part comes furthest back over the rail's 30 mm."""
    turn = euler_basis(stands["rotation"]); faces = [[[sum(row[k] * p[k] for k in range(3)) for row in turn] for p in face] for face in triangles(family, doc)]
    low, back, front = (f(p[i] for face in faces for p in face) for f, i in ((min, 1), (min, 2), (max, 2))); tall = max(p[1] for face in faces for p in face) - low
    up = round(.66 * tall, 4); reached = []
    for face in faces:
        for side, limit in ((1, low + up - .015), (-1, -low - up - .015)):      # what is left of the face between the rail's two edges
            cut = []
            for a, b in zip(face, face[1:] + face[:1]):
                u, v = side * a[1] - limit, side * b[1] - limit
                if u >= 0: cut.append(a)
                if u * v < 0: cut.append([p + (q - p) * u / (u - v) for p, q in zip(a, b)])
            face = cut
            if not face: break
        reached += [p[2] for p in face]
    return [up, round(min(reached) - (back + front) / 2, 4)]


def shelved():
    out = core_storage.shelved(data(), [b for b in bays() if b[0] != "P"], None, FEW)
    for (family,) in (fams for kind, fams in bays() if kind == "P"):
        turned = ON_ITS_SIDE.get(family)
        stands = dict(rotation=turned) if turned else core_storage.standing(size(family), 1, RACK)
        out[family] = stands and dict(stands, rail=None)
    for family in ARCHES:
        lean = math.radians(out[family]["lean"]); c, n = math.cos(2 * lean), math.sin(2 * lean)
        over, stood = [[-1, 0, 0], [0, -c, n], [0, n, c]], euler_basis(out[family]["rotation"])      # half a turn in the plane it leans in
        out[family] = dict(out[family], rotation=core_storage.degrees([[sum(over[i][k] * stood[k][j] for k in range(3)) for j in range(3)] for i in range(3)]))
    for family, stands in out.items():
        if stands and stands.get("lean"): stands["rail"] = bearing(family, stands)
    return out


def crowded():
    """Numbers whose pieces don't all go into their drawer, square to it."""
    count, out = Counter(i["part_id"] for i in data()["items"]), []
    for kind, fams in bays():
        if kind not in core_storage.DRAWERS: continue
        for family, (_, _, *room) in zip(fams, core_storage.KINDS[kind][1]):
            if family and max(math.prod(int(r // s) for r, s in zip(room, turned)) for turned in permutations(size(family))) < count[family]: out.append(family)
    return out


if __name__ == "__main__":
    stocked(); print("crowded:", crowded())
    for family, stands in shelved().items(): print(family, stands)
