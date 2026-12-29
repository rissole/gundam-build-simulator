"""The boosters' thrust frame, as far as it can be built (design/torso/backpack/parts/thrust.md).
Run after author_chamber.py."""
import argparse
import json
import re
import sys
from collections import defaultdict

sys.dont_write_bytecode = True
from author_chamber import vec
from author_pump import HERE, ROOT, ASSETS, OUT, text
from glb_io import refinish, subset

CHAPTER, TITLE, AFTER = "booster_axles", "Booster axles", "booster_chamber_second"
PLUG_STAND = "prep9"
# As the chamber's: K.Steel mirrors the dark hall.
BRIGHT = {n: {"K.Steel": "K.Machined"} for n in ("BP-215", "BP-218")}
# Pieces with no model yet, each drawn as the nearest one there is. A line goes as soon as its model
# is in booster-rest.json (asserted in source()).
STAND_IN = {"OR-038": dict(family="OR-037", turn=[0, 0, 0, 1], up=-.0019)}
# In its bench stand the plug's mouth is up and leans 35 degrees to the player, 12 cm below the stand's middle.
PLUG_HOLD = dict(rotation_degrees=[125, 0, 0], position=[0, 0, -.12])


def box(low, high):
    return dict(type="box", size=vec(b-a for a, b in zip(low, high)), position=vec((a+b)/2 for a, b in zip(low, high)))


def source(reg, uid):
    """A piece's record: its model's node and its seat in the engine."""
    if uid in reg["sources"]:
        assert reg["sources"][uid]["family"] not in STAND_IN, "its model is there now"
        return dict(reg["sources"][uid])
    s = reg["missing"][uid]
    like = STAND_IN[s["family"]]
    twin = next(v for v in reg["sources"].values() if v["family"] == like["family"])
    seat = SEATS[s["seat"]]
    return dict(s, model=twin["model"], node=twin["node"], quaternion=like["turn"], position=vec([seat[0], seat[1]+like["up"], seat[2]]))


# Where a piece without a model sits: its middle, from thrust.py.
SEATS = {"OR-038": [0, .17935, -.34]}


def page(reg, unit, name):
    return next(p for p in reg["order"] if p["sub"] == "thrust" and p["unit"] == unit and p["page"] == name)


def plug(reg, sources, parts):
    """The fuel plug, built on a workbench stand: spring, valve and seal go down its mouth and the seat
    ring is screwed down on them. Then a fingertip opens the valve (scripts/fuel_plug.gd)."""
    planned = page(reg, 1, "t3")
    body, spring, valve, seal, ring = planned["slots"]
    assert [sources[uid]["family"] for uid in planned["slots"]] == ["BP-215", "BP-217", "BP-216", "OR-038", "BP-218"]
    slots, before = {}, []
    # Aimed at in the plug's mouth, on what is seen there of each.
    aim = {spring: [0, .0145, 0], valve: [0, .018, 0], seal: [.017, .002, 0], ring: [.020, .0028, 0]}
    for uid in planned["slots"]:
        kind = sources[uid]["family"].lower()
        slots[uid] = dict(accepts=kind, label=parts[kind]["title"], pose_source=uid, requires=before, collision_shapes=[])
        if uid in aim:
            # They move against each other: scripts/fuel_plug.gd.
            slots[uid].update(render="separate", target_offset=aim[uid], sight_depth=.03)
        before = [uid]
    # The body's mouth is open: its rim in four pieces, and its stem.
    slots[body]["collision_shapes"] = [box([-.0195, -.0465, -.0195], [.0195, 0, .0195]),
                                       *[box([-.0398, .0275, z], [.0398, .0465, z+.012]) for z in (-.0398, .0278)],
                                       *[box([x, .0275, -.0278], [x+.012, .0465, .0278]) for x in (-.0398, .0278)]]
    work = lambda command: dict(op="operate", machine="fuel_plug", command=command, completed_by=dict(machine="fuel_plug", owner="@self", turned=command))
    apart = {uid: [0, up, 0] for uid, up in zip([spring, valve, seal, ring], (.055, .095, .125, .150))}
    manual = [dict(title=planned["title"], goal="Drop the spring, the valve and the seal into the plug body. Screw the seat ring down on them, then press the valve once.",
                   slots=[spring, valve, seal, ring], view="components",
                   objectives=[*[dict(op="fit", slots=[uid]) for uid in (spring, valve, seal, ring)], work("screw"), work("press")],
                   diagram_views=[dict(title=planned["title"], sources=planned["slots"], context=[], direction=[.5, .8, 1], up=[0, 1, 0], offsets=apart, context_padding=.02)])]
    return dict(title="Fuel plug", carry_class="hand", interaction="components", root_slot=body, frame_source=body, work_locations=["station"],
                only_station=PLUG_STAND, milestones=dict(ready=list(planned["slots"])), station_hold=PLUG_HOLD, handling=dict(distance=.7), slots=slots, manual=manual,
                plug=dict(spring=spring, valve=valve, seal=seal, ring=ring))


def generate():
    reg = json.loads((OUT/"rest/booster-rest.json").read_text())
    files, models, sources, parts, items = {}, {}, {}, {}, []
    keep = defaultdict(dict)
    pages = [page(reg, 1, "t3")]
    for uid in (uid for p in pages for uid in p["slots"]):
        s = sources[uid] = source(reg, uid)
        keep[s["model"]][s["node"]] = s["node"]
        kind = s["family"].lower()
        items.append(dict(instance_id=uid, source_id=uid, part_id=s["family"], kind=kind, location="bin"))
        like = STAND_IN.get(s["family"])
        parts[kind] = reg["parts"][like["family"].lower() if like else kind]
        if like:
            parts[kind] = json.loads(json.dumps(parts[kind]).replace(like["family"], s["family"]).replace("Ø"+like["family"][-2:], "Ø"+s["family"][-2:]))
    assemblies = dict(booster_fuel_plug=plug(reg, sources, parts))
    builds = [dict(id="booster_fuel_plug_1", definition="booster_fuel_plug", label="Fuel plug", base=pages[0]["slots"][0],
                   home=[0, 0, 0], home_rotation_degrees=[0, 0, 0], home_shelf=True, home_forward=0)]
    for key, wanted in keep.items():
        path = OUT/(key.replace("boosters_", "thrust_").replace("thrust_thrust_", "thrust_")+".glb")
        files[path] = refinish(subset(ROOT/reg["models"][key], wanted, stand=True), BRIGHT)
        models[key] = "res://"+path.relative_to(HERE.parent).as_posix()
    doc = dict(version=1, about="Generated by tools/author_thrust.py", parts=parts, models=models, sources=sources,
               items=items, supports={}, assemblies=assemblies, builds=builds)
    files[OUT/"thrust.json"] = text(doc).encode()
    path = ASSETS/"manual-chapters.json"
    files[path] = chapter(path.read_text(), [["booster_fuel_plug_1", 0]]).encode()
    return files


def chapter(chapters, steps):
    """This chapter after the second chamber's."""
    lines = chapters.splitlines()
    at = next((i for i, l in enumerate(lines) if l.startswith(f'    {{"id": "{CHAPTER}"')), None)
    if at is not None:
        del lines[at:at+2]
    at = 2+next(i for i, l in enumerate(lines) if l.startswith(f'    {{"id": "{AFTER}"'))
    lines[at] = re.sub(r'"after": \["\w+"\]', f'"after": ["{CHAPTER}"]', lines[at])
    lines[at:at] = [f'    {{"id": "{CHAPTER}", "title": "{TITLE}", "after": ["{AFTER}"],', '     "steps": '+json.dumps(steps)+'},']
    json.loads("\n".join(lines))
    return "\n".join(lines)+"\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    for path, data in generate().items():
        if args.check:
            assert path.exists() and path.read_bytes() == data, path
        else:
            path.write_bytes(data)
    print("THRUST", "OK" if args.check else "written")
