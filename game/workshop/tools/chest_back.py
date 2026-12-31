"""Face-down back plates and loose belly units. One supported parent per later lift."""
from chest_mounts import bare, fit

# Design frame centre, stand origin, rotation, half-width and half-depth of the rails.
BEDS = {
    "belly_rails": ([0,12.1,-1.24], [-3.10,1.36,17.55], [0,0,0], [.72,.26]),
    "belly_top": ([0,11.95,-1.30625], [-10.26,.87,22.69], [-69.444,0,0], [.87,.21]),
    "belly_middle": ([0,11.95,-1.27625], [-7.44,.87,22.69], [-69.444,0,0], [.78,.21]),
    "belly_bottom": ([0,11.95,-1.24625], [-4.89,.87,22.69], [-69.444,0,0], [.68,.21]),
    "belly_panel": ([0,12.375,-1.70], [-3.69,.94,13.34], [-27.324,0,0], [.73,.27]),
    "cover_right": ([1.59,12.32,-.14], [-2.86,1.16,19.39], [0,0,0], [.39,.39]),
    "cover_left": ([-1.59,12.32,-.14], [-2.86,1.16,22.05], [0,0,0], [.39,.39]),
    "back_right": ([1.70,13.85,1.505], [-10.35,.91,17.37], [90,0,0], [.63,.96]),
    "back_left": ([-1.70,13.85,1.505], [-7.28,.91,17.37], [90,0,0], [.63,.96]),
}
# Bounds of the sloping skins and ribs measured with the part flat on its
# bed. In part axes the boxes run through the rails and bury the next rib.
# Centre in part axes, size in bed axes. Retain the original width.
FLAT = {
    "CH-951-A": ([0, 0, -.00006], .0236, .5429),
    "CH-951-B": ([0, 0, -.00006], .0236, .5429),
    "CH-951-C": ([0, 0, -.00006], .0236, .5429),
    "CH-952-L": ([0, 0, -.00005], .018, .5259),
    "CH-952-R": ([0, 0, -.00005], .018, .5259),
    "CH-953": ([0, 0, .00001], .0176, .5268),
    "CH-958": ([0, .00081, .00681], .0214, .2748),
    "CH-977-A": ([0, -.00356, -.00184], .0542, .7617),
    "CH-977-B": ([0, .00842, .0037], .0375, .5255),
    "CH-977-C": ([0, .0004, -.00069], .026, .1354),
}

# Stage, title, last page and picker instruction.
STAGES = [
    ("back_right", "Right back plate", "b7", "Build the frame and lower it onto the skins."),
    ("back_left", "Left back plate", "e3", "Clamp the left skins and screw the frame down."),
    ("belly_rails", "Belly rails", "pull0", "Build the sliding rails and test the catch."),
    ("belly_plates", "Belly plates", "bar", "Build the three plates and pull the strap."),
    ("belly_panel", "Under-chest panel", "pan", "Fit the pegs and turn studs."),
    ("belly_covers", "Side covers", "cover_left", "Close both covers over the ribs."),
]
# Owner, design page, instruction, final stroke and grip.
PAGES = [
    ("back_right", "b1", "Lay out the three posts. Slide the four ribs between the posts.", "Slide", "CH-937-D"),
    ('back_right', 'b2', 'Tighten the seven frame screws.', 'Tighten', 'H-10080'),
    ('back_right', 'b5', 'Press the strip and three rubber sheets onto the frame.', 'Press', 'CH-945-C'),
    ('back_right', 'b3', 'Bring the hook arm on the trolley. Tighten both bolts.', 'Tighten', 'H-12060'),
    ('back_right', 'b8', 'Screw in the foot arm, fit the rubber foot and pull the buffer through the post.', 'Pull', 'CH-948'),
    ('back_right', 'b4', 'Bolt the bronze tooth and crown to the frame.', 'Tighten', 'H-12120'),
    ('back_right', 'b6', 'Hook both straps to the floor hoist. Pump the frame up, lay the skins face down and lower the frame. Unhook the straps.', 'Unhook', ''),
    ('back_right', 'b7', 'Tighten the thirteen skin screws from inside.', 'Tighten', 'H-08050'),
    ('back_left', 'e1', 'Lay out the left posts and ribs. Tighten the seven screws.', 'Tighten', 'H-10080'),
    ('back_left', 'e2', 'Press the strip and rubber sheets onto the left frame.', 'Press', 'CH-945-C'),
    ('back_left', 'e4', 'Bring the hook arm on the trolley. Bolt on the arm, tooth and crown.', 'Tighten', 'H-12120'),
    ('back_left', 'e5', 'Fit the foot arm and rubber foot. Pull the buffer through the left post.', 'Pull', 'CH-948'),
    ('back_left', 'e3', 'Hook both straps to the floor hoist. Raise the frame, lay the skins and lower the frame. Unhook the straps and tighten the screws.', 'Tighten', 'H-08050'),
    ('belly_rails', 'inner', 'Fit the hooks and rollers. Screw the four pins into the inner slides.', 'Screw in', 'CH-966'),
    ('belly_rails', 'middle', 'Fit the stops, rollers and pins. Slide the middle channels home.', 'Slide', ''),
    ('belly_rails', 'fixed', 'Fit the stops and click springs. Slide both channels to the stops.', 'Slide', ''),
    ('belly_rails', 'ties', 'Tighten four screws through the cross ties.', 'Tighten', 'H-08025'),
    ('belly_rails', 'straps', 'Fit the four straps and tighten the countersunk screws.', 'Tighten', 'L-06012'),
    ('belly_rails', 'studs', 'Bolt on the top arms. Screw in the twelve studs.', 'Screw in', 'CH-969'),
    ('belly_rails', 'lift', 'Fit the brackets, drums, springs and axles. Clip the rings on and screw in the tape pegs.', 'Screw in', 'CH-970-E'),
    ('belly_rails', 'hook', 'Bolt both floor hooks to the upper tie.', 'Tighten', 'C-12050'),
    ('belly_rails', 'catch', 'Bolt on the blocks and slide both bolts into the notches.', 'Slide', 'CH-972'),
    ('belly_rails', 'shaft', 'Slide the shaft through the arms, springs, lever and tabs.', 'Slide', 'CH-973-B'),
    ('belly_rails', 'cpins', 'Tap the seven pins through the arms, tabs and lever.', 'Tap', 'D-04030'),
    ('belly_rails', 'parms', 'Fit both cups and rubber rings. Screw the panel arms onto the hooks.', 'Tighten', 'C-12050'),
    ('belly_rails', 'pull0', 'Pull the bottom strap until both slides lock. Hold the thumb tab to return the slides.', 'Pull', ''),
    ('belly_top', 'ptop', 'Fit the ribs and stringers, tighten four nuts and press in both snap leaves.', 'Press', 'CH-979-B'),
    ('belly_middle', 'pmiddle', 'Build the middle tray and press in both glide buttons.', 'Press', 'CH-954'),
    ('belly_bottom', 'pbottom', 'Build the bottom tray and press in both glide buttons.', 'Press', 'CH-954'),
    ('belly_bottom', 'bar', 'Fit the bar, strap, ears and springs. Pull the strap and let the bar spring back.', 'Pull', ''),
    ('belly_panel', 'pan', 'Bolt the bearers and stiffener to the skin. Fit the pegs and turn studs. Snap both rings into place.', 'Snap', 'R-14'),
    ('cover_right', 'cribs_right', 'Fit the knee strip and screw the spring studs into the right ribs.', 'Screw in', 'CH-978-E'),
    ('cover_right', 'cover_right', 'Lay the two dark sheets over the ribs. Tighten eight screws from inside.', 'Tighten', 'H-06010'),
    ('cover_left', 'cribs_left', 'Fit the knee strip and screw the spring studs into the left ribs.', 'Screw in', 'CH-978-E'),
    ('cover_left', 'cover_left', 'Close the left cover with both sheets. Tighten eight screws from inside.', 'Tighten', 'H-06010'),
]


def parent(owner, unit):
    centre, home, turn, _ = BEDS[owner]
    return dict(id=owner, definition=owner, label=unit["title"], location="support:"+owner+"_stand",
                frame_offset=[-v for v in centre], home=home, home_rotation_degrees=turn, rotation_degrees=turn)


def build(chest, steps, units):
    book = {p["page"]: p for p in chest["order"] if p["sub"] in ("backs", "belly")}
    prior = ""
    stages = iter(STAGES)
    rows = []
    for owner, key, goal, verb, grip in PAGES:
        if key == "ptop":
            prior = "roof_n3"
        if not rows:
            stage, title, last, _ = next(stages)
        page = book[key.removesuffix("_right").removesuffix("_left")]
        if owner.startswith("cover_"):
            side = 1 if owner=="cover_right" else -1
            ids = [s for s in page["slots"] if chest["sources"][s]["position"][0]*side > 0]
            page = dict(page, slots=ids, title=owner.split("_")[1].capitalize()+" "+page["title"].lower())
        centre, home, turn, bed = BEDS[owner]
        support = "support:"+owner+"_stand"
        unit = units.setdefault(owner, dict(title=owner.replace("_"," ").capitalize(), carry_class="equipment", work_locations=[support],
            slots={}, milestones={}, manual=[], armour=dict(trials={}, gates={}, sides={}, moves={}, bed=bed, after=prior)))
        slots, drive = unit["slots"], unit["armour"]
        shown = list(slots)
        before = shown[-1:]
        actions = []
        ids = page["slots"]
        if owner=="belly_rails":
            drive.setdefault("slides", {})
            for i, uid in enumerate(ids):
                lot = slide(key, i, uid)
                if lot:
                    drive["slides"][uid] = lot
        command = "plate_"+key
        skins = key in ("b6", "e3")
        if skins:
            hook = command+"_hook"
            raised = command+"_up"
            release = command+"_off"
            arm = next(s for s in shown if s.startswith("CH-938__"))
            drive["sling"] = dict(hook=hook, raised=raised, release=release, frame=shown,
                                   side=1 if key=="b6" else -1)
            for code, action in ((hook,"Hook on"), (raised,"Raise")):
                drive["trials"][code] = dict(target=arm, requires=before, verb=action)
                actions.append(operate(code))
            prior = raised
        for index, uid in enumerate(ids):
            if skins and index == 3:
                prior = release
            family = chest["sources"][uid]["family"]
            part = chest["parts"][family.lower()]
            spec = dict(accepts=family.lower(), label=part["title"], pose_source=uid, requires=before)
            if uid in ("H-08050__CH014", "H-08050__CH027"):
                # At the crown bend the upper skin hides the inboard hole.
                spec["target_offset"] = [0, .07, 0]
            if family in FLAT:
                midpoint, height, depth = FLAT[family]
                width = part["collision_shapes"][0]["size"][0]
                part["collision_shapes"] = [dict(type="box", position=midpoint,
                    rotation_degrees=[-BEDS[owner][2][0], 0, 0], size=[width, height, depth])]
            if part["carry"] == "trolley":
                spec.update(support_required=True, source_supports=["parts_trolley"])
            if part["carry"] == "pocket":
                spec["collision_shapes"] = []
            drive["gates"][uid] = prior
            slots[uid] = spec
            fit(actions, uid, family.lower())
            before = [uid]
            if skins and index == 2:
                drive["trials"][release] = dict(target=arm, requires=before, verb="Unhook")
                actions.append(operate(release))
        group = [s for s in ids if s.startswith(grip+"__")] if grip else before
        if key in ("middle","fixed"):
            group = ids[:2]
        if key=="bar":
            group = ids[:2]
        if key in ("b2","e1","cpins","cover_left","cover_right"):
            group = [s for s in ids if s.startswith(("H-","D-"))]
        assert group, key
        if key == "pull0":
            for code, number, action in ((command,"CH-996-L","Pull"), ("rail_return","CH-973-E","Hold")):
                target = next(s for s in slots if s.startswith(number+"__"))
                drive["trials"][code] = dict(target=target, requires=before, verb=action)
                actions.append(operate(code))
            command = "rail_return"
            group = []
        elif key != "b6":
            drive["trials"][command] = dict(target=group[-1], requires=before, verb=verb)
            actions.append(operate(command))
        else:
            command = release
            group = []
        for uid in group:
            way = (chest["ways"].get(uid) or [[0,0,-.08]])[-1]
            if key in ("straps","studs"):
                way = [0,.375,1] if key=="straps" else [0,-.375,-1]
            drive["moves"][uid] = [command, way if any(way) else [0,0,-.08]]
        view = dict(title=page["title"], sources=ids or shown, context=shown if ids else [], offsets={},
                    direction=[.38,.32,1 if owner.startswith("belly") else -1], up=[0,1,0], context_padding=.025)
        rows.append([owner, len(unit["manual"])])
        unit["manual"].append(dict(title=page["title"], goal=goal, slots=ids, view="components",
                                   diagram_views=[view], objectives=bare(actions)))
        unit["milestones"]["ready"] = list(slots)
        steps[stage] = [title, rows]
        if key == last:
            rows = []
        prior = command


def operate(command):
    return dict(op="operate", machine="armour_drive", command=command,
                completed_by=dict(machine="armour_drive", owner="@self", turned=command))


def slide(key, index, uid):
    """Moving groups from belly.py. Stops and rollers travel with their own channel."""
    if key == "inner" or uid.startswith("CH-970-E__"):
        return 2
    if key == "middle":
        return 1
    if key == "straps":
        return 2 if index in (0,1,4,5,6,7) else 1
    if key == "studs" and index >= 4:
        return (2,0,1)[(index-4)//4]
    return 0
