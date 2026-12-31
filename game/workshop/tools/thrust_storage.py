"""Where the pieces of the boosters' thrust frame stand in aisle 8 (homes.csv): the first cabinet on
its end wall, the axles and their side plates on the open shelf beside it, the shared seals and
spring rings in the second cabinet of its east side."""
import json

import chamber_storage
import core_storage
import leg_engine_storage
from pump_storage import bp
from workshop_zones import ASSETS

# The drawers before these are the chamber's in homes.csv; its small pieces went to the east side's
# first cabinet instead, so they stay open.
WALL = ["BP-236", "BP-221", "BP-228", "BP-241", "BP-229", "BP-230", "BP-233", "BP-234"] + bp(204, 207, 215, 217, 216, 218, 222, 219, 223, 225, 224, 220, 226) + bp(205, 206)
SHARED = {9: "OR-038", 10: "R-80", 11: "BP-240", 12: "OR-028", 13: "OR-066", 14: "OR-080", 15: "H-16055"}
# The axles low: they are the heaviest thing here that is carried.
SHELF = ("L", ["BP-203", "BP-202"])
# Screws no other section has, in the hardware bank.
BANK = dict(small=["H-08040", "D-12040"], after=["D-08030", "H-08035"]) # after: behind the chest's, where the bank has them
assert len(WALL) == 23


def cabinet(places):
    """The pumps' cabinet with the drawers taken here."""
    kind, families = places
    assert kind == "m" and not any(families[i] for i in SHARED)
    return kind, [SHARED.get(i, f) for i, f in enumerate(families)]


SMALL, PUMPS, *REST = chamber_storage.RUN["east"]
# The two widest pieces in the wide drawers at the foot of the first.
WIDE = ["BP-235", "BP-239"]
assert SMALL[1][-2:] == [None]*2
# The next free bays: the air way and the lower loom opposite the end wall's way in, the large thin seals flat in the corner.
AIR = ("L", ["BP-210", "BP-227"])
SEALS = ("s", [None, "OR-552", "BP-232"])
# The armour ring's arcs and the window covers in the next one there.
ARMOUR = ("s", ["BP-237", "BP-238", None])
# The upper shelf of the next empty east bay. From the side the narrow west
# column offered a pump part instead of the bracket (or the reverse).
BRACKETS = ("L", [None, "BP-214"])
RUN = dict(chamber_storage.RUN, west=chamber_storage.RUN["west"]+[SEALS], east=[("m", SMALL[1][:-2]+WIDE), cabinet(PUMPS)]+REST+[AIR, BRACKETS, ARMOUR], back=[("m", WALL), SHELF])
PLACES = {pn for pn in WALL+list(SHARED.values())+SHELF[1]+AIR[1]+SEALS[1]+ARMOUR[1]+WIDE+BANK["small"]+BANK["after"]+["BP-214"] if pn}
# The crane takes these from the plate rack, and both hands these from the beam rack (engine_stands.py).
RACKED = {"BP-201", "BP-208", "BP-209", "BP-212", "BP-231"}


def stock(doc):
    """What the game has of it so far."""
    families = {p["family"] for p in doc["parts"].values()} - RACKED
    assert families <= PLACES, ("no place kept in aisle 8", families-PLACES)
    return sorted(families)


def shelved(doc):
    # The room each takes is its drawn size: its solids are slimmer.
    drawn = json.loads((ASSETS/"boosters/rest/booster-rest.json").read_text())["parts"]
    sized = dict(doc, parts={k: dict(v, collision_shapes=drawn.get(k, v)["collision_shapes"]) for k, v in doc["parts"].items()})
    out = core_storage.shelved(sized, [SHELF, AIR, SEALS, ARMOUR, BRACKETS], stock(doc), few={"BP-227": 1})  # one loom on display, replenished from stock
    # Four stub axles side by side, their 424 mm lengths into the shelf.
    out["BP-203"].update(rotation=[0, 90, 0], front=[300, 300], whole=False)
    for family, stands in out.items():
        if stands and stands["lean"]:
            stands["rail"] = leg_engine_storage.bearing(family, stands, sized)
    return out
