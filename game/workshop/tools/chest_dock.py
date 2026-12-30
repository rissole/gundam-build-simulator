"""Dock pages on the lowered chest. The flexible parts follow their model's own line."""
SUB = "dock"
CABLES = "chest_dock_cables"
STAGES = {CABLES: ("Core dock cables", "coil", "cabled")}
PAGES = {
    "neck": [("Neck cable", [1], "Pull the neck cable up through the spine.", [.65, .4, 1], [0, 1, 0])],
    "plug": [("The first plug", [1, 1, 1], "Slip on the collar, press the contact onto the wire and fit the body. Screw the collar up.", [.6, .45, 1], [0, 1, 0])],
    "sockets": [("Backpack sockets", [2, 2, 2, 2, 2, 2, 2], "Pull both backpack cables through. Fit the plugs, slide the sleeves in and snap the rings on. Turn each socket a quarter turn.", [.6, .45, 1], [0, 1, 0])],
    "shoulder": [("Shoulder cables", [10, 2, 2, 2, 2], "Press the magnet clips onto the spine and beam. Pull each shoulder cable out to the arm and fit the plug.", [.6, .45, 1], [0, 1, 0])],
    "frontpost": [("Front sockets", [4, 2, 2, 2, 2], "Press two magnets into each foot. Fit the rubber feet and spring contacts, then screw the front sockets down.", [.6, .45, -1], [0, 1, 0])],
    "frontrun": [("Front cables", [8, 2, 2, 2, 2], "Clip the front cables under the bands. Push the plugs into the front sockets and leave the bare ends by the shoulder cables.", [.6, .45, -1], [0, 1, 0])],
    "branch": [("Branches", [2, 4, 4, 2, 2], "Cap the bare ends. Squeeze the two halves until the teeth bite both cables, then turn the yellow knobs.", [.6, .45, 1], [0, 1, 0])],
    "coil": [("Cockpit coils", [2, 2, 2, 2, 2], "Wind each cockpit cable onto its magnet clip and fit the plugs.", [.6, .45, 1], [0, 1, 0])],
}


def prepare(chest, uid, slot):
    source = chest["sources"][uid]
    if uid == "CH-199-C__001":
        slot.update(render="separate", wind=dict(command="wind", rise=-.027, turns=1.5, at=[0, .005], radius=.014, verb="Screw up"))
    if uid == "CH-199-B__001":
        slot.update(render="separate", wind=dict(command="press", rise=.026, turns=0, at=[0, .01], radius=.011, verb="Press on"))
    if source["family"] == "CH-197":
        slot.update(render="separate", wind=dict(command="slide", axis=[0, 0, 1], rise=.18, turns=0, at=[.12, .15], radius=.07, verb="Slide in"))
    if source["family"] == "CH-198":
        slot.update(render="separate", wind=dict(command="quarter", axis=[0, 0, 1], rise=.003, turns=.25, at=[.02, .035], radius=.045, verb="Turn"))
    if source["family"] == "CH-198-E":
        slot.update(render="separate", wind=dict(command="wind", rise=.022, turns=.75, at=[0, .06], radius=.031, verb="Screw down"))
    if source["family"] == "CH-198-A":
        slot["requires"] += [n for n, other in chest["sources"].items() if other["family"] == "CH-198-B"
                             and other["position"][0]*source["position"][0] > 0 and n not in slot["requires"]]
    if source["family"] == "CH-199-A" and 6 <= int(uid[-3:]) <= 7:
        side = 1 if source["position"][0] > 0 else -1
        slot.update(render="separate", wind=dict(command="slide", axis=[-side, 0, 0], rise=.04, turns=0, at=[0, .018], radius=.014, verb="Plug in"))
    if source["family"] in ("CH-193-B", "CH-193-C"):
        n = int(uid[-3:])
        centre = "CH-193-B__%03d" % (3 if n % 2 else 4)
        if uid == centre:
            slot.update(render="separate", wind=dict(command="squeeze", axis=[0, 0, 1], rise=.034, turns=0, at=[0, .012], radius=.03, verb="Squeeze"))
            slot["requires"].append("CH-193-B__%03d" % (n-2))
        else:
            slot.update(render="separate", jaw=dict(leader=centre, shift=.034 if n > 2 else -.034))
    if source["family"] == "CH-193-D":
        slot.update(render="separate", wind=dict(command="wind", axis=[0, 0, -1], rise=.008, turns=1.25, at=[.015, .033], radius=.019, verb="Tighten"))
    if "line" not in source:
        return
    line = source["line"]
    command = "across" if source["family"] == "CH-193" else "pull"
    if source["family"] == "CH-191":
        command = "coil"
    slot.update(render="separate", collision_shapes=[], target_offset=line[-1],
                wind=dict(command=command, line=line, side=1 if source["position"][0] > 0 else -1, rise=0, turns=1, at=[0, 0], radius=.011, verb="Wind" if command == "coil" else "Pull"))


def controls(page, slots):
    rows = []
    collar = None
    for row in page["objectives"]:
        if len(row.get("slots", [])) > 1 and all("wind" in slots[u] for u in row["slots"]):
            for uid in row["slots"]:
                command = slots[uid]["wind"]["command"]
                rows.extend([dict(op="fit", slots=[uid]), dict(op="operate", machine="thread_wind", command=command,
                             completed_by=dict(machine="thread_wind", state={"wound:chest_base."+uid: True}))])
            continue
        rows.append(row)
        for uid in row.get("slots", []):
            spec = slots[uid].get("wind")
            if uid == "CH-199-C__001":
                collar = uid
                continue
            if uid == "CH-199-A__001":
                uid, spec = collar, slots[collar]["wind"]
            if spec:
                rows.append(dict(op="operate", machine="thread_wind", command=spec.get("command", "pull"),
                                 completed_by=dict(machine="thread_wind", state={"wound:chest_base."+uid: True})))
    # A part can be fitted out of manual order. Guard the actual seat as well.
    for uid in page["slots"]:
        slot = slots[uid]
        if "line" in slot.get("wind", {}):
            # Retain all clips on this run, including those far from the cable's centre.
            for clip in page["slots"]:
                if slots[clip]["accepts"] == "ch-195" and clip not in slot["requires"]:
                    slot["requires"].append(clip)
        for earlier in slot["requires"]:
            spec = slots[earlier].get("wind")
            if not spec or earlier == "CH-199-C__001" and uid in ("CH-199-B__001", "CH-199-A__001"):
                continue
            refusal = spec["verb"] + " the " + slots[earlier]["label"].split(" · ")[-1].lower()
            old = slot["requires_state"]
            gates = old["all"] if "all" in old else [dict(old, refusal=slot["state_refusal"])]
            slot["requires_state"] = {"all": gates + [dict(machine="thread_wind", state={"wound:chest_base."+earlier: True}, refusal=refusal)]}
    page["objectives"] = rows
    page["completed_by"] = {"all": [{"owner": "chest_base", "slot": uid} for uid in page["slots"]] +
                            [row["completed_by"] for row in rows if "completed_by" in row]}
