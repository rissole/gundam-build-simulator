"""Where the pieces of the boosters' thrust frame stand in aisle 8 (homes.csv): the first cabinet on
its end wall, and the shared seals and spring rings in the second cabinet of its east side."""
import chamber_storage
from pump_storage import bp

# The drawers before these are the chamber's in homes.csv; its small pieces went to the east side's
# first cabinet instead, so they stay open.
WALL = [None]*8 + bp(204, 207, 215, 217, 216, 218) + [None]*7 + bp(205, 206)
SHARED = {9: "OR-038"}
assert len(WALL) == 23


def cabinet(places):
    """The pumps' cabinet with the drawers taken here."""
    kind, families = places
    assert kind == "m" and not any(families[i] for i in SHARED)
    return kind, [SHARED.get(i, f) for i, f in enumerate(families)]


SMALL, PUMPS, *REST = chamber_storage.RUN["east"]
RUN = dict(chamber_storage.RUN, east=[SMALL, cabinet(PUMPS)]+REST, back=[("m", WALL), ("L", [None, None])])
PLACES = {pn for pn in WALL+list(SHARED.values()) if pn}


def stock(doc):
    """What the game has of it so far."""
    families = {p["family"] for p in doc["parts"].values()}
    assert families <= PLACES, ("no place kept in aisle 8", families-PLACES)
    return sorted(families)
