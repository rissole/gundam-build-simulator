"""Bench-built catch and opener, then the armoured hatch on the neck trestles."""
from chest_panel import panel_boxes
from chest_mounts import bare, fit

CATCH, OPENER, FRAME = "hatch_catch", "hatch_opener", "hatch_frame"
FLIP = "hatch_over"
CENTRE = [0, 13.703, -2.14]
# Account for the four-degree rake in the design. The rear faces up on landing.
START, END = [-5.5, 1.1205, 19.6], [-5.5, 1.0765, 19.6]
UP, DOWN = [94, 0, 0], [-86, 0, 0]
CHAPTERS = [(CATCH, "Hatch catch", 0, 2), (OPENER, "Hatch opener", 2, 8),
            (FRAME, "Hatch frame and armour", 8, 15), ("hatch_works", "Hatch mechanisms", 15, 25)]

# page: goal, verb, movement, grip family (otherwise the last fitting)
PAGES = {
    "hooks": ("Lay the catch shaft on Workbench 2. Slide on the lever, arms and hooks and drive the pins.", "Drive", "pin", ""),
    "hooks-ends": ("Push the springs, bushes and blocks together. Turn a hook and let go.", "Turn", "spring", "CH-881-B"),
    "gears": ("Set the motor on Workbench 3. Tighten the three ring gear screws.", "Tighten", "wrench", ""),
    "planets": ("Fit the motor gear. Drop in three planets and a carrier. Repeat twice, then run the motor.", "Test", "race", "CH-885-E"),
    "clutch": ("Alternate bronze and steel on the hub. Fit the cone spring and wind the nut down.", "Wind", "wind", ""),
    "cup": ("Drive the shaft pin through the cup. Turn the shaft until the clutch slips.", "Turn", "slip", "CH-887-B"),
    "tube": ("Slide the discs and bushes into the tube and fasten the four screws.", "Slide", "slide", "CH-887-D"),
    "pinion": ("Key the pinion onto the shaft and clip on the ring. Turn the pinion against the brake.", "Turn", "slip", "CH-889-B"),
    "frame": ("Lay the seven ribs across the neck trestles and push both posts onto the tongues.", "Push", "slide", ""),
    "wedges": ("Tap the first wedge home. Drive the other thirteen along the posts.", "Tap", "tap", ""),
    "arms": ("Press in the bushes and bolt both hinge arms from outside.", "Tighten", "wrench", ""),
    "rubber": ("Lay the rubber sheet across the ribs and smooth the sheet flat.", "Smooth", "smooth", ""),
    "armour": ("Set the three armour plates down and draw both straps tight.", "Strap", "strap", ""),
    "recess": ("Press the ochre recesses into the plates.", "Press", "press", ""),
    "armour-bolts": ("Turn the hatch over with the crane. Tighten the twelve bolts from behind and release the straps.", "Tighten", "wrench", ""),
    "catch-in": ("Lower the catch arms through the slots and tighten the block bolts with the long wrench.", "Tighten", "long", ""),
    "springs": ("Lay a spring in each post and push in the guide tubes and caps.", "Push", "press", ""),
    "rods": ("Slide each rod through its fork and spring. Pin two swan necks to each fork.", "Drive", "pin", ""),
    "handles": ("Fit both bars from below. Screw the feet onto the top bar.", "Screw in", "wrench", ""),
    "try-catch": ("Pull the lower bar and let go.", "Pull", "catch", "CH-893-B"),
    "wind": ("Wind the nuts until both forks meet the arms. Lock each pair.", "Wind", "compress", ""),
    "opener-in": ("Set the roller in the saddles and torque the four bolts.", "Torque", "long", ""),
    "lamp": ("Fit the switch and lamp. Plug in the wires and press the switch.", "Press", "light", "CH-894-A"),
    "back": ("Lay the back plate over the hooks and tighten all ten screws.", "Tighten", "wrench", ""),
    "seal": ("Screw on the red knob and press the seal into the groove. Pull the knob to test the catch.", "Pull", "catch", "CH-895-B"),
}


# The rubber is open through the middle. Four strips follow the rake of
# the stock mesh so carrying the loop does not carry a solid door.
SEAL = [dict(type="box", size=[1.165, .017, .008], position=[0, side*.8165, -side*.0571],
             rotation_degrees=[-4,0,0]) for side in (-1,1)] + [
        dict(type="box", size=[.017, 1.62, .008], position=[side*.574, 0, 0],
             rotation_degrees=[-4,0,0]) for side in (-1,1)]


def operate(key):
    return dict(op="operate", machine="hatch_drive", command=key,
                completed_by=dict(machine="hatch_drive", owner="@self", turned=key))


def build(chest, steps, builds, trip):
    pages = [p for p in chest["order"] if p["sub"] == "hatch" and p["page"] in PAGES]
    assert [p["page"] for p in pages] == list(PAGES)
    chest["parts"]["ch-895-c"].update(collision_shapes=SEAL, handling=dict(distance=.47))
    raked = {"CH-899-R", "CH-899-L", "CH-891-A", "CH-892-A", "CH-892-B", "CH-892-C", "CH-893-A", "CH-895-A"}
    panel_boxes(chest, (uid for p in pages for uid in p["slots"]), raked, -4)
    parts, sources = chest["parts"], chest["sources"]
    definitions = {}
    for owner, title, start, end in CHAPTERS[:3]:
        frame = owner == FRAME
        root = None if frame else pages[start]["slots"][0]
        origin = CENTRE if frame else sources[root]["position"]
        slots, trials, gates, manual = {}, {}, {}, []
        before, shown = [], []
        gate = ""
        for index in range(start, len(pages) if frame else end):
            p = pages[index]
            key, name, ids = p["page"], p["title"], p["slots"]
            goal, verb, motion, grip = PAGES[key]
            actions, wanted, drawn = [], [], []
            extra = {}
            if key == "armour-bolts":
                actions += trip(FLIP)
                extra["machine_scope"] = {"service_crane": {"task": FLIP}}
            child = {"catch-in": CATCH, "opener-in": OPENER}.get(key)
            if child:
                unit = definitions[child]
                slots[child] = dict(assembly=child, label=unit["title"], milestone="ready",
                                    target=[0, -.72 if child == CATCH else .83, .2],
                                    requires=before, pose_source=unit["root_slot"])
                gates[child] = gate
                actions.append(dict(op="seat", slot=child))
                before = [child]
                wanted.append(child)
                drawn.extend(unit["slots"])
            for uid in ids:
                kind = sources[uid]["family"].lower()
                slot = dict(accepts=kind, label=parts[kind]["title"], pose_source=uid, requires=before)
                if key == "armour-bolts" and uid == ids[0]:
                    slot.update(requires_state=dict(machine="hatch_drive", state=dict(flipped=True)),
                                state_refusal="Turn the hatch over", fitting_only=True)
                if frame and not before:
                    slot.update(requires_state={"owner": "chest_base", "slot": "chest_neck"},
                                state_refusal="Fit the neck first")
                if gate:
                    gates[uid] = gate
                if uid != root:
                    x, y, z = [round(a-b, 5) for a, b in zip(sources[uid]["position"], origin)]
                    # Pick from the exposed face, clear of the receiver.
                    slot["target"] = [x, y, (-.105 if index < 14 else .125) - .07*y] if frame else [x, y, max(.085,z)]
                    if kind == "ch-895-c":
                        slot["target"] = [0, -.81, .15]
                    if kind in ("ch-889-e","n-16"):
                        slot["target"] = [x, round(y-.245,5), round(.125-.07*(y-.245),5)]
                    if key == "handles" and kind.startswith("ch-893-"):
                        # Reach under the free ends, beyond the trestles.
                        slot["target"] = [x, y, -.09 - .07*y]
                    # Keep the raked part profile when fitted too. An empty
                    # profile falls back to mesh bounds across both bar openings.
                    if kind.upper() not in raked and kind not in ("ch-890-a", "ch-890-d"):
                        slot["collision_shapes"] = []
                    fit(actions, uid, kind)
                    wanted.append(uid)
                slots[uid] = slot
                before = [uid]
                if key == "wedges" and uid == ids[0]:
                    gate = "hatch_first_wedge"
                    trials[gate] = dict(target=uid, requires=before, verb=verb, motion=motion)
                    actions.append(operate(gate))
            drawn.extend(ids)
            gate = "hatch_" + key
            target = next((s for s in reversed(slots) if s.startswith(grip+"__")), before[0]) if grip else before[0]
            trials[gate] = dict(target=target, requires=before, verb=verb, motion=motion)
            actions.append(operate(gate))
            view = dict(title=name, sources=drawn or shown, context=shown[:] if drawn else [], offsets={},
                        direction=[.32,.32,-1 if frame and index < 14 else 1], up=[0,1,0], context_padding=.025)
            manual.append(dict(title=name, goal=goal, slots=wanted, view="components",
                               objectives=bare(actions), diagram_views=[view], **extra))
            shown.extend(drawn)
        definition = dict(title="Hatch" if frame else title, slots=slots, manual=manual,
                          milestones=dict(ready=list(slots)), hatch=dict(trials=trials, gates=gates))
        if frame:
            definition.update(carry_class="equipment", work_locations=["support:hatch_front", "support:hatch_back"])
            definition["milestones"]["strapped"] = [s for p in pages[8:14] for s in p["slots"]]
        else:
            definition.update(carry_class="two_hand", interaction="components", root_slot=root, frame_source=root,
                              work_locations=["station"], bench_span=True, only_station="bench_2_span" if owner == CATCH else "bench_3_span",
                              station_hold=dict(rotation_degrees=[90,0,0], position=[0 if owner == CATCH else -.228,0,0], turns=False),
                              handling=dict(distance=.8))
            builds.append(dict(id=owner, definition=owner, label=title, base=root, home=[0]*3,
                               home_rotation_degrees=[0]*3, home_shelf=True, home_forward=0))
        definitions[owner] = definition
    for stage, title, start, end in CHAPTERS:
        owner = FRAME if start >= 8 else stage
        first = start-8 if owner == FRAME else 0
        steps[stage] = [title, [[owner, i] for i in range(first, first+end-start)]]
    return definitions


def parent():
    return dict(id=FRAME, definition=FRAME, label="Hatch", location="support:hatch_front",
                frame_offset=[-v for v in CENTRE], home=START, home_rotation_degrees=UP, rotation_degrees=UP)


def flight():
    # The straps hold the load together. No fastener pins it to the trestles.
    return dict(task=FLIP, title="Hatch", load_uid=FRAME, owner=FRAME, slot="", secured="",
                support="hatch_front", receiver_support="hatch_back", position=START, rotation=UP,
                seat=END, seat_rotation=DOWN, source="hatch_drive", receiver="hatch_drive", payload="assembly",
                points={"strap_left":[-.25,0,0], "strap_right":[.25,0,0]},
                handles={"strap_left":[-.5,0,0], "strap_right":[.5,0,0]}, sling=2.7, rolled=[0,0,0], straight=.3)
