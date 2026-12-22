"""The workshop's zone grid and its layout check (design/game/workshop-organisation-strategy.md).

The hangar floor is a fixed grid of zones, keep-clear aisles and crane
corridors. Every piece of equipment belongs to one zone and stands inside it;
nothing stands in an aisle or on the crane boarding strip; nothing taller than
a corridor's ceiling stands under a crane corridor; and crane trips carry
material toward the gantry (a zone's rank never falls along a trip).

`audit()` runs inside the generators (author_workshop_blockout.py and
author_hip_build.py, also with --check). It reads the generated
workshop-layout.json and hip-workshop.json, so it sees what the game builds
from them. Runtime-built rigs (the leg rig, hip galleries, parts hall shelving)
are measured here from their data as coarse footprints; their exact collision
is the headless check's (tests/kit/layout_limits.gd, run by
workshop_smoke_test), which counts islands and narrow gaps.

KNOWN lists the violations that stand today, each with its reason. A new
violation fails, and a listed one that has gone fails too (drop it), so the
list only shrinks.

Coordinates: hangar metres, x east, z toward the gantry; rectangles are
(x0, x1, z0, z1).
"""
from __future__ import annotations

import json
import math
from pathlib import Path

ASSETS = Path(__file__).resolve().parents[1] / "assets"
INTERIOR = (-13.85, 25.85, -8.85, 38.85)
# Walk band: a shape from WALK_LO to WALK_HI above the floor blocks walking.
WALK_LO, WALK_HI = .05, 1.8
# foot_bay_audit's rule: a gap between two things is closed (under CLOSED) or a
# walkway the player fits through (at least WALKWAY).
CLOSED, WALKWAY = .05, .75

# Zones: id -> title, flow rank (material moves to equal or higher ranks) and
# floor rectangles. Ranks: 0 storage, 1 module build, 2 limbs, 3 final assembly.
ZONES = {
    "parts_hall": dict(title="Parts hall", rank=0, rects=[(-12.1, 14.3, -8.85, -1.05)]),
    "arms": dict(title="Arm stores", rank=0, rects=[(15.0, 25.85, -8.85, .15)]),
    "stores": dict(title="Module stores", rank=0, rects=[(-11.4, -3.2, 1.15, 15.8)]),
    "structural_stock": dict(title="Structural stock", rank=0, rects=[(-11.4, -2.1, 17.4, 23.6)]),
    "foot": dict(title="Foot Bay", rank=1, rects=[(8.85, 25.85, 1.15, 6.7), (8.85, 12.0, 6.7, 7.8), (17.6, 25.85, 6.7, 7.8)]),
    "module": dict(title="Heavy Module Bay", rank=1, rects=[(-2.1, 8.75, 1.15, 21.2)]),
    "limb": dict(title="Limb Bay", rank=2, rects=[(10.6, 18.8, 7.8, 21.2), (12.0, 17.6, 6.7, 7.8)]),
    "leg_parking": dict(title="Leg parking", rank=2, rects=[(18.8, 25.85, 7.8, 21.2)]),
    "assembly": dict(title="Final Assembly Bay", rank=3, rects=[(-2.1, 25.85, 22.2, 38.85), (-13.85, -2.1, 23.6, 38.85)]),
    "entrance": dict(title="Entrance", rank=0, rects=[(-13.85, -11.4, 1.15, 23.6), (-11.4, -9.4, 15.8, 17.4)]),
}
# Anchors (x, z): the point each zone's equipment is placed from, so moving or
# resizing a zone is a one-number change (rule 4). The authors place equipment
# with at(anchor, dx, dz); the zone check then shows anything that leaves its
# zone. The foot dispatch sits on the limb lane, where the leg rig takes the
# foot, so the two share an x.
ANCHORS = {
    "module": (3.25, 13),              # heavy-module fixture datum
    "limb": (14.1, 14.5),              # leg rig station x and home z
    "foot": (14.1, 4.6),               # foot dispatch: the jig-held foot's root
    "parts_hall": (-11.5, -8.85),      # the hall's west back corner
    "structural_stock": (-10.5, 18.5), # the left shin rack
    "arms": (14.1, -7.75),             # arm parking: the parked cassette's shoulder
    "torso_stores": (-7, 27.5),        # the chest store
    "right_foot": (-7, 12.3),          # the right foot's store
}


def at(anchor, dx=0, dz=0):
    """A floor point (x, z) placed from a zone anchor."""
    x, z = ANCHORS[anchor]
    return tuple(int(v) if v == int(v) else v for v in (r(x + dx), r(z + dz)))


# Keep-clear walkways (at least 1 m) between zones.
AISLES = {
    "hall_front": (-12.1, 14.3, -1.05, 1.15),
    "foot_north": (14.3, 25.85, .15, 1.15),
    "west_spine": (-3.2, -2.1, 1.15, 17.4),
    "mid_spine": (8.75, 10.6, 7.8, 21.2),
    "assembly_front": (-2.1, 25.85, 21.2, 22.2),
}
# Crane corridors: floor rectangles under the long carries, with the tallest
# equipment allowed beneath (metres): the leg members ride 6.5 m up.
CORRIDORS = {
    "leg_members": ((-11.4, 14.1, 9.5, 21.2), 3.0),
}
# Infrastructure stands where the hangar puts it.
ANYWHERE = {"crane_columns"}

# Violations that stand today -> why. The list only shrinks.
KNOWN: dict[str, str] = {
    'flow backward: backpack_store': 'torso store north of the fixture it feeds',
    'flow backward: chest_store': 'torso store north of the fixture it feeds',
    'flow backward: core_store': 'torso store north of the fixture it feeds',
    'flow backward: empty_pallet': 'pallet rest on the old Foot Bay floor',
    'in aisle assembly_front: hip_kit_line': 'the 26 m hip kit line, not yet in the parts hall',
    'in aisle foot_north: arm_cassette': 'arm parking in line with the jig',
    'in aisle foot_north: bench_3': 'benches in front of the hall and outside the Foot Bay',
    'in aisle foot_north: bench_4': 'benches in front of the hall and outside the Foot Bay',
    'in aisle hall_front: arm_cassette': 'arm parking in line with the jig',
    'in aisle hall_front: bench_1': 'benches in front of the hall and outside the Foot Bay',
    'in aisle hall_front: bench_2': 'benches in front of the hall and outside the Foot Bay',
    'in aisle hall_front: pauldron_stores': 'pauldron stands in front of the hall',
    'in aisle west_spine: hip_kit_line': 'the 26 m hip kit line, not yet in the parts hall',
    'narrow gap: arm_cassette | foot_jig': 'arm parking in line with the jig',
    'narrow gap: barrel_rack | cylinder_jig_cart': 'cylinder jig, cart and barrel rack crowd each other',
    'narrow gap: bay_towers | gantry_access': 'fixed structure (hangar, gantry, lifts, entrance)',
    'narrow gap: bay_towers | right_lift': 'fixed structure (hangar, gantry, lifts, entrance)',
    'narrow gap: bench_1 | crane_columns': 'benches in front of the hall and outside the Foot Bay',
    'narrow gap: bench_3 | bench_4': 'benches in front of the hall and outside the Foot Bay',
    'narrow gap: crane_columns | leg_rig_parked': 'fixed structure (hangar, gantry, lifts, entrance)',
    'narrow gap: crane_columns | orientation_wreck': 'fixed structure (hangar, gantry, lifts, entrance)',
    'narrow gap: crane_columns | parts_hall': 'fixed structure (hangar, gantry, lifts, entrance)',
    'narrow gap: cylinder_jig | cylinder_jig_cart': 'cylinder jig, cart and barrel rack crowd each other',
    'narrow gap: foot_kit_racks | leg_rig_controls': 'foot kit racks in the Foot Bay, not yet in the parts hall',
    'narrow gap: head_baseplate_store | head_right_store': 'head stores around the hip rig',
    'narrow gap: head_baseplate_store | heavy_module_rig': 'head stores around the hip rig',
    'narrow gap: head_baseplate_store | hip_galleries': 'head stores around the hip rig',
    'narrow gap: head_top_store | hip_galleries': 'head stores around the hip rig',
    'narrow gap: head_top_store | socket_stands': 'head stores around the hip rig',
    'narrow gap: hip_galleries | hip_kit_line': 'the 26 m hip kit line, not yet in the parts hall',
    'narrow gap: hip_galleries | module_supports_panel': 'supports panel beside the hip gallery',
    'narrow gap: leg_rig_controls | tailstock': 'table lever beside the tailstock leg',
    'narrow gap: orientation_stair | orientation_wreck': 'fixed structure (hangar, gantry, lifts, entrance)',
    'on the boarding strip: mobile_platform': 'parked platform beside the boarding spot',
    'outside arms: arm_cassette': 'arm parking in line with the jig',
    'outside arms: pauldron_stores': 'pauldron stands in front of the hall',
    'outside foot: bench_1': 'benches in front of the hall and outside the Foot Bay',
    'outside foot: bench_2': 'benches in front of the hall and outside the Foot Bay',
    'outside foot: bench_3': 'benches in front of the hall and outside the Foot Bay',
    'outside foot: bench_4': 'benches in front of the hall and outside the Foot Bay',
    'outside foot: pallet_rest': 'right-foot staging on the old Foot Bay floor',
    'outside foot: right_foot_store': 'right-foot staging on the old Foot Bay floor',
    'outside parts_hall: foot_kit_racks': 'foot kit racks in the Foot Bay, not yet in the parts hall',
    'outside parts_hall: hip_kit_line': 'the 26 m hip kit line, not yet in the parts hall',
    'outside stores: backpack_store': 'torso stores by the gantry',
    'outside stores: chest_store': 'torso stores by the gantry',
    'outside stores: core_store': 'torso stores by the gantry',
    'outside stores: head_baseplate_store': 'head stores around the hip rig',
    'outside stores: head_crown_store': 'head stores around the hip rig',
    'outside stores: head_left_store': 'head stores around the hip rig',
    'outside stores: head_right_store': 'head stores around the hip rig',
    'outside stores: head_top_store': 'head stores around the hip rig',
    'trip end outside every zone: left_pauldron': 'pauldron stands in front of the hall',
    'trip end outside every zone: right_pauldron': 'pauldron stands in front of the hall',
}


def r(value):
    value = round(value, 6)
    return 0.0 if value == 0 else value


# ------------------------------------------------------------------ geometry
def euler_basis(degrees):
    """Godot's Basis.from_euler (YXZ) as rows."""
    x, y, z = [math.radians(a) for a in degrees]
    def mul(a, b):
        return [[sum(a[i][k] * b[k][j] for k in range(3)) for j in range(3)] for i in range(3)]
    rx = [[1, 0, 0], [0, math.cos(x), -math.sin(x)], [0, math.sin(x), math.cos(x)]]
    ry = [[math.cos(y), 0, math.sin(y)], [0, 1, 0], [-math.sin(y), 0, math.cos(y)]]
    rz = [[math.cos(z), -math.sin(z), 0], [math.sin(z), math.cos(z), 0], [0, 0, 1]]
    return mul(mul(ry, rx), rz)


def world_box(solid, groups):
    """World AABB (lo, hi) of a blockout solid through its group frames."""
    half = [v / 2 for v in solid["size"]]
    corners = [[solid["position"][i] + s[i] * half[i] for i in range(3)]
               for s in [(a, b, c) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)]]
    parent = solid["parent"]
    while parent:
        g = groups[parent]
        basis = euler_basis(g["rotation_degrees"])
        corners = [[g["position"][i] + sum(basis[i][k] * p[k] for k in range(3)) for i in range(3)] for p in corners]
        parent = g["parent"]
    lo = [min(p[i] for p in corners) for i in range(3)]
    hi = [max(p[i] for p in corners) for i in range(3)]
    return lo, hi


def overlap(a, b):
    return min(a[1], b[1]) - max(a[0], b[0]) > 1e-6 and min(a[3], b[3]) - max(a[2], b[2]) > 1e-6


def inside(a, rects, tol=.01):
    """Rectangle a lies within the union of rects (sampled on a 5 cm grid)."""
    if any(a[0] >= q[0] - tol and a[1] <= q[1] + tol and a[2] >= q[2] - tol and a[3] <= q[3] + tol for q in rects):
        return True
    step = .05
    nx, nz = max(1, int(math.ceil((a[1] - a[0]) / step))), max(1, int(math.ceil((a[3] - a[2]) / step)))
    for i in range(nx + 1):
        for j in range(nz + 1):
            x, z = min(a[0] + i * step, a[1]), min(a[2] + j * step, a[3])
            if not any(q[0] - tol <= x <= q[1] + tol and q[2] - tol <= z <= q[3] + tol for q in rects):
                return False
    return True


def gap(a, b):
    dx = max(b[0] - a[1], a[0] - b[1], 0.0)
    dz = max(b[2] - a[3], a[2] - b[3], 0.0)
    return math.hypot(dx, dz)


def rect(cx, cz, w, d):
    return (r(cx - w / 2), r(cx + w / 2), r(cz - d / 2), r(cz + d / 2))


# --------------------------------------------------------------------- units
class Unit:
    def __init__(self, uid, zone, title=""):
        self.id, self.zone, self.title = uid, zone, title or uid
        self.rects: list[tuple] = []
        self.top = 0.0

    def add(self, rc, top=1.0):
        self.rects.append(tuple(r(v) for v in rc))
        self.top = max(self.top, top)

    def box(self):
        return (min(q[0] for q in self.rects), max(q[1] for q in self.rects),
                min(q[2] for q in self.rects), max(q[3] for q in self.rects))


# Blockout solids by id prefix -> (unit, zone). First match wins; solids
# outside the walk band are ignored.
SOLID_UNITS = [
    ("crane_base_", "crane_columns", None), ("crane_column_", "crane_columns", None),
    ("foot_kit_table", "foot_kit_table", "foot"),
    ("right_foot_store_", "right_foot_store", "foot"),
    ("pallet_rest_pad_", "pallet_rest", "foot"),
    ("bulky_", "heavy_module_rig", "module"),
    ("chest_store_", "chest_store", "stores"),
    ("core_store", "core_store", "stores"),
    ("backpack_store", "backpack_store", "stores"),
    ("arm_cassette", "arm_cassette", "arms"), ("arm_park_pedestal_", "arm_cassette", "arms"),
    ("right_arm_store", "right_arm_store", "arms"),
    ("left_pauldron_store", "pauldron_stores", "arms"), ("right_pauldron_store", "pauldron_stores", "arms"),
    ("head_baseplate_store", "head_baseplate_store", "stores"), ("head_left_store", "head_left_store", "stores"),
    ("head_right_store", "head_right_store", "stores"), ("head_top_store", "head_top_store", "stores"),
    ("head_crown_store", "head_crown_store", "stores"),
    ("gantry_", "gantry", "assembly"),
    ("wing_", "gantry_access", "assembly"), ("rope_", "gantry_access", "assembly"),
]


def units(layout, hip):
    """Coarse walk-band footprints of everything standing on the floor."""
    W = layout["workshop"]
    out: dict[str, Unit] = {}

    def unit(uid, zone, title=""):
        if uid not in out:
            out[uid] = Unit(uid, zone, title)
        return out[uid]

    for solid in W["solids"]:
        if not solid.get("solid", True):
            continue
        lo, hi = world_box(solid, W["groups"])
        if not (hi[1] > WALK_LO and lo[1] < WALK_HI):
            continue
        if solid["id"].startswith(("wall_", "floor", "roof", "truss")) or "_mark_" in solid["id"]:
            continue
        match = next(((u, z) for prefix, u, z in SOLID_UNITS if solid["id"].startswith(prefix)), None)
        if match is None:
            raise AssertionError("workshop_zones: no unit for walk-band solid " + solid["id"])
        unit(*match).add((lo[0], hi[0], lo[2], hi[2]), hi[1])

    hall = W["parts_hall"]
    shelving = unit("parts_hall", "parts_hall")
    for u in hall["units"]:
        shelving.add((u["x0"], u["x1"], u["z0"], u["z1"]), hall["height"])
    for c in hall["columns"]:
        shelving.add((c["x0"], c["x1"], c["z0"], c["z1"]), hall["height"])
    cap = hall["fasteners"]
    shelving.add((cap["x0"], cap["x1"], cap["z0"], cap["z1"]), 1.6)
    for c in hall.get("kit_columns", []):
        unit("foot_kit_racks", "parts_hall").add((c["x0"], c["x1"], c["z0"], c["z1"]), hall["height"])
    for b in hall["benches"]:
        bench = unit(b["id"], "foot", b["title"])
        bench.add((b["x0"], b["x1"], b["z0"], b["z1"]), b["top"])
    for c in hip["kit_columns"]:
        uid = "hip_kit_line" if c["facing"] == "east" else "cylinder_jig_cart"
        unit(uid, "parts_hall" if uid == "hip_kit_line" else "module").add((c["x0"], c["x1"], c["z0"], c["z1"]), 2.0)

    eq = hip["equipment"]
    galleries = unit("hip_galleries", "module")
    for d in eq["gallery"]["decks"] + eq["gallery"]["stair"]:
        galleries.add(rect(d["center"][0], d["center"][2], d["size"][0], d["size"][2]), 1.2)
    for sid, s in eq["stands"].items():
        unit("socket_stands", "module").add(rect(s["center"][0], s["center"][2], 2 * (s["half_span"] + .15), 1.56), 1.4)
    for sid, s in eq["rack"].items():
        unit("heavy_part_rack", "module").add(rect(s["position"][0], s["position"][2], 1.0, 1.0), s["stand_height"])
    bed = eq["jig"]["bed"]
    unit("cylinder_jig", "module").add(rect(bed["center"][0], bed["center"][2], bed["size"][0], bed["size"][2]), .8)
    rack = eq["jig"]["barrel_rack"]
    unit("barrel_rack", "module").add(rect(rack["center"][0], rack["center"][2], rack["size"][0], rack["size"][2]), .9)
    lever = eq["slide"]["lever"]
    unit("heavy_module_rig", "module").add(rect(lever[0], lever[2], .2, .2), 1.0)
    panel = W["bulky_fixture"]["panel"]
    unit("module_supports_panel", "module").add((panel[0] - .02, panel[0] + .12, panel[2] - .35, panel[2] + .35), 1.3)

    jig = layout["foot_jig"]
    foot_jig = unit("foot_jig", "foot")
    head = jig["head"]
    foot_jig.add(rect(head["center"][0], head["center"][2], head["size"][0], head["size"][2]), 1.5)
    beams = jig["beams"]
    reach = beams["x"] + beams["size"][0] / 2
    foot_jig.add((jig["axis"][0] - reach, jig["axis"][0] + reach, beams["z"][0], beams["z"][1]), 1.2)
    p = jig["panel"]
    unit("foot_jig_panel", "foot").add((p[0] + .03, p[0] + .17, p[2] - .95, p[2] + .95), 1.5)
    p = layout["foot_carrier"]["panel"]
    unit("foot_rig_panel", "foot").add((p[0] + .03, p[0] + .17, p[2] - .825, p[2] + .825), 1.2)
    cradle = layout["crane"]["tasks"]["foot_cradle"]
    at = cradle["source_pose"]["position"]
    xs = [at[0] + c[0] for c in cradle["rack_contacts"]]
    zs = [at[2] + c[2] for c in cradle["rack_contacts"]]
    unit("cradle_rack", "foot").add((min(xs) - .1, max(xs) + .1, min(zs) - .1, max(zs) + .1), .6)

    rail = W["rail"]
    table = rail["table"]
    gal = rail["galleries"]
    # At home on the station and parked in its lane; the bay lanes are passing poses.
    for x, uid, zone in ((rail["station_x"], "leg_rig", "limb"), (rail["lanes"]["parking"], "leg_rig_parked", "leg_parking")):
        u = unit(uid, zone)
        u.add((x - table["half_width"], x + table["half_width"], table["z"][0], table["z"][1]), 2.5)
        for s in (-1, 1):
            a, b = sorted((x + s * gal["deck"][0], x + s * gal["deck"][1]))
            u.add((a, b, gal["z"][0], gal["z"][1]), 2.6)
            a, b = sorted((x + s * gal["stair"]["x"][0], x + s * gal["stair"]["x"][1]))
            u.add((a, b, gal["stair"]["z"][0], gal["stair"]["z"][1]), 1.5)
    station = rail["station_x"]
    tail = rail["tailstock"]
    for s in (-1, 1):
        a, b = sorted((station + s * tail["legs"][0], station + s * tail["legs"][1]))
        unit("tailstock", "limb").add((a, b, tail["z"][0], tail["z"][1]), tail["top"])
    hs = rail["headstock"]
    unit("headstock", "limb").add((hs["parked_x"] - .6, hs["parked_x"] + .6, hs["track_z"][0] - .3, hs["track_z"][1]), 2.9)
    controls = rail["controls"]
    x, _, z = controls["turnover_box"]
    unit("leg_rig_controls", "limb").add(rect(x, z, 1.2, .12), 1.4)
    x, _, z = controls["lever"]
    unit("leg_rig_controls", "limb").add((x - .62, x + .62, z - .22, z + .22), 1.4)
    towers = rail["towers"]
    for lane_key, s in (("left", -1), ("right", 1)):
        x = rail["lanes"][lane_key]
        a, b = sorted((x + s * 2.6, x + s * 6.0))
        unit("bay_towers", "assembly").add((a, b, towers["base_z"][0], towers["base_z"][1]), towers["top"])

    mp = W["mobile_platform"]
    unit("mobile_platform", "module").add(rect(mp["parking"][0], mp["parking"][2], mp["size"][0], mp["size"][1]), 1.5)
    c = W["crane"]["console"]
    unit("crane_console", "assembly").add(rect(c[0], c[2], .64, .64), 1.0)
    for side, e in W["elevators"].items():
        o = e["origin"]
        unit(side + "_lift", "assembly").add(rect(o[0], o[2], e["shaft_size"][0] + .6, e["shaft_size"][1] + .3), 20.0)
    o = W["orientation"]
    st = o["stair"]
    unit("orientation_stair", "entrance").add((st["x0"] - .08, st["x1"] + .08, st["landing"][0], st["runout"]), 5.0)
    wreck = unit("orientation_wreck", "entrance")
    for piece in o["wreck"]:
        wreck.add((piece[0], piece[1], piece[4], piece[5]), piece[3])
    case = o["case"]
    wreck.add(rect(case["center"][0], case["center"][2], case["size"][0], case["size"][2]), 1.75)
    return out


# --------------------------------------------------------------- the checks
def boarding_strip(layout):
    """Floor squares where the ride platform waits to be boarded, by the console."""
    park = layout["workshop"]["crane"]["park"]
    spots = {tuple(r(v) for v in ride.get("boarding_offset", [0, 0, 0])) for ride in layout["crane"]["ride"]["routes"].values()}
    return [rect(park[0] + o[0], park[2] + o[2], 1.6 + .6, 1.6 + .6) for o in sorted(spots)]


def zone_of(point, zones=ZONES):
    for zid, zone in zones.items():
        if any(q[0] <= point[0] <= q[1] and q[2] <= point[2] <= q[3] for q in zone["rects"]):
            return zid
    return None


def violations(layout, hip):
    """Every rule broken, as stable ids -> detail."""
    found: dict[str, str] = {}
    zone_rects = [(zid, q) for zid, z in ZONES.items() for q in z["rects"]]
    for i, (za, a) in enumerate(zone_rects):
        for zb, b in zone_rects[i + 1:]:
            assert not overlap(a, b), ("zones overlap", za, zb)
        for aid, q in AISLES.items():
            assert not overlap(a, q), ("zone over an aisle", za, aid)
    for zid, q in zone_rects:
        assert q[0] >= INTERIOR[0] - 1e-6 and q[1] <= INTERIOR[1] + 1e-6 and q[2] >= INTERIOR[2] - 1e-6 and q[3] <= INTERIOR[3] + 1e-6, ("zone outside the hangar", zid)
    for aid, q in AISLES.items():
        assert min(q[1] - q[0], q[3] - q[2]) >= 1.0 - 1e-6, ("aisle narrower than 1 m", aid)
    found_units = units(layout, hip)
    strip = boarding_strip(layout)
    for u in found_units.values():
        if u.zone is not None and u.zone not in ZONES:
            raise AssertionError(("unit names an unknown zone", u.id, u.zone))
        if u.zone is not None and u.id not in ANYWHERE:
            out = [q for q in u.rects if not inside(q, ZONES[u.zone]["rects"])]
            if out:
                b = (min(q[0] for q in out), max(q[1] for q in out), min(q[2] for q in out), max(q[3] for q in out))
                found[f"outside {u.zone}: {u.id}"] = "x %.2f..%.2f z %.2f..%.2f" % b
        if u.id in ANYWHERE:
            continue
        for aid, q in AISLES.items():
            if any(overlap(a, q) for a in u.rects):
                found[f"in aisle {aid}: {u.id}"] = ""
        if any(overlap(a, q) for a in u.rects for q in strip):
            found[f"on the boarding strip: {u.id}"] = ""
        for cid, (q, ceiling) in CORRIDORS.items():
            if u.top > ceiling and any(overlap(a, q) for a in u.rects):
                found[f"under corridor {cid}: {u.id}"] = "top %.1f m" % u.top
    # Narrow gaps between different units (foot_bay_audit's rule).
    ids = sorted(found_units)
    for i, a in enumerate(ids):
        for b in ids[i + 1:]:
            ua, ub = found_units[a], found_units[b]
            d = min(gap(p, q) for p in ua.rects for q in ub.rects)
            if CLOSED <= d < WALKWAY:
                found[f"narrow gap: {a} | {b}"] = "%.2f m" % d
    # Flow: a trip never carries material to a lower-ranked zone.
    for key, task in sorted(layout["crane"]["tasks"].items()):
        src, dst = task["source_pose"]["position"], task["receiver_pose"]["position"]
        za, zb = zone_of(src), zone_of(dst)
        if za is None or zb is None:
            found[f"trip end outside every zone: {key}"] = f"{za} -> {zb}"
        elif ZONES[za]["rank"] > ZONES[zb]["rank"]:
            found[f"flow backward: {key}"] = f"{za} -> {zb}"
    return found


def load():
    return (json.loads((ASSETS / "workshop-layout.json").read_text()),
            json.loads((ASSETS / "hip-workshop.json").read_text()))


def audit(layout=None, hip=None, quiet=False):
    """Fails on a violation KNOWN does not list, or a KNOWN entry that has gone."""
    if layout is None or hip is None:
        layout, hip = load()
    found = violations(layout, hip)
    new = sorted(k for k in found if k not in KNOWN)
    gone = sorted(k for k in KNOWN if k not in found)
    if new or gone:
        lines = [f"  NEW  {k}  {found[k]}" for k in new] + [f"  GONE {k}  (drop it from KNOWN)" for k in gone]
        raise AssertionError("workshop_zones layout check:\n" + "\n".join(lines))
    if not quiet:
        print(f"WORKSHOP_ZONES PASS: {len(ZONES)} zones, {len(AISLES)} aisles; {len(found)} known violations")
    return found


if __name__ == "__main__":
    import sys
    layout, hip = load()
    found = violations(layout, hip)
    if "--list" in sys.argv:
        for k in sorted(found):
            print(f"    {k!r}: {found[k]!r},")
    else:
        audit(layout, hip)
