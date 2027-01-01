"""The bridge uses the head bench, then travels as one group on the stand."""
from itertools import groupby


def build(stock, frame, homes, rows):
    slots, strokes = frame["slots"], frame["strokes"]
    sources = stock["sources"]
    kinds = {i["instance_id"]: i["kind"] for i in stock["items"]}
    frame["milestones"]["skull"] = list(slots)
    context = []

    def control(cmd, label, contact, axis=None, load="", **extra):
        strokes[cmd] = dict(label=label, grip=sources[contact]["family"], contact=contact,
                            after=next(reversed(slots)), axis=axis or [0, 0, 0], load=load, **extra)
        objective = dict(op="operate", machine="head_hoist", command=cmd,
                         completed_by=dict(machine="head_hoist", owner="@self", turned=cmd))
        if load:
            objective["slots"] = [load]
        objectives.append(objective)

    def parts(ids):
        for kind, group in groupby(ids, kinds.get):
            run = list(group)
            for uid in run:
                spec = dict(accepts=kind, pose_source=uid, requires=list(slots)[-1:], page="bridge", plate=index < 87)
                if kind in stock["parts"]:
                    spec["label"] = stock["parts"][kind]["title"]
                if sources[uid]["kg"] < .5:
                    spec["collision_shapes"] = []
                # Sight the exposed head, not the middle of the buried shank.
                if kind == "r-5012":
                    spec["target_offset"] = [0,.006,0]
                if kind == "h-10065":
                    spec["target_offset"] = [0,.038,0]
                if uid in homes:
                    cmd = "offer_" + kind + "_" + uid[-3:]
                    down = kind in ("hd-701", "hd-705")
                    name = {"hd-701":"plate", "hd-702":"rib", "hd-703":"pad", "hd-705":"handle", "hd-723":"cable"}[kind]
                    control(cmd, ("Lower the " if down else "Lift the ")+name, uid,
                            [0, -1 if down else 1, 0], uid)
                    spec.update(stroke=cmd, support_required=True, source_supports=[homes[uid]])
                elif len(run) >= 4 and sources[uid]["carry"] == "pocket":
                    spec["sweep"] = run[0]
                slots[uid] = spec
            if run[0] not in homes:
                objectives.append(dict(op="fit", slots=run))

    def instrument(owner, label, after):
        root = stock["order"][{"head_eye":22, "head_second":79, "head_range":58}[owner]]["slots"][0]
        slots[root] = dict(assembly=owner, milestone="ready", pose_source=root, label=label,
                           requires=after, page="bridge")
        objectives.append(dict(op="fit", slots=[root]))
        return root

    for index in range(85, 98):
        row, page = rows[index], stock["order"][index]
        assert page["title"] == row["title"]
        ids = page["slots"]
        start = len(slots)
        objectives = []
        key = page["page"]
        if key == "ribs":
            parts(ids)
        elif key == "pads":
            parts(ids)
        elif key == "runners":
            parts(ids)
            control("press_shoes", "Press the shoes", ids[-1], [0,-1,0])
        elif key == "latch":
            # Seat each housing with its long screws before closing the cover.
            parts(ids[:2]+ids[14:18]+ids[2:14]+ids[18:])
            for side, bolt in zip(("right", "left"), ids[4:6]):
                control("test_"+side, "Push the bolt", bolt, [-1 if side=="right" else 1,0,0])
        elif key == "mounts":
            parts(ids[:8])
            control("seat_plate", "Lower the plate", handles[0], [0,-1,0])
            for i in range(4):
                parts(ids[8+i::4])
        elif key == "plug":
            parts(ids[:3]+ids[-2:]+ids[14:-2]+ids[3:14])
            control("snap_cap", "Press the cap", ids[13], [0,0,1])
        elif key == "angle":
            for shell, insert in zip(ids[:3], ids[3:]):
                parts([shell,insert])
            plugs = ids[:3]
        elif key == "eyes":
            # The two look alike on their deck: either may be carried over first.
            after = list(slots)[-1:]
            for owner, side in (("head_eye","right"), ("head_second","left")):
                root = instrument(owner, "Camera", after)
                control("drop_"+side, "Lower the camera", root, [0,-1,0], child=owner, part="HD-648")
                control("lock_"+side, "Turn the camera", root, child=owner, part="HD-648")
        elif key == "finder":
            finder = instrument("head_range", "Range finder", list(slots)[-2:])
            control("pull_mast", "Pull the knob", finder, [1,0,0], child="head_range", part="HD-672")
            control("fold_mast", "Fold the mast", finder, [0,-1,1], child="head_range", part="HD-694")
            control("seat_finder", "Lower the finder", finder, [0,-1,0], child="head_range", part="HD-661")
            parts(ids)
        elif key == "lift":
            control("bring_bridge", "Bring the bridge", handles[1], [0,0,-1])
            control("raise_bridge", "Lift the bridge", handles[1], [0,1,0])
            control("enter_rails", "Push the handles", handles[1], [0,0,1])
        elif key == "leads":
            for i, uid in enumerate(plugs):
                control("connect_"+str(i), "Push the plug", uid, [0,1,0])
        elif key == "home":
            control("bridge_home", "Push the handles", handles[1], [0,0,1])
        elif key == "mast":
            control("mast_up", "Lift the mast", finder, [0,1,0], child="head_range", part="HD-674")
        if key == "pads":
            handles = ids[13:15]
        placed = list(slots)[start:]
        view = dict(title=row["title"], sources=placed or context, context=context[:] if placed else [],
                    offsets={}, direction=[.45,-.55 if key in ("plug","leads","angle","latch") else .55,-1], up=[0,1,0])
        frame["manual"].append(dict(title=row["title"], goal=row["goal"], slots=placed,
                                    view="components", objectives=objectives, diagram_views=[view]))
        context.extend(placed)
    frame["milestones"]["bridge"] = list(slots)
