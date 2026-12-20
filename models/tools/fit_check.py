"""Generic fit audit of a saved Blender scene: solids, contacts, straight removal, clearance.

  /opt/homebrew/bin/blender --background SCENE.blend --python models/tools/fit_check.py -- \
      --parts knee --context thigh_armour context [--order bench_step | --sequence ID ...] \
      [--travel 1200] [--allow-contact PREFIX_A PREFIX_B] \
      [--clearance knee LG-340__001 5] [--skip solids contacts paths] [--json fit.json]

Never edits or saves the scene. Units are scene metres; reports are in mm.
--parts names collections (or objects) whose parts must come out; --context names
fixed neighbours. Every moving part needs a `withdrawal` unit vector (world).

  solids    each moving part's evaluated mesh is closed, consistently wound and
            has positive volume.
  contacts  every triangle overlap between a moving part and anything else must
            open when one of the two moves --contact-mm along its withdrawal
            (seated faces may touch; nothing may interpenetrate). --allow-contact
            A B lists accepted pairs by name prefix; they are reported, not failed.
  paths     reverse assembly: each part moves straight along its withdrawal for
            --travel mm (samples 0.1, 1..90 by 1, 95..300 by 5, then by 10) and
            must not overlap anything still present. With --order KEY, parts come
            out in descending KEY (last installed first; parts without the key go
            last). With --sequence ID ..., bodies come out in that order (part_id or
            instance name; unlisted bodies last). With neither, each part is tested
            with everything else in place except its own hardware. Parts whose
            `owner` is another moving part come out just before it; hardware sharing
            an owner and `seat` (bolt over washer) comes out outermost first.
            Captive hardware (`captive` true) only retracts `release_mm` (else
            --release-mm) along its own withdrawal (its stack retracts with it),
            then travels with its owner;
            a washer stacked under it travels with the owner too. Hardware means
            category "hardware" or a `seat`; a body's `owner` is only its mount.
            --kit: fasteners are not checked against their own owner (lenient).
  clearance --clearance A B MIN_MM: least distance between A and B (collections
            or objects) must be at least MIN_MM (vertex-face both ways plus
            edge-edge).

Limits: overlap is triangle intersection, so a part wholly inside another is not
caught by contacts/paths (solids plus bounds usually show it). Paths are straight
lines only; doglegs, rotations and hinged parts need a run-specific script.
Exits 1 on any failure; prints at most --max-lines failures.
"""
import argparse, json, sys
from itertools import combinations

import bmesh
import bpy
import numpy as np
from mathutils import Vector, geometry
from mathutils.bvhtree import BVHTree

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser(prog="fit_check.py")
ap.add_argument("--parts", nargs="+", required=True, metavar="NAME")
ap.add_argument("--context", nargs="*", default=[], metavar="NAME")
ap.add_argument("--order", metavar="KEY")
ap.add_argument("--sequence", nargs="+", default=[], metavar="ID",
                help="removal order by part_id or instance name (first comes out first)")
ap.add_argument("--allow-contact", nargs=2, action="append", default=[], metavar=("A", "B"),
                help="name prefixes of a known, accepted interference pair (repeatable)")
ap.add_argument("--travel", type=float, default=1200.0, metavar="MM")
ap.add_argument("--release-mm", type=float, default=0.0,
                help="retraction of captive hardware lacking release_mm (default 0)")
ap.add_argument("--kit", action="store_true",
                help="fasteners ignore their own owner and its other fasteners (lenient; "
                     "matches the leg-3d02 knee_fit convention)")
ap.add_argument("--contact-mm", type=float, default=0.1)
ap.add_argument("--clearance", nargs=3, action="append", default=[], metavar=("A", "B", "MIN_MM"))
ap.add_argument("--skip", nargs="*", default=[], choices=["solids", "contacts", "paths"])
ap.add_argument("--json", metavar="PATH")
ap.add_argument("--max-lines", type=int, default=20)
a = ap.parse_args(argv)
graph = bpy.context.evaluated_depsgraph_get()


def resolve(name):
    if name in bpy.data.collections:
        return [o for o in bpy.data.collections[name].all_objects if o.type == "MESH"]
    if name in bpy.data.objects:
        return [bpy.data.objects[name]]
    sys.exit(f"FAIL no collection or object named {name!r}")


def unique(objs):
    seen = {}
    for o in objs:
        seen.setdefault(o.name, o)
    return list(seen.values())


moving = unique(o for n in a.parts for o in resolve(n))
fixed = [o for o in unique(o for n in a.context for o in resolve(n)) if o not in moving]
fail, report = [], {"moving": len(moving), "fixed": len(fixed)}


class Skin:
    def __init__(self, o):
        m = o.evaluated_get(graph).data
        m.calc_loop_triangles()
        mw = o.matrix_world
        self.p = np.array([mw @ v.co for v in m.vertices]).reshape(-1, 3)
        self.t = [tuple(t.vertices) for t in m.loop_triangles]
        self.lo, self.hi = self.p.min(0), self.p.max(0)
        self.tree = self.at(np.zeros(3))
        self.mesh = m

    def at(self, off):
        return BVHTree.FromPolygons((self.p + off).tolist(), self.t, all_triangles=True)

    def hits(self, off, other):
        if (self.lo + off > other.hi).any() or (self.hi + off < other.lo).any():
            return False
        return bool(self.at(off).overlap(other.tree))


skins = {o: Skin(o) for o in moving + fixed}


def direction(o):
    w = o.get("withdrawal")
    if w is None:
        return None
    v = np.array(list(w), dtype=float)
    n = np.linalg.norm(v)
    return v / n if n > 1e-9 else None


for o in moving:
    if direction(o) is None:
        fail.append(f"{o.name}: no usable withdrawal vector")

if "solids" not in a.skip:
    bad = []
    for o in moving:
        bm = bmesh.new()
        bm.from_mesh(skins[o].mesh)
        ok = all(e.is_manifold and e.is_contiguous for e in bm.edges) and bm.calc_volume(signed=True) > 0
        bm.free()
        if not ok:
            bad.append(o.name)
    fail += [f"{n}: not a closed, outward-wound solid" for n in bad]
    report["solids_failed"] = bad
    print(f"solids: {len(moving) - len(bad)}/{len(moving)} closed", flush=True)

if "contacts" not in a.skip:
    step = a.contact_mm / 1000
    contacts, clashes, allowed = [], [], []
    for u, v in combinations(moving + fixed, 2):
        if u in fixed and v in fixed:
            continue
        su, sv = skins[u], skins[v]
        if (su.lo > sv.hi).any() or (su.hi < sv.lo).any() or not su.tree.overlap(sv.tree):
            continue
        opens = any(
            d is not None and not skins[x].hits(d * step, skins[y])
            for x, y in ((u, v), (v, u)) for d in [direction(x)]
        )
        known = any((u.name.startswith(p) and v.name.startswith(q)) or
                    (u.name.startswith(q) and v.name.startswith(p)) for p, q in a.allow_contact)
        (contacts if opens else allowed if known else clashes).append([u.name, v.name])
    fail += [f"interference {x} / {y} (does not open {a.contact_mm} mm along either withdrawal)"
             for x, y in clashes]
    report["contacts"] = contacts
    report["interference"] = clashes
    report["allowed_interference"] = allowed
    print(f"contacts: {len(contacts)} seated, {len(allowed)} allowed, {len(clashes)} interfering",
          flush=True)

if "paths" not in a.skip:
    samples = [0.1, *range(1, 91), *range(95, 301, 5), *range(310, int(a.travel) + 1, 10)]
    samples = [s for s in samples if s <= a.travel] or [a.travel]
    names = {o.name: o for o in moving}

    def owner(o):
        # Only fasteners follow their owner; a body's owner is just its mount.
        if o.get("category") == "hardware" or "seat" in o:
            return names.get(o.get("owner"))
        return None

    def depth(o):
        d, seen = 0, set()
        while owner(o) and o not in seen:
            seen.add(o)
            o, d = owner(o), d + 1
        return d, o

    def stacked(p, o):
        # Hardware sharing an owner and a seat (bolt over washer) leaves as one stack.
        sp, so = p.get("seat"), o.get("seat")
        return (p.get("owner") is not None and p.get("owner") == o.get("owner")
                and sp is not None and so is not None
                and np.allclose(list(sp), list(so), atol=1e-6))

    def outer(o):
        d = direction(o)
        return float((skins[o].p @ d).max()) if d is not None else 0.0

    def descends(p, o):
        seen = set()
        while owner(p) is not None and p not in seen:
            seen.add(p)
            p = owner(p)
            if p is o:
                return True
        return False

    if a.sequence:
        def slot(o):
            top = depth(o)[1]
            for i, key in enumerate(a.sequence):
                if top.name == key or top.get("part_id") == key:
                    return i
            return len(a.sequence)

        late = sorted({depth(o)[1].name for o in moving if slot(o) == len(a.sequence)})
        if late:
            print(f"paths: {len(late)} bodies not in --sequence; they come out last", flush=True)
        queue = sorted(moving, key=lambda o: (slot(o), -depth(o)[0], -outer(o)))
    elif a.order:
        # Hardware takes its root owner's key and comes out first (deeper = earlier).
        def rank(o, cast=lambda k: k):
            d, top = depth(o)
            k = top.get(a.order)
            return (k is not None, cast(k) if k is not None else "", d, outer(o))

        missing = sorted(o.name for o in moving if depth(o)[1].get(a.order) is None)
        if missing:
            print(f"paths: {len(missing)} parts lack {a.order!r}; they come out last", flush=True)
        try:
            queue = sorted(moving, key=rank, reverse=True)
        except TypeError:  # mixed key types
            queue = sorted(moving, key=lambda o: rank(o, str), reverse=True)
    else:
        queue = moving
    def captive(p):
        return bool(p.get("captive")) and owner(p) is not None

    def carried(p):
        # A washer under a captive screw stays on the owner with it.
        return (not captive(p) and owner(p) is not None
                and any(captive(q) and stacked(q, p) for q in moving if q is not p))

    def release(p):
        r = p.get("release_mm")
        return float(r) if r is not None else a.release_mm

    def sweep(members, d, distances, obstacles):
        """members: [(obj, start offset m)]. First (obstacle, mm) hit, else None."""
        far = d * max(distances) / 1000
        lo = np.min([skins[m].lo + st for m, st in members], 0) + np.minimum(far, 0)
        hi = np.max([skins[m].hi + st for m, st in members], 0) + np.maximum(far, 0)
        cand = [p for p in obstacles if (skins[p].hi >= lo).all() and (skins[p].lo <= hi).all()]
        for mm in distances:
            if not cand:
                return None
            for m, st in members:
                off = st + d * mm / 1000
                hit = next((p for p in cand if skins[m].hits(off, skins[p])), None)
                if hit is not None:
                    return hit, mm
            # Drop obstacles the moving boxes have passed for good.
            off = d * mm / 1000
            mlo = np.min([skins[m].lo + st for m, st in members], 0) + off
            mhi = np.max([skins[m].hi + st for m, st in members], 0) + off
            cand = [p for p in cand if not (
                ((skins[p].hi < mlo) & (d > 0)) | ((skins[p].lo > mhi) & (d < 0))).any()]
        return None

    present = set(moving + fixed)
    blocked = {}
    for o in queue:
        d = direction(o)
        if d is None:
            present.discard(o)
            continue
        if carried(o):
            continue  # leaves with its owner below
        kids = [p for p in moving if (captive(p) or carried(p)) and owner(p) is o]
        unit = [(o, np.zeros(3))] + [
            (p, direction(p) * release(p) / 1000 if captive(p) and direction(p) is not None
             else np.zeros(3)) for p in kids]
        if a.order or a.sequence:
            others = [p for p in present if p is not o]
        else:
            # Each part alone: its own hardware is assumed to be out already.
            others = [p for p in moving + fixed
                      if p is not o and not descends(p, o) and not stacked(p, o)]
        if captive(o):
            # Release only: retract along its own axis; then it leaves with its owner.
            dist = [x for x in samples if x <= release(o)]
            obst = [p for p in others if p is not owner(o) and not stacked(p, o)]
            res = sweep([(o, np.zeros(3))], d, dist, obst) if dist else None
        else:
            obst = [p for p in others if p not in kids]
            if a.kit and owner(o) is not None:
                obst = [p for p in obst if p is not owner(o) and owner(p) is not owner(o)]
            res = sweep(unit, d, samples, obst)
            for p, _ in unit:
                present.discard(p)
        if res:
            blocked[o.name] = [res[0].name, res[1]]
    fail += [f"path {n}: hits {b} at {mm:g} mm" for n, (b, mm) in blocked.items()]
    mode = ("sequence" if a.sequence else f"order {a.order}" if a.order else "each part alone")
    report["paths"] = {"mode": mode,
                       "travel_mm": a.travel, "blocked": blocked,
                       "clear": len(moving) - len(blocked)}
    print(f"paths: {len(moving) - len(blocked)}/{len(moving)} clear over {a.travel:g} mm "
          f"({mode})", flush=True)


def crossed(p, q, r, s):
    pair = geometry.intersect_line_line(Vector(p), Vector(q), Vector(r), Vector(s))
    if pair:
        x, y = pair
        if (x - Vector(p)).dot(x - Vector(q)) <= 0 and (y - Vector(r)).dot(y - Vector(s)) <= 0:
            return (y - x).length
    return float("inf")


def gap(A, B, limit):
    pa = [skins[o] for o in A]
    pb = [skins[o] for o in B]
    best = limit
    for xs, ys in ((pa, pb), (pb, pa)):
        for x in xs:
            for y in ys:
                if (np.maximum(x.lo - y.hi, y.lo - x.hi) > best).any():
                    continue
                for v in x.p:
                    r = y.tree.find_nearest(v, best)
                    if r[3] is not None:
                        best = min(best, r[3])
    for x in pa:
        ex = {tuple(sorted(e)) for t in x.t for e in zip(t, t[1:] + t[:1])}
        ex = np.array(sorted(ex))
        if not len(ex):
            continue
        xe = x.p[ex]
        xlo, xhi = xe.min(1), xe.max(1)
        for y in pb:
            ey = np.array(sorted({tuple(sorted(e)) for t in y.t for e in zip(t, t[1:] + t[:1])}))
            ye = y.p[ey]
            ylo, yhi = ye.min(1), ye.max(1)
            near = ((xlo <= y.hi + best) & (xhi >= y.lo - best)).all(1)
            for i in np.flatnonzero(near):
                ok = ((ylo <= xhi[i] + best) & (yhi >= xlo[i] - best)).all(1)
                for j in np.flatnonzero(ok):
                    best = min(best, crossed(*xe[i], *ye[j]))
    return best


report["clearance_mm"] = {}
for A, B, need in a.clearance:
    need = float(need)
    sa, sb = resolve(A), resolve(B)
    for o in sa + sb:
        skins.setdefault(o, Skin(o))
    sb = [o for o in sb if o not in sa]
    cap = max(need * 4, 200)
    g = gap(sa, sb, cap / 1000) * 1000
    report["clearance_mm"][f"{A} / {B}"] = round(g, 3)
    print(f"clearance {A} / {B}: {'>= ' if g >= cap else ''}{g:.2f} mm (need {need:g})", flush=True)
    if g < need:
        fail.append(f"clearance {A} / {B}: {g:.2f} mm < {need:g} mm")

report["failures"] = fail
if a.json:
    with open(a.json, "w") as f:
        json.dump(report, f, indent=1)
        f.write("\n")
for m in fail[:a.max_lines]:
    print("FAIL " + m)
if len(fail) > a.max_lines:
    print(f"... {len(fail) - a.max_lines} more failures")
print("PASS" if not fail else f"FAIL ({len(fail)})")
sys.exit(1 if fail else 0)
