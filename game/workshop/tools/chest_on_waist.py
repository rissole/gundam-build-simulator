"""From the four CH-261 lifting posts to the waist. Dimensions in game axes."""
from crane_routes import plan, up

BASE = "chest_base"
BEFORE_FLIGHT = ("powered", "frame_side_r_bolted", "frame_side_l_bolted", "chest_turn_bolted", "left_chest_turn_bolted",
                 "backs_hooked", "tie_right_bolted", "tie_left_bolted", "roof_secured",
                 "mount_cover_right", "mount_cover_left", "mount_belly_panel", "mount_belly_top")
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
        [sid for key in BEFORE_FLIGHT for sid in base["milestones"][key]] + ["cockpit_frame", "intake_right", "intake_left"]))
    # The belly flies tucked up. Bolted down, it is pulled over the waist (belly.down).
    base["facing"]["trials"]["belly_down"] = dict(target="belly_bottom", label="Pull strap", verb="Pull", grip="CH-958",
        grip_at=[0,-.12,.0425],  # the end that shows under the plates
        requires=["belly_top"],
        after=[dict(owner="pelvis", milestone="chest_connected"), dict(owner=BASE, milestone="corners")])
    # The covers are built before the flight, and hook over the rear waist bolts after it. The pull ends the chest.
    built = steps["chest_corners"][1]
    hooked = [page for page in built if page[0] == BASE]
    built[:] = [page for page in built if page[0] != BASE]
    steps["chest"] = ("Chest delivery", [["pelvis", n] for n in (26, 27, 28)] + hooked + [["pelvis", 25]])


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


def local(point):
    """Convert a receiver point from flange coordinates to CH-101 coordinates."""
    return [round(x-y, 6) for x,y in zip(point, ROOT)]


def receivers(trial, chest, pelvis):
    """Keep downstream manuals numbered as authored. Bind every receiver to the same beam."""
    seat = pelvis["slots"]["chest"]
    seat.update(assembly=BASE, milestone="flight", snap_position=[.83,2.15,0], label="Chest")
    belly, flight_page, bolts, plugs = pelvis["manual"][25:29]
    down = dict(machine="armour_drive", owner=BASE, turned="belly_down")
    belly.clear()
    belly.update(title="Pull the belly down", view="components", slots=[], goal="Pull the yellow strap from a front rope until the belly locks down.",
                 objectives=[dict(op="operate", machine="armour_drive", command="belly_down", completed_by=down)],
                 completed_by=down)
    flight_page.update(title="Fly the chest to the waist", goal="Crane the raised chest onto the waist keys.")
    flight_page.pop("diagram_views")
    release = flight_page["objectives"].pop()
    assert release["command"] == "ride_release"
    landed = dict(owner="pelvis",slot="chest")
    flight_page["completed_by"] = dict(all=[landed])
    for obj in flight_page["objectives"]:
        obj["completed_by"] = landed
    for page, title, goal in (
        (bolts, "Four waist bolts", "Close the upper gantry. Fit a washer and bolt at each corner from the ropes. Release the magnets."),
        (plugs, "Two service plugs", "Plug both service lines into the waist from the outer rear ropes.")):
        page.update(title=title,goal=goal)
        page.pop("note", None)
        for sid in page["slots"]:
            pelvis["slots"][sid].update(requires_state=dict(machine="workshop_access",state=dict(upper_closed=True)),
                                        state_refusal="Close the upper gantry", fitting_only=True)
        for view in page["diagram_views"]:
            view["context"] = [k for k in view["context"] if k.startswith("PV-")]
            view.pop("offsets", None)
    for sid in plugs["slots"]:
        pelvis["slots"][sid]["requires_crane_clear"] = BASE
    released = release["completed_by"]
    bolts["objectives"] = [dict(op="operate",machine="workshop_access",command="upper_close",completed_by=released),
                           dict(op="fit",slots=bolts["slots"]), release]
    bolts["completed_by"] = dict(all=[released]+[dict(owner="pelvis",slot=s) for s in bolts["slots"]])
    bolts["machine_scope"] = dict(service_crane=dict(task="chest"))

    for slot in chest["slots"].values():
        source = trial["sources"][slot["pose_source"]]
        if "snap_position" not in slot:
            slot["snap_rotation_degrees"] = source["rotation_degrees"]
        slot["snap_position"] = local(slot.get("snap_position",source["position"]))
    for page in chest["manual"]:
        for view in page.get("diagram_views", []):
            view["context"] = [uid for uid in view.get("context",[]) if uid not in chest["context_sources"]]
    chest.update(title="Chest connections",context_sources=[],supplied_milestones=[])
    chest["milestones"].pop("prepared")
    chest["manual"][0] = dict(title="Chest connections",view="overview",slots=[])
    equipment = trial["equipment"]
    for spec in [*equipment.values(), *equipment["receivers"].values()]:
        if not isinstance(spec,dict) or spec.get("owner") != "chest":
            continue
        spec["owner"] = BASE
        for field in ("seat", "panel", "connection", "isolation"):
            if field not in spec:
                continue
            if isinstance(spec[field],dict):
                spec[field]["position"] = local(spec[field]["position"])
            else:
                spec[field] = local(spec[field])
        for field in ("strut_a","service_fixed"):
            if field in spec:
                spec[field] = [local(p) for p in spec[field]]
    # References include qualified milestones and controlled mount slots.
    def bind(obj):
        if isinstance(obj,list):
            return [bind(v) for v in obj]
        if isinstance(obj,dict):
            return {k: BASE if k=="owner" and v=="chest" else bind(v) for k,v in obj.items()}
        if isinstance(obj,str) and obj.startswith(("chest:", "chest.")):
            return BASE+obj[5:]
        return obj
    trial["equipment"] = bind(equipment)
    trial["robot"] = bind(trial["robot"])
    playable = trial["robot"]["playable_slots"]
    playable[BASE] = playable.pop("chest")
    chest["manual"] = bind(chest["manual"])


def covers(chest, bench, page, definitions, built):
    """coreframe.k1..k4 and m1. Hooks face forward, the key faces the rear rope."""
    from chest_core_frame import stroke
    from chest_cage import hand
    rows = {p["page"]: p["slots"] for p in chest["order"] if p["sub"]=="coreframe"}
    base = definitions[BASE]
    owners = ["frame_corner_r","frame_corner_l"]
    for i, owner in enumerate(owners):
        side = ("Right","Left")[i]
        root, *rest = rows["k1"][i::2]
        bench(owner, side+" corner cover", root, ("prep","prep2")[i], [0,0,0])
        spec = definitions[owner]
        spec["milestones"]["ready"].append(root)
        hooks, screws = rest[:3], rest[3:]
        page(owner, side+" cover hooks", "Set the plate on stand "+"AB"[i]+". Screw on the three hooks.",
             [[root],hooks,screws])
        seal, corner, *bolts = rows["k2"][i::2]
        page(owner, side+" ivory corner", "Fit the rubber and screw on the ivory corner.",
             [[seal],[corner],bolts],screws)
        rim, nut = rows["k3"][i::2]
        window = page(owner,side+" lower window","Fit the rim. Turn the cover and tighten the ring nut.",
                      [[rim],[nut]],bolts)
        stroke(window,owner,spec,nut,"wind","Tighten",[0,0,-1],.014,.75,.1,[0,.008])
        guide, spring, key, pin = rows["k4"][i::2]
        page(owner,side+" cover key","Fit the guide, spring and key. Tap the pin through the key.",
             [[guide],[spring],[key],[pin]],[nut])
        spec["slots"][guide].update(requires_state=dict(machine="thread_wind",state={"wound:"+owner+"."+nut:True}),
                                     state_refusal="Tighten the ring nut")
        latch = spec["slots"][key]
        hand(latch,"quarter","Push and turn",[0,0,1],.022,.25,.014)
        latch["wind"].update(at=[.021,.03],after_hook=BASE+"."+owner)
        for uid in (pin,spring):
            spec["slots"][uid].update(render="separate",key_follower=key,spring=uid==spring)
    for i,owner in enumerate(owners):
        side = ("Right","Left")[i]
        step = page(BASE,side+" corner cover","From the rear rope, slide the cover under the plate. Drop the hooks and turn the key.",
                    [[owner]],built["frame_side_"+("r","l")[i]+"_bolted"])
        gates = [dict(owner="pelvis",slot=s,refusal="Bolt the chest down")
                 for s in ("chest","chest/bolt_1","chest/bolt_2","chest/bolt_3","chest/bolt_4")]
        gates.append(dict(machine="workshop_access",state=dict(upper_closed=True),refusal="Close the upper gantry"))
        slot = base["slots"][owner]
        slot.update(access_policy="mounted",requires_state=dict(all=gates),state_refusal="Bolt the chest down")
        stroke(step,BASE,base,owner,"slide","Slide in",[0,0,1],.40,0,.035,[0,.02])
        # coreframe.py PATH in game coordinates. The last pull seats all three hooks.
        x = -.085 if not i else .085
        slot["wind"].update(press_offset=[0,.020,0],path=[[x,.020,.40],[x,.020,.0225],[0,.020,.0225],[0,.020,0]])
        key = rows["k4"][4+i]
        done = dict(machine="thread_wind",state={"wound:"+owner+"."+key:True})
        step["objectives"].append(dict(op="operate",machine="thread_wind",command="quarter",completed_by=done))
        step["completed_by"]["all"].append(done)
    built["corners"] = owners
