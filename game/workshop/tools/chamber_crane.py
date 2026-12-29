"""The booster chambers' crane trips: a wedge ring onto its screw ring, a chamber turned over on the low
bed, and its rings, turned over too, onto it (WB3, WB4)."""
import json
import math

from chamber_storage import FLARES, WEDGES, ROW_Z, PAD
from crane_routes import plan, up
from workshop_zones import ASSETS, euler_basis

# Native BP-156 mesh datum in level (u, w, -v) axes, before the nine-hole
# offset of the *assembled* left pair. Both wedges travel the same way up.
PIVOT = (.018, .207, 0)
LIP = .240
FEET = (105, 225, 345)
# The two frames that come with the hook (models/rigs/chamber-frames). `pivot` is the middle of a frame's
# collar and of its trunnions in the load, `yaw` and `turn` how the collar stands at the pickup and how far
# it goes round its trunnions, `slew` how far the hanger goes round meanwhile, all in degrees; `above`:
# the spreader over the pivot; `reel`: how much higher the empty frame hangs; `clear`: the least height of the pivot for the turn.
CENTRE = -1.64
GUIDE_VANES = -.90
CHAMBER = dict(kind="rim", pivot=[0, round(-1.36-CENTRE, 6), 0], yaw=0, turn=-180, slew=0, above=2.925, reel=1.80, clear=1.60)
RINGS = dict(kind="ring", pivot=[round(-.040-PIVOT[0], 6), round(.215-PIVOT[1], 6), 0], yaw=90, turn=171.1504, above=3.345, reel=2.15, clear=2.35)
SLEW = {1: -168.8299, 2: -11.3299}
LANDS = [(-.22, -.09), (.22, -.09), (-.22, .09), (.22, .09)]
RIM = (56.25, 146.25, 236.25, 326.25)
HOOKS = (85, 175, 265, 355)


def stock_position(i, offset):
    return [round(a+b+c, 7) for a, b, c in zip((WEDGES[i-1], PAD-LIP, ROW_Z), PIVOT, offset)]


def register(doc):
    """The same two stock identities transfer to the crane and then the slots."""
    parts = doc.setdefault("crane_parts", {})
    supports = doc.setdefault("supports", {})
    rig = doc.setdefault("crane_rigging", {})
    rig.setdefault("parts", []).append("bp-156")
    for i in (1, 2):
        uid, support = f"BP-156__{i:03d}", f"wedge_stand_{i}"
        rig.setdefault("item_ids", []).append(uid)
        supports[support] = dict(parts=["bp-156"], item_ids=[uid])
        parts[uid] = dict(owner=f"booster_ring_{i}", slot=uid, support=support,
                          stock_position=stock_position(i, doc["assemblies"][f"booster_ring_{i}"]["slots"][uid]["snap_position"]), delivery_support="crane_rigging")
        for name in (f"booster_chamber_{i}", f"booster_ring_{i}"):
            for field in ("assemblies", "assembly_ids"):
                rig.setdefault(field, []).append(name)
        supports[over(i)] = dict(assemblies=[f"booster_chamber_{i}"], assembly_ids=[f"booster_chamber_{i}"])


def over(i):
    """The support a chamber stands on upside down, where it stood upright before."""
    return f"chamber_bed_over_{i}"


def crane_tasks(layout, data, park):
    """WB3's 10 m transverse carry. The rider faces north, beside the load."""
    crane = layout["crane"]
    bench = next(b for b in data["parts_hall"]["benches"] if b["id"] == "bench_4")
    # The steel legs straddle three supports on the low bench. The magnetic
    # points are the tops of their stems. The feet extend under the inner lip.
    doc = json.loads((ASSETS/"boosters/chamber.json").read_text())
    slots = [doc["assemblies"][f"booster_ring_{i}"]["slots"][f"BP-156__{i:03d}"] for i in (1, 2)]
    offset = slots[0]["snap_position"]
    rotation = slots[0]["snap_rotation_degrees"]
    assert slots[1]["snap_position"] == offset and slots[1]["snap_rotation_degrees"] == rotation
    origin = [a+b for a,b in zip(PIVOT, offset)]
    basis = euler_basis(rotation)
    def local(p):
        return [round(sum(v*(a-b) for v, a, b in zip(axis, p, origin)), 8) for axis in zip(*basis)]
    anchors = [[round(.327*math.cos(math.radians(a)), 8), 0, round(-.327*math.sin(math.radians(a)), 8)]
               for a in FEET]
    points = {f"shoe_{a}": local((x, .525, z)) for a, (x, _, z) in zip(FEET, anchors)}
    for i, station in enumerate(bench["stations"], 1):
        task = f"wedge_{i}"
        source = f"wedge_stand_{i}"
        start = doc["crane_parts"][f"BP-156__{i:03d}"]["stock_position"]
        seat = [round(station[k]+a, 7) for k, a in zip("xyz", offset)]
        high = 10+origin[1]-LIP
        crane["tasks"][task] = dict(
            title="Wedge ring", owner=f"booster_ring_{i}", slot=f"BP-156__{i:03d}",
            load_uid=f"BP-156__{i:03d}", source_support=source, support="crane_rigging",
            receiver_equipment="ring_catch", receiver_place=station["id"], secured=dict(milestone="ready", after="pilot"),
            sign=False, up_y=high, console_position=data["crane"]["console"], park_position=list(park),
            overhead_y=23., endpoint_ids=["magnet_a", "magnet_b", "magnet_c"],
            magnetic_points=points, magnetic_normal=local((origin[0], origin[1]+1, origin[2])),
            spreader_points=anchors, rig_adapter="ring_catch", feet=list(FEET),
            # Level over them the ring may touch what it stands on, and what it goes to.
            level_contact=dict(lift=.05, seat=.3, rests=[f"chamber_pad_{i}_{j}" for j in (1, 2, 3)]),
            rig_clearance=3.215, sweep_rig=True, rack_contacts=[],
            source_pose=dict(position=start, rotation_degrees=rotation),
            receiver_pose=dict(position=seat, rotation_degrees=rotation),
            approach=dict(axis=[0,-1,0], distance=.5),
            **plan(start, seat, lift=[up(high-start[1])], approach=[up(high-seat[1]), up(.5), up(0)], order="xz"))
        crane["ride"]["routes"][task] = dict(
            side=[0,0,1], offset=2.35, deck_y=-1.7, boarding_offset=[1.,.035,2.72],
            pickup_capture=dict(radius=.55, height=1.1), landing_capture=dict(radius=.4, height=.85))
        if task in crane["order"]:
            crane["order"].remove(task)
        crane["order"].insert(crane["order"].index("backpack_store"), task)
    crane["places"]["wedge_bench"] = dict(title="Wedge rings", supports=["wedge_stand_1", "wedge_stand_2"])
    crane["places"]["ring_bench"] = dict(title=bench["title"], supports=[s["id"] for s in bench["stations"]])
    turning_tasks(layout, bench, doc, park)


def turning_tasks(layout, bench, doc, park):
    """Each chamber up off its flare, over and down on its guide vanes; then its rings from Workbench 4,
    over and down on the flare. Both hang in a frame that comes with the hook (scripts/chamber_frames.gd)."""
    from author_chamber import act, angles, mul
    crane = layout["crane"]
    order = crane["order"]
    over_x = euler_basis([180, 0, 0])
    for i, station in enumerate(bench["stations"], 1):
        name, ring = f"booster_chamber_{i}", f"booster_ring_{i}"
        x = FLARES[i-1]
        home = next(p["home"] for p in doc["parents"] if p["id"] == name)
        seat = [x, round(PAD+GUIDE_VANES-CENTRE, 6), ROW_Z]
        slot = doc["assemblies"][name]["slots"]["ring"]
        fitted = [round(a+b, 7) for a, b in zip(seat, act(over_x, slot["snap_position"]))]
        fitted_turn = angles(mul(over_x, euler_basis(slot["snap_rotation_degrees"])))
        bench_at = [station[k] for k in "xyz"]
        high = round(10+PIVOT[1]-.060, 6)
        rings = dict(RINGS, slew=SLEW[i])
        def handles(points):
            return {f"land_{j}": [round(v, 6) for v in p] for j, p in enumerate(points, 1)}
        rim = [(.485*math.cos(math.radians(b)), -1.735-CENTRE, -.485*math.sin(math.radians(b))) for b in RIM]
        lip = [(.485*math.cos(math.radians(b))-PIVOT[0], .30-PIVOT[1], -.485*math.sin(math.radians(b))) for b in HOOKS]
        common = dict(payload="assembly", support="crane_rigging", receiver_equipment="chamber_frames", rig_adapter="chamber_frames",
                      sign=False, console_position=crane["tasks"][f"wedge_{i}"]["console_position"], park_position=list(park),
                      overhead_y=23., endpoint_ids=["magnet_a", "magnet_b", "magnet_c", "magnet_d"],
                      spreader_points=[[a, 0, b] for a, b in LANDS], sweep_rig=True, rack_contacts=[], approach=dict(axis=[0,-1,0], distance=.5))
        def lands(frame):
            return handles([(frame["pivot"][0]+a, frame["pivot"][1]+.900, frame["pivot"][2]+b) for a, b in LANDS])
        trips = {
            f"chamber_over_{i}": dict(
                common, title="Booster chamber", owner=name, slot="", load_uid=name, source_support=f"chamber_bed_{i}",
                receiver_support=over(i), source_equipment="chamber_frames", secured=dict(milestone=""), up_y=3.,
                turnover=CHAMBER, magnetic_points=lands(CHAMBER), handle_points=handles(rim), rig_clearance=CHAMBER["above"]-.9,
                source_pose=dict(position=list(home), rotation_degrees=[0,0,0]), receiver_pose=dict(position=seat, rotation_degrees=[180,0,0]),
                **plan(home, seat, lift=[up(2.4)], approach=[up(.7), up(.2), up(0)])),
            f"rings_over_{i}": dict(
                common, title="Chamber rings", owner=name, slot="ring", load_uid=ring, source_support=station["id"], source_station=True,
                source_equipment="ring_catch", receiver_place=over(i), secured=dict(milestone="ringed", after="valved"), up_y=high,
                turnover=rings, magnetic_points=lands(rings), handle_points=handles(lip), rig_clearance=rings["above"]-.9,
                source_pose=dict(position=bench_at, rotation_degrees=[0,0,0]), receiver_pose=dict(position=fitted, rotation_degrees=fitted_turn),
                **plan(bench_at, fitted, lift=[up(high-bench_at[1])], approach=[up(high-fitted[1]), up(.5), up(0)], order="zx"))}
        for task, spec in trips.items():
            crane["tasks"][task] = spec
            crane["ride"]["routes"][task] = dict(
                side=[0,0,1], offset=2.35, deck_y=-1.7, boarding_offset=[1.,.035,2.72], standing=[-.10,.15],
                pickup_capture=dict(radius=.55, height=1.1), landing_capture=dict(radius=.4, height=.85))
            if task in order:
                order.remove(task)
            order.insert(order.index("backpack_store"), task)
    crane["places"]["chamber_bed"] = dict(title="Low bed", supports=[f(i) for f in (lambda i:f"chamber_bed_{i}", over) for i in (1, 2)])
