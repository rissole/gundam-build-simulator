"""Camera one. Slots use the design's assembly frame, with the lens facing the aisle."""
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


def build(eye):
    kinds = {item["instance_id"]: item["kind"] for item in eye["items"]}
    root = eye["order"][0]["slots"][0]
    slots, manual, shown, triggers = {}, [], [], {}
    for page, goal in zip(eye["order"], GOALS, strict=True):
        pieces = page["slots"]
        objectives = []
        def operate(command):
            triggers[command] = shown[-1]
            objectives.append(dict(op="operate", machine="eye_drive", command=command,
                                   completed_by=dict(machine="eye_drive", owner="@self", turned=command)))
        for kind, group in groupby(pieces, kinds.get):
            ids = list(group)
            if kind == "hd-644":
                operate("focus")
            for uid in ids:
                spec = dict(accepts=kind, pose_source=uid, requires=shown[-1:])
                if kind == "hd-654":  # Front of the cable tunnel, through the lamp carrier.
                    spec["target"] = [-.01554, .23814, -.0975]
                if kind == "hd-640":  # Mouth of the lower ear, from behind.
                    spec["target_offset"] = [0, 0, .014]
                if page["page"] == "housing" and kind == "h-06016":
                    at = eye["sources"][uid]["position"]
                    spec["target"] = [.043, .048, round(at[2]+.41, 5)]
                if kind in eye["parts"]:
                    spec["label"] = eye["parts"][kind]["title"]
                # Don't fill optical bores or the open space between rods with solid boxes.
                if uid != root:
                    spec["collision_shapes"] = []
                slots[uid] = spec
                shown.append(uid)
            if root not in ids:
                objectives.append(dict(op="fit", slots=ids))
        if page["page"] in WORK:
            operate(WORK[page["page"]])
            if page["page"] == "cap":
                operate("shelve")
        rear = page["page"] in ("irismotor","sensor","rods","focus","signal","cap")
        view = dict(title=page["title"], sources=pieces, context=shown[:-len(pieces)], offsets={},
                    direction=[.45,.55,1 if rear else -1], up=[0,1,0], context_padding=.02)
        manual.append(dict(title=page["title"], goal=goal, slots=[s for s in pieces if s != root],
                           view="components", objectives=objectives, diagram_views=[view]))
    definition = dict(title="Robot's eye", carry_class="two_hand", interaction="components", root_slot=root,
                      frame_source=root, work_locations=["station"], milestones=dict(ready=list(slots)),
                      drawer_root=True, workbench_stands=True, station_hold=dict(rotation_degrees=[-78,180,0], position=[0,-.21,-.1]),
                      handling=dict(distance=.8), slots=slots, manual=manual, triggers=triggers)
    base = dict(id="head_eye", definition="head_eye", label="Robot's eye", base=root, home=[0,0,0],
                home_rotation_degrees=[0,0,0], home_shelf=True, home_forward=0, finished_rest="HD-601")
    return dict(assemblies=dict(head_eye=definition), builds=[base], supports={}, items=[], sources={})


if __name__ == "__main__":
    doc = build(json.loads((HERE/"head-parts.json").read_text()))
    (HERE/"eye-build.json").write_text(json.dumps(doc, indent=2, ensure_ascii=False)+"\n")
