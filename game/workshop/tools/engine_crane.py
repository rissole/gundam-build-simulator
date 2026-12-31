"""The crane trips of the thrust frame: its plates from their rack onto the engine cart, and the finished
axles from their block onto its joint flange (engine_stands.py)."""
import json

import engine_stands
from crane_routes import plan, up
from workshop_zones import ASSETS, euler_basis

# The head that comes with the hook (models/rigs/engine-stands, scripts/engine_head.gd): six chucks press
# outwards in a plate's round opening. `above`: the spreader over the plate; `reel`: how much higher the
# empty head hangs; `lands`: where the four magnets take its bridge; `pivot`: the opening's middle in the
# load. An axle's is .158 over its shoulder: the grips close on it there and turn it from its tongue to
# lying, `turn` degrees, no lower than `clear`, while the head swings `slew` degrees round.
LANDS = [(-.22, -.09), (.22, -.09), (-.22, .09), (.22, .09)]
LAND = .900
PLATE = dict(kind="plate", above=2.60, reel=1.40)
# Four pairs of fingers round a turned chamber's rim (WM5: they swing about A -1.620).
RIM = dict(kind="rim", above=2.60, reel=1.40)
RIM_AT = -1.620
AXLE = dict(kind="axle", above=2.60, reel=1.40, turn=90, clear=1.44)
GRIP = .158
HIGH = 10
AXLE_HIGH = 3.2
# A chamber's datum this high clears the service bed's beams with its ports.
OVER_BED = 3.8


def register(doc):
    """The thrust frame starts as its joint flange, on the plate rack."""
    carried, plates, chambers = [], [], []
    doc["crane_parts"] = {}
    for i in (1, 2):
        name, uid, rack = f"booster_engine_{i}", f"BP-212__00{i}", f"plate_rack_{2*i}"
        for support in (f"plate_rack_{2*i-1}", cart(i)):
            doc["supports"][support] = dict(assemblies=[name], assembly_ids=[name])
        doc["supports"][rack] = dict(parts=["bp-212"], item_ids=[uid])
        doc["crane_parts"][uid] = dict(owner=name, slot=uid, support=rack, delivery_support="crane_rigging",
                                       stock_position=engine_stands.on_rack(uid, doc["sources"][uid]["position"])[0])
        carried.extend([name, f"booster_axle_{2*i-1}", f"booster_axle_{2*i}"])
        plates.append(uid)
        chambers.append(f"booster_chamber_{i}")
    doc["supports"]["service_bed"] = dict(assemblies=chambers, assembly_ids=chambers)
    doc["crane_rigging"] = dict(assemblies=carried, assembly_ids=carried, parts=["bp-212"], item_ids=plates)


def cart(number):
    return "engine_cart" if number == 1 else "engine_cart_2"


def crane_tasks(layout, park):
    crane = layout["crane"]
    doc = json.loads((ASSETS/"boosters/thrust.json").read_text())
    for number, engine in enumerate(doc["parents"], 1):
        engine_tasks(crane, doc, engine, park, number)
    crane["places"]["plate_rack"] = dict(title="Engine plates", supports=[f"plate_rack_{i}" for i in range(1, 5)])
    crane["places"]["service_bed"] = dict(title="Service bed", supports=["service_bed"])
    crane["places"]["engine_cart"] = dict(title="Engine cart", supports=[cart(1), cart(2)])
    crane["places"]["axle_block"] = dict(title="Axle block", supports=[doc["assemblies"][f"booster_axle_{i}"]["only_station"] for i in range(1, 5)])


def engine_tasks(crane, doc, engine, park, number):
    flange = doc["sources"][engine["base"]]["position"]
    seat, turned = engine_stands.on_cart(flange)
    home, lying = engine["home"], engine["home_rotation_degrees"]
    # The round opening's middle, where the chucks take it (WM5: A .180).
    pivot = [round(-flange[0], 4), round(.180-flange[1], 4), round(-flange[2], 4)]
    task = f"flange_{number}"
    crane["tasks"][task] = dict(
        payload="assembly", title="Joint flange", owner=engine["id"], slot="", load_uid=engine["id"], source_support=f"plate_rack_{2*number-1}", support="crane_rigging",
        receiver_support=cart(number), source_equipment="engine_rack", receiver_equipment="engine_cart", rig_adapter="engine_head", secured=dict(milestone=""),
        sign=False, console_position=crane["tasks"]["wedge_1"]["console_position"], park_position=list(park),
        overhead_y=23., up_y=HIGH, endpoint_ids=["magnet_a", "magnet_b", "magnet_c", "magnet_d"], hanger=dict(PLATE, pivot=pivot),
        spreader_points=[[x, 0, z] for x, z in LANDS], sweep_rig=True, rack_contacts=[], approach=dict(axis=[0, -1, 0], distance=.5),
        magnetic_points={f"land_{i}": [round(pivot[0]+x, 4), round(pivot[1]-LAND, 4), round(pivot[2]-z, 4)] for i, (x, z) in enumerate(LANDS, 1)},
        # What is lit on the load: the opening's rim.
        handle_points={f"land_{i}": [round(pivot[0]+x, 4), -.0125, round(pivot[2]+z, 4)] for i, (x, z) in enumerate(((-.3, 0), (.3, 0), (0, -.3), (0, .3)), 1)},
        rig_clearance=round(PLATE["above"]-LAND, 3),
        source_pose=dict(position=home, rotation_degrees=lying), receiver_pose=dict(position=seat, rotation_degrees=turned),
        **plan(home, seat, lift=[up(1.), up(HIGH-home[1])], approach=[up(.7), up(.2), up(0)], order="zx",
               rotations=dict(source=lying, lift=[lying, turned], carry=turned)))
    crane["ride"]["routes"][task] = dict(
        side=[-1, 0, 0], offset=2.35, deck_y=-1.7, boarding_offset=[1., .035, 2.72],
        pickup_capture=dict(radius=.55, height=1.1), landing_capture=dict(radius=.4, height=.85))
    if task in crane["order"]:
        crane["order"].remove(task)
    crane["order"].insert(crane["order"].index("backpack_store"), task)
    axle_tasks(crane, doc, engine, seat, park, number)
    base_task(crane, doc, engine, park, number)
    chamber_tasks(crane, doc, engine, park, number)


def axle_tasks(crane, doc, engine, flange_seat, park, number):
    """Each finished axle up off its shoulder, laid down in the air and its side plate stood on the flange."""
    from author_chamber import act, angles, mul
    over_x = euler_basis([180, 0, 0])
    for local, side in ((1, 1), (2, -1)):
        i = 2*number-2+local
        task, name = f"axle_{i}", f"booster_axle_{i}"
        axle, slot = doc["assemblies"][name], doc["assemblies"][engine["id"]]["slots"][task]
        shoulder = engine_stands.bed()["shoulders"][i-1]
        hold = axle["station_hold"]
        home, lying = [round(a+b, 4) for a, b in zip(shoulder, hold["position"])], hold["rotation_degrees"]
        seat = [round(a+b, 6) for a, b in zip(flange_seat, act(over_x, slot["snap_position"]))]
        turned = angles(mul(over_x, euler_basis(slot["snap_rotation_degrees"])))
        # Along the axle from its middle to over the shoulder, on the side away from the tongue.
        pivot = [round(engine_stands.AXLE_TOP-GRIP-doc["sources"][axle["root_slot"]]["position"][0], 4), 0, 0]
        crane["tasks"][task] = dict(
            payload="assembly", title="Axle", owner=engine["id"], slot=task, load_uid=name, source_support=axle["only_station"], source_station=True, support="crane_rigging",
            source_equipment="engine_bed", receiver_equipment="engine_cart", receiver_place="engine_cart", rig_adapter="engine_head", secured=dict(milestone=f"axled_{local}", after="piped" if local == 1 else "axled_1"),
            sign=False, console_position=crane["tasks"][f"flange_{number}"]["console_position"], park_position=list(park),
            overhead_y=23., up_y=AXLE_HIGH, endpoint_ids=["magnet_a", "magnet_b", "magnet_c", "magnet_d"], hanger=dict(AXLE, pivot=pivot, slew=-90*side),
            spreader_points=[[x, 0, z] for x, z in LANDS], sweep_rig=True, rack_contacts=[], approach=dict(axis=[0, -1, 0], distance=.5),
            # The bridge's lands over the axle as it stands: up is away from its tongue, east its key's left.
            magnetic_points={f"land_{j}": [round(pivot[0]-LAND, 4), round(z, 4), round(-x, 4)] for j, (x, z) in enumerate(LANDS, 1)},
            # What is lit on the load: where the grips take it.
            handle_points={f"land_{j}": p for j, p in enumerate(([pivot[0], 0, .146], [pivot[0], 0, -.146], [pivot[0], .146, 0], [pivot[0], -.146, 0]), 1)},
            rig_clearance=round(AXLE["above"]-LAND, 3),
            source_pose=dict(position=home, rotation_degrees=lying), receiver_pose=dict(position=seat, rotation_degrees=turned),
            **plan(home, seat, lift=[up(round(AXLE_HIGH-home[1], 4))], approach=[up(.7), up(.2), up(0)], order="zx",
                   rotations=dict(source=lying, lift=[lying], carry=turned)))
        crane["ride"]["routes"][task] = dict(
            side=[-1, 0, 0], offset=2.35, deck_y=-1.7, boarding_offset=[1., .035, 2.72], standing=[.25, -.3],
            pickup_capture=dict(radius=.55, height=1.1), landing_capture=dict(radius=.4, height=.85))
        if task in crane["order"]:
            crane["order"].remove(task)
        crane["order"].insert(crane["order"].index("backpack_store"), task)


def chamber_tasks(crane, doc, engine, park, number):
    """The first chamber, turned over and with its rings on, from the low bed onto the service bed's
    shoes, and from there onto the pump. The shoes go in under it by hand, and out again
    (scripts/engine_bed.gd); on the pump the magnets hold it until the barrel does."""
    from author_chamber import act
    built = json.loads((ASSETS/"boosters/chamber.json").read_text())
    name, turned = f"booster_chamber_{number}", [180, 0, 0]
    at = built["sources"][built["assemblies"][name]["root_slot"]]["position"]
    pivot = [round(0-at[0], 4), round(RIM_AT-at[1], 4), round(0-at[2], 4)]
    bed = engine_stands.on_bed(at)[0]
    slot = doc["assemblies"][engine["id"]]["slots"]["chamber"]
    seat = [round(a+b, 6) for a, b in zip(crane["tasks"][f"flange_{number}"]["receiver_pose"]["position"], act(euler_basis(turned), slot["snap_position"]))]
    common = dict(
        payload="assembly", title="Booster chamber", load_uid=name, support="crane_rigging", rig_adapter="engine_head",
        sign=False, console_position=crane["tasks"][f"flange_{number}"]["console_position"], park_position=list(park),
        overhead_y=23., endpoint_ids=["magnet_a", "magnet_b", "magnet_c", "magnet_d"], hanger=dict(RIM, pivot=pivot),
        spreader_points=[[x, 0, z] for x, z in LANDS], sweep_rig=True, rack_contacts=[], approach=dict(axis=[0, -1, 0], distance=.5),
        magnetic_points={f"land_{i}": [round(pivot[0]+x, 4), round(pivot[1]-LAND, 4), round(pivot[2]-z, 4)] for i, (x, z) in enumerate(LANDS, 1)},
        # What is lit on the load: its rim, where the fingers take it.
        handle_points=crane["tasks"][f"chamber_over_{number}"]["handle_points"], rig_clearance=round(RIM["above"]-LAND, 3))
    home = crane["tasks"][f"chamber_over_{number}"]["receiver_pose"]["position"]
    # Cross above the empty first bed into its clear lane before travelling south.
    # Directly south of the second bed the gantry rope rig occupies the crossing.
    lift = [up(1.), up(HIGH-home[1])]
    if number == 2:
        lane = crane["tasks"]["chamber_over_1"]["receiver_pose"]["position"][0]
        lift.append([round(lane-home[0], 4), HIGH-home[1], 0])
    trips = {
        f"service_{number}": dict(common, owner=name, slot="", source_support=f"chamber_bed_over_{number}", receiver_support="service_bed", source_equipment="engine_head", receiver_equipment="engine_bed",
                       secured=dict(milestone=""), up_y=HIGH, source_pose=dict(position=home, rotation_degrees=turned), receiver_pose=dict(position=bed, rotation_degrees=turned),
                       **plan(home, bed, lift=lift, approach=[up(.7), up(.2), up(0)], order="zx")),
        f"joined_{number}": dict(common, owner=engine["id"], slot="chamber", source_support="service_bed", source_equipment="engine_bed", receiver_equipment="engine_cart", receiver_place="engine_cart",
                      secured=dict(milestone="bolted", after="sealed_ports"), up_y=OVER_BED, source_pose=dict(position=bed, rotation_degrees=turned), receiver_pose=dict(position=seat, rotation_degrees=turned),
                      **plan(bed, seat, lift=[up(.4), up(round(OVER_BED-bed[1], 4))], approach=[up(.7), up(.2), up(0)], order="xz"))}
    for task, spec in trips.items():
        crane["tasks"][task] = spec
        crane["ride"]["routes"][task] = dict(
            side=[0, 0, 1], offset=2.35, deck_y=-1.7, boarding_offset=[1., .035, 2.72], seat_holds=False,
            pickup_capture=dict(radius=.55, height=1.1), landing_capture=dict(radius=.4, height=.85))
        if task in crane["order"]:
            crane["order"].remove(task)
        crane["order"].insert(crane["order"].index("backpack_store"), task)


def base_task(crane, doc, engine, park, number):
    """The base plate from under the first flange's rests, over the air way's end onto the frame."""
    uid, task = f"BP-212__00{number}", f"base_{number}"
    at = doc["sources"][uid]["position"]
    home, lying = engine_stands.on_rack(uid, at)
    seat, turned = engine_stands.on_cart(at)
    # Its round opening's middle, where the chucks take it (WM5: A -.357).
    pivot = [round(-at[0], 4), round(-.357-at[1], 4), round(-at[2], 4)]
    flange = crane["tasks"][f"flange_{number}"]
    crane["tasks"][task] = dict(
        payload="part", title="Base plate", owner=engine["id"], slot=uid, load_uid=uid, source_support=f"plate_rack_{2*number}", support="crane_rigging",
        source_equipment="engine_rack", receiver_equipment="engine_cart", receiver_place="engine_cart", rig_adapter="engine_head", secured=dict(milestone="based", after="sealed"),
        sign=False, console_position=flange["console_position"], park_position=list(park),
        overhead_y=23., up_y=HIGH, endpoint_ids=["magnet_a", "magnet_b", "magnet_c", "magnet_d"], hanger=dict(PLATE, pivot=pivot),
        spreader_points=[[x, 0, z] for x, z in LANDS], sweep_rig=True, rack_contacts=[], approach=dict(axis=[0, -1, 0], distance=.5),
        magnetic_points={f"land_{i}": [round(pivot[0]+x, 4), round(pivot[1]-LAND, 4), round(pivot[2]-z, 4)] for i, (x, z) in enumerate(LANDS, 1)},
        # What is lit on the load: the opening's rim.
        handle_points={f"land_{i}": [round(pivot[0]+x, 4), -.034, round(pivot[2]+z, 4)] for i, (x, z) in enumerate(((-.3, 0), (.3, 0), (0, -.3), (0, .3)), 1)},
        rig_clearance=round(PLATE["above"]-LAND, 3),
        source_pose=dict(position=home, rotation_degrees=lying), receiver_pose=dict(position=seat, rotation_degrees=turned),
        **plan(home, seat, lift=[up(1.), up(HIGH-home[1])], approach=[up(.7), up(.2), up(0)], order="zx",
               rotations=dict(source=lying, lift=[lying, turned], carry=turned)))
    crane["ride"]["routes"][task] = dict(
        side=[-1, 0, 0], offset=2.35, deck_y=-1.7, boarding_offset=[1., .035, 2.72],
        pickup_capture=dict(radius=.55, height=1.1), landing_capture=dict(radius=.4, height=.85))
    if task in crane["order"]:
        crane["order"].remove(task)
    crane["order"].insert(crane["order"].index("backpack_store"), task)
