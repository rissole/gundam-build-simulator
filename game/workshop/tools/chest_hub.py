"""Shoulder motor on stand D. Page eleven belongs to the socket stand."""
from itertools import groupby

ID = "chest_hub_motor"
TITLE = "Shoulder motor"
GOALS = [
    "Set the motor housing on stand D. Press in the shaft seal and bearing.",
    "Seat the coil core. Fit one copper coil, sweep the rest round and press on the contact ring.",
    "Lower the rotor. Slide in one magnet, sweep the rest round and fit the cover and bearing.",
    "Bolt down the brake housing. Turn the rotor by hand.",
    "Lay in the release fork and brake disc. Fit the guide bushes, brake plate and springs.",
    "Press in the brake coil and screw down the brake magnet. Fit the yellow button. Try the rotor, then press the button and turn.",
    "Screw down the angle sensor and plug socket.",
    "Fit the seal. Push and twist the end cap, then turn the motor over.",
    "Slide in the hollow shaft and clip on the spring ring. Fit the sun gear, nut and cable tube.",
    "Switch on bench power for one turn.",
]
TRIALS = {4: ["turn"], 6: ["try", "release"], 8: ["twist", "flip"], 10: ["power"]}
SWEEPS = {"CH-484": "coils", "CH-487": "magnets"}


def operate(command):
    return dict(op="operate", machine="hub_drive", command=command,
                completed_by=dict(machine="hub_drive", owner="@self", turned=command))


def build(chest, steps, builds):
    pages = [p for p in chest["order"] if p["sub"] == "hubmotor" and p["unit"] == [1] and p["page"] != "m11"]
    root = pages[0]["slots"][0]
    slots, manual, before, gates, trials, sweeps = {}, [], [], {}, {}, {}
    last = ""
    for n, (page, goal) in enumerate(zip(pages, GOALS, strict=True), 1):
        rows = []
        context = list(slots)
        for family, group in groupby(page["slots"], lambda uid: chest["sources"][uid]["family"]):
            pieces = list(group)
            kind = family.lower()
            for uid in pieces:
                slot = dict(accepts=kind, label=chest["parts"][kind]["title"], pose_source=uid, requires=before)
                if uid != root:
                    slot["collision_shapes"] = []
                # Aim through the open mouth, above the housing's bounding box.
                source = chest["sources"][uid]
                x, y, z, w = source["quaternion"]
                axis = [1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)]
                face = source["position"][0]
                reach = max(0, (1.906 if n >= 4 else 1.846)-face) if n < 9 else min(0, 1.760-face)
                if reach:
                    slot["target_offset"] = [round(a*reach, 6) for a in axis]
                if last:
                    gates[uid] = last
                slots[uid] = slot
            if pieces != [root]:
                if family in SWEEPS:
                    last = SWEEPS[family]
                    sweeps[last] = pieces[1:]
                    gates.update(dict.fromkeys(pieces[1:], last))
                    trials[last] = pieces[:1]
                    rows.extend([dict(op="fit", slots=pieces[:1]), dict(operate(last), slots=pieces[1:])])
                else:
                    rows.append(dict(op="fit", slots=pieces))
            before = pieces
        for last in TRIALS.get(n, []):
            trials[last] = before
            rows.append(operate(last))
        title = page["title"]
        manual.append(dict(title=title, goal=goal, slots=[s for s in page["slots"] if s != root], view="components",
                           objectives=rows, diagram_views=[dict(title=title, sources=page["slots"] or before, context=context if page["slots"] else context[:-1],
                           offsets={}, direction=[1 if n < 9 else -1, .5, -.4], up=[0, 1, 0], context_padding=.02)]))
    assert len(slots) == 66
    builds.append(dict(id=ID, definition=ID, label=TITLE, base=root, home=[0]*3, home_rotation_degrees=[0]*3, home_shelf=True, home_forward=0))
    steps[ID] = [TITLE, [[ID, i] for i in range(len(manual))]]
    return dict(title=TITLE, carry_class="two_hand", interaction="components", root_slot=root, frame_source=root,
                work_locations=["station"], milestones={"ready": list(slots)}, only_station="prep4",
                station_hold=dict(rotation_degrees=[0,-90,0], position=[0,0,-.22]), handling=dict(distance=.8),
                mounted_shapes=[dict(type="box", position=[.042, 0, 0], size=[.17, .30, .30]),
                                dict(type="box", position=[-.117, 0, 0], size=[.149, .10, .10])],
                slots=slots, manual=manual, hub=dict(gates=gates, trials=trials, sweeps=sweeps))
