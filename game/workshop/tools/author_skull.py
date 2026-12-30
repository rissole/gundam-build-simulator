"""Stand work after the finder. Coordinates are in the neck frame."""
from itertools import groupby

# Grips on the visible web, clear of the open centre.
GRIPS = {
    "113": (1.04, .745, .1), "112": (.975, 1.145, .1), "111": (1.016, 1.36, .1),
    "211": (.772, 1.64, .04), "212": (.395, 2.11, .04),
    "201": (.22, 1.66, .875), "202": (.568, 1.66, .69),
    "203": (.78, 1.66, .04), "204": (.6, 1.66, -.585),
    "205": (.24, 1.665, -.71),
    "103": (1.052, .72, .045),
    "102": (.98, 1.13, .045),
    "101": (1.022, 1.37, .045),
    "221": (.32, 1.3, -.967),
}


def dress(page, ids, stock, homes, seat, action, slots, commands, objectives):
    sources = stock["sources"]
    order = []

    def offer(uid, label, travel):
        family = sources[uid]["family"]
        cmd = homes[uid].replace("head_", "shell_")
        side = -1 if family.endswith("-L") else 1
        x, y, z = GRIPS[family[3:6]]
        offset = [travel[0]*side, *travel[1:]]
        action(cmd, label, family, [round(-v, 6) for v in offset], uid)
        commands[cmd]["handle"] = [side*x, y, z]
        seat(uid, homes[uid])
        slots[uid].update(stroke=cmd, travel=offset)
        order.append(uid)

    def fasten(pieces):
        for family, group in groupby(pieces, lambda u: sources[u]["family"]):
            run = list(group)
            if family == "HD-121":
                for uid in run:
                    seat(uid)
                    order.append(uid)
                    objectives.append(dict(op="fit", slots=[uid]))
                    cmd = "quarter_"+uid[-3:]
                    action(cmd, "Turn the stud", family)
                    commands[cmd]["contact"] = uid
                    travel = [round(v/30, 7) for v in stock["ways"][uid][0]]
                    slots[uid].update(stroke=cmd, travel=travel, turns=.25)
                continue
            for uid in run:
                seat(uid)
                order.append(uid)
                if len(run) >= 3:
                    slots[uid]["sweep"] = run[0]
            objectives.append(dict(op="fit", slots=run))

    if page == "hoops":
        for uid in ids:
            offer(uid, "Hang the hoop", [.11, .020, .003])
    elif page == "rings":
        for uid in ids:
            # The ledge over HD-212 leaves only 3 mm above the ring.
            upper = uid.startswith("HD-212")
            offer(uid, "Slide the upper ring" if upper else "Lower the bowl ring",
                  [.14, .002, 0] if upper else [0, .16, 0])
    elif page == "back":
        for start in (0, 8):
            for side in (0, 1):
                offer(ids[start+side], "Lower the back plate", [0, .13, 0])
                fasten(ids[start+2+side:start+8:2])
    elif page == "flank":
        for start in (0, 8):
            for side in (0, 1):
                offer(ids[start+side], "Hook the side plate", [.045, .14, 0])
                fasten(ids[start+2+side:start+8:2])
    elif page == "front":
        offer(ids[0], "Press the front plate", [0, .10, -.022])
        fasten(ids[1:])
    elif page == "stud":
        fasten(ids)
        uid = ids[0]
        action("crest_stud", "Wind in the crest stud", "HD-231")
        commands["crest_stud"]["contact"] = uid
        slots[uid].update(stroke="crest_stud", travel=[0, .008088, -.028887], turns=2)
    elif page in ("low", "top"):
        for side in (0, 1):
            uid = ids[side]
            offer(uid, "Lower the guard", [.002, .064, -.006])
            screws = ids[2+side::2]
            commands[slots[uid]["stroke"]].update(pick=[(1.04 if page == "low" else .999)*(-1 if side else 1),
                                                      .78 if page == "low" else 1.53, .045], release=screws[1])
            fasten(screws)
    elif page == "mid":
        for side in (0, 1):
            uid = ids[side]
            offer(uid, "Lower the guard", [.002, .060, -.006])
            studs = ids[2+side::2]
            fasten(studs)
            commands[slots[uid]["stroke"]].update(pick=[.978*(-1 if side else 1), 1.18, .045],
                                                  release=studs[1], lock=slots[studs[1]]["stroke"])

    elif page == "skull_brow":
        offer(ids[0], "Slide the brow", [0, 0, -.24])
        commands[slots[ids[0]]["stroke"]].update(pick=[.34, 1.475, -.968], release=ids[3])
        fasten(ids[2:])
        fasten(ids[1:2])
    assert sorted(order) == sorted(ids)
    return order
