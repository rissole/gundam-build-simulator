"""Right turning joint on stand S. All geometry is in chest coordinates."""
from itertools import groupby
from math import atan2, tau

ID, TITLE, MOTOR = "chest_turn", "Shoulder joint", "chest_hub_motor"
CENTER = [-.975, 1.10, 6.03]
OFFSET = [-1.6875, -14.4, 0]
PAGES = {
    "web": "Slide the web off the parts trolley into the fork. Close the clamps.",
    "inner": "Lay the inner race on the web. Start one screw and tighten the ring.",
    "teeth": "Turn the wheel three times. Seat the toothed ring and drive the three pins.",
    "drum": "Fit the ring screws. Lower the drum with the floor hoist and screw the drum down.",
    "outer": "Turn the wheel back. Lower the seal, ball cage and outer race.",
    "balls": "Drop a ball through the filler hole. Feed the remaining balls at the outer race.",
    "shut": "Seat the filler plug and drive the pin.",
    "grease": "Fit the seal and grease nipple. Pump grease into the race.",
    "plate": "Fit the turning plate. Start one screw, tighten the ring and spin the plate.",
    "stops": "Screw on the stop blocks with both rubber faces. Swing the plate between the stops.",
    "carrier": "Turn the wheel. Seat the planet carrier between the teeth and bolt the carrier down.",
    "pins": "Drive the planet pins and slide on the thrust washers.",
    "planets": "Slide on the planet wheels, bushes, washers and spring rings. Turn the carrier.",
    "tongue": "Seat the tongue head. Lower the long plate with the floor hoist and drive the pins. Bolt the head to the stand.",
    "close": "Sink the five screws into the long plate.",
    "m11": "Turn the wheel. Lower the shoulder motor between the planets and fit the six screws.",
    "brake": "Push the plate. Hold the yellow release and swing the joint back and forth. Insert the lock pin.",
}
FIRST = {"teeth": ["teeth_up"], "outer": ["race_up"], "carrier": ["carrier_up"], "m11": ["hub_up"], "brake": ["push", "swing"]}
LAST = {"web": "clamp", "grease": "pump", "plate": "spin", "stops": "stops", "planets": "walk", "tongue": "secure"}
RUN = {"inner": "inner", "plate": "bolts", "balls": "feed"}


def build(chest, steps):
    source = chest["sources"]
    pages = {p["page"]: p for p in chest["order"] if p.get("unit") == [1]
             and (p["sub"] == "turn" or p["sub"] == "hubmotor" and p["page"] == "m11")}
    slots, manual, gates, trials, runs, moving = {}, [], {}, {}, {}, []
    context, before, gate = [], [], ""
    for name, goal in PAGES.items():
        page = pages[name]
        pieces = page["slots"]
        rows, wanted = [], []

        def work(command, group=None):
            nonlocal gate
            trials[command] = before
            gate = command
            row = dict(op="operate", machine="socket_fork", command=command,
                       completed_by=dict(machine="socket_fork", owner="@self", turned=command))
            if group:
                runs[command] = row["slots"] = group
                gates.update(dict.fromkeys(group, gate))
            rows.append(row)

        for command in FIRST.get(name, []):
            work(command)
        if name == "m11":
            slots["motor"] = dict(assembly=MOTOR, label="Shoulder motor", milestone="ready", requires=before, pose_source="CH-480__001")
            gates["motor"] = gate
            wanted.append("motor")
            moving.append("motor")
            rows.append(dict(op="seat", slot="motor"))
            before = ["motor"]
        if name == "balls":
            # Positive rotation of the cage brings each next window to the plug.
            pieces = sorted(pieces, key=lambda u: atan2(source[u]["position"][1]-14.4, source[u]["position"][2]) % tau)
        for family, group in groupby(pieces, lambda uid: source[uid]["family"]):
            lot = list(group)
            kind = family.lower()
            for uid in lot:
                spec = dict(accepts=kind, label=chest["parts"][kind]["title"], pose_source=uid, requires=before)
                carry = chest["parts"][kind]["carry"]
                if carry in ("hoist", "trolley"):
                    spec.update(support_required=True, source_supports=["floor_hoist" if carry == "hoist" else "parts_trolley"])
                    if carry == "hoist":
                        spec["way"] = [-.25, 0, 0]
                if name not in ("web", "tongue") or family.startswith("D-"):
                    spec["collision_shapes"] = []
                # Aim down each well from its mouth, clear of the drum wall.
                if name in ("drum", "carrier", "pins", "planets", "close", "tongue") and carry != "hoist":
                    x, y, z = source[uid]["position"]
                    mouth = 1.528 if name in ("close", "tongue") else (1.611 if name=="drum" and pieces.index(uid)<6 else 1.55)
                    if x > mouth:
                        spec["target"] = [round(a+b,6) for a,b in zip([mouth,y,z], OFFSET)]
                if gate:
                    gates[uid] = gate
                if name in ("outer", "balls", "shut", "grease", "plate", "carrier", "pins", "planets", "m11") and family != "OR-456" or name == "stops" and pieces.index(uid) >= 8:
                    moving.append(uid)
                slots[uid] = spec
                wanted.append(uid)
            if name in RUN and len(lot) >= 8:
                rows.append(dict(op="fit", slots=lot[:1]))
                before = lot[:1]
                work(RUN[name], lot[1:])
            else:
                rows.append(dict(op="fit", slots=lot))
            before = lot
        if name in LAST:
            work(LAST[name])
        title = page["title"]
        shown = (["CH-480__001"] if name == "m11" else []) + pieces
        chest_up = name in ("teeth", "drum", "carrier", "pins", "planets", "tongue", "close")
        manual.append(dict(title=title, goal=goal, slots=wanted, view="components", objectives=rows,
                           diagram_views=[dict(title=title, sources=shown, context=list(context), offsets={},
                                               direction=[-1 if chest_up else 1, .65, -.45], up=[0,1,0], context_padding=.05)]))
        context += shown
    assert len(slots) == 114+6+1
    steps[ID] = [TITLE, [[ID, i] for i in range(len(manual))]]
    parent = dict(id=ID, definition=ID, label=TITLE, location="support:turn_stand", frame_offset=OFFSET, home=CENTER, rotation_degrees=[0,180,90])
    return dict(title=TITLE, carry_class="equipment", work_locations=["support:turn_stand"], slots=slots, manual=manual,
                milestones={"ready": list(slots)}, joint=dict(gates=gates, trials=trials, runs=runs, moving=moving)), parent
