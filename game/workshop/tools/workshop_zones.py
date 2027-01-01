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
INTERIOR = (-13.85, 25.85, -8.85, 38.85)  # the main hall; interior() adds the deep aisles
# Walk band: a shape from WALK_LO to WALK_HI above the floor blocks walking.
WALK_LO, WALK_HI = .05, 1.8
# foot_bay_audit's rule: a gap between two things is closed (under CLOSED) or a
# walkway the player fits through (at least WALKWAY).
CLOSED, WALKWAY = .05, .75

# Zones: id -> title, flow rank (material moves to equal or higher ranks) and
# floor rectangles. Ranks: 0 storage, 1 module build, 2 limbs, 3 final assembly.
ZONES = {
    "parts_hall": dict(title="Parts hall", rank=0, rects=[(-12.1, 12.2, -8.85, -.6)]),
    "staging": dict(title="Staging", rank=0, rects=[(12.6, 25.85, -8.85, .2)]),
    "stores": dict(title="Module stores", rank=0, rects=[(-11.4, -3.2, 1.2, 4.6), (-11.4, -3.2, 13.8, 15.8)]),
    # The chest is built where its store used to be: lift, socket stand and the cockpit's track.
    "chest_build": dict(title="Chest build", rank=1, rects=[(-11.4, -3.2, 4.6, 13.8)]),
    "assembly_stores": dict(title="Assembly stores", rank=0, rects=[(-13.85, -2.1, 23.6, 38.85), (-13.85, -11.4, 23.26, 23.6), (-2.1, 3.3, 26.4, 38.85)]),
    "structural_stock": dict(title="Structural stock", rank=0, rects=[(-11.4, -2.1, 17.4, 23.6)]),
    "foot": dict(title="Foot Bay", rank=1, rects=[(8.85, 25.85, 1.2, 6.7), (8.85, 12.0, 6.7, 7.8), (17.6, 25.85, 6.7, 7.8)]),
    "module": dict(title="Heavy Module Bay", rank=1, rects=[(-2.1, 8.75, 1.2, 21.2)]),
    "limb": dict(title="Limb Bay", rank=2, rects=[(10.6, 18.8, 7.8, 21.2), (12.0, 17.6, 6.7, 7.8)]),
    "leg_parking": dict(title="Leg parking", rank=2, rects=[(18.8, 25.85, 7.8, 21.2)]),
    "assembly": dict(title="Final Assembly Bay", rank=3, rects=[(-2.1, 25.85, 22.2, 26.4), (3.3, 25.85, 26.4, 38.85)]),
    "entrance": dict(title="Entrance", rank=0, rects=[(-13.85, -11.4, 1.2, 23.26), (-11.4, -9.4, 15.8, 17.4)]),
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
    "parts_hall": (-12.1, -8.85),      # the hall's west back corner, against the crane column
    "structural_stock": (-10.5, 18.5), # the left shin rack
    "arms": (14.1, -8.35),             # arm parking: the parked cassette's shoulder
    "torso_stores": (-7, 27.5),        # the chest store (5.8 m wide, 5.2 m tall); core and backpack south of it
    "head_stores": (-.7, 33.5),        # the head sides' store, behind the gantry between the left lift and the torso stores; the other head stores round it
    "right_foot": (20.0, -6.0),        # the right foot's store, in the staging area
    "pauldrons": (-.9, 31.45),         # the left pauldron's stand, north of the head stores
}


def at(anchor, dx=0, dz=0):
    """A floor point (x, z) placed from a zone anchor."""
    x, z = ANCHORS[anchor]
    return tuple(int(v) if v == int(v) else v for v in (r(x + dx), r(z + dz)))


# Keep-clear walkways (at least 1 m) between zones.
AISLES = {
    "hall_front": (-12.1, 12.2, -.6, 1.2),
    "staging_front": (12.2, 25.85, .2, 1.2),
    "west_spine": (-3.2, -2.1, 1.2, 17.4),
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


def _spawn():
    """The hangar spawn (x, z) from workshop.gd's SPAWN."""
    import re
    text = (ASSETS.parent / "scripts" / "workshop.gd").read_text()
    x, _, z = re.search(r"const SPAWN = \[([-\d.]+),([-\d.]+),([-\d.]+)", text).groups()
    return float(x), float(z)


# Keep-clear spots inside zones: nothing stands on them.
SX, SZ = _spawn()
KEEP_CLEAR = {
    "hangar_spawn": (SX - 1.0, SX + 1.0, SZ - 1.0, SZ + 1.0),
    # The chest's build lift, at (-7.4, 10.4), and the work round it.
    "chest_lift": (-11.6, -3.2, 5.3, 13.0),
    # The floor stands behind it, the beam on them (3.4 long) and the way round it.
    "chest_stands": (-9.5, -4.7, 14.1, 17.0),
    # Behind them the neck's two pairs of trestles, once the leg members' stands have sunk.
    "neck_bench": (-8.8, -5.0, 18.9, 20.6),
    # The parts trolley (1.30 x 0.70): its home in front of the hall, where no end bay may stand,
    # its way past the parked arm rig, and its parking by the benches and by the core's rig.
    "trolley_home": (7.35, 8.95, -1.05, -.05), "trolley_way": (12.6, 16.3, -.45, .2),
    "trolley_benches": (19.6, 21.6, 6.7, 7.7), "trolley_rig": (5.6, 7.6, 15.58, 16.58),
    # The boosters' lifting frame waits here, on the east end of the hip stands' bed. It is 1.36 m
    # tall at most; the Foot cradle's ride platform passes over it with its deck at 3.7 m or more.
    "lifting_frame": (6.22, 7.52, 3.8, 5.0),
}

# Violations that stand today -> why. The list only shrinks.
KNOWN: dict[str, str] = {
    'flow backward: empty_pallet': 'the empty pallet goes back to its rest in staging after the right foot lands',
    'narrow gap: bay_towers | gantry_access': 'fixed gantry structure',
    'narrow gap: bay_towers | right_lift': 'fixed gantry structure: the lift runs beside its tower',
    'narrow gap: crane_columns | leg_rig_parked': 'the parked leg rig ends beside a crane column',
    'narrow gap: crane_columns | orientation_wreck': 'the orientation wreck stands against a crane column',
    'narrow gap: orientation_stair | orientation_wreck': 'the orientation room: stair and wreck',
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
    ("right_foot_store_", "right_foot_store", "staging"),
    ("pallet_rest_pad_", "pallet_rest", "staging"),
    ("bulky_", "heavy_module_rig", "module"),
    ("chamber_", "chamber_bed", "module"),
    ("bell_", "bell_rack", "assembly_stores"),
    ("core_rack_", "core_rack", "module"),
    ("chest_store_", "chest_store", "assembly_stores"),
    ("backpack_store", "backpack_store", "assembly_stores"),
    ("arm_cassette", "arm_cassette", "staging"), ("arm_park_pedestal_", "arm_cassette", "staging"),
    ("right_arm_store", "right_arm_store", "staging"),
    ("left_pauldron_store", "pauldron_stores", "assembly_stores"), ("right_pauldron_store", "pauldron_stores", "assembly_stores"),
    ("head_baseplate_store", "head_baseplate_store", "assembly_stores"), ("head_left_store", "head_left_store", "assembly_stores"),
    ("head_right_store", "head_right_store", "assembly_stores"), ("head_top_store", "head_top_store", "assembly_stores"),
    ("head_crown_store", "head_crown_store", "assembly_stores"),
    ("gantry_", "gantry", "assembly"),
    ("wing_", "gantry_access", "assembly"), ("rope_", "gantry_access", "assembly"),
]


def platform_rects(p, rail=.06):
    """Plan rectangles of a platform-kit deck and its stairs (rails included):
    the deck, and each flight's run (and rail overrun) out from its edge
    (platform_kit.gd)."""
    x0, x1, z0, z1 = p["deck"]
    out = [(x0 - rail, x1 + rail, z0 - rail, z1 + rail)]
    for f in p.get("stairs", []):
        h = f["width"] / 2 + rail
        run = f["run"] + f.get("rail_overrun", .3)
        if f["edge"] == "x-":
            out.append((x0 - run, x0, f["at"] - h, f["at"] + h))
        elif f["edge"] == "x+":
            out.append((x1, x1 + run, f["at"] - h, f["at"] + h))
        elif f["edge"] == "z-":
            out.append((f["at"] - h, f["at"] + h, z0 - run, z0))
        else:
            out.append((f["at"] - h, f["at"] + h, z1, z1 + run))
    return out


def units(layout, hip):
    """Coarse walk-band footprints of everything standing on the floor."""
    W = layout["workshop"]
    out: dict[str, Unit] = {}

    def unit(uid, zone, title=""):
        if uid not in out:
            out[uid] = Unit(uid, zone, title)
        return out[uid]

    import bell_storage
    import chest_intake
    import chest_racks
    x, y, z = bell_storage.TURN
    # Reserve the finished nozzle's swept width, including shield studs,
    # around the 1.2 m table (design/torso/backpack/parts/bell.py).
    unit("bell_table", "module").add(rect(x, z, 1.724, 1.724), y+1.751)
    unit("intake_stand", "module").add(chest_intake.BED, 1.6)
    for uid, bounds in chest_racks.footprints().items():
        unit(uid, chest_racks.ZONE.get(uid, "assembly_stores")).add(tuple(bounds), 2.2)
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
    for bay in hall["end_bays"]:
        shelving.add((bay["x0"], bay["x1"], bay["z0"], bay["z1"]), hall["height"])
    bank = hall["fasteners"]
    shelving.add((bank["x0"], bank["x1"], bank["z0"], bank["z1"]), hall["height"])
    for b in hall["benches"]:
        bench = unit(b["id"], "foot", b["title"])
        bench.add((b["x0"], b["x1"], b["z0"], b["z1"]), b["top"])

    stand = W["engine_stand"]
    unit("engine_stand", "foot").add(rect(stand["position"][0], stand["position"][2], .86, .86), 1.45)
    eq = hip["equipment"]
    galleries = unit("hip_galleries", "module")
    for p in eq["platforms"]:
        for box in platform_rects(p):
            galleries.add(box, p["top"])
    for sid, s in eq["stands"].items():
        unit("socket_stands", "module").add(rect(s["center"][0], s["center"][2], 2 * (s["half_span"] + .15), 1.56), 1.4)
    for sid, s in eq["rack"].items():
        unit("heavy_part_rack", "module").add(rect(s["position"][0], s["position"][2], 1.0, 1.0), s["stand_height"])
    bed = eq["rack_bed"]  # under all three
    unit("heavy_part_rack", "module").add((*bed["x"], *bed["z"]), bed["top"])
    # The keel drawer pushed in: its T-bar at the hip's front plane (it pulls
    # out over the open floor in front of the hip).
    handle = eq["slide"]["handle"]
    unit("heavy_module_rig", "module").add(rect(handle[0], handle[2], .34, .1), 1.0)
    panel = W["bulky_fixture"]["panel"]
    unit("module_supports_panel", "module").add((panel[0] - .02, panel[0] + .12, panel[2] - .35, panel[2] + .35), 1.3)

    for x in (-.55, .55):  # the pallet rest's rails, onto the right foot's store
        unit("pallet_rest", "staging").add((W["pallet_rest"]["position"][0] + x - .05, W["pallet_rest"]["position"][0] + x + .05, *W["pallet_rest_rails"]), .255)
    jig = layout["foot_jig"]
    foot_jig = unit("foot_jig", "foot")
    head = jig["head"]
    foot_jig.add(rect(head["center"][0], head["center"][2], head["size"][0], head["size"][2]), 1.5)
    beams = jig["beams"]
    reach = beams["x"] + beams["size"][0] / 2
    foot_jig.add((jig["axis"][0] - reach, jig["axis"][0] + reach, beams["z"][0], beams["z"][1]), 1.2)
    p = jig["panel"]
    unit("foot_jig_panel", "foot").add((p[0] + .03, p[0] + .17, p[2] - .95, p[2] + .95), 1.5)
    cradle = layout["crane"]["tasks"]["foot_cradle"]
    at = cradle["source_pose"]["position"]
    xs = [at[0] + c[0] for c in cradle["rack_contacts"]]
    zs = [at[2] + c[2] for c in cradle["rack_contacts"]]
    unit("cradle_rack", "foot").add((min(xs) - .1, max(xs) + .1, min(zs) - .1, max(zs) + .1), .6)
    for tie in cradle["rack_ties"]:  # onto the kit table
        unit("cradle_rack", "foot").add(rect(tie["center"][0], tie["center"][2], tie["size"][0], tie["size"][2]), .2)

    for stand in hall["stands"]:  # the pauldrons standing on them reach past their posts
        unit("pauldron_stores", "assembly_stores").add(rect(stand["x"], stand["z"], stand["w"], stand["d"]), 1.0)
    plate = layout["crane"]["tasks"].get("inner_cheek")
    if plate:  # upright on its posts, lying along z (leg-armour.json)
        at = plate["source_pose"]["position"]
        unit("thigh_plate_stand", "stores").add(rect(at[0], at[2], .5, 2.76), 1.7)
    for key, w, d in (("outer_cheek", .56, 1.13), ("rear_inner_plate", .58, .34), ("rear_outer_plate", .64, .34)):
        plate = layout["crane"]["tasks"].get(key)
        if plate:  # upright beside it, for the hanging leg
            at = plate["source_pose"]["position"]
            unit("thigh_plate_stand", "stores").add(rect(at[0], at[2], w, d), 2.96)
    plate = layout["crane"]["tasks"].get("front_plate")
    if plate:  # tied to the wall column
        at = plate["source_pose"]["position"]
        stand = unit("front_thigh_plate_stand", "foot")
        stand.add(rect(at[0], at[2], 2.3, 1.0), 2.98)
        # Its floor rail, then the length of it that runs along the wall, past the bay's end.
        for u, tie in zip((stand, unit("front_thigh_plate_wall_rail", None)), plate["rack_ties"]):
            u.add(rect(tie["center"][0], tie["center"][2], tie["size"][0], tie["size"][2]), .12)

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
        # The leg cart's step (leg_ride_dock_test), out past the table's end.
        u.add((x + 1.23, x + 2.08, 8.92, 10.01), 1.0)
    station = rail["station_x"]
    tail = rail["tailstock"]
    for s in (-1, 1):
        a, b = sorted((station + s * tail["legs"][0], station + s * tail["legs"][1]))
        unit("tailstock", "limb").add((a, b, tail["z"][0], tail["z"][1]), tail["top"])
    # The foot rig's control post is closed up against that portal's leg: one
    # block to walk round.
    (x0, z0), (x1, z1) = layout["foot_carrier"]["controls"]["body"]
    unit("tailstock", "limb").add((x0, x1, z0, z1), 1.25)
    hs = rail["headstock"]
    unit("headstock", "limb").add((hs["parked_x"] - .6, hs["parked_x"] + .6, hs["track_z"][0] - .3, hs["track_z"][1]), 2.9)
    controls = rail["controls"]
    # The hip clamp's hand wheel stands on its drive housing, closed up to the
    # parked carriage: one block to walk round.
    (x0, x1), _, (z0, z1) = hs["wheel"]["drive"]
    unit("headstock", "limb").add((x0, x1, z0, z1), 1.3)
    x, _, z = controls["lever"]
    unit("leg_rig_controls", "limb").add((x - .62, x + .62, z - .22, z + .22), 1.4)
    towers = rail["towers"]
    for lane_key, s in (("left", -1), ("right", 1)):
        x = rail["lanes"][lane_key]
        a, b = sorted((x + s * 2.6, x + s * 6.0))
        unit("bay_towers", "assembly").add((a, b, towers["base_z"][0], towers["base_z"][1]), towers["top"])

    mp = W["mobile_platform"]
    unit("mobile_platform", "module").add(rect(mp["parking"][0], mp["parking"][2], mp["size"][0], mp["size"][1]), 1.5)
    # Parked raised, its frame stands over the plate; the pit is closed and walked over.
    lift = W["chest_lift"]
    ox, _, oz = lift["origin"]
    boxes = [box for box in lift["solids"]["head"] if box[3] >= 0]
    unit("chest_lift", "chest_build", "Chest lift").add((ox + min(b[0] for b in boxes), ox + max(b[1] for b in boxes),
                                                    oz + min(b[4] for b in boxes), oz + max(b[5] for b in boxes)), 1.15)
    px, _, pz = lift["poses"]["power"]
    boxes = lift["solids"]["power"]
    unit("chest_lift", "chest_build").add((ox + px + min(b[0] for b in boxes), ox + px + max(b[1] for b in boxes),
                                      oz + pz + min(b[4] for b in boxes), oz + pz + max(b[5] for b in boxes)), 2.95)
    c = W["crane"]["console"]
    unit("crane_console", "assembly").add(rect(c[0], c[2], 1.2, 1.2), 1.3)
    for side, e in W["elevators"].items():
        o = e["origin"]
        unit(side + "_lift", "assembly").add(rect(o[0], o[2], e["shaft_size"][0] + .6, e["shaft_size"][1] + .3), 20.0)
    o = W["orientation"]
    st = o["stair"]
    unit("orientation_stair", "entrance").add((st["x0"] - .08, st["x1"] + .08, st["landing"][0], st["runout"]), 5.0)
    wreck = unit("orientation_wreck", "entrance")
    # The game makes its largest piece solid (orientation_room.gd wreck_boxes): the others lie flat round it.
    piece = max(o["wreck"], key=lambda q: (q[1] - q[0]) * (q[3] - q[2]) * (q[5] - q[4]))
    wreck.add((piece[0], piece[1], piece[4], piece[5]), piece[3])
    case = o["case"]
    wreck.add(rect(case["center"][0], case["center"][2], case["size"][0], case["size"][2]), 1.75)
    return out


# --------------------------------------------------------------- the checks
def deep_rooms(layout):
    """The parts hall's deep aisles behind the main hall's wall (author_workshop_blockout.DEEP_AISLES)."""
    return [(room["x0"], room["x1"], room["z0"], room["z1"]) for room in layout["workshop"]["parts_hall"]["deep"]]


def zones(layout):
    """ZONES, with the parts hall's deep aisles."""
    hall = ZONES["parts_hall"]
    return {**ZONES, "parts_hall": {**hall, "rects": hall["rects"] + deep_rooms(layout)}}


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
    placed = zones(layout)
    interior = [INTERIOR] + deep_rooms(layout)
    zone_rects = [(zid, q) for zid, z in placed.items() for q in z["rects"]]
    for i, (za, a) in enumerate(zone_rects):
        for zb, b in zone_rects[i + 1:]:
            assert not overlap(a, b), ("zones overlap", za, zb)
        for aid, q in AISLES.items():
            assert not overlap(a, q), ("zone over an aisle", za, aid)
    for zid, q in zone_rects:
        assert inside(q, interior, 1e-6), ("zone outside the hangar", zid)
    for aid, q in AISLES.items():
        assert min(q[1] - q[0], q[3] - q[2]) >= 1.0 - 1e-6, ("aisle narrower than 1 m", aid)
    found_units = units(layout, hip)
    strip = boarding_strip(layout)
    for u in found_units.values():
        if u.zone is not None and u.zone not in ZONES:
            raise AssertionError(("unit names an unknown zone", u.id, u.zone))
        if u.zone is not None and u.id not in ANYWHERE:
            out = [q for q in u.rects if not inside(q, placed[u.zone]["rects"])]
            if out:
                b = (min(q[0] for q in out), max(q[1] for q in out), min(q[2] for q in out), max(q[3] for q in out))
                found[f"outside {u.zone}: {u.id}"] = "x %.2f..%.2f z %.2f..%.2f" % b
        if u.id in ANYWHERE:
            continue
        for aid, q in AISLES.items():
            if any(overlap(a, q) for a in u.rects):
                found[f"in aisle {aid}: {u.id}"] = ""
        for kid, q in KEEP_CLEAR.items():
            if any(overlap(a, q) for a in u.rects) and u.id != kid:  # its own machine may
                found[f"on the {kid}: {u.id}"] = ""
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
        za, zb = zone_of(src, placed), zone_of(dst, placed)
        if za is None or zb is None:
            found[f"trip end outside every zone: {key}"] = f"{za} -> {zb}"
        elif ZONES[za]["rank"] > ZONES[zb]["rank"]:
            found[f"flow backward: {key}"] = f"{za} -> {zb}"
    # Overhead decks: a crane lifts each load straight up from its store, so a
    # store stands clear of decks overhead (the orientation balcony, 5 m up,
    # held the chest's lift, stage sequence 2026-12-22).
    for oid, deck in overhead(layout).items():
        for key, task in layout["crane"]["tasks"].items():
            p = task["source_pose"]["position"]
            d = gap((p[0], p[0], p[2], p[2]), deck)
            if d < LOAD_RADIUS.get(key, LOAD_RADIUS[""]) + .2:
                found[f"under {oid}: {key}"] = "%.2f m" % d
    return found


# A crane load's half-width in plan, from the store trips' loads as the game
# builds them (the chest module is 5.8 m across the shoulder cups).
LOAD_RADIUS = {"": 1.0, "chest_store": 2.95, "backpack_store": 1.25}


def overhead(layout):
    """Decks overhead that a lifted load could strike, as plan rectangles."""
    deck = layout["workshop"]["orientation"]["balcony"]["deck"]
    return {"orientation balcony": tuple(deck)}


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
