"""The shoulder beam: a build of its own, put together on the two floor stands behind the chest lift and
flown onto the chest as one load. author_chest_build.py puts it into chest-build.json and the chest's pages after it
come from chest_frame.py. Design: design/torso/chest/parts/skeleton.md, pages 8 and 9. The stands and the sling it
flies in: scripts/chest_stands.gd, beam_sling.gd.
"""
import hoist_hold

BEAM, ROOT, TITLE = "chest_beam", "CH-221__001", "Shoulder beam"
RACK, BED = "chest_channel_rack", "chest_stands_bed"
PAGE, LAND = "beam", "land"
# In the stands the beam lies on its front, its open back up.
LIES = [-90, 0, 0]
# Its frame there, over the stands' pads: the channel's front stands .205 before its middle.
PADS, FRONT = .85, .205
ABOVE, ENDS = ([.5, .7, 1], [0, 1, 0]), ([1, .5, .9], [0, 1, 0])
# (title, how many pieces of each lot, goal, how the picture looks at it: the directions are the chest's).
PAGES = [
    ("Beam channel", [1], "Raise the floor stands and crane the beam channel onto them.", ABOVE),
    ("Shoulder blocks", [2, 2], "Push a shoulder block into each end with the floor hoist, then drive its long pin.", ENDS),
    ("Beam webs", [4], "Lower four webs into the beam.", ABOVE),
    ("Neck pad", [1, 4], "Lower the neck pad into the beam with the floor hoist and screw it on from inside.", ABOVE),
]
GATE = {"requires_state": {"machine": "chest_stands", "state": {"loaded": True}}, "state_refusal": "Beam channel first", "fitting_only": True}
# The pad goes straight down; its screws draw the last 20 mm.
WAYS, SHORT = {"ch-224": [0, 0, .45]}, {"ch-224": [0, -.02, 0]}
# Solids in a piece's own frame, x0 x1 y0 y1 z0 z1. The channel's lower flange is open where the spine's tongues come through.
CHANNEL = [[-1.53, 1.53, -.22, .22, -.200, -.182], [-1.53, 1.53, .19, .22, -.182, .205],
           [-1.53, 1.53, -.22, -.19, -.182, .025], [-1.53, 1.53, -.22, -.19, .145, .205],
           [-1.53, -.19, -.22, -.19, .025, .145], [-.11, .11, -.22, -.19, .025, .145], [.19, 1.53, -.22, -.19, .025, .145]]
BLOCK = [[-.01, .16, -.22, .22, .01, .19], [-.16, -.01, -.188, .188, -.18, .19]]
SOLIDS = {"ch-221": CHANNEL, "ch-222": BLOCK}
# A web is aimed at by its upper edge: its middle lies behind the channel's flanges.
AIMS = {"d-30440": [0, .43, 0], "ch-223": [0, 0, .17]}
CHANNEL_TASK, BEAM_TASK = "beam_channel", "shoulder_beam"


def pieces(chest):
    """The design page's pieces, the right one of a pair first."""
    return next(page for page in chest["order"] if page["sub"] == "skeleton" and page["page"] == PAGE)["slots"]


def stands(place):
    """The beam's frame on the stands, whose middle stands at `place`."""
    return [place[0], round(PADS + FRONT, 4), place[2]]


def build(chest, ride):
    """The beam's definition; `ride` is author_chest_build.py's trip()."""
    items = {item["instance_id"]: item for item in chest["items"]}
    shared = set(chest["shared_kinds"].values())
    at = lambda uid: chest["sources"][uid]["position"]
    rest = list(pieces(chest))
    assert rest[0] == ROOT
    slots, manual, shown = {}, [], []
    for title, lots, goal, (direction, up) in PAGES:
        lots = [[rest.pop(0) for _ in range(count)] for count in lots]
        objectives = []
        for n, lot in enumerate(lots):
            for uid in lot:
                kind = items[uid]["kind"]
                part = chest["parts"].get(kind, {})
                under = min(lots[n-1], key=lambda other: sum((a-b)**2 for a, b in zip(at(uid), at(other)))) if n else ROOT
                slot = {"accepts": kind, "pose_source": uid, "requires": [] if uid == ROOT else [under]}
                if kind not in shared:
                    slot["label"] = part["title"]
                if uid != ROOT:
                    slot.update(GATE)
                if part.get("carry") == "hoist":
                    slot.update(support_required=True, source_supports=["floor_hoist"], way=WAYS.get(kind, chest["ways"][uid][-1]))
                if kind in AIMS:
                    slot["target_offset"] = AIMS[kind]
                slots[uid] = slot
            if lot != [ROOT]:
                objectives.append({"op": "fit", "slots": lot})
        objectives = hoist_hold.page(chest, items, slots, objectives, BEAM, SHORT, up=2)
        first = lots[0] == [ROOT]
        if first:
            objectives = [{"op": "operate", "machine": "chest_stands", "command": "up", "hide_when_met": True,
                           "completed_by": {"machine": "service_crane", "task": CHANNEL_TASK, "phase": "released"}}] + ride(CHANNEL_TASK)
        flat = [uid for lot in lots for uid in lot]
        manual.append({"title": title, "goal": goal, "slots": [uid for row in objectives for uid in row.get("slots", [])], "view": "components", "objectives": objectives,
                       **({"machine_scope": {"service_crane": {"task": CHANNEL_TASK}},
                           "completed_by": {"all": [{"machine": "service_crane", "task": CHANNEL_TASK, "phase": "released"}]}} if first else {}),
                       "diagram_views": [{"title": title, "sources": flat, "context": list(shown), "offsets": {}, "direction": direction, "up": up, "context_padding": .06}]})
        shown += flat
    assert not rest
    return {"title": TITLE, "root_slot": ROOT, "frame_source": ROOT, "carry_class": "equipment", "milestones": {"ready": list(slots)},
            "work_locations": ["support"], "render_groups": True, "slots": slots, "manual": manual}


def cranes(source, place, seat):
    """Both flights: the bare channel from the rack onto the stands, and the finished beam from there onto the chest,
    where it turns upright in its two straps on the way up. `source` is where the channel lies: [position, turn]."""
    on = stands(place)
    return [dict(task=CHANNEL_TASK, title="Beam channel", load_uid=BEAM, owner=BEAM, slot="", secured="", support=RACK, position=source[0], rotation=LIES,
                 seat=on, seat_rotation=LIES, points={"channel_left": [-.5, 0, -.182], "channel_right": [.5, 0, -.182]},
                 payload="assembly", receiver="chest_stands", receiver_support=BED),
            dict(task=BEAM_TASK, title=TITLE, load_uid=BEAM, owner="chest_base", slot=BEAM, secured="shoulder_beam_set", support=BED, position=on, rotation=LIES,
                 seat=seat, seat_rotation=[0, 0, 0], points={"strap_left": [-.25, 0, 0], "strap_right": [.25, 0, 0]}, handles={"strap_left": [-.5, 0, .205], "strap_right": [.5, 0, .205]}, straight=.6, clear=[-3.4, 11.36],
                 payload="assembly", source="chest_stands", sling=2.5)]
