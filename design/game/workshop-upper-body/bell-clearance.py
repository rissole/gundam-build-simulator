"""Bell stock and access. Run with python3 -B. No workshop data is written."""
import json
import math
import sys
from collections import Counter
from itertools import permutations
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT/"game/workshop/tools"))
import author_workshop_blockout as block
import bell_lip_storage as lip
import bell_flights
import bell_storage as base
import core_storage
import leg_engine_storage
import workshop_zones as zones


def supported(family, faces, points, basis, rail):
    """Estimate the centre of mass for uniform density from signed tetrahedra."""
    volumes = [sum(a[i]*(b[i-2]*c[i-1]-b[i-1]*c[i-2]) for i in range(3))
               for a, b, c in faces]
    volume = sum(volumes)
    centre = [sum(v*(a[i]+b[i]+c[i]) for v, (a, b, c) in zip(volumes, faces))/(4*volume)
              for i in range(3)]
    x, _, z = [sum(a*b for a, b in zip(row, centre)) for row in basis]
    # ShelfPart sits on the lowest mesh vertex, centred in depth.
    y0 = min(p[1] for p in points)
    deck = [(a, c) for a, b, c in points if b < y0+.0001]
    xs, zs = zip(*deck)
    middle = (min(p[2] for p in points)+max(p[2] for p in points))/2
    # No lateral overhang past the contacts. A single vertex on the
    # centreline is possible for the small annular seal.
    assert min(xs)-.0001 <= x <= max(xs)+.0001, (family, "tips sideways")
    assert middle+rail[1] < z < min(zs), (family, "leans off rail")
    print(family, "centre behind deck contact mm", round((min(zs)-z)*1000, 2))


def check_petals(faces, basis, pitch):
    """Depth within every 5 mm high strip, bounded along actual triangle edges."""
    strips = {}
    for face in faces:
        edge = [tuple(sum(a*b for a, b in zip(row, p)) for row in basis[1:]) for p in face]
        for a, b in zip(edge, edge[1:]+edge[:1]):
            (lo, start), (hi, end) = sorted((a, b))
            for n in range(math.floor(lo/.005), math.floor(hi/.005)+1):
                depths = strips.setdefault(n, [])
                if lo == hi:
                    depths.extend([start, end])
                else:
                    for y in (max(lo, n*.005), min(hi, (n+1)*.005)):
                        depths.append(start+(end-start)*(y-lo)/(hi-lo))
    assert max(max(row)-min(row) for row in strips.values())+.010 < pitch


def inventory(doc, hall):
    pages = [p for p in doc["order"] if p["sub"] == "bell" and int(p["page"][1:]) >= 7]
    ids = [s for p in pages for s in p["slots"]]
    assert len(ids) == len(set(ids))
    counts = Counter(doc["sources"][s]["family"] for s in ids)
    assert all(sum(len(p["slots"]) for p in pages if p["unit"] == i) == len(ids)//2 for i in (1, 2))
    # The rest registry points at source models relative to ROOT. The game loader
    # uses res:// paths relative to game/workshop instead.
    doc["models"] = {k: "../../"+v for k, v in doc["models"].items()}
    doc["items"] = [{"part_id": f} for f in counts.elements()]
    bins = [c for c in hall["columns"] if c["section"] == base.AISLE["id"]]
    homes = {f: c for c in bins for f in c["families"] if f}
    assert {d["family"] for d in hall["fasteners"]["drawers"]} >= {"H-08025", "W-10", "H-10050"}
    assert len(homes) == len(lip.STOCK) == len(set(lip.STOCK))
    assert counts.keys() == (homes.keys()-set(base.STOCK)) | {"BP-267", "H-08025"}
    # Number across and row pitch. Leaning pieces can share the depth of
    # their bounding boxes if the planes of adjacent sheets stay apart.
    stacks = {"BP-266": (1, .020), "BP-271": (3, .055), "BP-272": (3, .055),
              "BP-274": (3, .030), "BP-275": (6, .264), "BP-276": (1, .190)}
    for f, pose in sorted(lip.shelved(doc).items()):
        col = homes[f]
        room = core_storage.KINDS[col["type"]][1][col["families"].index(f)][2:]
        faces = list(leg_engine_storage.triangles(f, doc))
        raw = {tuple(p) for face in faces for p in face}
        basis = zones.euler_basis(pose["rotation"])
        points = [tuple(sum(x*y for x, y in zip(p, row)) for row in basis) for p in raw]
        supported(f, faces, points, basis, pose["rail"])
        setback = hall["furniture"]["forward"].get(f, 0)
        up, back = pose["rail"]
        assert hall["rotations"][f] == pose["rotation"]
        assert hall["rails"][f] == [up, round(back+setback, 4)]
        assert back+setback-.035 > -.288
        width, height, depth = (max(axis)-min(axis) for axis in zip(*points))
        across, pitch = stacks[f]
        # Lip segments stand on end in two rows of six. Adjacent leaning
        # sheets can overlap in plan only if separated on their thin axis.
        spacing = .110 if f == "BP-275" else width+.015
        for axis, step, span in ((0, spacing, width), (2, pitch, depth)):
            if axis == 2 and f in ("BP-271", "BP-272"):
                check_petals(faces, basis, pitch)
            elif step <= span:
                extents = [max(src)-min(src) for src in zip(*raw)]
                thin = extents.index(min(extents))
                assert extents[thin]+.008 < step*abs(basis[axis][thin]), f
        need = (width+(across-1)*spacing, height, depth+(math.ceil(counts[f]/across)-1)*pitch)
        rear = setback-depth/2
        front = rear+need[2]
        assert rear > -.28 and front < .25, (f, rear, front)
        free = min(v/1000-w for v, w in zip(room, need))
        assert free >= .020 and pose["rail"], (f, need, room)
        print(f, counts[f], "copies. Spare mm", round(free*1000))
    for f in lip.POCKET:
        size = doc["parts"][f.lower()]["collision_shapes"][0]["size"]
        room = core_storage.KINDS["m"][1][homes[f]["families"].index(f)][2:]
        assert max(math.prod((r-10)//(math.ceil(1000*d)+2) for r, d in zip(room, order))
                   for order in permutations(size)) >= counts[f]
    print(len(ids), "b7–12 seats including", counts["H-08025"], "shared M8 screws")
    return homes


def overlay(layout, hip):
    w = layout["workshop"]
    w["solids"] = [s for s in w["solids"] if not s["id"].startswith("bell_")]
    def box(name, at, size, material="steel"):
        w["solids"].append(dict(id=name, parent="", position=at, size=size, solid=True, material=material))
    lip.rack(box)
    # The live layout reserves both deployed saddles on the chamber bed.
    units = zones.units(layout, hip)
    assert w["bell_bed"] == lip.bed()
    assert lip.CRADLES in units["chamber_bed"].rects
    pads = [s for s in w["solids"] if s["id"].startswith("bell_pad_")]
    for i, pad in enumerate(pads):
        x, _, z = pad["position"]
        a, _, b = pad["size"]
        footprint = zones.rect(x, z, a, b)
        assert zones.inside(footprint, lip.PLATES)
        for other in pads[:i]:
            cx, _, cz = other["position"]
            assert zones.gap(footprint, zones.rect(cx, cz, *other["size"][::2])) > .009
    for name in ("bell_rack", "chamber_bed", "bell_table"):
        u = units[name]
        assert all(zones.inside(r, zones.ZONES[u.zone]["rects"]) for r in u.rects)
        distances = [(min(zones.gap(a, b) for a in u.rects for b in v.rects), key)
                     for key, v in units.items() if key != name]
        assert not [d for d in distances if zones.CLOSED <= d[0] < zones.WALKWAY], name
        print(name, "nearest", min(distances))
    return units


def pickups(work, homes):
    """Sight each moved shelf centre through its opening, as in Targeting._bin_point."""
    doc = json.loads((zones.ASSETS/"boosters/bell.json").read_text())
    ring, = doc["parts"]["bp-276"]["collision_shapes"]
    original, = json.loads((zones.ASSETS/"boosters/rest/booster-rest.json").read_text())["parts"]["bp-276"]["collision_shapes"]
    assert original["size"] == [2*ring["radius"], ring["height"], 2*ring["radius"]]
    assert doc["parts"]["bp-276"]["handling"] == lip.HANDLING["BP-276"]
    stock = [p["instance_id"] for p in doc["items"] if p["part_id"] == "BP-276" and p["location"] == "bin"]
    assert sorted(stock) == ["BP-276__001", "BP-276__002"]
    hall = work["parts_hall"]
    distances = {}
    for family, setback in lip.SETBACK.items():
        col = homes[family]
        kind = col["type"]
        levels = col.get("levels", hall["furniture"]["shelves"][kind])
        level = levels[col["families"].index(family)]
        width = col["x1"]-col["x0"] if col["face"] == "back" else col["z1"]-col["z0"]
        assert hall["furniture"]["forward"][family] == -setback
        rotation = hall["rotations"][family]
        up, back = leg_engine_storage.bearing(family, dict(rotation=rotation), doc)
        assert hall["rails"][family] == [up, round(back-setback, 4)]
        # The display mesh sits centred in depth on its lowest vertex.
        # Its aim point uses the local bounding box centre, then rotates.
        raw = {tuple(v) for tri in leg_engine_storage.triangles(family, doc) for v in tri}
        middle = [(min(axis)+max(axis))/2 for axis in zip(*raw)]
        target = []
        for axis, row in enumerate(zones.euler_basis(rotation)):
            values = [sum(a*b for a, b in zip(row, v)) for v in raw]
            shift = min(values) if axis == 1 else (min(values)+max(values))/2
            target.append(sum(a*b for a, b in zip(row, middle))-shift)
        target[2] -= setback
        eye = (0, 1.63-level, .30+(1.50 if col["face"] == "back" else base.AISLE["width"]/2))
        def at(depth):
            return [v+(w-v)*(eye[2]-depth)/(eye[2]-target[2]) for v, w in zip(eye, target)]
        x, y, _ = at(.30)
        assert abs(x) < width/2-.005 and .03 < y < 1.95-level, (family, x, y)
        if kind in ("P", "T"):
            assert at(.279)[1] > .45+.021, family  # clear of the keeper
        distances[family] = math.dist(eye, at(.30))
    assert max(distances.values()) < 2.35
    print(len(distances), "moved shelf centres, longest reach", max((d, f) for f, d in distances.items()))


def hull(x, z, yaw):
    # Convex plan of chassis, side control, four wheels, deck and rear ramp.
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    return [(x+c*a+s*b, z-s*a+c*b) for a, b in
            [(-.50, -1.8), (.50, -1.8), (.8, -1.3), (.8, 1.11),
             (.6, 1.8), (-.6, 1.8), (-.8, 1.11), (-.8, -1.3)]]


def separation(polygon, rect):
    """Signed lower bound on plan separation using normals of both polygons."""
    a, b, c, d = rect
    def axes():
        yield 1, 0
        yield 0, 1
        for (x, z), (l, m) in zip(polygon, polygon[1:]+polygon[:1]):
            h = math.hypot(x-l, z-m)
            yield (z-m)/h, (l-x)/h
    def sep(u, v):
        q = [u*x+v*z for x, z in polygon]
        return max(min(a*u, b*u)+min(c*v, d*v)-max(q), min(q)-max(a*u, b*u)-max(c*v, d*v))
    return max(sep(u, v) for u, v in axes())


TROLLEY = zones.rect(6.10, -2.60, .90, 1.30)


def trolley(units):
    # From the east handle, push west, turn the cart on the spot so the
    # player faces north, then push into aisle 5. Include walk_cart.gd's
    # .55 m stand-off and parts_trolley.gd's -.10 m handle offset.
    home, x, z, end = 8.15, 6.10, -.58, -2.60
    half, depth, behind, bar, person = .65, .45, 1.20, .10, .26
    turn = math.hypot(half, depth)
    hand = math.hypot(behind, bar)
    # Axis-aligned bounds of each continuous sweep, with the cart empty.
    cart = [(x-half, home+half, z-depth, z+depth),
            (x-turn, x+turn, z-turn, z+turn),
            (x-depth, x+depth, end-half, z+half)]
    pusher = [(x+behind, home+behind, z-bar, z-bar),
              (x, x+hand, z-bar, z+behind),
              (x+bar, x+bar, end+behind, z+behind)]
    for name, boxes, radius in (("Trolley", cart, 0), ("Pusher", pusher, person)):
        gap = min((zones.gap(sweep, q)-radius, k)
                  for k, unit in units.items() for q in unit.rects for sweep in boxes)
        print(name, gap)
        assert gap[0] > .01


def drive(work, units):
    # Folding the new cradles leaves the original stand in place. Compare
    # the two direct approaches from the south with the old table datum.
    old = zones.rect(7.87, 2.10, 1.724, 1.724)
    for name in ("cradle_rack", "heavy_part_rack"):
        d = min(zones.gap(old, r) for r in units[name].rects)
        print("Old table to", name, round(d, 3), "m, cradles folded or up")
    # The trolley rolls clear into the aisle before the turn. Engines on both
    # carts and the raised service bed stay west of the approach from parking.
    obstacles = [(k, q) for k, unit in units.items() if k != "mobile_platform" for q in unit.rects]
    obstacles += [("trolley", TROLLEY),
                  ("service bed and engines", (-1.6, 2.5, 14.9, 21.2))]
    x, _, z = work["mobile_platform"]["parking"]
    cross = 5.84-.63/math.tan(math.radians(12))
    corner = 2.-1.25/math.tan(math.radians(15))
    path = [(x, z, 0), (x, z, 90), (9.68, z, 90), (9.68, z, 0),
            (9.68, 5.84, 0), (9.68, 5.84, 12), (9.05, cross, 12), (9.05, cross, 0),
            (9.05, 2., 0), (9.05, 2., -15), (10.3, corner, -15), (10.3, corner, 0),
            (10.3, .30, 0), lip.TURNOVER_PARK, *lip.STOPS]
    tight = (math.inf,)
    for a, b in zip(path, path[1:]):
        angle = math.radians(a[2])
        dx, dz = b[0]-a[0], b[1]-a[1]
        assert abs(dx*math.cos(angle)-dz*math.sin(angle)) < 1e-6
        # Each segment is a straight drive or a stationary turn. Allow
        # half the greatest distance a corner travels between samples.
        travel = math.hypot(dx, dz)+2*math.radians(abs(a[2]-b[2]))
        steps = math.ceil(travel/.01)
        close = [(k, r) for k, r in obstacles if r[0] < max(a[0], b[0])+2.4 and
                 r[1] > min(a[0], b[0])-2.4 and r[2] < max(a[1], b[1])+2.4 and r[3] > min(a[1], b[1])-2.4]
        for i in range(steps+1):
            at = tuple(x+(y-x)*i/steps for x, y in zip(a, b))
            p = hull(*at)
            for k, r in close:
                if r[0]-2.4 < at[0] < r[1]+2.4 and r[2]-2.4 < at[1] < r[3]+2.4:
                    tight = min(tight, (separation(p, r)-travel/(2*steps), k, at))
    print("Platform", tight)
    assert tight[0] > .04


def bank(work, units):
    # To reach the shared drawer even after parking, slide the table stop
    # .50 m east. Walk south around the table to board at the east gate.
    cabinet = work["parts_hall"]["fasteners"]
    drawer, = [d for d in cabinet["drawers"] if d["family"] == "H-08025"]
    x = (cabinet["x0"]+cabinet["x1"])/2+drawer["x"]
    assert math.dist((x, 1.63, .3), (x, drawer["y"], cabinet["z1"])) < 2.35
    obstacles = [(k, q) for k, u in units.items() if k != "mobile_platform" for q in u.rects]
    obstacles += [("basket", zones.rect(7.5, .3, 3.6, 1.6)),
                  ("frame", zones.KEEP_CLEAR["lifting_frame"])]
    path = [(x, .30), (5.24, .30), (5.24, 3.39), (9.62, 3.39), (9.62, .30)]
    gap = (math.inf,)
    for a, b in zip(path, path[1:]):
        swept = (min(a[0], b[0])-.26, max(a[0], b[0])+.26, min(a[1], b[1])-.26, max(a[1], b[1])+.26)
        gap = min(gap, min((zones.gap(swept, q), k) for k, q in obstacles))
    print("Bank via south", gap)
    assert gap[0] > .04


def carries(doc, units, homes):
    # X east, yaw 0 looks south. Walk with the gripped box centred on the eye.
    blocks = [(key, r) for key, u in units.items() if key != "mobile_platform" for r in u.rects]
    blocks.append(("trolley", TROLLEY))
    for f in [*lip.HANDLING, "BP-276-left"]:
        left = f == "BP-276-left"
        f = f.removesuffix("-left")
        profile = lip.HANDLING[f]
        c = homes[f]
        yaw = {"west": -90, "east": 90, "back": 180}[c["face"]]
        size = doc["parts"][f.lower()]["collision_shapes"][0]["size"]
        width, height, depth = (size[0], size[2], size[1]) if "rotation_degrees" in profile else size
        reach = profile["distance"]+.65*max(0, width-.8, depth-.8)
        z = (c["z0"]+c["z1"])/2 if yaw != 180 else c["z1"]+1.5
        if f == "BP-266":
            z += .15  # aim from the mouth side, clear of the rear bay
        x = base.AISLE["cx"] if yaw != 180 else (c["x0"]+c["x1"])/2
        if f == "BP-276":
            yaw = -180  # turn toward the aisle centre
        assert 1.63+height/2 < block.CARRY_CLEAR
        gate = lip.STOPS[2 if left else 1 if f == "BP-276" else 0][0]+1.80
        path = [(x, z, yaw), (x, z, 0), (22.325, z, 0), (22.325, -8.55, 0),
                (21.72, -8.55, 0), (21.72, .07, 0),
                (21.72, .07, -90), (21.72, .37, -90), (12.2, .37, -90),
                (12.2, .30, -90), (gate+1.2, .30, -90)]
        def held(x, z, angle):
            s, c = math.sin(math.radians(angle)), math.cos(math.radians(angle))
            return zones.rect(x+reach*s, z+reach*c, width*abs(c)+depth*abs(s), width*abs(s)+depth*abs(c))
        tight = (math.inf,)
        for a, b in zip(path, path[1:]):
            boxes = [(min(a[0], b[0])-.26, max(a[0], b[0])+.26,
                      min(a[1], b[1])-.26, max(a[1], b[1])+.26)]
            if a[2] == b[2]:
                boxes.append(tuple(func(x, y) for func, x, y in
                                   zip((min, max, min, max), held(*a), held(*b))))
            else:
                allowance = math.radians(.5)*math.hypot(reach+depth/2, width/2)
                for angle in range(min(a[2], b[2]), max(a[2], b[2])+1):
                    boxes.append(tuple(q+sign*allowance for q, sign in
                                       zip(held(a[0], a[1], angle), (-1, 1, -1, 1))))
            for name, r in blocks:
                if r[1] < min(a[0], b[0])-2 or r[0] > max(a[0], b[0])+2:
                    continue
                tight = min(tight, (min(zones.gap(q, r) for q in boxes), name, a))
        # At the ramp, pitch up with the wide seal and hold above both
        # rails. The other five fit between them. The stationary deck is
        # down, gate open. Walk west until .40 m east of deck centre.
        aboard = gate-1.80+.40
        extension = reach+depth/2
        if f == "BP-266":
            angle = math.radians(48)
            mid = 1.63+reach*math.sin(angle)
            rail = mid-height/2*math.cos(angle)-depth/2-(.45+1.10)
            # Include the entire pitch change at the foot of the ramp.
            extension = math.hypot(reach+depth/2, height/2)
            assert 1.63-height/2-depth/2 > .45
            assert 1.63+extension+.45+.025 < block.CARRY_CLEAR
        else:
            # Front control cap projects .875 m ahead of the deck centre.
            rail = min(.53-width/2, .40+.875-extension)
        span = max(.26, width/2)
        crossing = (aboard-extension, gate+1.2+.26, .30-span, .30+span)
        side = min((zones.gap(crossing, r), name) for name, r in blocks)
        print(f, "ramp to deck mm", round(1000*min(rail, side[0])))
        assert min(rail, side[0]) > .04, (f, rail, side)
        length = sum(math.dist(a[:2], b[:2]) for a, b in zip(path, path[1:]))
        print(f, "to ramp approach %.2f m" % length, tight)
        assert tight[0] > .04


if __name__ == "__main__":
    doc = json.loads((zones.ASSETS/"boosters/rest/booster-rest.json").read_text())
    layout, hip = zones.load()
    homes = inventory(doc, layout["workshop"]["parts_hall"])
    pickups(layout["workshop"], homes)
    units = overlay(layout, hip)
    trolley(units)
    bank(layout["workshop"], units)
    carries(doc, units, homes)
    drive(layout["workshop"], units)
    bell_flights.flights(layout, units, doc)
