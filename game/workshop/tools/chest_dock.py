"""Dock pages on the lowered chest. The flexible parts follow their model's own line."""
SUB = "dock"
CABLES = "chest_dock_cables"
STAGES = {CABLES: ("Core dock cables", "neck", "cabled")}
PAGES = {
    "neck": [("Neck cable", [1], "Pull the neck cable up through the spine.", [.65, .4, 1], [0, 1, 0])],
}


def prepare(chest, uid, slot):
    source = chest["sources"][uid]
    if "line" not in source:
        return
    line = source["line"]
    slot.update(render="separate", collision_shapes=[], target_offset=line[-1],
                wind=dict(command="pull", line=line, rise=0, turns=1, at=[0, 0], radius=.011, verb="Pull"))


def controls(page, slots):
    rows = []
    for row in page["objectives"]:
        rows.append(row)
        for uid in row.get("slots", []):
            spec = slots[uid].get("wind")
            if spec:
                rows.append(dict(op="operate", machine="thread_wind", command=spec.get("command", "pull"),
                                 completed_by=dict(machine="thread_wind", state={"wound:chest_base."+uid: True})))
    page["objectives"] = rows
    page["completed_by"] = {"all": [{"owner": "chest_base", "slot": uid} for uid in page["slots"]] +
                            [row["completed_by"] for row in rows if "completed_by" in row]}
