"""BP-156 pickup from the low bench, level in the screw ring's bell frame."""
import json
import math

from chamber_storage import WEDGES, ROW_Z, PAD
from crane_routes import plan, up
from workshop_zones import ASSETS, euler_basis

# Native BP-156 mesh datum in level (u, w, -v) axes, before the nine-hole
# offset of the *assembled* left pair. Both wedges travel the same way up.
PIVOT = (.018, .207, 0)
LIP = .240
FEET = (105, 225, 345)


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
