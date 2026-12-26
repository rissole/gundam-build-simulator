#!/usr/bin/env python3
"""The chest's buildable pages: its base, on the raised chest lift, as far as PAGES goes.

Reads assets/chest/chest-parts.json and writes assets/chest/chest-build.json (the kinds,
items, sources, definition, manual pages, supports and crane loads of those pages;
scripts/workshop_content.gd `_apply_chest` loads it) and the `chest_base` chapter of
manual-chapters.json. author_workshop_blockout.py takes `cranes` for the crane's trips.
--check asserts both files are as written. Design: design/torso/chest/base.md.
"""
import argparse
import json
from pathlib import Path

import chest_racks
from author_core_build import CHAPTERS, dump, text

ROOT = Path(__file__).resolve().parents[1]
PARTS = ROOT / "assets" / "chest" / "chest-parts.json"
OUT = ROOT / "assets" / "chest" / "chest-build.json"
BUILD, ROOT_UID, SUB = "chest_base", "CH-101__001", "base"
# Page of the plan -> its manual pages: (title, pieces, goal, view direction, view up). In
# `order`'s order; the next ones join here. The manual follows one crane trip a page
# (scripts/manual_objectives.gd `machine_scope`), so a page with two loads is two.
PAGES = {
    "first": [("First beam", 1, "Crane the first side beam from the chest rack onto the chest lift.", [.7, .8, 1], [0, 1, 0]),
              ("Second beam", 1, "Crane the second side beam from the chest rack onto the chest lift.", [.7, .8, 1], [0, 1, 0])],
    "keys": [("Key blocks", 4, "Set a key block over each of the chest lift's four keys.", [.7, .8, 1], [0, 1, 0])],
}
# Where the player aims, off a piece's middle, in its own frame: what sinks into its place is
# aimed at where it still shows.
AIMS = {"ch-103": [0, .08, 0]}
LIFT, RIGGING = "chest_lift_bed", "crane_rigging"
# A support nobody sees: a stage that starts later passed the base over (scripts/chest_lift.gd).
# `kept_out` tells the manual and the crane why it isn't there.
PASSED = "chest_passed"
# A support holds one load, so each beam in the rack has its own.
RACKS = {"side_beam_1": "chest_beam_rack_1", "side_beam_2": "chest_beam_rack_2"}
# With the lift raised, chest-parts.json's own frame stands here in the hall.
STANDS = [-7.4, -10.3, 10.4]
# The magnets' places on a beam's top, in its own frame (CH10-handoff.md, "Base: final crane
# lifts"): on steel for 87 % of their .12 face, the load's middle between them.
POINTS = {"beam_near": [0, .05, .68], "beam_far": [0, .05, -.68]}
# Where the beams lie, as the layout's `workshop.chest_racks` has them: [middle, turn], the first to go first.
RACK = chest_racks.lies("CH-101")
# Crane loads: task -> (piece, title, its place in the rack).
CRANES = {"side_beam_1": (ROOT_UID, "First side beam", RACK[0]),
          "side_beam_2": ("CH-101__002", "Second side beam", RACK[1])}
# The milestone that says a piece the crane brought lies in its place: its keys hold it there.
CRANES_SET = "%s_set"
assert list(CRANES) == chest_racks.TRIPS["CH-101"]
# Solids, as [x0, x1, y0, y1, z0, z1] in a piece's own frame, open where the lift's keys come up
# through it, so the crane's sweep and the hand pass them and stop at a piece set down askew.
# An underside stands 2 mm clear of what it lies on.
BEAM = [[x0, x1, -.048, .05, z0, z1] for x0, x1, z0, z1 in
        [[-.17, .04, -.75, .75], [.15, .17, -.75, .75], [.04, .15, .335, .75], [.04, .15, -.165, .165], [.04, .15, -.75, -.335]]]
KEY_BLOCK = [[-.075, .075, .045, .08, -.13, .13], [-.06, -.043, -.078, .045, -.085, .085], [.043, .06, -.078, .045, -.085, .085],
             [-.043, .043, -.078, .045, -.085, -.063], [-.043, .043, -.078, .045, .063, .085]]


def solid(boxes):
    return [dict(type="box", position=[round((b[k]+b[k+1])/2, 4) for k in (0, 2, 4)], size=[round(b[k+1]-b[k], 4) for k in (0, 2, 4)]) for b in boxes]


SOLIDS = {"ch-101": solid(BEAM), "ch-103": solid(KEY_BLOCK)}


def ride(task, command, **extra):
    return {"op": "operate", "machine": "service_crane", "command": command, "task": task, **extra,
            "completed_by": {"machine": "service_crane", "task": task, "phase": "released"}}


def trip(task, slot=None):
    arrived = {"machine": "service_crane", "task": task, "phase": "arrived"}
    land = ride(task, "ride_land", requires_state=arrived)
    if slot:
        land = {"op": "seat", "slot": slot, "task": task, "via": {"machine": "service_crane", "command": "ride_seat"},
                "requires_state": arrived, "completed_by": land["completed_by"]}
    return [ride(task, c) for c in ("ride_call", "ride_pickup", "ride_engage", "ride_carry")] + [land, ride(task, "ride_release")]


def document():
    chest = json.loads(PARTS.read_text())
    pages = [page for page in chest["order"] if page["sub"] == SUB and page["page"] in PAGES]
    assert [page["page"] for page in pages] == list(PAGES)
    items = {item["instance_id"]: item for item in chest["items"]}
    flown = {uid: task for task, (uid, _, _) in CRANES.items()}
    slots, manual, fitted, before = {}, [], [], []
    played = []
    for page in pages:
        rest = list(page["slots"])
        for title, count, *view in PAGES[page["page"]]:
            played.append((title, rest[:count], *view))
            del rest[:count]
        assert not rest, page["page"]
    for title, shown, goal, direction, up in played:
        wanted, objectives = [], []
        for uid in shown:
            kind = items[uid]["kind"]
            slot = {"accepts": kind, "label": chest["parts"][kind]["title"], "pose_source": uid, "requires": list(before)}
            if uid in flown and uid != ROOT_UID:
                slot.update(support_required=True, source_supports=[RIGGING], undo_requires_support=RIGGING)
            if kind in AIMS:
                slot["target_offset"] = AIMS[kind]
            slots[uid] = slot
            if uid in flown:
                objectives += trip(flown[uid], None if uid == ROOT_UID else uid)
            elif objectives and objectives[-1]["op"] == "fit":
                objectives[-1]["slots"].append(uid)
            else:
                objectives.append({"op": "fit", "slots": [uid]})
            if uid != ROOT_UID:
                wanted.append(uid)
        assert len([uid for uid in shown if uid in flown]) < 2, title
        manual.append({"title": title, "goal": goal, "slots": wanted, "view": "components", "objectives": objectives,
                       **({"machine_scope": {"service_crane": {"task": flown[shown[0]]}},
                           "completed_by": {"all": [{"machine": "service_crane", "task": flown[shown[0]], "phase": "released"}]}} if shown[0] in flown else {}),
                       "diagram_views": [{"title": title, "sources": list(shown), "context": list(fitted), "offsets": {},
                                          "direction": direction, "up": up, "context_padding": .08}]})
        fitted += shown
        before = shown
    used = list(slots)
    kinds = sorted({items[uid]["kind"] for uid in used})
    definition = {"title": "Chest base", "root_slot": ROOT_UID, "frame_source": ROOT_UID, "carry_class": "equipment",
                  "milestones": {"ready": used, "beams": pages[0]["slots"], **{CRANES_SET % task: [uid] for uid, task in flown.items()}},
                  "work_locations": ["support"], "render_groups": True, "slots": slots, "manual": manual}
    cranes = []
    for task, (uid, title, (at, turn)) in CRANES.items():
        seat = [round(a + b, 4) for a, b in zip(chest["sources"][uid]["position"], STANDS)]
        cranes.append({"task": task, "title": title, "load_uid": BUILD if uid == ROOT_UID else uid, "owner": BUILD,
                       "slot": "" if uid == ROOT_UID else uid, "secured": "" if uid == ROOT_UID else CRANES_SET % task, "support": RACKS[task], "position": at, "rotation": [0, turn, 0],
                       "seat": seat, "seat_rotation": [0, 0 if uid == ROOT_UID else 180, 0], "points": POINTS})
    second = "CH-101__002"
    return {"version": 1, "about": "Generated by tools/author_chest_build.py from chest-parts.json.",
            "parts": {kind: dict(chest["parts"][kind], **({"collision_shapes": SOLIDS[kind]} if kind in SOLIDS else {})) for kind in kinds}, "assemblies": {BUILD: definition},
            "items": [dict(items[uid], location="support:" + RACKS["side_beam_2"] if uid == second else "bin") for uid in used],
            "sources": {uid: chest["sources"][uid] for uid in used},
            "supports": {PASSED: {"assemblies": [BUILD], "assembly_ids": [BUILD], "kept_out": "passed_over"}, LIFT: {"assemblies": [BUILD], "assembly_ids": [BUILD]},
                         RACKS["side_beam_1"]: {"assemblies": [BUILD], "assembly_ids": [BUILD]},
                         RACKS["side_beam_2"]: {"parts": ["ch-101"], "item_ids": [second]}},
            "crane_rigging": {"assemblies": [BUILD], "assembly_ids": [BUILD], "parts": ["ch-101"], "item_ids": [second]},
            "crane_parts": {second: {"owner": BUILD, "slot": second, "support": RACKS["side_beam_2"], "stock_position": RACK[1][0], "delivery_support": RIGGING}},
            "cranes": cranes,
            # The crane carries it whole, as it does the chest and the core: a parent, not a bench build.
            "parents": [{"id": BUILD, "definition": BUILD, "label": "Chest base", "base": ROOT_UID, "location": "support:" + RACKS["side_beam_1"],
                         "home": RACK[0][0], "home_rotation_degrees": [0, RACK[0][1], 0]}]}


def chapters(doc):
    lines = CHAPTERS.read_text().split("\n")
    at = next((i for i, line in enumerate(lines) if line.lstrip().startswith('{"id": "%s"' % BUILD)), None)
    if at is not None:
        del lines[at:at + 2]
    at = next(i for i, line in enumerate(lines) if line.lstrip().startswith('{"id": "core_shell"'))
    steps = [[BUILD, i] for i in range(len(doc["assemblies"][BUILD]["manual"]))]
    lines[at:at] = ['    {"id": "%s", "title": "Chest base", "after": ["chest"],' % BUILD, '     "steps": ' + json.dumps(steps) + "},"]
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    doc = document()
    files = {OUT: text(doc), CHAPTERS: chapters(doc)}
    if args.check:
        stale = [path.name for path, raw in files.items() if not path.exists() or path.read_text() != raw]
        assert not stale, "Regenerate with author_chest_build.py: " + ", ".join(stale)
    else:
        for path, raw in files.items():
            path.write_text(raw)
    print("CHEST_BUILD", len(doc["items"]), "pieces", "OK" if args.check else "written")


if __name__ == "__main__":
    main()
