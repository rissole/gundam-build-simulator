"""The Head A pages worked at the frame stand. Positions stay in the exported neck frame."""
import csv
import math
import sys
from itertools import groupby
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OWNER = "head_frame"
DRIVE = "head_hoist"
GOALS = {
    "skull_brow": "Slide the brow onto the arms. Fit the screws and press on the marker.",
    "top": "Lower each guard. Fit the low screws, then the flanged bolts.",
    "mid": "Lower each guard. Give each stud a quarter turn.",
    "low": "Lower each guard and fit the screws.",
    "front": "Press in the front plate and fit both screws.",
    "flank": "Hook each side plate over the rings and fit the screws. Push the driver on the upper side screws.",
    "back": "Lower each back plate and fit the screws. Push the driver on the corner screws.",
    "rings": "Lower the bowl rings. Slide the upper rings under the ledges.",
    "sills": "Push both side beams in.",
    "ring": "Wind in the ring posts and fit the seats.",
    "brow": "Start one screw in each brow arm on the bench. Hang the arm and fit the second screw.",
    "down": "Fit both locating pins. Lift the top, move the top over the posts and lower onto the pins. Tighten the screws.",
    "beams": "Bolt each block between two cheeks. Press in the bronze seats, then turn and return the lid stud.",
    "jaw": "Set the jaw on the sleeve. Turn the jaw open.",
    "pawl": "Hook the spring over both pegs. Push in HD-303, turn the hook and return the pin.",
    "catches": "Slide each catch into its seat and drive the taper pin. Fit the releases.",
    "lugs": "Press in the bushes. Fit the click pins and springs, then wind in both plugs.",
    "hold": "Pin the hook. Press the yellow tab, then push the horn to reset the hook.",
    "posts": "Start one screw in each lug and seat before hanging. Tighten the remaining screws on each post.",
    "dress": "Stand the front posts on the knees. Fit the strips, seats and collars.",
    "lintel": "Cap both rails on the bench. Lift each rail onto the posts and tighten the screws.",
    "hub": "Lower the hub and baseplate. Bolt the plate, tip the hub and press in the cable ring.",
    "set": "Lift and turn the baseplate. Lower the hub over the yellow key.",
    "brace": "Swing both braces into the collars. Turn each turnbuckle four times.",
    "stand": "Lower both sides onto the pins. Hold the mouse button and aim along each row of screws.",
    "rotor": "Fit the rotor and spin the fan.",
    "run": "Fit the first clip to the baseplate. Draw the cable into the clip, then secure the bracket and remaining clips.",
}


def cable_shapes(origin, neck=False):
    # Keep the space between bends open for the socket, clamps and clips.
    sys.path.insert(0, str(ROOT/"design/head/parts"))
    from wiring import PATH1, PATH2, CORE
    points = [(x, z-15.40, -y) for x, y, z in (PATH1 if neck else PATH2)]
    for a, b in zip(points, points[1:]):
        x, y, z = (q-p for p, q in zip(a, b))
        pitch = math.degrees(math.atan2(z, math.hypot(x, y)))
        roll = math.degrees(math.atan2(-x, y))
        yield dict(type="capsule", radius=CORE, height=round(math.dist(a, b)+2*CORE, 6),
                   position=[round((p+q)/2-c, 6) for p, q, c in zip(a, b, origin)],
                   rotation_degrees=[round(pitch, 5), 0, round(roll, 5)])


def build(stock):
    with (ROOT/"design/head/parts/build.csv").open() as stream:
        rows = list(csv.DictReader(stream))
    stand = [*range(22), *range(38, 58), *range(69, 79)]
    kinds = {i["instance_id"]: i["kind"] for i in stock["items"]}
    slots, commands, manual = {}, {}, []
    supports = {"head_stand": dict(assemblies=[OWNER], assembly_ids=[OWNER])}
    for side in "rl":
        kind = "hd-578-"+side
        supports["head_578_"+side] = dict(parts=[kind], item_ids=[uid for uid in kinds if kinds[uid]==kind])
    # Each shell has its own stand support. Like the beams, only the
    # next support presents a load at the working height.
    homes = {i["instance_id"]: i["location"].split(":")[1] for i in stock["items"] if "location" in i}
    for uid, home in homes.items():
        supports[home] = dict(parts=[kinds[uid]], item_ids=[uid])
    for index in stand:
        row, page = rows[index], stock["order"][index]
        assert (row["file"], row["page"]) == (page["sub"], page["page"])
        key, ids = page["page"], page["slots"]
        assert row["page"] == key
        if index == 78:
            key = "skull_brow"
        objectives, context = [], list(slots)

        def action(cmd, verb, grip, axis=None, load=None):
            commands[cmd] = dict(label=verb, grip=grip, after=next(reversed(slots), ""), axis=axis or [0, 0, 0], load=load or "")
            objectives.append(dict(op="operate", machine=DRIVE, command=cmd,
                                   completed_by=dict(machine=DRIVE, owner="@self", turned=cmd)))
            if load:
                objectives[-1]["slots"] = [load]

        def seat(uid, source=None):
            kind = kinds[uid]
            spec = dict(accepts=kind, pose_source=uid, requires=list(slots)[-1:], page=key)
            # Point at the entrance of the lane above each internal seat.
            # From floor height the walls obscure the foot of a board.
            if (key in ("tub", "boards") and kind != "hd-755") or kind in ("hd-777", "hd-779"):
                record = stock["sources"][uid]
                x, y, z, w = record["quaternion"]
                up = (2*(x*y+w*z), 1-2*(x*x+z*z), 2*(y*z-w*x))
                spec["target_offset"] = [round(u*(1.013-record["position"][1]), 6) for u in up]
            if kind in ("hd-541", "hd-542"):
                # The flat mounting foot and its rib. Leave the two open
                # bores and the slot behind the mask hook accessible.
                x, y, z = stock["sources"][uid]["position"]
                height = .212 if kind == "hd-541" else .34
                spec["collision_shapes"] = [
                    dict(type="box", position=[-.037, 0, round(-.416-z, 6)], size=[.057, height, .012]),
                    dict(type="box", position=[-.0515, 0, round(-.4435-z, 6)], size=[.028, height, .043])]
            if kind in ("hd-573", "hd-574"):
                # The rear arms fork around the post. Preserve the gap
                # between the two ribs for the two perpendicular screws.
                h = .11 if kind == "hd-573" else .255
                spec["collision_shapes"] = [
                    dict(type="box", position=[round(x-.6294,6),0,round(z-.72,6)], size=[w,h,d])
                    for x,z,w,d in ((.6145,.627,.119,.014),(.667,.5895,.014,.089),
                                    (.467,.8725,.062,.065),(.787,.58,.072,.09))]
                for x,z,u,v in ((.566,.630,.446,.845),(.652,.630,.474,.845),
                                (.666,.627,.787,.600),(.668,.562,.779,.556)):
                    spec["collision_shapes"].append(dict(type="box",
                        position=[round((x+u)/2-.6294,6),0,round((z+v)/2-.72,6)],
                        size=[round(math.hypot(x-u,z-v),6),h,.012],
                        rotation_degrees=[0,round(math.degrees(math.atan2(z-v,u-x)),5),0]))
            if kind == "hd-570":
                # The round nose stays outside while the shank slides into the socket.
                spec["target_offset"] = [.097, 0, 0]
            if kind == "hd-554":
                # Keep the sleeve bore open for the bush.
                spec["collision_shapes"] = [dict(type="ring", position=[.0218,0,.0111],
                                                 height=.0384, radius=.0135, bore=.0102)]
            if kind == "hd-785":
                spec["collision_shapes"] = [dict(type="ring", position=[0,0,0], rotation_degrees=[90,0,0],
                                                   height=.092, radius=.108, bore=.104)]
            if kind == "hd-755":
                # Six millimetre floor and the four walls. The stock box would
                # fill the open board lanes and hide the backplane connections.
                spec["collision_shapes"] = [
                    dict(type="box", position=[.013, -.123, 0], size=[.424, .006, .395]),
                    *[dict(type="box", position=[.013 + side*.2095, .003, 0], size=[.005, .258, .395])
                      for side in (-1, 1)],
                    *[dict(type="box", position=[.013, .003, side*.195], size=[.414, .258, .005])
                      for side in (-1, 1)]]
            if kind == "d-12030":
                spec["target_offset"] = [0, .025, 0]
            if kind in stock["parts"]:
                spec["label"] = stock["parts"][kind]["title"]
            if source:
                supports[source] = dict(parts=[kind], item_ids=[uid])
                spec.update(support_required=True, source_supports=[source])
            if stock["sources"][uid]["kg"] < .5 or kind == "hd-501":
                spec["collision_shapes"] = []
            if kind == "hd-747":
                spec["collision_shapes"] = list(cable_shapes(stock["sources"][uid]["position"]))
            slots[uid] = spec

        if index >= 69:
            from author_skull import dress
            ids = dress(key, ids, stock, homes, seat, action, slots, commands, objectives)
        if key == "brow" and index < 69:
            for i, arm in enumerate(ids[:6]):
                first = 6 + (i//2)*4 + i%2
                cmd = "brow_"+str(i)
                for uid in (arm,ids[first]):
                    seat(uid)
                    slots[uid].update(brow=cmd, arm=arm)
                    objectives.append(dict(op="fit", slots=[uid]))
                action(cmd, "Hang the brow arm", stock["sources"][arm]["family"], [0,1,0])
                commands[cmd]["contact"] = ids[first]
                seat(ids[first+2])
                objectives.append(dict(op="fit", slots=[ids[first+2]]))
            ids = [sid for sid in slots if sid not in context]
        if key == "ring":
            ids = [uid for station in zip(ids[:6],ids[6:12],ids[12:18],ids[18:],strict=True)
                   for uid in station]
        if key == "down":
            pins = [uid for uid in ids if kinds[uid]=="d-1040"]
            ids = pins + [uid for uid in ids if uid not in pins]
        if key == "ledge":
            ids = ids[::2] + ids[1::2]
        if key == "arches":
            # Secure each rib before fetching its neighbour.
            ids = [ids[i] for i in (0,4,6,1,5,7,2,8,10,3,9,11)] + ids[12:]
        if key == "beams":
            # Assemble one sandwich at a time, fastening both shoulders
            # before starting the next beam.
            ids = [ids[i] for i in (0,4,1,6,7,10,11,14,15,2,5,3,8,9,12,13,16,17)]
        if key == "catches":
            action("slide_upper", "Slide the faceplate catch", "HD-560", [-1, 0, 0])
        if key == "posts":
            # Each fastener starts through its own hole on the deck. Keep
            # the other six per post together for the tightening sweep.
            upper, lower, *screws = ids
            for cmd, name, grip, part, first in [
                    ("hang_upper", "faceplate lug", "HD-541", None, 6),
                    ("hang_lower", "mask lug", "HD-542", None, 3),
                    ("seat_upper", "faceplate catch seat", "HD-561", upper, 6+8),
                    ("seat_lower", "mask catch seat", "HD-562", lower, 3+8)]:
                if part:
                    seat(part)
                    slots[part]["hang"] = cmd
                    objectives.append(dict(op="fit", slots=[part]))
                screw = screws[first]
                seat(screw)
                slots[screw]["hang"] = cmd
                objectives.append(dict(op="fit", slots=[screw]))
                action(cmd, "Hang the "+name, grip, [0,1,0])
            ids = [uid for uid in screws if uid not in slots]
        if key == "set":
            action("turn_base", "Turn the baseplate", "HD-502", [0, 1, 0])
        if key == "stand":
            for side in ("left", "right"):
                action("lower_"+side, "Lower the "+side+" side", "HD-517-"+side[0].upper(), [0,-1,0])
        if key == "fanon":
            action("fan", "Push the fan", "HD-785", [0,0,-1])
        if key == "mount":
            action("shelf", "Lift the signal box", "HD-755", [0,1,0])
        if key == "run":
            # Snap into the first baseplate clip before letting go of the formed cable.
            ids = ids[2:4] + ids[:2] + ids[4:]
        for kind, group in groupby([] if key=="brow" or index >= 69 else ids, kinds.get):
            pieces = list(group)
            if kind=="hd-588":
                uid = pieces[0]
                seat(uid)
                objectives.append(dict(op="fit", slots=[uid]))
                cmd = "post_"+uid[-3:]
                slots[uid]["wind_post"] = cmd
                action(cmd, "Wind in the ring post", "HD-588")
                commands[cmd]["contact"] = uid
                continue
            if key=="down" and kind=="c-12030":
                action("raise_top", "Lift the top", "HD-576", [0,1,0])
                action("cross_top", "Move the top", "HD-576", [-1,0,0])
                action("lower_top", "Lower the top", "HD-578-R", [0,-1,0])
            if key=="roof" and kind=="n-16":
                for uid in pieces:
                    seat(uid)
                    objectives.append(dict(op="fit", slots=[uid]))
                    cmd = "nut_"+uid[-3:]
                    slots[uid]["nut"] = cmd
                    action(cmd, "Tighten the roof nut", "N-16")
                    commands[cmd]["contact"] = uid
                continue
            if kind in ("hd-580","hd-583"):
                for uid in pieces:
                    seat(uid)
                    objectives.append(dict(op="fit", slots=[uid]))
                    cmd = ("crest_" if kind=="hd-583" else "drive_")+uid[-3:]
                    slots[uid]["drive_pin"] = cmd
                    rear = stock["sources"][uid]["position"][2] > .2
                    if kind == "hd-583":
                        action(cmd, "Drive the spring pin", "HD-583", [0,-1,0])
                    else:
                        action(cmd, "Drive the taper pin", "HD-580", [0,0,-1 if rear else 1])
                    commands[cmd]["contact"] = uid
                continue
            if kind in ("hd-578-r", "hd-578-l"):
                uid = pieces[0]
                right = kind.endswith("-r")
                side = "right" if right else "left"
                action("push_"+side, "Push the "+side+" beam", stock["sources"][uid]["family"],
                       [-1 if right else 1,0,0], uid)
                seat(uid,"head_578_"+kind[-1])
                continue
            if kind in ("hd-501","hd-502","hd-747"):
                uid = pieces[0]
                label = {"hd-501":"Lower the hub","hd-502":"Lower the baseplate","hd-747":"Draw the cable"}[kind]
                action("take_"+kind[-3:], label, stock["sources"][uid]["family"], [0,-1,0] if kind!="hd-747" else [1,0,0], uid)
                seat(uid,"head_"+kind[-3:])
                continue
            if key=="run" and kind=="h-10025":
                action("draw", "Draw the head cable", "HD-747", [0,1,0])
            if key=="lintel" and kind=="c-12030":
                for side in ("left","right"):
                    action("lift_"+side, "Lift the "+side+" rail", "HD-514", [0,1,0])
            if kind == "hd-503":
                action("tip", "Tip the hub", "HD-502", [0,1,0])
            runs = [pieces]
            if key in ("hangr","hangl"):
                runs = [pieces[i:i+2] for i in range(0,8,2)]
            if key=="posts" and kind=="l-08040":
                runs = [pieces[:6], pieces[6:]]
            if key=="catches" and kind=="d-08110":
                runs = [[uid] for uid in pieces]
            if kind=="hd-522":
                runs = [pieces[:2],pieces[2:]]
            for num, run in enumerate(runs):
                if key in ("hangr","hangl"):
                    side = "right" if key=="hangr" else "left"
                    name = ("front arm", "double front arm", "rear arm", "double rear arm")[num]
                    action(f"hang_{side}_{num}", f"Hang the {side} {name}", f"HD-{571+num}", [-1 if side=="right" else 1,0,-1 if num>=2 else 0])
                if num and kind=="d-08110":
                    action("slide_lower", "Slide the mask catch", "HD-560", [-1, 0, 0])
                if num and kind=="hd-522":
                    for side in ("left","right"):
                        action("swing_"+side, "Swing the "+side+" brace", "HD-521", [0,0,-1])
                        action("wind_"+side, "Turn the "+side+" turnbuckle", "HD-519")
                for uid in run:
                    seat(uid)
                if len(run) >= 4 and kind!="hd-570" and stock["sources"][run[0]]["carry"]=="pocket":
                    for uid in run:
                        slots[uid]["sweep"] = run[0]
                objectives.append(dict(op="fit", slots=run))
        if key=="beams":
            action("try_stud", "Turn the lid stud", "HD-208")
            action("return_stud", "Return the lid stud", "HD-208", [0,1,0])
        if key=="jaw":
            action("open_jaw", "Turn the jaw", "HD-554")
        if key=="pawl":
            action("test_pin", "Push the faceplate pin", "HD-303", [-1, 0, 0])
            action("trip_hook", "Turn the catch hook", "HD-556")
            action("return_pin", "Return the faceplate pin", "HD-303", [1, 0, 0])
        if key=="lugs":
            action("plug_upper", "Turn the upper plug", "HD-546")
            action("plug_lower", "Turn the lower plug", "HD-546")
        if key=="hold":
            action("press_tab", "Press the tab", "HD-548", [0,-1,0])
            action("reset_hook", "Push the horn", "HD-548", [0,1,0])
        if key=="rotor":
            action("spin", "Spin the fan", "HD-792")
        if key=="lid":
            action("lock", "Turn the lid knobs", "HD-782")
        title = row["title"]
        if key=="posts":
            ids = [sid for sid in slots if sid not in context]
        view = dict(title=title, sources=ids or context, context=context if ids else [], offsets={},
                    direction=[.45,.55,1 if key in ("rotor","coils","fanon","mount","back") else -1], up=[0,1,0])
        manual.append(dict(title=title, goal=GOALS.get(key,row["goal"]), slots=ids,
                           view="components", objectives=objectives, diagram_views=[view]))
        if index==8:
            frame = list(slots)
        if index==57:
            arms = list(slots)
        if index==21:
            signals = list(slots)
    definition = dict(title="Head frame", interaction="components", carry_class="equipment", work_locations=["support"],
                      milestones=dict(frame=frame, signals=signals, arms=arms, ready=list(slots)), drive=DRIVE, strokes=commands,
                      slots=slots, manual=manual)
    import author_bridge
    author_bridge.build(stock, definition, homes, rows)
    import author_head_finish
    author_head_finish.build(stock, definition, homes, rows)
    parent = dict(id=OWNER, definition=OWNER, label="Head frame", location="support:head_stand", home=[-5.728,.75,3.508])
    return dict(assemblies={OWNER:definition}, builds=[], supports=supports, parents=[parent], items=[], sources={})
