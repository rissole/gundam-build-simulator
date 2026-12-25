#!/usr/bin/env python3
"""Trips and metres walked to fetch parts: by hand today, and with a parts trolley.

    python3 design/game/parts-trolley/measure_trips.py [--kinds OUT.csv] [--detail] [--page OWNER:INDEX]

Reads the manual chapters, the definition and content JSON, the hall layout, the
part models and the power core CSVs. Changes nothing. Standard library only.

today     one hand part at a time, ten pockets of one small kind each.
after     the trolley goes along. It is loaded for the pages ahead, across
          sub-assemblies and work places, and tours again only when a page needs
          something it (or a pocket) does not hold.
per sub-  comparison: the same trolley, one tour before each sub-assembly (a
assembly  chapter's run of pages at one place), split where it is full.

What a "piece" is here: a part taken from a bin and fitted by a manual page.
Not counted (the same walk in every policy, or no walk at all): finished
sub-assemblies carried to their parent, machine-carried ("equipment") parts,
captive screws, build bases and parts that wait on a rig or rack.
"""
import argparse, collections, csv, heapq, json, math, struct, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
ASSETS = ROOT / "game/workshop/assets"
CORE = ROOT / "design/torso/core"

# Walking (player_controller.gd: 2.8 m/s; 4.5 with Shift; 1.5 crouched).
WALK_SPEED = 2.8
PLAYER_GROW, TROLLEY_GROW, CELL = 0.35, 0.50, 0.25
AWAY = 4.0                      # a trip leaves the work by more than this
HAND_SECONDS, LOAD_SECONDS = 4.0, 2.5   # per hand part; trolley on and off each
POCKETS, STACK = 10, 20
# Trolley.
DECKS = [(1.20, 0.60, 0.52), (1.20, 0.60, 0.95)]   # length, width, clear height
GAP = 0.04
TIPPY = 4.0                     # a part may stand up to this x its narrower foot side
FLAT = 0.25                     # flat: thickness up to this x its next side; identical ones stack
RACK_PLACES, RACK_OVER, RACK_MAX = 4, 1.2, 3.0   # longer than 1.2 m goes on the side rack
DRAWERS = int(next((a.split('=')[1] for a in sys.argv if a.startswith('--drawers=')), 0))  # small drawers, STACK to a drawer; the pockets come on top
FIT = 0.005                     # size tolerance on every fit
# Stands the player works from (x, z). Others come from the content's build homes.
STANDS = {"foot": (15.4, 1.0), "left_leg": (12.1, 11.0), "pelvis": (3.25, 13.0),
          "keel": (3.25, 11.95)}
# The core's parts are not in the hall: one stand-in aisle bay this far walked.
CORE_BAY = 28.0
# Core rows of category "part" no longer than this go in a pocket.
CORE_POCKET_MAX = 0.20
# How far ahead a trip looks for small kinds to pocket: "all" or "chapter".
LOOKAHEAD = "all"

SECTIONS = ["Left foot", "Pitch actuator", "Left leg", "Hip frame/waist",
            "Hip cylinders", "Power core"]
CHAPTERS = {"left_foot_frame": "Left foot", "left_foot_core": "Left foot",
            "left_foot_drives": "Left foot", "left_foot_sole": "Left foot",
            "hip_frame": "Hip frame/waist", "hip_waist": "Hip frame/waist",
            "left_leg_build": "Left leg", "hip_cylinders_a": "Hip cylinders",
            "hip_cylinders_b": "Hip cylinders"}
CORE_FILES = ["rows-shell.csv", "rows-coil.csv", "rows-heart.csv", "rows-door.csv"]
HAND = ("hand", "two_hand")


def load(name):
    return json.loads((ASSETS / name).read_text())


# --------------------------------------------------------------- content merge
def merged_content():
    """The same overlay order as scripts/workshop_content.gd."""
    pitch, pitch_shop = load("pitch-actuator-definitions.json"), load("pitch-workshop.json")
    leg, robot = load("leg-prototype-content.json"), load("robot-content.json")
    room, foot = load("orientation-content.json"), load("foot-build-content.json")
    hip, wiring, armour = load("hip-workshop.json"), load("leg-wiring.json"), load("leg-armour.json")
    data = load("assembly-definitions.json")

    def apply(overlay):
        for part in ("parts", "assemblies"):
            data[part].update(overlay.get(part, {}))
        for key, patch in overlay.get("assembly_patches", {}).items():
            target = data["assemblies"][key]
            fields(target, patch)
            for sid, change in patch.get("slots", {}).items():
                fields(target["slots"][sid], change)
            target["slots"].update(patch.get("add_slots", {}))
            for index, page in patch.get("manual_replace", {}).items():
                target["manual"][int(index)] = page
            target["manual"] = target.get("manual", []) + patch.get("manual_append", [])
        for key, titles in overlay.get("manual_removals", {}).items():
            target = data["assemblies"][key]
            target["manual"] = [p for p in target["manual"] if p.get("title") not in titles]

    def fields(target, patch):
        for key in patch.get("remove", []):
            target.pop(key, None)
        target.update(patch.get("set", {}))

    apply(pitch)
    for name in ("leg-prototype-definitions.json", "robot-definitions.json",
                 "foot-build-definitions.json"):
        apply(load(name))
    apply(room)
    for kind in hip["retire_kinds"]:
        data["parts"].pop(kind, None)
    for overlay in (hip, wiring, armour):
        apply(overlay)

    items = [i for i in robot["parts"] + room["items"] if i["instance_id"] not in hip["retire_items"]]
    items = pitch_shop["parts"] + items + hip["items"] + wiring["items"] + armour["items"] + foot["parts"]
    builds = [pitch_shop["parent"]] + pitch_shop["builds"] + robot["parents"] + robot.get("builds", [])
    builds += hip["parents"] + hip["builds"] + foot["builds"]
    owners = {}
    for build in builds:
        owners.setdefault(build["id"], {}).update(build)

    primitives = dict(leg.get("sources", {}))
    for overlay in (robot, hip, wiring, armour):
        primitives.update(overlay.get("sources", {}))
    mirrors = dict(robot.get("mirror_sources", {}))
    mirrors.update(hip.get("mirror_sources", {}))
    return data, items, owners, primitives, mirrors, foot["foot_glbs"], hip["kit_columns"]


# ------------------------------------------------------------------ part sizes
def glb_parts(path):
    """{node name: (extras, (x, y, z) size)} from the accessors' min/max. Pieces
    named "<name>.<piece>" are one part. A lone node keeps its own axes (tight
    box); pieces are boxed together in the file's axes."""
    raw = Path(path).read_bytes()
    tree = json.loads(raw[20:20 + struct.unpack("<I", raw[12:16])[0]])
    found = collections.defaultdict(list)
    for node in tree["nodes"]:
        if "mesh" not in node:
            continue
        lo, hi = [math.inf] * 3, [-math.inf] * 3
        for primitive in tree["meshes"][node["mesh"]]["primitives"]:
            accessor = tree["accessors"][primitive["attributes"]["POSITION"]]
            for a in range(3):
                lo[a], hi[a] = min(lo[a], accessor["min"][a]), max(hi[a], accessor["max"][a])
        found[node.get("name", "").split(".")[0]].append((node, lo, hi))
    out = {}
    for name, pieces in found.items():
        extras = pieces[0][0].get("extras", {})
        if len(pieces) == 1:
            node, lo, hi = pieces[0]
            scale = node.get("scale", [1, 1, 1])
            out[name] = (extras, tuple(abs((hi[a] - lo[a]) * scale[a]) for a in range(3)))
            continue
        corners = []
        for node, lo, hi in pieces:
            x, y, z, w = node.get("rotation", [0, 0, 0, 1])
            matrix = ((1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)),
                      (2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)),
                      (2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)))
            scale, at = node.get("scale", [1, 1, 1]), node.get("translation", [0, 0, 0])
            for corner in range(8):
                p = [(hi if corner >> a & 1 else lo)[a] * scale[a] for a in range(3)]
                corners.append([v + t for v, t in zip(turn(matrix, p), at)])
        out[name] = (extras, tuple(max(c[a] for c in corners) - min(c[a] for c in corners) for a in range(3)))
    return out


def rotate_axis(point, axis):
    """leg_source_geometry.gd _axis_basis applied to an extrusion along +Y."""
    x, y, z = point
    if axis == "x":
        return (y, -x, z)
    if isinstance(axis, list):
        norm = math.sqrt(sum(v * v for v in axis))
        ax, ay, az = (v / norm for v in axis)
        kx, ky, kz = az, 0.0, -ax                      # up cross axis
        sine = math.hypot(kx, kz)
        if sine < 1e-9:
            return (x, y, z) if ay > 0 else (x, -y, -z)
        kx, kz = kx / sine, kz / sine
        dot = kx * x + kz * z
        cross = (ky * z - kz * y, kz * x - kx * z, kx * y - ky * x)
        return tuple(v * ay + c * sine + k * dot * (1 - ay)
                     for v, c, k in zip((x, y, z), cross, (kx, ky, kz)))
    return (x, y, z)


def primitive_size(descriptor):
    lo, hi = [math.inf] * 3, [-math.inf] * 3

    def add(point):
        for a in range(3):
            lo[a], hi[a] = min(lo[a], point[a]), max(hi[a], point[a])

    for shape in descriptor["primitives"]:
        c = shape.get("center", [0, 0, 0])
        kind = shape["shape"]
        half = None
        if kind in ("box", "plate"):
            half = [s / 2 for s in shape["size"]]
        elif kind == "sphere":
            half = [shape["radius"]] * 3
        elif kind == "hemisphere_shell":
            r = shape["outer"]
            add((c[0] - r, c[1], c[2] - r))
            add((c[0] + r, c[1] + r, c[2] + r))
        elif kind == "hexa":
            for p in shape["points"]:
                add([c[a] + p[a] for a in range(3)])
        else:                                        # tube, ring_plate
            start, end = shape.get("start_degrees", 0), shape.get("end_degrees", 360)
            steps = 36
            for i in range(steps + 1):
                angle = math.radians(start + (end - start) * i / steps)
                radii = [shape["outer"]] + ([shape["inner"]] if end - start < 360 else [])
                for radius in radii:
                    for y in (-shape["length"] / 2, shape["length"] / 2):
                        p = rotate_axis((math.cos(angle) * radius, y, math.sin(angle) * radius),
                                        shape.get("axis", "y"))
                        add([c[a] + p[a] for a in range(3)])
        if half:
            add([c[a] - half[a] for a in range(3)])
            add([c[a] + half[a] for a in range(3)])
    return tuple(hi[a] - lo[a] for a in range(3))


def part_sizes(items, primitives, mirrors, foot_glbs):
    """kind -> size of one of its items: the foot models, else the model the game
    draws for that item (robot-look/visual-models.json), else the content's shapes."""
    local = lambda path: ASSETS / path.replace("res://assets/", "")
    foot = {}
    for path in foot_glbs:
        foot.update({name: size for name, (_e, size) in glb_parts(local(path)).items()})
    registry = load("robot-look/visual-models.json")
    models = {}
    sizes = {}
    for item in items:
        if item["kind"] in sizes:
            continue
        ids = [mirrors.get(u, u) for u in (item["instance_id"], item.get("source_id")) if u]
        drawn = next((registry["instances"][u] for u in ids if u in registry["instances"]), None)
        size = next((foot[u] for u in ids if u in foot), None)
        if size is None and drawn:
            name = drawn["source"]
            if name not in models:
                models[name] = glb_parts(local(registry["sources"][name]["path"]))
            size = models[name].get(drawn["node"].split(".")[0], (None, None))[1]
        if size is None:
            size = next((primitive_size(primitives[u]) for u in ids if u in primitives), None)
        if size:
            sizes[item["kind"]] = size
    return sizes


# ------------------------------------------------------------- floor and paths
def rotation(degrees):
    """Godot's default Euler order: Y, X, Z."""
    x, y, z = (math.radians(v) for v in degrees)
    cx, sx, cy, sy, cz, sz = math.cos(x), math.sin(x), math.cos(y), math.sin(y), math.cos(z), math.sin(z)
    return ((cy * cz + sy * sx * sz, cz * sy * sx - cy * sz, cx * sy),
            (cx * sz, cx * cz, -sx),
            (cy * sx * sz - cz * sy, cy * cz * sx + sy * sz, cy * cx))


def turn(matrix, p):
    return tuple(sum(matrix[r][c] * p[c] for c in range(3)) for r in range(3))


def obstacles(layout, extra_columns):
    """Floor rectangles (x0, x1, z0, z1): layout solids, shelving, cabinets, benches."""
    workshop = layout["workshop"]
    hall, groups = workshop["parts_hall"], workshop["groups"]
    rects = []
    for solid in workshop["solids"]:
        if not solid.get("solid"):
            continue
        half = [v / 2 for v in solid["size"]]
        corners = [(sx * half[0], sy * half[1], sz * half[2])
                   for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
        frames = [(solid["position"], solid.get("rotation_degrees", [0, 0, 0]))]
        parent = solid.get("parent", "")
        while parent:
            frames.append((groups[parent]["position"], groups[parent].get("rotation_degrees", [0, 0, 0])))
            parent = groups[parent].get("parent", "")
        for at, degrees in frames:
            matrix = rotation(degrees)
            corners = [tuple(a + b for a, b in zip(turn(matrix, p), at)) for p in corners]
        xs, ys, zs = zip(*corners)
        if max(ys) > 0.2 and min(ys) < 1.7:
            rects.append((min(xs), max(xs), min(zs), max(zs)))
    boxes = hall["units"] + hall["benches"] + hall["end_bays"] + extra_columns + [hall["fasteners"]]
    rects += [(b["x0"], b["x1"], b["z0"], b["z1"]) for b in boxes]
    return rects


class Floor:
    X0, Z0, NX, NZ = -14.0, -22.0, 160, 244

    def __init__(self, rects, grow):
        self.free = bytearray([1]) * (self.NX * self.NZ)
        for x0, x1, z0, z1 in rects:
            for i in range(self.index_from(x0 - grow, self.X0), self.index_to(x1 + grow, self.X0, self.NX)):
                for j in range(self.index_from(z0 - grow, self.Z0), self.index_to(z1 + grow, self.Z0, self.NZ)):
                    self.free[j * self.NX + i] = 0
        self.paths = {}

    def index_from(self, value, origin):
        return max(0, math.ceil((value - origin) / CELL - 0.5))

    def index_to(self, value, origin, limit):
        return min(limit, math.floor((value - origin) / CELL - 0.5) + 1)

    def point(self, cell):
        return (self.X0 + (cell % self.NX + 0.5) * CELL, self.Z0 + (cell // self.NX + 0.5) * CELL)

    def open_at(self, x, z):
        i, j = int((x - self.X0) / CELL), int((z - self.Z0) / CELL)
        return 0 <= i < self.NX and 0 <= j < self.NZ and self.free[j * self.NX + i]

    def near(self, x, z):
        """The nearest free cell to a point."""
        ci, cj = int((x - self.X0) / CELL), int((z - self.Z0) / CELL)
        best = None
        for reach in range(1, 24):
            for j in range(max(0, cj - reach), min(self.NZ, cj + reach + 1)):
                for i in range(max(0, ci - reach), min(self.NX, ci + reach + 1)):
                    cell = j * self.NX + i
                    if self.free[cell]:
                        d = math.dist(self.point(cell), (x, z))
                        if best is None or d < best[0]:
                            best = (d, cell)
            if best and best[0] <= (reach - 0.5) * CELL:
                break
        return best[1]

    def nearest(self, start, targets):
        """(target, walked metres) for whichever target is closest on foot."""
        for target in targets:
            if (start, target) not in self.paths:
                break
        else:
            return min(((t, self.paths[start, t]) for t in targets), key=lambda p: p[1])
        nx, free = self.NX, self.free
        best, back, queue = {start: 0.0}, {}, [(0.0, start)]
        while queue:
            cost, cell = heapq.heappop(queue)
            if cost > best[cell]:
                continue
            if cell in targets:
                metres = self.smooth(start, cell, back)
                self.paths[start, cell] = self.paths[cell, start] = metres
                return cell, metres
            i = cell % nx
            for di, dj, step in ((1, 0, 1), (-1, 0, 1), (0, 1, 1), (0, -1, 1),
                                 (1, 1, 1.41421), (1, -1, 1.41421), (-1, 1, 1.41421), (-1, -1, 1.41421)):
                there = cell + di + dj * nx
                if not 0 <= i + di < nx or not 0 <= there < len(free) or not free[there]:
                    continue
                if di and dj and not (free[cell + di] and free[cell + dj * nx]):
                    continue
                total = cost + step
                if total < best.get(there, 1e18):
                    best[there], back[there] = total, cell
                    heapq.heappush(queue, (total, there))
        raise SystemExit("No floor path from %s to %s" % (self.point(start), [self.point(t) for t in targets]))

    def sees(self, a, b):
        (ax, az), (bx, bz) = self.point(a), self.point(b)
        steps = max(1, int(math.hypot(bx - ax, bz - az) / 0.08))
        return all(self.open_at(ax + (bx - ax) * k / steps, az + (bz - az) * k / steps)
                   for k in range(steps + 1))

    def smooth(self, start, end, back):
        """Length after cutting straight across the grid path wherever the floor allows."""
        route = [end]
        while route[-1] != start:
            route.append(back[route[-1]])
        metres, at = 0.0, 0
        while at < len(route) - 1:
            reach = at + 1
            while reach + 1 < len(route) and self.sees(route[at], route[reach + 1]):
                reach += 1
            metres += math.dist(self.point(route[at]), self.point(route[reach]))
            at = reach
        return metres

    def tour(self, home, bins, start=None):
        """From `start` (the work) to every bin, nearest next, then to the work
        at `home`: (metres, straight distance from home to the farthest bin)."""
        here, metres, left = home if start is None else start, 0.0, set(bins)
        while left:
            here, step = self.nearest(here, left)
            metres += step
            left.discard(here)
        if here != home:
            metres += self.nearest(here, {home})[1]
        farthest = max((math.dist(self.point(home), self.point(b)) for b in bins), default=0.0)
        return metres, farthest


# ----------------------------------------------------------------------- bins
def bin_points(layout, extra_columns):
    """family -> the point a player stands at to take from its bin."""
    hall = layout["workshop"]["parts_hall"]
    points = {}
    facing = {"east": (1, 0), "west": (-1, 0), "south": (0, 1), "north": (0, -1)}
    for column in hall["columns"] + extra_columns + hall["end_bays"]:
        dx, dz = facing[column["facing"]]
        reach = ((column["x1"] - column["x0"]) if dx else (column["z1"] - column["z0"])) / 2 + 0.5
        at = ((column["x0"] + column["x1"]) / 2 + dx * reach, (column["z0"] + column["z1"]) / 2 + dz * reach)
        for family in column["families"]:
            if family:
                points[family] = at
    bank = hall["fasteners"]
    for drawer in bank["drawers"]:
        if drawer["family"]:
            points[drawer["family"]] = ((bank["x0"] + bank["x1"]) / 2 + drawer["x"], bank["z1"] + 0.5)
    return points


# ----------------------------------------------------------------------- steps
def fetch_slots(page):
    """manual_progress.gd _tracked_slots, without "operate" (nothing is fetched)."""
    if "objectives" not in page:
        return list(page.get("slots", []))
    out = []
    for objective in page["objectives"]:
        if objective.get("op") == "fit":
            out += objective.get("slots", [])
        elif objective.get("op") == "seat" and objective.get("slot"):
            out.append(objective["slot"])
    return out


def manual_steps(data, items, owners, notes):
    """Manual pages in book order: dicts with section, chapter, place and pieces."""
    captive = {i["instance_id"] for i in items if str(i.get("location", "")).startswith("support:captive")}
    bases = {b.get("base") for b in owners.values() if b.get("base")}
    stocked = {i["kind"] for i in items if i.get("location", "bin") in ("bin", None)}
    steps, used = [], set()
    chapters = load("manual-chapters.json")["chapters"]
    for chapter in chapters:
        section = CHAPTERS.get(chapter["id"])
        if not section:
            continue
        for entry in chapter["steps"]:
            owner, index = entry[0], entry[1]
            definition = data["assemblies"][owners[owner]["definition"]]
            pieces = []
            for sid in fetch_slots(definition["manual"][index]):
                slot = definition["slots"][sid]
                if (owner, sid) in used:
                    continue
                used.add((owner, sid))
                kind = slot.get("accepts")
                if not kind:
                    notes["sub-assemblies carried (not counted)"] += 1
                    continue
                carry = data["parts"][kind].get("carry_class", "hand")
                source = slot.get("pose_source")
                if carry == "equipment":
                    notes["machine-carried parts (not counted)"] += 1
                elif source in captive:
                    notes["captive screws (not counted)"] += 1
                elif source in bases:
                    notes["build bases already at the stand (not counted)"] += 1
                elif kind not in stocked:
                    notes["parts waiting on a rig or rack (not counted)"] += 1
                else:
                    pieces.append((kind, carry))
            place = "cylinders" if owner.startswith("cyl_") else owner
            steps.append({"section": "Pitch actuator" if owner == "pitch" else section,
                          "chapter": chapter["id"], "place": place, "owner": owner,
                          "page": index, "pieces": pieces})
    return steps


def core_steps(data, sizes, notes):
    """One "page" per CSV row, in file and row order."""
    by_part = {}
    for path in sorted((ROOT / "models/power-core/output").glob("*.glb")):
        for extras, size in glb_parts(path).values():
            by_part.setdefault(extras.get("part_id"), size)
    steps = []
    for name in CORE_FILES:
        with (CORE / name).open(newline="") as handle:
            for row in csv.DictReader(handle):
                part, qty, category = row["part_id"], int(row["qty"]), row["category"]
                if category == "captive":
                    notes["captive screws (not counted)"] += qty
                    continue
                kind, size = part, by_part.get(part)
                known = data["parts"].get(part.lower())
                if category != "part" or (known and known.get("carry_class") == "pocket"):
                    carry = "pocket"
                elif size is None:
                    carry = "hand"
                    notes["core part with no model, taken as hand: " + part] += qty
                else:
                    carry = "pocket" if max(size) <= CORE_POCKET_MAX else "hand"
                if size:
                    sizes[kind] = size
                steps.append({"section": "Power core", "chapter": "core " + name[5:-4],
                              "place": "core", "owner": "core", "page": len(steps),
                              "pieces": [(kind, carry)] * qty})
    return steps


# ------------------------------------------------------------------- policies
def restock(stock, future, need_now, slots, many):
    """Fill `slots` places (20 pieces of one kind each) with what is needed
    soonest (Belady). `future` is the flat list of small kinds still to be
    fitted; `many` lets one kind fill several trays (pockets allow one).
    Returns {kind: pieces wanted on hand}."""
    order, total = [], collections.Counter()
    for kind in future:
        if not total[kind]:
            order.append(kind)
        total[kind] += 1
    keep, room = {}, slots
    if many:                          # the whole load first, then what follows
        for kind, n in need_now.items():
            places = math.ceil(n / STACK)
            keep[kind] = min(total[kind], places * STACK)
            room -= places
    for kind in order:
        if not room:
            break
        if kind not in keep:
            keep[kind] = min(total[kind], STACK)
            room -= 1
    for kind in [k for k in stock if k not in keep]:
        places = math.ceil(stock[kind] / STACK)
        if places <= room:            # spare places: leftovers stay
            room -= places
        else:
            del stock[kind]
    return keep


def collect(stock, future, need_now, slots, point, many=False):
    """The small-part bins one walk visits, and the stock it leaves with. A kind
    is worth its own stop when none is held, or too few for the work at hand; a
    held kind is topped up only if the walk passes its bin anyway."""
    keep = restock(stock, future, need_now, slots, many)
    go = {k for k, n in keep.items() if not stock.get(k) or stock.get(k, 0) < min(n, need_now.get(k, 0))}
    return keep, go, {point(k) for k in go}


def top_up(stock, keep, go, visited, floor, point):
    for kind, amount in keep.items():
        at = floor.point(point(kind))
        if kind in go or any(math.dist(at, floor.point(v)) <= 1.5 for v in visited):
            stock[kind] = max(stock.get(kind, 0), amount)


def same_bay(a, b):
    """The core's stand-in bay is not the hall: nothing is pocketed across the two."""
    return (a["section"] == "Power core") == (b["section"] == "Power core")


def futures(steps):
    """For each step, the small kinds of all later steps (same chapter only if asked)."""
    out = []
    for index, step in enumerate(steps):
        later = []
        for other in steps[index + 1:]:
            if LOOKAHEAD == "chapter" and other["chapter"] != step["chapter"]:
                break
            if same_bay(step, other):
                later += [k for k, c in other["pieces"] if c == "pocket"]
        out.append(later)
    return out


def walk(step, home, bins, floor, point, start=None):
    """(metres, counts as a trip) for one walk to the bins and to the work."""
    if step["section"] == "Power core":
        return 2 * CORE_BAY, True
    metres, farthest = floor.tour(home, bins, start)
    return metres, farthest > AWAY


def by_hand(steps, floor, home_of, point, result):
    stock, later = {}, futures(steps)
    for step, after in zip(steps, later):
        out = result[step["section"]]
        hands = [k for k, c in step["pieces"] if c in HAND]
        need = collections.Counter(k for k, c in step["pieces"] if c == "pocket")

        def use():
            for kind in list(need):
                take = min(need[kind], stock.get(kind, 0))
                need[kind] -= take
                if take:
                    stock[kind] -= take
                    if not stock[kind]:
                        del stock[kind]
                if not need[kind]:
                    del need[kind]

        use()
        while hands or need:
            home = home_of(step, floor)
            future = [k for k, n in need.items() for _ in range(n)] + after
            keep, go, visit = collect(stock, future, need, POCKETS,
                                      lambda k: point(step, k, floor))
            if hands:
                visit.add(point(step, hands.pop(0), floor))
            metres, trip = walk(step, home, visit, floor, point)
            top_up(stock, keep, go, visit, floor, lambda k: point(step, k, floor))
            out["metres_before"] += metres
            out["trips"] += trip
            use()


def pack(sizes_in_load):
    """True if every footprint set fits the two decks. Each entry is a list of
    (w, d, deck) orientations. Largest first, best short side, free rectangles."""
    free = [[(0.0, 0.0, deck[0] + GAP, deck[1] + GAP)] for deck in DECKS]
    for options in sorted(sizes_in_load, key=lambda o: -max(w * d for w, d, _ in o)):
        best = None
        for w, d, deck in options:
            for fw, fd in {(w + GAP, d + GAP), (d + GAP, w + GAP)}:
                for x, y, rw, rd in free[deck]:
                    if fw <= rw + 0.005 and fd <= rd + 0.005:
                        score = (fw * fd, min(rw - fw, rd - fd), deck)
                        if best is None or score < best[0]:
                            best = (score, deck, (x, y, fw, fd))
        if best is None:
            return False
        _, deck, (px, py, pw, pd) = best
        rest = []
        for x, y, w, d in free[deck]:
            if px >= x + w or px + pw <= x or py >= y + d or py + pd <= y:
                rest.append((x, y, w, d))
                continue
            if px > x:
                rest.append((x, y, px - x, d))
            if px + pw < x + w:
                rest.append((px + pw, y, x + w - px - pw, d))
            if py > y:
                rest.append((x, y, w, py - y))
            if py + pd < y + d:
                rest.append((x, py + pd, w, y + d - py - pd))
        free[deck] = [a for a in rest if not any(
            a != b and b[0] <= a[0] and b[1] <= a[1] and a[0] + a[2] <= b[0] + b[2]
            and a[1] + a[3] <= b[1] + b[3] for b in rest)]
    return True


def fits_deck(w, d, height, deck):
    length, width, limit = DECKS[deck]
    return height <= limit + FIT and min(w, d) <= width + FIT and max(w, d) <= length + FIT


def orientations(size):
    """Every stable way one part can sit on a deck: (footprint w, d, deck)."""
    out = []
    for up in range(3):
        height = size[up]
        w, d = (size[a] for a in range(3) if a != up)
        if height > TIPPY * max(min(w, d), 0.01):
            continue
        out += [(w, d, deck) for deck in range(len(DECKS)) if fits_deck(w, d, height, deck)]
    return out


class Trolley:
    """The hand parts on board. Drawers and pockets are counted as small stock."""

    def __init__(self, sizes):
        self.sizes, self.deck, self.rack = sizes, [], []

    def count(self):
        out = collections.Counter(self.rack)
        for stack in self.deck:
            out[stack["kind"]] += stack["n"]
        return out

    def place(self, kind):
        size = self.sizes.get(kind)
        if not size:
            return False
        if max(size) > RACK_OVER + FIT:
            if max(size) <= RACK_MAX + FIT and len(self.rack) < RACK_PLACES:
                self.rack.append(kind)
                return True
            return False
        thin, mid, long = sorted(size)
        if thin <= FLAT * mid:                       # try on top of its own stack
            for stack in self.deck:
                if stack["kind"] != kind:
                    continue
                height = (stack["n"] + 1) * thin
                options = [(mid, long, deck) for deck in range(len(DECKS)) if fits_deck(mid, long, height, deck)]
                if options and pack([s["options"] for s in self.deck if s is not stack] + [options]):
                    stack.update(n=stack["n"] + 1, options=options)
                    return True
        options = orientations(size)
        if options and pack([s["options"] for s in self.deck] + [options]):
            self.deck.append({"kind": kind, "n": 1, "options": options})
            return True
        return False

    def take(self, kind):
        if kind in self.rack:
            self.rack.remove(kind)
            return True
        for stack in reversed(self.deck):
            if stack["kind"] == kind:
                stack["n"] -= 1
                if not stack["n"]:
                    self.deck.remove(stack)
                return True
        return False


def carried_kinds(step, sizes):
    """(hand kinds the trolley can carry, hand kinds it cannot) on one page."""
    hands = [k for k, c in step["pieces"] if c in HAND]
    ok = {k: Trolley(sizes).place(k) for k in set(hands)}
    return [k for k in hands if ok[k]], [k for k in hands if not ok[k]]


def places(small):
    return sum(math.ceil(n / STACK) for n in small.values())


def small_of(step):
    return collections.Counter(k for k, c in step["pieces"] if c == "pocket")


def use_small(need, stock):
    for kind in list(need):
        take = min(need[kind], stock.get(kind, 0))
        need[kind] -= take
        if take:
            stock[kind] -= take
            if not stock[kind]:
                del stock[kind]
        if not need[kind]:
            del need[kind]


def move(floor, here, home):
    """The trolley pushed from one work place to the next, no tour."""
    return 0.0 if here is None or here == home else floor.nearest(here, {home})[1]


def by_trolley_ahead(steps, floor, home_of, point, sizes, result):
    """Load whole pages ahead until one has something that does not fit."""
    for bay in ([s for s in steps if s["section"] != "Power core"],
                [s for s in steps if s["section"] == "Power core"]):
        cart, stock, here = Trolley(sizes), {}, None
        hands_of = [carried_kinds(s, sizes)[0] for s in bay]
        smalls = [small_of(s) for s in bay]
        capacity = DRAWERS + POCKETS
        for index, step in enumerate(bay):
            out, home = result[step["section"]], home_of(step, floor)
            hands, small, toured = list(hands_of[index]), smalls[index].copy(), False
            while True:
                hands = [k for k in hands if not cart.take(k)]
                use_small(small, stock)
                if not hands and not small:
                    break
                reserved, need, newly, last = cart.count(), collections.Counter(), [], index
                for last in range(index, len(bay)):
                    full = False
                    for kind in hands if last == index else hands_of[last]:
                        if reserved[kind]:
                            reserved[kind] -= 1
                        elif cart.place(kind):
                            newly.append(kind)
                        else:
                            full = True
                    for kind, n in (small if last == index else smalls[last]).items():
                        others = places(need) - math.ceil(need[kind] / STACK)
                        take = max(0, min(n, (capacity - others) * STACK - need[kind]))
                        if take:
                            need[kind] += take
                        full = full or take < n
                    if full:
                        break
                future = list(need.elements()) + [k for n in smalls[last + 1:] for k in n.elements()]
                keep = restock(stock, future, need, capacity, True)
                go = {k for k, n in need.items() if n > stock.get(k, 0)}
                visit = {point(step, k, floor) for k in go} | {point(step, k, floor) for k in newly}
                assert visit, (step["owner"], step["page"], hands, small)
                start = home if toured or here is None else here
                metres, _ = walk(step, home, visit, floor, point, start)
                top_up(stock, keep, go, visit, floor, lambda k: point(step, k, floor))
                assert places(stock) <= capacity, (step["owner"], places(stock))
                if step["section"] != "Power core" and start != home:
                    out["moved"] += floor.nearest(start, {home})[1]
                toured = True
                out["tours"] += 1
                out["metres_after"] += metres
                out["carried"] += len(newly)
            if not toured:
                metres = move(floor, here, home)
                out["metres_after"] += metres
                out["moved"] += metres
            here = home


def runs(steps):
    out = []
    for step in steps:
        if not out or (out[-1][0]["chapter"], out[-1][0]["place"]) != (step["chapter"], step["place"]):
            out.append([])
        out[-1].append(step)
    return out


def split_loads(run, sizes):
    """Cut a run where the trolley is full (parts it cannot carry left out)."""
    empty = lambda: (Trolley(sizes), [], collections.Counter())
    loads = [empty()]
    for step in run:
        cannot = set(carried_kinds(step, sizes)[1])
        for kind, carry in step["pieces"]:
            cart, hand, small = loads[-1]
            if carry == "pocket":
                if places(small + collections.Counter([kind])) > DRAWERS + POCKETS:
                    loads.append(empty())
                loads[-1][2][kind] += 1
            elif kind not in cannot:
                if not cart.place(kind):
                    loads.append(empty())
                    cart, hand, small = loads[-1]
                    cart.place(kind)
                hand.append(kind)
    return loads


def by_trolley_per_run(steps, floor, home_of, point, sizes, result):
    stock, here, bay = {}, None, None
    groups = runs(steps)
    for number, run in enumerate(groups):
        step = run[0]
        out = result[step["section"]]
        home = home_of(step, floor)
        if bay is not None and not same_bay(bay, step):
            here = None
        bay = step
        loads = split_loads(run, sizes)
        after = [k for r in groups[number + 1:] if same_bay(step, r[0])
                 and (LOOKAHEAD == "all" or r[0]["chapter"] == step["chapter"])
                 for s in r for k, c in s["pieces"] if c == "pocket"]
        for index, (_cart, hand, small) in enumerate(loads):
            future = [k for l in loads[index:] for k in l[2].elements()] + after
            keep, go, visit = collect(stock, future, small, DRAWERS + POCKETS,
                                      lambda k: point(step, k, floor), many=True)
            visit |= {point(step, k, floor) for k in hand}
            start = here if index == 0 and here is not None else home
            if visit:
                metres, _ = walk(step, home, visit, floor, point, start)
                top_up(stock, keep, go, visit, floor, lambda k: point(step, k, floor))
                assert places(stock) <= DRAWERS + POCKETS, (step["owner"], places(stock))
                out["tours_run"] += 1
                out["carried_run"] += len(hand)
            else:
                metres = move(floor, start, home)
            out["metres_run"] += metres
            use_small(small, stock)
            assert not small, (step["owner"], small)
        here = home


# ----------------------------------------------------------------------- report
def measure(steps, sizes, data, owners, layout, extra_columns):
    rects = obstacles(layout, extra_columns)
    player, trolley = Floor(rects, PLAYER_GROW), Floor(rects, TROLLEY_GROW)
    points = bin_points(layout, extra_columns)
    homes, spots = {}, {}

    def home_of(step, floor):
        owner = step["owner"]
        if (id(floor), owner) not in homes:
            if owner == "core":
                at = STANDS["pelvis"]
            elif owner in STANDS:
                at = STANDS[owner]
            else:
                home = owners[owner]["home"]
                at = (home[0], home[2])
            homes[id(floor), owner] = floor.near(*at)
        return homes[id(floor), owner]

    def point(step, kind, floor):
        if step["section"] == "Power core":
            return home_of(step, floor)          # the stand-in bay: distance is fixed
        if (id(floor), kind) not in spots:
            spots[id(floor), kind] = floor.near(*points[data["parts"][kind]["family"]])
        return spots[id(floor), kind]

    lost = {k for s in steps if s["section"] != "Power core" for k, _ in s["pieces"]
            if data["parts"][k]["family"] not in points}
    if lost:
        raise SystemExit("No bin for: " + ", ".join(sorted(lost)))
    result = {s: collections.Counter() for s in SECTIONS}
    alone = collections.Counter()
    by_hand(steps, player, home_of, point, result)
    by_trolley_ahead(steps, trolley, home_of, point, sizes, result)
    by_trolley_per_run(steps, trolley, home_of, point, sizes, result)
    # Parts the trolley cannot carry stay single hand trips, in both policies.
    for step in steps:
        out = result[step["section"]]
        for kind in carried_kinds(step, sizes)[1]:
            metres, _ = walk(step, home_of(step, player), {point(step, kind, player)}, player, point)
            alone[step["section"], kind] += 1
            out["left"] += 1
            out["metres_after"] += metres
            out["metres_run"] += metres
    for step in steps:
        out = result[step["section"]]
        out["pages"] += 1
        out["hand"] += sum(c in HAND for _, c in step["pieces"])
        out["small"] += sum(c == "pocket" for _, c in step["pieces"])
    return result, alone


def minutes(row):
    base = row["hand"] * HAND_SECONDS
    return tuple((row[metres] / WALK_SPEED + base + row[carried] * 2 * LOAD_SECONDS) / 60
                 for metres, carried in (("metres_before", "none"), ("metres_after", "carried"),
                                         ("metres_run", "carried_run")))


def print_table(result):
    print("| section | pages | pieces (hand / small) | trips before | metres before | trolley tours"
          " | metres after | tours, one per sub-assembly | metres, one per sub-assembly"
          " | hand trips left over | minutes before / after / per sub-assembly |")
    print("|---" + "|---:" * 10 + "|")
    total = collections.Counter()
    for name in SECTIONS + ["Total"]:
        row = total if name == "Total" else result[name]
        if name != "Total":
            total.update(row)
        print("| %s | %d%s | %d (%d / %d) | %d | %.0f | %d | %.0f | %d | %.0f | %d | %.0f / %.0f / %.0f |" % ((
            name, row["pages"], "*" if name == "Power core" else "", row["hand"] + row["small"],
            row["hand"], row["small"], row["trips"], row["metres_before"], row["tours"],
            row["metres_after"], row["tours_run"], row["metres_run"], row["left"]) + minutes(row)))
    print("\n\\* core: CSV rows, not pages; every core part from a stand-in bay %.0f m walked from the work." % CORE_BAY)
    print("Metres after include %.0f m of moving the trolley between work places; today's walks between"
          " the same places are not in metres before." % total["moved"])


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--drawers", type=int, default=0, help="small drawers on the trolley (read at the top)")
    parser.add_argument("--kinds", help="write every hand/two_hand kind to this CSV")
    parser.add_argument("--detail", action="store_true", help="left-over parts and exclusions")
    parser.add_argument("--page", action="append", default=[], metavar="OWNER:INDEX",
                        help="print what one manual page fetches")
    args = parser.parse_args()

    data, items, owners, primitives, mirrors, foot_glbs, extra = merged_content()
    layout = load("workshop-layout.json")
    sizes = part_sizes(items, primitives, mirrors, foot_glbs)
    notes = collections.Counter()
    steps = manual_steps(data, items, owners, notes)
    steps += core_steps(data, sizes, notes)
    for wanted in args.page:
        owner, index = wanted.split(":")
        for step in steps:
            if step["owner"] == owner and step["page"] == int(index):
                print(wanted, data["assemblies"][owners[owner]["definition"]]["manual"][step["page"]]["title"],
                      dict(collections.Counter(step["pieces"])))

    result, alone = measure(steps, sizes, data, owners, layout, extra)
    print_table(result)
    pitch_in_foot = "Pitch actuator pages are in their own row, not in Left foot."
    print(pitch_in_foot)

    used = collections.Counter((s["section"], k, c) for s in steps for k, c in s["pieces"] if c in HAND)
    edges = [(0.3, "<0.3"), (0.6, "0.3-0.6"), (1.2, "0.6-1.2"), (2.0, "1.2-2"), (3.0, "2-3"), (1e9, ">3")]
    print("\nHand parts by longest side (m), pieces:")
    print("section | " + " | ".join(label for _, label in edges) + " | no model")
    sums = collections.Counter()
    for section in SECTIONS:
        row = collections.Counter()
        for (where, kind, _), n in used.items():
            if where == section:
                size = sizes.get(kind)
                row[next(l for e, l in edges if max(size) < e) if size else "?"] += n
        sums.update(row)
        print(section + " | " + " | ".join(str(row[l]) for _, l in edges) + " | %d" % row["?"])
    print("Total | " + " | ".join(str(sums[l]) for _, l in edges) + " | %d" % sums["?"])

    print("\nDistinct small kinds per sub-assembly (one chapter's run at one place): max / median")
    for section in SECTIONS:
        counts = sorted(len({k for s in run for k, c in s["pieces"] if c == "pocket"})
                        for run in runs(steps) if run[0]["section"] == section)
        middle = (counts[(len(counts) - 1) // 2] + counts[len(counts) // 2]) / 2
        print("%s: %d / %g  (%d sub-assemblies)" % (section, counts[-1], middle, len(counts)))

    if args.detail:
        print("\nHand trips left over (section, kind, pieces, size m):")
        for (section, kind), n in sorted(alone.items()):
            print(" ", section, kind, n, sizes.get(kind) and tuple(round(v, 2) for v in sizes[kind]))
        print("Notes:")
        for text, n in sorted(notes.items()):
            print(" ", text, n)
    if args.kinds:
        with open(args.kinds, "w", newline="") as handle:
            out = csv.writer(handle)
            out.writerow(["kind", "carry_class", "count_used", "section", "x_m", "y_m", "z_m"])
            for (section, kind, carry), n in sorted(used.items()):
                size = sizes.get(kind)
                out.writerow([kind, carry, n, section] + (["%.3f" % v for v in size] if size else ["", "", ""]))


if __name__ == "__main__":
    main()
