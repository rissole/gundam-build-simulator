"""The boosters' thrust frame, as far as it can be built (design/torso/backpack/parts/thrust.md).
Run after author_chamber.py."""
import argparse
import json
import math
import re
import sys
from collections import defaultdict

sys.dont_write_bytecode = True
from author_chamber import act, angles, mul, vec
import engine_crane
import engine_stands
from author_pump import HERE, ROOT, ASSETS, OUT, text
from glb_io import refinish, subset

CHAPTERS = [("booster_axles", "Booster axles"), ("booster_frame", "Booster thrust frame"), ("booster_beams", "Booster cross beams"), ("booster_base", "Booster base plate"),
            ("booster_engine_pump", "Booster pump mounting"), ("booster_engine_chamber", "Booster chamber mounting"), ("booster_covers", "Booster engine covers")]
AFTER = "booster_chamber_second"
# The frame's pages its beams and its base plate begin with: each a chapter and a stage of their own.
BEAMS, BASE, PUMP, JOINED, COVERS = 5, 9, 12, 14, 17
# The first chamber's own page on the service bed (author_chamber.served) and the one after it.
SERVED = 13
PLUG_STAND = "prep9"
AXLE_TOP = engine_stands.AXLE_TOP
# As the chamber's: K.Steel mirrors the dark hall.
BRIGHT = {n: {"K.Steel": "K.Machined"} for n in ("BP-203", "BP-204", "BP-205", "BP-215", "BP-218")}
# Screws the chest has brought already: kind and label are its own.
SHARED = {"w-12": "W-12 · M12 washer", "h-08025": "H-08025 · M8 × 25 screw", "h-12035": "H-12035 · Screw M12×35", "h-10035": "H-10035 · Screw M10×35", "h-12040": "H-12040 · M12 × 40 screw", "h-10040": "H-10040 · M10 × 40 screw", "h-06016": "H-06016 · M6 × 16 screw",
          "w-16": "W-16 · M16 washer"}
# The player reads front and rear.
RENAMED = {"BP-208": "Front beam", "BP-209": "Rear beam"}
# The crane takes it off its rack as a loose piece.
RACKED = {f"BP-212__00{i}": f"support:plate_rack_{2*i}" for i in (1, 2)}
# Bought stock with a model of its own (models/boosters/src/thrust_hardware.py). By seat, the node that
# isn't its number's: the flange's groove is shallower than the base plate's. The spring ring goes in squeezed.
STOCK_MODEL, NODES, SQUEEZED = "boosters_thrust_hardware", {"OR-552": "OR-552__flange"}, {"R-80": "R-80__squeezed"}
# In its bench stand the plug's mouth is up and leans 35 degrees to the player, 12 cm below the stand's middle.
PLUG_HOLD = dict(rotation_degrees=[125, 0, 0], position=[0, 0, -.12])


def box(low, high):
    return dict(type="box", size=vec(b-a for a, b in zip(low, high)), position=vec((a+b)/2 for a, b in zip(low, high)))


def round_solid(low, high, radius, middle, bore=None, far=None):
    """A bar or a sleeve along the axle, between two heights on the engine's P axis."""
    solid = dict(type="ring", radius=radius, far=far or radius, height=round(high-low, 4), position=vec([(low+high)/2-middle, 0, 0]), rotation_degrees=[0, 0, -90])
    return dict(solid, bore=bore) if bore else solid


def axle_solids(family, at):
    """Slimmer than drawn, so that each goes down over the one before it, and its bore open."""
    x, y, _ = at
    span = lambda p, a, q: box([p[0]-x, a[0]-y, q[0]], [p[1]-x, a[1]-y, q[1]])
    if family == "BP-203":
        return [span([.870, .899], [-.140, .140], [-.049, .049]), round_solid(.636, .869, .145, x),
                round_solid(.546, .635, .100, x, far=.130), round_solid(.477, .545, .090, x)]
    if family == "BP-202":
        # Clear of the ring, the nut and the lock plate on its inner side.
        return [*[span([.505, .674], [-.330, .160], q) for q in ([-.250, -.200], [.200, .250])],
                *[span([.548, .674], [-.330, .160], q) for q in ([-.200, -.165], [.165, .200])],
                span([.548, .674], [-.340, -.205], [-.165, .165])]
    if family == "BP-205":
        return [round_solid(.5375, .5445, .146, x, bore=.106)]
    if family == "BP-206":
        return [round_solid(.4965, .5355, .144, x, bore=.106)]
    return []


def axle(reg, sources, parts, number, unit):
    """A stub axle, stood on its tongue on the axle block: key, side plate and thrust ring go down over
    it and the nut draws the plate home on the cone (scripts/axle_nut.gd). Both of an engine are one
    drawing, the second turned round, and so are the pieces' places here."""
    first, second = [page(reg, number, name) for name in ("t1", "t2")]
    mine = [uid for p in (first, second) for uid in p["slots"] if sources[uid]["position"][0] > 0]
    root, key, plate, ring, nut, *screws, lock, lock_screw = mine
    assert [sources[uid]["family"] for uid in mine] == ["BP-203", "BP-204", "BP-202", "BP-205", "BP-206", *["H-10040"]*5, "BP-207", "H-08040"]
    before = {key: [root], plate: [key], ring: [plate], nut: [ring], **{uid: [nut] for uid in screws}, lock: screws, lock_screw: [lock]}
    # Aimed at on the side towards the player, or where the nut leaves it in sight.
    aim = {plate: [-.0445, .2275, 0], ring: [-.004, .125, 0], nut: [-.0205, .125, 0], lock: [-.0125, -.0188, 0]}
    slots = {}
    for uid in mine:
        kind = sources[uid]["family"].lower()
        slots[uid] = dict(accepts=kind, label=SHARED.get(kind) or parts[kind]["title"], pose_source=uid, requires=before.get(uid, []),
                          collision_shapes=axle_solids(sources[uid]["family"], sources[uid]["position"]))
        if uid in aim:
            slots[uid]["target_offset"] = aim[uid]
        if uid in (plate, ring, nut):
            slots[uid]["render"] = "separate"     # drawn down by the nut
    fit = lambda *uids: dict(op="fit", slots=list(uids))
    spin = dict(op="operate", machine="axle_nut", command="spin", completed_by=dict(machine="axle_nut", owner="@self", turned="spin"))
    # Drawn as it stands: the tongue down, the key to the player.
    def view(title, shown, context, offsets):
        return [dict(title=title, sources=shown, context=context, direction=[-.9, 1, .55], up=[-1, 0, 0], offsets={uid: [-up, 0, 0] for uid, up in offsets.items()}, context_padding=.04)]
    start = fit(key)
    if unit in (2, 3):
        start.update(machine="axle_nut", command="swap" if unit == 2 else "engine_swap")
    goal = ("Stand the stub axle on the axle block. Press the key into its slot and lower the side plate over both."
            if unit in (1, 4) else "Stand the second axle on the block. Swap in a finished one, or fit the key and the side plate.")
    if unit == 3:
        goal = "Stand the axle on the block. Swap in a finished engine, or fit the key and the side plate."
    down = view("Stub axle", [root, key, plate], [], {plate: .22})
    down[0]["offsets"][key] = [0, .12, 0]
    manual = [dict(title="Stub axle", goal=goal, slots=[key, plate], view="components", objectives=[start, fit(plate)], diagram_views=down),
              dict(title="Axle nut", goal="Lay the thrust ring on the plate and spin the axle nut down on it. Drive its five screws, then lock it.",
                   slots=[ring, nut, *screws, lock, lock_screw], view="components",
                   objectives=[fit(ring), fit(nut), spin, fit(*screws), fit(lock), fit(lock_screw)],
                   diagram_views=view("Axle nut", [ring, nut, *screws, lock, lock_screw], [root, key, plate],
                                      {ring: .06, nut: .13, **{uid: .22 for uid in screws}, lock: .10, lock_screw: .17}))]
    if unit == 3:
        manual[1]["goal"] = manual[1]["goal"].replace("Drive its five screws", "Fit one screw to drive the star from your pocket")
    return dict(title="Axle", carry_class="two_hand", crane_when_ready=True, interaction="components", root_slot=root, frame_source=root, work_locations=["station"],
                only_station="axle_"+str(unit), milestones=dict(ready=mine), station_hold=dict(rotation_degrees=angles(UPRIGHT), position=vec([0, AXLE_TOP-sources[root]["position"][0], 0])),
                handling=dict(distance=1.0), slots=slots, manual=manual, axle=dict(plate=plate, ring=ring, nut=nut, screws=screws))


def source(reg, uid):
    """A piece's record: its model's node and its seat in the engine."""
    s = dict(reg["sources"][uid])
    if s["model"] == STOCK_MODEL:
        # Round about its own axis: turned so that where it is aimed at is told in the engine's directions.
        s.update(quaternion=[0, 0, 0, 1], node=NODES.get(s["seat"], s["node"]))
        if s["family"] in SQUEEZED:
            s["insertion_node"] = SQUEEZED[s["family"]]
    return s


def page(reg, unit, name):
    return next(p for p in reg["order"] if p["sub"] == "thrust" and p["unit"] == unit and p["page"] == name)


def plug_name(number):
    return "booster_fuel_plug" if number == 1 else "booster_fuel_plug_2"


def plug(reg, sources, parts, number):
    """The fuel plug, built on a workbench stand: spring, valve and seal go down its mouth and the seat
    ring is screwed down on them. Then a fingertip opens the valve (scripts/fuel_plug.gd)."""
    planned = page(reg, number, "t3")
    body, spring, valve, seal, ring = planned["slots"]
    assert [sources[uid]["family"] for uid in planned["slots"]] == ["BP-215", "BP-217", "BP-216", "OR-038", "BP-218"]
    slots, before = {}, []
    # Aimed at in the plug's mouth, on what is seen there of each.
    aim = {spring: [0, .0145, 0], valve: [0, .018, 0], seal: [.017, .0037, 0], ring: [.020, .0028, 0]}
    for uid in planned["slots"]:
        kind = sources[uid]["family"].lower()
        slots[uid] = dict(accepts=kind, label=parts[kind]["title"], pose_source=uid, requires=before, collision_shapes=[])
        if uid in aim:
            # They move against each other: scripts/fuel_plug.gd.
            slots[uid].update(render="separate", target_offset=aim[uid], sight_depth=.03)
        before = [uid]
    # The body's mouth is open: its rim in four pieces, and its stem.
    slots[body]["collision_shapes"] = [box([-.0195, -.0465, -.0195], [.0195, 0, .0195]),
                                       *[box([-.0398, .0275, z], [.0398, .0465, z+.012]) for z in (-.0398, .0278)],
                                       *[box([x, .0275, -.0278], [x+.012, .0465, .0278]) for x in (-.0398, .0278)]]
    work = lambda command: dict(op="operate", machine="fuel_plug", command=command, completed_by=dict(machine="fuel_plug", owner="@self", turned=command))
    apart = {uid: [0, up, 0] for uid, up in zip([spring, valve, seal, ring], (.055, .095, .125, .150))}
    manual = [dict(title=planned["title"], goal="Drop the spring, the valve and the seal into the plug body. Screw the seat ring down on them, then press the valve once.",
                   slots=[spring, valve, seal, ring], view="components",
                   objectives=[*[dict(op="fit", slots=[uid]) for uid in (spring, valve, seal, ring)], work("screw"), work("press")],
                   diagram_views=[dict(title=planned["title"], sources=planned["slots"], context=[], direction=[.5, .8, 1], up=[0, 1, 0], offsets=apart, context_padding=.02)])]
    return dict(title="Fuel plug", carry_class="hand", interaction="components", root_slot=body, frame_source=body, work_locations=["station"],
                only_station=PLUG_STAND, milestones=dict(ready=list(planned["slots"])), station_hold=PLUG_HOLD, handling=dict(distance=.7), slots=slots, manual=manual,
                plug=dict(spring=spring, valve=valve, seal=seal, ring=ring))


# The axle as it stands in the block, from the engine's axes: its tongue down, its key south.
UPRIGHT = [[0, 0, -1], [-1, 0, 0], [0, 1, 0]]


def frame_solids(family):
    """The joint flange with its round opening and its two plug holes open, and the air way as the pipe it is."""
    if family == "BP-201":
        # The engine's axis lies 60 mm off the piece's middle.
        z = -.06
        sides = [box([min(s*a, s*b), -.0125, low], [max(s*a, s*b), .0125, high]) for s in (-1, 1)
                 for a, b, low, high in ((.275, .69, z-.15, z+.27), (.045, .43, z+.275, .47), (.045, .43, -.47, z-.275), (.275, .43, z-.275, z-.15))]
        return sides
    if family == "BP-214":
        # An arch: two feet, two legs and the bridge the pump is screwed to.
        return [box([-.035, -.1075, -.0625], [.035, -.0755, .0625]),
                *[box([-.0335, -.0755, min(s*.043, s*.0625)], [.0335, .0925, max(s*.043, s*.0625)]) for s in (-1, 1)],
                *[box([-.035, .0925, min(s*.045, s*.105)], [.035, .1075, max(s*.045, s*.105)]) for s in (-1, 1)]]
    if family == "BP-220":
        # Its short leg goes down into the pipe; the nose stands up for the pump.
        return [box([-.0137, .026, -.099], [.0137, .059, -.0716]), box([-.0445, .010, -.107], [.0445, .026, -.064]), box([-.019, -.0175, -.107], [.019, .026, .050]),
                box([-.034, .001, .045], [.034, .026, .1087]), dict(type="ring", radius=.0325, far=.0325, bore=.024, height=.060, position=[0, -.029, .0747])]
    both = lambda a, b, *rest: [box([min(s*a, s*b), rest[0], rest[2]], [max(s*a, s*b), rest[1], rest[3]]) for s in (-1, 1)]
    if family == "BP-208":
        # A web outside with its shelf along the top and the foot its screws go through, open towards the
        # frame's middle; the fuel pipe's groove down its front is open too.
        return [*both(.05, .47, -.2525, .2527, -.085, -.056), *both(.03, .53, -.2525, .2527, -.056, -.044), *both(.03, .56, -.2525, -.2273, -.044, -.028),
                *both(.05, .36, .2327, .2527, -.044, .013), *both(.182, .200, -.2273, .2327, -.044, 0), *both(.028, .05, -.2525, .2527, -.044, -.002),
                box([-.05, -.2525, -.002], [.05, .2527, .022]),
                *both(.585, .632, -.2525, .2027, .02, .087), *both(.54, .632, -.2525, .2027, -.01, .02), *both(.49, .56, -.2525, .2027, -.044, -.01)]
    if family == "BP-209":
        # The same the other way round, with the rear socket's opening in its web.
        return [box([-.49, -.2525, .100], [.49, -.125, .144]), box([-.49, -.050, .100], [.49, .195, .144]), *both(.04, .49, -.125, -.050, .100, .144),
                *both(.05, .53, -.2525, -.228, .084, .100), *both(.05, .42, .230, .2527, .047, .112),
                *both(.605, .640, -.2525, .2127, -.146, -.07), *both(.565, .640, -.2525, .2127, -.07, -.03), *both(.53, .59, -.2525, .2127, -.03, .03), *both(.48, .55, -.2525, .2127, .03, .10)]
    if family == "BP-212":
        # Its round opening with a raised rim, and the fuel pipe's hole.
        z = -.0275
        return [*both(.275, .64, -.013, .012, z-.26, z+.265), *both(.15, .275, -.013, .012, z+.20, z+.265), *both(.15, .275, -.013, .012, z-.26, z-.20),
                box([-.46, -.013, z+.265], [.46, .012, .4525]), *both(.46, .60, -.013, .012, z+.265, .34),
                *both(.018, .46, -.013, .012, -.4525, z-.265), *both(.46, .58, -.013, .012, -.3525, z-.26),
                box([-.018, -.013, -.4525], [.018, .012, -.3855]), box([-.018, -.013, -.3495], [.018, .012, z-.265]),
                dict(type="ring", radius=.33, far=.33, bore=.262, height=.045, position=[0, -.0105, z])]
    if family == "BP-231":
        # Half a drum round the pump, its window and the rims at both ends that take the chamber's ring and
        # the base plate. In the piece's own frame: the engine's axis is where it is drawn.
        cx, cy, cz = 0-.0351, .6452, .1172
        shell = []
        def arc(angle, low, high, bore, wide=.116):
            c, s, r = math.cos(math.radians(angle)), math.sin(math.radians(angle)), (.443+bore)/2
            shell.append(dict(type="box", size=[round(.443-bore, 4), round(high-low, 4), wide], position=vec([cx+c*r, cy+(low+high)/2, cz-s*r]), rotation_degrees=[0, angle, 0]))
        for angle in [15*k-22.5 for k in range(12)]:
            arc(angle, -.930, -.903, .354)
            arc(angle, -.400, -.360, .397)
            for low, high in ((-.903, -.864), (-.626, -.400)) if 30 < angle < 90 else ((-.903, -.400),):
                arc(angle, low, high, .420)
        # The window is as wide as its cover's seal leaves it.
        for angle in (33.5, 86.5):
            arc(angle, -.864, -.626, .420, .054)
        return shell
    if family in ("BP-237", "BP-238", "BP-239"):
        # A stretch of a ring round the barrel, drawn where the first one lies.
        (px, py, pz), (low, high), (bore, rim), (start, end), parts = {
            "BP-237": ((.2404, -.55, -.2411), (-.015, .015), (.470, .500), (-2., 92.), 6),
            "BP-238": ((.1974, -.745, -.3403), (-.1144, .1144), (.432, .4475), (34.1, 85.9), 4),
            "BP-239": ((.1942, -.745, -.336), (-.1145, .1145), (.4297, .432), (34.1, 85.9), 4)}[family]
        step, out = (end-start)/parts, []
        for k in range(parts):
            angle = start+(k+.5)*step
            c, s = math.cos(math.radians(angle)), math.sin(math.radians(angle))
            r, wide = (bore+rim)/2, round(2*rim*math.tan(math.radians(step/2)), 4)
            # The seal is a frame round the window, open inside.
            for y0, y1 in ((low, low+.012), (high-.012, high)) if family == "BP-239" else ((low, high),):
                out.append(dict(type="box", size=[round(rim-bore, 4), round(y1-y0, 4), wide], position=vec([c*r-px, (y0+y1)/2, -s*r-pz]), rotation_degrees=[0, round(angle, 2), 0]))
        return out
    if family == "BP-219":
        return [dict(type="ring", radius=.019, far=.019, bore=.0145, height=.5024, position=[0, 0, 0])]
    if family == "BP-227":
        # Three quarters of a ring of wire, its socket and its three ends hanging from it.
        at = lambda turn: (.385*math.cos(math.radians(turn)), .385*math.sin(math.radians(turn)))
        ring = [box([min(a[0], b[0])-.008, .128, min(a[1], b[1])-.008], [max(a[0], b[0])+.008, .142, max(a[1], b[1])+.008])
                for a, b in ((at(turn), at(turn+15)) for turn in range(0, 270, 15))]
        return [*ring, box([.375, -.177, -.010], [.394, .128, .008]), box([-.026, -.249, .347], [.023, .249, .396]),
                box([-.345, -.005, -.203], [-.327, .128, -.185]), box([-.011, -.249, -.396], [.008, .128, -.378])]
    if family == "BP-210":
        return [dict(type="ring", radius=.284, far=.284, bore=.262, height=.519, position=[0, 0, 0])]
    return []


def engine(reg, sources, parts, number):
    """The thrust frame, upside down on the engine cart (scripts/engine_cart.gd): the crane brings the
    joint flange, and everything else goes on it from above."""
    planned = page(reg, number, "t4")
    flange, ring, plug, *screws, seal, air = planned["slots"]
    assert [sources[uid]["family"] for uid in planned["slots"]] == ["BP-201", "R-80", "BP-222", "H-06016", "H-06016", "OR-552", "BP-210"]
    frame = sources[flange]["position"]
    body = page(reg, number, "t3")["slots"][0]
    here = lambda at: vec(a-b for a, b in zip(at, frame))
    socket = here(sources[body]["position"])
    slots = {"plug": dict(requires=[flange], assembly=plug_name(number), milestone="ready", label="Fuel plug", snap_position=socket,
                          snap_rotation_degrees=[0, 0, 0], target=vec([socket[0], socket[1]-.010, socket[2]]))}
    before = {flange: [], ring: ["plug"], plug: [flange], **{uid: [plug] for uid in screws}, seal: [flange], air: [seal]}
    # Aimed at on the metal and the rubber themselves: both are open rings.
    aim = {ring: [.0395, .001, 0], seal: [.194, .001, .194]}
    for uid in planned["slots"]:
        kind = sources[uid]["family"].lower()
        slots[uid] = dict(accepts=kind, label=SHARED.get(kind) or parts[kind]["title"], pose_source=uid, requires=before[uid])
        if kind not in SHARED:
            slots[uid]["collision_shapes"] = frame_solids(sources[uid]["family"])
        if uid in aim:
            slots[uid].update(target_offset=aim[uid], sight_depth=.03)
    slots[ring]["render"] = "separate"            # springs open in its groove
    task, name = f"flange_{number}", f"booster_engine_{number}"
    done = dict(machine="service_crane", task=task, phase="released")
    ride = lambda command, **more: dict(op="operate", machine="service_crane", command="ride_"+command, task=task, completed_by=done, **more)
    clear = dict(op="operate", machine="engine_head", command="clear", task=task, completed_by=dict(machine="engine_head", owner="@self", turned="clear"))
    fit = lambda *uids: dict(op="fit", slots=list(uids))
    inside = page(reg, number, "t3")["slots"]
    units = dict(plug=inside)     # the pieces of the finished builds that go on
    # Drawn as it stands, upside down.
    def view(title, shown, context, up):
        context = [piece for uid in context for piece in units.get(uid, [uid])]
        return [dict(title=title, sources=shown, context=context, direction=[.6, -1, -.7], up=[0, -1, 0],
                     offsets={uid: [0, -by, 0] for uid, by in up.items()}, context_padding=.04)]
    joint = ["plug", ring, plug, *screws]
    manual = [dict(title=planned["title"], goal="Take the crane and lay the joint flange on the engine cart.", slots=[], view="components",
                   objectives=[ride(command) for command in ("call", "pickup", "engage", "carry")]
                              + [ride("land", requires_state=dict(machine="service_crane", task=task, phase="arrived")), ride("release"), clear],
                   machine_scope=dict(service_crane=dict(task=task)), completed_by=dict(all=[done, clear["completed_by"]]),
                   diagram_views=view(planned["title"], [flange], [], {})),
              dict(title="Joint plugs", goal="Set the fuel plug in the small hole and snap the spring ring in over it. Fit the power plug and drive both screws.",
                   slots=joint, view="components", objectives=[dict(op="seat", slot="plug"), fit(ring), fit(plug), fit(*screws)],
                   diagram_views=view("Joint plugs", inside+joint[1:], [flange], {**{uid: .16 for uid in inside}, ring: .28, plug: .16, **{uid: .26 for uid in screws}})),
              dict(title="Air way", goal="Lay the round seal in its groove and stand the air way on it.", slots=[seal, air], view="components",
                   objectives=[fit(seal), fit(air)], diagram_views=view("Air way", [seal, air], [flange, *inside, *joint[1:]], {seal: .10, air: .26}))]
    ready = [flange, *joint, seal, air]
    made = dict(joined=[flange, *joint], piped=ready)     # milestones
    screws = page(reg, number, "t5")["slots"]
    for unit, side in ((1, 1), (2, -1)):
        root, name_, sid = page(reg, number, "t1")["slots"][unit-1], f"booster_axle_{2*number-2+unit}", f"axle_{2*number-2+unit}"
        its = [uid for uid in screws if sources[uid]["position"][0]*side > 0]
        at = here(sources[root]["position"])
        slots[sid] = dict(requires=[air], assembly=name_, milestone="ready", label="Axle", support_required=True, source_supports=["crane_rigging"],
                          snap_position=at, snap_rotation_degrees=[0, 0, 0] if side > 0 else [0, 180, 0])
        for uid in its:
            slots[uid] = dict(accepts="h-12040", label=SHARED["h-12040"], pose_source=uid, requires=[sid])
        done = dict(machine="service_crane", task=sid, phase="released")
        head = lambda command: dict(op="operate", machine="engine_head", command=command, task=sid, completed_by=dict(machine="engine_head", owner="@self", turned=command))
        ride = lambda command: dict(op="operate", machine="service_crane", command="ride_"+command, task=sid, completed_by=done)
        whole = [uid for p in ("t1", "t2") for uid in page(reg, number, p)["slots"] if sources[uid]["position"][0]*side > 0]
        title = "First axle" if unit == 1 else "Second axle"
        manual.append(dict(title=title, goal="Take the crane, lay the "+title.lower()+" down in the air and stand its side plate on the joint flange. Drive its four screws.",
                           slots=[sid, *its], view="components",
                           objectives=[ride("call"), ride("pickup"), ride("engage"), head(sid), ride("carry"),
                                       dict(op="seat", slot=sid, task=sid, via=dict(machine="service_crane", command="ride_seat"), completed_by=done,
                                            requires_state=dict(machine="service_crane", task=sid, phase="arrived")),
                                       ride("release"), head(sid+"_off"), fit(*its)],
                           machine_scope=dict(service_crane=dict(task=sid)), completed_by=dict(all=[dict(owner=name, slot=sid), done]),
                           diagram_views=view(title, [*whole, *its], ready, {**{uid: .22 for uid in whole}, **{uid: .34 for uid in its}})))
        units[sid] = whole
        ready = made[f"axled_{unit}"] = ready+[sid, *its]
    fore, aft, *pins = planned = page(reg, number, "t6")["slots"]
    pins, screws = pins[:4], pins[4:]
    assert [sources[uid]["family"] for uid in planned] == ["BP-208", "BP-209", *["D-12040"]*4, *["H-12040"]*4]
    for uid, before in {fore: ready, aft: [fore], **{uid: [aft] for uid in pins}, **{uid: pins for uid in screws}}.items():
        kind = sources[uid]["family"].lower()
        slots[uid] = dict(accepts=kind, label=SHARED.get(kind) or parts[kind]["title"], pose_source=uid, requires=before)
        if frame_solids(sources[uid]["family"]):
            slots[uid]["collision_shapes"] = frame_solids(sources[uid]["family"])
        if uid in (fore, aft, *pins):
            slots[uid]["render"] = "separate"     # each goes home on its own way (scripts/engine_frame.gd)
    # The way each piece still has to go once it is set in place: `far` off its seat along `out` in the
    # engine's axes (a dowel's is its own), and where the hand takes it.
    beam = lambda uid: dict(how="slide", pieces=[uid], name=parts[sources[uid]["family"].lower()]["short_title"], out=[0, -1, 0], far=.30, grip=[0, -.235, 0])
    moves = dict(fore=beam(fore), aft=beam(aft), dowels=dict(how="tap", pieces=pins, name="Dowel", far=.022, grip=[0, .040, 0], low=.0055, near=.04))
    move = lambda command: dict(op="operate", machine="engine_frame", command=command, completed_by=dict(machine="engine_frame", owner="@self", turned=command))
    manual.append(dict(title="Cross beams", goal="Set each beam in the slots of both side plates and slide it down.", slots=[fore, aft], view="components",
                       objectives=[fit(fore), move("fore"), fit(aft), move("aft")], diagram_views=view("Cross beams", [fore, aft], ready, {fore: .34, aft: .34})))
    out = lambda uid, by: [by if sources[uid]["position"][0] > 0 else -by, 0, 0]
    manual.append(dict(title="Beam dowels", goal="Tap a dowel into each end of both beams. Drive the four screws down into the joint flange.", slots=[*pins, *screws], view="components",
                       objectives=[fit(*pins), move("dowels"), fit(*screws)],
                       diagram_views=view("Beam dowels", [*pins, *screws], [*ready, fore, aft], {uid: .34 for uid in screws})))
    manual[-1]["diagram_views"][0]["offsets"].update({uid: out(uid, .14) for uid in pins})
    ready = made["beamed"] = ready+planned
    seal, pipe, housing, *screws, loom, rear = planned = page(reg, number, "t7")["slots"]
    assert [sources[uid]["family"] for uid in planned] == ["OR-028", "BP-219", "BP-223", *["H-08025"]*4, "BP-225", "BP-224"]
    order = {seal: ready, pipe: [seal], housing: [pipe], **{uid: [housing] for uid in screws}, loom: [housing], rear: [*screws, loom]}
    for uid, before in order.items():
        kind = sources[uid]["family"].lower()
        slots[uid] = dict(accepts=kind, label=SHARED.get(kind) or parts[kind]["title"], pose_source=uid, requires=before)
        if frame_solids(sources[uid]["family"]):
            slots[uid]["collision_shapes"] = frame_solids(sources[uid]["family"])
        if uid in (pipe, rear):
            slots[uid]["render"] = "separate"
    slots[loom]["target_offset"] = [0, -.25, -.042]     # its free end, over the beam
    slots[seal].update(target_offset=[.0125, .0015, 0], sight_depth=.03)
    moves["pipe"] = dict(how="push", pieces=[pipe], name="Fuel pipe", out=[0, -1, 0], far=.045, grip=[0, -.2512, 0], rim=.0165)
    moves["socket"] = dict(how="spin", pieces=[rear], name="Rear socket", out=[0, 0, 1], far=.012, turns=2.0, grip=[0, 0, .059], rim=.052)
    manual.append(dict(title="Fuel pipe", goal="Lay the seal on the fuel plug's stem and push the fuel pipe down over it.", slots=[seal, pipe], view="components",
                       objectives=[fit(seal), fit(pipe), move("pipe")], diagram_views=view("Fuel pipe", [seal, pipe], ready, {seal: .30, pipe: .34})))
    manual.append(dict(title="Rear socket", goal="Screw the socket housing to the rear beam and hang the upper loom beside it. Screw the rear socket into the housing.",
                       slots=[housing, *screws, loom, rear], view="components", objectives=[fit(housing), fit(*screws), fit(loom), fit(rear), move("socket")],
                       diagram_views=view("Rear socket", [housing, *screws, loom, rear], [*ready, seal, pipe], {loom: .34})))
    manual[-1]["diagram_views"][0].update(direction=[.6, -1, .7])
    manual[-1]["diagram_views"][0]["offsets"].update({housing: [0, 0, .12], rear: [0, 0, .34], **{uid: [0, 0, .24] for uid in screws}})
    ready = made["rear"] = ready+planned
    seal, plate, *screws = planned = page(reg, number, "t8")["slots"]
    assert [sources[uid]["family"] for uid in planned] == ["OR-552", "BP-212", *["H-12035"]*16]
    for uid, before in {seal: ready, plate: [seal], **{uid: [plate] for uid in screws}}.items():
        kind = sources[uid]["family"].lower()
        slots[uid] = dict(accepts=kind, label=SHARED.get(kind) or parts[kind]["title"], pose_source=uid, requires=before)
    slots[seal].update(target_offset=[.194, .001, .194], sight_depth=.03)
    slots[plate].update(support_required=True, source_supports=["crane_rigging"], collision_shapes=frame_solids("BP-212"))
    made["sealed"] = [*ready, seal]
    done = dict(machine="service_crane", task=f"base_{number}", phase="released")
    ride = lambda command: dict(op="operate", machine="service_crane", command="ride_"+command, task=f"base_{number}", completed_by=done)
    off = dict(op="operate", machine="engine_head", command="base_off", task=f"base_{number}", completed_by=dict(machine="engine_head", owner="@self", turned="base_off"))
    manual.append(dict(title="Base plate", goal="Lay the round seal on the air way. Take the crane, lower the base plate onto the frame and drive its sixteen screws.",
                       slots=planned, view="components",
                       objectives=[fit(seal), ride("call"), ride("pickup"), ride("engage"), ride("carry"),
                                   dict(op="seat", slot=plate, task=f"base_{number}", via=dict(machine="service_crane", command="ride_seat"), completed_by=done,
                                        requires_state=dict(machine="service_crane", task=f"base_{number}", phase="arrived")),
                                   ride("release"), off, fit(*screws)],
                       machine_scope=dict(service_crane=dict(task=f"base_{number}")), completed_by=dict(all=[dict(owner=name, slot=plate), done]),
                       diagram_views=view("Base plate", planned, ready, {seal: .10, plate: .30, **{uid: .42 for uid in screws}})))
    ready = made["based"] = ready+planned
    planned = page(reg, number, "t9")["slots"]
    (elbow, seal, *screws, nose), brackets, ends = planned[:5], planned[5:8], planned[8:]
    assert [sources[uid]["family"] for uid in (seal, elbow, *screws, nose, *brackets, *ends)] == ["OR-028", "BP-220", "H-08025", "H-08025", "OR-066", *["BP-214"]*3, *["H-12035"]*6]
    own = lambda uid: min(brackets, key=lambda b: math.dist(sources[b]["position"], sources[uid]["position"]))
    order = {seal: ready, elbow: [seal], **{uid: [elbow] for uid in screws}, nose: [elbow], **{uid: [*screws, nose] for uid in brackets}, **{uid: [own(uid)] for uid in ends}}
    for uid, before in order.items():
        kind = sources[uid]["family"].lower()
        slots[uid] = dict(accepts=kind, label=SHARED.get(kind) or parts[kind]["title"], pose_source=uid, requires=before)
        if kind not in SHARED and frame_solids(sources[uid]["family"]):
            slots[uid]["collision_shapes"] = frame_solids(sources[uid]["family"])
    slots[elbow]["render"] = "separate"
    slots[seal].update(target_offset=[.0125, .0015, 0], sight_depth=.03)
    slots[nose].update(target_offset=[.031, .002, 0], sight_depth=.03)
    for uid in brackets:
        slots[uid]["target_offset"] = [0, -.1075, 0]
    # Pressed where its short leg goes down into the pipe.
    moves["elbow"] = dict(how="push", pieces=[elbow], name="Fuel elbow", out=[0, -1, 0], far=.035, grip=[0, -.0175, -.0853], rim=.012)
    planned = [seal, elbow, *screws, nose]
    manual.append(dict(title="Fuel elbow", goal="Lay the small seal in the fuel pipe's mouth and push the fuel elbow in. Drive its two screws and lay the large seal on its nose.",
                       slots=planned, view="components", objectives=[fit(seal), fit(elbow), move("elbow"), fit(*screws), fit(nose)],
                       diagram_views=view("Fuel elbow", planned, ready, {seal: .08, elbow: .20, **{uid: .32 for uid in screws}, nose: .32})))
    ready = made["elbowed"] = ready+planned
    planned = [*brackets, *ends]
    manual.append(dict(title="Pump brackets", goal="Stand the three pump brackets on the base plate, one of them astride the fuel elbow. Drive two screws into each.",
                       slots=planned, view="components", objectives=[fit(*brackets), fit(*ends)],
                       diagram_views=view("Pump brackets", planned, ready, {**{uid: .24 for uid in brackets}, **{uid: .40 for uid in ends}})))
    ready = made["bracketed"] = ready+planned
    planned = page(reg, number, "t10")["slots"]
    washers, screws = planned[:3], planned[3:]
    assert [sources[uid]["family"] for uid in planned] == [*["W-12"]*3, *["H-12040"]*3]
    whole = [uid for p in reg["order"] if p["sub"] == "pump" and p["unit"] == number for uid in p["slots"]]
    root = next(uid for uid in whole if uid.startswith("BP-101"))
    # Aimed at between the three brackets, where the pump comes to stand.
    slots["pump"] = dict(requires=[nose, *ends], assembly=f"booster_pump_{number}", milestone="ready", label="Booster pump",
                         snap_position=here(reg["sources"][root]["position"]), snap_rotation_degrees=[0, 0, 0], target=here([0, -.600, 0]))
    near = lambda uid, among: min(among, key=lambda w: math.dist(sources[w]["position"], sources[uid]["position"]))
    for uid, before in {**{uid: ["pump"] for uid in washers}, **{uid: [near(uid, washers)] for uid in screws}}.items():
        kind = sources[uid]["family"].lower()
        slots[uid] = dict(accepts=kind, label=SHARED[kind], pose_source=uid, requires=before)
    manual.append(dict(title="Pump", goal="Lower the finished booster pump onto its three brackets, its inlet over the fuel elbow's nose. Lay a washer on each foot and drive the screws.",
                       slots=["pump", *planned], view="components", objectives=[dict(op="seat", slot="pump"), fit(*washers), fit(*screws)],
                       diagram_views=view("Pump", [*whole, *planned], ready, {**{uid: .30 for uid in whole}, **{uid: .46 for uid in washers}, **{uid: .60 for uid in screws}})))
    units["pump"] = whole
    ready = made["pumped"] = ready+["pump", *planned]
    *clips, loom, lead = planned = page(reg, number, "t11")["slots"]
    assert [sources[uid]["family"] for uid in planned] == [*["BP-226"]*5, "BP-227", "BP-221"]
    for uid, before in {**{uid: screws for uid in clips}, loom: clips, lead: [loom]}.items():
        kind = sources[uid]["family"].lower()
        slots[uid] = dict(accepts=kind, label=parts[kind]["title"], pose_source=uid, requires=before)
    middle = sources[loom]["position"]
    # Its wire where it lies in each clip.
    wire = lambda uid: vec([1.022*sources[uid]["position"][0]-middle[0], sources[uid]["position"][1]-middle[1], 1.022*sources[uid]["position"][2]-middle[2]])
    slots[loom].update(render="separate", target_offset=wire(clips[3]), collision_shapes=frame_solids("BP-227"))
    slots[lead].update(target_offset=[-.129, .030, -.076], collision_shapes=[])
    moves["loom"] = dict(how="snap", pieces=[loom], name="Lower loom", out=[0, -1, 0], far=.012, spots=[wire(uid) for uid in clips])
    manual.append(dict(title="Wiring loom", goal="Push five wire clips onto the brackets. Lay the lower loom over them, press it into each clip and plug in the speed lead.",
                       slots=planned, view="components", objectives=[fit(*clips), fit(loom), move("loom"), fit(lead)],
                       diagram_views=view("Wiring loom", planned, ready, {loom: .42, lead: .52})))
    around = lambda uid: [v*.12/math.hypot(sources[uid]["position"][0], sources[uid]["position"][2]) for v in (sources[uid]["position"][0], 0, sources[uid]["position"][2])]
    manual[-1]["diagram_views"][0]["offsets"].update({uid: vec(around(uid)) for uid in clips})
    ready = made["loomed"] = ready+planned
    # The chamber hangs on the crane from its landing until the barrel's twelve big screws hold it.
    task, planned = f"joined_{number}", page(reg, number, "t13")["slots"]
    fuel, gas, corner = planned
    assert [sources[uid]["family"] for uid in planned] == ["OR-080", "BP-230", "H-08035"]
    hanging = [uid for p in reg["order"] if p["unit"] == number and (p["sub"] == "chamber" or (p["sub"], p["page"]) == ("thrust", "t12")) for uid in p["slots"]]
    for uid, before in {fuel: ready, gas: ready, corner: ["chamber"]}.items():
        kind = sources[uid]["family"].lower()
        slots[uid] = dict(accepts=kind, label=parts[kind]["title"], pose_source=uid, requires=before)
        if uid != corner:
            slots[uid].update(target_offset=[.0375, .001, 0], sight_depth=.03)
    slots["chamber"] = dict(requires=[fuel, gas], assembly=f"booster_chamber_{number}", milestone="hung", label="Booster chamber", support_required=True, source_supports=["crane_rigging"],
                            snap_position=here(reg["sources"][f"BP-157__00{number}"]["position"]), snap_rotation_degrees=[0, 0, 0])
    made["sealed_ports"] = [*ready, fuel, gas]
    on = dict(machine="service_crane", task=task, phase="delivered")
    ride = lambda command, done=on: dict(op="operate", machine="service_crane", command="ride_"+command, task=task, completed_by=done)
    out = dict(op="operate", machine="engine_bed", command="shoes_out", completed_by=dict(machine="engine_bed", owner="@self", turned="shoes_out"))
    manual.append(dict(title=page(reg, number, "t13")["title"], goal="Lay the two seals on the pump's ports. Fetch the chamber: magnets on, shoes out, then lower it onto the pump. Jump off. From under the ports, wind in the six flange screws, then drive the corner screw.",
                       slots=[fuel, gas, "chamber", corner], view="components",
                       objectives=[fit(fuel), fit(gas), ride("call"), ride("pickup"), ride("engage"), out, ride("carry"),
                                   dict(op="seat", slot="chamber", task=task, via=dict(machine="service_crane", command="ride_seat"), completed_by=on), move("screws"), fit(corner)],
                       machine_scope=dict(service_crane=dict(task=task)),
                       diagram_views=view(page(reg, number, "t13")["title"], [fuel, gas, *hanging, corner], ready, {**{uid: .10 for uid in (fuel, gas)}, **{uid: .34 for uid in hanging}, corner: -.10})))
    units["chamber"] = hanging
    ready = made["met"] = [*ready, fuel, gas, "chamber", corner]
    *halves, pin, pin_, lock, lock_ = planned = page(reg, number, "t14")["slots"]
    pins, locks = [pin, pin_], [lock, lock_]
    assert [sources[uid]["family"] for uid in planned] == [*["BP-231"]*2, *["BP-232"]*2, *["H-06016"]*2]
    for uid, before in {**{uid: [corner] for uid in halves}, **{uid: halves for uid in pins}, **{uid: [near(uid, pins)] for uid in locks}}.items():
        kind = sources[uid]["family"].lower()
        slots[uid] = dict(accepts=kind, label=SHARED.get(kind) or parts[kind]["title"], pose_source=uid, requires=before)
        if uid not in locks:
            slots[uid]["render"] = "separate"
        if uid in halves:
            # Aimed at on its outside, beside the window.
            slots[uid].update(collision_shapes=frame_solids("BP-231"), target_offset=[.386, .145, -.055])
    side = lambda uid: 1 if sources[uid]["position"][0] > 0 else -1
    for uid, name_ in zip(halves, ("near", "far")):
        moves[name_] = dict(how="push", pieces=[uid], name="Barrel half", verb="Push in", out=[.5*side(uid), 0, -.866*side(uid)], far=.30, speed=.18, grip=[.386, .145, -.055])
    moves["pins"] = dict(how="slide", pieces=pins, name="Seam pin", out=[0, -1, 0], far=.42, grip=[0, -.22, 0], near=.04)
    manual.append(dict(title="Barrel", goal="Close the barrel round the pump: set each half beside it and push it in. Slide a seam pin down each side and lock it with a screw.",
                       slots=planned, view="components", objectives=[fit(halves[0]), move("near"), fit(halves[1]), move("far"), fit(*pins), move("pins"), fit(*locks)],
                       diagram_views=view("Barrel", planned, ready, {**{uid: .50 for uid in pins}, **{uid: .60 for uid in locks}})))
    manual[-1]["diagram_views"][0]["offsets"].update({uid: vec(v*.34 for v in moves[name_]["out"]) for uid, name_ in zip(halves, ("near", "far"))})
    ready = made["barrelled"] = ready+planned
    planned = page(reg, number, "t15")["slots"]
    washers, screws = planned[:12], planned[12:]
    assert [sources[uid]["family"] for uid in planned] == [*["W-16"]*12, *["H-16055"]*12]
    for uid, before in {**{uid: locks for uid in washers}, **{uid: [near(uid, washers)] for uid in screws}}.items():
        kind = sources[uid]["family"].lower()
        slots[uid] = dict(accepts=kind, label=SHARED.get(kind) or parts[kind]["title"], pose_source=uid, requires=before)
    off = dict(machine="service_crane", task=task, phase="released")
    away = dict(op="operate", machine="engine_head", command="joined_off", task=task, completed_by=dict(machine="engine_head", owner="@self", turned="joined_off"))
    manual.append(dict(title=page(reg, number, "t15")["title"], goal="Lay a washer on each of the twelve holes and drive the big screws down into the barrel. Then take the crane off the chamber.",
                       slots=planned, view="components", objectives=[fit(*washers), fit(*screws), ride("call", off), ride("release", off), away],
                       machine_scope=dict(service_crane=dict(task=task)), completed_by=dict(all=[off, away["completed_by"]]),
                       diagram_views=view(page(reg, number, "t15")["title"], planned, ready, {**{uid: .12 for uid in washers}, **{uid: .24 for uid in screws}})))
    ready = made["bolted"] = ready+planned

    def simple(uid, before, **more):
        kind = sources[uid]["family"].lower()
        slots[uid] = dict(accepts=kind, label=SHARED.get(kind) or parts[kind]["title"], pose_source=uid, requires=before, **more)

    radial = lambda uid: (lambda x, z: vec([x/math.hypot(x, z), 0, z/math.hypot(x, z)]))(sources[uid]["position"][0], sources[uid]["position"][2])
    planned = page(reg, number, "t16")["slots"]
    blocks, screws, leads = planned[:2], planned[2:6], planned[6:]
    assert [sources[uid]["family"] for uid in planned] == [*["BP-233"]*2, *["H-06016"]*4, *["BP-234"]*2, "BP-235"]
    for uid in blocks:
        simple(uid, ready[-1:])
    for uid in screws:
        simple(uid, [near(uid, blocks)])
    for uid in leads:
        # Aimed at by its plug, which stands over the socket.
        plug_at = [-.145, .098, -.142] if uid == leads[-1] else [-.010, .015, -.059]
        simple(uid, [screw for screw in screws if near(screw, blocks) == near(uid, blocks)], render="separate", target_offset=plug_at)
    moves["leads"] = dict(how="push", pieces=leads, name="Lead", verb="Plug in", out=[0, -1, 0], far=.030, rim=.006, near=.03,
                          grips={uid: slots[uid]["target_offset"] for uid in leads})
    manual.append(dict(title=page(reg, number, "t16")["title"], goal="Screw a socket block on both sides of the barrel. Hang two igniter leads and the sensor lead over them and plug each one in.",
                       slots=planned, view="components", objectives=[fit(*blocks), fit(*screws), fit(*leads), move("leads")],
                       diagram_views=view(page(reg, number, "t16")["title"], planned, ready, {**{uid: .10 for uid in screws}, **{uid: .20 for uid in leads}})))
    ready = made["wired"] = ready+planned
    planned = page(reg, number, "t17")["slots"]
    posts, arcs, screws, pins = planned[:4], planned[4:8], planned[8:12], planned[12:]
    assert [sources[uid]["family"] for uid in planned] == [*["BP-236"]*4, *["BP-237"]*4, *["H-10035"]*4, *["D-08030"]*4]
    for uid in posts:
        simple(uid, leads)
    for uid in arcs:
        # Aimed at in the middle of its outer face, over its post.
        simple(uid, posts, collision_shapes=frame_solids("BP-237"), target_offset=[.1135, 0, -.1128], sight_depth=.03)
    for uid in screws:
        simple(uid, [near(uid, arcs)])
    for uid in pins:
        simple(uid, screws, render="separate")
    moves["ring_pins"] = dict(how="tap", pieces=pins, name="Dowel", out=[0, -1, 0], far=.018, grip=[0, -.015, 0])
    manual.append(dict(title=page(reg, number, "t17")["title"], goal="Turn four armour posts into the barrel. Hang an arc on each, screw it on and tap a dowel through where two arcs meet.",
                       slots=planned, view="components", objectives=[fit(*posts), fit(*arcs), fit(*screws), fit(*pins), move("ring_pins")],
                       diagram_views=view(page(reg, number, "t17")["title"], planned, ready, {**{uid: .15 for uid in pins}})))
    ready = made["armoured"] = ready+planned
    planned = page(reg, number, "t18")["slots"]
    seals, covers, studs = planned[:2], planned[2:4], planned[4:]
    assert [sources[uid]["family"] for uid in planned] == [*["BP-239"]*2, *["BP-238"]*2, *["BP-240"]*8]
    for uid in seals:
        simple(uid, pins, collision_shapes=frame_solids("BP-239"), target_offset=[.1545, -.1085, .0827], sight_depth=.03)
    for uid in covers:
        simple(uid, [near(uid, seals)], collision_shapes=frame_solids("BP-238"))
    for uid in studs:
        simple(uid, [near(uid, covers)], render="separate")
    moves["studs"] = dict(how="spin", pieces=studs, name="Quarter-turn stud", verb="Turn", far=.004, turns=.25, grip=[.014, 0, 0], rim=.009, near=.02,
                          outs={uid: radial(uid) for uid in studs})
    last = dict(op="operate", machine="pump_drive", command="last", completed_by=dict(machine="pump_drive", owner="@self", turned="last"))
    manual.append(dict(title=page(reg, number, "t18")["title"], goal="Crouch at a window and spin the turbine once. Then close both windows: seal, cover, and four studs a quarter turn each.",
                       slots=planned, view="components", objectives=[last, fit(*seals), fit(*covers), fit(*studs), move("studs")],
                       diagram_views=view(page(reg, number, "t18")["title"], planned, ready, {})))
    # Outwards, the way they come.
    for page_, spread in ((manual[-3], .12), (manual[-2], .16), (manual[-1], .20)):
        offsets = page_["diagram_views"][0]["offsets"]
        for uid in page_["slots"]:
            far = spread*{"H-10035": 1.8, "BP-240": 1.7, "BP-239": .6, "BP-236": .5}.get(sources[uid]["family"], 1)
            offsets[uid] = vec(a+far*b for a, b in zip(offsets.get(uid, [0, 0, 0]), radial(uid)))
    ready = made["covered"] = ready+planned
    home, turned = engine_stands.on_rack(flange, frame)
    parent = dict(id=name, definition=name, label="Thrust frame", base=flange, location=f"support:plate_rack_{2*number-1}", home=home, home_rotation_degrees=turned)
    return parent, dict(title="Thrust frame", carry_class="equipment", interaction="components", root_slot=flange, frame_source=flange, render_groups=True,
                        milestones=dict(made, ready=ready), slots=slots, manual=manual, engine=dict(ring=ring, moves=moves, waits=dict.fromkeys(halves, "screws")))


def screw_stars(build, patterns):
    """One pocket sweep per group. Indices are in the drawing's fit order."""
    stars = []
    for step in build["manual"]:
        if step["title"] not in patterns:
            continue
        order = patterns[step["title"]]
        holes, = [row["slots"] for row in step["objectives"] if row["op"] == "fit"
                  and len(row["slots"]) == len(order) and row["slots"][0].startswith("H-")]
        assert sorted(order) == list(range(len(holes)))
        assert len({build["slots"][sid]["accepts"] for sid in holes}) == 1
        stars.append([holes[i] for i in order])
    assert len(stars) == len(patterns)
    build["screw_stars"] = stars


def generate():
    reg = json.loads((OUT/"rest/booster-rest.json").read_text())
    files, models, sources, parts, items = {}, {}, {}, {}, []
    keep = defaultdict(dict)
    pages = [page(reg, number, f"t{i}") for number in (1, 2) for i in range(1, 19)]
    for uid in (uid for p in pages for uid in p["slots"]):
        s = sources[uid] = source(reg, uid)
        keep[s["model"]][s["node"]] = s["node"]
        kind = s["family"].lower()
        items.append(dict(instance_id=uid, source_id=uid, part_id=s["family"], kind=kind, location=RACKED.get(uid, "bin")))
        if "insertion_node" in s:
            keep[s["model"]][s["insertion_node"]] = s["insertion_node"]
            sources[uid+"__insertion"] = dict(s, node=s["insertion_node"])
        if kind in SHARED:
            continue
        parts[kind] = reg["parts"][kind]
        if s["family"] in RENAMED:
            parts[kind] = dict(parts[kind], short_title=RENAMED[s["family"]], title=f'{s["family"]} · {RENAMED[s["family"]]}')
    for uid in list(sources):
        shaped = axle_solids(sources[uid]["family"], sources[uid]["position"])
        if shaped and sources[uid]["position"][0] > 0:
            parts[sources[uid]["family"].lower()]["collision_shapes"] = shaped
        shaped = frame_solids(sources[uid]["family"])
        if shaped:
            parts[sources[uid]["family"].lower()]["collision_shapes"] = shaped
    assemblies, builds, parents, chapters_to_add = {}, [], [], []
    for number in (1, 2):
        parent, frame = engine(reg, sources, parts, number)
        parents.append(parent)
        assemblies[plug_name(number)] = plug(reg, sources, parts, number)
        axles = []
        for side in (1, 2):
            unit = 2*number-2+side
            name = f"booster_axle_{unit}"
            axles.extend([[name, 0], [name, 1]])
            assemblies[name] = axle(reg, sources, parts, number, unit)
            if number == 2:
                screw_stars(assemblies[name], {"Axle nut": [0, 2, 4, 1, 3]})
            builds.append(dict(id=name, definition=name, label="Axle", base=page(reg, number, "t1")["slots"][side-1], home=[0, 0, 0], home_rotation_degrees=[0, 0, 0],
                               home_shelf=True, home_aside=round(.35*(unit-2.5), 3)))
        fuel = f"booster_fuel_plug_{number}"
        builds.append(dict(id=fuel, definition=plug_name(number), label="Fuel plug", base=page(reg, number, "t3")["slots"][0],
                           home=[0, 0, 0], home_rotation_degrees=[0, 0, 0], home_shelf=True, home_forward=-.11*(number-1)))
        if number == 2:
            builds[-1]["behind"] = "booster_fuel_plug_1"
            screw_stars(frame, {
                "First axle": [0, 3, 1, 2], "Second axle": [0, 3, 1, 2],
                "Beam dowels": [0, 3, 1, 2], "Rear socket": [0, 3, 1, 2],
                "Base plate": [0, 6, 8, 14, 2, 4, 10, 12, 1, 7, 9, 15, 3, 5, 11, 13],
                "Pump brackets": [0, 2, 4, 1, 3, 5], "Pump": [0, 1, 2],
                "Twelve big screws": [0, 6, 3, 9, 1, 7, 4, 10, 2, 8, 5, 11],
                "Outside leads": [0, 1, 2, 3], "Armour ring": [0, 3, 1, 2],
            })
        assemblies[parent["id"]] = frame
        cuts = [0, BEAMS, BASE, PUMP, JOINED, COVERS, len(frame["manual"])]
        sections = [axles+[[fuel, 0]]] + [[[parent["id"], i] for i in range(lo, hi)] for lo, hi in zip(cuts, cuts[1:])]
        sections[-2][:0] = [[f"booster_chamber_{number}", i] for i in range(SERVED, SERVED+2)]
        for (key, title), steps in zip(CHAPTERS, sections):
            if number == 2:
                key, title = key+"_second", "Second engine "+title.removeprefix("Booster ").removeprefix("engine ")
            chapters_to_add.append((key, title, steps))
    for key, wanted in keep.items():
        path = ROOT/reg["models"][key]
        if key not in ("chest_hardware", "engine_hardware"):
            path = OUT/(("thrust_fasteners" if key == "boosters" else key.replace("boosters_", "thrust_").replace("thrust_thrust_", "thrust_"))+".glb")
            files[path] = refinish(subset(ROOT/reg["models"][key], wanted, stand=True), BRIGHT)
        models[key] = "res://"+path.relative_to(HERE.parent).as_posix()
    doc = dict(version=1, about="Generated by tools/author_thrust.py", parts=parts, models=models, sources=sources,
               items=items, supports={}, assemblies=assemblies, builds=builds, parents=parents)
    engine_crane.register(doc)
    files[OUT/"thrust.json"] = text(doc).encode()
    path = ASSETS/"manual-chapters.json"
    chapters, after = path.read_text(), AFTER
    for name, title, steps in chapters_to_add:
        chapters, after = chapter(chapters, name, title, after, steps), name
    files[path] = chapters.encode()
    return files


def chapter(chapters, name, title, after, steps):
    """One chapter of these, right after another."""
    lines = chapters.splitlines()
    at = next((i for i, l in enumerate(lines) if l.startswith(f'    {{"id": "{name}"')), None)
    if at is not None:
        del lines[at:at+2]
    at = 2+next(i for i, l in enumerate(lines) if l.startswith(f'    {{"id": "{after}"'))
    lines[at] = re.sub(r'"after": \["\w+"\]', f'"after": ["{name}"]', lines[at])
    lines[at:at] = [f'    {{"id": "{name}", "title": "{title}", "after": ["{after}"],', '     "steps": '+json.dumps(steps)+'},']
    json.loads("\n".join(lines))
    return "\n".join(lines)+"\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    for path, data in generate().items():
        if args.check:
            assert path.exists() and path.read_bytes() == data, path
        else:
            path.write_bytes(data)
    print("THRUST", "OK" if args.check else "written")
