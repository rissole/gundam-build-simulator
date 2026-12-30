"""The long inner finger. One stock row per drawing, independent seats within a row."""
from pathlib import Path
import json

HERE = Path(__file__).resolve().parents[1]/"assets/arms"
GOALS = [
    "Hang a drive plate on a free stand. Fit the other plates, bushes and sensors.",
    "Fit the motors. Give each motor a quarter turn.",
    "Fit the worms and gears. Scroll to zoom in on the rings. Spin the brass gear.",
    "Bolt the quarter wheels to the bridges and fit the lead rings.",
    "Roll the finger to fit the cheeks and bushes on both sides, tip first.",
    "Fit the side screws. Scroll to zoom in.",
    "Fit the foot and push the pins through the hinges. Snap on the rings.",
    "Wind the crank to curl the finger. Wind it back to open the finger.",
    "Feed the lead into the tip. Pull it through to the foot.",
    "Bolt on the shoes and fingertip. Press on the pads.",
    "Snap on the knuckle covers. Bolt on the back plates. Curl the finger and carry it to aisle 5.",
]
WORK = {"motors":["tip","middle","base"], "worms":["spin"], "curl":["curl","open"],
        "lead":["thread"], "backs":["close","shelve"]}


def build(data):
    src = data["sources"]
    root = data["order"][0]["slots"][3]
    slots, pages, triggers = {}, [], {}
    previous = [root]
    for page,goal in zip(data["order"],GOALS,strict=True):
        key = page["page"]
        pieces = page["slots"]
        rows = {}
        for sid in pieces:
            rows.setdefault(src[sid]["family"],[]).append(sid)
        if key=="plates":rows["AR-541"].remove(root)
        if key=="cheeks":
            rows = {k:rows[k] for k in ("AR-553","AR-552","AR-551","AR-554")}
        if key=="shoes":
            rows = {k:rows[k] for k in ("AR-558","AR-560","AR-562","H-10040","AR-559")}
        if key=="backs":
            rows = {k:rows[k] for k in ("AR-568","AR-563","AR-564","AR-565","H-10040")}
        objectives = []
        context = list(slots)
        if key=="plates":
            slots[root] = dict(accepts="ar-541",pose_source=root,requires=[])
        for number,ids in rows.items():
            for sid in ids:
                spec = dict(accepts=number.lower(),pose_source=sid,requires=previous)
                if number=="AR-568":  # Saddle across the fork, clear of the pin.
                    spec["target_offset"] = [.1,.02,0]
                if number=="H-10040" and key=="backs":
                    # Aim at the mouths of the three pairs of screw wells.
                    # Shared screws are authored along local Y from the head seat.
                    mouth = [.310,.230,.188][src[sid]["segment"]-1]
                    spec["target_offset"] = [0,round(mouth-src[sid]["position"][0],6),0]
                if number=="AR-557":
                    spec["target_offset"] = [0,-.62,0]
                if number=="AR-556":  # Aim at the head, outside the fork.
                    spec["target_offset"] = [0,0,.127]
                if number.lower() in data["parts"]:spec["label"] = data["parts"][number.lower()]["title"]
                # Use the outside shells for handling. Leave space to aim into open bores.
                spec["collision_shapes"] = src[sid]["collision_shapes"] if number in {
                    "AR-541","AR-551","AR-552","AR-553","AR-555","AR-558","AR-560",
                    "AR-562","AR-563","AR-564","AR-565","AR-568","AR-559"} else []
                if number=="AR-555":
                    # Use the exposed square end even when the last side
                    # screw leaves the quadrant between the eye and the fork.
                    spec["target_offset"] = [-.051,.115,0]
                    # The fork is open between the two tines. A filled box
                    # would hide the saddle behind the flange's outer edge.
                    spec["collision_shapes"] = [
                        dict(type="box",size=[.278,.0125,.264],position=[0,.06125,0]),
                        dict(type="box",size=[.120,.055,.120],position=[-.051,.09,0]),
                        *[dict(type="box",size=[.170,.175,.028],position=[-.051,-.03,z])
                          for z in (-.118,.118)]]
                slots[sid] = spec
            objectives.append(dict(op="fit",slots=ids))
            previous = ids
        for command in WORK.get(key,[]):
            triggers[command] = previous
            objectives.append(dict(op="operate",machine="finger_drive",command=command,
                completed_by=dict(machine="finger_drive",owner="@self",turned=command)))
        view = dict(title=page["title"],sources=pieces or context,context=context if pieces else [],
                    offsets={},direction=[1,.3,.7],up=[0,0,1],context_padding=.02)
        pages.append(dict(title=page["title"],goal=goal,slots=[s for r in rows.values() for s in r],
                          view="components",objectives=objectives,diagram_views=[view]))
    definition = dict(title="Robot finger",carry_class="two_hand",interaction="components",root_slot=root,
                      frame_source=root,work_locations=["station"],milestones=dict(ready=list(slots)),
                      drawer_root=True,workbench_stands=True,station_hold=dict(rotation_degrees=[0,0,-90],position=[0,0,0]),
                      handling=dict(distance=.95),drive="finger_drive",slots=slots,manual=pages,triggers=triggers)
    base = dict(id="arm_finger",definition="arm_finger",label="Robot finger",base=root,
                home=[0,0,0],home_rotation_degrees=[0,0,0],home_shelf=True,home_forward=0,finished_rest="AR-541")
    return dict(assemblies=dict(arm_finger=definition),builds=[base],supports={},items=[],sources={})


if __name__=="__main__":
    doc = build(json.loads((HERE/"finger-parts.json").read_text()))
    (HERE/"finger-build.json").write_text(json.dumps(doc,indent=2,ensure_ascii=False)+"\n")
