"""Author knee-cylinders.json: both left knee cylinders, built piece by piece on
the workbench and then pinned into the leg (design/game/build-detail.md).

One definition, `knee_cylinder` (49 pieces), and two builds of it, knee_1 and
knee_2; either one fits either side of the knee. Its root is the ROD, lying on
its own shelf: the works go together on it in the open, and the barrel slides
over them. Poses are in the leg's source space, cylinder 1's place there, so
the models (robot-look/knee-cylinder.glb) and these sources agree.

- Finished pieces: pose and box from the model, except where PIECES says better.
- The works (seals, rings, check valve, plugs, nipples): the sizes of
  design/legs/model-briefs/04b-knee-cylinder-works.md, drawn as simple shapes
  until their models arrive.
- The leg's slots for the cylinders, their eye pins and keepers, and the two
  pages that fit them, are added to the left leg after author_leg_armour.py's.

Run after author_leg_armour.py; it puts the pages in the chapter
(`with_steps`), so run it again after a change to the number of pages here.

python3 game/workshop/tools/author_knee_cylinders.py [--check]
"""
from manual_views import split_view
import argparse
import json
import math

import author_leg_armour as armour
import glb_io
from author_leg_armour import ASSETS, BOLTS, OWNER, SHARED, WASHERS, godot, key_of, r

PATH = ASSETS / "knee-cylinders.json"
MODEL = ASSETS / "robot-look" / "knee-cylinder.glb"
DRIVE = ASSETS / "robot-look" / "knee-drive-left.glb"
C = "knee_cylinder"
BUILDS = ("knee_1", "knee_2")
# The chapter page each cylinder's pages follow: its own lower bracket is on by then.
AFTER = ("Cradle and knee bracket, outer side", "Inner lower knee bracket")
KINDS = {
    "LG-341": ("Knee cylinder barrel", "two_hand"),
    "LG-342": ("Knee gland nut", "pocket"),
    "LG-343": ("Knee cylinder rod", "two_hand"),
    "LG-344": ("Knee rod eye", "pocket"),
    "LG-347": ("Knee eye bearing", "pocket"),
    "LG-348": ("Eye bearing ring", "pocket"),
    "LG-349": ("Knee valve block", "pocket"),
    "LG-350": ("Rod-eye lock collar", "pocket"),
    "LG-351": ("Rod wiper", "pocket"),
    "LG-352": ("Position sensor", "pocket"),
    "LG-353": ("Knee index rail", "hand"),
    "LG-354": ("Knee index pin", "pocket"),
    "LG-355": ("Piston wear ring", "pocket"),
    "LG-356": ("Position magnet ring", "pocket"),
    "LG-357": ("Piston seal", "pocket"),
    "LG-358": ("Rod seal", "pocket"),
    "LG-359": ("Gland O-ring", "pocket"),
    "LG-360": ("Check-valve poppet", "pocket"),
    "LG-361": ("Check-valve spring", "pocket"),
    "LG-362": ("Check-valve plug", "pocket"),
    "LG-363": ("Valve port plug", "pocket"),
    "LG-364": ("Valve port seal", "pocket"),
    "LG-365": ("Grease nipple", "pocket"),
    "LG-P95280": ("Knee cylinder pin", "pocket"),
    "LG-K95": ("Knee pin keeper", "pocket"),
}
# The rod lies on the deck aisle 1 keeps for it (`rests`), so it has no bin.
HALL_BAYS = [f for f in KINDS if f != "LG-343"]
KIT_ROTATIONS = {"LG-341": [0, 0, 90], "LG-353": [0, 0, 90]}
# Both rods along that deck, the first one in front.
ROD_HOMES = [[8.6, 1.215, -9.05], [8.35, 1.215, -9.05]]
# Cylinder frame (metres): x out from the leg, y along it from the upper eye
# (the origin) to the rod eye, z towards the leg's rear. The rod eye's middle:
EYE = 1.779
ROD_MIDDLE = 1.2375
MIDDLE = .8895  # of the finished cylinder, eye to eye end
S2 = math.sqrt(.5)


def tube(center, outer, inner, length, axis="y"):
    return dict(shape="tube", center=[r(v) for v in center], outer=r(outer), inner=r(inner), length=r(length), axis=axis if isinstance(axis, str) else [r(v) for v in axis])


def box(center, size):
    return dict(shape="box", center=[r(v) for v in center], size=[r(v) for v in size])


def ring(bore, outside, a0, a1):
    """A band round the cylinder's axis, sizes in mm as the brief gives them."""
    return [tube([0, (a0 + a1) / 2000, 0], outside / 2000, bore / 2000, (a1 - a0) / 1000)]


def nipple(eye, along):
    """On the eye's rim, out along the leg's front and the cylinder's free end."""
    way = [0, along * S2, -S2]
    at = lambda mm: [way[k] * mm / 1000 + (eye if k == 1 else 0) for k in range(3)]
    return [tube(at(86.5), .004, 0, .007, way), tube(at(92.5), .007, 0, .005, way), tube(at(97), .003, 0, .004, way),
            dict(shape="sphere", center=[r(v) for v in at(99.5)], radius=.004)]


VALVE = [-.139, .29]  # the check valve's axis, along z; its mouth faces the leg's front
across = lambda z0, z1, outer, inner=0: tube([VALVE[0], VALVE[1], -(z0 + z1) / 2000], outer / 2000, inner / 2000, (z1 - z0) / 1000, "z")
inward = lambda a, x0, x1, outer, inner=0: tube([(x0 + x1) / 2000, a / 1000, 0], outer / 2000, inner / 2000, (x1 - x0) / 1000, "x")


def eye(at):
    return tube([0, at, 0], .105, .075, .17, "x")


# slot: (family, shapes in the cylinder's frame, group, waits for, aim point or None for the middle)
PIECES = [
    ("root", "LG-343", [tube([0, .83, 0], .0615, 0, .07), tube([0, 1.2725, 0], .045, 0, .815)], "rod", [], None),
    ("rod_seal", "LG-358", ring(91, 107.4, 876.5, 889.5), "barrel", ["root"], None),
    ("gland", "LG-342", [tube([0, .93, 0], .075, .046, .109)], "barrel", ["rod_seal"], None),
    ("gland_ring", "LG-359", ring(123.6, 141.6, 925.5, 934.5), "barrel", ["gland"], None),
    ("wiper", "LG-351", ring(91, 109, 970.5, 985), "barrel", ["gland"], None),
    # The O-ring passes the bare piston, so the piston's own rings wait for it.
    ("wear_ring_1", "LG-355", ring(116, 123.6, 847.75, 858.75), "rod", ["gland_ring"], None),
    ("piston_seal", "LG-357", ring(106, 123.8, 830.5, 843.5), "rod", ["wear_ring_1"], None),
    ("magnet_ring", "LG-356", ring(108, 122.6, 816.25, 826.25), "rod", ["piston_seal"], None),
    ("wear_ring_2", "LG-355", ring(116, 123.6, 801.25, 812.25), "rod", ["magnet_ring"], None),
    ("barrel", "LG-341", [eye(0), tube([0, .5125, 0], .095, .062, .825)], "barrel", ["wear_ring_2"], [-.095, .5125, 0]),
    ("rod_eye", "LG-344", [eye(EYE), tube([0, 1.655, 0], .06, .035, .05)], "rod", ["wiper"], None),
    ("port_seal_1", "LG-364", [inward(265, -100.5, -96.5, 26, 18)], "barrel", ["barrel"], None),
    ("port_seal_2", "LG-364", [inward(315, -100.5, -96.5, 26, 18)], "barrel", ["barrel"], None),
    ("valve", "LG-349", [box([-.1328, .29, 0], [.0645, .18, .12])], "barrel", ["port_seal_1", "port_seal_2"], [-.165, .29, 0]),
    ("valve/", "H-12040", [[-.1195, .215, .045], [-.1195, .215, -.045], [-.1195, .365, .045], [-.1195, .365, -.045]], "barrel", ["valve"], "-x"),
    ("poppet", "LG-360", [across(-26, 0, 22), across(0, 6, 12)], "barrel", ["valve"], [-.139, .29, -.06]),
    ("spring", "LG-361", [across(0, 38, 20, 13.6)], "barrel", ["poppet"], [-.139, .29, -.06]),
    ("valve_plug", "LG-362", [across(38, 52, 23.6), across(52, 60, 27)], "barrel", ["spring"], [-.139, .29, -.06]),
    ("port_plug_1", "LG-363", [inward(265, -165, -160, 30), inward(265, -160, -152, 20)], "barrel", ["valve"], [-.165, .265, 0]),
    ("port_plug_2", "LG-363", [inward(315, -165, -160, 30), inward(315, -160, -152, 20)], "barrel", ["valve"], [-.165, .315, 0]),
    ("sensor", "LG-352", [box([-.102, .655, 0], [.0355, .43, .04])], "barrel", ["barrel"], [-.12, .655, 0]),
    ("sensor/", "H-12030", [[-.0985, .455, 0], [-.0985, .855, 0]], "barrel", ["sensor"], "-x"),
    # Bearings and rings go in from the rail side, so they are aimed at beside the bore, out of sight from the valve side.
    ("bearing_1", "LG-347", [tube([0, 0, 0], .0745, .0475, .099, "x")], "barrel", ["barrel"], [.07, 0, -.085]),
    ("bearing_ring_1", "LG-348", [tube([.0378, 0, 0], .0745, .066, .0045, "x")], "barrel", ["bearing_1"], [.07, 0, -.085]),
    ("nipple_1", "LG-365", nipple(0, -1), "barrel", ["barrel"], None),
    ("bearing_2", "LG-347", [tube([0, EYE, 0], .0745, .0475, .099, "x")], "rod", ["rod_eye"], [.07, EYE, -.085]),
    ("bearing_ring_2", "LG-348", [tube([.0378, EYE, 0], .0745, .066, .0045, "x")], "rod", ["bearing_2"], [.07, EYE, -.085]),
    ("nipple_2", "LG-365", nipple(EYE, 1), "rod", ["rod_eye"], None),
    ("collar", "LG-350", [tube([0, 1.582, 0], .07, .045, .094), box([.09, 1.575, 0], [.05, .08, .05])], "rod", ["rod_eye"], [.115, 1.575, 0]),
    ("collar/", "H-12030", [[0, 1.617, .066], [0, 1.617, -.066]], "rod", ["collar"], "y"),
    ("rail", "LG-353", [box([.1225, 1.2125, 0], [.014, .815, .06])], "rod", ["collar/bolt_1", "collar/bolt_2", "barrel"], [.1295, 1.2125, 0]),
    ("rail/", "H-12040", [[.1295, 1.555, 0], [.1295, 1.595, 0]], "rod", ["rail"], "x"),
    ("index_pin", "LG-354", [tube([.118, .84, 0], .018, 0, .064, "x")], None, ["rail/bolt_1", "rail/bolt_2"], [.15, .84, 0]),
]
# The model's own numbers, where they don't follow the build's order: a source takes the model of its name.
MODEL_IDS = {"wear_ring_1": "LG-355__002", "wear_ring_2": "LG-355__001"}
small = lambda sid, count: [f"{sid}/{part}_{n}" for n in range(1, count + 1) for part in ("washer", "bolt")]
PAGES = [
    ("Rod seal and gland", "Slide the seal, the gland nut, its O-ring and the wiper onto the rod.", ["rod_seal", "gland", "gland_ring", "wiper"]),
    ("Piston rings", "Snap the rings into the piston's grooves, starting at the gland.", ["wear_ring_1", "piston_seal", "magnet_ring", "wear_ring_2"]),
    ("Barrel", "Slide the barrel over the piston and screw the gland nut in.", ["barrel"]),
    ("Rod eye", "Thread the rod eye onto the rod.", ["rod_eye"]),
    ("Valve block", "Seal both ports, then bolt the valve block over them.", ["port_seal_1", "port_seal_2", "valve", *small("valve", 4)]),
    ("Check valve", "Drop the poppet and its spring into the block, then plug the block's holes.", ["poppet", "spring", "valve_plug", "port_plug_1", "port_plug_2"]),
    ("Position sensor", "Bolt the sensor along the barrel.", ["sensor", *small("sensor", 2)]),
    ("Eye bearings", "Roll the cylinder half a turn. Press a bearing into each eye, ring it and fit its grease nipple.",
     ["bearing_1", "bearing_2", "bearing_ring_1", "bearing_ring_2", "nipple_1", "nipple_2"]),
    ("Lock collar", "Bolt the collar round the rod eye's thread.", ["collar", *small("collar", 2)]),
    ("Index rail", "Bolt the rail to the collar.", ["rail", *small("rail", 2)]),
    ("Index pin", "Push the pin through the rail into the barrel.", ["index_pin"]),
]
# On the leg, rear up: the side, its brackets and which model cylinder lies there.
SIDES = [("outer", "LG-343__001", ("001", "003")), ("inner", "LG-343__002", ("002", "004"))]


def euler(m):
    """YXZ degrees (Godot's Basis.from_euler order) of a rotation matrix."""
    x = math.asin(max(-1, min(1, -m[1][2])))
    return [r(math.degrees(v)) for v in (x, math.atan2(m[0][2], m[2][2]), math.atan2(m[1][0], m[1][1]))]


def turn(m, p):
    return [sum(m[i][k] * p[k] for k in range(3)) for i in range(3)]


def middle(shapes):
    """The middle of the shapes' box, along the cylinder's axes."""
    lo, hi = [9.0] * 3, [-9.0] * 3
    for s in shapes:
        if s["shape"] == "box":
            half = [v / 2 for v in s["size"]]
        elif s["shape"] == "sphere":
            half = [s["radius"]] * 3
        else:
            axis = dict(x=[1, 0, 0], y=[0, 1, 0], z=[0, 0, 1]).get(s["axis"], s["axis"]) if isinstance(s["axis"], str) else s["axis"]
            half = [abs(axis[k]) * s["length"] / 2 + math.sqrt(max(0, 1 - axis[k] ** 2)) * s["outer"] for k in range(3)]
        lo = [min(lo[k], s["center"][k] - half[k]) for k in range(3)]
        hi = [max(hi[k], s["center"][k] + half[k]) for k in range(3)]
    return [r((lo[k] + hi[k]) / 2) for k in range(3)]


def document():
    from author_hip_build import primitive_collision
    nodes = {n["name"]: armour._matrix(n) for n in glb_io.read(MODEL)[0]["nodes"] if "name" in n}
    basis, origin = nodes["LG-343__001"]
    angles = euler(basis)
    parts = {key_of(f): dict(family=f, variant="knee", title=f"{f} · {t}", short_title=t, carry_class=c) for f, (t, c) in KINDS.items()}
    base = {}
    for name in ("leg-prototype-definitions.json", "pitch-actuator-definitions.json", "leg-armour.json"):
        base.update(json.loads((ASSETS / name).read_text())["parts"])
    label = lambda family: parts[key_of(family)]["title"] if family in KINDS else base[SHARED[family]]["title"]
    items, sources, slots, count = [], {}, {}, {}

    def stock(uid, family, source, location="bin"):
        items.append(dict(instance_id=uid, source_id=source, part_id=family, kind=key_of(family), location=location))

    def name(family):
        count[family] = count.get(family, 0) + 1
        return f"{family}__{'K' if family in SHARED else ''}{count[family]:03}"

    def place(sid, family, shapes, group, requires, aim, frame=(basis, origin, angles), uid=None):
        """One source and its slot; the source's own frame is on the piece's middle."""
        at = middle(shapes) if sid != "root" else [0, ROD_MIDDLE, 0]
        uid = uid or MODEL_IDS.get(sid) or name(family)
        moved = [dict(s, center=[r(s["center"][k] - at[k]) for k in range(3)]) for s in shapes]
        sources[uid] = dict(family=family, position=[r(turn(frame[0], at)[k] + frame[1][k]) for k in range(3)], rotation_degrees=frame[2], primitives=moved)
        slots[sid] = dict(accepts=key_of(family), pose_source=uid, requires=requires, label=label(family), **(dict(merge_group=group) if group else dict(render="separate")))
        if aim:
            slots[sid]["target_offset"] = [r(aim[k] - at[k]) for k in range(3)]
        return uid

    def bolted(sid, family, seats, group, requires, axis):
        """Washer, then bolt, at each seat; aimed at the washer's face and the bolt's head."""
        sign, axis = (-1 if axis[0] == "-" else 1), axis[-1]
        if axis == "y":
            sign = -1  # the collar's heads face the barrel
        along = lambda at, d: [at[k] + (sign * d if "xyz"[k] == axis else 0) for k in range(3)]
        outer, bore, thick = WASHERS["W-12"]
        thick = .0025
        shank, length = BOLTS[family]
        for n, seat in enumerate(seats, 1):
            place(f"{sid}washer_{n}", "W-12", [tube(along(seat, thick / 2), outer, bore, thick, axis)], group, requires, along(seat, thick))
            place(f"{sid}bolt_{n}", family, [tube(along(seat, thick - length / 2), shank / 2, 0, length, axis), tube(along(seat, thick + shank / 2), shank * .75, 0, shank, axis)],
                  group, [f"{sid}washer_{n}"], along(seat, thick + shank))

    for sid, family, shapes, group, requires, aim in PIECES:
        if sid.endswith("/"):
            bolted(sid, family, shapes, group, requires, aim)
        else:
            place(sid, family, shapes, group, requires, aim)
    pieces = list(slots)
    assert len(pieces) == 49 and len({s for _, _, ids in PAGES for s in ids}) == 48, len(pieces)
    # Solid where something may meet it: what is pocketed has no box of its own unless it stands out.
    for family in ("LG-344", "LG-349", "LG-350", "LG-353"):
        parts[key_of(family)]["collision_shapes"] = primitive_collision(sources[f"{family}__001"]["primitives"])
    # The barrel has 84 mm bands, with a 100 mm valve land and
    # a 115 mm guide boss. A 95 mm tube hides the feed nuts behind it.
    eye_shape, barrel = sources["LG-341__001"]["primitives"]
    parts["lg-341"]["collision_shapes"] = primitive_collision([
        eye_shape, dict(barrel, outer=.084),
        box([-.089, -.12, 0], [.022, .21, .12]),
        box([.096, .415, 0], [.038, .05, .046])])
    # A square one, so the loose rod can't roll off its shelf.
    parts["lg-343"]["collision_shapes"] = [dict(type="box", position=[0, 0, 0], size=[.123, .885, .123])]
    first = list(sources)
    for uid in first:
        stock(uid, sources[uid]["family"], uid, "loose" if uid.startswith("LG-343") else "bin")
    for uid in first:  # the second cylinder: the same pieces again
        family = sources[uid]["family"]
        count[family] = max(count.get(family, 0), sum(s["family"] == family for s in sources.values()))
        stock(name(family), family, uid, "loose" if family == "LG-343" else "bin")

    def page(title, goal, ids, objectives, uids, context=(), **extra):
        direction = [-2, 1, 1] if title == "Index rail" else [1, 1, 1]
        if title == "Valve block":direction = [6, 1, 1]
        record = dict(title=title, goal=goal, slots=ids, view="components", objectives=objectives, **extra,
                      diagram_views=[dict(title=title, sources=uids, context=list(context), offsets={},
                                          direction=direction, up=[0, 1, 0], context_padding=.08)])
        if title == "Eye bearings":
            split_view(record, lambda sid: sid.endswith("_1"), ("Upper eye", "Lower eye"),
                       ([-2, 1, 1], [-2, 1, 1]))
        return record

    manual = [page(title, goal, ids, [dict(op="fit", slots=[s]) for s in ids] if title == "Check valve" else [dict(op="fit", slots=ids)],
                   [slots[s]["pose_source"] for s in ids]) for title, goal, ids in PAGES]
    # Lying along the bench between its stands: the upper eye at the player's left, the
    # valve side facing the player, the check valve's hole up. Too long to swing round.
    hold = dict(rotation_degrees=[180, 0, -90], position=[r(ROD_MIDDLE - MIDDLE), 0, 0], turns=False)
    definition = dict(title="Knee cylinder", root_slot="root", frame_source="LG-343__001", carry_class="two_hand", work_locations=["station"], render_groups=True,
                      interaction="components", slots=slots, milestones=dict(ready=pieces), manual=manual, handling=dict(distance=1.1), bench_span=True, station_hold=hold)
    builds = [dict(id=build, definition=C, label="Knee cylinder", base=f"LG-343__{n:03}", home=home, home_rotation_degrees=[90, 0, 0])
              for n, (build, home) in enumerate(zip(BUILDS, ROD_HOMES), 1)]

    # The leg's side of it: each cylinder drops into its two brackets while the leg lies rear
    # up, then a pin through each eye from outside, and each pin's keeper with its bolt.
    # Each page opens once there is a finished cylinder to hang: the leg already lies ready for
    # it while one is still to be built, and the manual would skip its eleven pages.
    last = [sid for sid in pieces if not any(sid in slot["requires"] for slot in slots.values())]
    to_hang = [dict(all=[dict(unmounted=build), *(dict(owner=build, slot=sid) for sid in last)]) for build in BUILDS]
    slots, uids = {}, {}
    leg_pages = []
    drive = armour.model(DRIVE)
    owned = lambda node, family: next((n, e) for n, (_, e) in drive.items() if e.get("part_id") == family and e.get("owner") == node)
    flat = ([[1, 0, 0], [0, 1, 0], [0, 0, 1]], [0, 0, 0], [0, 0, 0])
    rear_up = dict(requires_state=armour.REAR_UP[0], state_refusal=armour.REAR_UP[1], fitting_only=True)
    for side, node, pins in SIDES:
        m, t = nodes[node]
        out = -1 if side == "outer" else 1
        hung = f"{side}_cylinder"
        slots[hung] = dict(assembly=C, milestone="ready", snap_position=[r(turn(m, [0, ROD_MIDDLE, 0])[k] + t[k]) for k in range(3)], snap_rotation_degrees=euler(m),
                           target_position=[r(turn(m, [0, MIDDLE, 0])[k] + t[k]) for k in range(3)],
                           label=f"{side.capitalize()} knee cylinder", requires=[*armour.BRACKET_ON(f"{side}_upper"), *armour.BRACKET_ON(f"{side}_lower")], **rear_up)
        fitted = []
        for end, group, number in zip(("upper", "lower"), ("thigh_frame", "shin_frame"), pins):
            def bounds(name):
                points = [p for triangle in drive[name][0] for p in triangle]
                return [(min(p[k] for p in points), max(p[k] for p in points)) for k in range(3)]
            pin, keeper = f"LG-P95280__{number}", f"LG-K95__{number}"
            (x0, x1), (y0, y1), (z0, z1) = bounds(pin)
            face = x0 if out < 0 else x1
            y, z = (y0 + y1) / 2, (z0 + z1) / 2
            place(f"{hung}/{end}_pin", "LG-P95280", [tube([(x0 + x1) / 2, y, z], .0475, 0, x1 - x0, "x"), tube([face - out * .0175, y, z], (y1 - y0) / 2, 0, .035, "x")],
                  group, [hung], [face, y, z], flat, pin)
            plate = bounds(keeper)
            place(f"{hung}/{end}_keeper", "LG-K95", [box([sum(b) / 2 for b in plate], [b[1] - b[0] for b in plate])], group, [f"{hung}/{end}_pin"],
                  [plate[0][0] if out < 0 else plate[0][1], *(sum(b) / 2 for b in plate[1:])], flat, keeper)
            seat = godot(owned(keeper, "H-12030")[1]["seat"])
            at = lambda d: [seat[0] + out * d, seat[1], seat[2]]
            outer, bore, _ = WASHERS["W-12"]
            shank, length = BOLTS["H-12030"]
            place(f"{hung}/{end}_washer", "W-12", [tube(at(.00125), outer, bore, .0025, "x")], group, [f"{hung}/{end}_keeper"], at(.0025), flat)
            place(f"{hung}/{end}_bolt", "H-12030", [tube(at(.0025 - length / 2), shank / 2, 0, length, "x"), tube(at(.0025 + shank / 2), shank * .75, 0, shank, "x")], group,
                  [f"{hung}/{end}_washer"], at(.0025 + shank), flat)
            fitted += [f"{hung}/{end}_{part}" for part in ("pin", "keeper", "washer", "bolt")]
        for sid in fitted:
            slots[sid].update(rear_up)
            uids[sid] = slots[sid]["pose_source"]
            stock(uids[sid], sources[uids[sid]]["family"], uids[sid])
        done = dict(all=[dict(owner=OWNER, slot=s) for s in [hung, *fitted]])
        walkway = "gallery_r" if side == "outer" else "gallery_l"
        machine = lambda command, **extra: dict(op="operate", machine="leg_rail", command=command, completed_by=done, **extra)
        leg_pages.append(page(f"{side.capitalize()} knee cylinder", f"Lower the finished cylinder into the {side} knee brackets, then pin and lock both eyes.", [hung, *fitted],
                              [machine(c) for c in ("headstock:grip", "clamps:release", "lift:up", "roll:180")] + [machine(walkway + ":low", hide_when_met=True),
                               dict(op="fit", slots=[hung]), dict(op="fit", slots=fitted)], [uids[s] for s in fitted],
                              [f"LG-345-{'A' if side == 'outer' else 'B'}__001", f"LG-346-{'A' if side == 'outer' else 'B'}__001"], step_id="K05" if side == "outer" else "K08"))
        # The hung assembly is logical. Only its two pin stacks have pose sources.
        figure = dict(slots=fitted, diagram_views=leg_pages[-1]["diagram_views"])
        split_view(figure, lambda sid: "/upper_" in sid, ("Upper pin", "Lower pin"),
                   ([2 * out, 1, 1], [2 * out, 1, 1]))
        leg_pages[-1]["diagram_views"] = figure["diagram_views"]
        leg_pages[-1]["requires_state"] = dict(any=[*to_hang, dict(owner=OWNER, slot=hung)])
    milestones = json.loads(armour.PATH.read_text())["assembly_patches"][OWNER]["set"]["milestones"]
    at = milestones["structural_ready"].index("outer_front_stay")
    milestones["structural_ready"][at:at] = list(slots)
    return dict(version=1, about="Generated by tools/author_knee_cylinders.py", parts=parts, assemblies={C: definition},
                assembly_patches={OWNER: dict(set=dict(milestones=milestones), add_slots=slots, manual_append=leg_pages)}, items=items, sources=sources, builds=builds,
                hall_bays=HALL_BAYS, rests=["LG-343"], kit_rotations=KIT_ROTATIONS)


def with_steps(text, appended=None):
    """manual-chapters.json with these pages in the leg's build: a cylinder on the bench, then into the leg,
    then the other. `appended`: author_leg_armour.py's pages, when its file isn't written yet."""
    lines = text.split("\n")
    index = next(i for i, line in enumerate(lines) if line.startswith(f'    {{"id": "{armour.CHAPTER}"')) + 1
    head, _, rest = lines[index].partition('"steps": ')
    appended = appended or json.loads(armour.PATH.read_text())["assembly_patches"][OWNER]["manual_append"]
    titles = [p["title"] for p in armour.runtime_pages() + appended]
    steps = [s for s in json.loads(rest.rstrip(",")[:-1]) if s[0] not in BUILDS and not (s[0] == OWNER and s[1] >= len(titles))]
    for k, build in enumerate(BUILDS):
        at = steps.index([OWNER, titles.index(AFTER[k])]) + 1
        steps[at:at] = [[build, n] for n in range(len(PAGES))] + [[OWNER, len(titles) + k]]
    lines[index] = head + '"steps": ' + json.dumps(steps) + "}" + ("," if rest.endswith(",") else "")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    data = document()
    import author_leg_prototype as leg
    leg.catalogue_images(args.check, data["parts"], data["items"], data["sources"], {})
    encoded = json.dumps(data, indent=1, ensure_ascii=False) + "\n"
    import author_engine_fit as engines
    if not args.check:
        PATH.write_text(encoded)
    manual = engines.two_chapters(with_steps(engines.one_chapter(armour.CHAPTERS.read_text())))
    if args.check:
        assert PATH.read_text() == encoded, "Regenerate knee-cylinders.json with author_knee_cylinders.py"
        assert armour.CHAPTERS.read_text() == manual, "Regenerate manual-chapters.json with author_knee_cylinders.py"
    else:
        armour.CHAPTERS.write_text(manual)
    print(f"KNEE_CYLINDERS PASS: {len(data['items'])} items, {len(data['sources'])} sources; byte equality={args.check}")


if __name__ == "__main__":
    main()
