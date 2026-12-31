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
import armour_stock as armour

PLAN = core_storage.ASSETS.parents[2] / "design/game/workshop-upper-body/aisle-6.json"
COLOUR = "#b39a56"
# New drawers in the hardware bank, by the size the plan gives each number (homes.csv).
BANK = dict(large=["H-20060", "H-24100"], medium=["H-06016", "H-06020", "H-08030", "H-10020", "H-10025", "H-10040", "H-16060"], small=["W-16", "W-20"])


# What the plan's boxes let in and the kit's shelves don't: this many stand there, not all four.
FEW = {"CH-111": 2, "CH-201": 2}
# These the floor hoist takes off their shelf by the top: they stand upright.
PLUMB = {"CH-111"}


@lru_cache(None)
def data():
    return json.loads((core_storage.ASSETS / "chest/chest-parts.json").read_text())


HEAD_BANK = ["C-12030", "D-12030", "H-06012", "H-10100", "L-08020"]


def head_places():
    return json.loads((core_storage.ASSETS / "head/stand-bays.json").read_text())


def plan_with_eye():
    """Overlay the live camera drawers on the longer-term aisle six plan."""
    plan = json.loads(PLAN.read_text())
    eye = json.loads((core_storage.ASSETS / "head/head-parts.json").read_text())
    # The cockpit now shares the eye's M8 nuts and spring rings.
    numbers = {p["family"] for p in eye["parts"].values()} | {"N-08", "R-10"}
    for bay in plan["bays"].values():
        for row in bay:
            row["families"] = [None if f in numbers or f in INTAKE_HARDWARE + HATCH_HARDWARE + armour.SMALL else f for f in row["families"]]
    # The camera fills the second cabinet. Keep the displaced cockpit
    # hardware together in the next small drawers in the same aisle.
    hardware = ["R-20", "OR-008", "OR-020", "P-03020", "D-06030"]
    source, target = (next(b["families"] for b in plan["bays"]["west"] if b["z"] == z)
                      for z in (-9.05, -11.45))
    for i, family in enumerate(hardware, 25):
        assert target[i] not in {p["part_id"] for p in data()["items"]}
        source[source.index(family)] = None
        target[i] = family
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
    # N-24 shares the band drawer in aisle 2. Leave the planned duplicate front free.
    nut = next(fs for side in out.values() for _,fs in side if "N-24" in fs)
    nut[nut.index("N-24")] = None
    # The gap strips are 780 long and a shelf is open for 750: they stand in the empty tall bay instead.
    shelf, tall = out["back"][2][1], next(fams for kind, fams in out["east"][5:] if fams == [None])
    shelf[shelf.index("CH-139")], tall[0] = None, "CH-139"
    live = {item["part_id"] for item in data()["items"]}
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
    placed.update(f for _, fs in cockpit() for f in fs if f)
    placed.update(f for _, row in shoulder_bays() for f in row if f)
    placed.update(f for _, row in intake_bays() for f in row if f)
    placed.update(f for _, fs in armour.LONG + armour.ENDS + armour.CORNERS for f in fs if f)
    eye = json.loads((core_storage.ASSETS / "head/head-parts.json").read_text())
    return sorted(placed & {i["part_id"] for i in data()["items"] + eye["items"]})


def shelved():
    rows = [v for side in bays().values() for v in side]
    head = json.loads((core_storage.ASSETS / "head/head-parts.json").read_text())
    families = {n for _, _, _, n in head_places()}
    poses = core_storage.shelved(data(), rows+cockpit()+shoulder_bays()+intake_bays()+armour.LONG+armour.ENDS+armour.CORNERS, set(stocked()) - families, FEW, PLUMB)
    # Undo the lean of the seat back before turning the thin edge across the slot.
    for family in ("CH-715", "CH-735"):
        poses[family] = dict(rotation=[-15, 90, 0], lean=0, rail=None)
    stand = core_storage.shelved(head, rows, families)
    # The arch foot sets the box depth. At rail height the web sits
    # 16 mm farther forward, so bring the rubber up to the web.
    stand["HD-579"]["rail"][1] = -.036
    return poses | stand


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
            if row["part_no"].lower() in data()["parts"] and row["part_no"] not in armour.RESERVED:
                column[1][int(row["place_from"])-1] = row["part_no"]
    # The four vacant pitches beyond the last cockpit parts take two
    # tall panel bays. The narrow stock uses the empty slots before them.
    rows = [columns[z] for z in sorted(columns, reverse=True) if z >= -16.25]
    assert not any(rows[6][1] + rows[8][1] + rows[9][1])
    rows[6][1][:] = ["CH-881-A", None, "CH-890-A", None, "CH-890-D"]
    rows[8][1][::3] = ["CH-899-R", "CH-899-L", "CH-889-C"]
    rows[9][1][::4] = ["CH-889-D", "CH-889-F"]
    free = ((fs, i) for k, fs in rows if k in "fg" for i, f in enumerate(fs) if not f)
    for number in armour.TALL:
        fs, i = next(free)
        fs[i] = number
    return rows + [("P", ["CH-895-A"]), ("P", ["CH-895-C"])]


def shoulder_bays():
    """Aisle 3 east starts at -9.85. Preserve the approach and unstocked bays."""
    import csv
    intake = {f for _, fs in intake_bays() for f in fs}
    rows = [("L", [None, None]) for _ in range(3)]
    for kind in "hhhmmcww":
        rows.append((kind, [None] * len(core_storage.KINDS[kind][1])))
    with PLAN.with_name("homes.csv").open() as file:
        for row in csv.DictReader(file):
            if row["aisle_side"] != "3E" or row["part_no"] not in {piece["part_id"] for piece in data()["items"]}:
                continue
            if row["part_no"] in armour.RESERVED or row["part_no"] in intake or row["part_no"] in armour.SMALL + armour.MEDIUM + armour.FLOOR + [f for _, fs in armour.LONG + armour.ENDS + armour.CORNERS for f in fs]:
                continue
            if row["part_no"] == "CH-887-D":
                continue
            kind, places = rows[3 + round((-14.65 - float(row["front_z"])) / .8)]
            assert kind == row["shelf"]
            places[int(row["place_from"]) - 1] = row["part_no"]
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
    rows[7][1][-1] = "OR-240"
    # Hardware displaced by the camera drawers, beside the hatch hubs.
    for family in HATCH_HARDWARE:
        places = rows[4][1]
        places[places.index(None)] = family
    for kind, numbers in (("h", armour.SMALL), ("m", armour.MEDIUM), ("w", armour.SLOTS)):
        free = ((fs, i) for k, fs in rows if k == kind for i, f in enumerate(fs) if not f)
        for number in numbers:
            fs, i = next(free)
            fs[i] = number
    rows[:3] = [("L", ["CH-887-D", "CH-892-A"]), ("L", ["CH-892-B", "CH-892-C"]), ("P", ["CH-891-A"])]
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
