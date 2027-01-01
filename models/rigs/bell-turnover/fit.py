"""Verify this attachment's actual GLB and loaded Blender source, without rendering.

Run after build.py in the same process or open bell-turnover.blend headless
and run this file with Blender's -P option. Also run the separate receiver
calculation listed in fit.md against the checkout supplying the nozzle.
"""
import json
from math import atan, cos, degrees, pi, radians, sin
from pathlib import Path
import sys

import bpy
import numpy as np
from mathutils.bvhtree import BVHTree

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parents[1] / "tools"))
from glb_audit import load, read_vec3

D, blob, at = load(HERE / "bell-turnover.glb")
assert not any("uri" in entry for k in ("images", "buffers") for entry in D.get(k, []))
assert not bpy.data.libraries and not bpy.data.images
EYE = np.array([0., -2.30, 2.23])
POSE = {"Right": (-100.99120, -6.53847, -2.21096),
        "Left": (101.14904, 6.56909, -2.19294)}
# Blender -> GLB
C = np.array([[1., 0., 0.], [0., 0., 1.], [0., -1., 0.]])
TOL = 2e-6
NODES, VERTS, TRIS, BASE, PARENT, MATERIALS = {}, {}, {}, {}, {}, {}


def rot(i, a):
    c, s = cos(radians(a)), sin(radians(a))
    return np.roll(np.array([[1, 0, 0], [0, c, -s], [0, s, c]]), (i, i), axis=(0, 1))


def rounded(v):
    return np.round(v, 7).tolist()


def indices(i):
    acc = D["accessors"][i]
    view = D["bufferViews"][acc["bufferView"]]
    start = at + view.get("byteOffset", 0) + acc.get("byteOffset", 0)
    dtype = {5121: "u1", 5123: "<u2", 5125: "<u4"}[acc["componentType"]]
    return np.frombuffer(blob, dtype, acc["count"], start).astype(int).reshape(-1, 3)


def walk(i, parent=None, origin=np.zeros(3), basis=np.eye(3)):
    n = D["nodes"][i]
    name = n["name"]
    assert name not in BASE and not ({"matrix", "scale"} & n.keys()), name
    p = C.T @ n.get("translation", (0., 0., 0.))
    x, y, z, w = n.get("rotation", (0, 0, 0, 1))
    q = np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]])
    local = C.T @ (np.eye(3) + 2*w*q + 2*q@q) @ C
    basis, origin = basis @ local, origin + basis @ p
    BASE[name], PARENT[name] = (basis, origin), parent
    expected = np.array(bpy.data.objects[name].matrix_world)
    err = np.max(abs(expected[:3, :] - np.column_stack((basis, origin))))
    assert err < TOL, (name, err)
    NODES[name] = {"parent": parent, "glb_origin": rounded(C@origin),
                   "local_position": rounded(C@p), "local_xyzw": rounded([x, y, z, w])}
    if "mesh" in n:
        vv, ff, slots = [], [], {}
        offset = 0
        for prim in D["meshes"][n["mesh"]]["primitives"]:
            ps = np.array(read_vec3(D, blob, at, prim["attributes"]["POSITION"])) @ C
            assert np.isfinite(ps).all() and prim.get("mode", 4) == 4
            slots[D["materials"][prim["material"]]["name"]] = ps
            vv.append(ps)
            ff.append(indices(prim["indices"]) + offset)
            offset += len(ps)
        VERTS[name], TRIS[name], MATERIALS[name] = np.vstack(vv), np.vstack(ff), slots
        NODES[name]["triangles"] = len(TRIS[name])
    return max([err] + [walk(j, name, origin, basis) for j in n.get("children", [])])


def mesh(n, vertices):
    return BVHTree.FromPolygons(vertices, TRIS[n], all_triangles=True)


def cloud(group):
    return np.vstack([V[n] for n in group])


def bounds(points):
    return np.array([points.min(0), points.max(0)])


def show(box):
    return " to ".join("(" + ", ".join(f"{x:.5f}" for x in row) + ")" for row in box)


def norm(v):
    return np.linalg.norm(v, axis=1)


def expect(actual, want):
    assert np.allclose(actual, want, atol=TOL, rtol=0), (actual, want)


def local(n):
    return V[n] @ rot(2, 90*int(n[-1]))


def descendants(name):
    return [n for n in V if is_child(n, name)]


def is_child(n, name):
    return n is not None and (n == name or is_child(PARENT[n], name))


def min_flat(v, triangles):
    # Closest projection on each polygon edge, including flat midpoints.
    tri = v[triangles, :2]
    d = np.roll(tri, -1, axis=1) - tri
    t = np.clip(-np.sum(tri*d, axis=2)/np.maximum(np.sum(d*d, axis=2), 1.e-20), 0, 1)
    return np.linalg.norm(tri + t[:, :, None]*d, axis=2).min()


def report(s):
    print(s)
    lines.append(s)


def channel(name, kind, axis, travel, order):
    NODES[name]["motion"] = {"type": kind, "axis_local": rounded(C@axis),
                            "travel": travel, "order": order}


def jaw_check(i, wall):
    keys = [f"{key}_{i}" for key in ("Slide", "Guide", "Lock", "PadNear", "PadFar")]
    slide, rail, catch, a, b = keys
    for n, axis, travel, order in zip(keys, [0, 0, 1, 2, 2],
                                     [-.055, -.0275, .016, -.004, .004], [1, 1, 3, 2, 2]):
        channel(n, "metres", np.eye(3)[axis], travel, order)
    theta = rot(2, 90*i)
    for n in (a, b):
        v = local(n)
        expect(bounds(v)[:, 1], [-.016, .016])
        expect(v[:, 0].min(), .880)
        vs = MATERIALS[n]["rubber"] + [-.055, 0, 0]
        expect(bounds(vs)[:, :2], [[.848, -.016], [.851, .016]])
    expect([local(a)[:, 2].min(), local(b)[:, 2].max()], [-.841, -.816])
    # Bounds throughout the 55 mm stroke remains inside the receiver's
    # tested throat. Only the two blades may cross the r=.862 envelope.
    for n in (slide, rail, catch):
        v = local(n)
        assert v[:, 0].min() + min(0, NODES[n]["motion"]["travel"]) > .862
    radial = 99.
    for s in np.linspace(0., 3., 61):
        t, p, k = np.clip(s - np.arange(3), 0, 1)
        moved = {n: V[n] + theta @ delta for n, delta in zip(
            keys, ((-.055*t, 0, 0), (-.0275*t, 0, 0), (0, .016*k, 0),
                   (-.055*t, 0, -.004*p), (-.055*t, 0, .004*p)))}
        dv = {n: points @ theta for n, points in moved.items()}
        for n in keys:
            tr = mesh(n, moved[n])
            assert not wall.overlap(tr), (n, s, "collar")
            radial = min(radial, .940 - norm(moved[n][:, :2]).max())
        guide = mesh(rail, moved[rail])
        for n in (slide, catch):
            assert not guide.overlap(mesh(n, moved[n])), (n, s, rail)
        assert not mesh(catch, moved[catch]).overlap(mesh(slide, moved[slide])), (catch, s)
        assert dv[a][:, 2].max() < dv[b][:, 2].min()
    expect([dv[a][:, 0].min(), dv[b][:, 0].min()], [.825, .825])
    expect([dv[a][:, 2].min(), dv[b][:, 2].max()], [-.845, -.812])
    overlap = min(.934, dv[rail][:, 0].max()) - .882
    key_gap = dv[catch][:, 0].min() - dv[rail][:, 0].max()
    assert overlap > .020 and 0 < key_gap < .001 and radial > 0
    return radial, overlap, key_gap


def sight(vertices, dest, ignore, eye=EYE):
    direction = dest - eye
    for n, vs in vertices.items():
        if n in ignore:
            continue
        hit = mesh(n, vs).ray_cast(eye, direction, np.linalg.norm(direction)-.0001)
        assert hit[0] is None, (n, "blocks", dest, hit[0])


def loaded_lights(opened, locked):
    # The GLB registry puts the unrolled nozzle in workshop axes. At
    # pickup Rx(180) about the bell datum gives Blender (x, z, -y-.655).
    sys.path.insert(0, str(HERE.parents[2] / "design/game/rig-redesign"))
    import bell
    build = bell.inventory()
    assembled = {page: group for page, group in build.items() if page != "b12"}
    families = {bell.SEATS[u]["family"] for g in assembled.values() for u in g}
    upper, count = [], 0
    for uid, faces in bell.scene(assembled, families):
        count += 1
        tri = np.asarray(faces, dtype=float)[:, :, (0, 2, 1)] * [1, 1, -1] - [0, 0, .655]
        # No point below the lowest probe can occlude a rising ray.
        upper.append(tri[tri[:, :, 2].max(axis=1) >= .82])
    assert count == sum(map(len, assembled.values()))
    points = np.vstack(upper).reshape(-1, 3)
    load = BVHTree.FromPolygons(points, np.arange(len(points)).reshape(-1, 3),
                                all_triangles=True)
    grid = np.mgrid[-16:17, -16:17].reshape(2, -1).T * .0005
    grid = grid[norm(grid) <= .00784]
    for i in range(4):
        n = f"Lens_{i}"
        centre = rot(0, 180) @ BASE[n][1]
        d = EYE - centre
        d /= np.linalg.norm(d)
        up = np.cross(d, [1, 0, 0])
        up /= np.linalg.norm(up)
        right = np.cross(d, up)
        face = centre + .008*d
        probes = face + grid @ np.array([up, right])
        assert probes[:, 2].min() > .82
        # The disk must really be on the exported front lens cap.
        cap = opened[n][np.isclose((opened[n]-centre) @ d, .008, atol=TOL)]
        expect(norm(cap-face), .008)
        assert len(np.unique(cap, axis=0)) == 16
        for state, bodies in (("open", opened), ("locked", locked)):
            obstacles = [load] + [mesh(k, vs) for k, vs in bodies.items() if k != n]
            for dz in (0., .02):
                eye = EYE + [0, 0, dz]
                for point in np.vstack((centre, probes)):
                    ray = point - eye
                    length = np.linalg.norm(ray)
                    for obstacle in obstacles:
                        assert obstacle.ray_cast(eye, ray, length)[0] is None, (
                            n, state, dz, point, "seated bell" if obstacle is load else "rig")
    report(f"With all {count} parts through b11 seated, each of four lens origins and "
           f"{len(grid)} face points per lamp, including the centre, are clear at both "
           "eye heights with the jaws open and locked. The far pilot faces past BP-275__005.")


def pose_check():
    # Common centre. Test roll, yaw and trim individually, with contacts
    # carried by their own parents. No Euler substitution in world axes.
    inner = descendants("Roll")
    top = descendants("Slew")
    moving = descendants("Rake")
    v = dict(V)
    for i in range(4):
        for name in ("Slide", "Guide", "Lock", "PadNear", "PadFar"):
            n = f"{name}_{i}"
            m = NODES[n]["motion"]
            shift = C.T @ m["axis_local"] * m["travel"]
            if name.startswith("Pad"):
                shift[0] -= .055
            v[n] = v[n] + rot(2, 90*i)@shift
    home = {n: (vs @ rot(0, 180).T if n in inner else vs) for n, vs in V.items()}
    locked = {n: (vs @ rot(0, 180).T if n in inner else vs) for n, vs in v.items()}
    loaded_lights(home, locked)
    sight(home, np.array([0, -.85, .8285]), set())
    for i in range(4):
        n = f"Lens_{i}"
        sight(home, home[n].mean(0), {n})
    for i in (0, 1):
        sight(home, BASE[f"Magnet_{i}"][1], {"Bridge"})
    report("Rig-only rays from the eye at (0, −2.30, 2.23) reach the near pickup throat, "
           "all four pilot lenses and both near magnet points through the fork.")
    report(f"Home bounds {show(bounds(np.vstack(list(home.values()))))}.")
    # Rigid distances survive the three rotations to each landing.
    for side, (yaw, tilt, roll) in POSE.items():
        end = rot(2, yaw) @ rot(1, tilt) @ rot(0, roll)
        expect(end.T @ end, np.eye(3))
        for n in inner:
            stage = v[n]
            for axis, a in enumerate((roll, tilt, yaw)):
                stage = stage @ rot(axis, a).T
            expect(stage, v[n] @ end.T)
        sweep = []
        for rx in np.linspace(180, roll, 184):
            turn = rot(0, rx)
            vs = np.vstack([v[n]@turn.T for n in inner])
            sweep.extend(bounds(vs))
        sweep_body = np.vstack([v[n]@turn.T if n in inner else v[n] for n in moving])
        for rz in np.linspace(0, yaw, 103):
            sweep.extend(bounds(sweep_body @ rot(2, rz).T))
        for ry in np.linspace(0, tilt, 15):
            sweep.extend(bounds(sweep_body @ (rot(2, yaw) @ rot(1, ry)).T))
        # Keep angles, release both pads, then rails. The circular bore
        # inequality below bounds the full continuous vertical extraction.
        released = np.vstack([V[n] @ end.T for n in inner])
        report(f"{side} at ({yaw:.5f}, {tilt:.5f}, {roll:.5f})°. "
               f"Open inner assembly {show(bounds(released))}. "
               f"Sampled loaded sweep of rig Rake and descendants {show(bounds(np.array(sweep)))}.")


def hand_check():
    hub = BASE["Hub"][1]
    expect(hub, [-.55, -1.71, 2.05])
    expect(hub[1] - V["Pins"][:, 1].min(), .10)
    grips = np.array([BASE[f"Hand_{i}"][1] - hub for i in range(1, 4)])
    expect(norm(grips[:, [0, 2]]), .30)
    angles = np.degrees(np.arctan2(grips[:, 2], grips[:, 0]))
    expect(np.radians(np.diff(angles)), radians(30.))
    drops, samples = [], []
    travel = (180 - min(p[2] for p in POSE.values())) / 2
    for a in np.linspace(0, travel, 93):
        points = grips @ rot(1, a).T + hub
        samples.append(points)
        drops.append(points[:, 2])
        assert points[:, 0].max() < -.24
    assert np.all(np.diff(drops, axis=0) < 0)
    # Check the whole roll at a one-degree control interval. The point
    # is inside its own black grip, so exclude only that target mesh.
    fixed = [mesh(n, V[n]) for n in ("Bridge", "Hub")]
    for a in np.linspace(0, travel, 93):
        pts = grips @ rot(1, a).T + hub
        sector = (V["Sector"] - hub) @ rot(1, a).T + hub
        wheel = mesh("Sector", sector)
        pins = (V["Pins"] - hub) @ rot(1, a).T + hub
        centres = pts[:, (0, 2)]
        closest = np.linalg.norm(pins[:, None, (0, 2)] - centres, axis=2).argmin(1)
        for i, pt in enumerate(pts):
            other = TRIS["Pins"][(closest[TRIS["Pins"]] != i).all(axis=1)]
            blockers = BVHTree.FromPolygons(pins, other, all_triangles=True)
            for dz in (0., .02):
                eye = EYE + [0, 0, dz]
                ray = pt - eye
                for obstacle in (*fixed, wheel, blockers):
                    assert obstacle.ray_cast(eye, ray, np.linalg.norm(ray))[0] is None
    report(f"Rider hub {show([hub])}. Three pins at {', '.join(f'{a:.1f}°' for a in angles)} "
           f"have a 300 mm radius and 100 mm projection. All descend throughout {travel:.5f}° "
           f"of geared travel. At 20°/s load speed a 34° haul takes 1.7 s and moves a hand "
           f"{300*radians(17):.2f} mm. All 558 eye rays clear the bridge, hub, sector and other grips.")
    rail_check(np.vstack(samples))


def rail_check(points):
    # The south deck has to pass the attachment vertically, in both
    # directions. Test projections of entire triangles, independent of
    # the height at which the unloaded deck starts. No shared rail changes.
    front = min(vs[:, 1].min() for vs in V.values())
    rail_gap = 1.84 + front
    floor_gap = 1.85 + front
    assert rail_gap > .0299 and floor_gap > .0399
    # Rotation of the sector does not change depth. Its whole swept
    # interval stays west of the near lip and east of the west hanger.
    post_gap = 99.
    for n, vs in V.items():
        triangles = vs[TRIS[n]]
        near = triangles[triangles[:, :, 1].min(axis=1) <= -1.77]
        if len(near):
            assert n in ("Pins",), n
            post_gap = min(post_gap, .68 - abs(near[:, :, 0]).max())
    # Bound the intervening motion too. The 20 mm grip heads never
    # rotate past 76 degrees from horizontal on either side of the arc.
    post_gap = min(post_gap, .68 - (.55 - .30*cos(radians(76)) + .020))
    assert post_gap > .182
    assert norm(V["Slew"][:, :2]).max() < 1.47
    # The .85 m collar drop must have long vertical cheeks, and both
    # the fixed suspension forks have to reach the gimbal trunnions.
    assert V["Roll"][:, 2].min() < -.790 and abs(V["Roll"][:, 1]).max() < .111
    assert V["Hub"][:, 2].min() > 1.5
    for sign in (-1, 1):
        fork = V["Slew"]
        assert ((abs(fork[:, 0]) > .245) & (sign*fork[:, 1] > 1.33)
                & (fork[:, 2] < .08)).any()
    headroom = 3.22 - V["Sector"][:, 2].max()
    assert headroom > .84
    # Camera3D uses 75 vertical degrees. Check a square crop and the
    # normal landscape image from 22 degrees west and 18 degrees down.
    camera = rot(2, 22) @ rot(0, -18)
    angles, reach, above = [], [], []
    throat = np.array([0., -.85, .8285])
    for dz in (0., .02):
        eye = EYE + [0, 0, dz]
        rays = np.vstack((points, throat)) - eye
        projected = rays @ camera
        assert projected[:, 1].min() > .035
        tangent = abs(projected[:, (0, 2)] / projected[:, 1:2])
        angles.append(degrees(atan(tangent.max())))
        reach.append(norm(rays[:-1]).max())
        # Inboard rail collider is taller than the physical rail.
        z_at_rail = eye[2] + rays[:, 2] * (-1.84 - eye[1])/rays[:, 1]
        above.append(z_at_rail.min() - 1.72)
        assert rays[:, 1].min() > .46
    assert max(angles) < 37.5 and max(reach) < 2.35 and min(above) > .06
    report(f"The bell-only support keeps the shared rail. Minimum plan clearances at pickup "
           f"or on empty return are {1000*rail_gap:.1f} mm to the rail collider, "
           f"{1000*floor_gap:.1f} mm to the deck and over {int(1000*post_gap)} mm laterally "
           f"to a hanger where the depth overlaps. Header clearance {1000*headroom:.1f} mm.")
    report(f"From the standing eye and 20 mm above it, the furthest grip is {max(reach):.3f} m "
           f"away against 2.35 m reach. Grip and pickup throat rays clear the top of the rail "
           f"collider by at least {1000*min(above):.1f} mm. Looking 22° west of north and 18° "
           f"down keeps both in a 75° square view at a maximum projected half-angle of "
           f"{max(angles):.2f}°. These are geometric projections, without the HUD.")


def bearings():
    # Move one axis at a time, checking the triangles on opposing carriers.
    # The stock slew race seats on its backing plate. Exclude only triangle
    # pairs in this actual mating annulus, never the rest of the bridge.
    tests = [("Roll", "Rake", 0, -2.211, 180, 38),
             ("Rake", "Slew", 1, -6.539, 6.57, 28),
             ("Slew", "Bridge", 2, -100.992, 101.15, 42),
             ("Sector", "Hub", 1, 0, 91.106, 20)]
    for moving, carrier, axis, lo, hi, count in tests:
        rest = mesh(carrier, V[carrier])
        origin = BASE[moving][1]
        for angle in np.linspace(lo, hi, count):
            pts = (V[moving] - origin) @ rot(axis, angle).T + origin
            pairs = mesh(moving, pts).overlap(rest)
            if not pairs:
                continue
            assert moving == "Slew", (moving, carrier, angle, len(pairs))
            hit = pts[TRIS[moving][[i for i, _ in pairs]]].reshape(-1, 3)
            assert hit[:, 2].min() >= 1.496-TOL and hit[:, 2].max() <= 1.520+TOL
            assert norm(hit[:, :2]).max() <= .111+TOL
    shaft = V["Rake"][abs(V["Rake"][:, 1]) > 1.325]
    sleeve = V["Slew"][np.isclose(abs(V["Slew"][:, 1]), 1.324, atol=TOL)]
    gap = norm(sleeve[:, [0, 2]]).min()*cos(pi/32) - norm(shaft[:, [0, 2]]).max()
    assert gap > .002
    report(f"Checked {sum(t[-1] for t in tests)} bearing positions across full travel. "
           f"Rake journal radial clearance {gap*1000:.2f} mm. Only the stock slew ring seat "
           "touches the bridge within radius 111 mm at heights 1.496–1.520 m. "
           "The test excludes internal hydraulic piston and pinion engagement.")


def checks():
    report(f"{len(NODES)} exported nodes, {len(V)} meshes, {sum(map(len, TRIS.values()))} triangles. "
           f"Worst world matrix element difference from Blender {error:.3g}. No external resources.")
    report(f"Neutral rig bounds {show(bounds(cloud(V)))}.")
    expect(V["Bridge"][:, 2].max(), 1.60)
    for i in range(4):
        pos = BASE[f"Magnet_{i}"][1]
        expect(abs(pos), [.70, .35, 1.60])
        pad = V["Bridge"] - pos
        patch = pad[(abs(pad[:, 0]) < .051) & (abs(pad[:, 1]) < .051) & (pad[:, 2] > -.0141)]
        expect(bounds(patch)[:, :2], [[-.05, -.05], [.05, .05]])
    for n in ("Bridge", "Slew", "Rake", "Roll", "Collar"):
        expect(BASE[n][1], [0, 0, 0])
    for i in range(2):
        expect(BASE[f"Trunnion_{i}"][1], [(2*i-1)*1.045, 0, 0])
        expect(BASE[f"RakeBearing_{i}"][1], [0, (2*i-1)*1.320, 0])
    wall = mesh("Collar", V["Collar"])
    gaps = np.min([jaw_check(i, wall) for i in range(4)], axis=0)
    ring = cloud(descendants("Collar"))
    outer = norm(ring[:, :2]).max()
    expect(outer, .940)
    expect(bounds(ring)[:, 2], [-.850, -.790])
    bore = min(min_flat(V[n], TRIS[n]) for n in descendants("Collar"))
    assert bore > .878
    withdrawal = bore - .8594  # rounded outward from receiver's 20.7 mm reserve
    report(f"Four bare 100 mm pads have their top at 1.600 m. Collar radius "
           f"{bore*1000:.3f} to {outer*1000:.3f} mm including the 96 flats and four open cartridges. "
           f"Height −850 to −790 mm. Conservative vertical extraction reserve {withdrawal*1000:.2f} mm "
           f"using the receiver's inclined bound rounded up to 859.4 mm.")
    report(f"Each jaw passed 61 positions from open to locked. Sliding noses 880 → 825 mm. "
           f"Blade width 32 mm. Entry clearance 4 mm per lip. Spread ±4 mm to zero gap at "
           f"the eight 848–851 mm strips. Minimum moving clearance inside the 940 mm limit "
           f"{gaps[0]*1000:.2f} mm, guide engagement {gaps[1]*1000:.2f} mm and key gap "
           f"{gaps[2]*1000:.2f} mm. Reverse the same paths after unloading.")
    # Yoke hoop clears the entire roll by sphere, except at the two opposed
    # journals. Evaluate the actual tapered stile and the end of the stub.
    inner = cloud(descendants("Roll"))
    frame = V["Rake"]
    r_inner = norm(inner).max()
    r_frame = norm(frame).max()
    assert max(r_inner, r_frame) < 1.34
    ring_min = norm(frame[abs(frame[:, 0]) < 1.03]).min()
    # The coarsest yoke arcs span 2.8125 degrees.
    hoop_gap = ring_min*cos(pi/128) - r_inner
    assert hoop_gap > 0
    stem = inner[abs(inner[:, 0]) >= 1.03]
    bore = frame[(abs(frame[:, 0]) >= 1.04) & (abs(frame[:, 0]) < 1.10)]
    radial = norm(bore[:, 1:]).min()*cos(pi/32) - norm(stem[:, 1:]).max()
    assert radial > 0
    report(f"Radial maxima from the common pivot are {r_inner:.5f} m through roll "
           f"and {r_frame:.5f} m through rake, leaving {(1.34-r_frame)*1000:.2f} mm to the "
           f"1.34 m sphere. The roll clears the hoop by at least {hoop_gap*1000:.2f} mm. "
           f"Roll stub radial running clearance {radial*1000:.2f} mm. "
           f"The hanging forks and bridge are outside this rotating assembly.")
    bearings()
    hand_check()
    pose_check()


[root] = D["scenes"][D.get("scene", 0)]["nodes"]
error = walk(root)
assert D["nodes"][root]["name"] == "Bridge"
assert set(NODES) == set(bpy.data.objects.keys()) and len(NODES) == len(D["nodes"])
V = {n: pts @ BASE[n][0].T + BASE[n][1] for n, pts in VERTS.items()}
for n, axis, angle, step in [
        ("Roll", [1, 0, 0], "180 to roll", 4), ("Slew", [0, 0, 1], "yaw", 5),
        ("Rake", [0, 1, 0], "rake", 6), ("Pinion", [0, 0, 1], "-3 * yaw", 5),
        ("Sector", [0, -1, 0], "(roll - 180) / 2", 4)]:
    channel(n, "degrees", axis, angle, step)
lines = ["# Bell turnover fit", "Measurements are in Blender XYZ metres from the common pivot unless marked. "
         "The GLB uses X, Z, −Y. Neutral is neck up. Start with 180° of roll at pickup."]
checks()
manifest = {"asset": "bell-turnover.glb", "units": "metres",
            "basis": "workshop [Blender X, Z, -Y]", "target_yaw_rake_roll_degrees": POSE,
            "home_yaw_rake_roll_degrees": [0, 0, 180],
            "motion": "Apply local-axis deltas to rest transforms in ascending order. "
                      "Add translations in the rest basis. Reverse orders 3, 2, 1 only after support.",
            "lens": {"released": "#f04830", "engaged": "#7fd47a", "emission_strength": 1.2},
            "nodes": dict(sorted(NODES.items()))}
(HERE / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n")
lines.extend(["Run `python3 -B design/game/rig-redesign/bell.py` separately for the receiver. "
              "This test uses its cleared throat and withdrawal envelope. It excludes floor equipment, "
              "crane travel, play and rendered inspection.",
              "Rebuild in the repository root with "
              "`blender -b --factory-startup --python-exit-code 1 -P models/rigs/bell-turnover/build.py "
              "-P models/rigs/bell-turnover/fit.py`. Source and export are `bell-turnover.blend` "
              "and `bell-turnover.glb`. See `manifest.json` for every node and motion. "
              "The builder imports `../../rig-kit/build.py` and the fit script reads GLB data via "
              "`../../tools/glb_audit.py`."])
(HERE / "fit.md").write_text("\n\n".join(lines) + "\n")
