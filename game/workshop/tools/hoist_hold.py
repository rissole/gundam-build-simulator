"""What only its own screws hold stays on the floor hoist's hook until so many of them are in: `held` in chest-parts.json,
from the design's own words. This writes it into the part's connection (`hold`) and the unhooking into its page, between
those screws and the rest. The game's side: scripts/hoist_hold.gd."""
from itertools import combinations
from math import dist

MARGIN = .03


def _inside(chest, items, uid, screw):
    """Whether a screw goes through or into the part: its head stands within the part's box, or close to it."""
    source, part = chest["sources"][uid], chest["parts"][items[uid]["kind"]]
    x, y, z, w = source["quaternion"]
    x, y, z = -x, -y, -z
    v = [a - b for a, b in zip(chest["sources"][screw]["position"], source["position"])]
    t = [2 * (y * v[2] - z * v[1]), 2 * (z * v[0] - x * v[2]), 2 * (x * v[1] - y * v[0])]
    v = [v[0] + w * t[0] + y * t[2] - z * t[1], v[1] + w * t[1] + z * t[0] - x * t[2], v[2] + w * t[2] + x * t[1] - y * t[0]]
    return any(all(abs(v[i] - box["position"][i]) <= box["size"][i] / 2 + MARGIN for i in range(3)) for box in part["collision_shapes"])


def _spread(chest, screws, up):
    """Those that let it go stand furthest apart in plan, and of pairs alike the upper ones: the lower ones hide under them."""
    at = [chest["sources"][sid]["position"] for sid in screws]
    plan = [[p[i] for i in range(3) if i != up] for p in at]
    return round(min(dist(a, b) for a, b in combinations(plan, 2)), 2), round(sum(p[up] for p in at), 2)


def page(chest, items, slots, objectives, owner, short=None, up=1):
    """`objectives` with every held part's screws split and its unhooking between. `short`: {kind: how far, in the chest's
    frame, the part hangs from its place until its screws draw it there}. `up`: the axis of that frame that points up
    where they go in."""
    out = []
    for n, row in enumerate(objectives):
        held = [uid for uid in row.get("slots", []) if chest["parts"].get(items[uid]["kind"], {}).get("held")] if row["op"] == "fit" else []
        before = out[-1]["slots"] if out and out[-1]["op"] == "fit" else []
        if held or len(before) != 1 or "hold" not in slots[before[0]]:
            for uid in held:
                assert row["slots"] == [uid] and chest["parts"][items[uid]["kind"]]["carry"] == "hoist", uid
                screws = [sid for sid in objectives[n + 1]["slots"] if _inside(chest, items, uid, sid)]
                slots[uid]["hold"] = {"count": chest["parts"][items[uid]["kind"]]["held"], "screws": screws,
                                      **({"short": short[items[uid]["kind"]]} if short and items[uid]["kind"] in short else {})}
            out.append(row)
            continue
        uid = before[0]
        hold = slots[uid]["hold"]
        first = list(max(combinations(hold["screws"], hold["count"]), key=lambda some: _spread(chest, some, up)))
        out += [{**row, "slots": first},
                {"op": "operate", "machine": "floor_hoist", "command": "unhook",
                 "completed_by": {"all": [{"owner": owner, "slot": uid}, {"machine": "floor_hoist", "state": {"holds:" + uid: False}}]}}]
        rest = [sid for sid in row["slots"] if sid not in first]
        if rest:
            out.append({**row, "slots": rest})
    return out
