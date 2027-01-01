"""The left leg's armour and hip end as real parts: leg-armour.json.

An overlay on the left leg (scripts/workshop_content.gd `_apply_leg_armour`),
design/legs/build-design.md and the A-steps of build-steps.csv. Each plate here
was a node of a visual-only attachment (visual-models.json); author_visual_models.py
shows the accepted model on the part instead and leaves the rest attached. The
right leg keeps the whole set attached until it is built too. The hip end's
collar and lugs were drawn with the upper-leg beam (DRAWN_WITH there), and still
are on the right leg.

Everything is measured from the accepted model: PLATES names the GLB node, and
the node's triangles give its collision boxes, its fasteners their seats (glTF
extras `seat` and `axis`, design axes X, Y forward, Z up -> Godot [X, Z, -Y]).

Run after author_hip_build.py and author_leg_wiring.py; author_workshop_blockout.py then reads the hall
kit and the crane plate's stand from here.
"""
from manual_views import split_view
import argparse
import json
import math
import struct
from pathlib import Path

import glb_io

ASSETS = Path(__file__).resolve().parents[1] / "assets"
PATH = ASSETS / "leg-armour.json"
CHAPTERS = ASSETS / "manual-chapters.json"
MODELS = [ASSETS / "robot-look" / (name + ".glb") for name in ("thigh-armour-left", "knee-left", "spar-left", "shin-left", "calf-armour-left", "cradle-left", "knee-drive-left", "service-block", "thigh-channel", "knee-crossover")]
OWNER = "left_leg"
# Where each page goes: at the end of the leg's build, or in the docking chapter
# once the leg rig has let go and the hip's side plates are on (after the last
# pelvis page; author_hip_build.py puts its own there).
CHAPTER = "left_leg_build"
DOCK_CHAPTER = "left_leg_dock"

FLANGE = [f"fork/bolt_{n}" for n in range(1, 5)]
KINDS = {
    "LG-265-L": ("Outer thigh stay", "two_hand"),
    "LG-266-L": ("Inner thigh stay", "two_hand"),
    "LG-270-L": ("Outer rear thigh stay", "two_hand"),
    "LG-271-L": ("Inner rear thigh stay", "two_hand"),
    "LG-215-L": ("Inner thigh plate", "equipment"),
    "LG-210-L": ("Outer thigh plate", "equipment"),
    "LG-225-L": ("Inner rear thigh plate", "equipment"),
    "LG-220-L": ("Outer rear thigh plate", "equipment"),
    "LG-200": ("Front thigh plate", "equipment"),
    "LG-330": ("Knee bearing cover", "two_hand"),
    "LG-320-L": ("Outer knee guard", "two_hand"),
    "LG-325-L": ("Inner knee guard", "two_hand"),
    "LG-310": ("Kneecap bracket", "two_hand"),
    "LG-155": ("Knee stop", "hand"),
    "LG-125": ("Neck collar half", "two_hand"),
    "LG-240-L": ("Outer hip lug", "two_hand"),
    "LG-244-L": ("Inner rear hip lug", "two_hand"),
    "LG-242-L": ("Inner hip lug", "two_hand"),
    "LG-482-L": ("Outer calf stay", "two_hand"),
    "LG-483-L": ("Inner calf stay", "two_hand"),
    "LG-415-L": ("Inner calf shell", "equipment"),
    "LG-460-B": ("Inner calf hatch", "two_hand"),
    "LG-410-L": ("Outer calf shell", "equipment"),
    "LG-460-A": ("Outer calf hatch", "two_hand"),
    "LG-461": ("Hatch hinge pin", "two_hand"),
    "LG-420": ("Calf shroud", "equipment"),
    "LG-430": ("Bridge panel", "two_hand"),
    "LG-470": ("Calf grab rail", "two_hand"),
    "LG-440": ("Engine cradle", "equipment"),
    "LG-480": ("Front calf stay", "two_hand"),
    "LG-345-A": ("Outer upper knee bracket", "two_hand"),
    "LG-345-B": ("Inner upper knee bracket", "two_hand"),
    "LG-346-A": ("Outer lower knee bracket", "two_hand"),
    "LG-346-B": ("Inner lower knee bracket", "two_hand"),
    "LG-250-L": ("Leg service block", "two_hand"),
    "LG-255": ("Service loop", "two_hand"),
    "LG-256": ("Service loop clip", "pocket"),
    "LG-505": ("Feed manifold", "hand"),
    "LG-500": ("Knee manifold", "hand"),
    "LG-501-L": ("Hydraulic pipe pair", "two_hand"),
    "LG-502-A": ("Outer knee hose pair", "pocket"),
    "LG-502-B": ("Inner knee hose pair", "pocket"),
    "LG-503-L": ("Propellant pipe pair", "two_hand"),
    "LG-504": ("Knee feed hoses", "two_hand"),
    "LG-510": ("Thigh harness", "two_hand"),
    "LG-511": ("Knee crossover harness", "two_hand"),
    "LG-230": ("Cable guard", "two_hand"),
    "LG-H12230": ("M12 × 230 bolt", "pocket"),
    "LG-520-A": ("Upper pipe clamp", "pocket"),
    "LG-520-B": ("Lower pipe clamp", "pocket"),
    "LG-520-C": ("Rear pipe clamp", "pocket"),
    "H-24090": ("M24 × 90 bolt", "pocket"),
    "S-36140": ("M36 × 140 captive screw", "pocket"),
    "LG-260-A": ("Outer front thigh bracket", "two_hand"),
    "LG-260-B": ("Inner front thigh bracket", "two_hand"),
}
# Already in the game: the washers, the actuators' M12 screw, and the hip's captive screw, which gets its
# first bin here (the hip's own come on their panels).
SHARED = {"W-24": "washer", "W-36": "lg-w36", "S-24090": "s-24090", "W-12": "w-12", "H-12040": "h-12040", "H-12030": "h-12030",
          "H-24070": "h-24070", "LG-H24100": "lg-m24-100", "H-36140": "h-36140"}
WASHER = {"H-24090": "W-24", "H-24070": "W-24", "LG-H24100": "W-24", "S-24090": "W-24", "S-36140": "W-36", "H-36140": "W-36", "H-12040": "W-12", "H-12030": "W-12", "LG-H12230": "W-12"}
# Bolt and washer sizes: shank, length / outer, bore, thickness.
BOLTS = {"H-24090": (.024, .09), "H-24070": (.024, .07), "LG-H24100": (.024, .1), "S-36140": (.036, .14), "H-36140": (.036, .14), "S-24090": (.024, .09), "H-12040": (.012, .04), "H-12030": (.012, .03), "LG-H12230": (.012, .23)}
WASHERS = {"W-24": (.022, .013, .004), "W-36": (.033, .019, .006), "W-12": (.012, .0065, .003)}
# `cells`: the plan grid (along the leg, then front to back) whose cells each
# become one collision box as thick as the model there; openings stay open.
# `across`: the grid runs across the leg instead, for the plates on its front.
# `node`: the model node, when it isn't the part's first; `turned` how the second
# of two alike is turned from the first (degrees), so either one fits either side.
# `state`: machine state it needs and keeps, with the refusal.
# `docked`: fitted at the gantry, on the hanging leg. The leg rig holds the leg's
# rear and its outer side, and nothing in it holds the leg with the clamps open.
# `page`: the leg page it is fitted on, instead of one of its own; it belongs
# to that page's joint, so it goes on before the joint's braces.
# `between`: the plate and its twin sit in one bolted joint, so the bolts of
# each wait for both.
# `aboard`: model parts already bolted on when it reaches the player, drawn with
# it together with their own hardware (`drawn_with`).
# `rear_up`: its bolts, and the part itself when carried by hand, go in with the
# leg raised and rolled rear up on the leg rig, and stay in when it turns back
# (`fitting_only`, equipment_registry.gd).
# `aim`: where the part is aimed at as it goes on, in the leg's frame, for a pipe whose middle is inside the beam.
# `waits_on`: design steps whose parts are not in the game yet. Turn each into
# `requires` when its parts arrive; nothing reads it until then.
# The knee cylinders' forks, across the leg: the plate, then ear, gap and ear. The outer one, then its mirror.
UPPER_FORK = ([6.245, 6.40, 6.575, 6.655], [-.58, -.515, -.405, -.345, -.145])
LOWER_FORK = ([4.105, 4.44, 4.50, 4.74, 4.885], [-.58, -.515, -.4955, -.4505, -.405, -.345])
mirrored = lambda cells: (cells[0], [-v for v in reversed(cells[1])])
COVER = ([4.792, 4.90, 5.0, 5.2, 5.30, 5.408], [-.308, -.20, -.10, .10, .20, .308])
GUARD = ([4.701, 4.80, 4.90, 5.0, 5.2, 5.30, 5.41, 5.56], [-.389, -.30, -.10, .10, .30, .45, .611])
CAP = ["cap/screw_1", "cap/screw_2"]
COLLAR = ([8.19, 8.30, 8.48], [-.211, -.15, -.07, .07, .15, .207])
STOP = ([5.379, 5.457, 5.578], [-.413, -.269])
BLOCK = ([7.034, 7.30, 7.60, 7.83, 8.03, 8.11, 8.27, 8.35], [-.23, -.18, .02, .07, .20, .33, .47])
LOOP = ([7.63, 7.80, 7.95, 8.10, 8.263], [-.114, -.05, .02, .09, .15, .208])
CLIP = ([8.02, 8.08], [.13, .18, .23])
FEED = ([4.46, 4.525, 4.58, 4.625], [-.15, .10, .16])
KNEE_BLOCK = ([6.75, 6.82, 6.96, 7.02, 7.095], [-.145, -.08, .08, .145])
# The runs down the beam's back: each box round one straight stretch.
PIPE_501 = ([7.012, 7.122], [.145, .30, .43, .467])
PIPE_503 = ([6.043, 6.10, 6.38, 6.62, 7.13, 7.22, 7.40, 7.80, 7.856], [-.16, -.09, .05, .30, .392])
# Follow each sensor lead around the back of the knee. A single box
# across the elbow hides the plug from the floor once the guard is on.
HARNESS = ([6.043, 6.12, 6.16, 6.185, 6.21, 6.24, 6.27, 6.30, 6.60, 7.14, 7.28, 7.42, 7.86, 7.89],
           [-.341, -.275, -.245, -.225, -.20, -.10, 0, .18, .21, .24, .265, .30, .391])
# Keep the gap between the cable and the two neighbouring feed hoses
# along the upper bend, in the sight line to both plugs.
CROSSOVER = ([4.58, 4.62, 4.66, *[mm / 1000 for mm in range(4710, 5410, 100)],
              *[mm / 1000 for mm in range(5410, 6011, 20)], 6.04, 6.08], [-.12, -.05, .05, .12])
HOSE = ([6.231, 6.32, 6.62, 6.76, 6.875], [-.295, -.235, -.175, -.145])
CALF_STAY = ([2.367, 2.487, 3.16, 3.24, 3.34, 3.66, 4.01, 4.226], [-.339, -.095, .13, .205, .30, .87])
# Keep the raised outer bosses outside both r445 engine recesses.
# A wider cell falsely reaches into the flange adapters on the lower stroke.
# The end ribs rise above both plugs. Separate the feet, rib ends
# and web so an eye on HIGH can see below the ribs to the two grips.
CRADLE = ([2.212, 2.30, 2.45, 2.70, 2.82, 3.06, 3.20, 3.54, 3.66, 3.73, 3.82, 3.85, 4.21, 4.28, 4.40, 4.42, 4.46],
          [-.654, -.58, -.447, -.4, -.17, .17, .4, .447, .58, .654])
CRADLE_SECURED = ["engine_cradle"] + [f"engine_cradle/bolt_{n}" for n in range(1, 5)]
FRONT_STAY = ([2.185, 2.305, 2.65, 3.0, 3.105, 3.345, 3.45, 3.80, 4.145, 4.265], [.262, .476])
# Each covers these bolts, crosses the bracket on its way in, or closes the space its cylinder and pins
# need (the thigh stays: so the cradle's trip comes before them and the inner plate).
BRACKET_ON = lambda name: [f"{name}_bracket/bolt_{n}" for n in range(1, 5)]
PINNED = lambda side, *ends: [f"{side}_cylinder/{end}_bolt" for end in ends]  # author_knee_cylinders.py
FASTENED = lambda sid: [f"{sid}/bolt_{n}" for n in range(1, 5)]
LOOP_READY = [f"{sid}/bolt_{n}" for sid, count in (("service_block", 4), ("upper_clip", 2), ("lower_clip", 2)) for n in range(1, count + 1)]
REAR_UP = (dict(machine="leg_rail", state=dict(lifted=True, roll=180)), "Roll the leg rear up")
CLAMPS = [f"clamp_{n}/bolt_1" for n in range(1, 5)]
def _couplings():
    """What the player joins at each run's ends (scripts/line_couplings.gd). `box` holds the end's own
    closed shells, which come out of the model; `axis` is what it turns about, `back` where it stands undone,
    in metres from home: clear of every neighbour, and round its own hose (visual_models_test), so the second hose
    nut slides down its hose's bend. `turn` is how many turns that takes, `aim` a point seen from where it is worked, `walkway` where that is. The nuts and the collar are worked
    with the leg rear up, as their run goes on. The knee cylinders hide the hose ends and leads from
    there: `front_up`, they are joined from the floor under the knee."""
    out = {}
    def add(key, slot, part, group, kind, label, row, lo, hi, axis, back, aim, turn=0, front_up=False, walkway=None):
        out[key] = dict(owner=OWNER, slot=slot, model="knee-crossover" if slot.startswith("crossover_") else "thigh-channel", part=part, node=f"{part}.{key}", group=group, kind=kind, label=label, row=row,
                        box=[lo, hi], middle=[round((a + b) / 2, 4) for a, b in zip(lo, hi)], axis=axis,
                        back=back if isinstance(back, list) else [round(a * back, 4) for a in axis], aim=aim, **(dict(turn=turn) if turn else {}), **(dict(front_up=True) if front_up else dict(walkway=walkway)))
    for n, y in ((1, 7.044), (2, 7.076)):
        add(f"pipe_nut_{n}", "hydraulic_pipes", "LG-501-L__001", "pipe_nuts", "nut", "Hydraulic pipe nut", "Tighten the pipe nuts",
            [.1449, y - .0155, .364], [.166, y + .0155, .396], [1, 0, 0], .02, [.157, y, .396], 2, walkway=["gallery_l", 2])
    add("harness_ring", "thigh_harness", "LG-510__001", "harness_ring", "ring", "Harness collar", "Turn the harness collar",
        [.307, 7.861, -.1505], [.337, 7.891, -.1375], [0, 0, 1], .012, [.345, 7.876, -.14], .25, walkway=["gallery_l", 1])
    # In the order the manual asks for them: a part that waits for them names the first one open.
    sides = [("outer", -1, "outer_hoses", "LG-502-A__001"), ("inner", 1, "inner_hoses", "LG-502-B__001")]
    span = lambda s, a, b: sorted((s * a, s * b))
    for side, s, slot, part in sides:
        x = span(s, .1449, .1715)
        for n, y in ((1, 6.86), (2, 6.80)):
            add(f"{side}_nut_{n}", slot, part, f"{side}_nuts", "nut", f"{side.capitalize()} hose nut", "Tighten the hose nuts",
                [x[0], y - .0155, .379], [x[1], y + .0155, .411], [s, 0, 0], .006 if n == 1 else [s * .006, -.0048, .0024], [s * .16, y, .411], 2, walkway=["gallery_l" if s > 0 else "gallery_r", 2])
    # Aim just above the loose connector as seen from the floor.
    # Its nose sits 25 mm short of the sensor until pushed on.
    for side, s, slot, part in sides:
        x = span(s, .209, .2955)
        for n, y in ((1, 6.3), (2, 6.245)):
            add(f"{side}_end_{n}", slot, part, "hose_ends", "push", f"{side.capitalize()} hose end", "Push the hose ends on",
                [x[0], y - .0165, .513], [x[1], y + .0165, .5455], [-s, 0, 0], .006, [s * .222, y, .545], front_up=True)
    for side, s, slot, part in sides:
        x = span(s, .3015, .3405)
        add(f"{side}_lead", "thigh_harness", "LG-510__001", "sensor_leads", "plug", f"{side.capitalize()} sensor lead", "Plug in the sensor leads",
            [x[0], 6.048, .5], [x[1], 6.0755, .5215], [-s, 0, 0], .025, [s * .295, 6.058, .5295], front_up=True)
    # Across the open knee the fittings face opposite ways. V10 before
    # V12 keeps the two depths of feed nuts clear of the harness.
    # All four grips show from the outer walkway. The two nearest the
    # spar hide behind their own hoses from the other side.
    for side, sign, y, heights, grips in (
            ("thigh", 1, 6.06, (.468, .506), [[-.094, 6.0515, .4827], [-.094, 6.049, .519]]),
            ("shin", -1, 4.6, (.722, .762), [[.053, 4.619, .722], [.049, 4.618, .7685]])):
        x = span(-sign, .049, .1)
        for n, z in enumerate(heights, 1):
            add(f"{side}_feed_nut_{n}", "crossover_feed", "LG-504__001", "feed_nuts", "nut", f"{side.capitalize()} feed nut",
                "Tighten the feed nuts", [x[0], y - .017, z - .017], [x[1], y + .017, z + .017],
                [sign, 0, 0], .005, grips[n - 1], 2, walkway=["gallery_r", 2])
        # The harness fittings sit just above the feed pair. Quarter-turn
        # collars slide along the cable as they turn into the bulkheads.
        z = .544 if side == "thigh" else .802
        add(f"{side}_collar", "crossover_harness", "LG-511__001", "crossover_collars", "ring", f"{side.capitalize()} harness collar",
            "Turn the crossover collars", [x[0], y - .017, z - .017], [x[1], y + .017, z + .017],
            [sign, 0, 0], .005, [-sign * .084, y, z + .016], .25, walkway=["gallery_l", 2])
        # Click the loose plug's near lip from the inner walkway. The turn
        # still uses the grip on the ring after the cable goes in.
        out[f"{side}_collar"]["socket_aim"] = [round(x[1] + sign * .005, 4), round(y + .010, 4), round(z + .012, 4)]
    for end in out.values():
        if not end.get("front_up"):
            end["covered_by"] = "crossover_harness" if end["group"] == "feed_nuts" else "cable_guard"
    return out


COUPLINGS = _couplings()
PIPE_CLAMPS = ["upper_pipe_clamp", "lower_pipe_clamp", "rear_pipe_clamp"]
CLAMPS_SECURED = [f"{sid}/bolt_{n}" for sid in PIPE_CLAMPS for n in (1, 2)]
RUNS = ["hydraulic_pipes", "propellant_pipes", "thigh_harness", "outer_hoses", "inner_hoses"]
JOINED = {group: sum(c["group"] == group for c in COUPLINGS.values()) for group in dict.fromkeys(c["group"] for c in COUPLINGS.values())}
GUARD_SECURED = [f"cable_guard/bolt_{n}" for n in range(1, 7)]
REAR_ENDS = {end["group"]: JOINED[end["group"]] for end in COUPLINGS.values() if not end.get("front_up")}
KNEE_PAGE = dict(title="Retain the knee axle", milestone="fork_secured", before="joint_restraints",
                 goal="Cap the axle, bolt on both knee stops, slide both knee braces home, then release the magnets.")
PLATES = {
    "outer_stay": dict(part="LG-265-L", bolts=["H-24090"], requires=["outer_lug/bolt_1", "outer_lug/bolt_2", *PINNED("outer", "upper", "lower")], group="thigh_armour_brackets",
                       cells=([6.618, 6.80, 7.0, 7.25, 7.5, 7.82, 7.998], [.064, .28, .40, .579]), step="A03", waits_on=[]),
    # The inner stay crosses the upper clamp's insertion path.
    "inner_stay": dict(part="LG-266-L", bolts=["H-24090"], requires=["inner_lug/bolt_1", "inner_lug/bolt_2", *PINNED("inner", "upper", "lower"), "hydraulic_pipes", "upper_pipe_clamp/bolt_1", "upper_pipe_clamp/bolt_2"], group="thigh_armour_brackets",
                       cells=([6.618, 6.80, 7.0, 7.25, 7.5, 7.82, 7.998], [.064, .28, .46, .617]), step="A04", waits_on=[]),
    "rear_outer_stay": dict(part="LG-270-L", bolts=["H-24090"], requires=["spar", *FLANGE, *BRACKET_ON("outer_upper"), *GUARD_SECURED], group="thigh_armour_brackets", docked=True,
                            cells=([6.629, 6.80, 7.0, 7.25, 7.5, 7.82, 7.998], [.405, .50, .62, .828]), step="A01", waits_on=[]),
    "rear_inner_stay": dict(part="LG-271-L", bolts=["H-24090"], requires=["spar", *FLANGE, *BRACKET_ON("inner_upper"), *RUNS, *GUARD_SECURED], group="thigh_armour_brackets", docked=True,
                            cells=([6.629, 6.80, 7.0, 7.25, 7.5, 7.82, 7.998], [.405, .50, .62, .828]), step="A02", waits_on=[]),
    "inner_cheek": dict(part="LG-215-L", bolts=["S-36140"], requires=["collar_1/bolt_1", "collar_1/bolt_2", "collar_2/bolt_1", "collar_2/bolt_2", "inner_stay/bolt_1", "inner_stay/bolt_2", "service_loop",
                                  # Behind the plate these two show from nowhere on the inner walkway.
                                  "knee_manifold/bolt_3", "knee_manifold/bolt_4", *RUNS, *CLAMPS_SECURED], group="thigh_armour_shell",
                        cells=([5.751, 6.0, 6.3, 6.65, 7.0, 7.4, 7.8, 8.1, 8.3, 8.506], [-.227, -.10, .15, .45, .70, .889]), step="A07",
                        waits_on=["A00"], state=(dict(machine="line_couplings", state=JOINED), "Push the hose ends on")),
    "outer_cheek": dict(part="LG-210-L", bolts=["S-36140", "S-24090"], requires=["outer_stay/bolt_1", "outer_stay/bolt_2"], group="thigh_armour_shell", docked=True,
                        cells=([5.751, 6.0, 6.3, 6.65, 7.0, 7.4, 7.8, 8.1, 8.3, 8.506], [-.241, -.10, .15, .45, .70, .89]), step="A05",
                        waits_on=["A00"]),
    "rear_inner_plate": dict(part="LG-225-L", bolts=["S-36140"], requires=["rear_lug/bolt_1", "rear_lug/bolt_2", "rear_inner_stay/bolt_1", "rear_inner_stay/bolt_2", *(f"inner_cheek/bolt_{n}" for n in range(1, 5))],
                             group="thigh_armour_shell", docked=True,
                             cells=([6.046, 6.3, 6.65, 7.0, 7.4, 7.8, 8.1, 8.3, 8.503], [.649, .72, .80, .88, .987]), step="A32", waits_on=[]),
    "rear_outer_plate": dict(part="LG-220-L", bolts=["S-36140"], requires=["rear_outer_stay/bolt_1", "rear_outer_stay/bolt_2", *(f"outer_cheek/bolt_{n}" for n in range(1, 9))],
                             group="thigh_armour_shell", docked=True,
                             cells=([6.046, 6.3, 6.65, 7.0, 7.4, 7.8, 8.1, 8.3, 8.506], [.649, .72, .80, .88, .987]), step="A30", waits_on=[]),
    # The knee. Not here, so still attached: the kneecap shield LG-300, whose
    # screws no standing place at the rig or the gantry sees.
    # The guards cover the knee cylinders' upper ends: those go in first.
    "outer_cover": dict(part="LG-330", bolts=["H-12040"], requires=["spar", *FLANGE], group="knee_guards", cells=COVER, step="A09", waits_on=[]),
    "inner_cover": dict(part="LG-330", node="LG-330__002", turned=[0, 180, 0], bolts=["H-12040"], requires=["spar", *FLANGE], group="knee_guards", cells=COVER, step="A10", waits_on=[]),
    "outer_guard": dict(part="LG-320-L", bolts=["S-24090"], requires=[*(f"outer_cover/bolt_{n}" for n in range(1, 5)), *PINNED("outer", "upper", "lower")], group="knee_guards", cells=GUARD, step="A11", waits_on=["A00"]),
    "inner_guard": dict(part="LG-325-L", bolts=["S-24090"], requires=[*(f"inner_cover/bolt_{n}" for n in range(1, 5)), *PINNED("inner", "upper", "lower")], group="knee_guards", cells=GUARD, step="A12", waits_on=["A00"]),
    # The bracket stands where the beam braces' shoes slide back to, so it waits
    # for them to be home and then holds them there.
    "kneecap_bracket": dict(part="LG-310", bolts=["H-24090"], requires=["spar", *FLANGE], group="shin_frame", across=True,
                            cells=([4.499, 4.62, 4.80, 4.95, 5.05, 5.27, 5.45, 5.611], [-.257, -.206, -.147, -.05, .05, .147, .206, .257]), step="A24", waits_on=[],
                            state=(dict(machine="joint_restraints", state={f"{OWNER}:beam:{side}": True for side in ("outboard", "inboard")}), "Lock the beam flange braces")),
    # The extension stops: an L each, its plate on the fork's cheek, its foot
    # under the beam brace's fixed arm.
    "outer_stop": dict(part="LG-155", bolts=["H-24070"], requires=CAP, group="thigh_frame", cells=STOP, step="S16", waits_on=[], page=KNEE_PAGE),
    "inner_stop": dict(part="LG-155", node="LG-155__002", turned=[0, 180, 0], bolts=["H-24070"], requires=CAP, group="thigh_frame", cells=STOP, step="S16", waits_on=[], page=KNEE_PAGE),
    # The hip end: the collar round the neck's key flat, and the lugs the hip
    # cylinders pin to. The stays cover the lugs' bolts and the inner plate the collar, so they wait.
    "collar_1": dict(part="LG-125", bolts=["H-24070"], requires=["spar", *FLANGE], group="thigh_frame", cells=COLLAR, step="H01", waits_on=[], between=["collar_1", "collar_2"]),
    "collar_2": dict(part="LG-125", node="LG-125__002", turned=[0, 180, 0], bolts=["H-24070"], requires=["spar", *FLANGE], group="thigh_frame", cells=COLLAR, step="H01", waits_on=[], between=["collar_1", "collar_2"]),
    "outer_lug": dict(part="LG-240-L", bolts=["LG-H24100"], requires=["spar", *FLANGE], group="thigh_frame", step="H02", waits_on=[],
                      cells=([7.251, 7.31, 7.40, 7.452, 7.599], [-.436, -.386, -.292, -.242, -.135, .095])),
    "inner_lug": dict(part="LG-242-L", bolts=["LG-H24100"], requires=["spar", *FLANGE], group="thigh_frame", step="H03", waits_on=[],
                      cells=([7.251, 7.31, 7.40, 7.452, 7.599], [-.221, -.171, -.135, -.077, -.027, .095])),
    # The engine cradle goes on the leg's rear, turned up, with its heat shield already on:
    # nobody can see the shield's bolts there. With a calf shell on, none of the cradle's
    # own can be seen either, so both shells wait for them.
    "engine_cradle": dict(part="LG-440", bolts=["H-36140"], aboard=["LG-442__001"], requires=["spar", *FLANGE], group="calf_internal", across=True, cells=CRADLE, step="C01", waits_on=[], rear_up=True),
    # The knee cylinders' brackets. The upper ones face the floor while the leg lies front up, and
    # their bolts show from there alone: rear up, the ears hide two of each four (L4-handoff.md).
    # The lower ones stand beside the cradle's feet, so the cradle lands first;
    # front up, a knee brace stands in their way.
    "outer_upper_bracket": dict(part="LG-345-A", bolts=["H-24070"], requires=["spar", *FLANGE], group="thigh_frame", across=True, cells=UPPER_FORK, step="K03", waits_on=[]),
    "inner_upper_bracket": dict(part="LG-345-B", bolts=["H-24070"], requires=["spar", *FLANGE], group="thigh_frame", across=True, cells=mirrored(UPPER_FORK), step="K04", waits_on=[]),
    "outer_lower_bracket": dict(part="LG-346-A", bolts=["H-24070"], requires=["engine_cradle"], group="shin_frame", across=True, cells=LOWER_FORK, step="K01", waits_on=[], rear_up=True),
    "inner_lower_bracket": dict(part="LG-346-B", bolts=["H-24070"], requires=["engine_cradle"], group="shin_frame", across=True, cells=mirrored(LOWER_FORK), step="K02", waits_on=[], rear_up=True),
    # Only from under the leg can the front stays' bolts be seen. One part, the outer one leaning.
    "inner_front_stay": dict(part="LG-480", node="LG-480__002", bolts=["H-24090"], requires=["spar", *FLANGE], group="shin_frame", across=True, cells=FRONT_STAY, step="A21", waits_on=[], rear_up=True),
    "outer_front_stay": dict(part="LG-480", node="LG-480__001", turned=[0, 0, 5.4916], bolts=["H-24090"], requires=["spar", *FLANGE], group="shin_frame", across=True, cells=FRONT_STAY, step="A21", waits_on=[], rear_up=True),
    # The calf. The inner stay and shell cover the shin harness, so its clamps are
    # bolted and latched before them and stay shut under the shell. The outer shell
    # goes on where a leg clamp's nose stands: `clamps` in STANDS. Still attached:
    # the front plate, the grab rails and the rear.
    "outer_calf_stay": dict(part="LG-482-L", bolts=["H-24090"], requires=["spar", *FLANGE, *BRACKET_ON("outer_lower")], group="shin_frame", cells=CALF_STAY, step="A13", waits_on=[]),
    "inner_calf_stay": dict(part="LG-483-L", bolts=["H-24090"], requires=["spar", *FLANGE, *CLAMPS, *BRACKET_ON("inner_lower")], group="shin_frame", cells=CALF_STAY, step="A14", waits_on=[]),
    "inner_shell": dict(part="LG-415-L", bolts=["S-36140"], requires=[*CRADLE_SECURED, "inner_calf_stay/bolt_1", "inner_calf_stay/bolt_2", *PINNED("inner", "lower")], group="calf_armour_shell",
                        cells=([1.65, 1.90, 2.15, 2.45, 2.907, 3.967, 4.30, 4.591], [-.352, -.20, .10, .308, .65, .986, 1.101]), step="A17", waits_on=["E03", "E06"],
                        state=(dict(machine="shin_latches", state=dict(shut=4)), "Close the harness latches")),
    "inner_hatch": dict(part="LG-460-B", bolts=[], requires=[f"inner_shell/bolt_{n}" for n in range(1, 5)], group="", cells=([2.907, 3.10, 3.75, 3.967], [.308, .65, .986]), step="A20", waits_on=[]),
    "inner_hatch_pin": dict(part="LG-461", node="LG-461__002", bolts=["H-12030"], requires=["inner_hatch"], group="", cells=([2.978, 3.50, 4.014], [.936, 1.034]), step="A20", waits_on=[]),
    # The clamp's nose comes back through the window left open at (2.672 to 2.927, -.155 to .15).
    "outer_shell": dict(part="LG-410-L", bolts=["S-36140"], requires=[*CRADLE_SECURED, "outer_calf_stay/bolt_1", "outer_calf_stay/bolt_2", *PINNED("outer", "lower")], group="calf_armour_shell",
                        cells=([1.65, 1.90, 2.15, 2.45, 2.672, 2.927, 3.967, 4.30, 4.591], [-.352, -.155, .15, .308, .65, .986, 1.101]), step="A15", waits_on=["E03", "E06"]),
    "outer_hatch": dict(part="LG-460-A", bolts=[], requires=[f"outer_shell/bolt_{n}" for n in range(1, 5)], group="", cells=([2.907, 3.10, 3.75, 3.967], [.308, .65, .986]), step="A19", waits_on=[]),
    "outer_hatch_pin": dict(part="LG-461", node="LG-461__001", turned=[0, 0, 0], bolts=["H-12030"], requires=["outer_hatch"], group="", cells=([2.978, 3.50, 4.014], [.936, 1.034]), step="A19", waits_on=[]),
    # The services. The block stands on the beam's front arm and takes the service loop, whose
    # tail hangs behind the block's own pipes in two clips; both face up while the leg lies front up.
    "service_block": dict(part="LG-250-L", bolts=["H-24070"], requires=["spar", *FLANGE], group="thigh_services", across=True, cells=BLOCK, step="H04", waits_on=[]),
    "upper_clip": dict(part="LG-256", bolts=["H-12030"], requires=["spar", *FLANGE], group="thigh_services", across=True, cells=CLIP, step="H05", waits_on=[]),
    "lower_clip": dict(part="LG-256", node="LG-256__002", turned=[0, 0, 0], bolts=["H-12030"], requires=["spar", *FLANGE], group="thigh_services", across=True, cells=CLIP, step="H05", waits_on=[]),
    "service_loop": dict(part="LG-255", bolts=[], requires=LOOP_READY, group="flex", across=True, cells=LOOP, step="H05", waits_on=[]),
    # Both manifolds go on while the leg is rear up for the cradle: the feed manifold on the cradle's
    # knee end, the knee manifold on the beam's back.
    "feed_manifold": dict(part="LG-505", bolts=["H-12040"], requires=CRADLE_SECURED, group="calf_internal", across=True, cells=FEED, step="C04", waits_on=[], rear_up=True),
    "knee_manifold": dict(part="LG-500", bolts=["H-12040"], requires=["spar", *FLANGE], group="thigh_services", across=True, cells=KNEE_BLOCK, step="V01", waits_on=[], rear_up=True),
    # The runs. Rigid pipes push into the service block's own pipes, on the beam's inner side; the hoses
    # and the harness's two leads end on the knee cylinders. The harness lies on the propellant pipes.
    "hydraulic_pipes": dict(part="LG-501-L", bolts=[], requires=[*FASTENED("knee_manifold"), *FASTENED("service_block")], group="thigh_services", across=True, cells=PIPE_501, step="V02", waits_on=[], rear_up=True,
                            aim=[.47, 7.08, -.28]),
    "propellant_pipes": dict(part="LG-503-L", bolts=[], requires=[*FASTENED("service_block"), *FASTENED("knee_manifold"), *BRACKET_ON("outer_upper"), *BRACKET_ON("inner_upper")], group="thigh_services", across=True, cells=PIPE_503, step="V05", waits_on=[], rear_up=True, aim=[.345, 7.83, -.14]),
    "thigh_harness": dict(part="LG-510", bolts=[], requires=["propellant_pipes", "outer_hoses", *PINNED("outer", "upper", "lower"), *PINNED("inner", "upper", "lower")], group="thigh_services", across=True, cells=HARNESS, step="V06", waits_on=[], rear_up=True,
                          aim=[.345, 7.876, -.14]),
    "outer_hoses": dict(part="LG-502-A", bolts=[], requires=[*FASTENED("knee_manifold"), *PINNED("outer", "upper", "lower")], group="flex", across=True, cells=HOSE, step="V03", waits_on=[], rear_up=True, aim=[-.2, 6.65, .46]),
    "inner_hoses": dict(part="LG-502-B", bolts=[], requires=[*FASTENED("knee_manifold"), *PINNED("inner", "upper", "lower"), "thigh_harness"], group="flex", across=True, cells=mirrored(HOSE), step="V04", waits_on=[], rear_up=True, aim=[.2, 6.65, .46]),
    "crossover_feed": dict(part="LG-504", bolts=[], requires=["propellant_pipes", *FASTENED("feed_manifold")],
                           group="flex", across=True, cells=([4.65, 4.93, 5.33], [-.12, -.05, .05, .12]),
                           step="V10", waits_on=[], rear_up=True, aim=[0, 5.33, .646]),
    # V08, brief 06a. Two blocks close over the propellant lines and harness,
    # the lower side block over the hydraulic pair. The rear block seats from above.
    "upper_pipe_clamp": dict(part="LG-520-A", bolts=["H-12030"], requires=["thigh_harness"], group="thigh_services",
                             cells=([7.80, 7.88, 7.92], [-.10, .0, .10, .21]), step="V08", waits_on=[], rear_up=True),
    "lower_pipe_clamp": dict(part="LG-520-B", bolts=["H-12030"], requires=["hydraulic_pipes"], group="thigh_services",
                             cells=([7.01, 7.03, 7.07, 7.1], [-.25, -.21, -.13, -.09]), step="V08", waits_on=[], rear_up=True),
    "rear_pipe_clamp": dict(part="LG-520-C", bolts=["H-12030"], requires=["thigh_harness"], group="thigh_services", across=True,
                            cells=([7.11, 7.15, 7.25], [.15, .19, .27, .31]), step="V08", waits_on=[], rear_up=True),
    "crossover_harness": dict(part="LG-511", bolts=[], requires=["thigh_harness", "harness", "crossover_feed"],
                              group="flex", across=True, cells=CROSSOVER,
                              step="V12", waits_on=[], rear_up=True, joined={"feed_nuts": JOINED["feed_nuts"]}, aim=[0, 5.33, .686]),
    # The guard is a thin pressing over six deep bosses. Keep the windows
    # between the bosses, and both notches beside the knee hoses, open.
    "cable_guard": dict(part="LG-230", bolts=["LG-H12230"], requires=[*CLAMPS_SECURED, "crossover_harness", "inner_hoses"],
                        group="thigh_services", across=True, cells=([6.10, 6.161, 6.20, 6.43, 6.641, 6.679, 7.101, 7.14], [-.186, -.152, -.132, -.079, -.041, .041, .079, .132, .152, .186]),
                        step="V09", waits_on=[], rear_up=True, joined=REAR_ENDS, aim=[0, 6.66, .567]),
    "rear_lug": dict(part="LG-244-L", bolts=["LG-H24100"], requires=["spar", *FLANGE], group="thigh_frame", step="H08", waits_on=[],
                     across=True, rear_up=True, cells=([7.251, 7.31, 7.38, 7.45, 7.54, 7.599], [-.209, -.13, -.07, .0, .09]), aim=[.05, 7.425, .218]),
    "shroud": dict(part="LG-420", bolts=["S-36140"],
                   requires=[*(f"{s}_shell/bolt_{i}" for s in ("outer", "inner") for i in range(1, 5)),
                             *(f"hanger_rail_{s}/bolt_{i}" for s in (1, 2) for i in (1, 2))],
                   group="calf_armour_shell", step="A26", waits_on=[], across=True, rear_up=True,
                   cells=([1.65, 1.74, 2., 2.15, 2.3, 2.57, 2.86, 3.18, 3.26, 3.48, 3.77, 4.11, 4.25, 4.38, 4.561],
                          [-.931, -.88, -.75, -.64, -.54, -.43, -.28, .0, .28, .43, .54, .64, .75, .88, .931])),
    "bridge": dict(part="LG-430", bolts=["S-24090"], requires=[f"shroud/bolt_{i}" for i in range(1, 5)],
                   group="calf_armour_shell", step="A28", waits_on=[], across=True, rear_up=True,
                   cells=([3.257, 3.32, 3.38, 3.434, 3.501], [-.465, -.365, -.25, .25, .365, .465]), aim=[.44, 3.45, 1.238]),
    "outer_grab": dict(part="LG-470", bolts=["H-24070"], requires=[f"shroud/bolt_{i}" for i in range(1, 5)],
                       group="calf_armour_shell", step="A29", waits_on=[], rear_up=True,
                       cells=([3.013, 3.084, 3.15, 3.82, 3.87, 3.962], [-.344, -.32, -.265, -.242])),
    "inner_grab": dict(part="LG-470", node="LG-470__002", turned=[0, 180, 0], bolts=["H-24070"], requires=[f"shroud/bolt_{i}" for i in range(1, 5)],
                       group="calf_armour_shell", step="A29", waits_on=[], rear_up=True),
    # The outer hip pin needs 218 mm against 205 behind LG-260-A. Both brackets
    # therefore wait for the hanging leg, with both front pins fully home.
    # The inner bracket crosses the service block's way in.
    **{f"{side}_front_bracket": dict(part=f"LG-260-{hand}", bolts=["H-24090"],
                                     requires=[f"{side}_lug/bolt_{i}" for i in (1, 2)] + ([f"service_block/bolt_{i}" for i in range(1, 5)] if side == "inner" else []),
                                     group="thigh_armour_brackets", docked=True, step=step, waits_on=[],
                                     cells=([6.117, 6.17, 6.20, 6.30, 6.46, 6.70, 6.88, 7.05, 7.30, 7.65, 8.013],
                                            [-.845, -.78, -.715, -.64, -.60, -.48, -.38, -.314]))
       for side, hand, step in [("outer", "A", "H06"), ("inner", "B", "H07")]},
    # Over both brackets, four screws into their pads, and between the side plates. Its wings
    # stand in front of both side plates' front screws.
    "front_plate": dict(part="LG-200", bolts=["S-36140", "S-24090"], requires=[*(f"{side}_front_bracket/bolt_{n}" for side in ("outer", "inner") for n in range(1, 5)),
                                                                             *(f"outer_cheek/bolt_{n}" for n in range(1, 9)), *(f"inner_cheek/bolt_{n}" for n in range(1, 5))],
                        group="thigh_armour_shell", docked=True, across=True, step="D04", waits_on=[],
                        cells=([5.728, 5.95, 6.3, 6.65, 7.0, 7.4, 7.8, 8.15, 8.36, 8.506], [-1.15, -1.0, -.85, -.7, -.6, -.5, -.3, .3, .5, .6, .7, .85, .999])),
}
# The crane plates' stands in the module stores, one island north of the chest lift's ground
# (KEEP_CLEAR in workshop_zones.py) and west of the way out of the outer calf stay's end bay, each plate turned as it hangs or lies on the
# leg: the inner one along its two posts, the three for the hanging leg upright
# beside it, in the order they go: each one's cables hang where the last one stood. `points`: lifting points, on the
# model's own faces. `contacts`: the posts' tops. The hanging leg's plates come
# down beside the leg and go straight in: `out` is the way back from the seat,
# `rig` hangs the spreader clear of the hip above it (`clearance` over the
# lifting points; without it, over the plate's middle), and the platform rides
# (`side`, `offset`, `deck_y`) over the gantry's rails at the seat and clear of
# the orientation stair at the stand. `lamps` stand on the deck, whole. `clamps`:
# the leg clamps the crane needs at the rig, when not closed (indexed_leg_rail.gd).
# `leg_pose` "rear_up": lands straight down on the leg raised and rolled rear up,
# and lies that way on its stand too; `travel`: how high it crosses the hall.
STANDS = dict(
    # On the shelving top behind the outer calf shell, on its four seat pads. The platform
    # hangs over the aisle there and outside the HIGH walkway at the leg.
    engine_cradle=dict(support="engine_cradle_stand", place="Engine cradle stand", position=[-8.05, 2.82, -6.0], on="divider_1", leg_pose="rear_up", travel=7.7,
                       points=dict(cradle_outer=[-.49, 3.34, .95], cradle_inner=[.49, 3.34, .95]),
                       contacts=[[x, y, .351] for x in (-.235, .235) for y in (2.88, 4.03)], clearance=1.4, side=[-1, 0, 0], offset=4.15),
    inner_cheek=dict(support="thigh_plate_stand", place="Thigh plate stand", position=[-9.65, 1.05, 3.15],
                     points=dict(plate_near=[.805, 6.3, -.155], plate_far=[.914, 7.9, -.079]),
                     contacts=[[.787, 6.85, .819], [.795, 8.0, .835]], approach_out=.35, clamps="either"),
    # On top of the parts hall's shelving, over its own stay (`on`: the shelving
    # unit), its platform over the next aisle; at the leg the platform hangs
    # outside the raised walkway.
    inner_shell=dict(support="inner_shell_stand", place="Inner calf shell stand", position=[-4.0, 2.9, -2.75], on="divider_2",
                     points=dict(shell_near=[.81, 2.6, -.352], shell_far=[.81, 3.7, -.352]),
                     contacts=[[.9, 2.6, 1.048], [.9, 4.2, 1.048]], approach_out=.7, clearance=.6, side=[1, 0, 0], offset=3.15, clamps="either"),
    # Its mirror, over the aisle on the other side. Both come down .7 out, clear
    # of the ankle braces' handles.
    outer_shell=dict(support="outer_shell_stand", place="Outer calf shell stand", position=[-8.05, 2.9, -2.75], on="divider_1",
                     points=dict(shell_near=[-.81, 2.6, -.352], shell_far=[-.81, 3.7, -.352]),
                     contacts=[[-.9, 2.6, 1.048], [-.9, 4.2, 1.048]], approach_out=-.7, clearance=.6, side=[-1, 0, 0], offset=3.15, clamps="open"),
    shroud=dict(support="shroud_stand", place="Calf shroud stand", position=[-4.0, 3.08, -6.0], on="divider_2", leg_pose="rear_up", travel=7.7,
                points=dict(shroud_outer=[-.59, 3.18, 1.25], shroud_inner=[.59, 3.18, 1.25]),
                contacts=[[x, y, 1.14] for x in (-.50, .50) for y in (2.65, 3.97)], clearance=1.4, side=[1, 0, 0], offset=4.15),
    outer_cheek=dict(support="outer_thigh_plate_stand", place="Outer thigh plate stand", at=[-8.98, 3.95],
                     points=dict(plate_front=[-1.149, 8.2, 0], plate_rear=[-.993, 8.2, .6]), normal=[-1, 0, 0],
                     posts=[[-.8, .02], [-.8, .45]], out=[[-.5, .9, 0], [-.5, 0, 0]],
                     rig=[-.75, 0, 0], clearance=1.3, spreader=[[0, 0, -.3], [0, 0, .3]], side=[0, 0, 1], offset=3.7, deck_y=-1.35, lamps=[[-1.75, 7.0, -.6], [-1.75, 7.0, -1.2]]),
    rear_inner_plate=dict(support="rear_inner_plate_stand", place="Inner rear plate stand", at=[-8.98, 3.17],
                          points=dict(plate_left=[.3, 8.1, .935], plate_right=[.6, 8.1, .935]), normal=[0, 0, 1],
                          posts=[[.4, .8], [.66, .76]], out=[[0, .9, .5], [0, 0, .5]],
                          rig=[.25, 0, .45], clearance=1.6, spreader=[[-.15, 0, 0], [.15, 0, 0]], side=[-1, 0, 0], offset=3.1, deck_y=-1.45, lamps=[[.2, 7.0, 1.7], [.85, 7.0, 1.7]]),
    rear_outer_plate=dict(support="rear_outer_plate_stand", place="Outer rear plate stand", at=[-8.98, 2.78],
                          points=dict(plate_left=[-.7, 8.1, .935], plate_right=[-.35, 8.1, .935]), normal=[0, 0, 1],
                          posts=[[-.7, .78], [-.45, .78]], out=[[.5, 0, .5], [0, 0, .5]],
                          rig=[.4, 0, .55], clearance=1.6, spreader=[[-.18, 0, 0], [.18, 0, 0]], side=[-1, 0, 0], offset=3.2, deck_y=-1.45, lamps=[[-.95, 7.0, 1.7], [-.2, 7.0, 1.7]]),
    # In the Foot Bay by the hall's wall, clear of the parked leg cart's step, of a booster strap swung round to
    # Workbench 1 (band_carry_test) and, on the way up the hall, of the wall column: the way there from the crane's console, and from there to the leg's front, passes both leaves of the lower gantry. 0.99 m deep, the plate can't come down between
    # the hip and the shut leaf, so that front stands open.
    front_plate=dict(support="front_thigh_plate_stand", place="Front thigh plate stand", at=[24.0, 7.3],
                     points=dict(plate_left=[-.3, 8.1, -.961], plate_right=[.3, 8.1, -.961]), normal=[0, 0, -1],
                     posts=[[-.71, -.36], [.66, -.36]], out=[[0, .9, -1.1], [0, 0, -1.1]], fronts=["lower"],
                     rig=[0, 0, -.35], clearance=1.6, spreader=[[-.15, 0, 0], [.15, 0, 0]], side=[-1, 0, 0], offset=3.7, deck_y=-1.45, lamps=[]),
)
# A standing plate's lowest point above the floor: its top stays under the leg
# members' crane corridor (workshop_zones.py CORRIDORS).
FOOT = .2
# The hall kit, fixed slots (organisation strategy rule 4).
HALL = [("d", ["H-24090", "S-36140", "S-24090"]), ("L", ["LG-265-L", "LG-266-L"]), ("L", ["LG-270-L", "LG-271-L"]),
        # Lower deck, then the taller guard above it.
        ("L", ["LG-461", "LG-320-L"]), ("L", ["LG-310", "LG-325-L"])]
# Too tall for a shelf: upright on the ends of the shelving either side of the
# legs aisle, on the hall's front (shelving unit: [part, bay width], west to east).
END_BAYS = {"divider_1": [["LG-482-L", 1.22]], "divider_2": [["LG-483-L", 1.22]]}
# Length along the shelf, the thin way out into the aisle.
KIT_ROTATIONS = {"LG-260-A": [0, 0, 90], "LG-260-B": [0, 0, 90], "LG-265-L": [0, 0, 90], "LG-266-L": [-90, 180, 90], "LG-270-L": [0, 0, 90], "LG-271-L": [0, 0, 90],
                 "LG-330": [0, 90, -35], "LG-320-L": [0, 90, 0], "LG-325-L": [0, -90, 0], "LG-310": [90, 0, 90], "LG-155": [0, 0, 0],
                 "LG-125": [0, 90, 0], "LG-240-L": [0, 90, 0], "LG-242-L": [0, 0, 0], "LG-244-L": [0, 0, 0], "LG-430": [0, 0, 0], "LG-470": [0, 0, 90],
                 "LG-460-B": [-90, -90, 0], "LG-460-A": [-90, 90, 0], "LG-461": [0, 0, 90], "LG-482-L": [0, 90, 0], "LG-483-L": [0, -90, 0], "LG-480": [0, 0, 90],
                 "LG-345-A": [0, 0, 0], "LG-345-B": [0, 0, 0], "LG-346-A": [0, 0, 0], "LG-346-B": [0, 0, 0],
                 "LG-250-L": [0, 180, 90], "LG-255": [0, 90, 0], "LG-505": [-90, 0, 0], "LG-500": [0, 0, 90],
                 "LG-501-L": [0, 90, 0], "LG-503-L": [84, 0, 90], "LG-510": [45, 0, 90], "LG-504": [0, 0, 90], "LG-511": [0, 0, 90], "LG-230": [0, 0, 90]}
# Stocked now, in the places aisles 1 and 5 keep for them (author_workshop_blockout.py DEEP_AISLES).
HALL_BAYS = ["LG-345-A", "LG-345-B", "LG-346-A", "LG-346-B", "LG-250-L", "LG-255", "LG-460-A", "LG-480",
             "LG-501-L", "LG-502-A", "LG-502-B", "LG-503-L", "LG-510", "LG-520-A", "LG-520-B", "LG-520-C", "LG-504", "LG-511", "LG-230", "LG-H12230", "LG-244-L", "LG-430", "LG-470", "LG-260-A", "LG-260-B"]


def r(v):
    v = round(v, 4)
    return 0.0 if v == 0 else v


def godot(v):
    return [v[0], v[2], -v[1]]


# ------------------------------------------------------------------- model
def _matrix(node):
    x, y, z, w = node.get("rotation", [0, 0, 0, 1])
    s = node.get("scale", [1, 1, 1])
    rot = [[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
           [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
           [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]
    return [[rot[i][j] * s[j] for j in range(3)] for i in range(3)], node.get("translation", [0, 0, 0])


def models():
    """Every armour model's nodes together: the leg's node names are unique."""
    out = {}
    for path in MODELS:
        nodes = model(path)
        assert not out.keys() & nodes.keys(), path
        out.update(nodes)
    return out


def model(path):
    """{node name: (triangles, extras)} in the leg's source space."""
    data, binary = glb_io.read(path)
    out = {}

    def accessor(index):
        a = data["accessors"][index]
        view = data["bufferViews"][a["bufferView"]]
        code, size = {5126: ("f", 4), 5123: ("H", 2), 5125: ("I", 4), 5121: ("B", 1)}[a["componentType"]]
        width = {"SCALAR": 1, "VEC3": 3}[a["type"]]
        stride = view.get("byteStride", size * width)
        start = view.get("byteOffset", 0) + a.get("byteOffset", 0)
        rows = [struct.unpack_from("<%d%s" % (width, code), binary, start + i * stride) for i in range(a["count"])]
        return [row[0] for row in rows] if width == 1 else rows

    def walk(index, frame):
        node = data["nodes"][index]
        assert "matrix" not in node, node.get("name")
        m, t = _matrix(node)
        rot = [[sum(frame[0][i][k] * m[k][j] for k in range(3)) for j in range(3)] for i in range(3)]
        at = [sum(frame[0][i][k] * t[k] for k in range(3)) + frame[1][i] for i in range(3)]
        if "mesh" in node:
            triangles = []
            for primitive in data["meshes"][node["mesh"]]["primitives"]:
                points = [[sum(rot[i][k] * p[k] for k in range(3)) + at[i] for i in range(3)] for p in accessor(primitive["attributes"]["POSITION"])]
                order = accessor(primitive["indices"])
                triangles += [[points[i] for i in order[n:n + 3]] for n in range(0, len(order), 3)]
            out[node["name"]] = (triangles, node.get("extras", {}))
        for child in node.get("children", []):
            walk(child, (rot, at))
        # A part the model splits into pieces that move apart: whole again under its own name.
        pieces = [data["nodes"][c]["name"] for c in node.get("children", []) if data["nodes"][c]["name"].startswith(node.get("name", "") + ".")]
        if "mesh" not in node and pieces and "instance_id" in node.get("extras", {}):
            out[node["name"]] = ([t for name in pieces for t in out[name][0]], node["extras"])

    for root in data["scenes"][data.get("scene", 0)]["nodes"]:
        walk(root, ([[1, 0, 0], [0, 1, 0], [0, 0, 1]], [0, 0, 0]))
    return out


def _clip(polygon, axis, limit, below):
    out = []
    for i, p in enumerate(polygon):
        q = polygon[i - 1]
        p_in = p[axis] <= limit if below else p[axis] >= limit
        q_in = q[axis] <= limit if below else q[axis] >= limit
        if p_in != q_in:
            t = (limit - q[axis]) / (p[axis] - q[axis])
            out.append([q[k] + (p[k] - q[k]) * t for k in range(3)])
        if p_in:
            out.append(p)
    return out


def boxes(triangles, cells, origin, side=2):
    """One box per grid cell the model passes through, as deep as it is there.
    The grid runs along the leg (Y) and along `side`."""
    out = []
    for y0, y1 in zip(cells[0], cells[0][1:]):
        for z0, z1 in zip(cells[1], cells[1][1:]):
            lo, hi = [9.0] * 3, [-9.0] * 3
            for triangle in triangles:
                if (max(p[1] for p in triangle) <= y0 or min(p[1] for p in triangle) >= y1
                        or max(p[side] for p in triangle) <= z0 or min(p[side] for p in triangle) >= z1):
                    continue
                polygon = triangle
                for axis, limit, below in ((1, y0, False), (1, y1, True), (side, z0, False), (side, z1, True)):
                    polygon = _clip(polygon, axis, limit, below) if polygon else polygon
                for p in polygon:
                    lo = [min(lo[k], p[k]) for k in range(3)]
                    hi = [max(hi[k], p[k]) for k in range(3)]
            if all(hi[k] - lo[k] > .004 for k in range(3)):
                out.append(([r((lo[k] + hi[k]) / 2 - origin[k]) for k in range(3)], [r(hi[k] - lo[k]) for k in range(3)]))
    return out


def _under(triangles, x, z):
    """The model's lowest point over a stand post (.20 x .22) at x, z."""
    found = []
    for triangle in triangles:
        polygon = triangle
        for axis, limit, below in ((0, x - .11, False), (0, x + .11, True), (2, z - .12, False), (2, z + .12, True)):
            polygon = _clip(polygon, axis, limit, below) if polygon else polygon
        found += [p[1] for p in polygon]
    return min(found)


# ---------------------------------------------------------------- document
def key_of(family):
    return SHARED.get(family, family.lower())


def tube(center, outer, inner, length, axis):
    return dict(shape="tube", center=[r(v) for v in center], outer=outer, inner=inner, length=length, axis=axis)


def document():
    nodes = models()
    # A docked plate waits for the hip to carry the leg, and holds its pins in.
    robot = json.loads((ASSETS / "robot-definitions.json").read_text())
    hung = dict(all=[dict(owner="pelvis", slot=s) for s in robot["assemblies"]["pelvis"]["milestones"][OWNER + "_secured"]])
    parts = {key_of(f): dict(family=f, variant="armour", title=f"{f} · {t}", short_title=t, carry_class=c) for f, (t, c) in KINDS.items()}
    titles = {f: f"{f} · {t}" for f, (t, _) in KINDS.items()}
    leg_parts = json.loads((ASSETS / "leg-prototype-definitions.json").read_text())["parts"]
    titles["LG-H24100"] = leg_parts[SHARED["LG-H24100"]]["title"]
    actuator = json.loads((ASSETS / "pitch-actuator-definitions.json").read_text())["parts"]
    titles.update({f: actuator[SHARED[f]]["title"] for f in ("H-12040", "H-12030", "H-24070")})
    titles["H-36140"] = json.loads((ASSETS / "foot-build-definitions.json").read_text())["parts"][SHARED["H-36140"]]["title"]
    titles["S-24090"] = json.loads((ASSETS / "hip-workshop.json").read_text())["parts"]["s-24090"]["title"]
    items, sources, slots, uids, counters = [], {}, {}, {}, {}
    supports, cranes, crane_parts, twins, firsts = {}, [], {}, {}, {}
    drawn_with = {}

    def stock(uid, family, location):
        items.append(dict(instance_id=uid, source_id=uid, part_id=family, kind=key_of(family), location=location))

    def hardware(family, at, shapes):
        counters[family] = counters.get(family, 0) + 1
        uid = f"{family}__A{counters[family]:03}"
        sources[uid] = dict(family=family, position=[r(v) for v in at], rotation_degrees=[0, 0, 0], primitives=shapes)
        stock(uid, family, "bin")
        return uid

    for sid, plate in PLATES.items():
        part = plate["part"]
        node = plate.get("node", part + "__001")
        triangles, extras = nodes[node]
        assert extras["merge_group"] == plate["group"], (node, extras["merge_group"])
        if "aboard" in plate:
            aboard = set(plate["aboard"])
            aboard |= {name for name, (_, e) in nodes.items() if str(e.get("owner", "")).split(".")[0] in aboard}
            drawn_with[node] = sorted(aboard)
            triangles = triangles + [t for name in plate["aboard"] for t in nodes[name][0]]
        points = [p for t in triangles for p in t]
        origin = [r((min(p[k] for p in points) + max(p[k] for p in points)) / 2) for k in range(3)]
        # A part's own frame is the first one's; its turned twin shares the boxes.
        turned = plate.get("turned", [0, 0, 0])
        if turned[2] % 90:  # leaning: its middle is the first one's, carried by the same mesh
            assert not turned[0] and not turned[1], node
            was, now = (nodes[n][0][0][0] for n in (firsts[part][0], node))
            x, y = (firsts[part][1][k] - was[k] for k in range(2))
            c, e = math.cos(math.radians(turned[2])), math.sin(math.radians(turned[2]))
            origin = [r(now[0] + c * x - e * y), r(now[1] + e * x + c * y), origin[2]]
        firsts.setdefault(part, (node, origin))
        solids = boxes(triangles, plate["cells"], origin, 0 if plate.get("across") else 2) if "turned" not in plate else twins[part]
        if part == "LG-504":
            # The short ends at the shin bend across the leg. Slice along
            # their heights, keeping the gap between the two hoses open.
            solids += boxes(triangles, ([4.58, 4.612, 4.625, 4.65], [.695, .74, .79]), origin)
            # On the upper bend a box around both hoses fills the gap
            # that shows the two sensor leads from the floor (V07).
            # Follow the slope of the gap on the model, 175 mm per metre.
            for mm in range(5330, 6000, 50):
                start, end = mm / 1000, min(mm + 50, 6000) / 1000
                between = .487 + .175 * (6.06 - (start + end) / 2)
                solids += boxes(triangles, ([start, end], [.43, between, .66]), origin)
            solids += boxes(triangles, ([6.0, 6.045, 6.08], [-.12, -.05, .05, .12]), origin, 0)
        twins[part] = solids
        parts[key_of(part)]["collision_shapes"] = [dict(type="box", position=c, size=s) for c, s in solids]
        sources[node] = dict(family=part, position=origin, rotation_degrees=turned,
                             primitives=[dict(shape="box", center=c, size=s) for c, s in solids])
        crane = STANDS.get(sid)
        stock(node, part, "support:" + crane["support"] if crane else "bin")
        # Drawn on their own when finished: the hatch and its pin.
        merged = dict(merge_group=plate["group"]) if plate["group"] not in ("", "flex") else {}
        slots[sid] = dict(accepts=key_of(part), pose_source=node, requires=plate["requires"], label=parts[key_of(part)]["title"], **merged)
        if part == "LG-511":
            # service_routes.LOOPS["511"]. The carried coil is separate from
            # the fitted shapes above. Reuse the grippable ends of both collars.
            parts[key_of(part)].update(rolled=1.78, handling=dict(rotation_degrees=[75, 0, 0]),
                                       loose_shapes=[dict(type="cylinder", radius=.106, height=.066)])
            slots[sid]["cable_ends"] = [name for name, end in COUPLINGS.items() if end["slot"] == sid]
            assert len(slots[sid]["cable_ends"]) == 2
        if "aim" in plate:
            slots[sid]["target_offset"] = [r(v - o) for v, o in zip(plate["aim"], origin)]
        if crane:
            slots[sid].update(support_required=True, source_supports=["crane_rigging"])
        gate = dict(requires_state=plate["state"][0], state_refusal=plate["state"][1]) if "state" in plate else {}
        stay = dict(requires_state=REAR_UP[0], state_refusal=REAR_UP[1], fitting_only=True) if plate.get("rear_up") else {}
        slots[sid].update(gate if crane else {**gate, **stay})
        if "joined" in plate:
            slots[sid]["requires_state"] = dict(all=[dict(machine="line_couplings", state=plate["joined"]), REAR_UP[0]])
        uids[sid] = node
        # The plate's own bolts, each family front to back along the leg.
        seats = []
        for family in plate["bolts"]:
            seats += sorted((godot(e["seat"]), godot(e["axis"]), family) for _, e in nodes.values()
                            if e.get("part_id") == family and str(e.get("owner", "")).split(".")[0] == node)
        assert bool(seats) == bool(plate["bolts"]), node
        for n, (seat, axis, family) in enumerate(seats, 1):
            k = max(range(3), key=lambda i: abs(axis[i]))
            # The model's axis may point either way along the hole: outward is away from the leg's middle.
            sign = 1 if seat[k] > 0 else -1
            along = lambda d: [sign * d if i == k else 0.0 for i in range(3)]
            name = "xyz"[k]
            if abs(axis[k]) < .999:  # square to a sloping face: the front plate's ribs
                sign = math.copysign(1, axis[k] * seat[k])
                along = lambda d: [sign * d * v for v in axis]
                name = [r(v) for v in axis]
            outer, bore, thick = WASHERS[WASHER[family]]
            shank, length = BOLTS[family]
            washer, bolt = f"{sid}/washer_{n}", f"{sid}/bolt_{n}"
            uids[washer] = hardware(WASHER[family], [seat[i] + along(thick / 2)[i] for i in range(3)], [tube([0, 0, 0], outer, bore, thick, name)])
            uids[bolt] = hardware(family, [seat[i] + along(thick)[i] for i in range(3)],
                                  [tube(along(-length / 2), shank / 2, 0, length, name), tube(along(shank / 2), shank * .75, 0, shank, name)])
            slots[washer] = dict(accepts=key_of(WASHER[family]), pose_source=uids[washer], requires=plate.get("between", [sid]), **merged, **stay,
                                 label="M%s washer" % WASHER[family][2:], target_offset=[r(v) for v in along(thick / 2)])
            slots[bolt] = dict(accepts=key_of(family), pose_source=uids[bolt], requires=[washer], **merged, **stay,
                               label=titles[family], target_offset=[r(v) for v in along(shank / 2)])

        if plate.get("docked"):
            for other in slots:
                if other.split("/")[0] == sid:
                    # Its own draw group: the plates bolted at the rig are finished long before.
                    slots[other].update(access_policy="mounted", merge_group=plate["group"] + "_docked", requires_state=json.loads(json.dumps(hung)), state_refusal="Finish docking the leg")
        if crane:  # like the leg's other crane members, unbolted only with the crane on it
            local = lambda p: [r(p[k] - origin[k]) for k in range(3)]
            low = [min(p[1] for t in triangles for p in t)]
            if "at" in crane:  # upright on posts under its lowest edges
                contacts = [local([x, _under(triangles, x, z), z]) for x, z in crane["posts"]]
                at = [crane["at"][0], r(FOOT + origin[1] - low[0]), crane["at"][1]]
            else:
                contacts, at = [local(p) for p in crane["contacts"]], crane["position"]
            entry = dict(task=sid, title=KINDS[part][0], place=crane["place"], support=crane["support"], load_uid=node, owner=OWNER, slot=sid,
                         milestone=sid + "_secured", position=at, seat=origin, points={k: local(p) for k, p in crane["points"].items()}, contacts=contacts)
            if "at" in crane:
                entry.update(docked=True, out=crane["out"], normal=crane["normal"], rig=crane["rig"], clearance=crane["clearance"], spreader=crane["spreader"],
                             side=crane["side"], offset=crane["offset"], deck_y=crane["deck_y"], lamps=[local(p) for p in crane["lamps"]],
                             **{k: crane[k] for k in ("fronts",) if k in crane})
            else:
                entry.update({k: crane[k] for k in ("approach_out", "clearance", "side", "offset", "on", "clamps", "leg_pose", "travel") if k in crane})
            cranes.append(entry)
            supports[crane["support"]] = dict(parts=[key_of(part)], item_ids=[node])
            crane_parts[node] = dict(owner=OWNER, slot=sid, support=crane["support"], stock_position=at, delivery_support="crane_rigging")

    cranes.sort(key=lambda entry: list(STANDS).index(entry["task"]))

    def fasteners(sid):
        return [s for s in slots if s.startswith(sid + "/")]

    def page(title, goal, page_slots, objectives, context, **extra):
        return dict(title=title, goal=goal, slots=page_slots, objectives=objectives, view="components", context_sources=context,
                    diagram_views=[dict(title=title, sources=[uids[s] for s in page_slots], context=context, offsets={}, direction=[1, 1, 1], up=[0, 1, 0], context_padding=.08)], **extra)

    def delivery(sid, goal, step, context, rig=()):
        """The ridden trip and the seat, then the plate's own washers and screws.
        `rig`: what the leg rig does before the crane comes."""
        done = dict(machine="service_crane", task=sid, phase="released")
        ride = lambda command: dict(op="operate", machine="service_crane", command=command, task=sid, completed_by=dict(done))
        # Over the gantry's front the hook needs the upper leaves open.
        gantry = lambda command, by: dict(op="operate", machine="workshop_access", command=command, completed_by=by)
        front = [gantry("upper_open", dict(done))] if PLATES[sid].get("docked") else []
        # `fronts` opens from the 8.4 m deck, so before the ride; shut again it is the deck the screws are turned from.
        deck = [gantry(f + "_open", dict(done)) for f in STANDS[sid].get("fronts", [])]
        shut = [gantry(f + "_close", dict(all=[dict(owner=OWNER, slot=s) for s in fasteners(sid)])) for f in STANDS[sid].get("fronts", [])]
        name = KINDS[PLATES[sid]["part"]][0]
        step_id = lambda n: "%s%02d" % (step[0], int(step[1:]) + n)
        return [
            page("Deliver the " + name, goal, [sid],
                 [dict(op="operate", machine="leg_rail", command=c, completed_by=dict(done), **hide) for c, hide in rig]
                 + deck + [ride(c) for c in ("ride_call", "ride_pickup", "ride_engage")] + front + [ride("ride_carry"),
                  dict(op="seat", slot=sid, task=sid, via=dict(machine="service_crane", command="ride_seat"),
                       requires_state=dict(machine="service_crane", task=sid, phase="arrived"), completed_by=dict(done)), ride("ride_release")],
                 [uids.get(c, c) for c in context], step_id=step_id(0), machine_scope=dict(service_crane=dict(task=sid)),
                 completed_by=dict(all=[dict(owner=OWNER, slot=sid), dict(done)])),
            page("Fasten the " + name, "Fit a washer and a captive screw in each hole.", fasteners(sid), shut + [dict(op="fit", slots=fasteners(sid))], [uids[sid]], step_id=step_id(1)),
        ]

    def by_hand(title, goal, plates, step, context, facing_up="", last=(), from_deck=""):
        """Plates carried in together, then their washers and screws. Bolts that
        face up are seen from the leg rig's walkways at LOW, past the braces: `facing_up` names them.
        `last`: a part that goes on over them. `from_deck`: the gantry front they are fitted from, asked shut if it is open."""
        small = [s for sid in plates for s in fasteners(sid)]
        slots_here = [*plates, *small, *last]
        done = dict(all=[dict(owner=OWNER, slot=s) for s in slots_here])
        before = [dict(op="operate", machine="leg_rail", command=f"gallery_{side}:low", hide_when_met=True, completed_by=done) for side in facing_up]
        if from_deck:
            before.append(dict(op="operate", machine="workshop_access", command=f"{from_deck}_close", hide_when_met=True, completed_by=done))
        return page(title, goal, slots_here, before + [dict(op="fit", slots=list(group)) for group in (plates, small, last) if group or group is small], [uids.get(c, c) for c in context], step_id=step)

    stays, bolts = ["outer_stay", "inner_stay"], fasteners("outer_stay") + fasteners("inner_stay")
    beam = ["LG-120__001"]
    rear = ["rear_outer_stay", "rear_inner_stay"]
    rear_bolts = [s for sid in rear for s in fasteners(sid)]
    # Both side shells arrive front up. Once on they retire the first turnover's return.
    shells = dict(all=[dict(owner=OWNER, slot=s) for s in ("outer_shell", "inner_shell")])
    seated = dict(owner="pelvis", slot=OWNER)
    rear_up = ("headstock:grip", "clamps:release", "lift:up", "roll:180")
    def ridden_up(title, goal, side, part, small, step, context, done_with=(), runs=None):
        """`part` carried up on one walkway to HIGH, bolted on there with `small`, and down again. Only the
        walkway's own lever takes the player there and back. It is asked down again only while the leg
        is rear up, as the roll waits for both, and until a later page has used it (`done_with`)."""
        # `runs`: hoses fitted on the same ride, in one `fit` with the bolts as they go on in either order,
        # and the couplings worked up there after and before them.
        hoses, ends, first = runs or ((), (), ())
        ends_made = [dict(machine="line_couplings", state={g: JOINED[g]}) for g in [*first, *ends]]
        fitted = dict(all=[dict(owner=OWNER, slot=s) for s in [part, *small, *hoses]] + ends_made)
        joined = lambda groups: [dict(op="operate", machine="line_couplings", command=g) for g in groups]
        operate = lambda command, **extra: dict(op="operate", machine="leg_rail", command=command, **extra)
        return page(title, goal, [part, *small, *hoses],
                    [operate(c, completed_by=fitted) for c in (*rear_up, f"gallery_{side}:high")] + joined(first) + [dict(op="fit", slots=[part])] + ([dict(op="fit", slots=[*small, *hoses])] if small or hoses else []) + joined(ends) + [
                     operate(f"gallery_{side}:low", requires_state=fitted, completed_by=dict(any=[seated, dict(machine="leg_rail", state=dict(roll=0)), *(dict(owner=OWNER, slot=s) for s in done_with)]))],
                    [uids.get(context, context)], step_id=step)

    # Both rear panels have recessed screws behind the nozzle lips. Each pair
    # is visible only from the nearer walkway at HIGH. The grab rails run
    # down the flanks and are reached from LOW, the leg still rear up.
    def closure(title, goal, side, panel, step, last=False):
        grab = panel.endswith("_grab")
        hand = grab or (panel == "bridge" and side == "l")
        small = fasteners(panel) if grab else half(panel, side)
        ids = ([panel] if hand else []) + small
        fitted = dict(all=[dict(owner=OWNER, slot=s) for s in ids])
        lever = f"gallery_{side}:"
        def control(c, **extra):
            return dict(op="operate", machine="leg_rail", command=c, **extra)
        work = [control(c, completed_by=fitted) for c in rear_up]
        work.append(control(lever + ("low" if grab else "high"), completed_by=fitted))
        if hand:
            work.append(dict(op="fit", slots=[panel]))
        work.append(dict(op="fit", slots=small))
        if not grab:
            later = dict(owner=OWNER, slot="bridge" if panel=="shroud" else "outer_grab")
            if panel=="shroud" and side=="l":
                # The bridge rides this same walkway up after the opposite pair.
                later = dict(all=[dict(owner=OWNER, slot=s) for s in half(panel, "r")])
            work.append(control(lever + "low", requires_state=fitted, completed_by=dict(any=[
                seated, dict(machine="leg_rail", state=dict(roll=0)), later])))
        if last:
            work += [control(c, requires_state=fitted, completed_by=seated) for c in ("roll:0", "lift:down", "clamps:grab", "headstock:park")]
        context = ("outer_shell" if side == "r" else "inner_shell") if grab else "shroud" if hand else panel
        return page(title, goal, ids, work, [uids[context]], step_id=step)

    # Four rides, each with one part in the hands. From each side, at HIGH, show two of the cradle's
    # holes, that side's lower knee bracket, and that side's two bolts of each manifold, whose own body
    # hides the others. Two rides, the outer knee cylinder, two rides, the inner one
    # (author_knee_cylinders.py AFTER).
    half = lambda sid, side: [f"{sid}/{part}_{n}" for n in ((1, 2) if side == "r" else (3, 4)) for part in ("washer", "bolt")]
    again = ["outer_cylinder", "feed_manifold"]
    sides = [
        ridden_up("Cradle and knee manifold, inner side", "Carry the knee manifold up on the walkway and fit it to the back of the upper-leg beam, then bolt down the inner side of the manifold and the cradle.",
                  "l", "knee_manifold", [*half("knee_manifold", "l"), *half("engine_cradle", "l")], "C02", "engine_cradle", again),
        ridden_up("Cradle and knee bracket, outer side", "Carry the outer lower knee bracket up on the walkway and fit it, then bolt down the bracket and the outer side of the cradle and the knee manifold.",
                  "r", "outer_lower_bracket", [*fasteners("outer_lower_bracket"), *half("engine_cradle", "r"), *half("knee_manifold", "r")], "C02", "engine_cradle", again),
        # V10 needs these pipes and takes the outer walkway up again.
        # After the pipes go on, C04 must no longer call it back down.
        ridden_up("Feed manifold and outer hoses", "Carry the feed manifold and the outer hoses up on the walkway and fit both. To tighten a hose nut, hold E, then circle the mouse clockwise.",
                  "r", "feed_manifold", half("feed_manifold", "r"), "C04", "engine_cradle", ["propellant_pipes"], runs=(["outer_hoses"], ["outer_nuts"], ())),
        ridden_up("Inner lower knee bracket", "Carry the bracket up on the walkway and fit it, then bolt down the bracket and the inner side of the feed manifold.",
                  "l", "inner_lower_bracket", [*fasteners("inner_lower_bracket"), *half("feed_manifold", "l")], "K02", "engine_cradle", ["hydraulic_pipes"]),
    ]
    # The runs, both cylinders in. The pipes and the harness go in from the inner walkway at LOW, beside the
    # service block's own pipes; the inner hoses and the pipes' nuts are one ride.
    # `parts` in one `fit`: the nearer shelf glows, so either may be in the hands first (2026-12-26).
    def runs_page(title, goal, parts, step, ends=()):
        done = dict(all=[dict(owner=OWNER, slot=s) for s in parts] + [dict(machine="line_couplings", state={g: JOINED[g]}) for g in ends])
        operate = lambda command, **extra: dict(op="operate", machine="leg_rail", command=command, completed_by=done, **extra)
        return page(title, goal, list(parts), [operate(c) for c in rear_up] + [operate("gallery_l:low", hide_when_met=True)]
                    + [dict(op="fit", slots=list(parts))] + [dict(op="operate", machine="line_couplings", command=g) for g in ends], [uids["service_block"], uids["knee_manifold"]], step_id=step)
    runs = [
        runs_page("Thigh pipes", "Push both pipe pairs into the service block's pipes from the inner walkway.", ["propellant_pipes", "hydraulic_pipes"], "V02"),
        runs_page("Thigh harness", "Plug the harness into the service block and turn its collar.", ["thigh_harness"], "V06", ["harness_ring"]),
    ]
    # The rear clamp's recessed bolts need HIGH. Take its hardware on
    # the hoses' ride. The two side clamps face the walkway back at LOW.
    hoses_page = ridden_up("Inner hoses and rear clamp", "Tighten the pipe nuts, fit the inner hoses, bolt on the rear clamp and tighten the hose nuts.",
                           "l", "inner_hoses", ["rear_pipe_clamp", *fasteners("rear_pipe_clamp")], "V04", "knee_manifold",
                           ["crossover_feed"], runs=([], ["inner_nuts"], ["pipe_nuts"]))
    hoses_page["diagram_views"][0]["sources"] = [uids["inner_hoses"]]
    side_clamps = ["upper_pipe_clamp", "lower_pipe_clamp"]
    clamp_page = runs_page("Thigh pipe clamps", "Bolt the upper and lower clamps over the pipes and harness.",
                           side_clamps + [s for sid in side_clamps for s in fasteners(sid)], "V08")
    clamp_page["context_sources"] = []
    clamp_page["diagram_views"] = []
    # Show each washer and bolt backed out along the model's fastening axis.
    for sid in PIPE_CLAMPS:
        is_rear = sid == "rear_pipe_clamp"
        target = hoses_page if is_rear else clamp_page
        around = [uids[s] for s in (["hydraulic_pipes"] if sid == "lower_pipe_clamp" else ["propellant_pipes", "thigh_harness"])]
        target["context_sources"] = target["context_sources"] + around
        offsets = {}
        for s in fasteners(sid):
            back = .065 if "/bolt_" in s else .025
            offsets[uids[s]] = [0, 0, back] if is_rear else [back, 0, 0]
        target["diagram_views"].append(dict(title=KINDS[PLATES[sid]["part"]][0],
            sources=[uids[s] for s in [sid, *fasteners(sid)]], context=around, offsets=offsets,
            direction=[.65, .3, 1] if is_rear else [1, .3, .65], up=[0, 1, 0], context_padding=.08))
    # The leg front up again. From the walkways the knee cylinders stand before these; from the floor they are in the open.
    ends = page("Hose ends and sensor leads", "Push both hoses onto each knee cylinder and plug in both sensor leads, from the floor under the knee.", [],
                [dict(op="operate", machine="line_couplings", command=g) for g in ("hose_ends", "sensor_leads")], ["LG-100__001"], step_id="V07")
    ends["diagram_views"][0]["sources"] = [uids[s] for s in ("outer_hoses", "inner_hoses", "thigh_harness")]
    front_stays = by_hand("Front calf stays", "Bolt both stays on from the floor under the leg, then turn the leg front up.", ["outer_front_stay", "inner_front_stay"], "A21", ["LG-100__001"])
    # The leg is still rear up from the cradle; turned back too soon, it is asked for again,
    # and down again once the stays are on.
    stays_on = dict(all=[dict(owner=OWNER, slot=s) for s in front_stays["slots"]])
    front_stays["objectives"] = ([dict(op="operate", machine="leg_rail", command=c, completed_by=stays_on) for c in rear_up] + front_stays["objectives"]
                                 + [dict(op="operate", machine="leg_rail", command=c, requires_state=stays_on, completed_by=dict(any=[seated, shells])) for c in ("roll:0", "lift:down")])
    # The loop hides its clips' bolts, so it goes in after them.
    service_loop = by_hand("Service loop", "Bolt on both clips, then plug the loop into the block and press it into the clips.", ["upper_clip", "lower_clip"], "H05", [*beam, "service_block"], facing_up="r", last=["service_loop"])
    pages = [
        by_hand("Neck collar", "Bolt both collar halves round the beam's neck.", ["collar_1", "collar_2"], "H01", beam),
        by_hand("Outer hip lug", "Bolt the outer hip lug to the upper-leg beam.", ["outer_lug"], "H02", beam),
        by_hand("Inner hip lug", "Bolt the inner hip lug to the upper-leg beam.", ["inner_lug"], "H03", beam),
        # Before the thigh stays, inner plate and guards, which close the knee cylinders' space.
        by_hand("Upper knee brackets", "Bolt both brackets under the upper-leg beam, from the floor.", ["outer_upper_bracket", "inner_upper_bracket"], "K03", beam),
        by_hand("Service block", "Bolt the block to the arm on the beam's front.", ["service_block"], "H04", beam, facing_up="lr"),
        service_loop,
        ridden_up("Inner rear hip lug", "Bolt the inner rear hip lug to the back of the upper-leg beam.",
                  "l", "rear_lug", fasteners("rear_lug"), "H08", "LG-120__001", ["engine_cradle"]),
        *delivery("engine_cradle", "Crane LG-440 from the top of the shelves down onto the shin.", "C01", ["LG-100__001"],
                  rig=[(c, {}) for c in rear_up])[:1],
        *sides,
        *runs,
        hoses_page,
        clamp_page,
        ridden_up("Knee feed hoses", "Fit the feed hoses across the knee and tighten both nuts at each end.",
                  "r", "crossover_feed", [], "V10", "feed_manifold", ["crossover_harness"], runs=([], ["feed_nuts"], [])),
        ridden_up("Knee crossover harness", "Click each harness socket, then turn both collars.",
                  "l", "crossover_harness", [], "V12", "crossover_feed", ["cable_guard"], runs=([], ["crossover_collars"], [])),
        ridden_up("Cable guard", "Bolt the cable guard over the pipes and harness.",
                  "r", "cable_guard", fasteners("cable_guard"), "V09", "thigh_harness", ["upper_engine"]),
        front_stays,
        ends,
        page("Thigh stays", "Bolt a stay to each side of the upper-leg beam.", stays + bolts, [dict(op="fit", slots=stays), dict(op="fit", slots=bolts)], beam, step_id="A03"),
        *delivery("inner_cheek", "Crane LG-215-L from its stand onto the inner stay.", "A07", ["inner_stay"]),
        # Each knee page stands alone, so later pages can go between them.
        by_hand("Knee bearing covers", "Bolt a cover over each end of the knee axle.", ["outer_cover", "inner_cover"], "A09", ["LG-110__001"]),
        by_hand("Knee guards", "Bolt a guard round each bearing cover.", ["outer_guard", "inner_guard"], "A11", ["LG-110__001", "outer_cover", "inner_cover"]),
        by_hand("Calf stays", "Bolt a stay to each side of the shin.", ["outer_calf_stay", "inner_calf_stay"], "A13", ["LG-100__001"]),
        *delivery("inner_shell", "Crane LG-415-L from the top of the shelves onto the inner calf stay.", "A17", ["inner_calf_stay"]),
        by_hand("Inner calf hatch", "Hang the hatch on the inner shell and pin its hinge.", ["inner_hatch", "inner_hatch_pin"], "A20", ["inner_shell"]),
        # The hip and foot clamps hold the leg while the leg clamps are out of the shell's way.
        *delivery("outer_shell", "Hold the leg by its hip and foot clamps, then crane LG-410-L onto the outer calf stay.", "A15", ["outer_calf_stay"],
                  rig=[("headstock:grip", {}), ("clamps:release", {}), ("gallery_l:low", dict(hide_when_met=True))]),
        by_hand("Outer calf hatch", "Hang the hatch on the outer shell and pin its hinge.", ["outer_hatch", "outer_hatch_pin"], "A19", ["outer_shell"]),
        by_hand("Kneecap bracket", "Bolt the bracket to the front of the shin.", ["kneecap_bracket"], "A24", ["LG-100__001"], facing_up="lr"),
        *delivery("shroud", "Turn the leg rear up and crane LG-420 onto both hanger rails.", "A26", ["outer_shell", "inner_shell"],
                  rig=[(c, {}) for c in rear_up])[:1],
        closure("Inner shroud screws", "Fasten the inner side of the shroud to the hanger rail.", "l", "shroud", "A27a"),
        closure("Outer shroud screws", "Fasten the outer side of the shroud to the hanger rail.", "r", "shroud", "A27b"),
        closure("Bridge panel", "Fit the panel between the nozzle openings and fasten its inner end.", "l", "bridge", "A28a"),
        closure("Outer bridge screws", "Fasten the outer end of the bridge panel.", "r", "bridge", "A28b"),
        closure("Outer grab rail", "Bolt a grab rail to the outer calf shell.", "r", "outer_grab", "A29a"),
        closure("Inner grab rail", "Bolt the inner grab rail on, turn the leg front up and return the leg to its clamps.", "l", "inner_grab", "A29b", last=True),
    ]
    docked_pages = [
        by_hand("Outer front thigh bracket", "Bolt the outer bracket to the front of the upper-leg beam.", ["outer_front_bracket"], "H06", ["LG-120__001", "outer_lug"], from_deck="lower"),
        by_hand("Inner front thigh bracket", "Bolt the inner bracket to the front of the upper-leg beam.", ["inner_front_bracket"], "H07", ["LG-120__001", "inner_lug"], from_deck="lower"),
        page("Rear thigh stays", "Bolt a stay to each side of the beam's back.", rear + rear_bolts, [dict(op="fit", slots=rear), dict(op="fit", slots=rear_bolts)], beam, step_id="A01"),
        *delivery("outer_cheek", "Crane LG-210-L from its stand onto the outer stay.", "A05", ["outer_stay"]),
        *delivery("rear_inner_plate", "Crane LG-225-L from its stand onto the inner rear stay.", "A32", ["rear_inner_stay"]),
        *delivery("rear_outer_plate", "Crane LG-220-L from its stand onto the outer rear stay.", "A30", ["rear_outer_stay"]),
        *delivery("front_plate", "Crane LG-200 from its stand onto both front brackets.", "D04", ["outer_front_bracket", "inner_front_bracket"]),
    ]
    # The shin's wiring (author_leg_wiring.py) goes on before the armour.
    milestones = json.loads((ASSETS / "leg-wiring.json").read_text())["assembly_patches"][OWNER]["set"]["milestones"]
    milestones = json.loads(json.dumps(milestones))
    # The leg docks without the plates that go on at the gantry.
    # Keep each bolt stack beside its seat. The cradle and manifold are
    # metres apart, and covers on opposite faces hide each other's screws.
    for page_data in pages + docked_pages:
        title = page_data["title"]
        views = page_data["diagram_views"]
        if title in ("Calf stays", "Knee bearing covers", "Thigh stays", "Knee guards"):
            split_view(page_data, lambda s: s.startswith("outer_"), ("Outer", "Inner"),
                       ([-2, 1, 1], [2, 1, 1]))
            if title in ("Thigh stays", "Calf stays"):
                for sign, figure in zip((-1, 1), page_data["diagram_views"]):
                    figure["direction"] = [sign * 5, 1, -2] if title == "Calf stays" else [sign * 3, 1, 2]
                    if title == "Thigh stays":
                        for sid in page_data["slots"]:
                            if "/" in sid and uids[sid] in figure["sources"]:
                                figure["offsets"][uids[sid]] = [sign * (.22 if "/washer" in sid else .34), 0, 0]
        elif title == "Neck collar":
            split_view(page_data, lambda s: s.startswith("collar_1"), ("Inner", "Outer"),
                       ([2, 1, 1], [-2, 1, 1]))
        elif title == "Front calf stays":
            split_view(page_data, lambda s: s.startswith("outer_"), ("Outer", "Inner"),
                       ([-1, 1, -6], [1, 1, -6]))
        elif title.startswith("Cradle and knee"):
            split_view(page_data, lambda s: s.startswith("knee_manifold"),
                       ("Knee manifold", "Cradle" if "inner" in title else "Cradle and bracket"),
                       ([1, 1, 2], [-1, 1, 2]))
            views = page_data["diagram_views"]
            views[0]["context"] = [] if "inner" in title else [uids["knee_manifold"]]
        elif title == "Feed manifold and outer hoses":
            split_view(page_data, lambda s: s.startswith("feed_manifold"),
                       ("Feed manifold", "Outer hoses"), ([-1, 2, 1], [-1, 1, 1]))
        elif title in ("Inner calf hatch", "Outer calf hatch"):
            side = -1 if title.startswith("Outer") else 1
            split_view(page_data, lambda s: "/" not in s, ("Hatch and pin", "Pin bolt"),
                       ([2 * side, 1, 1], [side, 2, 1]))
            page_data["diagram_views"][1]["context"] = [uids[page_data["slots"][1]]]
        elif title == "Kneecap bracket":
            views[0]["direction"] = [0, -1, -8]
        elif title in ("Service block", "Service loop"):
            views[0]["direction"] = [1, 1, -6]
        elif title.endswith("front thigh bracket"):
            # From the front, where the screws go in: from behind the beam hides their washers.
            views[0]["direction"] = [-1 if title.startswith("Outer") else 1, 1, -1]
        elif title == "Upper knee brackets":
            views[0]["direction"] = [1, 1, 6]
        elif title in ("Outer hip lug", "Outer grab rail") or title.startswith(("Deliver the Outer ", "Fasten the Outer ")):
            views[0]["direction"] = [-1, 1, 2] if "rear" in title else [-2, 1, 1]

    docked = [s for s in slots if slots[s].get("access_policy") == "mounted"]
    # In the order the manual fits them: finish_first names the first one missing.
    # Slots on none of these pages go on at the earlier knee page.
    fitted = [s for p in pages for s in p["slots"]]
    milestones["structural_ready"] += [s for s in slots if s not in docked and s not in fitted] + fitted
    milestones["gantry_armour"] = docked
    stops = [sid for sid, plate in PLATES.items() if plate.get("page") == KNEE_PAGE]
    small = [s for sid in stops for s in fasteners(sid)]
    milestones[KNEE_PAGE["milestone"]] += stops + small
    index, knee_page = next((i, p) for i, p in enumerate(runtime_pages()) if p["title"] == KNEE_PAGE["title"])
    knee_page = json.loads(json.dumps(knee_page))
    knee_page["goal"] = KNEE_PAGE["goal"]
    knee_page["slots"] += stops + small
    knee_page["diagram_views"][0]["sources"] += [uids[s] for s in stops + small]
    split_view(knee_page, lambda s: not s.startswith("outer_stop"), ("Cap and inner stop", "Outer stop"),
               ([2, 1, -1], [-2, 1, -1]))
    at = next(i for i, o in enumerate(knee_page["objectives"]) if o.get("machine") == KNEE_PAGE["before"])
    knee_page["objectives"][at:at] = [dict(op="fit", slots=stops), dict(op="fit", slots=small)]
    for sid in [*STANDS, "cable_guard"]:
        milestones[sid + "_secured"] = [sid] + fasteners(sid)
    return dict(
        version=1, about="Generated by tools/author_leg_armour.py",
        parts=parts,
        assembly_patches={OWNER: dict(set=dict(milestones=milestones, render_groups=True), add_slots=slots, manual_replace={str(index): knee_page}, manual_append=pages + docked_pages)},
        items=items, sources=sources, drawn_with=drawn_with,
        supports=supports,
        crane_rigging=dict(parts=[key_of(PLATES[sid]["part"]) for sid in STANDS], item_ids=[uids[sid] for sid in STANDS]),
        crane_parts=crane_parts, cranes=cranes,
        hall_modules=[[t, f] for t, f in HALL], kit_rotations=KIT_ROTATIONS, end_bays=END_BAYS, hall_bays=HALL_BAYS,
        docked_pages=len(docked_pages),
        couplings=COUPLINGS,
        waits_on={sid: plate["waits_on"] for sid, plate in PLATES.items()},
    )


def runtime_pages():
    """The left leg's manual pages before this overlay."""
    import review_rules
    problems = []
    source = review_rules.Source(None)
    config = source.json("assets/pitch-workshop.json")
    data = source.json("assets/assembly-definitions.json")
    for rel in (review_rules.res(config["definitions"]), "assets/leg-prototype-definitions.json", "assets/robot-definitions.json", "assets/foot-build-definitions.json", "assets/leg-wiring.json"):
        review_rules.apply_definitions(data, source.json(rel), problems)
    assert not problems, problems
    return data["assemblies"][OWNER]["manual"]


def chapters(count, docked, text):
    """manual-chapters.json (hand-formatted) with this overlay's pages: the last
    `docked` of them in the docking chapter, the rest at the end of the build."""
    lines = text.split("\n")
    base = len(runtime_pages())
    pages = [[OWNER, base + n] for n in range(count)]

    def rewrite(chapter, change):
        index = next(i for i, line in enumerate(lines) if line.startswith(f'    {{"id": "{chapter}"'))
        head, _, rest = lines[index + 1].partition('"steps": ')
        steps = [s for s in json.loads(rest.rstrip(",")[:-1]) if not (s[0] == OWNER and s[1] >= base)]
        lines[index + 1] = head + '"steps": ' + json.dumps(change(steps)) + "}" + ("," if rest.endswith(",") else "")

    rewrite(CHAPTER, lambda steps: steps + pages[:count - docked])

    def dock(steps):
        last = max(i for i, step in enumerate(steps) if step[0] == "pelvis") + 1
        return steps[:last] + pages[count - docked:] + steps[last:]
    rewrite(DOCK_CHAPTER, dock)
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    data = document()
    import author_leg_prototype as leg
    leg.catalogue_images(args.check, data["parts"], data["items"], data["sources"], {})
    encoded = json.dumps(data, indent=1, ensure_ascii=False) + "\n"
    # The knee cylinders' and the engines' pages go back in among these.
    import author_engine_fit as engines
    import author_knee_cylinders as knee
    appended = data["assembly_patches"][OWNER]["manual_append"]
    if not args.check:
        PATH.write_text(encoded)
    manual = engines.two_chapters(knee.with_steps(chapters(len(appended), data["docked_pages"], engines.one_chapter(CHAPTERS.read_text())), appended))
    if args.check:
        assert PATH.read_text() == encoded, "Regenerate leg-armour.json with author_leg_armour.py"
        assert CHAPTERS.read_text() == manual, "Regenerate manual-chapters.json with author_leg_armour.py"
    else:
        CHAPTERS.write_text(manual)
    print(f"LEG_ARMOUR PASS: {len(data['items'])} items, {len(data['assembly_patches'][OWNER]['add_slots'])} slots; byte equality={args.check}")


if __name__ == "__main__":
    main()
