"""From the four CH-261 lifting posts to the waist. Dimensions in game axes."""
from crane_routes import plan, up

BASE = "chest_base"
# Extend here with the other lanes' installed milestones (belly.htop, covers, panel).
BEFORE_FLIGHT = ("powered", "frame_side_r_bolted", "frame_side_l_bolted")
# CH-101__001, relative to the underside of the flange.
ROOT = [.83, .05, 0]


def build(doc, steps):
    base = doc["assemblies"][BASE]
    cockpit = doc["assemblies"]["cockpit_frame"]
    doc["supports"]["cockpit_passed"].pop("kept_out")
    base["slots"]["cockpit_frame"] = dict(assembly="cockpit_frame", label="Cockpit",
        milestone="ready", pose_source=cockpit["frame_source"], requires=[],
        support_required=True, source_supports=["cockpit_passed"])
    base["milestones"]["flight"] = list(dict.fromkeys(
        [sid for key in BEFORE_FLIGHT for sid in base["milestones"][key]] + ["cockpit_frame"]))
    steps["chest"] = ("Chest delivery", [["pelvis", n] for n in (26, 27, 28)])


def flight(crane, robot, console, park):
    order = crane["order"]
    for name in ("chest_store", "chest"):
        if name in order:
            order.remove(name)
    order.insert(order.index("core"), "chest")
    for group in (crane["tasks"], crane["ride"]["routes"], crane["places"]):
        group.pop("chest_store", None)
    crane["ride"]["routes"]["chest"]["seat_holds"] = False
    source = crane["tasks"]["side_beam_1"]["receiver_pose"]
    seat = [round(x+y, 4) for x,y in zip(robot["chest_seat"], ROOT)]
    pads = [(x,z) for x in (-1.15,1.15) for z in (-.65,.65)]
    crane["tasks"]["chest"] = dict(payload="assembly", load_uid=BASE, support="crane_rigging",
        endpoint_ids=["magnet_a","magnet_b","magnet_c","magnet_d"],
        magnetic_points={f"chest_pad_{i}":[round(x-.83,3),4.08,z] for i,(x,z) in enumerate(pads,1)},
        handle_points={f"chest_pad_{i}":[round(x-.83,3),4.08,-.85 if z<0 else 1.05] for i,(x,z) in enumerate(pads,1)},
        spreader_points=[[x,0,z] for x in [-1.3,1.3] for z in [-.8,.8]],
        rig_center_offset=[-.83,0,0], rig_clearance=1.8, up_y=18.81,
        rack_contacts=[],console_position=console,overhead_y=23.,park_position=list(park),
        title="Chest to waist",owner="pelvis",slot="chest",
        source_support="chest_lift_bed",source_equipment="chest_lift",receiver_equipment="module_supports",
        secured=dict(milestone="chest_secured"),source_pose=source,
        receiver_pose=dict(position=seat,rotation_degrees=[0,0,0]),
        **plan(source["position"],seat,lift=[up(11.88)],approach=[up(.18),up(.18),[0,0,0]],order="xz"),
        approach=dict(axis=[0,-1,0],distance=.18))
