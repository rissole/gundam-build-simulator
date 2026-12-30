"""Right socket, rim and root. The same rim frame goes on to the saddle."""
from itertools import groupby
from math import cos, radians, sin
import chest_racks, chest_neck, chest_turn

ID, ROOT, TITLE = "chest_cup", "CH-811__001", "Shoulder cup"
TASK, RACK, BED = "socket_rim", "cup_rack", "cup_trestles"
TURN = [0, 180, -15]
# The mesh origin is 71.939 mm above the lip and .455 mm off centre.
x, y, z = chest_neck.PLACES[chest_neck.NECK]
SEAT = [x + .000455, y + .071939, z + sum(chest_neck.BEAMS)/2]
GOALS = [
    "Lower the rim onto the trestles with the crane.",
    "Lower the back petal and three side petals into the rim with the floor hoist.",
    "Fit the crown and tighten the four screws.",
    "Fit one screw from below and tighten the remaining rim screws.",
]


def shell(family, chest):
    """Four bands of the spherical casting. Each copy of the side petal
    turns with its source mesh. Keep the opening clear for the M20s."""
    x, y, z = chest["sources"][family+"__001"]["position"]
    heights = [.04,.16,.27,.34,.41]
    def radius(r, h):
        return round(max(.09, max(0,r*r-h*h)**.5),6)
    return [dict(type="ring", height=round(b-a,6), arc=[6 if family=="CH-812" else 10,4],
                 rotation_degrees=[0,0,15], radius=radius(.43,a), far=radius(.43,b),
                 bore=radius(.366,a), bore_far=radius(.366,b),
                 position=[round(2.45-x-.258819*(a+b)/2,6),round(14.4-y+.965926*(a+b)/2,6),-z])
            for a,b in zip(heights,heights[1:])]


def build(chest, steps, trip):
    pages = [p for p in chest["order"] if p["sub"] == "sockets" and p["unit"] == [1]][:4]
    slots, manual, shown, before = {}, [], [], []
    for n, page in enumerate(pages):
        pieces = page["slots"]
        rows = []
        for family, group in groupby(pieces, lambda k: chest["sources"][k]["family"]):
            lot = list(group)
            part = chest["parts"][family.lower()]
            for uid in lot:
                slot = dict(accepts=family.lower(), label=part["title"], pose_source=uid, requires=before)
                if n == 0:
                    # The chest-frame box cuts through the rack when the rim is
                    # level. Keep its bore and both lips open on the trestles.
                    slot["collision_shapes"] = [
                        dict(type="ring", height=round(b-a,6), radius=r, bore=h, rotation_degrees=[0,0,15],
                             position=[round(.00044-.258819*(a+b)/2,6),round(.000118+.965926*(a+b)/2,6),0])
                        for a,b,r,h in [(-.071939,-.065939,.455,.445),(-.065939,.054061,.465,.366),(.054061,.069061,.465,.431)]]
                if n:
                    slot.update(requires_state=dict(machine="cup_tools",state=dict(landed=True)),
                                state_refusal="Lower the rim", fitting_only=True)
                if n == 1:
                    # East of the trestles in the tilted rim frame.
                    slot["stood"] = [-.965926, -.258819, 0]
                    slot.update(collision_shapes=shell(family,chest), support_required=True, source_supports=["floor_hoist"], way=chest["ways"][uid][-1])
                    if uid != lot[0]:
                        slot["requires"] = [lot[lot.index(uid)-1]]
                # Aim at the exposed face rather than through the bowl.
                if family == "CH-814":
                    # The pitched bounding box crosses the wooden ball.
                    # Keep the stepped crown coaxial with the liner bore.
                    x0,y0,z0 = chest["sources"][uid]["position"]
                    slot["collision_shapes"] = [
                        dict(type="cylinder", radius=r, height=h, rotation_degrees=[0,0,15],
                             position=[round(2.45-x0-.258819*d,6), round(14.4-y0+.965926*d,6), -z0])
                        for r,h,d in [(.09,.045,.3775),(.13,.025,.4125)]]
                    slot["target_offset"] = [-.02459, .09176, 0]
                if family == "C-12040":
                    slot["target_offset"] = [0, .014, 0]
                if n == 3:
                    slot["target_offset"] = [0, .077, 0]
                slots[uid] = slot
            if n == 0:
                rows = trip(TASK)
            elif n == 3:
                rows = [dict(op="fit",slots=lot[:1]),dict(op="operate",machine="cup_tools",command="tighten",
                        slots=lot[1:], completed_by=dict(machine="cup_tools",owner="@self",turned="tighten"))]
            else:
                rows.append(dict(op="fit",slots=lot))
            before = lot
        title = page["title"]
        diagram = dict(title=title, sources=pieces, context=shown[:], offsets={}, direction=[-.45,-1 if n==3 else 1,.7],
                       up=[0,0,-1],context_padding=.06)
        entry = dict(title=title,goal=GOALS[n],slots=pieces if n else [],view="components",objectives=rows,diagram_views=[diagram])
        if not n:
            entry.update(machine_scope={"service_crane":{"task":TASK}},
                         completed_by={"all":[dict(machine="service_crane",task=TASK,phase="released")]})
        manual.append(entry)
        shown += pieces
    steps[ID] = [TITLE,[[ID,n] for n in range(len(manual))]]
    definition = dict(title=TITLE,root_slot=ROOT,frame_source=ROOT,carry_class="equipment",work_locations=["support"],
                      slots=slots,manual=manual,milestones={"ready":shown})
    x,y,z = chest_racks.socket_row()[0]["stock"][0]
    source = [round(-z+.000455,6),round(y+.071939,6),x]
    parent = dict(id=ID,definition=ID,label=TITLE,base=ROOT,location="support:"+RACK,home=source,home_rotation_degrees=TURN)
    crane = dict(task=TASK,title="Rim",load_uid=ID,owner=ID,slot="",secured="",support=RACK,position=source,rotation=TURN,
                 seat=SEAT,seat_rotation=TURN,points={"rim_front":[-.029081,.110293,-.448],"rim_back":[-.029081,.110293,.448]},
                 payload="assembly",receiver="cup_tools",receiver_support=BED)
    return definition, parent, crane


ROOT_GOALS = {
    "inside": "Crouch beside the cup and drive the four screws inside. Release the crane.",
    "marry": "Turn the wheel and lower the cup by the crown eye.",
    "saddle": "Lower the saddle and tighten all four screws before releasing the crane.",
    "lid": "Fit the fourth wall and tighten all four screws.",
    "hublead": "Plug the hub motor lead into the junction box and motor.",
    "cable": "Thread the arm cable through the shaft and screw the junction box to the plate.",
    "boxbolts": "Drive two screws from below the turning plate and two through the lid.",
    "box": "Stand the lower lid and both end plates around the motor.",
}


SADDLE = "CH-805__001"
SUPPORT = "socket_saddle_rack"
LIFT = "socket_saddle"


MARRY = "socket_crown"


def crown_trip(chest):
    # The stand maps X to up and Y to right before the 105 degree wheel move.
    dx, dy, dz = [v+w for v,w in zip(chest["sources"][ROOT]["position"], chest_turn.OFFSET)]
    x, y, z = chest_turn.CENTER
    c, s = cos(radians(105)), sin(radians(105))
    seat = [round(x+c*dy-s*dx,6), round(y+s*dy+c*dx,6), z-dz]
    return dict(task=MARRY, title=TITLE, load_uid=ID, owner=chest_turn.ID, slot=ID, secured="cup_set",
                support=BED, position=SEAT, rotation=TURN, seat=seat, seat_rotation=TURN,
                receiver="cup_tools", source="cup_tools", payload="assembly", held=True,
                points={"crown_eye":[-.129,.483,0]}, straight=.65, side_entry=True)


def saddle_trip():
    x, y, z = chest_racks.socket_row()[-1]["stock"][0]
    return dict(task=LIFT, title="Saddle", load_uid=SADDLE, owner=chest_turn.ID, slot=SADDLE,
                secured="saddle_set", support=SUPPORT, position=[-z, y+.07, x], rotation=[0,180,90],
                seat=[-.965,1.4425,6.03], seat_rotation=[0,180,90], receiver="cup_tools", held=True,
                points={"front":[.115,0,-.21],"back":[.115,0,.21]})


def arm_cable(origin):
    """Bound each straight run in sockets.py AF, AM and AT separately.
    A single box across the bends fills the air in front of the saddle.
    """
    path = [(1.615,14.165,.55), (1.615,14.225,.55), (1.615,14.36,.55), (1.584,14.4,.42),
            (1.584,14.4,0), (1.945,14.4,0), (1.945,14.51,.14), (1.897,14.605,.25),
            (1.897,14.605,.11), (1.897,14.63,0), (1.855,14.575,-.24), (1.855,14.575,-.385),
            (2.10,14.575,-.385), (2.25,14.545,-.40), (2.25,14.46,-.40)]
    return [dict(type="box", position=[round((x+y)/2-z,6) for x,y,z in zip(a,b,origin)],
                 size=[round(abs(x-y)+(.05 if i in (0, len(path)-2) else .024),6) for x,y in zip(a,b)])
            for i,(a,b) in enumerate(zip(path,path[1:]))]


def on_stand(chest, joint, steps, trip):
    """Continue on the joint without changing its earlier completion milestone."""
    pages = [p for p in chest["order"] if p["sub"] == "sockets" and p["unit"] == [1]][4:12]
    before = joint["manual"][-1]["slots"]
    shown = ["CH-827-R__001", "CH-480__001"]
    for page in pages:
        name = page["page"]
        title = page["title"]
        pieces = page["slots"]
        rows = []
        for family, group in groupby(pieces, lambda uid: chest["sources"][uid]["family"]):
            lot = list(group)
            for uid in lot:
                kind = family.lower()
                slot = dict(accepts=kind, label=chest["parts"][kind]["title"], pose_source=uid,
                            requires=before, collision_shapes=[], fitting_only=True,
                            requires_state=dict(machine="cup_tools", state=dict(closed=True)),
                            state_refusal="Tighten the rim screws")
                # Both clip screws line up from the open side. Seat the far one first.
                if name == "cable" and family == "H-08020" and uid != lot[0]:
                    slot["requires"] = lot[:1]
                if name == "cable" and family == "H-08020":
                    # Entry of the straight 160 mm wrench run above the clip.
                    slot["target"] = [.2455, round(chest["sources"][uid]["position"][1]-14.4, 4), .172]
                if family == "H-20100":
                    slot["target_offset"] = [0,.055,0]
                if family == "CH-829":
                    slot["target"] = [.2575,.175,.195]  # plug approach above the junction
                if family == "CH-847":
                    slot["collision_shapes"] = arm_cable(chest["sources"][uid]["position"])
                    slot["target"] = [.2575,0,0]  # shaft mouth
                joint["slots"][uid] = slot
            rows.append(dict(op="fit", slots=lot))
            before = lot
        diagram = dict(title=title, sources=pieces, context=shown[:], offsets={},
                       direction=[1,.65,-.45], up=[0,1,0], context_padding=.05)
        flight = {}
        if name == "inside":
            joint["milestones"]["cup_set"] = [ID] + pieces
            rows.append(trip(MARRY)[-1])
            flight = dict(look_under=dict(point=ID, eye=.45, reach=1.55, full=1.05),
                          machine_scope={"service_crane":{"task":MARRY}},
                          completed_by={"all":[dict(machine="service_crane",task=MARRY,phase="released"),
                                               *[dict(owner=chest_turn.ID,slot=uid) for uid in pieces]]})
            diagram.update(direction=[.65,-1,.22], context=joint["manual"][-1]["diagram_views"][0]["sources"])
        if name == "marry":
            joint["joint"]["trials"]["cup_up"] = joint["milestones"]["saddle_set"]
            joint["joint"]["gates"][ID] = "cup_up"
            joint["slots"][ID] = dict(assembly=ID, milestone="ready", label=TITLE, pose_source=ROOT,
                                      child_anchor_slot=ROOT, requires=before, support_required=True,
                                      source_supports=["crane_rigging"])
            pieces = before = [ID]
            diagram["sources"] = [uid for p in chest["order"] if p["sub"]=="sockets" and p["unit"]==[1]
                                  and p["page"] in ("rim","petals","crown","rimscrews") for uid in p["slots"]]
            rows = [dict(op="operate",machine="socket_fork",command="cup_up",
                         completed_by=dict(machine="socket_fork",owner="@self",turned="cup_up"))]
            delivered = dict(machine="service_crane",task=MARRY,phase="delivered")
            for action in trip(MARRY, ID)[:-1]:
                action["completed_by"] = delivered
                rows.append(action)
            flight = dict(machine_scope={"service_crane":{"task":MARRY}},completed_by={"all":[delivered]})
        if name == "saddle":
            joint["slots"][SADDLE].update(support_required=True, source_supports=["crane_rigging"])
            joint["milestones"]["saddle_set"] = pieces
            actions = trip(LIFT, SADDLE)
            for action in actions[:-1]:
                action["completed_by"] = dict(machine="service_crane", task=LIFT, phase="delivered")
            rows = actions[:-1] + rows[1:] + actions[-1:]
            flight = dict(machine_scope={"service_crane":{"task":LIFT}},
                          completed_by={"all":[dict(machine="service_crane",task=LIFT,phase="released"),
                                               *[dict(owner=chest_turn.ID,slot=uid) for uid in pieces]]})
        steps[ID][1].append([chest_turn.ID, len(joint["manual"])])
        joint["manual"].append(dict(title=title, goal=ROOT_GOALS[name], slots=pieces, view="components",
                                    objectives=rows, diagram_views=[diagram], **flight))
        shown += pieces
