"""Fit the finished armour to the chest lift. Coordinates use the chest source frame."""
import math
import chest_hatch
import chest_intake
from chest_armour import HOME, CENTRE, FRONT, TOP
from chest_back import BEDS
from chest_core_frame import stroke
from chest_mounts import bare, fit

BASE = "chest_base"
# What must stand on the chest before each of them.
WAIT = {FRONT: ["front_rail_set", "frame_side_l_bolted", "tie_left_bolted"], TOP: ["backs_hooked"]}


def add(a, b):
    return [round(x+y, 6) for x, y in zip(a, b)]


def build(chest, doc, steps, trip, down, up):
    base = doc["assemblies"][BASE]
    slots, manual = base["slots"], base["manual"]
    design = {(p["sub"], p["page"]): p["slots"] for p in chest["order"]}
    items = {v["instance_id"]: v for v in chest["items"]}
    previous = []
    raised = False

    def chapter(key, title):
        nonlocal rows
        rows = []
        steps[key] = [title, rows]

    def page(title, goal, ids, actions, sources, context=(), task="", direction=(.4,.35,-1)):
        rows.append([BASE, len(manual)])
        view = dict(title=title, sources=sources, context=list(context), offsets={},
                    direction=direction, up=[0,1,0], context_padding=.025)
        done = [dict(owner=BASE, slot=s) for s in ids]
        done.extend(a["completed_by"] for a in actions if a.get("command")=="ride_release")
        step = dict(title=title, goal=goal, slots=ids, view="components", diagram_views=[view],
                    objectives=bare(actions), completed_by=dict(all=done))
        if task:
            step["machine_scope"] = dict(service_crane=dict(task=task))
        manual.append(step)
        return step

    def seat(label):
        return dict(label=label, requires=previous[:], fitting_only=True,
                    requires_state=dict(machine="chest_lift", state={"raised" if raised else "lowered": True}),
                    state_refusal="Raise the chest lift" if raised else "Lower the chest lift")

    def pieces(owner):
        for sid, spec in doc["assemblies"][owner]["slots"].items():
            if "assembly" in spec:
                yield from pieces(spec["assembly"])
            else:
                yield sid

    def fly(owner, title, goal, points, approach=None, held=False):
        unit = doc["assemblies"][owner]
        if owner == chest_hatch.FRAME:
            centre, origin, rotation = chest_hatch.CENTRE, chest_hatch.END, chest_hatch.DOWN
        elif owner in HOME:
            centre, origin, rotation = CENTRE[owner], HOME[owner], [0,0,0]
        else:
            centre, origin, rotation, _ = BEDS[owner]
        support = owner+"_stand"
        task = "mount_"+owner
        spec = seat(unit["title"])
        for name in WAIT.get(owner, []):
            spec["requires"].extend(base["milestones"][name])
        anchor = next(iter(unit["slots"]))
        spec.update(assembly=owner, milestone="ready", pose_source=anchor, child_anchor_slot=anchor,
                    source_supports=["crane_rigging"], support_required=True)
        slots[owner] = spec
        base["milestones"][task] = [owner]
        for key in ("assemblies","assembly_ids"):
            if owner not in doc["crane_rigging"][key]:
                doc["crane_rigging"][key].append(owner)
        route = dict(task=task, title=title, owner=BASE, slot=owner, payload="assembly",
                     load_uid=owner, support=support, position=origin, rotation=rotation,
                     seat=add(up if raised else down, centre), seat_rotation=[0,0,0],
                     source="armour_drive", secured=task, points=points, held=held,
                     armour_entry=approach or [[0,.5,0],[0,0,0]])
        if owner == TOP:
            route["mate_within"] = .42  # its rings pass the front's boxes 40 cm up; the parts themselves never meet
        if owner == chest_hatch.FRAME:
            # Rotate about the lug line, not the centre of the moving plate.
            a = math.radians(94)
            offset = [0,.897*(1-math.cos(a))+.02*math.sin(a),.02*(1-math.cos(a))-.897*math.sin(a)]
            route.update(support="hatch_back", seat=add(route["seat"],offset), seat_rotation=[94,0,0],
                         source="hatch_drive", sling=2.7, handles=chest_hatch.flight()["handles"])
        doc["cranes"].append(route)
        actions = trip(task, owner)
        if held:
            actions.pop()
            for action in actions:
                action["completed_by"]["phase"] = "delivered"
        previous[:] = [owner]
        return page(title, goal, [owner], actions, list(pieces(owner)), task=task)

    rows = []
    chapter("chest_front_on", "Chest front on")
    fly(FRONT, "Onto the rail", "Lift the front by all four threaded eyes. Lower it until its hooks sit on the rail.",
        {"eye_"+str(i): [x,1.215,.56] for i,x in enumerate((-.87,.87,-1.49,1.49))},
        [[0,.15,-.30],[0,.15,0],[0,0,0]])

    def hardware(sub, key, title, goal, context, task="", release=False):
        ids = design[sub,key]
        actions = []
        threaded = []
        for uid in ids:
            item = items[uid]
            kind = item["kind"]
            part = chest["parts"].get(kind)
            spec = seat(part["title"] if part else kind)
            spec.update(accepts=kind, pose_source=uid, collision_shapes=[])
            if part:
                doc["parts"].setdefault(kind, part)
            if uid not in doc["sources"]:
                doc["items"].append(dict(item, location="bin"))
                doc["sources"][uid] = chest["sources"][uid]
            slots[uid] = spec
            fit(actions, uid, kind)
            if uid.startswith("W-24"):
                spec["target_offset"] = [0,.12 if uid.endswith("CH037") else .07,0]  # The hole itself is hidden behind the rail's lip.
            if uid.startswith(("H-","N-")):
                spec["target_offset"] = [0,.07 if uid.startswith("H-24100") else .015,0]
                threaded.append(uid)
            previous[:] = [uid]
        if release:
            actions.append(trip(task)[-1])
        step = page(title, goal, ids, actions, ids, context, task)
        for uid in threaded:
            stroke(step, BASE, base, uid, "wind", "Tighten", [0,1,0], .035, .75, .016, [0,.014])
        return step

    hardware("front", "m2", "Bolts behind the intakes",
             "Fit four washers and tighten the four M24 bolts through the intake openings.",
             [s for s in doc["assemblies"][FRONT]["slots"] if s.startswith("CH-903")])

    drive = base["facing"] = dict(trials={}, gates={})

    def motion(key, owner, verb, label, requires, **extra):
        drive["trials"][key] = dict(target=owner, label=label, verb=verb, requires=requires, **extra)
        return dict(op="operate", machine="armour_drive", command=key,
                    completed_by=dict(machine="armour_drive", owner="@self", turned=key))

    chapter("chest_intakes_on", "Intakes on")

    def cartridge(side, sign):
        owner = "intake_"+side
        task, bed = "lift_"+owner, owner+"_forks"
        unit = doc["assemblies"][owner]
        anchor = unit["root_slot"]
        centre = chest["sources"][anchor]["position"]
        at = add(down, add(centre,[0,0,-1.50]))
        spec = seat(unit["title"])
        spec.update(assembly=owner, milestone="ready", pose_source=anchor,
                    support_required=True, source_supports=[bed])
        slots[owner] = spec
        doc["supports"][bed] = dict(assemblies=[owner], assembly_ids=[owner])
        for key in ("assemblies","assembly_ids"):
            doc["crane_rigging"][key].append(owner)
        doc["cranes"].append(dict(task=task, title=unit["title"], owner=owner, slot="",
            payload="assembly", load_uid=owner, support=owner+"_rack", station=True,
            position=chest_intake.REST[side], rotation=chest_intake.REST_TURN,
            seat=at, seat_rotation=[0,0,0], source="armour_drive", secured="",
            receiver_support=bed, armour_entry=[[0,.30,0],[0,0,0]],
            points=dict(strap_a=[-.20*sign,1.16,.18],strap_b=[.36*sign,1.08,.18])))
        page(side.title()+" intake stand", "Crane the "+side+" intake onto the empty outer stand.",
             [], trip(task), list(unit["slots"]), task=task)

    cartridge("right", 1)

    def roll(side):
        owner = "intake_"+side
        action = motion("roll_"+owner, owner, "Roll", "Intake stand", previous[:], forks=True)
        step = page("Roll the "+side+" stand", "Roll the "+side+" stand to the rim.", [], [action],
                    list(doc["assemblies"][owner]["slots"]))
        step["completed_by"] = action["completed_by"]
    roll("right")

    def push(side):
        owner = "intake_"+side
        action = motion("push_"+owner, owner, "Push", "Intake", previous[:], forks=True)
        action["slots"] = [owner]
        page("Push the "+side+" intake", "Push the "+side+" intake off the forks until all four noses catch.",
             [owner], [action], list(doc["assemblies"][owner]["slots"]))
        previous[:] = [owner]
    push("right")
    cartridge("left", -1)
    roll("left")
    push("left")

    chapter("chest_hatch_on", "Hatch on")
    hardware("hatch", "gear", "The fixed gear", "Tighten four M8 screws through the gear into the right hinge lug.",
             ["CH-920-R__001"])
    hatch = chest_hatch.FRAME
    sling = "mount_"+hatch
    fly(hatch, "Hang the hatch", "Lift by the upper bar. Bring the hatch level to both lugs.",
        chest_hatch.flight()["points"], [[0,0,-.35],[0,0,0]], True)
    hardware("hatch", "hang", "Hinge pins", "Fit both hinge pins and rings. Plug in the hatch lead.",
             ["CH-920-R__001","CH-920-L__001"])
    hardware("hatch", "links", "Swan necks", "Pin both pairs of swan necks and clip on the rings.",
             ["CH-920-R__001","CH-920-L__001"])
    ease = motion("slack", hatch, "Lower", "Strap", previous[:], grip="CH-893-B__001")
    proof = page("Test the links", "Ease the strap a hand’s width. Release the hook once the links hold.",
                 [], [ease, trip(sling)[-1]], ["CH-893-B__001","CH-898__003","CH-898__004"], task=sling)
    proof["completed_by"]["all"].append(ease["completed_by"])
    close = motion("close_hatch", hatch, "Pull", "Handle", previous[:], grip="CH-893-B__002")
    page("Pull it shut", "Pull the lower ochre handle down through both teeth.", [],
         [close], ["CH-893-B__002","CH-892-C__001"])["completed_by"] = close["completed_by"]

    chapter("chest_top_on", "Chest top on")
    fly(TOP, "Over the neck", "Lift the top by its four ring pins. Lower it until the rings sit over the posts.",
        {"ring_"+str(i): [x,.23,z] for i,(x,z) in enumerate(((-1.15,-.20),(1.15,-.20),(-1.15,1.10),(1.15,1.10)))},
        [[0,1.9,0],[0,0,0]], True)
    drive["gates"][TOP] = "close_hatch"
    hardware("top", "m2", "Side bolts", "Fit four washers and tighten the M16 bolts. Release the sling.",
             [s for s in doc["assemblies"][TOP]["slots"] if s.startswith("CH-927")], "mount_"+TOP, True)
    base["milestones"]["roof_secured"] = design["top","m2"][4:]

    chapter("chest_air_test", "Intakes and hatch")
    raised = True
    lift = dict(op="operate", machine="chest_lift", command="up",
                completed_by=dict(machine="chest_lift", state=dict(raised=True)))
    page("Bring the chest up", "Raise the chest lift.", [], [lift],
         ["CH-101__001","CH-101__002"])["completed_by"] = lift["completed_by"]
    test = [dict(op="operate", machine="dock_gauge", command=k, completed_by=dict(machine="dock_gauge",state={k:True}))
            for k in ("air_in","air_out")]
    page("Try the intakes and the hatch", "Push the round gauge in, then draw the gauge back.",
         [], test, ["CH-894-B__001","CH-981-R__001","CH-981-L__001"])["completed_by"] = test[-1]["completed_by"]

    chapter("chest_belly_on", "Belly on")
    # The crane can't hang anything under the standing front or under the shoulders. It sets each piece down on
    # a rolling fork outside them, and the player pushes the fork in (armour_drive.gd _fork()).
    pushed = ""

    def bring(owner, title, offset, points):
        nonlocal pushed
        name = "Panel" if owner == "belly_panel" else title
        fly(owner, title, "Lower the "+name.lower()+" onto the rolling fork.", points)
        doc["assemblies"][owner]["title"] = slots[owner]["label"] = title
        route = doc["cranes"][-1]
        route["seat"] = add(route["seat"], offset)
        slots[owner]["start_offset"] = offset
        if pushed:
            drive["gates"][owner] = pushed
        pushed = "seat_"+owner

    def finish(owner, title, goal, verb, grip):
        action = motion("seat_"+owner, owner, verb, doc["assemblies"][owner]["title"], [owner], grip=grip,
                        released="mount_"+owner)
        page(title, goal, [], [action], list(doc["assemblies"][owner]["slots"]))["completed_by"] = action["completed_by"]

    bring("belly_rails", "Belly rails", [0,.03,-2.25], dict(left=[-.72,.25,0], right=[.72,.25,0]))
    finish("belly_rails", "Hang the rails", "Push the rails in until both hooks drop over the floor edge.", "Push", "CH-967__002")
    drive["gates"][design["belly","jaw"][0]] = pushed
    pushed = ""
    hardware("belly", "jaw", "Floor jaws", "Push both jaws up and tighten the long screws from below.",
             ["CH-974-A__001","CH-974-A__002"])
    hangers = hardware("belly", "chang", "Cover hangers",
        "Turn the four T-bolts across the slots. Fit the hangers, nuts and rubber rings.",
        ["CH-974-A__001","CH-974-A__002"])
    for uid in design["belly","chang"][:4]:
        stroke(hangers, BASE, base, uid, "quarter", "Turn", [0,1,0], .004, .25, .016, [0,-.05])
    for side, sign in (("right",1),("left",-1)):
        bring("cover_"+side, side.title()+" cover", [2.10*sign,0,0], dict(front=[0,.86,-.36],rear=[0,.86,.36]))
        finish("cover_"+side, side.title()+" studs", "Push the "+side+" cover in until both studs catch.", "Push", "CH-978-A")
    bring("belly_panel", "Under-chest panel", [0,0,-1.80], dict(left=[-.54,0,0],right=[.54,0,0]))
    finish("belly_panel", "Seat the panel", "Push the panel in until both studs turn home.", "Push", "CH-977-A")
    for level in ("bottom","middle","top"):
        bring("belly_"+level, level.title()+" plate", [0,.015,-2.25], dict(left=[-.55,.22,0],right=[.55,.22,0]))
        finish("belly_"+level, "Seat the "+level+" plate", "Push the "+level+" plate onto the studs until the leaves catch.",
               "Push", "CH-951")
