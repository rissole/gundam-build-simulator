"""Crane trip routes planned from places instead of hand-placed waypoints.

A route is its source, a lift, a generated carry and the receiver's final
approach. Lift points are offsets from the source and approach points are
offsets from the receiver, or from another place via `at()`, so a route
follows its rigs when they move. Only the carry between them is generated:
rise to the higher end, travel along `order` at that height, then descend over
the approach start. Every offset is in world axes.

The runtime reads route indices (service_crane, crane_route, crane_ride):
route[1] ends the first lift, the third point from the end is the landing
target where a ridden load is captured and the final approach starts, and the
last point is the seat. A two-point approach makes the lift end the landing
target, so the approach itself carries the load (the arm rig trips).

The plan only proposes a path. Stage setup drives every trip along it with
the crane's collision sweep, so a carry that hits something fails there.
"""

ORDERS = ("direct", "xz", "zx", "lane")


def up(dy):
    return [0, dy, 0]


def at(place, offset=(0, 0, 0)):
    """An approach point offset from a place other than the receiver."""
    return dict(place=list(place), offset=list(offset))


def _num(value):
    value = round(float(value), 6)
    return 0.0 if value == 0 else value


def _point(values):
    return [_num(v) for v in values]


def _add(a, b):
    return _point([a[i]+b[i] for i in range(3)])


def _same(a, b):
    return all(abs(a[i]-b[i]) < 1e-6 for i in range(3))


def carry(start, end, order, lane_z=None):
    """Points strictly between the lift end and the approach start."""
    assert order in ORDERS, order
    high = max(start[1], end[1])
    corners = [[start[0], high, start[2]]]
    if order == "xz":
        corners.append([end[0], high, start[2]])
    elif order == "zx":
        corners.append([start[0], high, end[2]])
    elif order == "lane":
        assert lane_z is not None, "a lane carry needs the transfer lane"
        corners += [[start[0], high, lane_z], [end[0], high, lane_z]]
    corners.append([end[0], high, end[2]])
    result = []
    for corner in corners:
        corner = _point(corner)
        previous = result[-1] if result else start
        if not _same(corner, previous) and not _same(corner, end):
            result.append(corner)
    return result


def plan(source, receiver, lift, approach, order="direct", lane_z=None, rotations=None):
    """route_positions (and route_rotations when given) for one crane task.

    rotations: dict(source=..., lift=[one per lift point], carry=...) in degrees;
    the carry rotation holds through the carry and the approach.
    """
    source = _point(source)
    receiver = _point(receiver)
    assert lift, "every route lifts off its source first"
    lifted = [_add(source, offset) for offset in lift]
    landing = []
    for entry in approach:
        if isinstance(entry, dict):
            landing.append(_add(entry["place"], entry["offset"]))
        else:
            landing.append(_add(receiver, entry))
    assert len(landing) in (2, 3), "an approach is its landing target, the approach end and the seat"
    assert _same(landing[-1], receiver), "an approach ends on the receiver"
    if len(landing) == 2:
        middle = []
    else:
        middle = carry(lifted[-1], landing[0], order, lane_z)
    positions = [source]+lifted+middle+landing
    result = dict(route_positions=positions)
    if rotations is not None:
        assert len(rotations["lift"]) == len(lifted)
        held = len(positions)-1-len(lifted)
        result["route_rotations"] = [list(rotations["source"])]+[list(r) for r in rotations["lift"]]+[list(rotations["carry"])]*held
    return result
