#!/usr/bin/env python3
"""The calf engine's build on the workbench: assets/leg-engine/engine-build.json and its manual chapter.

    python3 game/workshop/tools/author_engine_build.py [--check]

Reads engine-parts.json (author_leg_engine.py: pieces, poses, the design's page order) and writes the
definition `leg_engine` and those of its sub-assemblies (SUBS: what is put together on a stand of
another bench and set in whole), their slots, manual pages, sources and builds, and the `leg_engine`
chapter of manual-chapters.json, in the left leg's build (author_engine_fit.py). scripts/workshop_content.gd `_apply_core` loads it. The
engine hangs on a workbench's long hold, the bell's end to the player and the hand knob's side up;
TURN swings it half round for the pages worked on its head.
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
# One engine starts loose, the other fully assembled on its stand.
ENGINES = {"1": "A", "2": "B"}
ROOT_SLOT = "LG-601__EA001"
# The finished engine's middle along its axis, in the design's frame: it hangs on the hold's middle.
MIDDLE = .187
# How a build hangs, by where its axis goes: the bell's end to the player (knob's side up), the narrow
# end to the player, or along the bench.
FACING, AWAY, ALONG = [180, 0, 0], [0, 180, 0], [180, 0, -90]
# slot -> the sub-assembly set in there: its root, how it hangs (and its middle), how far aside on the shelf.
SUBS = {
    "plug": dict(title="Plug", root="LG-621__EA001", hold=ALONG, middle=.0605, aside=.24),
    "chamber": dict(title="Chamber", root="LG-628__EA001", hold=ALONG, middle=.0168, aside=.37),
    "bell": dict(title="Bell", root="LG-642__EA001", hold=AWAY, middle=.413, aside=.39),
}
# A page of the design that puts something together loose first: that is a page of its own before it,
# (its id, title, the sub-assembly, its numbers); the design's page then sets the sub-assembly in.
FIRST = {"e4": ("p1", "Plug rings", "plug", ["LG-621", "LG-622"]), "e7": ("c1", "Chamber seal", "chamber", ["LG-628", "OR-590"])}
WHOLE = {"e10": "bell"}                               # built on the design's own pages, set in on this one
SUB_PAGES = {"p1": "plug", "c1": "chamber", "b1": "bell", "b2": "bell", "b3": "bell"}
BELL, HEAD, SIDE = dict(direction=[.45, 1, -.5], up=[0, 0, -1]), dict(direction=[.45, -1, -.5], up=[0, 0, -1]), dict(direction=[-1, -.35, -.4], up=[0, 0, -1])

# page -> (goal, the end it is worked from).
PAGES = {
    "e1": ("On Workbench 2, fit the rod guide to the bulkhead, press in both guide bushes, then bolt down the guide.", BELL),
    "e2": ("Lay the three round seals in their grooves, then bolt the injector ring and the inner wall over the seals.", BELL),
    "e3": ("Screw the eighteen injectors into the injector ring.", BELL),
    "t1": ("Turn the engine until the injectors face away. Slide the throttle rod through both bushes, then lock the yoke on the rod with the spring ring.", HEAD),
    "t2": ("Bolt both crank stands down, then drive a pin into each stand.", HEAD),
    "t3": ("Pin the connecting rod to the throttle rod, lay the crankshaft in the stands and slide a bearing onto each end.", HEAD),
    "t4": ("Screw down both bearing caps and the connecting rod cap, then screw the hand knob onto the crankshaft.", HEAD),
    "t5": ("Turn the hand knob to its stop to draw the throttle rod back, then turn it shut again.", HEAD),
    "t6": ("Lay a seal for each metering valve, screw both valves down over the seals, then press a needle sleeve into each valve.", HEAD),
    "t7": ("Screw a needle through each valve into the yoke, then close each valve with its plug.", HEAD),
    "p1": ("Hang the plug on another workbench and spring both plug rings into its grooves.", SIDE),
    "e4": ("Turn the engine until the injectors face you. Stand the spring round the rod guide, set the plug over it and pull the plug down with the big nut.", BELL),
    "e5": ("Set the plug face on the plug, screw its eight bolts down, then snap the nose cap in.", BELL),
    "e6": ("Bring all twelve carbon bricks on the parts trolley. Stand the bricks round the injectors, fit the hoop and lay the throat ring on top.", BELL),
    "c1": ("Hang the chamber on another workbench and lay the round seal in the groove at its end.", SIDE),
    "e7": ("Set the chamber over the bricks. Turn the engine side on, then tilt the engine to drive in all twelve pins.", BELL),
    "e8": ("Tilt the engine until the hand knob is on top. Turn the hand knob to open the throat, then let go to close the throat.", dict(direction=[-1, .35, -.5], up=[0, 0, -1])),
    "e9": ("Turn the chamber's open end towards you and slide the retaining ring onto the chamber.", BELL),
    "b1": ("Hang the bronze liner on another workbench and wrap both heat blankets round it.", SIDE),
    "b2": ("Close the two bell shells round the blankets.", SIDE),
    "b3": ("Bolt the front collar band round the bell, then the rear one.", SIDE),
    "e10": ("Lay the joint ring in the chamber, set the bell on it, then bolt both clamp halves round the joint.", BELL),
    "e11": ("Turn the engine until the crank faces you. Spring the belt wire into the chamber's groove, then push the belt on over it.", HEAD),
    "e12": ("Slide the throttle motor onto the free end of the crank and screw it down.", HEAD),
    "e13": ("Screw in both igniters, the igniter box and the contact post, then plug the loom into all of them.", HEAD),
    "e14": ("Screw in the six cover posts, lay the round seal, then bolt the head cover to the posts.", HEAD),
    "e15": ("Push a sealed feed pipe into each valve and the contact plug onto its post, then bolt the valve block over them.", HEAD),
}
# Where a page's pieces go in another order than the design lists them, by number. t6: a sleeve is
# pressed in from the open end of a valve that already stands.
ORDER = {"t6": ["OR-024", "LG-616", "H-08140", "LG-617"]}
FRONT_BAND = ("LG-455-A", "W-12__EA001", "W-12__EA002", "H-12030__EA001", "H-12030__EA002")
# A page worked on a machine (scripts/engine_crank.gd MOVES): its moves in order, and what its picture shows.
MOVES = {"t5": ("open", "shut"), "e8": ("throttle", "let_go")}
SHOWN = {"t5": ["LG-615", "LG-612", "LG-610", "LG-607", "LG-608", "LG-614"], "e8": ["LG-615", "LG-612", "LG-621", "LG-623", "LG-624", "LG-628"]}
# What has to be on before a piece: numbers mean every copy, "~number" the nearest copy only,
# "<" the copy before it, a slot of SUBS its sub-assembly. Only what the metal asks for; the pages
# give the order to read. A single piece's own line goes before its number's.
NEEDS = {
    "LG-602": [ROOT_SLOT], "H-10025": ["LG-602"], "LG-603": ["LG-602", "<"],
    "OR-412": [ROOT_SLOT], "OR-470": [ROOT_SLOT], "OR-536": [ROOT_SLOT],
    "LG-604": ["OR-412", "OR-470", "OR-536"], "LG-605": ["LG-604"], "H-10050": ["LG-605"], "LG-606": ["H-10050"],
    "LG-607": ["H-10025", "LG-603"], "LG-608": ["LG-607"], "R-44": ["LG-608"],
    "LG-609": ["R-44"], "W-10": ["~LG-609"], "H-10030": ["~W-10"], "D-06018": ["~LG-609"],
    "LG-610": ["R-44"], "LG-611": ["LG-610"], "R-12": ["LG-611"], "LG-612": ["H-10030", "LG-610"], "B-20042": ["LG-612"],
    "LG-613": ["~B-20042"], "H-08030": ["~LG-613"], "LG-614": ["LG-612"], "LG-615": ["H-08030", "D-06018"],
    # The knob screw puts the crank to work. First retain both ends of the connecting rod.
    "H-08025": ["LG-614"], "H-08025__EA003": ["LG-615", "R-12", "H-08025__EA001", "H-08025__EA002"],
    "OR-024": [ROOT_SLOT], "LG-616": ["~OR-024", "R-44"], "H-08140": ["~LG-616"], "LG-617": ["~LG-616"],
    "LG-618": ["~LG-617"], "LG-619": ["~LG-618"],
    # The crank holds the rod while the nut pulls. The throat ring is narrower than the plug's face.
    "LG-622": ["LG-621"], "LG-620": ["H-10025", "LG-607"], "plug": ["LG-620", "H-10050"], "N-36": ["plug", "H-08025__EA003"],
    "LG-623": ["N-36"], "H-24050": ["LG-623"], "LG-624": ["LG-623"],
    "LG-625": ["H-10050"], "LG-626": ["LG-625"], "LG-627": ["LG-626", "LG-606", "LG-623"],
    "OR-590": ["LG-628"], "chamber": ["LG-627"], "D-12025": ["chamber"], "LG-441": ["chamber"],
    "LG-643": ["LG-642"], "LG-644": ["LG-643"], "LG-455-A": ["LG-644"], "LG-455-B": ["LG-644"],
    "W-12": ["LG-455-A"], "W-12__EA003": ["LG-455-B"], "W-12__EA004": ["LG-455-B"], "H-12030": ["~W-12"],
    # The retaining ring doesn't go over the bell.
    "LG-645": ["chamber"], "bell": ["LG-645", "LG-441"], "LG-453": ["bell"], "W-12__EA005": ["LG-453"], "W-12__EA006": ["LG-453"], "H-12040": ["~W-12"],
    "LG-631": ["D-12025"], "LG-629": ["LG-631"],
    "LG-630": ["H-08030"], "H-08025__EA004": ["LG-630"], "H-08025__EA005": ["LG-630"],
    "LG-632": ["LG-604"], "LG-633": [ROOT_SLOT], "H-06016": ["LG-633"], "LG-634": [ROOT_SLOT], "H-06050": ["LG-634"],
    "LG-635": ["LG-630", "LG-632", "LG-633", "LG-634"],
    "LG-638": [ROOT_SLOT], "OR-374": [ROOT_SLOT], "LG-639": ["D-12025", "LG-638", "OR-374", "LG-635", "LG-619", "H-08025", "H-08140", "H-06016", "H-06050"], "H-16040": ["LG-639"],
    "OR-026": ["LG-639"], "LG-640": ["~OR-026"], "OR-026__EA003": ["~LG-640"], "OR-026__EA004": ["~LG-640"], "LG-641": ["LG-639"],
    "LG-454": ["OR-026", "LG-641", "H-16040"], "W-12__EA007": ["LG-454"], "W-12__EA008": ["LG-454"], "W-12__EA009": ["LG-454"], "W-12__EA010": ["LG-454"],
}
# Where to aim at a piece whose middle is a hole or behind something, in the design's frame (Godot axes), metres.
AIM = {
    "OR-412": [0, -.111, -.206], "OR-470": [0, -.111, -.235], "OR-536": [0, -.111, -.268],
    "LG-604": [0, -.084, -.23], "LG-605": [0, .054, -.2], "LG-607": [0, -.19, 0], "LG-611": [0, -.207, -.021],
    "LG-620": [0, .07, -.0665], "LG-626": [0, .06, -.287], "OR-590": [-.298, -.096, 0], "LG-441": [0, .1, -.38], "LG-645": [0, .126, -.202],
    "LG-455-B__EA001": [0, .612, -.375],
    "LG-631": [.314, -.04, 0], "LG-629": [.319, -.055, 0],
    "LG-641": [0, -.215, -.262],
    "plug": [.06, .08, 0], "chamber": [.25, .13, 0], "bell": [.24, .15, 0],
    "LG-622__EA001": [-.196, .028, 0], "LG-622__EA002": [-.196, .042, 0],
}


def family(uid): return uid.split("__")[0]


def rank(page):
    """The order of a page's pieces, as a sort key."""
    if page["page"] == "b3": return lambda uid: uid not in FRONT_BAND and family(uid) not in FRONT_BAND
    order = ORDER.get(page["page"])
    return lambda uid: order.index(family(uid)) if order else 0


def design_pages(parts):
    """The design's pages as far as PAGES goes, what is put together first on a page of its own."""
    out = []
    for page in parts["order"]:
        page = dict(page, slots=sorted(page["slots"], key=rank(page)))
        if page["page"] in FIRST:
            uid, title, sub, numbers = FIRST[page["page"]]
            out.append(dict(page=uid, title=title, slots=sorted((u for u in page["slots"] if family(u) in numbers), key=lambda u: numbers.index(family(u)))))
            at = next(i for i, u in enumerate(page["slots"]) if family(u) in numbers)
            left = [u for u in page["slots"] if family(u) not in numbers]
            page["slots"] = left[:at] + [sub] + left[at:]
        elif page["page"] in WHOLE: page["slots"] = page["slots"][:1] + [WHOLE[page["page"]]] + page["slots"][1:]
        out.append(page)
    out = [page for page in out if page["page"] in PAGES]
    assert [page["page"] for page in out] == list(PAGES), "the pages are the design's first ones"
    return out


def document():
    parts = json.loads(PARTS.read_text())
    order = design_pages(parts)
    kind = {item["instance_id"]: item["kind"] for item in parts["items"]}
    base = {}
    for name in ("leg-prototype-definitions.json", "pitch-actuator-definitions.json", "chest/chest-parts.json"): base.update(json.loads((ASSETS / name).read_text())["parts"])
    label = lambda uid: (parts["parts"].get(kind[uid]) or base[kind[uid]])["title"]  # noqa: E731
    place = lambda uid: parts["sources"][uid]["position"]  # noqa: E731
    inside = {sub: [] for sub in SUBS}                # a sub-assembly's pieces, for the engine's pictures
    definitions, pieces = {}, []
    owner_of = lambda page: SUB_PAGES.get(page["page"], "")  # noqa: E731
    for owner in ("", *SUBS):                         # "" is the engine itself
        own = [page for page in order if owner_of(page) == owner]
        if not own: continue
        root = SUBS[owner]["root"] if owner else ROOT_SLOT
        used = [uid for page in own for uid in page["slots"]]
        assert used[0] == root, (owner, used[0])
        if owner: inside[owner] = used
        copies = {}
        for uid in used:
            if uid not in SUBS: copies.setdefault(family(uid), []).append(uid)
        origin = place(root)                          # a build's own frame is its first piece's

        def needs(uid):
            out = []
            for need in NEEDS.get(uid) or NEEDS[family(uid)]:
                if need == "<": out += copies[family(uid)][:copies[family(uid)].index(uid)][-1:]
                elif need.startswith("~"): out.append(min(copies[need[1:]], key=lambda other: math.dist(place(other), place(uid))))
                else: out += [need] if need in used else copies[need]
            return [need for need in out if need != uid]

        slots = {}
        throttle = dict(parts["throttle"])            # the crank's own numbers, in the build's frame
        for point in ("shaft", "pin"): throttle[point] = [round(a - b, 4) for a, b in zip(throttle[point], origin)]
        for group in ("crank", "rod", "slide"): throttle[group] = [uid for uid in throttle[group] if uid in used]
        throttle["slide"] += [sub for sub in ("plug",) if sub in used]
        throttle["knob"] = [uid for uid in throttle["crank"] if family(uid) in ("LG-615", "H-08025")]
        if not owner:
            throttle["linkage"] = throttle["rod"] + copies["LG-611"] + copies["R-12"]
            throttle["throat"] = copies["LG-627"] + ["chamber"] + copies["D-12025"]
        for name, number in (("nut", "N-36"), ("cover", "LG-639")): throttle.update({name: copies[number][0]} if number in copies else {})
        moving = throttle["crank"] + throttle["rod"] + throttle["slide"]
        for uid in used:
            if uid in SUBS:
                slots[uid] = dict(requires=needs(uid), assembly=E + "_" + uid, milestone="ready", label=SUBS[uid]["title"],
                                  snap_position=[round(a - b, 4) for a, b in zip(place(SUBS[uid]["root"]), origin)], snap_rotation_degrees=[0, 0, 0])
            elif uid == root:
                slots[uid] = dict(requires=[], accepts=kind[uid], pose_source=uid, label=label(uid), collision_shapes=parts["solids"][family(uid)]); continue
            else:
                slots[uid] = dict(requires=needs(uid), accepts=kind[uid], pose_source=uid, label=label(uid))
                slots[uid].update(dict(render="separate") if uid in moving else dict(merge_group="engine"))
                if family(uid) in parts["solids"]: slots[uid]["collision_shapes"] = parts["solids"][family(uid)]
            aim = AIM.get(uid) or AIM.get(family(uid))
            if aim: slots[uid]["target"] = [round(a - b, 4) for a, b in zip(aim, origin)]
        pieces += [uid for uid in used if uid not in SUBS]
        hold, middle = (SUBS[owner]["hold"], SUBS[owner]["middle"]) if owner else (FACING, MIDDLE)
        reach = round(middle - origin[1], 4)
        definitions[E + "_" + owner if owner else E] = dict(
            title=SUBS[owner]["title"] if owner else TITLE, carry_class="two_hand", interaction="components", root_slot=root, frame_source=root, work_locations=["station"],
            milestones=dict(ready=used), **({} if owner else dict(bench_span=True, only_station="bench_2_span", crane_when_ready=True)),
            station_hold=dict(rotation_degrees=hold, position=[v + 0.0 for v in {str(FACING): [0, reach, 0], str(AWAY): [0, -reach, 0], str(ALONG): [-reach, 0, 0]}[str(hold)]]),
            **({} if owner else dict(crank=throttle)), render_groups=True, handling=dict(distance=1.1), slots=slots, manual=[])
    fitted = {owner: [definition["root_slot"]] for owner, definition in definitions.items()}
    steps = []
    for page in order:
        owner = E + ("_" + owner_of(page) if owner_of(page) else "")
        definition, on = definitions[owner], fitted[owner]
        goal, end = PAGES[page["page"]]; wanted = [uid for uid in page["slots"] if uid != definition["root_slot"]]; does = []
        for uid in wanted:                            # one objective for each run of the same part
            if uid in SUBS: does.append(dict(op="seat", slot=uid))
            elif does and does[-1]["op"] == "fit" and kind[does[-1]["slots"][-1]] == kind[uid]: does[-1]["slots"].append(uid)
            else: does.append(dict(op="fit", slots=[uid]))
        does += [dict(op="operate", machine="engine_crank", command=move, completed_by=dict(machine="engine_crank", owner="@self", turned=move)) for move in MOVES.get(page["page"], ())]
        if page["page"] == "e15":
            does.append(dict(op="operate", machine="engine_crank", command="index", completed_by=dict(machine="engine_crank", owner="@self", turned="index")))
        drawn = [piece for uid in wanted for piece in inside.get(uid, [uid])]
        shown = drawn or [uid for uid in on if family(uid) in SHOWN[page["page"]]]
        steps.append([owner, len(definition["manual"])])
        definition["manual"].append(dict(title=page["title"], goal=goal, slots=wanted, view="components", objectives=does,
                                         diagram_views=[dict(title=page["title"], sources=shown, context=[uid for uid in on if uid not in shown], offsets={}, context_padding=.08, **end)]))
        on += drawn
    builds = [dict(id=f"{owner}_{engine}", definition=owner, label=definition["title"], base=definition["root_slot"].replace("__EA", "__E" + which), home=[0, 0, 0], home_rotation_degrees=[0, 0, 0],
                   home_shelf=True, home_aside=aside * (1 if which == "B" else -1))
              for (owner, definition), aside in zip(definitions.items(), [.33] + [SUBS[owner.removeprefix(E + "_")]["aside"] for owner in definitions if owner != E]) for engine, which in ENGINES.items()]
    for build in builds:
        if build["id"].endswith("_1"):
            build["home_aside"] = 0
            continue
        # Initial stock, not manual history. Preserve the design's physical EB serials
        # while the slot keeps its EA mesh and pose, as for any compatible copy.
        build.pop("home_shelf")
        build.pop("home_aside")
        d = definitions[build["definition"]]
        build["prepared"] = {sid: slot["assembly"] + "_2" if "assembly" in slot else sid.replace("__EA", "__EB")
                             for sid, slot in d["slots"].items() if sid != d["root_slot"]}
        if build["definition"] == E:
            build["location"] = "support:engine_stand"
    return dict(version=1, about="Generated by tools/author_engine_build.py from engine-parts.json.",
                parts={k: parts["parts"][k] for k in sorted({kind[u] for u in pieces}) if k in parts["parts"]}, assemblies=definitions,
                items=[dict(item, location="bin") for item in parts["items"] if item["instance_id"].replace("__EB", "__EA") in pieces], sources={uid: parts["sources"][uid] for uid in pieces},
                supports=dict(engine_stand=dict(assemblies=[E], assembly_ids=["leg_engine_2"], place="the engine stand")), builds=builds), steps


def chapters(doc, steps):
    """manual-chapters.json with the engine's chapter; author_engine_fit.py puts it between the leg's two."""
    import author_engine_fit as fit
    lines = fit.one_chapter(CHAPTERS.read_text()).split("\n")
    for at, line in enumerate(lines):
        if line.lstrip().startswith('{"id": "%s"' % CHAPTER):
            del lines[at:at + 2]; break
    last = next(i for i, line in enumerate(lines) if line.startswith("  ]"))       # the end of `chapters`
    lines[last - 1] = lines[last - 1].rstrip(",") + ","
    lines[last:last] = ['    {"id": "%s", "title": "%s", "after": ["%s"],' % (CHAPTER, TITLE, fit.CHAPTER), '     "steps": ' + json.dumps([[owner + "_1", page] for owner, page in steps]) + "}"]
    return fit.two_chapters("\n".join(lines))


def main():
    parser = argparse.ArgumentParser(description=__doc__); parser.add_argument("--check", action="store_true"); check = parser.parse_args().check
    doc, steps = document(); files = {OUT: text(doc), CHAPTERS: chapters(doc, steps)}
    json.loads(files[CHAPTERS])
    if check:
        stale = [path.name for path, raw in files.items() if not path.exists() or path.read_text() != raw]
        assert not stale, "Regenerate with author_engine_build.py: " + ", ".join(stale)
    else:
        for path, raw in files.items(): path.write_text(raw)
    print("ENGINE_BUILD", len(doc["items"]), "pieces on", len(steps), "pages", "OK" if check else "written")


if __name__ == "__main__":
    main()
