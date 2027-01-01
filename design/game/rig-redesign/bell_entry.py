"""BP5. Continuous clearance at the paired engine landing and roller entry.
Run python3 -B design/game/rig-redesign/bell_entry.py from the checkout.
All clipping is in mm, measured on the installed GLB triangles.
"""
from math import atan2, ceil, cos, degrees, hypot, radians, sin
from bell import REG, SEATS, ROOT, chamber, kit, placed, rz, slab

BASE, ORIGIN = kit.BELL[1]
apply = kit._mv
mul = kit._mm
WAIT = mul(BASE, rz(-90))
INVERSE = tuple(zip(*WAIT))
LEFT = mul(INVERSE, rz(-202.5))


def mesh(uid, engine=False):
    s = SEATS[uid]
    tris = placed(s, str(ROOT / REG["models"][s["model"]]))
    points = {}
    for tri in tris:
        for p in tri:
            if p not in points:
                q = (p[0], -p[2], p[1])
                if engine:
                    q = tuple(x-y for x, y in zip(q, ORIGIN))
                    if s["family"] == "BP-152":
                        q = tuple(x+y for x, y in zip(q, chamber.away(.0135)))
                    q = apply(LEFT if s["frame"] == "booster.left" else INVERSE, q)
                points[p] = tuple(1000*v for v in q)
        yield [points[p] for p in tri]


def rotate(face, angle):
    c, s = cos(radians(angle)), sin(radians(angle))
    return [(x*c+y*s, y*c-x*s, z) for x, y, z in face]


def distance(points, h):
    """Distance from a clipped face's (t, z) projection to the axle."""
    best, cross = float("inf"), []
    for (_, a, b), (_, x, y) in zip(points, points[1:]+points[:1]):
        b, y = b-h, y-h
        u, v = x-a, y-b
        t = min(1., max(0., -(a*u+b*v)/(u*u+v*v))) if u or v else 0.
        best = min(best, hypot(a+t*u, b+t*v))
        cross.append(a*y-x*b)
    if (min(cross) >= 0 and max(cross) > 0) or (max(cross) <= 0 and min(cross) < 0):
        return 0.
    return best


def envelope(unit, i):
    """Enclose the complete pin, roller and installed spring ring in one cylinder."""
    n = i+1+4*(unit-1)
    ids = [f"BP-253__{n:03}", f"BP-254__{n:03}", f"R-16__BP{n:03}"]
    pts = [p for uid in ids for f in mesh(uid) for p in rotate(f, 90*i)]
    return min(x for x, _, _ in pts), max(x for x, _, _ in pts), max(hypot(y, z-190) for _, y, z in pts)


def bin_faces(faces):
    """Broad phase. Include the full bearing span of every triangle and
    six degrees to either side for the axle cylinder and angular bounds."""
    bins = [[] for _ in range(360)]
    for f in faces:
        a = [degrees(atan2(y, x)) for x, y, z in f]
        assert distance([(0, x, y) for x, y, z in f], 0) > 455
        a = [a[0]+(b-a[0]+180) % 360-180 for b in a]
        for k in range(int(min(a))-7, ceil(max(a))+7):
            bins[k % 360].append(f)
    return bins


def sweep(bins, i, cylinder, outer):
    r0, r1, radius = cylinder
    entry = turn = float("inf")
    for f in bins[90*i]:
        p = slab(rotate(f, 90*i), 0, r0, r1)
        if not p:
            continue
        # The axle centre advances along Z from -110 to 90. The screw ring
        # starts at +60, so the nearest point is either beside or above it.
        for low, high, centre in ((-110, 90, None), (90, 300, 90)):
            q = slab(p, 2, low, high)
            if not q:
                continue
            if centre is None:
                a, b = min(v[1] for v in q), max(v[1] for v in q)
                clearance = max(0, a, -b)
            else:
                clearance = distance(q, centre)
            entry = min(entry, clearance-radius)
    # Angular interval +/-0.1 degree. Enlarge the radial clip and the
    # projected cylinder by the largest possible displacement before
    # evaluating the central angle. No reliance on point samples alone.
    walk = outer * radians(.1)
    growth = hypot(walk, 100*.1/77)
    for j in range(451):
        angle = 90*i+j/5
        height = 1000*chamber.climb(j/5)
        for f in bins[int(angle) % 360]:
            q = slab(rotate(f, angle), 0, r0-walk, r1+walk)
            if q:
                turn = min(turn, distance(q, height)-radius-growth)
    return entry, turn


def probe(faces, r, z):
    hits = []
    for f in faces:
        points = slab(slab(f, 0, r-.00001, r+.00001), 2, z-.00001, z+.00001)
        if points:
            hits.append(sum(v[1] for v in points)/len(points))
    hits.sort()
    assert hits and len(hits) % 2 == 0
    return list(zip(hits[::2], hits[1::2]))


def witness(unit, ring, T):
    """Compare the old vertical 29 mm approach to the guided one at the
    same section on the fourth roller. Positive means solid overlap."""
    steel = [rotate(f, 270) for f in ring]
    roller = [rotate(f, 270) for f in mesh(f"BP-254__{4*unit:03}")]
    u, v, w = rotate([T[2]], 270)[0]
    for d in (27, 29):
        results = []
        for dx, dy in ((d*u, d*v), (0, 0)):
            a = probe(steel, 467.25, 90.12-d*w)
            b = probe(roller, 467.25+dx, 190.12)
            results.append(max(min(q, t-dy)-max(p, s-dy) for p,q in a for s,t in b))
        print(unit, d, "mm, old overlap / new signed overlap", [round(v, 5) for v in results])
        assert results[0] > .9 and results[1] < -1


def receivers(unit, T):
    """Bound the registered vertical descent in the inclined bell frame,
    followed by the axial slide and turn. Return all faces near an axle.
    Allow 6 mm free seal extension. Compress it over the last 6 mm of rise.
    """
    neck, collar, body, crown = 0., 0., -1e6, -1e6
    for uid, part in SEATS.items():
        if part["sub"] != "bell" or part["unit"] != unit:
            continue
        vertices = {p for f in mesh(uid) for p in f}
        top = max(z for x, y, z in vertices)
        if part["family"] == "BP-276":
            top += 6
        crown = max(crown, top)
        if top < 0:
            body = max(body, top)
        else:
            r = max(hypot(x, y) for x, y, z in vertices)
            neck = max(neck, r)
            if part["family"] not in ("BP-253", "BP-254", "R-16"):
                collar = max(collar, r)
    slope = hypot(*T[2][:2])/T[2][2]
    # For vertical withdrawal even the lowest face in the frame
    # clears the stowed bell after this much transverse travel.
    stowed = crown - 300
    receiver, axial, radial, step, outer = [float("inf")]*5
    faces = []
    for uid, part in SEATS.items():
        if part["unit"] != unit or part["sub"] not in ("chamber", "shells", "thrust"):
            continue
        wedge = part["family"] == "BP-156"
        for f in mesh(uid, True):
            z = min(p[2] for p in f)
            axial = min(axial, z-body)
            if part["sub"] == "chamber":
                receiver = min(receiver, z-stowed)
            if wedge:
                step = min(step, z-(crown-6))
            if z > crown or wedge:
                continue
            r = distance([(0, x, y) for x, y, h in f], 0)
            if part["sub"] == "chamber":
                radial = min(radial, r-collar)
                if r < 485 and z < 215:
                    faces.append(f)
            else:
                outer = min(outer, r-neck-max(0, stowed-z)*slope)
    print(unit, "receiver on descent, body, collar, compressed seal, armour mm",
          [round(v, 4) for v in (receiver, axial, radial, step, outer)], flush=True)
    assert min(receiver, axial, radial, step, outer) > 0
    return faces


def main():
    for unit, side in ((1, 1), (2, -1)):
        T = mul(kit.BOOSTER[side][0], mul(rz(0 if side == 1 else 202.5), WAIT))
        ring = list(mesh(f"BP-151__{unit:03}", True))
        witness(unit, ring, T)
        faces = receivers(unit, T)
        bins = bin_faces(faces)
        outer = max(hypot(x, y) for f in faces for x, y, z in f)
        assert min(p[2] for f in faces for p in f) > 59.99 and max(p[2] for f in faces for p in f) < 300
        for i in range(4):
            cyl = envelope(unit, i)
            assert cyl[2] < 18.01
            a, b = sweep(bins, i, cyl, outer)
            print(unit, i+1, "entry / turn bounds mm", round(a, 4), round(b, 4), flush=True)
            assert a > 0 and b > 0


if __name__ == "__main__":
    main()
