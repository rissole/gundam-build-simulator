"""Bell turntable datum and stock through the cooling hoops."""
import json

import core_storage
import leg_engine_storage
from workshop_zones import ASSETS, euler_basis

# The platform passes east of the finished bell and works from its north.
TURN = [7.00, .075, 2.10]
# Keep the original two pickups fixed on the extended skid.
SOURCES = {"BP-251": [1.06, .31, 35.95], "BP-256": [2.34, .31, 35.95]}

# The deep room backing onto aisle 8. Pocket parts at its mouth, then each
# liner, ring and seal on its own panel shelf. Shared hardware stays put.
AISLE = dict(id="booster_bells", n=9, cx=22.325, x0=20.9, x1=23.75, width=2.85)
WEST = [("m", ["BP-252", "BP-253", "BP-254"]+[None]*20),
        ("P", ["BP-255"]), ("P", ["OR-898"]), ("P", ["OR-884"]), ("P", ["BP-259"]),
        ("P", ["BP-262"])]
EAST = [("P", ["OR-1050"]), ("P", ["BP-257"]), ("P", ["BP-258"]), ("P", ["BP-261"]), ("P", ["BP-260"]),
        ("T", ["BP-263"]), ("T", ["BP-264"]), ("T", ["BP-265"])]
# bell_lip_storage extends both runs and the pocket cabinet at the mouth.
RUN = dict(id=AISLE["id"], title="Bells", codes="BP", colour=core_storage.COLOUR,
           west=WEST, east=EAST)
STOCK = [pn for _, places in WEST+EAST for pn in places if pn]


# ShelfPart represents the rear copy on the padded rail. Leave the other
# rows in front of it, inside the .252 m lip without moving a bay or bin.
SETBACK = {"BP-259": .140, "BP-260": .060, "BP-262": .125,
           "BP-263": .060, "BP-264": .060, "BP-265": .060}


def tipped(rotation, angle):
    face = euler_basis(rotation)
    tip = euler_basis([angle, 0, 0])
    return core_storage.degrees([[sum(a*b for a, b in zip(row, col))
                                  for col in zip(*face)] for row in tip])


def wall_poses():
    # The first panel's centre lies 15 degrees round the cone. Turn it
    # broadside and tip the foot down, taking out the flare and leaving
    # the tongue leaning back against the stop. The seam already faces out.
    panel = tipped([0, 75, 0], 158)
    # The tube banks follow the same flare. At most 42 mm thick at any
    # height, they nest four across at 55 mm pitch. All six rows for two
    # bells need 450 mm of the 560 mm deck with the stop 125 mm farther back.
    # Stand each half on a lug with the chord vertical. Its first lug
    # bearing changes by 60 degrees per size. Even four large halves at
    # 65 mm pitch take only 403 mm with the rear rail set back 60 mm.
    return {"BP-259": panel, "BP-260": [-9, 0, 0], "BP-262": panel,
            "BP-263": tipped([15, 90, 90], -6),
            "BP-264": tipped([75, 90, 90], -6),
            "BP-265": tipped([135, 90, 90], -6)}


def shelved(doc):
    # Reserve the drawn extents. Ring collision sectors omit the material
    # between their bearing surfaces.
    drawn = json.loads((ASSETS/"boosters/rest/booster-rest.json").read_text())["parts"]
    sized = dict(doc, parts={k: dict(v, collision_shapes=drawn[k]["collision_shapes"]) for k, v in doc["parts"].items()})
    # The wall nests in three stacks of eight and the strips in four of
    # six, 40 mm apart. Their individual axis-aligned boxes overlap.
    wall = wall_poses()
    out = core_storage.shelved(sized, WEST+EAST, set(STOCK)-wall.keys())
    for family, angles in wall.items():
        out[family] = dict(rotation=angles, lean=True)
    for family, stands in out.items():
        if stands and stands["lean"]:
            stands["rail"] = leg_engine_storage.bearing(family, stands, sized)
    return out
