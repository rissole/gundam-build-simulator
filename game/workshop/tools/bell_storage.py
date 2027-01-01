"""Bell turntable datum, the two crane loads on the rear skid and their hand stock."""
import json

import core_storage
import leg_engine_storage
from workshop_zones import ASSETS, euler_basis

# The completed bell sweeps a .862 m radius inside the module's east edge
# (8.75). The space on its west side is for the 1.6 x 3.6 m platform.
TURN = [7.87, .075, 2.1]
# The rear strip west of the backpack must stay open for the spine pickups.
# Keep this skid east of their rider and well behind the pauldron stands.
SKID_X, SKID_Z = 1.70, 35.95
SOURCES = {"BP-251": [round(SKID_X-.64, 2), .31, SKID_Z], "BP-256": [round(SKID_X+.64, 2), .31, SKID_Z]}
RESTS = {number: ["bell_pad_"+number[-3:]] for number in SOURCES}

# The deep room backing onto aisle 8. Pocket parts at its mouth, then each
# liner, ring and seal on its own panel shelf. Shared hardware stays put.
AISLE = dict(id="booster_bells", n=9, cx=22.325, x0=20.9, x1=23.75, width=2.85)
WEST = [("m", ["BP-252", "BP-253", "BP-254"]+[None]*20),
        ("P", ["BP-255"]), ("P", ["OR-898"]), ("P", ["OR-884"]), ("P", ["BP-259"]),
        ("P", ["BP-262"])]
EAST = [("P", ["OR-1050"]), ("P", ["BP-257"]), ("P", ["BP-258"]), ("P", ["BP-261"]), ("P", ["BP-260"])]
RUN = dict(id=AISLE["id"], title="Bells", codes="BP", colour=core_storage.COLOUR,
           west=WEST, east=EAST)
STOCK = [pn for _, places in WEST+EAST for pn in places if pn]


def wall_poses():
    # The first panel's centre lies 15 degrees round the cone. Turn it
    # broadside and tip the foot down, taking out the flare and leaving
    # the tongue leaning back against the stop. The seam already faces out.
    face = euler_basis([0, 75, 0])
    tip = euler_basis([158, 0, 0])
    panel = core_storage.degrees([[sum(a*b for a, b in zip(row, col))
                                  for col in zip(*face)] for row in tip])
    # The tube banks follow the same flare. At most 42 mm thick at any
    # height, they nest four across at 55 mm pitch. All six rows for two
    # bells need 450 mm of the 560 mm deck with the stop set farther back.
    return {"BP-259": panel, "BP-260": [-9, 0, 0], "BP-262": panel}


def shelved(doc):
    assert {v["family"] for v in doc["parts"].values()} == {*STOCK, *SOURCES}
    # Reserve the drawn extents. Ring collision sectors omit the material
    # between their bearing surfaces.
    drawn = json.loads((ASSETS/"boosters/rest/booster-rest.json").read_text())["parts"]
    sized = dict(doc, parts={k: dict(v, collision_shapes=drawn[k]["collision_shapes"]) for k, v in doc["parts"].items()})
    # The wall nests in three stacks of four and the strips in four of
    # three, 40 mm apart. Their individual axis-aligned boxes overlap.
    wall = wall_poses()
    out = core_storage.shelved(sized, WEST+EAST, set(STOCK)-wall.keys())
    for family, angles in wall.items():
        out[family] = dict(rotation=angles, lean=True)
    for family, stands in out.items():
        if stands and stands["lean"]:
            stands["rail"] = leg_engine_storage.bearing(family, stands, sized)
    return out


def rack(box):
    """Clear of the north wind post and the crane column foot. Open to the aisle."""
    for n, dx in enumerate([-1.30, 0, 1.30]):
        box(f"bell_web_{n}", [SKID_X+dx, .115, SKID_Z], [.12, .23, 1.44], "dark")
    box("bell_skid", [SKID_X, .255, SKID_Z], [2.72, .05, 1.44])
    for family, (x, top, z) in SOURCES.items():
        span = {"BP-251": .96, "BP-256": 1.16}[family]
        box(RESTS[family][0], [x, round(top-.015, 3), z], [span, .03, span], "dark")
