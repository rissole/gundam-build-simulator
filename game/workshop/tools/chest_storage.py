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
FEW = {"CH-111": 2, "CH-201": 2}
# These the floor hoist takes off their shelf by the top: they stand upright.
PLUMB = {"CH-111"}


@lru_cache(None)
def data():
    return json.loads((core_storage.ASSETS / "chest/chest-parts.json").read_text())


@lru_cache(None)
def bays():
    """{side: [(kind, numbers)]} from the opening back; a number's second place stays empty."""
    plan = json.loads(PLAN.read_text())
    assert set(plan["bank"]) - set(data()["shared_kinds"]) == {f for size in BANK.values() for f in size}, "the plan's bank changed"
    out = {side: [(b["kind"], list(b["families"])) for b in plan["bays"][side]] for side in ("west", "east", "back")}
    # The plan keeps the M36 nut with the leg engines in aisle 1, which has no shelf for it yet.
    spare = out["west"][1][1]
    assert set(plan["elsewhere"]) == {"N-36"} and spare[21] is None
    spare[21] = "N-36"
    # The plan was drawn before the low plug screw: it takes the free place beside the other low screws.
    low = next(fams for _, fams in out["west"] if "L-06012" in fams); at = low.index("L-06012") - 1
    assert low[at] is None
    low[at] = "L-12016"
    # N-24 shares the band drawer in aisle 2. Leave the planned duplicate front free.
    nut = next(fs for side in out.values() for _,fs in side if "N-24" in fs)
    nut[nut.index("N-24")] = None
    # The gap strips are 780 long and a shelf is open for 750: they stand in the empty tall bay instead.
    shelf, tall = out["back"][2][1], next(fams for kind, fams in out["east"] if fams == [None])
    shelf[shelf.index("CH-139")], tall[0] = None, "CH-139"
    return out


def deep():
    """Aisle 6's new half, as the generator's DEEP_AISLES has it."""
    return dict(id="chest", title="Chest", codes="CH", colour=COLOUR, **bays())


def stocked():
    """The numbers with pieces in the game that have a place on these shelves."""
    placed = {f for side in bays().values() for _, fams in side for f in fams if f}
    placed.update(f for _, fs in cockpit() for f in fs if f)
    return sorted(placed & {i["part_id"] for i in data()["items"]})


def shelved():
    poses = core_storage.shelved(data(), [v for side in bays().values() for v in side]+cockpit(), set(stocked()), FEW, PLUMB)
    # Undo the lean of the seat back before turning the thin edge across the slot.
    for family in ("CH-715", "CH-735"):
        poses[family] = dict(rotation=[-15, 90, 0], lean=0, rail=None)
    return poses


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
    return [columns[z] for z in sorted(columns, reverse=True) if z >= min(k for k, (_, fs) in columns.items() if any(fs))]
