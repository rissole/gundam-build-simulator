"""BP13. Read-only sweeps for the active bell layout and exported turnover rig.

Run python3 -B design/game/workshop-upper-body/bell-interference.py.
Boxes are (x0, x1, y0, y1, z0, z1) in world metres. A positive separation is
a lower bound. Straight sweeps cover the same volume on the unretained return.
"""
import argparse
from collections import defaultdict
from hashlib import sha256
from struct import Struct
from copy import deepcopy
import importlib.util
import json
from math import atan2, ceil, cos, degrees, dist, hypot, inf, pi, radians, sin, sqrt, tan
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(HERE.parent/"rig-redesign"), str(ROOT/"game/workshop/tools")]
import bell as rig
import bell_crane
import bell_flights
import chest_racks
import bell_lip_storage as lip
import glb_io
from foot_sources import quat_matrix
import workshop_zones as zones


def script(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


study = script("placement", HERE/"bell-clearance.py")
drawing = script("drawing", rig.PARTS/"bell.py")
MARGIN = .001
ZERO = (0., 0., 0.)
plus = rig.plus
records = defaultdict(dict)


def neg(q):
    return tuple(-x for x in q)


def box(at, size):
    return tuple(c+s*d/2 for c, d in zip(at, size) for s in (-1, 1))


def span(points):
    return tuple(x for v in zip(*points) for x in (min(v), max(v)))


def move(q, a, b=None):
    if b is None:
        b = a
    return tuple(q[2*i+j]+f(a[i], b[i]) for i in range(3) for j, f in enumerate((min, max)))


def plan(rect, h, y=0):
    a, b, c, d = rect
    return a, b, y, h, c, d


def floor(q):
    return q[0], q[1], q[4], q[5]


def rotate(q, basis):
    return span(rig.kit._mv(basis, (x, y, z)) for x in q[:2] for y in q[2:4] for z in q[4:])


def record(task, item, obstacle, distance, where):
    if distance < records[task].get(obstacle, (inf,))[0]:
        records[task][obstacle] = distance, item, tuple(round(v, 4) for v in where)


def sweep(task, shapes, scene, path, broad=True):
    # The top rope tracks the head in plan but always ends at 23 m.
    for a, b in zip(path, path[1:]):
        for item, shape in shapes:
            x0, x1, y0, y1, z0, z1 = move(shape, a, b)
            if item.endswith("top rope"):
                y1 = 23.
            for name, (l, r, bottom, top, near, far) in scene:
                if broad and (l-x1 > 1 or x0-r > 1 or near-z1 > 1 or z0-far > 1):
                    continue
                gap = max(l-x1, x0-r, bottom-y1, y0-top, near-z1, z0-far)-MARGIN
                if gap < records[task].get(name, (inf,))[0]:
                    record(task, item, name, gap, a)


def game_scene(layout, hip):
    work = layout["workshop"]
    # Check the generated rack before replacing it with the study's copy.
    def rack():
        return {s["id"]: span(zones.world_box(s, work["groups"])) for s in work["solids"]
                if s["solid"] and s["id"].startswith("bell_")}
    before = rack()
    units = study.overlay(layout, hip)
    after = rack()
    assert before.keys() == after.keys() and all(dist(before[k], after[k]) < 1e-6 for k in before)
    assert json.loads((zones.ASSETS/"boosters/bell.json").read_text())["table"] == lip.TURN
    # Replace the proxies with actual solids. Retain the empty foot rack,
    # both gantry positions, the full lift shafts and the reserved frame.
    del units["mobile_platform"]
    del units["chamber_bed"]
    for name in ("bell_table", "bell_rack"):
        del units[name]
    scene = [(name, plan(q, high, low)) for name, q, low, high in bell_flights.scenery(work, units)
             if name not in ("service bed and carts", "gantry")]
    # The gantry bands cover a moving wing, not a solid present throughout
    # the flight. Use both stationary positions (workshop_access.frames_at).
    # Keep the rear fold allowance. The front must not move past a cable.
    for opened in (False, True):
        groups = deepcopy(work["groups"])
        for g in groups.values():
            sign = 1 if g.get("side") == "left" else -1
            if g.get("joint") == "wing" and opened:
                g["rotation_degrees"][1] += sign*90
            if g.get("joint") == "finger" and not opened:
                g["position"][2] += sign*g["extension"]
            if g.get("joint") == "gate" and not opened:
                g["position"][0] += g["stow_x"]
        for s in work["solids"]:
            if s["solid"] and s["parent"] and s["parent"] not in ("crane_bridge", "crane_trolley"):
                scene.append((s["id"], span(zones.world_box(s, groups))))
    for band in work["access"]["lower_swing_bands"][2:]:
        scene.append(("rear gantry", span((band["position"], plus(band["position"], band["size"])))))
    scene.append(("hand trolley", plan(study.TROLLEY, 1.81)))
    for i, (key, dz) in enumerate((("engine_bed", 0), ("engine_cart", -2.65), ("engine_cart", 0))):
        data = work[key]
        at = plus(data["origin"], (0, 0, dz))
        for q in data["solids"]+data.get("pads", [])+data.get("rests", []):
            scene.append((key+str(i), move(q, at)))
        if i:
            # engine_cart.gd lane width, height and depth per occupied cart.
            scene.append(("engine"+str(i), move(box((0, 1.45, 0), (1.9, 2.85, 1.5)), at)))
    for stand in work["parts_hall"]["stands"]:
        scene.append((stand["id"], plan(zones.rect(stand["x"], stand["z"], stand["w"], stand["d"]), 2.15)))
    return scene


def models(name):
    data, _ = glb_io.read(zones.ASSETS/(name+".glb"))
    nodes = {n["name"]: n for n in data["nodes"]}

    def bounds(name):
        mesh = data["meshes"][nodes[name]["mesh"]]
        return span(data["accessors"][p["attributes"]["POSITION"]][key]
                    for p in mesh["primitives"] for key in ("min", "max"))
    return nodes, bounds


hook, mesh = models("crane-hook-platform")


def deck(ride):
    # crane_ride.gd _shape_at, _deck_transform and _configure_route.
    x, _, z = ride["side"]
    yaw = zones.euler_basis([0, degrees(atan2(-z, x)), 0])
    offset, height = ride["offset"], ride["deck_y"]
    top = ride.get("hook_above", .73)
    for name, node in hook.items():
        if not name.startswith("Collision_"):
            continue
        p = node["translation"]
        size = node["scale"].copy()
        if name != "Collision_HookBlock":
            p = plus(p, (offset-2.8, height+1.2, 0))
        else:
            p = plus(p, (0, top, 0))
        if name == "Collision_Floor":
            p = plus(p, (0, (size[1]-.03)/2, 0))
            size[1] = .03
        yield name, rotate(box(p, size), yaw)
    head_x = offset-.75-(mesh("FrontDrop")[1]-mesh("FrontDrop")[0])/2
    y = hook["Header"]["translation"][1]+top
    arm = move(mesh("Arm"), plus(hook["Arm"]["translation"], (0, top, 0)))
    yield "arm", rotate((arm[0], head_x, *arm[2:]), yaw)
    yield "hanger", rotate(move(mesh("Header"), (head_x, y, 0)), yaw)
    for name in ("FrontDrop", "BackDrop"):
        drop = move(mesh(name), plus(hook[name]["translation"], (head_x, y, 0)))
        yield name, rotate((*drop[:2], height+mesh("Floor")[2], y, *drop[4:]), yaw)
    # Enclose all seven standing spots at nominal standing height.
    yield "rider", rotate(box((offset, height+.87, 0), (1.12, 1.74, 1.12)), yaw)


def rigging(spec, ride, rotation):
    basis = zones.euler_basis(rotation)
    points = [rig.kit._mv(basis, p) for p in spec["magnetic_points"].values()]
    center = [sum(axis)/len(points) for axis in zip(*points)]
    center[1] = max(v[1] for v in points)+spec["rig_clearance"]
    center = list(plus(center, rig.kit._mv(basis, spec.get("rig_center_offset", ZERO))))
    center[1] = max(center[1], spec.get("rig_min_height", 0))
    anchors = spec.get("spreader_points", [(x, 0, z) for x, _, z in points])
    x0, x1, _, _, z0, z1 = span(anchors)
    bar = box(ZERO, (x1-x0+.28, .18, z1-z0+.34))
    empty = list(deck(ride))+[("bar", bar), ("top rope", box(ZERO, (.035, 0, .035)))]
    attached = [(name, move(q, center)) for name, q in empty]
    norm = rig.kit._mv(basis, spec.get("magnetic_normal", ZERO))
    for point, anchor in zip(points, anchors):
        magnet = plus(point, [v*.045 for v in norm])
        end = plus(point, [v*.09 for v in norm])
        attached.append(("magnet", box(magnet, (.12, .09, .12))))
        # A rotated 25 mm square rope section projects at most 35.36 mm.
        attached.append(("rope", move(box(ZERO, (.036,)*3), end, plus(center, anchor))))
    return tuple(center), empty, attached


def boarding(park, ride, target):
    x, _, z = park
    ox, _, oz = ride["side"]
    beam = plus((x, 0, z), ride["boarding_offset"])
    start = plus(beam, (-ox*ride["offset"], -ride["deck_y"], -oz*ride["offset"]))
    # Empty approach in tests/kit/crane_ride_check.gd. Split the first
    # diagonal into boxes that each contain the entire segment.
    rise = (start[0], 7.5, start[2])
    corner = (lip.TURN[0], 7.5, lip.TURN[2])
    diagonal = [tuple(x+(y-x)*i/100 for x,y in zip(rise, corner)) for i in range(101)]
    return [start, *diagonal, (-1.35, 7.5, corner[2]), (-1.35, 7.5, target[2]),
            (target[0], 7.5, target[2]), target]


def stock():
    for unit, row in lip.PADS.items():
        for family, pad in row.items():
            uid = f"{family}__{unit:03d}"
            src = rig.SEATS[uid]
            # Registered part pose followed by the table half turn.
            tris = rig.placed(src, str(ROOT/rig.REG["models"][src["model"]]))
            q = span((x, -y, -z) for tri in tris for x, y, z in tri)
            at = plus(pad, (0, -q[2], 0))
            yield (unit, family), (uid, move(q, at))


def flights(layout, scene, pads, waiting):
    crane = layout["crane"]
    for (unit, family), (uid, shape) in list(pads.items()):
        del pads[unit, family]
        task = bell_crane.TASK[uid]
        spec = crane["tasks"][task]
        assert spec["source_support"] == bell_crane.RACK[uid]
        assert spec["owner"] == bell_crane.BELLS[unit]
        assert all(spec[k] == v for k, v in bell_crane.geometry(uid, rig.SEATS).items()), uid
        start = spec["source_pose"]["position"]
        end = spec["receiver_pose"]["position"]
        route = spec["route_positions"]
        ride = crane["ride"]["routes"][task]
        assert all(ride[k] == v for k, v in lip.rider(unit, family).items())
        center, empty, loaded = rigging(spec, ride, spec["source_pose"]["rotation_degrees"])
        loaded.append(("load", move(shape, neg(start))))
        obstacles = scene+list(pads.values())+waiting[:unit-1]
        # At b1/b2 the platform can be at parking or the previous cradle.
        # At b7 it must be down and empty at the turntable.
        mp = layout["workshop"]["mobile_platform"]
        if unit == 1 and family != "BP-267":
            a, _, b = mp["parking"]
            location = zones.rect(a, b, *mp["size"])
        else:
            a, b, _ = lip.STOPS[int(family != "BP-267")]
            location = zones.rect(a, b, *reversed(mp["size"]))
        obstacles.append(("basket", plan(location, mp["heights"][0]+1.10)))
        path = boarding(layout["workshop"]["crane"]["park"], ride, plus(start, center))
        sweep(uid+" empty", empty, obstacles+[(uid, shape)], path)
        rest = lip.rest(family, unit)
        # Only the underside bears on its own pad. Include that pad again
        # after lift-off. The final table contacts are checked on the meshes.
        sweep(uid, loaded, [(n, q) for n, q in obstacles if n != rest], route[:2])
        sweep(uid, loaded, obstacles, route[1:])
        # Empty vertical withdrawal with the newly placed ring in the scene.
        target = plus(end, center)
        sweep(uid+" clear", empty, obstacles+[(uid, move(shape, plus(end, neg(start))))],
              [target, plus(target, (0, 2.2, 0))])


def radial(poly, x=0., y=0.):
    # Distance from the given centre to the projection of a clipped face.
    nearest, signs = inf, []
    for a, b in zip(poly, poly[1:]+poly[:1]):
        u, v = a[0]-x, a[1]-y
        dx, dy = b[0]-a[0], b[1]-a[1]
        scale = dx*dx+dy*dy
        t = min(1, max(0, -(u*dx+v*dy)/scale)) if scale else 0
        nearest = min(nearest, hypot(u+t*dx, v+t*dy))
        signs.append(u*dy-v*dx)
    if min(signs) > 0 or max(signs) < 0:
        return 0.
    return nearest


def guide_holes(build):
    # Clip to the actual tube insertion depth, including the end of the
    # seal. The axis offsets come from the drilling pattern, not a mesh fit.
    # A vertical motion sweeps disks of the measured radii inside the holes.
    axes = [drawing.pol(30*j+a, r)[:2] for j in range(12) for a, r, _ in drawing.foot]
    tubes = [0.]*len(axes)
    guides = {f: [inf]*len(axes) for f in ("BP-266", "BP-267")}
    throat, tongue = inf, 0.
    for uid, faces in rig.scene(build, {"BP-259", "BP-262", *guides}):
        family = rig.SEATS[uid]["family"]
        for face in faces:
            corners = [(x, -z, -y) for x, y, z in face]
            if max(v[2] for v in corners) < 1.34499:
                continue
            if family == "BP-259":
                tongue = max(tongue, max((hypot(x, z) for x, z, _ in rig.slab(corners, 2, 1.34749, 2)), default=0.))
                continue
            if family == "BP-267":
                throat = min(throat, radial(corners))
            if family == "BP-262":
                # Discard the bearing flange and keep the full swept end.
                poly = rig.slab(corners, 2, 1.345005, 2)
                for x, z, _ in poly:
                    i = min(range(len(axes)), key=lambda j: dist((x, z), axes[j]))
                    tubes[i] = max(tubes[i], dist((x, z), axes[i]))
                continue
            poly = rig.slab(corners, 2, 1.34499, 1.38501)
            if not poly:
                continue
            x0, x1, z0, z1, _, _ = span(poly)
            for i, (x, z) in enumerate(axes):
                if x0-.012 < x < x1+.012 and z0-.012 < z < z1+.012:
                    guides[family][i] = min(guides[family][i], radial(poly, x, z))
    assert len(axes) == 72 and min(tubes) > .006 and tongue > .75
    for family, clear in guides.items():
        assert max(clear) < .012
        for i, ((x, z), hole, tip) in enumerate(zip(axes, clear, tubes)):
            record("b7 guides", family+f" hole {i+1}", family+" to tube", hole-tip, (x, z))
    record("b7 guides", "BP-267", "BP-259 tongue", throat-tongue, lip.TURN)


def convex(points):
    def side(ordered):
        result = []
        for p in ordered:
            while len(result) > 1:
                a, b = result[-2:]
                if (b[0]-a[0])*(p[1]-a[1]) > (b[1]-a[1])*(p[0]-a[0]):
                    break
                result.pop()
            result.append(p)
        return result[:-1]
    ordered = sorted(set(points))
    return side(ordered)+side(reversed(ordered))


def platform(mp):
    # mobile_work_platform.gd. The scissors stay inside the deck plan.
    # Count the rear gate in both states and the visible side control cap.
    nodes, mesh_bounds = models("mobile-platform")
    width, length = mp["size"]
    dx, dz = (v/2 for v in mp["deck_size"])
    base = [(s*x, z) for s in (-1, 1) for x, z in
            [(.5, -length/2), (width/2, -dz-.2), (width/2, dz), (dx, length/2)]]
    for name, data in nodes.items():
        if name.startswith("Wheel_"):
            q = box(data["translation"], (.22, .26, .30))
            base.extend((x, z) for x in q[:2] for z in q[4:])
    base.extend((x, z) for x in (.64, .808) for z in (.93, 1.17))
    cage = [(sx*dx, sz*dz) for sx in (-1, 1) for sz in (-1, 1)]
    key = move(mesh_bounds("Operate"), nodes["Operate"]["translation"])
    cage.extend((x, z) for x in key[:2] for z in key[4:])
    # A player at the centre operating the deck, radius .26, height 1.70.
    return [(convex(base), 0, .96, "chassis"), (convex(cage), mp["heights"][0]-.12,
            mp["heights"][0]+1.10, "basket"), ([(x, z) for x, z in
            ((-.26,-.26),(.26,-.26),(.26,.26),(-.26,.26))], mp["heights"][0],
            mp["heights"][0]+1.74, "operator")]


def mobile(mp, scene):
    scene = scene+[("cradles", plan(lip.CRADLES, 2.62)),
                   ("bell", plan(zones.rect(lip.TURN[0], lip.TURN[2], 1.724, 1.724), 1.826))]
    body = platform(mp)
    x, _, z = mp["parking"]
    cross = 5.84-.63/tan(radians(12))
    corner = 2.-1.25/tan(radians(15))
    path = [(x, z, 0), (x, z, 90), (9.68, z, 90), (9.68, z, 0),
            (9.68, 5.84, 0), (9.68, 5.84, 12), (9.05, cross, 12), (9.05, cross, 0),
            (9.05, 2., 0), (9.05, 2., -15), (10.3, corner, -15), (10.3, corner, 0),
            (10.3, .30, 0), lip.TURNOVER_PARK, *lip.STOPS]
    # Straight translation sweeps a convex hull exactly. On a turn subtract
    # half of each corner's maximum travel between samples. Include a full
    # stop on every corner. Reversing requires the same space and time.
    elapsed = 0.
    for a, b in zip(path, path[1:]):
        move_by = dist(a[:2], b[:2])
        turn_by = radians(abs(a[2]-b[2]))
        assert not (move_by and turn_by)
        assert abs((b[0]-a[0])*cos(radians(a[2]))-(b[1]-a[1])*sin(radians(a[2]))) < 1e-6
        speed, accel, brake = (pi/3, 4*pi/3, 2*pi) if turn_by else (mp["speed"], 2.4, 4.)
        stroke = move_by+turn_by
        ramp = .5/accel+.5/brake
        peak = min(speed, sqrt(stroke/ramp))
        elapsed += stroke/peak+peak*ramp
        for polygon, bottom, top, name in body:
            radius = max(hypot(*p) for p in polygon)
            count = ceil(turn_by*radius/.01) if turn_by else 1
            close = [(k, floor(q)) for k, q in scene if q[3] > bottom-MARGIN and q[2] < top+MARGIN and
                     q[0] < max(a[0], b[0])+radius+1 and q[1] > min(a[0], b[0])-radius-1 and
                     q[4] < max(a[1], b[1])+radius+1 and q[5] > min(a[1], b[1])-radius-1]
            for i in range(count+1):
                at = tuple(m+(n-m)*i/count for m, n in zip(a, b))
                c, s = cos(radians(at[2])), sin(radians(at[2]))
                p = [(at[0]+c*u+s*v, at[1]-s*u+c*v) for u,v in polygon]
                if move_by:
                    if i:
                        break
                    p = convex(p+[(x+b[0]-a[0], z+b[1]-a[1]) for x, z in p])
                for key, q in close:
                    gap = study.separation(p, q)-radius*turn_by/(2*count)-MARGIN
                    record("platform "+name, name, key, gap, at)
    # Raise to full height and lower at all three working stops.
    for x, z, yaw in lip.STOPS:
        low, high = mp["heights"]
        cage = box(ZERO, (mp["deck_size"][1], 0, mp["deck_size"][0]))
        sweep("raise basket", [("cage + operator", (*cage[:2], low-.12, high+1.74, *cage[4:]))],
              scene, [(x, 0, z)]*2)
    print(f"Drive to far stop and back {2*elapsed:.2f} s at nominal acceleration and braking")


def earlier(crane, stock_scene):
    defs = json.loads((zones.ASSETS/"robot-definitions.json").read_text())["assemblies"]
    pieces = json.loads((zones.ASSETS/"robot-content.json").read_text())["sources"]
    parts = {}
    for filename in ("chest/chest-parts.json", "boosters/thrust.json"):
        parts.update(json.loads((zones.ASSETS/filename).read_text())["parts"])
    families = {k: family for family, keys in chest_racks.TRIPS.items() for k in keys}
    total = 0
    for key, spec in crane["tasks"].items():
        if key.startswith("bell_") or (spec["source_pose"]["position"][2] < 27 and key != "backpack"):
            continue
        total += 1
        task = key if key in ("spine_foot","left_pauldron","right_pauldron","backpack_store","backpack") else "other rear"
        rotation = spec["source_pose"]["rotation_degrees"]
        ride = crane["ride"]["routes"][key]
        center, empty, attached = rigging(spec, ride, rotation)
        if spec.get("rig_adapter") == "engine_head":
            hanger = spec["hanger"]
            assert hanger["kind"] == "plate"
            pivot = rig.kit._mv(zones.euler_basis(rotation), hanger["pivot"])
            center = plus(pivot, (0, hanger["above"], 0))
            # engine_head.gd bridge and chuck plus vertical drops.
            attached = [(n, move(q, center)) for n,q in empty]
            attached.append(("plate head", move(box((0, 1.3, 0), (.60, 2.60, .44)), pivot)))
        elif "dock_fork" in spec:
            # Include the fork spanning both attachments.
            points = [rig.kit._mv(zones.euler_basis(rotation), plus(p, (0, 0, h)))
                      for p in spec["magnetic_points"].values() for h in (0, spec["dock_fork"])]
            q = span(points)
            attached.append(("fork", tuple(x+(-.08 if i%2==0 else .08) for i,x in enumerate(q))))
        if spec["load_uid"] in ("backpack", "left_pauldron", "right_pauldron"):
            for uid in defs[spec["load_uid"]]["context_sources"]:
                p = pieces[uid]
                for shape in p["motion_shapes"]:
                    q = span(shape["points"]) if "points" in shape else box(shape["position"], shape["size"])
                    attached.append((uid, move(rotate(q, zones.euler_basis(p["rotation_degrees"])), p["position"])))
        else:
            family = families.get(key, spec["load_uid"].split("__")[0])
            if "socket_half" in key:
                family = "CH-841"
            if key.startswith("flange_"):
                family = "BP-201"
            for shape in parts[family.lower()]["collision_shapes"]:
                size = shape.get("size")
                if shape["type"] == "ring":
                    width = 2*max(shape["radius"], shape["far"])
                    size = width, shape["height"], width
                q = box(shape["position"], size)
                attached.append((family, rotate(q, zones.euler_basis(rotation))))
        path = spec["route_positions"]
        if rotation != spec["receiver_pose"]["rotation_degrees"]:
            # All changes are pure yaw. The rider and bar keep their
            # authored side while the lifting centre moves about the load.
            assert rotation[::2] == spec["receiver_pose"]["rotation_degrees"][::2]
            swing = hypot(center[0], center[2])
            turning = []
            for name, q in attached[len(empty):]:
                r = hypot(max(abs(q[0]), abs(q[1])), max(abs(q[4]), abs(q[5])))
                if name in ("rope", "magnet", "plate head"):
                    reach = max((hypot(x,z) for x,_,z in spec.get("spreader_points", [])), default=0)
                    r = max(r, swing+reach)+.085
                turning.append((name, (-r, r, q[2], q[3], -r, r)))
            drift = (swing, center[1], swing)
            attached = turning+[(name, move(q, (-swing, center[1], -swing), drift)) for name,q in empty]
        sweep(task, [(key+" "+n, q) for n,q in attached], stock_scene, path, broad=False)
        if spec["load_uid"] in ("backpack", "left_pauldron", "right_pauldron"):
            sweep(task+" over bed", attached, [("occupied bed", plan(lip.CRADLES, 2.62))], path, broad=False)
    print(f"{total} earlier and compact trips against full skid")


def axial_bounds(cloud, axis):
    # Exact projection of every mesh vertex revolved through a full turn.
    return tuple(f(h*c+sign*r*sqrt(max(0, 1-c*c)) for r,h in cloud)
                 for c in axis for f, sign in ((min,-1), (max,1)))


def vectors(data, blob, index, fmt):
    a = data["accessors"][index]
    view = data["bufferViews"][a["bufferView"]]
    start = view.get("byteOffset", 0)+a.get("byteOffset", 0)
    row = Struct("<"+fmt)
    step = view.get("byteStride", row.size)
    return [row.unpack_from(blob, start+i*step) for i in range(a["count"])]


class Attachment:
    """Read the export, including each nested joint in its local rest basis."""
    def __init__(self, folder):
        meta = folder/"manifest.json"
        self.data = json.loads(meta.read_bytes())
        model = folder/self.data["asset"]
        self.inputs = [(p, sha256(p.read_bytes()).hexdigest()) for p in (model, meta)]
        print("Turnover SHA256", *[h for p, h in self.inputs])
        data, blob = glb_io.read(model)
        self.nodes = {n["name"]: n for n in data["nodes"]}
        self.channels = self.data["nodes"]
        assert self.nodes.keys() == self.channels.keys()
        self.geometry = {}
        for name, node in self.nodes.items():
            assert not {"matrix", "scale"} & node.keys(), name
            m = self.channels[name]
            assert dist(node.get("translation", ZERO), m["local_position"]) < 1e-6, name
            assert dist(node.get("rotation", (0,0,0,1)), m["local_xyzw"]) < 1e-6, name
            for i in node.get("children", []):
                assert self.channels[data["nodes"][i]["name"]]["parent"] == name
            if "mesh" not in node:
                continue
            points, faces = [], []
            for primitive in data["meshes"][node["mesh"]]["primitives"]:
                i = primitive["indices"]
                idx = vectors(data, blob, i, {5121:"B", 5123:"H", 5125:"I"}[data["accessors"][i]["componentType"]])
                start = len(points)
                faces.extend(tuple(v[0]+start for v in idx[j:j+3]) for j in range(0,len(idx),3))
                points.extend(vectors(data, blob, primitive["attributes"]["POSITION"], "fff"))
            assert len(faces) == m["triangles"]
            self.geometry[name] = points, faces

    def pose(self, angles, closed=0, axis=None):
        yaw, rake, roll = angles
        rotation = {"Roll": roll, "Slew": yaw, "Rake": rake,
                    "Sector": (roll-180)/2, "Pinion": -3*yaw}
        transform = {}

        def frame(name):
            if not name:
                return rig.kit.I3, ZERO
            if name in transform:
                return transform[name]
            channel = self.channels[name]
            outer, origin = frame(channel["parent"])
            node = self.nodes[name]
            basis = rig.kit._mm(outer, quat_matrix(node.get("rotation", (0,0,0,1))))
            at = plus(origin, rig.kit._mv(outer, node.get("translation", ZERO)))
            if motion := channel.get("motion"):
                axis = motion["axis_local"]
                if motion["type"] == "metres":
                    if closed >= motion["order"]:
                        offset = [x*motion["travel"] for x in axis]
                        at = plus(at, rig.kit._mv(basis, offset))
                else:
                    basis = rig.kit._mm(basis, rig.kit.turned(ZERO, axis, rotation[name])[0])
            transform[name] = basis, at
            return basis, at

        points = {}
        if axis is not None:
            assert dist(rig.kit._mv(frame("Roll")[0], (0,1,0)), axis) < 1e-6
        for name, (vertices, _) in self.geometry.items():
            basis, at = frame(name)
            points[name] = [plus(at, rig.kit._mv(basis, v)) for v in vertices]
        return points, {name:frame(name)[1] for name in self.nodes}

    def faces(self, name, points):
        for triangle in self.geometry[name][1]:
            yield tuple(points[name][i] for i in triangle)

    def envelopes(self, poses):
        # Jaw stages are pure translations. The convex box at the endpoints
        # encloses a triangle throughout approach, spread, locking and release.
        for name in self.geometry:
            clouds = [p[name] for p in poses]
            yield name, span(v for pts in clouds for v in pts)

    def sweep(self, task, poses, scene, path):
        # Whole-component bounds cross the hollow hoop and the open fork.
        # Refine only close passes to the boxes of individual swept faces.
        for name, bounds in self.envelopes(poses):
            faces = None
            for a, b in zip(path, path[1:]):
                moving = move(bounds, a, b)
                for key, q in scene:
                    gap = clearance(moving, q)
                    if gap > .2:
                        continue
                    if gap < .11:
                        if faces is None:
                            faces = [span(p[name][i] for p in poses for i in tri)
                                     for tri in self.geometry[name][1]]
                        obstacle = move(q, neg(a), neg(b))
                        gap = min(clearance(f, obstacle) for f in faces)
                    record(task, name, key, gap, a)


def clearance(q, r):
    return max(q[0]-r[1], r[0]-q[1], q[2]-r[3], r[2]-q[3], q[4]-r[5], r[4]-q[5])-MARGIN


def sees(eye, target, obstacles):
    """Clip an eye segment against each box on the crane deck."""
    for name, q in obstacles:
        if name == "rider":
            continue
        near, far = 0., 1.
        for i, (x, end) in enumerate(zip(eye, target)):
            lo, hi = q[2*i]-MARGIN, q[2*i+1]+MARGIN
            if x == end:
                if not lo <= x <= hi:
                    break
            else:
                a, b = sorted(((lo-x)/(end-x), (hi-x)/(end-x)))
                near, far = max(near, a), min(far, b)
                if near > far:
                    break
        else:
            raise AssertionError(("deck blocks view", name, target))


def sector_arc(verts, hub, angle):
    # In-plane extrema are either endpoints or intermediate quarter turns.
    for x,y,z in verts:
        dx, dy = x-hub[0], y-hub[1]
        r = hypot(dx,dy)
        stop = atan2(dy, dx)
        start = stop+radians(angle)
        for a in (start, stop, *(j*pi/2 for j in range(-4,3) if start < j*pi/2 < stop)):
            yield hub[0]+r*cos(a), hub[1]+r*sin(a), z


def column(attachment, points, name, x, z):
    for (a,y,b), (c,u,d), (e,v,f) in attachment.faces(name, points):
        k = (c-a)*(f-b)-(e-a)*(d-b)
        if abs(k) < 1e-10:
            continue
        s, t = ((x-a)*(f-b)-(z-b)*(e-a))/k, ((c-a)*(z-b)-(x-a)*(d-b))/k
        if min(s,t,1-s-t) >= -1e-8:
            yield y+s*(u-y)+t*(v-y)


def deck_surfaces():
    # Visible floor and the inclined control housing at the east rail,
    # in the attachment frame when the crane first reaches its pads.
    yaw = zones.euler_basis([0,-90,0])
    base = (2.60,.60,0)
    yield "floor skin", rotate(move(mesh("Floor"), base), yaw)
    panel = hook["ControlPanel"]
    origin = plus(base, panel["translation"])
    basis = quat_matrix(panel["rotation"])
    for name in ("ControlPanel","MagnetBox","Magnets","Operate","UpperGantry"):
        local = ZERO if name == "ControlPanel" else hook[name]["translation"]
        yield name, rotate(move(rotate(move(mesh(name), local), basis), origin), yaw)


def equipment(attachment, center, empty, dry, path):
    """Check both the approaching deck and its position through the full roll."""
    home = attachment.data["home_yaw_rake_roll_degrees"]
    poses = [attachment.pose(home, step)[0] for step in range(4)]
    points, nodes = attachment.pose(home)
    for i in range(4):
        assert dist(tuple(map(abs, nodes[f"Magnet_{i}"])), (.70,1.60,.35)) < 1e-6
    # The keeper and jaw translations are linear in each stage. Check all
    # their intermediate positions against the vertical deck sweep.
    deck_parts = [(k, move(q, center)) for k,q in empty if k!="top rope"]
    attachment.sweep("deck approach", poses, deck_parts, [ZERO, (0, -path, 0)])
    pins = [nodes[f"Hand_{n}"] for n in (1,2,3)]
    hub = nodes["Hub"]
    # Section through the centre of the vertical strut and its bridge seat.
    assert dist(nodes["Sector"], hub) < 1e-6
    seat = sorted(column(attachment, points, "Bridge", hub[0], 1.59))
    strut = sorted(column(attachment, points, "Hub", hub[0], 1.59))
    assert seat[0] < strut[0] <= seat[1] < strut[1]
    angles = attachment.data["target_yaw_rake_roll_degrees"]
    a = min(v[2] for v in angles.values())
    reach = 0.
    for eye in ((0.,2.23,2.30), (0.,2.25,2.30)):
        for i in range(93):
            R = rig.rz((a-180)*.5*i/92)
            for p in pins:
                hand = plus(hub, rig.kit._mv(R, plus(p, neg(hub))))
                reach = max(reach, dist(eye, hand))
                sees(eye, hand, deck_parts)
        sees(eye, (0,.8285,.85), deck_parts)
        for i in range(4):
            sees(eye, nodes[f"Lens_{i}"], deck_parts)
            magnet = nodes[f"Magnet_{i}"]
            if magnet[2] > 0:
                sees(eye, magnet, deck_parts)
    assert reach < 2.35
    print(f"Rider hub {tuple(round(x,4) for x in hub)}, strut seats {(seat[1]-strut[0])*1000:.1f} mm, "
          f"558 grip rays, throat, four lenses, "
          f"two near magnets clear of deck. Farthest hand {reach:.4f} m")
    # Exact radial envelopes about the stationary axes for the entire
    # manoeuvre. Loaded and open positions are both included.
    turning = []
    for name, q in attachment.envelopes(poses):
        verts = [p for phase in poses for p in phase[name]]
        if name in ("Sector", "Pins"):
            q = span(sector_arc(verts, hub, (a-180)*.5))
        elif name in ("Slew", "Pinion"):
            cx,_,cz = nodes[name]
            r = hypot(cx,cz)+max(hypot(x-cx,z-cz) for x,y,z in verts)
            q = (-r,r,*q[2:4],-r,r)
        elif name not in ("Hub", "Bridge"):
            r = max(hypot(*p) for p in verts)
            assert r < 1.34, (name, r)
            q = (-r,r)*3
        turning.append((name, q))
    # The bridge and hub remain fixed on the deck approach. Their exact
    # face boxes above are tighter than their complete bounding boxes.
    sweep("deck in turn", [(k,q) for k,q in turning if k not in ("Bridge","Hub")],
          deck_parts, [ZERO,ZERO])
    # The bell can only move transversely as its inclined axis sweeps
    # vertically out of the open collar. Measure the inscribed flats.
    fixed = {"Bridge","Hub","Pins","Sector","Pinion","Slew","Rake"}
    inner = points.keys()-fixed
    collar = min(radial([(x,z,y) for x,y,z in tri]) for k in inner
                 for tri in attachment.faces(k, points))
    floor_depth = max(y for k in inner for x,y,z in points[k])
    for side, key in ((1, "Right"), (-1,"Left")):
        orientation = rig.kit._mm(rig.kit.BOOSTER[side][0],
                           rig.kit._mm(rig.rz(0 if side == 1 else 202.5), rig.kit.BELL[1][0]))
        axis = rig.world(rig.kit._mv(orientation, rig.AXIS))
        slope = hypot(axis[0],axis[2])/axis[1]
        need = max(r+max(0,h+floor_depth)*slope for r,h in dry)
        record(key+" withdrawal", "open collar flats", "dry bell", collar-need, ZERO)
        # The non-rolling forks withdraw vertically. Bound their XZ distance
        # from the inclined load at every height below its highest point.
        placed, _ = attachment.pose(angles[key], axis=axis)
        tilt = hypot(axis[0],axis[2])
        top = max(h*axis[1]+r*tilt for r,h in dry)
        extent = max(r+abs(h)*tilt for r,h in dry)
        fork = min(radial([(x,z,y) for x,y,z in tri]) for k in fixed
                   for tri in attachment.faces(k, placed) if min(y for x,y,z in tri) <= top+MARGIN)
        record(key+" fork", "outer fork", "dry bell", fork-extent-MARGIN, ZERO)
    return poses, turning


def check_trip(layout, unit, pivot, axis, stops):
    """Check the actual hold and vertical approach using the drawing's keyed seat."""
    crane = layout["crane"]
    source = crane["tasks"][bell_crane.TASK[bell_crane.NECKS[unit]]]["receiver_pose"]
    planned = bell_crane.turnover_geometry(unit, source)
    spec = crane["tasks"][bell_crane.OVERS[unit]]
    assert all(spec[k] == v for k, v in planned.items())
    assert spec["source_support"] == bell_crane.TABLE and spec["receiver_support"] == bell_crane.BEDS[unit]
    assert spec["owner"] == spec["load_uid"] == bell_crane.BELLS[unit]
    assert spec["turn_degrees"] == stops
    path = spec["pivot_route"]
    for at, position, angles in zip(path, spec["route_positions"], spec["route_rotations"], strict=True):
        basis = zones.euler_basis(angles)
        assert dist(plus(position, rig.kit._mv(basis, spec["pivot_local"])), at) < 1e-6
    assert dist(rig.kit._mv(basis, (0,1,0)), axis) < 1e-6
    assert dist(path[-1], pivot) < 1e-6
    assert path[0] == [lip.TURN[0], .950, lip.TURN[2]]
    assert path[1] == path[2] == [path[0][0], 10., path[0][2]]
    assert path[3] == [path[-1][0], 10., path[0][2]]
    assert path[4][1] == 10. and all(p[::2] == path[-1][::2] for p in path[4:])
    assert path[-3][1]-path[-1][1] >= 2.2-1e-6
    return path


def operators(work, scene):
    """Walk from the lowered platform's east gate to the controls and back."""
    person = [("operator", box((0,.87,0), (.52,1.74,.52)))]
    mp = work["mobile_platform"]
    floor_scene = scene+[("raised bed", plan(lip.CRADLES,2.62))]
    for phase, stop in zip(("deploy","first lap","second lap"), (lip.TURNOVER_PARK,*lip.STOPS[1:])):
        x,z,yaw = stop
        assert yaw == 90
        gate = x+mp["size"][1]/2+.4
        obstacles = floor_scene+[("platform",plan(zones.rect(x,z,*reversed(mp["size"])),mp["heights"][0]+1.10))]
        if phase == "deploy":
            # Go round the ramp, then between the turntable and the empty foot rack.
            obstacles.append(("loaded table", plan(zones.rect(lip.TURN[0],lip.TURN[2],1.724,1.724),1.826)))
            walk = [(gate,z),(gate,1.65),(9.25,1.65),(9.25,3.43),(.40,3.43),(.40,3.48),(2.10,3.48)]
        else:
            # After turnover the drum is bare, 1.2 m across including its grips.
            obstacles.append(("turntable", plan(zones.rect(lip.TURN[0],lip.TURN[2],1.20,1.20),lip.TURN[1])))
            lane = max(5.45,gate)
            walk = [(gate,z),(lane,z),(lane,3.48),(x,3.48)]
        sweep(phase+" walk", person, obstacles, [(a,0,b) for a,b in walk])
    # Check both ends of the palm rise and linked crossbar stroke.
    bed = ROOT/"models/rigs/bell-bed"
    manifest = json.loads((bed/"manifest.json").read_bytes())
    assert (bed/manifest["asset"]).read_bytes() == (zones.ASSETS/"rig-kit"/manifest["asset"]).read_bytes()
    nodes = manifest["nodes"]
    for hand, motion, state, stand in (("RiseHand","Lift","park",.40),("PullHand","Crossbar","collapse",2.10)):
        eye = (stand,1.63,3.48)
        end = nodes[hand]["glb_origin"]
        start = plus(end,nodes[motion]["translate"][state])
        for x,y,z in (start,end):
            target = (x,max(.005,y),z)
            assert dist(eye,target) < 2.35
            sees(eye, target, scene)


def seal_access(layout, unit):
    """Check the near side of the open groove from a standing position over the rail."""
    doc = json.loads((zones.ASSETS/"boosters/bell.json").read_text())
    bell = doc["assemblies"][bell_crane.BELLS[unit]]
    seal, = [slot for slot in bell["slots"].values() if slot["accepts"] == "bp-276"]
    offset = plus(doc["sources"][seal["pose_source"]]["position"],
                  neg(doc["sources"][bell["frame_source"]]["position"]))
    seat = layout["crane"]["tasks"][bell_crane.OVERS[unit]]["receiver_pose"]
    basis = zones.euler_basis(seat["rotation_degrees"])
    target = plus(seat["position"],rig.kit._mv(basis,plus(offset,seal["target_offset"])))
    raised = plus(target,rig.kit._mv(basis,seal["approach"]["start"]))
    mp = layout["workshop"]["mobile_platform"]
    deck = 1.4
    assert mp["heights"][0] < deck < mp["heights"][1]
    x,z,_ = lip.STOPS[unit]
    eye = (x,deck+1.63,z)
    rail = z+mp["deck_size"][0]/2
    gap = min(eye[1]+(at[1]-eye[1])*(rail-z)/(at[2]-z)-deck-1.10 for at in (target,raised))
    reach = max(dist(eye,at) for at in (target,raised))
    assert reach < 2.35 and gap > MARGIN
    print(f"Seal {unit} from deck {deck:.2f} m: reach {reach:.3f} m, sight above rail {gap*1000:.1f} mm")


def turnover(layout, build, scene, attachment):
    dry, sealed = set(), set()
    families = {rig.SEATS[uid]["family"] for page in build.values() for uid in page}
    for uid, mesh_faces in rig.scene(build, families):
        for x, y, z in {p for tri in mesh_faces for p in tri}:
            r = hypot(x, z)
            if not uid.startswith("BP-276"):
                dry.add((r, y+.655))
            sealed.add((r, y+1.53+(.006 if uid.startswith("BP-276") else 0)))
    assert max(hypot(*p) for p in dry) < 1.34
    rig.withdrawal(build)
    x, _, z = lip.TURN
    home = (x, .950, z)
    high = (x, 10., z)
    work = layout["workshop"]
    px, pz, yaw = lip.TURNOVER_PARK
    mp = work["mobile_platform"]
    assert yaw == 90
    obstacles = scene+[("parked platform", plan(zones.rect(px,pz,*reversed(mp["size"])), mp["heights"][0]+1.10)),
                       ("saddle bases", plan(lip.CRADLES, .62, .48))]
    spec = layout["crane"]["tasks"][bell_crane.OVER]
    ride = layout["crane"]["ride"]["routes"][bell_crane.OVER]
    # The two attachments share hardware and rider position. Sweep only
    # once at the table after checking the two generated rig definitions.
    other = layout["crane"]["tasks"][bell_crane.OVERS[2]]
    assert all(other[k] == spec[k] for k in ("magnetic_points", "handle_points", "spreader_points",
                                             "rig_clearance", "source_pose", "park_position"))
    assert ride == layout["crane"]["ride"]["routes"][bell_crane.OVERS[2]]
    assert ride["side"] == [0,0,1] and ride["offset"] == 2.60 and ride["standing"] == [-.30,0]
    assert not ride["seat_holds"] and ride["pickup_capture"]["height"] >= 1.25
    center, empty, attached = rigging(spec, ride, ZERO)
    assert dist(center, (0,2.80,0)) < 1e-6 and abs(center[1]+ride["deck_y"]-.60) < 1e-6
    for name, q in deck_surfaces():
        empty.append((name, move(q, neg(center))))
        attached.append((name, q))
    bare = ("dry bell", axial_bounds(dry, (0,-1,0)))
    # The entire open attachment arrives with the hook. Check the ascent
    # from the teleporter, flight to the table and centred vertical guide.
    start = boarding(work["crane"]["park"], ride, plus(home, center))
    approach = [plus(p, neg(center)) for p in start[:102]]
    poses, turning = equipment(attachment, center, empty, dry, 7.5-home[1]-center[1])
    open_pose = poses[0]
    bottom = min(p[1] for cloud in open_pose.values() for p in cloud)
    assert approach[0][1]+bottom > 0
    assert bottom+1.25 > bare[1][3]+MARGIN
    # Height before radial alignment, then the narrowest open section of
    # every face descending past the bell after alignment.
    bore = min(radial([(x,z,y) for x,y,z in tri]) for name in open_pose
               for tri in attachment.faces(name, open_pose) if min(y for x,y,z in tri) <= bare[1][3]+MARGIN)
    record("centred pickup", "open rig", "dry bell", bore-max(r for r,h in dry)-MARGIN, home)
    table = ("table", plan(zones.rect(x,z,1.20,1.20),lip.TURN[1]))
    at_table = (bare[0], move(bare[1], home))
    approach_scene = obstacles+[table,at_table]
    # Before entering the guide, the rider can be anywhere inside the
    # capture circle. Enclose that circle in a square for the full height.
    radius = ride["pickup_capture"]["radius"]
    capture = [plus(home,(-radius,1.25,-radius)),
               plus(home,(radius,ride["pickup_capture"]["height"],radius))]
    attachment.sweep("open capture", [open_pose], approach_scene, capture)
    sweep("rider capture", attached, approach_scene, capture)
    attachment.sweep("empty approach", [open_pose], approach_scene, approach)
    sweep("rider approach", attached, approach_scene, approach+[home])
    attachment.sweep("empty descent", [open_pose], obstacles+[table], [approach[-1],home])
    waiting = []
    for side, label in ((1,"right"), (-1,"left")):
        mouth, pivot = rig.cradle(side, sealed)
        B = rig.kit.BOOSTER[side][0]
        T = rig.kit._mm(B, rig.kit._mm(rig.rz(0 if side == 1 else 202.5),
                         rig.kit._mm(rig.kit.BELL[1][0], rig.rz(-90))))
        axis = rig.world(rig.kit._mv(T, rig.AXIS))
        assert dist(plus(pivot, [-.875*v for v in axis]), mouth) < 1e-7
        above = (pivot[0], 10., pivot[2])
        # Any roll/slew/rake between the keyed frames is enclosed at y10.
        # The sphere is confined to the turn, the stiles use their real
        # rotated extents on either vertical leg. Reverse until retained.
        fixed = attached+turning+[("turn sphere", box(ZERO, (2.68,)*3))]
        crossed = [high, (pivot[0],10.,z), above]
        swept = obstacles+waiting
        if waiting:
            # Repeat the boarding flight, capture square and descent with
            # the proved first bell still on its right saddle.
            attachment.sweep("second approach", [open_pose], waiting, approach)
            attachment.sweep("second capture", [open_pose], waiting, capture)
            attachment.sweep("second descent", [open_pose], waiting, [approach[-1],home])
            sweep("second rider", attached, waiting, approach+[home], broad=False)
            sweep("second rider", attached, waiting, capture, broad=False)
        target = attachment.data["target_yaw_rake_roll_degrees"][label.title()]
        route = check_trip(layout, len(waiting)+1, pivot, axis, target)
        placed = [attachment.pose(target, i)[0] for i in range(4)]
        # Keep the empty collar above a person on the fully raised deck
        # before calling the platform back from the east.
        gap = 5.30+min(p[1] for vertices in placed[0].values() for p in vertices)-mp["heights"][1]-1.74
        record(label+" raised", "open rig", "raised operator", gap-MARGIN, pivot)
        attachment.sweep(label+" pickup", poses, swept, route[:2])
        attachment.sweep(label+" descent", placed, swept, route[4:])
        attachment.sweep(label+" empty", placed[:1], swept, route[:3:-1])
        sweep(label+" pickup", attached+[bare], swept, route[:2])
        sweep(label+" roll", fixed, swept, crossed, broad=False)
        sweep(label+" descent", attached+[("turned bell", axial_bounds(dry, axis))], swept, route[4:])
        # The empty frame keeps its inclination until above the seated
        # bell. BP5.withdrawal bounds its open bore against the load.
        sweep(label+" empty", attached, swept, route[:3:-1])
        seated = (label+" waiting", move(axial_bounds(sealed, axis), mouth))
        sweep(label+" sealed", [seated], swept, [ZERO,ZERO])
        waiting.append(seated)
        attachment.sweep(label+" home", [open_pose], obstacles+waiting, [high,home])
        sweep(label+" return", fixed, obstacles+waiting, crossed[::-1], broad=False)
        sweep(label+" home", attached, obstacles+waiting, [high,home])
    return waiting


def report():
    failed = False
    for task, results in records.items():
        close = sorted((gap, name, part, where) for name,(gap,part,where) in results.items())
        for i,(gap, name, part, where) in enumerate(close):
            if i and gap >= .1:
                break
            print(f"{task:20} {gap*1000:8.2f} mm  {part} / {name}  at {where}")
            failed |= gap <= 0
    if failed:
        raise SystemExit("Interference or unresolved bounding volume")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rig", type=Path, help="directory containing the exported turnover manifest and GLB")
    args = parser.parse_args()
    directory = args.rig or ROOT/"models/rigs/bell-turnover"
    attachment = Attachment(directory)
    layout, hip = zones.load()
    scene = game_scene(layout, hip)
    operators(layout["workshop"], scene)
    for unit in bell_crane.BELLS:
        seal_access(layout, unit)
    pads = dict(stock())
    earlier(layout["crane"], [(n,q) for n,q in scene if n.startswith("bell_")]+list(pads.values()))
    mobile(layout["workshop"]["mobile_platform"], scene)
    build = rig.inventory()
    guide_holes(build)
    waiting = turnover(layout, build, scene, attachment)
    flights(layout, scene, pads, waiting)
    assert all(sha256(p.read_bytes()).hexdigest() == h for p,h in attachment.inputs), "rig changed during sweep"
    report()
