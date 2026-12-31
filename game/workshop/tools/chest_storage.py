"""Where the chest's loose parts stand: aisle 6, the hardware bank and one spare drawer.

The Workshop lead's plan (design/game/workshop-upper-body/aisle-6.json, written by plan.py) says
which bay holds which number, for the whole chest; only what assets/chest/chest-parts.json holds is
stocked, the other places wait. `author_workshop_blockout.py` builds the shelves from here, with the
kinds of furniture and the way a part stands from core_storage.py.

The largest pieces stand on the open floor (`floor`): chest_racks.py gives them their racks.
"""
import json
from functools import lru_cache

import core_storage
import chest_intake

PLAN = core_storage.ASSETS.parents[2] / "design/game/workshop-upper-body/aisle-6.json"
COLOUR = "#b39a56"
# New drawers in the hardware bank, by the size the plan gives each number (homes.csv).
BANK = dict(large=["H-20060", "H-24100"], medium=["H-06016", "H-06020", "H-08030", "H-10020", "H-10025", "H-10040", "H-16060"], small=["W-16", "W-20"])


# What the plan's boxes let in and the kit's shelves don't: this many stand there, not all four.
FEW = {"CH-111": 2, "CH-201": 2, "CH-821": 3}
# These the floor hoist takes off their shelf by the top: they stand upright.
PLUMB = {"CH-111"}


@lru_cache(None)
def data():
    stock = json.loads((core_storage.ASSETS / "chest/chest-parts.json").read_text())
    chest_intake.stock_numbers(stock)
    return stock


COCKPIT_PINS = ["OR-050", "R-25", "D-16080", "D-20100"]
HEAD_BANK = ["C-12030", "D-12030", "H-06012", "H-10100", "L-08020"]


def head_places():
    return json.loads((core_storage.ASSETS / "head/stand-bays.json").read_text())


# Spare pitches beyond the power core stock. Keep the panels in pairs.
def bays_for(*groups):
    result = []
    for group in groups:
        kind, *numbers = group.split()
        row = [None if n == "-" else "CH-"+n for n in numbers]
        assert len(row) == len(core_storage.KINDS[kind][1]), group
        result.append((kind, row))
    return result


WEST_2 = bays_for("P 895-C", "P 895-A", "P 891-A")
EAST_2 = bays_for("P 335-R", "P 335-L", "P 323-R", "P 323-L", "L 892-A 892-B", "L 892-C 190",
                  "f 982-R 984-R 858 984-L 982-L")
WEST_3 = bays_for("t 337-R", "t 337-L", "T 865", "T 879-K", "s 981-R 981-L 343-R",
                  "s 983-R 983-L 343-L", "k 172 173 171 174 175 176")
# The finished intakes need two clear levels, away from the cockpit posts.
EAST_3 = bays_for("f 163 165 153 166 164", "f 157 155 158 167 168")
BACK_3 = bays_for("L - -", "g 154 336-A 336-B 336-C 337-A 322-A 345-L 345-R")
ENGINE_END = bays_for("t 988-R", "t 988-L", "f 990-R 873-R 887-D 873-L 990-L", "g 881-A 890-A 890-D 899-R 899-L 889-C 889-D 889-F")
BACK_1 = bays_for("s 989-R 989-L 879-C")
EXTRA = WEST_2 + EAST_2 + WEST_3 + EAST_3 + BACK_3 + ENGINE_END + BACK_1
DOCK_DRAWERS = {
    48: "CH-179 CH-180 CH-189 CH-184 H-08016",
    42: "CH-162 CH-169 CH-177 CH-178 CH-181",
    10: "CH-199-C CH-199-B CH-199-A CH-195 CH-198 CH-198-A CH-198-B CH-198-C CH-198-D CH-198-E",
    1: "CH-193-E CH-193-C CH-193-B CH-193-D D-16060 CH-156",
    38: "CH-159 CH-160 CH-161",
}
# Core door frame. The original aisle six allocation is occupied by the head.
# Use the free side of the cockpit aisle and the empty upright slots opposite.
FRAME_SMALL = """CH-328 CH-329 CH-332 CH-334 CH-340 CH-341 CH-342 CH-344 CH-346 CH-347 CH-348
    CH-349-G D-06022 L-08012 L-08030 L-08050 L-10025 L-10045 L-10060 L-10085 L-16090 CH-196"""
FRAME_MEDIUM = """CH-321 CH-322-B CH-324-A CH-327 CH-336-D CH-338 CH-339 CH-349-D CH-349-H
    CH-325 CH-326 CH-324-B"""
HATCH_HARDWARE = "H-12060 D-16042 H-10075 R-18 H-06080 D-06036 P-02016".split()
FRAME_SLOTS = bays_for("g 349-A 349-B 349-C 331 333 330 349-E 349-F")[0]
RELOCATED = {n for _, row in EXTRA+[FRAME_SLOTS] for n in row if n} | set(" ".join([
    *DOCK_DRAWERS.values(), FRAME_SMALL, FRAME_MEDIUM, *HATCH_HARDWARE,
    "CH-199 CH-185 CH-187 CH-186 CH-182 CH-188 CH-194 CH-192 CH-193 CH-193-F CH-191 CH-197 CH-151 R-120 CH-170 CH-183 N-10 H-10060 H-12080"]).split())


def plan_with_eye():
    """Overlay the live camera drawers on the longer-term aisle six plan."""
    plan = json.loads(PLAN.read_text())
    eye = json.loads((core_storage.ASSETS / "head/head-parts.json").read_text())
    # The cockpit now shares the eye's M8 nuts and spring rings.
    numbers = {p["family"] for p in eye["parts"].values()} | {"N-08", "R-10"}
    for bay in plan["bays"].values():
        for row in bay:
            row["families"] = [None if f in numbers or f in RELOCATED else f for f in row["families"]]
    # The camera fills the second cabinet. Keep the displaced cockpit
    # hardware together in the next small drawers in the same aisle.
    hardware = ["R-20", "OR-008", "OR-020", "P-03020", "D-06030"]
    source, target = (next(b["families"] for b in plan["bays"]["west"] if b["z"] == z)
                      for z in (-9.05, -11.45))
    for i, family in enumerate(hardware, 25):
        assert target[i] not in {p["part_id"] for p in data()["items"]}
        source[source.index(family)] = None
        target[i] = family
    # Keep the four displaced wheel and floor fittings with their cockpit parts.
    for family in COCKPIT_PINS:
        source[source.index(family)] = None
    for family in ("H-06030", "OR-150"):
        row = next(b["families"] for b in plan["bays"]["west"] if family in b["families"])
        row[row.index(family)] = None
    # The camera took the second cabinet. Keep the socket pins together in 3E.
    for number in ("D-40270",):
        source[source.index(number)] = None
    for bank in json.loads((core_storage.ASSETS / "head/drawers.json").read_text()):
        row = next(b for b in plan["bays"]["west"] if b["z"] == bank["z"])
        assert row["kind"] == bank["kind"]
        for i, f in enumerate(bank["families"]):
            if f:
                assert row["families"][i] == "OR-240" or row["families"][i] not in {p["part_id"] for p in data()["items"]}
                row["families"][i] = f
                numbers.remove(f)
    assert numbers == {n for _, _, _, n in head_places()} | set(HEAD_BANK) | {"HD-501", "HD-502", "HD-747", "HD-578-R", "HD-578-L"}
    # The neck now fills the first cabinet and one upright slot. Split the
    # unused double bay opposite into drawers and slots of the same width.
    east = plan["bays"]["east"]
    spare = east[9]
    assert spare["kind"] == "L" and not set(spare["families"]) & {p["part_id"] for p in data()["items"]}
    east[9:10] = [dict(kind=k, z=round(spare["z"] - .8*i, 2), first=0,
                       families=[None]*len(core_storage.KINDS[k][1])) for i, k in enumerate(("h", "w"))]
    # Dock hardware beside the neck. Keep the head drawers in the middle clear.
    drawers = east[9]["families"]
    for start, numbers in DOCK_DRAWERS.items():
        for index, family in enumerate(numbers.split(), start):
            assert drawers[index] is None
            drawers[index] = family
    # Stand the two roof ledges on end. The short chest plate fits
    # beside the front ribs in the split bay at the back.
    shelf = east[3]
    assert shelf["families"][0] == "CH-236"
    east[10]["families"][9] = "CH-236"
    east[3:4] = [dict(kind="t", z=round(shelf["z"]-.4*i, 2), first=0, families=[None]) for i in range(2)]
    # Five hatch fasteners share the cabinet with the small dock fittings.
    for i, family in zip((7, 8, 9, 28, 29), HATCH_HARDWARE[:5]):
        assert not drawers[i]
        drawers[i] = family
    return plan


@lru_cache(None)
def bays():
    """{side: [(kind, numbers)]} from the opening back; a number's second place stays empty."""
    plan = plan_with_eye()
    assert set(plan["bank"]) - set(data()["shared_kinds"]) == {f for size in BANK.values() for f in size}, "the plan's bank changed"
    out = {side: [(b["kind"], list(b["families"])) for b in plan["bays"][side]] for side in ("west", "east", "back")}
    # The plan keeps the M36 nut with the leg engines in aisle 1, which has no shelf for it yet.
    spare = out["west"][1][1]
    assert set(plan["elsewhere"]) == {"N-36"} and spare[21] is None
    spare[21] = "N-36"
    # The plan was drawn before the low plug screw: it takes the free place beside the other low screws.
    low = out["west"][0][1]; at = json.loads(PLAN.read_text())["bays"]["west"][0]["families"].index("L-06012") - 1
    assert low[at] is None
    low[at] = "L-12016"
    # N-24 shares the band drawer in aisle 2. Leave the planned duplicate front free.
    nut = next(fs for side in out.values() for _,fs in side if "N-24" in fs)
    nut[nut.index("N-24")] = None
    # The gap strips are 780 long and a shelf is open for 750: they stand in the empty tall bay instead.
    shelf, tall = out["back"][2][1], out["east"][8][1]
    assert tall == [None]
    shelf[shelf.index("CH-139")], tall[0] = None, "CH-139"
    live = {item["part_id"] for item in data()["items"]}
    for number in ("OR-010", "H-24200", "H-24300"):
        low[low.index(number)] = None
    for side, column, index, family in head_places():
        row = out[side][column][1]
        assert row[index] not in live and row[index] not in ("N-36", "L-12016")
        row[index] = family
        live.add(family)
    return out


def deep():
    """Aisle 6's new half, as the generator's DEEP_AISLES has it."""
    return dict(id="chest", title="Chest", codes="CH", colour=COLOUR, **bays())


def stocked():
    """The numbers with pieces in the game that have a place on these shelves."""
    placed = {f for side in bays().values() for _, fams in side for f in fams if f}
    placed.update(f for _, row in cockpit()+EAST+BACK+shoulder_bays()+EXTRA for f in row if f)
    eye = json.loads((core_storage.ASSETS / "head/head-parts.json").read_text())
    return sorted(placed & {i["part_id"] for i in data()["items"] + eye["items"]})


def shelved():
    rows = [v for side in bays().values() for v in side]
    head = json.loads((core_storage.ASSETS / "head/head-parts.json").read_text())
    families = {n for _, _, _, n in head_places()}
    poses = core_storage.shelved(data(), rows+cockpit()+EAST+BACK+shoulder_bays()+[bay for bay in EXTRA if bay not in EAST_3], set(stocked()) - families, FEW, PLUMB)
    # The top deck stops at 1.95 m. Allow the projecting flange below
    # the ceiling when choosing the side covers' lean.
    for family in ("CH-343-R", "CH-343-L"):
        size = data()["parts"][family.lower()]["collision_shapes"][0]["size"]
        poses[family] = core_storage.standing([1000*v for v in size], 1, (790, 550, 560))
    # Undo the lean of the seat back before turning the thin edge across the slot.
    for family in ("CH-715", "CH-735"):
        poses[family] = dict(rotation=[-15, 90, 0], lean=0, rail=None)
    # The box corners miss the actual backs at the height of the pad.
    # Offset the rubber face to the web or flange that rests against it.
    for family, mm in {"551": -3.7, "842": -6.6}.items():
        rail = poses["CH-"+family]["rail"]
        rail[1] = round(rail[1]+mm/1000, 4)
    stand = core_storage.shelved(head, rows, families)
    # The arch foot sets the box depth. At rail height the web sits
    # 16 mm farther forward, so bring the rubber up to the web.
    stand["HD-579"]["rail"][1] = -.036
    return poses | stand


# C1 is occupied by the shoulder. The opposite side of aisle four has
# four upright panel racks, two double bays and the pedal tray landing.
EAST = [("L", [None, None]), ("L", ["CH-575", "CH-559"]), ("L", ["CH-576", "CH-571-L"]),
        *[("P", [n]) for n in ("CH-552", "CH-557", "CH-573", "CH-574")]]
BACK = [("R", ["CH-502-R", None, "CH-502-L", None, None])]


@lru_cache(None)
def cockpit():
    """Keep the empty columns between the occupied bays in aisle four."""
    import csv
    columns = {}
    with PLAN.with_name("homes.csv").open() as homes:
        for row in csv.DictReader(homes):
            if row["aisle_side"] != "4W":
                continue
            kind = row["shelf"]
            z = float(row["front_z"])
            column = columns.setdefault(z, (kind, [None]*len(core_storage.KINDS[kind][1])))
            if row["part_no"].lower() in data()["parts"]:
                column[1][int(row["place_from"])-1] = row["part_no"]
    # Keep existing hardware in place. The second cabinet has free fronts.
    drawers = columns[-8.25][1]
    spare = columns[-9.05][1]
    assert not any(spare[34:41])
    spare[34:41], drawers[39:46] = drawers[39:46], [None]*7
    medium = columns[-10.65][1]
    assert medium[15] is None
    medium[15], medium[8] = medium[8], None
    assert medium[16] is None and spare[41] is None
    medium[16], spare[41] = "OR-150", "H-06030"
    columns[-17.85][1][0] = "CH-571-R"
    for i, family in enumerate(COCKPIT_PINS, 39):
        assert drawers[i] is None
        drawers[i] = family
    # The hood fits beside the lid without opening the opposite aisle.
    assert columns[-10.65][1][8] is None
    columns[-10.65][1][8] = "CH-428"
    assert drawers[43] is None
    drawers[43] = "H-10060"
    # The shared bank has no fronts for these two screw lengths.
    assert drawers[44:46] == [None, None]
    drawers[44:46] = ["H-06060", "H-12080"]
    # The 1550 mm panel needs to stand tall to clear the end sheets.
    assert columns[-19.45][1] == [None, "CH-551"]
    columns[-19.45] = ("P", ["CH-551"])
    rows = [columns[z] for z in sorted(columns, reverse=True) if z >= -19.45]
    assert not any(rows[11][1])
    rows[11] = FRAME_SLOTS
    rows[10][1][3:] = ["CH-879-G", None, "CH-879-H", None, "CH-879-J"]
    rows[5][1][1:5] = ["CH-987-R", "CH-987-L", "CH-868", "CH-866"]
    rows[2][1][13:35] = FRAME_SMALL.split()
    # Aisle three's two rear cabinets give way to upright dock rails.
    # Keep the hatch and intake fittings in the remaining cockpit drawers.
    fittings = [n for n in shoulder_drawers()[6][1] if n] + HATCH_HARDWARE[5:]
    free = [(row, i) for _, row in rows[1:3] for i, f in enumerate(row) if not f]
    assert len(free) == len(fittings)
    for (row, i), family in zip(free, fittings):
        row[i] = family
    return rows


def shoulder_drawers():
    """Aisle 3 east starts at -9.85. Preserve the approach and unstocked bays."""
    import csv
    rows = [("L", ["CH-821", "CH-842"]), ("T", ["CH-834"]), ("c", ["CH-848-R"]+[None]*11), ("f", [None]*5), ("f", [None]*5)]
    for kind in "hhhmmcww":
        rows.append((kind, [None] * len(core_storage.KINDS[kind][1])))
    moved = {n for _, group in EXTRA for n in group} | {"CH-866","CH-868","CH-987-L","CH-864-L","CH-864-R","CH-985-L","CH-985-R","CH-986-L","CH-986-R"}
    live = {piece["part_id"] for piece in data()["items"]} - moved
    with PLAN.with_name("homes.csv").open() as file:
        for row in csv.DictReader(file):
            # Coil the pocket wires in the drawer. The rigid cable pipe
            # takes the open shelf formerly assigned to those wires.
            family = chest_intake.PIN if row["part_no"] == "CH-879-L" else row["part_no"]
            if row["aisle_side"] != "3E" or family not in live:
                continue
            kind, places = rows[5 + round((-14.65 - float(row["front_z"])) / .8)]
            assert kind == row["shelf"]
            places[int(row["place_from"]) - 1] = family
    return rows


def shoulder_bays():
    rows = shoulder_drawers()
    # The cockpit already holds D-16080. Three intake fittings move
    # to the next bank to clear the other socket fasteners.
    assert rows[5][1][47:50] == ["CH-862-R", "CH-862-L", "CH-863"]
    rows[5][1][47:52] = ["D-40270", "OR-010", "H-24200", "H-24300", "N-10"]
    # Give the lip and spine separate uprights. In adjacent slots each
    # hides the neighbouring race from an oblique approach.
    assert rows[-1][1][5:7] == ["CH-843", "CH-832"]
    rows[3][1][2], rows[4][1][2] = rows[-1][1][5:7]
    rows[-1][1][5:7] = [None, None]
    # Adjacent rings in the narrow slots hide each other from oblique looks.
    # Spread them across the same two top shelves with empty slots between.
    first, second = rows[-2][1], rows[-1][1]
    assert first[7:] == ["CH-807", "CH-817", "CH-809"] and not any(second)
    # Keep the lid and end plates on separate lower shelves so an
    # oblique look at one edge cannot pick the neighbouring plate.
    assert first[:2] == ["CH-804", "CH-806"]
    second[1], first[1] = first[1], None
    second[8], second[5] = first[8:]
    first[8:] = [None, None]
    # The head's drawers now occupy the seal's old place. Use a wide bottom drawer.
    rows[9][1][-1] = "OR-240"
    first_bank = rows[5][1]
    free = [i for i, family in enumerate(first_bank) if not family]
    dock = "CH-199 CH-185 CH-187 CH-186 CH-182 CH-188 CH-862-R CH-862-L CH-863".split()
    assert len(free) == len(dock)
    for i, family in zip(free, dock):
        first_bank[i] = family
    rows[6:8] = EAST_3
    rows[8][1][16:21] = "CH-194 CH-192 CH-193 CH-193-F CH-191".split()
    rows[9][1][:21] = FRAME_MEDIUM.split() + "CH-197 CH-151 R-120 CH-864-L CH-864-R CH-985-L CH-985-R CH-986-L CH-986-R".split()
    first[2:4] = ["CH-170", "CH-183"]
    second[3] = "CH-879-B"
    return rows
