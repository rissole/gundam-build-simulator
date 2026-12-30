"""Stand work after the finder. Coordinates are in the neck frame."""
from itertools import groupby

# Grips on the visible web, clear of the open centre.
GRIPS = {
    "113": (1.04, .745, .1), "112": (.975, 1.145, .1), "111": (1.016, 1.36, .1),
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
    assert sorted(order) == sorted(ids)
    return order
