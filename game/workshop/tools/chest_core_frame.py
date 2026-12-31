"""Paired builds on the two free pads after the dock ring flies."""
import math
from chest_panel import panel_boxes

RAKE = math.degrees(math.atan(.2/1.21))
STAGE = "chest_frame_sides"
TITLE = "Core frame sides"
SIDES = ("frame_side_r", "frame_side_l")


def build(chest, bench, page, definitions):
    rows = {p["page"]: p["slots"] for p in chest["order"] if p["sub"] == "coreframe"}
    panel_boxes(chest, rows["p1"] + rows["p2"],
                {"CH-335-R", "CH-335-L", "CH-337-A", "CH-337-R", "CH-337-L"}, RAKE)
    for index, owner in enumerate(SIDES):
        side = ("Right", "Left")[index]
        root = rows["p1"][index]
        bench(owner, side+" side plate", root, owner+"_pad", [0, 180-RAKE, 90])
        spec = definitions[owner]
        spec["station_hold"]["turns"] = False
        spec.update(crane_when_ready=True, own_bench="the floor stands")
        spec["handling"]["distance"] = 1.3
        spec["slots"][root] = dict(accepts=root.split("__")[0].lower(), pose_source=root, requires=[])
        spec["milestones"]["ready"].append(root)
        previous = [root]

        def add(title, goal, groups):
            nonlocal previous
            step = page(owner, side+" "+title, goal, groups, previous, (.35, .4, -1))
            previous = step["slots"]
            return step

        strips = rows["p1"][2+index::2]
        step = add("side skin", "Lay the "+side.lower()+" skin face down on the floor stand. Press on the four rubber strips.", [strips])
        if not index:
            step["goal"] = "Raise the floor stands. "+step["goal"]
            step["objectives"].insert(0, dict(op="operate", machine="chest_stands", command="up", hide_when_met=True, completed_by=dict(any=[dict(owner=owner, slot=step["slots"][0])])))

        ladder = rows["p2"][index::2]
        add("ribs and posts", "Lay the four ribs on the rubber strips. Fit the inner and outer posts.",
            [ladder[:4], ladder[4:]])
        screws = rows["p3"][index::2]
        add("side plate screws", "Screw the posts and ribs to the skin from inside.", [screws[:6], screws[6:]])

        hanger, a, b, foot, c, d, rubber = rows["p4"][index::2]
        add("hanger and foot", "Bolt the hanger to the upper rib and the foot to the lower rib. Fit the foot pad.",
            [[hanger], [a, b], [foot], [c, d], [rubber]])

        stalk, cap, centre, a, b = rows["p5"][index::2]
        add("corner buffer", "Fit the stalk and rubber cap. Roll the plate over and fit the three dark screws.",
            [[stalk], [cap], [centre], [a, b]])

        # The head is at local +Y, including the three screws after the roll.
        # Aiming at the shank puts the target behind the plate at a grazing view.
        for uid, slot in spec["slots"].items():
            if uid.startswith("L-"):
                slot["target_offset"] = [0, .006, 0]

BENCH_STAGE = "chest_frame_bench"
BENCH_TITLE = "Core frame benches"
CLAMPS = ("frame_lower_r", "frame_lower_l", "frame_upper_r", "frame_upper_l")
# The bent ends shift the centres of the model bounds off the 16 mm shafts.
# Both the bench grip and the turn on the leg follow the shaft in part space.
HOOK_PIVOTS = ((-.0185, 0, 0), (.021, 0, 0))
HALVES = ("frame_half_r", "frame_half_l")
SILL = "frame_sill"


def stroke(step, owner, spec, uid, command, verb, axis, travel, turns, radius, grip):
    from chest_cage import hand
    slot = spec["slots"][uid]
    hand(slot, command, verb, axis, travel, turns, radius)
    slot["wind"]["at"] = grip
    done = dict(machine="thread_wind", state={"wound:"+owner+"."+uid:True})
    step["completed_by"]["all"].append(done)
    movement = dict(op="operate",machine="thread_wind",command=command,completed_by=done)
    for i, action in enumerate(step["objectives"]):
        if action["op"] == "seat" and action["slot"] == uid:
            step["objectives"].insert(i+1, movement)
            break
        if action["op"]=="fit" and uid in action["slots"]:
            before, after = action["slots"][:action["slots"].index(uid)+1], action["slots"][action["slots"].index(uid)+1:]
            step["objectives"][i:i+1] = [dict(op="fit",slots=before), movement]
            if after:
                step["objectives"].insert(i+2,dict(op="fit",slots=after))
            break
    else:
        raise ValueError(f"{owner}.{uid} has no placement before {command}")


def bench_work(chest, bench, page, definitions):
    rows = {p["page"]: p["slots"] for p in chest["order"] if p["sub"] == "coreframe"}
    for i, owner in enumerate(CLAMPS):
        label = ("Lower right", "Lower left", "Upper right", "Upper left")[i]
        root, long, short = rows["c1"][i::4]
        build = bench(owner, label+" clamp", root, ("prep","prep2","prep3","prep4")[i], [90,0,0])
        if i:
            build["behind"] = CLAMPS[i-1]
        spec = definitions[owner]
        step = page(owner, label+" hooks", "Set the bar on stand "+"ABCD"[i]+". Slide the long hook through the inner hole and the short hook through the outer hole.",
                    [[root],[long,short]], direction=(.4,.5,-1))
        spec["milestones"]["ready"].append(root)
        for uid, pivot in zip((long, short), HOOK_PIVOTS):
            stroke(step, owner, spec, uid, "slide", "Slide in", [0,0,-1], .09, 0, .008, [-.08,.08])
            spec["slots"][uid].update(target_offset=pivot)
            spec["slots"][uid]["wind"]["pivot"] = pivot
        inner, nut, outer, other = rows["c2"][i::4]
        nuts = page(owner, label+" nuts", "Slip a washer over each rod. Start both nuts and leave them loose.",
                    [[inner,outer],[nut,other]], [long,short], (.35,.3,1))
        for washer in (inner,outer):
            spec["slots"][washer]["state_refusal"] = "Slide the hooks in"
            spec["slots"][washer]["requires_state"] = {"all":[
                dict(machine="thread_wind",state={"wound:"+owner+"."+uid:True})
                for uid in (long,short)]}
        for uid in (nut,other):
            stroke(nuts, owner, spec, uid, "wind", "Start", [0,-1,0], .006, .375, .014, [0,.01])

    for i, owner in enumerate(HALVES):
        side = ("Right","Left")[i]
        root = rows["h1"][i]
        # 1.2 by 1.3 m. Only a whole workbench has room to roll one.
        bench(owner, side+" frame half", root, ("bench_3_span","bench_4_span")[i], [0,0,0])
        spec = definitions[owner]
        spec["station_hold"]["turns"] = False
        spec["handling"]["distance"] = 1.35
        strips = rows["h1"][2+i::2]
        page(owner, side+" frame edges", "Lay the "+side.lower()+" half across Workbench "+"34"[i]+". Fit the three edge strips inside the opening.",
             [[root],strips], direction=(.3,.4,-1))
        spec["milestones"]["ready"].append(root)
        screws = rows["h2"][i::2]
        page(owner, side+" edge screws", "Fasten the three strips from the inside.", [screws], strips, (.3,.4,-1))
        rim, ring = rows["h3"][i::2]
        window = page(owner, side+" upper window", "Fit the rim from outside. Roll the frame and screw the ring nut onto the rim.",
                      [[rim],[ring]], screws, (.3,.4,-1))
        stroke(window,owner,spec,ring,"wind","Tighten",[0,0,-1],.014,.75,.1,[0,.008])
        rib, a, b, plate, c, d, peg = rows["h4"][i::2]
        page(owner, side+" rib and turn plate", "Bolt the rib beside the opening. Screw on the turn plate and fit the kerb peg.",
             [[rib],[a,b],[plate],[c,d],[peg]], [ring], (.3,.4,1))
        spec["slots"][rib]["requires_state"] = dict(machine="thread_wind",state={"wound:"+owner+"."+ring:True})
        spec["slots"][rib]["state_refusal"] = "Tighten the ring nut"


def sill(chest, bench, page, definitions):
    # Workbench 4 is free once the left half hangs on the frame.
    rows = {p["page"]: p["slots"] for p in chest["order"] if p["sub"] == "coreframe"}
    root, a, b, rubber, skin, *screws = rows["s1"]
    bench(SILL, "Sill", root, "bench_4_span", [0,0,0])
    page(SILL, "Sill", "Lay the bar across Workbench 4. Fit the pegs, rubber and skin. Roll the sill and screw the skin on from inside.",
         [[root],[a,b],[rubber],[skin],screws], direction=(.3,.4,-1))
    definitions[SILL]["milestones"]["ready"].append(root)


MOUNT_STAGE = "chest_frame_on"
MOUNT_TITLE = "Core frame on"


def mounting(chest, bench, page, definitions, built, trip):
    from chest_cage import BASE
    rows = {p["page"]: p["slots"] for p in chest["order"] if p["sub"]=="coreframe"}
    base = definitions[BASE]
    slots = base["slots"]
    # A skipped manual must still wait for the previous operation.
    def wait(uid, keys, reason):
        slot = slots[uid]
        gate = slot["requires_state"]
        gates = gate.get("all", [dict(gate, refusal=slot["state_refusal"])])
        slot["requires_state"] = {"all":gates+[
            dict(machine="thread_wind",state={"wound:"+key:True},refusal=reason) for key in keys]}

    previous = built["powered"][-1:]
    waiting = []
    labels = ("Lower right","Lower left","Upper right","Upper left")
    for i, owner in enumerate(CLAMPS):
        clamp = definitions[owner]
        step = page(BASE, labels[i]+" clamp", "Slide the clamp past the leg with the hooks up. Turn both hooks a quarter turn and tighten both nuts.",
                    [[owner]], previous, (.45,.3,1))
        hooks = rows["c1"][4+i::4]
        nuts = rows["c2"][4+i::8]
        wait(owner, [owner+"."+uid for uid in nuts], "Start both nuts")
        wait(owner, waiting, "Tighten both nuts")
        waiting = []
        for j, uid in enumerate(hooks+nuts):
            key = owner+"."+uid+"@leg"
            if j<2:
                sign = (1 if i%2==0 else -1)*(1 if j==0 else -1)
                pivot = HOOK_PIVOTS[j]
                op = dict(command="quarter",verb="Turn",axis=[0,0,sign],turns=.25,rise=0,
                          at=[sign*(.25 if j==0 else .156),sign*(.265 if j==0 else .17)],radius=.008,pivot=pivot)
            else:
                op = dict(command="wind",verb="Tighten",axis=[0,-1,0],turns=.5,rise=.003,
                          at=[0,.008],radius=.014,pivot=[0,0,0])
            op["after"] = waiting[:]
            clamp["slots"][uid]["mounted_wind"] = op
            done = dict(machine="thread_wind",state={"wound:"+key:True})
            step["objectives"].append(dict(op="operate",machine="thread_wind",command=op["command"],completed_by=done))
            step["completed_by"]["all"].append(done)
            waiting.append(key)
        previous = [owner]

    for i, owner in enumerate(HALVES):
        side = ("Right","Left")[i]
        screws = rows["l2"][i::2]
        step = page(BASE, side+" frame on", "Hang the "+side.lower()+" half on the upper clamp. Tighten two screws at each bar.",
                    [[owner],screws], previous, (.4,.3,1))
        wait(owner, waiting, "Tighten both nuts" if not i else "Tighten the frame screws")
        waiting = [BASE+"."+uid for uid in screws]
        for uid in screws:
            stroke(step,BASE,base,uid,"wind","Tighten",[0,1,0],.022,.5,.009,[0,.01])
        previous = screws

    kerb, a, b = rows["l3"]
    step = page(BASE,"Kerb strip","Slide the strip down behind the peg heads. Tighten both screws.",
                [[kerb],[a,b]], rows["l2"],(.4,.3,1))
    wait(kerb, waiting, "Tighten the frame screws")
    stroke(step,BASE,base,kerb,"slide","Slide down",[0,1,0],.04,0,.02,[0,.05])
    for uid in (a,b):
        wait(uid, [BASE+"."+kerb], "Slide the strip down")
        stroke(step,BASE,base,uid,"wind","Tighten",[0,1,0],.01,.375,.007,[0,.01])

    sill(chest, bench, page, definitions)
    wedges = rows["l4"]
    step = page(BASE,"Sill on","Push the sill pegs through the halves. Drive the wedges through the open corners.",
                [[SILL],wedges], rows["l3"], (.4,.3,1))
    wait(SILL, [BASE+"."+uid for uid in (a,b)], "Tighten the strip screws")
    stroke(step,BASE,base,SILL,"slide","Push in",[0,0,1],.07,0,.024,[0,.015])
    for uid in wedges:
        wait(uid, [BASE+"."+SILL], "Push the sill in")
        stroke(step,BASE,base,uid,"drive","Drive",[1,0,0],.065,0,.009,[0,.04])

    posts, sleeves = rows["l5"][:4], rows["l5"][4:]
    step = page(BASE,"Hanger posts","Screw the posts into the upper bars. Press the rubber sleeves onto the posts.",
                [posts,sleeves], wedges, (.4,.3,1))
    for uid in posts:
        wait(uid, [BASE+"."+w for w in wedges], "Drive both wedges")
        stroke(step,BASE,base,uid,"wind","Screw in",[0,0,1],.028,.75,.015,[.03,.066])
    for uid in sleeves:
        wait(uid, [BASE+"."+p for p in posts], "Screw the posts in")
        stroke(step,BASE,base,uid,"press","Press on",[0,0,1],.028,0,.016,[0,.01])

    for i, owner in enumerate(SIDES):
        side = ("Right","Left")[i]
        bolts = rows["l6"][i::2]
        step = page(BASE,side+" side plate on","Roll the "+side.lower()+" plate upright with the skin facing the rear. Crane the slots down over the posts. Tighten both foot bolts before releasing the magnets.",
                    [[owner],bolts], sleeves if not i else rows["l6"][::2], (.4,.3,1))
        wait(owner, [BASE+"."+s for s in sleeves], "Fit the sleeves")
        slots[owner].update(support_required=True,source_supports=["crane_rigging"])
        # Once ready for the crane, the plate leans 200 mm over 1210 mm.
        # A full-depth upright box buries the foot bolts behind empty air.
        # Keep the ladder under the skin and the three projecting contacts.
        sign = 1 if not i else -1
        definitions[owner]["mounted_shapes"] = [
            dict(type="box",position=[0,0,-.019],size=[.84,1.229,.061],rotation_degrees=[9.386,0,0]),
            dict(type="box",position=[sign*.01,.2315,-.03],size=[.22,.123,.08]),
            dict(type="box",position=[sign*.01,-.495,-.122],size=[.191,.05,.056]),
            dict(type="box",position=[-sign*.335,-.095,-.087],size=[.036,.036,.096])]
        flight = trip(owner,owner)
        release = flight.pop()
        flight[-1]["requires_state"] = dict(owner=BASE,slot=owner)
        step["objectives"][:1] = flight
        for uid in bolts:
            slots[uid]["target_offset"] = [0,.012,0]
            stroke(step,BASE,base,uid,"wind","Tighten",[0,1,0],.075,.75,.014,[0,.012])
        step["objectives"].append(release)
        step["completed_by"]["all"].append(release["completed_by"])
        built[owner+"_bolted"] = [owner,*bolts]


def flights(chest, raised, stands):
    for i, owner in enumerate(SIDES):
        root = "CH-335-"+("R","L")[i]+"__001"
        seat = [round(a+b,5) for a,b in zip(chest["sources"][root]["position"],raised)]
        yield dict(task=owner,title=("Right","Left")[i]+" side plate",load_uid=owner,
                   owner="chest_base",slot=owner,held=True,secured=owner+"_bolted",
                   support=owner+"_pad",payload="assembly",source="chest_stands",station=True,
                   position=[round(stands[0]+(.787 if not i else -.787),3),1.37,stands[2]],
                   rotation=[0,0,-90],seat=seat,seat_rotation=[0,0,0],
                   points={"inner":[-.13,-.13,.02],"outer":[.13,.13,.02]},fork=.72,drop=.065)
