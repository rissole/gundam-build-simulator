"""Frame-up hip build, rig side: hip-workshop.json.

Source of truth: design/torso/hip-build-design.md and hip-build-steps.csv.
This authors the stages hip_frame, hip_waist, hip_armour, the pelvis delivery
page, the hip cylinder batches (hip_cylinders_a/b, built on the workbenches)
and the gantry-side armour
pages at the end of each dock (HL/HR-19/20). The rest of gantry docking, the
guards (hip_guards) and the leg holder are not authored here.

robot-definitions.json comes from author_leg_prototype.py earlier in the chain
(game/workshop README, data model); the hip build is an overlay on it that the
runtime applies:
- new part kinds and the child definitions (hip_socket_l/_r, hip_keel,
  hip_yaw, hip_lean, hip_cylinder);
- `assembly_patches.pelvis`: the crossbeam root, the rig slots (`add_slots`),
  the cylinder slots as hip_cylinder mounts, milestones and manual pages;
- stock, sources, the child parents and cylinder builds, supports, the hip
  rig's equipment spec and the kit storage columns.

Geometry is coarse (boxes and tubes) until Astra's models land. Coordinates:
robot X right, Y forward, Z up (design) become pelvis-local [X, Z-9.2, -Y].
"""
from manual_views import split_view
import argparse
import csv
import json
import math
from copy import deepcopy
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
ASSETS = Path(__file__).resolve().parents[1] / "assets"
PATH = ASSETS / "hip-workshop.json"
STEPS = ROOT / "design" / "torso" / "hip-build-steps.csv"
SCOPE = ("hip_frame", "hip_waist", "hip_armour", "pelvis", "hip_cylinders_a", "hip_cylinders_b")
# Gantry-side hip armour authored here (the rest of each dock is the robot's).
GANTRY_STEPS = {"HL-19": "left_leg_dock", "HL-20": "left_leg_dock", "HR-19": "right_leg_dock", "HR-20": "right_leg_dock"}
# Heavy Module Bay (workshop_zones.ANCHORS["module"], the blockout's
# HEAVY_BAY); the hip centre is 1.2 m above the floor on the rig.
import core_storage  # noqa: E402
import workshop_zones  # noqa: E402
BX, BZ = (float(v) for v in workshop_zones.ANCHORS["module"])
HIP_Y = 1.2
L = 1.3226  # hip cylinder eye-to-eye at neutral (spec 1.323)


def r(v):
    v = round(v, 4)
    return 0.0 if v == 0 else v


def R(x, y, z):
    """Robot coordinates to pelvis-local."""
    return [r(x), r(z - 9.2), r(-y)]


def box(center, size):
    return dict(shape="box", center=[r(v) for v in center], size=[r(v) for v in size])


def tube(center, outer, inner, length, axis="y"):
    return dict(shape="tube", center=[r(v) for v in center], outer=r(outer), inner=r(inner), length=r(length), axis=axis)


# A bare barrel's flange end, down from the base eye's centre: what it stands on.
BARREL_FOOT = .099


class Doc:
    def __init__(self):
        self.parts, self.assemblies, self.items, self.sources = {}, {}, [], {}
        self.supports, self.mirrors = {}, {}
        self.counters = {}

    def kind(self, key, family, title, carry):
        self.parts.setdefault(key, dict(family=family, variant="hip", title=f"{family} · {title}",
                                        short_title=title, carry_class=carry))
        return key

    def uid(self, family):
        self.counters[family] = self.counters.get(family, 0) + 1
        # Shared hardware families already have stock elsewhere: keep hip ids apart.
        mark = "H" if family in SHARED else ""
        return f"{family}__{mark}{self.counters[family]:03}"

    def source(self, uid, family, position, shapes, rotation=(0, 0, 0)):
        self.sources[uid] = dict(family=family, position=[r(v) for v in position],
                                 rotation_degrees=[r(v) for v in rotation], primitives=shapes)

    def item(self, uid, key, family, location="bin", source=None):
        self.items.append(dict(instance_id=uid, source_id=source or uid, part_id=family, kind=key, location=location))


# Part kinds: (family, title, carry). Shared kinds keep their existing keys.
SHARED = {"W-24": "washer", "W-36": "lg-w36", "W-12": "w-12", "H-12040": "h-12040"}
KINDS = {
    "PV-100": ("Rear crossbeam", "equipment"),
    "PV-101": ("Central pedestal", "two_hand"),
    "PV-102-L": ("Diagonal brace, left", "two_hand"),
    "PV-102-R": ("Diagonal brace, right", "two_hand"),
    "PV-103": ("Rotary baseplate", "two_hand"),
    "PV-104": ("Lifting-eye outrigger", "hand"),
    "PV-105": ("Manifold housing", "equipment"),
    "PV-110-L": ("Socket housing, left", "equipment"),
    "PV-110-R": ("Socket housing, right", "equipment"),
    "PV-111": ("Socket bowl liner", "two_hand"),
    "PV-115": ("Clevis parking catch", "hand"),
    "PV-201": ("Cartridge barrel", "two_hand"),
    "PV-202": ("Cartridge gland nut", "hand"),
    "PV-203": ("Rod with piston", "two_hand"),
    "PV-204": ("Spherical rod eye", "hand"),
    "PV-205": ("Spherical base eye", "hand"),
    "PV-206": ("Load-holding valve block", "hand"),
    "PV-207": ("Neutral index rail", "hand"),
    "PV-208": ("Captive neutral index pin", "hand"),
    "PV-209": ("Clockable end collar", "hand"),
    "PV-300": ("Rotary waist bearing", "equipment"),
    "PV-301": ("Yaw pinion drive", "hand"),
    "PV-302": ("Yaw stop block", "hand"),
    "PV-303": ("Captive yaw lock", "hand"),
    "PV-310": ("Rotating lean yoke", "equipment"),
    "PV-311": ("Trunnion bearing", "hand"),
    "PV-312": ("Trunnion cap", "hand"),
    "PV-313": ("Captive lean index pin", "hand"),
    "PV-314": ("Lean stop block", "hand"),
    "PV-320": ("Lean cradle", "equipment"),
    "PV-321": ("Tapered chest key", "hand"),
    "PV-330": ("Lean cartridge", "two_hand"),
    "PV-400": ("Hip hydraulic manifold", "two_hand"),
    "PV-401": ("Hip service block", "hand"),
    "PV-402": ("Cartridge hose pair", "hand"),
    "PV-403": ("Waist service cassette", "two_hand"),
    "PV-404": ("Chest coupling set", "hand"),
    "PV-502": ("Front guard hinge bracket", "hand"),
    "PV-505": ("Central front plate", "two_hand"),
    "PV-510-L": ("Outer plate, left", "two_hand"),
    "PV-510-R": ("Outer plate, right", "two_hand"),
    "PV-511": ("Outer plate hinge", "hand"),
    "PV-520": ("Rear centre skirt", "two_hand"),
    "PV-521-L": ("Rear side skirt, left", "two_hand"),
    "PV-521-R": ("Rear side skirt, right", "two_hand"),
    "PV-530-L": ("Socket housing cap, left", "two_hand"),
    "PV-530-R": ("Socket housing cap, right", "two_hand"),
    "PV-540": ("Fixed band, front", "two_hand"),
    "PV-541": ("Fixed band, rear", "two_hand"),
    "PV-542-L": ("Fixed band, left", "two_hand"),
    "PV-542-R": ("Fixed band, right", "two_hand"),
    "PV-550": ("Moving band, front", "two_hand"),
    "PV-551": ("Moving band, rear", "two_hand"),
    "PV-552-L": ("Moving band, left", "two_hand"),
    "PV-552-R": ("Moving band, right", "two_hand"),
    "PV-H36120": ("M36 × 120 frame bolt", "pocket"),
    "PV-H24080": ("M24 × 80 bolt", "pocket"),
    "PV-P40120": ("Lean eye pin with captive keeper", "pocket"),
    "S-24090": ("M24 × 90 captive screw", "pocket"),
    # The housing bolts keep their part number (implemented 2026-10-24).
    "PV-H36160": ("M36 × 160 socket housing bolt", "pocket"),
}


def key_of(family):
    return SHARED.get(family, family.lower())


# Moving members are never batched (render: separate); the rest of a frame
# merges by its group once complete (design "Render frames").
SEPARATE = {"PV-300", "PV-303", "PV-403", "PV-511", "PV-510-L", "PV-510-R", "PV-115", "PV-313", "PV-330", "PV-P40120",
            "PV-207", "PV-208", "PV-402"}


def parse(cell):
    out = []
    for token in filter(None, cell.split(";")):
        token = token.strip()
        captive = "(captive)" in token
        prepared = "(prepared)" in token
        name, qty = token.split("(")[0].strip().rsplit("×", 1)
        out.append((name.strip(), int(qty), captive, prepared))
    return out


def rows():
    with STEPS.open(newline="", encoding="utf-8") as handle:
        return [row for row in csv.DictReader(handle) if row["stage"] in SCOPE or row["step_id"] in GANTRY_STEPS]


# ---------------------------------------------------------------- geometry
# Each authored connection: (part family, local position, shapes relative to
# it, rotation). Positions are in the owning assembly's frame.
def fastener(family, at, axis="y", sign=-1):
    """Bolt or screw with its head-bearing face at `at`; shank along -axis."""
    d = {"PV-H36120": .036, "PV-H36160": .036, "PV-H24080": .024, "S-24090": .024, "H-12040": .012}[family]
    length = {"PV-H36120": .12, "PV-H36160": .16, "PV-H24080": .08, "S-24090": .09, "H-12040": .04}[family]
    vec = {"x": (1, 0, 0), "y": (0, 1, 0), "z": (0, 0, 1)}[axis]
    shank = [sign * length / 2 * v for v in vec]
    head = [-sign * d / 2 * v for v in vec]
    return at, [tube(shank, d / 2, 0, length, axis), tube(head, d * .75, 0, d, axis)]


def washer(family, at, axis="y"):
    spec = {"W-24": (.022, .013, .004), "W-36": (.033, .019, .006), "W-12": (.012, .0065, .0025)}[family]
    return at, [tube([0, 0, 0], spec[0], spec[1], spec[2], axis)]


def circle(n, radius, y, start=0.0):
    return [[radius * math.cos(start + i * 2 * math.pi / n), y, radius * math.sin(start + i * 2 * math.pi / n)] for i in range(n)]


def lift(points, dy):
    return [[p[0], p[1] + dy, p[2]] for p in points]


# Assembly instance ids of the definitions this file authors.
INSTANCE = {"pelvis": "pelvis", "hip_socket_l": "socket_l", "hip_socket_r": "socket_r", "hip_keel": "keel",
            "hip_yaw": "yaw", "hip_lean": "lean"}

# PV-100 in its own frame (centre robot (0, −.65, 9.70); local z = −Y − .65).
HORN = dict(x=(1.35, 1.80), y=(-.80, -.47), z=(9.57, 9.83))
PV100_SHAPES = [box([0, 0, 0], [2.7, .26, .30])] + [
    box([s * (HORN["x"][0] + HORN["x"][1]) / 2, 0, -(HORN["y"][0] + HORN["y"][1]) / 2 - .65],
        [HORN["x"][1] - HORN["x"][0], .26, HORN["y"][1] - HORN["y"][0]]) for s in (-1, 1)]

# Skirt stand-offs in PV-100's frame (pelvis (0, .5, .65); back face local z
# .15): columns 0.10 wide over the screw rows, out to each skirt's seat face.
STANDOFFS = [box([s * x, 0, .15 + depth / 2], [.10, 1.30, depth]) for s in (-1, 1)
             for x, depth in ((.52, .054), (.68, .074), (1.35, .074))]

# Local frames of the child assemblies in their parents.
SOCKET = {"l": [-1.1, 0, 0], "r": [1.1, 0, 0]}
# What a row after a crane trip leaves in its machine's manual state.
AFTER_DONE = {"lock:lean": {"lean": True}}
KEEL = [0, .15, -.10]
YAW = [0, 1.39, 0]
LEAN = [0, .31, 0]  # in hip_yaw; the trunnion axis is pelvis y 1.70
BEARING = [0, 1.30, 0]


def socket_root(content):
    """PV-110-L: the accepted socket housing (docking clearance depends on it)
    with the three folded-in cylinder clevises and the crossbeam tongue."""
    shapes = deepcopy(content["sources"]["PV-110__001"]["primitives"])
    for n in (1, 2, 3):
        clevis = content["sources"][f"PV-C-CLEVIS__{n:03}"]
        offset = [clevis["position"][i] - SOCKET["l"][i] for i in range(3)]
        for shape in deepcopy(clevis["primitives"]):
            shape["center"] = [r(shape["center"][i] + offset[i]) for i in range(3)]
            shapes.append(shape)
    shapes.append(box([0, .54, .60], [.30, .10, .30]))
    # Integral lugs (PV-01 armour, models/hip-pv01): two front-top pillars for
    # the guard brackets (PV-502 at pelvis X s × 0.55 / 1.50, so local +0.55 /
    # -0.40 on the left housing) and the outboard hinge lug (PV-511 bolts at
    # |X| 1.85). Visual only: the docking collision is socket_collision().
    shapes += [box([.55, .70, -.62], [.12, .50, .26]), box([-.40, .70, -.62], [.12, .50, .26]),
               box([-.59, .52, 0], [.27, .16, .50])]
    return shapes


def socket_collision(s):
    """The housing's open bowl as an octagon of walls, so the hip ball still
    enters from below (the accepted housing was exact context collision), with
    its crown, flange, crossbeam tongue and three upper clevises."""
    shapes = []
    for k in range(8):
        a = math.radians(22.5 + 45 * k)
        for radius, y, height, width, depth in ((.51, -.07, .56, .44, .04), (.585, -.315, .07, .52, .19)):
            shapes.append(dict(type="box", position=[r(radius * math.cos(a)), y, r(radius * math.sin(a))], size=[width, height, depth],
                               rotation_degrees=[0, r(-math.degrees(a) - 90), 0]))
    shapes.append(dict(type="box", position=[0, .50, 0], size=[.78, .07, .78]))
    shapes.append(dict(type="box", position=[0, .525, .60], size=[.30, .07, .30]))
    for upper, _lower in cylinder_points("l" if s < 0 else "r"):
        at = [upper[0] - s * 1.1, -.53, upper[2]]
        shapes.append(dict(type="box", position=[r(v) for v in at], size=[.20, .14, .20]))
    return shapes


def cylinder_points(side):
    """Upper (housing clevis) and lower (leg clevis) eye centres, pelvis-local."""
    out = []
    s = -1 if side == "l" else 1
    for theta in (0, 120, 240):
        a, b = math.radians(theta), math.radians(theta + 45)
        upper = [s * 1.1 + s * .78 * math.cos(a), -.60, -.78 * math.sin(a)]
        lower = [s * 1.1 + s * .48 * math.cos(b), -1.80, -.48 * math.sin(b)]
        out.append((upper, lower))
    return out


def basis_euler(y_axis, up_hint):
    """YXZ Euler degrees of a basis whose local +Y is y_axis and local +Z is the
    projection of up_hint (Godot Basis.from_euler default order)."""
    def norm(v):
        m = math.sqrt(sum(c * c for c in v))
        return [c / m for c in v]
    Y = norm(y_axis)
    dot = sum(a * b for a, b in zip(up_hint, Y))
    Z = norm([up_hint[i] - dot * Y[i] for i in range(3)])
    X = [Y[1] * Z[2] - Y[2] * Z[1], Y[2] * Z[0] - Y[0] * Z[2], Y[0] * Z[1] - Y[1] * Z[0]]
    m = [[X[0], Y[0], Z[0]], [X[1], Y[1], Z[1]], [X[2], Y[2], Z[2]]]
    x = math.asin(max(-1, min(1, -m[1][2])))
    y = math.atan2(m[0][2], m[2][2])
    z = math.atan2(m[1][0], m[1][1])
    return [r(math.degrees(x)), r(math.degrees(y)), r(math.degrees(z))]


def waist_profiles():
    """Load-local solids shared by the rack, crane sweeps and mounted compounds."""
    def ring(y, height, outer, bore):
        return dict(type="ring", position=[0, y, 0], height=height, radius=outer, bore=bore)

    def block(x, y, z, w, h, d):
        return dict(type="box", position=[x, y, z], size=[w, h, d])

    def boss(x, y, radius, length):
        return dict(type="cylinder", position=[x, y, 0], rotation_degrees=[0, 0, 90],
                    height=length, radius=radius)

    bearing = [ring(-.072, .036, .73, .425), ring(.018, .144, .686, .425)]
    yoke = [ring(.044, .088, .66, .4), ring(.217, .258, .412, .392)]
    cradle = [block(0, .327, 0, 1.41, .014, .882)]
    for s in (-1, 1):
        yoke += [block(0, .047, s*.352, .228, .066, .174),
                 block(s*.628, .104, 0, .08, .05, .31),
                 block(s*.711, .152, 0, .248, .044, .366),
                 block(s*.77, .292, 0, .138, .236, .318),
                 boss(s*.775, .31, .145, .13),
                 block(s*.656, .06, -.389, .122, .092, .04),
                 block(s*.615, .054, -.304, .1, .058, .16)]
        cradle += [block(s*.84, .355, 0, .272, .07, 1.10),
                   block(0, .357, s*.58, 1.48, .074, .28),
                   block(s*.629, .16, 0, .092, .32, .392),
                   boss(s*.629, 0, .102, .10), boss(s*.704, 0, .065, .05),
                   block(s*.67, .288, 0, .154, .064, .326)]
        for t in (-1, 1):
            bearing += [block(s*.754, -.12, t*.099, .084, .06, .076),
                        block(s*.099, -.12, t*.754, .076, .06, .084)]
            yoke.append(block(s*.762, .261, t*.176, .05, .17, .066))
            cradle += [dict(type="cylinder", position=[s*.84, .36, t*.58], radius=.14, height=.08),
                       block(s*.34, .33, t*.45, .164, .02, .04),
                       block(s*.71, .257, t*.159, .154, .126, .022)]
        for x in (.611, .709):
            yoke.append(block(s*x, .059, -.469, .016, .096, .17))
            cradle.append(block(s*x, .251, -.52, .016, .14, .112))
    return bearing, yoke, cradle


def primitive_collision(primitives):
    """Collision per primitive instead of one bounding box: boxes stay boxes,
    solid tubes become cylinders and hollow ones eight walls, so bolt heads on
    a flange or ring stay in the open."""
    axes = {"x": [1, 0, 0], "y": [0, 1, 0], "z": [0, 0, 1]}
    result = []
    for p in primitives:
        c = [r(v) for v in p.get("center", [0, 0, 0])]
        if p["shape"] == "box":
            result.append(dict(type="box", position=c, size=p["size"]))
        elif p["shape"] == "sphere":
            result.append(dict(type="sphere", position=c, radius=p["radius"]))
        elif p["shape"] == "ring_plate":
            result.append(dict(type="cylinder", position=c, radius=p["outer"], height=r(p.get("thickness", .02))))
        elif p["shape"] == "tube":
            axis = axes[p["axis"]] if isinstance(p["axis"], str) else p["axis"]
            hint = [0, 0, 1] if abs(axis[2]) < .9 else [1, 0, 0]
            if p["inner"] <= 0:
                result.append(dict(type="cylinder", position=c, radius=p["outer"], height=p["length"], rotation_degrees=basis_euler(axis, hint)))
                continue
            # Perpendicular unit vectors around the axis.
            m = math.sqrt(sum(v * v for v in axis))
            A = [v / m for v in axis]
            dot = sum(a * b for a, b in zip(hint, A))
            U = [hint[i] - dot * A[i] for i in range(3)]
            mu = math.sqrt(sum(v * v for v in U))
            U = [v / mu for v in U]
            V = [A[1] * U[2] - A[2] * U[1], A[2] * U[0] - A[0] * U[2], A[0] * U[1] - A[1] * U[0]]
            radius, wall = (p["outer"] + p["inner"]) / 2, p["outer"] - p["inner"]
            width = 2 * p["outer"] * math.tan(math.pi / 8)
            for k in range(8):
                a = math.pi / 4 * k
                D = [math.cos(a) * U[i] + math.sin(a) * V[i] for i in range(3)]
                result.append(dict(type="box", position=[r(c[i] + radius * D[i]) for i in range(3)], size=[r(width), p["length"], r(wall)],
                                   rotation_degrees=basis_euler(A, D)))
    return result


# ---------------------------------------------------------------- authoring
class Hip:
    def __init__(self, content, definitions):
        self.doc = Doc()
        self.content = content
        self.pelvis_def = definitions["assemblies"]["pelvis"]
        self.defs = {}
        self.pages = {}
        self.order = []  # (stage, owner, page index)
        self.pelvis_slots = {}
        self.slot_stage = {}
        self.fasten_groups = {}
        self.stage = "hip_frame"

    # Assemblies -------------------------------------------------------
    def assembly(self, aid, title, root_family, root_uid, root_shapes, carry, work, **extra):
        doc = self.doc
        key = key_of(root_family)
        doc.kind(key, root_family, KINDS[root_family][0], KINDS[root_family][1])
        doc.source(root_uid, root_family, [0, 0, 0], root_shapes)
        definition = dict(title=title, root_slot="root", frame_source=root_uid, carry_class=carry,
                          work_locations=work, render_groups=True, interaction="components",
                          slots={"root": dict(accepts=key, requires=[], pose_source=root_uid,
                                              label=doc.parts[key]["title"])},
                          milestones={}, manual=[], **extra)
        self.defs[aid] = definition
        self.pages[aid] = definition["manual"]
        return definition

    def slots_of(self, owner):
        return self.pelvis_slots if owner == "pelvis" else self.defs[owner]["slots"]

    def part(self, owner, sid, family, at, shapes, requires, rotation=(0, 0, 0), group=None, mirror=None, **extra):
        """One physical connection: stock item, source and slot."""
        doc = self.doc
        key = key_of(family)
        if family in KINDS:
            doc.kind(key, family, *KINDS[family])
        uid = doc.uid(family)
        doc.source(uid, family, at, shapes, rotation)
        location = extra.pop("location", "bin")
        doc.item(uid, key, family, location)
        if mirror is not None:
            alias = "R-" + uid
            doc.mirrors[alias] = uid
            doc.item(alias, key_of(mirror) if mirror != family else key, mirror, "bin", alias)
            if mirror in KINDS:doc.kind(key_of(mirror), mirror, *KINDS[mirror])
        slot = dict(accepts=key, pose_source=uid, requires=list(requires), label=doc.parts.get(key, {}).get("title", family))
        if family in SEPARATE:
            slot["render"] = "separate"
        elif group:
            slot["merge_group"] = group
        slot.update(extra)
        self.slots_of(owner)[sid] = slot
        self.slot_stage[(owner, sid)] = self.stage
        return sid

    def bolted(self, owner, prefix, bolt, wash, points, requires, axis="y", sign=-1, group=None, captive=False, **extra):
        """Washer then bolt at each point: [washer_n, bolt_n, ...]."""
        ids = []
        sizes = {"W-24": .004, "W-36": .006, "W-12": .0025}
        for n, at in enumerate(points, 1):
            vec = {"x": (1, 0, 0), "y": (0, 1, 0), "z": (0, 0, 1)}[axis]
            t = sizes[wash]
            wat = [at[i] - sign * t / 2 * vec[i] for i in range(3)]
            bat = [at[i] - sign * t * vec[i] for i in range(3)]
            w_at, w_shapes = washer(wash, wat, axis)
            b_at, b_shapes = fastener(bolt, bat, axis, sign)
            wextra, bextra = dict(extra), dict(extra)
            # Aim at the washer's outer face and the bolt head, not the buried
            # middle of the shank (the source bounds' centre).
            head = {"PV-H36120": .036, "PV-H36160": .036, "PV-H24080": .024, "S-24090": .024, "H-12040": .012}[bolt]
            wextra["target_offset"] = [r(-sign * t / 2 * v) for v in vec]
            bextra["target_offset"] = [r(-sign * head / 2 * v) for v in vec]
            if captive:
                for record, family in ((wextra, wash), (bextra, bolt)):
                    pass
            ws = self.part(owner, f"{prefix}/washer_{n}", wash, w_at, w_shapes, requires, group=group, **wextra)
            bs = self.part(owner, f"{prefix}/bolt_{n}", bolt, b_at, b_shapes, [ws], group=group, **bextra)
            if captive:
                self.make_captive(owner, ws)
                self.make_captive(owner, bs)
            ids += [ws, bs]
        return ids

    def make_captive(self, owner, sid):
        slot = self.slots_of(owner)[sid]
        uid = slot["pose_source"]
        support = "captive_" + uid.lower()
        self.doc.supports[support] = dict(parts=[slot["accepts"]], item_ids=[uid])
        for record in self.doc.items:
            if record["instance_id"] == uid:
                record["location"] = "support:" + support
        slot.update(support_required=True, source_supports=[support], captive=True)

    def child(self, owner, sid, assembly, milestone, snap, requires, label, **extra):
        slot = dict(assembly=assembly, milestone=milestone, requires=list(requires), snap_position=[r(v) for v in snap],
                    label=label, **extra)
        self.slots_of(owner)[sid] = slot
        self.slot_stage[(owner, sid)] = self.stage
        return sid

    # Pages --------------------------------------------------------------
    def page(self, stage, owner, title, goal, ids, objectives=None, note=None, step=None):
        record = dict(title=title, goal=goal, slots=list(ids), view="components",
                      objectives=objectives if objectives is not None else [dict(op="fit", slots=list(ids))])
        if note:
            record["note"] = dict(at=0, text=note)
        if step:
            record["step_id"] = step
        # A crane carries the child assembly. Its root identifies the load even
        # when the parent's logical slot has no pose mesh of its own.
        sources = []
        for sid in ids:
            slot = self.slots_of(owner)[sid]
            if "pose_source" in slot:
                sources.append(slot["pose_source"])
            elif "assembly" in slot:
                sources.append(self.defs[slot["assembly"]]["frame_source"])
        record["diagram_views"] = [dict(title=title, sources=sources, context=[], offsets={}, direction=[1, 1, 1],
                                        up=[0, 1, 0], context_padding=.08)]
        view = record["diagram_views"][0]
        # Face the heads and lift captive stacks clear of deep counterbores.
        if title == "Baseplate":
            view["direction"] = [0, 5, 1]
        elif title in ("Left brace", "Right brace"):
            view["direction"] = [1, 5, 1]
        elif title.endswith("socket cap"):
            view["direction"] = [1, 5, 1]
        elif title.endswith(("centre skirt", "side skirt")):
            view["direction"] = [1, 1, 5]
        elif title.endswith("lifting eyes"):
            view["direction"] = [1, 5, 1]
        elif title in ("Guard brackets", "Front plate"):
            record["diagram_views"][0]["direction"] = [1, 1, -2]
        elif title == "Socket liner":
            record["diagram_views"][0]["direction"] = [1, -2, 1]
        elif title == "Trunnion caps":
            split_view(record, lambda sid: sid.startswith("cap_1"), ("Left", "Right"),
                       ([-2, 1, 1], [2, 1, 1]))
        elif title in ("Fixed waist band", "Moving waist band"):
            split_view(record, lambda sid: sid.split("/")[0].endswith(("_1", "_3")),
                       ("Front and left", "Rear and right"), ([-1, 1, -1], [1, 1, 1]))
            # The long band spans the portrait panel vertically.
            for view in record["diagram_views"]:
                view["up"] = [1, 0, -1]
        if title.endswith(("socket cap", "centre skirt", "side skirt", "waist band")):
            for sid, uid in zip(ids, sources):
                if "/" not in sid:continue
                direction = self.slots_of(owner)[sid]["target_offset"]
                length = .055 if "/washer" in sid else .155
                offset = [r(length * x / max(map(abs, direction))) for x in direction]
                for figure in record["diagram_views"]:
                    if uid in figure["sources"]:figure["offsets"][uid] = offset
        manual = self.pelvis_pages if owner == "pelvis" else self.pages[owner]
        manual.append(record)
        self.order.append((stage, owner, len(manual) - 1))
        return record

    # ------------------------------------------------------------------
    def build(self):
        doc = self.doc
        self.pelvis_pages = []
        csv_rows = rows()
        assert csv_rows
        self.stage = "hip_frame"
        self.frame()
        self.sockets()
        self.keel()
        self.stage = "hip_waist"
        self.waist()
        self.stage = "hip_armour"
        self.armour()
        self.stage = "hip_cylinders"
        self.cylinders()
        self.delivery()
        self.gantry_armour()
        return csv_rows

    # hip_frame ----------------------------------------------------------
    def frame(self):
        doc = self.doc
        P = "pelvis"
        doc.kind("pv-100", "PV-100", *KINDS["PV-100"])
        # 3.60 m: the bar between the socket pockets plus two gantry horns,
        # X ±1.35..±1.80, Y −.47..−.80 (leg-holder-and-gantry-grip.md, Part 2).
        # The gantry noses bear on the horn undersides and its hooks close on
        # their tops; inboard of |X| 1.66 only the heavy module rig's pads.
        # Coarse skirt stand-offs on its back face, behind each skirt screw
        # column (PV-520 at |X| .52, PV-521 at .68 / 1.35; the models' screw rows
        # at pelvis y -0.10 / 1.10), so the captive screws visibly land. Visual
        # only: the crossbeam's collision stays the bar and its horns.
        doc.source("PV-100__001", "PV-100", R(0, -.65, 9.70), PV100_SHAPES + STANDOFFS)
        # The accepted beam is milled down to y=.54 under each socket.
        # Its full-height proxy hid both housing screw rows inside the beam.
        beam = [box([0, 0, 0], [1.732, .26, .30]), *PV100_SHAPES[1:]]
        for side in (-1, 1):
            beam += [box([side*1.10, -.045, 0], [.468, .17, .30]),
                     box([side*1.342, 0, 0], [.016, .26, .30]),
                     box([side*1.10, .06, .1275], [.468, .04, .045])]
        doc.parts["pv-100"]["collision_shapes"] = primitive_collision(beam)
        doc.item("PV-100__001", "pv-100", "PV-100", "support:bulky_fixture")
        self.pelvis_slots["frame"] = dict(accepts="pv-100", requires=[], pose_source="PV-100__001",
                                          label="PV-100 · Rear crossbeam", merge_group="frame")
        ped = self.part(P, "pedestal", "PV-101", [0, .85, .125], [box([0, 0, 0], [.48, .60, .75]), box([0, -.235, .495], [.5, .03, .3])],
                        ["frame"], group="frame")
        # An open-topped box until the baseplate closes it (the keel bolts go
        # up through its floor from inside).
        t = .03
        doc.parts["pv-101"]["collision_shapes"] = [
            dict(type="box", position=[0, r(-.30 + t / 2), 0], size=[.48, t, .75]),
            dict(type="box", position=[r(-.24 + t / 2), 0, 0], size=[t, .60, .75]), dict(type="box", position=[r(.24 - t / 2), 0, 0], size=[t, .60, .75]),
            dict(type="box", position=[0, 0, r(-.375 + t / 2)], size=[.48, .60, t]), dict(type="box", position=[0, 0, r(.375 - t / 2)], size=[.48, .60, t]),
            dict(type="box", position=[0, -.235, .495], size=[.5, .03, .3])]
        ids = self.bolted(P, "pedestal", "PV-H36120", "W-36", [[x, .63, z] for z in (.56, .72) for x in (-.20, -.08, .08, .20)], [ped], group="frame")
        self.page("hip_frame", P, "Pedestal on the crossbeam", "Bolt the pedestal down onto the crossbeam.", [ped] + ids, step="HF-02")
        for s, side, step in ((-1, "l", "HF-03"), (1, "r", "HF-04")):
            a, b = [s * .52, .60, .65], [s * .42, 1.15, -.25]
            axis = [b[i] - a[i] for i in range(3)]
            length = math.sqrt(sum(v * v for v in axis))
            mid = [(a[i] + b[i]) / 2 for i in range(3)]
            brace = self.part(P, f"brace_{side}", f"PV-102-{side.upper()}", mid, [tube([0, 0, 0], .09, 0, length, [v / length for v in axis])],
                              [ped], group="frame")
            # A diagonal tube's bounding box would fill the socket's landing space.
            doc.parts[key_of(f"PV-102-{side.upper()}")]["collision_shapes"] = [
                dict(type="cylinder", radius=.09, height=r(length), position=[0, 0, 0], rotation_degrees=basis_euler(axis, [0, 1, 0]))]
            # PV-102 foot and recessed crown seats, in the model's hole pattern.
            points = [[s * .477, .663, z] for z in (.61, .70)] + [[s * x, 1.116, -.205] for x in (.375, .465)]
            ids = self.bolted(P, f"brace_{side}", "PV-H36120", "W-36", points, [brace], group="frame")
            self.page("hip_frame", P, f"{'Left' if s < 0 else 'Right'} brace", "Bolt the diagonal brace to the crossbeam and pedestal.", [brace] + ids, step=step)

    def sockets(self):
        doc = self.doc
        aid = "hip_socket_l"
        definition = self.assembly(aid, "Hip socket, left", "PV-110-L", "PV-110-L__001", socket_root(self.content), "equipment", ["support"])
        doc.item("PV-110-L__001", "pv-110-l", "PV-110-L", "support:socket_stand_l")
        liner = self.part(aid, "liner", "PV-111", [0, 0, 0], [dict(shape="hemisphere_shell", center=[0, 0, 0], inner=.44, outer=.455)],
                          ["root"], group="socket")
        # A shell's bounding box would fill the bowl the hip ball (LG-120, a
        # 0.9 m collision cube) rises into: only the crown above it collides.
        doc.parts["pv-111"]["collision_shapes"] = [dict(type="box", position=[0, .47, 0], size=[.5, .02, .5])]
        screws = self.bolted(aid, "liner", "H-12040", "W-12", circle(8, .62, -.35, math.pi / 8), [liner], sign=1, group="socket")
        self.page("hip_frame", aid, "Socket liner", "Drop the liner into the upturned bowl and screw it in.", [liner] + screws, step="HF-06",
                  note="The bowl faces up only on its stand.")
        catches = []
        for n, (upper, _lower) in enumerate(cylinder_points("l"), 1):
            at = [upper[i] - SOCKET["l"][i] for i in range(3)]
            at[1] += .11
            catches.append(self.part(aid, f"catch_{n}", "PV-115", at, [box([0, 0, 0], [.05, .05, .12])], ["root"]))
        self.page("hip_frame", aid, "Parking catches", "Fit a parking catch over each upper clevis, set open, then turn the stand over.", catches, step="HF-07",
                  objectives=[dict(op="fit", slots=catches), dict(op="operate", machine="hip_rig", command="turn:socket_stand_l",
                                                                   completed_by=dict(owner="pelvis", slot="socket_l"))])
        definition["milestones"]["prepared"] = list(definition["slots"])
        doc.parts["pv-110-l"]["collision_shapes"] = socket_collision(-1)
        # The right socket mirrors the left: mirrored sources and its own stock.
        right = deepcopy(definition)
        right["title"] = "Hip socket, right"
        doc.kind("pv-110-r", "PV-110-R", *KINDS["PV-110-R"])
        doc.parts["pv-110-r"]["collision_shapes"] = socket_collision(1)
        for sid, slot in right["slots"].items():
            source = slot["pose_source"]
            slot["pose_source"] = "R-" + source
            doc.mirrors["R-" + source] = source
            if sid == "root":
                slot["accepts"] = "pv-110-r"
                slot["label"] = doc.parts["pv-110-r"]["title"]
                doc.item("PV-110-R__001", "pv-110-r", "PV-110-R", "support:socket_stand_r", "R-" + source)
            else:
                doc.item("R-" + source, slot["accepts"], doc.parts[slot["accepts"]]["family"] if slot["accepts"] in doc.parts else next(
                    i["part_id"] for i in doc.items if i["instance_id"] == source), "bin", "R-" + source)
        right["frame_source"] = "R-PV-110-L__001"
        for page in right["manual"]:
            for objective in page["objectives"]:
                if objective.get("command") == "turn:socket_stand_l":
                    objective["command"] = "turn:socket_stand_r"
                    objective["completed_by"] = dict(owner="pelvis", slot="socket_r")
            for view in page["diagram_views"]:
                view["sources"] = ["R-" + uid for uid in view["sources"]]
            page["step_id"] = {"HF-06": "HF-11", "HF-07": "HF-12"}[page["step_id"]]
            page.pop("note", None)  # taught once, on the left socket
        self.defs["hip_socket_r"] = right
        self.pages["hip_socket_r"] = right["manual"]
        for index in range(len(right["manual"])):
            self.order.append(("hip_frame", "hip_socket_r", index))
        P = "pelvis"
        # Crane trips, housing bolts and outriggers, per side.
        for s, side in ((-1, "l"), (1, "r")):
            Side = "Left" if s < 0 else "Right"
            sid = self.child(P, "socket_" + side, "hip_socket_" + side, "prepared", SOCKET[side], ["frame"],
                             f"{Side} hip socket", support_required=True, source_supports=["crane_rigging"])
            self.crane_page("hip_frame", P, f"{Side} socket onto the crossbeam", f"Crane the {'left' if s < 0 else 'right'} socket from its stand into the crossbeam pocket.",
                            sid, "socket_" + side, "HF-09" if side == "l" else "HF-14")
            bolts = self.bolted(P, f"housing_{side}", "PV-H36160", "W-36", [[s * 1.1 + d, .56, .60] for d in (-.15, .15)], [sid], group="hip-" + side.upper())
            self.page("hip_frame", P, f"{Side} housing bolts", "Bolt the housing down through the crossbeam.", bolts, step="HF-15" if s < 0 else "HF-16")
            ids = []
            for n, z in enumerate((-.70, .70), 1):
                at = [s * 1.15, .75, z]
                shapes = [tube([0, 0, 0], .11, .05, .08, "z"), box([0, -.16, 0], [.14, .20, .12]), box([0, -.14, (.65 - z) / 2], [.14, .10, abs(.65 - z) + .12])]
                # PV-104 is an eye on a low sole. No horizontal bar
                # crosses the other lifting eye or the socket pocket.
                out = self.part(P, f"outrigger_{side}{n}", "PV-104", at, shapes, [bolts[-1], bolts[1]], group="hip-" + side.upper())
                doc.parts["pv-104"]["collision_shapes"] = primitive_collision([
                    box([0, -.176, 0], [.312, .028, .108]), box([0, -.081, 0], [.178, .162, .036]),
                    tube([0, 0, 0], .095, .05, .036, "z")])
                zs = (z - .026, z + .026)
                ids += [out] + self.bolted(P, f"outrigger_{side}{n}", "PV-H24080", "W-24",
                                           [[s * 1.15 + dx, .568, zz] for zz in zs for dx in (-.123, .123)], [out], group="hip-" + side.upper())
            self.page("hip_frame", P, f"{Side} lifting eyes", "Bolt both lifting-eye outriggers over the housing crown.", ids,
                      step="HF-17" if s < 0 else "HF-18")

    def _liner_ids(self, aid):
        return [sid for sid in self.defs[aid]["slots"] if sid.startswith("liner/")]

    def keel(self):
        doc = self.doc
        definition = self.assembly("hip_keel", "Hip keel", "PV-105", "PV-105__001", [box([0, 0, 0], [.40, .80, .45])], "equipment", ["support"])
        doc.item("PV-105__001", "pv-105", "PV-105", "support:keel_slide")
        manifold = self.part("hip_keel", "manifold", "PV-400", [0, .30, 0], [box([0, 0, 0], [.26, .14, .30])], ["root"], group="keel", sight_depth=.28)
        # The keel run in on the slide retires the slide-out stop. With the
        # manifold in, the page is done wherever the drawer is, so pushing it
        # back in tracks "Run the keel in", not this page's "pull it out".
        record = self.page("hip_frame", "hip_keel", "Manifold into the keel", "Pull the slide out and drop the manifold into the keel.", [manifold], step="HF-21",
                           objectives=[dict(op="operate", machine="hip_rig", command="slide:out", completed_by=dict(owner="pelvis", slot="keel")),
                                       dict(op="fit", slots=[manifold])])
        record["completed_by"] = dict(owner="@self", slot=manifold)
        definition["milestones"]["prepared"] = list(definition["slots"])
        P = "pelvis"
        keel = self.child(P, "keel", "hip_keel", "prepared", KEEL, ["pedestal"], "Hip keel",
                          support_required=True, source_supports=["keel_slide"])
        self.page("hip_frame", P, "Run the keel in", "Push the slide in under the pedestal.", [keel], step="HF-22",
                  objectives=[dict(op="seat", slot=keel, via=dict(machine="hip_rig", command="slide:in"))])
        # PV-105 has an open centre. Its two upper rails flank the pedestal.
        bolts = self.bolted(P, "keel", "PV-H24080", "W-24", [[x, .55, z] for x in (-.287, .287) for z in (-.20, .14)], [keel], group="frame")
        self.page("hip_frame", P, "Keel bolts", "Bolt the keel beside the pedestal.", bolts, step="HF-23")
        blocks = [self.part(P, f"service_{side}", "PV-401", R(s * .78, .70, 9.05), [box([0, 0, 0], [.24, .20, .12])], ["socket_" + side], group="frame")
                  for s, side in ((-1, "l"), (1, "r"))]
        self.page("hip_frame", P, "Service blocks", "Fit a service block to each housing front and plug them in.", blocks, step="HF-24",
                  objectives=[dict(op="fit", slots=blocks), dict(op="operate", machine="hip_rig", command="couple:services")])

    # hip_waist ----------------------------------------------------------
    def waist(self):
        doc = self.doc
        P = "pelvis"
        base = self.part(P, "baseplate", "PV-103", [0, 1.12, 0], [box([0, 0, 0], [1.0, .06, 1.0])], ["brace_l", "brace_r", "keel/bolt_4"] + [f"keel/bolt_{n}" for n in (1, 2, 3)] +
                         [f"brace_{s}/bolt_{n}" for s in "lr" for n in (3, 4)], group="waist-base",
                         # The waist runs on the coupled services: fitted, it holds them coupled.
                         requires_state={"machine": "hip_rig", "state": {"services": True}}, state_refusal="Service plug first")
        # PV-103's paired counterbores are 29 mm below the 1.21 m face.
        deck = [[s*x, 1.181, z] for s in (-1, 1) for x, z in
                ((.082, .47), (.195, .47), (.211, .238), (.211, .046), (.192, -.22), (.08, -.22))]
        ids = self.bolted(P, "baseplate", "PV-H24080", "W-24", deck, [base], group="waist-base")
        self.page("hip_waist", P, "Baseplate", "Bolt the baseplate over the pedestal box.", [base] + ids, step="HW-01")
        doc.kind("pv-300", "PV-300", *KINDS["PV-300"])
        doc.source("PV-300__001", "PV-300", BEARING, [box([0, -.12, 0], [1.62, .06, 1.62]), tube([0, 0, 0], .70, .425, .18)])
        doc.item("PV-300__001", "pv-300", "PV-300", "support:heavy_rack_bearing")
        self.pelvis_slots["bearing"] = dict(accepts="pv-300", pose_source="PV-300__001", requires=[f"baseplate/bolt_{n}" for n in range(1, 13)],
                                            label="PV-300 · Rotary waist bearing", render="separate",
                                            support_required=True, source_supports=["crane_rigging"])
        self.crane_page("hip_waist", P, "Waist bearing", "Crane the bearing from the heavy-part rack onto the baseplate.", "bearing", "hip_bearing", "HW-02")
        # Sixteen seats on PV-103, four flush side pads and four end
        # pads relieved by 12 mm under the fixed band.
        seats = [[x, 1.198 if abs(z) > .73 else y, z] for x, y, z in circle(24, .76, 1.21, math.pi / 24)]
        ring = self.bolted(P, "base_ring", "PV-H24080", "W-24", seats, ["bearing"], group="waist-base")
        self.page("hip_waist", P, "Base-ring bolts", "Bolt the bearing's base ring all round.", ring, step="HW-03",
                  note="24 bolts: restock halfway round.")
        pinion = self.part(P, "pinion", "PV-301", [.89, 1.32, 0], [box([0, 0, 0], [.32, .33, .32])], ring, group="waist-base")
        ids = self.bolted(P, "pinion", "PV-H24080", "W-24", [[.89 + dx, 1.49, dz] for dx in (-.12, .12) for dz in (-.12, .12)], [pinion], group="waist-base")
        self.page("hip_waist", P, "Yaw pinion", "Bolt the yaw pinion beside the bearing.", [pinion] + ids, step="HW-04")
        stops = []
        for n, z in enumerate((-.58, .58), 1):
            stop = self.part(P, f"yaw_stop_{n}", "PV-302", [-.50, 1.26, z], [box([0, 0, 0], [.14, .10, .14])], ring, group="waist-base")
            stops += [stop] + self.bolted(P, f"yaw_stop_{n}", "PV-H24080", "W-24", [[-.50 + dx, 1.31, z] for dx in (-.04, .04)], [stop], group="waist-base")
        self.page("hip_waist", P, "Yaw stops", "Bolt both yaw stop blocks.", stops, step="HW-05")
        lock = self.part(P, "yaw_lock", "PV-303", [0, 1.37, -.70], [box([0, 0, 0], [.12, .10, .12])], ring)
        self.page("hip_waist", P, "Yaw lock", "Fit the yaw lock and push it in.", [lock], step="HW-06",
                  objectives=[dict(op="fit", slots=[lock]), dict(op="operate", machine="module_supports", command="lock:yaw")])
        # Aimed at its top end, standing out of the bearing bore.
        cassette = self.part(P, "cassette", "PV-403", [0, 1.25, 0], [tube([0, 0, 0], .14, .06, .50)], ring, target_offset=[.027, .25, -.099])
        self.page("hip_waist", P, "Service cassette", "Stand the cassette in the bearing bore and plug its lower end in.", [cassette], step="HW-08",
                  objectives=[dict(op="fit", slots=[cassette]), dict(op="operate", machine="hip_rig", command="couple:cassette_lower")])
        # hip_yaw and hip_lean, built in place once mounted.
        # Mounted children share the hip's coarse compound collision; their
        # connections are aimed through it (as an open station would be).
        yaw = self.assembly("hip_yaw", "Lean yoke", "PV-310", "PV-310__001",
                            [box([x, .11, 0], [.16, .48, .42]) for x in (-.78, .78)] + [tube([x, .31, 0], .13, .08, .12, "x") for x in (-.78, .78)] +
                            [tube([0, .04, 0], .70, .40, .08)], "equipment", ["support"], access_policy="mounted",
                            service_access="assisted")
        doc.item("PV-310__001", "pv-310", "PV-310", "support:heavy_rack_yoke")
        lean = self.assembly("hip_lean", "Lean cradle", "PV-320", "PV-320__001", self.cradle_shapes(), "equipment", ["support"], access_policy="mounted",
                             service_access="assisted")
        doc.item("PV-320__001", "pv-320", "PV-320", "support:heavy_rack_cradle")
        bearing, yoke, cradle = waist_profiles()
        # The shoes travel with the loose bearing and stay behind on fitting.
        self.pelvis_slots["bearing"]["collision_shapes"] = bearing
        doc.parts["pv-300"]["collision_shapes"] = bearing + [
            dict(type="box", position=[x, -.12, z], size=[.19, .06, .096])
            for x in (-.36, .36) for z in (-.43, .43)]
        doc.parts["pv-310"]["collision_shapes"] = yoke
        doc.parts["pv-320"]["collision_shapes"] = cradle
        gate_yaw = {"all": [{"machine": "module_supports", "state": {"yaw": True}},
                            {"machine": "hip_rig", "state": {"cassette_lower": True}, "refusal": "Plug in the cassette"}]}
        ysid = self.child(P, "yaw", "hip_yaw", "mountable", YAW, ring + [lock, cassette], "Lean yoke",
                          support_required=True, source_supports=["crane_rigging"], requires_state=gate_yaw, state_refusal="Push the twist lock in")
        self.crane_page("hip_waist", P, "Lean yoke", "Crane the yoke from the heavy-part rack onto the upper ring.", ysid, "hip_yaw", "HW-10")
        Y = "hip_yaw"
        # The ring bolts go into the bearing's upper ring: only with the yoke on the hip.
        on_hip = dict(requires_state={"owner": "pelvis", "slot": "yaw"}, state_refusal="Lean yoke first")
        ring2 = self.bolted(Y, "ring", "PV-H24080", "W-24", circle(24, .55, .085, math.pi / 24), ["root"], group="yoke", **on_hip)
        self.page("hip_waist", Y, "Yoke bolts", "Bolt the yoke to the upper ring all round.", ring2, step="HW-11")
        bearings = [self.part(Y, f"trunnion_{n}", "PV-311", [x, .31, 0], [tube([0, 0, 0], .08, .05, .10, "x")], ["root"], group="yoke")
                    for n, x in enumerate((-.78, .78), 1)]
        self.page("hip_waist", Y, "Trunnion bearings", "Press a trunnion bearing into each yoke bore.", bearings, step="HW-12")
        stops = []
        for n, z in enumerate((-.30, .30), 1):
            stop = self.part(Y, f"lean_stop_{n}", "PV-314", [0, .12, z], [box([0, 0, 0], [.20, .08, .06])], ["root"], group="yoke")
            stops += [stop] + self.bolted(Y, f"lean_stop_{n}", "H-12040", "W-12", [[dx, .16, z] for dx in (-.06, .06)], [stop], group="yoke")
        self.page("hip_waist", Y, "Lean stops", "Screw both lean stop blocks to the yoke.", stops, step="HW-13")
        pin = self.part(Y, "lean_pin", "PV-313", [.92, .31, 0], [tube([0, 0, 0], .04, 0, .20, "x")], ["root"])
        self.page("hip_waist", Y, "Lean index pin", "Fit the lean pin in the yoke's right boss, extended.", [pin], step="HW-14")
        lsid = self.child(Y, "cradle", "hip_lean", "mountable", LEAN, bearings + stops + [pin], "Lean cradle",
                          support_required=True, source_supports=["crane_rigging"], **on_hip)
        self.crane_page("hip_waist", Y, "Lean cradle", "Crane the cradle onto the yoke trunnions, keyhole over the pin, then insert the tilt lock pin.", lsid, "hip_lean", "HW-15",
                        after=[dict(op="operate", machine="module_supports", command="lock:lean")])
        caps = []
        for n, x in enumerate((-.86, .86), 1):
            cap = self.part(Y, f"cap_{n}", "PV-312", [x, .31, 0], [tube([0, 0, 0], .14, 0, .04, "x")], [lsid], group="yoke")
            sx = 1 if x > 0 else -1
            caps += [cap] + self.bolted(Y, f"cap_{n}", "PV-H24080", "W-24", [[x + sx * .02, .31 + dy, dz] for dy in (-.09, .09) for dz in (-.09, .09)],
                                        [cap], axis="x", sign=-sx, group="yoke")
        self.page("hip_waist", Y, "Trunnion caps", "Bolt a cap over each trunnion.", caps, step="HW-17")
        carts = []
        gate_lean = {"machine": "module_supports", "state": {"lean": True}}
        for n, x in enumerate((-.66, .66), 1):
            cart = self.part(Y, f"lean_cartridge_{n}", "PV-330", [x, .06, -.50], [tube([0, .13, 0], .05, 0, .26), tube([0, .34, -.01], .02, 0, .25),
                             tube([0, 0, 0], .055, .025, .08, "x"), tube([0, .47, -.02], .055, .025, .08, "x")], [lsid],
                             requires_state=gate_lean, state_refusal="Push the tilt lock in")
            pins = []
            for end, at in (("lower", [x, .06, -.50]), ("upper", [x, .53, -.52])):
                pins.append(self.part(Y, f"lean_cartridge_{n}/{end}_pin", "PV-P40120", at, [tube([0, 0, 0], .02, 0, .12, "x")], [cart]))
            carts += [cart] + pins
        self.page("hip_waist", Y, "Lean cartridges", "Pin both lean cartridges between yoke and cradle.", carts, step="HW-18")
        X = "hip_lean"
        keys = []
        for n, (x, z) in enumerate([(x, z) for x in (-.92, .92) for z in (-.25, .25)], 1):
            key = self.part(X, f"key_{n}", "PV-321", [x, .46, z], [box([0, 0, 0], [.08, .12, .12])], ["root"], group="cradle")
            keys += [key] + self.bolted(X, f"key_{n}", "H-12040", "W-12", [[x, .52, z + dz] for dz in (-.03, .03)], [key], group="cradle")
        self.page("hip_waist", X, "Chest keys", "Screw the four tapered chest keys to the cradle.", keys, step="HW-19")
        couplings = [self.part(X, f"coupling_{n}", "PV-404", [x, .25, 0], [box([0, 0, 0], [.10, .16, .20])], ["root"], group="cradle")
                     for n, x in enumerate((-.80, .80), 1)]
        self.page("hip_waist", X, "Chest coupling sets", "Fit a coupling set to each side of the cradle, then plug in the cassette's upper end.", couplings, step="HW-20",
                  objectives=[dict(op="fit", slots=couplings), dict(op="operate", machine="hip_rig", command="couple:cassette_upper")])
        for definition in (yaw, lean):
            definition["milestones"]["mountable"] = ["root"]
        yaw["milestones"]["cradle_seated"] = ["cradle"]
        self._lean_couplings = couplings

    def cradle_shapes(self):
        shapes = []
        for x in (-.84, .84):
            shapes += [box([x, .36, 0], [.28, .08, .96]), tube([x, 0, 0], .08, 0, .26, "x"), box([x, .17, 0], [.12, .34, .35])]
            for z in (-.58, .58):
                shapes += [tube([x, .36, z], .14, .0185, .08), box([x, .36, z + (.10 if z > 0 else -.10)], [.28, .08, .08])]
        for z in (-.58, .58):
            shapes.append(box([0, .36, z], [1.40, .08, .28]))
        return shapes

    # hip_armour ---------------------------------------------------------
    # PV-01 positions from the accepted armour models (models/hip-pv01/output,
    # node bounds in pelvis-local metres; the moving band in the lean cradle's
    # frame, pelvis y 1.70). Fastener points are the seat faces under the washers.
    def armour(self):
        P, X = "pelvis", "hip_lean"
        ids = []
        for s, side in ((-1, "l"), (1, "r")):
            for n, x in enumerate((.55, 1.50), 1):
                at = [s * x, 1.024, -.839]
                b = self.part(P, f"guard_bracket_{side}{n}", "PV-502", at, [box([0, 0, 0], [.14, .20, .12])], [f"housing_{side}/bolt_2"], group="armour")
                ids += [b] + self.bolted(P, f"guard_bracket_{side}{n}", "PV-H24080", "W-24", [[s * x + dx, .97, -.815] for dx in (-.042, .042)], [b],
                                         axis="z", sign=1, group="armour")
        self.page("hip_armour", P, "Guard brackets", "Bolt the four open-hook guard brackets to the housing lugs.", ids, step="HA-01")
        ids = []
        for s, side in ((-1, "l"), (1, "r")):
            # Fore-aft hinge with its latch below; the lug bolts go in from outboard.
            at = [s * 1.89, .562, 0]
            h = self.part(P, f"plate_hinge_{side}", "PV-511", at, [box([0, 0, 0], [.13, 1.09, .78]), box([s * .059, -.57, 0], [.17, .19, .16])],
                          [f"housing_{side}/bolt_2"])
            ids += [h] + self.bolted(P, f"plate_hinge_{side}", "PV-H24080", "W-24", [[s * 1.875, .52, dz] for dz in (.165, -.165)], [h],
                                     axis="x", sign=-s, group="armour")
        hinges = self.page("hip_armour", P, "Outer plate hinges", "Bolt an outer-plate hinge to each housing.", ids, step="HA-02")
        split_view(hinges, lambda sid: sid.startswith("plate_hinge_l"), ("Left", "Right"),
                   ([-2, 1, 1], [2, 1, 1]))
        for s, side, step in ((-1, "l", "HA-03"), (1, "r", "HA-04")):
            # The cap sits outboard over the housing crown, on its crown posts.
            # Its blockout top is the screw seats (the model recesses them).
            cap = self.part(P, f"socket_cap_{side}", f"PV-530-{side.upper()}", [s * 1.52, .925, 0], [box([0, -.023, 0], [.56, .504, .90])],
                            [f"housing_{side}/bolt_2", f"outrigger_{side}1/bolt_4", f"outrigger_{side}2/bolt_4"], group="armour")
            screws = self.bolted(P, f"socket_cap_{side}", "S-24090", "W-24", [[s * x, 1.154, dz] for x in (1.369, 1.566) for dz in (.35, -.35)], [cap],
                                 group="armour", captive=True)
            self.armour_page(P, f"{'Left' if s < 0 else 'Right'} socket cap", "Set the cap over the socket crown and fasten its captive screws.", cap, screws, step)
        plate = self.part(P, "front_plate", "PV-505", [0, .70, -.895], [box([0, 0, 0], [.64, .90, .07])], ["keel/bolt_4"], group="armour")
        screws = self.bolted(P, "front_plate", "S-24090", "W-24", [[dx, dy, -.928] for dx in (-.22, .22) for dy in (.40, 1.00)], [plate],
                             axis="z", sign=1, group="armour", captive=True)
        self.armour_page(P, "Front plate", "Hang the front plate on its standoffs and fasten it.", plate, screws, "HA-05")
        skirt = self.part(P, "rear_skirt", "PV-520", [0, .50, .95], [box([0, 0, -.046], [1.19, 1.50, .10])], ["frame"], group="armour")
        screws = self.bolted(P, "rear_skirt", "S-24090", "W-24", [[dx, dy, .954] for dx in (-.52, .52) for dy in (-.10, 1.10)], [skirt],
                             axis="z", sign=-1, group="armour", captive=True)
        self.armour_page(P, "Rear centre skirt", "Fit the rear centre skirt to the crossbeam and fasten it.", skirt, screws, "HA-06")
        band = self.band(P, "fixed", ("PV-540", "PV-541", "PV-542-L", "PV-542-R"), y=1.35, side_y=1.35, height=.30, side_height=.30,
                         screw_y=1.40, front_x=.67, side_z=.545, requires=["pinion/bolt_4", "yaw_stop_2/bolt_2", "yaw_lock"], group="armour", gate=None)
        self.armour_page(P, "Fixed waist band", "Fit the four fixed band panels and fasten them.", band[0], band[1], "HA-07", panels=band[0])
        gate = {"machine": "hip_rig", "state": {"cassette_upper": True}}
        band = self.band(X, "band", ("PV-550", "PV-551", "PV-552-L", "PV-552-R"), y=.155, side_y=.10, height=.39, side_height=.50,
                         screw_y=.26, front_x=.878, side_z=.605, requires=self._lean_couplings + ["key_4/bolt_2"], group="band", gate=gate)
        self.armour_page(X, "Moving waist band", "Fit the four moving band panels to the cradle and fasten them.", band[0], band[1], "HA-08", panels=band[0])
        for aid in ("hip_yaw", "hip_lean"):
            self.defs[aid]["milestones"]["rig_ready"] = list(self.defs[aid]["slots"])

    def band(self, owner, prefix, families, y, side_y, height, side_height, screw_y, front_x, side_z, requires, group, gate):
        """Front, rear and side panels 0.06 thick at Z ±0.77 / X ±1.07 (PV-01),
        two captive screws each, driven inward."""
        panels, screws = [], []
        half_z, half_x, t = .77, 1.07, .06
        layout = [(families[0], [0, y, -half_z], [2.2, height, t], "z", 1, [[x, screw_y, -half_z + .004 - .008] for x in (front_x, -front_x)]),
                  (families[1], [0, y, half_z], [2.2, height, t], "z", -1, [[x, screw_y, half_z - .004 + .008] for x in (-front_x, front_x)]),
                  (families[2], [-half_x, side_y, 0], [t, side_height, 1.474], "x", 1, [[-half_x - .004, screw_y, z] for z in (-side_z, side_z)]),
                  (families[3], [half_x, side_y, 0], [t, side_height, 1.474], "x", -1, [[half_x + .004, screw_y, z] for z in (side_z, -side_z)])]
        for n, (family, at, size, axis, sign, points) in enumerate(layout, 1):
            extra = dict(requires_state=gate, state_refusal="Plug in the cassette") if gate else {}
            panel = self.part(owner, f"{prefix}_{n}", family, at, [box([0, 0, 0], size)], requires, group=group, **extra)
            panels.append(panel)
            screws += self.bolted(owner, f"{prefix}_{n}", "S-24090", "W-24", [[r(v) for v in p] for p in points], [panel], axis=axis, sign=sign, group=group, captive=True)
        return panels, screws

    captive_noted = False

    def armour_page(self, owner, title, goal, panel, screws, step, panels=None, stage="hip_armour"):
        panels = panels if isinstance(panels, list) else [panel]
        self.fasten_groups[INSTANCE[owner] + ":" + ",".join(panels)] = [sid for sid in screws if "/bolt_" in sid]
        self.page(stage, owner, title, goal, panels + screws, step=step,
                  objectives=[dict(op="fit", slots=list(panels)), dict(op="operate", machine="hip_rig", command="fasten:" + INSTANCE[owner] + ":" + ",".join(panels),
                                                                       slots=list(screws))],
                  note=None if self.captive_noted else "Captive screws: fasten each in place.")
        self.captive_noted = True

    # Gantry-side armour (HL-19/20, HR-19/20): after the leg docks.
    def gantry_armour(self):
        P = "pelvis"
        for s, side, stage, prefix, steps in ((-1, "l", "left_leg_dock", "", ("HL-19", "HL-20")), (1, "r", "right_leg_dock", "right/", ("HR-19", "HR-20"))):
            self.stage = stage
            Side = "Left" if s < 0 else "Right"
            pins = [f"{prefix}cylinder_{n}/{end}_pin" for n in (1, 2, 3) for end in ("upper", "lower")]
            # Over the rear cylinder; a thin plate for collision (the horn window
            # at |X| > 1.62 stays open). Its screws block a cylinder undo.
            skirt = self.part(P, f"side_skirt_{side}", f"PV-521-{side.upper()}", [s * 1.113, .50, .85], [box([0, 0, .064], [1.01, 1.50, .08])], pins, group="skirt-" + side.upper())
            screws = self.bolted(P, f"side_skirt_{side}", "S-24090", "W-24", [[s * x, dy, .954] for x in (.68, 1.35) for dy in (-.10, 1.10)], [skirt],
                                 axis="z", sign=-1, group="skirt-" + side.upper(), captive=True)
            self.armour_page(P, f"{Side} rear side skirt", "Lift the side skirt over the rear cylinder and fasten its captive screws.", skirt, screws, steps[0], stage=stage)
            # Hung on its lift-off hinge; it swings, so it never batches.
            plate = self.part(P, f"outer_plate_{side}", f"PV-510-{side.upper()}", [s * 2.005, .475, -.033], [box([s * .13, 0, 0], [.10, 1.35, 1.0])],
                              [f"plate_hinge_{side}", "left_leg" if s < 0 else "right_leg"])
            self.page(stage, P, f"{Side} outer plate", "Hang the outer plate on its hinge.", [plate], step=steps[1])

    # Cylinders ---------------------------------------------------------
    def cylinders(self):
        doc = self.doc
        C = "hip_cylinder"
        definition = self.assembly(C, "Hip cylinder", "PV-201", "PV-201__001",
                                   [tube([0, -.4695, 0], .07, 0, .741), tube([0, -BARREL_FOOT - .015, 0], .095, 0, .03)], "two_hand", ["station"])
        # Built on the workbench (user, 2026-12-23: no cylinder bench). At
        # 1.49 m it is too long for one stand, so it hangs between a bench's two
        # (bench_span), held at mid-length and lying along the bench: rail and
        # index pin up, valve and hoses toward the worker (station_hold, in the
        # stand's frame; design/game/rig-redesign/hip-cylinders-on-workbench.md).
        definition.update(handling=dict(distance=.9), bench_span=True,
                          station_hold=dict(rotation_degrees=[90, 0, 90], position=[r(-L / 2), 0, 0]))
        root_item = None
        S = self.defs[C]["slots"]
        rod = self.part(C, "rod", "PV-203", [0, -(L + .84) / 2, 0], [tube([0, 0, 0], .035, 0, L - .84)], ["root"], group="rod")
        gland = self.part(C, "gland", "PV-202", [0, -.85, 0], [tube([0, 0, 0], .08, .036, .05)], [rod], group="barrel")
        rod_eye = self.part(C, "rod_eye", "PV-204", [0, -L, 0], [tube([0, 0, 0], .08, .031, .09, "z"), tube([0, .07, 0], .03, 0, .08)], [gland], group="rod")
        base_eye = self.part(C, "base_eye", "PV-205", [0, 0, 0], [tube([0, 0, 0], .08, .031, .09, "z"),
                             dict(shape="sphere", center=[-.11, 0, 0], radius=.02), dict(shape="sphere", center=[.11, 0, 0], radius=.02)], ["root"], group="barrel")
        # Aimed at its outer face (toward the worker on the bench): its centre
        # lies on the axis, inside the barrel and flange, seen from nowhere.
        collar = self.part(C, "collar", "PV-209", [0, -.11, 0], [tube([0, 0, 0], .095, .072, .04)], [base_eye], group="barrel",
                           target_offset=[0, 0, .096])
        valve = self.part(C, "valve", "PV-206", [0, -.30, .09], [box([0, 0, 0], [.08, .12, .06])], ["root"], group="barrel")
        rail = self.part(C, "rail", "PV-207", [.095, -L / 2, 0], [box([0, 0, 0], [.025, L - .18, .035])], [rod_eye, collar])
        # The rail is the neutral gauge (it fits collar to rod eye only at L),
        # and the pin through it is the cylinder's neutral lock (hip design M6).
        index = self.part(C, "index_pin", "PV-208", [.125, -L / 2, 0], [tube([0, 0, 0], .012, 0, .06, "x")], [rail])
        hoses = self.part(C, "hoses", "PV-402", [0, -.45, .13], [box([0, 0, 0], [.03, .30, .03])], [valve, index])
        definition["milestones"]["ready"] = list(S)
        # Six physical cartridges: the root stock and every part copy.
        base_items = [i for i in doc.items if i["source_id"] in {S[sid]["pose_source"] for sid in S if sid != "root"}]
        assert len(base_items) == 9
        for n in range(2, 7):
            for record in base_items:
                family = record["part_id"]
                uid = doc.uid(family)
                doc.item(uid, record["kind"], family, "bin", record["source_id"])
        for n in range(1, 7):
            doc.item(f"PV-201__{n:03}", "pv-201", "PV-201", "loose", "PV-201__001")
        # The barrel itself is hung on its bench by the cue (no page).
        titles = [None, ("Rod", "Slide the rod into the barrel."), ("Gland nut", "Run the gland nut onto the barrel mouth."),
                  ("Rod eye", "Thread the rod eye onto the rod, bore horizontal."), ("Base eye", "Fit the base eye to the flange, lugs level."),
                  ("End collar", "Lock the base eye's clocking with its collar."), ("Valve block", "Fit the valve block to the barrel port."),
                  ("Index rail", "Fit the index rail from collar to rod eye."), ("Index pin", "Drop the index pin into the rail."),
                  ("Hoses", "Fit the hose pair, cap the ends, clip them to the collar.")]
        order = [None, rod, gland, rod_eye, base_eye, collar, valve, rail, index, hoses]
        for k, sid in enumerate(order):
            if sid is None:
                continue
            title, goal = titles[k]
            self.page("hip_cylinders", C, title, goal, [sid])
        self.cylinder_builds = []
        for n in range(1, 7):
            uid = "PV-201__001" if n == 1 else f"PV-201__{n:03}"
            self.cylinder_builds.append(dict(id=f"cyl_{n}", definition=C, label="Hip cylinder", base=uid,
                                             home=BARREL_HOMES[n - 1], home_rotation_degrees=[180, 0, 0]))

    # Delivery -----------------------------------------------------------
    def crane_page(self, stage, owner, title, goal, sid, task, step, after=()):
        objectives = [
            dict(op="operate", machine="service_crane", command="ride_call", task=task),
            dict(op="operate", machine="service_crane", command="ride_pickup", task=task),
            dict(op="operate", machine="service_crane", command="ride_engage", task=task),
            dict(op="operate", machine="service_crane", command="ride_carry", task=task),
            dict(op="seat", slot=sid, task=task, via=dict(machine="service_crane", command="ride_seat"),
                 requires_state=dict(machine="service_crane", task=task, phase="arrived")),
            dict(op="operate", machine="service_crane", command="ride_release", task=task),
        ]
        done = dict(machine="service_crane", task=task, phase="released")
        for objective in objectives:
            objective["completed_by"] = deepcopy(done)
        objectives += list(after)
        record = self.page(stage, owner, title, goal, [sid], objectives=objectives, step=step)
        record["machine_scope"] = dict(service_crane=dict(task=task))
        # A child assembly's page names its own instance as "@self". Rows after
        # the trip (the tilt lock) complete the page too, so the manual tracks
        # them once the crane lets go instead of moving on without them.
        record["completed_by"] = {"all": [dict(owner="pelvis" if owner == "pelvis" else "@self", slot=sid), deepcopy(done)]
                                  + [dict(machine=o["machine"], state=AFTER_DONE[o["command"]]) for o in after]}
        if not self.crane_noted:
            record["note"] = dict(at=1, text="Press E on the red Operate cap. "
                                             "W/A/S/D move where you look; Space and C raise and lower.")
            self.crane_noted = True
        return record

    crane_noted = False  # the first ride (the left socket) teaches the platform

    def delivery(self):
        old = deepcopy(self.pelvis_def["manual"][0])
        old["title"] = "Deliver the hip assembly"
        old["goal"] = "Crane the hip onto the gantry and close its hooks."
        old["objectives"] = [o for o in old["objectives"] if o.get("command") != "insert_pins"]
        old["completed_by"]["all"] = [p for p in old["completed_by"]["all"] if p.get("state") != {"pins": 2}]
        old.pop("note", None)  # taught on the first ride, the left socket
        self.delivery_page = old


# ---------------------------------------------------------------- storage
# Fixed bin slots (organisation strategy rule 4): the kit's modules along the
# hip aisles in order, from aisle 3's mouth (author_workshop_blockout.py places
# them), with each family's drawer or shelf. Append-only: a family no longer in
# the kit leaves its slot empty; a new one takes a free slot in the last module
# of its carry class (pocket drawers, hand shelves, two-hand decks), or a new
# module at the end of the line, so no other bin moves. The cylinders' kit
# stands together at aisle 3's mouth, nearest the workbenches they are built on.
HIP_KIT_SLOTS = [
    ('d', ['PV-H36120', 'PV-H36160', 'PV-H24080']),
    ('t', ['PV-207']),
    ('t', ['PV-205']),
    ('s', ['PV-115', 'PV-104', 'PV-401']),
    ('s', ['PV-301', 'PV-302', 'PV-303']),
    ('s', ['PV-311', 'PV-314', 'PV-313']),
    ('s', ['PV-312', 'PV-321', 'PV-404']),
    ('s', ['PV-502', 'PV-511', None]),
    ('L', ['PV-101', 'PV-102-L']),
    ('L', ['PV-102-R', 'PV-111']),
    ('L', ['PV-400', 'PV-103']),
    ('L', ['PV-403', 'PV-330']),
    ('L', ['PV-530-L', 'PV-530-R']),
    ('L', ['PV-203', 'PV-201']),
    # The hip's small parts, heavy ones low (two drawers a row, from the floor up).
    ('c', [None, None, 'PV-202', 'PV-204', 'PV-209', 'PV-206', 'PV-402', 'PV-208', 'PV-P40120', 'PV-H12060', 'PV-H24140', None]),
    # The waist's 2.2 m plates, in bays wide enough for them.
    ('X', ['PV-540', 'PV-541']),
    ('X', ['PV-550', 'PV-551']),
    ('L', ['PV-542-L', 'PV-542-R']),
    ('T', ['PV-505']),
    ('L', ['PV-521-L', 'PV-510-L']),
    ('L', ['PV-521-R', 'PV-510-R']),
    ('P', ['PV-520']),
]
CARRY_MODULE = {"pocket": ("d", 3), "hand": ("s", 3), "two_hand": ("L", 2)}
# Hip hardware the leg's author stocks; its drawers are with the rest.
LEG_STOCK = ("PV-H12060", "PV-H24140")
# The moving bands lie over the ring halves, in the hall's own bays (author_workshop_blockout.py HALL_STOCK).
HALL_PLACED = ("PV-552-L", "PV-552-R")
# Whole builds that stand on a deck kept for them instead of a bin: the barrels.
RESTS = ("PV-201",)
# How the parts in the tall bays stand: millimetres across, up and in, as their
# models are drawn, and how many (core_storage.standing).
KIT_STANDS = {f: core_storage.standing(size, count, core_storage.KINDS[kind][1][0][2:])
              for f, size, count, kind in (("PV-207", [74, 1157, 77], 6, "t"), ("PV-205", [220, 193, 122], 6, "t"), ("PV-505", [640, 900, 71], 1, "T"))}


def kit_modules(parts, families):
    """The slot table filled with the kit's families: [[type, families]]."""
    placed = {f for _, fams in HIP_KIT_SLOTS for f in fams if f}
    kept = {*families, *LEG_STOCK, *RESTS}
    modules = [[t, [f if f in kept else None for f in fams]] for t, fams in HIP_KIT_SLOTS]
    for f in families:
        if f in placed or f in HALL_PLACED:
            continue
        t, n = CARRY_MODULE[parts[key_of(f)]["carry_class"]]
        last = next((m for m in reversed(modules) if m[0] == t), None)
        if last is not None and None in last[1]:
            last[1][last[1].index(None)] = f
        else:
            modules.append([t, [f] + [None] * (n - 1)])
    return modules


# ---------------------------------------------------------------- equipment
def pose(position, rotation=(0, 0, 0)):
    return dict(position=[r(v) for v in position], rotation_degrees=list(rotation))


# World places of the hip rig equipment (hangar metres). Coarse clearances:
# the design put the gallery's inner edge 0.29 m off the rig envelope; the
# workshop keeps fixed structure 0.5 m clear of the look-demo envelopes
# (equipment_clearance_test), so the decks stand a little further out.
STANDS = {"socket_stand_l": [r(BX - 2.2), 1.1, r(BZ - 4.4)], "socket_stand_r": [r(BX + 2.2), 1.1, r(BZ - 4.4)]}
# The heavy-part rack stands in the open floor north of the socket stands,
# clear of the leg rail lanes and the parts hall (coarse; move freely).
RACK = {"heavy_rack_bearing": ([r(BX - 1.85), .55, r(BZ - 8.6)], .40), "heavy_rack_yoke": ([r(BX), .30, r(BZ - 8.6)], .30),
        "heavy_rack_cradle": ([r(BX + 2.45), .45, r(BZ - 8.6)], .37)}
# One steel bed carries all three stands: its solid, from the first stand's outer
# edge to the last one's (hip_rig_look.gd `_rack_bed` draws it).
RACK_BED = dict(x=[r(min(at[0] for at, _ in RACK.values()) - .5), r(max(at[0] for at, _ in RACK.values()) + .5)],
                z=[r(BZ - 9.1), r(BZ - 8.1)], top=.1)
# No rear deck: the backpack later rests on this rig and reaches back past
# z 14.5. Each gallery's stair climbs from the floor outboard of its deck: west
# of the left deck and, mirrored, east of the right one.
REAR_Z = r(BZ + .6)
# The six bare barrels stand in a row on the upper deck of their bay in aisle 3,
# flange down, over their rods; author_workshop_blockout.py checks the bay is there.
BARREL_BAY = dict(x=.35, z=-2.65, deck=1.15)
BARREL_PITCH = .25
BARREL_HOMES = [[BARREL_BAY["x"], r(BARREL_BAY["deck"] - BARREL_FOOT), r(BARREL_BAY["z"] - BARREL_PITCH * (k - 2.5))] for k in range(6)]


def gallery_platform(side, deck_y=1.2, width=.9, length=2.6, run=2.05, risers=7):
    """One side gallery in the platform kit's data (platform-kit.md): a deck on
    posts (D1) 0.9 x 2.6 m at 1.2 m, rails (R1) on the outer edge and both
    ends, a work edge (R2) facing the hip, and a straight stair (S1) from the
    floor to its outer edge: 7 risers of 0.171 over a hidden 30 degree ramp
    (kit limit 41). West of the left deck and, mirrored, east of the right.
    The module zone ends at the stair foot, so the stair rails turn down there
    (rail_overrun 0) instead of running 0.3 m past it. The rails collide. The
    core, backpack and head trips' ride ends land where they stand, but those
    trips come after the hip is on the gantry, when the galleries are put away
    (hip_rig.gd galleries_needed; crane_ride_clearance_test KNOWN)."""
    x0, x1 = r(BX + side * 2.8 - width / 2), r(BX + side * 2.8 + width / 2)
    z0 = r(BZ + .3 - length / 2)
    outer, inner = ("x-", "x+") if side < 0 else ("x+", "x-")
    return dict(id="hip_gallery_" + ("w" if side < 0 else "e"), top=deck_y, deck=[x0, x1, z0, r(z0 + length)],
                support="posts", edges={outer: "rail", inner: "work", "z-": "rail", "z+": "rail"},
                stairs=[dict(edge=outer, at=REAR_Z, width=.9, run=run, risers=risers, rail_overrun=0)])


def equipment_spec(hip):
    return dict(
        platforms=[gallery_platform(-1), gallery_platform(1)],
        # The keel drawer's T-bar (hip.md §3): on its pull arm 0.65 m forward of
        # the carriage, at the hip's front plane; the slide pulls it 1.3 m out.
        slide=dict(keel=KEEL, travel=1.3, carriage_center=[BX, .90, r(BZ - .1)], carriage_size=[.6, .1, .6], handle=[BX, .9, r(BZ - 1.05)]),
        stands={sid: dict(center=c, half_span=1.05, wheel=[1.2, 0, 0]) for sid, c in STANDS.items()},
        rack={sid: dict(position=at, rotation_degrees=[0, 0, 0], stand_height=h, stand_size=[1.0, 1.0]) for sid, (at, h) in RACK.items()},
        rack_bed=RACK_BED,
        couplings=dict(
            # Each coupling is a plug on the robot's hose tail (hip.md §2), its
            # ring at `offset` from its slot when home, pushed 80 mm down home.
            services=dict(owner="pelvis", slot="service_r", offset=[0, .15, 0], label="Service plug",
                          requires=[["pelvis", "service_l"], ["pelvis", "service_r"], ["pelvis", "keel"]]),
            cassette_lower=dict(owner="pelvis", slot="cassette", offset=[0, -.2, 0], label="Cassette plug",
                                requires=[["pelvis", "cassette"]]),
            cassette_upper=dict(owner="lean", slot="coupling_2", offset=[0, .12, 0], label="Cassette plug",
                                requires=[["lean", "coupling_1"], ["lean", "coupling_2"], ["pelvis", "cassette"]])),
        fasten_groups=hip.fasten_groups,
    )


# ---------------------------------------------------------------- document
def document():
    content = json.loads((ASSETS / "robot-content.json").read_text())
    definitions = json.loads((ASSETS / "robot-definitions.json").read_text())
    hip = Hip(content, definitions)
    hip.build()
    doc = hip.doc
    pelvis = hip.pelvis_def
    # Collision per primitive for every carried or equipment kind without an
    # authored profile (pocket hardware has none).
    for item in doc.items:
        part = doc.parts.get(item["kind"])
        source = doc.sources.get(item["source_id"])
        if part is None or source is None or part["carry_class"] == "pocket" or "collision_shapes" in part:
            continue
        if any(prim["shape"] == "hemisphere_shell" for prim in source["primitives"]):
            continue
        part["collision_shapes"] = primitive_collision(source["primitives"])
    # Cylinder slots become hip_cylinder mounts (any cartridge in any slot).
    slot_patch = {}
    for side, prefix in (("l", ""), ("r", "right/")):
        for n, (upper, lower) in enumerate(cylinder_points(side), 1):
            sid = f"{prefix}cylinder_{n}"
            assert sid in pelvis["slots"], sid
            d = [lower[i] - upper[i] for i in range(3)]
            rotation = basis_euler([-v for v in d], [0, 0, 1])
            slot_patch[sid] = dict(set=dict(assembly="hip_cylinder", milestone="ready", snap_position=[r(v) for v in upper],
                                            snap_rotation_degrees=rotation, label="Hip cylinder"),
                                   remove=["accepts", "pose_source"])
            # The cartridge mounts after the socket it hangs from.
            requires = list(pelvis["slots"][sid]["requires"])
            slot_patch[sid]["set"]["requires"] = requires
    # Milestones: the rig work, and the delivery gate.
    rig = [sid for sid in hip.pelvis_slots if hip.slot_stage.get(("pelvis", sid)) not in GANTRY_STEPS.values()]
    milestones = deepcopy(pelvis["milestones"])
    milestones.update(frame_ready=["frame"] + [sid for sid in rig if hip.slot_stage.get(("pelvis", sid)) == "hip_frame"],
                      waist_ready=[sid for sid in rig if hip.slot_stage.get(("pelvis", sid)) == "hip_waist"],
                      armour_ready=[sid for sid in rig if hip.slot_stage.get(("pelvis", sid)) == "hip_armour"],
                      rig_built=rig,
                      # Crane trips' secured milestones (the seat holds; bolts secure).
                      socket_l_secured=["socket_l"] + [s for s in rig if s.startswith("housing_l/")],
                      socket_r_secured=["socket_r"] + [s for s in rig if s.startswith("housing_r/")],
                      bearing_secured=["bearing"] + [s for s in rig if s.startswith("base_ring/")],
                      yaw_seated=["yaw"])
    for name in ("left_leg_secured", "right_leg_secured", "structural_ready", "chest_connected"):
        assert name in milestones
    # Every pelvis slot sits in exactly one of the leg, chest or rig groups.
    retired_context = [uid for uid in pelvis["context_sources"]
                       if uid.startswith(("PV-100", "PV-110", "PV-C-", "R-PV-C-", "PV-300", "PV-310", "PV-320", "PV-330"))]
    patch = dict(set=dict(root_slot="frame", milestones=milestones, render_groups=True,
                          context_sources=[uid for uid in pelvis["context_sources"] if uid not in retired_context]),
                 slots=slot_patch, add_slots=hip.pelvis_slots,
                 manual_replace={"0": hip.delivery_page}, manual_append=hip.pelvis_pages)
    if not patch["set"]["context_sources"]:
        patch["set"]["context_sources"] = []
    families = []
    for record in doc.items:
        kind = doc.parts.get(record["kind"])
        if kind is None or record["location"] != "bin":
            continue
        if record["part_id"] not in families:
            families.append(record["part_id"])
    # Page order per stage, for the manual chapters and the checks.
    chapters = {}
    # Each cartridge's pages run in a row on its own bench (on the jig they
    # alternated between its three stations).
    pages = [index for stage, _owner, index in hip.order if stage == "hip_cylinders"]
    for batch, builds in (("hip_cylinders_a", (1, 2, 3)), ("hip_cylinders_b", (4, 5, 6))):
        chapters[batch] = [[f"cyl_{n}", index] for n in builds for index in pages]
    for stage, owner, index in hip.order:
        if stage == "hip_cylinders":
            continue
        offset = len(pelvis["manual"]) if owner == "pelvis" else 0
        chapters.setdefault(stage, []).append([INSTANCE[owner], index + offset])
    chapters["pelvis_delivery"] = [["pelvis", 0]]
    return dict(
        version=1,
        about="Generated by game/workshop/tools/author_hip_build.py from design/torso/hip-build-steps.csv; do not edit.",
        parts=doc.parts, assemblies=hip.defs,
        assembly_patches=dict(pelvis=patch),
        items=doc.items, sources=doc.sources, mirror_sources=doc.mirrors,
        retire_items=["PV-200__001", "PV-200__002", "PV-200__003", "R-PV-200__001", "R-PV-200__002", "R-PV-200__003"],
        retire_kinds=["pv-cylinder"],
        pelvis_parent=dict(base="PV-100__001", frame_offset=[0, 0, 0], label="Hip assembly"),
        parents=[
            dict(id="socket_l", definition="hip_socket_l", label="Left hip socket", base="PV-110-L__001", location="support:socket_stand_l", home=STANDS["socket_stand_l"], rotation_degrees=[180, 0, 0]),
            dict(id="socket_r", definition="hip_socket_r", label="Right hip socket", base="PV-110-R__001", location="support:socket_stand_r", home=STANDS["socket_stand_r"], rotation_degrees=[180, 0, 0]),
            dict(id="keel", definition="hip_keel", label="Hip keel", base="PV-105__001", location="support:keel_slide", home=[BX + KEEL[0], r(HIP_Y + KEEL[1]), BZ + KEEL[2]]),
            dict(id="yaw", definition="hip_yaw", label="Lean yoke", base="PV-310__001", location="support:heavy_rack_yoke", home=RACK["heavy_rack_yoke"][0]),
            dict(id="lean", definition="hip_lean", label="Lean cradle", base="PV-320__001", location="support:heavy_rack_cradle", home=RACK["heavy_rack_cradle"][0]),
        ],
        builds=hip.cylinder_builds,
        supports=dict(doc.supports, **{
            "socket_stand_l": dict(assemblies=["hip_socket_l"], assembly_ids=["socket_l"]),
            "socket_stand_r": dict(assemblies=["hip_socket_r"], assembly_ids=["socket_r"]),
            "keel_slide": dict(assemblies=["hip_keel"], assembly_ids=["keel"]),
            "heavy_rack_yoke": dict(assemblies=["hip_yaw"], assembly_ids=["yaw"]),
            "heavy_rack_cradle": dict(assemblies=["hip_lean"], assembly_ids=["lean"]),
            "heavy_rack_bearing": dict(parts=["pv-300"], item_ids=["PV-300__001"]),
        }),
        crane_rigging=dict(assemblies=["hip_socket_l", "hip_socket_r", "hip_yaw", "hip_lean"],
                           assembly_ids=["socket_l", "socket_r", "yaw", "lean"], parts=["pv-300"], item_ids=["PV-300__001"]),
        # The kit's modules, in their fixed slot order, for the parts hall's hip
        # aisles (author_workshop_blockout.parts_hall places them), and the
        # families whose whole builds stand on their deck.
        hall_modules=kit_modules(doc.parts, families),
        rests=list(RESTS),
        # Long parts lie across their shelf and plates stand on edge, so each
        # sits within the 0.54 m shelf depth.
        kit_rotations={**{f: [0, 90, 0] for f in ("PV-101", "PV-102-L", "PV-102-R", "PV-104", "PV-542-L", "PV-542-R", "PV-552-L", "PV-552-R",
                                                  "PV-511", "PV-510-L", "PV-510-R")},
                       **{f: [90, 0, 0] for f in ("PV-103", "PV-111", "PV-530-L", "PV-530-R")}, "PV-203": [0, 0, 90],
                       **{f: stands["rotation"] for f, stands in KIT_STANDS.items()}},
        kit_rails={f: stands["rail"] for f, stands in KIT_STANDS.items() if stands["rail"]},
        equipment=equipment_spec(hip),
        # The crane-delivered loose part's source, as the leg's crane parts record it.
        crane_parts={"PV-300__001": dict(owner="pelvis", slot="bearing", support="heavy_rack_bearing",
                                         stock_position=RACK["heavy_rack_bearing"][0], delivery_support="crane_rigging")},
        chapters=chapters,
    )


def audit(data):
    """Every in-scope object installed exactly once; every page has a target."""
    from collections import Counter
    patch = data["assembly_patches"]["pelvis"]
    owners = dict(data["assemblies"])
    owners["pelvis"] = dict(slots=patch["add_slots"], manual=patch["manual_append"])
    item_ids = Counter(i["instance_id"] for i in data["items"])
    assert all(v == 1 for v in item_ids.values()), [k for k, v in item_ids.items() if v > 1]
    for owner, definition in owners.items():
        coverage = Counter(sid for page in definition["manual"] for sid in page["slots"])
        expected = Counter({sid: 1 for sid in definition["slots"] if sid != definition.get("root_slot", "frame" if owner == "pelvis" else "root")})
        assert coverage == expected, (owner, set(coverage) ^ set(expected))
        for page in definition["manual"]:
            assert page["slots"], (owner, page["title"])  # every page has a ghost target
    # Conservation against the CSV: every in-scope object is one stock item.
    want = Counter()
    for row in rows():
        for name, qty, captive, prepared in parse(row["parts"]) + parse(row["hardware"]):
            if not prepared:
                want[name] += qty
    have = Counter(i["part_id"] for i in data["items"])
    assert have == want, {k: (have[k], want[k]) for k in set(have) | set(want) if have[k] != want[k]}
    horn_audit(data)
    return sum(want.values())


# Gantry grip zones in robot coordinates (leg-holder-and-gantry-grip.md, Part 2;
# hip-build-design.md spatial checks 2 and 11), mirrored for the left side.
HORN_ZONES = {
    "housing crown under the cap": dict(x=(1.35, 1.81), y=(-.50, -.45), z=(9.41, 9.83)),
    "horn and hook zone": dict(x=(1.62, 2.10), y=(-.90, -.47), z=(9.25, 10.05)),
}


def _rotation(degrees):
    """Godot Basis.from_euler (YXZ) as rows."""
    x, y, z = (math.radians(v) for v in degrees)
    rx = [[1, 0, 0], [0, math.cos(x), -math.sin(x)], [0, math.sin(x), math.cos(x)]]
    ry = [[math.cos(y), 0, math.sin(y)], [0, 1, 0], [-math.sin(y), 0, math.cos(y)]]
    rz = [[math.cos(z), -math.sin(z), 0], [math.sin(z), math.cos(z), 0], [0, 0, 1]]
    mul = lambda a, b: [[sum(a[i][k] * b[k][j] for k in range(3)) for j in range(3)] for i in range(3)]
    return mul(mul(ry, rx), rz)


def _pelvis_shapes(data):
    """(owner/slot, family, kind, centre, half extents) in pelvis-local metres for
    every pelvis part, its mounted children and the gantry-side dock parts:
    spheres stay spheres; other primitives become their rotated bounding boxes."""
    content = json.loads((ASSETS / "robot-content.json").read_text())
    definitions = json.loads((ASSETS / "robot-definitions.json").read_text())
    sources = dict(content["sources"], **data["sources"])
    mirrors = dict(content.get("mirror_sources", {}), **data["mirror_sources"])
    slots = dict(definitions["assemblies"]["pelvis"]["slots"], **data["assembly_patches"]["pelvis"]["add_slots"])
    for sid, patch in data["assembly_patches"]["pelvis"]["slots"].items():
        slots[sid] = {k: v for k, v in dict(slots[sid], **patch["set"]).items() if k not in patch["remove"]}
    out = []

    def walk(owner_slots, offset, owner):
        for sid, slot in owner_slots.items():
            if "pose_source" in slot:
                uid = slot["pose_source"]
                sign = -1 if uid not in sources and mirrors.get(uid) in sources else 1
                source = sources.get(mirrors.get(uid, uid) if sign < 0 else uid)
                if source is None:
                    continue
                rot = _rotation(source.get("rotation_degrees", [0, 0, 0]))
                for p in source["primitives"]:
                    c = p.get("center", [0, 0, 0])
                    if p["shape"] in ("box",):
                        e = [v / 2 for v in p["size"]]
                    elif p["shape"] in ("sphere", "hemisphere_shell"):
                        e = None
                    elif p["shape"] == "ring_plate":
                        e = [p["outer"], max(p.get("thickness", .02), p.get("length", 0)) / 2, p["outer"]]
                    elif p["shape"] == "tube":
                        axis = {"x": [1, 0, 0], "y": [0, 1, 0], "z": [0, 0, 1]}.get(p["axis"], p["axis"]) if isinstance(p["axis"], str) else p["axis"]
                        m = math.sqrt(sum(v * v for v in axis))
                        axis = [v / m for v in axis]
                        e = [abs(axis[i]) * p["length"] / 2 + p["outer"] * math.sqrt(max(0, 1 - axis[i] ** 2)) for i in range(3)]
                    else:
                        raise AssertionError(f"horn audit: unknown primitive {p['shape']}")
                    centre = [sum(rot[i][k] * c[k] for k in range(3)) + source["position"][i] for i in range(3)]
                    centre = [sign * centre[0] + offset[0], centre[1] + offset[1], centre[2] + offset[2]]
                    if e is None:
                        out.append((owner + sid, source["family"], "sphere", centre, [p.get("outer", p.get("radius"))] * 3))
                    else:
                        half = [sum(abs(rot[i][k]) * e[k] for k in range(3)) for i in range(3)]
                        out.append((owner + sid, source["family"], "box", centre, half))
            elif slot.get("assembly") in data["assemblies"] and "snap_position" in slot:
                child = data["assemblies"][slot["assembly"]]
                walk(child["slots"], [offset[i] + slot["snap_position"][i] for i in range(3)], owner + sid + "/")

    walk(slots, [0, 0, 0], "pelvis/")
    return out


def _zone_gap(shape, zone, s):
    """Separation between a pelvis-local shape and a robot-coordinate zone on
    side s (negative: they overlap)."""
    lo = [min(s * zone["x"][0], s * zone["x"][1]), zone["z"][0] - 9.2, -zone["y"][1]]
    hi = [max(s * zone["x"][0], s * zone["x"][1]), zone["z"][1] - 9.2, -zone["y"][0]]
    _, _, kind, c, h = shape
    if kind == "sphere":
        nearest = [min(max(c[i], lo[i]), hi[i]) for i in range(3)]
        return math.sqrt(sum((c[i] - nearest[i]) ** 2 for i in range(3))) - h[0]
    return max(max(lo[i] - (c[i] + h[i]), (c[i] - h[i]) - hi[i]) for i in range(3))


def horn_audit(data):
    """PV-100 is 3.60 m with its horns, and only horn material lies in the
    housing crown under the cap and in the horn-and-hook zone; the horn keeps
    its 0.02 m to the socket cap and 0.10 m to the R 0.53 bowl sphere."""
    frame = data["sources"]["PV-100__001"]
    xs = [s["center"][0] + k * s["size"][0] / 2 for s in frame["primitives"] for k in (-1, 1)]
    assert abs(min(xs) + 1.80) < 1e-6 and abs(max(xs) - 1.80) < 1e-6, ("PV-100 length", min(xs), max(xs))
    shapes = _pelvis_shapes(data)
    assert len(shapes) > 300, len(shapes)
    for name, zone in HORN_ZONES.items():
        for s in (-1, 1):
            intruders = [(sid, round(_zone_gap(shape, zone, s), 3)) for shape in shapes
                         for sid in [shape[0]] if shape[1] != "PV-100" and _zone_gap(shape, zone, s) < -1e-6]
            assert not intruders, (name, "side", s, intruders)
    for s in (-1, 1):
        caps = [shape for shape in shapes if shape[1].startswith("PV-530") and shape[3][0] * s > 0]
        bowls = [shape for shape in shapes if shape[1].startswith("PV-110") and shape[2] == "sphere" and shape[3][0] * s > 0]
        assert caps and bowls, ("cap and bowl on side", s)
        cap = min(_zone_gap(shape, HORN, s) for shape in caps)
        bowl = min(_zone_gap(shape, HORN, s) for shape in bowls)
        assert cap >= .02 - 1e-6, ("horn to socket cap", s, cap)
        assert bowl >= .10, ("horn to the R 0.53 bowl sphere", s, bowl)


CHAPTERS = ASSETS / "manual-chapters.json"
TITLES = {"hip_frame": "Hip frame", "hip_waist": "Hip waist", "hip_armour": "Hip armour",
          "hip_cylinders_a": "Hip cylinders, left", "hip_cylinders_b": "Hip cylinders, right"}


HIP_FRAME_AFTER = ["left_foot_sole"]


def chapter_document(data):
    """manual-chapters.json text with the hip chapters inserted in build order.
    The file is hand-formatted, one chapter per two lines; edit it as text."""
    lines = CHAPTERS.read_text().split("\n")
    out, skip = [], False
    for line in lines:
        if any(line.startswith(f'    {{"id": "{cid}"') for cid in TITLES):
            skip = True
            continue
        if skip:
            skip = False
            continue
        out.append(line)
    def chapter(cid, after):
        head = f'    {{"id": "{cid}", "title": "{TITLES[cid]}", "after": {json.dumps(after)},'
        return [head, f'     "steps": {json.dumps(data["chapters"][cid])}}},']
    def insert_before(cid, block):
        index = next(i for i, line in enumerate(out) if line.startswith(f'    {{"id": "{cid}"'))
        out[index:index] = block
    def set_after(cid, after):
        index = next(i for i, line in enumerate(out) if line.startswith(f'    {{"id": "{cid}"'))
        head, _, rest = out[index].partition('"after": ')
        out[index] = head + '"after": ' + json.dumps(after) + rest[rest.index("]") + 1:]
    def after_of(cid):
        line = next(line for line in out if line.startswith(f'    {{"id": "{cid}"'))
        return json.loads(line.partition('"after": ')[2].split("]")[0] + "]")
    # The hip frame follows whatever the delivery followed (the left foot).
    delivery_after = after_of("pelvis_delivery")
    if delivery_after == ["hip_armour"]:
        delivery_after = HIP_FRAME_AFTER
    insert_before("pelvis_delivery", chapter("hip_frame", delivery_after) +
                  chapter("hip_waist", ["hip_frame"]) + chapter("hip_armour", ["hip_waist"]))
    set_after("pelvis_delivery", ["hip_armour"])
    # Batch A can be built any time once the hip is open; page order is not a
    # dependency. Batch B is built on the workbenches once the left dock has
    # mounted batch A off them. Each dock needs its leg and its batch.
    insert_before("left_leg_dock", chapter("hip_cylinders_a", delivery_after))
    set_after("left_leg_dock", ["left_calf", "hip_cylinders_a"])
    insert_before("right_leg_dock", chapter("hip_cylinders_b", ["left_leg_dock"]))
    set_after("right_leg_dock", ["right_leg_build", "hip_cylinders_b"])
    # Gantry-side armour pages join each dock after its last robot pelvis page.
    base = len(json.loads((ASSETS / "robot-definitions.json").read_text())["assemblies"]["pelvis"]["manual"])
    for cid in ("left_leg_dock", "right_leg_dock"):
        index = next(i for i, line in enumerate(out) if line.startswith(f'    {{"id": "{cid}"'))
        head, _, rest = out[index + 1].partition('"steps": ')
        steps = [step for step in json.loads(rest.rstrip(",")[:-1]) if not (step[0] == "pelvis" and step[1] >= base)]
        last = max(i for i, step in enumerate(steps) if step[0] == "pelvis")
        steps[last + 1:last + 1] = data["chapters"].get(cid, [])
        out[index + 1] = head + '"steps": ' + json.dumps(steps) + "}" + ("," if rest.rstrip().endswith(",") else "")
    return "\n".join(out)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    data = document()
    objects = audit(data)
    # Catalogue thumbnails from the same primitives (bins, pockets, manual).
    import author_leg_prototype as leg
    leg.catalogue_images(args.check, data["parts"], data["items"], data["sources"], data["mirror_sources"])
    encoded = json.dumps(data, indent=1, ensure_ascii=False) + "\n"
    chapters = chapter_document(data)
    if args.check:
        assert PATH.read_text() == encoded, "Regenerate hip-workshop.json with author_hip_build.py"
        assert CHAPTERS.read_text() == chapters, "Regenerate manual-chapters.json with author_hip_build.py"
    else:
        PATH.write_text(encoded)
        CHAPTERS.write_text(chapters)
    print(f"HIP_BUILD PASS: {len(data['items'])} items, {objects} CSV objects in scope; byte equality={args.check}")
    # The hip rig's equipment and kit stand in their zones (workshop_zones.py).
    import workshop_zones
    workshop_zones.audit(json.loads((ASSETS / "workshop-layout.json").read_text()), data)


if __name__ == "__main__":
    main()
