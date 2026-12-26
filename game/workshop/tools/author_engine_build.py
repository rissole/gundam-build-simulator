#!/usr/bin/env python3
"""The calf engine's build on the workbench: assets/leg-engine/engine-build.json and its manual chapter.

    python3 game/workshop/tools/author_engine_build.py [--check]

Reads engine-parts.json (author_leg_engine.py: pieces, poses, the design's page order) and writes the
definition `leg_engine` as far as PAGES goes, its slots, manual pages, sources and build, and the
`leg_engine` chapter of manual-chapters.json, the last one. scripts/workshop_content.gd `_apply_core`
loads it. The engine hangs on a workbench's long hold, the bell's end to the player and
the hand knob's side up; TURN swings it half round for the pages worked on its head.
"""
import argparse
import json
import math
from pathlib import Path

from author_core_build import text

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
PARTS = ASSETS / "leg-engine" / "engine-parts.json"
OUT = ASSETS / "leg-engine" / "engine-build.json"
CHAPTERS = ASSETS / "manual-chapters.json"
E, CHAPTER, TITLE = "leg_engine", "leg_engine", "Calf engine"
# Both engines of the calf can be built; the chapter goes through the first. Their bulkheads lean
# side by side on the shelf, this far from its middle: the chapter follows the one the player takes.
BUILDS, ASIDE = {"leg_engine_1": "A", "leg_engine_2": "B"}, .33
ROOT_SLOT = "LG-601__EA001"

# The finished engine's middle along its axis, in the design's frame: it hangs on the hold's middle.
MIDDLE = .187
BELL, HEAD = dict(direction=[.45, 1, -.5], up=[0, 0, -1]), dict(direction=[.45, -1, -.5], up=[0, 0, -1])

# page -> (goal, the end it is worked from). The pages after these are not playable yet.
PAGES = {
    "e1": ("Bolt the rod guide into the bulkhead, then press both guide bushes into the guide.", BELL),
    "e2": ("Lay the three round seals in their grooves, then bolt the injector ring and the inner wall over the seals.", BELL),
    "e3": ("Screw the eighteen injectors into the injector ring.", BELL),
    "t1": ("Turn the engine half round. Slide the throttle rod through both bushes, then lock the yoke on the rod with the spring ring.", HEAD),
    "t2": ("Bolt both crank stands down, then drive a pin into each stand.", HEAD),
    "t3": ("Pin the connecting rod to the throttle rod, lay the crankshaft in the stands and slide a bearing onto each end.", HEAD),
    "t4": ("Screw down both bearing caps and the connecting rod cap, then screw the hand knob onto the crankshaft.", HEAD),
    "t5": ("Turn the hand knob to its stop to draw the throttle rod back, then turn it shut again.", HEAD),
    "t6": ("Lay a seal for each metering valve, screw both valves down over the seals, then press a needle sleeve into each valve.", HEAD),
    "t7": ("Screw a needle through each valve into the yoke, then close each valve with its plug.", HEAD),
}
# Where a page's pieces go in another order than the design lists them, by number: a sleeve is
# pressed in from the open end of a valve that already stands.
ORDER = {"t6": ["OR-024", "LG-616", "H-08140", "LG-617"]}
# A page worked on a machine (scripts/engine_crank.gd MOVES): its moves in order, and what its picture shows.
MOVES = {"t5": ("open", "shut")}
SHOWN = {"t5": ["LG-615", "LG-612", "LG-610", "LG-607", "LG-608", "LG-614"]}
# What has to be on before a piece: numbers mean every copy, "~number" the nearest copy only,
# "<" the copy before it. Only what the metal asks for; the pages give the order to read.
NEEDS = {
    "LG-602": [ROOT_SLOT], "H-10025": ["LG-602"], "LG-603": ["LG-602", "<"],
    "OR-412": [ROOT_SLOT], "OR-470": [ROOT_SLOT], "OR-536": [ROOT_SLOT],
    "LG-604": ["OR-412", "OR-470", "OR-536"], "LG-605": ["LG-604"], "H-10050": ["LG-605"], "LG-606": ["H-10050"],
    "LG-607": ["H-10025", "LG-603"], "LG-608": ["LG-607"], "R-44": ["LG-608"],
    "LG-609": ["R-44"], "W-10": ["~LG-609"], "H-10030": ["~W-10"], "D-06018": ["~LG-609"],
    "LG-610": ["R-44"], "LG-611": ["LG-610"], "R-12": ["LG-611"], "LG-612": ["H-10030", "LG-610"], "B-20042": ["LG-612"],
    "LG-613": ["~B-20042"], "H-08030": ["~LG-613"], "LG-614": ["LG-612"], "LG-615": ["H-08030", "D-06018"],
    "H-08025": ["LG-614"], "H-08025__EA003": ["LG-615"],
    "OR-024": [ROOT_SLOT], "LG-616": ["~OR-024", "R-44"], "H-08140": ["~LG-616"], "LG-617": ["~LG-616"],
    "LG-618": ["~LG-617"], "LG-619": ["~LG-618"],
}
# Where to aim at a piece whose middle is a hole or behind something, in the design's frame (Godot axes), metres.
AIM = {
    "OR-412": [0, -.111, -.206], "OR-470": [0, -.111, -.235], "OR-536": [0, -.111, -.268],
    "LG-604": [0, -.084, -.23], "LG-605": [0, .054, -.2], "LG-607": [0, -.19, 0], "LG-611": [0, -.207, -.021],
}


def document():
    parts = json.loads(PARTS.read_text())
    order = [page for page in parts["order"] if page["page"] in PAGES]
    assert [p["page"] for p in order] == [p["page"] for p in parts["order"]][:len(order)] == list(PAGES), "the pages are the design's first ones"
    for page in order: page["slots"] = sorted(page["slots"], key=lambda uid: ORDER.get(page["page"], [uid.split("__")[0]]).index(uid.split("__")[0]))
    used = [uid for page in order for uid in page["slots"]]
    kind = {item["instance_id"]: item["kind"] for item in parts["items"]}
    family = lambda uid: uid.split("__")[0]  # noqa: E731
    copies = {}
    for uid in used: copies.setdefault(family(uid), []).append(uid)
    base = {}
    for name in ("leg-prototype-definitions.json", "pitch-actuator-definitions.json", "chest/chest-parts.json"): base.update(json.loads((ASSETS / name).read_text())["parts"])
    label = lambda uid: (parts["parts"].get(kind[uid]) or base[kind[uid]])["title"]  # noqa: E731
    place = lambda uid: parts["sources"][uid]["position"]  # noqa: E731
    origin = place(ROOT_SLOT)                         # the build's own frame is the bulkhead's
    hold = dict(rotation_degrees=[180, 0, 0], position=[0, round(MIDDLE - origin[1], 4), 0])

    def needs(uid):
        out = []
        for need in NEEDS.get(uid) or NEEDS[family(uid)]:
            if need == "<": out += copies[family(uid)][:copies[family(uid)].index(uid)][-1:]
            elif need.startswith("~"): out.append(min(copies[need[1:]], key=lambda other: math.dist(place(other), place(uid))))
            else: out += [need] if need in used else copies[need]
        return out

    slots, throttle = {}, dict(parts["throttle"])     # the crank's own numbers, in the build's frame
    for point in ("shaft", "pin"): throttle[point] = [round(a - b, 4) for a, b in zip(throttle[point], origin)]
    for group in ("crank", "rod", "slide"): throttle[group] = [uid for uid in throttle[group] if uid in used]
    throttle["knob"] = [uid for uid in throttle["crank"] if family(uid) in ("LG-615", "H-08025")]
    moving = throttle["crank"] + throttle["rod"] + throttle["slide"]
    for uid in used:
        if uid == ROOT_SLOT:
            slots[uid] = dict(requires=[], accepts=kind[uid], pose_source=uid, label=label(uid), collision_shapes=parts["solids"][family(uid)]); continue
        slots[uid] = dict(requires=needs(uid), accepts=kind[uid], pose_source=uid, label=label(uid))
        slots[uid].update(dict(render="separate") if uid in moving else dict(merge_group="engine"))
        if family(uid) in parts["solids"]: slots[uid]["collision_shapes"] = parts["solids"][family(uid)]
        if uid in AIM or family(uid) in AIM: slots[uid]["target"] = [round(a - b, 4) for a, b in zip(AIM.get(uid) or AIM[family(uid)], origin)]
    pages, fitted = [], [ROOT_SLOT]
    for page in order:
        goal, end = PAGES[page["page"]]; wanted = [uid for uid in page["slots"] if uid != ROOT_SLOT]; runs = []
        for uid in wanted:                            # one objective for each run of the same part
            if runs and kind[runs[-1][-1]] == kind[uid]: runs[-1].append(uid)
            else: runs.append([uid])
        does = [dict(op="fit", slots=run) for run in runs]
        does += [dict(op="operate", machine="engine_crank", command=move, completed_by=dict(machine="engine_crank", owner="@self", turned=move)) for move in MOVES.get(page["page"], ())]
        shown = wanted or [uid for uid in fitted if family(uid) in SHOWN[page["page"]]]
        pages.append(dict(title=page["title"], goal=goal, slots=wanted, view="components", objectives=does,
                          diagram_views=[dict(title=page["title"], sources=shown, context=[uid for uid in fitted if uid not in shown], offsets={}, context_padding=.08, **end)]))
        fitted += wanted
    definition = dict(title=TITLE, carry_class="two_hand", interaction="components", root_slot=ROOT_SLOT, frame_source=ROOT_SLOT, work_locations=["station"],
                      milestones=dict(ready=used), bench_span=True, station_hold=hold, crank=throttle, render_groups=True, handling=dict(distance=1.1), slots=slots, manual=pages)
    return dict(version=1, about="Generated by tools/author_engine_build.py from engine-parts.json.",
                parts={k: parts["parts"][k] for k in sorted({kind[u] for u in used}) if k in parts["parts"]}, assemblies={E: definition},
                items=[dict(item, location="bin") for item in parts["items"] if item["instance_id"].replace("__EB", "__EA") in used], sources={uid: parts["sources"][uid] for uid in used},
                supports={}, builds=[dict(id=build, definition=E, label=TITLE, base=ROOT_SLOT.replace("__EA", "__E" + which), home=[0, 0, 0], home_rotation_degrees=[0, 0, 0],
                             home_shelf=True, home_aside=ASIDE * (1 if which == "B" else -1)) for build, which in BUILDS.items()])


def chapters(doc):
    """manual-chapters.json with the engine's chapter as its last."""
    lines = CHAPTERS.read_text().split("\n")
    for at, line in enumerate(lines):
        if line.lstrip().startswith('{"id": "%s"' % CHAPTER):
            del lines[at:at + 2]; lines[at - 1] = lines[at - 1].rstrip(","); break
    last = next(i for i, line in enumerate(lines) if line.startswith("  ]"))       # the end of `chapters`
    previous = json.loads("".join(lines[last - 2:last]))["id"]
    lines[last - 1] += ","
    lines[last:last] = ['    {"id": "%s", "title": "%s", "after": ["%s"], "twins": %s,' % (CHAPTER, TITLE, previous, json.dumps(list(BUILDS))), '     "steps": ' + json.dumps([["leg_engine_1", i] for i in range(len(doc["assemblies"][E]["manual"]))]) + "}"]
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__); parser.add_argument("--check", action="store_true"); check = parser.parse_args().check
    doc = document(); files = {OUT: text(doc), CHAPTERS: chapters(doc)}
    json.loads(files[CHAPTERS])
    if check:
        stale = [path.name for path, raw in files.items() if not path.exists() or path.read_text() != raw]
        assert not stale, "Regenerate with author_engine_build.py: " + ", ".join(stale)
    else:
        for path, raw in files.items(): path.write_text(raw)
    print("ENGINE_BUILD", len(doc["items"]), "pieces on", len(doc["assemblies"][E]["manual"]), "pages", "OK" if check else "written")


if __name__ == "__main__":
    main()
