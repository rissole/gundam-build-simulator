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
WALL = [None]*8 + bp(204, 207, 215, 217, 216, 218) + [None]*7 + bp(205, 206)
SHARED = {9: "OR-038"}
# The axles low: they are the heaviest thing here that is carried.
SHELF = ("L", ["BP-203", "BP-202"])
# Screws no other section has, in the hardware bank.
BANK = dict(small=["H-08040"])
assert len(WALL) == 23


def cabinet(places):
    """The pumps' cabinet with the drawers taken here."""
    kind, families = places
    assert kind == "m" and not any(families[i] for i in SHARED)
    return kind, [SHARED.get(i, f) for i, f in enumerate(families)]


SMALL, PUMPS, *REST = chamber_storage.RUN["east"]
RUN = dict(chamber_storage.RUN, east=[SMALL, cabinet(PUMPS)]+REST, back=[("m", WALL), SHELF])
PLACES = {pn for pn in WALL+list(SHARED.values())+SHELF[1]+BANK["small"] if pn}


def stock(doc):
    """What the game has of it so far."""
    families = {p["family"] for p in doc["parts"].values()}
    assert families <= PLACES, ("no place kept in aisle 8", families-PLACES)
    return sorted(families)


def shelved(doc):
    # The room each takes is its drawn size: its solids are slimmer.
    drawn = json.loads((ASSETS/"boosters/rest/booster-rest.json").read_text())["parts"]
    sized = dict(doc, parts={k: dict(v, collision_shapes=drawn[k]["collision_shapes"]) for k, v in doc["parts"].items() if k in drawn})
    out = core_storage.shelved(sized, [SHELF], stock(doc))
    for family, stands in out.items():
        if stands and stands["lean"]:
            stands["rail"] = leg_engine_storage.bearing(family, stands, sized)
    return out
