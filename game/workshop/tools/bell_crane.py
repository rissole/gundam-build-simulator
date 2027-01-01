"""The annular loads travel mouth up from their skid to the bell turntable."""
import json
from math import sqrt

from bell_lip_storage import TURN, PADS, lower_ring, flight, rider
from bell_storage import RESTS
from workshop_zones import ASSETS

BELL = "booster_bell_1"
TABLE = "bell_table_1"
NECK, UPPER, LOWER = "BP-251__001", "BP-256__001", "BP-267__001"
PARTS = (UPPER, LOWER)
RACK = {NECK: "bell_neck_rack_1", UPPER: "bell_upper_rack_1", LOWER: "bell_lower_rack_1"}
TASK = {NECK: "bell_neck_1", UPPER: "bell_upper_1", LOWER: "bell_lower_1"}
TURNED = [180, 0, 0]
# Local heights of each ring's bottom, top and lifting radius, in the bell drawing.
FACES = {NECK: (.220, -.160, .436), UPPER: (-.1325, -.240, .5505)}


def position(uid, sources, landed=False):
    """The parent and its loose upper ring each travel about their own mesh datum."""
    x, y, z = TURN if landed else PADS[1][sources[uid]["family"]]
    a, b, c = sources[uid]["position"]
    bottom = FACES[NECK if landed else uid][0]
    return [round(x+a, 7), round(y+bottom-b, 7), round(z-c, 7)]


def register(doc):
    doc["supports"] = {
        RACK[NECK]: dict(assemblies=[BELL], assembly_ids=[BELL]),
        TABLE: dict(assemblies=[BELL], assembly_ids=[BELL]),
    }
    for uid in PARTS:
        doc["supports"][RACK[uid]] = dict(parts=[uid.split("__")[0].lower()], item_ids=[uid])
    def stock(uid):
        if uid == LOWER:
            return lower_ring(1, doc["sources"])["source_pose"]["position"]
        return position(uid, doc["sources"])
    doc["crane_parts"] = {uid: dict(owner=BELL, slot=uid, support=RACK[uid], delivery_support="crane_rigging",
                                     stock_position=stock(uid)) for uid in PARTS}
    doc["crane_rigging"] = dict(assemblies=[BELL], assembly_ids=[BELL],
                               parts=[uid.split("__")[0].lower() for uid in PARTS], item_ids=list(PARTS))


def geometry(uid, sources):
    if uid == LOWER:
        return lower_ring(1, sources)
    start, end = position(uid, sources), position(uid, sources, True)
    # A diagonal on the neck lies between adjacent bolt holes.
    x, y, z = sources[uid]["position"]
    radius = round(FACES[uid][2] / sqrt(2), 6)
    feet = [(u*radius, v*radius) for u in (-1, 1) for v in (-1, 1)]
    points = {f"land_{i}": [round(a-x, 6), round(FACES[uid][1]-y, 6), round(-b-z, 6)]
              for i, (a, b) in enumerate(feet, 1)}
    return dict(magnetic_points=points, spreader_points=[[a, 0, b] for a, b in feet],
                rig_clearance=2.6, sweep_rig=True,
                level_contact=dict(lift=.06, seat=.15, rests=RESTS[sources[uid]["family"]]),
                source_pose=dict(position=start, rotation_degrees=TURNED),
                receiver_pose=dict(position=end, rotation_degrees=TURNED), **flight(start, end))


def crane_tasks(layout, park):
    crane = layout["crane"]
    sources = json.loads((ASSETS/"boosters/bell.json").read_text())["sources"]
    crane["places"]["bell_rack"] = dict(title="Bell rings", supports=list(RACK.values()))
    crane["places"][TABLE] = dict(title="Bell turntable", supports=[TABLE])
    for uid in TASK:
        if uid == NECK:
            load = dict(payload="assembly", title="Neck ring", load_uid=BELL, slot="", receiver_support=TABLE,
                        secured=dict(milestone=""))
        else:
            upper = uid == UPPER
            load = dict(payload="part", title="Upper ring" if upper else "Lower ring", load_uid=uid, slot=uid,
                        receiver_place=TABLE, secured=dict(milestone="bolted" if upper else "wedged",
                                                          after="sealed" if upper else "gasket"))
        task = TASK[uid]
        crane["tasks"][task] = dict(
            **load, owner=BELL, source_support=RACK[uid], support="crane_rigging", source_equipment="bell_rack",
            receiver_equipment="bell_table", sign=False, console_position=crane["tasks"]["wedge_1"]["console_position"],
            park_position=list(park), overhead_y=23., up_y=10., endpoint_ids=["magnet_a", "magnet_b", "magnet_c", "magnet_d"],
            rack_contacts=[], approach=dict(axis=[0, -1, 0], distance=.5), **geometry(uid, sources))
        crane["ride"]["routes"][task] = dict(
            **rider(1, sources[uid]["family"]), boarding_offset=[-.15, .035, 2.],
            pickup_capture=dict(radius=.55, height=1.1), landing_capture=dict(radius=.4, height=.85))
        if task in crane["order"]:
            crane["order"].remove(task)
        crane["order"].insert(crane["order"].index("backpack_store"), task)
