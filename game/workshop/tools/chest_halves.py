"""Right socket ring, back to back on the eastern pair of neck trestles."""
from itertools import groupby
from math import cos, sin, radians

import chest_racks

STAGE = "chest_halves"
TITLE = "Retaining ring"
HALVES = ["socket_half_1", "socket_half_2"]
# In sockets.py these are hanging. A quarter turn takes the peg axis
# vertical. The hanging tilt about that axis then comes out for the bench.
ANGLE = 105.877647
U = cos(radians(ANGLE))
V = sin(radians(ANGLE))
GOALS = [
    ("Ring half", "Lower the ring half onto the timbers and slide the bronze liner in from the open side."),
    ("Joint key", "Fit the key and tighten the three screws from the open side."),
    ("Dust lip", "Press the dust lip inside the small end of the half."),
]


def local(a,b,t):
    """Position in the casting mesh, from the centre of the ring."""
    return [round(.174204+U*a-V*b,6), round(.008984+V*a+U*b,6), round(.17-t,6)]


def curved(bands,centre):
    """Half-annuli rather than the box across the open joint face."""
    def point(angle,r,t):
        return [round(v-w,6) for v,w in zip(local(r*cos(radians(angle)),r*sin(radians(angle)),t),centre)]
    return [dict(type="convex",points=[point(g,r,t) for t in (lo,hi)
                                        for r in (inner,outer) for g in (angle,angle+15)])
            for lo,hi,inner,outer in bands for angle in range(0,180,15)]


def table(i):
    sign = 1 if i else -1
    return [round(-5.5+sign*.039018,6),1.17,round(19.685-sign*.369984,6)]


def route(i):
    ident = HALVES[i]
    rack = chest_racks.halves()[0]
    x,y,z = rack["stock"][i]
    sign = 1 if i else -1
    flat = [90,ANGLE if i else ANGLE-180,0]
    source = [round(-z+sign*.039018,6),round(y+.09,6),round(x-sign*.069984,6)]
    points = {f"eye_{n}":local(a,b,.26) for n,(a,b) in enumerate([(-.35,.15),(.35,.15),(0,.406)])}
    return dict(task=ident,title="Ring half",load_uid=ident,owner=ident,slot="",secured="",support=ident+"_rack",
                position=source,rotation=flat,seat=table(i),seat_rotation=flat,
                receiver="cup_tools",receiver_support=ident+"_bed",points=points)


def build(chest,steps,trip):
    pages = [p for p in chest["order"] if p["sub"]=="sockets" and p["unit"]==[1]][18:21]
    chapter = []
    defs,parents,supports = {},[],{}
    for i,ident in enumerate(HALVES):
        crane = route(i)
        root = pages[0]["slots"][2*i]
        slots = {root:dict(accepts="ch-841", label="Ring half", pose_source=root, requires=[])}
        slots[root]["collision_shapes"] = curved([(.08,.135,.336,.48),(.135,.20,.303,.48),
                                                     (.20,.26,.25,.48)], [0,0,0])
        manual = []
        before = [root]
        for n,(name,goal) in enumerate(GOALS):
            page = pages[n]
            split = len(page["slots"])//2
            group = page["slots"][i*split:(i+1)*split]
            pieces = group[1:] if not n else group
            rows = trip(ident) if not n else []
            for kind,lot in groupby(pieces,lambda uid:chest["sources"][uid]["family"].lower()):
                lot = list(lot)
                for uid in lot:
                    label = chest["parts"][kind]["title"]
                    slot = dict(accepts=kind,label=label,pose_source=uid,requires=before)
                    if kind=="ch-842":
                        slot["target"] = local(0,.055,.17)
                        centre = [a-b for a,b in zip(chest["sources"][uid]["position"],chest["sources"][root]["position"])]
                        slot["collision_shapes"] = curved([(.08,.16,.303,.356),(.16,.224,.262,.328)],centre)
                    if n==1:
                        # The wrench comes in along the open joint face.
                        a = .43 if kind!="h-08020" else (.348 if uid==lot[0] else -.348)
                        slot["target"] = local(a,-.040,.11 if kind=="h-08020" else .17)
                    if n==2:
                        slot["target"] = local(0,.252,.257)
                    slots[uid] = slot
                rows.append(dict(op="fit",slots=lot))
                before = lot
            title = name+" "+str(i+1)
            extra = dict(machine_scope={"service_crane":{"task":ident}}) if not n else {}
            manual.append(dict(title=title,goal=goal,slots=pieces,objectives=rows,view="components",
                               diagram_views=[dict(title=title,sources=group,context=[] if not n else [root],
                                                   direction=[1,.25,-.6],up=[0,0,-1],offsets={})],**extra))
        defs[ident] = dict(title="Ring half",root_slot=root,frame_source=root,carry_class="equipment",
                           work_locations=["support:"+ident+"_bed"],slots=slots,manual=manual,
                           milestones={"ready": list(slots), "lined":[root,manual[0]["slots"][0]]})
        parents.append(dict(id=ident,definition=ident,label="Ring half",base=root,location="support:"+crane["support"],
                            home=crane["position"],rotation_degrees=crane["rotation"]))
        for support in (crane["support"],crane["receiver_support"]):
            supports[support] = dict(assemblies=[ident],assembly_ids=[ident])
    for n in range(len(GOALS)):
        chapter.extend([[ident,n] for ident in HALVES])
    steps[STAGE]=[TITLE,chapter]
    return defs,parents,supports


def proof_routes(ball):
    """Re-use the original eyes. Translate the flat halves by their common
    bore centre, keeping the open side facing the ball on the way down."""
    for i, command in enumerate(("lower_first", "lower_second")):
        half = route(i)
        sign = 1 if i else -1
        half.update(task="trial_"+command, position=half["seat"], support=half["receiver_support"],
                    receiver_support=HALVES[i]+"_rim", trial=command,
                    seat=[round(-.238482+sign*.039018,6),1.46735,round(6.03+sign*.169984,6)])
        yield half
    # The bowl bears the ball throughout. There is no free flight.
    yield dict(ball, task="trial_pull", trial="hook_ball", position=ball["seat"],
               support=ball["receiver_support"], receiver_support=ball["support"], seat=[ball["seat"][0],1.30235,ball["seat"][2]])
