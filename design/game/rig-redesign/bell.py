"""BP5 design calculations. Run python3 -B design/game/rig-redesign/bell.py.

Boxes in table millimetres, cradle and rig transforms in metres. Uses the
checked-in GLBs and both source poses. No game or rendered checks.
"""
from collections import Counter
import csv
import json
from math import asin, atan2, cos, degrees, dist, hypot, radians, sin
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[3]
PARTS = ROOT / "design/torso/backpack/parts"
sys.path[:0] = [str(PARTS), str(ROOT / "models/boosters/src")]
from bell_driver_check import GAME, box, frame, placed, slab
import kit
import chamber
import workshop_zones as zones

REG = json.loads((GAME / "assets/boosters/rest/booster-rest.json").read_text())
SEATS = REG["sources"]
BED = (2.425, .800, 2.085)
AXIS = (0, 0, 1)
ORIGIN = (0, 0, 0)


def inventory():
    builds = [{p["page"]: p["slots"] for p in REG["order"] if p["sub"] == "bell"
               and p["unit"] == unit} for unit in (1, 2)]
    with (PARTS / "bell.csv").open() as f:
        rows = list(csv.DictReader(f))
    part = {**REG["parts"]}
    chest = json.loads((GAME / "assets/chest/chest-parts.json").read_text())["parts"]
    # H-08025 is shared. Its orientation is selected by the engine mesh.
    part["h-08025"] = chest["h-08025"]
    used = set()
    for build in builds:
        assert set(build) == {row["page"] for row in rows}
        for key, group in build.items():
            expected = Counter()
            for row in rows:
                if row["page"] == key:
                    expected[row["part_no"]] += int(row["count"])
            assert Counter(SEATS[u]["family"] for u in group) == expected, key
            assert not used.intersection(group) and len(group) == len(set(group))
            used.update(group)
    for key, group in builds[0].items():
        for a, b in zip(group, builds[1][key], strict=True):
            assert all(SEATS[a][k] == SEATS[b][k] for k in
                       ("node", "model", "position", "quaternion", "seat")), (a, b)
    dry = sum(part[SEATS[u]["family"].lower()]["kg"] for u in used) / 2
    print(f"{len(used)} unique slots, {len(set(SEATS[u]['family'] for u in used))} families, "
          f"{dry:.2f} kg per dry bell using offline masses and shared M8")
    print("Per bell", {k: len(v) for k, v in builds[0].items()})
    return builds[0]


def scene(build, wanted):
    for group in build.values():
        for uid in group:
            s = SEATS[uid]
            if s["family"] in wanted:
                path = str(ROOT / REG["models"][s["model"]])
                yield uid, placed(s, path)


def cut(mesh, angle, width):
    turn = frame(angle)
    for uid, triangles in mesh:
        memo = {}
        for tri in triangles:
            for p in tri:
                if p not in memo:
                    memo[p] = turn(p)
            a, b, c = (memo[p] for p in tri)
            if (max(a[0], b[0], c[0]) > 650 and min(a[1], b[1], c[1]) <= width
                    and max(a[1], b[1], c[1]) >= -width):
                yield uid, (a, b, c)


def check_plane(faces, r0, r1, width, h):
    # Nine normal probes across each bearing pad. Thin clips keep edges
    # shared by two triangles despite floating-point roundoff.
    for x in (r0, (r0+r1)/2, r1):
        for t in (-width, 0, width):
            points = [p[2] for _, f in faces for p in
                      slab(slab(f, 0, x-.001, x+.001), 1, t-.001, t+.001)]
            assert points and min(abs(v-h) for v in points) < .005, (x, t, h, points)


def contacts(build):
    wall = list(scene(build, {"BP-259", "BP-267", "BP-268", "BP-269", "BP-270",
                              "BP-271", "BP-272", "BP-274", "BP-275", "H-08025"}))
    for a in range(0, 360, 90):
        faces = list(cut(wall, a, 16))
        ring = [(u, f) for u, f in faces if u.startswith("BP-267")]
        check_plane(ring, 783, 793, 7.5, 1740)
        assert not list(box(ring, 783, 793, 7.5, 1740.005, 2000))
        # Positive capture in the handhold. Full radial stroke including
        # the spread pads, then test both opposed faces at the throat.
        assert not list(box(faces, 825, 910, 16, 1762.005, 1794.995)), a
        check_plane(faces, 848, 851, 16, 1762)
        check_plane(faces, 848, 851, 16, 1795)
    for a in (45, 163, 287):
        faces = list(cut(wall, a, 16))
        check_plane(faces, 799, 801, 1, 1825)
        # A captive latch hooks over the narrow inside flange.
        assert not list(box(faces, 680, 742, 8, 1735, 1750.995)), a
        check_plane(faces, 739, 742, 8, 1751)
        assert not list(box(faces, 680, 710, 8, 1735, 1830)), a
    # The inner rim driver's tongue pad sits between the petal and
    # tongue. Include both copper layers and the wedges in the check.
    through_b9 = [(u, f) for u, f in wall if not u.startswith(("BP-274", "BP-275", "H-08025"))]
    for a in range(15, 360, 30):
        faces = list(cut(through_b9, a, 10))
        for lo, hi in ((752, 754.995), (761.205, 769.2)):
            assert not list(box(faces, lo, hi, 10, 1760, 1768)), a
    print("Four pickup faces, eight opposed jaw faces, three roller and three latch seats, twelve stud clamps")


def track(build):
    # Check 3 radial strips on the bottom face of the exported lip. Test
    # all three roller bearings at the same rotation including the seams.
    faces = []
    transform = frame(0)
    for _, triangles in scene(build, {"BP-275"}):
        for tri in triangles:
            a, b, c = (transform(v) for v in tri)
            if all(abs(p[2]-1825) < .005 for p in (a, b, c)):
                faces.append((a, b, c))

    def hits(x, y):
        for a, b, c in faces:
            if not (min(a[0], b[0], c[0]) <= x <= max(a[0], b[0], c[0])
                    and min(a[1], b[1], c[1]) <= y <= max(a[1], b[1], c[1])):
                continue
            edges = [(p[0]-x)*(q[1]-y)-(p[1]-y)*(q[0]-x)
                     for p, q in ((a,b), (b,c), (c,a))]
            if min(edges) >= -1.e-6 or max(edges) <= 1.e-6:
                return True
        return False

    # Pitch 0.05 degrees. Each loss of contact must be over the narrow
    # break between two adjacent segments. Stagger the three rollers.
    count = 7200
    missing = {i for i in range(count)
               if not all(hits(*bearing(r, i/20)[:2]) for r in (799, 800, 801))}
    assert all(abs((i/20 + 37.5) % 60 - 30) <= .051 for i in missing), sorted(missing)[:12]
    losses = max(sum((a*20-i) % count in missing for a in (45, 163, 287)) for i in range(count))
    assert losses <= 1
    print(f"{count} angles on roller track, {len(missing)} seam samples, "
          f"at most {losses} roller centreline over a seam at once")


def rz(a):
    return kit.turned(ORIGIN, AXIS, a)[0]


def world(p):
    return p[0], p[2], -p[1]


def plus(p, q):
    return tuple(a+b for a, b in zip(p, q))


def bearing(r, angle):
    return r*cos(radians(angle)), r*sin(radians(angle)), 0


def cradle(side):
    # Use actual machined screw-ring coordinates, including the left wedge.
    B = kit.BOOSTER[side][0]
    neck = kit.to_robot(kit.BELL[1][1], side)
    R = kit._mm(B, kit._mm(rz(0 if side == 1 else 202.5), kit.BELL[1][0]))
    T = kit._mm(R, rz(-90))
    angles = [degrees(v) for v in (atan2(T[1][0], T[0][0]), -asin(T[2][0]), atan2(T[2][1], T[2][2]))]
    print("Right" if side == 1 else "Left", "yaw, rake, roll", [round(v, 5) for v in angles])
    # BED is the right mouth plane's height at centre. Preserve both
    # slight asymmetries as a single translation of the whole pair.
    datum = plus(BED, (0., -10.40871, -2.65681))

    def waiting(p):
        return plus(datum, world(plus(neck, kit._mv(T, plus(p, (0, 0, -.1))))))

    mouth = waiting((0, 0, -1.53))
    pivot = waiting((0, 0, -.655))
    low = mouth[1] - .862*hypot(*T[2][:2])
    assert low > .67
    print("Mouth, pivot, seal", [tuple(round(v, 5) for v in waiting((0, 0, z)))
                                 for z in (-1.53, -.655, .2398)])
    for a in (45, 163, 287):
        foot = waiting(plus(bearing(.8, a), (0, 0, -1.53)))
        assert foot[1]-.080 > .57
        print("  Roller", a, tuple(round(v, 4) for v in foot))
    for j in range(91):
        rise = chamber.climb(j) - chamber.LOW
        expected = .10*max(0, min(1, (j-3)/77))
        assert abs(rise-expected) < 1e-8
        for a in range(0, 360, 90):
            pos = plus(bearing(.4665, a), (0, 0, .190))
            from_seat = plus(waiting(kit._mv(rz(j), pos)), world(kit._mv(T, (0, 0, rise))))
            track = plus(bearing(.4665, a+j-90), (0, 0, chamber.climb(j)))
            assert dist(from_seat, plus(datum, world(plus(neck, kit._mv(R, track))))) < 1e-8
    return mouth, pivot


def withdrawal(build):
    # Retire the open collar vertically in world space from its inclined
    # landing. For any mesh point, bound the transverse walk until even
    # the bottom of the collar has passed it (bell Z = -1.505 m).
    slope = 0.
    for side in (1, -1):
        B = kit.BOOSTER[side][0]
        R = kit._mm(B, kit._mm(rz(0 if side == 1 else 202.5), kit.BELL[1][0]))
        slope = max(slope, hypot(*R[2][:2])/R[2][2])
    all_parts = {SEATS[u]["family"] for p, group in build.items() if p != "b12" for u in group}
    bound, sweep = (0, ""), (0, "")
    for uid, tris in scene(build, all_parts):
        for x, z, y in {p for f in tris for p in f}:
            r = hypot(x, y)
            bound = max(bound, (r+max(0, z+1.505)*slope, uid))
            sweep = max(sweep, (hypot(r, z+.655), uid))
    print(f"Vertical withdrawal inside open jaw {1000*(.880-bound[0]):.1f} mm "
          f"at {bound[1]}, bare sweep {sweep[0]:.4f} m at {sweep[1]}")
    assert bound[0] < .880 and sweep[0] < 1.34


def hip_feet(W):
    # Translate the entire waiting pair from the bed to the indexed
    # engine axes. All four telescopic feet extend the same distance.
    shift = plus(W["robot"]["origin"], (-BED[0], 10.40871-BED[1], 2.65681-BED[2]))
    arms = {s["id"]: zones.world_box(s, W["groups"]) for s in W["solids"]
            if s["id"] in ("gantry_arm_l", "gantry_arm_r")}
    for name, x in (("gantry_arm_l", .545), ("gantry_arm_r", 4.305)):
        lo, hi = arms[name]
        for z in (1.28, 2.90):
            a, b, c = plus((x, .480, z), shift)
            assert lo[0] <= a-.16 and a+.16 <= hi[0]
            assert lo[2] <= c-.11 and c+.11 <= hi[2]
            assert abs((b-hi[1])-.51871) < .00001
            assert abs((hi[0]-lo[0])-.44) < .00001 and abs((hi[1]-lo[1])-.32) < .00001
            print(name, "foot", tuple(round(v, 5) for v in (a, hi[1], c)))


def layout():
    layout, hip = zones.load()
    W = layout["workshop"]
    hip_feet(W)
    units = zones.units(layout, hip)
    assert units["chamber_bed"].top <= .44
    # Allow the cradle to share the emptied chamber bed. This checks
    # static plans, not the complete load, cable or rider travel.
    pair = (.06, 4.79, 1.20, 2.98)
    # Proposed BProute stops. At each, the platform presents the long
    # edge to the work. BP4 keeps the current table until all trips move.
    table = zones.rect(7.00, 2.10, 1.724, 1.724)
    stops = [zones.rect(x, .30, *reversed(W["mobile_platform"]["size"]))
             for x in (7.00, 3.77, 1.08)]
    parking = min(zones.gap(span, q) for span in (pair, table) for q in stops)
    closest = min((zones.gap(pair, q), name) for name, unit in units.items()
                  if name != "chamber_bed" for q in unit.rects)
    assert 0 < closest[0] < .05 and parking > 0
    print("Closest other footprint", closest, "minimum platform gap to work", round(parking, 3))
    right, left = (cradle(s) for s in (1, -1))
    for mouth, pivot in (right, left):
        assert pair[0] < mouth[0]-.862 and mouth[0]+.862 < pair[1]
        assert pair[2] < mouth[2]-.862 and mouth[2]+.862 < pair[3]
    separation = min(right[0][0], right[1][0]) - max(left[0][0], left[1][0])
    assert separation > 2*.862
    # On its open side allow a full sphere for a corner of the rolling yoke.
    sweep = hypot(.98, .90)
    print(f"Mouth separation {separation:.3f} m across X, yoke sphere {sweep:.3f} m")
    assert sweep < 1.34


if __name__ == "__main__":
    pages = inventory()
    contacts(pages)
    track(pages)
    withdrawal(pages)
    layout()
