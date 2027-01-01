"""Rings travel mouth up to the table. The complete bell turns over into its cradle."""
import json
from math import sqrt

from bell_lip_storage import TURN, PADS, lower_ring, flight, rest, rider
from crane_routes import plan, up
from workshop_zones import ASSETS

# The second build reuses the table support, but its controller, saddle
# and three stock identities are independent of the first build.
TABLE = "bell_table_1"
BELLS = {i: f"booster_bell_{i}" for i in PADS}
BEDS = {i: f"bell_bed_{i}" for i in PADS}
OVERS = {i: f"bell_over_{i}" for i in PADS}
NECKS = {i: f"BP-251__{i:03d}" for i in PADS}
UPPERS = {i: f"BP-256__{i:03d}" for i in PADS}
LOWERS = {i: f"BP-267__{i:03d}" for i in PADS}
BELL, BED, OVER = BELLS[1], BEDS[1], OVERS[1]
NECK, UPPER, LOWER = NECKS[1], UPPERS[1], LOWERS[1]
RINGS = {i: (NECKS[i], UPPERS[i], LOWERS[i]) for i in PADS}
UNIT = {uid: i for i, row in RINGS.items() for uid in row}
PARTS = tuple(uid for row in RINGS.values() for uid in row[1:])
ROLE = {uid: name for row in RINGS.values() for uid, name in zip(row, ("neck", "upper", "lower"))}
RACK = {uid: f"bell_{ROLE[uid]}_rack_{i}" for uid, i in UNIT.items()}
TASK = {uid: f"bell_{ROLE[uid]}_{i}" for uid, i in UNIT.items()}
TURNED = [180, 0, 0]
# Local heights of each ring's bottom, top and lifting radius, in the bell drawing.
FACES = {"BP-251": (.220, -.160, .436), "BP-256": (-.1325, -.240, .5505)}


def machine(name, unit):
    return name if unit == 1 else f"{name}_{unit}"


def position(uid, sources, landed=False):
    """The parent and its loose upper ring each travel about their own mesh datum."""
    family = sources[uid]["family"]
    x, y, z = TURN if landed else PADS[UNIT[uid]][family]
    a, b, c = sources[uid]["position"]
    bottom = FACES["BP-251" if landed else family][0]
    return [round(x+a, 7), round(y+bottom-b, 7), round(z-c, 7)]


def register(doc):
    owners = list(BELLS.values())
    supports = doc["supports"] = {TABLE: dict(assemblies=owners, assembly_ids=owners)}
    loads = doc["crane_parts"] = {}
    for unit, owner in BELLS.items():
        for at in (RACK[NECKS[unit]], BEDS[unit]):
            supports[at] = dict(assemblies=[owner], assembly_ids=[owner])
        for uid in RINGS[unit][1:]:
            family = doc["sources"][uid]["family"].lower()
            supports[RACK[uid]] = dict(parts=[family], item_ids=[uid])
            loads[uid] = dict(owner=owner, slot=uid, support=RACK[uid], delivery_support="crane_rigging",
                              stock_position=geometry(uid, doc["sources"])["source_pose"]["position"])
    doc["crane_rigging"] = dict(assemblies=owners, assembly_ids=owners,
                               parts=[doc["sources"][uid]["family"].lower() for uid in RINGS[1][1:]],
                               item_ids=list(PARTS))


def geometry(uid, sources):
    unit = UNIT[uid]
    if uid == LOWERS[unit]:
        return lower_ring(unit, sources)
    family = sources[uid]["family"]
    start, end = position(uid, sources), position(uid, sources, True)
    # A diagonal on the neck lies between adjacent bolt holes.
    x, y, z = sources[uid]["position"]
    radius = round(FACES[family][2] / sqrt(2), 6)
    feet = [(u*radius, v*radius) for u in (-1, 1) for v in (-1, 1)]
    points = {f"land_{i}": [round(a-x, 6), round(FACES[family][1]-y, 6), round(-b-z, 6)]
              for i, (a, b) in enumerate(feet, 1)}
    return dict(magnetic_points=points, spreader_points=[[a, 0, b] for a, b in feet],
                rig_clearance=2.6, sweep_rig=True,
                level_contact=dict(lift=.06, seat=.15, rests=[rest(family, unit)]),
                source_pose=dict(position=start, rotation_degrees=TURNED),
                receiver_pose=dict(position=end, rotation_degrees=TURNED), **flight(start, end))


def crane_tasks(layout, park):
    crane = layout["crane"]
    sources = json.loads((ASSETS/"boosters/bell.json").read_text())["sources"]
    crane["places"]["bell_rack"] = dict(title="Bell rings", supports=list(RACK.values()))
    crane["places"][TABLE] = dict(title="Bell turntable", supports=[TABLE])
    for unit in BELLS:
        ring_tasks(crane, park, sources, unit)
        turnover(crane, park, unit)


def ring_tasks(crane, park, sources, unit):
    owner = BELLS[unit]
    for uid in RINGS[unit]:
        if uid == NECKS[unit]:
            load = dict(payload="assembly", title="Neck ring", load_uid=owner, slot="", receiver_support=TABLE,
                        secured=dict(milestone=""))
        else:
            upper = uid == UPPERS[unit]
            load = dict(payload="part", title="Upper ring" if upper else "Lower ring", load_uid=uid, slot=uid,
                        receiver_place=TABLE, secured=dict(milestone="bolted" if upper else "wedged",
                                                          after="sealed" if upper else "gasket"))
        task = TASK[uid]
        crane["tasks"][task] = dict(
            **load, owner=owner, source_support=RACK[uid], support="crane_rigging", source_equipment="bell_rack",
            receiver_equipment=machine("bell_table", unit), sign=False,
            console_position=crane["tasks"]["wedge_1"]["console_position"],
            park_position=list(park), overhead_y=23., up_y=10., endpoint_ids=["magnet_a", "magnet_b", "magnet_c", "magnet_d"],
            rack_contacts=[], approach=dict(axis=[0, -1, 0], distance=.5), **geometry(uid, sources))
        crane["ride"]["routes"][task] = dict(
            **rider(unit, sources[uid]["family"]), boarding_offset=[-.15, .035, 2.],
            pickup_capture=dict(radius=.55, height=1.1), landing_capture=dict(radius=.4, height=.85))
        if task in crane["order"]:
            crane["order"].remove(task)
        crane["order"].insert(crane["order"].index("backpack_store"), task)


# Keyed pivots in workshop metres and the rig's yaw, rake and roll stops in
# drawing axes. Both seats share one translation. See rig-redesign/bell.py.
CRADLES = {
    1: ([3.8220628, 1.6686646, 1.9937010], [-100.99120, -6.53847, -2.21096]),
    2: ([1.0279989, 1.6687016, 1.9940167], [101.14904, 6.56909, -2.19294]),
}


def turnover_geometry(unit, source):
    """Plan the straight strokes at the pivot. The assembly origin is the neck."""
    from author_chamber import about, act, angles, mul, vec
    from workshop_zones import euler_basis

    # The neck datum is 30 mm above the drawing origin, the pivot 655 mm below it.
    local = [0, -.685, 0]
    home = vec(a+b for a, b in zip(source["position"], act(euler_basis(source["rotation_degrees"]), local)))
    end, stops = CRADLES[unit]
    yaw, rake, roll = stops
    # Workshop X,Y,Z = drawing X,Z,-Y. Convert to the game's YXZ Euler order.
    seated = angles(mul(mul(about(1, yaw), about(2, -rake)), about(0, roll)))
    route = plan(home, end, lift=[up(10-home[1])], approach=[up(2.2), up(.2), up(0)], order="xz")
    pivots = route["route_positions"]
    # Hold the pivot at travel height while the three geared axes turn.
    pivots.insert(2, pivots[1])
    rotations = [source["rotation_degrees"]]*2 + [seated]*(len(pivots)-2)
    positions = [vec(a-b for a, b in zip(p, act(euler_basis(rotation), local)))
                 for p, rotation in zip(pivots, rotations)]
    return dict(source_pose=source, receiver_pose=dict(position=positions[-1], rotation_degrees=seated),
                route_positions=positions, route_rotations=rotations,
                pivot_local=local, pivot_route=pivots, turn_degrees=stops)


def turnover(crane, park, unit):
    """Board with the open attachment already hanging clear of the floor."""
    owner, bed, task = BELLS[unit], BEDS[unit], OVERS[unit]
    crane["places"][bed] = dict(title="Right cradle" if unit == 1 else "Left cradle", supports=[bed])
    feet = [(x, z) for x in (-.70, .70) for z in (-.35, .35)]
    # Feet on the fixed bridge use the level pivot frame. Cues on the jaws
    # use the neck datum and turn with the four cardinal lip windows.
    windows = [(0, -.85), (.85, 0), (0, .85), (-.85, 0)]
    crane["tasks"][task] = dict(
        payload="assembly", title="Booster bell", owner=owner, load_uid=owner, slot="", secured=dict(milestone=""),
        source_support=TABLE, receiver_support=bed, support="crane_rigging", source_equipment=machine("bell_table", unit),
        receiver_equipment=machine("bell_bed", unit), rig_adapter=machine("bell_turnover", unit), sign=False,
        console_position=crane["tasks"]["wedge_1"]["console_position"], park_position=list(park),
        overhead_y=23., up_y=10., endpoint_ids=["magnet_a", "magnet_b", "magnet_c", "magnet_d"],
        rack_contacts=[], approach=dict(axis=[0, -1, 0], distance=.5),
        magnetic_points={f"land_{i}": [x, 1.60, z] for i, (x, z) in enumerate(feet, 1)},
        handle_points={f"land_{i}": [x, -1.5135, z] for i, (x, z) in enumerate(windows, 1)},
        spreader_points=[[x, 0, z] for x, z in feet], rig_clearance=1.20, sweep_rig=True,
        **turnover_geometry(unit, crane["tasks"][TASK[NECKS[unit]]]["receiver_pose"]))
    crane["ride"]["routes"][task] = dict(
        side=[0, 0, 1], offset=2.60, deck_y=-2.20, boarding_offset=[-.15, 1.55, 2.],
        standing=[-.30, 0], seat_holds=False,
        pickup_capture=dict(radius=.4, height=1.5), landing_capture=dict(radius=.4, height=.85))
    if task in crane["order"]:
        crane["order"].remove(task)
    crane["order"].insert(crane["order"].index("backpack_store"), task)
