"""Continue on stand S after the crown sling comes off."""
from itertools import groupby

import chest_turn

BEARING = "chest_bearing"
GOALS = {
    "snap": "Snap the spring ring into the rim groove.",
    "liners": "Turn the cup mouth up. Press in the crown button and lay in the four liners.",
    "ports": "Screw in the holder, nipple and sensor. Turn the lock nut.",
    "pump": "Pump grease to the open port.",
    "bleed": "Fit the seal and turn the bleed screw to close the port.",
}
FIRST = {"liners": "mouth_up"}
LAST = {"bleed": "bleed", "pump": "prime", "ports": "lock_sensor", }


def on_stand(chest, joint, steps):
    pages = [p for p in chest["order"] if p["sub"] == "sockets" and p["unit"] == [1]]
    mechanism = joint["joint"]
    before = joint["milestones"]["cup_set"]
    context = [uid for p in pages[:4] for uid in p["slots"]] + before[1:]
    chapter = []
    gate = ""
    for page in pages[12:]:
        name = page["page"]
        if name not in GOALS:
            break
        rows = []

        def operate(command):
            nonlocal gate
            gate = command
            mechanism["trials"][command] = before
            rows.append(dict(op="operate", machine="socket_fork", command=command,
                             completed_by=dict(machine="socket_fork", owner="@self", turned=command)))

        if name in FIRST:
            operate(FIRST[name])
        pieces = page["slots"]
        for kind, group in groupby(pieces, lambda uid: chest["sources"][uid]["family"].lower()):
            lot = list(group)
            for uid in lot:
                slot = dict(accepts=kind, label=chest["parts"][kind]["title"], pose_source=uid,
                            requires=before, fitting_only=True, collision_shapes=[],
                            requires_state=dict(machine="cup_tools", state=dict(closed=True)),
                            state_refusal="Tighten the rim screws")
                way = chest["ways"][before[0] if kind == "n-10" else uid][-1]
                slot["way"] = way
                if name == "liners":
                    # Aim down the insertion line where the part crosses the lip.
                    position = chest["sources"][uid]["position"]
                    depth = .965926*(position[1]-14.4) - .258819*(position[0]-2.45)
                    slot["target"] = [round(x+shift+v*(depth+.045),6) for x,shift,v in
                                      zip(position,chest_turn.OFFSET,[.258819,-.965926,0])]
                if name in ("ports", "bleed"):
                    slot["target_offset"] = [round(.38*v, 6) for v in way]
                if kind in ("n-10", "h-10050"):
                    mechanism["moving"].append(uid)
                if name == "snap":
                    # Grasp the near edge of the split ring, clear of the empty bore.
                    slot["target_offset"] = [0, 0, -.36]
                joint["slots"][uid] = slot
                mechanism["gates"][uid] = gate
            rows.append(dict(op="fit", slots=lot))
            before = lot
        if name in LAST:
            operate(LAST[name])
        if name == "pump":
            mechanism["nipple"] = next(uid for uid in context if uid.startswith("G-01__"))
        title = page["title"]
        diagram = dict(title=title, sources=pieces or [mechanism["nipple"]], context=[uid for uid in context if pieces or uid != mechanism["nipple"]], offsets={},
                       direction=[.55,-1,.28], up=[0,0,-1], context_padding=.05)
        chapter.append([chest_turn.ID, len(joint["manual"])])
        joint["manual"].append(dict(title=title, goal=GOALS[name], slots=pieces, view="components",
                                    objectives=rows, diagram_views=[diagram]))
        context.extend(pieces)
    steps[BEARING] = ["Shoulder bearing", chapter]
