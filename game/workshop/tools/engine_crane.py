"""The crane trips of the thrust frame: its plates from their rack onto the engine cart (engine_stands.py)."""
import json

import engine_stands
from crane_routes import plan, up
from workshop_zones import ASSETS

# The head that comes with the hook (models/rigs/engine-stands, scripts/engine_head.gd): six chucks press
# outwards in a plate's round opening. `above`: the spreader over the plate; `reel`: how much higher the
# empty head hangs; `lands`: where the four magnets take its bridge; `pivot`: the opening's middle in the
# load; `up`: the way up, in the load. The engine is upside down.
LANDS = [(-.22, -.09), (.22, -.09), (-.22, .09), (.22, .09)]
LAND = .900
HEAD = dict(above=2.60, reel=1.40)
HIGH = 10


def register(doc):
    """The thrust frame starts as its joint flange, on the plate rack."""
    doc["supports"] = {name: dict(assemblies=["booster_engine_1"], assembly_ids=["booster_engine_1"]) for name in ("plate_rack_1", "engine_cart")}
    doc["crane_rigging"] = dict(assemblies=["booster_engine_1"], assembly_ids=["booster_engine_1"])


def crane_tasks(layout, park):
    crane = layout["crane"]
    doc = json.loads((ASSETS/"boosters/thrust.json").read_text())
    engine = next(p for p in doc["parents"] if p["id"] == "booster_engine_1")
    flange = doc["sources"][engine["base"]]["position"]
    seat, turned = engine_stands.on_cart(flange)
    home, lying = engine["home"], engine["home_rotation_degrees"]
    # The round opening's middle, where the chucks take it (WM5: A .180).
    pivot = [round(-flange[0], 4), round(.180-flange[1], 4), round(-flange[2], 4)]
    task = "flange_1"
    crane["tasks"][task] = dict(
        payload="assembly", title="Joint flange", owner=engine["id"], slot="", load_uid=engine["id"], source_support="plate_rack_1", support="crane_rigging",
        receiver_support="engine_cart", source_equipment="engine_rack", receiver_equipment="engine_cart", rig_adapter="engine_head", secured=dict(milestone=""),
        sign=False, console_position=crane["tasks"]["wedge_1"]["console_position"], park_position=list(park),
        overhead_y=23., up_y=HIGH, endpoint_ids=["magnet_a", "magnet_b", "magnet_c", "magnet_d"], head=dict(HEAD, pivot=pivot),
        spreader_points=[[x, 0, z] for x, z in LANDS], sweep_rig=True, rack_contacts=[], approach=dict(axis=[0, -1, 0], distance=.5),
        magnetic_points={f"land_{i}": [round(pivot[0]+x, 4), round(pivot[1]-LAND, 4), round(pivot[2]-z, 4)] for i, (x, z) in enumerate(LANDS, 1)},
        # What is lit on the load: the opening's rim.
        handle_points={f"land_{i}": [round(pivot[0]+x, 4), -.0125, round(pivot[2]+z, 4)] for i, (x, z) in enumerate(((-.3, 0), (.3, 0), (0, -.3), (0, .3)), 1)},
        rig_clearance=round(HEAD["above"]-LAND, 3),
        source_pose=dict(position=home, rotation_degrees=lying), receiver_pose=dict(position=seat, rotation_degrees=turned),
        **plan(home, seat, lift=[up(1.), up(HIGH-home[1])], approach=[up(.7), up(.2), up(0)], order="zx",
               rotations=dict(source=lying, lift=[lying, turned], carry=turned)))
    crane["ride"]["routes"][task] = dict(
        side=[-1, 0, 0], offset=2.35, deck_y=-1.7, boarding_offset=[1., .035, 2.72],
        pickup_capture=dict(radius=.55, height=1.1), landing_capture=dict(radius=.4, height=.85))
    if task in crane["order"]:
        crane["order"].remove(task)
    crane["order"].insert(crane["order"].index("backpack_store"), task)
    crane["places"]["plate_rack"] = dict(title="Engine plates", supports=["plate_rack_1"])
    crane["places"]["engine_cart"] = dict(title="Engine cart", supports=["engine_cart"])
