"""Paired builds on the two free pads after the dock ring flies."""
import math
from chest_panel import panel_boxes

RAKE = math.degrees(math.atan(.2/1.21))
STAGE = "chest_frame_sides"
TITLE = "Core frame sides"
SIDES = ("frame_side_r", "frame_side_l")


def build(chest, bench, page, definitions):
    rows = {p["page"]: p["slots"] for p in chest["order"] if p["sub"] == "coreframe"}
    panel_boxes(chest, rows["p1"] + rows["p2"],
                {"CH-335-R", "CH-335-L", "CH-337-A", "CH-337-B-R", "CH-337-B-L"}, RAKE)
    for index, owner in enumerate(SIDES):
        side = ("Right", "Left")[index]
        root = rows["p1"][index]
        bench(owner, side+" side plate", root, owner+"_pad", [0, 180-RAKE, 90])
        spec = definitions[owner]
        spec["station_hold"]["turns"] = False
        spec.update(crane_when_ready=True, own_bench="the floor stands")
        spec["handling"]["distance"] = 1.3
        spec["slots"][root] = dict(accepts=root.split("__")[0].lower(), pose_source=root, requires=[])
        spec["milestones"]["ready"].append(root)
        previous = [root]

        def add(title, goal, groups):
            nonlocal previous
            step = page(owner, side+" "+title, goal, groups, previous, (.35, .4, -1))
            previous = step["slots"]
            return step

        strips = rows["p1"][2+index::2]
        step = add("side skin", "Lay the "+side.lower()+" skin face down on the floor stand. Press on the four rubber strips.", [strips])
        if not index:
            step["goal"] = "Raise the floor stands. "+step["goal"]
            raised = dict(machine="chest_stands", state={"raised": True})
            step["objectives"].insert(0, dict(op="operate", machine="chest_stands", command="up", completed_by=raised))
            step["completed_by"]["all"].append(raised)

        ladder = rows["p2"][index::2]
        add("ribs and posts", "Lay the four ribs on the rubber strips. Fit the inner and outer posts.",
            [ladder[:4], ladder[4:]])
        screws = rows["p3"][index::2]
        add("side plate screws", "Screw the posts and ribs to the skin from inside.", [screws[:6], screws[6:]])

        hanger, a, b, foot, c, d, rubber = rows["p4"][index::2]
        add("hanger and foot", "Bolt the hanger to the upper rib and the foot to the lower rib. Fit the foot pad.",
            [[hanger], [a, b], [foot], [c, d], [rubber]])

        stalk, cap, centre, a, b = rows["p5"][index::2]
        add("corner buffer", "Fit the stalk and rubber cap. Roll the plate over and fit the three dark screws.",
            [[stalk], [cap], [centre], [a, b]])

        # The head is at local +Y, including the three screws after the roll.
        # Aiming at the shank puts the target behind the plate at a grazing view.
        for uid, slot in spec["slots"].items():
            if uid.startswith("L-"):
                slot["target_offset"] = [0, .006, 0]
