#!/usr/bin/env python3
"""The power core's buildable pieces: the four coils, four leads and the earth cap.

Reads assets/power-core/core-parts.json and writes
assets/power-core/core-build.json (only the kinds, items, sources, definitions,
manual pages and builds of PLAYABLE; scripts/workshop_content.gd
`_apply_core` loads it) and the `core_coils` chapter of manual-chapters.json.
--check asserts both files are as written. Design: design/torso/core/coil.md.
"""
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

PLAYABLE = ("core_coil", "core_lead", "core_cap")
PART_IDS = {"core_coil": "PC-130", "core_lead": "PC-131"}
# Wound by the winder, so a layer is one part that is undone back into stock.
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
WOUND_OF, WOUND_SOURCE = "PC-307__001", "PC-307__wound"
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
# Build -> label. The finished ones' homes are their places on the waiting rack and
# the loose parts' shelves are the hall's: core_storage.py says where, nothing here does.
LABELS = {**{"core_coil_%d" % n: "Coil %d" % n for n in range(1, 5)},
          **{"core_lead_%d" % n: "Lead %d" % n for n in range(1, 5)}, "core_cap": "Earth cap"}
# On a stand: a coil stands on its axis, rear end up; a lead or the cap is held
# upside down, its pins' inner ends up and its long side along the bench.
HOLD = {"core_coil": [0, 0, 0], "core_lead": [0, 90, -45], "core_cap": [0, 90, -45]}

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
# (definition, page title) -> (goal, view direction, view up).
PAGES = {
    ("core_coil", "Core tube"): ("Slide the rear cheek onto the core tube, then spring a cheek ring into the tube's groove.", REAR, [0, 1, 0]),
    ("core_coil", "Start bar"): ("Tilt the front end up, then fit the start bar, core sleeve, front cheek and second cheek ring.", FRONT, [0, 1, 0]),
    ("core_coil", "Inner layer"): ("Clip the inner winding onto the start bar, then hold TURN until twelve turns are on.", FRONT, [0, 1, 0]),
    ("core_coil", "Layer sleeve"): ("Spring the layer sleeve open and close it round the inner winding.", FRONT, [0, 1, 0]),
    ("core_coil", "Outer layer"): ("Hold TURN until twelve turns of the outer layer are on.", FRONT, [0, 1, 0]),
    ("core_coil", "Terminals"): ("Push the short and long terminals into the trough, then screw both terminals down.", REAR, [0, 1, 0]),
    ("core_coil", "Cover and shoe"): ("Snap on the terminal cover, then press the notch shoe into the notch.", REAR, [0, 1, 0]),
    ("core_coil", "Straps"): ("Hook the three coil straps over the rim and click each strap down.", FRONT, [0, 1, 0]),
    ("core_lead", "Lead bar"): ("Drop the lead bar and lead base into the lead jacket, then screw in both lead pins.", PINS, PINS_UP),
    ("core_lead", "Quarter-turn locks"): ("Push a wedge rod up through each lead pin, spin a lock knob onto each rod, then drag each knob a quarter turn to lock.", PINS, PINS_UP),
    ("core_cap", "Earth cap"): ("Lay the earth tongue in the cap body, pin the tongue down, fit the wedge rod and lock knob, then drag the knob a quarter turn to lock.", PINS, PINS_UP),
}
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


def manual(owner, definition):
    pages, fitted = [], [definition["root_slot"]]
    slots = definition["slots"]
    for page in definition["pages"]:
        title = page["title"]
        goal, direction, up = PAGES[(owner, title)]
        wanted = [sid for sid in page["slots"] if sid != definition["root_slot"]]
        # One objective for each run of the same part, in the order they go on.
        groups = []
        for sid in wanted:
            if groups and slots[groups[-1][-1]]["accepts"] == slots[sid]["accepts"]:
                groups[-1].append(sid)
            else:
                groups.append([sid])
        sources = [slots[sid]["pose_source"] for sid in wanted]
        context = [slots[sid]["pose_source"] for sid in fitted]
        objectives = [{"op": "fit", "slots": group} for group in groups]
        if (owner, title) in WINDER:
            command, proof = WINDER[(owner, title)]
            work = {"op": "operate", "machine": "coil_winder", "command": command,
                    "completed_by": dict({"machine": "coil_winder"}, **proof, owner="@self")}
            if command == "wind_outer":
                assert [slots[sid]["accepts"] for sid in wanted] == [OUTER]
                objectives = [dict(work, slots=wanted)]
            else:
                objectives.append(work)
        pages.append({"title": title, "goal": goal, "slots": wanted, "view": "components",
                      "objectives": objectives,
                      "diagram_views": [{"title": title, "sources": sources, "context": context, "offsets": {},
                                         "direction": direction, "up": up, "context_padding": .08}]})
        fitted += wanted
    return pages


def document():
    core = json.loads(PARTS.read_text())
    items = {item["instance_id"]: item for item in core["items"]}
    builds = {build["id"]: build for build in core["builds"] if build["definition"] in PLAYABLE}
    assert sorted(builds) == sorted(LABELS)

    used = [uid for owner in LABELS for uid in builds[owner]["seats"].values()]
    assert len(used) == len(set(used)) == 117
    records, sources = [], {}
    for uid in used:
        item = dict(items[uid], location="bin")
        if item["kind"] == "pc-307":
            item["source_id"] = REEL_SOURCE
        records.append(item)
        sources[uid] = core["sources"][uid]
    sources[REEL_SOURCE] = {"family": "PC-307", "reel": REEL, "position": [0, 0, 0], "quaternion": [0, 0, 0, 1]}
    sources[WOUND_SOURCE] = core["sources"][WOUND_OF]

    kinds = {}
    for kind in sorted({item["kind"] for item in records}):
        kinds[kind] = dict(core["parts"][kind])
    for item in records:
        kind, record = item["kind"], sources[item["source_id"]]
        if PIN_KINDS[0] <= kind <= PIN_KINDS[1]:
            path = ROOT / core["models"][record["model"]].removeprefix("res://")
            kinds[kind]["collision_shapes"] = [square_box(path, record["node"])]
    kinds["pc-307"]["collision_shapes"] = [{"type": "box", "position": [0, 0, 0], "size": [.48, .48, .101]}]

    assemblies = {}
    for owner in PLAYABLE:
        definition = core["assemblies"][owner]
        slots = {}
        for sid, slot in definition["slots"].items():
            kind = slot["accepts"]
            made = dict(slot, label=core["parts"][kind]["title"])
            if made["pose_source"] == WOUND_OF:
                made["pose_source"] = WOUND_SOURCE
            if sid in AIM:
                made["target_offset"] = AIM[sid]
            if kind in WINDING:
                made["undo_to"] = "bin"
            if kind == OUTER:
                made["wound"] = True
            if kind in LOCK_KINDS:
                made["render"] = "separate"
            elif sid != definition["root_slot"]:
                made["merge_group"] = "coil" if owner == "core_coil" else "body"
            slots[sid] = made
            source = made["pose_source"]
            assert source in sources and items.get(source, {}).get("kind") != "pc-307", (owner, sid)
        made = {key: value for key, value in definition.items() if key not in ("pages", "slots")}
        if owner in PART_IDS:
            made["part_id"] = PART_IDS[owner]
        made["slots"] = slots
        made["manual"] = manual(owner, dict(definition, slots=slots))
        made["station_hold"] = {"rotation_degrees": HOLD[owner], "position": [0, 0, 0]}
        made["render_groups"] = True
        if owner == "core_coil":
            made["handling"] = {"distance": .9}
        assemblies[owner] = made

    made_builds = []
    for owner, label in LABELS.items():
        build, home = builds[owner], CORE_STOCK["homes"][owner]
        made_builds.append({"id": owner, "definition": build["definition"], "label": label, "base": build["base"],
                            "home": home["home"], "home_rotation_degrees": home["home_rotation_degrees"]})
    return {"version": 1, "about": "Generated by tools/author_core_build.py from core-parts.json.",
            "parts": kinds, "assemblies": assemblies, "items": records, "sources": sources,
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
    return out


def chapters(doc):
    lines = CHAPTERS.read_text().split("\n")
    for at, line in enumerate(lines):
        if line.lstrip().startswith('{"id": "core_coils"'):
            del lines[at:at + 2]
            break
    at = next(i for i, line in enumerate(lines) if line.lstrip().startswith('{"id": "core",'))
    lines[at:at] = ['    {"id": "core_coils", "title": "Power core coils", "after": ["chest"],',
                    '     "steps": ' + json.dumps(steps(doc)) + "},"]
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    doc = document()
    files = {OUT: text(doc), CHAPTERS: chapters(doc)}
    if args.check:
        stale = [path.name for path, raw in files.items() if not path.exists() or path.read_text() != raw]
        assert not stale, "Regenerate with author_core_build.py: " + ", ".join(stale)
    else:
        for path, raw in files.items():
            path.write_text(raw)
    print("CORE_BUILD", len(doc["items"]), "pieces,", len(doc["builds"]), "builds", "OK" if args.check else "written")


if __name__ == "__main__":
    main()
