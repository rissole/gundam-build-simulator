"""Cockpit bench work, rolling floor, cage and cabin. Coordinates are installed poses."""
from itertools import groupby
from chest_mounts import fit, bare

WHEELS, FLOOR = "cockpit_wheels", "cockpit_floor"
TRACK = "cockpit_frame"
EARS = ("ear_1", "ear_2")
# Each rim goes straight from C to its own drive, leaving C free again.
STANDS = {
    "drive_1": ("First drive", "prep7", [90, 0, -90]),
    "rim_1": ("First drive wheel", "prep3", [90, 0, 90]),
    "drive_2": ("Second drive", "prep8", [90, 0, -90]),
    "rim_2": ("Second drive wheel", "prep3", [90, 0, 90]),
    "plain_1": ("First plain wheel", "prep9", [90, 0, 90]),
    "plain_2": ("Second plain wheel", "prep10", [90, 0, 90]),
    TRACK: ("Cockpit floor", "floor_track", [0, 0, 0]),
    "ear_1": ("First ear", "bench_2_span", [0, 90, 180]),
    "ear_2": ("Second ear", "bench_1_span", [0, 90, 180]),
}


# Signed starting offset along the bench assembly's axle, in metres.
# The second drive repeats the tests without repeating each insertion.
STROKES = {
    "ch-402": ("Press the bearing", .055), "ch-404": ("Press the bearing", .045),
    "ch-406": ("Press the seal", -.04), "ch-408": ("Slide the layshaft", -.095),
    "ch-409": ("Slide the pinion", -.085), "ch-410": ("Fit the tooth ring", .055),
    "ch-414": ("Push the key", -.06), "ch-415": ("Slide the axle", -.12),
    "ch-416": ("Fit the washer", .045), "ch-417": ("Turn the nut", .04),
    "r-12": ("Fit the ring", .04), "ch-426": ("Fit the release ring", -.04),
    "or-050": ("Fit the seal", .045), "ch-427": ("Fit the cover", .06),
    "ch-428": ("Snap the hood", -.065),
}


def offset(source, axis, reach):
    """A point on the entry side, in the piece's own axes."""
    x, y, z, w = source["quaternion"]
    row = ([1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)],
           [2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)],
           [2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)])[axis]
    return [round(a*reach, 6) for a in row]


def build(chest, chapters, builds, used, base_manual, interior, trip):
    rows = {r["page"]: r["slots"] for r in chest["order"] if r["sub"] in ("floor", "wheels", "cage")}
    kinds = {item["instance_id"]: item["kind"] for item in chest["items"]}
    definitions = {}
    sources = chest["sources"]
    steps = []
    chapters[WHEELS] = ["Cockpit wheels", steps]

    def side(n, *pages):
        return [u for key in pages for u in rows[key][n-1::2]]

    def page(owner, title, goal, *lots):
        name, station, rotation = STANDS[owner]
        if owner not in definitions:
            root = lots[0][0]
            position = [0, 0, 0]
            definitions[owner] = dict(title=name, carry_class="two_hand", interaction="components",
                root_slot=root, frame_source=root, work_locations=["station"], only_station=station,
                station_hold=dict(rotation_degrees=rotation, position=position), bench_span=owner in EARS,
                handling=dict(distance=1.1 if owner in EARS else .8), slots={}, manual=[],
                milestones={"ready": []}, cockpit_actions={}, cockpit_gates={})
            builds.append(dict(id=owner, definition=owner, label=name, base=root, home=[0]*3,
                               home_rotation_degrees=[0]*3, home_shelf=True, home_forward=0))
            if owner.endswith("_2"):
                builds[-1]["behind"] = owner[:-1] + "1"
        d = definitions[owner]
        specs = d["slots"]
        prior = list(specs)
        # Earlier pages form a chain. Avoid repeating the entire hull
        # in every screw and every stroke on the closed cockpit.
        on_floor = owner == TRACK and "floor" in d["milestones"]
        needs = next(p["slots"] for p in reversed(d["manual"]) if p["slots"]) if on_floor else prior
        actions, slots, shown = [], [], []

        def operate(cmd, target, verb, **extra):
            required = (slots[:] or needs) if on_floor else list(specs)
            d["cockpit_actions"][cmd] = dict(target=target, verb=verb, requires=required, **extra)
            actions.append(dict(op="operate", machine="cockpit_work", command=cmd,
                                completed_by=dict(machine="cockpit_work", owner="@self", turned=cmd)))

        for lot in lots:
            if isinstance(lot, tuple):
                operate(*lot[:3], **(lot[3] if len(lot)>3 else {}))
                continue
            if isinstance(lot, str):
                child = interior[lot] if lot in interior else definitions[lot]
                specs[lot] = dict(assembly=lot, milestone="ready", label=child["title"],
                                  pose_source=child["root_slot"], requires=needs)
                if on_floor:
                    d["cockpit_gates"][lot] = next(reversed(d["cockpit_actions"]))
                actions.append(dict(op="seat", slot=lot))
                slots.append(lot)
                if on_floor:
                    def pieces(build):
                        for sid in interior[build]["slots"]:
                            if sid in interior:
                                yield from pieces(sid)
                            else:
                                yield sid
                    shown.extend(pieces(lot))
                else:
                    shown.extend(s for s in child["slots"] if s in sources)
                needs = [lot]
                continue
            for kind, group in groupby(lot, key=kinds.get):
                ids = list(group)
                for uid in ids:
                    source = sources[uid]
                    spec = specs[uid] = dict(accepts=kind, pose_source=uid, requires=needs)
                    if kind in chest["parts"]:
                        spec["label"] = chest["parts"][kind]["title"]
                    used.append(uid)
                    shown.append(uid)
                    if uid == d["root_slot"]:
                        continue
                    x, y, _ = source["position"]
                    if on_floor:
                        # Aim at the exposed end, including screw heads up on the bows.
                        path = chest["ways"].get(uid)
                        if path and kind in chest["parts"]:
                            end = path[-1]
                            axis = max(range(3), key=lambda i: abs(end[i]))
                            size = chest["parts"][kind]["collision_shapes"][0]["size"]
                            reach = min(.035, max(size)/2) if max(size) < .15 else .012
                            spec["target_offset"] = offset(source, axis, reach if end[axis]>0 else -reach)
                    elif owner == TRACK or owner in EARS:
                        spec["target_offset"] = offset(source, 1, max(0, 12.68-y))
                    else:
                        sign = 1 if owner.endswith("1") else -1
                        outer = abs(x) > .677 or owner.startswith("rim")
                        face = max(.7, abs(x)) if outer else min(.641, abs(x))
                        spec["target_offset"] = offset(source, 0, sign*face-x)
                    if d["cockpit_actions"]:
                        d["cockpit_gates"][uid] = next(reversed(d["cockpit_actions"]))
                    fit(actions, uid, kind)
                    slots.append(uid)
                    if owner in ("drive_1", "rim_1") and kind in STROKES:
                        verb, travel = STROKES[kind]
                        if kind in ("ch-402", "ch-404") and abs(x) < .665:
                            travel = -travel
                        operate("fit:" + uid, uid, verb, linear=[travel, 0, 0])
                needs = ids
        d["milestones"]["ready"].extend(slots)
        context = [s for s in prior if s in sources]
        if "floor" in d["milestones"]:
            context = [sid for sid in context if sid.startswith(("CH-47", "CH-5"))]
        view = dict(title=title, sources=shown or context, context=context if shown else [],
                    offsets={}, direction=[.8, .9, 1], up=[0, 1, 0], context_padding=.025)
        steps.append([owner, len(d["manual"])])
        d["manual"].append(dict(title=title, goal=goal, slots=slots, view="components",
                                objectives=bare(actions), diagram_views=[view]))

    page("drive_1", "Drive housing", "Set the housing on E. Press the bearings, spacers and seal into the three bores.", side(1, "w1"))
    page("drive_1", "Gear train", "Slide the layshaft through the big gear and mesh the motor pinion.", side(1, "w2"),
         ("mesh", "CH-409", "Turn the pinion"))
    def rim(n):
        ring, rear, front, tyre, plain = side(n, "w3")
        page(f"rim_{n}", "Tooth ring" if n == 1 else "Second tooth ring",
             "Set the drive wheel on C. Tap the tyre on and screw the tooth ring to the shoulder.",
             [rear, tyre], (f"tap{n}", "CH-413", "Tap the tyre"), [ring], side(n, "w4"))
    rim(1)
    def axle(n):
        return (f"rim_{n}", (f"rock{n}", "CH-413", "Rock the wheel"), side(n, "w5", "w6"),
                (f"spin{n}", "CH-413", "Turn the wheel"))
    page("drive_1", "Turn it by hand", "Rock the wheel into mesh. Push the key and axle through, fit the washer, nut and rings, then turn the wheel.", *axle(1))
    page("drive_1", "Motor", "Bolt on the bracket. Sandwich the rubber star between the coupling halves and screw on the motor.", side(1, "w8"))
    def brake(n):
        parts = side(n, "w9")
        return (parts[:6], (f"press{n}", "CH-425", "Squeeze the springs"), parts[6:],
                (f"lock{n}", "CH-413", "Try the braked wheel"), (f"pull{n}", "CH-426", "Pull the ring"),
                side(n, "w10"))
    page("drive_1", "Brake and covers", "Fit the brake and squeeze the springs under the magnet. Screw down the magnet, fit the ring and try the wheel. Pull the ring before closing the drive.", *brake(1))
    page("drive_2", "Second housing", "Press the bearings into the housing on F and slide in the gears.", side(2, "w1", "w2"))
    rim(2)
    page("drive_2", "Second drive", "Rock the wheel onto the gears. Lock the axle and turn the wheel before fitting the motor.", *axle(2), side(2, "w8"))
    page("drive_2", "Second brake", "Fit the brake, try the wheel and pull the ring before snapping on the covers.", *brake(2))
    def plain_wheel(n, stand):
        wheel, tyre = side(n, "w3")[2::2]
        page(f"plain_{n}", "Plain wheel" if n == 1 else "Second plain wheel",
             f"Fit the tyre on {stand}. Press the bearings around the spacer, lock the stub axle to the bracket and flick the wheel.",
             [wheel, tyre], side(n, "w11", "w12"), (f"flick{n}", "CH-413", "Flick the wheel"))
    plain_wheel(1, "G")
    plain_wheel(2, "H")
    steps = []
    chapters[FLOOR] = ["Cockpit floor", steps]
    page(TRACK, "Ends of the floor", "Set both beams on the stands in front of the lift. Drop the corners over the ends and bolt them down.", rows["f1"])
    # The beam already occupies the loaded hoist's approach before the drop.
    brackets = next(row["slots"] for row in base_manual if row["title"] == "Front brackets")
    definitions[TRACK]["slots"][rows["f1"][0]].update(
        requires_state={"all": [{"owner": "chest_base", "slot": sid} for sid in brackets]},
        state_refusal="Fit the front brackets", fitting_only=True)
    page(TRACK, "Side rails and cross beams", "Tap the four rail pins home. Hook both cross beams into the rails and tighten the screws.", rows["f2"],
         ("pin", "D-20100", "Tap the pins"), rows["f3"])
    page("ear_1", "First ear", "Set the ear across workbench 2. Fit both studs, washers and nuts.", side(1, "f4"))
    page("ear_2", "Second ear", "Set the other ear across workbench 1 and tighten both stud nuts.", side(2, "f4"))
    page(TRACK, "Ears on", "Pocket the washers and bolts. Hold each ear against the rail until two bolts bite.", "ear_1", side(1, "f5"), "ear_2", side(2, "f5"))
    for n, ear in enumerate(EARS, 1):
        washers, bolts = side(n, "f5")[:4], side(n, "f5")[4:]
        definitions[TRACK]["slots"][ear]["hand_hold"] = dict(washers=washers, bolts=bolts)
    page(TRACK, "Front wheels", "Slide the brackets into the front corners and drop in both pairs of pins.", "plain_1", side(1, "f6"), "plain_2", side(2, "f6"))
    page(TRACK, "Drives", "Lower each drive into a rear corner and tighten the four screws.", "drive_1", side(1, "f7"), "drive_2", side(2, "f7"))
    page(TRACK, "Onto its wheels", "Knock out the wedges and pull both stands forward.",
         *((f"wedge{i}", f"wedge{i}", "Knock out the wedge") for i in range(4)),
         *((f"stand{i}", f"stand{i}", "Pull the stand") for i in range(2)))
    page(TRACK, "Battery", "Screw down the tray, link the four blocks and clamp the strap.", rows["f9"])
    page(TRACK, "Drive cables", "Fit both boxes and plug in the motor cables and side leads.", rows["f10"])
    page(TRACK, "Brake release", "Hook both brake wires to the red handle.", rows["f11"])
    page(TRACK, "First roll", "Pull the red handle and push the floor. Let go to stop.", ("roll", "CH-468", "Pull and push"))
    page(TRACK, "Floor plates", "Lay the three plates and turn each stud a quarter turn.", rows["f13"][:3],
         *[part for uid in rows["f13"][3:] for part in ([uid], ("turn:"+uid[-3:], uid, "Turn the stud"))])
    page(TRACK, "Floor hatch", "Fit the pedal socket and seal. Snap the lid shut and fit both latches.", rows["f14"][:3],
         ("shut", "CH-476", "Snap the lid shut"), rows["f14"][3:])
    assert len(chapters[WHEELS][1]) == 12 and len(steps) == 14
    frame = definitions[TRACK]
    frame["milestones"]["floor"] = frame["milestones"]["ready"][:]
    steps = []
    chapters["cockpit_cage"] = ["Cockpit cage", steps]
    page(TRACK, "Corner feet", "Set the feet over the four corners and bolt each foot down.", rows["c1"])

    def slide(ids, verb, travel=None):
        for uid in ids:
            yield [uid]
            vector = travel or chest["ways"][uid][-1]
            yield ("fit:"+uid, uid, verb, dict(linear=[round(v*.4, 5) for v in vector]))

    page(TRACK, "Corner posts", "Lower the posts over the stubs and tap in each pin.",
         *slide(rows["c2"][:4], "Lower the post"), *slide(rows["c2"][4:], "Tap the pin"))
    page(TRACK, "Low walls", "Fit the struts. Drop the sills and rear rails onto their hooks.", rows["c3"][:4],
         *slide(rows["c3"][4:6], "Lower the sill", [0,.07,0]),
         *slide(rows["c3"][6:8], "Lower the rail", [0,.07,0]),
         *slide(rows["c3"][8:], "Lower the sill", [0,.07,0]))
    page(TRACK, "Door frame and top rails", "Fit the jambs and top rails. Lower the lintel over the door.", rows["c4"][:-1],
         *slide(rows["c4"][-1:], "Lower the lintel"))
    page(TRACK, "Roof bows", "Lay the bows across the top rails and bolt down both ends.", rows["c5"])
    page(TRACK, "Seats and strikers", "Screw on the hinge seats, door strikers and window strikers.", rows["c6"])

    def locks(ids, verb, turns=.25, grip=0):
        for uid in ids:
            yield [uid]
            end = chest["ways"][uid][-1]
            axis = [v/max(map(abs, end)) for v in end]
            yield ("lock:"+uid, uid, verb, dict(axis=axis, turns=turns, grip=grip))

    page(TRACK, "Side connectors", "Bolt on the brackets. Push in the connectors and tighten the ring nuts. Plug in the suit socket, window sockets and wall leads.",
         rows["c7"][:6], *slide(rows["c7"][6:8], "Push the connector"),
         *locks(rows["c7"][8:10], "Turn the ring nut", 1), rows["c7"][10:])
    page(TRACK, "Fan", "Screw the ring under the rear bow. Fit the motor, press on the rotor and flick the blades.",
         rows["c8"][:-1], *slide(rows["c8"][-1:], "Press the rotor"), ("flick_fan", "CH-533", "Flick the rotor"))
    page(TRACK, "Lamp", "Snap in the door socket. Screw on the lamp body, fit the light and turn the lens. Plug in the roof lead.",
         rows["c9"][:-1], ("lens", "CH-543", "Turn the lens"), rows["c9"][-1:])
    # A single box around the bent lead would fill half the cabin.
    cable = frame["slots"][rows["c9"][-1]]
    cable.update(collision_shapes=[], target_offset=[.3, -.72, .05])
    page(TRACK, "Light and air", "Press the lens to start the fan and light the cockpit.", ("light", "CH-543", "Press the lens"))
    # Look up through the open door at the switch, clear of the roof bows.
    frame["manual"][-1]["diagram_views"][0].update(
        sources=["CH-543__001", "CH-533__001"], context=["CH-541__001", "CH-531__001", "CH-532__001"],
        direction=[.35, -.65, -1])
    frame["milestones"]["cage"] = frame["milestones"]["ready"][:]
    assert len(steps) == 10

    steps = []
    chapters["cockpit_panels"] = ["Cockpit panels", steps]
    page(TRACK, "Lower panels", "Hang the lower panels on their hooks. Slide the corner and front strips down.",
         *slide(rows["c11"][:4], "Lower the panel", [0,.05,0]), rows["c11"][4:])
    page(TRACK, "Upper panels and roof", "Fit the upper panels over the lower edges. Lower both roof panels onto the bows.",
         rows["c12"][:4], *slide(rows["c12"][4:], "Lower the panel"))

    page(TRACK, "Lock the panels", "Turn each stud a quarter turn. Fit the filter and seal, then turn the grille.",
         *locks(rows["c13"][:20], "Turn the stud", grip=.022), rows["c13"][20:22],
         *locks(rows["c13"][22:], "Turn the grille"))
    page(TRACK, "Padding", "Press the roof pads into place, then line the walls and door opening.",
         *slide(rows["c14"][:2], "Press the pad"), rows["c14"][2:])
    page(TRACK, "Stick rails and handles", "Bolt on both stick rails, push the sockets up underneath and screw on the handles.",
         rows["c15"][:6], *slide(rows["c15"][6:8], "Push the socket", [0,-.1,0]), rows["c15"][8:])
    frame["milestones"]["panels"] = frame["milestones"]["ready"][:]
    assert len(steps) == 5

    steps = []
    chapters["cockpit_interior"] = ["Cockpit interior", steps]
    def install(sub, key):
        return next(r["slots"] for r in chest["order"] if r["sub"] == sub and r["page"] == key)

    page(TRACK, "Pedals into the cockpit", "Carry the pedal tray from the cockpit rack to the front of the floor.", "pedal_plate")
    page(TRACK, "Pedal floor screws", "Fit the washers and tighten the four pedal screws.", install("pedals", "floor"))
    page(TRACK, "Plug in", "Push the pedal lead into the floor socket.", ("plug", "CH-798", "Push the plug"))
    frame["manual"][-1]["diagram_views"][0].update(sources=install("pedals", "lead"), context=["CH-478__001", "CH-781__001"])
    page(TRACK, "Heel plate", "Lower the heel plate and tighten both screws.", install("pedals", "heel"))
    page(TRACK, "Seat into the cockpit", "Carry the seat upright through the door and set the rails behind the pedals.", "pilot_seat")
    page(TRACK, "Seat floor bolts", "Fit the washers and tighten the four seat bolts.", install("seat", "bolt"))
    # The walls would hide both floor connections from the diagram camera.
    for index, (_, page_number) in enumerate(steps):
        view = frame["manual"][page_number]["diagram_views"][0]
        view["direction"] = [.4, 1, -.8]
        if index != 2:
            view["context"] = rows["f13"][:3] + (["CH-781__001"] if index else [])
        if index == 5:
            view["context"] += install("seat", "rails")
    assert len(steps) == 6
    frame["milestones"]["interior"] = frame["milestones"]["ready"][:]
    steps = []
    chapters["cockpit_controls"] = ["Cockpit controls", steps]
    rails, leads = install("sticks","rail"), install("sticks","lead")
    for i, side in enumerate(("Right","Left")):
        screws = rails[4*i:4*i+4]
        n = str(i+1)
        stick = "stick_"+n
        page(TRACK, side+" rail screws", "Fit both washers and leave the screw heads 5 mm out.", screws)
        page(TRACK, side+" wall lead", "Plug the lead into the socket under the rail.", [leads[i]])
        page(TRACK, side+" stick", "Carry the stick to the rail and slide the keyholes down over both heads.",
             stick, ("lower_"+n, "CH-751__00"+n, "Slide the stick down"))
        page(TRACK, side+" rail lock", "Tighten both rail screws.",
             *[("tight:"+s, s, "Tighten the screw") for s in screws[2:]])
        page(TRACK, side+" stick plug", "Push the free plug into the stick.", ("live_"+n,leads[i],"Push the plug"))
        for (_, index) in steps[-5:]:
            view = frame["manual"][index]["diagram_views"][0]
            view.update(direction=[-1 if not i else 1,.35,-.65],
                        context=["CH-581__00"+n,"CH-582__00"+n]+screws,
                        sources=frame["manual"][index]["slots"] if index==steps[-5][1] else
                                list(interior[stick]["slots"]) if index==steps[-3][1] else
                                screws if index==steps[-2][1] else [leads[i]])
    steps = []
    chapters["cockpit_hinges"] = ["Hang the cockpit door", steps]
    plates, pins, clips = (install("door",key) for key in ("plates","hang","springs"))
    page(TRACK, "Hinge plates", "Bolt the plates to the lintel with four washers and screws.", plates)
    for n in (1,2):
        page(TRACK, ("Left" if n==1 else "Right")+" lifting eye", "Screw the lifting eye into the door post on the rack.",
             ("eye_"+str(n),"CH-601-"+("L" if n==1 else "R")+"__001","Screw in the eye"))
    page(TRACK, "Door to the hinges", "Lift the door from the rack and fly the door level to the hinge plates.", "pilot_door")
    frame["slots"]["pilot_door"].update(support_required=True,source_supports=["crane_rigging"])
    flight = trip("pilot_door","pilot_door")
    frame["manual"][-1].update(machine_scope={"service_crane":{"task":"pilot_door"}},objectives=flight[:5])
    page(TRACK, "Hinge pins", "Slip in four washers, push both hinge pins through and fit both rings.", pins)
    page(TRACK, "Gas springs", "Set both short springs between the forks with the rods towards the lintel.", "door_springs")
    page(TRACK, "Spring pins", "Pin both ends of each spring and fit all four rings.", clips)
    frame["milestones"]["pinned"] = pins + clips
    page(TRACK, "Release the door", "Release the magnets and fly the hook clear of the door.")
    frame["manual"][-1].update(machine_scope={"service_crane":{"task":"pilot_door"}},objectives=flight[5:])
    page(TRACK, "Latch the door", "Stand clear and pull the door down until both bolts snap home.",
         ("door_shut","CH-620__002","Pull down"))
    for i,(_,index) in enumerate(steps):
        view = frame["manual"][index]["diagram_views"][0]
        view.update(direction=[.65,.45,-1],context=["CH-511__001","CH-511__002"]+([] if i==0 else plates))
        if i in (1,2,7,8):
            view.update(sources=list(interior["pilot_door"]["slots"]),context=[])
    steps = []
    chapters["cockpit_ride"] = ["Cockpit ride", steps]
    page(TRACK,"Ride the cockpit in","Sit through the side window. Hold S to pull both sticks or W to push. Release to stop. Press E to climb out.",
         ("ride","CH-735__001","Sit in the seat"))
    frame["manual"][-1]["diagram_views"][0].update(sources=["CH-735__001","CH-774-A__001","CH-774-A__002"],
        context=["CH-501__001","CH-501__002","CH-581__001","CH-581__002"])
    for i,side in enumerate(("Right","Left")):
        plug = "CH-199-A__00"+str(i+8)
        page(TRACK, side+" cockpit cable", "Pull the plug from the coil and push the plug into the side connector.",
             ("power_"+str(i+1),plug,"Pull the plug"))
        frame["manual"][-1]["diagram_views"][0].update(sources=["CH-191__00"+str(i+1),plug],context=["CH-522__00"+str(i+1)])
    page(TRACK,"Open the door","Turn the handle and stand clear of the door.",("door_open","CH-620__002","Turn the handle"))
    frame["manual"][-1]["diagram_views"][0].update(sources=list(interior["pilot_door"]["slots"]),context=[])
    steps = []
    chapters["cockpit_windows"] = ["Cockpit screens", steps]
    links = install("screens","s-upper")
    for n in (1,3,2,4):
        side = "Right" if n%2 else "Left"
        label = side+(" lower panel" if n<=2 else " upper panel")
        tray = "screen_"+str(n)
        pieces = list(interior[tray]["slots"])
        if n<=2:
            page(TRACK,label,"Lower the tongue into the sill and plug the lead in beside the stick.",tray,
                 ("sill_"+str(n),pieces[0],"Lower the panel"),
                 ("feed_"+str(n),"CH-675__00"+str(n),"Push the plug"))
        else:
            knobs = [u for u in pieces if u.startswith("CH-655__")]
            page(TRACK,label,"Tip the panel upright. Turn both catches and push the link across the joint.",tray,
                 ("tip_"+str(n),pieces[0],"Tip the panel up"),
                 *[("catch:"+s,s,"Turn the catch") for s in knobs],[links[n-3]])
        frame["manual"][-1]["diagram_views"][0].update(sources=pieces+([] if n<=2 else [links[n-3]]),
            context=["CH-504__00"+str(1 if n%2 else 2)],direction=[-1 if n%2 else 1,.2,-.3])
    knob = next(u for u in interior["screen_main"]["slots"] if u.startswith("CH-655__"))
    page(TRACK,"Main screen","Hang the screen on the door studs. Slide down, turn the catch and connect the lintel cable.",
         "screen_main", ("main_drop","CH-681__001","Slide the screen down"),("catch:"+knob,knob,"Turn the catch"),install("screens","m-hang"))
    frame["manual"][-1]["diagram_views"][0].update(context=["CH-625__001","CH-625__002","CH-625__003","CH-585__001"])
    page(TRACK,"Shut the door","Climb out and pull the door shut.",("final_shut","CH-620__002","Pull down"))
    frame["manual"][-1]["diagram_views"][0].update(sources=list(interior["pilot_door"]["slots"]),context=[])
    return definitions
