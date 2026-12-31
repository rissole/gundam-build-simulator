"""Fit the finished armour to the chest lift. Coordinates use the chest source frame."""
from chest_armour import HOME, CENTRE, FRONT, TOP
from chest_back import BEDS
from chest_core_frame import stroke
from chest_mounts import bare, fit

BASE = "chest_base"
# Cross-lane seats. Add the cockpit connections and tensioned ties here at join.
WAIT = {FRONT: ["front_rail_set", "frame_side_l_bolted"], TOP: []}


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

    def fly(owner, title, goal, points, approach=None, held=False):
        unit = doc["assemblies"][owner]
        if owner in HOME:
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
        doc["cranes"].append(route)
        actions = trip(task, owner)
        if held:
            actions.pop()
        previous[:] = [owner]
        return page(title, goal, [owner], actions, list(unit["slots"]), task=task)

    rows = []
    chapter("chest_front_on", "Chest front on")
    fly(FRONT, "Onto the rail", "Lift the front by all four threaded eyes. Lower the hooks until the shoes bear.",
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
            if uid.startswith(("H-","N-")):
                spec["target_offset"] = [0,.015,0]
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
