"""Airspace occupied during the two bell builds. All coordinates in metres."""
import math

import bell_lip_storage as lip
import workshop_zones as zones


def scenery(work, units):
    for name, u in units.items():
        if name in ("bell_table", "bell_rack"):
            continue
        for q in u.rects:
            yield name, q, 0, u.top
    # Includes the machinery below the through passage, both loaded carts,
    # the crane rider's route round the left lift and both gantry positions.
    yield "service bed and carts", (-1.6, 2.5, 14.9, 21.2), 0, 3.2
    yield "future frame", zones.KEEP_CLEAR["lifting_frame"], 0, 1.36
    for s in work["solids"]:
        if s["solid"] and s["parent"] not in ("crane_bridge", "crane_trolley"):
            low, high = zones.world_box(s, work["groups"])
            if high[1] > 0:
                yield s["id"], (low[0], high[0], low[2], high[2]), low[1], high[1]
    for band in work["access"]["lower_swing_bands"]+[work["access"]["upper_band"]]:
        x, y, z = band["position"]
        dx, dy, dz = band["size"]
        yield "gantry", (x, x+dx, z, z+dz), y, y+dy


def sweep(a, b, scene, radius, bottom, top, offset=0, rests=(), circular=False):
    assert sum(x != y for x, y in zip(a, b)) <= 1, (a, b)
    r = (min(a[0], b[0])-radius, max(a[0], b[0])+radius,
         min(a[2], b[2])+offset-radius, max(a[2], b[2])+offset+radius)
    low = min(a[1], b[1])+bottom
    high = max(a[1], b[1])+top if top is not None else 23.
    assert zones.inside(r, [zones.INTERIOR]) and low > .01 and high <= 23.
    def horizontal(box):
        if circular:
            assert a[::2] == b[::2]
            return zones.gap((a[0], a[0], a[2], a[2]), box)-radius
        return zones.gap(r, box)
    return min((max(horizontal(box), low-ceiling, floor-high), name)
               for name, box, floor, ceiling in scene if name not in rests)


def rings(layout, units, doc, scene):
    old = layout["crane"]["tasks"]
    x, _, z = lip.TURN
    # Place the empty mobile platform at the previous cradle for both
    # second-build trips. Move it to the table and lower it before b7.
    stock = {}
    for i, pads in lip.PADS.items():
        for f, (cx, cy, cz) in pads.items():
            w, h, d = doc["parts"][f.lower()]["collision_shapes"][0]["size"]
            stock[i, f] = (f+str(i), zones.rect(cx, cz, w, d), cy, cy+h)
    for i, f in list(stock):
        _, _, _, cap = stock.pop((i, f))
        cx, cy, cz = lip.PADS[i][f]
        if f == "BP-267":
            data = lip.lower_ring(i, doc["sources"])
            path = data["route_positions"]
        else:
            task = old["bell_"+("neck_" if f == "BP-251" else "upper_")+"1"]
            start = [cx, task["source_pose"]["position"][1], cz]
            end = [x, task["receiver_pose"]["position"][1], z]
            path = lip.flight(start, end)["route_positions"]
        # Both second-row small loads face their rider south over the
        # now-empty rear row. North of them the pauldrons are still present.
        ride = lip.rider(i, f)
        offset = ride["side"][2]*ride["offset"]
        deck = 2.6+ride["deck_y"]
        facing = lip.STOPS[0 if f == "BP-267" else 1]
        obstacles = scene+list(stock.values())+[
            ("basket", zones.rect(facing[0], facing[1], 3.6, 1.6), 0, 1.55)]
        # The spreader is .28 x .34 m larger than the anchor span.
        # Bound its drops, magnets and main hoist separately from the rider.
        radius = {"BP-251": .455, "BP-256": .556, "BP-267": .848}[f]
        gap = (math.inf,)
        for a, b in zip(path, path[1:]):
            top = cap-path[0][1]
            rests = [lip.rest(f, i)] if a == path[0] else []
            gap = min(gap, sweep(a, b, obstacles, radius, cy-path[0][1], top+2.60, rests=rests),
                      sweep(a, b, obstacles, .96, top+2.51, top+2.69),
                      sweep(a, b, obstacles, .32, top+2.60, None),
                      sweep(a, b, obstacles, .77, top+deck-.03, top+deck+1.85, offset))
        print("Air", i, f, gap)
        assert gap[0] > .015


def turnover(scene):
    x, _, z = lip.TURN
    source = (x, .95, z)
    over = (x, 10., z)
    # BP5's nominal loaded pivots, right then left. The common bed stops
    # at .44 and the lower collar stays above .57. BP5 checks bearing fit.
    for pivot in ((3.82206, 1.66866, 1.99370), (1.028, 1.66870, 1.99402)):
        high = (pivot[0], 10., pivot[2])
        path = (source, over, (pivot[0], 10., z), high, pivot)
        gap = (math.inf,)
        for a, b in zip(path, path[1:]):
            if a == source:
                low, radius = -.875, 1.05
            elif b == pivot:
                # Project the inclined 940 mm collar and mouth offset.
                low, radius = -1.09, .995
            else:
                low, radius = -1.34, 1.34
            gap = min(gap, sweep(a, b, scene, radius, low, 1.60, rests=["chamber_bed"], circular=b == pivot),
                      sweep(a, b, scene, .32, 1.60, None, rests=["chamber_bed"], circular=b == pivot),
                      sweep(a, b, scene, .77, .57, 2.45, 2.6))
        assert gap[0] > .015, gap
        print("Turnover", pivot[0], gap)
        scene = scene+[("first bell", (2.90, 4.73, 1.20, 2.98), .57, 2.62)]


def earlier(layout):
    # Check the near vertical lift of every earlier rear pickup. Project
    # the deck with its actual yaw, including the rider's side of the rails.
    crane = layout["crane"]
    lowest = (math.inf,)
    for key, task in crane["tasks"].items():
        x, _, z = task["source_pose"]["position"]
        if z < 27 or key.startswith("bell_"):
            continue
        ride = crane["ride"]["routes"][key]
        side = ride["side"]
        across = 1.56*(abs(side[0])+abs(side[2]))
        r = zones.rect(x+side[0]*ride["offset"], z+side[2]*ride["offset"], across, across)
        lowest = min(lowest, (min(zones.gap(r, plate) for plate in lip.PLATES), key))
    print("Earlier rear rider at pickup", lowest)
    assert lowest[0] > .08


def flights(layout, units, doc):
    earlier(layout)
    scene = list(scenery(layout["workshop"], units))
    rings(layout, units, doc, scene)
    px, pz, yaw = lip.TURNOVER_PARK
    platform = layout["workshop"]["mobile_platform"]
    width, length = platform["size"]
    assert yaw == 90
    # Full lowered footprint. Keep the mobile platform there through
    # both the loaded descent and the empty frame's vertical withdrawal.
    turnover(scene+[("platform", zones.rect(px, pz, length, width), 0, platform["heights"][0]+1.10)])
