"""Both cameras and folding range finder. Slots use the design's assembly frame, with the lens facing the aisle."""
import json
from pathlib import Path
from itertools import groupby

HERE = Path(__file__).resolve().parents[1]/"assets/head"
GOALS = [
    "Hang the camera foot on a free stand. Fit and lift the lock pin.",
    "Fit the bearings and turn the table.",
    "Fit the drive and spin the worm. Scroll to zoom in on the pin.",
    "Screw the saddle to the table.",
    "Drop the glasses into the lens tube.",
    "Lay the leaves around the iris base.",
    "Fit the slot ring and close the iris.",
    "Fit the iris motor and press on the gear.",
    "Fit the front barrel and seal the glass.",
    "Mount the picture board on the springs.",
    "Slide the rods through the yoke.",
    "Spin the focus wheel before fitting the gear.",
    "Slide the housing onto the saddle.",
    "Lay the lamp strips and fit the rim.",
    "Plug the cables into the signal board.",
    "Seal the cap. Test the eye and carry it to aisle 6.",
]
WORK = {"foot":"lift", "table":"turn", "worm":"wind", "iris":"close", "cap":"run"}


RANGE_WORK = {"hinge": ["press"], "catch": ["raise", "pull", "fold"],
              "aim": ["aim"], "prism": ["spin"],
              "join": ["unlock", "lower_mast", "unlatch", "raise_mast", "shelve"]}
RANGE_GOALS = [
    "Hang the foot on a free stand. Fit the socket, ring and buffers.",
    "Pin the mast base and press it down.",
    "Lower the base and fit the catch. Lift the base, pull the knob and fold the base.",
    "Lift the mast base. Scroll to zoom in on the clamp screws.",
    "Drop the glasses and spacers into the sender tube.",
    "Fit the glass and red filter in the receiver tube.",
    "Fit the lens plate. Turn the yellow screw to centre the spot.",
    "Fit the prism and spin the toothed ring.",
    "Fit the housing and wire the board.",
    "Seal the window and screw on the frame.",
    "Seat the housing and fit the bolts. Fold and lift the mast, then carry the finder to aisle 6.",
]


def build(eye, finder=False, second=False):
    sub = "range" if finder else "camera"
    owner = "head_range" if finder else "head_eye"
    title = "Range finder" if finder else "Robot's eye"
    machine = "range_drive" if finder else "eye_drive"
    pages = [p for p in eye["order"] if p["sub"] == sub and (finder or p["unit"] == [2 if second else 1])]
    goals = RANGE_GOALS if finder else GOALS
    if second:
        owner, title, machine = "head_second", "Second eye", "second_drive"
        goals = ["Fit the lock pin, table and worm.", "Fit the saddle, glass and board plate.",
                 "Fit the iris and barrel.", "Fit the picture board, rods and focus screw.",
                 "Fit the gears, housing and lamp carrier.", "Fit the lamps, signal board and rear cap. Test the eye and carry it to aisle 6."]
    kinds = {item["instance_id"]: item["kind"] for item in eye["items"]}
    root = pages[0]["slots"][0]
    slots, manual, shown, triggers = {}, [], [], {}
    for page, goal in zip(pages, goals, strict=True):
        pieces = page["slots"]
        objectives = []
        def operate(command):
            triggers[command] = shown[-1]
            objectives.append(dict(op="operate", machine=machine, command=command,
                                   completed_by=dict(machine=machine, owner="@self", turned=command)))
        for kind, group in groupby(pieces, kinds.get):
            if finder and page["page"] == "join" and kind == "l-06020":
                operate("seat")
            if finder and kind == "hd-671":
                operate("lower")
            if finder and kind == "hd-673":
                operate("release")
                operate("lift")
            ids = list(group)
            if kind == "hd-644" and not second:
                operate("focus")
            for uid in ids:
                spec = dict(accepts=kind, pose_source=uid, requires=shown[-1:])
                if kind == "hd-654":  # Front of the cable tunnel, through the lamp carrier.
                    spec["target"] = [-.01554, .23814, -.0975]
                if kind == "hd-640":  # Mouth of the lower ear, from behind.
                    spec["target_offset"] = [0, 0, .014]
                if page["page"] in ("housing", "again5") and kind == "h-06016":
                    at = eye["sources"][uid]["position"]
                    spec["target"] = [.043, .048, round(at[2]+.41, 5)]
                if kind in eye["parts"]:
                    spec["label"] = eye["parts"][kind]["title"]
                # Don't fill optical bores or the open space between rods with solid boxes.
                if uid != root and (not finder or kind not in ("hd-673", "hd-694", "hd-675")):
                    spec["collision_shapes"] = []
                slots[uid] = spec
                shown.append(uid)
            if root not in ids:
                objectives.append(dict(op="fit", slots=ids))
        if not finder and page["page"] in WORK:
            operate(WORK[page["page"]])
            if page["page"] == "cap":
                operate("shelve")
        if page["page"] == "again6":
            operate("run")
            operate("shelve")
        if finder:
            for command in RANGE_WORK.get(page["page"], []):
                operate(command)
        rear = page["page"] in ("again4","again6","irismotor","sensor","rods","focus","signal","cap")
        view = dict(title=page["title"], sources=pieces, context=shown[:-len(pieces)], offsets={},
                    direction=[.45,.55,1 if rear else -1], up=[0,1,0], context_padding=.02)
        manual.append(dict(title=page["title"], goal=goal, slots=[s for s in pieces if s != root],
                           view="components", objectives=objectives, diagram_views=[view]))
    definition = dict(title=title, carry_class="two_hand", interaction="components", root_slot=root,
                      frame_source=root, work_locations=["station"], milestones=dict(ready=list(slots)),
                      drawer_root=True, workbench_stands=True, station_hold=dict(rotation_degrees=[-78,180,0], position=[0,-.21,-.1]),
                      handling=dict(distance=.8), drive=machine, slots=slots, manual=manual, triggers=triggers)
    if finder:
        definition["station_hold"] = dict(rotation_degrees=[90,0,0], position=[0,.11,-.23])
    base = dict(id=owner, definition=owner, label=title, base=root, home=[0,0,0],
                home_rotation_degrees=[0,0,0], home_shelf=True, home_forward=0, finished_rest=eye["sources"][root]["family"])
    if second:
        base["behind"] = "head_eye"
    return dict(assemblies={owner:definition}, builds=[base], supports={}, items=[], sources={})


if __name__ == "__main__":
    stock = json.loads((HERE/"head-parts.json").read_text())
    doc = build(stock)
    import author_head_stand
    stand = author_head_stand.build(stock)
    doc["assemblies"].update(stand["assemblies"])
    doc["supports"].update(stand["supports"])
    doc["parents"] = stand["parents"]
    finder = build(stock, True)
    doc["assemblies"].update(finder["assemblies"])
    doc["builds"].extend(finder["builds"])
    second = build(stock, second=True)
    doc["assemblies"].update(second["assemblies"])
    doc["builds"].extend(second["builds"])
    (HERE/"eye-build.json").write_text(json.dumps(doc, indent=2, ensure_ascii=False)+"\n")
