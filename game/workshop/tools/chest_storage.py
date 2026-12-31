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
    return json.loads((core_storage.ASSETS / "chest/chest-parts.json").read_text())


COCKPIT_PINS = ["OR-050", "R-25", "D-16080", "D-20100"]
HEAD_BANK = ["C-12030", "D-12030", "H-06012", "H-10100", "L-08020"]


def head_places():
    return json.loads((core_storage.ASSETS / "head/stand-bays.json").read_text())


# Keep both handed rails and the lips upright. Their planned back-wall
# slots now hold the head. Divide the unused first long bay in aisle 3.
RAIL_SLOTS = ["CH-163", "CH-165", None, "CH-166", "CH-164"]
NOSE_SLOTS = ["CH-172", "CH-173", "CH-171", "CH-174", "CH-175", "CH-176"]
DOCK_DRAWERS = {
    48: "CH-179 CH-180 CH-189 CH-184 H-08016",
    42: "CH-162 CH-169 CH-177 CH-178 CH-181 H-12080",
    10: "CH-199-C CH-199-B CH-199-A CH-195 CH-198 CH-198-A CH-198-B CH-198-C CH-198-D CH-198-E",
    1: "CH-193-E CH-193-C CH-193-B N-10 CH-193-D D-16060 H-10060 CH-156",
    38: "CH-159 CH-160 CH-161",
}
DOCK_SHOULDER = {7: "CH-199 CH-185 CH-187 CH-186 CH-182 CH-188",
                 8: "CH-194 CH-192 CH-193 CH-193-F CH-191 CH-197 CH-151 R-120",
                 1: "CH-153 CH-170"}
# Core door frame. The original aisle six allocation is occupied by the head.
# Use the free side of the cockpit aisle and the empty upright slots opposite.
FRAME_SMALL = """CH-328 CH-329 CH-332 CH-334 CH-340 CH-341 CH-342 CH-344 CH-346 CH-347 CH-348
    CH-349-G D-06022 L-08012 L-08030 L-08050 L-10025 L-10045 L-10060 L-10085 L-16090 CH-196"""
FRAME_MEDIUM = """CH-321 CH-322-B CH-324-A CH-327 CH-336-D CH-338 CH-339 CH-349-D CH-349-H
    CH-325 CH-326 CH-324-B"""
FRAME_SLOTS = {
    6: "CH-336-A CH-336-B CH-336-C CH-337-A CH-322-A",
    8: "CH-349-A CH-349-B CH-349-C",
    9: "CH-331 CH-333 CH-330 CH-349-E",
}


def frame_bays():
    def drawers(kind, numbers):
        row = numbers.split()
        return kind, row + [None]*(len(core_storage.KINDS[kind][1])-len(row))

    return [("L", [None, None]), drawers("h", FRAME_SMALL), drawers("m", FRAME_MEDIUM),
            ("P", ["CH-335-R"]), ("P", ["CH-335-L"]),
            ("P", ["CH-323-R"]), ("P", ["CH-323-L"]),
            ("L", ["CH-337-B-R", "CH-337-B-L"])]


FRAME_BACK = [("L", ["CH-190", None]), ("s", ["CH-345-L", "CH-345-R", "CH-349-F"])]
RELOCATED = {"CH-343-L", "CH-343-R"} | {n for _, row in frame_bays()+FRAME_BACK for n in row if n} | set(" ".join(FRAME_SLOTS.values()).split()) | {"CH-163","CH-164","CH-165","CH-166","CH-167","CH-168","CH-171","CH-172","CH-173","CH-174","CH-175"} | set(" ".join([*DOCK_DRAWERS.values(), *DOCK_SHOULDER.values(), "CH-154 CH-155 CH-157 CH-158 CH-176 CH-183"]).split())


def plan_with_eye():
    """Overlay the live camera drawers on the longer-term aisle six plan."""
    plan = json.loads(PLAN.read_text())
    eye = json.loads((core_storage.ASSETS / "head/head-parts.json").read_text())
    # The cockpit now shares the eye's M8 nuts and spring rings.
    numbers = {p["family"] for p in eye["parts"].values()} | {"N-08", "R-10"}
    for bay in plan["bays"].values():
        for row in bay:
            row["families"] = [None if f in numbers or f in RELOCATED or f in INTAKE_HARDWARE + HATCH_HARDWARE else f for f in row["families"]]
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
    for number in ("D-16080", "D-40270"):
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
    # The head occupies the bracket screw drawer.
    screws = next(fs for side in out.values() for _, fs in side if "H-10060" in fs)
    screws[screws.index("H-10060")] = None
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
    placed.update(f for _, fs in cockpit()+EAST+BACK for f in fs if f)
    placed.update(f for _, fs in cockpit()+frame_bays()+FRAME_BACK for f in fs if f)
    placed.update(f for _, row in shoulder_bays() for f in row if f)
    placed.update(f for _, row in intake_bays() for f in row if f)
    eye = json.loads((core_storage.ASSETS / "head/head-parts.json").read_text())
    return sorted(placed & {i["part_id"] for i in data()["items"] + eye["items"]})


def shelved():
    rows = [v for side in bays().values() for v in side]
    head = json.loads((core_storage.ASSETS / "head/head-parts.json").read_text())
    families = {n for _, _, _, n in head_places()}
    poses = core_storage.shelved(data(), rows+cockpit()+EAST+BACK+shoulder_bays(), set(stocked()) - families, FEW, PLUMB)
    poses = core_storage.shelved(data(), rows+cockpit()+frame_bays()+FRAME_BACK+shoulder_bays(), set(stocked()) - families, FEW, PLUMB)
    # Undo the lean of the seat back before turning the thin edge across the slot.
    for family in ("CH-715", "CH-735"):
        poses[family] = dict(rotation=[-15, 90, 0], lean=0, rail=None)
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
    return [columns[z] for z in sorted(columns, reverse=True) if z >= min(k for k, (_, fs) in columns.items() if any(fs))]
    rows = [columns[z] for z in sorted(columns, reverse=True) if z >= min(k for k, (_, fs) in columns.items() if any(fs))]
    for column, numbers in FRAME_SLOTS.items():
        for i, family in enumerate(numbers.split()):
            assert rows[column][1][i] is None
            rows[column][1][i] = family
    rows.append(("L", ["CH-343-L", "CH-343-R"]))
    return rows


def shoulder_bays():
    """Aisle 3 east starts at -9.85. Preserve the approach and unstocked bays."""
    import csv
    rows = [("L", ["CH-821", "CH-842"]), ("T", ["CH-834"]), ("c", ["CH-848-R"]+[None]*11), ("f", [None]*5), ("f", [None]*5)]
    for kind in "hhhmmcww":
        rows.append((kind, [None] * len(core_storage.KINDS[kind][1])))
    with PLAN.with_name("homes.csv").open() as file:
        for row in csv.DictReader(file):
            if row["aisle_side"] != "3E" or row["part_no"] not in {piece["part_id"] for piece in data()["items"]}:
                continue
            kind, places = rows[5 + round((-14.65 - float(row["front_z"])) / .8)]
            assert kind == row["shelf"]
            places[int(row["place_from"]) - 1] = row["part_no"]
    rows[5][1][46:52] = ["D-16080", "D-40270", "OR-010", "H-24200", "H-24300", "N-10"]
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
    rows[7][1][-1] = "OR-240"
    # Rolled lengths in the deep drawers with the shoulder stock. Keep
    # the two ring sections on separate levels of the last wide bay.
    dock_stock = {piece["part_id"] for piece in data()["items"]}
    for column, numbers in DOCK_SHOULDER.items():
        for index, family in enumerate(numbers.split()):
            assert rows[column][1][index] is None
            if family in dock_stock:
                rows[column][1][index] = family
    assert rows[0] == ("L", [None, None])
    rows[:1] = [("f", RAIL_SLOTS), ("k", NOSE_SLOTS)]
    # The head fills the far slots in aisle six. Stand the two arcs,
    # rods and strips in the footprint of the third long bay.
    assert rows[3] == ("L", [None, None])
    rows[3:4] = [("f", ["CH-157", None, "CH-155", None, "CH-158"]),
                 ("f", ["CH-167", None, "CH-154", None, "CH-168"])]
    assert rows[-1][1][3] is None
    rows[-1][1][3] = "CH-183"
    return rows


HATCH_HARDWARE = ["H-12060", "D-16042", "H-10075", "R-18", "H-06080", "D-06036"]
INTAKE_HARDWARE = ["P-02016", "H-06030", "H-06060"]


def intake_bays():
    """Aisle four, opposite cockpit stock. Keep the pedal tray's full bay."""
    def row(kind, parts):
        values = [None if p == "-" else "CH-"+p for p in parts.split()]
        if kind == "h":
            values.extend(INTAKE_HARDWARE)
        return kind, values + [None]*(len(core_storage.KINDS[kind][1])-len(values))

    return [
        row("L", ""),
        row("s", "981-R 981-L 879-B"),
        row("s", "983-R 983-L 868"),
        row("f", "982-R 984-R 858 984-L 982-L"),
        row("s", "987-R 987-L 879-D"),
        row("s", "989-R 989-L 866"),
        row("t", "988-R"), row("t", "988-L"),
        row("f", "990-R 873-R - 873-L 990-L"),
        row("L", "865 879-K"),
        row("g", "879-G - 879-H - 879-J"),
        row("m", "985-R 986-R 864-R 985-L 986-L 864-L 870 872 878-A 879-A"),
        row("h", "759 852 853 855 857 859 860 861 862-R 862-L 863 867-A 867-B 869 871 874 876 877 878-B 878-C 879-C 879-E 879-L"),
    ]
