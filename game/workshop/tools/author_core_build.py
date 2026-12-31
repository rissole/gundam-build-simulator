#!/usr/bin/env python3
"""The power core's buildable pieces: shell through the front contact, coils, leads, cap, pressure door and heart.

Reads assets/power-core/core-parts.json and writes
assets/power-core/core-build.json (only the kinds, items, sources, definitions,
manual pages, supports and builds of PLAYABLE; scripts/workshop_content.gd
`_apply_core` loads it) and the `core_shell` and `core_coils` chapters of manual-chapters.json.
--check asserts both files are as written. Design: design/torso/core/shell.md and coil.md.
"""
import author_core
import core_heart
import core_door
import argparse
import json
import math
import struct
from pathlib import Path

from core_storage import CORE_STOCK
from glb_io import read

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
PARTS = ASSETS / "power-core" / "core-parts.json"
OUT = ASSETS / "power-core" / "core-build.json"
CHAPTERS = ASSETS / "manual-chapters.json"

PLAYABLE = ("power_core", "core_nose", "core_panel", "core_quarter", "core_hinge_quarter", "core_contact", "core_nose_cover", "core_coil", "core_lead", "core_cap")
PLAYABLE += core_door.TYPES + ("core_heart", "core_lid", "core_pad")
# The core itself, built on the heavy module rig (scripts/core_saddles.gd): the pages
# that can be played so far. Its first rail lies on the hall's shelf like any part.
SHELL, SHELL_ROOT, SHELL_PAGES = "power_core", "PC-201__001", 12
SADDLES = "core_saddles"
LAYOUT = ASSETS / "workshop-layout.json"
PART_IDS = {"core_coil": "PC-130", "core_lead": "PC-131"}
# Wound by the winder, so a layer is one part.
# The outer one is never in the hand: the winder's first turn takes it. Its slot
# says so (`wound`): no hand prompt asks for it, no geometry review places it.
WINDING = ("pc-307", "pc-309")
OUTER = "pc-309"
# A quarter-turn lock's rod and knob move, so they are drawn apart from the rest.
LOCK_KINDS = ("pc-319", "pc-320")
# What a winding is on the shelf and in the hand; the slots draw the wound layers.
REEL_SOURCE = "PC-307__reel"
# The inner layer's wound mesh is core-parts.json's PC-307__001, but here that is
# the id of a stock item, which draws its reel. So the slot and its page name the
# mesh by its own source id (scripts/core_parts.gd `ALIASES` maps it back).
WOUND_SOURCES = {"PC-307__%03d" % n: "PC-307__wound" + (str(n) if n > 1 else "") for n in range(1, 5)}
# The full reel of copper strip, flanges along Z like the wound layer.
REEL = [
    {"material": "K.Frame", "radius": .24, "z0": .045, "z1": .05},
    {"material": "K.Frame", "radius": .24, "z0": -.05, "z1": -.045},
    {"material": "K.Copper", "radius": .232, "z0": -.045, "z1": .045},
    {"material": "K.Steel", "radius": .06, "z0": -.0505, "z1": .0505},
]

# The leads' and cap's pieces are modelled at their angle on the coil: the pins
# point at the axis, 45 degrees off the piece's own X and Y.
PIN_ROLL = 45
PIN_KINDS = ("pc-315", "pc-322")
# The keel rails lie turned like that too, their heads flat on the rig's pads.
RAIL_KINDS = ("pc-201", "pc-202")
# Bent about the core's axis: one upright box would fill the trough the washers and
# cramps are fitted from, and stand in the rig's pads.
ARC_KINDS = ("pc-203", "pc-204", "pc-205")
# Build -> label. The finished ones' homes are their places on the waiting rack and
# the loose parts' shelves are the hall's: core_storage.py says where, nothing here does.
LABELS = {SHELL: "Core shell", **{"core_coil_%d" % n: "Coil %d" % n for n in range(1, 5)},
          **{"core_lead_%d" % n: "Lead %d" % n for n in range(1, 5)}, "core_cap": "Earth cap"}
# Each rig seat names the actual copy. Panel and ring copies share bench recipes.
DOOR_BUILDS = [b for b in json.loads(PARTS.read_text())["builds"] if b["definition"] in core_door.TYPES]
MOUNTS = {"heart": "core_heart", "nose": "core_nose", "panel_far": "core_panel_far", "hinge_quarter": "core_hinge_quarter",
          "quarter_bottom": "core_quarter_bottom", "quarter_near": "core_quarter_near",
          "quarter_top": "core_quarter_top", "contact": "core_contact"}
LABELS.update({"core_nose": "Nose", "core_panel_far": "Far panel", "core_hinge_quarter": "Hinge quarter",
               "core_contact": "Front contact", **{b: "Ring quarter" for b in MOUNTS.values() if b.startswith("core_quarter")}})
PLUGS = ["lead_%d" % n for n in range(1, 5)] + ["cap"]
COIL_SEATS = ["coil_%d" % n for n in range(1, 5)]
MOUNTS.update({sid: "core_" + sid for sid in COIL_SEATS + PLUGS + ["nose_cover"]})
MOUNTS.update({b["slot"]: b["id"] for b in DOOR_BUILDS})
LABELS["core_nose_cover"] = "Nose cover"
# On a stand (the shell only ever lies on its saddles): a coil stands on its axis, rear end up; a lead or the cap is held
# upside down, its pins' inner ends up and its long side along the bench.
HOLD = {"core_nose_cover": [0, 0, 0], "core_nose": [0, 0, 0], "core_panel": [0, 90, -90], "core_contact": [0, 0, 0],
        "core_quarter": [0, 0, 0], "core_hinge_quarter": [0, 0, 0], "core_coil": [0, 0, 0], "core_lead": [0, 90, -45], "core_cap": [0, 90, -45]}

HOLD.update({kind: [0, 0, 0] for kind in core_door.TYPES})
LABELS["core_heart"] = "Heart"
HOLD["core_heart"] = [0, 90, 0]
for seat, label in (("panel_near", "Near panel"), ("lid", "Lid"), ("pad_far", "Far lifting pad"), ("pad_near", "Near lifting pad")):
    MOUNTS[seat] = "core_" + seat
    LABELS[MOUNTS[seat]] = label
HOLD.update(core_lid=[0, 90, 180], core_pad=[0, 0, 0])
HOLD["core_door"] = [90, 0, 0]
# Where to aim at a ring, in the piece's own frame: its middle is the coil's hollow,
# so the point is on the ring itself, on the side that faces the player once the
# player has the coil that way up: rear end up for page 1, front up after it.
AIM = {"PC-302__001": [0, -.204, .003], "PC-304__001": [0, -.196, .0015], "PC-305__001": [0, .201, 0],
       "PC-303__001": [0, .204, -.003], "PC-304__002": [0, .196, -.0015], "PC-307__001": [0, .246, -.05],
       "PC-308__001": [0, .255, 0], "PC-309__001": [0, .3, .047]}

FRONT = [.6, .5, -1]
REAR = [.6, .5, 1]
PINS = [.35, -1.06, .7]
PINS_UP = [-.71, -.71, 0]
ABOVE = [.7, .8, 1]
# (definition, page title) -> (goal, view direction, view up).
PAGES = {
    (SHELL, "Keel rails"): ("Set the narrow keel rail, then the wide keel rail, on the heavy module rig.", ABOVE, [0, 1, 0]),
    (SHELL, "Bottom skin"): ("Lay the bottom skin over both keel rails and bolt it down.", ABOVE, [0, 1, 0]),
    (SHELL, "End rims"): ("Stand a bottom rim at each end of the bottom skin and fasten both rims with the rim cramps.", ABOVE, [0, 1, 0]),
    ("core_coil", "Core tube"): ("Slide the rear cheek onto the core tube, then spring a cheek ring into the tube's groove.", REAR, [0, 1, 0]),
    ("core_coil", "Start bar"): ("Turn the front end up, then fit the start bar, core sleeve, front cheek and second cheek ring.", FRONT, [0, 1, 0]),
    ("core_coil", "Inner layer"): ("Clip the inner winding onto the start bar, then hold the winding crank until twelve turns are on.", FRONT, [0, 1, 0]),
    ("core_coil", "Layer sleeve"): ("Spring the layer sleeve open and close it round the inner winding.", FRONT, [0, 1, 0]),
    ("core_coil", "Outer layer"): ("Hold the winding crank until twelve turns of the outer layer are on.", FRONT, [0, 1, 0]),
    ("core_coil", "Terminals"): ("Push the short and long terminals into the trough, then screw both terminals down.", REAR, [0, 1, 0]),
    ("core_coil", "Cover and shoe"): ("Snap on the terminal cover, then press the notch shoe into the notch.", REAR, [0, 1, 0]),
    ("core_coil", "Straps"): ("Hook the three coil straps over the rim and click each strap down.", FRONT, [0, 1, 0]),
    ("core_lead", "Lead bar"): ("Drop the lead bar and lead base into the lead jacket, then screw in both lead pins.", PINS, PINS_UP),
    ("core_lead", "Quarter-turn locks"): ("Push a wedge rod up through each lead pin, spin a lock knob onto each rod, then drag each knob a quarter turn to lock.", PINS, PINS_UP),
    ("core_cap", "Earth cap"): ("Lay the earth tongue in the cap body, pin the tongue down, fit the wedge rod and lock knob, then drag the knob a quarter turn to lock.", PINS, PINS_UP),
}
SHELL_GOALS = {
    "Coils in": "Lower each coil into a cradle with the terminals facing the open side.",
    "Plug in the leads": "Fit the four leads and turn their knobs a quarter turn. Plug in and lock the earth cap.",
    "Nose cover": "Press the gasket and both rubber buttons into the nose cover.",
    "Close the nose": "Slide the nose cover into the notch above the plug.",
    "Keyed plug": "Slide the nose plug into the disc, fit the key inside and tighten the ring nut.",
    "Plug contact": "Push a bush into each end. Fit the stud from outside, then the fork and thin nut.",
    "Nose": "Lower the nose inside the front rim and screw the nose down from inside.",
    "Coil saddles": "Bolt down the four coil saddles and screw a dog into each saddle.",
    "Cradle walls": "Slide the cradle walls over the saddle tabs and tap the wedges down.",
    "Coil rubbers": "Press the rubber buttons into the cradle walls.",
    "Upstands": "Screw the far and near upstands to the bottom skin.",
    "Red mark": "Tap the red mark into the outer slot.",
    "Panel skin and rims": "Set the side rims in the skin and fasten the rim cramps.",
    "Hoop ribs": "Seat the hoop ribs and lock each rib with two quarter-turn studs.",
    "Catch keepers": "Screw the catch keepers into the pockets.",
    "Near panel": "Slide the near panel in and tighten the three bolts.",
    "Lid skin and rims": "Fasten the rims and turn the four rib studs a quarter turn.",
    "First catch": "Screw down the catch body, fit the spring and pin the hook. Flick the hook.",
    "Seven catch bodies": "Screw the seven catch bodies into the pockets.",
    "Seven hooks": "Fit the springs, hooks and pins.",
    "Lid": "Lay the lid on the shell. Swing the clamps over and press Down, then raise and park the clamps.",
    "Lifting pads": "Fit the face to the lifting pad and tighten both screws.",
    "Pads on": "Set the lifting pads across the seams and bolt down both pads.",
    "Far panel": "Lift the panel over the shell and bolt the panel to the far upstands.",
    "Latch sleeves": "Press both latch sleeves outwards from the well.",
    "Dock bolt": "Insert the dock bolt from behind and snap the keeper onto the front.",
    "Hinge bushes": "Press the hinge bushes into the two pockets.",
    "Rear ring": "Fit the hinge quarter, then the bottom, near and top quarters. Pin and bolt the ring.",
    "Foot and plate": "Bolt the contact plate to the contact foot.",
    "Holders and bars": "Fit the holders from behind and secure the copper bars with four nuts.",
    "Sprung contacts": "Load each holder with a spring and pin, then snap on the ring.",
    "Lead terminal": "Screw the lead terminal to the end of the bar.",
    "Front contact": "Lower the contact blade into the plug fork and bolt down the foot.",
}
for name, goal in SHELL_GOALS.items():
    view = FRONT if name in ("Dock bolt", "Holders and bars", "Lead terminal") else REAR if name in (
        "Keyed plug", "Plug contact", "Rear ring", "Sprung contacts") else ABOVE
    if name in ("Panel skin and rims", "Hoop ribs", "Catch keepers"):
        view = [-1, .4, .4]
    PAGES[name] = (goal, view, [0, 1, 0])

# (definition, page title) -> the winder's work on the page: what to do and what
# proves it done. A layer the winder takes from stock is done when wound, not
# when its part goes on.
WINDER = {
    ("core_coil", "Inner layer"): ("wind_inner", {"winding": "inner"}),
    ("core_coil", "Outer layer"): ("wind_outer", {"winding": "outer"}),
    ("core_lead", "Quarter-turn locks"): ("lock_lead", {"locks": "shut"}),
    ("core_cap", "Earth cap"): ("lock_cap", {"locks": "shut"}),
}
COILS = ["core_coil_%d" % n for n in (2, 3, 4)]
LEADS = ["core_lead_%d" % n for n in (2, 3, 4)]


def settled(value):
    """Floats to a nanometre: the last digits of sin and cos differ between Mac and Linux."""
    if isinstance(value, float):
        return round(value, 9) + 0.0
    if isinstance(value, dict):
        return {key: settled(v) for key, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [settled(v) for v in value]
    return value


def dump(value):
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"))


def vertices(path, node_name):
    """A piece's vertices, in its own frame."""
    gltf, binary = read(path)
    node = next(n for n in gltf["nodes"] if n.get("extras", {}).get("instance_id") == node_name)
    for primitive in gltf["meshes"][node["mesh"]]["primitives"]:
        accessor = gltf["accessors"][primitive["attributes"]["POSITION"]]
        view = gltf["bufferViews"][accessor["bufferView"]]
        start = view.get("byteOffset", 0) + accessor.get("byteOffset", 0)
        for i in range(accessor["count"]):
            yield struct.unpack_from("<3f", binary, start + i * view.get("byteStride", 12))


def square_box(path, node_name):
    """One collision box turned PIN_ROLL about Z, square to the piece's faces, so
    a lead or the cap rests flat rather than on the corner of an upright box."""
    c, s = math.cos(math.radians(PIN_ROLL)), math.sin(math.radians(PIN_ROLL))
    turned = [(c * x + s * y, c * y - s * x, z) for x, y, z in vertices(path, node_name)]
    low, high = [min(v) for v in zip(*turned)], [max(v) for v in zip(*turned)]
    x, y, z = [(a + b) / 2 for a, b in zip(low, high)]
    clean = lambda values: [round(v, 5) + 0.0 for v in values]  # noqa: E731
    return {"type": "box", "position": clean([c * x - s * y, s * x + c * y, z]),
            "size": clean([b - a for a, b in zip(low, high)]), "rotation_degrees": [0, 0, PIN_ROLL]}


def arc_boxes(path, node_name, position, count=5):
    """A bent plate's collision boxes, side by side round the core's axis, each flat on
    the inside of the bend at its middle."""
    seen = [(math.hypot(x + position[0], y + position[1]), math.atan2(x + position[0], -y - position[1]), z)
            for x, y, z in vertices(path, node_name)]
    inner, outer = min(r for r, _, _ in seen), max(r for r, _, _ in seen)
    first, last = min(a for _, a, _ in seen), max(a for _, a, _ in seen)
    low, high = min(z for _, _, z in seen), max(z for _, _, z in seen)
    clean = lambda values: [round(v, 5) + 0.0 for v in values]  # noqa: E731
    step, middle, boxes = (last - first) / count, (inner + outer) / 2, []
    for i in range(count):
        at = first + step * (i + .5)
        boxes.append({"type": "box", "position": clean([middle * math.sin(at) - position[0], -middle * math.cos(at) - position[1], (low + high) / 2]),
                      "size": clean([2 * outer * math.tan(step / 2), outer - inner, high - low]), "rotation_degrees": [0, 0, round(math.degrees(at), 2) + 0.0]})
    return boxes


def quarter_boxes():
    """The ring floor ends at 1.06. Only the outer wall projects back to
    1.14. Leave the bolt seats on the floor open from the rear."""
    boxes = []
    for inner, outer, z, depth in ((.19, .40, -.04, .03), (.40, .47, 0, .11)):
        for angle in range(-36, 37, 18):
            a = math.radians(angle)
            r = (inner + outer) / 2
            boxes.append({"type": "box", "rotation_degrees": [0, 0, angle],
                          "position": [round(r * math.cos(a) - .29604, 5), round(r * math.sin(a), 5), z],
                          "size": [round(outer - inner, 5), round(2 * outer * math.tan(math.radians(9)), 5), depth]})
    return boxes


def saddle_boxes():
    """PC-216 has a bridge, two feet and a central web. An enclosing block
    buries both screw heads and closes the space between the tabs."""
    boxes = []
    def span(first, last, inner, outer, depth, z=0):
        angle = math.radians((first + last) / 2)
        radius = (inner + outer) / 2
        boxes.append({"type": "box", "rotation_degrees": [0, 0, (first + last) / 2],
                      "position": [round(radius * math.sin(angle), 5), round(.32793 - radius * math.cos(angle), 5), z],
                      "size": [round(2 * outer * math.tan(math.radians(last - first) / 2), 5),
                               round(outer - inner, 5), depth]})
    for i in range(5):
        span(-31 + 12.4*i, -31 + 12.4*(i+1), .302, .322, .124)
    span(-1.6, 1.6, .322, .390, .124)
    for side in [-1, 1]:
        centre = 34.5 * side
        span(centre - 5.5, centre + 5.5, .375, .390, .044)
        span(30*side - 1, 30*side + 1, .322, .375, .044)
        for z in [-.080, .080]:
            span(27*side - 3.6, 27*side + 3.6, .306, .318, .036, z)
    return boxes


def manual(owner, definition, builds):
    pages, fitted = [], [definition["root_slot"]]
    slots = definition["slots"]
    for page in definition["pages"]:
        title = page["title"]
        hand = core_door.WORK.get(title) if owner in core_door.TYPES or title == "Hang the door" else None
        if owner == "core_heart" or owner == SHELL and title in core_heart.WORK:
            hand = core_heart.WORK[title]
        if title == "First catch":
            hand = (SHELL_GOALS[title], "PC-234__001", "flick")
        if hand:
            goal = hand[0]
            direction = FRONT if title in ("Rim screws", "First window", "Snatch springs", "Glass and gaskets", "Window frames", "Two rubbers", "Front cover") else REAR
            if owner == "core_heart" and title not in ("Grab bar", "Rear glass"):
                direction = [1, .5, -.35] if title in ("Arc tube", "Glass tube", "Tie bars", "Hoops") else FRONT
            up = [0, 1, 0]
        else:
            goal, direction, up = PAGES.get((owner, title)) or PAGES[title]
        wanted = [sid for sid in page["slots"] if sid != definition["root_slot"]]
        # One objective for each run of the same part, in the order they go on.
        groups = []
        for sid in wanted:
            if groups and "accepts" in slots[sid] and slots[groups[-1][-1]].get("accepts") == slots[sid]["accepts"]:
                groups[-1].append(sid)
            else:
                groups.append([sid])
        def tree(build):
            return list(builds[build]["seats"].values()) + [i for b in DOOR_BUILDS if b["parent"] == build for i in tree(b["id"])]

        def picture(ids):
            return [uid for sid in ids for uid in (tree(MOUNTS[sid])
                    if "assembly" in slots[sid] else [slots[sid]["pose_source"]])]
        sources, context = picture(wanted), picture(fitted)
        sources = [WOUND_SOURCES.get(uid, uid) for uid in sources]
        context = [WOUND_SOURCES.get(uid, uid) for uid in context]
        if (owner, title) == (SHELL, "Keel rails"):
            # This page sets the first rail down too, so its picture shows both going on.
            sources, context = context + sources, []
        objectives = [{"op": "seat", "slot": group[0]} if "assembly" in slots[group[0]]
                      else {"op": "fit", "slots": group} for group in groups]
        if hand:
            assert hand[1] in slots, hand
            for command in (["throw", "raise"] if title == "Bench test" else [hand[2]]):
                objectives.append({"op": "operate", "machine": "core_controls", "command": command,
                                   "completed_by": {"machine": "core_controls", "owner": "@self", "turned": command+"."+hand[1]}})
        if title == "Lid":
            objectives.extend({"op": "operate", "machine": "core_clamps", "command": action}
                              for action in ("press", "clear"))
            objectives[-2]["completed_by"] = {"machine": "core_clamps", "state": {"pressed": True}}
            objectives[-1]["completed_by"] = {"any": [{"owner": "power_core", "slot": "pad_near"},
                                                       {"machine": "core_clamps", "state": {"clear": True}}]}
        if title == "Glass tube":
            objectives.insert(2, objectives.pop())
        if title == "Plug in the leads":
            # Eight lead knobs fill all eight outlines. The earth cap has
            # its own seat and turn after them.
            objectives.insert(4, {"op": "operate", "machine": "coil_winder", "command": "lock_plugs",
                                  "completed_by": {"machine": "coil_winder", "locks": "leads", "owner": "@self"}})
            objectives.append({"op": "operate", "machine": "coil_winder", "command": "lock_cap",
                               "completed_by": {"machine": "coil_winder", "locks": "shut", "owner": "@self"}})
        if (owner, title) in WINDER:
            command, proof = WINDER[(owner, title)]
            work = {"op": "operate", "machine": "coil_winder", "command": command,
                    "completed_by": dict({"machine": "coil_winder"}, **proof, owner="@self")}
            if command == "wind_outer":
                assert [slots[sid]["accepts"] for sid in wanted] == [OUTER]
                objectives = [dict(work, slots=wanted)]
            else:
                objectives.append(work)
        if (owner, title) == (SHELL, "Keel rails"):
            # Proved for good by the rail that follows: the inserts change again later.
            done = {"owner": SHELL, "slot": wanted[0]}
            objectives[:0] = [{"op": "operate", "machine": "module_supports", "command": "template:core", "completed_by": done},
                              {"op": "operate", "machine": SADDLES, "command": "load", "completed_by": done}]
        pages.append({"title": title, "goal": goal, "slots": wanted, "view": "components",
                      "objectives": objectives,
                      "diagram_views": [{"title": title, "sources": sources, "context": context, "offsets": {},
                                         "direction": direction, "up": up, "context_padding": .08}]})
        fitted += wanted
    return pages


def shell(core):
    """The core's definition cut to its playable pages, the narrow keel rail its first piece."""
    whole = core["assemblies"][SHELL]
    pages = whole["pages"][:SHELL_PAGES]
    pages += [{"title": "Coils in", "slots": COIL_SEATS},
              {"title": "Plug in the leads", "slots": PLUGS},
              {"title": "Close the nose", "slots": ["nose_cover"]}]
    pages.extend([whole["pages"][12], {"title": "Push the heart", "slots": ["heart"]},
                  {"title": "Swing the door", "slots": []}, {"title": "Throw the lever", "slots": []}])
    pages.extend(whole["pages"][16:19])
    pages[-1]["title"] = "Pads on"
    slots = {sid: whole["slots"][sid] for page in pages for sid in page["slots"]}
    # Everything stands on the first rail.
    slots["PC-202__001"] = dict(slots["PC-202__001"], requires=[SHELL_ROOT])
    # Align the crane, the guides and the chest to the drum axis.
    origin = [0, 0, 0]
    for sid, child in MOUNTS.items():
        if sid not in slots:continue
        slot = slots[sid]
        slot["snap_position"] = [round(v - o, 6) for v, o in zip(slot["snap_position"], origin)]
        slot["label"] = LABELS[child]
        slot["target_position"] = list(slot["snap_position"])
        if sid == "door":
            slot["requires"] = ["nose_cover"]
            slot["target_position"] = [round(v-o, 6) for v, o in zip([-.42, .08, 1.12], origin)]
        if sid == "heart":
            slot["target_position"][2] += .845
            slot["requires"].extend(["nose_cover", "cap"])
            slot.update(fitting_only=True, requires_state={"machine": "core_controls", "state": {"started": True}},
                        state_refusal="Turn the starter cartridge")
        if sid == "panel_near":
            slot.update(fitting_only=True, requires_state={"machine": "core_controls", "state": {"locked": True}},
                        state_refusal="Throw the door lever")
        if sid.startswith("pad_"):
            slot.update(fitting_only=True, requires_state={"machine": "core_clamps", "state": {"pressed": True, "clear": True}},
                        state_refusal="Press lid and park clamps")
        if sid == "contact":
            slot["target_position"][1] += .14
    for sid in COIL_SEATS:
        # The centre of a hollow coil is empty. Aim at the near rim.
        slot = slots[sid]
        slot["target_position"][0] += .22
    for sid in PLUGS:
        slots[sid]["plug"] = True
    slots["nose_cover"]["requires"] = PLUGS
    slots["nose"]["requires"] = pages[2]["slots"][-4:]
    made = {key: value for key, value in whole.items() if key != "carry_class"}
    return dict(made, title="Core shell", pages=pages, slots=slots, root_slot=SHELL_ROOT, frame_source="", crane_when_ready=True, mounted_shapes=author_core.mounted_shapes(), milestones={"rims": [sid for page in pages[:3] for sid in page["slots"]], "shell": [sid for page in pages[:SHELL_PAGES] for sid in page["slots"]], "wound": [s for p in pages[:15] for s in p["slots"]], "hung": [s for p in pages[:16] for s in p["slots"]], "ready": list(slots), "built": list(slots)},
                work_locations=["station", "support", "parent"], only_station=SADDLES)


def shelf_home(core):
    """About where the bare rail lies: in its own place in the hall. The game stands it
    exactly as the shelf shows it (`home_shelf`)."""
    hall = json.loads(LAYOUT.read_text())["workshop"]["parts_hall"]
    column = next(c for c in hall["columns"] if "PC-201" in c.get("families", []))
    middle = lambda axis: round((column[axis + "0"] + column[axis + "1"]) / 2, 4)  # noqa: E731
    return {"home": [middle("x"), 1.15, middle("z")], "home_rotation_degrees": hall["rotations"]["PC-201"]}


def document():
    core = json.loads(PARTS.read_text())
    core_door.prepare(core)
    lid = core["assemblies"]["core_lid"]["pages"]
    catches = lid.pop()["slots"]
    # One working example before repeating by kind. Each body has two screws.
    first = [catches[i] for i in (0, 8, 9, 24, 32, 40)]
    lid.extend([{"title": "First catch", "slots": first},
                {"title": "Seven catch bodies", "slots": catches[1:8]+catches[10:24]},
                {"title": "Seven hooks", "slots": catches[25:32]+catches[33:40]+catches[41:]}])
    ties = core["assemblies"]["core_heart"]["pages"][8]["slots"]
    ties[12:] = [ties[12+i] for i in (0, 3, 1, 4, 2, 5)]
    for b in DOOR_BUILDS:
        LABELS[b["id"]] = core["assemblies"][b["definition"]]["title"]
    core["assemblies"][SHELL] = shell(core)
    items = {item["instance_id"]: item for item in core["items"]}
    builds = {build["id"]: build for build in core["builds"] if build["id"] in LABELS}
    assert sorted(builds) == sorted(LABELS)

    played = {owner: core["assemblies"][builds[owner]["definition"]]["slots"] for owner in LABELS}
    used = [uid for owner in LABELS for sid, uid in builds[owner]["seats"].items() if sid in played[owner]]
    assert len(used) == len(set(used)) == 770
    records, sources = [], {}
    for uid in used:
        item = dict(items[uid], location="bin")
        if item["kind"] == "pc-307":
            item["source_id"] = REEL_SOURCE
        records.append(item)
        sources[uid] = core["sources"][uid]
    # The template panel uses the near copy's frame even when building the far copy.
    for name in PLAYABLE:
        for slot in core["assemblies"][name]["slots"].values():
            if "pose_source" in slot:
                uid = slot["pose_source"]
                sources[uid] = core["sources"][uid]
    sources[REEL_SOURCE] = {"family": "PC-307", "reel": REEL, "position": [0, 0, 0], "quaternion": [0, 0, 0, 1]}
    for uid, alias in WOUND_SOURCES.items():
        sources[alias] = core["sources"][uid]

    kinds = {}
    for kind in sorted({item["kind"] for item in records}):
        if kind not in core["shared_kinds"]:  # those are the workshop's own
            kinds[kind] = dict(core["parts"][kind])
    for item in records:
        kind, record = item["kind"], sources[item["source_id"]]
        if PIN_KINDS[0] <= kind <= PIN_KINDS[1] or kind in RAIL_KINDS:
            path = ROOT / core["models"][record["model"]].removeprefix("res://")
            kinds[kind]["collision_shapes"] = [square_box(path, record["node"])]
        elif kind in core_heart.BORES:
            kinds[kind]["collision_shapes"] = core_heart.walls(kind)
        elif kind == "pc-252":
            # Leave both washer seats exposed between the upright and the gussets.
            kinds[kind]["collision_shapes"] = [
                {"type": "box", "position": [0, .00825, .043], "size": [.16, .128, .024]},
                {"type": "box", "position": [0, -.06075, 0], "size": [.162, .02, .11]},
                *[{"type": "box", "position": [x, -.04075, .016], "size": [.01, .03, .03]} for x in (-.07, .07)]]
        elif kind == "pc-241":
            kinds[kind]["collision_shapes"] = quarter_boxes()
        elif kind == "pc-216":
            kinds[kind]["collision_shapes"] = saddle_boxes()
        elif kind in ARC_KINDS:
            path = ROOT / core["models"][record["model"]].removeprefix("res://")
            kinds[kind]["collision_shapes"] = arc_boxes(path, record["node"], record["position"])
    kinds["pc-307"]["collision_shapes"] = [{"type": "box", "position": [0, 0, 0], "size": [.48, .48, .101]}]

    assemblies = {}
    for owner in PLAYABLE:
        definition = core["assemblies"][owner]
        slots = {}
        for sid, slot in definition["slots"].items():
            if "assembly" in slot:
                slot.setdefault("target_position", slot["snap_position"])
                if owner in ("core_door", "core_hinge_block"):
                    slot.update(fitting_only=True, requires_state={"machine": "core_controls", "state": {owner+"_bench": True}},
                                state_refusal="Use a workbench")
                if sid == "door":
                    slot.update(fitting_only=True, requires_state={"machine": "core_controls", "state": {"tested": True}},
                                state_refusal="Test the door lever")
                slots[sid] = slot
                continue
            kind = slot["accepts"]
            made = dict(slot) if kind in core["shared_kinds"] else dict(slot, label=core["parts"][kind]["title"])
            if made["pose_source"] in WOUND_SOURCES:
                made["pose_source"] = WOUND_SOURCES[made["pose_source"]]
            if owner == SHELL and kind in ("h-12030", "pc-h16x30"):
                # The fastener mesh is centred down the shank. Aim at the head.
                made["target_offset"] = [0, .012 if kind == "h-12030" else .009, 0]
            if owner == "core_heart" and kind in core_heart.TARGETS:
                made["target_offset"] = core_heart.TARGETS[kind]
            if owner == SHELL and kind == "h-12040" and sid >= "H-12040__C009":
                made["target_offset"] = [0, .012, 0]
            if sid in AIM:
                made["target_offset"] = AIM[sid]
            if kind == OUTER:
                made["wound"] = True
            if kind in LOCK_KINDS or owner in core_door.TYPES or owner == "core_heart" or kind in ("pc-254", "pc-234", "pc-243", "pc-h16-captive"):
                made["render"] = "separate"
            elif sid != definition["root_slot"]:
                made["merge_group"] = {"core_coil": "coil", SHELL: "shell"}.get(owner, "body")
            slots[sid] = made
            source = made["pose_source"]
            assert source in sources and items.get(source, {}).get("kind") != "pc-307", (owner, sid)
        made = {key: value for key, value in definition.items() if key not in ("pages", "slots")}
        if owner in PART_IDS:
            made["part_id"] = PART_IDS[owner]
        made["slots"] = slots
        made["manual"] = manual(owner, dict(definition, slots=slots), builds)
        if owner in HOLD:
            made["station_hold"] = {"rotation_degrees": HOLD[owner], "position": [0, 0, 0]}
        if owner == "core_heart":
            made["bench_span"] = True
            made["station_hold"].update(position=[.51, 0, 0], turns=False)
            made["handling"] = {"distance": 1.18}
        if owner in ("core_panel", "core_door", "core_lid"):
            made["bench_span"] = True
            if owner != "core_door":made["station_hold"]["turns"] = False
            made["handling"] = {"distance": 1.1}
        made["render_groups"] = True
        if owner == "core_coil":
            made["handling"] = {"distance": .9}
        assemblies[owner] = made

    made_builds = []
    for owner, label in LABELS.items():
        build = builds[owner]
        home = dict(shelf_home(core), base=SHELL_ROOT) if owner == SHELL else CORE_STOCK["homes"][owner]
        made_builds.append({"id": owner, "definition": build["definition"], "label": label, "base": home.get("base") or build["base"],
                            "home": home["home"], "home_rotation_degrees": home["home_rotation_degrees"],
                            **({"home_shelf": True} if owner == SHELL else {})})
    return {"version": 1, "about": "Generated by tools/author_core_build.py from core-parts.json.",
            "parts": kinds, "assemblies": assemblies, "items": records, "sources": sources,
            "supports": {name: {"assemblies": [SHELL], "assembly_ids": [SHELL]} for name in (SADDLES,)},
            "builds": made_builds}


def text(doc):
    """One line a record: readable diffs, small file."""
    out = []
    for key, value in doc.items():
        if key == "assemblies":
            definitions = []
            for name, definition in value.items():
                fields = []
                for field, content in definition.items():
                    if field == "slots":
                        body = "{\n" + ",\n".join(f"  {dump(s)}:{dump(d)}" for s, d in content.items()) + "}"
                    elif field == "manual":
                        body = "[\n" + ",\n".join(f"  {dump(page)}" for page in content) + "]"
                    else:
                        body = dump(content)
                    fields.append(f" {dump(field)}:{body}")
                definitions.append(f"{dump(name)}:{{\n" + ",\n".join(fields) + "}")
            body = "{\n" + ",\n".join(definitions) + "}"
        elif isinstance(value, dict):
            body = "{\n" + ",\n".join(f"{dump(k)}:{dump(v)}" for k, v in value.items()) + "}"
        elif isinstance(value, list):
            body = "[\n" + ",\n".join(map(dump, value)) + "]"
        else:
            body = dump(value)
        out.append(f"{dump(key)}:{body}")
    return "{\n" + ",\n".join(out) + "}\n"


def steps(doc):
    """Coil 1, lead 1 and the cap teach; then each page goes round the other three."""
    count = lambda owner: len(doc["assemblies"][owner]["manual"])  # noqa: E731
    out = [["core_coil_1", i] for i in range(count("core_coil"))]
    out += [["core_lead_1", i] for i in range(count("core_lead"))]
    out += [["core_cap", i] for i in range(count("core_cap"))]
    out += [[owner, i] for i in range(count("core_coil")) for owner in COILS]
    out += [[owner, i] for i in range(count("core_lead")) for owner in LEADS]
    out.extend([[SHELL, SHELL_PAGES], [SHELL, SHELL_PAGES+1], ["core_nose_cover", 0], [SHELL, SHELL_PAGES+2]])
    return out


def chapters(doc):
    lines = CHAPTERS.read_text().split("\n")
    for chapter in ("core_shell", "core_coils", "core_door", "core_heart", "core_close"):
        for at, line in enumerate(lines):
            if line.lstrip().startswith('{"id": "%s"' % chapter):
                del lines[at:at + 2]
                break
    at = next(i for i, line in enumerate(lines) if line.lstrip().startswith('{"id": "core",'))
    lines[at+1] = '     "steps": [["chest", 1], ["chest", 2]]},'
    lines[at] = '    {"id": "core", "title": "Core delivery", "after": ["chest", "core_close"],'
    shell_steps = []
    for i, page in enumerate(doc["assemblies"][SHELL]["manual"][:SHELL_PAGES]):
        for sid in page["slots"]:
            if sid in MOUNTS:
                child = MOUNTS[sid]
                name = doc["assemblies"][SHELL]["slots"][sid]["assembly"]
                shell_steps.extend([child, j] for j in range(len(doc["assemblies"][name]["manual"])))
        shell_steps.append([SHELL, i])
    close = [["core_panel_near", i] for i in range(3)] + [[SHELL, 19]]
    close += [["core_lid", i] for i in range(4)] + [[SHELL, 20], ["core_pad_far", 0], ["core_pad_near", 0], [SHELL, 21]]
    lines[at:at] = [text for chapter, name, after, order in (("core_shell", "Power core shell", "chest_corners", shell_steps), ("core_coils", "Power core coils", "core_shell", steps(doc)), ("core_door", "Power core door", "core_coils", core_door.order()), ("core_heart", "Power core heart", "core_door", core_heart.order()), ("core_close", "Power core lid", "core_heart", close))
                    for text in ('    {"id": "%s", "title": "%s", "after": ["%s"],' % (chapter, name, after), '     "steps": ' + json.dumps(order) + "},")]
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    doc = document()
    files = {OUT: text(settled(doc)), CHAPTERS: chapters(doc)}
    if args.check:
        stale = [path.name for path, raw in files.items() if not path.exists() or path.read_text() != raw]
        assert not stale, "Regenerate with author_core_build.py: " + ", ".join(stale)
    else:
        for path, raw in files.items():
            path.write_text(raw)
    print("CORE_BUILD", len(doc["items"]), "pieces,", len(doc["builds"]), "builds", "OK" if args.check else "written")


if __name__ == "__main__":
    main()
