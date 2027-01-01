"""Check the actual inner track and nose clearance during the free proof lap.

Run python3 -B design/game/rig-redesign/bell-bed.py. This complements bell.py
(roller track) and the rig's fit.py (exported actuator geometry).
"""
import json
from math import atan2, ceil, cos, degrees, floor, hypot, radians, sin
from bell import ROOT, ROLLERS, frame, inventory, scene, slab, track
from bell_entry import distance

NODES = json.loads((ROOT/"models/rigs/bell-bed/manifest.json").read_text())["nodes"]
RAYS = 7200
HEIGHT = 1773  # table mm at the lateral tyre midplane


def section(radii, line):
    # Intersect each edge with the rays it spans. The six-sector seam is
    # a genuine break. Do not bridge it by interpolating between sectors.
    for (_, x, y), (_, u, v) in zip(line, line[1:]+line[:1]):
        if max(hypot(x, y), hypot(u, v)) > 739:
            continue
        angle = degrees(atan2(y, x))
        end = angle+(degrees(atan2(v, u))-angle+180) % 360-180
        a, b = sorted((angle, end))
        for j in range(ceil(a*20-1e-4), floor(b*20+1e-4)+1):
            c, s = cos(radians(j/20)), sin(radians(j/20))
            cross = (v-y)*c-(u-x)*s
            if abs(cross) > .000001:
                along = (x*s-y*c)/cross
                if -.00001 <= along <= 1.00001:
                    r = (x*v-u*y)/cross
                    radii[j % RAYS] = min(radii[j % RAYS], r)


def lap(build):
    radii = [float("inf")]*RAYS
    at = frame(0)
    closest = (1000, "")
    for uid, faces in scene(build, {"BP-259", "BP-267", "BP-268", "BP-269", "BP-270",
                                    "BP-271", "BP-272", "BP-274", "BP-275", "H-08025"}):
        for tri in faces:
            v = [at(p) for p in tri]
            lo, hi = min(p[2] for p in v), max(p[2] for p in v)
            if hi >= 1734 and lo <= 1750:
                f = [(0, x, y) for x, y, _ in slab(v, 2, 1734, 1750)]
                if f:
                    closest = min(closest, (distance(f, 0), uid))
            if uid.startswith("BP-275") and lo <= HEIGHT <= hi:
                section(radii, [(0, x, y) for x, y, _ in slab(v, 2, HEIGHT, HEIGHT)])
    gap = closest[0]-hypot(742, 8)
    assert gap > 3, closest
    missing = {j for j, r in enumerate(radii) if r > 739}
    assert all(abs((j/20+37.5) % 60-30) <= .051 for j in missing), sorted(missing)[:8]
    worst = max(sum((20*a-j) % RAYS in missing for a in angles)
                for j in range(RAYS) for angles in ROLLERS.values())
    assert worst <= 1
    present = [r for r in radii if r <= 739]
    assert 738.04 < min(present) <= max(present) < 738.51, (min(present), max(present))
    for side, label in ((1, "R"), (-1, "L")):
        for i, angle in enumerate(ROLLERS[side]):
            p = NODES[f"Tyre_{label}{i}"]["glb_origin"]
            q = NODES["Mouth_"+label]["glb_origin"]
            # The tyre centre is 52 mm above the tread plane along the bell axis.
            r = (sum((x-y)**2 for x, y in zip(p, q))-.052**2)**.5*1000+7.5
            assert abs(r-radii[20*angle]) < .005, (angle, r, radii[20*angle])
    print(f"Free nose clearance {gap:.3f} mm to {closest[1]}. "
          f"Inner track {min(present):.3f} to {max(present):.3f} mm. "
          f"{RAYS} bearings, {len(missing)} seam samples, at most {worst} guide centreline over a gap.")


if __name__ == "__main__":
    pages = inventory()
    track(pages)
    lap(pages)
