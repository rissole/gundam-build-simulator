"""The seat's bench work. The floor hardware stays in stock for installation."""
from chest_mounts import fit, bare

STAGE = "cockpit_seat"
TITLE = "Pilot's seat"
# Workbench spans hold the full height of the back and the assembled seat.
BACK, REEL, RODS, SEAT = "seat_back", "seat_reel", "seat_struts", "pilot_seat"
WORK = {
    BACK: ("Seat frame", "bench_4_span", [0, 0, 0]),
    REEL: ("Belt reel", "prep4", [0, 0, -.1]),
    RODS: ("Crash struts", "prep7", [.2655, 0, .1]),
    SEAT: (TITLE, "bench_1_span", [.2, 0, -.58]),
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
    (SEAT, "shoulder", "Shoulder straps", "Lay both straps over the hoop and clip the locks into the reel yoke."),
    (SEAT, "guide", "Strap guide", "Bolt the guide over the shoulder straps."),
    (SEAT, "hblock", "Headrest blocks", "Screw down both blocks. Fit the plungers and springs, then wind on the caps."),
    (SEAT, "posts", "Headrest", "Push the posts into the blocks, then fit the headrest plate and pad."),
    (SEAT, "tongues", "Belt tongues", "Snap a tongue and lock onto each strap."),
    (SEAT, "buckle", "Buckle", "Set the buckle box on the leg strap. Stack the spring, plate and button, then screw on the cover."),
    (SEAT, "suit", "Suit socket", "Screw the socket under the pan and plug in the suit lead."),
    (SEAT, "sit", "Sit down", "Sit in the seat, snap all four tongues into the buckle and press the button to stand up."),
]
JOIN = {"reelon": REEL, "feet": RODS, "drop": BACK}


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
                frame_source=root, work_locations=["station"], only_station=station, render_groups=True,
                station_hold=dict(rotation_degrees=[90, 0, 0], position=position), handling=dict(distance=1.05),
                slots={}, manual=[], milestones={"ready": []})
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
            if uid != definition["root_slot"]:
                fit(objectives, uid, kind)
                slots.append(uid)
            before[owner] = list(objectives[-1]["slots"]) if objectives else [uid]
        used.extend(ids)
        definition["milestones"]["ready"].extend(slots)
        view = dict(title=title, sources=sources or shown[owner], context=list(shown[owner]) if sources else [],
                    offsets={}, direction=[.65, .55, -1], up=[0, 1, 0], context_padding=.04)
        definition["manual"].append(dict(title=title, goal=goal, slots=slots, view="components",
                                         objectives=bare(objectives), diagram_views=[view]))
        shown[owner].extend(sources)
    return definitions, builds, used


def steps():
    counts = dict.fromkeys(WORK, 0)
    for owner, *_ in PAGES:
        yield [owner, counts[owner]]
        counts[owner] += 1
