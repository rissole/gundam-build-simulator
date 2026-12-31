"""The two handed grooves are built separately on the long stands."""
import chest_power
import chest_core_frame
from chest_cage import BASE, hand
from chest_mounts import fit, bare

STAGE = "chest_dock_rails"
TITLE = "Core dock rails"
NARROW, WIDE, NOSE = "dock_narrow", "dock_wide", "dock_nose"


def build(chest, slots, manual, steps, built, gate, builds, trip):
    rows = {p["page"]: p["slots"] for p in chest["order"] if p["sub"] == "dock"}
    kinds = {i["instance_id"]:i["kind"] for i in chest["items"]}
    definitions = {BASE:dict(slots=slots, manual=manual)}
    chapter, used = [], []
    context = {BASE:[u for p in ("shoes","cradles","bows","rods","tubes","ring","bosses","seal","hang") for u in rows[p]]}
    def bench(owner, label, root, station, rotation):
        definitions[owner] = dict(title=label, carry_class="two_hand", interaction="components",
            root_slot=root, frame_source=root, work_locations=["station"], only_station=station,
            bench_span=station.endswith("_span"), render_groups=True,
            station_hold=dict(rotation_degrees=rotation, position=[0,0,0], turns=not station.endswith("_span")), handling=dict(distance=1.1),
            slots={}, manual=[], milestones={"ready":[]})
        builds.append(dict(id=owner,definition=owner,label=label,base=root,home=[0]*3,
                           home_rotation_degrees=[0]*3,home_shelf=True,home_forward=0))
        context[owner]=[]
        return builds[-1]

    def page(owner,title,goal,groups,requires=(),direction=(.6,.6,1)):
        dest=definitions[owner]
        targets=dest["slots"]
        objectives, pieces, sources, done = [],[],[],[]
        for group in groups:
            for uid in group:
                if uid in definitions:
                    child=definitions[uid]
                    spec=dict(assembly=uid, milestone="ready",label=child["title"],
                              pose_source=child["root_slot"],requires=list(requires))
                    objectives.append(dict(op="seat",slot=uid))
                    sources.extend(child["slots"])
                else:
                    kind=kinds[uid]
                    sources.append(uid)
                    spec=dict(accepts=kind,pose_source=uid,requires=list(requires),label=chest["parts"].get(kind,{}).get("title",kind))
                    if owner != BASE:used.append(uid)
                    targets[uid]=spec
                    if uid==dest.get("root_slot"):continue
                    fit(objectives,uid,kind)
                targets[uid]=spec
                if owner==BASE:
                    spec.update(requires_state=gate[0],state_refusal=gate[1],fitting_only=True)
                pieces.append(uid)
                done.append(dict(owner=owner,slot=uid))
            requires=group
        diagram=dict(title=title,sources=sources,context=list(context[owner]),offsets={},
                     direction=list(direction),up=[0,1,0],context_padding=.06)
        chapter.append([owner,len(dest["manual"])])
        dest["manual"].append(dict(title=title,goal=goal,slots=pieces,view="components",
            objectives=bare(objectives),completed_by={"all":done},diagram_views=[diagram]))
        context[owner].extend(sources)
        if owner!=BASE:dest["milestones"]["ready"].extend(pieces)
        return dest["manual"][-1]

    page(BASE,"Rail chairs","Drop three chairs into the peg holes on each side.",[rows["chairs"]],built["caged"][-4:])
    for owner,side,name,station in [(NARROW,0,"Narrow","bench_1_span"),(WIDE,1,"Wide","bench_2_span")]:
        rail,*lips=rows["rails"][side*3:side*3+3]
        bench(owner,name+" rail",rail,station,[0,90,0])
        page(owner,name+" rail",f"Clamp the {name.lower()} rail on Workbench {station[6]}. Fit both lips.",
             [[rail],lips],direction=(.6,.6,.3))
    for owner,side in [(NARROW,0),(WIDE,1)]:
        dest=definitions[owner]
        step=dest["manual"][0]
        lips=step["slots"][:2]
        screws=rows["lips"][10*side:10*side+10]
        step["goal"]+=" Turn the rail and fit the screws from behind."
        for uid in screws:
            dest["slots"][uid]=dict(accepts=kinds[uid],pose_source=uid,requires=lips)
            used.append(uid)
            step["completed_by"]["all"].append(dict(owner=owner,slot=uid))
        step["slots"].extend(screws)
        step["diagram_views"][0]["sources"].extend(screws)
        step["objectives"].append(dict(op="fit",slots=screws))
        dest["milestones"]["ready"].extend(screws)
        if side:
            for i in range(0,10,2):
                a,b=screws[i:i+2]
                dest["slots"][a]["pocket_group"]=[b]
                dest["slots"][b]["pocket_group"]=[a]
    rails=page(BASE,"Rails in","Slide both rails in from behind. Start the screws by hand and leave them loose.",
               [[NARROW,WIDE],rows["railin"]],rows["chairs"])
    for uid in (NARROW,WIDE):
        hand(slots[uid],"slide","Slide in",[0,0,1],1.57,0,.035)
        slots[uid]["wind"]["at"]=[-.8,.79]
        slots[uid]["target_offset"]=[0,0,-.78]
        done=dict(machine="thread_wind",state={"wound:"+BASE+"."+uid:True})
        rails["objectives"].insert(1 if uid==NARROW else 3,dict(op="operate",machine="thread_wind",command="slide",completed_by=done))
        rails["completed_by"]["all"].append(done)
    for uid in rows["railin"]:
        slots[uid].update(render="separate",target_offset=[0,.005,0], requires_state={"all":[
            dict(gate[0],refusal=gate[1]),*[dict(machine="thread_wind",state={"wound:"+BASE+"."+rail:True},
                refusal="Slide the rail in") for rail in (NARROW,WIDE)]]})
    block,*contacts=rows["contact"]
    bench(NOSE,"Nose socket",block,"prep4",[0,0,0])
    page(NOSE,"Contacts","Clamp the block on stand D. Press the contacts onto the springs and fit both bars and rings.",
         [[block],contacts[:4],contacts[4:8],contacts[8:10],contacts[10:]])
    for uid in contacts[:8]:definitions[NOSE]["slots"][uid]["render"]="separate"
    spring,sleeve,eye,*rest=rows["cam"]
    shutter=page(NOSE,"Shutter","Fit the spring, sleeve and shutter. Drive the pins and close the hub. Turn the socket back and push the shutter.",
                 [[spring],[sleeve],[eye],rest[:3],[rest[3]],[rest[4]],rest[5:]],rows["contact"])
    for uid in [spring,eye,*rest[:3],*rows["contact"][-4:]]:definitions[NOSE]["slots"][uid]["render"]="separate"
    definitions[NOSE]["hand_moves"]=dict(test_shutter=dict(sid=eye,action="press",label="Push the shutter"))
    pushed=dict(machine="seat_work",owner=NOSE,turned="test_shutter")
    shutter["objectives"].append(dict(op="operate",machine="seat_work",command="test_shutter",completed_by=pushed))
    shutter["completed_by"]["all"].append(pushed)
    arms=page(BASE,"Nose arms","Bolt the four nose arms to the front frame.",[rows["arms"][:4],rows["arms"][4:]],rows["railin"],(.5,.4,-1))
    # The two heads are only 29 mm apart. Seat one before aiming at its neighbour.
    screws=arms["objectives"].pop()["slots"]
    assert screws==rows["arms"][4:]
    for uid in screws:
        arms["objectives"].append(dict(op="fit",slots=[uid]))
        spec=slots[uid]
        hand(spec,"wind","Tighten",[0,1,0],.032,.5 if uid==rows["arms"][4] else .375,.01)
        spec["target_offset"]=[0,.009,0]
        done=dict(machine="thread_wind",state={"wound:"+BASE+"."+uid:True})
        arms["objectives"].append(dict(op="operate",machine="thread_wind",command="wind",completed_by=done))
        arms["completed_by"]["all"].append(done)
    page(BASE,"Nose socket","Set the socket between the arms. Start all four screws by hand.",
         [[NOSE],rows["hub"]],rows["arms"],(.3,.4,-1))
    for uid in rows["hub"]:slots[uid]["render"]="separate"
    slots[NOSE]["requires_state"]={"all":[dict(gate[0],refusal=gate[1]),*[
        dict(machine="thread_wind",state={"wound:"+BASE+"."+uid:True},refusal="Tighten the arm screws")
        for uid in rows["arms"][4:]]]}
    def test(title,goal,commands):
        actions=[]
        for command in commands:
            done=dict(machine="dock_gauge",state={command:True})
            actions.append(dict(op="operate",machine="dock_gauge",command=command,completed_by=done))
        chapter.append([BASE,len(manual)])
        manual.append(dict(title=title,goal=goal,view="components",slots=[],objectives=actions,
            completed_by={"all":[a["completed_by"] for a in actions]},
            diagram_views=[dict(title=title,sources=rows["rails"]+rows["cam"],context=rows["ring"]+rows["chairs"],
                offsets={},direction=[.4,.6,1],up=[0,1,0],context_padding=.08)]))
    test("The round gauge","Push the gauge from behind. Ease the gauge back where the keys drag and push through.",["push"])
    # Tighten the four bolts on the nose, then a pair per rail at each cross frame.
    frames=[sorted(rows["hub"])]
    for z in (-.48,.52,.99):
        frames.append([u for u in rows["railin"] if abs(chest["sources"][u]["position"][2]-z)<.04])
    assert all(len(frame)==4 for frame in frames)
    commands=[]
    for n,frame in enumerate(frames):
        for uid in frame:
            slots[uid]["gauge_order"]=len(commands)
            commands.append("tighten_"+str(len(commands)))
        commands.append("back_"+str(n))
    test("Tighten by the gauge","Tighten the socket first. Draw the gauge back past each frame and tighten the rail screws.",commands)
    wear=page(BASE,"Wear strips","Slide each bronze strip in and press down into the groove. Screw down the stops.",
              [[uid for uid in rows["strips"] if uid.startswith(prefix)] for prefix in ("CH-167","CH-168","CH-169","H-")],rows["railin"])
    for uid in rows["strips"]:
        if not uid.startswith(("CH-167","CH-168")):continue
        spec=slots[uid]
        hand(spec,"slide","Slide in",[0,0,1],1.65,0,.02)
        spec["wind"]["at"]=[-.80,.80]
        spec["wind"]["press_offset"]=[.005 if uid.startswith("CH-167") else -.005,.005,0]
        spec["target_offset"]=[0,0,-.78]
        done=dict(machine="thread_wind",state={"wound:"+BASE+"."+uid:True})
        wear["objectives"].insert(1 if uid.startswith("CH-167") else 3,dict(op="operate",machine="thread_wind",command="slide",completed_by=done))
        wear["completed_by"]["all"].append(done)
        spec["requires_state"]=dict(all=[dict(gate[0],refusal=gate[1]),dict(machine="dock_gauge",state={"back_3":True},refusal="Finish gauging")])
    strips=[u for u in rows["strips"] if u.startswith(("CH-167","CH-168"))]
    for uid in rows["strips"]:
        if uid.startswith("CH-169"):
            slots[uid]["requires_state"]={"all":[dict(gate[0],refusal=gate[1]),*[
                dict(machine="thread_wind",state={"wound:"+BASE+"."+strip:True},refusal="Slide the strips in")
                for strip in strips]]}
    steps[STAGE]=[TITLE,chapter]
    built["railed"]=[s for o,n in chapter if o==BASE for s in manual[n]["slots"]]
    chapter = []
    chest_power.build(rows, slots, gate, page, test)
    diagram=manual[-1]["diagram_views"][0]
    diagram.update(sources=rows["breakers"]+rows["lid"],context=rows["box"]+rows["bars"],direction=[.3,.4,-1])
    steps[chest_power.STAGE]=[chest_power.TITLE,chapter]
    built["powered"]=[s for o,n in chapter for s in manual[n]["slots"]]
    chapter = []
    chest_core_frame.build(chest, bench, page, definitions)
    for owner in chest_core_frame.SIDES:
        root = definitions[owner]["root_slot"]
        used.append(root)
        for step in definitions[owner]["manual"]:
            step["diagram_views"][0]["context"].insert(0,root)
    steps[chest_core_frame.STAGE]=[chest_core_frame.TITLE,chapter]
    chapter = []
    chest_core_frame.bench_work(chest, bench, page, definitions)
    steps[chest_core_frame.BENCH_STAGE]=[chest_core_frame.BENCH_TITLE,chapter]
    chapter = []
    chest_core_frame.mounting(chest, bench, page, definitions, built, trip)
    steps[chest_core_frame.MOUNT_STAGE]=[chest_core_frame.MOUNT_TITLE,chapter]
    import chest_on_waist
    chapter = []
    chest_on_waist.covers(chest, bench, page, definitions, built)
    steps["chest_corners"] = ["Core frame corners",chapter]
    del definitions[BASE]
    return definitions, used
