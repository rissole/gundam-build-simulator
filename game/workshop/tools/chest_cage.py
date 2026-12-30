"""Cage on the raised lift. The rear of the chest is the only open way in."""
STAGE = "chest_dock_cage"
TITLE = "Core dock cage"
BASE = "chest_base"
CRANES = {"cradle_front": ("CH-152__001", "Front cradle", "chest_cradle_1"),
          "cradle_rear": ("CH-152__002", "Rear cradle", "chest_cradle_2")}
POINTS = {"CH-152": {"left": [-.46, .11, .032], "right": [.46, .11, .032]}}
PAGES = {
    "shoes": ("Raise the chest lift. Set the four shoes on the flange and screw them down.", [4, 4]),
    "cradles": ("Crane each cradle in from behind. Lower the feet between the ears and drive the pins through.", [2, 4]),
    "bows": ("Slide the bows over the cradles from the parts trolley. Tap the joint pins in and tighten the screws.", [2, 4, 4]),
    "rods": ("Set the long tubes between the hoops. Push the rods through from behind and fit the front washers and nuts.", [4, 4, 4, 4]),
    "tubes": ("Slide the four short tubes onto the exposed ends of the rods.", [4]),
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
                if kind == "ch-156":
                    hand(slot, "slide", "Slide on", [0,0,1], .52, 0, .02)
                    slot["wind"]["at"] = [0,.18]
                if kind == "ch-154":
                    hand(slot, "slide", "Push through", [0,0,1], 1.50, 0, .012)
                    slot["wind"]["at"] = [-.65,.74]
                    slot["target_offset"] = [0,0,-.79]
                if kind == "n-24":
                    hand(slot, "wind", "Tighten", [0,1,0], .007, .75, .02)
                if kind == "ch-153":
                    slot.update(support_required=True, source_supports=["parts_trolley"], target_offset=[0,.18,.03])
                if kind == "h-16050":
                    hand(slot, "wind", "Tighten", [0,1,0], .035, .75, .015)
                    slot["target_offset"] = [0,.015,0]
                if kind in ("d-20110","d-16060"):
                    hand(slot, "drive", "Drive", [0,-1,0], .075, 0, .01)
                if kind == "ch-152":
                    slot.update(support_required=True, source_supports=["crane_rigging"])
                    if uid.endswith("002"):
                        slot["requires"].append("CH-152__001")
                    task = next(t for t, record in CRANES.items() if record[0]==uid)
                    objectives.extend(trip(task, uid))
                    continue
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
        if name == "cradles":
            manual[-1]["machine_scope"] = {"service_crane":{"task":"cradle_front"}}
            manual[-1]["completed_by"]["all"].extend(dict(machine="service_crane",task=t,phase="released") for t in CRANES)
        shown += row["slots"]
    steps[STAGE] = [TITLE,chapter]
    built["caged"] = shown[len(built["cabled"]):]
