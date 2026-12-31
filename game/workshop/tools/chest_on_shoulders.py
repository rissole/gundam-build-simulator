"""Land the completed bench work on the lowered chest."""
import chest_beam
from chest_core_frame import stroke

BASE = "chest_base"
DOWN = dict(machine="chest_lift", state=dict(lowered=True))


def build(chest, doc, steps, trip, lowered, stands):
    base = doc["assemblies"][BASE]
    def pieces(ids):
        result = []
        for uid in ids:
            if uid in doc["assemblies"]:
                for spec in doc["assemblies"][uid]["slots"].values():
                    if "assembly" in spec:
                        result.extend(pieces([spec["assembly"]]))
                    else:
                        result.append(spec["pose_source"])
            else:
                result.append(uid)
        return result

    def page(stage, chapter, title, goal, slots, actions, context, view=(.5,.45,1), **extra):
        rows = steps.setdefault(stage, [chapter, []])[1]
        rows.append([BASE, len(base["manual"])])
        diagram = dict(title=title, sources=pieces(slots or context), context=pieces(context) if slots else [],
                       offsets={}, direction=view, up=[0,1,0], context_padding=.06)
        base["manual"].append(dict(title=title, goal=goal, slots=slots, objectives=actions,
                                   view="components", diagram_views=[diagram], **extra))

    page("chest_lower", "Lower the frame", "Send it down again", "Lower the frame into the pit.",
         [], [dict(op="operate", machine="chest_lift", command="down")], ["chest_beam","frame_side_r","frame_side_l"],
         completed_by=dict(any=[DOWN]))

    slots, marks = base["slots"], base["milestones"]
    stock = {i["instance_id"]:i for i in chest["items"]}
    def add(uid, needs):
        item = stock[uid]
        kind = item["kind"]
        doc["items"].append(dict(item, location="bin"))
        doc["sources"][uid] = chest["sources"][uid]
        if kind in chest["parts"]:
            doc["parts"].setdefault(kind, chest["parts"][kind])
        slots[uid] = dict(accepts=kind, pose_source=uid, requires=needs, fitting_only=True,
                          label=doc["parts"].get(kind, {}).get("title","M24 washer"),
                          requires_state=DOWN, state_refusal="Lower the chest lift")

    def land(owner, title, prior, secured, points, **options):
        parent = next(p for p in doc["parents"] if p["id"]==owner)
        center = [-v for v in parent["frame_offset"]]
        root = chest["sources"][base["frame_source"]]["position"]
        slots[owner] = dict(assembly=owner, milestone="ready", pose_source=pieces([owner])[0], label=title, requires=prior,
                            snap_position=[round(a-b,6) for a,b in zip(center,root)],
                            source_supports=["crane_rigging"], support_required=True, fitting_only=True,
                            requires_state=DOWN, state_refusal="Lower the chest lift")
        for key in ("assembly_ids","assemblies"):
            if owner not in doc["crane_rigging"][key]:
                doc["crane_rigging"][key].append(owner)
        before = "left_socket_rim" if owner=="chest_turn" else "pilot_door"
        at = next(i for i,c in enumerate(doc["cranes"]) if c["task"]==before)
        if options.get("tie"):at += 2 if owner=="tie_left" else 1
        doc["cranes"].insert(at, dict(task=owner, title=title, load_uid=owner, owner=BASE, slot=owner,
            secured=secured, support=parent["location"][8:], payload="assembly", position=parent["home"],
            seat=[round(a+b,6) for a,b in zip(center,lowered)], seat_rotation=[0,0,0], points=points, **options))
        flight = trip(owner,owner)
        flight[-2]["requires_state"] = dict(owner=BASE,slot=owner)
        return flight

    lower = base["manual"][-1]
    prior = marks["frame_side_r_bolted"] + marks["frame_side_l_bolted"]
    for index, side in enumerate(["Right","Left"]):
        prefix, sign = ("",1) if not index else ("left_",-1)
        owner, fork = prefix+"chest_turn", prefix+"socket_fork"
        stage, title = prefix+"chest_shoulder", side+" shoulder on"
        rows = {r["page"]:r["slots"] for r in chest["order"] if r["sub"]=="sockets" and r["unit"]==[index+1]}
        pins, washers, bolts = rows["locate"], rows["bolt"][:4], rows["bolt"][4:]
        mark = owner+"_bolted"
        marks[mark] = [owner,*bolts]
        flight = land(owner,title,prior,mark,dict(lid_front=[sign*.1625,.32,-.22],
            lid_rear=[sign*.1625,.32,.22], crown=[sign*.652502,.410519,0]),
            rotation=[0,180,0], source=fork, held=True, straight=.8, entry=sign)
        release = flight.pop()
        page(stage,title,"Into the shoulder","Engage all three eyes. Lift to withdraw the stand screws. Slide the tongue in from the side.",
             [owner],flight,["chest_beam"],completed_by=dict(owner=BASE,slot=owner))
        lower["completed_by"]["any"].append(dict(owner=BASE,slot=owner))

        def fasten(name, goal, ids, before, driven, command, depth):
            page(stage,title,name,goal,ids,[dict(op="fit",slots=ids)],[owner,"chest_beam"],
                 completed_by=dict(all=[dict(owner=BASE,slot=s) for s in ids]))
            for uid in ids:
                add(uid,before)
                if uid in driven:
                    drive = command=="drive"
                    stroke(base["manual"][-1],BASE,base,uid,command,"Drive" if drive else "Tighten",
                           [0,-1 if drive else 1,0],depth,0 if drive else .75,.02,[0,.012])
        fasten("Two locating pins","Drive both 40 mm pins through the beam from behind.",pins,[owner],pins,"drive",.24)
        fasten("Four big bolts","Fit four washers and tighten the M24 bolts from behind. Release the crane.",
               washers+bolts,pins,bolts,"wind",.26)
        for uid in washers:
            slots[uid]["requires_state"] = dict(all=[dict(machine="thread_wind",state={"wound:"+BASE+"."+pin:True},
                                                          refusal="Drive both pins") for pin in pins])
        for uid in bolts:
            slots[uid]["requires"] = washers
        base["manual"][-1]["objectives"].append(release)
        base["manual"][-1]["completed_by"]["all"].append(release["completed_by"])

        # The three parts of the plug are already fitted on the dock page.
        plug = "CH-199-A__%03d" % (4+index)
        key = BASE+"."+plug
        done = dict(machine="thread_wind",state={"wound:"+key:True})
        for part in "ABC":
            slots[plug.replace("-A","-"+part)].update(render="separate",socket_end=key)
        slots[plug]["wind"] = dict(command="slide",verb="Plug in",axis=[0,1,0],turns=0,
                                  rise=.255,radius=.014,at=[-.01,.01],connector=sign,after=bolts)
        page(stage,title,"Shoulder power","Push the dock plug up under the tongue.",[],
             [dict(op="operate",machine="thread_wind",command="slide",completed_by=done)],
             [owner,plug],(sign,-.8,.4),completed_by=done)
        prior = bolts

    # The two beds keep their footprints. Face the plates in flight order
    # and spread them from 3.07 to 3.40 m before picking up the pair.
    right, left = "back_right","back_left"
    beds = {p["id"]:p for p in doc["parents"]}
    beds[right]["home"], beds[left]["home"] = beds[left]["home"], beds[right]["home"]
    pair = doc["assemblies"][right]
    pair["slots"][left] = dict(assembly=left,milestone="ready",label="Left back plate",
        snap_position=[-3.4,0,0],pose_source=pieces([left])[0],requires=pair["milestones"]["ready"][:],
        support_required=True,source_supports=["back_left_stand"])
    pair["milestones"]["ready"].append(left)
    pair["armour"]["trials"]["pair_backs"] = dict(target="CH-938__001", requires=["CH-938__001"],verb="Spread")
    steps["chest_backs"] = ["Back plates on",[[right,len(pair["manual"])]]]
    pair["manual"].append(dict(title="Spread the plates",goal="Pull the hook arm to spread both plates.",
        slots=[left],view="components",objectives=[dict(op="seat",slot=left,via=dict(machine="armour_drive",command="pair_backs"))],
        diagram_views=[dict(title="Spread the plates",sources=pieces([left]),context=pieces([right])[:-len(pieces([left]))],
                            offsets={},direction=[.4,.3,1],up=[0,1,0])]))
    marks["backs_hooked"] = [right]
    flight = land(right,"Back plates",marks["chest_turn_bolted"]+marks["left_chest_turn_bolted"],
                  "backs_hooked",dict(right=[-.475,1.1,-.19],left=[-2.925,1.1,-.19]),
                  source="armour_drive",rotation=[90,0,0],roll_up=True,straight=.65)
    route = next(c for c in doc["cranes"] if c["task"]==right)
    route["position"] = [-7.115,.91,17.41]
    page("chest_backs","Back plates on","Hook on the pair","Lower both hooks straight into the shoulder beam.",
         [right],flight,["chest_beam"],completed_by=flight[-1]["completed_by"])

    rows = {r["page"]:r["slots"] for r in chest["order"] if r["sub"]=="skeleton"}
    stage, chapter = "chest_ties","Front ties"
    steps[stage] = [chapter,[]]
    prior = ["chest_rail",right]
    for i,side in enumerate(["Right","Left"]):
        sign = 1-2*i
        owner = "tie_"+side.lower()
        title = side+" front tie"
        bed = owner+"_bed"
        ids = rows["tiebuild"][i::2]
        bolts = rows["ties"][i::2]
        pivot = chest["sources"][ids[2]]["position"]
        angle = [0,0,-90-sign*11.805]
        home = [stands[0],chest_beam.PADS+.06,stands[2]]
        doc["parents"].append(dict(id=owner, definition=owner, label=title, location="support:"+bed,
             frame_offset=[-v for v in pivot], home=home, home_rotation_degrees=angle, rotation_degrees=angle))
        doc["supports"][bed] = dict(assemblies=[owner],assembly_ids=[owner])
        doc["stands"][owner] = dict(bed=bed,rack="",task="",over=owner,name=title,short="tie")
        recipe = dict(id=owner,title=title,root="",pieces=ids,first=chest_beam.RAISE,
            pages=[(title,[1]*5,"Raise the stands. Fit the lower bar, nut and turnbuckle. Add the left-hand nut and upper bar.",
                    ([.5,.35,-1],[0,1,0]))])
        unit = doc["assemblies"][owner] = chest_beam.on_stands(chest,trip,recipe)
        for uid in ids:
            add(uid,[])
            del slots[uid]
            if stock[uid]["kind"] in ("ch-281","ch-282"):
                unit["slots"][uid].update(support_required=True,source_supports=["parts_trolley"])
                if stock[uid]["kind"] not in doc["supports"]["parts_trolley"]["parts"]:
                    doc["supports"]["parts_trolley"]["parts"].append(stock[uid]["kind"])
        steps[stage][1].append([owner,0])
        mark = owner+"_bolted"
        marks[mark] = [owner,*bolts]
        flight = land(owner,title,prior,mark,dict(lower=[sign*.16,-.77,-.035],upper=[-sign*.16,.77,-.035]),
                      source="chest_stands",rotation=angle,held=True,tie=True,straight=.6)
        release = flight.pop()
        page(stage,chapter,side+" tie on","Crane the tie into both notches. Tighten a bolt at each end before releasing the crane.",
             [owner,*bolts],flight+[dict(op="fit",slots=bolts),release],["chest_rail"],(.4,.3,-1),
             completed_by=dict(all=[dict(owner=BASE,slot=s) for s in [owner,*bolts]]+[release["completed_by"]]))
        for uid in bolts:
            add(uid,[owner])
            stroke(base["manual"][-1],BASE,base,uid,"wind","Tighten",[0,1,0],.085,.75,.018,[0,.012])
        prior = bolts

    actions = []
    waiting = [BASE+"."+uid for uid in rows["ties"]]
    for i,owner in enumerate(("tie_right","tie_left")):
        ids = rows["tiebuild"][i::2]
        axis = [-.204595,.978847,0]
        barrel = owner+"."+ids[2]
        for uid,spin,direction in ((ids[2],1.5,axis),(ids[1],.5,[0,1,0]),(ids[3],-.5,axis)):
            key = owner+"."+uid
            motion = dict(command="wind",verb="Wind" if key==barrel else "Tighten",axis=direction,
                          rise=0, turns=abs(spin), radius=.035 if key==barrel else .03,at=[-.01,.01],
                          after_wound=waiting if key==barrel else [barrel])
            if spin<0:motion["axis"] = [-v for v in direction]
            doc["assemblies"][owner]["slots"][uid].update(render="separate",wind=motion)
            actions.append(dict(op="operate",machine="thread_wind",command="wind",
                                completed_by=dict(machine="thread_wind",state={"wound:"+key:True})))
    page(stage,chapter,"Wind the ties","Wind each turnbuckle tight and lock both nuts.",[],
         actions,["tie_right","tie_left"],(.45,.3,-1),completed_by=dict(all=[a["completed_by"] for a in actions]))
