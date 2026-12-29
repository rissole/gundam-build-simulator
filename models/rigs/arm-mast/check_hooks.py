"""Checks the arm mast's hooks, ram collar and draw screw: blender -b --factory-startup --python-exit-code 1 --python models/rigs/arm-mast/check_hooks.py [-- --out DIR]
Numbers are those of brief-hooks.md and hooks_spec.json, in (x, f, h) = GLB (X, -Z, Y); reading, rooms, solids, edges and planes come from check.py.
--out DIR reads the three new models there; the finished mast's models always come from output/."""
import json, math, sys
from pathlib import Path
sys.dont_write_bytecode = True; HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import numpy as np
from mathutils import Vector
import check as C

SPEC = json.loads((HERE/"hooks_spec.json").read_text()); DONE = HERE/"output"; C.SPEC["models"].update(SPEC["models"])
UP = np.array([[0, 0, -1, 0], [0, 1, 0, 0], [1, 0, 0, 0], [0, 0, 0, 1.]])       # a held tool's own +x stands up: its h points to -x
TIPS = [(s, h) for h in (.12, .44) for s in (1, -1)]                             # the collar's spring tips: side of f, middle height
RIBS = (-112.5, -67.5, -22.5, 22.5, 67.5, 112.5)
ROD, STEM = .033, .039
WELD, STUB_COLLAR = .004, (.018, .060)                                          # a seam's legs; the collar on a grip stub: radius, out to x
LEAD = .2525


def tip_box(s, h, grow=0.): return (np.array((-.0225, min(s*.0265, s*.040), h-.010))-grow, np.array((-.021, max(s*.0265, s*.040), h+.010))+grow)
def mesh(path):
    """{node: (triangles in the model's own (x, f, h), materials)}."""
    g = C.Glb(path); return {n: (C.apply(g.design(n), d.tris @ C.C3.T), d.mats) for n, d in g.nodes.items() if d.tris is not None}
def surface(t, step):
    """Points all over the triangles, no further apart than step, and the triangle of each: in rows along the longest side."""
    pts, of = [np.zeros((0, 3))], [np.zeros(0, int)]
    for i, tri in enumerate(t):
        e = np.linalg.norm(np.roll(tri, -1, 0)-tri, axis=1); k = int(e.argmax()); a, b, c = tri[k], tri[(k+1) % 3], tri[(k+2) % 3]
        if e[k] <= step: pts.append(tri); of.append(np.full(3, i)); continue
        rows = max(math.ceil(np.linalg.norm(np.cross(b-a, c-a))/e[k]/step), 1)
        for j in range(rows+1):
            u = j/rows; n = max(math.ceil(e[k]*(1-u)/step), 1); p, q = a+(c-a)*u, b+(c-b)*u
            pts.append(p+(q-p)*np.linspace(0, 1, n+1)[:, None]); of.append(np.full(n+1, i))
    return np.concatenate(pts), np.concatenate(of)
def off_box(p, lo, hi): return np.linalg.norm(np.maximum(np.maximum(np.array(lo)-p, p-np.array(hi)), 0), axis=1)
def off_rod(p, a, at, r, lo, hi):
    """How far outside a round bar along axis a (0 x, 2 h) through `at`."""
    u, v = [i for i in range(3) if i != a]
    return np.hypot(np.maximum(np.hypot(p[:, u]-at[u], p[:, v]-at[v])-r, 0), np.maximum(np.maximum(lo-p[:, a], p[:, a]-hi), 0))
def without(t, boxes):
    """The triangles with what lies in the boxes cut out of them."""
    out = []
    for tri in t:
        polys = [list(tri)]
        for lo, hi in boxes:
            if np.any(tri.min(0) > hi) or np.any(tri.max(0) < lo): continue
            kept = []
            for rest in polys:
                for a in range(3):
                    for bound, below in ((lo[a], True), (hi[a], False)):
                        if rest:
                            piece = C.clip(rest, a, bound, below)
                            if len(piece) > 2: kept.append(piece)
                            rest = C.clip(rest, a, bound, not below)
            polys = kept
        for p in polys: out += [np.array((p[0], p[k], p[k+1])) for k in range(1, len(p)-1) if np.linalg.norm(np.cross(p[k]-p[0], p[k+1]-p[0])) > 1e-10]
    return np.array(out) if out else np.zeros((0, 3, 3))
def clipped(t, lo, hi):
    """The parts of the triangles inside a box."""
    polys = [C.clip_box(q, lo, hi) for q in t[C.tri_box(t, lo, hi)]]; out = [(q[0], q[k], q[k+1]) for q in polys for k in range(1, len(q)-1)]
    return np.array(out) if out else np.zeros((0, 3, 3))
def cast(model, o, d):
    """(point, distance, material) of the first face from o along d, or None."""
    hit = model.ray(tuple(o), tuple(d)); return None if hit is None else (np.array(o, float)+np.array(d, float)*hit[0], hit[0], hit[1])
def worst(found):
    """One line's worth of a list of (how far out, text)."""
    return f"{max(found)[1]}" + (f" ({len(found)} places)" if len(found) > 1 else "")


# --- the collar ---------------------------------------------------------------------------------
def inside_collar(p):
    """How far points stand into the bore or the mouth."""
    x, f, h = p.T; bore = np.where(h > .0246, .036, .0345)-np.hypot(x, f); mouth = np.where(x < 0, .0345-np.abs(f), -1.)
    band = (h > -.0006) & (h < .5566); return np.where(band, bore, -1.), np.where(band, mouth, -1.)


def collar(t, mats, bad):
    p, of = surface(t, .003); x, f, h = p.T; r = np.hypot(x, f)
    tube = off_rod(p, 2, (0, 0, 0), .046, 0, .556); head = off_rod(p, 2, (0, 0, 0), .128, .540, .556)
    ribs = []
    for a in RIBS:
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        ribs.append(off_box(np.stack((x*c+f*s, f*c-x*s, h), 1), (0, -.006, .480), (.118, .006, .540)))
    ribs += [off_box(p, (-.118, min(s*.036, s*.050), .480), (0, max(s*.036, s*.050), .540)) for s in (1, -1)]
    ribs = np.min(ribs, 0)
    grip = [off_rod(p, 2, (.105, 0, 0), .013, .20, .35)]+[off_rod(p, 0, (0, 0, z), .010, .036, .105) for z in (.205, .345)]+[off_rod(p, 0, (0, 0, z), STUB_COLLAR[0], .036, STUB_COLLAR[1]) for z in (.205, .345)]
    far = np.min([tube, head, ribs]+grip, 0); far[(ribs <= WELD) & (np.minimum(tube, head) <= WELD)] = 0          # weld seams in the corners
    steel = mats[of] == "steel"; far = np.where(steel, np.minimum(far, off_rod(p, 2, (0, 0, 0), .050, 0, .556)), far)
    over = np.nonzero(far > .0006)[0]
    if len(over):
        i = over[far[over].argmax()]; bad(f"{len(np.unique(p[over].round(3), axis=0))} points outside the brief's solids, worst {far[i]*1000:.1f} mm ({mats[of[i]]}) at {C.fmt(p[i])}"+(": only steel leaves and rivets reach r .050" if r[i] <= .0506 else ""))
    bore, mouth = inside_collar(p); deep = np.maximum(bore, mouth)
    tip = np.zeros(len(p), bool)
    for s, z in TIPS: tip |= off_box(p, *tip_box(s, z)) <= .0006
    for what, mine in (("mouth", mouth >= bore), ("bore", bore > mouth)):
        wrong = np.nonzero((deep > .0006) & ~tip & mine)[0]
        if len(wrong):
            i = wrong[deep[wrong].argmax()]; bad(f"something stands in the {what}, {deep[i]*1000:.1f} mm past its wall ({mats[of[i]]}) at {C.fmt(p[i])}")

    m = C.Model({"c": t}, {"c": mats})
    def radius(what, want, o, d, got):
        found = []
        for o_, d_ in zip(o, d):
            hit = cast(m, o_, d_)
            if hit is None: found.append((9, f"{what}: nothing on the ray from {C.fmt(o_)}"))
            elif abs(got(hit)-want) > .0006: found.append((abs(got(hit)-want), f"{what}: {got(hit):.4f}, not {want}, at {C.fmt(hit[0])}"))
        if found: bad(worst(found))
    way = lambda a: np.array((math.cos(math.radians(a)), math.sin(math.radians(a)), 0.))
    half = range(-80, 81, 10)
    radius("foot bore, radius", .0345, [(0, 0, .012)]*len(half), [way(a) for a in half], lambda q: q[1])
    for z in (.06, .28, .50): radius(f"bore at h {z}, radius", .036, [(0, 0, z)]*len(half), [way(a) for a in half], lambda q: q[1])
    for z in (.012, .06, .30, .50, .548): radius(f"mouth at h {z}, half width", .0345, [(-.02, 0, z)]*2, [(0, 1, 0), (0, -1, 0)], lambda q: q[1])

    ring = t.reshape(-1, 3); ring = ring[(ring[:, 2] > .5395) & (ring[:, 2] < .5565)]
    far_r = np.hypot(ring[:, 0], ring[:, 1]).max() if len(ring) else 0
    if abs(far_r-.128) > .0006: bad(f"head radius {far_r:.4f}, not .128")
    found = []
    for a in range(-155, 156, 5):
        hit = cast(m, way(a)*.2+(0, 0, .548), -way(a)); got = 0 if hit is None else .2-hit[1]
        if not .128*math.cos(math.pi/24)-.0006 <= got <= .1286: found.append((abs(got-.128), f"head not round to r .128: r {got:.4f} at {a} degrees from +x"))
    if found: bad(worst(found))
    found, n = [], 0
    for rr in (.055, .075, .095, .112):
        for a in range(-180, 180, 15):
            o = way(a)*rr+(0, 0, .65)
            if o[0] < 0 and abs(o[1]) < .040: continue
            n += 1; hit = cast(m, o, (0, 0, -1))
            if hit is None or abs(hit[0][2]-.556) > .0006 or hit[2] != "steel": found.append((9 if hit is None else 1, f"head top is not bare steel at h .556: "+("open" if hit is None else f"{hit[2]} at h {hit[0][2]:.4f}")+f", x {o[0]:.3f}, f {o[1]:.3f}"))
    if found: bad(f"{len(found)} of {n} places: {max(found)[1]}")

    def rib(name, trials):
        for o, d, ok in trials:
            hit = cast(m, o, d)
            if hit is None or not ok(hit): bad(f"rib {name}: "+("missing" if hit is None else f"wrong, met at {C.fmt(hit[0])}")+" (12 thick, or f .036 to .050 by the mouth; h .480 to .540, out to .118)"); return
    near = lambda want: lambda q: abs(q[1]-want) <= .0006
    for a in RIBS:
        u = way(a); v = np.array((-u[1], u[0], 0)); c = u*.075+(0, 0, .51)
        rib(f"at {a} degrees from +x", [(c+v*.025, -v, near(.019)), (c-v*.025, v, near(.019)), (u*.06+(0, 0, .44), (0, 0, 1), near(.040)),
                                        (u*.2+(0, 0, .533), -u, lambda q: .2-q[1] >= .1174)])
    for s in (1, -1):
        rib(f"beside the mouth, f {'+' if s > 0 else '-'}", [((-.08, s*.08, .51), (0, -s, 0), near(.030)), ((-.08, 0, .51), (0, s, 0), near(.036)), ((-.06, s*.043, .44), (0, 0, 1), near(.040)),
                                                            ((-.2, s*.043, .533), (1, 0, 0), lambda q: q[0][0] <= -.1174)])

    for s, z in TIPS:
        name = f"spring tip at h {z}, f {'+' if s > 0 else '-'}"; found = []
        for o, d, ax, want, tol in (((-.02175, 0, z), (0, s, 0), 1, s*.0265, .0006), ((-.04, s*.030, z), (1, 0, 0), 0, -.0225, .0004), ((0, s*.030, z), (-1, 0, 0), 0, -.021, .0004),
                                    ((-.02175, s*.030, z+.04), (0, 0, -1), 2, z+.010, .0006), ((-.02175, s*.030, z-.04), (0, 0, 1), 2, z-.010, .0006)):
            hit = cast(m, o, d)
            if hit is None or abs(hit[0][ax]-want) > tol or hit[2] != "steel": found.append("nothing there" if hit is None else f"{'xfh'[ax]} {hit[0][ax]:.4f} not {want:.4f} ({hit[2]})")
        if found: bad(f"{name}: not at its place, {found[0]}")

    mouth_or_bore = np.maximum(*inside_collar(p)) > .0006                        # collar at work, home: the tips behind the rod
    for s, z in TIPS:
        q = p[mouth_or_bore & (f*s > 0) & (np.abs(h-z) < .03)]; name = f"collar home: the spring tip at h {z}, f {'+' if s > 0 else '-'}"
        if not len(q): bad(f"{name} doesn't reach into the mouth"); continue
        if q[:, 0].max() > -.005: bad(f"{name} doesn't stand behind the rod's widest place (x {q[:, 0].max():.4f}, on the mouth's side of 0)")
        if np.abs(q[:, 1]).min() > .030: bad(f"{name} holds nothing: reaches in to |f| {np.abs(q[:, 1]).min():.4f}, the rod is {ROD} half wide")
        cut = ROD-np.hypot(q[:, 0], q[:, 1]).min()
        if cut > 0: bad(f"{name} cuts the rod by {cut*1000:.1f} mm")

    bare = without(t, [tip_box(s, z, .0006) for s, z in TIPS]); todo = {"rod": (ROD, (0, 1.2)), "stem": (STEM, (-.6, -.0002))}
    for i in range(120, -1, -1):
        d = i*.005
        for name, (rr, rng) in list(todo.items()):
            hits = C.near_round(bare, "h", (-d, 0, 0), rr-.00001, rng)
            if not hits: continue
            dist, poly = min(hits, key=lambda q: q[0]); del todo[name]
            bad(f"pushed onto the rod, {d*1000:.0f} mm from home: meets the {name} {(rr-dist)*1000:.1f} mm deep at {C.fmt(np.mean(poly, axis=0))} on the collar")


# --- the draw screw -----------------------------------------------------------------------------
def screw(t, plate, bad):
    near_end = [C.clip(list(q), 0, -.0002, True) for q in t if q[:, 0].min() < -.0002]
    near_end = np.array([(q[0], q[k], q[k+1]) for q in near_end for k in range(1, len(q)-1)])
    m = C.Model({"s": t}, {"s": np.array(["steel"]*len(t), object)})
    if len(near_end):
        p = surface(near_end, .001)[0]; x, f, h = p.T; r = np.hypot(f, h)
        nose = np.maximum.reduce([-.056-x, r-.0125, (r-.0095-(x+.056))/math.sqrt(2)])
        lug = np.maximum.reduce([-.039-x, x+.027, np.abs(f)-.0035, r-.0175]); out = np.minimum(nose, lug)
        if (out > .0002).any():
            i = out.argmax(); bad(f"nose and lugs: {len(np.unique(p[out > .0002].round(4), axis=0))} points outside the brief's shape, worst {out[i]*1000:.2f} mm at {C.fmt(p[i])}")
    def faces(what, trials):
        """trials: (from, along, value of the hit's point, wanted)"""
        found = []
        for o, d, get, want in trials:
            hit = cast(m, o, d)
            if hit is None: found.append((9, f"{what}: nothing on the ray from {C.fmt(o)}"))
            elif abs(get(hit[0])-want) > .0002: found.append((abs(get(hit[0])-want), f"{what}: {get(hit[0]):.4f}, not {want:.4f}, at {C.fmt(hit[0])}"))
        if found: bad(worst(found))
    way = lambda a: np.array((0., math.cos(math.radians(a)), math.sin(math.radians(a))))
    round_at = lambda x: [((x, *(way(a)*.03)[1:]), -way(a), lambda q: math.hypot(q[1], q[2]), .0125) for a in range(0, 360, 15)]
    faces("nose radius", [q for x in (-.050, -.045, -.020, -.010, -.004) for q in round_at(x)])
    faces("nose's 3 mm bevel, radius", [(o, d, g, .011) for o, d, g, _ in round_at(-.0545)])
    faces("nose's end, x", [((-.08, f, h), (1, 0, 0), lambda q: q[0], -.056) for f, h in ((0, 0), (.006, 0), (-.006, 0), (0, .006), (0, -.006))])
    for s in (1, -1):
        name = f"lug on the {'+' if s > 0 else '-'}h side"
        faces(f"{name}, radius", [((x, 0, s*.03), (0, 0, -s), lambda q: abs(q[2]), .0175) for x in (-.037, -.033, -.029)])
        faces(f"{name}, half width in f", [((-.033, k*.02, s*.015), (0, -k, 0), lambda q: abs(q[1]), .0035) for k in (1, -1)])
        faces(f"{name}, x", [((-.07, 0, s*.015), (1, 0, 0), lambda q: q[0], -.039), ((-.002, 0, s*.015), (-1, 0, 0), lambda q: q[0], -.027)])

    def radii(x, step):
        out = []
        for a in range(0, 360, step):
            hit = cast(m, (x, *(way(a)*.045)[1:]), -way(a)); out.append(0 if hit is None else .045-hit[1])
        return np.array(out)
    for x in (.03, .08, .13):
        R = radii(x, 10)
        if R.max() > .0302 or R.min() < .0294: bad(f"plain journal at x {x}: radius {R.min():.4f} to {R.max():.4f}, not .030"); break
    def ribs(x):
        """The middle angle of each raised run, from +f towards +h."""
        R = radii(x, 2); high = R > .028
        if high.all() or not high.any(): bad(f"thread at x {x}: no ribs, radius {R.min():.4f} to {R.max():.4f}"); return None
        k = int(np.nonzero(~high)[0][0]); R, high = np.roll(R, -k), np.roll(high, -k)
        edges = np.diff(np.concatenate((high, [False])).astype(int)); starts, ends = np.nonzero(edges == 1)[0]+1, np.nonzero(edges == -1)[0]+1
        if len(starts) != 4: bad(f"thread at x {x}: {len(starts)} ribs round it, not four starts"); return None
        both, after = np.concatenate((R, R)), list(starts[1:])+[len(R)+starts[0]]; tops = [R[a:b].max() for a, b in zip(starts, ends)]; cores = [both[a:b].min() for a, b in zip(ends, after)]
        if min(tops) < .0294 or max(tops) > .0302: bad(f"thread at x {x}: rib tops at radius {min(tops):.4f} to {max(tops):.4f}, not .030"); return None
        if min(cores) < .0254 or max(cores) > .0266: bad(f"thread at x {x}: core radius {min(cores):.4f} to {max(cores):.4f}, not .026"); return None
        return [((a+b-1)/2+k)*2 % 360 for a, b in zip(starts, ends)]
    first = ribs(.20)
    if first:
        for x in (.16, .2125, .33, .47, .61, .75, .89, 1.03, 1.17, 1.23):
            got = ribs(x)
            if got is None: break
            turned = -360*(x-.20)/LEAD                                            # left-hand: the ribs turn from +h towards +f along +x
            off = max((((g-first[0]-turned+45) % 90)-45 for g in got), key=abs)
            if abs(off) > 6: bad(f"thread at x {x}: ribs {off:+.0f} degrees ({off/360*LEAD*1000:+.1f} mm of way) from a left-hand four-start thread of {LEAD} a turn"); break

    lo, hi = plate[:, :, 0].min(), plate[:, :, 0].max()
    hits = C.near_round(plate, "x", (0, 0, 0), .030-.00001, (lo, hi))
    if hits:
        dist, poly = min(hits, key=lambda q: q[0]); bad(f"nut plate: its hole is not free of the screw's Ø60, {(.030-dist)*1000:.1f} mm into it at {C.fmt(np.mean(poly, axis=0))}")
    a, b = Thing("nut plate", plate), Thing("screw", t)
    for i in range(102):
        found = cut(a, b, np.array((-i*.01, 0, 0)))
        if found: bad(f"nut plate slid {i*10} mm: cuts the screw {found[0]*1000:.1f} mm deep at {C.fmt(found[1])}"); break


# --- the rack and everything in it --------------------------------------------------------------
class Thing:
    def __init__(self, name, t, spare=()):
        """spare: boxes of t that give way (the collar's spring tips): a moving thing is compared without them."""
        self.name, self.t = name, t; self.solids = C.solids(t)[0]; self.tree = C.bvh(t)
        self.moving = without(t, spare) if spare else t
        self.points = [next((v for v in s.v if not any(np.all((v >= lo) & (v <= hi)) for lo, hi in spare)), s.v[0]) for s in self.solids]
        self.lo, self.hi = t.reshape(-1, 3).min(0), t.reshape(-1, 3).max(0)
        self.points, self.firsts = np.array(self.points), np.array([s.v[0] for s in self.solids])


def crossing(a, b):
    """How far the corners of each a lie on both sides of its b's plane."""
    n = np.cross(b[:, 1]-b[:, 0], b[:, 2]-b[:, 0]); n /= np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]
    d = np.einsum("ikj,ij->ik", a-b[:, :1], n); return np.minimum(d.max(1).clip(0), (-d.min(1)).clip(0))


def shared(a, b):
    """How long the line is along which each a and its b pass through each other; 0 if they only meet at a point or an edge end."""
    unit = lambda v: v/np.maximum(np.linalg.norm(v, axis=1), 1e-12)[:, None]
    na, nb = (unit(np.cross(t[:, 1]-t[:, 0], t[:, 2]-t[:, 0])) for t in (a, b)); way = unit(np.cross(na, nb))
    def span(t, o, n):
        d = np.einsum("ikj,ij->ik", t-o[:, None], n); d[np.abs(d) < 1e-6] = 0; e, q = np.roll(d, -1, 1), np.roll(t, -1, 1)
        part = np.where((d*e <= 0) & (d != e), d/np.where(d != e, d-e, 1), np.nan)
        s = np.einsum("ikj,ij->ik", t+(q-t)*part[:, :, None], way); none = np.isnan(s)
        return np.where(none, np.inf, s).min(1), np.where(none, -np.inf, s).max(1)
    (al, ah), (bl, bh) = span(a, b[:, 0], nb), span(b, a[:, 0], na); return np.minimum(ah, bh)-np.maximum(al, bl)


def held_in(thing, p): return any(s.holds(p) for s in thing.solids)


def buried(thing, p):
    """How deep p lies inside thing; 0 outside it, or on its skin."""
    if not held_in(thing, p): return 0.
    q = thing.tree.find_nearest(Vector(p))[3]; return q if q > .0002 else 0.


def cut(a, b, d):
    """(depth, place in b's frame) where thing a, shifted by d, cuts thing b; None if it only touches or stays clear."""
    if np.any(a.lo+d > b.hi) or np.any(b.lo > a.hi+d): return None
    ta = a.moving+d; pairs = C.bvh(ta).overlap(b.tree)
    if pairs:
        i, j = np.array(pairs).T; by = np.minimum(crossing(ta[i], b.t[j]), crossing(b.t[j], ta[i])); keep = (by > .0002) & (shared(ta[i], b.t[j]) > .0002)
        if keep.any():
            i, j, by = i[keep], j[keep], by[keep]; depth, place = 0., ta[i[by.argmax()]].mean(0)
            lo, hi = np.maximum(a.lo+d, b.lo), np.minimum(a.hi+d, b.hi)
            for t, other, shift in ((ta[np.unique(i)], b, np.zeros(3)), (b.t[np.unique(j)], a, -d)):
                pts = surface(clipped(t, lo, hi), .004)[0]
                for p in pts[::max(1, len(pts)//1500)]:
                    q = buried(other, p+shift)
                    if q > depth: depth, place = q, p
            return (depth or float(by.max()), place)
    for v in a.points[np.all((a.points+d >= b.lo) & (a.points+d <= b.hi), 1)]:       # or one whole inside the other
        q = buried(b, v+d)
        if q: return (q, v+d)
    for v in b.firsts[np.all((b.firsts-d >= a.lo) & (b.firsts-d <= a.hi), 1)]:
        q = buried(a, v-d)
        if q: return (q, v)


def rack(hooks, collar_t, tools, bad):
    """tools: the draw screw's triangles with its nut plate and wheel, or None."""
    tower = Thing("tower", np.concatenate([t for t, _ in mesh(DONE/"mast_tower.glb").values()])); hoist = Thing("hoist", np.concatenate([t for t, _ in mesh(DONE/"mast_hoist.glb").values()]))
    held = SPEC["held"]
    stand = lambda name, t: C.apply(C.move(*held[name]["axis"], held[name]["stands"]) @ UP, t)
    things = {k: Thing(k,stand(k,np.concatenate([t for t,_ in mesh(DONE/(held[k]["model"]+".glb")).values()])))
              for k in ("tie bar","turning bar")}
    if tools is not None: things["draw screw"] = Thing("draw screw", stand("draw screw", tools))
    collars = {}
    if collar_t is not None:
        for side, name in ((1, "right collar"), (-1, "left collar")):
            at = SPEC["models"]["mast_hooks"]["nodes"]["Rest_Collar_R" if side > 0 else "Rest_Collar_L"]["at"]
            put = C.move(*at) @ C.turn("h", 0 if side > 0 else 180)
            boxes = []
            for s, z in TIPS:
                lo, hi = tip_box(s, z, .0006); q = C.apply(put, np.array((lo, hi))); boxes.append((q.min(0), q.max(0)))
            things[name] = Thing(name, C.apply(put, collar_t), boxes); collars[name] = side
    fixed = [tower, hoist]+([Thing("rack", hooks)] if hooks is not None else [])
    seat = np.array((0, 0, .001)); names = list(things)                          # a thing on its seat is taken 1 mm up
    for i, na in enumerate(names):                                                # everything in its place, spring tips too
        a = things[na]; bare, a.moving = a.moving, a.t
        for other in fixed+[things[k] for k in names[i+1:]]:
            up = seat if other.name in things else np.zeros(3); found = cut(a, other, seat-up)
            if found: bad(f"at rest the {na} cuts the {other.name} {found[0]*1000:.1f} mm deep at {C.fmt(found[1]+up)}")
        a.moving = bare
    if hooks is not None:
        for other in (tower, hoist):
            found = cut(fixed[-1], other, np.zeros(3))
            if found: bad(f"the rack cuts the {other.name} {found[0]*1000:.1f} mm deep at {C.fmt(found[1])}")

    def draw(name, way, label):
        todo = fixed+[things[k] for k in names if k != name]
        for d in way:
            for other in list(todo):
                up = seat if other.name in things else np.zeros(3); found = cut(things[name], other, d-up)
                if found: todo.remove(other); bad(f"{label(d)}: the {name} cuts the {other.name} {found[0]*1000:.1f} mm deep at {C.fmt(found[1]+up)}")
    for name in names:
        if name in collars:
            draw(name, [np.array((collars[name]*i*.01, 0, .001)) for i in range(61)], lambda d: f"drawn {abs(d[0])*1000:.0f} mm off its rest")
        else:
            lift = held[name]["lift"]; ups = [.001]+[k*.01 for k in range(1, int(lift/.01+.5)+1)]
            draw(name, [np.array((0, 0, z)) for z in ups]+[np.array((i*.01, 0, lift)) for i in range(1, 61)], lambda d: f"lifted {d[2]*1000:.0f} mm, {d[0]*1000:.0f} mm out")

    if hooks is None: return
    near = []                                                                     # 8 mm between rack and tower, but for the plates on the uprights
    for side in (1, -1):
        parts = [C.clip(list(q*(side, 1, 1)), 0, .73, False) for q in hooks if (q[:, 0]*side).max() > .73]
        t = np.array([(q[0], q[k], q[k+1]) for q in parts for k in range(1, len(q)-1)])
        if not len(t): continue
        t = t*(side, 1, 1); mine = C.bvh(t); lo, hi = t.reshape(-1, 3).min(0)-.01, t.reshape(-1, 3).max(0)+.01
        for p in surface(t, .004)[0]:
            hit = tower.tree.find_nearest(Vector(p), .00799)
            if hit[0] is not None: near.append((hit[3], p))
        for p in surface(clipped(tower.t, lo, hi), .004)[0]:
            if p[0]*side < .73: continue
            hit = mine.find_nearest(Vector(p), .00799)
            if hit[0] is not None: near.append((hit[3], np.array(hit[0])))
    if near:
        d, p = min(near, key=lambda q: q[0]); bad(f"the rack comes {d*1000:.1f} mm from the tower at {C.fmt(p)}, 8 mm asked")


def main(argv):
    out = Path(argv[argv.index("--out")+1]).resolve() if "--out" in argv else DONE
    failed, sizes = [], []
    def said(who): return lambda text: failed.append(f"{who}: {text}")
    hang = C.floating; slab = lambda lo, hi: C.solids(box_tris(lo, hi))[0]
    mast = slab((-.70, -1.90, .02), (-.69, -1.40, 8.5))+slab((.69, -1.90, .02), (.70, -1.40, 8.5))+slab((-.695, -1.90, .02), (.695, -1.88, 8.5))
    C.OUT = out
    for name in ("mast_hooks", "ram_collar", "draw_screw"):
        C.floating = (lambda sol, stands: hang(sol+mast, stands)) if name == "mast_hooks" else hang      # the rack hangs on the mast's uprights
        got = C.check_model(name, said(name))
        if got: sizes.append(f"{name}: {got[0]} triangles, {got[1]:.1f} KB")
    C.floating = hang
    load = lambda name: mesh(out/f"{name}.glb") if (out/f"{name}.glb").exists() else {}
    hooks, ring, tool = load("mast_hooks"), load("ram_collar"), load("draw_screw")
    hooks_t = np.concatenate([t for t, _ in hooks.values()]) if hooks else None
    ring_t = np.concatenate([t for t, _ in ring.values()]) if ring else None
    if ring: collar(ring_t, np.concatenate([m for _, m in ring.values()]), said("ram_collar"))
    tools = None
    if "Draw_Screw" in tool and "Nut_Plate" in tool:
        screw(tool["Draw_Screw"][0], tool["Nut_Plate"][0], said("draw_screw"))
        g = C.Glb(out/"draw_screw.glb")
        if "Mount_Wheel" in g.nodes:
            wheel = C.apply(g.design("Mount_Wheel"), C.Glb(C.KIT/"hand_wheel.glb").nodes["Wheel"].tris @ C.C3.T)
            tools = np.concatenate((tool["Draw_Screw"][0], tool["Nut_Plate"][0], wheel))
    rack(hooks_t, ring_t, tools, said("rack"))
    for line in failed[:40]: print("NO", line)
    if len(failed) > 40: print(f"... and {len(failed)-40} more")
    for line in sizes: print(line)
    print("ALL PASS" if not failed else f"FAILED {len(failed)}")
    sys.exit(1 if failed else 0)


def box_tris(lo, hi):
    v = np.array([(x, f, h) for x in (lo[0], hi[0]) for f in (lo[1], hi[1]) for h in (lo[2], hi[2])], float)
    q = ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3))
    return v[np.array([t for a, b, c, d in q for t in ((a, b, c), (a, c, d))])]


if __name__ == "__main__":
    main(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else [])
