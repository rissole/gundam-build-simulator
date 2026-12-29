"""The chamber's pieces in aisle 8, and the wedge rings and flares on the low bed (WB3)."""
import json
import math

import core_storage
import leg_engine_storage
import pump_storage
from workshop_zones import ASSETS, euler_basis


# Keep the later chamber pieces' drawer positions open. The cap screws
# already have a drawer in the common bank. BP-156 waits on the bed.
# Keep H-12035 low and H-10035 to the right, so that a side look at the inlet elbow still takes it.
WEST = [
    ("m", pump_storage.bp(152, 153, 154, 155, 160) + [None]*12 +
     ["D-10030", None, None, "H-10035", None, "H-12035"]),
    ("P", ["BP-151"]),
    ("P", ["BP-161"]),
    ("L", ["BP-159", "BP-177"]),
    ("L", ["BP-162", "BP-163"]),
]
EAST = [
    ("L", ["BP-164", "BP-171"]),
    ("s", ["BP-158", "BP-165", "BP-167"]),
    ("s", ["OR-327", "BP-169", "OR-410"]),
    ("s", ["BP-172", "BP-173", "BP-185"]),
]
# The other small pieces' drawers are in the empty first cabinet across the aisle: in this one they
# would take the looks at the pumps' shelf that pass its front (shelf_aim_test.gd).
SMALL = pump_storage.bp(166, 168, 170, 174, 175, 176, 178, 179, 180, 181, 182, 183)+["OR-037", "BP-184", "OR-068"]+pump_storage.bp(186, 187, 188, 189)
FIRST, *PUMPS = pump_storage.EAST
assert FIRST == ("m", [None]*23)
STOCK = [pn for _, places in WEST+EAST for pn in places if pn]+SMALL
RUN = dict(pump_storage.RUN, west=pump_storage.WEST+WEST, east=[("m", SMALL+[None]*(23-len(SMALL)))]+PUMPS+EAST)
BACK = -.095
WEDGES = (.64, 1.82)
FLARES = (3.00, 4.23)
ROW_Z = 2.05
PAD = .44
GUIDES = .326
# Where a jacket or a liner stands upside down for its seals: the second wedge ring's place, once
# that is on its screw ring (scripts/chamber_build.gd).
REST = "chamber_bed_rest"
DECK, REST_Y = .30, .4335
# Beside each other there, once nothing larger lies on it: two crossover pipes on their backs, their
# middle this high. The main valve's body stands there after them.
PIPE_REST, PIPE_Y = "chamber_bed_pipe_1", .4118
MALLET = [2.07, DECK, round(ROW_Z+.56, 3)]


def ring_shelf(doc):
    """Both screw rings stand in one panel rack, one behind the other."""
    assert {p["family"] for p in doc["parts"].values()} == {*STOCK, "BP-156", "BP-157"}
    # From the bell's frame to broadside in the hand, then lean back 6°.
    lean = euler_basis([-96, 0, 0])
    angles = []
    rings = [b for b in doc["builds"] if "ring_catch" in doc["assemblies"][b["definition"]]]
    for build in rings:
        assembly = doc["assemblies"][build["definition"]]
        slot = assembly["slots"][assembly["root_slot"]]
        assert slot["accepts"] == "bp-151"
        level = euler_basis(slot["snap_rotation_degrees"])
        angles.append(core_storage.degrees([[sum(a*b for a, b in zip(row, col))
                                             for col in zip(*level)] for row in lean]))
    assert len(angles) == 2 and angles[0] == angles[1]
    assert [b["home_forward"] for b in rings] == [-2*BACK, 0]
    # The rail bears on the rear copy. Offset the measured contact by
    # the same amount as the visible stock in aisle_furniture().
    stands = dict(rotation=angles[0])
    y, z = leg_engine_storage.bearing("BP-151", stands, doc)
    stands["rail"] = [y, round(z+BACK, 4)]
    assert z+BACK-.035 >= -.288
    return stands


def bed(data, box):
    """Tie the wedge and flare bases to the hip yaw stand. The boxes are its solids; the
    rig kit's bed and stools are what is seen (models/workshop/chamber_bed.py)."""
    first = len(data["solids"])
    models = data["models"] = [dict(model="chamber_bed", node=node, position=[2.425, 0, ROW_Z], turn=0)
                               for node in ("Bed", "Tie")]
    box("chamber_tie", [3.25, .05, 3.255], [.18, .10, 1.29], "dark")
    box("chamber_base", [2.425, .05, ROW_Z], [4.73, .10, 1.12], "dark")
    for i, x in enumerate([.16, 1.23, 2.41, 3.615, 4.69]):
        box(f"chamber_web_{i}", [x, .18, ROW_Z], [.08, .16, 1.04])
    box("chamber_bed", [2.425, .28, ROW_Z], [4.73, .04, 1.12])
    # Leave the three lifting feet free to open through the bore.
    for i, centre in enumerate(WEDGES, 1):
        for j, angle in enumerate((45, 165, 285), 1):
            x = round(centre+.450*math.cos(math.radians(angle)), 6)
            z = round(ROW_Z-.450*math.sin(math.radians(angle)), 6)
            box(f"chamber_stop_{i}_{j}", [x, .35, z], [.052, .10, .052], "yellow")
            box(f"chamber_pad_{i}_{j}", [x, PAD-.020, z], [.012, .040, .012], "dark")
            models.append(dict(model="bed_stool", node="Stool", position=[x, .30, z], turn=angle))
    # Each flare stands on its wide end, on six pads. The crane's frame reaches the rim over them.
    for i, centre in enumerate(FLARES, 1):
        for j in range(6):
            angle = math.radians(30+60*j)
            x, z = round(centre+.425*math.cos(angle), 6), round(ROW_Z-.425*math.sin(angle), 6)
            box(f"chamber_post_{i}_{j+1}", [x, .35, z], [.052, .10, .052], "yellow")
            box(f"chamber_seat_{i}_{j+1}", [x, PAD-.020, z], [.012, .040, .012], "dark")
            models.append(dict(model="bed_stool", node="Stool", position=[x, .30, z], turn=30+60*j))
            # Turned over, the chamber stands here on its six guide vanes (WB4), as high as on the pads.
            x, z = round(centre+GUIDES*math.cos(angle), 6), round(ROW_Z-GUIDES*math.sin(angle), 6)
            box(f"chamber_guide_{i}_{j+1}", [x, .37, z], [.032, .14, .032], "yellow")
            models.append(dict(model="guide_pad", node="Pad", position=[x, .30, z], turn=30+60*j))
    # The mallet for the guide vanes hangs in its clip on the south long side (WM4); scripts/chamber_build.gd swings it.
    models.append(dict(model="mallet", node="Clip", position=MALLET, turn=0))
    for solid in data["solids"][first:]:
        solid["hidden"] = True


def shelved(doc):
    """How the open shelves' pieces stand: rings on edge, their faces to the aisle."""
    # The room each takes is its drawn size: the solids of the round ones have none.
    drawn = json.loads((ASSETS/"boosters/rest/booster-rest.json").read_text())["parts"]
    sized = dict(doc, parts={k: dict(v, collision_shapes=drawn[k]["collision_shapes"]) for k, v in doc["parts"].items() if k in drawn})
    out = core_storage.shelved(sized, [bay for bay in WEST+EAST if bay[0] != "P"])
    ring = [1000*v for v in drawn["bp-161"]["collision_shapes"][0]["size"]]
    out["BP-161"] = core_storage.standing(ring, 2, leg_engine_storage.RACK)
    for family, stands in out.items():
        if stands and stands.get("lean"):
            stands["rail"] = leg_engine_storage.bearing(family, stands, doc)
    return out
