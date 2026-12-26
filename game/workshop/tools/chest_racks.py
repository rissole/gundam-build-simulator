"""Where the chest's largest pieces and its build trestles stand on the open floor.

Three low racks in the assembly stores hold what the plan leaves out of aisle 6 (`floor` in
chest-parts.json: 27 numbers, 39 pieces; W8-handoff.md has the reasons). A crane or hoist piece lies
or stands the way it is lifted, one level, open above; what hands and the trolley take stands on edge
in slots. `author_workshop_blockout.py` writes `rows()` into the layout, `scripts/chest_racks.gd`
draws the steel from it and puts the stock on it.
"""
import json
from functools import lru_cache

import chest_storage

BED = .28          # the underside of what lies on bearers
LOW_BED = .20      # of the tall rail halves, on rubber on the skid itself: the hoist lifts them by the top
GROUP = .12        # between two numbers
PIECE = .10        # between two pieces of one number, and between lines
PLY = .04          # between two plates of a pair
SLOT = .185        # pitch of B1's slots
SLOT_BED = .22     # the underside of what stands in one
WALK = .75
LIES = [-90, 0, 0]  # the beam and its back plate: the open back up
ALONG, AS_BUILT = [0, 90, 0], [0, 0, 0]

# A: x0, x1, z0, z1 of each rack.
RACKS = {
    "chest_rack_a": [-11.90, -2.60, 33.19, 34.18],
    "chest_rack_b1": [-7.50, -4.60, 24.42, 25.87],
    "chest_rack_b2": [-11.90, -8.47, 24.27, 25.87],
}
# Row A's lines of stock (z), either side of the rail the tall pieces stand against.
NORTH, RAIL_Z, SOUTH = (33.19, 33.63), 33.685, 33.735
NORTH_LINE = [("CH-221", LIES), ("CH-227", LIES), ("CH-101", ALONG), ("CH-102", AS_BUILT), ("CH-211", AS_BUILT)]
SOUTH_LINE = ["CH-356", "CH-131", "CH-132", "CH-205-L", "CH-205-R", "CH-206-L", "CH-206-R", "CH-202"]
BACKPACK_EAST = -5.75   # the backpack's stand, a walkway south of the row
PAIRS = {"CH-227", "CH-101", "CH-102", "CH-107"}   # one on top of the other
LEANS = {"CH-205-L": .72, "CH-205-R": .72, "CH-206-L": .72, "CH-206-R": .72, "CH-231": 1.30}  # the rail's height over the bed
HOIST_BAY = (-5.99, -4.60)
UPPER = 1.38       # the bottom plate's underside: a sling and a lift clear over the feet below it
# B1's slots from the hoist bay westward; the first two are the hoist's.
SLOTS = ["CH-367-L", "CH-367-R", "CH-105", "CH-105", "CH-137", "CH-137", "CH-134", "CH-364"]

TRESTLES = [[-6.2, 13.75], [-6.2, 14.45]]  # middles; beams along x
TIMBERS_X = [-6.45, -5.95]
SHOES_X = [-.17, .17]   # on the lower beams, at .45
# x0, x1, y0, y1, z0, z1 in a trestle's frame (models/rigs/chest-trestles/spec.json): beams, legs and feet.
TRESTLE_SOLIDS = [[-.5, .5, .88, 1.0, -.05, .05], [-.29, .29, .33, .45, -.05, .05], [.29, .37, .02, .88, -.04, .04],
                  [-.37, -.29, .02, .88, -.04, .04], [.28, .38, 0, .11, -.3, .3], [-.38, -.28, 0, .11, -.3, .3]]


def r(value):
    value = round(value, 4)
    return 0.0 if value == 0 else value


@lru_cache(None)
def parts():
    data = json.loads((chest_storage.core_storage.ASSETS / "chest/chest-parts.json").read_text())
    count = {}
    for item in data["items"]:
        count[item["part_id"]] = count.get(item["part_id"], 0) + 1
    out = {}
    for number in data["floor"]:
        kind = number.lower()
        lo, hi = [1e9] * 3, [-1e9] * 3
        for shape in data["parts"][kind]["collision_shapes"]:
            for i in range(3):
                lo[i] = min(lo[i], shape["position"][i] - shape["size"][i] / 2)
                hi[i] = max(hi[i], shape["position"][i] + shape["size"][i] / 2)
        out[number] = dict(kind=kind, count=count[number], size=[hi[i] - lo[i] for i in range(3)], carry=data["parts"][kind]["carry"])
    return out


def turned(number, turn):
    x, y, z = parts()[number]["size"]
    return (x, z, y) if turn == LIES else (z, y, x) if turn == ALONG else (x, y, z)


def place(number, rack, facing, stock, turn, bed, **extra):
    part = parts()[number]
    assert len(stock) == part["count"], (number, "a place for every piece")
    return dict(number=number, kind=part["kind"], rack=rack, facing=facing, size=[r(v) for v in turned(number, turn)], turn=turn,
                stock=[[r(v) for v in at] for at in stock], bed=bed, **extra)


def pile(number, x, z, height, bed=BED):
    """A pair lies one on the other; the upper one is taken first."""
    return [[x, bed + n * (height + PLY), z] for n in reversed(range(parts()[number]["count"]))]


def row_a():
    x0, x1, z0, z1 = RACKS["chest_rack_a"]
    out, at = [], x0
    for number, turn in NORTH_LINE:
        w, h, d = turned(number, turn)
        assert d <= NORTH[1] - NORTH[0] + 1e-6, number
        x, z = at + w / 2, NORTH[0] + d / 2 if number == "CH-221" else sum(NORTH) / 2
        # The strap goes round the beam two metres apart, outside its bearers.
        bearers = [-.65, .65] if number == "CH-221" else [r(-w * .3), r(w * .3)]
        out.append(place(number, "chest_rack_a", "north", pile(number, x, z, h) if number in PAIRS else [[x, BED, z]], turn, "bearers", bearers=bearers))
        at += w + GROUP
    assert at - GROUP <= x1
    at = x0
    for number in SOUTH_LINE:
        w, h, d = turned(number, AS_BUILT)
        assert SOUTH + d <= z1 + 1e-6, number
        n = parts()[number]["count"]
        stock = [[at + w / 2 + k * (w + PIECE), BED, SOUTH + d / 2] for k in range(n)]
        lean = dict(lean=r(BED + LEANS[number])) if number in LEANS else {}
        out.append(place(number, "chest_rack_a", "south", stock, AS_BUILT, "bearers", bearers=[r(-w * .3), r(w * .3)], **lean))
        at += n * w + (n - 1) * PIECE + GROUP
    # The rail halves are the hoist's. Only south of the row's east end has it room to stand.
    w, h, d = turned("CH-231", AS_BUILT)
    xs = [x1 - .10 - w / 2 - k * (w + PIECE) for k in range(parts()["CH-231"]["count"])]
    assert at <= min(xs) - w / 2 and min(xs) - .45 > BACKPACK_EAST, "the hoist's way in"
    out.append(place("CH-231", "chest_rack_a", "south", [[x, LOW_BED, SOUTH + d / 2] for x in xs], AS_BUILT, "bearers", bearers=[r(-w * .3), r(w * .3)], lean=r(LOW_BED + LEANS["CH-231"])))
    return out


def rack_b1():
    x0, x1, z0, z1 = RACKS["chest_rack_b1"]
    middle = sum(HOIST_BAY) / 2
    out = []
    for number, bed in (("CH-107", BED), ("CH-363", UPPER)):
        w, h, d = turned(number, ALONG)
        z = z0 + .03 + d / 2
        assert w <= HOIST_BAY[1] - HOIST_BAY[0] - .15 and z - z0 <= .85, number
        out.append(place(number, "chest_rack_b1", "north", pile(number, middle, z, h, bed), ALONG, "bearers" if bed == BED else "deck", bearers=[-.35, .35]))
    assert UPPER - .10 - (BED + 2 * .08 + PLY) >= .75, "a sling and its lift over the rear feet"
    slots = {}
    for k, number in enumerate(SLOTS):
        slots.setdefault(number, []).append(HOIST_BAY[0] - .02 - SLOT * (k + .5))
    assert slots[SLOTS[-1]][0] - SLOT / 2 >= x0 - 1e-6
    for number, xs in slots.items():
        x, y, z = parts()[number]["size"]
        # Plates that lie as built stand here on their long edge, their length into the rack.
        turn = AS_BUILT if x < y else ALONG if z < y else [0, 0, 90] if z >= x else [90, 90, 0]
        w, h, d = {(0, 0, 0): (x, y, z), (0, 90, 0): (z, y, x), (0, 0, 90): (y, x, z), (90, 90, 0): (y, z, x)}[tuple(turn)]
        assert w <= .05 and d <= z1 - z0, number
        row = place(number, "chest_rack_b1", "north", [[v, SLOT_BED, z0 + min(.03, (z1 - z0 - d) / 2) + d / 2] for v in xs], turn, "slot")
        row["size"] = [r(w), r(h), r(d)]
        out.append(row)
    return out


def rack_b2():
    x0, x1, z0, z1 = RACKS["chest_rack_b2"]
    out, at = [], x0
    for front, behind, bearers in (("CH-354", ["CH-127"], [-.42, .42]), ("CH-355", ["CH-241-L", "CH-241-R"], [-.30, .30])):
        wide = max(turned(n, t)[0] for n, t in [(front, ALONG if front == "CH-354" else AS_BUILT)] + [(b, AS_BUILT if b == "CH-127" else ALONG) for b in behind])
        x = at + wide / 2
        w, h, d = turned(front, ALONG if front == "CH-354" else AS_BUILT)
        out.append(place(front, "chest_rack_b2", "north", [[x, BED, z0 + d / 2]], ALONG if front == "CH-354" else AS_BUILT, "bearers", bearers=bearers))
        z = z0 + d + PIECE
        for number in behind:
            turn = AS_BUILT if number == "CH-127" else ALONG
            w, h, d = turned(number, turn)
            out.append(place(number, "chest_rack_b2", "south", [[x, BED, z + d / 2]], turn, "bearers", bearers=[-.42, .42] if number == "CH-127" else [-.70, .70],
                             # One band lies behind the other: each is taken at its own card.
                             **({} if number == "CH-127" else dict(aside=-.32 if number.endswith("L") else .32))))
            z += d + PIECE
        assert z - PIECE <= z1 + 1e-3, front
        at += wide + GROUP
    assert at - GROUP <= x1 + 1e-6
    return out


def rows():
    places = row_a() + rack_b1() + rack_b2()
    assert sorted(p["number"] for p in places) == sorted(parts()), "every number once"
    for a in places:   # nothing overlaps, and all of it is over its rack
        for at in a["stock"]:
            x0, x1, z0, z1 = RACKS[a["rack"]]
            assert x0 - 2e-3 <= at[0] - a["size"][0] / 2 and at[0] + a["size"][0] / 2 <= x1 + 2e-3 and z0 - 2e-3 <= at[2] - a["size"][2] / 2 and at[2] + a["size"][2] / 2 <= z1 + 2e-3, a["number"]
            for b in places:
                for other in b["stock"]:
                    if at is not other:
                        assert any(abs(at[i] + (a["size"][1] / 2 if i == 1 else 0) - other[i] - (b["size"][1] / 2 if i == 1 else 0)) >= (a["size"][i] + b["size"][i]) / 2 - 1e-3 for i in range(3)), (a["number"], b["number"])
    racks = [dict(id=key, bounds=bounds) for key, bounds in RACKS.items()]
    return dict(racks=racks, hoist_bay=list(HOIST_BAY), slot=SLOT, slots=len(SLOTS), rail_z=RAIL_Z, places=places)


def trestles():
    """The pair of build trestles where they wait, their timbers across them and their shoes on the lower beams."""
    z = [t[1] for t in TRESTLES]
    return dict(trestles=TRESTLES, solids=TRESTLE_SOLIDS, timbers=[[x, 1.0, r(sum(z) / 2)] for x in TIMBERS_X],
                shoes=[[r(x + dx), .45, tz, 0 if dx < 0 else 180] for x, tz in TRESTLES for dx in SHOES_X])


def footprints():
    """{unit: [x0, x1, z0, z1]} for the zone check."""
    x, z = TRESTLES[0]
    return {**RACKS, "chest_trestles": [x - .5, x + .5, z - .3, TRESTLES[1][1] + .3]}


if __name__ == "__main__":
    for p in rows()["places"]:
        print(p["number"], p["rack"][-2:], p["facing"], p["size"], p["turn"], p["stock"])
