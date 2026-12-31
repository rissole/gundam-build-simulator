"""Where the chest's largest pieces and its build trestles wait on the open floor.

Four low racks, bolted into one L in the assembly stores' west half, hold what the plan leaves out of aisle 6 (`floor` in
chest-parts.json: 29 numbers, 45 pieces; W8-handoff.md has the reasons, CP6-handoff.md those of the band floors and lifting posts). A crane or hoist piece lies
or stands the way it is lifted, one level, open above; what hands and the trolley take stands on edge
in slots. `author_workshop_blockout.py` writes `rows()` into the layout, `scripts/chest_racks.gd`
draws the steel from it and puts the stock on it.

A rack is written in its own axes, x along it and z into it from its front. Row A's are the hall's;
the others are turned a quarter: their x is the hall's z, their z the hall's -x, their front faces east.
"""
import json
import math
from functools import lru_cache

import chest_storage
import armour_stock

# Temporary hoist eyes, relative to the stock centre in the horizontal plane.
# The ring's middle is air. Both eyes sit on the long outer web.
# The chin hangs by its sloping front rim, clear of the middle web.
HOIST_CENTRES = {"CH-929": (.38, 0), "CH-908-R": (-.29, -.42), "CH-908-L": (.29, -.42)}
HOIST_HEIGHTS = {"CH-908-R": .19, "CH-908-L": .19}

# Keep the platform hanger 20 mm above the floor on these two low pickups.
NECK_RISE = {"CH-354": .08, "CH-355": .07}
BED = .28          # the underside of what lies on bearers
LOW_BED = .20      # of the tall rail halves, on rubber on the skid itself: the hoist lifts them by the top
GROUP = .12        # between two numbers
PIECE = .10        # between two pieces of one number, and between lines
PLY = .04          # between two plates of a pair
SLOT = .185        # pitch of B1's slots
SLOT_BED = .22     # the underside of what stands in one
WALK = .75
LIES = [-90, 0, 0]  # the beam: its open back up
ALONG, AS_BUILT = [0, 90, 0], [0, 0, 0]

# x0, x1, z0, z1 of each rack in its own axes, and its turn. North to south B1, B2, C, then A across their end.
RACKS = {
    "chest_rack_b1": [23.93, 26.82, 10.05, 11.50],
    "chest_rack_b2": [26.84, 30.27, 10.05, 11.65],
    "chest_rack_c": [30.29, 33.17, 10.05, 11.65],
    "chest_rack_c2": [23.62, 33.17, 5.18, 6.18],
    "chest_rack_c1": [23.62, 33.17, 4.18, 5.16],
    "chest_rack_a": [-11.65, -4.20, 33.19, 34.18],
}
TURN = {"chest_rack_c2": -90, "chest_rack_c1": -90, "chest_rack_a": 0, "chest_rack_b1": -90, "chest_rack_b2": -90, "chest_rack_c": -90}
# Racks of two lines: the rail between them, which the tall pieces stand against.
RAILS = {"chest_rack_a": 33.685, "chest_rack_c": 10.465}
LEAN = .05         # a tall piece's face from the middle of its rail
# Where a rack is bolted to the next one: the middle of the gap, the flange's middle and its bolts (z).
JOINS = {
         "chest_rack_c1": [[33.18, 4.67, 4.70], [33.18, 5.08, 5.10]],
         "chest_rack_b1": [[26.83, 10.13, 10.17], [26.83, 10.81, 10.86]],
         "chest_rack_b2": [[30.28, 10.13, 10.17], [30.28, 11.57, 11.53]],
         "chest_rack_c": [[33.18, 10.13, 10.17], [33.18, 10.505, 10.545], [33.18, 11.57, 11.53]]}
FLOORS_AT = -11.6  # the band floors lie in the corner west of it, open above
# Behind the floors the lifting posts stand, each on its shoulder between two bearers, its stem hanging down between
# them; so far apart that no bearer meets one of the floors'.
POSTS_AT, POSTS_LINE, STEM = [-11.5, -11.16, -10.845, -10.53], 33.55, .20
A_FRONT = -10.0    # row A's front line begins beside rack C, whose end stands against the row
# The back plates stand on the open aisle, for the floor hoist; the crane takes the other two from behind rack C2.
FRONT_LINE = [("CH-227", AS_BUILT), ("CH-221", LIES), ("CH-211", AS_BUILT)]
# The spine first, west of the backpack's stand: its rider hangs over the walkway south of the row.
BACK_LINE = ["CH-131", "CH-132", "CH-205-L", "CH-205-R", "CH-206-L", "CH-206-R", "CH-356", "CH-202"]
# A module, or its rider, taken low and straight off its stand crosses these: nothing stands higher there.
LOW_RIDES = [((-7.86, -4.20, 33.19, 34.18), 1.04)]
PAIRS = {"CH-107", "CH-244"}   # one on top of the other
# One behind the other on long bearers, so nothing lies between them on the crane's way up. The second
# (`about`) lies half a turn round, as it goes on the chest lift.
BESIDE = {"CH-101", "CH-102"}
CLOSE = .04        # between those two
# On edge one behind the other, each between a toe and a post on every bearer: how high the posts are and
# how far apart the pieces, so that the hoist has the front one's eyes and then the rear one's. The second
# goes in turned over about its own z, and stands here so.
STAYS = {"CH-227": (.30, .16)}
TOE = .06          # the front one's face behind the rack's edge
# What the crane's own trips take (author_chest_build.py), in the order the pieces lie: those aren't stock.
TRIPS = {"CH-101": ["side_beam_1", "side_beam_2"], "CH-102": ["cross_beam_1", "cross_beam_2"],
         "CH-131": ["spine_block_1", "spine_block_2", "spine_block_3", "spine_block_4"], "CH-132": ["spine_head_1", "spine_head_2"], "CH-127": ["front_floor"],
         "CH-202": ["header_1", "header_2"], "CH-205-R": ["rear_fork_1"], "CH-205-L": ["rear_fork_2"], "CH-211": ["spine_foot"],
         "CH-221": ["beam_channel"], "CH-244": ["band_floor_1", "band_floor_2"], "CH-241-R": ["band_rack_r"], "CH-241-L": ["band_rack_l"], "CH-206-R": ["front_rib_1"], "CH-206-L": ["front_rib_2"], "CH-261": ["post_1", "post_2", "post_3", "post_4"],
         "CH-354": ["top_plate"], "CH-355": ["neck_flange"], "CH-356": ["neck_spoke"], "CH-152": ["cradle_front", "cradle_rear"]}
LEANS = {"CH-205-L": .72, "CH-205-R": .72, "CH-206-L": .72, "CH-206-R": .72, "CH-231": 1.30}  # the rail's height over the bed
HOIST_BAY = (23.93, 25.32)
UPPER = 1.38       # the bottom plate's underside: a sling and a lift clear over the feet below it
# B1's slots from the hoist bay on; the first two are the hoist's.
SLOTS = ["CH-367-L", "CH-367-R", "CH-105", "CH-105", "CH-137", "CH-137", "CH-134", "CH-364"]

# The neck's trestles wait behind B1, in the racks' turned axes, their shoes on the floor beside them.
GEAR = dict(id="chest_gear", bounds=[24.0, 26.80, 11.54, 12.54], turn=-90)
TRESTLES, SHOES = [[24.30, 12.04], [24.94, 12.04], [25.58, 12.04], [26.22, 12.04]], [[26.59, 11.76], [26.59, 11.94], [26.59, 12.12], [26.59, 12.30]]
# x0, x1, y0, y1, z0, z1 in a trestle's frame (design/game/rig-redesign/chest_machines.py): beams, legs and feet.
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
        out[number] = dict(kind=kind, count=count[number], size=[hi[i] - lo[i] for i in range(3)], foot=[(lo[0] + hi[0]) / 2, lo[1], (lo[2] + hi[2]) / 2],
                           lies=[(lo[0] + hi[0]) / 2, lo[2], -(lo[1] + hi[1]) / 2],  # the same with its front down
                           carry=data["parts"][kind]["carry"])
    return out


def turned(number, turn):
    x, y, z = parts()[number]["size"]
    return (x, z, y) if turn == LIES else (z, y, x) if turn == ALONG else (x, y, z)


def place(number, rack, facing, stock, turn, bed, **extra):
    part = parts()[number]
    assert len(stock) == part["count"], (number, "a place for every piece")
    extra.update(dict(trips=TRIPS[number]) if number in TRIPS else {})
    return dict(number=number, kind=part["kind"], rack=rack, facing=facing, size=[r(v) for v in turned(number, turn)], turn=turn,
                stock=[[r(v) for v in at] for at in stock], bed=bed, **extra)


def pile(number, x, z, height, bed=BED):
    """A pair lies one on the other; the upper one is taken first."""
    return [[x, bed + n * (height + PLY), z] for n in reversed(range(parts()[number]["count"]))]


def row(rack, numbers, at, back, **extra):
    """Pieces one after another along the back or front of a rack of two lines. The tall ones stand against its rail."""
    x0, x1, z0, z1 = RACKS[rack]
    out, side = [], 1 if back else -1
    for number, turn in numbers:
        w, h, d = turned(number, turn)
        n = 1 if number in PAIRS | BESIDE or number in STAYS else parts()[number]["count"]
        tall = number in LEANS
        # The beam and all of row A's back line stand by the walkway or the rail, the rest amid their line.
        edge = z1 if back else z0
        z = RAILS[rack]+side*(LEAN+d/2) if tall or (rack, back) == ("chest_rack_a", True) else z0+d/2 if number == "CH-221" else edge-side*(.03+d/2)
        assert abs(edge-RAILS[rack])-LEAN >= d-1e-6, number
        if number in STAYS:
            z = edge-side*(TOE+d/2)
            assert abs(edge-RAILS[rack])-LEAN >= TOE+2*d+STAYS[number][1]+.05, number
        xs = [at+w/2+k*(w+PIECE) for k in range(n)]
        bed = LOW_BED if number == "CH-231" else BED
        # The strap goes round the beam two metres apart, outside its bearers.
        bearers = [-.65, .65] if number == "CH-221" else [r(-w*.3), r(w*.3)]
        more = dict(lean=r(bed+LEANS[number])) if tall else dict(about=1) if number in BESIDE else dict(stays=STAYS[number][0], over=1) if number in STAYS else {}
        stock = pile(number, xs[0], z, h) if number in PAIRS else [[xs[0], bed, z-side*k*(d+(CLOSE if number in BESIDE else STAYS[number][1]))] for k in range(2)] if number in BESIDE or number in STAYS else [[x, bed, z] for x in xs]
        out.append(place(number, rack, "back" if back else "front", stock, turn, "bearers", bearers=bearers, **more))
        at += n*w+(n-1)*PIECE+GROUP
    assert at-GROUP <= x1+1e-6, (rack, "longer than its rack")
    return out


def posts():
    return place("CH-261", "chest_rack_a", "front", [[x, BED-STEM, POSTS_LINE] for x in POSTS_AT], AS_BUILT, "bearers", bearers=[-.06, .06], hangs=STEM, aside=-.25)


def row_a():
    return row("chest_rack_a", [("CH-244", ALONG)], FLOORS_AT, False)+[posts()]+row("chest_rack_a", FRONT_LINE, A_FRONT, False)+row("chest_rack_a", [(n, AS_BUILT) for n in BACK_LINE], RACKS["chest_rack_a"][0]+.03, True)


def rack_c():
    """The rail halves, for the hoist, and the two long pairs. The hoist's ground is the floor east of them."""
    x0, x1, z0, z1 = RACKS["chest_rack_c"]
    wide = turned("CH-102", AS_BUILT)[0]
    return row("chest_rack_c", [("CH-231", AS_BUILT), ("CH-101", ALONG)], x0+.10, False)+row("chest_rack_c", [("CH-102", AS_BUILT)], (x0+x1-wide)/2, True)


def rack_b1():
    x0, x1, z0, z1 = RACKS["chest_rack_b1"]
    middle = sum(HOIST_BAY) / 2
    out = []
    for number, bed in (("CH-107", BED), ("CH-363", UPPER)):
        w, h, d = turned(number, ALONG)
        z = z0 + .03 + d / 2
        assert w <= HOIST_BAY[1] - HOIST_BAY[0] - .15 and z - z0 <= .85, number
        # The second rear foot goes in turned over about its own length, and lies as it will hang.
        over = dict(over=1) if number == "CH-107" else {}
        out.append(place(number, "chest_rack_b1", "front", pile(number, middle, z, h, bed), ALONG, "bearers" if bed == BED else "deck", bearers=[-.35, .35], **over))
    assert UPPER - .10 - (BED + 2 * .08 + PLY) >= .75, "a sling and its lift over the rear feet"
    slots = {}
    for k, number in enumerate(SLOTS):
        slots.setdefault(number, []).append(HOIST_BAY[1] + .02 + SLOT * (k + .5))
    assert slots[SLOTS[-1]][-1] + SLOT / 2 <= x1 + 1e-6
    for number, xs in slots.items():
        x, y, z = parts()[number]["size"]
        # Plates that lie as built stand here on their long edge, their length into the rack.
        turn = AS_BUILT if x < y else ALONG if z < y else [0, 0, 90] if z >= x else [90, 90, 0]
        w, h, d = {(0, 0, 0): (x, y, z), (0, 90, 0): (z, y, x), (0, 0, 90): (y, x, z), (90, 90, 0): (y, z, x)}[tuple(turn)]
        assert w <= .05 and d <= z1 - z0, number
        row = place(number, "chest_rack_b1", "front", [[v, SLOT_BED, z0 + min(.03, (z1 - z0 - d) / 2) + d / 2] for v in xs], turn, "slot")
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
        out.append(place(front, "chest_rack_b2", "front", [[x, BED + NECK_RISE[front], z0 + d / 2]], ALONG if front == "CH-354" else AS_BUILT, "bearers", bearers=bearers))
        z = z0 + d + PIECE
        for number in behind:
            turn = AS_BUILT if number == "CH-127" else ALONG
            w, h, d = turned(number, turn)
            out.append(place(number, "chest_rack_b2", "back", [[x, BED, z + d / 2]], turn, "bearers", bearers=[-.42, .42] if number == "CH-127" else [-.70, .70],
                             # One band lies behind the other: each is taken at its own card.
                             **({} if number == "CH-127" else dict(aside=-.32 if number.endswith("L") else .32))))
            z += d + PIECE
        assert z - PIECE <= z1 + 1e-3, front
        at += wide + GROUP
    assert at - GROUP <= x1 + 1e-6
    return out


def lies(number):
    """Where a number's own frame stands in the hall, piece by piece, the next to go first: [position, turn about y]."""
    row = next(p for p in rows()["places"] if p["number"] == number)
    lying = row["turn"] == LIES
    assert (lying or row["turn"][0] == row["turn"][2] == 0) and "over" not in row, number
    out = []
    for k, (x, y, z) in enumerate(row["stock"]):
        turn = TURN[row["rack"]]
        x, z = (x, z) if turn == 0 else (-z, x)
        yaw = turn + row["turn"][1] + (180 if row.get("about") == k else 0)
        # Its solid's middle and underside stand there; its frame lies this far from them.
        a, (mx, my, mz) = math.radians(yaw), parts()[number]["lies" if lying else "foot"]
        out.append([[r(x-mx*math.cos(a)-mz*math.sin(a)), r(y-my), r(z+mx*math.sin(a)-mz*math.cos(a))], yaw])
    return out


def hall(rack, box):
    """A rectangle of a rack's own axes on the hall's floor."""
    return list(box) if TURN[rack] == 0 else [r(-box[3]), r(-box[2]), box[0], box[1]]


def shoulder_row():
    """C1 returns north from row A. Only low stock below the chest delivery.
    The front armour stands against its north end, so all that hands take has its front south of that."""
    rack = "chest_rack_c1"
    out = []
    for number, at, angle in [("CH-802-R", 27.61, -90), ("CH-802-L", 28.87, 90),
                              ("CH-816", 29.85, -90)]:
        x, y, z = parts()[number]["size"]
        arm = .40 if z > 1 else .18
        flat = place(number, rack, "front", pile(number, at, 4.25+y/2, x),
                     [0, 90, angle], "bearers", bearers=[-arm, arm])
        flat["size"] = [z, x, y]
        out.append(flat)
    # On edge from here to row A, each in a slot as wide as it needs.
    at = 30.16
    for number in ("CH-803", "R-732", "OR-754", "CH-825", "CH-808"):
        x, y, z = parts()[number]["size"]
        ring = number in ("R-732", "OR-754", "CH-825")
        tilt = number == "CH-803"
        pitch = .30 if ring else .166
        count = parts()[number]["count"]
        slot = place(number, rack, "front", [[at+(j+.5)*pitch, SLOT_BED, 4.23+z/2 if ring else 4.22+(y if tilt else z)/2] for j in range(count)],
                     [0, 0, 90] if ring else [90, 0, 0] if tilt else AS_BUILT, "slot", pitch=pitch)
        if ring or tilt:
            slot["size"] = [y, x, z] if ring else [x, z, y]
        out.append(slot)
        at += count*pitch
    assert at <= RACKS[rack][1] - .05, (rack, at)
    # Stand on the same two bearers as each shoulder plate, behind the plate.
    if "CH-152" in parts():
        out.append(place("CH-152", rack, "back", [[x, BED, 5.065] for x in (27.61, 28.87)],
                         [0, 180, 0], "bearers", bearers=[-.40, .40]))
    return out


def socket_row():
    """The west face behind C1. Rotate the pitched cups back to level.
    Use the extent of the turned vertices, since turning the box around
    a curved petal would leave it floating over its pads.
    """
    result = []
    x = 23.64
    for number, turn, size, spacing, pad in [
            ("CH-811", [0, -90, -15], [.930, .141, .930], .96, .30),
            ("CH-812", [0, 0, -15], [.364, .370, .604], .395, .113),
            ("CH-813", [0, 90, -15], [.364, .370, .604], .395, .113),
            ("CH-805", [0, -90, 90], [.55, .14, .57], .60, .18)]:
        count = parts()[number]["count"]
        stock = [[x + (i + .5)*spacing, BED, 6.15-size[2]/2] for i in range(count)]
        row = place(number, "chest_rack_c2", "back", stock, turn, "bearers", bearers=[-pad, pad])
        if number == "CH-805":
            row["trips"] = ["socket_saddle","left_socket_saddle"]
        if number == "CH-811":
            # Clear the 120 mm magnet on the first rim, leaving 6 mm to the back petal.
            row["stock"][1][0] += .024
            row["trips"] = ["socket_rim","left_socket_rim"]
        row.update(size=size, mesh_bounds=True)
        result.append(row)
        x += count*spacing
    return result


def halves():
    return [place("CH-841","chest_rack_c2","back",[[30.39+i*.78,BED,5.68] for i in range(4)],
                  LIES,"bearers",bearers=[-.16,.16],trips=["socket_half_1","socket_half_2","left_socket_half_1","left_socket_half_2"])]


PAIR, THIN = .10, .05   # two thin plates of one number stand this close: one card is for both

# Returns on the same chest skids. The cut sheets stand on their thin
# edge. Horizontal lifts share a pair of bearers in reverse build order.
ARMOUR_ROWS = {
    # The front's plates and all long strips stand along the west wall, from the crane column to the fire point: the walkway
    # before them is the one to the trestles, nearest the front's rolling stand.
    "armour_faces": [19.42, 23.25, 12.70, 13.76],
    "armour_strips": [23.27, 26.99, 13.365, 13.76],
    # The back's at the south wall, east of the roof's aisle: the floor hoist comes out of the roof's rack there.
    "armour_backs": [-1.27, 2.24, 37.735, 38.77],
    # These two stand against the west wall by the entrance, from the crane column on. South of row A they stood where the crane's rider
    # hangs for every load of that row, and hid the rear lifting posts.
    "armour_belly": [4.45, 7.81, 13.05, 13.83],
    "armour_covers": [1.43, 4.445, 12.775, 13.83],
    # The crane's three only. What hands take can't stand here: the wall column leaves 330 mm.
    "armour_webs": [27.58, 28.72, 11.67, 12.82],
    # The brow plates obstructed the turn out of C1. Store them
    # beside the cheek stands, with the long strip across the gap
    # behind the hangar spawn. Leave the east face for the hoist.
    "armour_front": [1.25, 4.45, 3.67, 5.71],
    "armour_crossbar": [-8.73, -5.73, 3.64, 4.01],
    # It ends 860 mm before the south wall: the way in to the engines' hand rack and round the backpack.
    "armour_roof": [34.20, 37.99, 3.28, 4.99],
}
RACKS.update(ARMOUR_ROWS)
TURN.update(dict.fromkeys(ARMOUR_ROWS, -90))
TURN["armour_backs"] = TURN["armour_crossbar"] = 0
JOINS["armour_faces"] = [[23.26, 13.42, 13.45], [23.26, 13.68, 13.65]]
# A tie from the rack's back rail to the wall column behind it: x, and the column's face (z).
TIES = {"armour_webs": [[28.30, 13.15]]}
ZONE = {"armour_faces": "entrance", "armour_front": "stores", "armour_crossbar": "stores",
        "armour_belly": "entrance", "armour_covers": "entrance"}  # the others stand in the assembly stores


def armour_rows():
    out = []

    def stack(rack, x, z, names, turn=AS_BUILT):
        # Thin sheets use rubber interleaves. The thicker blocks for
        # folded plates would leave packing in the thin sheets' lift path.
        spacer = .003 if "995-L" in names or "919-E" in names else PLY
        base = BED
        for i, short in reversed(list(enumerate(names))):
            number = "CH-" + short
            attitude = [0, 90, 90] if short.startswith("995") else AS_BUILT if short == "929" else turn
            w, h, d = turned(number, attitude)
            if short.startswith("995"): w, h, d = d, w, h
            stock = pile(number, x, z, h, base)
            if short == "919-B":
                stock = [[x+side*.14, base, z] for side in (1, -1)]
            pads = min(.30, w*.3)
            row = place(number, rack, "front", stock, attitude, "bearers", bearers=[-pads, pads],
                        aside=(i-(len(names)-1)/2)*.24, packing=spacer if base > BED else 0)
            row["size"] = [w, h, d]
            if short in ("902-C", "929"):
                row["over"] = 1
            out.append(row)
            base = stock[0][1]+h+spacer

    stack("armour_front", 2.00, 4.27, ["908-R", "917-R"])
    stack("armour_front", 3.62, 4.27, ["908-L", "917-L"])
    stack("armour_crossbar", -7.23, 3.825, ["922"])
    stack("armour_front", 2.03, 5.21, ["932-A", "995-R", "995-L"])
    # The hoist rolls straight out before each: south of the engines' cart, north of the back's rack. The rubber's eyes
    # are 380 mm either side of its middle, so it lies between the other two.
    stack("armour_roof", 34.96, 4.14, ["930-R", "930-L", "931-R", "931-L"], ALONG)
    stack("armour_roof", 36.12, 4.14, ["902-C", "929"], ALONG)
    stack("armour_roof", 37.36, 4.14, ["919-A", "919-C", "919-E", "933-D"])

    def web(short, rack, x, face="front", least=.166):
        """Stands one of the front's plates in its slots from x on; returns where the next one starts."""
        number = "CH-"+short
        w, h, d = parts()[number]["size"]
        turn = AS_BUILT
        if short in ("902-A", "902-B", "919-D"):
            turn, w, h = [0, 0, 90], h, w
        elif short.startswith(("913", "914")):
            turn, w, h, d = [0, 90, 90], d, w, h
        elif short in ("903", "906-H"):
            turn, w, d = ALONG, d, w
        pitch = max(w+.031, least)
        step = PAIR if rack == "armour_faces" and w <= THIN else pitch
        _, _, z0, z1 = RACKS[rack]
        z = z0+.03+d/2 if face == "front" else z1-.03-d/2
        count = parts()[number]["count"]
        row = place(number, rack, face, [[x+pitch/2+i*step, SLOT_BED, z] for i in range(count)], turn, "slot", pitch=step)
        row["size"] = [w, h, d]
        out.append(row)
        return x+pitch+step*(count-1)

    x = 27.60
    for short in ("901", "903", "905"):
        x = web(short, "armour_webs", x, "back", .184)
    x = 19.445
    for short in "902-A 902-B 906-H 913-R 913-L 914-R 914-L 912-R 912-L".split():
        x = web(short, "armour_faces", x)
    assert x <= RACKS["armour_faces"][1], ("armour_faces", x)
    # The low ones stand on C1, between the test ball and the shoulder plates.
    x = 24.44
    for short in "909-R 909-L 910-R 910-L 911-R 911-L".split():
        x = web(short, "chest_rack_c1", x)
    assert x <= 27.0, ("chest_rack_c1", x)
    # Two returns, level with the roof and the side of A. End-on sheets
    # share the existing slot beds. Keep the tags along the accessible edge.
    for rack, names, face in (("armour_strips", armour_stock.STRIPS + armour_stock.BELLY[-2:] + armour_stock.BACKS[:1], "front"),
                              ("armour_backs", ["CH-919-B", "CH-919-D"] + armour_stock.BACKS[1:], "front"),
                              ("armour_belly", armour_stock.BELLY[:8] + ["CH-933-A", "CH-686", "CH-687", "CH-827-R", "CH-827-L"], "front"),  # the last two: the engines' rack shuts the end of C1
                              ("armour_covers", armour_stock.BELLY[8:-2] + ["CH-605", "CH-606", "CH-622"], "front")):
        x, end, near, far = RACKS[rack]
        x += .025
        for number in names:
            part = parts()[number]
            w, d, h = sorted(part["size"])
            turn = next(angles for angles, basis in chest_storage.core_storage.axis_turns()
                        if [sum(abs(a)*b for a,b in zip(row,part["size"])) for row in basis] == [w,h,d])
            # The tunnel's walls hang on the hoist: they stand as built, their eyes up, its arm between them and the aisle.
            if number == "CH-919-B":
                turn = AS_BUILT
            pitch = .20 if number == "CH-919-B" else max(w+.031, .166)
            toe = .005 if rack == "armour_strips" else .03
            z = near+toe+d/2 if face == "front" else far-.03-d/2
            step = PAIR if rack == "armour_strips" and w <= THIN else pitch
            stock = [[x+pitch/2+i*step, SLOT_BED, z] for i in range(part["count"])]
            row = place(number, rack, face, stock, turn, "slot", pitch=step)
            row["size"] = [w,h,d]
            out.append(row)
            x += pitch+step*(len(stock)-1)
        assert x <= end, (rack, x, end)
    return out


def rows():
    places = row_a() + rack_b1() + rack_b2() + rack_c() + shoulder_row() + socket_row() + halves() + armour_rows()
    assert sorted(p["number"] for p in places) == sorted(parts()), "every number once"
    for a in places:   # nothing overlaps, and all of it is over its rack
        for at in a["stock"]:
            x0, x1, z0, z1 = RACKS[a["rack"]]
            assert x0 - 2e-3 <= at[0] - a["size"][0] / 2 and at[0] + a["size"][0] / 2 <= x1 + 2e-3 and z0 - 2e-3 <= at[2] - a["size"][2] / 2 and at[2] + a["size"][2] / 2 <= z1 + 2e-3, a["number"]
            for b in places:
                for other in b["stock"]:
                    if at is not other and a["rack"] == b["rack"]:
                        assert any(abs(at[i] + (a["size"][1] / 2 if i == 1 else 0) - other[i] - (b["size"][1] / 2 if i == 1 else 0)) >= (a["size"][i] + b["size"][i]) / 2 - 1e-3 for i in range(3)), (a["number"], b["number"])
        for at in a["stock"]:
            box = hall(a["rack"], [at[0]-a["size"][0]/2, at[0]+a["size"][0]/2, at[2]-a["size"][2]/2, at[2]+a["size"][2]/2])
            for (q0, q1, q2, q3), low in LOW_RIDES:
                assert at[1]+a["size"][1] <= low or box[1] <= q0 or box[0] >= q1 or box[3] <= q2 or box[2] >= q3, (a["number"], "under a low ride")
    racks = [dict(id=key, bounds=bounds, turn=TURN[key], **(dict(rail_z=RAILS[key]) if key in RAILS else {}), joins=JOINS.get(key, []), **(dict(ties=TIES[key]) if key in TIES else {})) for key, bounds in RACKS.items()]
    return dict(racks=racks, hoist_bay=list(HOIST_BAY), hoops=[r(HOIST_BAY[1]+.02+SLOT*k) for k in range(len(SLOTS)+1)], places=places)


def gear():
    """Where they lie until the neck: a rack without a frame."""
    return dict(GEAR, places=[dict(kind="wg-11", facing="back", bed="floor", turn=[0, 90, 0], size=[.6, 1.0, 1.0], stock=[[x, 0, z] for x, z in TRESTLES]),
                              dict(kind="wg-10", facing="back", bed="floor", turn=[0, 0, 0], size=[.10, .20, .16], stock=[[x, .08, z] for x, z in SHOES])])


def footprints():
    """{unit: [x0, x1, z0, z1]} for the zone check."""
    x0, x1, z0, z1 = GEAR["bounds"]
    return {**{key: hall(key, box) for key, box in RACKS.items()}, "chest_trestles": [-z1, -z0, x0, x1]}


if __name__ == "__main__":
    for p in rows()["places"]:
        print(p["number"], p["rack"][-2:], p["facing"], p["size"], p["turn"], p["stock"])
