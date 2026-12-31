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


def head_places(section="chest"):
    """Aisle six uses the chest plan's face and column. Aisle two has its own cabinet."""
    places = json.loads((core_storage.ASSETS / "head/stand-bays.json").read_text())
    return [row for row in places if ("foot_2" if row[0] == "foot_2" else "chest") == section]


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
                  "s 983-R 983-L 343-L", "k 172 173 171 174 175 176", "g - - - - - - - -")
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


# The remaining cockpit kits share the free drawer fronts and upright slots.
ADDITIONS = {
    ("booster_engines", "west", -20.25, "s"): "CH-896 - -",
    ("leg_drives", "east", -20.25, "s"): "- - CH-898",
    ("booster_engines", "east", -17.85, "s"): "- - CH-897",
    ('hip_1', 'west', -1.05, 'c'): "CH-778-C CH-628 - - - - - - - - - CH-629",
    ('limbs_torso', 'west', -1.05, 'c'): "- - CH-630 - - - - -",
    ('core_works', 'west', -9.85, 's'): "- CH-688 -",
    ('foot_2', 'east', -3.45, 'c'): "- - - - - CH-979-B - -",
    ('foot_2', 'east', -4.25, 'm'): "- - - - - - - - - - - - - - - - - - - - - D-04030 D-06025",
    ('foot_2', 'east', -5.05, 'm'): "- - - - - - - - - - - - - - D-08045 H-06010 H-06035 H-10080 H-12120 R-14 CH-641 - CH-676",
    ('cockpit', 'west', -8.25, 'h'): "CH-663 D-12022 - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -",
    ('cockpit', 'west', -10.65, 'm'): "- - - - - - - - - - - - - - - - - - - CH-751 CH-752 - -",
    ('cockpit', 'west', -16.25, 'g'): "- - - - CH-601-L - - -",
    ('cockpit', 'back', -3.175, 'R'): "- CH-921 - CH-925 CH-927",
    ('leg_drives', 'west', -11.45, 'L'): "- CH-658",
    ('leg_drives', 'west', -13.05, 's'): "CH-907 - -",
    ('leg_drives', 'west', -13.85, 'c'): "- - - - - - - - - - - CH-918-B",
    ('leg_drives', 'west', -17.85, 'h'): "CH-756 CH-757 CH-762 CH-763 CH-764 CH-765 CH-766 CH-767 CH-768 CH-769 - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - CH-770 CH-773 CH-778-A CH-779-A CH-779-B CH-774-A CH-776 CH-777 CH-775 CH-774-B CH-604 CH-607 CH-639 CH-608 CH-610 CH-611 CH-609 CH-612 CH-613 CH-614",
    ('leg_drives', 'west', -18.65, 'c'): "- - - - - - - - - - - CH-920-R",
    ('leg_drives', 'east', -13.05, 'L'): "CH-683 -",
    ('leg_drives', 'east', -14.65, 'L'): "CH-992-R -",
    ('leg_drives', 'east', -19.45, 'm'): "CH-758 CH-779-D CH-772 CH-778-B CH-652 CH-665 CH-615 CH-616 CH-617 - - - CH-619 CH-618 CH-640 CH-620 CH-626 CH-627 CH-631 CH-625 CH-624 CH-635 CH-634",
    ('leg_drives', 'back', 8.975, 'k'): "CH-993-R CH-993-L - - CH-994-R CH-994-L",
    ('leg_drives', 'back', 10.575, 'w'): "- - - - - - - CH-623 CH-682 CH-684",
    ('core_works', 'west', -10.65, 'm'): "- - - - - - - - - - - - - - CH-632 CH-633 CH-636 CH-638 CH-637 CH-653 CH-655 CH-656 CH-674",
    ('core_works', 'west', -11.45, 'm'): "- - - - - - - - - - - - - - - - - - - CH-662 CH-661 - -",
    ('core_works', 'west', -12.25, 'c'): "- - - - - CH-920-L CH-952-R CH-952-L CH-953 CH-971-R CH-971-L CH-974-A",
    ('core_works', 'west', -15.85, 't'): "CH-904",
    ('core_works', 'back', 6.525, 'm'): "CH-659 CH-660 CH-673 - - - - - - - - - - - - - - CH-664 CH-671 CH-677 CH-675 CH-996-R CH-996-L",
    ('core_shell', 'west', -11.45, 'm'): "- - - - - - - - - - - - - - - - - - - CH-997-R CH-997-L - -",
    ('core_shell', 'west', -12.25, 'm'): "- - - - - - - - - - - - - CH-998-R CH-998-L CH-977-B CH-906-A CH-906-B CH-906-C CH-906-D CH-906-F CH-906-G CH-906-J",
    ('core_shell', 'west', -20.25, 'g'): "CH-603 CH-602 CH-937-B CH-918-D CH-918-C CH-937-C CH-937-D CH-666",
    ('core_shell', 'east', -12.25, 'c'): "- CH-907-S CH-918-A CH-918-E CH-919-F CH-919-J CH-919-K CH-927-B CH-934-A CH-934-B D-30150 H-10090",
    ('core_shell', 'east', -13.05, 'f'): "CH-621 CH-923 - CH-654 CH-681",
    ('core_shell', 'east', -13.85, 'f'): "CH-651 CH-667 - CH-670 CH-669",
    ('core_shell', 'east', -17.85, 'm'): "- - - - - - - - - - - - - - - - - - - - - H-12150 -",
    ('core_shell', 'east', -18.65, 'c'): "- H-16030 H-16150 - CH-943 CH-946 CH-947 CH-948 - - - -",
    ('core_shell', 'east', -19.45, 'w'): "- CH-685 - - - CH-779-C CH-937-A-R - CH-937-A-L CH-960-R",
    ('core_shell', 'east', -20.25, 'w'): "CH-960-L - CH-978-F - CH-978-D - CH-936-A - - -",
    ('core_shell', 'back', 0.875, 'L'): "CH-992-L CH-906-E",
    ('legs', 'west', -19.45, 'L'): "CH-601-R -",
    ('legs', 'east', -18.65, 'L'): "- CH-924",
    ('chest', 'east', -17.05, 'h'): "- - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - P-02012 - - - - - H-08012 - - - - - D-08050 CH-760 OR-016 CH-753 CH-754 CH-761 CH-755",
    ('booster_engines', 'west', -11.45, 'm'): "- - - - - - - - - - - - - - - - - CH-954 CH-955 CH-956 CH-957-R CH-957-L CH-958",
    ('booster_engines', 'west', -12.25, 'k'): "- - - - - CH-926",
    ('booster_engines', 'west', -13.05, 'm'): "- - - - - CH-961 CH-962 CH-964-R CH-964-L CH-965 CH-966 CH-969 CH-970-A CH-970-B CH-970-C CH-970-D CH-970-E - CH-972 CH-973-A - CH-973-C -",
    ('booster_engines', 'east', -9.05, 'm'): "- - - - - - - - - - - - - - - - - - - CH-973-D CH-973-E - -",
    ('booster_engines', 'east', -9.85, 'm'): "- - - - - - CH-974-B CH-976-R CH-976-L - - - - - - - CH-977-E CH-977-F CH-977-G CH-977-H CH-978-E - CH-978-G",
    ('booster_engines', 'east', -16.25, 'L'): "CH-932-B -",
}
BENCH = {n for row in ADDITIONS.values() for n in row.split() if n != "-"}
BENCH.update(data()["floor"])
RELOCATED.update(BENCH)
RELOCATED.update(("CH-281","CH-282","CH-283","CH-284"))


def bay_key(column):
    return (column["section"], column["face"], column["x0" if column["face"] == "back" else "z1"], column["type"])


def bench_stock(columns):
    """Fill only vacant places after the other kits have claimed their bins."""
    by_key = {bay_key(c): c for c in columns}
    # Repurpose the empty three-drawer cabinet in aisle two at the same pitch.
    cabinet = by_key["foot_2", "west", -3.45, "d"]
    assert cabinet["families"] == [None]*3 and not cabinet.get("rests")
    drawers = [None]*len(core_storage.KINDS["h"][1])
    for _, column, index, family in head_places("foot_2"):
        assert column == 0 and drawers[index] is None
        drawers[index] = family
    cabinet.update(type="h", families=drawers)
    head = json.loads((core_storage.ASSETS / "head/head-parts.json").read_text())
    poses = core_storage.shelved(head, [("h", drawers)], set(drawers) - {None})
    shelves = []
    for key, numbers in ADDITIONS.items():
        column = by_key[key]
        row = [None if n == "-" else n for n in numbers.split()]
        assert len(row) == len(column["families"])
        for i, number in enumerate(row):
            if number:
                assert not column["families"][i] and not column.get("receives") and str(i) not in column.get("rests", {}), number
                column["families"][i] = number
        shelves.append((column["type"], row))
    return poses | core_storage.shelved(data(), shelves)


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
    # The oversize shells wait on dedicated stand supports like the side beams.
    supported = {i["part_id"] for i in eye["items"] if i.get("location", "").startswith("support:")}
    assert numbers == {n for _, _, _, n in head_places() + head_places("foot_2")} | set(HEAD_BANK) | supported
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
    # The upper bar lies on the spare long shelf, the lower beside the intake.
    assert out["east"][9][1][2] is None
    out["east"][9][1][2] = "CH-282"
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
    # The lower bar rests on the rail at the back of the sloping flange.
    from leg_engine_storage import bearing
    poses["CH-282"]["rail"] = bearing("CH-282", poses["CH-282"], data())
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
            if row["part_no"] not in BENCH and row["part_no"].lower() in data()["parts"]:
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
    rows[10][1][3:] = ["CH-879-G", None, "CH-879-H", "CH-281", "CH-879-J"]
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
    live = {piece["part_id"] for piece in data()["items"]} - moved - BENCH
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
    second[7], second[9] = "CH-283", "CH-284"
    first[2:4] = ["CH-170", "CH-183"]
    second[3] = "CH-879-B"
    return rows
