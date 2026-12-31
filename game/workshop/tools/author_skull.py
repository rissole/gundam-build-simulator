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


# Outboard lifting points on the exported folds. Keep the hook outside
# each edge, clear of the screw mouths and the return on the next ring.
EDGES = {
    "113": (1.0492, .718, -.3219), "112": (.9837, 1.118, -.3668),
    "111": (1.0269, 1.2769, .0057), "211": (.7828, 1.613, -.4532),
    "212": (.4258, 2.0962, -.2004), "201": (.4162, 1.9633, .7466),
    "202": (.8006, 1.5753, .538), "203": (.8047, 1.5753, .5287),
    "204": (.8004, 1.5753, -.4713), "205": (.4692, 1.4427, -.7841),
}


def push_axis(travel):
    # The book records the direction on each axis. The grip follows the exact travel.
    return [(v < 0) - (v > 0) for v in travel]


def dress(page, ids, stock, homes, seat, action, slots, commands, objectives):
    sources = stock["sources"]
    order = []

    def offer(uid, label, travel):
        family = sources[uid]["family"]
        cmd = homes[uid].replace("head_", "shell_")
        side = -1 if family.endswith("-L") else 1
        x, y, z = GRIPS[family[3:6]]
        offset = [travel[0]*side, *travel[1:]]
        action(cmd, label, family, push_axis(offset), uid)
        commands[cmd]["handle"] = [side*x, y, z]
        if family[3:6] in EDGES:
            x, y, z = EDGES[family[3:6]]
            commands[cmd]["edge"] = [side*x, y, z]
        seat(uid, homes[uid])
        slots[uid].update(stroke=cmd, travel=offset, collision_shapes=list(shell_shapes(sources[uid])))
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
                if family == "L-08020" and sources[uid]["position"][1] > 2:
                    # Aim at the mouth of the countersink on the upper fold.
                    way = stock["ways"][uid][0]
                    slots[uid]["target"] = [round(a + v*.10, 6)
                                             for a, v in zip(sources[uid]["position"], way)]
                if len(run) >= 3:
                    slots[uid]["sweep"] = run[0]
            objectives.append(dict(op="fit", slots=run))
            rear = page == "back" and abs(sources[run[-1]]["position"][0]) > .3
            side = page == "flank" and run[-1].endswith(("017", "018"))
            if rear or side:
                # Start the high corner screw on its insertion line where
                # the player can still see the head over the fold.
                uid = run[-1]
                cmd = "corner_"+uid[-3:]
                del slots[uid]["target"]
                travel = [round(v*(.36 if side else .65), 6) for v in stock["ways"][uid][0]]
                slots[uid].update(stroke=cmd, travel=travel)
                action(cmd, "Drive the side screw" if side else "Drive the corner screw", family, push_axis(travel))
                commands[cmd]["contact"] = uid
                if side:
                    # Load through the exposed handle, outboard of the upper rail.
                    offset = .38 if sources[uid]["position"][0] > 0 else -.38
                    commands[cmd]["extension"] = offset
                    slots[uid]["target"] = [round(a + v*(.36 + .097/.12) + d, 6)
                                             for a, v, d in zip(sources[uid]["position"],
                                                                stock["ways"][uid][0], (offset, 0, 0))]

    if page == "hoops":
        for uid in ids:
            offer(uid, "Hang the hoop", [.11, .020, .003])
    elif page == "rings":
        for uid in ids:
            # The ledge over HD-212 leaves only 3 mm above the ring.
            upper = uid.startswith("HD-212")
            offer(uid, "Slide the upper ring" if upper else "Lower the bowl ring",
                  [.14, .002, 0] if upper else [.006, .16, 0])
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
        commands[slots[ids[0]]["stroke"]].update(
            # At 340 mm from centre, midway through the 14 mm folded sheet.
            pick=[.34, 1.456, -.859], release=ids[3])
        fasten(ids[2:])
        fasten(ids[1:2])
    assert sorted(order) == sorted(ids)
    return order


def shell_shapes(source):
    """Follow each folded face. A stock envelope would fill the entire helmet."""
    import math
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[3]/"design/head/parts"))
    import bowl
    import guards
    from shell import Shell
    family = source["family"]
    n = int(family[3:6])
    sides = [-1 if family.endswith("-L") else 1]
    if n in (205, 221):
        sides = [-1, 1]
    if n in (101, 102, 103):
        shell = guards.skin(n-100)
        faces = range(4)
    elif n in (111, 112, 113):
        t = n-110
        shell = Shell(*(guards.ring(t, h, .014, guards.WALL) for h in guards.HZ[t]))
        faces = range(4)
    elif n in (211, 212):
        shell = Shell(*((bowl.at(z, .0135), z, .016, 0) for z in bowl.LOW)) if n == 211 else Shell(
            *((bowl.up(z, .026), z, .030, 0) for z in bowl.HIGH))
        faces = range(5)
    elif n == 221:
        shell, faces = bowl.brow, range(3)
    else:
        shell, faces = bowl.bowl, [n-201]
    for side in sides:
        for lo, hi in zip(shell.out, shell.out[1:]):
            for face in faces:
                # Local x along a horizontal edge, z toward the inside.
                a, b, c, d = [(side*x, z-15.4, -y) for ring in (lo, hi)
                              for x, y, z in ring[face:face+2]]
                yaw = math.atan2(a[2]-b[2], b[0]-a[0])
                rise = [(r+s-p-q)/2 for p, q, r, s in zip(a, b, c, d)]
                depth = rise[0]*math.sin(yaw)+rise[2]*math.cos(yaw)
                pitch = math.atan2(depth, rise[1])
                center = [(p+q+r+s)/4-v for p,q,r,s,v in zip(a,b,c,d,source["position"])]
                width = (math.dist(a,b)+math.dist(c,d))/2
                yield dict(type="box", position=[round(v,6) for v in center],
                           size=[round(width,6),round(math.hypot(rise[1],depth),6),.014],
                           rotation_degrees=[round(math.degrees(pitch),5),round(math.degrees(yaw),5),0])
