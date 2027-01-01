"""Both annular loads travel mouth up from their skid to the bell turntable."""
import json
from math import sqrt

from bell_storage import TURN, SOURCES, RESTS
from crane_routes import plan, up
from workshop_zones import ASSETS

BELL = "booster_bell_1"
TABLE = "bell_table_1"
NECK, UPPER = "BP-251__001", "BP-256__001"
RACK = {NECK: "bell_neck_rack_1", UPPER: "bell_upper_rack_1"}
TASK = {NECK: "bell_neck_1", UPPER: "bell_upper_1"}
TURNED = [180, 0, 0]
# Local heights of each ring's bottom, top and lifting radius, in the bell drawing.
FACES = {NECK: (.220, -.160, .436), UPPER: (-.1325, -.240, .5505)}


def position(uid, sources, landed=False):
    """The parent and its loose upper ring each travel about their own mesh datum."""
    x, y, z = TURN if landed else SOURCES[sources[uid]["family"]]
    a, b, c = sources[uid]["position"]
    bottom = FACES[NECK if landed else uid][0]
    return [round(x+a, 7), round(y+bottom-b, 7), round(z-c, 7)]


def register(doc):
    doc["supports"] = {
        RACK[NECK]: dict(assemblies=[BELL], assembly_ids=[BELL]),
        TABLE: dict(assemblies=[BELL], assembly_ids=[BELL]),
        RACK[UPPER]: dict(parts=["bp-256"], item_ids=[UPPER]),
    }
    doc["crane_parts"] = {UPPER: dict(owner=BELL, slot=UPPER, support=RACK[UPPER], delivery_support="crane_rigging",
                                      stock_position=position(UPPER, doc["sources"]))}
    doc["crane_rigging"] = dict(assemblies=[BELL], assembly_ids=[BELL], parts=["bp-256"], item_ids=[UPPER])


def crane_tasks(layout, park):
    crane = layout["crane"]
    sources = json.loads((ASSETS/"boosters/bell.json").read_text())["sources"]
    crane["places"]["bell_rack"] = dict(title="Bell rings", supports=list(RACK.values()))
    crane["places"][TABLE] = dict(title="Bell turntable", supports=[TABLE])
    for uid in (NECK, UPPER):
        start, end = position(uid, sources), position(uid, sources, True)
        # Four vertical drops. A diagonal on the neck lies between adjacent bolt holes.
        x, y, z = sources[uid]["position"]
        radius = round(FACES[uid][2] / sqrt(2), 6)
        feet = [(u*radius, v*radius) for u in (-1, 1) for v in (-1, 1)]
        points = {f"land_{i}": [round(a-x, 6), round(FACES[uid][1]-y, 6), round(-b-z, 6)]
                  for i, (a, b) in enumerate(feet, 1)}
        load = (dict(payload="assembly", title="Neck ring", load_uid=BELL, slot="", receiver_support=TABLE, secured=dict(milestone=""))
                if uid == NECK else dict(payload="part", title="Upper ring", load_uid=uid, slot=uid, receiver_place=TABLE,
                                         secured=dict(milestone="bolted", after="sealed")))
        task = TASK[uid]
        crane["tasks"][task] = dict(
            **load, owner=BELL, source_support=RACK[uid], support="crane_rigging", source_equipment="bell_rack",
            receiver_equipment="bell_table", sign=False, console_position=crane["tasks"]["wedge_1"]["console_position"],
            park_position=list(park), overhead_y=23., up_y=10., endpoint_ids=["magnet_a", "magnet_b", "magnet_c", "magnet_d"],
            magnetic_points=points, spreader_points=[[a, 0, b] for a, b in feet], rig_clearance=2.6, sweep_rig=True,
            level_contact=dict(lift=.06, seat=.15, rests=RESTS[sources[uid]["family"]]), rack_contacts=[],
            approach=dict(axis=[0, -1, 0], distance=.5), source_pose=dict(position=start, rotation_degrees=TURNED),
            receiver_pose=dict(position=end, rotation_degrees=TURNED),
            **plan(start, end, lift=[up(.75), up(10.-start[1])], approach=[up(.7), up(.2), up(0)], order="zx"))
        crane["ride"]["routes"][task] = dict(
            side=[0, 0, -1], offset=1.85, deck_y=-1.7, boarding_offset=[-.15, .035, 2.],
            pickup_capture=dict(radius=.55, height=1.1), landing_capture=dict(radius=.4, height=.85))
        if task in crane["order"]:
            crane["order"].remove(task)
        crane["order"].insert(crane["order"].index("backpack_store"), task)
