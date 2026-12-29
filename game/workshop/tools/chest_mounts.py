"""The four cockpit mounts: one recipe, built four times on stand C of Workbench 2, each
carried to the chest's floor as soon as it is tested. author_chest_build.py puts them into
chest-build.json. Design: design/torso/chest/parts/mounts.md. Scripts: mount_latch.gd.
"""
MOUNT, STAND, COUNT = "chest_mount", "prep3", 4
TITLE = "Cockpit mount"
# What each manual page has of the design's, and how the picture looks at it. Directions are the chest's:
# x away from the cockpit (where the pull ring is), y up.
ABOVE, ASIDE = ([.7, .9, .5], [0, 1, 0]), ([1, .55, .5], [0, 1, 0])
PAGES = [
    ("Mount base", ["base"], "Hang a mount base on stand C and tap in both pins.", ABOVE),
    ("Rubber", ["rubber"], "Stack three rubber pads in the middle of the mount base, then set the dust skirt round them.", ABOVE),
    ("Latch body", ["body", "centre", "click"], "Lower the latch body over the pins. Screw in the centre bolt, then drop in the click spring and ball.", ABOVE),
    ("Slide and jaws", ["slide", "jaws"], "Push the cam slide in from the side. Drop both jaws on it and pin them.", ASIDE),
    ("Flag and end cap", ["flag", "cap"], "Push on the flag sleeve and both springs, then screw the end cap over them.", ASIDE),
    ("Pull ring", ["ring", "try"], "Pin on the pull ring. Pull it right out, then push it back in.", ASIDE),
    ("Guide cone", ["cone", "stud"], "Screw on the guide cone. Press in the test stud and lift the mount with it, then pull the ring to let it go.", ABOVE),
]
# The design's pages without pieces are worked by hand: what the player does, in order.
WORK = {"try": ["pull", "push"], "stud": ["test", "free", "shut"]}
# The pieces by the names mount_latch.gd knows them by, in the order of the design's pages.
SEATS = {"base": ["base", "pins", "pins"], "rubber": ["pads", "pads", "pads", "skirt"], "body": ["body"], "centre": ["bolt"],
         "click": ["click_spring", "ball"], "slide": ["slide"], "jaws": ["jaws", "jaws", "jaw_pins", "jaw_pins"], "flag": ["flag", "springs", "springs"],
         "cap": ["cap", "cap_screws", "cap_screws"], "ring": ["ring", "ring_pin"], "try": [], "cone": ["cone"]+["cone_screws"]*4, "stud": []}
# Seat -> what must be on before it.
AFTER = {"pins": ["base"], "pads": ["pins"], "skirt": ["pads"], "body": ["skirt"], "bolt": ["body"], "click_spring": ["bolt"], "ball": ["click_spring"],
         "slide": ["ball"], "jaws": ["slide"], "flag": ["jaw_pins"], "springs": ["flag"], "cap": ["springs"], "cap_screws": ["cap"],
         "ring": ["cap_screws"], "ring_pin": ["ring"], "cone": ["ring_pin"], "cone_screws": ["cone"]}
# Where a place is aimed at, in its piece's own frame (metres): what goes down inside the latch body, at the
# opening it goes through; a ring, on its rim.
AIM = {"bolt": [0, .062, 0], "click_spring": [0, .031, 0], "ball": [0, .024, 0], "slide": [.075, 0, 0], "jaws": [0, .008, 0], "jaw_pins": [0, .022, 0],
       "flag": [.013, 0, 0], "springs": [.013, 0, 0], "pads": [.030, .006, 0], "skirt": [.041, .014, 0], "ring": [.026, 0, 0]}
# What a hand or a sightline meets: the solids that aren't the plain box of the piece's own data.
SOLID = {"base": [[-.08, .08, -.015, -.005, -.08, .08], [-.02, .02, -.005, .015, -.02, .02]],
         "ring": [[.018, .034, -.006, .006, -.035, .035], [-.026, -.004, -.01, .01, -.012, .012]]}
OPEN = ["pins", "pads", "skirt", "bolt", "click_spring", "ball", "slide", "jaws", "jaw_pins", "flag", "springs", "cap_screws", "ring_pin", "cone_screws"]
# These move against each other as long as the latch is tried: slide_out, 14 mm along x; the jaws half of it.
MOVING = ["slide", "jaws", "jaw_pins", "flag", "springs", "cap", "ring", "ring_pin"]
# On the bench the pull ring faces the player and the top leans 25 degrees their way, 12 cm below the stand's middle.
HOLD = {"rotation_degrees": [0, -90, -115], "position": [0, .0148, -.1517]}
# The place on the floor each goes to, from its middle on the deck, right and rear being the player's.
PLACES = {1: "Rear right mount", 2: "Front right mount", 3: "Rear left mount", 4: "Front left mount"}
DECK_GOAL = "Carry the mount to the chest's floor and screw it down."


def solid(boxes):
    return [dict(type="box", position=[round((b[k]+b[k+1])/2, 4) for k in (0, 2, 4)], size=[round(b[k+1]-b[k], 4) for k in (0, 2, 4)]) for b in boxes]


def units(chest):
    """Design page -> the pieces of each of the four mounts on it."""
    out = {}
    for page in chest["order"]:
        if page["sub"] != "mounts":
            continue
        each = len(page["slots"]) // len(page["unit"])
        for n, unit in enumerate(page["unit"]):
            out.setdefault(page["page"], {})[unit] = page["slots"][n*each:(n+1)*each]
    for name, by in out.items():
        assert len(by) == COUNT, name
        kinds = [[uid.split("__")[0] for uid in by[unit]] for unit in sorted(by)]
        assert all(k == kinds[0] for k in kinds), name   # Four copies of the same mount.
    return out


def operate(command):
    return {"op": "operate", "machine": "mount_latch", "command": command, "completed_by": {"machine": "mount_latch", "owner": "@self", "turned": command}}


def fit(objectives, uid, kind):
    """`uid` with the pieces of its kind just before it."""
    last = objectives[-1] if objectives and objectives[-1]["op"] == "fit" else None
    if last and last["kind"] == kind:
        last["slots"].append(uid)
    else:
        objectives.append({"op": "fit", "slots": [uid], "kind": kind})


def bare(objectives):
    return [{k: v for k, v in o.items() if k != "kind"} for o in objectives]


def build(chest):
    """(definition, build records) of the mounts, named by the first one's pieces."""
    items = {item["instance_id"]: item for item in chest["items"]}
    own = {page: by[1] for page, by in units(chest).items()}
    seats = {}
    for page, names in SEATS.items():
        assert len(names) == len(own[page]), page
        for name, uid in zip(names, own[page]):
            seats.setdefault(name, []).append(uid)
    root = seats["base"][0]
    slots, manual, shown = {}, [], []
    for name, uids in seats.items():
        for i, uid in enumerate(uids):
            kind = items[uid]["kind"]
            before = [u for wait in AFTER.get(name, []) for u in seats[wait]]
            if name == "pads" and i:
                before = [uids[i-1]]
            if name == "jaw_pins":   # Each through its own jaw.
                before = [seats["jaws"][i]]
            slot = {"accepts": kind, "label": chest["parts"][kind]["title"], "pose_source": uid, "requires": before}
            if name in AIM:
                slot["target_offset"] = AIM[name]
            if name in OPEN:
                slot["collision_shapes"] = []
            if name in SOLID:
                slot["collision_shapes"] = solid(SOLID[name])
            slots[uid] = slot
    for title, pages, goal, (direction, up) in PAGES:
        pieces, objectives = [uid for page in pages for uid in own[page]], []
        for page in pages:
            for uid in own[page]:
                if uid != root:
                    fit(objectives, uid, items[uid]["kind"])
            objectives += [operate(command) for command in WORK.get(page, [])]
        if not manual:  # From the second mount on, the finished one is offered here.
            objectives[0].update(machine="mount_latch", command="swap")
        manual.append({"title": title, "goal": goal, "slots": [uid for uid in pieces if uid != root], "view": "components", "objectives": bare(objectives),
                       "diagram_views": [{"title": title, "sources": pieces, "context": list(shown), "offsets": {}, "direction": direction, "up": up, "context_padding": .02}]})
        shown += pieces
    definition = {"title": TITLE, "carry_class": "two_hand", "interaction": "components", "root_slot": root, "frame_source": root, "work_locations": ["station"],
                  "milestones": {"ready": list(slots)}, "only_station": STAND, "render_groups": True, "merge_after": "ready", "merge_mounted": True,
                  "station_hold": HOLD, "handling": {"distance": .8}, "slots": slots, "manual": manual,
                  "latch": {"seats": seats, "moving": [uid for name in MOVING for uid in seats[name]]}}
    builds = []
    for unit in range(1, COUNT+1):
        record = {"id": f"{MOUNT}_{unit}", "definition": MOUNT, "label": TITLE, "base": units(chest)["base"][unit][0], "home": [0, 0, 0], "home_rotation_degrees": [0, 0, 0],
                  "home_shelf": True, "home_forward": 0}
        if unit > 1:
            record["behind"] = f"{MOUNT}_{unit-1}"
        builds.append(record)
    return definition, builds


def shown(chest):
    """What later pages show of the mounts on the floor: their bases and the deck screws."""
    decks, bases = units(chest)["deck"], units(chest)["base"]
    return [uid for unit in PLACES for uid in [bases[unit][0]] + decks[unit]]


def deck(chest, before, gate, context):
    """The base's own pages with the mounts: (slots, manual pages). Each mount follows the one before it, so
    the manual never waits at a place another mount was put in."""
    decks, bases = units(chest)["deck"], units(chest)["base"]
    items = {item["instance_id"]: item for item in chest["items"]}
    shared = set(chest["shared_kinds"].values())
    slots, manual, shown = {}, [], list(context)
    state, refusal = gate
    down = {"requires_state": state, "state_refusal": refusal, "fitting_only": True}
    for unit, title in PLACES.items():
        name, hardware = f"mount_{unit}", decks[unit]
        slots[name] = {"assembly": MOUNT, "milestone": "ready", "label": TITLE, "pose_source": bases[unit][0], "requires": list(before), **down}
        washers, screws = hardware[:2], hardware[2:]
        for i, uid in enumerate(hardware):
            kind = items[uid]["kind"]
            # Down the wells of the cone: aimed at in their mouths, 9 cm over the base.
            slots[uid] = {"accepts": kind, **({} if kind in shared else {"label": chest["parts"][kind]["title"]}), "pose_source": uid,
                          "requires": [name] if uid in washers else [washers[i-2]], "target_offset": [0, .092 if uid in washers else .072, 0], "sight_depth": .11, **down}
        manual.append({"title": title, "goal": DECK_GOAL, "slots": [name]+hardware, "view": "components",
                       "objectives": [{"op": "seat", "slot": name}, {"op": "fit", "slots": washers}, {"op": "fit", "slots": screws}],
                       "diagram_views": [{"title": title, "sources": [bases[unit][0]]+hardware, "context": list(shown), "offsets": {}, "direction": [1, .9, .6], "up": [0, 1, 0], "context_padding": .08}]})
        before = screws
        shown += [bases[unit][0]]+hardware
    return slots, manual
