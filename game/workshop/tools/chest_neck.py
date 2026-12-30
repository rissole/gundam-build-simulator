"""The neck box: two pairs of trestles, carried from behind the chest racks to their place behind the floor stands; a nest
of webs with top plate, flange, spoke and ring nut, built in shoes on the west pair and flown from there onto the bottom
plate on the east one, where the end plates go on. author_chest_build.py puts the three builds into chest-build.json; the
trestles stay there for good (scripts/chest_trestles.gd). Design: design/torso/chest/parts/neck.md, pages 1 to 7, with one
pair: there the nest hangs from the crane while the shoes come off and the bottom plate goes under it. The ring nut goes on
first, as there: over the bottom plate nobody would see it."""
import chest_racks
import hoist_hold

GEAR, NEST, NECK, FOOT = "chest_gear", "chest_nest", "chest_neck", "chest_foot"
# What the workshop owns, drawn from the rig kit: a shoe that keeps a web upright, a trestle.
SHOE, TRESTLE = "wg-10", "wg-11"
UP = [0, 1, 0]
OVER, UNDER, SIDE, REAR = [.7, .9, 1], [.8, -.5, .9], [1, .6, .7], [.4, .6, 1]
NEST_ON, LAND = "neck_nest", "neck_nest_set"
screws = lambda first, last: [f"C-12050__CH{n:03d}" for n in range(first, last, 2)]
# Each build's pages: (title, its lots of pieces, goal, how the picture looks at it). A lot waits for the one before it.
PAGES = {
    GEAR: [("Trestles", [[f"WG-11__{n:03d}" for n in range(1, 5)], [f"WG-10__{n:03d}" for n in range(1, 5)]], "Carry the four trestles from behind the chest racks to their places and clip the shoes on one pair.", OVER)],
    NEST: [("Long webs", [["CH-351__001", "CH-351__002"]], "Lower both long webs into the shoes with the floor hoist.", OVER),
           ("Cross webs", [["CH-352__001", "CH-352__002"]], "Lower a cross web into the slots at each end of the long webs.", OVER),
           ("Spoke carrier", [["CH-353__001"], [f"C-12050__CH{n:03d}" for n in range(17, 21)]], "Hold the spoke carrier between the webs with the floor hoist and screw it on from both sides.", OVER),
           ("Top plate", [["CH-354__001"], ["D-20060__CH001", "D-20060__CH002"]], "Crane the top plate onto the webs and stand both dowels in it.", OVER),
           ("Flange", [["CH-355__001"], [f"H-16060__CH{n:03d}" for n in range(1, 5)]], "Crane the flange onto its dowels and screw it on from under the top plate.", SIDE),
           ("Spoke", [["CH-356__001"], ["CH-357__001"]], "Crane the spoke down into the flange and press its key in.", OVER),
           ("Ring nut", [["CH-358__001"], ["H-08050__CH001"]], "Screw the ring nut onto the spoke from below and secure it.", UNDER)],
    NECK: [("Bottom plate", [["CH-363__001"]], "Lay the bottom plate on the other pair of trestles with the floor hoist.", OVER),
           ("Nest on", [[NEST]], "Crane the finished nest onto the bottom plate.", OVER),
           ("End plates", [["CH-364__001"], [f"C-12050__CH{n:03d}" for n in range(21, 25)], ["CH-365__001"], [f"C-12050__CH{n:03d}" for n in range(25, 29)]],
            "Slide the front plate and the rear plate against the webs from the parts trolley and screw them on.", REAR),
           ("Cable tray", [["CH-366__001"], ["H-06020__CH001", "H-06020__CH002"]], "Slide the cable tray in through the rear window, up to the spoke, and screw it down.", OVER),
           ("First side plate", [["CH-367-R__001"], screws(29, 45), ["L-12016__CH003", "L-12016__CH004"]], "Hold the side plate against the box with the floor hoist and screw it on. Close its two lifting holes with low screws.", SIDE),
           ("Second side plate", [["CH-367-L__001"], screws(30, 45), ["L-12016__CH001", "L-12016__CH002"]], "Hold the other side plate against the box, screw it on and close its lifting holes.", [-1, .6, .7]),
           ("Underside cover", [["CH-371__001"], ["OR-400__CH001"]], "Push the cover up into the bottom plate, turn it a quarter and press its seal in.", UNDER),
           ("Spoke's top", [["CH-375__001"], ["H-08060__CH001", "H-08060__CH002"], ["CH-372__001"]], "Set the yellow front key into the spoke, screw it on and press the bore bush into its top.", [.5, .7, -1]),
           ("Window", [["OR-280__CH001"], ["CH-373__001"], [f"H-08030__CH{n:03d}" for n in range(1, 5)]], "Close the rear plate's window: seal, cover and four screws.", REAR)],
    FOOT: [("Foot and key", [["CH-361__001"], ["CH-362__001"], ["H-06040__CH001", "H-06040__CH002"]], "Push the foot off the parts trolley onto the empty trestles, upside down. Press the yellow key into its slot and screw it in.", OVER)]}
# What goes on the chest itself, the foot first: over its four lugs the neck comes straight down, with no screw hidden (neck.md).
# (title, the crane's load, what holds it before the crane lets go, what comes after that, goal, how the picture looks at it).
ON = [("Foot on", FOOT, [[f"W-24__CH{n:03d}" for n in range(9, 13)], [f"H-24100__CH{n:03d}" for n in range(5, 9)]], [], "Crane the foot onto the shoulder beam: it turns over in its straps. Screw it down, then let it go.", REAR),
      ("Neck on", NECK, [[f"CH-368__{n:03d}" for n in range(1, 5)]], [[f"H-08060__CH{n:03d}" for n in range(3, 7)]], "Crane the neck down over the foot. Drive in the four yellow pins, let the neck go and screw the pins in.", REAR),
      ("Earth strap", None, [["CH-374__001"], ["H-10020__CH001", "H-10020__CH002"]], [], "Screw the copper earth strap over the joint of neck and foot.", REAR)]
FLIGHTS = {FOOT: "neck_foot", NECK: "neck_on"}
FLOWN, LANDS = (NEST, FOOT, NECK), "chest_neck_on"
# The game's stages: their chapter and the pages of each build in it.
STAGES = {"chest_neck": ("Neck box", {GEAR: (0, 1), NEST: (0, 7), NECK: (0, 3)}), "chest_neck_walls": ("Neck walls", {NECK: (3, 9)}), "chest_neck_on": ("Neck on", {FOOT: (0, 1)})}
# The design's pages on the chest.
LATE = ("carry", "land", "footup", "strap")
BOXED = "boxed"    # the milestone of the neck's own pages of the first
# The chest's frame has its middle over the feet; each build's own frame is on its underside, and stands here in the hall.
FRAMES = {GEAR: [0, 0, 0], NEST: [0, 14.875, 0], NECK: [0, 14.8495, 0], FOOT: [0, 14.7125, .8]}
# West of where the crane's platform comes down for the booster's axles: with its zones it reaches x -4.88 (axle_ride_test).
# The foot's frame is its own middle: it lies upside down across the west pair, a lug's tip on each end of both beams, between the shoes.
PLACES = {GEAR: [-5.5, 0, 19.6], NEST: [-8.2, 1.0, 19.6], NECK: [-5.5, 1.0, 19.6], FOOT: [-8.2, 1.0925, 19.685]}
LAID = {FOOT: [180, 90, 0]}
BEDS = {GEAR: "chest_gear_floor", NEST: "chest_nest_bed", NECK: "chest_neck_bed", FOOT: "chest_foot_bed"}
TITLES = {GEAR: "Trestles", NEST: "Neck nest", NECK: "Neck box", FOOT: "Neck foot"}
# Under each build two beams, .10 wide, this far from its frame's middle; the shoes' middles, on the west pair's.
BEAMS, SHOES = [-.36, .53], [-.25, .25]
_east = PLACES[NEST][0] - PLACES[GEAR][0]
# A shoe's knob is on its outer side.
SPOTS = {**{f"WG-11__00{k + 1}": ([x, 0, dz], 0) for k, (x, dz) in enumerate((x, dz) for x in (round(_east, 4), 0) for dz in BEAMS)},
         **{f"WG-10__00{k + 1}": ([round(_east + dx, 4), 1.0, dz], 0 if dx > 0 else 180) for k, (dx, dz) in enumerate((dx, dz) for dz in BEAMS for dx in SHOES)}}
KIT = {SHOE: "trestle_shoe", TRESTLE: "trestle"}
# What has to be there before a build's first pieces, and what they say while it isn't: the trestles stand where the legs' knee
# forks and upper-leg beams wait for the crane.
STANDS_ON = {GEAR: ([(leg, slot) for leg in ("left_leg", "right_leg") for slot in ("fork", "spar")], "Finish the legs first"),
             NEST: ([(GEAR, f"WG-10__00{n}") for n in range(1, 5)], "Shoes first"), NECK: ([(GEAR, "WG-11__003"), (GEAR, "WG-11__004")], "Trestles first"),
             FOOT: ([(NECK, NEST)], "Crane the neck nest off")}
# Crane loads in the order they go: task -> (piece, title, its support in the rack, the build it goes onto).
CRANES = {"top_plate": ("CH-354__001", "Top plate", "chest_top_plate_rack", NEST), "neck_flange": ("CH-355__001", "Flange", "chest_flange_rack", NEST),
          "neck_spoke": ("CH-356__001", "Spoke", "chest_spoke_rack", NEST), NEST_ON: (NEST, "Neck nest", BEDS[NEST], NECK)}
# The magnets' places (design/torso/chest/parts/eyes.csv), in the load's own frame.
POINTS = {"CH-354__001": {"plate_front": [0, .0125, .505], "plate_rear": [0, .0125, -.585]},
          NEST: {"nest_right": [.355, .465, -.395], "nest_left": [-.335, .458, .53]},
          "CH-355__001": {"flange_front": [0, .03, -.33], "flange_rear": [0, .03, .33]},
          "CH-356__001": {"spoke_right": [.11, .3325, 0], "spoke_left": [-.11, .3325, 0]}}
# How far over its place it comes down straight: until the spoke's foot is over the flange.
STRAIGHT = {"CH-356__001": .8}
# Laid from above, the nest not yet there.
WAYS = {"ch-363": [0, .4, 0]}
# The west side plate: straight out from it stands the empty pair of trestles, so the hoist comes from beside them.
STOOD = {"ch-367-l": [-1, 0, 1]}
# Wound up from below: it starts a thread's length lower. The cover is pushed right up and only turned.
WOUND = {"ch-358": dict(rise=-.05, turns=4, at=[-.0175, -.0175], radius=.17), "ch-371": dict(rise=-.001, turns=.25, at=[-.017, -.017], radius=.15, verb="Turn")}
WIND_FIRST = {"ch-358": "Screw on the ring nut", "ch-371": "Turn the cover"}
RELAYED = ["ch-351", "ch-352", "ch-353"]
# The spoke carrier lies deep between the webs: it is aimed at where their upper edges are. The bush lies in the spoke's bore, over
# the player's eyes: at the spoke's rim. The ring nut's lock screw goes up between the webs: at the level of their lower edges, past
# which a crouched player sees.
AIMS = {SHOE: [0, .06, 0], TRESTLE: [0, .94, 0], "ch-352": [0, .19, 0], "ch-353": [0, .33, 0], "ch-372": [0, .05, 0], "H-08050__CH001": [0, .05, 0],
        # On the chest over their heads: what goes in from above at its upper end, the pins and their screws at their outer one.
        "washer": [0, .026, 0], "h-24100": [0, .024, 0], "ch-368": [.031, 0, 0], "h-08060": [0, .012, 0]}


def ring(x, z, y0, y1, hole, at=0):
    """A plate with a square hole of half width `hole`, whose middle is `at` along z."""
    return [[-x, x, y0, y1, -z, at - hole], [-x, x, y0, y1, at + hole, z], [-x, -hole, y0, y1, at - hole, at + hole], [hole, x, y0, y1, at - hole, at + hole]]


# As [x0, x1, y0, y1, z0, z1] in a piece's own frame. The spoke goes down through flange, top plate and carrier.
SIDE_PLATE = [[-.0125, .0125, -.15, .34, -.715, .715], [-.0125, .0125, -.34, -.15, .415, .715]]
SOLIDS = {"ch-367-r": SIDE_PLATE, "ch-367-l": SIDE_PLATE, "ch-353": ring(.238, .218, -.02, .02, .16), "ch-354": ring(.455, .69, -.0105, .0125, .2, -.235), "ch-355": ring(.40, .40, -.028, .03, .21),
          "ch-356": [[-.17, .17, -.245, .15, -.17, .17], [-.14, .14, -.3325, -.245, -.14, .14], [-.14, .14, .15, .3325, -.14, .14]],
          # The rear plate's window, .14 to either side: the tray goes in through it.
          "ch-365": [[-.455, -.14, -.22, .22, -.0125, .0125], [.14, .455, -.22, .22, -.0125, .0125], [-.14, .14, -.22, -.16, -.0125, .0125], [-.14, .14, .12, .22, -.0125, .0125]],
          # Plate, four lugs. The key's slot is open below.
          "ch-361": [[-.48, .48, -.0525 - .02, -.0525, -.15, .15], [-.48, .48, -.0925, -.0725, -.15, -.02], [-.48, .48, -.0925, -.0725, .02, .15],
                     *[[x0, x1, -.0525, .0925, z0, z1] for x0, x1 in ((-.4545, -.411), (.411, .4545)) for z0, z1 in ((-.15, -.07), (.06, .15))]],
          "ch-358": ring(.18, .18, -.0175, .0175, .15), "ch-363": ring(.455, .5525, -.0105, .0125, .2, -.0975)}


def gear():
    """The two kinds and their four pieces, as chest-parts.json has the chest's."""
    kinds = {SHOE: dict(name="Web shoe", kg=2.4, carry=("hand", "hand"), solids=[[-.038, -.014, 0, .12, -.055, .055], [.014, .038, 0, .12, -.055, .055], [-.03, .03, -.06, 0, -.065, -.05], [-.03, .03, -.06, 0, .05, .065]]),
             TRESTLE: dict(name="Trestle", kg=34.0, carry=("two_hand", "two-hand"), solids=chest_racks.TRESTLE_SOLIDS)}
    boxes = lambda solids: [dict(type="box", position=[round((b[k] + b[k + 1]) / 2, 4) for k in (0, 2, 4)], size=[round(b[k + 1] - b[k], 4) for k in (0, 2, 4)]) for b in solids]
    parts = {kind: dict(family=kind.upper(), variant="chest", title=f"{kind.upper()} · {row['name']}", short_title=row["name"], finish="painted steel", carry_class=row["carry"][0], carry=row["carry"][1],
                        kg=row["kg"], collision_shapes=boxes(row["solids"])) for kind, row in kinds.items()}
    items = [dict(instance_id=uid, source_id=uid, part_id=uid[:5], kind=uid[:5].lower()) for uid in SPOTS]
    sources = {uid: dict(family=uid[:5], kit=KIT[uid[:5].lower()], position=at, quaternion=[0, 1, 0, 0] if turn else [0, 0, 0, 1]) for uid, (at, turn) in SPOTS.items()}
    return parts, items, sources


def offset(build):
    """From the chest's frame to the hall, for what stands in `build`."""
    return [round(a - b, 4) for a, b in zip(PLACES[build], FRAMES[build])]


def uids(build=None):
    return [uid for ident in ([build] if build else PAGES) for page in PAGES[ident] for lot in page[1] for uid in lot if uid not in PAGES]


def seat(chest, uid, build):
    at = FRAMES[uid] if uid in FRAMES else chest["sources"][uid]["position"]
    return [round(a + b, 4) for a, b in zip(at, offset(build))]


def build(chest, trip, ident):
    """`chest` with the gear in it."""
    design = {row["page"]: row["slots"] for row in chest["order"] if row["sub"] == "neck"}
    assert ident == GEAR or set(uids(ident)) <= {uid for page, row in design.items() if page not in LATE for uid in row}, "a page of the neck names a piece from another"
    assert set(uids()) - set(uids(GEAR)) == {uid for page, row in design.items() if page not in LATE for uid in row}, "every piece of the neck once"
    items = {item["instance_id"]: item["kind"] for item in chest["items"]}
    shared = set(chest["shared_kinds"].values())
    task_of = {load: task for task, (load, *_) in CRANES.items()}
    drawn = lambda lots: [piece for lot in lots for uid in lot for piece in (uids(uid) if uid in PAGES else [uid])]
    slots, manual, shown, before = {}, [], [], []
    for title, lots, goal, direction in PAGES[ident]:
        objectives = []
        for lot in lots:
            for uid in lot:
                if uid in PAGES:
                    slots[uid] = {"assembly": uid, "milestone": "ready", "label": TITLES[uid], "pose_source": uids(uid)[0], "child_anchor_slot": uids(uid)[0], "requires": list(before)}
                else:
                    kind = items[uid]
                    slots[uid] = {"accepts": kind, "pose_source": uid, "requires": list(before), **({} if kind in shared else {"label": chest["parts"][kind]["title"]})}
                    carry = chest["parts"][kind]["carry"] if kind not in shared else ""
                    if carry == "hoist":
                        slots[uid].update(support_required=True, source_supports=["floor_hoist"], way=WAYS.get(kind, chest["ways"][uid][-1]), **({"stood": STOOD[kind]} if kind in STOOD else {}))
                    if carry == "trolley":
                        slots[uid].update(support_required=True, source_supports=["parts_trolley"])
                    if kind in WOUND:
                        slots[uid].update(wind=WOUND[kind], render="separate")
                    if before and items.get(before[0]) in WOUND:
                        slots[uid].update(requires_state={"machine": "thread_wind", "state": {f"wound:{ident}.{before[0]}": True}}, state_refusal=WIND_FIRST[items[before[0]]], fitting_only=True)
                    aim = AIMS.get(uid, AIMS.get(kind))
                    if aim:
                        slots[uid]["target_offset"] = aim
                if ident in STANDS_ON and not before:
                    under, refusal = STANDS_ON[ident]
                    slots[uid].update(requires_state={"all": [{"owner": owner, "slot": one} for owner, one in under]}, state_refusal=refusal, **({"fitting_only": True} if ident == GEAR else {}))
                if uid in task_of:
                    slots[uid].update(support_required=True, source_supports=["crane_rigging"])
                    objectives += trip(task_of[uid], uid)
            if lot[0] not in task_of:
                objectives.append({"op": "fit", "slots": lot})
            if items.get(lot[0]) in WOUND:
                objectives.append({"op": "operate", "machine": "thread_wind", "command": "shut" if "verb" in WOUND[items[lot[0]]] else "wind", "completed_by": {"machine": "thread_wind", "state": {f"wound:{ident}.{lot[0]}": True}}})
            before = lot
        objectives = hoist_hold.page(chest, {uid: {"kind": kind} for uid, kind in items.items()}, slots, objectives, ident)
        flown = task_of.get(lots[0][0])
        manual.append({"title": title, "goal": goal, "slots": [uid for row in objectives for uid in ([row["slot"]] if row["op"] == "seat" else row.get("slots", []))], "view": "components", "objectives": objectives,
                       **({"machine_scope": {"service_crane": {"task": flown}},
                           "completed_by": {"all": [{"machine": "service_crane", "task": flown, "phase": "released"}] + [{"owner": ident, "slot": uid} for lot in lots[1:] for uid in lot]}} if flown else {}),
                       "diagram_views": [{"title": title, "sources": drawn(lots), "context": list(shown), "offsets": {}, "direction": direction, "up": UP, "context_padding": .06}]})
        shown += drawn(lots)
    boxed = {BOXED: [uid for page in manual[:STAGES["chest_neck"][1][NECK][1]] for uid in page["slots"]]} if ident == NECK else {}
    return {"title": TITLES[ident], "carry_class": "equipment", "milestones": {"ready": list(slots), **boxed, **{task + "_set": [load] for task, (load, _, _, onto) in CRANES.items() if onto == ident}},
            "work_locations": ["support"], "render_groups": True, "slots": slots, "manual": manual}


def on_chest(chest, trip, before, gate, fitted):
    """What the chest base gets of it: (its slots, its pages, its milestones). `before`: what is on the chest by then."""
    items = {item["instance_id"]: item["kind"] for item in chest["items"]}
    shared = set(chest["shared_kinds"].values())
    design = {row["page"]: row["slots"] for row in chest["order"] if row["sub"] == "neck"}
    slots, manual, sets, shown = {}, [], {}, list(fitted)
    for title, load, held, after, goal, direction in ON:
        task, objectives = FLIGHTS.get(load), []
        delivered = {"machine": "service_crane", "task": task, "phase": "delivered"}
        if load:
            anchor = uids(load)[0]
            slots[load] = {"assembly": load, "milestone": "ready", "label": "Neck" if load == NECK else TITLES[load], "pose_source": anchor, "child_anchor_slot": anchor, "requires": list(before),
                           "support_required": True, "source_supports": ["crane_rigging"], **gate}
            objectives = [row for row in trip(task, load)]
            for row in objectives[:-1]:
                row["completed_by"] = delivered
            before = [load]
        for lot in held + after:
            for uid in lot:
                kind = items[uid]
                slots[uid] = {"accepts": kind, "pose_source": uid, "requires": list(before), **({} if kind in shared else {"label": chest["parts"][kind]["title"]}), **gate}
                aim = AIMS.get(uid, AIMS.get(kind))
                if aim:
                    slots[uid]["target_offset"] = aim
            before = lot
        rows = [{"op": "fit", "slots": lot} for lot in held]
        if load:   # The crane lets go once they hold it.
            objectives[-1:-1] = rows
            sets[task + "_set"] = [load] + held[-1]
        else:
            objectives += rows
        objectives += [{"op": "fit", "slots": lot} for lot in after]
        rest = [uid for lot in held + after for uid in lot]
        drawn = (whole(load) if load else []) + rest
        manual.append({"title": title, "goal": goal, "slots": ([load] if load else []) + rest, "view": "components", "objectives": objectives,
                       **({"machine_scope": {"service_crane": {"task": task}},
                           "completed_by": {"all": [{"machine": "service_crane", "task": task, "phase": "released"}] + [{"owner": "chest_base", "slot": uid} for uid in rest]}} if load else {}),
                       "diagram_views": [{"title": title, "sources": drawn, "context": list(shown), "offsets": {}, "direction": direction, "up": UP, "context_padding": .08}]})
        shown += drawn
    used = [uid for uid in slots if uid in items]
    assert sorted(used) == sorted(uid for page, row in design.items() if page in LATE for uid in row), "every piece of the design's last pages once"
    return slots, manual, dict(sets, necked=list(slots))


def whole(ident):
    """Every piece of a build, the nest in the neck included."""
    return [piece for uid in (uid for page in PAGES[ident] for lot in page[1] for uid in lot) for piece in (whole(uid) if uid in PAGES else [uid])]


def steps():
    """stage -> [chapter, its pages], as author_chest_build.py has them."""
    assert [(ident, n) for _, span in STAGES.values() for ident in span for n in range(*span[ident])] == [(ident, n) for ident in PAGES for n in range(len(PAGES[ident]))]
    return {stage: [chapter, [[ident, n] for ident, ends in span.items() for n in range(*ends)]] for stage, (chapter, span) in STAGES.items()}


def flights(landing):
    """Foot and neck onto the chest. `landing`: a point of the chest's frame on the lowered lift, in the hall. The foot hangs upside
    down in the straps of the lifting bar and turns over as it is lifted (scripts/foot_sling.gd); the crane holds both until they are fastened."""
    on = lambda ident, title: {"task": FLIGHTS[ident], "title": title, "load_uid": ident, "owner": "chest_base", "slot": ident, "secured": FLIGHTS[ident] + "_set", "support": BEDS[ident],
                               "position": PLACES[ident], "rotation": LAID.get(ident, [0, 0, 0]), "seat": landing(FRAMES[ident]), "seat_rotation": [0, 0, 0], "payload": "assembly", "source": "chest_trestles", "held": True}
    return [{**on(FOOT, "Neck foot"), "points": {"strap_left": [-.25, 0, 0], "strap_right": [.25, 0, 0]}, "handles": {"strap_left": [-.48, .03, 0], "strap_right": [.48, .03, 0]}, "sling": 2.5, "rolled": [0, 90, 0], "straight": .3},
            {**on(NECK, "Neck"), "points": {"neck_rear": [0, .4835, .555], "neck_front": [0, .5345, -.33]}, "straight": .6}]


def held():
    """The crane's pieces and the rack support each lies on."""
    return {uid: support for uid, _, support, _ in CRANES.values() if uid not in PAGES}


def cranes(chest):
    out = []
    for task, (uid, title, support, onto) in CRANES.items():
        number = uid.split("__")[0]
        at, turn = (PLACES[uid], 0) if uid in PAGES else chest_racks.lies(number)[0]
        out.append({"task": task, "title": title, "load_uid": uid, "owner": onto, "slot": uid, "secured": task + "_set", "support": support, "position": at, "rotation": [0, turn, 0],
                    "seat": seat(chest, uid, onto), "seat_rotation": [0, 0, 0], "points": POINTS[uid], "receiver": "chest_trestles",
                    **({"payload": "assembly", "source": "chest_trestles"} if uid in PAGES else {}), **({"straight": STRAIGHT[uid]} if uid in STRAIGHT else {})})
    return out


def parents():
    return [{"id": ident, "definition": ident, "label": TITLES[ident], "location": "support:" + BEDS[ident], "frame_offset": [-c for c in FRAMES[ident]],
             "home": PLACES[ident], "home_rotation_degrees": LAID.get(ident, [0, 0, 0])} for ident in PAGES]


def supports():
    return {bed: {"assemblies": [ident], "assembly_ids": [ident]} for ident, bed in BEDS.items()}


def floor():
    """What lies where (scripts/chest_trestles.gd), and the stock behind rack B1 (scripts/chest_racks.gd)."""
    return dict(builds={ident: dict(bed=BEDS[ident], at=PLACES[ident], turn=LAID.get(ident, [0, 0, 0]), name=TITLES[ident].lower()) for ident in PAGES}, stock=chest_racks.gear())
