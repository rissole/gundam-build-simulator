"""The seat's bench work. The floor hardware stays in stock for installation."""
from chest_mounts import fit, bare, solid

STAGE = "cockpit_seat"
TITLE = "Pilot's seat"
# Workbench spans hold the full height of the back and the assembled seat.
BACK, REEL, RODS, SEAT = "seat_back", "seat_reel", "seat_struts", "pilot_seat"
WORK = {
    BACK: ("Seat frame", "bench_4_span", [0, 0, 0]),
    REEL: ("Belt reel", "prep4", [0, 0, -.1]),
    RODS: ("Crash struts", "prep7", [.2655, 0, .1]),
    SEAT: (TITLE, "bench_1_span", [-.2, 0, -.58]),
}
PAGES = [
    (BACK, "blocks", "Back hoop", "Hang the back hoop on Workbench 4. Fit the blocks, press in the bushes and screw the blocks down."),
    (BACK, "bar", "Back crossbar", "Bolt the crossbar across the hoop."),
    (BACK, "lugs", "Corner lugs", "Slide on both corner lugs and tap in the pins."),
    (BACK, "pan", "Pan hoop", "Push the pan hoop into the lugs and pin both ends."),
    (BACK, "panbar", "Pan crossbar", "Turn the frame and bolt the crossbar on from below."),
    (BACK, "web", "Webbing", "Stretch each strap across the frame and hook the free end."),
    (REEL, "spool", "Belt spool", "Set the reel frame on stand D. Wind the belt around the spool and slide the shaft through."),
    (REEL, "ratchet", "Ratchet and pawl", "Clip the ratchet wheel onto the shaft and pin the pawl beside it."),
    (REEL, "clock", "Clock spring", "Hook the clock spring into the shaft and turn the cover a quarter turn."),
    (REEL, "tug", "Tug test", "Pull the belt slowly, then jerk the belt to lock the reel."),
    (BACK, "reelon", "Belt reel", "Carry the reel to the frame and bolt the reel on from the front."),
    (RODS, "rod", "Strut rods", "Set the rods on stand E. Slip on the caps and wind on both pistons."),
    (RODS, "rings", "Crush rings", "Stack four crush rings in each tube and wind the caps down."),
    (SEAT, "rails", "Floor rails", "Set the rails on Workbench 1 and bolt on the rear tie bar."),
    (SEAT, "slide", "Slide beams", "Slide a beam into each rail."),
    (SEAT, "bridge", "Slide ties", "Bolt both tie bars across the slide beams."),
    (SEAT, "lock", "Lock pins", "Drop in the lock pins and springs, then wind down the caps."),
    (SEAT, "pull", "Pull bar", "Hook the pull bar over both pins. Fit the pivot screws and split pins."),
    (SEAT, "front", "Front tie bar", "Bolt the front tie bar across the rails."),
    (SEAT, "clicks", "Five clicks", "Lift the yellow bar and push the slide through all five stops."),
    (SEAT, "guides", "Guide tubes", "Set the guide tubes in the sockets and tap the pins through the feet."),
    (SEAT, "feet", "Strut feet", "Carry the struts to the slide and bolt down both feet."),
    (SEAT, "drop", "Frame and guides", "Lower the frame over both guides. Bolt on the struts and screw down the guide head."),
    (SEAT, "lap", "Lap straps", "Bolt the leg strap and both lap straps to the frame."),
    (SEAT, "pads", "Seat and back pads", "Hook both pads over the frame and press the studs home."),
    (SEAT, "bolster", "Bolsters", "Snap the four bolsters onto the edges of the pads."),
    (SEAT, "shoulder", "Shoulder straps", "Lay both straps over the hoop. Turn the seat and clip the locks into the reel yoke."),
    (SEAT, "guide", "Strap guide", "Bolt the guide over the shoulder straps."),
    (SEAT, "hblock", "Headrest blocks", "Screw down both blocks. Fit the plungers and springs, then wind on the caps."),
    (SEAT, "posts", "Headrest", "Push in the posts and fit the plate. Turn the seat back, fit the pad and push the headrest down."),
    (SEAT, "tongues", "Belt tongues", "Snap a tongue and lock onto each strap."),
    (SEAT, "buckle", "Buckle", "Set the buckle box on the leg strap. Stack the spring, plate and button, then screw on the cover."),
    (SEAT, "suit", "Suit socket", "Screw the socket under the pan and plug in the suit lead."),
    (SEAT, "sit", "Sit down", "Carry the seat to the floor beside Workbench 2. Sit down, snap all four tongues into the buckle and press the button to stand up."),
]
JOIN = {"reelon": REEL, "feet": RODS, "drop": BACK}


# Hand moves immediately follow the piece at which the player works.
def gestures(key, ids):
    if key == "hblock":
        return [(uid, "thread", "Tighten the spring cap") for uid in ids[-2:]]
    if key == "posts":
        return [(ids[-1], "lower", "Push down the headrest")]
    if key == "sit":
        return [("CH-734__001", "sit", "Sit in the seat"),
                *[(f"CH-742__00{i}", "snap", "Click in the tongue") for i in range(1,5)],
                ("CH-747__001", "release", "Press the buckle button")]
    if key == "rod":
        return [(uid, "thread", "Wind on the piston") for uid in ids[-2:]]
    if key == "rings":
        return [(f"CH-714__00{i}", "thread", "Tighten the strut cap") for i in (1, 2)]
    if key == "lock":
        return [(uid, "thread", "Tighten the spring cap") for uid in ids[-2:]]
    if key == "clicks":
        return [("CH-707__001", "lift", "Lift the yellow bar"), ("CH-707__001", "push", "Push the slide")]
    if key == "guides":
        return [(uid, "tap", "Tap the guide pin") for uid in ids[-2:]]
    if key == "lugs":
        return [(uid, "tap", "Tap the lug pin") for uid in ids[-2:]]
    if key == "web":
        return [(uid, "stretch", "Stretch the strap") for uid in ids]
    if key == "spool":
        return [(ids[2], "wind", "Wind the belt")]
    if key == "clock":
        return [(ids[-1], "quarter", "Turn the cover")]
    if key == "tug":
        return [("CH-729__001", "slow", "Pull the belt slowly"), ("CH-729__001", "jerk", "Jerk the belt")]
    return []


def hoop(back):
    # Leave the opening clear between the tubes. Approximate the 15 degree
    # lean with short lengths, so a hand can reach the crossbar through it.
    if back:
        return solid([[x-.013,x+.013,y-.049,y+.049,y*.268-.026,y*.268+.026]
                      for x in (-.225,.225) for y in [(i-3.5)*.094 for i in range(8)]]
                     + [[-.225,.225,.352,.38,.084,.112]])
    return solid([[x-.013,x+.013,-.013,.013,-.203,.203] for x in (-.225,.225)]
                 + [[-.225,.225,-.013,.013,-.203,-.177]])


def build(chest):
    rows = {p["page"]: p["slots"] for p in chest["order"] if p["sub"] == "seat"}
    assert list(rows)[:-2] == [p[1] for p in PAGES]
    items = {i["instance_id"]: i["kind"] for i in chest["items"]}
    definitions, builds, used, shown, before = {}, [], [], {}, {}
    for owner, key, title, goal in PAGES:
        ids = rows[key]
        if owner not in definitions:
            name, station, position = WORK[owner]
            root = ids[0]
            definitions[owner] = dict(title=name, carry_class="two_hand", interaction="components", root_slot=root,
                frame_source=root, work_locations=["station"], only_station=station, bench_span=station.endswith("_span"), render_groups=True, merge_after="ready", merge_mounted=True,
                station_hold=dict(rotation_degrees=[-90, 180, 0] if owner == SEAT else [90, 0, 0], position=position), handling=dict(distance=1.05),
                slots={}, hand_moves={}, manual=[], milestones={"ready": []})
            builds.append(dict(id=owner, definition=owner, label=name, base=root, home=[0]*3,
                               home_rotation_degrees=[0]*3, home_shelf=True, home_forward=0))
            shown[owner], before[owner] = [], []
        definition = definitions[owner]
        slots, objectives, sources = [], [], list(ids)
        if key in JOIN:
            child = JOIN[key]
            source = definitions[child]["root_slot"]
            definition["slots"][child] = dict(assembly=child, milestone="ready", label=WORK[child][0],
                                              pose_source=source, requires=before[owner])
            objectives.append(dict(op="seat", slot=child))
            slots.append(child)
            sources.insert(0, source)
            before[owner] = [child]
        for uid in ids:
            kind = items[uid]
            if slots and items.get(slots[-1]) == kind:
                required = definition["slots"][slots[-1]]["requires"]
            else:
                required = before[owner]
            definition["slots"][uid] = dict(accepts=kind, label=chest["parts"][kind]["title"],
                                             pose_source=uid, requires=required)
            if key == "web":
                definition["slots"][uid]["target_offset"] = [-.15, 0, 0]  # aim on the hooked half, clear of the centre post
            if uid != definition["root_slot"]:
                fit(objectives, uid, kind)
                slots.append(uid)
            before[owner] = list(objectives[-1]["slots"]) if objectives else [uid]
        moves = gestures(key, ids)
        if moves:
            # A row per hook or pin, so that the next pickup waits for the hand.
            ordered = []
            for uid in ids or [None]:
                if uid and uid != definition["root_slot"]:
                    fit(ordered, uid, items[uid])
                for index, (sid, action, label) in enumerate(moves):
                    if uid and sid != uid and not (key == "rings" and uid == ids[-1]):
                        continue
                    command = f"{key}_{index}"
                    definition["hand_moves"][command] = dict(sid=sid, action=action, label=label)
                    if len([m for m in moves if m[1] == action]) > 1:
                        definition["hand_moves"][command]["group"] = key + "_" + action
                    ordered.append(dict(op="operate", machine="seat_work", command=command,
                                        completed_by=dict(machine="seat_work", owner="@self", turned=command)))
            if key in ("web", "lugs", "rod", "lock", "guides", "hblock"):
                objectives += [o for o in ordered if o["op"] == "operate"]
            else:
                objectives = ordered
        if key == "sit":
            definition["hand_moves"]["floor"] = dict(sid="CH-734__001", action="place", label="Carry the seat to the floor")
            objectives.insert(0, dict(op="operate", machine="seat_work", command="floor",
                                      completed_by=dict(machine="seat_work", owner="@self", turned="floor")))
        used.extend(ids)
        definition["milestones"]["ready"].extend(slots)
        view = dict(title=title, sources=sources or shown[owner], context=list(shown[owner]) if sources else [],
                    offsets={}, direction=[.65, .55, -1], up=[0, 1, 0], context_padding=.04)
        definition["manual"].append(dict(title=title, goal=goal, slots=slots, view="components",
                                         objectives=bare(objectives), diagram_views=[view]))
        shown[owner].extend(sources)
    for uid in ("CH-715__001", "CH-716__001"):
        definitions[BACK]["slots"][uid]["collision_shapes"] = hoop(uid.startswith("CH-715"))
    # A strap bends over the hoop. Its catalogue box encloses the pilot's head.
    # Use the five straight runs instead so the eye sees through the opening.
    for i, uid in enumerate(rows["shoulder"][:2]):
        sign = 1 if not i else -1
        points = [(-.018,-.279,-.252),(.018,.026,-.2),(.018,.277,.1),(.018,.223,.249),(.018,-.034,.178)]
        boxes = []
        for a,b in zip(points, points[1:]):
            for step in range(6):
                ends = [[(v+(w-v)*t/6)*(sign if axis==0 else 1) for axis,(v,w) in enumerate(zip(a,b))] for t in (step,step+1)]
                boxes.append([edge for pair, width in zip(zip(*ends), (.016,.004,.004)) for edge in (min(pair)-width,max(pair)+width)])
        definitions[SEAT]["slots"][uid]["collision_shapes"] = solid(boxes)
    for uid, spec in definitions[SEAT]["slots"].items():
        if uid.startswith(("CH-738", "CH-739", "CH-742", "CH-743", "CH-747")):
            spec["render"] = "separate"
    definitions[SEAT]["travelling"] = [uid for page in ("slide", "bridge", "lock", "pull") for uid in rows[page]]
    return definitions, builds, used


def steps():
    counts = dict.fromkeys(WORK, 0)
    for owner, *_ in PAGES:
        yield [owner, counts[owner]]
        counts[owner] += 1
