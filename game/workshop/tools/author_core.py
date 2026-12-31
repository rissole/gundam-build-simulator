"""Power core, captured guides and the two-ended rear delivery contract."""
import json
import math
from pathlib import Path

ASSETS = Path(__file__).resolve().parent.parent / "assets"
TRAVEL, CAPTURE = 2.20, .85  # the guide's whole way in, and its first stop


def r(value):return round(value,4)


def mounted_shapes():
    """Closed drum. The lower notches clear the guides, the upper two the yoke."""
    def cylinder(radius, z, height):
        return dict(type="cylinder",radius=radius,height=height,position=[0,0,z],rotation_degrees=[90,0,0])
    shapes=[cylinder(.42,.23,1.6), cylinder(.09,-.61,.08),
            dict(type="box",position=[.095,0,-.61],size=[.03,.04,.08]),
            cylinder(.42,1.085,.109)]
    for start,end in [(-38,38),(52,128),(142,218),(232,308)]:
        # Convex sectors retain the notches during moving collision queries.
        count=math.ceil((end-start)/5)
        for i in range(count):
            a=math.radians(start+(end-start)*i/count);b=math.radians(start+(end-start)*(i+1)/count)
            vertices=[[q*math.cos(t),-q*math.sin(t),z] for z in [1.0305,1.1395] for q,t in [(.42,a),(.47,a),(.47,b),(.42,b)]]
            shapes.append(dict(type="convex",points=vertices))
    for angle,width in [(135,.04),(-135,.06)]:
        for radius,size in [(.424,[.020,.028,1.60]),(.441,[width,.012,1.60])]:
            shapes.append(dict(type="box",rotation_degrees=[0,0,angle],size=size,
                               position=[-radius*math.sin(math.radians(angle)),radius*math.cos(math.radians(angle)),.23]))
    for a,b in [(-54,-39),(-141,-126)]:
        shapes.append(dict(type="convex",points=[[r(q*math.cos(math.radians(t))),r(-q*math.sin(math.radians(t))),z]
                                                for z in [-.25,-.05] for q in [.42,.455] for t in [a,b]]))
    # The door furniture projects another 120 mm beyond the former bolt heads.
    shapes += [cylinder(.36,1.175,.07),cylinder(.075,1.245,.07),
               dict(type="box",position=[.212,-.088,1.243],rotation_degrees=[0,0,-22.5],size=[.38,.062,.074]),
               dict(type="box",position=[-.42,0,1.16],size=[.025,.34,.04])]
    return shapes


def extend(trial, chest, layout, diagram):
    sources=trial["sources"];dock=[]
    def box(at,size):return dict(shape="box",center=at,size=size)
    def add(uid,at,shapes,owner,rotation=(0,0,0)):
        sources[uid]=dict(family=uid.split("__")[0],position=at,rotation_degrees=list(rotation),primitives=shapes)
        owner.append(uid)
    for side,width in [(-1,.04),(1,.06)]:
        angle=135 if side<0 else -135
        channels=[box([0,.460,.275],[width+.038,.020,1.65])]
        for sign in [-1,1]:
            channels += [box([sign*(width/2+.010),.441,.275],[.012,.026,1.65]),
                         box([sign*(.014+(width/2-.014)/2),.428,.275],[width/2-.014,.008,1.65])]
        add(f"CH-CORE-GUIDE__{1 if side<0 else 2:03}",[0,.65,0],channels,dock,[0,0,angle])
    # Continuous receiving ring with relief for both guide channels and the
    # permanent upper lifting pads. Cardinal bolt bosses remain uninterrupted;
    # side webs bulge to R.55 while upper/lower cardinal bounds stay at R.50.
    dock_ring=[]
    for start,end,inner,outer in [(-65,-55,.425,.55),(-55,-35,.495,.55),(-35,38,.425,.55),
        (38,52,.477,.55),(52,65,.425,.55),(65,115,.425,.50),(115,128,.425,.55),
        (128,142,.477,.55),(142,215,.425,.55),(215,235,.495,.55),(235,245,.425,.55),(245,295,.425,.50)]:
        holes=[[.445*math.cos(math.radians(a)),.445*math.sin(math.radians(a)),.0085] for a in [0,90,180,270] if start<a<end]
        dock_ring.append(dict(shape="ring_plate",center=[0,0,.99],outer=outer,inner=inner,length=.08,axis=[0,0,1],start_degrees=start,end_degrees=end,holes=holes))
    add("CH-CORE-DOCK__001",[0,.65,0],dock_ring+[
        dict(shape="ring_plate",center=[0,0,-.65],outer=.14,inner=.095,length=.14,axis=[0,0,1],start_degrees=17,end_degrees=343),
        dict(shape="ring_plate",center=[0,0,-.65],outer=.14,inner=.115,length=.14,axis=[0,0,1],start_degrees=343,end_degrees=377),box([0,-.49,-.65],[1.08,.035,.14])]+
        [box([x,-.25,.99],[.045,.50,.08]) for x in [-.53,.53]],dock)
    chest["context_sources"]+=dock
    trial["supports"]["core_guide"]=dict(assemblies=["power_core"],assembly_ids=["power_core"])
    trial["supports"]["crane_rigging"]["assemblies"].append("power_core")
    trial["supports"]["crane_rigging"]["assembly_ids"].append("power_core")
    chest["slots"]["core"]=dict(assembly="power_core",milestone="built",requires=[],label="Power core",pose_source="CH-CORE-DOCK__001",snap_position=[0,.65,0],
        support_required=True,source_supports=["core_guide"],access_policy="mounted",secured_equipment="core_guide")
    chest["milestones"]["core_seated"]=["core"]
    crane, rig, guide = "service_crane", "module_supports", "core_guide"
    def operate(machine, command, task=None):
        record = dict(op="operate", machine=machine, command=command)
        if task is not None: record["task"] = task
        return record
    def crane_to(task):
        return [operate(crane, "pickup", task), operate(crane, "down"), dict(op="connect", machine=crane),
                operate(crane, "up"), operate(crane, "go:receiver", task), operate(crane, "down")]
    def park():
        # The magnetic connectors release themselves once the load is retained.
        return [operate(crane, "up")]
    chest["manual"] += [dict(title="Deliver and guide the core", view="components", slots=["core"],
        goal="Crane the core into the chest's rear dock.",
        # Hidden unless the clamps were left over the core: then they come first.
        objectives=[dict(operate("core_clamps", "clear"), hide_when_met=True)] + crane_to("core") + [operate(guide, "next:capture"),
            dict(op="detach", machine=crane, point="core_front"),
            dict(op="seat", slot="core", via=dict(machine=guide, command="next:seat"))],
        note=dict(at=8, text="Use an exit-side rope from the right lift's ROPE ACCESS stop."),
        diagram_views=[diagram("Core dock", dock, [])]),
        dict(title="Retain and connect the core", view="components", slots=[],
        goal="Bolt the core in and connect it.",
        objectives=[operate(guide, "secure_bolts"), operate(guide, "connection")] + park())]
    trial["robot"]["playable_slots"]["chest"]=["core"]
    trial["robot"]["controlled_mount_slots"].append("chest.core")
    # An unsecured core keeps the chest's rear work area open; a seated
    # backpack covers it (author_backpack.py).
    trial["equipment"]["core_guide"]=dict(owner="chest",uid="power_core",crane_task="core",slot="core",support="core_guide",travel=TRAVEL,capture=CAPTURE,
        requires=[dict(milestone="pelvis:chest_secured",error="Secure the chest")],
        passes=json.loads((ASSETS/"power-core/core-passage.json").read_text())["passes"],
        clear_zones=[dict(zone="chest_rear_work",error="Blocked by the backpack")],
        claims=[dict(zone="chest_rear_work",**{"while":"unsecured"})],
        panel=[1.9,-.30,1.80],seat=[0,.65,0],connection=[.50,.88,1.16],isolation=[-.50,.88,1.16],
        front_point="core_front",aft_point="core_aft",rig=dict(full_center=[0,1.75,.60],aft_center=[0,1.39,1.35],
            full_size=[.28,.18,1.64],aft_size=[.28,.18,.34],full_anchors=[[0,0,-.65],[0,0,.65]],aft_anchors=[[0,0,-.08],[0,0,0]],
            contacts=[[0,.58,-.15],[0,.545,1.245]],overhead_y=23,stow_drop=.55),
        # The crane's two ends (models/rigs/core): solids of the bridge over the
        # front pads and of the yoke behind the flange, each with its turn about
        # the core's axis. The yoke hangs `back` behind the flange, then slides on.
        bridge=dict(position=[0,.58,-.15],handle=[.42,.32,-.15],shapes=[
            dict(at=[0,.58,-.15],size=[.70,.06,.04]),dict(at=[-.31,.45,-.15],size=[.06,.20,.04]),
            dict(at=[.31,.45,-.15],size=[.06,.20,.04]),dict(at=[.42,.32,-.15],size=[.12,.06,.04])]+
            [dict(at=[x*.3318,.3432,-.12],size=[.022,.10,.10],turn=x*47) for x in [-1,1]]),
        yoke=dict(position=[0,.545,1.245],back=.14,shapes=[dict(at=[0,.545,1.245],size=[.12,.12,.09])]+
            [dict(at=[r(.445*math.cos(t)),r(.445*math.sin(t)),1.10],size=[.042,.099,.12],turn=d) for d in [45,135] for t in [math.radians(d)]]+
            [dict(at=[r(.462*math.cos(t)),r(.462*math.sin(t)),1.18],size=[.076,.103,.04],turn=d) for d in [45,135] for t in [math.radians(d)]]+
            [dict(at=[r(.545*math.cos(t)),r(.545*math.sin(t)),1.18],size=[.09,.164,.04],turn=d) for d in [47.16,64.28,81.4,98.6,115.72,132.84] for t in [math.radians(d)]]))
