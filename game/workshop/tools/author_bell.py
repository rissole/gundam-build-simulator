"""Both nozzle bells on the shared turntable, b1 through b12. Run after author_booster_parts.py."""
import argparse
from collections import defaultdict
import json
import math
import sys

sys.dont_write_bytecode = True
import bell_crane as crane
import bell_cooling
import bell_wall
import bell_mouth
import bell_shield
import bell_turn
import check_bell_pair
from author_chamber import vec
from author_pump import ROOT, HERE, ASSETS, OUT, text
from author_thrust import chapter, screw_stars
from glb_io import refinish, subset

STAGE, TITLE = "booster_bell", "Booster bell"
# The assembled meshing still uses each seat's pose_source. The pocket is shared.
SHARED = {"h-12035", "d-08020", "r-16", "h-08016", "h-08025", "w-10", "h-10050", "n-10"}
BRIGHT = {"BP-251": {"K.Steel": "K.Machined"}, "BP-256": {"K.Frame": "K.Cast"}}
# Axial limits, inner and outer radii. Leave the mouth open all the way through.
WALLS = {
    "BP-251": [(-.160, -.125, .408, .455), (-.125, .206, .4395, .455), (.206, .220, .40, .455)],
    "BP-255": [(-.210, .2045, .401, .405), (-.160, -.1568, .405, .418)],
    "BP-256": [(-.176, -.160, .407, .466), (-.160, -.1325, .4565, .466),
               (-.150, -.1325, .466, .556), (-.240, -.150, .545, .556),
               (-.2165, -.203, .520, .545), (-.2165, -.176, .4378, .447)],
    "BP-257": [(-.2345, -.2165, .4378, .5445)], "BP-258": [(-.2385, -.2347, .532, .5494)],
    "BP-266": [(-1.3475, -1.345, .7755, .796)],
    "BP-267": [(-1.445, -1.433, .7625, .822), (-1.433, -1.361, .7625, .772),
               (-1.433, -1.361, .806, .822), (-1.361, -1.3475, .7625, .822)],
    "BP-276": [(.2145, .2398, .415, .437)],
    "BP-261": [(-.2360, -.2345, .450, .4738)], "OR-898": [(-.160, -.156, .445, .449)],
    "OR-884": [(-.2165, -.2126, .4402, .4440)], "OR-1050": [(-.2165, -.2126, .5225, .5265)]}


def collision(s):
    x, y, z = s["position"]
    return [dict(type="ring", position=vec([-x, (a+b)/2-y, -z]), height=round(b-a, 7), bore=r, radius=outer)
            for a, b, r, outer in WALLS[s["family"]]]


def trip(uid):
    task = crane.TASK[uid]
    done = dict(machine="service_crane", task=task, phase="released")
    def ride(cmd):
        return dict(op="operate", machine="service_crane", command="ride_"+cmd, task=task, completed_by=done)
    seat = ride("land") if uid in crane.NECKS.values() else dict(op="seat", slot=uid, task=task, completed_by=done,
                                                      via=dict(machine="service_crane", command="ride_seat"))
    seat["requires_state"] = dict(done, phase="arrived")
    return [ride("call"), ride("pickup"), ride("engage"), ride("carry"), seat, ride("release")]


def build(doc, unit, pages, chest):
    first, second, panels, seams, banks, hoops, mouth, coolant, shield, ribs, lips, neck_seal = pages
    owner = crane.BELLS[unit]
    table = crane.machine("bell_table", unit)
    repeat = unit == 2
    source = doc["sources"]
    slots, manual, groups = {}, [], defaultdict(list)
    hooped = first+second+panels+seams+banks+hoops
    closed = hooped+mouth+coolant
    shielded = closed+shield
    complete = shielded+ribs+lips
    for uid in complete+neck_seal:
        kind = source[uid]["family"].lower()
        groups[kind].append(uid)
        part = (chest if kind in SHARED else doc["parts"])[kind]
        slots[uid] = dict(accepts=kind, label=part["title"], pose_source=uid, requires=[])
        if source[uid]["family"] in WALLS:
            slots[uid]["collision_shapes"] = collision(source[uid])
    root, sleeve = first[0], first[-1]
    eyes, pins, rollers, rings = [groups[k] for k in ("bp-252", "bp-253", "bp-254", "r-16")]
    seal, upper, *screws, inner, outer, plate, dowel, lock, top = second
    assert (root, upper, mouth[1]) == crane.RINGS[unit]

    def radial(uid):
        x, _, z = source[uid]["position"]
        length = math.hypot(x, z)
        return vec([x/length, 0, z/length])

    for eye, pin, roller, ring in zip(eyes, pins, rollers, rings):
        slots[eye].update(requires=[root], render="separate", sight_depth=.03)
        slots[pin].update(requires=[root], target_offset=[-.027, 0, 0], sight_depth=.03)
        slots[roller].update(requires=[pin], render="separate", target_offset=[.01, -.012, 0], sight_depth=.03)
        slots[ring].update(requires=[roller], render="separate", sight_depth=.03, spring_travel=[0, .032, 0])
    slots[sleeve].update(requires=eyes+rings)
    slots[seal].update(requires=[sleeve])
    slots[upper].update(requires=[seal], support_required=True, source_supports=["crane_rigging"])
    for uid in screws:
        slots[uid].update(requires=[upper], sight_depth=.03)
    for uid in (inner, outer):
        slots[uid].update(requires=screws)
    slots[plate].update(requires=[inner, outer])
    slots[dowel].update(requires=[plate], render="separate", sight_depth=.03)
    slots[lock].update(requires=[dowel], render="separate", spring_travel=[0, -.05, 0], spring_scale=.99)
    slots[top].update(requires=[lock])
    # Target the rim of every annulus, including each seal, never empty space.
    for uid, radius in ((sleeve, .403), (seal, .447), (inner, .442), (outer, .5245), (plate, .50), (lock, .54), (top, .463)):
        # The sleeve runs down inside the entire neck. Its only exposed surface is the mouth.
        height = round(-.21-source[uid]["position"][1], 6) if uid == sleeve else 0
        slots[uid].update(target_offset=[radius, height, 0], sight_depth=.03)
    moves = dict(eyes=dict(how="push", pieces=eyes, name="Catch eye", verb="Press", far=.012,
                           rim=.012, near=.035, outs={uid: radial(uid) for uid in eyes}),
                 plate_pin=dict(how="tap", pieces=[dowel], name="Dowel", out=[0, -1, 0], far=.012, grip=[0, 0, 0]))
    def fit(ids):
        return dict(op="fit", slots=ids)
    def move(key):
        return dict(op="operate", machine="engine_frame", command=key, completed_by=dict(machine="engine_frame", owner="@self", turned=key))
    def add(title, goal, ids, actions, context, offsets, detail=None, **kwargs):
        shown = ids or [root]
        view = dict(title=title, sources=shown, context=context, offsets=offsets, direction=[.6, -1, -.7], up=[0, -1, 0], context_padding=.04)
        manual.append(dict(title=title, goal=goal, slots=ids, view="components", objectives=actions, diagram_views=[view, detail] if detail else [view], **kwargs))
    add("Neck ring", "Take the crane and lower the neck ring onto the turntable.", [], trip(root), [], {},
        machine_scope=dict(service_crane=dict(task=crane.TASK[root])), completed_by=trip(root)[-1]["completed_by"])
    spread = {uid: vec(far*x for x in radial(uid)) for pieces, far in ((eyes, .11), (pins, -.12), (rollers, .10), (rings, .17)) for uid in pieces}
    opening = fit(eyes)
    goal = "Press in the four catch eyes. Fit the pins from inside, then the rollers and spring rings. Lower the sleeve."
    if repeat:
        opening.update(machine=table, command="swap")
        goal = "Swap in a finished bell or press in the eyes. Fit the pins, rollers, spring rings and sleeve."
    add("Rollers", goal, first[1:], [opening, move("eyes"), fit(pins), fit(rollers), fit(rings), fit([sleeve])],
        [root], {**spread, sleeve: [0, -.45, 0]})
    home = dict(op="operate", machine=table, command="home", hide_when_met=True, completed_by=dict(any=[
        dict(machine=table, state=dict(home=True)), dict(owner=owner, slot=upper)]))
    add("Upper ring", "Lay the seal in the groove. Take the crane and lower the upper ring. Drive all twelve screws.",
        [seal, upper, *screws], [fit([seal]), home, *trip(upper), fit(screws)], first,
        {seal: [0, -.10, 0], upper: [0, -.25, 0], **{uid: [0, -.38, 0] for uid in screws}},
        machine_scope=dict(service_crane=dict(task=crane.TASK[upper])),
        completed_by=dict(all=[dict(owner=owner, slot=upper), trip(upper)[-1]["completed_by"]]))
    end = [inner, outer, plate, dowel, lock, top]
    add("Tube plate", "Fit both coolant seals and the tube plate. Tap in the dowel, snap the plate ring into place and lay the tube seal.",
        end, [fit([inner, outer]), fit([plate]), fit([dowel]), move("plate_pin"), fit([lock]), fit([top])], [upper, *screws],
        {uid: [0, -by, 0] for uid, by in zip(end, (.10, .10, .22, .32, .40, .48))})
    bell_wall.wall(doc, slots, panels, seams, top, add, fit, repeat)
    bell_cooling.tubes(doc, slots, banks, seams, add, fit, repeat)
    bell_cooling.hoops(doc, slots, hoops, banks, add, fit)
    bell_mouth.mouth(doc, slots, mouth, hoops, add, fit, trip, moves, move, owner, table)
    bell_mouth.coolant(slots, coolant, mouth, add, fit, table)
    bell_shield.shield(doc, slots, shield, coolant, add, fit, groups, table, repeat)
    bell_shield.ribs(doc, slots, ribs, groups, add, fit)
    bell_shield.lips(doc, slots, lips, ribs, add, fit, mouth[1])
    turn = len(manual)
    bell_turn.pages(doc, manual, slots, neck_seal[0], root, lips, add, fit, unit)
    parent = dict(id=owner, definition=owner, label="Booster bell", base=root, location="support:"+crane.RACK[root],
                  home=crane.position(root, source), home_rotation_degrees=crane.TURNED)
    doc["parents"].append(parent)
    doc["assemblies"][owner] = dict(
        title="Booster bell", carry_class="equipment", interaction="components", root_slot=root, frame_source=root, render_groups=True,
        milestones=dict(sealed=first+[seal], bolted=first+[seal, upper, *screws], plated=first+second, walled=first+second+panels+seams,
                        tubed=first+second+panels+seams+banks, hooped=hooped, gasket=hooped+mouth[:1], wedged=hooped+mouth, closed=closed,
                        outer_locked=shield[12::2], inner_locked=shield[13::2], shielded=shielded, lipped=complete, ready=complete+neck_seal),
        slots=slots, manual=manual, engine=dict(moves=moves))
    screw_stars(doc["assemblies"][owner], {"Upper ring": [0, 6, 3, 9, 1, 7, 4, 10, 2, 8, 5, 11]})
    return turn


def generate():
    reg = json.loads((OUT/"rest/booster-rest.json").read_text())
    pages = {unit: [p["slots"] for p in reg["order"] if p["sub"] == "bell" and p["unit"] == unit]
             for unit in crane.BELLS}
    chest = json.loads((ASSETS/"chest/chest-parts.json").read_text())
    files, keep = {}, defaultdict(dict)
    doc = dict(version=1, about="Generated by tools/author_bell.py", table=crane.TURN,
               models={}, parts={}, sources={}, items=[], builds=[], parents=[], assemblies={})
    for uid in (sid for drawings in pages.values() for drawing in drawings for sid in drawing):
        s = doc["sources"][uid] = dict(reg["sources"][uid])
        family = s["family"]
        kind = family.lower()
        if kind == "h-08025":
            doc["models"]["engine_hardware"] = chest["models"]["engine_hardware"]
        elif kind in ("h-08016", "w-10", "h-10050", "n-10"):
            # Keep the bell's bearing pose and use the shared chest hardware.
            s["model"] = "hardware"
            doc["models"]["hardware"] = chest["models"]["hardware"]
        else:
            keep[s["model"]][s["node"]] = s["node"]
        if "insertion_node" in s:
            node = s["insertion_node"]
            keep[s["model"]][node] = node
            doc["sources"][uid+"__insertion"] = dict(s, node=node)
        if kind not in SHARED:
            part = doc["parts"][kind] = dict(reg["parts"][kind])
            if family in WALLS:
                part["collision_shapes"] = collision(s)
        location = "support:"+crane.RACK[uid] if uid in crane.PARTS else "bin"
        doc["items"].append(dict(instance_id=uid, source_id=uid, part_id=family, kind=kind, location=location))
    for key, wanted in keep.items():
        path = OUT/(key.replace("boosters_", "").replace("boosters", "fasteners")+".glb")
        if not path.name.startswith("bell"):
            path = OUT/("bell_"+path.name)
        files[path] = refinish(subset(ROOT/reg["models"][key], wanted, stand=True), BRIGHT)
        doc["models"][key] = "res://"+path.relative_to(HERE.parent).as_posix()
    chapters = ASSETS/"manual-chapters.json"
    text_in = chapters.read_text()
    after = "booster_covers_second"
    for unit, drawings in pages.items():
        turn = build(doc, unit, drawings, chest["parts"])
        owner = crane.BELLS[unit]
        for name, title, rows in sections(owner, doc["assemblies"][owner]["manual"], drawings, turn):
            if unit == 2:
                title = "Second bell wall" if name == bell_wall.STAGE else "Second "+title.lower()
                name += "_second"
            text_in = chapter(text_in, name, title, after, rows)
            after = name
    for name in ("bell-turnover", "bell-bed"):
        glb = name+".glb"
        files[ASSETS/"rig-kit"/glb] = (ROOT/"models/rigs"/name/glb).read_bytes()
    crane.register(doc)
    check_bell_pair.audit(reg, doc, json.loads(text_in))
    files[OUT/"bell.json"] = text(doc).encode()
    files[chapters] = text_in.encode()
    return files


def sections(owner, manual, pages, turn):
    steps = [[owner, i] for i in range(len(manual))]
    def start(page):
        return next(i for i, row in enumerate(manual) if pages[page][0] in row["slots"])
    return ((STAGE, TITLE, steps[:start(2)]),
            (bell_wall.STAGE, bell_wall.TITLE, steps[start(2):start(4)]),
            (bell_cooling.STAGE, bell_cooling.TITLE, steps[start(4):start(5)]),
            (bell_cooling.HOOP_STAGE, bell_cooling.HOOP_TITLE, steps[start(5):start(6)]),
            (bell_mouth.STAGE, bell_mouth.TITLE, steps[start(6):start(7)]),
            (bell_mouth.FILL_STAGE, bell_mouth.FILL_TITLE, steps[start(7):start(8)]),
            (bell_shield.STAGE, bell_shield.TITLE, steps[start(8):start(9)]),
            (bell_shield.LIP_STAGE, bell_shield.LIP_TITLE, steps[start(9):turn]),
            (bell_turn.STAGE, bell_turn.TITLE, steps[turn:]))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    for path, data in generate().items():
        if args.check:
            assert path.exists() and path.read_bytes() == data, path
        else:
            path.write_bytes(data)
    print("BELL", "OK" if args.check else "written")
