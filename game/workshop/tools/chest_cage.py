"""Cage on the raised lift. The rear of the chest is the only open way in."""
STAGE = "chest_dock_cage"
TITLE = "Core dock cage"
BASE = "chest_base"
PAGES = {
    "shoes": ("Raise the chest lift. Set the four shoes on the flange and screw them down.", [4, 4]),
}


def hand(slot, command, verb, axis, travel, turns, radius):
    slot.update(render="separate", wind=dict(command=command, verb=verb, axis=axis, rise=travel,
                                            turns=turns, radius=radius, at=[0, .01]))


def build(chest, slots, manual, steps, built, gate, trip):
    design = {p["page"]: p for p in chest["order"] if p["sub"]=="dock"}
    items = {item["instance_id"]:item["kind"] for item in chest["items"]}
    before = list(built["cabled"])
    chapter = []
    shown = list(before)
    for name, (goal, lots) in PAGES.items():
        row = design[name]
        pieces = list(row["slots"])
        title = row["title"]
        objectives = []
        if name == "shoes":
            objectives.append(dict(op="operate", machine="chest_lift", command="up", hide_when_met=True,
                                   completed_by={"any":[dict(owner=BASE, slot=uid) for uid in pieces[:4]]}))
        for count in lots:
            lot, pieces = pieces[:count], pieces[count:]
            assert len(lot) == count
            for uid in lot:
                source = chest["sources"][uid]
                kind = items[uid]
                slot = dict(pose_source=uid, accepts=kind, requires=list(before),
                            requires_state=gate[0], state_refusal=gate[1], fitting_only=True)
                if kind in chest["parts"]:
                    slot["label"] = chest["parts"][kind]["title"]
                slots[uid] = slot
                if name == "shoes" and kind == "h-20060":
                    hand(slot, "wind", "Tighten", [0,1,0], .032, .75, .016)
                    slot["target_offset"] = [0,.04,0]
                if "wind" in slot:
                    objectives.append(dict(op="fit", slots=[uid]))
                    objectives.append(dict(op="operate", machine="thread_wind", command=slot["wind"]["command"],
                                           completed_by=dict(machine="thread_wind", state={"wound:"+BASE+"."+uid: True})))
                elif objectives and objectives[-1]["op"]=="fit" and uid!=lot[0]:
                    objectives[-1]["slots"].append(uid)
                else:
                    objectives.append(dict(op="fit", slots=[uid]))
            before = lot
        assert not pieces
        chapter.append([BASE,len(manual)])
        manual.append(dict(title=title,goal=goal,slots=row["slots"],view="components",objectives=objectives,
                           completed_by={"all":[dict(owner=BASE,slot=uid) for uid in row["slots"]] +
                                         [o["completed_by"] for o in objectives if o.get("machine")=="thread_wind"]},
                           diagram_views=[dict(title=title,sources=row["slots"],context=list(shown),offsets={},
                                               direction=[.6,.6,1],up=[0,1,0],context_padding=.08)]))
        shown += row["slots"]
    steps[STAGE] = [TITLE,chapter]
    built["caged"] = shown[len(built["cabled"]):]
