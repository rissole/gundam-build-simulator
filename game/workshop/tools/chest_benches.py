"""The two stick trays, five displays, paired springs and door on the bench."""
from author_core_parts import act, flip, from_quaternion
from chest_mounts import fit, bare
from cockpit_pages import STICKS, SCREENS, DOOR

# The late kits combine adjacent design pages. Each still has every loose piece.
QUICK_STICK = {
    "arms": (3, "Centring mechanism", "Stack the arms and washers, hook both springs and key the yoke."),
    "sensor": (3, "Sensor and wall plate", "Fit the sensor, clamp the sector and screw on the plate."),
    "ends": (3, "Covers and boot", "Hang the ends, screw on the top and secure the boot."),
}
QUICK_PANEL = {
    "tongue": (2, "Tongue and latches", "Fit the tongue, feet and both latches."),
    "bar": (3, "Tile grid", "Load the rails with contact strips and tiles on the feed bar."),
}
MACHINE = "cockpit_bench"


def trays(chest):
    def rows(sub, unit=1):
        return [r for r in chest["order"] if r["sub"] == sub and r.get("unit", [1]) == [unit]]

    for i in (1, 2):
        yield (f"stick_{i}", ("First pilot stick", "Second pilot stick")[i-1],
               rows("sticks", i)[:22], STICKS, i, "prep3" if i == 1 else "prep4",
               [0, 90, 90], [0, .09, -.13])
    for i in range(1, 6):
        main = i == 5
        pages = [r for r in rows("screens", 1 if main else i) if r["page"].startswith("m-" if main else "s-") and r["page"] not in ("s-lower","s-upper","m-hang")]
        yield ("screen_main" if main else f"screen_{i}", "Main screen" if main else f"Side panel {i}",
               pages, SCREENS, i, "bench_2_span", [0, -90, -22] if main else [0, 90, -158],
               [0, .276, -.11] if main else [0, -.237, .096])
    pages = rows("door")
    yield "door_springs", "Door gas springs", pages[:4], DOOR, 1, "bench_3_span", [90, 0, 0], [.38, 0, .055]
    yield "pilot_door", "Cockpit door", pages[4:26], DOOR, 1, "bench_4_span", [90, 0, 0], [-.48, 0, 0]


def groups(pages, book, unit):
    quick = QUICK_STICK if book is STICKS and unit == 2 else QUICK_PANEL if book is SCREENS and 1 < unit < 5 else {}
    while pages:
        row = pages[0]
        key = row["page"].removeprefix("s-")
        goal, trials = book[key]
        n, title, goal = quick.get(key, (1, row["title"], goal))
        if book is STICKS and unit == 2:
            if key == "bearing":
                goal = "Set the other cheek on stand D and tap in the bearing."
            if key == "tube":
                goal = "Reverse the tube bend for the other wall and drive in the pin."
            if key in ("cheek", "click", "drag", "trigger"):
                goal = dict(cheek="Fit the bearing and screw on the cheek.", click="Fit the ball, spring and plug.",
                            drag="Stack the drag parts and wind on the nut.", trigger="Fit the switches, button and trigger pin.")[key]
                trials = []
        if book is SCREENS and 1 < unit < 5:
            if key == "frame":
                goal, trials = "Bolt the frame together on Workbench 2.", []
            elif key == "test" and unit > 2:
                goal = "Test the panel at the bench socket and send the panel to the rack."
        ids = [uid for page in pages[:n] for uid in page["slots"]]
        if book is DOOR and key == "outside":
            ids.reverse()  # handle before end screw
        yield key, title, goal, ids, trials
        pages = pages[n:]
    if unit == 5:
        goal, trials = book["m-test"]
        yield "test", "First light", goal, [], trials


def target(root, source, book, key):
    # Aim on the exposed face, including fittings buried in a shipping box.
    offset = [a-b for a, b in zip(source["position"], root["position"])]
    x, y, z = act(flip(from_quaternion(root["quaternion"])), offset)
    if book is STICKS:
        x = min(x, -.012)
    elif book is SCREENS:
        if key.removeprefix("m-") in ("frame", "tongue", "latch", "back"):
            x = max(.043, x)
        else:
            x = min(-.041, x)
    elif key not in ("piston", "tube", "gland", "charge"):
        z = max(z, .025)
        if key == "seal":
            x = .967
    return [round(v, 5) for v in (x, y, z)]


def build(chest, steps, builds):
    result = {}
    kinds = {i["instance_id"]: i["kind"] for i in chest["items"]}
    for owner, title, pages, book, unit, stand, rotation, position in trays(chest):
        slots, trials, gates, rows, manual = {}, {}, {}, {}, []
        root = pages[0]["slots"][0]
        before, last = [], ""
        for key, name, goal, ids, motions in groups(pages, book, unit):
            rows[key] = ids
            context = list(slots)
            actions = []
            for uid in ids:
                kind = kinds[uid]
                # Equal pieces in a row (notably the tiles) fit any open
                # place. The next kind and the control wait for the full row.
                same = actions and actions[-1]["kind"] == kind
                needs = slots[before[0]]["requires"] if same else before
                spec = dict(accepts=kind, label=chest["parts"][kind]["title"], pose_source=uid, requires=needs)
                if uid != root:
                    spec["collision_shapes"] = []
                    spec["target"] = target(chest["sources"][root], chest["sources"][uid], book, key)
                    fit(actions, uid, kind)
                if last:
                    gates[uid] = last
                slots[uid] = spec
                before = before + [uid] if same else [uid]
            for verb, motion, family in motions:
                last = owner + "_" + key + "_" + motion
                matches = [s for s in slots if s.split("__")[0] == family]
                grip = matches[0 if motion in ("gas1", "latch", "light") else -1]
                trials[last] = dict(verb=verb, motion=motion, target=grip, requires=before)
                actions.append(dict(op="operate", machine=MACHINE, command=last,
                                    completed_by=dict(machine=MACHINE, owner="@self", turned=last)))
            direction = [.4, .25, 1] if book is DOOR else [(-1 if unit in (1, 3, 5) else 1), .25, .35]
            view = dict(title=name, sources=ids or context, context=context if ids else [],
                        offsets={}, direction=direction, up=[0, 1, 0], context_padding=.025)
            manual.append(dict(title=name, goal=goal, slots=[uid for uid in ids if uid != root],
                               objectives=bare(actions), view="components", diagram_views=[view]))
        span = stand.endswith("_span")
        result[owner] = dict(title=title, carry_class="two_hand", interaction="components", root_slot=root,
            frame_source=root, work_locations=["station"], bench_span=span, only_station=stand,
            station_hold=dict(rotation_degrees=rotation, position=position, turns=not span),
            handling=dict(distance=.9), slots=slots, manual=manual, milestones=dict(ready=list(slots)),
            cockpit=dict(unit=unit, rows=rows, trials=trials, gates=gates))
        home = dict(id=owner, definition=owner, label=title, base=root, home=[0]*3,
                    home_rotation_degrees=[0]*3, home_shelf=True, home_forward=0)
        if 1 < unit < 5:
            home["behind"] = owner[:-1] + str(unit-1)
            if book is SCREENS:
                home["behind_slot"] = result[home["behind"]]["cockpit"]["rows"]["frame"][1]
        builds.append(home)
        steps[owner] = [title, [[owner, i] for i in range(len(manual))]]
    assert sum(len(d["slots"]) for d in result.values()) == 723
    return result
