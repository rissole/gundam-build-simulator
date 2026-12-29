"""The left shin's wiring as real parts: leg-wiring.json.

An overlay on the left leg (scripts/workshop_content.gd `_apply_leg_wiring`),
steps S05, V11 and V13 of design/legs/build-steps.csv: the socket the foot's
plug goes into, the shin harness and its four clamps. Every place, size and
fastener is read from the accepted models. The clamps' own latches are worked
by scripts/shin_latches.gd. The right leg keeps the socket drawn on its shin.

Applied before the leg's armour: run author_leg_armour.py after this, then
author_workshop_blockout.py (the hall kit) and author_visual_models.py.
"""
from manual_views import split_view
import argparse
import json
import struct

import author_leg_armour as armour
from author_leg_armour import ASSETS, CHAPTERS, OWNER, godot, key_of, r, tube

PATH = ASSETS / "leg-wiring.json"
LOOK = ASSETS / "robot-look"
CHAPTER = "left_leg_build"
PARTS = {
    "LG-513": ("Shin socket", "two_hand"),
    "LG-512": ("Shin harness", "two_hand"),
    "LG-521": ("Harness clamp", "pocket"),
}
CLAMPS = ["clamp_%d" % n for n in range(1, 5)]
SHANK, LENGTH = .012, .03
OUTER, BORE, THICK = .012, .0065, .002
# The socket's collision cells, up the shin and front to back: its arm is a cell
# of its own, clear of the bolts on either side.
SOCKET_CELLS = [[1.378, 1.443, 1.51, 1.589], [-.028, .001, .037, .075]]
STEP = .1  # the harness's collision boxes, along the shin
# The hall kit: the harness is 2.5 m long and stands against a panel rack. The
# socket and the clamps are in the hall's own leg stock (HALL_STOCK).
HALL = [("P", ["LG-512"])]


def model(name):
    """{instance: (triangles, extras, pieces)} of a GLB, split parts whole."""
    parts = {}
    for node, (triangles, extras) in armour.model(LOOK / (name + ".glb")).items():
        base, _, piece = node.partition(".")
        entry = parts.setdefault(base, dict(triangles=[], extras={}))
        entry["triangles"] += triangles
        if not piece:
            entry["extras"] = extras
    return parts


def span(triangles):
    points = [p for t in triangles for p in t]
    return [min(p[k] for p in points) for k in range(3)], [max(p[k] for p in points) for k in range(3)]


def grid(lo, hi, step):
    count = max(1, round((hi - lo) / step))
    return [lo + (hi - lo) * n / count for n in range(count + 1)]


def clamp_nodes():
    """The clamps' own frames and latches, from the node tree itself."""
    data = (LOOK / "shin-services.glb").read_bytes()
    nodes = json.loads(data[20:20 + struct.unpack("<I", data[12:16])[0]])["nodes"]
    return {n["name"]: n for n in nodes if n["name"].startswith("LG-521__") and "." not in n["name"]}


def document():
    prototype = json.loads((ASSETS / "leg-prototype-definitions.json").read_text())
    robot = json.loads((ASSETS / "robot-definitions.json").read_text())
    leg = prototype["assemblies"][OWNER]
    flange = leg["slots"]["main_input"]["requires"]
    parts = {key_of(f): dict(family=f, variant="wiring", title=f"{f} · {t}", short_title=t, carry_class=c) for f, (t, c) in PARTS.items()}
    slots, sources, items, uids = {}, {}, [], {}

    def stock(uid, family):
        items.append(dict(instance_id=uid, source_id=uid, part_id=family, kind=key_of(family), location="bin"))

    def fit(sid, node, family, position, rotation, solids, requires, group):
        sources[node] = dict(family=family, position=[r(v) for v in position], rotation_degrees=rotation,
                             primitives=[dict(shape="box", center=c, size=s) for c, s in solids])
        parts[key_of(family)].setdefault("collision_shapes", [dict(type="box", position=c, size=s) for c, s in solids])
        stock(node, family)
        slots[sid] = dict(accepts=key_of(family), pose_source=node, requires=requires, label=parts[key_of(family)]["title"], merge_group=group)
        uids[sid] = node

    count = [0]

    def fasten(sid, nodes):
        """A washer and an M12 screw in each of the part's holes, at the model's seats."""
        seats = sorted((godot(e["extras"]["seat"]), godot(e["extras"]["axis"])) for e in nodes.values()
                       if e["extras"].get("part_id") == "H-12030" and e["extras"]["owner"] == uids[sid])
        assert seats, sid
        for n, (seat, axis) in enumerate(seats, 1):
            k = max(range(3), key=lambda i: abs(axis[i]))
            assert abs(axis[k]) > .999, (sid, axis)
            along = lambda d: [(1 if axis[k] > 0 else -1) * d if i == k else 0.0 for i in range(3)]
            name = "xyz"[k]
            washer, bolt = f"{sid}/washer_{n}", f"{sid}/bolt_{n}"
            count[0] += 1
            for slot, family, at, shapes, needs, label, reach in (
                    (washer, "W-12", along(THICK / 2), [tube([0, 0, 0], OUTER, BORE, THICK, name)], sid, "M12 washer", THICK / 2),
                    (bolt, "H-12030", along(THICK), [tube(along(-LENGTH / 2), SHANK / 2, 0, LENGTH, name), tube(along(SHANK / 2), SHANK * .75, 0, SHANK, name)],
                     washer, "M12 × 30 screw", SHANK / 2)):
                uid = f"{family}__S{count[0]:03}"
                sources[uid] = dict(family=family, position=[r(seat[i] + at[i]) for i in range(3)], rotation_degrees=[0, 0, 0], primitives=shapes)
                stock(uid, family)
                slots[slot] = dict(accepts=family.lower(), pose_source=uid, requires=[needs], merge_group="shin_frame", label=label, target_offset=[r(v) for v in along(reach)])
                uids[slot] = uid

    fasteners = lambda sid: [s for s in slots if s.startswith(sid + "/")]

    def whole(sid, node, family, triangles, cells, requires, group):
        lo, hi = span(triangles)
        origin = [r((lo[k] + hi[k]) / 2) for k in range(3)]
        fit(sid, node, family, origin, [0, 0, 0], armour.boxes(triangles, cells or [grid(lo[1], hi[1], STEP), [lo[2], hi[2]]], origin), requires, group)

    nodes = model("shin-socket")
    whole("socket", "LG-513__001", "LG-513", nodes["LG-513__001"]["triangles"], SOCKET_CELLS, list(flange), "shin_frame")
    fasten("socket", nodes)
    parked = model("shin-services-parked")["LG-512__001_parked"]
    whole("harness", "LG-512__001", "LG-512", parked["triangles"], None, fasteners("socket"), "flex")
    # A clamp keeps the model's own frame (its hole's centre), so one part fits
    # all four places.
    nodes = model("shin-services")
    latches = {}
    for sid, (name, node) in zip(CLAMPS, sorted(clamp_nodes().items())):
        x, y, z, w = node.get("rotation", [0, 0, 0, 1])
        turn = {(0, 1): 0, (-1, 1): -90}[(round(y * 2 ** .5), round(w * 2 ** .5) if y else 1)]
        extras = node["extras"]
        fit(sid, name, "LG-521", node["translation"], [0, turn, 0],
            [([.0235, 0, -.018], [.047, .06, .072])], ["harness"], "shin_frame")
        fasten(sid, nodes)
        latches[sid] = dict(owner=OWNER, slot=sid, bolt=sid + "/bolt_1", model="shin-services", node=name + ".latch",
                            pivot=[r(v) for v in godot(extras["latch_pivot"])], axis=[r(v) for v in godot(extras["latch_axis"])], open_deg=extras["latch_open_deg"])

    def page(title, goal, step_id, page_slots, objectives, context, **extra):
        return dict(title=title, goal=goal, slots=page_slots, objectives=objectives, view="components", context_sources=context, step_id=step_id,
                    diagram_views=[dict(title=title, sources=[uids[s] for s in page_slots], context=context, offsets={}, direction=[6, 1, 1] if title == "Shin socket" else [1, 1, 1], up=[0, 1, 0], context_padding=.08)], **extra)

    shin = ["LG-100__001"]
    clamp_bolts = [s for sid in CLAMPS for s in fasteners(sid)]
    pages = [
        page("Shin socket", "Bolt the shin socket to the inner side of the shin.", "S05", ["socket", *fasteners("socket")],
             [dict(op="fit", slots=["socket"]), dict(op="fit", slots=fasteners("socket"))], shin),
        page("Shin harness", "Plug the shin harness into the back of the shin socket.", "V11", ["harness"], [dict(op="fit", slots=["harness"])], [*shin, uids["socket"]]),
        page("Harness clamps", "Bolt four clamps over the shin harness, then snap their latches shut.", "V13", [*CLAMPS, *clamp_bolts],
             [dict(op="fit", slots=CLAMPS), dict(op="fit", slots=clamp_bolts), dict(op="operate", machine="shin_latches", command="shut")], [*shin, uids["harness"]]),
    ]
    split_view(pages[-1], lambda sid: sid.startswith(("clamp_1", "clamp_2")),
               ("Lower clamps", "Upper clamps"), ([1, 1, 2], [2, 1, 1]))
    milestones = robot["assembly_patches"][OWNER].get("set", {}).get("milestones") or leg["milestones"]
    milestones = json.loads(json.dumps(milestones))
    milestones["structural_ready"] += list(slots)
    return dict(
        version=1, about="Generated by tools/author_leg_wiring.py", parts=parts,
        assembly_patches={OWNER: dict(set=dict(milestones=milestones, render_groups=True), slots=dict(main_input=dict(set=dict(requires=flange + fasteners("socket")))),
                                      add_slots=slots, manual_append=pages)},
        items=items, sources=sources, latches=latches,
        hall_modules=[[t, f] for t, f in HALL], kit_rotations={"LG-513": [0, 90, 0]},
        # Upright: it is too tall to lean on the shelf's depth.
        rack_rotations={"LG-512": [0, 180, 0]},
    )


def chapters(count):
    """manual-chapters.json with the socket's page before the foot's plug and
    the harness and clamps after the upper-leg beam is bolted on."""
    import review_rules
    problems = []
    source = review_rules.Source(None)
    data = source.json("assets/assembly-definitions.json")
    config = source.json("assets/pitch-workshop.json")
    for rel in (review_rules.res(config["definitions"]), "assets/leg-prototype-definitions.json", "assets/robot-definitions.json", "assets/foot-build-definitions.json"):
        review_rules.apply_definitions(data, source.json(rel), problems)
    assert not problems, problems
    titles = [p["title"] for p in data["assemblies"][OWNER]["manual"]]
    base = len(titles)
    mine = [[OWNER, base + n] for n in range(count)]
    lines = CHAPTERS.read_text().split("\n")
    index = next(i for i, line in enumerate(lines) if line.startswith(f'    {{"id": "{CHAPTER}"'))
    head, _, rest = lines[index + 1].partition('"steps": ')
    steps = [s for s in json.loads(rest.rstrip(",")[:-1]) if s not in mine]
    at = steps.index([OWNER, titles.index("Connect the shin disconnect")])
    steps[at:at] = mine[:1]
    at = steps.index([OWNER, titles.index("Fasten the Upper-leg beam flange")]) + 1
    steps[at:at] = mine[1:]
    lines[index + 1] = head + '"steps": ' + json.dumps(steps) + "}" + ("," if rest.endswith(",") else "")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    data = document()
    import author_leg_prototype as leg
    leg.catalogue_images(args.check, data["parts"], data["items"], data["sources"], {})
    encoded = json.dumps(data, indent=1, ensure_ascii=False) + "\n"
    manual = chapters(len(data["assembly_patches"][OWNER]["manual_append"]))
    if args.check:
        assert PATH.read_text() == encoded, "Regenerate leg-wiring.json with author_leg_wiring.py"
        assert CHAPTERS.read_text() == manual, "Regenerate manual-chapters.json with author_leg_wiring.py, then author_leg_armour.py"
    else:
        PATH.write_text(encoded)
        CHAPTERS.write_text(manual)
    print(f"LEG_WIRING PASS: {len(data['items'])} items, {len(data['assembly_patches'][OWNER]['add_slots'])} slots; byte equality={args.check}")


if __name__ == "__main__":
    main()
