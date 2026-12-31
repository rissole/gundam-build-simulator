"""Author the structural left-leg extension and the robot workshop content
without regenerating the foot's models.

Run with Python 3 from any directory; --check audits and compares every
generated asset without writing (generated_text.py). This script authors parts and interfaces;
assets/workshop-layout.json owns shared placement data. This prototype does
not claim a powered or armored leg.
"""
import json
import math
import argparse
import sys
from copy import deepcopy
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from generated_text import same_text
from standard_hardware import CATALOGUE, canonical_part, audit_standard_hardware
import foot_sources as fs  # the FA-02 foot sources (sources.json): ids, frames, stacks

ROOT = Path(__file__).resolve().parents[3]
ASSETS = ROOT / "game/workshop/assets"
parts, stock, sources = {}, [], {}
# Shared layout authority: authoring and runtime read the same declared data.
LAYOUT = json.loads((ASSETS / "workshop-layout.json").read_text())
# The leg rig's support id (IndexedLegRail.support); workshop.rail holds its geometry.
RAIL_SUPPORT = "leg_holder"
CRANE_SUPPORT = LAYOUT["crane"]["tasks"][LAYOUT["crane"]["task"]]["support"]
# The base leg recipe secures the Upper-leg beam; the robot content adds the
# shin and fork tasks.
SPAR_SECURED = "spar_secured"
SPAR_UID = "LG-120__001"
CRANE = "service_crane"
# The magnetic connectors release themselves once the load is retained.
RELEASE = [dict(op="operate", machine=CRANE, command="up")]


# A leg member hangs on the crane until its joint is fastened and both its
# braces lock (joint_restraints.detach_error): the magnets are released at the
# end of that bracing page, not at the seat. The delivery page completes once
# the member is delivered; its ride_release row moves to the bracing page.
BRACING_PAGE = {"shin": "Secure the ankle flange", "fork": "Retain the knee axle", "spar": "Fasten the Upper-leg beam flange"}


def release_after_braces(recipes):
    for recipe in recipes.values():
        manual = recipe.get("manual", [])
        titles = [page.get("title") for page in manual]
        for page in manual:
            release = next((o for o in page.get("objectives", []) if o.get("command") == "ride_release"), None)
            if release is None:
                continue
            task = release["task"]
            member = task.removeprefix("right_")
            if member not in BRACING_PAGE or BRACING_PAGE[member] not in titles or page.get("title") == BRACING_PAGE[member]:
                continue
            bracing = manual[titles.index(BRACING_PAGE[member])]
            released = dict(machine=CRANE, task=task, phase="released")
            page["objectives"].remove(release)
            for objective in page["objectives"]:
                if objective.get("completed_by") == released:
                    objective["completed_by"] = dict(released, phase="delivered")
            # Replaced, not edited: the bracing page may share this proof's dict.
            proofs = page.get("completed_by", {}).get("all", [])
            for k, proof in enumerate(proofs):
                if proof == released:
                    proofs[k] = dict(released, phase="delivered")
            bracing["objectives"].append(release)
            assert released in bracing.get("completed_by", {}).get("all", []), (bracing["title"], task, bracing.get("completed_by"))


def kind(key, family, title, carry="hand", variant="structural"):
    parts[key] = dict(family=family, variant=variant, title=f"{family} · {title}",
                      short_title=title, carry_class=carry)


def primitive(shape, **values):
    return dict(shape=shape, **values)


def box(center, size):
    return primitive("box", center=center, size=size)


def tube(center, outer, inner, length, axis="y"):
    return primitive("tube", center=center, outer=outer, inner=inner, length=length, axis=axis)


def plate(center, size, holes=(), axis="y"):
    return primitive("plate", center=center, size=size, holes=list(holes), axis=axis)


def disc(center, outer, length, holes=(), axis="y"):
    return primitive("ring_plate", center=center, outer=outer, inner=0, length=length, holes=list(holes), axis=axis)


def hole(x, z, radius):
    return [x, z, radius]


def source(uid, family, position, shapes, rotation=(0, 0, 0)):
    sources[uid] = dict(family=family, position=position, rotation_degrees=rotation, primitives=shapes)


def item(uid, key, location="bin"):
    stock.append(dict(instance_id=uid, source_id=uid, part_id=parts[key]["family"],
                      kind=key, location=location))


kind("lg-shin", "LG-100", "Structural shin", "equipment")
kind("lg-knee-fork", "LG-110", "Detachable knee fork", "equipment")
kind("lg-thigh-spar", "LG-120", "Upper-leg beam", "equipment")
kind("lg-knee-bearing", "LG-130", "Knee journal bearing")
kind("lg-knee-thrust", "LG-135", "Knee thrust spacer")
kind("lg-knee-axle", "LG-140", "Shouldered knee axle", "two_hand")
kind("lg-knee-cap", "LG-150", "Knee axle retaining cap")
kind("lg-m24-100", "LG-H24100", "M24 × 100 bolt", "pocket", "M24x100")
# Reuse proven FA-01 stock types; source instance IDs stay unchanged.
for standard in ("h-12050", "washer", "w-12"):
    parts[standard] = canonical_part(standard)
kind("pv-ring-half", "PV-120", "Hip retaining ring half", "two_hand", "semicircular")
parts["pv-ring-half"]["handling"] = dict(distance=.85, rotation_degrees=[90, 0, 0], shelf_rotation_degrees=[90, 0, 0],
    shelf_clamps=[[x, y, -.1] for x in (-.5, .5) for y in (-.04, .04)])
kind("pv-m24-140", "PV-H24140", "M24 × 140 ring bolt", "pocket", "M24x140")
kind("lg-m36-90", "H-36090", "M36 × 90 shin bolt", "pocket", "M36x90")
kind("lg-w36", "W-36", "M36 washer", "pocket", "M36")
kind("lg-main-input", "FA-605", "Main input harness", "two_hand", "main-input")

# All new source meshes are local to their source transform; no exploded offsets.
ankle_holes = [hole(x, z, .019) for x in (-.2, .2) for z in (-.15, .15)]
SHIN_Y = 1.395   # the shin source's origin: the middle of its ankle flange


def span(x, y, z, origin=SHIN_Y):
    """A box between leg-local spans (x inner, y up, z rear), in a frame at height `origin`."""
    return box([round(sum(x)/2, 5), round(sum(y)/2-origin, 5), round(sum(z)/2, 5)], [round(b-a, 5) for a, b in (x, y, z)])


def rings(low, high, axis=1, origin=SHIN_Y):
    """A solid between two rectangles across `axis`: (at, spans of the other two axes)."""
    points = []
    for at, (a, A), (b, B) in (low, high):
        for u, v in ((a, b), (A, b), (A, B), (a, B)):
            p = [u, v]; p.insert(axis, at)
            points.append([p[0], round(p[1]-origin, 5), p[2]])
    return primitive("hexa", points=points)


# The beam as modelled (models/leg-3d03, brief 1 and 01b): these solids are its
# collision, ghost and manual drawing; visual-models.json shows the model itself.
shin_solids = [
    # Core, the webs the ankle brace grips (|x| .265; the inner one starts above
    # the hose socket), and the rear rib the storage rack carries.
    span((-.15, .15), (1.41, 2.18), (-.10, .10)),
    span((-.265, -.14), (1.41, 2.30), (-.08, .08)), span((.14, .265), (1.66, 2.30), (-.08, .08)),
    span((-.15, .05), (1.41, 2.115), (.09, .21)),
    rings((2.18, (-.1925, .1925), (-.10, .10)), (2.42, (-.32, .32), (-.31, .31))),
    span((-.32, .32), (2.42, 4.68), (-.31, .31)),
    rings((4.68, (-.32, .32), (-.31, .31)), (4.92, (-.24, .24), (-.15, .15))),
    # Spine and kneecap land on the front (-z).
    span((-.15, .15), (2.46, 4.42), (-.325, -.30)), span((-.205, .205), (4.502, 4.766), (-.326, -.25)),
]
for s in (-1, 1):
    side = lambda a, b: (min(s*a, s*b), max(s*a, s*b))
    shin_solids += [
        # Crane-and-holder pad and its strut.
        span(side(.665, .80), (2.66, 2.94), (-.17, .17)),
        rings((s*.28, (2.555, 2.675), (-.115, .115)), (s*.69, (2.737, 2.857), (-.115, .115)), 0),
        # Lands: front stay, side stay, cradle feet, knee cylinder.
        span(side(.29, .45), (3.04, 3.41), (-.35, -.22)),
        span(side(.31, .45), (3.33, 3.67), (-.06, .14)),
        span(side(.16, .33), (2.70, 3.06), (.30, .35)), span(side(.16, .33), (3.85, 4.21), (.30, .35)),
        span(side(.31, .45), (4.10, 4.46), (.06, .32)),
        # Front horn on the knee boss.
        rings((5.28, side(.214, .324), (-.26, -.15)), (5.38, side(.214, .324), (-.337, -.15))),
    ]
source("LG-100__001", "LG-100", [0, SHIN_Y, 0], [
    # Female key receives the actual GLB adapter's 180×100×20 integral key.
    plate([0, 0, 0], [.54, .03, .44], ankle_holes),
    *shin_solids,
    tube([0, 3.705, 0], .28, .15, .56, "x"),
])
# Cut the key through the bottom flange too; its top is closed by the beam above.
sources["LG-100__001"]["primitives"][0]["rect_holes"] = [[0, 0, .182, .102]]
item("LG-100__001", "lg-shin", "support:leg_shin_rack")
# FA-605-L, the main input harness, from the FA-02 model (07c route, read from
# models/foot-fa02/src/wiring_fix.py ROUTES['FA-605-L'] by
# fa02_identity_map.harness_route; foot mm, +X inner, +Y forward, +Z up): it
# leaves the box's port 0 and parks its shin plug along +Y at (343, 15..103,
# 1410), face to the rear, 50 mm clear of the shin beam.
import fa02_identity_map  # noqa: E402
def godot_m(p): return [p[0]/1000, p[2]/1000, -p[1]/1000]
_route = fa02_identity_map.harness_route('FA-605-L')
INPUT_ROUTE, INPUT_RADII = _route['points'], _route['radii']   # radii at the interior points (0: straight)
PLUG_FACE, PLUG_LENGTH = _route['plug']['face'], _route['plug']['length']
PLUG_ALONG = _route['plug']['axis']      # from the plug's face along its body
plug_axis = [-PLUG_ALONG[0], -PLUG_ALONG[2], PLUG_ALONG[1]]   # Godot axes; the face looks back along the plug (rearward)
plug_center = godot_m(PLUG_FACE)
socket_center = [p+.034*a for p, a in zip(plug_center, plug_axis)]
# The socket's stay leaves its inboard side for the land on the beam's inner face.
bracket_start = [socket_center[0]-.030, socket_center[1], socket_center[2]]
bracket_end = [.145, 1.535, socket_center[2]]
bracket_axis = [b-a for a, b in zip(bracket_start, bracket_end)]
bracket_center = [(a+b)/2 for a, b in zip(bracket_start, bracket_end)]
disconnect = [tube(socket_center, .024, .017, .032, plug_axis),
              tube(bracket_center, .010, 0, math.sqrt(sum(v*v for v in bracket_axis)), bracket_axis)]
sources["LG-100__001"]["primitives"] += [
    dict(shape, center=[p-o for p, o in zip(shape["center"], sources["LG-100__001"]["position"])])
    for shape in disconnect]


def collisions(solids):
    return [dict(type="box", position=s["center"], size=s["size"]) if s["shape"] == "box" else dict(type="convex", points=s["points"])
            for s in solids]


shin_collision = [dict(type="box", position=[0, 0, 0], size=[.54, .03, .44])]+collisions(shin_solids)
# A localized annular compound preserves the transverse knee opening without
# projecting its Ø560 boss envelope over the shin beam. Sixteen
# tangent boxes conservatively cover the actual ring, with at most 5.4mm of
# exterior allowance at their corners; the central axle passage remains open.
boss_segments = 16


def ring_collision(x, y, outer, inner, length):
    inner_face = inner*math.cos(math.pi/boss_segments)
    middle = (inner_face+outer)/2
    return [dict(type="box",
                 position=[x, y+middle*math.cos(angle), middle*math.sin(angle)],
                 size=[length, outer-inner_face, 2*outer*math.sin(math.pi/boss_segments)],
                 rotation_degrees=[math.degrees(angle), 0, 0])
            for angle in (math.tau*index/boss_segments for index in range(boss_segments))]


shin_collision += ring_collision(0, 3.705, .28, .15, .56)
shin_collision.append(dict(type="sphere", radius=.030,
                           position=[p-o for p, o in zip(socket_center, sources["LG-100__001"]["position"])]))
stay_length = math.sqrt(sum(v*v for v in bracket_axis))
stay_direction = [v/stay_length for v in bracket_axis]
shin_collision.append(dict(type="capsule", radius=.010, height=stay_length+.020,
    position=[p-o for p, o in zip(bracket_center, sources["LG-100__001"]["position"])],
    rotation_degrees=[math.degrees(math.atan2(stay_direction[2], stay_direction[1])), 0,
                      -math.degrees(math.asin(stay_direction[0]))]))
parts["lg-shin"]["collision_shapes"] = shin_collision
# Diagram-only subsets are explicitly not inventory or extra robot components.
source("LG-V-DISCONNECT", "LG-100", [0, 0, 0], disconnect)
source("LG-V-INPUT-PLUG", "FA-605", plug_center, [
    tube([0, 0, 0], .014, 0, .030, plug_axis),
    tube([a*.016 for a in plug_axis], .016, .007, .006, plug_axis)])
item("FA-605__001", "lg-main-input")
fork_holes = [hole(x, z, .013) for x in (-.25, .25) for z in (-.20, .20)]
fork_taps = [hole(x, z, .0105) for x in (-.25, .25) for z in (-.20, .20)]
FORK_Y = 5.1   # the fork source's origin: the knee axle


def fork(x, y, z):return span(x, y, z, FORK_Y)
def fork_slope(low, high, axis=1):return rings(low, high, axis, FORK_Y)


# The fork as modelled (LG-110-L in knee-left.glb): collision, ghost and manual
# drawing, like the shin's.
fork_solids = [
    # Crossbar and its neck under the flange.
    fork((-.365, .365), (5.705, 5.855), (-.17, .17)), fork((-.418, .418), (5.855, 5.88), (-.148, .148)),
]
for s in (-1, 1):
    def side(a, b):return tuple(sorted((s*a, s*b)))
    fork_solids += [
        fork(side(.172, .365), (5.654, 5.705), (-.144, .144)),
        # Cheek, widest at the crossbar's foot, with its two outer ribs.
        fork_slope((5.34, side(.365, .511), (-.25, .22)), (5.68, side(.365, .511), (-.2236, .2585))),
        fork_slope((5.68, side(.365, .511), (-.2236, .2585)), (5.83, side(.365, .511), (-.1635, .164))),
        fork(side(.511, .53), (5.41, 5.73), (-.193, -.147)), fork(side(.511, .53), (5.41, 5.73), (.147, .193)),
        # The knee stop's cheek, the boss's front land and the guard's rear lug.
        fork(side(.38, .495), (5.46, 5.55), (-.413, -.23)),
        fork_slope((4.93, side(.38, .453), (-.37, -.20)), (5.16, side(.38, .453), (-.439, -.20))),
        fork_slope((5.16, side(.38, .453), (-.439, -.20)), (5.30, side(.38, .453), (-.395, -.20))),
        fork(side(.681, .726), (4.93, 5.27), (.22, .452)),
        # The thigh stay's outrigger.
        fork(side(.418, .602), (5.785, 5.85), (-.138, .077)), fork(side(.53, .602), (5.85, 6.033), (-.133, .073)),
        fork(side(.53, .744), (5.974, 6.074), (-.154, 0)), fork(side(.744, .80), (5.98, 6.22), (-.17, .11)),
    ]
# Bored bosses: [centre x, outer, inner, length] of the cheek and its stepped side boss.
fork_bosses = [(s*x, *ring) for s in (-1, 1) for x, *ring in ((.43, .30, .105, .14), (.5905, .212, .1625, .181), (.613, .307, .212, .226))]
source("LG-110__001", "LG-110", [0, FORK_Y, 0], [
    plate([0, .80, 0], [.68, .04, .60], fork_taps),
    *fork_solids,
    *(tube([x, 0, 0], outer, inner, length, "x") for x, outer, inner, length in fork_bosses),
])
item("LG-110__001", "lg-knee-fork", "support:leg_fork_rack")
parts["lg-knee-fork"]["collision_shapes"] = [
    dict(type="box", position=[0, .80, 0], size=[.68, .04, .60]),
    *collisions(fork_solids),
    *(box for x, outer, inner, length in fork_bosses for box in ring_collision(x, 0, outer, inner, length)),
]
SPAR_Y = 5.94   # the beam source's origin: the middle of its fork flange


def beam(x, y, z):return span(x, y, z, SPAR_Y)
def slope(low, high, axis=1):return rings(low, high, axis, SPAR_Y)


# The beam as modelled (models/leg-3d03, brief 3): collision, ghost and manual
# drawing, like the shin's. Its hip lugs and neck collar are drawn and solid on
# it until they have build steps.
spar_solids = [
    # Foot between the fork bolts, its side gussets, and the lower box.
    beam((-.155, .155), (5.96, 6.15), (-.249, .249)), beam((-.21, .21), (5.96, 6.15), (-.195, .195)),
    slope((5.96, (-.33, .33), (-.09, .09)), (6.14, (-.40, .40), (-.09, .09))),
    slope((6.14, (-.21, .21), (-.249, .249)), (6.17, (-.39, .39), (-.293, .336))),
    beam((-.39, .39), (6.17, 7.14), (-.293, .336)),
    slope((7.14, (-.39, .39), (-.293, .336)), (7.18, (-.30, .30), (-.245, .289))),
    slope((7.18, (-.30, .30), (-.245, .289)), (7.25, (-.216, .216), (-.17, .152))),
    # Spine, open where the magnet lands.
    beam((-.16, .16), (6.18, 6.48), (-.325, -.28)), beam((-.16, .16), (6.70, 7.14), (-.325, -.28)),
    beam((-.10, .10), (6.48, 6.70), (-.31, -.28)),
    beam((-.16, -.10), (6.48, 6.70), (-.325, -.28)), beam((.10, .16), (6.48, 6.70), (-.325, -.28)),
    # Waist with its rib and the lugs' saddles, then the upper box.
    beam((-.216, .216), (7.25, 7.64), (-.17, .152)), beam((-.12, .12), (7.17, 7.60), (-.23, -.16)),
    beam((-.235, .235), (7.25, 7.60), (-.135, .095)), beam((-.15, .09), (7.25, 7.60), (.14, .172)),
    slope((7.64, (-.216, .216), (-.17, .152)), (7.72, (-.28, .28), (-.141, .30))),
    beam((-.28, .28), (7.72, 8.11), (-.141, .30)),
    slope((8.11, (-.28, .28), (-.141, .30)), (8.16, (-.229, .229), (-.141, .231))),
    # Rear bracket lands (their faces run in one to 0.455), knee cylinder lands.
    *(beam(x, (6.625, 6.885), (.30, .4045)) for x in ((-.455, -.375), (.375, .455))),
    *(beam(x, (6.19, 7.03), (-.3145, -.25)) for x in ((-.42, -.32), (.32, .42))),
    *(beam(x, (6.73, 6.99), (.165, .265)) for x in ((-.4195, -.38), (.38, .4195))),
    *(beam(x, (6.24, 6.58), (.05, .30)) for x in ((-.42, -.38), (.38, .42))),
    *(beam(x, (6.24, 6.58), (.33, .36)) for x in ((-.42, -.13), (.13, .42))),
    # Service arm: its plate and the bracket to the upper box.
    beam((-.23, .07), (8.03, 8.35), (-.49, -.44)),
    slope((-.44, (-.20, .04), (8.05, 8.22)), (-.14, (-.20, .04), (8.00, 8.15)), 2),
    # Neck collar's stop tongues.
    beam((-.22, .22), (8.44, 8.48), (-.03, .03)),
]


def hip_lug(eye, foot, arm):
    """A hip cylinder's lug carrier: its foot, the arm under the fork, and two
    ears trimmed above the pin so the cylinder can lean into them."""
    x, y, z = eye
    parts = [foot, arm]
    for side in (-1, 1):
        across = tuple(sorted((z+side*.047, z+side*.097)))
        parts += [beam((x-.085, x+.085), (7.255, y), across), beam((x-.052, x+.052), (y, y+.052), across)]
    return parts


spar_solids += hip_lug((-.339, 7.40, -.339), beam((-.281, -.235), (7.25, 7.60), (-.135, .095)), beam((-.424, -.235), (7.255, 7.31), (-.436, .095)))
spar_solids += hip_lug((.464, 7.40, -.124), beam((.235, .281), (7.25, 7.60), (-.135, .095)), beam((.235, .549), (7.255, 7.31), (-.221, .095)))
spar_solids += hip_lug((-.124, 7.40, .464), beam((-.15, .09), (7.25, 7.60), (.172, .218)), beam((-.209, .09), (7.255, 7.31), (.172, .561)))
source("LG-120__001", "LG-120", [0, SPAR_Y, 0], [
    plate([0, 0, 0], [.68, .04, .60], fork_holes),
    *spar_solids,
    tube([0, 2.60, 0], .15, 0, .76),
    tube([0, 2.3025, 0], .207, .15, .105),
    primitive("sphere", center=[0, 3.26, 0], radius=.45),
])
item("LG-120__001", "lg-thigh-spar", "support:leg_spar_rack")
parts["lg-thigh-spar"]["collision_shapes"] = [
    dict(type="box", position=[0, 0, 0], size=[.68, .04, .60]),
    *collisions(spar_solids),
    dict(type="cylinder", position=[0, 2.60, 0], radius=.15, height=.76),
    dict(type="cylinder", position=[0, 2.3025, 0], radius=.207, height=.105),
    dict(type="sphere", position=[0, 3.26, 0], radius=.45),
]
for n, x in enumerate((-.21, .21), 1):
    uid = f"LG-130__{n:03}"
    source(uid, "LG-130", [x, 5.1, 0], [tube([0, 0, 0], .149, .102, .12, "x")])
    item(uid, "lg-knee-bearing")
for n, x in enumerate((-.3175, .3175), 1):
    uid = f"LG-135__{n:03}"
    source(uid, "LG-135", [x, 5.1, 0], [tube([0, 0, 0], .18, .102, .075, "x")])
    item(uid, "lg-knee-thrust")
source("LG-140__001", "LG-140", [0, 5.1, 0], [
    tube([0, 0, 0], .1, 0, 1.0, "x"),
    tube([-.52, 0, 0], .15, 0, .04, "x"),
    # Tapped cap bores are represented as through bores in the shallow end pad.
    disc([.52, 0, 0], .15, .04, [hole(y, 0, .005) for y in (-.074, .074)], "x"),
])
item("LG-140__001", "lg-knee-axle")
source("LG-150__001", "LG-150", [.555, 5.1, 0], [
    # The model's disc: 300 mm across.
    disc([0, 0, 0], .15, .03, [hole(y, 0, .0065) for y in (-.074, .074)], "x")])
item("LG-150__001", "lg-knee-cap")


def hardware(family, key, n, position, diameter, length, washer=False, upward=False, axis="y"):
    uid = f"{family}__{n:03}"
    if washer:
        spec = CATALOGUE[key]["specification"]
        shapes = [tube([0, 0, 0], spec["outside"]/2000, spec["bore"]/2000, spec["thickness"]/1000, axis)]
    else:
        # Origin is the head-bearing face. Shank points down unless specified.
        sign = 1 if upward else -1
        if axis == "x":
            shapes = [tube([sign*length/2, 0, 0], diameter/2, 0, length, axis),
                      tube([-sign*diameter/2, 0, 0], diameter*.75, 0, diameter, axis)]
        else:
            shapes = [tube([0, sign*length/2, 0], diameter/2, 0, length, axis),
                      tube([0, -sign*diameter/2, 0], diameter*.75, 0, diameter, axis)]
    source(uid, parts[key]["family"], position, shapes)
    item(uid, key)
    return uid


leg_slots = {
    "foot": dict(assembly="foot", milestone="complete", requires=[], pose_source="FA-201__001", snap_position=[0, .8, -.7],
                 label="Prepared foot", support_required=True, source_supports=["foot_carrier"]),
    "shin": dict(accepts="lg-shin", requires=["foot"], pose_source="LG-100__001",
                 label="LG-100 · Structural shin", support_required=True, source_supports=["leg_shin_rack"]),
}
leg_pages = []


def slot(slots, sid, key, uid, requires, **extra):
    slots[sid] = dict(accepts=key, pose_source=uid, requires=list(requires), label=parts[key]["title"], **extra)
    return sid


def page(pages, title, body, ids, context=(), goal=None, objectives=None, note=None):
    if goal is None:
        pages.append(dict(title=title, body=body, slots=list(ids), view="components", context_sources=list(context)))
        return
    record = dict(title=title, goal=goal, slots=list(ids), objectives=objectives, view="components", context_sources=list(context))
    if note is not None: record["note"] = note
    pages.append(record)


page(leg_pages, "Dock the prepared foot", "Dock the finished foot on the supported leg rail.", ["foot"])
page(leg_pages, "Lower the structural shin", "Use the shin rack to lower LG-100 onto the foot adapter, key over tongue.", ["shin"], ["FA-201__001"])
flange_slots = []
for n in range(1, 5):
    bolt_uid = f"H-36090__{n:03}"
    washer_uid = fs.partner(bolt_uid)
    assert washer_uid == f"W-36__{n+20:03}"
    for uid, key in ((washer_uid, "lg-w36"), (bolt_uid, "lg-m36-90")):
        item(uid, key)
        # Preserve source-local geometry and its baked orientation. Only the
        # source origin moves +30mm to accommodate the real 30mm shin flange.
        p = fs.position(uid)
        pose = [p[0], p[1]+.03, p[2]]
        sid = f"ankle/{uid}"
        required = ["shin"] if uid == washer_uid else [f"ankle/{washer_uid}"]
        slot(leg_slots, sid, key, uid, required, snap_position=pose,
             target_offset=[0, .065 if uid == bolt_uid else .004, 0])
        flange_slots.append(sid)
page(leg_pages, "Secure the ankle flange", "Fit four W-36 washers, then four H-36090 bolts downward into FA-201.", flange_slots, ["LG-100__001", "FA-201__001"])
input_position = fs.position("FA-605__001")   # its part frame (the FA-01 origin, identity basis)
input_origin = list(input_position)
# The harness centreline: the route's straight runs joined by its bends (the
# model's fillets), sampled every 15°. Narrow capsules preserve the real cable
# route instead of treating its enclosing air as solid.
def fillet_path(points, radii, step=math.radians(15)):
    def sub(a, b): return [x-y for x, y in zip(a, b)]
    def unit(a): n = math.sqrt(sum(x*x for x in a)); return [x/n for x in a]
    def dot(a, b): return sum(x*y for x, y in zip(a, b))
    out = [list(points[0])]
    for i in range(1, len(points)-1):
        a, v, c = points[i-1], points[i], points[i+1]
        u, d = unit(sub(v, a)), unit(sub(c, v))
        theta = math.acos(max(-1.0, min(1.0, dot(u, d))))
        if radii[i-1] == 0 or theta < 1e-6:
            out.append(list(v)); continue
        inset = radii[i-1]*math.tan(theta/2)
        start = [v[k]-u[k]*inset for k in range(3)]
        end = [v[k]+d[k]*inset for k in range(3)]
        steps = max(1, math.ceil(theta/step))
        # Circular arc from start to end (tangent to both runs).
        normal = unit(sub(d, [dot(d, u)*x for x in u]))
        centre = [start[k]+normal[k]*radii[i-1] for k in range(3)]
        r0 = sub(start, centre)
        for j in range(steps+1):
            t = theta*j/steps
            out.append([centre[k]+r0[k]*math.cos(t)+u[k]*radii[i-1]*math.sin(t) for k in range(3)])
    out.append(list(points[-1]))
    return out
input_points = [godot_m(p) for p in fillet_path(INPUT_ROUTE, INPUT_RADII)]
# The plug: up from the route's end to its body's rear end, then along it to the face.
input_points += [godot_m([f+a*PLUG_LENGTH for f, a in zip(PLUG_FACE, PLUG_ALONG)]), godot_m(PLUG_FACE)]
sampled = input_points
input_collision = []
for begin, end in zip(sampled, sampled[1:]):
    delta = [b-a for a, b in zip(begin, end)]
    length = math.sqrt(sum(v*v for v in delta))
    if length < 1e-9:
        continue
    direction = [v/length for v in delta]
    input_collision.append(dict(type="capsule", radius=.011, height=length+.022,
        position=[(a+b)/2-o for a, b, o in zip(begin, end, input_origin)],
        rotation_degrees=[math.degrees(math.atan2(direction[2], direction[1])), 0,
                          -math.degrees(math.asin(direction[0]))]))
for endpoint in (input_points[0], input_points[-1]):
    input_collision.append(dict(type="sphere", radius=.026,
                                position=[p-o for p, o in zip(endpoint, input_origin)]))
parts["lg-main-input"]["collision_shapes"] = input_collision
slot(leg_slots, "main_input", "lg-main-input", "FA-605__001", flange_slots,
     snap_position=list(input_position),
     target_offset=[a-b for a, b in zip(plug_center, input_position)])
page(leg_pages, "Connect the shin disconnect", "Seat FA-605 in the FA-604 socket and plug its upper end into LG-100.", ["main_input"], ["LG-V-DISCONNECT", "FA-604__001"])
bearings = []
for n in (1, 2):
    bearings.append(slot(leg_slots, f"bearing_{n}", "lg-knee-bearing", f"LG-130__{n:03}", flange_slots))
    leg_slots[f"bearing_{n}"]["target_offset"] = [-.061 if n == 1 else .061, 0, 0]
thrust = [slot(leg_slots, f"thrust_{n}", "lg-knee-thrust", f"LG-135__{n:03}", bearings) for n in (1, 2)]
for n in (1, 2):
    leg_slots[f"thrust_{n}"]["target_offset"] = [-.039 if n == 1 else .039, 0, 0]
page(leg_pages, "Seat bearings and thrust spacers", "Fit both LG-130 bearings from opposite sides, then an LG-135 spacer at each boss end.", bearings+thrust, ["LG-100__001"])
slot(leg_slots, "fork", "lg-knee-fork", "LG-110__001", thrust,
     support_required=True, source_supports=["leg_fork_rack"])
slot(leg_slots, "axle", "lg-knee-axle", "LG-140__001", ["fork"], target_offset=[-.542, 0, 0])
page(leg_pages, "Fork and axle", "Straddle the shin boss with LG-110, then insert LG-140 from the left until its shoulder meets the fork.", ["fork", "axle"], ["LG-100__001", "LG-130__001", "LG-130__002"])
slot(leg_slots, "cap", "lg-knee-cap", "LG-150__001", ["axle"], target_offset=[.017, 0, 0])
cap_slots = ["cap"]
for n, y in enumerate((-.074, .074), 1):
    w = hardware("LG-W12", "w-12", n, [.57125, 5.1 + y, 0], .012, 0, True, axis="x")
    b = hardware("LG-H12050", "h-12050", n, [.5725, 5.1 + y, 0], .012, .05, axis="x")
    ws = slot(leg_slots, f"cap/washer_{n}", "w-12", w, ["cap"], target_offset=[.003, 0, 0])
    cap_slots += [ws, slot(leg_slots, f"cap/screw_{n}", "h-12050", b, [ws], target_offset=[.014, 0, 0])]
page(leg_pages, "Retain the knee axle", "Fit LG-150 on the axle end, then two W-12 washers and H-12050 screws from the right.", cap_slots, ["LG-110__001", "LG-140__001"])
slot(leg_slots, "spar", "lg-thigh-spar", "LG-120__001", cap_slots,
     support_required=True, source_supports=[CRANE_SUPPORT])
spar_slots = ["spar"]
for n, (x, z) in enumerate(((x, z) for x in (-.25, .25) for z in (-.20, .20)), 1):
    w = hardware("LG-W24", "washer", n, [x, 5.962, z], .024, 0, True)
    b = hardware("LG-H24100", "lg-m24-100", n, [x, 5.964, z], .024, .1)
    ws = slot(leg_slots, f"fork/washer_{n}", "washer", w, ["spar"], target_offset=[0, .003, 0])
    spar_slots += [ws, slot(leg_slots, f"fork/bolt_{n}", "lg-m24-100", b, [ws], target_offset=[0, .026, 0])]
page(leg_pages, "Join the thigh spar", "Crane LG-120 onto the LG-110 fork flange, then fit four W-24 washers and LG-H24100 bolts downward.", spar_slots, ["LG-110__001"])
leg_pages.append(dict(title="Structural leg ready", body="The leg is structurally ready. The hip assembly manual covers mounting it.", slots=list(leg_slots), view="prepared"))
leg = dict(title="Left leg · structural prototype", carry_class="equipment", bounds=[1.4, 9.65, 3.0],
           work_locations=["support"], interaction="components", service_access="assisted",
           slots=leg_slots, milestones={"structural_ready": list(leg_slots),
                                      SPAR_SECURED: spar_slots}, manual=leg_pages)

# Pelvis sources live in a frame whose Y0 plane passes through both hip centers.
source("PV-100__001", "PV-100", [0, .50, .65], [
    box([0, 0, 0], [2.7, .26, .30]),
    box([0, .35, 0], [.48, .45, .50]),
    box([-.50, .15, 0], [.18, .42, .24]),
    box([.50, .15, 0], [.18, .42, .24]),
])
source("PV-V-HIP-BALL", "LG-120", [-1.1, 0, 0], [
    primitive("sphere", center=[0, 0, 0], radius=.45), tube([0, -.64, 0], .15, 0, .45)])
ring_holes = [hole(.575*math.cos(a), .575*math.sin(a), .013)
              for a in (math.pi/4, 3*math.pi/4, 5*math.pi/4, 7*math.pi/4)]
context_sources = ["PV-100__001"]
for n, x in enumerate((-1.1, 1.1), 1):
    uid = f"PV-110__{n:03}"
    source(uid, "PV-110", [x, 0, 0], [
        primitive("hemisphere_shell", center=[0, 0, 0], inner=.456, outer=.53),
        tube([0, -.14, 0], .53, .46, .28),
        primitive("ring_plate", center=[0, -.315, 0], outer=.68, inner=.49, length=.07,
                  holes=[[h[0], h[1], .0105] for h in ring_holes]),
        box([0, .42, .50], [.46, .24, .40]),
    ])
    context_sources.append(uid)
    # The socket-to-bridge bolts are preassembled context, never loose supplies.
    for j, dx in enumerate((-.15, .15), 1):
        bolt_uid = f"PV-C-H24090__{(n-1)*2+j:03}"
        source(bolt_uid, "PV-C-H24090", [x+dx, .54, .60], [
            tube([0, -.045, 0], .012, 0, .09), tube([0, .012, 0], .018, 0, .024)])
        context_sources.append(bolt_uid)
for n, rotation in ((1, 0), (2, 180)):
    uid = f"PV-120__{n:03}"
    # Same manufactured half, rotated for the other side of the neck.
    source(uid, "PV-120", [-1.1, -.39, 0], [
        primitive("ring_plate", center=[0, 0, 0], inner=.30, outer=.68, length=.08,
                  start_degrees=180, end_degrees=360,
                  holes=[h for h in ring_holes if h[1] < 0])], [0, rotation, 0])
    item(uid, "pv-ring-half")
pelvis_slots = {"left_leg": dict(assembly="left_leg", milestone="structural_ready", requires=[],
                  pose_source="PV-V-HIP-BALL", snap_position=[-1.1, -9.2, 0], label="Structural left leg",
                  support_required=True, source_supports=[RAIL_SUPPORT])}
pelvis_pages = []
page(pelvis_pages, "Seat the supported leg", "Dock the LG-120 hip ball upward into the left socket. Keep rail support until all retaining bolts are in.", ["left_leg"], context_sources)
for n in (1, 2):
    slot(pelvis_slots, f"ring_{n}", "pv-ring-half", f"PV-120__{n:03}", ["left_leg"])
page(pelvis_pages, "Fit the split retaining ring", "Fit both PV-120 halves around the LG-120 neck from opposite sides; either half fits either side.", ["ring_1", "ring_2"], ["PV-110__001", "LG-120__001"])
ring_fasteners = []
for n, (x, z, _) in enumerate(ring_holes, 1):
    w = hardware("LG-W24", "washer", n+4, [-1.1+x, -.432, z], .024, 0, True)
    b = hardware("PV-H24140", "pv-m24-140", n, [-1.1+x, -.434, z], .024, .14, upward=True)
    ring_sid = "ring_1" if z < 0 else "ring_2"
    ws = slot(pelvis_slots, f"ring/washer_{n}", "washer", w, [ring_sid], target_offset=[0, -.003, 0])
    ring_fasteners += [ws, slot(pelvis_slots, f"ring/bolt_{n}", "pv-m24-140", b, [ws], target_offset=[0, -.026, 0])]
page(pelvis_pages, "Bolt the ring to the socket", "Fit four W-24 washers and PV-H24140 bolts upward into the left socket flange. Keep rail support while any are out.", ring_fasteners, ["PV-110__001", "PV-120__001", "PV-120__002"])
pelvis_pages.append(dict(title="Left leg structurally mounted", body="Both bolted ring halves now hold the left leg.", slots=list(pelvis_slots), view="prepared"))
pelvis = dict(title="Hip assembly · left leg installation", bounds=[3.6, 1.5, 1.5], work_locations=["fixture"],
              interaction="components", context_sources=context_sources, slots=pelvis_slots,
              milestones={"left_leg_secured": list(pelvis_slots), "structural_ready": list(pelvis_slots)}, manual=pelvis_pages)

foot = json.loads((ASSETS / "pitch-actuator-definitions.json").read_text())["assemblies"]["foot"]
foot.update(carry_class="equipment", work_locations=["support"])


def diagram(title, source_ids, context=(), offsets=None, direction=(1, 1, 1)):
    return dict(title=title, sources=list(source_ids), context=list(context),
                offsets=offsets or {}, direction=list(direction), up=[0, 1, 0], context_padding=.08)


for definition in (leg, pelvis):
    for step in definition["manual"]:
        if step["view"] != "components":
            continue
        physical = [definition["slots"][sid]["pose_source"] for sid in step["slots"]
                    if "pose_source" in definition["slots"][sid]]
        context = ["PV-V-HIP-BALL" if uid == "LG-120__001" and definition is pelvis else uid
                   for uid in step.get("context_sources", [])]
        if physical:
            # Imported future flange hardware sits 30mm below its new installed
            # seat; diagrams use the same translation as the installation slots.
            offsets = {uid: [0, .03, 0] for uid in physical if uid.startswith(("H-36090", "W-36"))}
            step["diagram_views"] = [diagram(step["title"], physical, context, offsets)]
        if step["title"] == "Connect the shin disconnect":
            step["diagram_views"] = [
                diagram("FA-605 · one complete routed harness", ["FA-605__001"], ["FA-604__001"]),
                diagram("Upper keyed plug → shin socket", ["LG-V-DISCONNECT"], ["LG-V-INPUT-PLUG"], direction=(1, .3, -1))]
        if step["title"] == "Join the thigh spar":
            step["diagram_views"] = [
                diagram("LG-120 · lower onto fork", ["LG-120__001"], ["LG-110__001"]),
                diagram("Four exposed flange bolts", physical[1:], ["LG-110__001", "LG-120__001"])]
        if step["title"] == "Seat the supported leg":
            step["diagram_views"] = [diagram("Ball enters open left socket from below", ["PV-V-HIP-BALL"], ["PV-110__001"], direction=(1, -.4, -1))]

supports = {
    "foot_carrier": {"assemblies": ["foot"]},
    RAIL_SUPPORT: {"assemblies": ["left_leg"], "assembly_ids": ["left_leg"]},
    CRANE_SUPPORT: {"parts": ["lg-thigh-spar"], "item_ids": [SPAR_UID]},
    "leg_shin_rack": {"parts": ["lg-shin"]},
    "leg_fork_rack": {"parts": ["lg-knee-fork"]},
    "leg_spar_rack": {"parts": ["lg-thigh-spar"]},
}
content = dict(version=1, parts=stock, parents=[
    dict(id="left_leg", definition="left_leg", label="Structural left leg", location="support:"+RAIL_SUPPORT, home=LAYOUT["parent_homes"]["left_leg"]),
    dict(id="pelvis", definition="pelvis", label="Gantry", location="fixture", home=LAYOUT["parent_homes"]["pelvis"]),
], supports=supports, sources=sources, context_sources=context_sources,
               source_units="metres", source_axes="Godot X robot right, Y up, -Z forward",
               joint_heights=dict(ankle=1.0, knee=5.1, hip=9.2),
               readiness="structural_ready",
               diagram_only_sources=["LG-V-DISCONNECT", "LG-V-INPUT-PLUG", "PV-V-HIP-BALL"])
content["equipment"] = dict(
    foot_mount=dict(parent="left_leg", slot="foot", support="foot_carrier"),
    leg_mount=dict(parent="pelvis", slot="left_leg", support=RAIL_SUPPORT),
    parts={uid: dict(owner=owner, slot=sid, support=support, stock_position=position)
           for uid, owner, sid, support, position in [
               ("LG-100__001", "left_leg", "shin", "leg_shin_rack", [-2, 1.5, 14]),
               ("LG-110__001", "left_leg", "fork", "leg_fork_rack", [-2, 1.5, 18]),
               ("LG-120__001", "left_leg", "spar", "leg_spar_rack", [-2, 1.5, 22]),
           ]})


def registered_images(inventory):
    """Reserve every kind with a model, even if the first copy is a blockout."""
    registry = json.loads((ASSETS / "robot-look/visual-models.json").read_text())
    # Another assembly may supply the detailed version of a shared kind
    # (for example the hip braces supply the leg's M36 washer).
    from author_visual_models import CONTENT_SPACES
    candidates = list(inventory)
    for filename, _ in CONTENT_SPACES:
        path = ASSETS / filename
        if path.exists():
            data = json.loads(path.read_text())
            candidates.extend(data.get("items", data.get("parts", [])))
    return {item["kind"] for item in candidates
            if item.get("source_id", item["instance_id"]) in registry["instances"]
            or item.get("part_id") in registry["parts"]}


def catalogue_images(check=False, definitions=None, inventory=None, descriptors=None, mirrors=None):
    """Small schematic thumbnails derived from actual descriptor primitive sizes.

    These support catalogue recognition, not rendered construction approval.
    """
    import html
    import subprocess
    definitions = parts if definitions is None else definitions
    modelled = registered_images(stock if inventory is None else inventory) & definitions.keys()
    if modelled and check:
        subprocess.run([sys.executable, str(Path(__file__).with_name("render_part_images.py")),
                        "--models-only", "--check", "--kinds", *sorted(modelled)], check=True)
    for key, definition in definitions.items():
        if key in CATALOGUE:  # Existing canonical PNGs; no component-specific icons.
            continue
        if key in modelled:
            # render_part_images.py owns this SVG. Keep the data path stable
            # through the first recipe pass, before the new content is imported.
            definition["catalogue_image"] = f"res://assets/part-images/{key}.svg"
            continue
        record = next(p for p in (stock if inventory is None else inventory) if p["kind"] == key)
        lookup = sources if descriptors is None else descriptors
        # A mirrored (right-hand) source draws its left source reflected through X.
        reflected = record["source_id"] not in lookup and record["source_id"] in (mirrors or {})
        shapes = lookup.get(mirrors[record["source_id"]] if reflected else record["source_id"], {}).get("primitives", [])
        if not shapes:  # Existing source hardware keeps its physical FA-01 mesh.
            shapes = [tube([0, 0, 0], .033, .019, .006)] if key == "lg-w36" else [
                tube([0, -.045, 0], .018, 0, .09), tube([0, .018, 0], .027, 0, .036)]
        if key.removesuffix("-right") == "lg-main-input":
            shapes = [box([0, .0, 0], [.07, .04, .04]),
                      box([.09, .14, 0], [.04, .28, .04]),
                      box([.18, .28, 0], [.18, .04, .04]),
                      box([.27, .35, 0], [.04, .14, .04]),
                      box([.27, .44, 0], [.07, .05, .04])]
        if reflected:
            shapes = deepcopy(shapes)
            for shape in shapes:
                if "center" in shape:shape["center"] = [-shape["center"][0], *shape["center"][1:]]
                if "points" in shape:shape["points"] = [[-p[0], *p[1:]] for p in shape["points"]]
        top = "ring" in key or key.endswith("w24") or key.endswith("w12") or key == "lg-w36"
        axial = key in ("lg-knee-bearing", "lg-knee-thrust")
        elements, limits = [], []
        for shape in shapes:
            if shape["shape"] == "hexa":
                lo, hi = [[f(p[i] for p in shape["points"]) for i in range(3)] for f in (min, max)]
                shape = box([(a+b)/2 for a, b in zip(lo, hi)], [b-a for a, b in zip(lo, hi)])
            p = shape.get("center", [0, 0, 0])
            x, y = (p[2], p[1]) if axial else (p[0], p[2] if top else p[1])
            if shape["shape"] in ("tube", "ring_plate"):
                radius = shape["outer"]
                axis = shape.get("axis", "y")
                if shape["shape"] == "tube" and isinstance(axis, list):  # A slanted tube: its own outline, not a box around it.
                    dx, dy = (axis[2], axis[1]) if axial else (axis[0], axis[2] if top else axis[1])
                    seen, half = math.hypot(dx, dy), shape["length"]/2
                    if seen > .05:
                        corners = [(x+end*dx*half-side*dy/seen*radius, -y-end*dy*half-side*dx/seen*radius)
                                   for end, side in ((-1, -1), (-1, 1), (1, 1), (1, -1))]
                        elements.append('<polygon points="'+" ".join(f"{cx},{cy}" for cx, cy in corners)+'"/>')
                        limits += corners
                        continue
                face = (axis == "x" and axial) or (axis == "y" and top)
                width = radius*2 if face or axis == "y" else shape["length"]
                height = radius*2 if face or axis == "x" else shape["length"]
                if shape["shape"] == "ring_plate":
                    face, width, height = True, radius*2, radius*2
                if face:
                    elements.append(f'<circle cx="{x}" cy="{-y}" r="{radius}"/>')
                    if shape["inner"]:
                        elements.append(f'<circle cx="{x}" cy="{-y}" r="{shape["inner"]}" fill="#152032"/>')
                else:
                    elements.append(f'<rect x="{x-width/2}" y="{-y-height/2}" width="{width}" height="{height}"/>')
            elif shape["shape"] == "sphere":
                width = height = shape["radius"]*2
                elements.append(f'<circle cx="{x}" cy="{-y}" r="{shape["radius"]}"/>')
            else:
                size = shape.get("size", [.2, .2, .2])
                width, height = size[0], size[2] if top else size[1]
                elements.append(f'<rect x="{x-width/2}" y="{-y-height/2}" width="{width}" height="{height}"/>')
            limits += [(x-width/2, -y-height/2), (x+width/2, -y+height/2)]
        lowx, lowy = min(p[0] for p in limits), min(p[1] for p in limits)
        highx, highy = max(p[0] for p in limits), max(p[1] for p in limits)
        scale = 76/max(highx-lowx, highy-lowy)
        tx, ty = 50-(lowx+highx)*scale/2, 46-(lowy+highy)*scale/2
        label = html.escape(definition["family"])
        svg = ('<svg xmlns="http://www.w3.org/2000/svg" width="128" height="128" viewBox="0 0 100 100">'
               '<rect width="100" height="100" rx="9" fill="#152032"/>'
               f'<g fill="#a8c4d5" stroke="#68d7bc" stroke-width="{.8/scale}" transform="translate({tx} {ty}) scale({scale})">'
               + ''.join(elements) + '</g>'
               f'<text x="50" y="95" text-anchor="middle" font-family="sans-serif" font-size="8" fill="#ffffff">{label}</text></svg>\n')
        path = ASSETS / "part-images" / f"{key}.svg"
        if check:
            assert same_text(path.read_text(), svg), f"Regenerate {path.name}"
        else:
            path.write_text(svg)
        definition["catalogue_image"] = f"res://assets/part-images/{key}.svg"


def audit():
    audit_standard_hardware(parts)
    ids = [p["instance_id"] for p in stock]
    assert len(ids) == len(set(ids)) == 40, len(ids)
    assert len(leg_slots) == 31 and len(pelvis_slots) == 11
    assert set(ids) == {s["pose_source"] for d in (leg, pelvis) for s in d["slots"].values() if "accepts" in s}
    for definition in (leg, pelvis):
        coverage = Counter(s for p in definition["manual"] if p["view"] == "components" for s in p["slots"])
        assert coverage == Counter({s: 1 for s in definition["slots"]})
        resolved = set()
        for p in definition["manual"]:
            if p["view"] != "components":
                continue
            for sid in p["slots"]:
                assert set(definition["slots"][sid]["requires"]) <= resolved, sid
                resolved.add(sid)
    base = json.loads((ASSETS / "pitch-workshop.json").read_text())
    assert not set(ids) & {p["instance_id"] for p in base["parts"]}
    assert all(p["source_id"] in sources or p["source_id"] in fs.RECORDS for p in stock)
    for definition in (leg, pelvis):
        for spec in definition["slots"].values():
            assert all(sid in supports for sid in spec.get("source_supports", []))
    for record in stock:
        if record["location"].startswith("support:"):
            assert record["location"].removeprefix("support:") in supports


def record_patch(base, changed):
    """Replace declared fields and explicitly remove absent fields."""
    patch = {}
    updates = {key: deepcopy(value) for key, value in changed.items()
               if key not in base or base[key] != value}
    removed = [key for key in base if key not in changed]
    if updates: patch["set"] = updates
    if removed: patch["remove"] = removed
    return patch


def assembly_patch(base, changed):
    patch = record_patch({k: v for k, v in base.items() if k != "slots"},
                         {k: v for k, v in changed.items() if k != "slots"})
    assert base["slots"].keys() == changed["slots"].keys(), "Slot inventory changes need explicit recipe authoring"
    slots = {sid: record_patch(base["slots"][sid], values)
             for sid, values in changed["slots"].items() if base["slots"][sid] != values}
    if slots: patch["slots"] = slots
    return patch


def materialize_overlay(base, overlay):
    """Audit the same shallow field / slot patch contract as runtime."""
    data = deepcopy(base)
    for field in ("parts", "assemblies"):
        data.setdefault(field, {}).update(deepcopy(overlay.get(field, {})))
    for owner, patch in overlay.get("assembly_patches", {}).items():
        definition = data["assemblies"][owner]
        for key in patch.get("remove", []): definition.pop(key, None)
        definition.update(deepcopy(patch.get("set", {})))
        for sid, fields in patch.get("slots", {}).items():
            slot = definition["slots"][sid]
            for key in fields.get("remove", []): slot.pop(key, None)
            slot.update(deepcopy(fields.get("set", {})))
    return data


def robot_documents(check=False):
    """Complete prepared-foot journey, patching the canonical slot graph."""
    rail, crane = RAIL_SUPPORT, CRANE_SUPPORT
    workshop_layout = json.loads((ASSETS / "workshop-layout.json").read_text())
    trial_leg, trial_pelvis = deepcopy(leg), deepcopy(pelvis)
    security = {
        "shin": ["shin"] + flange_slots,
        "fork": ["fork", "axle"] + cap_slots,
        "spar": spar_slots,
    }
    for task, secured in security.items():
        trial_leg["slots"][task]["source_supports"] = [crane]
        trial_leg["milestones"][task + "_secured"] = list(secured)
    # The cap goes on an axle driven home by the hand ram (knee_ram.gd).
    trial_leg["slots"]["cap"].update(requires_state=dict(machine="knee_ram", state={"left_leg": "home"}), state_refusal="Drive the knee axle in")
    pages = []
    pages.append(dict(title="Prepared foot, empty leg rail", view="overview", slots=[], body="Build the leg on the finished foot. The hip assembly manual covers mounting it."))
    page(pages, "Deliver the foot", "", [], goal="Crane the finished foot from its store onto the foot rig.", objectives=[
        dict(op="operate", machine=CRANE, command="pickup", task="foot"),
        dict(op="operate", machine=CRANE, command="down"),
        dict(op="connect", machine=CRANE),
        dict(op="operate", machine=CRANE, command="up"),
        dict(op="operate", machine=CRANE, command="go:receiver", task="foot"),
        dict(op="operate", machine=CRANE, command="down"),
        dict(op="operate", machine=CRANE, command="up")])
    # The foot rig's controls, one mechanism each (controls.md, foot rig): lift to TRAVEL, drive to the leg rig, turn to seat.
    page(pages, "Dock the prepared foot", "", ["foot"], goal="Hand the foot from the foot rig to the leg rig.", objectives=[
        dict(op="operate", machine="foot_carrier", command="lift:travel"),
        dict(op="operate", machine="foot_carrier", command="drive:rig"),
        dict(op="seat", slot="foot", via=dict(machine="foot_carrier", command="turn:seat"))],
        note=dict(at=0, text="The leg rig must be home in the Limb Bay with neutral roll."))
    def delivery(title, task, uid, receiver):
        page(pages, title, "", [task], goal=f"Crane {uid} from its rig onto the {receiver}.", objectives=[
            dict(op="operate", machine=CRANE, command="pickup", task=task),
            dict(op="operate", machine=CRANE, command="down"),
            dict(op="connect", machine=CRANE),
            dict(op="operate", machine=CRANE, command="up"),
            dict(op="operate", machine=CRANE, command="go:receiver", task=task),
            dict(op="seat", slot=task, via=dict(machine=CRANE, command="down")),
        ])
    def engage(group):
        return [dict(op="operate", machine="joint_restraints", command=f"engage:left_leg:{group}:{side}")
                for side in ("outboard", "inboard")]
    delivery("Deliver the structural shin", "shin", "LG-100", "foot adapter")
    page(pages, "Secure the ankle flange", "", flange_slots, ["LG-100__001", "FA-201__001"], goal="Bolt the shin flange, slide both ankle braces home, then release the magnets.", objectives=[dict(op="fit", slots=list(flange_slots))] + engage("ankle") + deepcopy(RELEASE), note=dict(at=0, text="Insert the bolts from the knee side, toward the foot."))
    # Leg S03 and foot T05 (leg holder Revision 3.1): the tailstock fork takes
    # sole pallet #1's lug pins, then the foot rig backs off the pallet, lowers
    # under the portal carriage and goes home, one control per mechanism.
    # Players know the tailstock as the foot clamp, the headstock as the hip clamp.
    # Rig redesign (leg.md): the foot clamp lift lowers the carriage first, its
    # own lever; then the fork's handle pushes it onto the pallet's pins.
    page(pages, "Clamp the foot", "", [], goal="Lower the foot clamp lift, push the foot clamp in, then back the foot rig off and send it home.", objectives=[
        dict(op="operate", machine="leg_rail", command="carriage:lower"),
        dict(op="operate", machine="leg_rail", command="support:under"),
        dict(op="operate", machine="foot_carrier", command="drive:back_off"),
        dict(op="operate", machine="foot_carrier", command="lift:low"),
        dict(op="operate", machine="foot_carrier", command="turn:upright"),
        dict(op="operate", machine="foot_carrier", command="drive:home"),
        dict(op="operate", machine="foot_carrier", command="lift:home")])
    page(pages, "Connect the shin disconnect", "", ["main_input"], ["FA-604__001", "LG-100__001"], goal="Plug the main input harness into the foot socket and the shin socket.", objectives=[dict(op="fit", slots=["main_input"])], note=dict(at=0, text="Reach the harness from the side away from the part rigs."))
    page(pages, "Seat bearings and thrust spacers", "", bearings + thrust, ["LG-100__001"], goal="Fit both knee bearings, then a thrust spacer at each end of the knee boss.", objectives=[dict(op="fit", slots=list(bearings)), dict(op="fit", slots=list(thrust))], note=dict(at=0, text="Keep the marked knee axle aisle clear."))
    delivery("Deliver the knee fork", "fork", "LG-110", "shin knee boss and thrust spacers")
    page(pages, "Insert the knee axle", "", ["axle"], ["LG-110__001"], goal="Slide the knee axle into the knee from the walkway, then swing the ram until the axle is home.", objectives=[dict(op="fit", slots=["axle"]), dict(op="operate", machine="knee_ram", command="drive:left_leg")], note=dict(at=1, text="Hold S to draw the ram back. Let go of S to swing."))
    assert cap_slots[0] == "cap"
    page(pages, "Retain the knee axle", "", cap_slots, ["LG-110__001", "LG-140__001"], goal="Cap the axle, slide both knee braces home, then release the magnets.", objectives=[dict(op="fit", slots=[cap_slots[0]]), dict(op="fit", slots=list(cap_slots[1:]))] + engage("knee") + deepcopy(RELEASE), note=dict(at=0, text="Work from the side opposite the axle aisle."))
    delivery("Deliver the Upper-leg beam", "spar", "LG-120", "fork flange")
    page(pages, "Fasten the Upper-leg beam flange", "", spar_slots[1:], ["LG-110__001", "LG-120__001"], goal="Bolt the beam flange, slide both flange braces home, then release the magnets.", objectives=[dict(op="fit", slots=list(spar_slots[1:]))] + engage("beam") + deepcopy(RELEASE), note=dict(at=0, text="Bolt from the hip side with M24 × 100, not the hip's M24 × 140."))
    # The turnover is parked with no control (rig redesign B4-B7): no rear work.
    pages.append(dict(title="Structural leg ready", view="prepared", slots=[], body="To park, pull back the foot clamp and push the table lever to the far left (PARK)."))
    pages.append(dict(title="Supported construction recovery", view="overview", slots=[], body="Before fitting the shin, open the foot clamp, raise the clamp lift and tip the foot upright."))
    # Foot T06 (leg holder Revision 3.2: one pallet), after the left leg's
    # release page: the docking chapter lists it; the right leg drops it.
    page(pages, "Recover the sole pallet", "", [], goal="Hand sole pallet #1 back to the foot rig and send it home.", objectives=[
        dict(op="operate", machine="leg_rail", command="support:under"),
        dict(op="operate", machine="foot_carrier", command="lift:travel"),
        dict(op="operate", machine="foot_carrier", command="drive:rig"),
        dict(op="operate", machine="foot_carrier", command="turn:under"),
        dict(op="operate", machine="foot_carrier", command="lift:pallet"),
        dict(op="operate", machine="foot_carrier", command="drive:in"),
        dict(op="operate", machine="leg_rail", command="support:open"),
        dict(op="operate", machine="leg_rail", command="carriage:raise"),
        dict(op="operate", machine="foot_carrier", command="turn:upright"),
        dict(op="operate", machine="foot_carrier", command="drive:home"),
        dict(op="operate", machine="foot_carrier", command="lift:handover")])
    trial_leg["manual"] = pages
    pages = []
    page(pages, "Seat the leg in the hip assembly", "", ["left_leg"], context_sources,
         goal="Raise the finished leg into the left hip.",
         objectives=[
             # The hip clamp is parked with no control (rig redesign B4-B7).
             dict(op="operate", machine="leg_rail", command="support:away"),
             dict(op="operate", machine="leg_rail", command="table:hip"),
             # The walkway rests at STOW (B7): the row shows only if moved.
             # The leg cart's rider passes under the other walkway too.
             dict(op="operate", machine="leg_rail", command="gallery_l:stow", hide_when_met=True),
             dict(op="operate", machine="leg_rail", command="gallery_r:stow", hide_when_met=True),
             dict(op="operate", machine="leg_rail", command="travel:bay"),
             dict(op="operate", machine="workshop_access", command="lower_open"),
             dict(op="seat", slot="left_leg", via=dict(machine="leg_rail", command="rise")),
             dict(op="operate", machine="workshop_access", command="lower_close"),
         ])
    for half, pairs in ((1, (3, 4)), (2, (1, 2))):
        ordinal = "first" if half == 1 else "second"
        page(pages, "Carry retaining half " + str(half), "", ["ring_" + str(half)], ["PV-110__001", "PV-V-HIP-BALL"],
             goal=f"Fit the {ordinal} retaining half around the hip neck.",
             objectives=[dict(op="fit", slots=["ring_" + str(half)])],
             note=dict(at=0, text="Ride the lift shelf up, one half per trip."))
        ids = [sid for n in pairs for sid in ("ring/washer_" + str(n), "ring/bolt_" + str(n))]
        fasten_note = None if half == 1 else dict(at=0, text="Work from the 8.4 m hip decks and front wings.")
        page(pages, "Fasten retaining half " + str(half), "", ids, ["PV-110__001", "PV-120__%03d" % half],
             goal=f"Bolt the {ordinal} half to the socket flange from underneath.",
             objectives=[dict(op="fit", slots=list(ids))],
             note=fasten_note)
    # Empty return: the right strongback's clamps lever grabs, which makes the
    # right leg active (NEXT LEG is cut, rig redesign B5). Foot T06 (the sole
    # pallet's recovery) follows on the left leg's last page.
    pages.append(dict(title="Release the leg rig", view="components", slots=[],
        goal="Let the hip carry the leg, then drive the empty rig home for the next leg.",
        objectives=[
            dict(op="operate", machine="leg_rail", command="clamps:release"),
            dict(op="operate", machine="leg_rail", command="lower"),
            dict(op="operate", machine="leg_rail", command="travel:home"),
            dict(op="operate", machine="leg_rail", command="table:build"),
            dict(op="operate", machine="leg_rail", command="clamps:grab_right"),
        ]))
    pages.append(dict(title="Lower the unfastened leg", view="overview", slots=[], body="Before fitting hip retention, hold Lower on the tower to take the leg off."))
    trial_pelvis["manual"] = pages
    for definition in (trial_leg, trial_pelvis):
        for step in definition["manual"]:
            if step["view"] == "components":
                physical = [definition["slots"][sid]["pose_source"] for sid in step["slots"]]
                step["diagram_views"] = [diagram(step["title"], physical, step.get("context_sources", []))]
    hand_kinds = {kind for kind, spec in parts.items() if spec.get("carry_class") in ("hand", "two_hand")} | {"pv-ring-half"}
    for asset in ("assembly-definitions.json", "pitch-actuator-definitions.json"):
        for kind, spec in json.loads((ASSETS / asset).read_text())["parts"].items():
            if spec.get("carry_class") in ("hand", "two_hand"): hand_kinds.add(kind)
    shelf_support = dict(parts=sorted(hand_kinds))
    added_supports = {rail: dict(assemblies=["left_leg"], assembly_ids=["left_leg"]), crane: {}}
    for lift in workshop_layout["workshop"]["elevators"].values():
        for support_id in lift["shelf"]["supports"]:
            added_supports[support_id] = deepcopy(shelf_support)
    added_supports[crane] = dict(parts=["lg-shin", "lg-knee-fork", "lg-thigh-spar"], item_ids=["LG-100__001", "LG-110__001", "LG-120__001"])
    equipment = deepcopy(content["equipment"])
    for task in workshop_layout["crane"]["tasks"].values():
        if task["load_uid"] not in equipment["parts"]:continue
        info = equipment["parts"][task["load_uid"]]
        assert info["slot"] == task["slot"] and info["support"] == task["source_support"]
        info["delivery_support"] = task["support"]
        info["stock_position"] = list(task["source_pose"]["position"])
    trial = dict(version=1, parts=deepcopy(stock), parents=deepcopy(content["parents"]), supports=added_supports, equipment=equipment,
        robot=dict(staged_slots={"left_leg": [], "pelvis": []}, playable_slots={"left_leg": list(leg_slots), "pelvis": list(pelvis_slots)}, controlled_mount_slots=["left_leg.foot", "pelvis.left_leg"]))
    trial_parts = {"lg-knee-axle": deepcopy(parts["lg-knee-axle"])}
    trial_parts["lg-knee-axle"]["handling"] = dict(rotation_degrees=[90, 90, 0])
    # The transport contacts are the frames' own faces, not drives, armor or
    # extra inventory. The leg holder's upper nose presses on the fork's lug
    # (`fork_solids`): keep that face if the lug changes.
    trial["sources"] = {}
    for uid in ("PV-110__001", "PV-110__002"):
        descriptor = deepcopy(sources[uid])
        # The old rear gusset intruded into the ball's swept volume at the
        # final 47 mm of docking. Keep the socket centre and mounting interface;
        # lift the gusset's lower face above the spherical bearing cavity.
        descriptor["primitives"][-1]["center"][1] = .48
        trial["sources"][uid] = descriptor
    descriptor = deepcopy(sources["LG-100__001"])
    center = [0, 2.8-SHIN_Y, 0]
    descriptor["primitives"].append(dict(shape="box", center=center, size=[1.6,.24,.20]))
    trial["sources"]["LG-100__001"] = descriptor
    trial["sources"]["LG-120__001"] = deepcopy(sources["LG-120__001"])
    trial_parts["lg-shin"] = deepcopy(parts["lg-shin"])
    trial_parts["lg-shin"]["collision_shapes"].append(dict(type="box", position=center, size=[1.6,.24,.20]))
    trial_parts["lg-thigh-spar"] = deepcopy(parts["lg-thigh-spar"])
    from author_hip_interfaces import extend
    extend(trial, trial_parts, trial_leg, trial_pelvis, diagram)
    from author_right_leg import extend as right_leg_content
    mirrored=right_leg_content(ASSETS,trial,trial_parts,trial_leg,trial_pelvis,parts,sources,workshop_layout)
    from author_pelvis import extend as prepared_pelvis
    prepared_pelvis(trial,trial_pelvis,workshop_layout)
    from author_chest import extend as prepared_chest
    chest=prepared_chest(trial,trial_parts,trial_pelvis,workshop_layout,diagram)
    from author_core import extend as core_dock
    core_dock(trial,chest,workshop_layout,diagram)
    from author_backpack import extend as prepared_backpack
    backpack=prepared_backpack(trial,chest,workshop_layout,trial_parts,diagram)
    from author_arms import extend as prepared_arms
    arms=prepared_arms(trial,workshop_layout,chest)
    from author_cassette import extend as prepared_cassette
    cassette=prepared_cassette(trial,workshop_layout)
    from author_shoulders import extend as shoulder_connections
    shoulder_connections(trial,chest,arms,trial_parts,diagram)
    from author_pauldrons import extend as pauldrons_content
    pauldrons=pauldrons_content(trial,chest,arms,trial_parts,workshop_layout,diagram)
    from author_head import extend as head_content
    head=head_content(trial,chest,trial_parts,workshop_layout,diagram)
    # Leg holder Revision 3.3: sole pallet #1 rides the crane to its rest.
    from author_sole_pallets import extend as sole_pallet_content
    sole_pallet=sole_pallet_content(trial,workshop_layout)
    from author_manual_progress import bind, bind_procedures
    chapter_document = json.loads((ASSETS / "manual-chapters.json").read_text())
    bound = {"left_leg": trial_leg, "pelvis": trial_pelvis, "chest": chest, **mirrored}
    chapters, retired = generated_chapters(chapter_document["chapters"], bound)
    from author_gantry_manual import bind_fronts
    gantry_procedures = bind_fronts(bound, chapters)
    bind(bound, chapters)
    # A page a later overlay retires is still bound on its own (its mirror is live).
    bind(bound, [dict(steps=retired)])
    # The left leg teaches each physical control; the right leg repeats the goal
    # with a link back to that first procedure page.
    titled = lambda title: [["pelvis", i] for i, p in enumerate(trial_pelvis["manual"]) if p["title"] == title]
    procedures = bind_procedures(bound, chapters, {
        "leg_delivery": dict(title="Jog the leg to its hip", machines=["leg_rail", "workshop_access"], pages=titled("Seat the leg in the hip assembly")),
        "leg_return": dict(title="Release the leg rig and drive it home", machines=["leg_rail", "foot_carrier"], pages=titled("Release the leg rig")),
        **gantry_procedures,
    })
    assert chapter_document.get("procedures") == procedures, "Set manual-chapters.json procedures to " + json.dumps(procedures)
    from author_crane_ride import ride_pages
    ride_pages(bound)
    release_after_braces(bound)
    # Crane trips of the foot and hip overlays (foot_cradle, hip_bearing) carry
    # parts those overlays own; their stock positions are set there.
    for task in workshop_layout["crane"]["tasks"].values():
        if task.get("payload")!="assembly" and task["load_uid"] in trial["equipment"]["parts"]:
            trial["equipment"]["parts"][task["load_uid"]]["stock_position"]=list(task["source_pose"]["position"])
    from part_numbers import apply as number_parts
    number_parts(trial_parts, trial["parts"], [trial_leg, trial_pelvis, chest, backpack, cassette, sole_pallet, arms, pauldrons, head, mirrored, trial])
    catalogue_images(check, {key: value for key,value in trial_parts.items() if key not in parts and "catalogue_image" not in value},trial["parts"],trial["sources"],trial["mirror_sources"])
    import chest_on_waist
    chest_on_waist.receivers(trial, chest, trial_pelvis)
    return {"robot-definitions.json": dict(version=1, parts=trial_parts, assemblies={"pelvis": trial_pelvis,"chest":chest,"backpack":backpack,"arm_cassette":cassette,**arms,**pauldrons,**head,**mirrored,"sole_pallet":sole_pallet}, assembly_patches={"left_leg": assembly_patch(leg, trial_leg)}), "robot-content.json": trial}


def generated_chapters(chapters, recipes):
    """manual-chapters.json names pages as the runtime shows them. Map those
    steps onto this chain's manuals: pages a later overlay retires by title
    (foot-build-definitions.json `manual_removals`) shift the indices after
    them, and pages it appends (the hip overlay's pelvis pages) are not here.
    Returns the mapped chapters and the retired pages' steps."""
    removals = json.loads((ASSETS / "foot-build-definitions.json").read_text()).get("manual_removals", {})
    live, retired = {}, []
    for owner, titles in removals.items():
        manual = recipes[owner]["manual"]
        live[owner] = [i for i, p in enumerate(manual) if p.get("title") not in titles]
        retired += [[owner, i] for i, p in enumerate(manual) if p.get("title") in titles]
    mapped = []
    for chapter in chapters:
        steps = []
        for owner, index, *rest in chapter.get("steps", []):
            if owner == "left_leg" and chapter["id"] in ("left_leg_build", "left_calf", "left_leg_dock") and index >= len(live.get(owner, recipes[owner]["manual"])):
                continue  # author_leg_armour.py's manual_append
            if owner in recipes and index >= len(recipes[owner]["manual"]):
                # author_hip_build.py's manual_append: the hip chapters and its
                # gantry-side armour pages at the end of each dock (HL/HR-19/20).
                assert owner == "pelvis" and (chapter["id"].startswith("hip_") or chapter["id"] in ("left_leg_dock", "right_leg_dock")), (chapter["id"], owner, index)
                continue
            steps.append([owner, live[owner][index] if owner in live else index, *rest])
        mapped.append(dict(chapter, steps=steps) if "steps" in chapter else chapter)
    return mapped, retired


def audit_robot(documents):
    overlay, trial = documents["robot-definitions.json"], documents["robot-content.json"]
    audit_standard_hardware({**parts, **overlay["parts"]})
    recipes = materialize_overlay(dict(parts=parts, assemblies={"left_leg": leg, "pelvis": pelvis}), overlay)["assemblies"]
    assert set(overlay["assemblies"]) == {"pelvis","chest","backpack","arm_cassette","sole_pallet","left_arm","right_arm","left_pauldron","right_pauldron","right_leg","right_foot","right_heel_pad","right_pitch_actuator","head_baseplate","head_left","head_right","head_top","head_crown"}
    for side in ["left","right"]:
        recipe=recipes[side+"_arm"]
        assert len(recipe["context_sources"])==22 and recipe["slots"]=={}
        assert recipe["supplied_milestones"]==["prepared"]
        mass=sum(trial["sources"][uid]["mass_kg"] for uid in recipe["context_sources"])
        moment=sum(trial["sources"][uid]["mass_kg"]*trial["sources"][uid]["mass_center"][2] for uid in recipe["context_sources"])
        assert mass==2033 and .75<moment/mass<4.40
    assert set(recipes["left_arm"]["context_sources"]).isdisjoint(recipes["right_arm"]["context_sources"])
    assert len(trial["parts"]) == len({p["instance_id"] for p in trial["parts"]}) == 380
    assert Counter(p["kind"] for p in trial["parts"])["washer"] == 28
    playable={owner:recipes[owner] for owner in ["left_leg","right_leg","pelvis","chest"]}
    assert sum(len(r["slots"]) for r in playable.values()) == 261
    for owner, recipe in playable.items():
        coverage = Counter(sid for step in recipe["manual"] if step["view"] == "components" for sid in step["slots"])
        assert coverage == Counter({sid: 1 for sid in recipe["slots"]})
        assert all(not step["slots"] for step in recipe["manual"] if step["view"] != "components")
        resolved = set()
        for step in recipe["manual"]:
            for sid in step["slots"]:
                assert set(recipe["slots"][sid]["requires"]) <= resolved
                resolved.add(sid)
        for sid, spec in recipe["slots"].items():
            if owner not in ["left_leg","pelvis"] or sid not in {"left_leg": leg, "pelvis": pelvis}[owner]["slots"]:continue
            assert spec["requires"] == ({"left_leg": leg, "pelvis": pelvis}[owner])["slots"][sid]["requires"]
            assert spec["pose_source"] == ({"left_leg": leg, "pelvis": pelvis}[owner])["slots"][sid]["pose_source"]
    assert recipes["pelvis"]["milestones"]["left_ring_secured"] == pelvis["milestones"]["left_leg_secured"]
    left=set(recipes["pelvis"]["milestones"]["left_leg_secured"])
    right=set(recipes["pelvis"]["milestones"]["right_leg_secured"])
    assert left.isdisjoint(right) and left|right|set(recipes["pelvis"]["milestones"]["chest_connected"])==set(recipes["pelvis"]["slots"])
    needed=Counter(spec["accepts"] for recipe in playable.values() for spec in recipe["slots"].values() if "accepts" in spec)
    extension_ids={part["instance_id"] for part in stock}|{"R-"+part["instance_id"] for part in stock}
    extension_ids |= {part["instance_id"] for part in trial["parts"] if part["kind"].startswith(("pv-","ch-","bp-","sh-","pd-","hd-")) or part["instance_id"].startswith(("LG-W12__","R-LG-W12__"))}
    assert needed == Counter(part["kind"] for part in trial["parts"] if part["instance_id"] in extension_ids)
    assert trial["robot"]["staged_slots"] == {"left_leg": [], "right_leg": [], "pelvis": []}
    for task in ("shin", "fork", "spar"):
        assert recipes["left_leg"]["slots"][task]["source_supports"] == [CRANE_SUPPORT]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Audit and compare all generated base and robot assets")
    args = parser.parse_args()
    checking = args.check
    audit()
    from part_numbers import apply as number_parts
    number_parts(parts, stock, [leg, pelvis, foot, content])
    # Catalogue images are stable inputs in this consolidation; a recipe check
    # still verifies their generator bytes and records their authored paths.
    catalogue_images(check=checking)
    generated = {
        "leg-prototype-definitions.json": dict(version=1, parts=parts, assemblies={"left_leg": leg, "pelvis": pelvis, "foot": foot}),
        "leg-prototype-content.json": content,
        **robot_documents(checking),
    }
    audit_robot(generated)
    assert leg["milestones"][SPAR_SECURED] == spar_slots
    assert not {"leg_hoist", "leg_fixture", "pelvis_ring_rack_1", "pelvis_ring_rack_2"} & supports.keys()
    assert all(record["location"] == "bin" for record in stock if record["kind"] == "pv-ring-half")
    for name, document in generated.items():
        encoded = json.dumps(document, indent=2, ensure_ascii=False) + "\n"
        if checking:
            assert same_text((ASSETS / name).read_text(), encoded), f"Regenerate {name} with author_leg_prototype.py"
        else:
            (ASSETS / name).write_text(encoded)
    print("LEG_CONTENT_AUDIT PASS: shared layout; 40 base identities; robot workshop 380 extension identities, 261 playable leg/hip/torso slots; matches files="+str(checking))
