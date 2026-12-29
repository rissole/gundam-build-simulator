"""Checks what holds the palm: blender -b --factory-startup --python-exit-code 1 --python models/rigs/hand-bench/check_palm.py [-- --only under] [--out DIR]
Places, rooms, pads and paths come from spec_palm.json, the bench's own rooms from spec.json, the reading and the solids from check_bench.py."""
import itertools, json, sys
from pathlib import Path
sys.dont_write_bytecode = True; HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import numpy as np
import check_bench as B, solids as C
S = json.loads((HERE/"spec_palm.json").read_text()); BENCH = json.loads((HERE/"spec.json").read_text()); RUN = BENCH["bridge_run"]
Q, WORK, SINK, DOWN, OVER, PADS, PATHS = (S.pop(k) for k in ("arm_waits", "arm_works", "sink", "lift", "over", "pads", "paths"))
ONLY = sys.argv[sys.argv.index("--only")+1] if "--only" in sys.argv else ""       # under: the shoes, lift and plates by themselves
if ONLY == "under": S.pop("hand_bench_side_arm"); PADS = {k: d for k, d in PADS.items() if not d["arm"]}
B.SPEC = S; B.MATS = {"yellow", "slate", "deep_slate", "steel", "graphite", "rubber", "bronze", "nylon"}
B.LOOSE = {f"{t}_{p}_{s}": n for s in "RL" for t, p, n in (("TubeA", 640, 1), ("TubeB", 640, 1), ("TubeA", 624, 2), ("TubeB", 624, 2), ("Head", 624, 2))}
NODES = {n: d for m in S.values() for n, d in m["nodes"].items()}; SOFT = {"nylon", "bronze", "rubber"}
def other(n): return n[:-1]+{"R": "L", "L": "R"}[n[-1]] if n[-1] in "RL" else n
def thin(t):
    """Every face 0.15 mm further in and 0.2 mm smaller all round, so that parts which only slide on each other don't count."""
    n = np.cross(t[:, 1]-t[:, 0], t[:, 2]-t[:, 0]); two = np.linalg.norm(n, axis=1); far = np.linalg.norm(t[:, [2, 0, 1]]-t[:, [1, 2, 0]], axis=2); r = two/np.maximum(far.sum(1), 1e-12); keep = r > .00025
    t, n, two, far, r = (v[keep] for v in (t, n, two, far, r)); mid = (t*far[..., None]).sum(1)/far.sum(1)[:, None]
    return mid[:, None]+(t-mid[:, None])*(1-.0002/r)[:, None, None]-(n/two[:, None])[:, None]*.00015
class Palm:
    def __init__(s, P, bad): s.P, s.bad, s.seen = P, bad, set(); s.small = {n: thin(q["t"]) for n, q in P.items()}; s.kept = {}
    def world(s, v):
        """v: how far each node has moved, 0 to 1 of its own move (arms: metres down; `lift`: metres up)."""
        m = {}
        def of(n):
            if n in m: return m[n]
            d = NODES[n]; w = of(d["parent"]) if d["parent"] else np.eye(4); go, u = d.get("move") or {}, v.get(n, 0)
            if n.startswith("Arm_"): w = w @ C.move(0, 0, -u)
            elif "lift" in go: w = w @ C.move(0, 0, v.get("lift", 0)*go["lift"])
            elif "soft" in go: w = w @ C.move(0, 0, go.get("z", 0)*u-go["soft"]*v.get(n+" pressed", 0))
            elif "shut" in go: w = w @ C.move(*(np.array(go["shut"])*u))
            elif "turn" in go: w = w @ B.about("f", go["turn"][1]*u, d["at"])
            elif go: w = w @ C.move(*(go.get(k, 0)*u for k in "xsz"))
            m[n] = w; return w
        for n in s.P: of(n)
        return m
    def faces(s, n, m, small=False): return C.apply(m[n], s.small[n] if small else s.P[n]["t"])
    def tree(s, n, m, small):
        k = n, small, m[n].round(7).tobytes()
        if k not in s.kept:
            if len(s.kept) > 900: s.kept.clear()
            t = s.faces(n, m, small); s.kept[k] = C.bvh(t), t.min((0, 1)), t.max((0, 1))
        return s.kept[k]
    def meet(s, what, movers, rest, m):
        for a in movers:
            x, lo, hi = s.tree(a, m, True)
            for b in rest:
                if a == b or (a, b) in s.seen or (b, a) in s.seen: continue
                y, lo2, hi2 = s.tree(b, m, False)
                if (lo > hi2).any() or (lo2 > hi).any(): continue
                if x.overlap(y): s.seen.add((a, b)); s.bad.append(f"{a} runs into {b}: {what}")
    def rooms(s, what, names, m, rooms, void):
        for n in names:
            t = s.faces(n, m, True); lo, hi = t.min((0, 1)), t.max((0, 1))
            for a, b in rooms:
                if (n, "bench") in s.seen or (lo > b).any() or (hi < a).any(): continue
                for i in C.tri_box(t, a+.0004, b-.0004):        # only what of the triangle lies in this room counts
                    q = np.array(C.clip_box(t[i], a+.0004, b-.0004))
                    if len(q) and not any(((q > u-.001) & (q < w+.001)).all() for u, w in void): s.seen.add((n, "bench")); s.bad.append(f"{n} runs into the bench at {C.fmt(q.mean(0))}: {what}"); break
    def touch(s, what, nodes, m, pads, hand):
        trees = [(C.bvh(s.faces(n, m)), n) for n in nodes]; wrong = []
        for x, f, z, *d in pads:
            p, d = np.array([x*hand, f, z]), np.array([d[0]*hand, *d[1:]], float); side = [np.eye(3)[i] for i in range(3) if not d[i]]
            for o in (0*d, .002*side[0], -.002*side[0], .002*side[1], -.002*side[1]):
                hits = [(h[3], h[1] @ B_vec(d), s.P[n]["mats"][h[2]]) for t, n in trees for h in [t.ray_cast((p+o+.006*d).tolist(), (-d).tolist(), .012)] if h[0] is not None]
                near = min(hits, default=None, key=lambda h: h[0])
                if near is None or abs(near[0]-.006) > .0008 or near[1] < .9: wrong.append((p, "nothing" if near is None else f"a face {(.006-near[0])*1000:+.1f} mm off")); break
                if near[2] not in SOFT: wrong.append((p, f"bare {near[2]}")); break
        if wrong: s.bad.append(f"{what}: {len(wrong)} of {len(pads)} pads wrong, {wrong[0][1]} at {C.fmt(wrong[0][0])}")
def B_vec(d): return C.Vector(d.tolist())
def iter_up(n):
    while n: yield n; n = NODES[n]["parent"]
def below(n): return [k for k in NODES if n in iter_up(k)]
def head_state(pn, side, p):
    """A place on a side head's way as the nodes' own moves."""
    x, f, z, open_ = p; tag = pn[3:]; go = PATHS[pn][0][0][0]; e = 1-x/go if x < go+1e-6 else 0
    v = {f"Arm_{side}": Q-(WORK[pn]+z), f"Boss_{tag}_{side}": 1-f/.08}
    for n in below(f"Arm_{side}"):
        if f"_{tag}_" in n and n.startswith(("Tube", "Head")): v[n] = e
        if n.startswith("Jaw_"+tag): v[n] = 1-open_ if tag == "624" else 0
        if n.startswith("Catch_"+tag): v[n] = open_
    return v
def shoes_up(pn, hand):
    v = {}; at = PADS.get(pn+" under")
    if at:
        for n in at["nodes"]: v[n if hand > 0 else other(n)] = 1
        if pn == "AR-622":
            for n in ("Block_622_IR", "Block_622_OL"): v[n if hand > 0 else other(n)] = 1
            v["Block_622_O%s pressed" % ("L" if hand > 0 else "R")] = 1
        if pn == "AR-623": v = {"lift": DOWN, "Peg_623_%s pressed" % ("R" if hand > 0 else "L"): 1}
    return v
def motion(P, bad):
    M = Palm(P, bad); low = list(S["hand_bench_under"]["nodes"]); plates = list(S["hand_bench_slots"]["nodes"]); arms = list(S["hand_bench_side_arm"]["nodes"]) if "hand_bench_side_arm" in S else []
    box = lambda q: [(np.array(a), np.array(b)) for a, b in q]; bench = box(BENCH["hand_bench"]["nodes"]["Bench"]["rooms"]); void = box(BENCH["hand_bench"]["void"]["Bench"])
    bridge = [(a+[0, RUN, 0], b) for a, b in box(BENCH["hand_bench"]["nodes"]["Bridge"]["rooms"])]
    rest = M.world({}); M.meet("waiting", low+arms, low+plates+arms, rest); M.rooms("waiting", low+arms, rest, bench+bridge, void)
    for n in low:
        top = P[n]["t"][..., 2].max(); most = .3245 if n.startswith(("Slide", "Under_Shelf")) else .4605 if n.startswith(("Under_Frame", "Lift")) else max(r[1][2] for r in NODES[n]["rooms"])+.0006
        top > most and bad.append(f"{n} waits {1000*(top-most):.0f} mm too high")
    moving = [n for n in low if NODES[n].get("move")]
    for i in range(13):                          # shoes, pins and blocks up, soft ones pressed, then out along the bench
        u = i/12; v = {n: u for n in moving if "z" in NODES[n]["move"]}; m = M.world(v); M.meet(f"rising {u:.0%}", list(v), low+plates, m); M.rooms(f"rising {u:.0%}", list(v), m, bench, void)
    for i in range(6): m = M.world({**{n: 1 for n in v}, **{n+" pressed": i/5 for n in moving if n.startswith("Block")}}); M.meet("pressed", [n for n in moving if n.startswith("Block")], low+plates, m)
    out = [n for n in moving if n.startswith("Slide")]; ride = out+[k for n in out for k in below(n) if k != n]
    for i in range(26): m = M.world({**{n: i/25 for n in out}, **{n: 1 for n in ride if n not in out}}); M.meet(f"out {i/25:.0%} of its ride", ride, low+plates, m); M.rooms(f"out {i/25:.0%} of its ride", ride, m, bench, void)
    lift = [n for n in moving if n.startswith(("Lift", "Spider", "Peg"))]
    for i in range(40): m = M.world({"lift": (DOWN+OVER)*i/39}); M.meet(f"lift {(DOWN+OVER)*i/39:.2f} up", lift, low+plates, m)
    for i in range(6): m = M.world({"lift": DOWN, **{n+" pressed": i/5 for n in lift if n.startswith("Peg")}}); M.meet("peg pressed", lift, low, m)
    for a, b in zip(["Under_Frame"]+lift[:4], lift[:4]):    # the tubes still hold each other at the top
        m = M.world({"lift": DOWN+OVER}); q = M.faces(a, m); q = q[(np.abs(q[..., 0]) < .07).all(1) & (np.abs(q[..., 1]-3.36) < .07).all(1)]; hold = q[..., 2].max()-M.faces(b, m)[..., 2].min(); hold < .10 and bad.append(f"{b} is only {hold*1000:.0f} mm inside {a} with the lift up")
    for hand, name in ((1, "left hand"), (-1, "right hand")):
        for k, d in PADS.items():
            pn = k[:6]; v = shoes_up(pn, hand)
            if d["arm"]:
                side = d["arm"] if hand > 0 else other(d["arm"]); mine = [n for n in below(f"Arm_{side}") if f"_{pn[3:]}_" in n]; home = {**v, **head_state(pn, side, (0, 0, 0, 0))}; home.update({n: 1 for n in mine if n.startswith("Jaw")})
                m = M.world(home); M.touch(f"{k}, {name}", mine, m, d["at"], hand); M.meet(f"{pn} held, {name}", mine, low+plates+arms, m); M.rooms(f"{pn} held, {name}", mine, m, bench, void)
                for way in PATHS[pn]:
                    for a, b in zip(way, way[1:]):
                        n = max(2, int(np.abs(np.subtract(a, b)).max()/.045))
                        for i in range(n+1): u = i/n; v2 = {**v, **head_state(pn, side, [p+(q-p)*u for p, q in zip(a, b)])}; m = M.world(v2); M.meet(f"on its way, {name}", mine, arms+low+plates, m)
            else: m = M.world(v); M.touch(f"{k}, {name}", [n if hand > 0 else other(n) for n in d["nodes"]], m, d["at"], hand)
    for i in range(33 if arms else 0):
        d = (Q-min(WORK.values()))*i/32; m = M.world({"Arm_R": d, "Arm_L": d}); M.rooms(f"arms at {Q-d:.2f}", arms, m, bench, void); M.meet(f"arms at {Q-d:.2f}", arms, low+plates, m)
def short(nodes, P, bad):
    for n, d in nodes.items():
        for lo, hi in (np.array(d["rooms"][i]) for i in d["full"] if n in P):
            p = P[n]["t"].reshape(-1, 3); p = p[((p > lo-.0006) & (p < hi+.0006)).all(1)]; k = (hi-lo).argmax()
            if len(p) < 4 or np.ptp(p[:, k]) < .98*(hi-lo)[k]: bad.append(f"{n}: {(np.ptp(p[:, k]) if len(p) else 0)*1000:.0f} mm long in the room {C.fmt(lo)} to {C.fmt(hi)}, {(hi-lo)[k]*1000:.0f} asked")
def main(argv):
    out = Path(argv[argv.index("--out")+1]) if "--out" in argv else HERE/"output"; P, total = {}, 0
    for name in S: bad = []; P.update(B.look(name, out, bad)); [bad.append(f"{n}: {len(P[n]['t'])} triangles, {d['most']} allowed") for n, d in S[name]["nodes"].items() if n in P and len(P[n]["t"]) > d["most"]]; short(S[name]["nodes"], P, bad); total += len(bad); [print("  FAULT", b) for b in bad[:14]]
    bad = []; motion(P, bad) if len(P) == len(NODES) else bad.append("motions not tried: a node is missing")
    total += len(bad); [print("  FAULT", b) for b in bad[:20]]; print("ALL PASS" if not total else f"{total} FAULTS")
    if total: raise SystemExit(1)
if __name__ == "__main__": main(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else [])
