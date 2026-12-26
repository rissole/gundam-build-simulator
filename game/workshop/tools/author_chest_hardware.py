"""assets/chest/hardware.glb: the chest's screws, washers, nuts, pins and seal rings.

One mesh a number, turned from the design's shared tables (design/torso/chest/parts/kit.py)
by the core's lathe (author_core_hardware.py). Metres, +Y out of the hole: a screw's
origin is under its head, everything else's in its middle. author_chest_parts.py writes
the file and places the pieces by the same rule.
"""
import math
import re

import author_core_hardware as lathe

SOCKET = {6: 5, 8: 6, 10: 8, 12: 10, 16: 14, 20: 17, 24: 19}      # a cap screw's hexagon, mm across its flats
FLAT = math.cos(math.radians(30))                               # the design gives a nut's corners


def ring(outer, bore, thick, hexagonal=0, edge=.0004):
    r, h = outer * (FLAT if hexagonal else 1), thick / 2
    if hexagonal: rim = [(r, h, 1), (r, -h, 1)]
    else: rim = [(r - edge, h, 0), (r, h - edge, 0), (r, edge - h, 0), (r - edge, -h, 0)]
    return [(bore, h, 0), *rim, (bore, -h, 0), (bore, h, 0)]


def seal(outer, bore, thick):
    middle, a, b = (outer + bore) / 2, (outer - bore) / 2, thick / 2
    return [(middle + a * math.cos(t), b * math.sin(t), 0) for t in (math.pi / 2 - math.tau * i / 10 for i in range(11))]


def spec(number, piece):
    """(form, profile, `standard_hardware` or None) of a hardware number, or None: it isn't a turned thing."""
    if not all(hasattr(s, "rod") for s in piece.add): return None
    rods = sorted(((s.rod[3], s.bore, s.rod[2], s.far) for s in piece.add), reverse=True)
    letter, digits = re.fullmatch(r"([A-Z]+)-(\d+)", number).groups(); size = int(digits[:2])
    radius, bore, length, _ = rods[0]
    mm = lambda v: round(1000 * v, 3)  # noqa: E731
    if letter in "HCL":
        (head, _, tall, _), (shank, _, long, _) = rods
        return ("screw", lathe.cap(2 * shank, long, 2 * head, tall, SOCKET[size] / 1000),
                dict(form="socket_cap_screw", thread=f"M{size}", length=mm(long), head_diameter=mm(2 * head), head_height=mm(tall), material="steel"))
    if letter == "W": return "ring", ring(radius, bore, length), dict(form="flat_washer", bore=mm(2 * bore), outside=mm(2 * radius), thickness=mm(length), material="steel")
    if letter == "N": return "ring", ring(radius, bore, length, 1), dict(form="hex_nut", thread=f"M{size}", height=mm(length), corners=mm(2 * radius), material="steel")
    if letter == "OR": return "ring", seal(radius, bore, length), None
    if len(rods) == 2:                       # a drift pin: straight, then its cone nose
        nose = next(r for r in rods if r[3] < r[0]); body = next(r for r in rods if r is not nose); half = (body[2] + nose[2]) / 2
        return "pin", [(0, half, 0), (radius - .001, half, 0), (radius, half - .001, 0), (radius, nose[2] - half, 0), (nose[3], -half, 0), (0, -half, 0)], None
    return "pin", lathe.dowel(2 * radius, length), dict(form="split_pin" if letter == "P" else "dowel_pin", diameter=mm(2 * radius), length=mm(length), material="steel")


def pose(form, piece):
    """(origin, axis out of the hole) of a hardware piece as drawn, design axes."""
    rods = [s.rod for s in piece.add]; middle = lambda r: [r[0][i] + r[1][i] * r[2] / 2 for i in range(3)]  # noqa: E731
    big = max(rods, key=lambda r: r[3])
    if form != "screw" and len(rods) == 1: return middle(big), list(big[1])
    if form == "screw": a, b = middle(min(rods, key=lambda r: r[3])), middle(big)
    else: b, a = sorted((middle(r) for r in rods), key=lambda m: -max(r[2] for r in rods if middle(r) == m))      # the body, then the nose
    axis = [b[i] - a[i] for i in range(3)]; long = math.hypot(*axis); axis = [c / long for c in axis]
    if form == "screw": return [b[i] - axis[i] * big[2] / 2 for i in range(3)], axis
    ends = [sum(axis[i] * p[i] for i in range(3)) for r in rods for p in (r[0], [r[0][i] + r[1][i] * r[2] for i in range(3)])]
    shift = (min(ends) + max(ends)) / 2 - sum(axis[i] * b[i] for i in range(3))
    return [b[i] + axis[i] * shift for i in range(3)], axis


def build(profiles):
    """The GLB: {number: (profile, finish, facets)}."""
    return lathe.build(turn={k: v[0] for k, v in profiles.items()}, taken={}, finish={k: v[1] for k, v in profiles.items()}, sides={k: v[2] for k, v in profiles.items()}, generator="author_chest_hardware.py")
