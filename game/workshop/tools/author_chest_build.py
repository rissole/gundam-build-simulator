#!/usr/bin/env python3
"""The chest's buildable pages: its base, on the raised chest lift, then the cockpit mounts from
the workbench to its floor (chest_mounts.py), then the skeleton on the lowered base (chest_frame.py).

Reads assets/chest/chest-parts.json and writes assets/chest/chest-build.json (the kinds,
items, sources, definition, manual pages, supports and crane loads of those pages;
scripts/workshop_content.gd `_apply_chest` loads it) and the chest's chapters of
manual-chapters.json. author_workshop_blockout.py takes `cranes` for the crane's trips.
--check asserts both files are as written. Design: design/torso/chest/parts/base.md.
"""
import argparse
import json
import math
from pathlib import Path

import chest_bands
import chest_beam
import chest_dock
import chest_cage
import chest_core_frame
import chest_rails
import chest_core_frame
import chest_frame
import chest_mounts
import chest_neck
import chest_rail
import chest_seat
import chest_pedals
import chest_cockpit
import chest_hub
import chest_intake
import chest_hatch
import chest_benches
import chest_armour
import chest_turn
import chest_cup
import chest_socket
import chest_halves
import chest_trial
import chest_left
import chest_on_front
import chest_on_shoulders
import chest_on_waist
import chest_racks
import hoist_hold
from author_core_build import CHAPTERS, text

ROOT = Path(__file__).resolve().parents[1]
PARTS = ROOT / "assets" / "chest" / "chest-parts.json"
OUT = ROOT / "assets" / "chest" / "chest-build.json"
BUILD, ROOT_UID, SUB = "chest_base", "CH-101__001", "base"
# Page of the plan -> its manual pages: (title, pieces, goal, view direction, view up). In
# `order`'s order; the next ones join here. The manual follows one crane trip a page
# (scripts/manual_objectives.gd `machine_scope`), so a page with two loads is two. A list of
# pieces is what goes on after what: each piece of the second lot waits for the nearest of the first.
PAGES = {
    "first": [("First beam", 1, "Crane the first side beam from the chest rack onto the chest lift.", [.7, .8, 1], [0, 1, 0]),
              ("Second beam", 1, "Crane the second side beam from the chest rack onto the chest lift.", [.7, .8, 1], [0, 1, 0])],
    "keys": [("Key blocks", 4, "Set a key block over each of the chest lift's four keys.", [.7, .8, 1], [0, 1, 0])],
    "cross": [("First cross beam", 1, "Crane the first cross beam from the chest rack into the side beams.", [.7, .8, 1], [0, 1, 0]),
              ("Second cross beam", 1, "Crane the second cross beam from the chest rack into the side beams.", [.7, .8, 1], [0, 1, 0]),
              ("Keel", 1, "Slide the keel between the cross beams from the parts trolley.", [.7, .8, 1], [0, 1, 0]),
              ("Flange floors", 2, "Slide both flange floors into the steps round the keel.", [.7, .8, 1], [0, 1, 0])],
    "flange": [("Key block screws", 8, "Screw down the key blocks, two screws in each.", [.7, .8, 1], [0, 1, 0]),
               ("Dovetail screws", 6, "Screw the dovetails of the cross beams and the keel together.", [.7, .8, 1], [0, 1, 0])],
    "shear": [("Shear keys", 4, "Set a shear key into each keyway outside the side beams.", [1, .5, .6], [0, 1, 0])],
    "feet": [("Rear feet", 2, "Roll a rear foot onto the shear keys on each side with the floor hoist.", [1, .5, .6], [0, 1, 0]),
             ("Front feet", [2, 2], "Slide a front foot's tongue into each rear foot from the parts trolley and pin it.", [1, .5, -.6], [0, 1, 0])],
    "footbolts": [("Foot bolts", 8, "Screw both feet to the side beam on each side.", [1, .5, .6], [0, 1, 0])],
    "shoes": [("Leg shoes", [4, 4], "Peg a leg shoe onto each end of the feet and screw it down.", [1, .7, .6], [0, 1, 0])],
    "posts": [("Leg posts", 4, "Lower a leg post over the blade of each leg shoe with the floor hoist.", [1, .5, .6], [0, 1, 0])],
    "wedges": [("Leg wedges", 4, "Drive a wedge through each leg post and its shoe's blade.", [1, .5, .6], [0, 1, 0])],
    "heads": [("Leg heads", [4, 4], "Drop a head into each leg post and stand a rib tenon in it.", [1, .7, .6], [0, 1, 0])],
    "headbolts": [("Leg head bolts", [4, 4], "Bolt each rib tenon to its leg head, with a washer under the bolt.", [1, .5, .6], [0, 1, 0])],
    "rods": [("Tie rods", [2, 2], "Screw a tie rod into each rear foot and pin it.", [1, .6, 1], [0, 1, 0])],
    "spine": [("%s spine %s" % (nth, what), 1, "Crane the %s spine %s from the chest rack down over %s." % (nth.lower(), what, rod), [1, .6, 1], [0, 1, 0])
              for nth, what, rod in (("First", "block", "the first tie rod"), ("Second", "block", "the second tie rod"), ("Third", "block", "the first tie rod"),
                                     ("Fourth", "block", "the second tie rod"), ("First", "head", "the first tie rod"), ("Second", "head", "the second tie rod"))],
    "spinenut": [("Spine nuts", [2, 2], "Set a washer and a nut on each tie rod through the window of its spine head.", [1, .4, .8], [0, 1, 0])],
    "brackets": [("Ledge brackets", [4, 4], "Hold a ledge bracket to each leg head and screw it on.", [1, .5, .3], [0, 1, 0])],
    "rails": [("Ledge rails", 4, "Hang a ledge rail on each side of the ledge brackets.", [1, .5, .6], [0, 1, 0])],
    "tnuts": [("T-nuts", 6, "Push three T-nuts up into the slot under each ledge.", [1, -.4, .6], [0, 1, 0])],
    "ledgepins": [("Ledge pins", 4, "Drive a long pin through the rails and the bracket at each end of the ledges.", [1, .5, .6], [0, 1, 0])],
    "arms": [("Track arms", [2, 8, 10], "Set the front spacers, push the tongue of a track arm up into each ledge and screw them on.", [1, -.3, -.8], [0, 1, 0])],
    "beams": [("Track beams", 4, "Bring the track beams by trolley, then lower them onto the arms with the floor hoist.", [1, .8, -.8], [0, 1, 0])],
    "gauge": [("Gauge bars", 2, "Drop both gauge bars into the slots of the track beams.", [.6, .8, -1], [0, 1, 0])],
    "rails2": [("Track rails", [2, 2, 2], "Lay the rails on both track beams.", [1, .8, -.8], [0, 1, 0])],
    "railbolts": [("Rail screws", 10, "Screw the rails down from below, through arm and beam.", [1, -.6, -.8], [0, 1, 0]),
                  ("Wheel stops", [2, 2], "Screw a wheel stop on the rear end of each track beam.", [.6, .4, 1], [0, 1, 0])],
    "bearers": [("Plank bearers", [2, 4], "Hook a plank bearer on the inside of each track and screw it on.", [.7, -.4, -1], [0, 1, 0])],
    "strips": [("Side floors", 4, "Lay a front strip and a rear strip on the track arms at each side.", [1, .8, -.6], [0, 1, 0])],
    "stripbolts": [("Side floor screws", 8, "Screw the side floors down from below.", [1, -.6, -.8], [0, 1, 0])],
    "rearfloor": [("Rear floors", [2, 4], "Slide a rear floor into each spine head, then press the four cable rings in.", [.7, .8, 1], [0, 1, 0])],
    "front": [("Front floor", 1, "Crane the front floor from the chest rack down onto the gauge bars.", [.5, .8, -1], [0, 1, 0]),
              ("Step edge", [1, 4], "Set the step edge on the front floor and screw both down from below.", [.6, .5, -1], [0, 1, 0])],
    "planks": [("Floor planks", 3, "Slide the three planks in from the rear along the plank bearers.", [.5, .9, 1], [0, 1, 0])],
    "rearplank": [("Rear plank and kerb", [1, 2], "Push the rear plank in, then set both kerb halves on it.", [.5, .9, 1], [0, 1, 0])],
    "kerb": [("Kerb screws", 8, "Screw the kerb halves together, to the spine heads and down to the rear floors.", [.7, .3, 1], [0, 1, 0])],
    "down": [("Send it down", [], "Lower the chest floor into the pit.", [1, .7, -.8], [0, 1, 0])],
    "dowels": [("Spine dowels", 4, "Drive two dowels into the top of each spine head.", [1, .9, .6], [0, 1, 0])],
    "treads": [("Ledge treads", [2, 4], "Slide a tread onto each ledge from the parts trolley and screw it down.", [1, .9, -.4], [0, 1, 0])],
    "seals": [("Gap strips", 4, "Press the gap strips in between the rails and the side floors.", [.5, 1, -.5], [0, 1, 0])],
}
# Where the player aims, off a piece's middle, in its own frame: what sinks into its place is
# aimed at where it still shows.
# The pin's origin is at the inner end, 1.022 m from centre. The opening in
# the outer rail is at 1.230 + .050 m, 8 mm beyond the tapered pin's end.
AIMS = {"ch-103": [0, .08, 0], "h-20060": [0, .035, 0], "ch-112": [.085, 0, 0], "d-16250": [0, .258, 0], "h-20160": [0, .02, 0], "ch-114": [0, .16, 0], **chest_frame.AIMS}
# In the window of its spine head: just inside the opening, over the sill that hides a washer from the floor. [up, out]
WINDOW = {"lg-w36": [.05, .08], "n-36": [.03, .08]}
LIFT, RIGGING = "chest_lift_bed", "crane_rigging"
# A support nobody sees: a stage that starts later passed the base over (scripts/chest_lift.gd).
# `kept_out` tells the manual and the crane why it isn't there.
# A support holds one load, so each beam in the rack has its own.
# With the lift raised, chest-parts.json's own frame stands here in the hall.
STANDS = [-7.4, -10.3, 10.4]
# With it lowered, 2.1 m further down.
LOWERED = [-7.4, -12.4, 10.4]
# Crane loads, in the order they go: task -> (piece, title, its support in the rack).
CAGE = "CH-152" in chest_racks.parts()
CRANES = {"side_beam_1": (ROOT_UID, "First side beam", "chest_beam_rack_1"),
          "side_beam_2": ("CH-101__002", "Second side beam", "chest_beam_rack_2"),
          "cross_beam_1": ("CH-102__001", "First cross beam", "chest_cross_rack_1"),
          "cross_beam_2": ("CH-102__002", "Second cross beam", "chest_cross_rack_2"),
          **{"spine_block_%d" % n: ("CH-131__%03d" % n, "%s spine block" % nth, "chest_spine_rack_%d" % n) for n, nth in enumerate(("First", "Second", "Third", "Fourth"), 1)},
          "spine_head_1": ("CH-132__001", "First spine head", "chest_head_rack_1"),
          "spine_head_2": ("CH-132__002", "Second spine head", "chest_head_rack_2"),
          "front_floor": ("CH-127__001", "Front floor", "chest_floor_rack"), **chest_frame.CRANES, **(chest_cage.CRANES if CAGE else {})}
# The magnets' places on a piece's top, in its own frame (CP1-handoff.md, "Crane magnets of the
# base"): on steel, the load's middle between them.
POINTS = {"CH-101": {"beam_near": [0, .05, .68], "beam_far": [0, .05, -.68]},
          "CH-102": {"beam_left": [-.4, .05, 0], "beam_right": [.4, .05, 0]},
          # The tie rod comes up between a block's two.
          "CH-131": {"block_front": [0, .165, -.08], "block_rear": [0, .165, .08]},
          "CH-132": {"head": [0, .3, 0]},
          "CH-127": {"floor_front": [0, .02, .215], "floor_rear": [0, .02, -.215]}, **chest_frame.POINTS, **(chest_cage.POINTS if CAGE else {})}
FLOWN = {number: chest_racks.lies(number) for number in POINTS}   # where they lie: [middle, turn]
FLOWN_BEAM = chest_racks.lies("CH-221")


def number(uid):
    return uid.split("__")[0]


def yaw(source, over=False):
    """A piece's turn about y in the chest, in degrees: what the crane sets down stands level. `over`: turned over about its own z."""
    x, y, z, w = source["quaternion"]
    if over:
        x, y, z, w = -y, x, w, -z
    assert abs(x) + abs(z) < 1e-4, source["node"]
    turned = round(math.degrees(2 * math.atan2(y, w)), 1)
    return turned - 360 if turned > 180 else turned


# The milestone that says a piece the crane brought lies in its place: its keys hold it there.
CRANES_SET = "%s_set"
# What slides off the parts trolley's top deck into its place (parts_trolley.gd "Heavy parts").
TROLLEY = "parts_trolley"
# What hangs on the floor hoist goes into the work along its slot's `way` (floor_hoist.gd "Into the work").
HOIST = "floor_hoist"
# They stand where the hoist can't roll: the trolley takes them off their shelf, the hoist off the trolley.
RELAYED = ["ch-120-r", "ch-120-l", *chest_frame.RELAYED, *chest_neck.RELAYED]
assert list(CRANES) == [task for number in POINTS for task in chest_racks.TRIPS[number]]
# The floor stands' middle in the hall (models/rigs/chest-stands/spec.json).
FLOOR_STANDS = json.loads((ROOT.parents[1] / "models/rigs/chest-stands/spec.json").read_text())["place"]["hall"]
# Solids, as [x0, x1, y0, y1, z0, z1] in a piece's own frame, open where the lift's keys come up
# through it, so the crane's sweep and the hand pass them and stop at a piece set down askew.
# An underside stands 2 mm clear of what it lies on.
BEAM = [[x0, x1, -.048, .05, z0, z1] for x0, x1, z0, z1 in
        [[-.17, .04, -.75, .75], [.15, .17, -.75, .75], [.04, .15, .335, .75], [.04, .15, -.165, .165], [.04, .15, -.75, -.335]]]
# Its dovetails lie in the side beams, over the lift's pads.
CROSS_BEAM = [[-.66, .66, -.048, .05, -.18, .18], [-.78, -.66, .002, .05, -.13, .13], [.66, .78, .002, .05, -.13, .13]]
# A spine block and its head go down over the tie rod, 4 mm clear of the leg's head; the nut shows in the head's window.
SPINE_BLOCK = [[x0, x1, -.193, .165, z0, z1] for x0, x1, z0, z1 in [[-.12, -.022, -.136, .136], [.022, .12, -.136, .136], [-.022, .022, -.136, -.022], [-.022, .022, .022, .136]]]
SPINE_HEAD = [[x0, x1, -.298, -.121, z0, z1] for x0, x1, _, _, z0, z1 in SPINE_BLOCK] + [
    [-.12, .12, .0, .3, -.136, .136], [-.12, -.045, -.121, 0, -.136, .136], [-.045, .12, -.121, 0, -.136, -.045], [-.045, .12, -.121, 0, .045, .136]]
# A leg head's plug stands in its post; its flange reaches out over the post's bolt.
LEG_HEAD = [[-.13, .13, .045, .125, -.11, .11], [-.11, .01, -.125, .045, -.09, .09]]
# The track beam lies on an arm's toe, beside its body; the tongue goes up into the ledge.
TRACK_ARM = [[-.35, -.24, -.1, -.07, -.025, .025], [-.238, .09, -.1, .07, -.025, .025], [.09, .35, -.055, .09, -.025, .025], [.191, .249, .09, .1, -.025, .025]]
KEY_BLOCK = [[-.075, .075, .045, .08, -.13, .13], [-.06, -.043, -.078, .045, -.085, .085], [.043, .06, -.078, .045, -.085, .085],
             [-.043, .043, -.078, .045, -.085, -.063], [-.043, .043, -.078, .045, .063, .085]]


def outward(source, up, out):
    """A point up and out from the chest's middle line, in the piece's own frame."""
    turn = math.radians(yaw(source))
    out = math.copysign(out, source["position"][0])
    return [round(out * math.cos(turn), 4), up, round(out * math.sin(turn), 4)]


# The build stages and chapters the pages fall into: id -> (title, its last page, the milestone that page reaches).
STAGES = {"chest_base": ("Chest base", "shear", "flange"), "chest_base_legs": ("Chest base legs", "ledgepins", "legs"),
          "chest_base_floor": ("Chest base floor", "seals", "ready")}
MOUNTS = ("chest_mounts", "Cockpit mounts")
# While the base is up its underside is worked on; what goes in from above waits until it is down.
UP = ["rearplank", "kerb"]
DOWN = ["dowels", "treads", "seals"]
GATES = {**{page: ({"machine": "chest_lift", "state": {"raised": True}}, "Raise the chest lift") for page in UP},
         **{page: ({"machine": "chest_lift", "state": {"lowered": True}}, "Lower the chest lift") for page in DOWN}}


def solid(boxes):
    return [dict(type="box", position=[round((b[k]+b[k+1])/2, 4) for k in (0, 2, 4)], size=[round(b[k+1]-b[k], 4) for k in (0, 2, 4)]) for b in boxes]


def mirrored(boxes):
    return [[-b[1], -b[0], *b[2:]] for b in boxes]


# Bounds of the turned vertices in the sling frame, back in the part frame.
SOLIDS = {"ch-812": [dict(type="box", position=[-.004071,-.005217,0], rotation_degrees=[0,0,15], size=[.364,.370,.604])],
          # The open half of the liner slides between the timbers. Align the
          # carried bounds with the joint face instead of the hanging frame.
          "ch-842": [dict(type="box", position=[-.042,-.042,0], rotation_degrees=[0,0,chest_halves.ANGLE], size=[.714,.357,.144])],
          "ch-813": [dict(type="box", position=[-.042779,.025726,-.000084], rotation_degrees=[0,0,15], size=[.604,.370,.364])],
          **{kind: solid(boxes) for kind, boxes in chest_frame.SOLIDS.items()}, **{kind: solid(mirrored(chest_frame.SOLIDS[of])) for kind, of in chest_frame.MIRRORED.items()},
          **{kind: solid(boxes) for kind, boxes in {**chest_beam.SOLIDS, **chest_bands.SOLIDS, **chest_neck.SOLIDS, **chest_rail.SOLIDS, "ch-252-l": mirrored(chest_rail.RISER)}.items()},
          "ch-101": solid(BEAM), "ch-102": solid(CROSS_BEAM), "ch-103": solid(KEY_BLOCK), "ch-131": solid(SPINE_BLOCK), "ch-132": solid(SPINE_HEAD),
          "ch-113-r": solid(LEG_HEAD), "ch-113-l": solid(mirrored(LEG_HEAD)), "ch-118-r": solid(TRACK_ARM), "ch-118-l": solid(mirrored(TRACK_ARM))}
# How far over its place a crane part comes down straight, if more than the crane's own half metre: over its rod.
STRAIGHT = {"CH-131": 1.0, "CH-132": .9, **chest_frame.STRAIGHT}


CLEARED = [*chest_frame.CLEARED, chest_bands.BANDS[1]["over"]]
# What is built on the floor stands and flown over as one load: its first piece, its name, the trip and the milestone
# that says it is on, and the page of the design it lands on. Its own pages come before that one.
WHOLE = {chest_beam.BEAM: dict(root=chest_beam.ROOT, title=chest_beam.TITLE, over=chest_beam.BEAM_TASK, land=chest_beam.LAND, rack=chest_beam.RACK, bed=chest_beam.BED, task=chest_beam.CHANNEL_TASK, name="shoulder beam", short="beam"),
         **{band["id"]: dict(band, land=chest_bands.LAND) for band in chest_bands.BANDS}, chest_rail.RAIL: chest_rail.WHOLE}
ELSEWHERE = [chest_beam.PAGE, chest_bands.PAGE, chest_rail.PAGE, *chest_frame.LEFT_OUT]


def ride(task, command, **extra):
    return {"op": "operate", "machine": "service_crane", "command": command, "task": task, **extra,
            "completed_by": {"machine": "service_crane", "task": task, "phase": "released"}}


def trip(task, slot=None):
    arrived = {"machine": "service_crane", "task": task, "phase": "arrived"}
    land = ride(task, "ride_land", requires_state=arrived)
    if slot:
        land = {"op": "seat", "slot": slot, "task": task, "via": {"machine": "service_crane", "command": "ride_seat"},
                "requires_state": arrived, "completed_by": land["completed_by"]}
    away = {"requires_state": {"machine": "service_crane", "task": task, "phase": "released"}, "completed_by": {"machine": "service_crane", "task": task, "phase": "cleared"}}
    return [ride(task, c) for c in ("ride_call", "ride_pickup", "ride_engage", "ride_carry")] + [land, ride(task, "ride_release")] + (
        [{**ride(task, "ride_clear"), **away}] if task in CLEARED else [])


def split(chest, sub, table):
    """A part of the design's pages as the manual has them: (page, title, its lots of pieces, goal, direction, up)."""
    out = []
    for page in chest["order"]:
        if page["sub"] != sub or page["page"] not in table:
            continue
        rest = [ident for ident, whole in WHOLE.items() if sub == chest_frame.SUB and whole["land"] == page["page"]] + list(page["slots"])
        if sub == chest_frame.SUB and page["page"] in chest_frame.SIDED:
            rest.sort(key=lambda uid: chest["sources"][uid]["position"][0] < 0)
        if sub == chest_frame.SUB and page["page"] in chest_frame.CORNERS:
            rest.sort(key=lambda uid: (chest["sources"][uid]["position"][2] > 0, chest["sources"][uid]["position"][0] < 0))
        if sub == chest_frame.SUB and page["page"] in chest_frame.LEVELS:
            rest.sort(key=lambda uid: chest_frame.LEVELS[page["page"]](uid, chest["sources"][uid]["position"][1]))
        for title, lots, *view in table[page["page"]]:
            took = []
            for count in lots if isinstance(lots, list) else [lots]:
                assert 0 < count <= len(rest), title
                took.append(rest[:count])
                del rest[:count]
            out.append((page["page"], title, took, *view))
        assert not rest, page["page"]
    assert list(dict.fromkeys(row[0] for row in out)) == list(table), sub
    return out


def document():
    """(what the game loads, the chapters: stage -> [title, its steps])."""
    chest = json.loads(PARTS.read_text())
    chest_intake.stock_numbers(chest)
    gear, pieces, places = chest_neck.gear()
    chest["parts"].update(gear)
    chest["items"] += pieces
    chest["sources"].update(places)
    items = {item["instance_id"]: item for item in chest["items"]}
    flown = {**{uid: task for task, (uid, _, _) in CRANES.items()}, **{ident: whole["over"] for ident, whole in WHOLE.items()}}
    for ident, whole in WHOLE.items():
        chest["sources"][ident] = chest["sources"][whole["root"]]
        items[ident] = {"kind": ident}
    whole_pieces = {chest_beam.BEAM: chest_beam.pieces(chest), **{band["id"]: chest_bands.pieces(chest, band) for band in chest_bands.BANDS}, chest_rail.RAIL: chest_beam.pieces(chest, chest_rail.PAGE)}
    drawn = lambda uids: [piece for uid in uids for piece in whole_pieces.get(uid, [uid])]
    slots, manual, fitted, built, steps = {}, [], [], {}, {}
    pages = {page["page"]: page for page in chest["order"] if page["sub"] == SUB}
    top = [uid for page in DOWN for uid in pages[page]["slots"]]
    shared = set(chest["shared_kinds"].values())   # the workshop's own: workshop_content.gd has them
    kind_of = lambda uid: chest["parts"].get(items[uid]["kind"], {})
    away = lambda a, b: math.dist(chest["sources"][a]["position"], chest["sources"][b]["position"])

    def grow(sub, table, stages, start=(), always=None):
        """The pages of one part of the design, after `start`; `always` gates every one of them."""
        waits = {page["page"]: page["waits"] for page in chest["order"] if page["sub"] == sub}
        finished, ends, todo = {}, {last: milestone for _, last, milestone in stages.values()}, list(stages)
        rows = split(chest, sub, table)
        for at, (name, title, lots, goal, direction, up) in enumerate(rows):
            # Follow the kit's dependencies, including independent starts and joins.
            # Only the pieces of a split page must follow the previous manual step.
            before = finished.get(name)
            if before is None:
                # A build's own pages on the stands end in its milestone.
                before = [uid for wait in waits[name] if wait not in ELSEWHERE for uid in finished[wait]] or list(start)
            gate = always or GATES.get(name)
            wanted, objectives = [], []
            shown = [uid for lot in lots for uid in lot]
            for lot, uid in [(n, uid) for n, lot in enumerate(lots) for uid in lot]:
                kind = items[uid]["kind"]
                under = [min(lots[lot-1], key=lambda other: away(uid, other))] if lot else []
                slot = {"accepts": kind, "label": kind_of(uid).get("title", ""), "pose_source": uid, "requires": list(before) + under}
                if kind in shared:
                    del slot["label"]
                if uid in WHOLE:
                    del slot["accepts"]
                    slot.update(assembly=uid, milestone="ready", label=WHOLE[uid]["title"], pose_source=WHOLE[uid]["root"])
                    if "frame" in WHOLE[uid]:  # its frame lies between its pieces
                        slot["child_anchor_slot"] = WHOLE[uid]["root"]
                if uid in flown and uid != ROOT_UID:
                    slot.update(support_required=True, source_supports=[RIGGING])
                if kind_of(uid).get("carry") == "trolley":
                    slot.update(support_required=True, source_supports=[TROLLEY])
                if kind_of(uid).get("carry") == "hoist":
                    slot.update(support_required=True, source_supports=[HOIST], way=chest["ways"][uid][-1])
                    if kind in chest_frame.STOOD:
                        slot["stood"] = chest_frame.STOOD[kind](chest["sources"][uid]["position"])
                if kind in chest_frame.WOUND:
                    slot.update(wind=chest_frame.WOUND[kind], render="separate")
                elif lot and items[lots[0][0]]["kind"] in chest_frame.WOUND:   # What goes on under it waits until it is down.
                    wound = dict(machine="thread_wind", state={f"wound:{BUILD}.{lots[0][0]}": True}, refusal="Screw in the " + kind_of(lots[0][0])["short_title"].lower())
                    gate = ({"all": [dict(always[0], refusal=always[1]), wound]}, always[1])
                if kind in AIMS:
                    slot["target_offset"] = AIMS[kind]
                if gate:
                    slot["requires_state"], slot["state_refusal"] = gate
                    slot["fitting_only"] = True  # The lift may travel once the part is fitted.
                if kind in WINDOW and sub == SUB:
                    slot["target_offset"] = outward(chest["sources"][uid], *WINDOW[kind])
                if kind in chest_frame.THROUGH:
                    slot["collision_shapes"] = []
                if sub == chest_dock.SUB:
                    chest_dock.prepare(chest, uid, slot)
                slots[uid] = slot
                if uid in flown:
                    if uid == ROOT_UID:  # Once it lies there, the lift stays up.
                        objectives.append({"op": "operate", "machine": "chest_lift", "command": "up", "hide_when_met": True,
                                           "completed_by": {"machine": "service_crane", "task": flown[uid], "phase": "released"}})
                    objectives += trip(flown[uid], None if uid == ROOT_UID else uid)
                    if kind in chest_frame.WOUND:
                        objectives.append({"op": "operate", "machine": "thread_wind", "command": "wind", "completed_by": {"machine": "thread_wind", "state": {f"wound:{BUILD}.{uid}": True}}})
                elif objectives and objectives[-1]["op"] == "fit" and uid != lots[lot][0]:
                    objectives[-1]["slots"].append(uid)
                else:
                    objectives.append({"op": "fit", "slots": [uid]})
                if uid != ROOT_UID:
                    wanted.append(uid)
            assert len([uid for uid in shown if uid in flown]) < 2, title
            if not shown:   # The finished floor goes down; once something is fastened from above, it may come up again.
                objectives.append({"op": "operate", "machine": "chest_lift", "command": "down"})
            objectives = hoist_hold.page(chest, items, slots, objectives, BUILD)
            wanted = [uid for row in objectives for uid in ([row["slot"]] if row["op"] == "seat" else row.get("slots", [])) if uid != ROOT_UID]
            manual.append({"title": title, "goal": goal, "slots": wanted, "view": "components", "objectives": objectives,
                           **({"note": {"at": 0, "text": "Angle the hoist between the rear feet for the rear beams."}} if (sub, name) == (SUB, "beams") else {}),
                           **({"machine_scope": {"service_crane": {"task": flown[shown[0]]}},
                               "completed_by": {"all": [{"machine": "service_crane", "task": flown[shown[0]], "phase": "released"}] + ([{"owner": BUILD, "slot": uid} for uid in shown[1:]])}} if shown and shown[0] in flown else {}),
                           **({} if shown else {"completed_by": {"any": [{"machine": "chest_lift", "state": {"lowered": True}}] + [{"owner": BUILD, "slot": uid} for uid in top]}}),
                           "diagram_views": [{"title": title, "sources": drawn(shown) or list(fitted), "context": list(fitted) if shown else [], "offsets": {},
                                              "direction": direction, "up": up, "context_padding": .08}]})
            if sub == chest_dock.SUB:
                chest_dock.controls(manual[-1], slots)
            fitted.extend(drawn(shown))
            if name in chest_frame.PILED:
                before = before + shown
            finished[name] = shown or before  # Down has no slots. Keep the kerb screws as prerequisites.
            steps.setdefault(todo[0], [stages[todo[0]][0], []])[1].append([BUILD, len(manual) - 1])
            if at + 1 == len(rows) or rows[at + 1][0] != name:   # The last of a design page split in several.
                for last, milestone in {**ends, UP[-1]: "floored"}.items():
                    if name == last:
                        built[milestone] = list(fitted)
                if stages[todo[0]][1] == name:
                    todo.pop(0)
        assert not todo
        return finished

    base = grow(SUB, PAGES, STAGES)
    floor = list(fitted)
    assert len(floor) == len(slots), "A chest base slot occurs on multiple pages"
    mount, builds = chest_mounts.build(chest)
    deck, deck_pages = chest_mounts.deck(chest, base[UP[-1]], GATES["seals"], fitted)
    slots.update(deck)
    # Each mount goes down on the floor as soon as it is built and tested.
    steps[MOUNTS[0]] = [MOUNTS[1], [step for n, build in enumerate(builds) for step in
                                    [[build["id"], i] for i in range(len(mount["manual"]))] + [[BUILD, len(manual) + n]]]]
    manual += deck_pages
    mounts = [uid for by in chest_mounts.units(chest).values() for unit in sorted(by) for uid in by[unit]]
    fitted.extend(chest_mounts.shown(chest))
    grow(chest_frame.SUB, chest_frame.PAGES, chest_frame.STAGES, top, GATES["seals"])
    pages_to = lambda last: list(chest_frame.PAGES)[:list(chest_frame.PAGES).index(last) + 1]
    for _, last, milestone in chest_frame.STAGES.values():
        built[milestone] = [uid for page in chest["order"] if page["sub"] == chest_frame.SUB and page["page"] in pages_to(last)
                            for uid in [ident for ident, whole in WHOLE.items() if whole["land"] == page["page"]] + page["slots"]]
    assert len(built[milestone]) == len(slots) - len(floor) - len(deck)
    wholes = {chest_beam.BEAM: chest_beam.build(chest, trip), **chest_bands.builds(chest, trip), chest_rail.RAIL: chest_rail.build(chest, trip)}
    # A build's own pages come right before the page it goes on with, all of those that land on one page together.
    for land in dict.fromkeys(whole["land"] for whole in WHOLE.values()):
        first = next(i for i, page in enumerate(manual) if any(uid in WHOLE and WHOLE[uid]["land"] == land for uid in page["slots"]))
        chapter = next(pages for _, pages in steps.values() if [BUILD, first] in pages)
        at = chapter.index([BUILD, first])
        chapter[at:at] = [[ident, i] for ident, whole in WHOLE.items() if whole["land"] == land for i in range(len(wholes[ident]["manual"]))]
    # The neck box is built beside it, once the skeleton is closed.
    neck = {ident: chest_neck.build(chest, trip, ident) for ident in chest_neck.PAGES}
    steps.update(chest_neck.steps())
    # Foot and neck go onto the closed skeleton: everything of the chapter that closes it comes first.
    closing = [uid for build, page in steps["chest_covers"][1] for uid in manual[page]["slots"]]
    lowered, refusal = GATES["seals"]
    onto, pages_onto, sets = chest_neck.on_chest(chest, trip, closing, {"requires_state": lowered, "state_refusal": refusal, "fitting_only": True}, fitted)
    slots.update(onto)
    steps[chest_neck.LANDS][1].extend([BUILD, len(manual) + n] for n in range(len(pages_onto)))
    manual += pages_onto
    built.update(sets)
    dock_pages = grow(chest_dock.SUB, chest_dock.PAGES, chest_dock.STAGES, list(onto), GATES["seals"])
    built["cabled"] = [uid for page in dock_pages.values() for uid in page]
    if "CH-151__001" in chest["sources"]:
        chest_cage.build(chest, slots, manual, steps, built, GATES["kerb"], trip)
    parents = dict(WHOLE)
    if "CH-157__001" in chest["sources"]:
        parents[chest_cage.RING] = chest_cage.WHOLE
        wholes[chest_cage.RING], whole_pieces[chest_cage.RING] = chest_cage.bench(chest, trip, steps)
        chest_cage.hang(chest, slots, manual, steps, built, GATES["kerb"], trip, whole_pieces[chest_cage.RING])
    rail_defs, bench_parts = chest_rails.build(chest,slots,manual,steps,built,GATES["kerb"],builds,trip)
    used = bench_parts + [uid for uid in slots if uid in items and uid not in WHOLE and uid not in chest_neck.PAGES] + [uid for uid in mounts if uid not in slots] + [uid for uids in whole_pieces.values() for uid in uids] + chest_neck.uids()
    for uid in used:
        line = chest["sources"][uid].get("line")
        if line:
            kind = items[uid]["kind"]
            length = sum(math.dist(a, b) for a, b in zip(line, line[1:]))
            chest["parts"][kind]["rolled"] = round(length, 5)
            half = .011*math.ceil(length/(math.tau*.14))
            SOLIDS[kind] = solid([[-.152,.152,-half,half,-.152,.152]])
    seat_defs, bench, pieces = chest_seat.build(chest)
    pedal_defs, stands, tray = chest_pedals.build(chest)
    used += pieces + tray
    steps[chest_seat.STAGE] = [chest_seat.TITLE, list(chest_seat.steps())]
    steps[chest_pedals.STAGE] = [chest_pedals.TITLE, list(chest_pedals.steps())]
    hub = chest_hub.build(chest, steps, builds)
    used.extend(hub["slots"])
    joint, stand = chest_turn.build(chest, steps)
    cup, rim, rim_trip = chest_cup.build(chest, steps, trip)
    chest_cup.on_stand(chest, joint, steps, trip)
    chest_socket.on_stand(chest, joint, steps)
    ball, globe, ball_trip = chest_socket.ball(chest, joint, steps, trip)
    items[chest_socket.TOOL] = dict(instance_id=chest_socket.TOOL, source_id=chest_socket.TOOL, part_id="WG-12", kind="wg-12")
    used.append(chest_socket.TOOL)
    ring, castings, rests = chest_halves.build(chest,steps,trip)
    chest_trial.build(chest,joint,steps,rests,items)
    used.extend(uid for half in ring.values() for uid in half["slots"])
    used.extend(uid for uid in joint["slots"] if uid in items)
    used.extend(cup["slots"])
    trays = chest_benches.build(chest, steps, builds)
    cockpit = chest_cockpit.build(chest, steps, builds, used, manual, seat_defs | pedal_defs | trays, trip)
    intakes = chest_intake.build(chest, steps, builds)
    hatch = chest_hatch.build(chest, steps, builds, trip)
    used.extend(uid for tray in trays.values() for uid in tray["slots"])
    cockpit.update(trays)
    used.extend(uid for page in chest["order"] if page["sub"] == "hatch" and page["page"] in chest_hatch.PAGES for uid in page["slots"])
    used.extend(uid for intake in intakes.values() for uid in intake["slots"])
    panels, lifts = chest_armour.build(chest, steps, trip, cockpit["cockpit_frame"])
    used.extend(uid for unit in panels.values() for uid in unit["slots"])
    assert len(used) == len(set(used)), "A piece goes on twice"
    kinds = sorted({items[uid]["kind"] for uid in used} - shared)
    for uid in chest["sources"]:
        if uid.startswith("CH-199-") and uid.endswith(("__008", "__009")):
            slots[uid]["render"] = "separate"
    definition = {"title": "Chest base", "root_slot": ROOT_UID, "frame_source": ROOT_UID, "carry_class": "equipment",
                  "milestones": {"ready": floor, "mounted": list(deck), "beams": pages["first"]["slots"], **built, **{CRANES_SET % task: [uid] for uid, task in flown.items()}},
                  "work_locations": ["support"], "render_groups": True, "slots": slots, "manual": manual}
    cranes = []
    for task, (uid, title, support) in CRANES.items():
        if uid not in slots:
            continue
        at, turn = FLOWN[number(uid)][chest_racks.TRIPS[number(uid)].index(task)]
        down = slots[uid].get("requires_state", {}).get("state", {}).get("lowered", False)
        seat = [round(a + b, 4) for a, b in zip(chest["sources"][uid]["position"], LOWERED if down else STANDS)]
        seat[1] = round(seat[1] + slots[uid].get("wind", {}).get("rise", 0), 4)
        over = uid in chest_frame.OVER
        cranes.append({"task": task, "title": title, "load_uid": BUILD if uid == ROOT_UID else uid, "owner": BUILD,
                       "slot": "" if uid == ROOT_UID else uid, "secured": "" if uid == ROOT_UID else CRANES_SET % task, "support": support, "position": at, "rotation": [0, turn, 180 if over else 0],
                       "seat": seat, "seat_rotation": [0, yaw(chest["sources"][uid], over), 180 if over else 0], "points": chest_frame.OVER.get(uid, POINTS[number(uid)]), **({"straight": STRAIGHT[number(uid)]} if number(uid) in STRAIGHT else {}),
                       **({"clear": chest_frame.CLEARED[task]} if task in chest_frame.CLEARED else {})})
    lies = FLOWN_BEAM[0]
    landing = lambda uid: [round(a + b, 4) for a, b in zip(chest["sources"][uid]["position"], LOWERED)]
    flights = chest_beam.cranes([lies[0], lies[1]], FLOOR_STANDS, landing(chest_beam.ROOT))
    at = [crane["task"] for crane in cranes].index("front_rib_1")
    cranes[at:at] = flights
    # Both onto the stands, then both over, as the manual has it.
    flights = [flight for both in zip(*chest_bands.cranes(chest_racks.lies, FLOOR_STANDS, landing).values()) for flight in both]
    flights += chest_rail.cranes(FLOOR_STANDS, [round(a + b, 4) for a, b in zip(chest_rail.MIDDLE, LOWERED)])
    at = [crane["task"] for crane in cranes].index("post_1")
    cranes[at:at] = flights
    cranes += chest_neck.cranes(chest) + chest_neck.flights(lambda at: [round(a + b, 4) for a, b in zip(at, LOWERED)])
    # These three loads enter below the floor from behind, in the last chapter.
    for task in chest_cage.CRANES if CAGE else ():
        cradle = next(c for c in cranes if c["task"] == task)
        cranes.remove(cradle)
        cradle.update(fork=2.10, drop=.12, held=True, secured=task+"_pinned")
        cranes.append(cradle)
    if chest_cage.RING in parents:
        cranes.append(chest_cage.flight(FLOOR_STANDS, STANDS))
    cranes.extend(chest_core_frame.flights(chest, STANDS, FLOOR_STANDS))
    first, parts = CRANES["side_beam_1"][2], {task: load for task, load in CRANES.items() if load[0] != ROOT_UID and load[0] in slots}
    cranes += [rim_trip, chest_cup.saddle_trip(), chest_cup.crown_trip(chest), ball_trip]
    cranes += [chest_halves.route(i) for i in range(2)]
    cranes.extend(chest_halves.proof_routes(ball_trip))
    # The post is the load datum. Turn the door level on the way up.
    cranes.append(dict(task="pilot_door", title="Cockpit door", load_uid="pilot_door", owner="cockpit_frame",
                       slot="pilot_door", secured="pinned", support="pilot_door_rack", payload="assembly",
                       position=[22.635,.8185,2.23], rotation=[0,90,0], seat=[-7.88,2.088,5.1795],
                       seat_rotation=[90,0,0], source="cockpit_work", receiver="cockpit_work",
                       held=True, clear=[-5,4], points=dict(left=[0,-.0795,-.093], right=[.96,-.0795,-.093])))
    # The front precedes the hatch. Only the roof lifts follow the turnover.
    held = {chest_cup.SADDLE: chest_cup.SUPPORT, **{uid: support for uid, _, support in parts.values()}, **chest_neck.held()}
    cranes += [row for row in lifts if row["owner"] == chest_armour.FRONT]
    cranes.append(chest_hatch.flight())
    cranes += [row for row in lifts if row["owner"] == chest_armour.TOP]
    held.update({row["load_uid"]: row["support"] for row in lifts})
    doc = {"version": 1, "about": "Generated by tools/author_chest_build.py from chest-parts.json.",
            "parts": {kind: dict(chest["parts"][kind], **({"collision_shapes": SOLIDS[kind]} if kind in SOLIDS else {})) for kind in kinds}, "assemblies": {BUILD: definition, chest_mounts.MOUNT: mount, **wholes, **neck, **rail_defs, **seat_defs, **pedal_defs, **cockpit, chest_hub.ID: hub, chest_turn.ID: joint, chest_cup.ID: cup, chest_socket.BALL: ball, **ring, **intakes, **hatch, **panels}, "builds": builds + bench + stands,
            "items": [dict(items[uid], location="support:" + held[uid] if uid in held else "bin") for uid in used],
            "sources": {uid: chest["sources"][uid] for uid in used},
            "supports": {**rests, **{key+"_stand": dict(assemblies=[key], assembly_ids=[key]) for key in panels}, **{support: {"assemblies": [chest_hatch.FRAME], "assembly_ids": [chest_hatch.FRAME]} for support in ("hatch_front", "hatch_back")}, **{support: {"assemblies": [chest_cup.ID], "assembly_ids": [chest_cup.ID]} for support in (chest_cup.RACK, chest_cup.BED)},
                         **{support: dict(assemblies=[chest_socket.BALL], assembly_ids=[chest_socket.BALL])
                            for support in (chest_socket.CRADLE, chest_socket.BOWL)},
                         "turn_stand": {"assemblies": [chest_turn.ID], "assembly_ids": [chest_turn.ID]},
                         "cockpit_passed": {"assemblies": ["cockpit_frame"], "assembly_ids": ["cockpit_frame"], "kept_out": "passed_over"},
                         LIFT: {"assemblies": [BUILD], "assembly_ids": [BUILD]},
                         TROLLEY: {"parts": [kind for kind in kinds if chest["parts"][kind].get("carry") == "trolley" or kind in RELAYED], "place": "trolley"},
                         HOIST: {"parts": [kind for kind in kinds if chest["parts"][kind].get("carry") == "hoist"]},   # floor_hoist.gd adds the rest
                         first: {"assemblies": [BUILD], "assembly_ids": [BUILD]},
                         **{whole[support]: {"assemblies": [ident], "assembly_ids": [ident]} for ident, whole in parents.items() for support in ("rack", "bed") if whole[support]}, **chest_neck.supports(),
                         **{support: {"parts": [items[uid]["kind"]], "item_ids": [uid]} for uid, support in held.items()}},
            "crane_rigging": {"assemblies": [BUILD, *parents, *chest_core_frame.SIDES, *chest_neck.FLOWN, chest_cup.ID, chest_socket.BALL, *ring, chest_hatch.FRAME, "pilot_door"], "assembly_ids": [BUILD, *parents, *chest_core_frame.SIDES, *chest_neck.FLOWN, chest_cup.ID, chest_socket.BALL, *ring, chest_hatch.FRAME, "pilot_door"], "parts": sorted({items[uid]["kind"] for uid in held}), "item_ids": list(held)},
            "crane_parts": {crane["load_uid"]: {"owner": crane["owner"], "slot": crane["slot"], "support": crane["support"], "stock_position": crane["position"], "delivery_support": RIGGING} for crane in cranes if crane["slot"] and crane["slot"] not in (chest_beam.BEAM,"pilot_door")},
            "cranes": cranes,
            # What the floor stands carry (chest_stands.gd).
            "stands": {ident: {key: whole[key] for key in ("bed", "rack", "task", "over", "name", "short")} for ident, whole in parents.items()},
            # The crane carries it whole, as it does the chest and the core: a parent, not a bench build.
            "parents": [{"id": BUILD, "definition": BUILD, "label": "Chest base", "base": ROOT_UID, "location": "support:" + first,
                         "home": FLOWN["CH-101"][0][0], "home_rotation_degrees": [0, FLOWN["CH-101"][0][1], 0]},
                        *[{"id": ident, "definition": ident, "label": whole["title"], "location": "support:" + (whole["rack"] or whole["bed"]), **({"frame_offset": [-c for c in whole["frame"]]} if "frame" in whole else {"base": whole["root"]}),
                           "home": at["position"], "home_rotation_degrees": at["rotation"]} for ident, whole in parents.items() for at in cranes if at["task"] == (whole["task"] or whole["over"])], stand, rim, globe, *castings, *chest_neck.parents(), chest_hatch.parent(), *chest_armour.parents(panels)]}
    chest_left.build(chest, doc, steps)
    # Both shoulder trials precede the first web. Keep the two sets of trips together.
    left = [c for c in cranes if c.get("hand")]
    cranes[:] = [c for c in cranes if not c.get("hand")]
    at = next(i for i, c in enumerate(cranes) if c["task"] == "pilot_door")
    cranes[at:at] = left
    chest_on_shoulders.build(chest, doc, steps, trip, LOWERED, FLOOR_STANDS)
    chest_on_front.build(chest, doc, steps, trip, LOWERED, STANDS)
    chest_on_waist.build(doc, steps)
    # Use the picker order for the chapter chain and the staged build.
    stages = [row["id"] for row in json.loads(CHAPTERS.with_name("build-stages.json").read_text())["stages"]]
    order = stages[stages.index("chest_base"):stages.index("core_shell")]
    assert set(order) == steps.keys() and len(order) == len(steps)
    steps = {name: steps[name] for name in order}
    return doc, steps


def chapters(steps):
    """One chapter a stage, each after the one before it."""
    lines = CHAPTERS.read_text().split("\n")
    for stage in steps:
        at = next((i for i, line in enumerate(lines) if line.lstrip().startswith('{"id": "%s"' % stage)), None)
        if at is not None:
            del lines[at:at + 2]
    at = next(i for i, line in enumerate(lines) if line.lstrip().startswith('{"id": "core_shell"'))
    made, after = [], "right_leg_dock"
    for stage, (title, pages) in steps.items():
        made += ['    {"id": "%s", "title": "%s", "after": ["%s"],' % (stage, title, after), '     "steps": ' + json.dumps(pages) + "},"]
        after = stage
    lines[at:at] = made
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    doc, steps = document()
    files = {OUT: text(doc), CHAPTERS: chapters(steps)}
    if args.check:
        stale = [path.name for path, raw in files.items() if not path.exists() or path.read_text() != raw]
        assert not stale, "Regenerate with author_chest_build.py: " + ", ".join(stale)
    else:
        for path, raw in files.items():
            path.write_text(raw)
    print("CHEST_BUILD", len(doc["items"]), "pieces", "OK" if args.check else "written")


if __name__ == "__main__":
    main()
