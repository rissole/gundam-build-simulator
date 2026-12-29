"""Checks the arm mast's cart, its inserts, the axle catcher and the dock: blender -b --factory-startup --python-exit-code 1 --python models/rigs/arm-mast/check_cart.py [-- --out DIR]
Numbers are those of brief-cart.md; places and rooms come from cart_spec.json; reading, solids, edges and planes from check.py."""
import itertools, json, math, sys
from pathlib import Path
sys.dont_write_bytecode = True; HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import numpy as np
import check as C
SPEC = json.loads((HERE/"cart_spec.json").read_text()); MATS = {"yellow", "slate", "deep_slate", "steel", "graphite", "rubber", "bronze", "lamp", "ochre"}
DIAG, HV, HH, LH, BAR = .060/math.sqrt(2), (.9929, .1808), (1.8108, .1808), .604, (2.12, .24); HOME, DOCK = -.446447, .020
EYE = (HOME+1.0, 1.396447)                               # the elbow eye's axis over the cart, (f, h), radius 0.190
LOOSE = {"V_Foot": 2, "Heel_Foot": 2, "Heel_Rear": 1}              # groups apart from the largest: bolted to the table, or held by the pad
def kit(name):
    g = C.Glb(C.KIT/f"{name}.glb"); return {n: C.apply(q.world, q.tris) @ C.C3.T for n, q in g.nodes.items() if q.tris is not None}
def about(axis, deg, p): return C.move(*p) @ C.turn(axis, deg) @ C.move(*(-np.array(p)))
def aim(a0, b0, a1, b1):
    """The turn and shift that take a ram drawn from a0 to b0, both (s, z), to a1 looking at b1."""
    d = math.degrees(math.atan2(b1[1]-a1[1], b1[0]-a1[0])-math.atan2(b0[1]-a0[1], b0[0]-a0[0])); return C.move(0, a1[0]-a0[0], a1[1]-a0[1]) @ about("x", d, (0, *a0))
def spin(p, c, deg): t = math.radians(deg); y, z = p[0]-c[0], p[1]-c[1]; return (c[0]+y*math.cos(t)-z*math.sin(t), c[1]+y*math.sin(t)+z*math.cos(t))
def poses(P, u=0, v=0, w=0, b=0, k=0, hook=0, rod=0, cart=None):
    """Every node's matrix over its place at rest: u table 0..1, v and w posts' degrees towards the mast, b the bar's, k the forks'."""
    up = C.move(0, -DIAG*u, DIAG*u); m = {n: np.eye(4) for n in P}; at = lambda n: P[n]["at"][1:]; lift = lambda p: (p[0]-DIAG*u, p[1]+DIAG*u)
    for n in P:
        if n.startswith(("V_", "Heel_")) or n == "Table": m[n] = up.copy()
    def ram(body, tip, hinge, deg, moves=True):
        a, c = at(body), at(tip); t = spin(c, hinge, deg) if hinge else c; s = lift if moves else (lambda p: p)
        m[body] = aim(a, c, s(a), s(t)); m[tip] = aim(c, (2*c[0]-a[0], 2*c[1]-a[1]), s(t), tuple(2*x-y for x, y in zip(s(t), s(a))))
    if "V_Post" in P: m["V_Post"] = up @ about("x", v, (0, *HV)); ram("V_Ram", "V_Ram_Rod", HV, v)
    if "Heel_Front" in P:
        for n in ("Heel_Front", "Heel_Rear"): m[n] = up @ about("x", w, P[n]["at"])
        y, z = spin((HH[0], HH[1]+LH), HH, w); m["Heel_Pad"] = up @ C.move(0, y-HH[0], z-HH[1]-LH); ram("Heel_Ram", "Heel_Ram_Rod", (HH[0]-.08, HH[1]), w)
    if "Bar" in P:
        m["Bar"] = about("x", -b, (0, *BAR)); a, c = at("Lift_Ram"), at("Lift_Ram_Rod"); t = lift(c); m["Lift_Ram"] = aim(a, c, a, t); m["Lift_Ram_Rod"] = aim(c, (2*c[0]-a[0], 2*c[1]-a[1]), t, tuple(2*x-y for x, y in zip(t, a))); ram("Pump", "Pump_Rod", BAR, -b, False)
        for n in P:
            if n[:5] in ("Fork_", "Wheel"): m[n] = about("h", k, P[n]["at"])
        if "Button_Cap" in P: m["Button_Cap"] = m["Bar"]     # the release button rides on the push bar
    for n in P:
        if n.startswith("Hook"): m[n] = about("x", hook, P[n]["at"])
        if n == "Draw_Rod": m[n] = C.move(rod, 0, 0)
    return {n: (cart @ q if cart is not None else q) for n, q in m.items()}
# Pairs that turn or run in each other, and how near their shared axis they may meet: (node, node, axis' place on the first, radius).
JOINTS = {("Cart", "Lift_Ram"): .030, ("Table", "Lift_Ram_Rod"): .030, ("Lift_Ram", "Lift_Ram_Rod"): 9, ("Cart", "Bar"): .030, ("Cart", "Pump"): .022, ("Bar", "Pump_Rod"): .022, ("Pump", "Pump_Rod"): 9, ("V_Foot", "V_Post"): .034, ("V_Foot", "V_Ram"): .025, ("V_Post", "V_Ram_Rod"): .025, ("V_Ram", "V_Ram_Rod"): 9,
          ("Heel_Foot", "Heel_Front"): .030, ("Heel_Foot", "Heel_Rear"): .024, ("Heel_Front", "Heel_Pad"): .024, ("Heel_Rear", "Heel_Pad"): .024, ("Heel_Foot", "Heel_Ram"): .025, ("Heel_Front", "Heel_Ram_Rod"): .025, ("Heel_Ram", "Heel_Ram_Rod"): 9, ("Strips", "Hook_R"): .026, ("Strips", "Hook_L"): .026, ("Catcher", "Draw_Rod"): 9,
          ("Table", "V_Foot"): 9, ("Table", "Heel_Foot"): 9, ("Bar", "Button_Cap"): 9}
for f in ("FR", "FL", "RR", "RL"): JOINTS[("Cart", "Fork_"+f)] = 9; JOINTS[("Fork_"+f, "Wheel_"+f)] = .024
def axes(P):
    a = {("Heel_Front", "Heel_Pad"): [(0, HH[0]-.08, HH[1]+LH)], ("Heel_Rear", "Heel_Pad"): [(0, HH[0]+.08, HH[1]+LH)]}
    return {(x, y): a.get((x, y), [P[y]["at"]]) for x, y in JOINTS if x in P and y in P}
def look(name, out, bad):
    d = SPEC[name]; path = out/f"{name}.glb"
    if not path.exists(): bad.append(f"no GLB at {path.name}"); return {}
    g = C.Glb(path); P = {}; want = d["nodes"]; g.twice and bad.append(f"two nodes share a name: {g.twice[:3]}")
    for n in g.nodes: n in want or n in d["empties"] or bad.append(f"node {n} is not in the brief")
    for n, (up, at, yaw) in d["empties"].items():
        q = g.nodes.get(n)
        if q is None or q.tris is not None: bad.append(f"empty {n} is missing"); continue
        W = g.design(n); q.parent == up or bad.append(f"{n} hangs on {q.parent}, not {up}"); np.abs(W[:3, 3]-at).max() < .0005 or bad.append(f"{n} stands at {C.fmt(W[:3, 3])}")
        np.allclose(W[:3, :3], C.turn("h", yaw)[:3, :3], atol=1e-3) or bad.append(f"{n} is not turned {yaw} degrees")
    for n, w in want.items():
        q = g.nodes.get(n)
        if q is None or q.tris is None: bad.append(f"node {n} is missing or empty"); continue
        W = g.design(n); q.parent == w["parent"] or bad.append(f"{n} hangs on {q.parent}, not {w['parent']}"); np.abs(W[:3, 3]-w["at"]).max() < .0005 or bad.append(f"{n} stands at {C.fmt(W[:3, 3])}")
        np.allclose(W[:3, :3], np.eye(3), atol=1e-4) or bad.append(f"{n} is turned or scaled at rest")
        t = C.apply(g.nodes[n].world, q.tris) @ C.C3.T; P[n] = dict(at=w["at"], t=t, mats=q.mats); [bad.append(f"{n}: material {x}") for x in set(q.mats)-MATS]
        p = t.reshape(-1, 3); R = np.array(w["rooms"]); far = np.min([np.maximum(np.maximum(lo-p, p-hi), 0).max(1) for lo, hi in R], axis=0); i = far.argmax()
        far[i] > .0006 and bad.append(f"{n} leaves its rooms by {far[i]*1000:.1f} mm at {C.fmt(p[i])}")
        for lo, hi in R:
            near = p[((p > lo-.0006) & (p < hi+.0006)).all(1)]
            if len(near) < 4 or (np.ptp(near, axis=0) < .7*(hi-lo)).any(): bad.append(f"{n}: the room {C.fmt(lo)} to {C.fmt(hi)} is not filled")
        sol, open_ = C.solids(t)[:2]; len(open_) and bad.append(f"{n}: {len(open_)} open edges"); loose = C.floating(sol, w["parent"] is None and name in ("arm_cart", "dock_strips", "cart_trestles")); len(loose) != LOOSE.get(n, 0) and bad.append(f"{n}: {len(loose)} loose groups, {LOOSE.get(n, 0)} asked")
        sq = C.square_edges(sol); sq and bad.append(f"{n}: {len(sq)} square edges, one at {np.round(sq[0][1], 3)}"); flat = C.one_plane(t, q.mats, sol); flat and bad.append(f"{n}: two colours in one plane, {list(flat)[0]}")
        np.einsum("ij,ij->i", t[:, 0], np.cross(t[:, 1], t[:, 2])).sum() > 0 or bad.append(f"{n} is inside out")
    tris = sum(len(q["t"]) for q in P.values()); lo, hi, kb = d["limits"]; lo <= tris <= hi or bad.append(f"{tris} triangles, {lo} to {hi} asked"); g.kb <= kb or bad.append(f"{g.kb:.0f} KB, {kb} allowed"); g.textured and bad.append("it carries textures")
    print(f"{name}: {tris} triangles, {g.kb:.0f} KB"); return P
class Moves:
    def __init__(s, P): s.P, s.seen, s.ax = P, {}, axes(P)
    def at(s, m, only=None): return {n: C.apply(m[n], q["t"]) for n, q in s.P.items() if only is None or n in only}
    def meet(s, what, A, B, m, skip=()):
        """Every node of A against every node of B; joints may meet round their own axis."""
        box = lambda t: (t.min((0, 1)), t.max((0, 1))); a_ = {n: (t, box(t)) for n, t in A.items()}; b_ = {n: (t, box(t)) for n, t in B.items()}; trees = {}
        for x, y in itertools.product(a_, b_):
            pair = tuple(sorted((x, y)))
            if x == y or pair in s.seen or pair in skip or (a_[x][1][0] > b_[y][1][1]).any() or (b_[y][1][0] > a_[x][1][1]).any(): continue
            key = (x, y) if (x, y) in JOINTS else (y, x) if (y, x) in JOINTS else None
            if key and JOINTS[key] == 9: continue
            def T(n,t):
                if (n,id(t)) not in trees: trees[n,id(t)] = C.bvh(t)
                return trees[n,id(t)]
            hit = T(x, a_[x][0]).overlap(T(y, b_[y][0]))
            if hit and key:
                r = JOINTS[key]; tx, ty = a_[x][0], b_[y][0]; c = [(m[key[0]] @ np.array([*p, 1]))[1:3] for p in s.ax[key]]
                out = lambda t, i: min(np.linalg.norm(np.maximum(t[i][:, 1:].min(0)-q, 0)+np.maximum(q-t[i][:, 1:].max(0), 0)) for q in c)
                hit = [1 for i, j in hit if out(tx, i) > r and out(ty, j) > r]
            if hit: s.seen[pair] = f"{x} runs into {y}: {what}"
def button(P, bad):
    """The release button: a cap that can be pressed 10 mm along x into the guard ring on the push bar."""
    ax = P["Button_Cap"]["at"]; off = lambda t: np.hypot(*(t[:, 1:]-ax[1:]).T); c = P["Button_Cap"]["t"].reshape(-1, 3); r = off(c[c[:, 0] > .437])
    len(r) and r.max() > .0405 and bad.append(f"the button's cap is {r.max():.4f} in radius outside x 0.437, 0.0405 allowed")
    abs(c[:, 0].max()-.460) > .0006 and bad.append(f"the button's cap ends at x {c[:, 0].max():.4f}, 0.460 asked")
    b = P["Bar"]["t"].reshape(-1, 3); b = b[b[:, 0] > .4365]; r = off(b)
    if len(b) and (r.min() < .0415 or r.max() > .0605 or b[:, 0].max() > .4486): bad.append(f"the guard ring runs from radius {r.min():.4f} to {r.max():.4f} and out to x {b[:, 0].max():.4f}: 0.0415 to 0.0605, x 0.4486 at most")
    # A face can cross the hole with every corner on the rim, so the cap's way is tried as a solid too.
    round_ = [(.0405*math.cos(i*math.pi/24), .0405*math.sin(i*math.pi/24)) for i in range(48)]; way = section(round_, .4366, .4606) + (0, *ax[1:])
    C.bvh(way).overlap(C.bvh(P["Bar"]["t"])) and bad.append("something stands across the guard ring's hole: the cap can't be pressed")
    for x in range(0, 11, 2): C.bvh(C.apply(C.move(-x/1000, 0, 0), P["Button_Cap"]["t"])).overlap(C.bvh(P["Bar"]["t"])) and bad.append(f"the button's cap, pressed {x} mm, cuts into the housing")
def section(pts, x0, x1):
    """The triangles of a closed bar along x, x0 to x1, over a convex section in (s, z)."""
    n = len(pts); v = np.array([(x, s, z) for x in (x0, x1) for s, z in pts])
    f = [(a, a+i, a+i+1) for a in (0, n) for i in range(1, n-1)] + [t for i in range(n) for j in [(i+1) % n] for t in ((i, j, n+j), (i, n+j, n+i))]
    return v[np.array(f)]
def rod_seat(P, bad):
    """The draw rod's right end takes a key: in, a quarter turn clockwise seen from +x, a stop, and the lip holds it. d is in from the end face, x -0.270."""
    nose = [(.0125*math.cos(i*math.pi/24), .0125*math.sin(i*math.pi/24)) for i in range(48)]
    lug = [(-.0035, .005), (.0035, .005)] + [(.0175*math.sin(a), .0175*math.cos(a)) for a in np.linspace(1, -1, 9)*math.asin(.0035/.0175)]
    # The key at home, shoulder on the end face: nose Ø25 x .056, lugs 7 wide from .027 to .039 in, out to .0175, up and down.
    key = np.concatenate([section(nose, -.326, -.270)] + [section([(q*s, q*z) for s, z in lug], -.309, -.297) for q in (1, -1)])
    rod = C.bvh(P["Draw_Rod"]["t"]); trees = {"the draw rod": rod, "the catcher": C.bvh(P["Catcher"]["t"])}
    def meets(deg=0, out=0): t = C.bvh(C.apply(C.move(out, 0, 0) @ C.turn("x", -deg), key)); return [n for n, z in trees.items() if t.overlap(z)]
    for w in range(70, -1, -1):
        hit = meets(out=w/1000)
        if hit: bad.append(f"the key, lugs up and down, doesn't go home: it meets {hit[0]} {w} mm out"); break
    for a in range(0, 91, 3):
        hit = meets(a)
        if hit: bad.append(f"the key, home, doesn't turn to 90 degrees: it meets {hit[0]} at {a}"); break
    "the draw rod" in meets(100) or bad.append("no stop for the key: it turns on to 100 degrees")
    "the draw rod" in meets(-12) or bad.append("no stop for the key: it turns back to -12 degrees")
    "the draw rod" in meets(90, .004) or bad.append("the lip doesn't hold the key: turned 90 degrees, it pulls out")
    meets(0, .004) and bad.append("the key catches at 0 degrees as it pulls out")
    for what, r, angles, d in (("bore's bottom", .010, range(0, 360, 45), .060), ("slot's bottom", .0165, (90, 270), .040), ("lip's face", .016, (30, 60, 120, 150, 210, 240, 300, 330), 0)):
        for a in angles:
            h = rod.ray_cast((-.20, r*math.cos(math.radians(a)), r*math.sin(math.radians(a))), (-1, 0, 0))[0]; got = math.inf if h is None else -.270-h[0]
            if abs(got-d) > .001: bad.append(f"the seat's {what} is at d {got:.3f}, {a} degrees from +s: {d:.3f} asked"); break
def jaws():
    """The finished head as it hangs over the bone on the cart: ball at 0.99, tipped to 90 degrees, jaws from shut to 80 degrees open, hasp folded back and its pin drawn."""
    g = C.Glb(HERE/"output/mast_head.glb"); at = C.move(0, 0, .99) @ C.turn("x", 90); out = {}
    for n, d in g.nodes.items():
        if d.tris is None: continue
        rides = n.startswith("Jaw") or str(d.parent).startswith("Jaw")
        for a in (range(0, 81, 5) if rides else (0,)): out[f"{n} of the mast, jaws {a} degrees open" if rides else f"{n} of the mast"] = C.apply(at @ (C.jaw_node(g, n, a, C.HASP, C.LOCK) if rides else g.design(n)), d.tris @ C.C3.T)
    return out
def motion(P, bad):
    M = Moves(P); names = set(P); ins = {n for n in names if n.startswith(("V_", "Heel_"))}; dock = {n for n in names if n.startswith(("Strips", "Hook"))}; tr = {n for n in names if "Trestle" in n}; ca = {"Catcher", "Draw_Rod"} & names; cart = names-ins-dock-tr-ca
    cradle = SPEC["arm_cart"]["empties"]["Mount_Catcher"]; quarter = C.move(*np.add(cradle[1], (0, 0, .001))) @ C.turn("h", cradle[2]); base = poses(P, v=-3, w=-3); stowed = {n: C.apply(quarter, P[n]["t"]) for n in ca}
    A = [-3+93*i/47 for i in range(48)]
    _, at, yaw = SPEC["arm_cart"]["empties"]["Mount_Bar_Pin"]; lp = kit("lock_pin"); seat = C.move(*np.add(at, (0, 0, .001))) @ C.turn("h", yaw)
    home = C.apply(seat, lp["Pin"]); free = {"Lock_Pin_Lug": C.apply(seat, lp["LockPinLug"]), "Lock_Pin_Pulled": C.apply(seat @ C.move(0, -.09, 0), lp["Pin"])}
    pin = {**free, "Lock_Pin_Home": home}; rest = poses(P); M.meet("the bar's lock pin at rest", pin, M.at(rest, (cart-{"Bar"}) | ins), rest)
    max(t[..., 2].max() for t in pin.values()) < .45 or bad.append("the bar's lock pin reaches h .45")
    tree = C.bvh(P["Cart"]["t"])
    for dx, ds in itertools.product((-.03, .022), (-.045, .045)):
        h = tree.ray_cast((at[0]+dx, at[1]+ds, at[2]+.01), (0, 0, -1))[0]; (h is not None and abs(h[2]-at[2]) < .0007) or bad.append(f"no seat for the lock pin's bolt at x {at[0]+dx:.3f}, s {at[1]+ds:.3f}")
    C.bvh(home).overlap(C.bvh(C.apply(poses(P, b=5)["Bar"], P["Bar"]["t"]))) or bad.append("the lock pin, home, doesn't hold the bar: the bar swings 5 degrees clear of it")
    for i in range(31): m = poses(P, i/30, -3, -3); q = M.at(m, cart | ins); M.meet(f"table lifted {i*2} mm", q, {**q, **stowed}, m)
    for v, w in [(a, -3) for a in A]+[(90, a) for a in A]+[(-3, a) for a in A]+[(a, 90) for a in A]: m = poses(P, 0, v, w); q = M.at(m, ins); M.meet(f"posts at {v:.0f} and {w:.0f} degrees", q, {**M.at(m, cart), **q, **stowed}, m)
    for i in range(40): b = min(77.3, 2*i); m = poses(P, b=b, v=90, w=-3); M.meet(f"bar at {b:.0f} degrees", M.at(m, {"Bar", "Button_Cap", "Pump", "Pump_Rod"} & names), {**M.at(m, cart | ins), **free}, m)
    for k in range(-90, 91, 5): m = poses(P, k=k, v=90, w=90); M.meet(f"wheels turned {k} degrees", M.at(m, {n for n in cart if n[:5] in ("Fork_", "Wheel")}), {**M.at(m, cart | ins), **stowed, **pin}, m)
    if tr: M.meet("trestles on the bed", {n: C.apply(C.move(0, 0, .001), t) for n, t in M.at(base, tr).items()}, M.at(base, cart), base)
    C.bvh(home).overlap(C.bvh(P["Bar"]["t"])) and bad.append("the bar's lock pin, home, stands in the leg's metal: the leg has no hole for it")
    # Rolling into the stop, hooks down, then up: the cart's front, and the nose for the bone, which comes in under the tipped head and its open jaws.
    over = jaws()
    for load, home in ((cart | ins, HOME), (cart | tr, .05)):
        for i in range(26):
            m = poses(P, v=-3, w=-3, cart=C.move(0, home+.25-i*.01, DOCK)); d = poses(P, hook=-4.8); M.meet(f"rolled to {25-i} cm before the stop", M.at(m, load-{n for n in load if n.startswith("Wheel")}), {**M.at(d, dock), **(over if home > 0 else {})}, m)
        for h in range(9):
            m = poses(P, v=-3, w=-3, cart=C.move(0, home, DOCK)); q = M.at(m, load-{n for n in load if n.startswith("Wheel")}); M.meet(f"hooks at {-4.8+h*.6:.1f} degrees", q, M.at(poses(P, hook=-4.8+h*.6), dock), m)
        if dock and load <= names:
            held = {n: C.apply(C.move(0, home+.012, DOCK), P[n]["t"]) for n in (("Cart",) if home < 0 else ("Rear_Trestle",)) if n in P}; hk = {n: P[n]["t"] for n in dock if n.startswith("Hook")}
            for (n, t), (y, z) in itertools.product(held.items(), hk.items()): C.bvh(t).overlap(C.bvh(z)) or bad.append(f"{y} doesn't hold {n}: it rolls away")
    if ca:
        m = poses(P); ends = P["Draw_Rod"]["t"][..., 0]
        (abs(ends.min()+1.440) <= .002 and abs(ends.max()+.270) <= .002) or bad.append(f"the draw rod runs from x {ends.min():.3f} to {ends.max():.3f}, -1.440 to -0.270 asked")
        for i in range(18): d = C.apply(C.move(i*.04, 0, 0), P["Draw_Rod"]["t"]); r = np.hypot(d[..., 1], d[..., 2]).max(); r > .0226 and bad.append(f"the draw rod is {r:.4f} in radius")
        skin = P["Catcher"]["t"]; r = np.hypot(skin[..., 1], skin[..., 2])
        ring = skin[(np.abs(skin[..., 0]+.230) < .0006).all(1)]; q = np.hypot(ring[..., 1], ring[..., 2]) if len(ring) else np.zeros(1); (q.min() < .088 and q.max() > .132) or bad.append("the foot ring's face at x -0.230 is not flat from 0.085 to 0.135")
        tree = C.bvh(skin)
        for k in range(24):
            w = k*math.pi/12
            for a in (.0325, .083):
                h = tree.ray_cast((-.20, a*math.cos(w), a*math.sin(w)), (-1, 0, 0))[0]
                if h is not None and h[0] > -1.4245: bad.append(f"the pilot's way is blocked at x {h[0]:.3f}"); break
        rod_seat(P, bad)
    if "Button_Cap" in P: button(P, bad)
    if "Heel_Pad" in P:
        t = P["Heel_Pad"]["t"]; tree = C.bvh(t); top = HH[1]+LH+.05
        for x, y in itertools.product((-.12, 0, .12), (-.13, 0, .09)): h = tree.ray_cast((x, HH[0]+y, 1.2), (0, 0, -1))[0]; (h is not None and abs(h[2]-top) < .0007) or bad.append(f"the heel pad's top is not at z {top:.4f} at ({x}, {y})")
    if "V_Post" in P:
        t = C.apply(poses(P, 1, -3, -3)["V_Post"], P["V_Post"]["t"]); tree = C.bvh(t); e = np.array((0, 1.0, EYE[1]-DOCK)); d = np.linalg.norm(t.reshape(-1, 3)[:, 1:]-e[1:], axis=1).min(); d < .1893 and bad.append(f"the V post cuts {(.19-d)*1000:.1f} mm into the elbow's eye")
        for q, x in itertools.product((-1, 1), (-.07, 0, .07)):
            n = np.array((0, q*.06, -math.sqrt(.216**2-.0036))); n /= np.linalg.norm(n); h = tree.ray_cast((x, *(e+n*.15)[1:]), n.tolist())[0]
            (h is not None and abs(np.linalg.norm(np.array(h)[1:]-e[1:])-.19) < .0012) or bad.append(f"a V roller doesn't touch the elbow's eye at x {x}")
    bad += list(M.seen.values())
def main(argv):
    out = Path(argv[argv.index("--out")+1]) if "--out" in argv else HERE/"output"; P, total = {}, 0
    for name in SPEC:
        bad = []; P.update(look(name, out, bad)); total += len(bad); [print("  FAULT", b) for b in bad[:12]]
    bad = []
    if len(P) == sum(len(d["nodes"]) for d in SPEC.values()): motion(P, bad)
    else: bad.append("motions not tried: a node is missing")
    total += len(bad); [print("  FAULT", b) for b in bad[:16]]; print("ALL PASS" if not total else f"{total} FAULTS")
    if total: raise SystemExit(1)
if __name__ == "__main__": main(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else [])
