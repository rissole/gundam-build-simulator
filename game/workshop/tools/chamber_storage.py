"""Chamber rings at the west side of aisle 8 and on the low bed (WB3)."""
import math

import core_storage
import leg_engine_storage
import pump_storage
from workshop_zones import euler_basis


# Keep the later chamber pieces' drawer positions open. The cap screws
# already have a drawer in the common bank. BP-156 waits on the bed.
# Keep H-12035 low so that a side look at the inlet elbow still takes it.
WEST = [
    ("m", pump_storage.bp(152, 153, 154, 155) + [None]*13 +
     ["D-10030", None, None, None, None, "H-12035"]),
    ("P", ["BP-151"]),
]
STOCK = [pn for _, places in WEST for pn in places if pn]
RUN = dict(pump_storage.RUN, west=pump_storage.WEST+WEST)
BACK = -.095
WEDGES = (.64, 1.82)
ROW_Z = 2.05
PAD = .44


def ring_shelf(doc):
    """Both screw rings stand in one panel rack, one behind the other."""
    assert {p["family"] for p in doc["parts"].values()} == {*STOCK, "BP-156"}
    # From the bell's frame to broadside in the hand, then lean back 6°.
    lean = euler_basis([-96, 0, 0])
    angles = []
    for build in doc["builds"]:
        assembly = doc["assemblies"][build["definition"]]
        slot = assembly["slots"][assembly["root_slot"]]
        assert slot["accepts"] == "bp-151"
        level = euler_basis(slot["snap_rotation_degrees"])
        angles.append(core_storage.degrees([[sum(a*b for a, b in zip(row, col))
                                             for col in zip(*level)] for row in lean]))
    assert len(angles) == 2 and angles[0] == angles[1]
    assert [b["home_forward"] for b in doc["builds"]] == [-2*BACK, 0]
    # The rail bears on the rear copy. Offset the measured contact by
    # the same amount as the visible stock in aisle_furniture().
    stands = dict(rotation=angles[0])
    y, z = leg_engine_storage.bearing("BP-151", stands, doc)
    stands["rail"] = [y, round(z+BACK, 4)]
    assert z+BACK-.035 >= -.288
    return stands


def bed(data, box):
    """Tie the wedge and future flare bases to the hip yaw stand. The boxes are its solids; the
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
    for solid in data["solids"][first:]:
        solid["hidden"] = True
