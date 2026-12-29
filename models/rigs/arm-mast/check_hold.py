"""Checks the arm mast's two elbow holds: blender -b --factory-startup --python-exit-code 1 --python models/rigs/arm-mast/check_hold.py [-- --out DIR]
Numbers are those of brief-hold.md and hold_spec.json, in (x, f, h) = GLB (X, -Z, Y); reading, solids, edges and planes come from check.py. The left hold is
checked mirrored, against the mirrored mast."""
import json, math, sys
from pathlib import Path
sys.dont_write_bytecode = True; HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import numpy as np
import check as C
SPEC = json.loads((HERE/"hold_spec.json").read_text()); LIM = {k: (*v["triangles"], v["kb"]) for k, v in SPEC["limits"].items()}; MATS = {"red","yellow", "slate", "deep_slate", "steel", "graphite", "rubber", "bronze"}; T = "steel"
RUN1, RUN2, DROP, OPEN, LIFT, OVER = SPEC["travel"].values(); OUT_ = RUN1+RUN2      # stage 1, stage 2, carrier down, shoe, pin; hard stop beyond the last place
R90 = [[0, 0, 1], [0, 1, 0], [-1, 0, 0]]; L90 = [[0, 0, -1], [0, 1, 0], [1, 0, 0]]; GRIP = [[0, 1, 0], [1, 0, 0], [0, 0, -1]]                  # GLB axes: a kit part's own on the hold's
NODES = {k: (v["parent"], v["at"]) for k, v in SPEC["nodes"].items()}; RIGHT = {k for k, v in SPEC["nodes"].items() if v.get("right")}
EMPTY = {"Mount_Lamp": R90, "Hand": np.eye(3), "Mount_Wheel": R90, "Pull": np.eye(3)}
# node, piece (* on the right hold only), colour, x, f, h from and to, on the node: the solids of that colour inside the box have to fill it from face to face
PIECES = [(k, "*"*("right" in q)+n, q["mat"], *q["x"], *q["f"], *q["h"]) for k, v in SPEC["pieces"].items() for n, q in v.items()]
ROOMS = {k: [sum(b, []) for b in v] for k, v in SPEC["details"].items()}; HEADS = [(k, v["node"], v["count"], sum(v["box"], [])) for k, v in SPEC["bolts"].items()]

def shift(p): m = np.eye(4); m[:3, 3] = p; return m
def turned(r, p): m = np.eye(4); m[:3, :3] = C.C3 @ np.array(r, float) @ C.C3.T; m[:3, 3] = p; return m
def lohi(b): b = np.array(b, float).reshape(3, 2); return b[:, 0], b[:, 1]
def mm(v): return f"{v*1000:.1f} mm"
def dense(t, step):
    """Points on the triangles' corners and edges, no further apart than step."""
    out = [t.reshape(-1, 3)]
    for i in range(3):
        a, b = t[:, i], t[:, (i+1) % 3]; n = np.ceil(np.linalg.norm(b-a, axis=1)/step).astype(int)
        for k in range(2, n.max(initial=0)+1): m = n == k; out += [a[m]+(b[m]-a[m])*j/k for j in range(1, k)]
    return np.concatenate(out)
def rim():
    """The elbow's drum end that the shoe takes, round 0: radius 0.25, |x| to 0.610."""
    n = 128; w = np.arange(n)*2*math.pi/n; ring = lambda x: np.stack((np.full(n, x), .2499*np.cos(w), .2499*np.sin(w)), 1); a, b = ring(.40), ring(.610); c, d = np.roll(a, -1, 0), np.roll(b, -1, 0); e = np.tile([.61, 0, 0], (n, 1))
    return np.concatenate((np.stack((a, b, d), 1), np.stack((a, d, c), 1), np.stack((b, e, d), 1)))
def drum(a): return .20+.50*math.sin(math.radians(a/2)), 1.75-.50*math.cos(math.radians(a/2))


def pose(way=0, down=0, shut=0, pin=0):
    """Every node's place in the mast: way out from the parked place, carrier down, shoe pushed in, pin lifted."""
    u = way/OUT_; go = {"Stage1": (0, RUN1*u, 0), "Stage2": (0, RUN2*u, 0), "Carrier": (0, 0, -down), "Shoe": (-shut, 0, 0), "Pin": (0, 0, pin)}; W = {}
    for n, (up, at, *_) in NODES.items():
        W[n] = (W[up] if up else np.eye(4)) @ shift(np.array(at, float)+go.get(n, 0))
        if n in EMPTY: W[n] = W[n] @ turned(EMPTY[n], (0, 0, 0))
    W["Reel"] = W["Reel"] @ C.turn("x", -math.degrees(way/.062)); W["Hose"] = W["Hose"] @ np.diag([1, (.149+way)/.149, 1, 1]); W["Spring"] = W["Spring"] @ np.diag([1, 1, (.0996+down)/.0996, 1]); return W


def journey():
    """Drawn out, shut, pinned, down to straight, opened, sprung up, home; and to the hard stop."""
    f0 = -.846; f1, h1 = drum(90); w = lambda a: drum(a)[0]-f0; d = lambda a: 1.3964-min(1.3964, drum(a)[1]); full, low = w(90), w(0)
    for i in range(141): yield f"drawn out {full*i/140:.3f}", dict(way=full*i/140), 90
    yield "at the hard stop", dict(way=full+OVER), None
    for i in range(11): yield f"the pin lifted {2*i} mm", dict(way=full, pin=LIFT*i/10), 90
    for i in range(86): yield f"the shoe pushed in {2*i} mm", dict(way=full, shut=OPEN*i/85, pin=LIFT), 90
    for i in range(11): yield f"the pin {2*(10-i)} mm up on the shut shoe", dict(way=full, shut=OPEN, pin=LIFT*(10-i)/10), 90
    for i in range(181): a = 90-i/2; yield f"the elbow at {a} degrees", dict(way=w(a), down=d(a), shut=OPEN), a
    for i in range(86): yield f"the shoe pulled out {2*i} mm at straight", dict(way=low, down=DROP, shut=OPEN*(1-i/85), pin=LIFT), 0
    for i in range(74): yield f"the carrier {2*(73-i)} mm down, sprung up", dict(way=low, down=DROP*(73-i)/73), 0


def read(name, out, bad):
    g = C.Glb(out/f"{name}.glb"); left = name.endswith("_l"); flip = np.array([-1 if left else 1, 1, 1]); P = {}; M = {}
    if g.twice: bad.append(f"two nodes share a name: {g.twice[:3]}")
    want = {n: v for n, v in NODES.items() if not (left and n in RIGHT)}; [bad.append(f"node {n} is not in the brief") for n in g.nodes if n not in want]
    for n, (up, at) in want.items():
        d = g.nodes.get(n)
        if d is None: bad.append(f"node {n} is missing"); continue
        here = (C.C3 @ d.local[:3, 3])*flip; r = L90 if left and n == "Mount_Lamp" else EMPTY.get(n, np.eye(3))
        if d.parent != up: bad.append(f"{n} hangs on {d.parent}, not {up}")
        if np.abs(here-at).max() > .0004: bad.append(f"{n} stands at {np.round(here, 4)} on {up}, not {at}")
        if not np.allclose(d.local[:3, :3], r, atol=1e-3): bad.append(f"{n} is turned or scaled wrongly at rest")
        if n in EMPTY: d.tris is not None and bad.append(f"{n} must be an empty"); continue
        if d.tris is None: bad.append(f"{n} has no mesh"); continue
        t = (d.tris @ C.C3.T)*flip; P[n] = t[:, ::-1] if left else t; M[n] = d.mats
    return g, P, M


def build(name, g, P, M, bad):
    left = name.endswith("_l"); far = {}
    for n, t in P.items():
        if n != "Pin" and "red" in M[n]: bad.append(f"{n}: red is reserved for the pin")
        for x in set(M[n])-MATS: bad.append(f"{n}: material {x}")
        sol, open_ = C.solids(t); len(open_) and bad.append(f"{n}: {len(open_)} open edges, one at {C.fmt(open_[0])}")
        loose = C.floating(sol, False); loose and bad.append(f"{n}: {len(loose)} loose solids, one at {C.fmt(loose[0][1])}")
        inside = [s for s in sol if s.vol <= 0]; inside and bad.append(f"{n}: {len(inside)} solids inside out, one at {C.fmt(inside[0].lo)}")
        sq = C.square_edges(sol); sq and bad.append(f"{n}: {len(sq)} square edges, one at {C.fmt(sq[0][1])}"); flat = C.one_plane(t, M[n], sol)
        for k, v in flat.items(): bad.append(f"{n}: two colours in one plane, {k} at {C.fmt(v[0])}")
        mats = {}; key = {tuple(np.round(c, 5)): m for c, m in zip(t.mean(1), M[n])}
        for s in sol: s.mat = key.get(tuple(np.round(s.t[0].mean(0), 5)), "")
        rooms = [lohi(q[3:]) for q in PIECES if q[0] == n and not (left and q[1][0] == "*")]+[lohi(r) for r in ROOMS.get(n, []) if not (left and n == "Carrier" and r[2] == -.110)]
        p = dense(t, .02); over = np.min([np.maximum(np.maximum(a-p, p-b), 0).max(1) for a, b in rooms], axis=0); k = over.argmax()
        if over[k] > .0006: bad.append(f"{n} leaves its rooms by {mm(over[k])} at {C.fmt(p[k])}")
        for node, what, mat, *box in PIECES:
            if node != n or (left and what[0] == "*"): continue
            a, b = lohi(box); q = [s for s in sol if s.mat == mat and (s.lo > a-.0009).all() and (s.hi < b+.0009).all()]; say = f"{n}: {what.strip('*')}, {mat}, x {box[0]} to {box[1]}, f {box[2]} to {box[3]}, h {box[4]} to {box[5]}"
            if not q: bad.append(say+": not there"); continue
            short = max((np.min([s.lo for s in q], 0)-a).max(), (b-np.max([s.hi for s in q], 0)).max()); short > .0016 and bad.append(say+f": {mm(short)} short")
        for what, node, count, box in HEADS:
            if node == n:
                a, b = lohi(box); k = sum(s.mat == T and (s.lo > a-.0009).all() and (s.hi < b+.0009).all() for s in sol); k < count and bad.append(f"{what}: {k}, {count} asked")
    tris = sum(len(t) for t in P.values()); lo, hi, kb = LIM[name]; lo <= tris <= hi or bad.append(f"{tris} triangles, {lo} to {hi} asked"); g.kb > kb and bad.append(f"{g.kb:.0f} KB, {kb} allowed"); g.textured and bad.append("it carries textures")
    return f"{tris} triangles, {g.kb:.0f} KB"


def bearing(P, bad):
    """What has to touch: linings round the drum, lips before it, feet's hollow sleeve and stage."""
    t = P["Shoe"]; b = C.bvh(t)
    for what, o, d, want in [("sole lining under the drum", (.58, 0, -.1), (0, 0, -1), .1505), ("front lining before the drum", (.58, 0, -.02), (0, 1, 0), .2505), ("aft lining behind the drum", (.58, 0, -.02), (0, -1, 0), .2505), ("front lip", (.58, .23, -.03), (1, 0, 0), .0325), ("aft lip", (.58, -.23, -.03), (1, 0, 0), .0325)]:
        hit = b.ray_cast(o, d)[3]
        if hit is None or abs(hit-want) > .0008: bad.append(f"{what}: {'nothing' if hit is None else mm(hit)} from {o}, {mm(want)} asked")


class Fixed:
    """Meshes that stand still, one tree each."""
    def __init__(self, parts): self.parts = [(n, t, C.bvh(t), t.reshape(-1, 3).min(0), t.reshape(-1, 3).max(0)) for n, t in parts]
def glb(path, m=np.eye(4), flip=(1, 1, 1), only=None):
    g = C.Glb(path); return [C.apply(m @ d.world, d.tris) @ C.C3.T*np.array(flip) for n, d in g.nodes.items() if d.tris is not None and (only is None or n in only)]
def mast(flip):
    """The finished pieces round the hold, where README.md, "Into the game", puts them."""
    o = HERE/"output"
    return Fixed([(n, np.concatenate(glb(o/f"{n}.glb", m, flip))) for n, m in (("mast_tower", np.eye(4)), ("mast_hoist", np.eye(4)), ("mast_step", np.eye(4)), ("mast_buttons", np.eye(4)))])
def kit_parts(left):
    """The kit's controls on their mounts, the hand wheel at twelve places of its turn at once."""
    k = C.KIT; put = lambda n, m=np.eye(4), only=None: np.concatenate(glb(k/f"{n}.glb", m, only=only)); out = {"wall_lamp": ("Mount_Lamp", put("wall_lamp"))}
    if not left:
        spin = lambda d: np.array([[math.cos(d), -math.sin(d), 0, 0], [math.sin(d), math.cos(d), 0, 0], [0, 0, 1, 0], [0, 0, 0, 1.]])
        out["hand_wheel"] = ("Mount_Wheel", np.concatenate([put("hand_wheel", only=("HandWheel", "Shaft", "Lamp"))]+[put("hand_wheel", spin(i*math.pi/6), ("Wheel",)) for i in range(12)]))
    return out


JOINED = {("Spring", "Stage2"), ("Spring", "Carrier"), ("Hose", "Hold"), ("Hose", "Reel"), ("Hose", "Stage2")}
class Bodies:
    def __init__(self, P, left):
        self.P = {n: (n, t) for n, t in P.items()}; self.P.update(kit_parts(left)); self.tree = {}; self.seen = {}; self.count = 0
    def at(self, W, n): node, t = self.P[n]; return C.apply(W[node], t)
    def middle(self, n, t):
        """Spring and hose go into what holds their ends: compared without the outer 5 mm, the hose without what lies on the reel."""
        if n == "Spring": return t[(t[..., 2].min(1) > t[..., 2].min()+.005) & (t[..., 2].max(1) < t[..., 2].max()-.005)]
        f0, f1 = t[..., 1].min(), t[..., 1].max(); q = t.copy(); q[..., 1] = np.where(t[..., 1] > (f0+f1)/2, f1-.062, f0+.075); return q
    def meets(self, W, a, b):
        """Do two parts cut each other here? Remembered by their place to each other."""
        rel = np.linalg.inv(W[self.P[b][0]]) @ W[self.P[a][0]]; key = (a, b, tuple(np.round(rel, 5).ravel()))
        if key in self.seen: return self.seen[key]
        join = (a, b) in JOINED or (b, a) in JOINED; soft = [n for n in (a, b) if n in ("Spring", "Hose")]; ta, tb = self.at(W, a), self.at(W, b)
        if join: ta, tb = (self.middle(a, ta), tb) if a in soft else (ta, self.middle(b, tb))
        r = False
        if len(ta) and len(tb) and (ta.reshape(-1, 3).min(0) <= tb.reshape(-1, 3).max(0)).all() and (tb.reshape(-1, 3).min(0) <= ta.reshape(-1, 3).max(0)).all():
            la, ha, lb, hb = ta.min((0, 1)), ta.max((0, 1)), tb.min((0, 1)), tb.max((0, 1)); ta, tb = ta[((ta.min(1) <= hb) & (ta.max(1) >= lb)).all(1)], tb[((tb.min(1) <= ha) & (tb.max(1) >= la)).all(1)]; self.count += 1; r = bool(len(ta) and len(tb) and C.bvh(ta).overlap(C.bvh(tb)))
        self.seen[key] = r; return r


def motion(P, left, fixed, bad):
    """Every step of the journey: each part against each other part, the drum and the mast."""
    body = Bodies(P, left); names = list(body.P); told = set(); own = {("wall_lamp", "Carrier"), ("hand_wheel", "Carrier")}; drum_ = rim(); near = (9, "", ""); still = {}
    for what, kw, a in journey():
        W = pose(**kw)
        for i, m in enumerate(names):
            for n in names[i+1:]:
                if (m, n) not in told and body.meets(W, m, n): told.add((m, n)); bad.append(f"{m} runs into {n}, {what}")
        for n in names:
            key = (n, tuple(np.round(W[body.P[n][0]], 5).ravel()), a if a is not None else -1)
            if key in still: continue
            still[key] = 1; t = body.at(W, n); lo, hi = t.min((0, 1)), t.max((0, 1))
            if a is not None and (n, "drum") not in told and lo[0] < .61:
                f, h = drum(a); d = drum_+(0, f, h)
                if C.bvh(t).overlap(C.bvh(d)): told.add((n, "drum")); bad.append(f"{n} runs into the elbow's drum, {what}")
            tree = None
            for m, tt, bv, l, u in fixed.parts:
                if (n, m) in told or (lo > u+.03).any() or (l > hi+.03).any(): continue
                tree = tree or C.bvh(t)
                if tree.overlap(bv): told.add((n, m)); bad.append(f"{n} runs into {m}, {what}")
    return body


def fits(body, bad):
    """What guides has to hold: a part pushed a few millimetres off its way must strike its guide."""
    shut, open_ = pose(way=.5, shut=OPEN), pose(way=.5)
    def push(W, group, by): W = dict(W); m = shift(by); W.update({n: m @ W[n] for n in group}); return W
    carried = ("Carrier", "Shoe", "Pin")
    for what, W, group, a, b, d in [("sleeve's pads hold stage 1", open_, ("Stage1",), "Stage1", "Hold", [(.0015, 0, 0), (-.0015, 0, 0), (0, 0, .0015), (0, 0, -.0015)]), ("stage 1's pads hold stage 2", open_, ("Stage2",), "Stage2", "Stage1", [(.0015, 0, 0), (-.0015, 0, 0), (0, 0, .0015), (0, 0, -.0015)]),
            ("rollers hold the carrier", open_, carried, "Carrier", "Stage2", [(0, .002, 0), (0, -.002, 0), (.006, 0, 0), (-.006, 0, 0)]), ("key holds the shoe", shut, ("Shoe",), "Shoe", "Carrier", [(0, .003, 0), (0, -.003, 0), (0, 0, .002), (0, 0, -.002)]), ("slide's ends stop the open shoe", open_, ("Shoe",), "Shoe", "Carrier", [(.004, 0, 0)]), ("slide's ends stop the shut shoe", shut, ("Shoe",), "Shoe", "Carrier", [(-.004, 0, 0)]),
            ("pin locks the open shoe", open_, ("Shoe",), "Shoe", "Pin", [(.004, 0, 0), (-.004, 0, 0)]), ("pin locks the shut shoe", shut, ("Shoe",), "Shoe", "Pin", [(.004, 0, 0), (-.004, 0, 0)])]:
        for by in d: body.meets(push(W, group, by), a, b) or bad.append(f"the {what}: not when pushed {tuple(round(v*1000, 1) for v in by)} mm")


def seat(P, fixed, bad):
    tower = fixed.parts[0][2]
    for f in (-1.77, -1.71, -1.49, -1.43):
        for h in (1.19, 1.42):
            hit = tower.ray_cast((.7005, f, h), (-1, 0, 0))[3]; (hit is None or hit > .0015) and bad.append(f"the foot at f {f}, h {h} doesn't lie on the upright")


def gap(p, tree, reach): return min((tree.find_nearest(q, reach)[3] or reach for q in p), default=reach)
def passing(body, flip, bad):
    """The carriage goes by the parked hold from B 0.99 to 7.80, 10 mm at a time."""
    W = pose(); parts = [(n, body.at(W, n)) for n in body.P]; hold = np.concatenate([t for _, t in parts]); lo, hi = hold.min((0, 1)), hold.max((0, 1)); car = np.concatenate(glb(HERE/"output/mast_carriage.glb", flip=flip)); near = (9, 0, "")
    car = car[(car.min(1)[:, :2] <= hi[:2]+.06).all(1) & (car.max(1)[:, :2] >= lo[:2]-.06).all(1)]; pts = dense(car, .015); pts = pts[((pts[:, :2] > lo[:2]-.06) & (pts[:, :2] < hi[:2]+.06)).all(1)]; tree = C.bvh(hold); own = dense(hold, .015); ct = C.bvh(car); hit = False
    for i in range(682):
        B = .99+.01*i; up = np.array([0, 0, B]); q = pts+up; q = q[(q[:, 2] > lo[2]-.06) & (q[:, 2] < hi[2]+.06)]
        if car[..., 2].max()+B < lo[2]-.06 or car[..., 2].min()+B > hi[2]+.06: continue
        if not hit and tree.overlap(C.bvh(car+up)): hit = True; bad.append(f"mast_carriage strikes the parked hold at B {B:.2f}")
        if i % 5 == 0: g = min(gap(q, tree, .06), gap(own[(own[:, 0] < car[..., 0].max()+.06)]-up, ct, .06)); near = min(near, (g, B))
    return near


def room(body, fixed):
    """The nearest that carrier, shoe and controls come to the finished mast, at 8 places of the way out. The beams run inside the sleeve on it."""
    near = (9, "", "", 0)
    for way in np.linspace(0, OUT_, 8):
        W = pose(way=way)
        for n in body.P:
            if n in ("Hold", "Reel", "Hose", "Stage1", "Stage2"): continue
            p = dense(body.at(W, n), .02)
            for m, t, tree, l, u in fixed.parts:
                q = p[((p > l-.25) & (p < u+.25)).all(1)]
                if len(q): near = min(near, (gap(q, tree, .25), n, m, way))
    return near


def head_pass(body, flip, bad):
    """The parked grips extend beyond the simple keep-out boxes in spec.json."""
    W = pose()
    hold = np.concatenate([body.at(W, n) for n in body.P]) * flip
    tree = C.bvh(hold)
    lo, hi = hold.min((0, 1)), hold.max((0, 1))
    rig = C.Rig()
    for state, label, _, _ in C.motion_poses(C.arm_module()):
        if state["B"] > 3:
            continue
        matrices = rig.pose(**state)
        for n, part in rig.bodies.items():
            if part.model not in ("mast_head", "kit on mast_head"):
                continue
            t = C.apply(matrices[n], part.t)
            if (t.max((0, 1)) < lo).any() or (t.min((0, 1)) > hi).any():
                continue
            hits = tree.overlap(C.bvh(t))
            if hits:
                point = hold[hits[0][0]].mean(0)
                bad.append(f"{n} hits parked hold near {C.fmt(point)}, {label}, B {state['B']}")
                return


def sight(body,M,bad):
    for lift in (0,LIFT):
        W = pose(way=drum(90)[0]+.846,pin=lift)
        tree = C.bvh(np.concatenate([body.at(W,n) for n in body.P]))
        for x,f in ((1.55,.36),(1.55,0),(1.65,.35),(1.40,.80)):
            for colour in ("yellow","red"):
                target = body.at(W,"Pin")[M["Pin"]==colour]
                share = C.visible((x,f,1.63),target,tree)
                if (share>0 if colour=="red" and not lift else share<1/3):
                    bad.append(f"pin {lift}, stand {x},{f}: {colour} {share:.1%} visible")


def main(argv):
    out = Path(argv[argv.index("--out")+1]) if "--out" in argv else HERE/"output"; total = 0
    for name in [a for a in argv if a in LIM] or LIM:
        bad = []; left = name.endswith("_l"); flip = (-1, 1, 1) if left else (1, 1, 1)
        if not (out/f"{name}.glb").exists(): print(f"{name}\n  FAULT no GLB"); total += 1; continue
        g, P, M = read(name, out, bad); print(f"{name}: {build(name, g, P, M, bad)}")
        if len(P) == 9:
            parked = Bodies(P, left)
            sight(parked, M, bad)
            head_pass(parked, flip, bad)
            bearing(P, bad); fixed = mast(flip); seat(P, fixed, bad); body = motion(P, left, fixed, bad); fits(body, bad); near, B = passing(body, flip, bad); r = room(body, fixed)
            print(f"  {body.count} comparisons on the way; mast_carriage passes {mm(near)} away, at B {B:.2f}; carrier, shoe and controls pass {mm(r[0])} from {r[2]} ({r[1]}, {r[3]:.2f} out)")
        total += len(bad); [print("  FAULT", b) for b in bad[:16]]; len(bad) > 16 and print(f"  and {len(bad)-16} more")
    print("ALL PASS" if not total else f"{total} FAULTS")
    if total: raise SystemExit(1)
if __name__ == "__main__": main(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else [])
