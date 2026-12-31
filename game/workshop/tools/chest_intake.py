"""Mirrored cartridges on the long hold of Workbench 2."""
from chest_mounts import bare, fit

# L is the design's link variant. Both intakes use the same pin, so
# reserve the handed suffixes and use the vacant F on the stock card.
PIN = "CH-879-F"


def stock_numbers(chest):
    pin = chest["parts"]["ch-879-l"]
    pin["family"] = PIN
    pin["title"] = PIN + " · " + pin["short_title"]
    for item in chest["items"]:
        if item["kind"] == "ch-879-l":
            item["part_id"] = PIN


# Last hand movement of each page. The repeat keeps the tests and closures.
PAGES = {
    "frame": ("Lay the bottom rail on Workbench 2. Fit the sides and top, then slide the inner rail home.", "Slide", "slide"),
    "frame-keys": ("Fit a key across each corner and tighten both screws.", "Tighten", "wrench"),
    "strap": ("Screw the pull strap to the lower rail.", "Screw in", "turn"),
    "vane-rail": ("Set the lower rail, tap in three bushes and fasten the rail.", "Tighten", "wrench"),
    "vanes": ("Stand each vane on its arm and press the last vane down.", "Press", "press"),
    "vane-top": ("Push the bushes onto the upper pins and screw on the top rail.", "Tighten", "wrench"),
    "walls": ("Slide the four walls into the frame groove.", "Slide", "slide"),
    "vane-motor": ("Bolt on the bracket and tighten the motor screws with the long wrench.", "Tighten", "long"),
    "link": ("Connect the motor arm and the three vane arms with the bar. Push in each pin and split pin.", "Push", "press"),
    "try-vanes": ("Pull the vane open and push back to close all three.", "Pull", "vanes"),
    "plate-runs": ("Bolt the filter runs to the fan plate.", "Tighten", "wrench"),
    "catches": ("Fit each nose and spring, then wind in the cap.", "Wind", "turn"),
    "ring": ("Fit the duct ring and tighten the six screws around the rim.", "Tighten", "wrench"),
    "ring-rubbers": ("Squeeze the four rubber mounts into the ring.", "Squeeze", "press"),
    "rods": ("Fit the long rods inside and the short rods outside. Add washers and torque the nuts.", "Torque", "long"),
    "coils": ("Push the six coils onto the iron core.", "Push", "press"),
    "case": ("Fit the motor case and tap in the bearing.", "Tap", "tap"),
    "drum": ("Key the drum to the shaft and clip on the ring.", "Clip", "slide"),
    "motor-shut": ("Fit the second bearing and screw down the motor cap.", "Tighten", "wrench"),
    "hub": ("Fit the ring and key, then slide the hub onto the shaft.", "Slide", "slide"),
    "blades": ("Drop all seven blade roots into the hub slots.", "Press", "press"),
    "nose": ("Lock the blades under the nose plate with the big screw.", "Tighten", "long"),
    "arms": ("Bolt the four fan arms to the motor and rubber mounts.", "Tighten", "wrench"),
    "try-fan": ("Spin the fan by hand.", "Spin", "spin"),
    "guard": ("Give the guard a quarter turn to hook the arms.", "Twist", "guard"),
    "wiring": ("Fit the cable pipe, wires and plug. Twist the plug home.", "Twist", "turn"),
    "drawer": ("Fit the mesh, filter and spring wire. Slide the drawer into the runs.", "Slide", "drawer"),
    "seal": ("Press the seal into the groove and send the intake to the intake stand.", "Send", "store"),
}

STAGES = [(10, "vanes", "vanes"), (24, "fan", "fan"), (28, "filter", "filter")]


def approach(source, origin, page):
    """Work from the open rear. Pick the edge of the receiver, clear of its
    solid shipping bounds. The drawer and seal start on the upper edge."""
    x, y, z = [a-b for a, b in zip(source["position"], origin)]
    if page <= 6:
        lip = .103
    elif page <= 12:
        lip = .31
    elif page <= 15:
        lip = .42
    elif page <= 25:
        lip = .55 if abs(y-.608)<.115 and abs(x)<.21 else .48
    elif page == 26:
        lip = .64
    else:
        y = .97
        lip = .32
    return [round(x, 5), round(y, 5), round(max(z, lip), 5)]


# Both finished intakes wait upright on one low stand beside the chamber bed, clear of the socket stand wheel: the crane takes them
# straight up. BED is that stand on the floor (x0, x1, z0, z1).
BED = (-1.85, .05, 1.7, 2.52)
REST = dict(right=[-1.45, .3716, 1.8], left=[-.35, .3716, 1.8])
REST_TURN = [0, 0, 0]


def build(chest, steps, builds):
    result = {}
    kinds = {p["instance_id"]: p["kind"] for p in chest["items"]}
    for unit, side in enumerate(("right", "left"), 1):
        owner = "intake_" + side
        title = side.title() + " intake"
        pages = [p for p in chest["order"] if p["sub"] == "intake" and p["unit"] == [unit]]
        root = pages[0]["slots"][0]
        slots, manual, trials, gates = {}, [], {}, {}
        before = []
        last = ""
        for i, page in enumerate(pages[:len(PAGES)]):
            key = page["page"]
            goal, verb, motion = PAGES[key]
            ids = page["slots"]
            actions = []
            context = list(slots)
            for uid in ids:
                kind = kinds[uid]
                slot = dict(accepts=kind, label=chest["parts"][kind]["title"], pose_source=uid, requires=before)
                if last:
                    gates[uid] = last
                if uid != root:
                    slot["collision_shapes"] = []
                    slot["target"] = approach(chest["sources"][uid], chest["sources"][root]["position"], i+1)
                    fit(actions, uid, kind)
                slots[uid] = slot
                before = [uid]
            if unit == 1 or key in ("try-vanes", "try-fan", "guard", "seal"):
                last = side + "_" + key
                target = before[0]
                if key in ("try-vanes", "try-fan", "seal"):
                    family = {"try-vanes": "CH-858", "try-fan": "CH-878-B", "seal": "CH-879-B"}[key]
                    target = next(s for s in slots if slots[s]["accepts"] == family.lower())
                trials[last] = dict(target=target, requires=before, verb=verb, motion=motion)
                actions.append(dict(op="operate", machine="intake_drive", command=last,
                                    completed_by=dict(machine="intake_drive", owner="@self", turned=last)))
            else:
                goal = {
                    "frame": "Fit the left rails on Workbench 2.",
                    "link": "Pin the bar to all four arms.",
                    "rods": "Fasten the four tie rods.",
                    "wiring": "Connect the pipe, wires and plug.",
                    "drawer": "Fit the filter drawer and spring wire.",
                }.get(key, goal)
            name = page["title"]
            view = dict(title=name, sources=ids or context, context=context if ids else [],
                        offsets={}, direction=[.24, .28, 1], up=[0, 1, 0], context_padding=.025)
            manual.append(dict(title=name, goal=goal, slots=[s for s in ids if s != root],
                               view="components", objectives=bare(actions), diagram_views=[view]))
        sign = 3 - 2*unit
        result[owner] = dict(title=title, carry_class="two_hand", interaction="components",
            root_slot=root, frame_source=root, work_locations=["station"], bench_span=True,
            only_station="bench_2_span", station_hold=dict(rotation_degrees=[65, 0, -90+sign*8.4],
            position=[-.49, .28, -.14], turns=False), handling=dict(distance=.8), slots=slots, manual=manual,
            milestones=dict(ready=list(slots)), intake=dict(sign=sign, trials=trials, gates=gates,
            rest=dict(position=REST[side], rotation_degrees=REST_TURN)))
        builds.append(dict(id=owner, definition=owner, label=title, base=root, home=[0]*3,
                           home_rotation_degrees=[0]*3, home_shelf=True, home_forward=0))
        start = 0
        for end, suffix, label in STAGES:
            if start < len(manual):
                steps[owner+"_"+suffix] = [title+" "+label, [[owner, i] for i in range(start, min(end, len(manual)))]]
            start = end
    return result
