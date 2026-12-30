"""Cage on the raised lift. The rear of the chest is the only open way in."""
STAGE = "chest_dock_cage"
TITLE = "Core dock cage"
BASE = "chest_base"
CRANES = {"cradle_front": ("CH-152__001", "Front cradle", "chest_cradle_1"),
          "cradle_rear": ("CH-152__002", "Rear cradle", "chest_cradle_2")}
POINTS = {"CH-152": {"left": [-.50, .15, .03], "right": [.50, .15, .03]}}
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
        if name not in design:break
        row = design[name]
        pieces = list(row["slots"])
        if name == "cradles":
            # A load and its own pair of pins before the second flight.
            pieces = [pieces[0], *pieces[2:4], pieces[1], *pieces[4:]]
            lots = [1,2,1,2]
        ordered = list(pieces)
        title = row["title"]
        objectives = []
        if name == "shoes":
            objectives.append(dict(op="operate", machine="chest_lift", command="up", hide_when_met=True,
                                   completed_by={"any":[dict(owner=BASE, slot=uid) for uid in pieces[:4]]}))
        for count in lots:
            lot, pieces = pieces[:count], pieces[count:]
            assert len(lot) == count
            for uid in lot:
                kind = items[uid]
                slot = dict(pose_source=uid, accepts=kind, requires=list(before),
                            requires_state=gate[0], state_refusal=gate[1], fitting_only=True)
                if kind in chest["parts"]:
                    slot["label"] = chest["parts"][kind]["title"]
                # The manual can be set aside. Enforce the previous stroke at the seat too.
                for earlier in before if name != "shoes" else []:
                    wind = slots[earlier].get("wind")
                    if not wind:continue
                    old = slot["requires_state"]
                    gates = old.get("all", [dict(old, refusal=gate[1])])
                    slot["requires_state"] = {"all": gates + [dict(machine="thread_wind",
                        state={"wound:"+BASE+"."+earlier: True}, refusal=wind["verb"]+" the "+slots[earlier]["label"].split(" · ")[-1].lower())]}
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
                        objectives.append(release)
                    task = next(t for t, record in CRANES.items() if record[0]==uid)
                    flight = trip(task, uid)
                    # Each trip must seat its own cradle before its pins can count.
                    flight[-2]["requires_state"] = dict(owner=BASE, slot=uid)
                    release = flight.pop()
                    objectives.extend(flight)
                    built[task+"_pinned"] = [uid,*pieces[:2]]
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
        if name == "cradles":
            objectives.append(release)
        assert not pieces
        chapter.append([BASE,len(manual)])
        manual.append(dict(title=title,goal=goal,slots=ordered,view="components",objectives=objectives,
                           completed_by={"all":[dict(owner=BASE,slot=uid) for uid in row["slots"]] +
                                         [o["completed_by"] for o in objectives if o.get("machine")=="thread_wind"]},
                           diagram_views=[dict(title=title,sources=row["slots"],context=list(shown),offsets={},
                                               direction=[.6,.6,1],up=[0,1,0],context_padding=.08)]))
        if name == "cradles":
            manual[-1]["completed_by"]["all"].extend(dict(machine="service_crane",task=t,phase="released") for t in CRANES)
        shown += row["slots"]
    steps[STAGE] = [TITLE,chapter]
    built["caged"] = shown[len(built["cabled"]):]


RING = "chest_dock_ring"
MIDDLE = [0, 11.95, .99]
WHOLE = dict(root="CH-157__001", frame=MIDDLE, title="Rear ring", over="hang_ring", land="hang",
             rack="", bed="chest_ring_bed", task="", name="rear ring", short="ring")
BENCH = {
    "bosses": ("Drive the four bronze bosses in from the front.", [4]),
    "seal": ("Press the bumpers into the rear face and the four seals into the groove.", [8,4]),
    "ring": ("Raise the floor stands. Set the bottom quarter, both sides and the top on the bearer and screw the laps together.", [1,2,1,8]),
}


def bench(chest, trip, steps):
    import chest_beam
    design = {p["page"]:p for p in chest["order"] if p["sub"]=="dock"}
    pages = [(design[name]["title"], lots, goal, ([.4,.5,1],[0,1,0])) for name in ("ring","bosses","seal") if name in design for goal,lots in [BENCH[name]]]
    pieces = [uid for name in ("ring","bosses","seal") if name in design for uid in design[name]["slots"]]
    # The bottom flat bears on the crossbar, the sides on its laps.
    pieces[:4] = [pieces[3],pieces[0],pieces[1],pieces[2]]
    ring = chest_beam.on_stands(chest,trip,dict(id=RING,root="",title=WHOLE["title"],pages=pages,
                                              pieces=pieces,first=chest_beam.RAISE,aims={}))
    ring["slots"][pieces[3]]["requires"] = pieces[1:3]
    for uid in pieces[4:12]:ring["slots"][uid]["requires"] = pieces[:4]
    for page in ring["manual"]:
        rows = []
        for obj in page["objectives"]:
            if obj["op"] != "fit":
                rows.append(obj)
                continue
            for uid in obj["slots"]:
                slot = ring["slots"][uid]
                part = slot["accepts"]
                if part=="h-10060":
                    hand(slot,"wind","Tighten",[0,1,0],.04,.5,.009)
                elif part=="ch-159":
                    hand(slot,"drive","Drive",[0,0,-1],.065,0,.018)
                elif part in ("ch-160","ch-161"):
                    hand(slot,"press","Press in",[0,0,1],.015,0,.012)
                rows.append(dict(op="fit", slots=[uid]))
                if "wind" in slot:
                    rows.append(dict(op="operate",machine="thread_wind",command=slot["wind"]["command"],
                                     completed_by=dict(machine="thread_wind",state={"wound:"+RING+"."+uid:True})))
        page.update(objectives=rows,completed_by={"all":[dict(owner=RING,slot=u) for u in page["slots"]] +
                    [o["completed_by"] for o in rows if o.get("machine")=="thread_wind"]})
    steps[STAGE][1].extend([RING,n] for n in range(len(pages)))
    return ring, pieces


def flight(place, raised):
    seat = [round(a+b,4) for a,b in zip(MIDDLE,raised)]
    seat[2] += .008  # The nuts draw the remaining gap closed.
    return dict(task=WHOLE["over"],title="Rear ring",load_uid=RING,owner=BASE,slot=RING,
                held=True,secured="hang_ring_pinned",support=WHOLE["bed"],payload="assembly",source="chest_stands",
                position=[place[0],1.43,place[2]],rotation=[0,0,0],seat=seat,seat_rotation=[0,0,0],
                points={"ring_left":[-.50,0,.04],"ring_right":[.50,0,.04]},fork=1.05,drop=0)


def hang(chest, slots, manual, steps, built, gate, trip, pieces):
    task = WHOLE["over"]
    slots[RING] = dict(assembly=RING, milestone="ready", label=WHOLE["title"],
                       pose_source=WHOLE["root"], child_anchor_slot=WHOLE["root"],
                       support_required=True, source_supports=["crane_rigging"],
                       requires=built["caged"][-4:], requires_state=gate[0],
                       state_refusal=gate[1], fitting_only=True)
    built["hang_ring_pinned"] = [RING]
    page = next((p for p in chest["order"] if p["sub"]=="dock" and p["page"]=="hang"),None)
    if not page:return
    uid_list = page["slots"]
    slots[RING]["draw_nuts"] = uid_list[4:]
    flight = trip(task,RING)
    release = flight.pop()
    objectives = flight + [dict(op="fit",slots=uid_list[:4])]
    required = [dict(owner=BASE,slot=RING),release["completed_by"]]
    items = {item["instance_id"]:item["kind"] for item in chest["items"]}
    for i,uid in enumerate(uid_list):
        kind = items[uid]
        slot = dict(accepts=kind, pose_source=uid, requires=[RING] if i<4 else uid_list[:4],
                    requires_state=gate[0], state_refusal=gate[1], fitting_only=True)
        slot.update(render="separate", draw_nuts=uid_list[4:])
        slots[uid] = slot
        required.append(dict(owner=BASE, slot=uid))
        if i>=4:
            slot["label"] = chest["parts"][kind]["title"]
            hand(slot,"wind","Tighten",[0,1,0],.015,1 if i==4 else .75,.021)
            done = dict(machine="thread_wind",state={"wound:"+BASE+"."+uid:True})
            objectives.extend([dict(op="fit",slots=[uid]),dict(op="operate",machine="thread_wind",
                               command="wind",completed_by=done)])
            required.append(done)
            built["hang_ring_pinned"].append(uid)
    objectives.append(release)
    steps[STAGE][1].append([BASE,len(manual)])
    manual.append(dict(title=page["title"],goal="Crane the ring onto the rods. Fit the washers and tighten the nuts before releasing the magnets.",
                       slots=[RING,*uid_list],view="components",objectives=objectives,
                       machine_scope={"service_crane":{"task":task}},completed_by={"all":required},
                       diagram_views=[dict(title=page["title"],sources=pieces+uid_list,context=list(built["caged"]),
                                           offsets={},direction=[.6,.4,1],up=[0,1,0],context_padding=.08)]))
    built["caged"] += [RING,*uid_list]
