"""Chamber screw and wedge rings at Workbench 4, and the two chambers on the low bed.
Run after author_booster_parts.py."""
import argparse
import json
import math
import re
import struct
import sys
from collections import defaultdict
from itertools import product

sys.dont_write_bytecode = True
import chamber_storage
from author_core_parts import act, mul, flip, about, from_quaternion
from author_pump import HERE, ROOT, ASSETS, OUT, SHARED, text
from glb_io import read, refinish, subset

# Both seats are in the wedge frame, including the left unit's nine-hole
# offset. Only turn them into the engine frame when mating to the flare.
LEVEL = from_quaternion([.0075085, .0970332, -.0767842, .9922864])
PIVOT = [-.01379301044, -2.07269506809, -.00272361296]
# The left wedge's frame in its engine's: nine screw holes round (booster-rest.json, checked in chamber()).
LEFT = about(1,202.5)
TITLE = "Booster chamber rings"
CHAMBERS = "Booster chambers"
INJECTORS = "Booster injectors"
CASING = "Booster air casing"
PIPES = "Booster engine pipes"
VALVE = "Booster main valve"
OVER = "Booster turnover"
SECOND = "Second booster chamber"
# The flares' solids by height on the engine axis: [from, to, radius, radius at the top].
FLARE = [(-1.935,-1.90,.478,.478), (-1.90,-1.73,.385,.362), (-1.73,-1.54,.338,.264),
         (-1.54,-1.365,.264,.171), (-1.365,-1.345,.285,.285)]
# K.Steel and K.Frame mirror the dark hall and read as black up close. These show their own colour, there and on
# the shelf, as the calf engine's bright works and its lighter castings do (author_leg_engine.py).
BRIGHT = {**{n: {"K.Steel": "K.Machined"} for n in ("BP-151", "BP-160", "BP-164", "BP-165", "BP-172", "BP-173")},
          **{n: {"K.Frame": "K.Cast"} for n in ("BP-157", "BP-159", "BP-161", "BP-162", "BP-177")}}


def hook_up(command, task):
    """The row that ends a crane trip: a ring's screws go in once the hook is up and away, and a
    chamber put down is done with then."""
    return dict(op="operate",machine="chamber_frames",command=command,task=task,
                completed_by=dict(machine="chamber_frames",owner="@self",turned=command))


def vec(v):
    return [round(x, 7) for x in v]


def angles(m):
    # Godot YXZ in degrees
    y, z = math.atan2(m[0][2], m[2][2]), math.atan2(m[1][0], m[1][1])
    result = vec(map(math.degrees, (math.asin(-m[1][2]), y, z)))
    x, y, z = result
    check = mul(mul(about(1, y), about(0, x)), about(2, z))
    assert max(math.dist(a,b) for a,b in zip(m,check)) < .000001
    return result


def minus(a,b):
    return [x-y for x,y in zip(a,b)]


def level(source):
    return act(LEVEL, minus(source["position"], PIVOT)), mul(LEVEL, from_quaternion(source["quaternion"]))


def clip(points, distance):
    result = []
    if not points:
        return result
    a, u = points[-1], distance(points[-1])
    for b in points:
        v = distance(b)
        if (u >= 0) != (v >= 0):
            result.append([x+(y-x)*u/(u-v) for x,y in zip(a,b)])
        if v >= 0:
            result.append(b)
        a, u = b, v
    return result


def triangles(reg, source):
    data, binary = read(ROOT / reg["models"][source["model"]])
    node = next(n for n in data["nodes"] if n["name"] == source["node"])
    centre, rotation = level(source)
    def rows(index, fmt):
        entry = data["accessors"][index]
        view = data["bufferViews"][entry["bufferView"]]
        start = view.get("byteOffset",0) + entry.get("byteOffset",0)
        stride = view.get("byteStride", struct.calcsize(fmt))
        return [struct.unpack_from(fmt,binary,start+i*stride) for i in range(entry["count"])]
    for p in data["meshes"][node["mesh"]]["primitives"]:
        points = [[v+c for v,c in zip(act(rotation,point),centre)] for point in rows(p["attributes"]["POSITION"],"<3f")]
        fmt = {5123:"<H",5125:"<I"}[data["accessors"][p["indices"]]["componentType"]]
        order = iter(rows(p["indices"], fmt))
        for a,b,c in zip(order,order,order):
            yield points[a[0]], points[b[0]], points[c[0]]


def sectors(reg, source):
    """Clip the mesh to 18 degree sectors, split the high face of the
    wedge and bound each piece in its radial frame (WB4). Keep the bore open."""
    centre, rotation = level(source)
    faces = list(triangles(reg, source))
    solids = []
    tangent = math.tan(math.radians(9))
    for angle in range(9,360,18):
        frame = about(1,angle)
        inverse = flip(frame)
        polygons = []
        for triangle in faces:
            points = [act(inverse, [x+.018,y,z]) for x,y,z in triangle]
            points = clip(points, lambda p:p[0]*tangent+p[2])
            points = clip(points, lambda p:p[0]*tangent-p[2])
            if points:
                polygons.append(points)
        split = source["family"]=="BP-156" and 135<=angle<=225
        for sign in [-1,1] if split else [0]:
            kept = [point for poly in polygons for point in (clip(poly, lambda p:sign*(p[1]-.123)) if sign else poly)]
            spans = [(min(column)-.00025,max(column)+.00025) for column in zip(*kept)]
            assert max(math.dist(act(frame, v), [.018,0,0]) for v in product(*spans)) < .55
            mid = minus(act(frame,[sum(span)/2 for span in spans]), [.018,0,0])
            solids.append(dict(type="box", size=vec(b-a for a,b in spans),
                               position=vec(act(flip(rotation), minus(mid,centre))),
                               rotation_degrees=angles(mul(flip(rotation), frame))))
    return solids


def ring(reg, unit, pages, profiles):
    name, task = "booster_ring_"+str(unit), "wedge_"+str(unit)
    ids = [slot for page in pages for slot in page["slots"]]
    groups = defaultdict(list)
    for uid in ids:
        groups[reg["sources"][uid]["seat"]].append(uid)
    root, wedge = ids[0], ids[8]
    assert len(set(ids)) == 13 and groups["BP-156"] == [wedge]
    requires = {"BP-151":[], "BP-152":["BP-151"], "BP-153":["BP-152"], "BP-154":["BP-153"],
                "H-06016@catch":["BP-154"], "BP-155":["H-06016@catch"], "D-10030":["BP-151"],
                "BP-156":["D-10030","BP-155"], "H-12035@track":["BP-156"]}
    slots = {}
    for uid in ids:
        s = reg["sources"][uid]
        kind = reg["shared_kinds"].get(s["family"],s["family"].lower())
        position, rotation = level(s)
        label = SHARED[kind] if kind in SHARED else reg["parts"][kind]["title"]
        spec = dict(accepts=kind,label=label,pose_source=uid,
                    requires=[sid for key in requires[s["seat"]] for sid in groups[key]],
                    snap_position=vec(position), snap_rotation_degrees=angles(rotation),
                    collision_shapes=profiles.get(s["family"],[]))
        if uid == wedge:
            spec.update(support_required=True,source_supports=["crane_rigging"])
        slots[uid] = spec

    def fit(key):
        return dict(op="fit",slots=groups[key])

    def test(work):
        return dict(op="operate",machine="ring_catch",command=work,
                    completed_by=dict(machine="ring_catch", owner="@self", turned=work))

    done = dict(machine="service_crane", task=task, phase="released")
    def ride(command):
        return dict(op="operate", machine="service_crane",command="ride_"+command,task=task,completed_by=done)

    first = ("Hang the screw ring on stand G. Fit the catch, pull the knob and press in the dowel."
             if unit==1 else "Hang the screw ring on stand H. Swap in a tested catch, or build it again.")
    catch = [fit(key) for key in ["BP-152","BP-153","BP-154","H-06016@catch","BP-155"]]
    catch += [test("pull"),fit("D-10030")]
    trip = [test("level"),ride("call"),ride("pickup"),ride("engage"),ride("carry"),
            dict(op="seat",slot=wedge,task=task,via=dict(machine="service_crane",command="ride_seat"),
                 requires_state=dict(machine="service_crane",task=task,phase="arrived"),completed_by=done),
            ride("release"),hook_up("away",task),fit("H-12035@track")]
    diagram = dict(up=[0,1,0],context_padding=.04)
    outward = [.80,.12,-.58]
    offsets = {sid:vec(d*k for d in outward) for k,sid in zip((.065,.115,.165,.215,.215,.270),ids[1:7])}
    manual = [
        dict(title="Screw ring",goal=first,slots=ids[1:8],view="components",objectives=catch,
             diagram_views=[dict(title="Screw ring",sources=ids[:8],context=[],direction=[1,.6,.3],offsets=offsets,**diagram)]),
        dict(title="Wedge ring",goal="Seat the wedge ring on the dowel. Lift the crane clear and drive the four screws.",
             slots=ids[8:],view="components",objectives=trip,machine_scope=dict(service_crane=dict(task=task)),
             completed_by=dict(all=[dict(owner=name,slot=wedge),done,test("level")["completed_by"]]),
             diagram_views=[dict(title="Wedge ring",sources=ids[8:],context=ids[:8],direction=[.30,1,.4],
                                 offsets={sid:[0,.12,0] for sid in ids[9:]},**diagram)])]
    build = dict(id=name,definition=name,label="Chamber rings",base=root,home=[0,0,0],home_rotation_degrees=[0,0,0],
                 home_shelf=True,home_forward=.19*(2-unit))
    if unit == 2:
        build["behind"] = "booster_ring_1"
    assembly = dict(title=build["label"],carry_class="two_hand",interaction="components",
                    root_slot=root,frame_source=root,work_locations=["station"],only_station="prep"+str(8+unit),crane_when_ready=True,own_bench="Workbench 4",
                    milestones=dict(pilot=ids[:8],ready=ids),slots=slots,manual=manual,
                    station_hold=dict(rotation_degrees=[90,0,0],position=[0,0,0]),handling=dict(distance=1.1),
                    ring_catch=dict(groups=groups,task=task))
    return build,assembly


# What goes into a chamber with its round seals already on: page, build, first piece, seals from the
# far end in, and the seals' page.
LINED = {
    "c5": ("jacket", "BP-162", "OR-410", "Jacket seals", "Stand the cooling jacket upside down on the low bed. Stretch both round seals into its grooves."),
    "c6": ("liner", "BP-163", "OR-327@liner", "Liner seal", "Stand the copper liner upside down on the low bed. Stretch the round seal into its groove."),
}


def chamber_solids(family, height):
    """Round solids for the pieces round the flare's axis, open where the piece is. The fuel
    ring's stays inside its screws' pockets, so a hand and an eye reach their heads."""
    def ring(low, high, radius, far, bore=None, bore_far=None):
        solid = dict(type="ring",radius=radius,far=far,height=round(high-low,4),position=[0,round((low+high)/2-height,5),0])
        if bore is not None:
            solid["bore"] = bore
        if bore_far is not None:
            solid["bore_far"] = bore_far
        return solid
    if family=="BP-157":
        return [ring(*band) for band in FLARE]
    if family=="BP-159":
        return [ring(-1.345,-1.2375,.256,.256,.205)]
    if family=="BP-161":
        return [ring(-1.765,-1.735,.5,.5,.462)]
    # These two nest in the fuel ring and in each other. A few millimetres slimmer than drawn, they
    # go in past one another.
    if family=="BP-162":
        return [ring(-1.3435,-1.245,.203,.203,.168), ring(-1.245,-1.145,.197,.256,.193,.252),
                ring(-1.145,-1.0895,.310,.310,.267), ring(-1.0895,-1.0815,.310,.310,.2735)]
    if family=="BP-163":
        return [ring(-1.3435,-1.29,.157,.157,.148), ring(-1.29,-1.12,.157,.256,.148,.247),
                ring(-1.12,-1.0885,.256,.256,.247), ring(-1.0875,-1.0805,.2705,.2705,.247)]
    # The swirler's two rings, the plate in the inner one and the cover over it, slimmer in the same way.
    if family=="BP-164":
        return [ring(-1.0795,-1.055,.2945,.2945,.2525)]
    if family=="BP-165":
        return [ring(-1.0795,-1.0765,.1845,.1845,.1635), ring(-1.0765,-1.045,.1845,.1845,.171)]
    if family=="BP-167":
        return [ring(-1.0755,-1.060,.1685,.1685)]
    if family=="BP-169":
        return [ring(-1.0595,-1.045,.168,.168,.151), ring(-1.0445,-1.035,.1845,.1845,.151),
                ring(-1.035,-.998,.168,.168,.151), ring(-.998,-.990,.168,.168)]
    # The casing slides over the swirler. The band's halves are open arcs.
    if family=="BP-171":
        return [ring(-1.0795,-1.055,.3,.3,.2965), ring(-1.055,-.975,.3,.3,.291), ring(-.975,-.960,.345,.345,.291)]
    if family=="BP-172":
        return [dict(type="box",size=[.012,.030,.150],position=vec([.312*math.cos(a),0,.1605-.312*math.sin(a)]),rotation_degrees=[0,round(math.degrees(a),3),0])
                for a in (math.radians(15+30*i) for i in range(6))]
    if family=="BP-177":
        return [ring(-.960,-.930,.42,.42,.300)]
    return []


def valve_solids(family):
    """The main valve's body and its actuator, a little slimmer than drawn, the body's bore open: it
    stands on the fuel elbow, its actuator towards the engine's axis at 45 degrees."""
    turned = dict(rotation_degrees=[0,45,0])
    along = lambda out,up,centre:vec([(centre+out)*math.sqrt(.5),up,-(centre+out)*math.sqrt(.5)])
    if family=="BP-185":
        ring = lambda low,high,radius,bore:dict(type="ring",radius=radius,far=radius,bore=bore,height=round(high-low,4),position=along(0,(low+high)/2-.006,.01146))
        return [ring(-.038,-.020,.044,.0345),ring(-.020,.038,.044,.0296),ring(.038,.050,.075,.0296),
                dict(type="box",size=[.026,.036,.080],position=along(-.0455,-.006,.01146),**turned)]
    if family=="BP-189":
        return [dict(type="box",size=[.006,.040,.080],position=along(.0416,0,0),**turned),dict(type="box",size=[.094,.050,.050],position=along(-.0100,0,0),**turned)]
    return []


# The runs of the elbows and the two pipes, on the engine's radius at their bearing: [bearing, radius, height] each.
RUNS = {"BP-174": [(45,.2546,-.975),(45,.2546,-1.02),(45,.300,-1.02)], "BP-175": [(225,.2546,-.91),(225,.2546,-1.02),(225,.300,-1.02)],
        "BP-180": [(45,.350,-1.03),(45,.350,-1.09),(45,.328,-1.17),(45,.328,-1.278)],
        "BP-181": [(225,.350,-1.03),(225,.350,-1.065),(214,.346,-1.135),(210,.332,-1.18)]}


def run_boxes(family, position):
    """A bent pipe's solids: a box along each stretch, a little slimmer than drawn."""
    points = [[r*math.cos(math.radians(a)),h,-r*math.sin(math.radians(a))] for a,r,h in RUNS[family]]
    solids = []
    for a, b in zip(points,points[1:]):
        way = minus(b,a)
        flat = math.hypot(way[0],way[2])
        turned = mul(about(1,math.degrees(math.atan2(way[0],way[2]))),about(0,math.degrees(math.atan2(flat,way[1]))))
        assert abs(sum(p*q for p,q in zip(act(turned,[0,1,0]),way))-math.hypot(flat,way[1])) < .0001
        solids.append(dict(type="box",size=[.044,round(math.hypot(flat,way[1]),4),.044],
                           position=vec((p+q)/2-c for p,q,c in zip(a,b,position)),rotation_degrees=angles(turned)))
    return solids


def lined(reg, page):
    """The jacket or the liner of either chamber: one drawing, two copies. It stands upside down on
    the low bed, on its wide end, for its seals."""
    name, first, seal, title, goal = LINED[page["page"]]
    root = next(uid for uid in page["slots"] if reg["sources"][uid]["seat"]==first)
    seals = [uid for uid in page["slots"] if reg["sources"][uid]["seat"]==seal]
    seals.sort(key=lambda uid:-reg["sources"][uid]["position"][1])       # the one further from the foot goes on first
    centre = reg["sources"][root]["position"][1]
    slots = {}
    for uid, before in zip([root]+seals, [None,root]+seals):
        s = reg["sources"][uid]
        kind = s["family"].lower()
        slots[uid] = dict(accepts=kind,label=reg["parts"][kind]["title"],pose_source=uid,requires=[before] if before else [],
                          collision_shapes=chamber_solids(s["family"],s["position"][1]))
        if before:
            slots[uid]["target"] = [{"BP-162":.2065,"BP-163":.1655}[first],round(s["position"][1]+.002-centre,5),0]
    manual = [dict(title=title,goal=goal,slots=seals,view="components",objectives=[dict(op="fit",slots=seals)],
                   diagram_views=[dict(title=title,sources=[root]+seals,context=[],direction=[.7,-.75,1],up=[0,-1,0],   # whole and upside down: its grooves are at the end that is up
                                       offsets={uid:[0,round(-.175-.06*i-(reg["sources"][uid]["position"][1]-centre),4),0] for i,uid in enumerate(seals)},context_padding=.04)])]
    return name, dict(title=reg["parts"][first.lower()]["short_title"],carry_class="two_hand",interaction="components",root_slot=root,
                      frame_source=root,work_locations=["station"],only_station=chamber_storage.REST,milestones=dict(ready=[root]+seals),
                      station_hold=dict(rotation_degrees=[180,0,0],position=[0,0,0]),handling=dict(distance=1.1),slots=slots,manual=manual)


def swirler(reg, page):
    """The air swirler of either chamber: both rings lie flat on the low bed's deck, level as they are
    drawn, so that nobody has to hold the inner one until its first vanes are in."""
    outer, inside, *vanes = page["slots"]
    source = reg["sources"]
    assert [source[uid]["seat"] for uid in page["slots"]] == ["BP-164","BP-165"]+["BP-166"]*12
    centre = source[outer]["position"][1]
    slots = {}
    for uid in page["slots"]:
        s = source[uid]
        slots[uid] = dict(accepts=s["family"].lower(),label=reg["parts"][s["family"].lower()]["title"],pose_source=uid,
                          requires=[] if uid==outer else [outer] if uid==inside else [inside],
                          collision_shapes=chamber_solids(s["family"],s["position"][1]))
        if uid==inside:
            slots[uid]["target"] = [.178,round(-1.045-centre,5),0]
    foot = -1.080-centre
    offsets = {**{inside:[0,.10,0]},**{uid:[0,.20,0] for uid in vanes}}
    manual = [dict(title=page["title"],goal="Lay the outer ring flat on the low bed and the inner ring inside it. Drop the twelve vanes into their slots.",
                   slots=[inside]+vanes,view="components",objectives=[dict(op="fit",slots=[inside]),dict(op="fit",slots=vanes)],
                   diagram_views=[dict(title=page["title"],sources=page["slots"],context=[],direction=[.7,.75,1],up=[0,1,0],offsets=offsets,context_padding=.04)])]
    return dict(title="Air swirler",carry_class="two_hand",interaction="components",root_slot=outer,frame_source=outer,
                work_locations=["station"],only_station=chamber_storage.REST,milestones=dict(ready=page["slots"]),
                station_hold=dict(rotation_degrees=[0,0,0],position=[0,round(chamber_storage.DECK+.0005-chamber_storage.REST_Y-foot,5),0]),
                handling=dict(distance=1.1),slots=slots,manual=manual)


def crossover(reg, page):
    """One crossover pipe with its two round seals: it stands on its back on the low bed, both plugs up.
    All four are one drawing."""
    root = page["slots"][0]
    source = reg["sources"]
    x, height, z = source[root]["position"]
    inward = [-x/math.hypot(x,z),0,-z/math.hypot(x,z)]
    seals = [uid for uid in page["slots"] if source[uid]["seat"]=="OR-037" and x*source[uid]["position"][0]>0]
    assert [source[root]["seat"],len(seals)] == ["BP-173",2] and x < 0
    def local(radius, level):
        return vec([-inward[0]*radius-x,level-height,-inward[2]*radius-z])
    # The pipe's back and its two arms, a little slimmer than the pipe.
    turned = [0,round(math.degrees(math.atan2(inward[0],inward[2])),5),0]
    back = dict(type="box",size=[.034,.130,.034],position=local(.345,-1.069),rotation_degrees=turned)
    arms = [dict(type="box",size=[.030,.030,round(.330-tip,4)],position=local((.330+tip)/2,level),rotation_degrees=turned)
            for tip,level in ((.166,-1.02),(.299,-1.118))]
    slots = {root:dict(accepts="bp-173",label=reg["parts"]["bp-173"]["title"],pose_source=root,requires=[],collision_shapes=[back]+arms)}
    for uid in seals:
        # Aimed at past the plug's end, where the seal is rolled on.
        upper = source[uid]["position"][1] > height
        slots[uid] = dict(accepts="or-037",label=reg["parts"]["or-037"]["title"],pose_source=uid,requires=[root],collision_shapes=[],
                          target=local(.150 if upper else .283,-1.02 if upper else -1.118))
    # Turned so that both plugs point up.
    upright = mul(about(0,-90),about(1,-turned[1]))
    assert max(abs(a-b) for a,b in zip(act(upright,inward),[0,1,0])) < .0001
    outward = [-.07*v for v in inward]
    manual = [dict(title="Pipe seals",goal="Lay the crossover pipe on the low bed. Roll a round seal onto each plug.",slots=seals,view="components",
                   objectives=[dict(op="fit",slots=seals)],
                   # Drawn as it stands on the bed, seen from the bed's north side.
                   diagram_views=[dict(title="Pipe seals",sources=[root]+seals,context=[],direction=vec(act(flip(upright),[.55,.45,-1])),up=vec(inward),
                                       offsets={uid:vec(-v for v in outward) for uid in seals},context_padding=.04)])]
    return dict(title="Crossover pipe",carry_class="hand",interaction="components",root_slot=root,frame_source=root,
                work_locations=["station"],only_station=chamber_storage.PIPE_REST,milestones=dict(ready=[root]+seals),
                station_hold=dict(rotation_degrees=angles(upright),position=[0,0,0]),handling=dict(distance=.8),slots=slots,manual=manual)


def valve(reg, page):
    """The main valve of either chamber. Its body stands on the low bed, its mouth up: the spindle goes
    across the bore and the disc is screwed to it, then swung open by hand (scripts/chamber_valve.gd)."""
    seats = defaultdict(list)
    for uid in page["slots"]:
        seats[reg["sources"][uid]["seat"]].append(uid)
    (root,), (spindle,), (disc,), screws = [seats[key] for key in ("BP-185","BP-188","BP-187","H-06016@disc")]
    slots = {}
    for uid, before in [(root,None),(spindle,root),(disc,spindle)]+[(uid,disc) for uid in screws]:
        s = reg["sources"][uid]
        kind = reg["shared_kinds"].get(s["family"],s["family"].lower())
        slots[uid] = dict(accepts=kind,label=SHARED[kind] if kind in SHARED else reg["parts"][kind]["title"],pose_source=uid,
                          requires=[before] if before else [],collision_shapes=valve_solids(s["family"]))
        if before:
            slots[uid]["render"] = "separate"     # swung open by hand
    fit = lambda *sids:dict(op="fit",slots=list(sids))
    pivot = vec(minus(reg["sources"][disc]["position"],reg["sources"][root]["position"]))
    # Its spindle lies along the bed, so that the disc swings to and from the player.
    stood = about(1,-45)
    seen = lambda way:vec(act([list(row) for row in zip(*stood)],way))
    foot = -.988-reg["sources"][root]["position"][1]
    inward = [-math.sqrt(.5),0,math.sqrt(.5)]
    manual = [dict(title="Valve disc",goal="Stand the valve body on the low bed. Slide the spindle through, screw the disc to it and swing the disc open.",
                   slots=[spindle,disc]+screws,view="components",
                   objectives=[fit(spindle),fit(disc),fit(*screws),
                               dict(op="operate",machine="chamber_valve",command="open",completed_by=dict(machine="chamber_valve",owner="@self",turned="open"))],
                   diagram_views=[dict(title="Valve disc",sources=[root,spindle,disc]+screws,context=[],direction=seen([-.45,1.2,-1]),up=[0,1,0],
                                       offsets={spindle:vec(.12*v for v in inward),disc:[0,.10,0],**{uid:[0,.15,0] for uid in screws}},context_padding=.04)])]
    return dict(title="Main valve",carry_class="hand",interaction="components",root_slot=root,frame_source=root,
                work_locations=["station"],only_station=chamber_storage.PIPE_REST,milestones=dict(ready=[root,spindle,disc]+screws),
                station_hold=dict(rotation_degrees=angles(stood),position=[0,round(chamber_storage.DECK+.0005-chamber_storage.PIPE_Y-foot,5),0]),handling=dict(distance=.8),slots=slots,manual=manual,
                valve=dict(axis=vec([math.sqrt(.5),0,-math.sqrt(.5)]),pivot=pivot,turns=[spindle,disc]+screws,disc=disc,screws=screws))


def served(reg, unit, name, root, slots, shown, hung):
    """The turned chamber on the service bed (tools/engine_stands.py), and what is hung in its lower
    flanges there, from under it: the first engine's t12."""
    task = f"service_{unit}"
    done = dict(machine="service_crane",task=task,phase="released")
    ride = lambda command, **more:dict(op="operate",machine="service_crane",command="ride_"+command,task=task,completed_by=done,**more)
    shoes = dict(op="operate",machine="engine_bed",command="shoes",completed_by=dict(machine="engine_bed",owner="@self",turned="shoes"))
    away = dict(op="operate",machine="engine_head",command="served",task=task,completed_by=dict(machine="engine_head",owner="@self",turned="served"))
    before = list(slots)[-16:]
    *screws, nut, lead = hung
    assert [reg["sources"][uid]["family"] for uid in hung] == [*["BP-228"]*6,"BP-241","BP-229"]
    # Seen from below: a screw by its tip, the nut by its ear, the lead by its plug.
    aim = {**{uid:[0,.015,0] for uid in screws}, nut:[-.012,.008,.012]}
    for uid in hung:
        kind = reg["sources"][uid]["family"].lower()
        slots[uid] = dict(accepts=kind,label=reg["parts"][kind]["title"],pose_source=uid,requires=before)
        if uid in aim:
            slots[uid].update(target_offset=aim[uid],sight_depth=.03)
    slots[lead]["collision_shapes"] = []
    for uid in screws:
        slots[uid]["render"] = "separate"    # wound down once it stands on the pump (scripts/engine_frame.gd)
    # Drawn as it stands there, the second page from under it.
    def view(title, sources, context, direction, offsets):
        return [dict(title=title,sources=sources,context=context,direction=direction,up=[0,-1,0],offsets=offsets,context_padding=.04)]
    rings = [page for page in reg["order"] if page["sub"]=="chamber" and page["unit"]==unit and page["page"] in ("c1","c2")]
    whole = [uid for page in [*rings,*shown] for uid in page["slots"]]
    ports = [uid for page in shown[-4:-1] for uid in page["slots"]]
    return [dict(title="Service bed",goal="Take the crane and carry the finished chamber to the service bed. Push the shoes in under it before you release the magnets.",
                 slots=[],view="components",objectives=[ride(command) for command in ("call","pickup","engage","carry")]
                 +[ride("land",requires_state=dict(machine="service_crane",task=task,phase="arrived")),shoes,ride("release"),away],
                 machine_scope=dict(service_crane=dict(task=task)),completed_by=dict(all=[done,shoes["completed_by"],away["completed_by"]]),
                 diagram_views=view("Service bed",whole,[],[.7,-.45,1],{})),
            dict(title="Under the chamber",goal="Reach up from under the chamber. Hang six flange screws in its two ports, hook the clip nut on and plug in the actuator lead.",
                 slots=hung,view="components",objectives=[dict(op="fit",slots=screws),dict(op="fit",slots=[nut]),dict(op="fit",slots=[lead])],
                 diagram_views=view("Under the chamber",hung,ports,[.6,.8,-.7],{**{uid:[0,.10,0] for uid in [*screws,nut]},lead:[0,.20,0]}))]


def chamber(reg, unit, pages, hung=()):
    """One flare on its pads on the low bed, the way up it is drawn (WB3)."""
    name = "booster_chamber_"+str(unit)
    every = pages
    pages, inner, (swirl, plate, cover, casing, pipes, mount, lines, main, turned) = pages[:2], pages[2:4], pages[4:]
    ids = [slot for page in pages for slot in page["slots"]]
    groups = defaultdict(list)
    for uid in ids:
        groups[reg["sources"][uid]["seat"]].append(uid)
    root = ids[0]
    assert len(set(ids)) == 28 and groups["BP-157"] == [root]
    requires = {"BP-157":[], "BP-158":["BP-157"], "BP-159":["BP-158"], "H-10035@fuel":["BP-159"],
                "BP-160":["H-10035@fuel"], "BP-161":["BP-160"], "H-10035@armour":["BP-161"]}
    # Aim at the metal beside the axis, where it is seen from both long sides of the bed.
    rim = {"BP-158":.158, "BP-159":.23, "BP-161":.485}
    slots = {}
    for uid in ids:
        s = reg["sources"][uid]
        kind = reg["shared_kinds"].get(s["family"],s["family"].lower())
        spec = dict(accepts=kind,label=reg["parts"][kind]["title"],pose_source=uid,
                    requires=[sid for key in requires[s["seat"]] for sid in groups[key]])
        solids = chamber_solids(s["family"],s["position"][1])
        if solids:
            spec["collision_shapes"] = solids
        if s["seat"] in rim:
            spec["target_offset"] = [rim[s["seat"]],0,0]
        slots[uid] = spec

    def fit(key):
        return dict(op="fit",slots=groups[key])

    def view(title, sources, context, direction, offsets):
        return [dict(title=title,sources=sources,context=context,direction=direction,up=[0,1,0],
                     offsets=offsets,context_padding=.04)]

    first, second = [page["slots"] for page in pages]
    first_goal = ("Lay the throat ring in the groove on the flare's neck. Set the lower fuel ring on it and drive the eight screws."
                  if unit==1 else "Swap in a finished chamber, or fit the throat ring.")
    lift = {"BP-158":.12, "BP-159":.24, "H-10035@fuel":.42, "BP-161":.24}
    offsets = {uid:[0,lift[key],0] for key in lift for uid in groups[key]}
    for key, out in (("BP-160",.09),("H-10035@armour",.10)):
        for uid in groups[key]:
            x, _, z = reg["sources"][uid]["position"]
            offsets[uid] = vec([x/math.hypot(x,z)*out,0,z/math.hypot(x,z)*out])
    # The second page like it lights its Swap as well (scripts/chamber_build.gd).
    opening = [dict(fit("BP-158"),**(dict(machine="chamber_build",command="swap") if unit==2 else {})),fit("BP-159"),fit("H-10035@fuel")]
    manual = [
        dict(title="Flare",goal=first_goal,
             slots=first[1:],view="components",objectives=opening,
             diagram_views=view("Flare",first,[],[.7,.75,1],{k:offsets[k] for k in first[1:]})),
        dict(title="Armour ring",goal="Screw the eight spokes into the flare's rib. Lower the armour ring round their tips and drive the eight screws.",
             slots=second,view="components",objectives=[fit(k) for k in ("BP-160","BP-161","H-10035@armour")],
             diagram_views=view("Armour ring",second,first,[.7,.75,1],{k:offsets[k] for k in second}))]
    # The jacket turns home under the fuel ring's teeth by hand (scripts/chamber_build.gd), then its
    # two screws lock it. The liner rests in it.
    centre = reg["sources"][root]["position"][1]
    shown, before = first+second, groups["H-10035@fuel"]
    locks = [uid for uid in inner[0]["slots"] if reg["sources"][uid]["seat"]=="H-10035@lock"]
    turn = dict(op="operate",machine="chamber_build",command="turn",completed_by=dict(machine="chamber_build",owner="@self",turned="turn"))
    for page, goal, extra in zip(inner,("Lower the cooling jacket into the fuel ring. Turn it under the ring's teeth and lock it with the two screws.",
                                        "Lower the copper liner into the cooling jacket."),(locks,[])):
        part = LINED[page["page"]][0]
        body = [uid for uid in page["slots"] if uid not in extra]
        top = reg["sources"][body[0]]["position"][1]
        slots[part] = dict(requires=before,assembly="booster_"+part,milestone="ready",label=reg["parts"][LINED[page["page"]][1].lower()]["short_title"],
                           snap_position=[0,round(top-centre,5),0],snap_rotation_degrees=[0,0,0],
                           target=[0,round({"jacket":-1.2375,"liner":-1.0885}[part]-centre,5),0])
        for uid in extra:
            kind = reg["sources"][uid]["family"].lower()
            slots[uid] = dict(accepts=kind,label=reg["parts"][kind]["title"],pose_source=uid,requires=[part])
        manual.append(dict(title=page["title"],goal=goal,slots=[part]+extra,view="components",
                           objectives=[dict(op="seat",slot=part)]+([turn,dict(op="fit",slots=extra)] if extra else []),
                           diagram_views=view(page["title"],page["slots"],shown,[.7,.75,1],
                                              {**{uid:[0,.28,0] for uid in body},**{uid:vec(v*.4 if i!=1 else 0 for i,v in enumerate(reg["sources"][uid]["position"])) for uid in extra}})))
        shown, before = shown+page["slots"], extra
    lined = first[1:]+second+["jacket"]+locks+["liner"]
    # The swirler goes in whole, then everything else drops in from above.
    groups = defaultdict(list)
    for uid in plate["slots"]+cover["slots"]:
        groups[reg["sources"][uid]["seat"]].append(uid)
    slots["swirler"] = dict(requires=["liner"],assembly="booster_swirler",milestone="ready",label="Air swirler",
                            snap_position=[0,round(reg["sources"][swirl["slots"][0]]["position"][1]-centre,5),0],snap_rotation_degrees=[0,0,0],
                            target=[0,round(-1.0805-centre,5),0])
    requires = {"BP-167":["swirler"], "BP-168":groups["BP-167"], "OR-327@cover":groups["BP-168"], "BP-169":groups["OR-327@cover"],
                "H-08025@cover":groups["BP-169"], "BP-170":groups["BP-169"]}
    # Aim at what is seen from the bed's sides: the rings' metal, and the igniter's head over the cover.
    seen = {"OR-327@cover":[.163,0,0], "BP-169":[.12,0,0], "BP-170":[0,.045,0]}
    for uid in plate["slots"]+cover["slots"]:
        s = reg["sources"][uid]
        kind = s["family"].lower()
        slots[uid] = dict(accepts=kind,label=SHARED[kind] if kind in SHARED else reg["parts"][kind]["title"],pose_source=uid,requires=requires[s["seat"]])
        solids = chamber_solids(s["family"],s["position"][1])
        if solids:
            slots[uid]["collision_shapes"] = solids
        if s["seat"] in seen:
            slots[uid]["target_offset"] = seen[s["seat"]]
    lift = {"BP-167":.12, "BP-168":.22, "OR-327@cover":.10, "BP-169":.19, "H-08025@cover":.30, "BP-170":.34}
    raised = lambda page:{uid:[0,lift[reg["sources"][uid]["seat"]],0] for uid in page["slots"]}
    manual.append(dict(title=plate["title"],goal="Lower the air swirler onto the liner. Lay the injector plate in it and screw in the eighteen injectors.",
                       slots=["swirler"]+plate["slots"],view="components",objectives=[dict(op="seat",slot="swirler"),fit("BP-167"),fit("BP-168")],
                       diagram_views=view(plate["title"],plate["slots"],swirl["slots"]+inner[1]["slots"],[.7,.75,1],raised(plate))))
    manual.append(dict(title=cover["title"],goal="Lay the round seal in the plate's groove and bolt the injector cover over it. Screw in both igniters.",
                       slots=cover["slots"],view="components",objectives=[fit(k) for k in ("OR-327@cover","BP-169","H-08025@cover","BP-170")],
                       diagram_views=view(cover["title"],cover["slots"],swirl["slots"]+plate["slots"],[.7,.75,1],raised(cover))))
    closed = lined+["swirler"]+plate["slots"]+cover["slots"]
    # The air casing slides over the swirler and two half bands pull its lip onto the jacket's.
    groups = defaultdict(list)
    for uid in casing["slots"]+pipes["slots"]:
        groups[reg["sources"][uid]["seat"]].append(uid)
    requires = {"BP-171":groups_of(reg,cover,"H-08025@cover","BP-170"), "BP-172":groups["BP-171"], "H-08025@band":groups["BP-172"]}
    seen = {"BP-171":[.30,-.03,0], "BP-172":[0,0,-.153]}
    for uid in casing["slots"]:
        s = reg["sources"][uid]
        kind = s["family"].lower()
        slots[uid] = dict(accepts=kind,label=SHARED[kind] if kind in SHARED else reg["parts"][kind]["title"],pose_source=uid,requires=requires[s["seat"]])
        if s["family"] in ("BP-171","BP-172"):
            slots[uid]["collision_shapes"] = chamber_solids("BP-171",s["position"][1]) if s["family"]=="BP-171" else []
        if s["seat"] in seen:
            slots[uid]["target_offset"] = seen[s["seat"]]
    band, band_screws = groups["BP-172"], groups["H-08025@band"]
    for uid in band:
        slots[uid]["render"] = "separate"         # drawn shut by its screws (scripts/chamber_build.gd)
    apart = {uid:[0,.16,0] for uid in groups["BP-171"]}
    for key, out in (("BP-172",.10),("H-08025@band",.20)):
        for uid in groups[key]:
            z = reg["sources"][uid]["position"][2]
            apart[uid] = [0,0,math.copysign(out,z)]
    manual.append(dict(title=casing["title"],goal="Lower the air casing over the swirler. Hook both band halves round the joint and draw them shut with the two screws.",
                       slots=casing["slots"],view="components",objectives=[fit(k) for k in ("BP-171","BP-172","H-08025@band")],
                       diagram_views=view(casing["title"],casing["slots"],swirl["slots"]+cover["slots"],[.7,.75,1],apart)))
    # Each crossover pipe is pushed in from its side of the bed, its seals on, and one screw holds it.
    across = []
    for i, root_pipe in enumerate(groups["BP-173"],1):
        x, y, z = reg["sources"][root_pipe]["position"]
        away = [x/math.hypot(x,z),0,z/math.hypot(x,z)]
        screw = min(groups["H-06016@cross"],key=lambda uid:math.dist(reg["sources"][uid]["position"],[x,y,z]))
        slots[f"crossover_{i}"] = dict(requires=groups["H-08025@band"],assembly="booster_crossover",milestone="ready",label="Crossover pipe",
                                       snap_position=vec([x,y-centre,z]),snap_rotation_degrees=[0,0 if i==1 else 180,0],
                                       target=vec([away[0]*.312,-1.02-centre,away[2]*.312]),
                                       # Its outer limb, straight out and past the casing on either side.
                                       outside=[vec([away[0]*.37+away[2]*side,-1.04-centre,away[2]*.37-away[0]*side]) for side in (0,.03,-.03)])
        slots[screw] = dict(accepts="h-06016",label=SHARED["h-06016"],pose_source=screw,requires=[f"crossover_{i}"])
        across.append((f"crossover_{i}",screw))
        for uid in pipes["slots"]:
            p = reg["sources"][uid]["position"]
            if p[0]*x > 0:
                apart[uid] = vec(v*(.34 if uid==screw else .20) for v in away)
    manual.append(dict(title=pipes["title"],goal="Push both crossover pipes into the injector and the jacket. Lock each with its screw.",
                       slots=[sid for pair in across for sid in pair],view="components",
                       objectives=[dict(op="seat",slot=pipe) for pipe,_ in across]+[dict(op="fit",slots=[screw for _,screw in across])],
                       diagram_views=view(pipes["title"],pipes["slots"],casing["slots"],[1,.7,.35],{uid:apart[uid] for uid in pipes["slots"]})))
    cased = closed+casing["slots"]+manual[-1]["slots"]
    # Elbows and leads lie in the casing's notches, the ring closes over them, and the guide vanes are knocked home.
    # Then the two pipes outside, each pushed in through two loose nuts.
    groups = defaultdict(list)
    for uid in mount["slots"]+lines["slots"]:
        groups[reg["sources"][uid]["seat"]].append(uid)
    # Each copper ring and nut goes with the end it seals: the elbow, the fuel ring's mouth, the other elbow, the tap.
    ends = groups["BP-174"]+groups_of(reg,pages[0],"BP-159")+groups["BP-175"]+groups["BP-179"]
    through = {groups["BP-180"][0]:groups["BP-183"][:2], groups["BP-181"][0]:groups["BP-183"][2:]}
    under = groups["BP-174"]+groups["BP-175"]+groups["BP-176"]
    requires = {**{uid:[screw for _,screw in across] for uid in under}, **{uid:under for uid in groups["BP-177"]},
                **{uid:groups["BP-177"] for uid in groups["H-10035@ring"]},
                **{uid:groups["H-10035@ring"] for uid in groups["BP-178"]+groups["BP-179"]+groups["BP-184"]},
                **{seal:groups["H-10035@ring"]+[end] for seal,end in zip(groups["BP-182"],ends)},
                **{nut:[seal] for nut,seal in zip(groups["BP-183"],groups["BP-182"])}, **through}
    seen = {"BP-174":[-.015,.036,.015], "BP-175":[0,.06,0], "BP-177":[.37,.015,0], "BP-181":[-.032,.005,.041]}
    apart = {}
    for uid in mount["slots"]+lines["slots"]:
        s = reg["sources"][uid]
        kind = reg["shared_kinds"].get(s["family"],s["family"].lower())
        slots[uid] = dict(accepts=kind,label=SHARED[kind] if kind in SHARED else reg["parts"][kind]["title"],pose_source=uid,requires=requires[uid],
                          collision_shapes=run_boxes(s["family"],s["position"]) if s["family"] in RUNS else chamber_solids(s["family"],s["position"][1]))
        if s["seat"] in seen:
            slots[uid]["target_offset"] = seen[s["seat"]]
        x, _, z = s["position"]
        out = {"BP-182":.055,"BP-183":.12,"BP-180":.22,"BP-181":.22,"BP-179":.02,"BP-184":.10}.get(s["seat"])
        apart[uid] = vec([x/math.hypot(x,z)*out,0,z/math.hypot(x,z)*out]) if out else [0,{"BP-177":.16,"H-10035@ring":.26,"BP-178":.28}.get(s["seat"],.05),0]
    for uid in groups["BP-178"]+groups["BP-183"]:
        slots[uid]["render"] = "separate"         # moved home by hand (scripts/chamber_build.gd)
    near_vane = max(groups["BP-178"],key=lambda uid:.7*reg["sources"][uid]["position"][0]+reg["sources"][uid]["position"][2])
    placed = lambda *keys:dict(op="fit",slots=[uid for key in keys for uid in groups[key]])
    work = lambda command:dict(op="operate",machine="chamber_build",command=command,completed_by=dict(machine="chamber_build",owner="@self",turned=command))
    manual.append(dict(title=mount["title"],goal="Lay both elbows and both igniter leads in the casing's notches. Screw the mounting ring down over them and set in the six guide vanes. Tap each guide vane three times.",
                       slots=mount["slots"],view="components",
                       objectives=[placed("BP-174","BP-175"),placed("BP-176"),placed("BP-177"),placed("H-10035@ring"),placed("BP-178"),work("drive")],
                       # And one vane by itself, as small as they are against the ring.
                       diagram_views=view(mount["title"],mount["slots"],casing["slots"],[.7,.75,1],{uid:apart[uid] for uid in mount["slots"]})
                                     + view("Guide vanes",[near_vane],groups["BP-177"],[.7,.75,1],{near_vane:[0,.05,0]})))
    sides = [[uid for uid in lines["slots"] if (reg["sources"][uid]["position"][0]>0)==east] for east in (True,False)]
    manual.append(dict(title=lines["title"],goal="Screw in the tap and the sensor. Start a union nut over each copper ring, push both pipes through and wind the nuts tight.",
                       slots=lines["slots"],view="components",
                       objectives=[placed("BP-179","BP-184"),placed("BP-182"),placed("BP-183"),placed("BP-180","BP-181"),work("tighten")],
                       diagram_views=[v for title,side,way in zip(("Fuel pipe","Hot-gas pipe"),sides,([.35,.35,-1],[-.35,.35,1]))
                                      for v in view(title,side,casing["slots"]+first+groups["BP-174"]+groups["BP-175"],way,{uid:apart[uid] for uid in side})]))
    # The main valve stands on the fuel elbow over its round seal. The staple holds it there from under
    # the actuator, which hides the disc.
    on_elbow = defaultdict(list)
    for uid in main["slots"]:
        on_elbow[reg["sources"][uid]["seat"]].append(uid)
    body = reg["sources"][on_elbow["BP-185"][0]]["position"]
    seal, staple, motor = [on_elbow[key][0] for key in ("OR-068","BP-186","BP-189")]
    slots["valve"] = dict(requires=[seal],assembly="booster_valve",milestone="ready",label="Main valve",
                          snap_position=vec([body[0],body[1]-centre,body[2]]),snap_rotation_degrees=[0,0,0],
                          target=vec([body[0],-.900-centre,body[2]]))
    bolts = on_elbow["H-06016@valve"]
    for uid, before in [(seal,list(through)),(staple,["valve"]),(motor,[staple])]+[(uid,[motor]) for uid in bolts]:
        s = reg["sources"][uid]
        kind = reg["shared_kinds"].get(s["family"],s["family"].lower())
        slots[uid] = dict(accepts=kind,label=SHARED[kind] if kind in SHARED else reg["parts"][kind]["title"],pose_source=uid,requires=before)
        if kind not in SHARED:
            slots[uid]["collision_shapes"] = valve_solids(s["family"])
    inward = lambda far:vec([-far*math.sqrt(.5),0,far*math.sqrt(.5)])
    apart = {seal:[0,.05,0],staple:inward(.14),motor:inward(.20),**{uid:inward(.32) for uid in bolts}}
    housed = [uid for uid in main["slots"] if uid not in [seal,staple,motor]+bolts]
    manual.append(dict(title=main["title"],goal="Stretch the round seal onto the fuel elbow. Seat the main valve over it, push in the staple and screw the actuator on.",
                       slots=[seal,"valve",staple,motor]+bolts,view="components",
                       objectives=[dict(op="fit",slots=[seal]),dict(op="seat",slot="valve"),dict(op="fit",slots=[staple]),dict(op="fit",slots=[motor]),dict(op="fit",slots=bolts)],
                       diagram_views=view(main["title"],main["slots"],casing["slots"]+mount["slots"],[-.7,.75,.35],{**apart,**{uid:[0,.12,0] for uid in housed}})))
    piped = cased+mount["slots"]+lines["slots"]
    valved = piped+[seal,"valve",staple,motor]+bolts
    # Turned over by crane it stands on its guide vanes. Its rings come the same way and lie on the flare; the
    # sixteen screws go up through the flare from below (scripts/chamber_frames.gd). The left rings sit nine holes round.
    rings = "booster_ring_"+str(unit)
    clock = [[1,0,0],[0,1,0],[0,0,1]]
    if unit==2:
        clock = LEFT
        engine, wedge = [from_quaternion(reg["frames"][key]["quaternion"]) for key in ("booster.left","booster.left.wedge")]
        assert max(math.dist(a,b) for a,b in zip(wedge,mul(engine,clock))) < .000001
    at = act(clock,PIVOT)
    slots["ring"] = dict(requires=bolts,assembly=rings,milestone="ready",label="Chamber rings",support_required=True,source_supports=["crane_rigging"],
                         snap_position=vec([at[0],at[1]-centre,at[2]]),snap_rotation_degrees=angles(mul(clock,[list(row) for row in zip(*LEVEL)])))
    for uid in turned["slots"]:
        kind = reg["shared_kinds"].get(reg["sources"][uid]["family"],reg["sources"][uid]["family"].lower())
        slots[uid] = dict(accepts=kind,label=SHARED[kind] if kind in SHARED else reg["parts"][kind]["title"],pose_source=uid,requires=["ring"])
    def trip(task, turn, landing):
        done = dict(machine="service_crane",task=task,phase="released")
        ride = lambda command:dict(op="operate",machine="service_crane",command="ride_"+command,task=task,completed_by=done)
        over = dict(op="operate",machine="chamber_frames",command=turn,completed_by=dict(machine="chamber_frames",owner="@self",turned=turn))
        landing.update(requires_state=dict(machine="service_crane",task=task,phase="arrived"),completed_by=done)
        return [ride("call"),ride("pickup"),ride("engage"),over,ride("carry"),landing,ride("release")], done
    task = "chamber_over_"+str(unit)
    clear = hook_up("clear",task)
    trips, done = trip(task,"chamber",dict(op="operate",machine="service_crane",command="ride_land",task=task))
    # The second chamber's page is where a finished one is offered once more, for who built it by hand.
    down = lambda views:[dict(v,up=[0,-1,0]) for v in views]
    pieces = [uid for page in pages[:-1] for uid in page["slots"]]
    manual.append(dict(title=turned["title"],goal="Take the crane, turn the chamber over in the air and stand it on its guide vanes."+(" Or swap in a finished chamber." if unit==2 else ""),
                       slots=[],view="components",objectives=trips+[clear],machine_scope=dict(service_crane=dict(task=task)),completed_by=dict(all=[done,clear["completed_by"]]),
                       diagram_views=down(view(turned["title"],pieces,[],[.7,-.45,1],{}))))
    task = "rings_over_"+str(unit)
    trips, done = trip(task,"rings",dict(op="seat",slot="ring",task=task,via=dict(machine="service_crane",command="ride_seat")))
    level = dict(op="operate",machine="ring_catch",command="lift",completed_by=dict(machine="chamber_frames",owner="@self",turned="level"))
    ring_pieces = [uid for page in reg["order"] if page["sub"]=="chamber" and page["unit"]==unit and page["page"] in ("c1","c2") for uid in page["slots"]]
    manual.append(dict(title="Chamber rings",goal="Turn the finished rings level on their stand. Turn the rings over on the crane. Drive the sixteen screws up from below: crouch for the hidden ones.",
                       slots=["ring"]+turned["slots"],view="components",objectives=[level]+trips+[hook_up("away",task),dict(op="fit",slots=turned["slots"])],
                       machine_scope=dict(service_crane=dict(task=task)),completed_by=dict(all=[dict(owner=name,slot="ring"),done]),
                       diagram_views=down(view("Chamber rings",ring_pieces+turned["slots"],[root]+second,[.7,-.45,1],
                                               {**{uid:[0,-.30,0] for uid in ring_pieces},**{uid:[0,.16,0] for uid in turned["slots"]}}))))
    ready = list(slots)
    if hung:
        manual.extend(served(reg,unit,name,root,slots,every,list(hung)))
    support = "chamber_bed_"+str(unit)
    # The drawing's height on the engine axis, stood on the pads by the flare's wide end.
    home = [chamber_storage.FLARES[unit-1], round(chamber_storage.PAD-FLARE[0][0]+reg["sources"][root]["position"][1],5), chamber_storage.ROW_Z]
    parent = dict(id=name,definition=name,label="Booster chamber",base=root,location="support:"+support,
                  home=home,home_rotation_degrees=[0,0,0])
    assembly = dict(title="Booster chamber",carry_class="equipment",interaction="components",root_slot=root,
                    frame_source=root,render_groups=True,milestones=dict(lined=[root]+lined,closed=[root]+closed,cased=[root]+cased,piped=[root]+piped,valved=[root]+valved,ringed=[root]+valved+["ring"],ready=ready,**(dict(hung=list(slots)) if hung else {})),slots=slots,manual=manual,
                    # Pushed up by the pump's flanges, by the key in its tip each goes back down into its thread.
                    **(dict(engine=dict(on=f"booster_engine_{unit}",moves=dict(screws=dict(how="push",pieces=list(hung[:6]),name="Flange screw",verb="Screw in",out=[0,-1,0],
                                                                                    far=.012,turns=8,speed=.012,sweep=unit==2,grip=[0,.024,0],near=.04)))) if hung else {}),
                    chamber=dict(jacket="jacket",valve="valve",inner=["jacket","liner","swirler","crossover_1","crossover_2","valve"],locks=locks,ring=rings,
                                 band=band,band_screws=band_screws,vanes=groups["BP-178"],
                                 nuts={nut:pipe for pipe,nuts in through.items() for nut in nuts}))
    return parent,assembly,support


def groups_of(reg, page, *seats):
    return [uid for uid in page["slots"] if reg["sources"][uid]["seat"] in seats]


def chapters(lines, made):
    """The generated chapters, in order, after the pumps'."""
    for name, *_ in made:
        i = next((i for i,l in enumerate(lines) if l.startswith(f'    {{"id": "{name}"')),None)
        if i is not None:
            del lines[i:i+2]
    after = "booster_pumps"
    i = 2+next(i for i,l in enumerate(lines) if l.startswith(f'    {{"id": "{after}"'))
    for name, title, steps in made:
        lines[i:i] = [f'    {{"id": "{name}", "title": "{title}", "after": ["{after}"],','     "steps": '+json.dumps(steps)+'},']
        i, after = i+2, name
    lines[i] = re.sub(r'"after": \["\w+"\]',f'"after": ["{after}"]',lines[i])


def generate():
    import chamber_crane
    reg = json.loads((OUT/"rest/booster-rest.json").read_text())
    files, models, profiles, sources, parts, assemblies = {},{},{},{},{},{}
    items, builds, steps, parents, supports, chamber_steps = [],[],[],[],{},{1:[],2:[]}
    keep = defaultdict(dict)
    for unit in (1,2):
        pages = [p for p in reg["order"] if p["sub"]=="chamber" and p["unit"]==unit and p["page"] in ("c1","c2")]
        for page in pages:
            for uid in page["slots"]:
                s = sources[uid] = reg["sources"][uid]
                keep[s["model"]][s["node"]] = s["node"]
                family = s["family"]
                kind = reg["shared_kinds"].get(family,family.lower())
                if kind not in SHARED:
                    parts[kind] = reg["parts"][kind]
                if family in ("BP-151","BP-156") and family not in profiles:
                    profiles[family] = sectors(reg,s)
                location = "support:wedge_stand_"+str(unit) if family=="BP-156" else "bin"
                items.append(dict(instance_id=uid,source_id=uid,part_id=family,kind=kind,location=location))
        build,assembly = ring(reg,unit,pages,profiles)
        builds.append(build)
        assemblies[build["id"]] = assembly
        steps.extend([[build["id"],i] for i in range(2)])
    for unit in (1,2):
        pages = [p for p in reg["order"] if p["sub"]=="chamber" and p["unit"]==unit and p["page"] in [f"c{n}" for n in range(3,16)]]
        for uid in (uid for page in pages for uid in page["slots"]):
            s = sources[uid] = reg["sources"][uid]
            keep[s["model"]][s["node"]] = s["node"]
            kind = reg["shared_kinds"].get(s["family"],s["family"].lower())
            items.append(dict(instance_id=uid,source_id=uid,part_id=s["family"],kind=kind,location="bin"))
            if kind in SHARED:
                continue
            parts[kind] = reg["parts"][kind]
            solids = chamber_solids(s["family"],s["position"][1])
            if solids:
                parts[kind]["collision_shapes"] = solids
            if s["family"] in ("BP-159","BP-161","BP-171","BP-177"):
                # Carried face on, as they stand on the shelf (WB3).
                parts[kind]["handling"] = dict(rotation_degrees=[90,0,0])
        # What goes on the first one over the service bed is the thrust frame's stock (author_thrust.py);
        # the second one's comes with the second engine.
        hung = next(p for p in reg["order"] if p["sub"]=="thrust" and p["unit"]==unit and p["page"]=="t12")["slots"]
        parent,assembly,support = chamber(reg,unit,pages,hung)
        parents.append(parent)
        assemblies[parent["id"]] = assembly
        supports[support] = dict(assemblies=[parent["definition"]],assembly_ids=[parent["id"]])
        steps_here = chamber_steps[unit]
        steps_here.extend([[parent["id"],i] for i in range(2)])
        for n, page in enumerate(pages[2:5]):
            part, sub = lined(reg,page) if page["page"] in LINED else ("swirler",swirler(reg,page))
            assemblies.setdefault("booster_"+part,sub)
            first = next(uid for uid in page["slots"] if sources[uid]["family"]==reg["sources"][sub["root_slot"]]["family"])
            builds.append(dict(id=f"booster_{part}_{unit}",definition="booster_"+part,label=sub["title"],base=first,
                               home=[0,0,0],home_rotation_degrees=[0,0,0],home_shelf=True,home_aside=round(.35*(2*unit-3),2)))
            steps_here.extend([[f"booster_{part}_{unit}",0],[parent["id"],2+n]])
        steps_here.extend([[parent["id"],5],[parent["id"],6]])
        page = pages[8]
        assemblies.setdefault("booster_crossover",crossover(reg,page))
        for i, first in enumerate((uid for uid in page["slots"] if sources[uid]["family"]=="BP-173"),1):
            n = 2*unit-2+i
            builds.append(dict(id=f"booster_crossover_{n}",definition="booster_crossover",label="Crossover pipe",base=first,
                               home=[0,0,0],home_rotation_degrees=[0,0,0],home_shelf=True,home_aside=round(.195*(2.5-n),4)))
            steps_here.append([f"booster_crossover_{n}",0])
        steps_here.extend([[parent["id"],i] for i in (7,8,9)])
        page = pages[11]
        assemblies.setdefault("booster_valve",valve(reg,page))
        builds.append(dict(id=f"booster_valve_{unit}",definition="booster_valve",label="Main valve",base=next(uid for uid in page["slots"] if sources[uid]["family"]=="BP-185"),
                           home=[0,0,0],home_rotation_degrees=[0,0,0],home_shelf=True,home_aside=round(.12*(2*unit-3),2)))
        steps_here.extend([[f"booster_valve_{unit}",0],[parent["id"],10],[parent["id"],11],[parent["id"],12]])
    for key,wanted in keep.items():
        path = ROOT / reg["models"][key]
        game_path = path
        if key not in ("chest_hardware","engine_hardware"):
            game_path = OUT / (("chamber_fasteners" if key=="boosters" else key)+".glb")
            files[game_path] = refinish(subset(path,wanted,stand=True),BRIGHT)
        models[key] = "res://"+game_path.relative_to(HERE.parent).as_posix()
    doc = dict(version=1,about="Generated by tools/author_chamber.py",parts=parts,models=models,sources=sources,
               items=items,supports=supports,assemblies=assemblies,builds=builds,parents=parents)
    # Loose crane loads use the part profile before the receiving slot takes over.
    parts["bp-156"]["collision_shapes"] = profiles["BP-156"]
    chamber_crane.register(doc)
    files[OUT/"chamber.json"] = text(doc).encode()
    path = ASSETS/"manual-chapters.json"
    lines = path.read_text().splitlines()
    # The first chamber in parts, each with its own stage, then the second whole, for its Swap.
    chapters(lines,[("booster_rings",TITLE,steps),("booster_chambers",CHAMBERS,chamber_steps[1][:6]),
                    ("booster_injectors",INJECTORS,chamber_steps[1][6:9]),
                    ("booster_casing",CASING,chamber_steps[1][9:13]),("booster_pipes",PIPES,chamber_steps[1][13:15]),("booster_valve",VALVE,chamber_steps[1][15:17]),
                    ("booster_turnover",OVER,chamber_steps[1][17:]),("booster_chamber_second",SECOND,chamber_steps[2])])
    files[path] = ("\n".join(lines)+"\n").encode()
    return files


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check",action="store_true")
    args = parser.parse_args()
    for path,data in generate().items():
        if args.check:
            assert path.exists() and path.read_bytes() == data, path
        else:
            path.write_bytes(data)
    print("CHAMBER 2 × 13 ring pieces and 2 × 130 chamber pieces, 40 pages", "OK" if args.check else "written")
