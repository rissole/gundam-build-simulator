"""Prepared core, captured guides and the two-ended rear delivery contract."""
import math


def r(value):return round(value,4)


def extend(trial, chest, layout, diagram):
    sources=trial["sources"];context=[];dock=[]
    def box(at,size):return dict(shape="box",center=at,size=size)
    def tube(at,r,inside,length):return dict(shape="tube",center=at,outer=r,inner=inside,length=length,axis=[0,0,1])
    def add(uid,at,shapes,owner=context,rotation=(0,0,0),motion=None):
        sources[uid]=dict(family=uid.split("__")[0],position=at,rotation_degrees=list(rotation),primitives=shapes)
        if motion is not None:sources[uid]["motion_shapes"]=motion
        owner.append(uid)
    def proxy(at,size):return dict(type="box",position=at,size=size)
    add("PC-BODY__001",[0,0,0],[tube([0,0,.23],.42,0,1.6),tube([0,0,-.61],.09,0,.08),box([.095,0,-.61],[.03,.04,.08])],motion=[
        dict(type="cylinder",radius=.42,height=1.6,position=[0,0,.23],rotation_degrees=[90,0,0]),
        dict(type="cylinder",radius=.09,height=.08,position=[0,0,-.61],rotation_degrees=[90,0,0]),proxy([.095,0,-.61],[.03,.04,.08])])
    # The lower two flange notches pass the diagonal guide rails, the upper two
    # take the crane yoke's fingers. The center disc stops inside those channels;
    # four annular sectors leave the mouths.
    flange=[tube([0,0,1.085],.42,0,.11)]
    proxies=[dict(type="cylinder",radius=.42,height=.109,position=[0,0,1.085],rotation_degrees=[90,0,0])]
    for start,end in [(-38,38),(52,128),(142,218),(232,308)]:
        holes=[]
        for angle in [0,90,180,270]:
            if start<angle<end:holes.append([.445*math.cos(math.radians(angle)),.445*math.sin(math.radians(angle)),.0085])
        flange.append(dict(shape="ring_plate",center=[0,0,1.085],outer=.47,inner=.42,length=.11,axis=[0,0,1],start_degrees=start,end_degrees=end,holes=holes))
        # Convex sectors retain the notches during moving collision queries.
        count=math.ceil((end-start)/5)
        for i in range(count):
            a=math.radians(start+(end-start)*i/count);b=math.radians(start+(end-start)*(i+1)/count)
            vertices=[[q*math.cos(t),-q*math.sin(t),z] for z in [1.0305,1.1395] for q,t in [(.42,a),(.47,a),(.47,b),(.42,b)]]
            proxies.append(dict(type="convex",points=vertices))
    add("PC-FLANGE__001",[0,0,0],flange,motion=proxies)
    for side,width in [(-1,.04),(1,.06)]:
        angle=135 if side<0 else -135
        # Integral T keys and captured channels: narrow neck, broader head,
        # different widths. Their undersides/side lips establish guide capture.
        keys=[box([0,.424,.23],[.020,.028,1.60]),box([0,.441,.23],[width,.012,1.60])]
        add(f"PC-KEY__{1 if side<0 else 2:03}",[0,0,0],keys,rotation=[0,0,angle],motion=[proxy(p["center"],p["size"]) for p in keys])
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
    # The crane bridge's shoes sit on two pads across the top of the drum. The
    # rear has none: the crane's yoke hooks the flange's upper notches.
    pads=[(-54,-39),(-141,-126)]   # drawn plates count their degrees clockwise from +x
    add("PC-LIFT__001",[0,0,0],[dict(shape="ring_plate",center=[0,0,-.15],outer=.455,inner=.42,length=.20,axis=[0,0,1],start_degrees=a,end_degrees=b) for a,b in pads],
        motion=[dict(type="convex",points=[[r(q*math.cos(math.radians(t))),r(-q*math.sin(math.radians(t))),z] for z in [-.25,-.05] for q in [.42,.455] for t in [a,b]]) for a,b in pads])
    bolts=[]
    for i,(x,y) in enumerate([(-.445,0),(.445,0),(0,-.445),(0,.445)],1):
        uid=f"PC-H16-CAPTIVE__{i:03}"
        add(uid,[x,y,1.15],[tube([0,0,-.055],.008,0,.11),tube([0,0,0],.012,0,.02)],owner=[])
        bolts.append(dict(source=uid,position=[x,y,1.16]))
    chest["context_sources"]+=dock
    core=dict(title="Prepared power core",carry_class="equipment",bounds=[.94,.94,1.81],work_locations=["support","parent"],interaction="components",
        context_sources=context,slots={},supplied_milestones=["prepared","built"],milestones={"prepared":[],"built":[]},manual=[dict(title="Prepared core cartridge",view="overview",slots=[],
        body="Supplied with its keyed rails and captive bolts. The chest manual covers mounting it.")])
    trial["parents"].append(dict(id="core",definition="core",label=core["title"],location="support:core_store",home=layout["workshop"]["core_storage"]["position"]))
    for name in ["core_store","core_guide"]:trial["supports"][name]=dict(assemblies=["core"],assembly_ids=["core"])
    for name in ["bulky_fixture","crane_rigging"]:
        trial["supports"][name]["assemblies"].append("core");trial["supports"][name]["assembly_ids"].append("core")
    chest["slots"]["core"]=dict(assembly="core",milestone="prepared",requires=[],label=core["title"],pose_source="CH-CORE-DOCK__001",snap_position=[0,.65,0],
        support_required=True,source_supports=["core_guide"],undo_requires_support="core_guide",access_policy="mounted",secured_equipment="core_guide")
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
    chest["manual"] += [dict(title="Bring the core to the heavy module rig", view="components", slots=[],
        goal="Fit the matching inserts, then crane it onto the rig.",
        # The shell's first page has usually fitted them.
        objectives=[dict(operate(rig, "template:core"), hide_when_met=True)] + crane_to("core_store") + park()),
        dict(title="Deliver and guide the core", view="components", slots=["core"],
        goal="Crane the core into the chest's rear dock.",
        # Hidden unless the clamps were left over the core: then they come first.
        objectives=[dict(operate("core_clamps", "clear"), hide_when_met=True)] + crane_to("core") + [operate(guide, "next:capture"),
            dict(op="detach", machine=crane, point="core_front"),
            dict(op="seat", slot="core", via=dict(machine=guide, command="next:seat"))],
        note=dict(at=8, text="Use an exit-side rope from the right lift's ROPE ACCESS stop."),
        diagram_views=[diagram("Core and captured guides", context, dock, offsets={uid: [0, .65, 0] for uid in context})]),
        dict(title="Retain and connect the core", view="components", slots=[],
        goal="Bolt the core in and connect it.",
        objectives=[operate(guide, "secure_bolts"), operate(guide, "connection")] + park())]
    trial["robot"]["playable_slots"]["chest"]=["core"]
    trial["robot"]["controlled_mount_slots"].append("chest.core")
    # An unsecured core keeps the chest's rear work area open; a seated
    # backpack covers it (author_backpack.py).
    trial["equipment"]["core_guide"]=dict(owner="chest",uid="core",slot="core",support="core_guide",travel=2.20,capture=.85,
        requires=[dict(milestone="pelvis:chest_secured",error="Retain the chest on the gantry with both waist lock pins in before core delivery.")],
        clear_zones=[dict(zone="chest_rear_work",error="Remove the backpack before working on the core.")],
        claims=[dict(zone="chest_rear_work",**{"while":"unsecured"})],
        panel=[1.9,-.30,1.80],seat=[0,.65,0],bolts=bolts,connection=[.50,.88,1.16],isolation=[-.50,.88,1.16],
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
    return core
