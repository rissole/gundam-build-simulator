"""The pedal tray before installation. A pair on each stand shares a page and a frame."""
from chest_mounts import fit, bare

STAGE, TITLE = "cockpit_pedals", "Pilot's pedals"
AIR, BASE, FEET = "pedal_dampers", "pedal_plate", "pedal_pair"
WORK = {
    AIR: ("Pedal dampers", "prep7", [-.16, -.02, -.09], [150, 0, 0]),
    BASE: (TITLE, "prep3", [0, 0, -.13], [120, 0, 0]),
    FEET: ("Pedals", "prep8", [-.16, 0, 0], [90, 0, 0]),
}
PAGES = [
    (AIR, "piston", "Pistons", "Set both rods on stand E. Screw on the pistons and roll the seals into their grooves."),
    (AIR, "gland", "Glands", "Slide the small seals and glands onto the rods."),
    (AIR, "cylinder", "Cylinders", "Push the cylinders over the pistons and fit the yellow air screws."),
    (AIR, "puff", "First puff", "Push the rod, turn the yellow screw, then push the rod slowly."),
    (AIR, "spring", "Springs and forks", "Slip on the springs, then wind on the nuts and forks."),
    (BASE, "buffers", "Buffers", "Set the floor plate on stand C and screw in the four buffers."),
    (BASE, "brackets", "Brackets", "Set the centre and side brackets on the plate and tighten all six screws."),
    (FEET, "bushes", "Pedals", "Set both pedals on stand F and tap a bush into each end of each hub."),
    (FEET, "sectors", "Pedal sectors", "Press a sector onto either end of the first hub, then fit the other sector opposite."),
    (BASE, "shaft", "Cross shaft", "Set the pedals between the brackets. Push the shaft through and clip on both rings."),
    (BASE, "dampers", "Dampers in", "Set the dampers under the pedals and tap in both pairs of pins."),
    (BASE, "stomp", "First stomp", "Push each pedal down to the rubber and let go."),
    (BASE, "sensors", "Sensors", "Mesh the sensors with the sectors and screw both sensors down."),
    (BASE, "lead", "Pedal lead", "Plug the pedal lead into both sensors."),
    (BASE, "treads", "Treads", "Press the rubber treads onto the pedals. Carry the tray to the cockpit rack."),
]
TESTS = {"treads": ["rack"], "puff": ["push", "turn", "slow"], "stomp": ["left", "right"]}
JOIN = {"shaft": FEET, "dampers": AIR}
AIM = {"CH-785": [0, .008, 0], "CH-796": [0, .04, .008], "CH-795": [0, .008, 0]}


def steps():
    count = dict.fromkeys(WORK, 0)
    for owner, *_ in PAGES:
        yield [owner, count[owner]]
        count[owner] += 1


def build(chest):
    rows = {p["page"]: p["slots"] for p in chest["order"] if p["sub"] == "pedals"}
    assert list(rows)[:-4] == [p[1] for p in PAGES]
    kinds = {i["instance_id"]: i["kind"] for i in chest["items"]}
    definitions, builds, used = {}, [], []
    for owner, key, title, goal in PAGES:
        ids = rows[key]
        if owner not in definitions:
            name, station, position, rotation = WORK[owner]
            root = ids[0]
            definitions[owner] = dict(title=name, carry_class="two_hand", interaction="components",
                root_slot=root, frame_source=root, work_locations=["station"], only_station=station,
                station_hold=dict(rotation_degrees=rotation, position=position), handling=dict(distance=.8),
                slots={}, manual=[], milestones={"ready": []}, pedal_rows={})
            builds.append(dict(id=owner, definition=owner, label=name, base=root, home=[0]*3,
                               home_rotation_degrees=[0]*3, home_shelf=True, home_forward=0))
        d = definitions[owner]
        d["pedal_rows"][key] = ids
        previous = list(d["slots"])
        actions, slots, sources = [], [], list(ids)
        if key in JOIN:
            child = JOIN[key]
            source = definitions[child]["root_slot"]
            d["slots"][child] = dict(assembly=child, milestone="ready", label=WORK[child][0],
                                     pose_source=source, requires=previous)
            actions.append(dict(op="seat", slot=child))
            slots.append(child)
            sources[:0] = list(definitions[child]["slots"])
        for uid in ids:
            kind = kinds[uid]
            needs = slots[-1:] or previous
            if actions and actions[-1]["op"] == "fit":
                last = actions[-1]
                needs = d["slots"][slots[-1]]["requires"] if kind == last["kind"] else list(last["slots"])
            spec = d["slots"][uid] = dict(accepts=kind, label=chest["parts"][kind]["title"],
                                         pose_source=uid, requires=needs)
            family = uid.split("__")[0]
            if family in AIM:
                spec["target_offset"] = AIM[family]
            if uid != d["root_slot"]:
                fit(actions, uid, kind)
                slots.append(uid)
        for cmd in TESTS.get(key, []):
            actions.append(dict(op="operate", machine="pedal_bench", command=cmd,
                                completed_by=dict(machine="pedal_bench", owner="@self", turned=cmd)))
        used.extend(ids)
        d["milestones"]["ready"].extend(slots)
        context = [s for s in previous if s not in WORK]
        view = dict(title=title, sources=sources or context, context=context if sources else [],
                    offsets={}, direction=[.45, .75, 1], up=[0, 1, 0], context_padding=.025)
        d["manual"].append(dict(title=title, goal=goal, slots=slots, view="components",
                                objectives=bare(actions), diagram_views=[view]))
    assert len(used) == 58
    return definitions, builds, used
