"""Can each BP-259 be the last panel? Check the drop driver against the exported wall.

    python3 models/boosters/src/bell_driver_check.py

Coordinates in millimetres from the bell axis, across the tongue, up from the floor.
Clip triangles to continuous swept volumes, including screw feed and retraction.
The powered tool is bounded by the travel envelope of scripts/bell_driver.gd.
This tests physical clearance. Player reach, animation and torque need separate checks.
"""
from pathlib import Path
from math import cos, sin, radians, hypot, dist
import json
import sys

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[3]
GAME = ROOT / "game/workshop"
sys.path.insert(0, str(GAME / "tools"))
from author_chamber import clip
from core_passage import placed, triangles

HEIGHT = 520.5
SEAT, STROKE = 434, 100
FEED, HEIGHT_IN = 805, 1840
SHAFT, GEARBOX, SOCKET, COLLAR = 306, 14, 10, 10.5
# Registry positions are rounded to 0.001 mm. The bearing rests across
# two wall facets whose tips stand up to 0.004 mm proud of the nominal face.
ROUNDING = .001
CONTACT = .005
CHEST = "res://assets/chest/hardware.glb"


def frame(angle):
    c, s = cos(radians(angle)), sin(radians(angle))

    def turn(p):
        x, y, z = p
        return (1000*(c*x-s*z), 1000*(-s*x-c*z), 295-1000*y)
    return turn


def slab(points, axis, lo, hi):
    points = clip(points, lambda p: p[axis]-lo)
    return clip(points, lambda p: hi-p[axis])


def local_faces(scene, omit, turn):
    # Broad phase includes the full stroke, both jaws and the entire feeder.
    for uid, mesh in scene.items():
        if uid == omit:
            continue
        points = {}
        for triangle in mesh:
            for v in triangle:
                if v not in points:
                    points[v] = turn(v)
            a, b, c = (points[v] for v in triangle)
            if (max(a[0], b[0], c[0]) >= 280 and max(a[2], b[2], c[2]) >= 490
                    and min(a[1], b[1], c[1]) <= 50 and max(a[1], b[1], c[1]) >= -50):
                yield uid, (a, b, c)


def box(faces, x0, x1, half_width, low, high):
    for uid, face in faces:
        window = slab(slab(slab(face, 0, x0, x1), 1, -half_width, half_width), 2, low, high)
        if window:
            yield uid, window


def gap(poly):
    """Closest distance of the projected convex polygon to the horizontal bit axis."""
    points = [(y, z-HEIGHT) for x, y, z in poly]
    distance = float("inf")
    signs = []
    for (y, z), (u, v) in zip(points, points[1:] + points[:1]):
        dy, dz = u-y, v-z
        size = dy*dy + dz*dz
        t = min(1, max(0, -(y*dy+z*dz)/size)) if size else 0
        distance = min(distance, hypot(y+t*dy, z+t*dz))
        signs.append(y*v-z*u)
    if (min(signs) >= 0 and max(signs) > 0) or (max(signs) <= 0 and min(signs) < 0):
        return 0
    return distance


def cylinder(faces, start, end):
    return min((gap(poly), uid) for uid, face in faces if (poly := slab(face, 0, start, end)))


def clear(faces, name, *bounds):
    hit = next(box(faces, *bounds), None)
    assert hit is None, (name, bounds, hit)


def bearing(faces, panel, seat, head):
    # The head is 12-sided. Both probe circles lie inside its flats and
    # outside the panel's clearance hole. Probe the annulus from inside.
    front = [p for uid, p in box(faces, 430, 436, 6, HEIGHT-6, HEIGHT+6) if uid == panel]
    contacts = []
    for a in range(0, 360, 15):
        for radius in (4.6, 5.6):
            y, z = radius*cos(radians(a)), HEIGHT + radius*sin(radians(a))
            # A tiny finite probe avoids throwing away a crossing on a
            # shared triangle edge in a zero-width floating-point clip.
            eps = 1e-7
            crossing = [v[0] for f in front for v in slab(slab(f, 1, y-eps, y+eps), 2, z-eps, z+eps)]
            assert crossing, (panel, a, radius, "missing bearing")
            contacts.append(min(crossing)-seat)
    # Check the actual under-head triangles as well. On each pair of
    # intersecting projections the signed gap is linear, so its smallest
    # value occurs at a clipped polygon vertex.
    # The radial bore walls behind the lip of the opening are included
    # in the clip. Only the first contact with the head matters here.
    for triangle in head:
        window = front
        for a, b, c in zip(triangle, triangle[1:]+triangle[:1], triangle[2:]+triangle[:2]):
            def side(p):
                return (b[1]-a[1])*(p[2]-a[2]) - (b[2]-a[2])*(p[1]-a[1])
            sign = 1 if side(c) > 0 else -1
            window = [clipped for f in window if (clipped := clip(f, lambda p: sign*side(p)))]
        assert window, (panel, "unsupported screw head", triangle)
        contacts.append(min(p[0] for f in window for p in f)-seat)
    assert -CONTACT <= min(contacts) <= CONTACT and max(contacts) < .22, (panel, min(contacts), max(contacts))
    return min(contacts), max(contacts)


def sweep(faces, panel, seat, head_faces):
    # Feed radially inward above the top, then lower the driver carrying
    # the screw. A box encloses the entire shaft, gearbox, socket and screw
    # over the drop. The same empty space permits the return.
    inset = SEAT-STROKE
    # The guide, rails, follower and screw at the feed extend at most
    # 43 mm sideways. The bridge clears the tallest tongue by 8 mm.
    clear(faces, "bridge and feed", SHAFT-16, FEED+16, 43, min(1781, HEIGHT_IN-16), HEIGHT_IN+16)
    # The clamp starts lifting at 65% return. The extended socket face
    # can still be as far out as 361 mm then.
    retreat = inset-8 + .35*STROKE
    clear(faces, "drop and lift", SHAFT-GEARBOX, max(inset+16, retreat)+ROUNDING,
          GEARBOX, HEIGHT-GEARBOX, HEIGHT_IN+GEARBOX)

    # A saddle over the exposed steel tongue with a pad on each face.
    # The lower edge of each 8 x 20 x 8 mm pad clears the slot by 2.8 mm.
    clear(faces, "inner jaw", 747, 755-ROUNDING, 10, 1760, HEIGHT_IN)
    clear(faces, "outer jaw", 761.2+ROUNDING, 769.2, 10, 1760, HEIGHT_IN)
    pads = [p[0] for uid, f in box(faces, 747, 769.2, 10, 1760, 1768) if uid == panel for p in f]
    assert abs(min(pads)-755) < ROUNDING and abs(max(pads)-761.2) < ROUNDING, panel

    # Outward stroke. Bounding cylinders include rotation. Keep the
    # socket behind the 8 mm head and allow contact only at the seat.
    socket, stop = cylinder(faces, SHAFT, SEAT-8+ROUNDING)
    collar, edge = cylinder(faces, inset-8-9, SEAT-8-6+ROUNDING)
    head, flank = cylinder(faces, inset-8, SEAT-CONTACT)
    shaft, bore = cylinder(faces, inset, SEAT+16+ROUNDING)
    assert socket > SOCKET+ROUNDING, (panel, stop, socket)
    assert collar > COLLAR+ROUNDING, (panel, edge, collar)
    assert head > 6+ROUNDING, (panel, flank, head)
    assert shaft > 4+ROUNDING, (panel, bore, shaft)
    contacts = bearing(faces, panel, seat, head_faces)
    return socket-SOCKET, collar-COLLAR, shaft-4, *contacts


def check():
    assets = GAME / "assets/boosters"
    reg = json.loads((assets / "rest/booster-rest.json").read_text())
    game = json.loads((assets / "bell.json").read_text())
    order = [o for o in reg["order"] if o["sub"] == "bell" and o["page"] in ("b1", "b2", "b3")]
    slots = {unit: [uid for o in order if o["unit"] == unit for uid in o["slots"]] for unit in (1, 2)}
    scene = {}
    for a, b in zip(slots[1], slots[2], strict=True):
        u, v = reg["sources"][a], reg["sources"][b]
        src = game["sources"][a]
        assert a != b and all(u[k] == v[k] == src[k] for k in ("family", "node", "position", "quaternion")), (a, b)
        path = game["models"][src["model"]]
        if src["family"] == "H-08016":
            assert path == CHEST
        scene[a] = placed(src, path)

    screws = [uid for uid in scene if uid.startswith("H-08016__")]
    panels = [uid for uid in scene if uid.startswith("BP-259__")]
    assert len(panels) == len(screws) == 12
    results = []
    for i, (uid, panel) in enumerate(zip(screws, panels)):
        turn = frame(15+30*i)
        seat = turn(game["sources"][uid]["position"])
        assert dist(seat, (SEAT, 0, HEIGHT)) < ROUNDING, (uid, seat)
        # Measure the shared screw in the game's actual pose. Its thread
        # points radially out, along local -Y on the hardware mesh.
        source = game["sources"][uid]
        raw = triangles(CHEST)[source["node"]]
        points = [(p, turn(q)) for f, g in zip(raw, scene[uid], strict=True) for p, q in zip(f, g)]
        assert abs(min(q[0] for p, q in points)-(SEAT-8)) < ROUNDING
        assert abs(max(q[0] for p, q in points)-(SEAT+16)) < ROUNDING
        for sign, radius in ((1, 6), (-1, 4)):
            extent = max(hypot(y, z-HEIGHT) for p, (x, y, z) in points if sign*p[1] > 0)
            assert abs(extent-radius) < ROUNDING, (uid, extent)
        head = [list(map(turn, g)) for f, g in zip(raw, scene[uid], strict=True) if all(p[1] == 0 for p in f)]
        assert head and all(abs(p[0]-seat[0]) < ROUNDING for f in head for p in f)
        faces = list(local_faces(scene, uid, turn))
        results.append(sweep(faces, panel, seat[0], head))
    socket, collar, shaft, low, high = zip(*results)
    print(f"PASS {len(results)} last-panel sweeps against {len(scene)-1} pieces each")
    print(f"Minimum radial clearance (mm) socket {min(socket):.4f}, collar {min(collar):.4f}, shank {min(shaft):.4f}")
    print(f"Minimum head-to-panel offset {min(low):.4f} mm, largest sampled facet gap {max(high):.4f} mm")


if __name__ == "__main__":
    check()
