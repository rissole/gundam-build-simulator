"""Author leg-engine/engine-fit.json: both calf engines into the left leg (design/legs/build-steps.csv V14,
E01–06 and C05), the finished engine's model (finished_engine.py), and the leg's build in two
chapters with the engine's own between them.

The engine the player builds (author_engine_build.py) goes in the upper seat. The second one stands
finished on its own stand (scripts/engine_stand.gd) and goes in the lower seat, turned half round. Six bolts
through each engine's own ring, then its feeds and igniter, before both shroud hanger rails.

The lower hoses follow SPLIT_AFTER. The other pages and the rest of the leg follow in `left_calf`.
The generators that place the leg's other pages work on one chapter: `one_chapter` first, `two_chapters` last.

Run after author_leg_armour.py, author_knee_cylinders.py and author_engine_build.py:

python3 game/workshop/tools/author_engine_fit.py [--check]
"""
import argparse
import json
import math

import author_leg_armour as armour
import finished_engine
from author_leg_armour import ASSETS, BOLTS, CHAPTER, CHAPTERS, OWNER, REAR_UP, SHARED, WASHERS, godot, key_of, r

PATH = ASSETS / "leg-engine" / "engine-fit.json"
GLB = ASSETS / "robot-look" / "calf-engine.glb"
KNEE = ASSETS / "knee-cylinders.json"
ENGINE = "leg_engine"
SECOND = "leg_engine_2"
STAND = [23.64, 4.4]   # up against the east end of Workbench 1
RIM = .75               # underside of the chamber shoulder
SPLIT_AFTER = "Cable guard"
CALF = "left_calf"
CALF_TITLE = "Left calf"
KINDS = {"LG-444": ("Shroud hanger rail", "two_hand"), "LG-506-A": ("Upper engine feed hoses", "pocket"),
         "LG-506-B": ("Lower engine feed hoses", "two_hand")}
HALL_BAYS = list(KINDS)
KIT_ROTATIONS = {"LG-444": [0, 0, 90], "LG-506-B": [0, 0, 90]}
# Where an engine's frame goes in the leg's: its axis leans 12 degrees to the foot, and the lower one is turned
# half round its axis, so its ports face the foot.
LEAN = math.radians(102)
SEATS = dict(upper=([0, 4.0255, .8653], 1), lower=([0, 2.8755, .8653], -1))
FINISHED = {"upper": "LG-450__001", "lower": "LG-450__002"}
# The finished engine as few solids, along its own axis: from, to, radius there, radius at the far end.
SOLID = [(-.355, -.02, .27, .318), (-.02, .13, .318, .318), (.05, .115, .43, .43), (.13, .22, .37, .24), (.22, .56, .24, .33), (.56, .72, .425, .425)]


def frame(side):
    at, x = SEATS[side]
    c, s = math.cos(LEAN), math.sin(LEAN)
    # Columns x, y, z; y is the engine's axis.
    return [[x, 0, 0], [0, c, -s * x], [0, s, c * x]], at


def turn(m, p):
    return [sum(m[i][k] * p[k] for k in range(3)) for i in range(3)]


def quaternion(side):
    # libm varies in the last bit across macOS and Linux. Quantise the
    # JSON quaternion well below glTF float precision for a stable GLB.
    half = LEAN / 2
    lean = [round(math.sin(half), 12), 0, 0, round(math.cos(half), 12)]
    if SEATS[side][1] > 0:
        return lean
    x, _, _, w = lean  # times half a turn about its own axis
    return [0, w, x, 0]


def solids(shift=0.0):
    return [dict(type="ring", position=[0, r((a + b) / 2 - shift), 0], height=r(b - a), radius=near, far=far) for a, b, near, far in SOLID]


def document():
    from author_knee_cylinders import euler
    nodes = armour.model(armour.ASSETS / "robot-look" / "cradle-left.glb")
    knee = json.loads(KNEE.read_text())
    engine = json.loads((ASSETS / "leg-engine" / "engine-build.json").read_text())
    root = engine["sources"][engine["assemblies"][ENGINE]["root_slot"]]["position"]
    parts = {key_of(f): dict(family=f, variant="calf", title=f"{f} · {t}", short_title=t, carry_class=c) for f, (t, c) in KINDS.items()}
    shoulder = .0515  # LG-628 flange underside relative to the chamber datum
    base = json.loads((ASSETS / "leg-prototype-definitions.json").read_text())["parts"]
    base.update(json.loads(armour.PATH.read_text())["parts"])
    items, sources, slots, uids, count = [], {}, {}, {}, {}
    rear_up = dict(requires_state=REAR_UP[0], state_refusal=REAR_UP[1], fitting_only=True)
    drawn = dict(merge_group="calf_internal")

    def stock(uid, family):
        items.append(dict(instance_id=uid, source_id=uid, part_id=family, kind=key_of(family), location="bin"))

    def tube(center, outer, inner, length, axis):
        return dict(shape="tube", center=[r(v) for v in center], outer=r(outer), inner=r(inner), length=r(length), axis=[r(v) for v in axis])

    def bolted(sid, owner, family, requires):
        """A washer and a bolt in each of the model's holes in `owner`, from the knee's end down."""
        found = sorted(((godot(e["seat"]), godot(e["axis"])) for _, e in nodes.values() if e.get("part_id") == family and e["owner"] == owner), key=lambda s: (-s[0][1], s[0][0]))
        outer, bore, thick = WASHERS["W-24"]
        shank, length = BOLTS[family]
        for n, (seat, out) in enumerate(found, 1):
            along = lambda d: [out[k] * d for k in range(3)]
            for kind, name, at, shapes, needs, aim in (
                    ("W-24", f"{sid}/washer_{n}", 0, [tube(along(thick / 2), outer, bore, thick, out)], requires, thick / 2),
                    (family, f"{sid}/bolt_{n}", thick, [tube(along(-length / 2), shank / 2, 0, length, out), tube(along(shank / 2), shank * .75, 0, shank, out)], [f"{sid}/washer_{n}"], shank / 2)):
                count[kind] = count.get(kind, 0) + 1
                uid = uids[name] = f"{kind}__T{count[kind]:03}"
                sources[uid] = dict(family=kind, position=[r(seat[k] + along(at)[k]) for k in range(3)], rotation_degrees=[0, 0, 0], primitives=shapes)
                stock(uid, kind)
                title = f"M{kind[2:]} washer" if kind == "W-24" else base[key_of(kind)]["title"]
                slots[name] = dict(accepts=key_of(kind), pose_source=uid, requires=needs, label=title, target_offset=[r(v) for v in along(aim)], **drawn, **rear_up)
        return [s for s in slots if s.startswith(sid + "/")]

    def hoses(sid, family, model, node, cells, aim, requires):
        uid = uids[sid] = family + "__001"
        triangles, extras = armour.model(ASSETS / "robot-look" / (model + ".glb"))[node]
        assert extras["part_id"] == family and extras["merge_group"] == "flex"
        origin = [r((max(d) + min(d)) / 2) for d in zip(*(p for t in triangles for p in t))]
        solids = armour.boxes(triangles, cells, origin, 0)
        parts[key_of(family)]["collision_shapes"] = [dict(type="box", position=c, size=s) for c, s in solids]
        sources[uid] = dict(family=family, position=origin, rotation_degrees=[0, 0, 0],
                            primitives=[dict(shape="box", center=c, size=s) for c, s in solids])
        stock(uid, family)
        slots[sid] = dict(accepts=key_of(family), pose_source=uid, requires=requires, label=parts[key_of(family)]["title"],
                          target_offset=[r(v - o) for v, o in zip(aim, origin)], render="separate", **rear_up)
        if sid=="lower_feeds":slots[sid]["replaced_at"]="lower_engine_secured"

    # Feed down the narrow channel behind the shin before the engines close it.
    # The grip stays parked 80 mm short of the lower valve block until E06.
    hoses("lower_feeds", "LG-506-B", "shin-services-parked", "LG-506-B__001_parked",
          ([2.37, 2.47, 2.55, 2.7, 3.8, 4.12, 4.26, 4.34, 4.42, 4.50, 4.58], [-.09, 0, .09]),
          [.029, 4.33, .458], armour.FASTENED("feed_manifold"))

    def after_ends(*commands):
        return dict(rear_up, requires_state=dict(all=[dict(machine="line_couplings", state={c: 1 for c in commands}), REAR_UP[0]]))

    # Once nothing else goes on under them: the cradle down, both cylinders and every run in.
    before = [*armour.CRADLE_SECURED, "lower_feeds", "crossover_feed", "crossover_harness", *armour.GUARD_SECURED, "inner_hoses", "outer_hoses", *armour.PINNED("outer", "upper", "lower"), *armour.PINNED("inner", "upper", "lower")]
    for side in SEATS:
        origin = root
        m, at = frame(side)
        slots[f"{side}_engine"] = dict(assembly=ENGINE, milestone="ready", label=f"{side.capitalize()} calf engine",
                                       requires=before if side == "upper" else ["upper_feeds"],
                                       support_required=True, source_supports=["crane_rigging"], **(rear_up if side == "upper" else after_ends("upper_igniter")),
                                       snap_position=[r(turn(m, origin)[k] + at[k]) for k in range(3)], snap_rotation_degrees=euler(m), target_position=[r(v) for v in at])
    upper, lower = bolted("upper_engine", "LG-441__001", "LG-H24100", ["upper_engine"]), bolted("lower_engine", "LG-441__002", "LG-H24100", ["lower_engine"])
    hoses("upper_feeds", "LG-506-A", "shin-services", "LG-506-A__001",
          ([4.33, 4.355, 4.38, 4.41, 4.45, 4.46, 4.47, 4.48, 4.49, 4.52], [-.27, -.20, -.15, -.056, -.018, .018, .056, .15, .20, .27]),
          [.22, 4.47, .78], ["crossover_harness", *[sid for sid in upper if "/bolt_" in sid]])
    # Separate E actions on the exposed grip and the two igniter plugs.
    # Like the thigh's fittings, each carries its own saved state and cue.
    def end(key, slot, label, row, aim, cover, **details):
        return dict(owner=OWNER, slot=slot, group=key, label=label, row=row, aim=aim, covered_by=cover,
                    engine_service=True, walkway=["gallery_l", 2], **details)
    connections = {
        "upper_igniter": end("upper_igniter", "upper_feeds", "Upper igniter plug", "Plug in the upper igniter",
                             [.10, 3.56, .426], "lower_engine", seated_aim=[.014, 4.44, .743], kind="plug", piece="ign_u", back=[0, .0245, .0052]),
        "lower_block": end("lower_block", "lower_feeds", "Lower coupling block", "Push the lower coupling block home",
                           [.08, 2.424, .53], ["hanger_rail_1", "hanger_rail_2"], kind="push", milestone="lower_engine_secured"),
        "lower_igniter": end("lower_igniter", "lower_feeds", "Lower igniter plug", "Plug in the lower igniter",
                             [.134, 2.50, .555], ["hanger_rail_1", "hanger_rail_2"], kind="plug", milestone="lower_engine_secured",
                             piece="ign_l", back=[.025, 0, 0], after="lower_block"),
    }
    # The rails go on over the lower engine's ring bolts.
    rails, screws = [], []
    for n, uid in enumerate(("LG-444__001", "LG-444__002"), 1):
        sid = f"hanger_rail_{n}"
        points = [p for triangle in nodes[uid][0] for p in triangle]
        lo, hi = ([f(p[k] for p in points) for k in range(3)] for f in (min, max))
        uids[sid] = uid
        sources[uid] = dict(family="LG-444", position=[r((a + b) / 2) for a, b in zip(lo, hi)], rotation_degrees=[0, 0, 0],
                            primitives=[dict(shape="box", center=[0, 0, 0], size=[r(b - a) for a, b in zip(lo, hi)])])
        stock(uid, "LG-444")
        slots[sid] = dict(accepts="lg-444", pose_source=uid, label="Shroud hanger rail", requires=[s for s in (*upper, *lower) if "/bolt_" in s], **drawn, **after_ends("lower_block", "lower_igniter"))
        rails.append(sid)
        screws += bolted(sid, uid, "H-24090", [sid])

    operate = lambda command, **extra: dict(op="operate", machine="leg_rail", command=command, **extra)
    up = ("headstock:grip", "clamps:release", "lift:up", "roll:180")

    def page(title, goal, ids, step, *groups, galleries="rl"):
        done = dict(all=[dict(owner=OWNER, slot=s) for s in ids])
        shown = [uids[s] for s in ids if s in uids]
        view = dict(title=title, sources=shown or ["LG-440__001"], context=["LG-440__001"] if shown else [], offsets={}, direction=[1, 1, 1], up=[0, 1, 0], context_padding=.08)
        work = dict(title=title, goal=goal, slots=ids, view="components", step_id=step, context_sources=["LG-440__001"], diagram_views=[view])
        if groups:
            work["objectives"] = [operate(c, completed_by=done) for c in up] + [operate(f"gallery_{side}:high", hide_when_met=True, completed_by=done) for side in galleries] + [dict(op="fit", slots=list(g)) for g in groups]
            if step.startswith("C05"):
                work["objectives"] += [operate(f"gallery_{side}:low", requires_state=done, completed_by=dict(any=[dict(machine="leg_rail", state=dict(roll=0)), dict(owner="pelvis", slot=OWNER), dict(owner=OWNER, slot="outer_shell")])) for side in galleries]
        else:
            from author_crane_ride import ride_pickup, ride, phase
            task = ids[0]
            released = phase(task, "released")
            work.update(machine_scope=dict(service_crane=dict(task=task)), completed_by=dict(all=[dict(owner=OWNER, slot=task), released]),
                        objectives=[operate(c, completed_by=released) for c in up] + ride_pickup(task) + [ride("ride_carry", task),
                                    dict(op="seat", slot=task, task=task, via=dict(machine="service_crane", command="ride_seat"),
                                         requires_state=phase(task, "arrived"), completed_by=released), ride("ride_release", task)])
        return work

    def services(title, goal, step, sid, commands=()):
        ids = [sid] if sid else []
        done = dict(all=[dict(owner=OWNER, slot=s) for s in ids] +
                        [dict(machine="line_couplings", state={c: 1}) for c in commands])
        work = [operate(c, completed_by=done) for c in (*up, "gallery_l:high")]
        if ids:
            work.append(dict(op="fit", slots=ids))
        work += [dict(op="operate", machine="line_couplings", command=c) for c in commands]
        if step == "V14":
            work.append(operate("gallery_l:low", requires_state=done, completed_by=dict(any=[
                dict(owner=OWNER, slot="upper_engine"), dict(machine="leg_rail", state=dict(roll=0))])))
        context = ["LG-505__001" if step=="V14" else "LG-440__001"]
        view = dict(title=title, sources=[uids[sid or "lower_feeds"]], context=context, offsets={},
                    direction=[1, -.3, 1], up=[0, 1, 0], context_padding=.08)
        return dict(title=title, goal=goal, step_id=step, view="components", slots=ids, context_sources=context,
                    objectives=work, diagram_views=[view])

    pages = [
        services("Lower engine feed hoses", "Feed the lower hoses behind the shin and seat the pair on the feed manifold.", "V14", "lower_feeds"),
        page("Upper calf engine", "Crane the engine from Workbench 2 into the seat nearest the knee.", ["upper_engine"], "E01"),
        page("Upper engine bolts", "Fit a W-24 washer and an LG-H24100 bolt in each hole in the upper ring.", upper, "E02", upper),
        services("Upper engine connections", "Fit the upper feed hoses from the side, then plug in the upper igniter.", "E03", "upper_feeds", ["upper_igniter"]),
        page("Lower calf engine", "Crane the second engine from the stand into the seat nearest the foot.", ["lower_engine"], "E04"),
        page("Lower engine bolts", "Fit a W-24 washer and an LG-H24100 bolt in each hole in the lower ring.", lower, "E05", lower),
        services("Lower engine connections", "Push the coupling block onto the lower engine, then plug in the lower igniter.", "E06", "", ["lower_block", "lower_igniter"]),
        page("Outer hanger rail", "Bolt the outer hanger rail to the engine cradle.", [rails[0], *screws[:4]], "C05a", rails[:1], screws[:4], galleries="r"),
        page("Inner hanger rail", "Bolt the inner hanger rail to the engine cradle.", [rails[1], *screws[4:]], "C05b", rails[1:], screws[4:], galleries="l"),
    ]
    milestones = knee["assembly_patches"][OWNER]["set"]["milestones"]
    ready = milestones["structural_ready"]
    at = ready.index("outer_front_stay")
    ready[at:at] = list(slots)
    for name, hardware in (("upper_engine", upper), ("lower_engine", lower)):
        milestones[name + "_secured"] = [name, *hardware]
    engine_patch = {ENGINE: dict(set=dict(mounted_shapes=solids(root[1])))}
    return dict(version=1, about="Generated by tools/author_engine_fit.py", parts=parts, assemblies={}, connections=connections,
                assembly_patches={OWNER: dict(set=dict(milestones=milestones), add_slots=slots, manual_append=pages), **engine_patch}, items=items, sources=sources, builds=[],
                crane_rigging=dict(assemblies=[ENGINE], assembly_ids=["leg_engine_1", SECOND]),
                homes={SECOND: dict(position=[STAND[0], r(RIM - shoulder + root[1]), STAND[1]], rotation_degrees=[0, 0, 0])},
                hall_bays=HALL_BAYS, kit_rotations=KIT_ROTATIONS,
                stand=dict(position=[STAND[0], 0, STAND[1]], rim=RIM, inside=.64))


def crane_tasks(layout, data, park):
    """Both engines lift upright. Tip clear of the stand before flying to the bore."""
    from author_engine_build import MIDDLE
    from crane_routes import plan, up
    fit = json.loads(PATH.read_text())
    engine = json.loads((ASSETS / "leg-engine" / "engine-build.json").read_text())
    root_y = engine["sources"][engine["assemblies"][ENGINE]["root_slot"]]["position"][1]
    span = next(b["span"] for b in data["parts_hall"]["benches"] if b.get("span", {}).get("id") == "bench_2_span")
    crane = layout["crane"]
    group = next(step for step in crane["order"] if "engine_cradle" in step)
    previous = "engine_cradle"
    for i, side in enumerate(SEATS, 1):
        key = side + "_engine"
        support, place = ("bench_2_span", "Workbench 2") if i == 1 else ("engine_stand", "Engine stand")
        start = [span["x"], r(span["y"] - MIDDLE + root_y), span["z"]] if i == 1 else fit["homes"][SECOND]["position"]
        x, y, z = fit["assembly_patches"][OWNER]["add_slots"][key]["snap_position"]
        seat = [r(data["rail"]["station_x"]-x), r(data["rail"]["roll_axis_y"]+z), r(data["rail"]["home_z"]-5.1+y)]
        yaw = 180 if i == 1 else 0
        upright, tipped = [0, yaw, 0], [12 if i == 1 else -12, yaw, 0]
        out = [0, math.cos(math.radians(12)), -math.sin(math.radians(12))]
        # Slide past the bell and both bands before extending inward onto the
        # LG-453 flange clamp shoulders. Both cables stay over their own side.
        points = {f"flange_{j}": [hand*.433, r(.75-root_y), 0] for j, hand in enumerate((-1, 1))}
        beam = [[p[0]*(-1 if yaw else 1), 0, 0] for p in points.values()]
        crane["tasks"][key] = dict(payload="assembly", title=side.capitalize()+" calf engine", source_support=support, support="crane_rigging", source_station=i == 1,
            owner=OWNER, slot=key, load_uid=f"leg_engine_{i}", secured=dict(milestone=key+"_secured"), receiver_equipment="leg_rail",
            leg_pose="rear_up", sign=False, up_y=6.88, console_position=data["crane"]["console"], park_position=list(park), overhead_y=23.,
            endpoint_ids=["magnet_a","magnet_b"], magnetic_normal=[0,1,0], magnetic_points=points, spreader_points=beam,
            rig_clearance=1.25, sweep_rig=True, flange_shoes=True, rack_contacts=[], source_pose=dict(position=start, rotation_degrees=upright),
            receiver_pose=dict(position=seat, rotation_degrees=tipped), approach=dict(axis=[-v for v in out], distance=.55),
            **plan(start, seat, lift=[up(1.1), up(r(8-start[1]))], rotations=dict(source=upright, lift=[upright,tipped], carry=tipped),
                   approach=[[0,r(8-seat[1]),-.22], [r(.55*v) for v in out], [0,0,0]]))
        crane["ride"]["routes"][key] = dict(side=[1 if i == 1 else -1,0,0],offset=3.8,deck_y=-1.5,boarding_offset=[1.,.035,2.72],lift_through=2,
            pickup_capture=dict(radius=.55,height=1.1),landing_capture=dict(radius=.4,height=.85),lamp_offsets=[[-.5,.1,0],[.5,.1,0]])
        crane["places"][support] = dict(title=place,supports=[support])
        if key in group:group.remove(key)
        group.insert(group.index(previous)+1,key)
        previous = key


# ---------------------------------------------------------------- the leg's two chapters
def _find(lines, chapter):
    return next((i for i, line in enumerate(lines) if line.startswith(f'    {{"id": "{chapter}"')), None)


def _steps(lines, at):
    head, _, rest = lines[at + 1].partition('"steps": ')
    return json.loads(rest.rstrip(",")[:-1])


def _set(lines, at, steps):
    head, _, rest = lines[at + 1].partition('"steps": ')
    lines[at + 1] = head + '"steps": ' + json.dumps(steps) + "}" + ("," if rest.endswith(",") else "")


def one_chapter(text):
    """manual-chapters.json with the leg's build whole again, without this file's pages, for the other generators."""
    lines = text.split("\n")
    at = _find(lines, CALF)
    if at is None:
        return text
    rest = _steps(lines, at)
    del lines[at:at + 2]
    build = _find(lines, CHAPTER)
    first = _pages()[0]
    _set(lines, build, [s for s in _steps(lines, build) + rest if s[1] < first])
    return "\n".join(lines)


def _pages():
    """How many pages the leg has before this file's, and where its first chapter ends."""
    titles = [p["title"] for p in armour.runtime_pages()]
    for path in (armour.PATH, KNEE):
        titles += [p["title"] for p in json.loads(path.read_text())["assembly_patches"][OWNER]["manual_append"]]
    return len(titles), titles.index(SPLIT_AFTER)


def two_chapters(text, count=9):
    """manual-chapters.json with this file's pages and the leg's pages after SPLIT_AFTER in a chapter of their own,
    after the engine's (author_engine_build.py puts that one in)."""
    lines = text.split("\n")
    build = _find(lines, CHAPTER)
    steps = _steps(lines, build)
    first, last = _pages()
    at = steps.index([OWNER, last]) + 1
    _set(lines, build, steps[:at] + [[OWNER, first]])
    engine = _find(lines, ENGINE)
    chapters = [f'    {{"id": "{CALF}", "title": "{CALF_TITLE}", "after": {json.dumps([ENGINE])},', "     " + '"steps": ' + json.dumps([[OWNER, first + n] for n in range(1, count)] + steps[at:]) + "},"]
    if engine is not None:
        chapters = lines[engine:engine + 2] + chapters
        chapters[1] = chapters[1].rstrip(",") + ","
        del lines[engine:engine + 2]
        end = next(i for i, line in enumerate(lines) if line.startswith("  ]"))  # it was the last one
        lines[end - 1] = lines[end - 1].rstrip(",")
    build = _find(lines, CHAPTER)
    lines[build + 2:build + 2] = chapters
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    check = parser.parse_args().check
    data = document()
    import author_leg_prototype as leg
    leg.catalogue_images(check, data["parts"], data["items"], data["sources"], {})
    manual = two_chapters(one_chapter(CHAPTERS.read_text()), len(data["assembly_patches"][OWNER]["manual_append"]))
    json.loads(manual)
    files = {PATH: (json.dumps(data, indent=1, ensure_ascii=False) + "\n").encode(), CHAPTERS: manual.encode(),
             GLB: finished_engine.glb({uid: (SEATS[side][0], quaternion(side)) for side, uid in FINISHED.items()})}
    if check:
        stale = [path.name for path, raw in files.items() if not path.is_file() or path.read_bytes() != raw]
        assert not stale, "Regenerate with author_engine_fit.py: " + ", ".join(stale)
    else:
        for path, raw in files.items():
            path.write_bytes(raw)
    print(f"ENGINE_FIT PASS: {len(data['items'])} items, {len(data['assembly_patches'][OWNER]['add_slots'])} slots; byte equality={check}")


if __name__ == "__main__":
    main()
