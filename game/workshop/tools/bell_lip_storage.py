"""Aisle 9, the six ring pads, platform stops and ridden routes for both bells."""

import bell_storage as base
import core_storage
import leg_engine_storage
from crane_routes import plan, up

# Keep the aisle, pocket cabinet, earlier panel runs and two original pickup points.
POCKET = ["BP-268", "BP-269", "BP-270", "BP-273"]
WEST = [("m", base.WEST[0][1][:3]+POCKET+[None]*16), *base.WEST[1:],
        ("P", ["BP-271"]), ("P", ["BP-272"])]
EAST = [*base.EAST, ("P", ["BP-266"])]
BACK = [("T", ["BP-275"]), ("L", ["BP-274", "BP-276"])]
RUN = dict(base.RUN, west=WEST, east=EAST, back=BACK)
STOCK = [f for _, row in WEST+EAST+BACK for f in row if f]
# Use the same turntable datum for all six crane trips.
TURN = base.TURN
# Two rows of six lip segments, 264 mm apart. Both neck seals fit
# behind the lip of the upper deck with their centres 190 mm apart.
SETBACK = {**base.SETBACK, "BP-275": .142, "BP-276": .035}
CRADLES = (.06, 4.79, 1.20, 2.98)
# Floor centre and yaw in degrees. The gate faces the walk from aisle nine.
STOPS = [(x, .30, 90) for x in (TURN[0], 3.77, 1.08)]
# Back out of the working stops before picking up a completed bell.
TURNOVER_PARK = (10.30, .30, 90)


def bed():
    """A single rig over the two chamber stations. The GLB uses workshop metres."""
    return dict(origin=[0, 0, 0], bounds=list(CRADLES), platform_park=list(TURNOVER_PARK),
                platform_stops=[list(stop) for stop in STOPS])


def stock(doc):
    """One home per family from the start, leaving pitches for later builds."""
    families = {p["family"] for p in doc["parts"].values()}
    assert set(base.STOCK) | set(PADS[1]) <= families, "missing bell stock"
    hand = families - PADS[1].keys()
    assert hand <= set(STOCK), ("no place kept in aisle 9", hand-set(STOCK))
    return hand


def shelved(doc):
    """Extra shelf poses after base.shelved. Use the actual mesh for each rail."""
    # The seal is 2 mm wider than a P bay. Yaw its plane as well as leaning it.
    # Roll the seal and lip onto two points of their faceted lower edges.
    # Lean the petals against the rear rail. Stand each lip on a cut end.
    # The rib's foot and hook are offset. Roll their common tangent level
    # before leaning back so both contact the deck on either side of the load.
    poses = {"BP-266": [80.338, -53.018, -68.489],
             "BP-271": base.tipped([0, 75, 0], 164),
             "BP-272": base.tipped([0, 45, 0], 164),
             "BP-274": [-18, 0, 81.497254],
             "BP-275": [-62.377, 174.812, 95.851]}
    for family in ("BP-271", "BP-272"):
        poses[family][1] -= 180
    supplied = {p["family"] for p in doc["parts"].values()}
    # The playable seal has a bore. Size its shelf by the outer diameter,
    # retaining the annular collision shape for handwork and the groove.
    seal = doc["parts"].get("bp-276")
    if seal and seal["collision_shapes"][0]["type"] == "ring":
        ring = seal["collision_shapes"][0]
        diameter = 2*ring["radius"]
        shell = dict(seal, collision_shapes=[dict(size=[diameter, ring["height"], diameter])])
        doc = dict(doc, parts={**doc["parts"], "bp-276": shell})
    out = core_storage.shelved(doc, BACK, {"BP-276"} & supplied)
    out.update({family: dict(rotation=rotation, lean=True) for family, rotation in poses.items()
                if family in supplied})
    for family, stands in out.items():
        if stands["lean"]:
            stands["rail"] = leg_engine_storage.bearing(family, stands, doc)
    return out


# Pad tops, in build order. The skid stands east of the floor hoist's ground before
# the chest's back and roof racks, its west edge clear of the driver turning behind the
# bar. The step is the walk past the pauldron stands. No ring is stacked on another.
PADS = {1: {**base.SOURCES, "BP-267": [2.40, .31, 36.05]},
        2: {"BP-251": [2.40, .31, 32.98], "BP-256": [.95, .31, 34.20],
            "BP-267": [2.40, .31, 34.33]}}
SIDES = {"BP-251": .93, "BP-256": 1.14, "BP-267": 1.66}
PLATES = [(.36, 3.25, 33.48, 36.91), (1.82, 3.25, 32.49, 33.48)]


def rest(family, unit):
    return "bell_pad_"+family[-3:]+("" if unit == 1 else "_2")


def rack(box):
    """Two joined plates on webs, and a rest for each ring."""
    for i, (a, b, c, d) in enumerate(PLATES):
        for j, x in enumerate((a+.06, round(a+(b-a)/3, 3), round(b-(b-a)/3, 3), b-.06)):
            box(f"bell_web_{i}_{j}", [x, .115, (c+d)/2], [.12, .23, d-c], "dark")
        box(f"bell_skid_{i}", [(a+b)/2, .255, (c+d)/2], [b-a, .05, d-c])
    for unit, row in PADS.items():
        for family, (x, y, z) in row.items():
            span = SIDES[family]
            box(rest(family, unit), [x, round(y-.015, 3), z], [span, .03, span], "dark")


def flight(start, end):
    """Pass west of the whole left lift shaft, regardless of the current lift height."""
    rise = 10.-start[1]
    return plan(start, end, lift=[up(.75), up(rise), [-1.35-start[0], rise, 0]],
                approach=[up(.7), up(.2), up(0)], order="zx")


def rider(unit, family):
    """North of the ring. The second neck's and upper ring's go south, clear of the pauldron stands."""
    south = unit == 2 and family != "BP-267"
    return dict(side=[0, 0, 1 if south else -1], offset=1.85, deck_y=-1.45 if south else -1.7)


def lower_ring(unit, sources):
    """Common geometry of the two BP-267 part trips, using the actual source datum."""
    uid = f"BP-267__{unit:03d}"
    x, y, z = sources[uid]["position"]
    def pose(pad, base_y):
        a, b, c = pad
        return [round(a+x, 7), round(b+base_y-y, 7), round(c-z, 7)]
    start = pose(PADS[unit]["BP-267"], -1.3475)
    end = pose(TURN, .220)
    feet = [[.788, 0, 0], [0, 0, .788], [-.788, 0, 0], [0, 0, -.788]]
    # Y and Z reverse on the way from the author's frame to the upright load.
    points = {f"land_{i}": [round(a-x, 6), round(-1.445-y, 6), round(-c-z, 6)]
              for i, (a, _, c) in enumerate(feet, 1)}
    return dict(magnetic_points=points, spreader_points=feet, rig_clearance=2.6, sweep_rig=True,
                level_contact=dict(lift=.06, seat=.15, rests=[rest("BP-267", unit)]),
                source_pose=dict(position=start, rotation_degrees=[180, 0, 0]),
                receiver_pose=dict(position=end, rotation_degrees=[180, 0, 0]),
                **flight(start, end))


# Use upright seals through the hall. solid_handling adds .65 times the
# horizontal span above .8 m. The lower seal therefore centres .915 m out.
HANDLING = {"BP-266": dict(rotation_degrees=[90, 0, 0], distance=.40),
            "BP-271": dict(distance=.90), "BP-272": dict(distance=.90),
            "BP-274": dict(distance=.90), "BP-275": dict(rotation_degrees=[90, 0, 0], distance=.90),
            "BP-276": dict(rotation_degrees=[90, 0, 0], distance=.90)}
