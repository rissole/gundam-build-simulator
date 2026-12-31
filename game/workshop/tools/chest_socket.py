"""Continue on stand S after the crown sling comes off."""
from itertools import groupby
from math import cos, radians, sin

import chest_turn

BEARING = "chest_bearing"
GOALS = {
    "snap": "Snap the spring ring into the rim groove.",
    "liners": "Turn the cup mouth up. Press in the crown button and lay in the four liners.",
    "ports": "Screw in the holder, nipple and sensor. Turn the lock nut.",
    "pump": "Pump grease to the open port.",
    "bleed": "Fit the seal and turn the bleed screw to close the port.",
}
FIRST = {"liners": "mouth_up"}
LAST = {"bleed": "bleed", "pump": "prime", "ports": "lock_sensor", }


def bearing_shell(chest, kind):
    """The same quarter turns with each liner. Circumscribe the spherical
    seat with tangent planes so the flats between corners keep the bore."""
    x,y,z = chest["sources"]["CH-821__001" if kind=="ch-821" else "R-732__CH001"]["position"]

    def band(a,b,inner,outer,far_inner,far_outer,**extra):
        h = (a+b)/2
        return dict(type="ring", position=[round(2.45-x-.258819*h,6),round(14.4-y+.965926*h,6),-z],
                    rotation_degrees=[0,0,15], height=round(b-a,6), bore=round(inner,6),
                    bore_far=round(far_inner,6), radius=round(outer,6), far=round(far_outer,6), **extra)

    if kind=="r-732":
        return [band(-.0085,-.0015,.352,.3745,.352,.3745)]
    out = []
    for angle in range(0,75,15):
        # Each flat is tangent midway round its arc and halfway up its band.
        t = radians(angle+7.5)
        a,b = [.345*sin(radians(g)) for g in (angle,angle+15)]
        def bore(height):
            return (.345-height*sin(t))/(cos(t)*cos(radians(11.25)))
        def outside(height):
            return (.365**2-height**2)**.5
        out.append(band(a,b,bore(a),outside(a),bore(b),outside(b),arc=[12,4]))
    return out


def on_stand(chest, joint, steps):
    pages = [p for p in chest["order"] if p["sub"] == "sockets" and p["unit"] == [1]]
    mechanism = joint["joint"]
    before = joint["milestones"]["cup_set"]
    context = [uid for p in pages[:4] for uid in p["slots"]] + before[1:]
    chapter = []
    gate = ""
    for page in pages[12:]:
        name = page["page"]
        if name not in GOALS:
            break
        rows = []

        def operate(command):
            nonlocal gate
            gate = command
            mechanism["trials"][command] = before
            rows.append(dict(op="operate", machine="socket_fork", command=command,
                             completed_by=dict(machine="socket_fork", owner="@self", turned=command)))

        if name in FIRST:
            operate(FIRST[name])
        pieces = page["slots"]
        for kind, group in groupby(pieces, lambda uid: chest["sources"][uid]["family"].lower()):
            lot = list(group)
            for uid in lot:
                slot = dict(accepts=kind, label=chest["parts"][kind]["title"], pose_source=uid,
                            requires=before, fitting_only=True, collision_shapes=[],
                            requires_state=dict(machine="cup_tools", state=dict(closed=True)),
                            state_refusal="Tighten the rim screws")
                way = chest["ways"][before[0] if kind == "n-10" else uid][-1]
                slot["way"] = way
                if kind in ("ch-821","r-732"):
                    slot["collision_shapes"] = bearing_shell(chest,kind)
                if name == "liners":
                    # Aim down the insertion line where the part crosses the lip.
                    position = chest["sources"][uid]["position"]
                    depth = .965926*(position[1]-14.4) - .258819*(position[0]-2.45)
                    slot["target"] = [round(x+shift+v*(depth+.045),6) for x,shift,v in
                                      zip(position,chest_turn.OFFSET,[.258819,-.965926,0])]
                if name in ("ports", "bleed"):
                    slot["target_offset"] = [round(.38*v, 6) for v in way]
                if kind in ("n-10", "h-10050"):
                    mechanism["moving"].append(uid)
                if name == "snap":
                    # Grasp the near edge of the split ring, clear of the empty bore.
                    slot["target_offset"] = [0, 0, -.36]
                joint["slots"][uid] = slot
                mechanism["gates"][uid] = gate
            rows.append(dict(op="fit", slots=lot))
            before = lot
        if name in LAST:
            operate(LAST[name])
        if name == "pump":
            mechanism["nipple"] = next(uid for uid in context if uid.startswith("G-01__"))
        title = page["title"]
        diagram = dict(title=title, sources=pieces or [mechanism["nipple"]], context=[uid for uid in context if pieces or uid != mechanism["nipple"]], offsets={},
                       direction=[.55,-1,.28], up=[0,0,-1], context_padding=.05)
        chapter.append([chest_turn.ID, len(joint["manual"])])
        joint["manual"].append(dict(title=title, goal=GOALS[name], slots=pieces, view="components",
                                    objectives=rows, diagram_views=[diagram]))
        context.extend(pieces)
    steps[BEARING] = ["Shoulder bearing", chapter]


BALL = "socket_ball"
TOOL = "WG-12__001"
CRADLE, BOWL = "ball_cradle", "ball_bowl"
HOME = [-4.67,.571,24.06]
# At -75 degrees, the stand's X points 15 degrees above horizontal.
# The test ball sits 2 mm below the centre of the 345 mm liner radius.
SEAT = [-.238482,1.29535,6.03]


def ball(chest, joint, steps, trip):
    title = "Test ball"
    chest["parts"]["wg-12"] = dict(family="WG-12", variant="chest", title=title, short_title=title,
        finish="wood", carry_class="equipment", carry="crane", kg=20,
        collision_shapes=[dict(type="sphere", radius=.34),
                          dict(type="cylinder", radius=.021, height=.30, position=[0,.48,0]),
                          dict(type="box", size=[.132,.132,.026], position=[0,.657,0])])
    chest["sources"][TOOL] = dict(family="WG-12", kit=BALL, position=[0,0,0], quaternion=[0,0,0,1])
    definition = dict(title=title, root_slot=TOOL, frame_source=TOOL, carry_class="equipment",
                      work_locations=["support"], manual=[], milestones={"ready":[TOOL]},
                      slots={TOOL:dict(accepts="wg-12", label=title, pose_source=TOOL, requires=[])})
    parent = dict(id=BALL, definition=BALL, label=title, base=TOOL, location="support:"+CRADLE, home=HOME)
    crane = dict(task=BALL, title=title, load_uid=BALL, owner=BALL, slot="", secured="", support=CRADLE,
                 position=HOME, rotation=[0,0,0], seat=SEAT, seat_rotation=[0,0,0], straight=.45,
                 receiver="cup_tools", receiver_support=BOWL, points={"ball_eye":[0,.723,0]})
    page = next(p for p in chest["order"] if p["sub"]=="sockets" and p["page"]=="ball")
    joint["joint"]["trials"]["glide"] = joint["manual"][-1]["slots"]
    steps[BEARING][1].append([chest_turn.ID,len(joint["manual"])])
    rows = trip(BALL)
    rows.append(dict(op="operate",machine="socket_fork",command="glide",
                     completed_by=dict(machine="socket_fork",owner="@self",turned="glide")))
    joint["manual"].append(dict(title=page["title"], goal="Lower the test ball by the eye. Release the crane and push the handle.",
        slots=[], view="components", objectives=rows, machine_scope={"service_crane":{"task":BALL}},
        diagram_views=[dict(title=title, sources=[TOOL], context=[], offsets={}, direction=[.4,.4,1], up=[0,1,0])]))
    return definition,parent,crane
