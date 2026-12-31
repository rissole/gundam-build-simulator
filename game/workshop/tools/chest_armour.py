"""Rolling front stands and the flat roof stand. Keep the final rail and lug pages in reserve."""
import chest_racks
import chest_back
from chest_mounts import bare, fit

FRONT, TOP = "chest_front", "chest_top"
# Floor stands have sunk before the rolling stands take their place.
# The right side edge must drop west of the web shoe at x -8.45.
HOME = {FRONT: [-7.1, 1.57, 17.58], TOP: [-10.09, 1.32, 20.53]}
CENTRE = {FRONT: [0, 13.965, -1.60], TOP: [0, 15.2, -.45]}
SPREAD = 1.02
CHAPTERS = [
    ("front_frame", "Right front frame", FRONT, 6),
    ("front_plates", "Right front armour", FRONT, 7),
    ("front_left", "Left front armour", FRONT, 7),
    ("front_tunnel", "Hatch tunnel", FRONT, 4),
    ("front_join", "Join the chest front", FRONT, 4),
    ("top_frame", "Chest top frame", TOP, 4),
    ("top_roof", "Chest roof", TOP, 4),
    ("top_collar", "Neck collar", TOP, 3),
    ("top_nose", "Chest nose", TOP, 5),
]

# Design page, goal, action, family to work. A group shares a stroke.
PAGES = [
    ('r1', 'Lower the middle web onto the right forks. Slide the four shelves into the slots.', 'Slide', 'CH-902-D'),
    ('r2', 'Bolt both posts to the shelves. Screw the socket onto the rubber stalk.', 'Screw in', 'CH-906-B'),
    ('r3', 'Seat the inner web on the shelves. Tighten the screws and push in four spacers.', 'Press', 'CH-918-E'),
    ('r4', 'Fit the yellow pins and press both rubber strips onto the frame.', 'Press', 'CH-918-D'),
    ('r5', 'Set both hooks on their bronze shoes and tighten the four bolts.', 'Tighten', 'H-16030'),
    ('r5b', 'Drop the sleeve and pin into the outer hook. Clip in the lead, fit both plugs and snap the cover shut.', 'Snap shut', 'CH-906-F'),
    ('r6', 'Slide the chin under both webs. Turn the yellow cams a quarter turn from inside.', 'Turn', 'CH-918-A'),
    ('r7', 'Clamp the corner and side plates. Turn both pairs of cams.', 'Turn', 'CH-918-A'),
    ('r8', 'Fit the cheek strip and hang the lower face on the pin. Lock the cams.', 'Turn', 'CH-918-A'),
    ('r9', 'Set the upper side in the clamps and turn both cams.', 'Turn', 'CH-918-A'),
    ('r10', 'Hang the upper cheek and face around the intake opening. Lock the cams.', 'Turn', 'CH-918-A'),
    ('r11', 'Lay the strap across the seam and tighten the four screws from behind.', 'Tighten', 'H-08020'),
    ('r12', 'Lower the shoulder and brow, fit the edge trim and lock the cams.', 'Turn', 'CH-918-A'),
    ('l1a', 'Lower the left web and slide in the shelves.', 'Slide', 'CH-902-D'),
    ('l1b', 'Bolt the posts on and screw in the socket.', 'Screw in', 'CH-906-B'),
    ('l1c', 'Fit the inner web, screws and spacers.', 'Press', 'CH-918-E'),
    ('l2', 'Fit the pins and strips. Bolt both hooks to the shoes.', 'Tighten', 'H-16030'),
    ('l2b', 'Connect the intake lead. Clip the thin hatch lead to the inner web.', 'Clip', 'CH-906-J'),
    ('l3', 'Hang the lower armour and lock the cams.', 'Turn', 'CH-918-A'),
    ('l4', 'Fit the upper armour, strap and trim. Lock the cams.', 'Turn', 'CH-918-A'),
    ('t1', 'Set the floor on the middle stand, clamp the walls upright and screw on the roof.', 'Tighten', 'C-12050'),
    ('t2', 'Lay the rubber on the floor and press the sill down.', 'Press', 'CH-919-E'),
    ('t3', 'Bolt the strikers to the sill and both hinge lugs to the roof.', 'Tighten', 'C-12040'),
    ('t4b', 'Screw down the rain bar and press the blank plug into the right wall.', 'Press', 'CH-919-K'),
    ('t4', 'Roll both stands in until the spacers meet the tunnel.', 'Push', ''),
    ('t5', 'Drive the four pins from inside the tunnel.', 'Drive', 'D-30150'),
    ('t6', 'Tighten the eight long bolts through the spacers.', 'Tighten', 'H-16150'),
    ('t7', 'Pull the hatch lead through the left wall. Press the socket onto the lead and into the wall.', 'Press', 'CH-919-J'),
    ('f1', 'Lay the neck beams on the flat stand. Fit the front beam, rear bars and four port plates.', 'Slide', 'CH-924'),
    ('f2', 'Clamp both side beams and tighten the sixteen screws.', 'Tighten', 'H-10060'),
    ('f3', 'Drive a steel ring into each port plate.', 'Drive', 'CH-926'),
    ('f6', 'Screw the four round feet in from below.', 'Screw in', 'CH-927-B'),
    ('f4', 'Clamp both side skirts and tighten the eight screws.', 'Tighten', 'H-12060'),
    ('f5', 'Lay both strips and the split ring on the frame. Push in four spacers.', 'Press', 'CH-934-B'),
    ('r1', 'Lower the four roof plates over the frame and seat the edges.', 'Seat', ''),
    ('r2', 'Tighten the eight roof screws from below.', 'Tighten', 'H-10060'),
    ('c1', 'Set the four straight collar segments around the neck opening.', 'Seat', 'CH-992-L'),
    ('c2', 'Fit eight pins and tap the corners down over the pins.', 'Tap', 'CH-994-L'),
    ('c3', 'Tighten the ten bolts through the ring and roof from below.', 'Tighten', 'H-12080'),
    ('n4', 'Hold the back plate against the spacers and pull both rubber feet through.', 'Pull', 'CH-934-A'),
    ('n5', 'Tighten the four long bolts through the spacers.', 'Tighten', 'H-12150'),
    ('n1', 'Slide both sides and the stiffener together.', 'Slide', 'CH-933-C'),
    ('n2', 'Lower the folded nose plate over the sides and seat the front edge.', 'Seat', 'CH-933-D'),
    ('n3', 'Tighten the four nose screws from below.', 'Tighten', 'H-08020'),
]


def design(chest):
    for p in chest["order"]:
        if p["sub"] not in ("front", "top") or p["page"] in ("m1", "m2"):
            continue
        if p["page"] == "l1":
            # Each crane ride needs its own manual scope.
            for suffix, name, a, b in (("a", "Left shelves", 0, 5), ("b", "Left posts", 5, 13),
                                       ("c", "Left inner web", 13, 22)):
                yield dict(p, page="l1"+suffix, title=name, slots=p["slots"][a:b])
        else:
            yield p


def parents(units):
    return [chest_back.parent(owner, unit) if owner in chest_back.BEDS else dict(id=owner, definition=owner, label=unit["title"], location="support:"+owner+"_stand",
                 frame_offset=[-v for v in CENTRE[owner]], home=HOME[owner], home_rotation_degrees=[0]*3)
            for owner, unit in units.items()]


def flight(owner, uid, source, part, side, index):
    at, yaw = chest_racks.lies(part["family"])[index]
    task = "panel_"+uid.lower().replace("-", "_").replace("__", "_")
    seat = [round(x+y-z, 6) for x, y, z in zip(HOME[owner], source["position"], CENTRE[owner])]
    seat[0] = round(seat[0]+SPREAD*side, 5)
    w, h, d = part["collision_shapes"][0]["size"]
    along = w > d
    at = [at[0], round(at[1]+.003, 6), at[2]]  # off its bearers by a hair, or the lift counts them as in the way
    points = {"magnet_"+k: [sign*w*.24 if along else 0, h/2, 0 if along else sign*d*.24]
              for k, sign in (("a", -1), ("b", 1))}
    # The forward ends of the webs step down below their bounding boxes.
    # Put the first magnet on the flat ledge of each cutout.
    if part["family"] == "CH-901":
        points["magnet_a"] = [0, .7945, -.23]
    elif part["family"] == "CH-905":
        points["magnet_a"] = [0, .5755, -.441]
    return dict(task=task, title=part["short_title"], load_uid=uid, owner=owner, slot=uid,
                secured=task, support=task+"_rack", position=at, rotation=[0, yaw, 0], seat=seat,
                seat_rotation=[0, 180 if abs(source["quaternion"][1]) > .99 else 0, 0],
                receiver="armour_drive", points=points, straight=.32)


def build(chest, steps, trip, frame):
    units, flights, copies = {}, [], {}
    pages = list(design(chest))
    assert len(PAGES) == len(pages) == sum(c for _, _, _, c in CHAPTERS)
    recipe = iter(zip(PAGES, pages))
    for chapter, title, owner, count in CHAPTERS:
        top = owner == TOP
        unit = units.setdefault(owner, dict(title="Chest top" if top else "Chest front",
            carry_class="equipment", work_locations=["support:"+owner+"_stand"],
            slots={}, milestones={}, manual=[], armour=dict(trials={}, gates={}, sides={}, moves={})))
        slots, drive = unit["slots"], unit["armour"]
        rows = []
        for _ in range(count):
            (key, goal, verb, grip), p = next(recipe)
            assert (p["page"], p["sub"]) == (key, "top" if top else "front")
            side = 0 if top or key.startswith("t") else 1 if key.startswith("r") else -1
            ids = p["slots"]
            actions, extra = [], {}
            shown = list(slots)
            before = shown[-1:]
            gate = next(reversed(drive["trials"]), "")
            for uid in ids:
                source = chest["sources"][uid]
                family = source["family"]
                kind = family.lower()
                part = chest["parts"][kind]
                spec = dict(accepts=kind, label=part["title"], pose_source=uid, requires=before)
                if gate:
                    drive["gates"][uid] = gate
                if side:
                    drive["sides"][uid] = side
                if not before:
                    spec.update(requires_state=dict(owner=FRONT if top else "cockpit_frame",
                        slot=next(reversed(units[FRONT]["slots"])) if top else frame["milestones"]["ready"][-1]),
                        fitting_only=True, state_refusal="Join the front" if top else "Fit the seat")
                carry = part["carry"]
                if carry == "crane":
                    assert not extra
                    index = copies.get(kind, 0)
                    copies[kind] = index+1
                    lift = flight(owner, uid, source, part, side, index)
                    flights.append(lift)
                    extra["machine_scope"] = dict(service_crane=dict(task=lift["task"]))
                    unit["milestones"][lift["task"]] = [uid]
                    spec.update(support_required=True, source_supports=["crane_rigging"])
                    actions.extend(trip(lift["task"], uid))
                else:
                    if carry in ("hoist", "trolley"):
                        spec.update(support_required=True, source_supports=[
                            "floor_hoist" if carry == "hoist" else "parts_trolley"])
                        if carry == "hoist":
                            spec["way"] = chest["ways"][uid][-1]
                            if family in ("CH-908-R", "CH-908-L"):
                                # Line up before the turned-up rear edge reaches
                                # the webs. The outer skin is over a metre deep.
                                spec["way"] = [0, 0, -1.15]
                                spec["stood"] = [.55*side, 0, -.83]  # Outside the lift, facing the rim.
                            if family == "CH-933-D":
                                # Follow the rake from above the roof, leaving
                                # the folded return clear as the hoist rolls in.
                                spec["way"] = [round(v*2.8, 6) for v in spec["way"]]
                            if uid == "CH-902-C__002":
                                spec["stood"] = [-.7, 0, -.7]  # The chest on its lift stands straight behind this one.
                    fit(actions, uid, kind)
                # Keep the screw heads and press fits clear for working from inside.
                if carry == "pocket":
                    spec["collision_shapes"] = []
                if top and key == "c3" and uid.startswith("H-"):
                    spec["target_offset"] = [0,.07,0]  # Seen from under the roof, below the ring that hides the hole.
                if family in ("CH-906-H", "CH-906-E"):
                    # The middle of a bent wire is air. Give the loose lead a
                    # narrow grip at its centre instead of a solid metre-wide box.
                    part["collision_shapes"] = [dict(type="box", size=[.025,.12,.025], position=[0,0,0])]
                slots[uid] = spec
                before = [uid]
            group = [s for s in ids if s.startswith(grip+"__")] if grip else ids[-1:]
            if key == "t4":
                group = [s for s in slots if s.startswith("CH-905__")]
            assert group, key
            command = ("roof_" if top else "front_")+key
            drive["trials"][command] = dict(target=group[-1], requires=before, verb=verb)
            for uid in group:
                if key != "t4":
                    drive["moves"][uid] = [command, (chest["ways"].get(uid) or [[0, .08, 0]])[-1]]
            actions.append(dict(op="operate", machine="armour_drive", command=command,
                                completed_by=dict(machine="armour_drive", owner="@self", turned=command)))
            view = dict(title=p["title"], sources=ids or shown, context=shown if ids else [], offsets={},
                        direction=[.45, -.8 if key in ("r2","c3","n3") and top else .75 if top else .3,
                                   -1 if top or key in ("r1","l1a","t1","t2") else 1],
                        up=[0,1,0], context_padding=.025)
            rows.append([owner, len(unit["manual"])])
            unit["manual"].append(dict(title=p["title"], goal=goal, slots=ids, view="components",
                                       diagram_views=[view], objectives=bare(actions), **extra))
        unit["milestones"]["ready"] = list(slots)
        steps[chapter] = [title, rows]
    chest_back.build(chest, steps, units)
    return units, flights
