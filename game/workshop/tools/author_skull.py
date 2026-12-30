"""Stand work after the finder. Coordinates are in the neck frame."""
from itertools import groupby

# Grips on the visible web, clear of the open centre.
GRIPS = {
    "113": (1.04, .745, .1), "112": (.975, 1.145, .1), "111": (1.016, 1.36, .1),
    "211": (.772, 1.64, .04), "212": (.395, 2.11, .04),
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

    if page == "hoops":
        for uid in ids:
            offer(uid, "Hang the hoop", [.11, .020, .003])
    elif page == "rings":
        for uid in ids:
            # The ledge over HD-212 leaves only 3 mm above the ring.
            upper = uid.startswith("HD-212")
            offer(uid, "Slide the upper ring" if upper else "Lower the bowl ring",
                  [.14, .002, 0] if upper else [0, .16, 0])
    assert sorted(order) == sorted(ids)
    return order
