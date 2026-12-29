"""Checks the hand bench's structure, its covers, its floor rails and the mat: blender -b --factory-startup --python-exit-code 1 --python models/rigs/hand-bench/check_bench.py [-- --out DIR]
Numbers are those of brief-bench.md; places, rooms and free ways come from spec.json."""
import itertools, json, math, sys
from pathlib import Path
sys.dont_write_bytecode = True; HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import numpy as np
import solids as C
SPEC = json.loads((HERE/"spec.json").read_text()); AWAY, RUN = SPEC.pop("away"), SPEC.pop("bridge_run")
MATS = {"yellow", "slate", "deep_slate", "steel", "graphite", "rubber", "bronze"}
LOOSE = {}
def about(axis, deg, p): return C.move(*p) @ C.turn(axis, deg) @ C.move(*(-np.array(p)))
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
        t = C.apply(q.world, q.tris) @ C.C3.T; P[n] = dict(at=np.array(w["at"]), t=t, mats=q.mats); [bad.append(f"{n}: material {x}") for x in set(q.mats)-MATS]
        p = t.reshape(-1, 3); R = np.array(w["rooms"]+w.get("spare", [])); far = np.min([np.maximum(np.maximum(lo-t, t-hi), 0).max((1, 2)) for lo, hi in R], axis=0); i = far.argmax()
        far[i] > .0006 and bad.append(f"{n}: {(far > .0006).sum()} triangles lie whole in no room, the worst {far[i]*1000:.1f} mm out, middle {C.fmt(t[i].mean(0))}")
        for lo, hi in np.array(w["rooms"]):
            near = p[((p > lo-.0006) & (p < hi+.0006)).all(1)]
            if len(near) < 4 or (np.ptp(near, axis=0) < .7*(hi-lo)).any(): bad.append(f"{n}: the room {C.fmt(lo)} to {C.fmt(hi)} is not filled")
        for lo, hi in d["void"].get(n, []):
            hit = C.tri_box(t, np.array(lo), np.array(hi))
            if len(hit): bad.append(f"{n} stands in the free space {C.fmt(lo)} to {C.fmt(hi)}, a face at {C.fmt(t[hit[0]].mean(0))}")
        sol, open_ = C.solids(t)[:2]; len(open_) and bad.append(f"{n}: {len(open_)} open edges"); loose = C.floating(sol, name == "hand_bench_rails"); len(loose) != LOOSE.get(n, 0) and bad.append(f"{n}: {len(loose)} groups hang loose, one at {[np.round(v, 3).tolist() for v in loose[0][1:]] if loose else ''}")
        sq = C.square_edges(sol); sq and bad.append(f"{n}: {len(sq)} square edges, one at {np.round(sq[0][1], 3)}"); flat = C.one_plane(t, q.mats, sol); flat and bad.append(f"{n}: two colours in one plane, {list(flat.items())[0]}")
        np.einsum("ij,ij->i", t[:, 0], np.cross(t[:, 1], t[:, 2])).sum() > 0 or bad.append(f"{n} is inside out")
    tris = sum(len(q["t"]) for q in P.values()); lo, hi, kb = d["limits"]; lo <= tris <= hi or bad.append(f"{tris} triangles, {lo} to {hi} asked"); g.kb <= kb or bad.append(f"{g.kb:.0f} KB, {kb} allowed"); g.textured and bad.append("it carries textures")
    print(f"{name}: {tris} triangles, {g.kb:.0f} KB"); return P
# Pairs that turn or run in each other: 9 means anywhere, else how near the second node's own axis, along x, they may meet.
JOINTS = {("Bench", "Bail"): .016, ("Bridge", "Trigger"): .014, ("Bridge", "Roller"): .021, ("Bench", "Wheel"): .024, ("Bench", "Brake"): .013}
def kind(n): return next((k for k in ("Track_Pin", "Trigger", "Roller", "Wheel", "Brake") if n.startswith(k)), n)
def fine(t, most=.01):
    """The same faces in pieces no longer than `most`, so that a joint excuses only what is really near its pin."""
    done = []
    while len(t):
        e = np.linalg.norm(t[:, [1, 2, 0]]-t, axis=2); k = e.argmax(1); ok = e.max(1) <= most; done.append(t[ok]); t, k = t[~ok], k[~ok]; i = np.arange(len(t))
        a, b, c = t[i, k], t[i, (k+1) % 3], t[i, (k+2) % 3]; m = (a+b)/2; t = np.concatenate((np.stack((a, m, c), 1), np.stack((m, b, c), 1)))
    return np.concatenate(done)
class Moves:
    def __init__(s, P): s.P, s.seen, s.trees = P, {}, {}
    def pose(s, bench=0, held=0, bridge=0, pins=0, trigger=0):
        """bench along s, bar held 0..1, bridge along s, pins pulled 0..1, triggers squeezed 0..1: every node's matrix over rest."""
        go = C.move(0, bench, 0); on = go @ C.move(0, bridge, 0); m = {}
        for n, q in s.P.items():
            k = kind(n); side = 1 if q["at"][0] > 0 else -1
            m[n] = {"Bench": go, "Bail": go @ about("x", 30*held, q["at"]), "Latch": go @ C.move(0, 0, .045*held), "Brake": go @ about("x", 4*held, q["at"]), "Bridge": on,
                    "Track_Pin": on @ C.move(-.045*pins*side, 0, 0), "Trigger": on @ about("x", -9*trigger, q["at"]), "Roller": on, "Wheel": go}.get(k, np.eye(4) if n in SPEC["hand_bench_rails"]["nodes"] or n == "Mat" else go)
        return m
    def tree(s, n, m): return C.bvh(C.apply(m[n], s.P[n]["t"]))
    def hits(s, x, y, m):
        a, b = (C.apply(m[n], s.P[n]["t"]) for n in (x, y))
        if (a.min((0, 1)) > b.max((0, 1))).any() or (b.min((0, 1)) > a.max((0, 1))).any(): return 0
        key = (kind(x), kind(y)); r = JOINTS.get(key, 0)
        if r == 9: return 0
        h = C.bvh(a).overlap(C.bvh(b))
        if h and r:
            a, b = (fine(q[sorted({v[i] for v in h})]) for i, q in enumerate((a, b))); h = C.bvh(a).overlap(C.bvh(b)); c = (m[y] @ np.array([*s.P[y]["at"], 1]))[1:3]; out = lambda t: np.linalg.norm(np.maximum(t[:, 1:].min(0)-c, 0)+np.maximum(c-t[:, 1:].max(0), 0)); h = [1 for i, j in h if out(a[i]) > r and out(b[j]) > r]
        return len(h)
    def meet(s, what, pairs, m):
        for x, y in pairs:
            if (x, y) not in s.seen and s.hits(x, y, m): s.seen[x, y] = f"{x} runs into {y}: {what}"
def motion(P, bad):
    M = Moves(P); on = [n for n in P if kind(n) in ("Bridge", "Track_Pin", "Trigger", "Roller")]; low = [n for n in P if kind(n) in ("Bail", "Latch", "Brake", "Wheel")]; cov = [n for n in P if n.startswith(("Cover", "Shelf"))]
    base = [("Bench", n) for n in low+on]+[(a, b) for a, b in itertools.combinations(on, 2)]+[(a, b) for a, b in itertools.combinations(low, 2)]
    M.meet("at rest", base+[(a, b) for a in low for b in on], M.pose())
    for i in range(13): M.meet(f"bar held {i/12:.0%}", [("Bench", n) for n in low]+[(a, b) for a, b in itertools.combinations(low, 2)], M.pose(held=i/12))
    for i in range(11): M.meet(f"triggers squeezed {i/10:.0%}", [("Bench", n) for n in on]+[(a, b) for a, b in itertools.combinations(on, 2)], M.pose(trigger=i/10, pins=i/10))
    for i in range(53): M.meet(f"bridge run {i*2} cm", [("Bench", n) for n in on]+[(c, n) for c in cov for n in on], M.pose(bridge=RUN*i/52, pins=1, trigger=1))
    for at in (0, RUN):
        M.meet("track pins home", [("Bench", n) for n in on], M.pose(bridge=at))
        for d in (-.015, .015):
            for n in ("Track_Pin_R", "Track_Pin_L"): M.hits("Bench", n, M.pose(bridge=at+d)) or bad.append(f"{n} doesn't hold the bridge at {at:+.2f}: it slides {d*1000:.0f} mm")
        for d, m in ((-.05 if at else .05, M.pose(bridge=at+(-.05 if at else .05), pins=1)),): any(M.hits("Bench", n, m) for n in ["Bridge"]+[r for r in on if r.startswith("Roller")]) or bad.append(f"no stop in the tracks: the bridge runs {d*1000:.0f} mm past {at:+.2f}")
    up = {n: C.apply(C.move(0, 0, .001), P[n]["t"]) for n in cov}
    for n, t in up.items():
        C.bvh(t).overlap(C.bvh(P["Bench"]["t"])) and bad.append(f"{n} cuts into the bench")
        lo, hi = P[n]["t"].min((0, 1)), P[n]["t"].max((0, 1)); tree = C.bvh(P["Bench"]["t"]); mid = (lo+hi)/2
        spots = [(x, mid[1]) for x in (lo[0]+.008, hi[0]-.008)] + ([(mid[0], y) for y in (lo[1]+.008, hi[1]-.008)] if n.startswith("Cover") else [])
        for x, y in spots:
            h = tree.ray_cast((x, y, .36), (0, 0, -1))[0]; (h is not None and abs(h[2]-.353) < .0007) or bad.append(f"nothing under {n}'s edge at x {x:.3f}, s {y:.3f}")
    ride = ["Bench", "Latch"]+[n for n in low if kind(n) in ("Wheel", "Brake")]
    for i in range(47): M.meet(f"bench rolled {i*AWAY/46:.2f} m", [("Rails", n) for n in ride], M.pose(bench=AWAY*i/46, held=1))
    for at in (0, AWAY):
        M.meet("latch down in its socket", [("Rails", "Latch")], M.pose(bench=at))
        for d in (-.012, .012): M.hits("Rails", "Latch", M.pose(bench=at+d)) or bad.append(f"the latch doesn't hold the bench at {at:.2f}: it rolls {d*1000:.0f} mm")
    for d in (-.02, AWAY+.02): M.hits("Rails", "Wheel_FR", M.pose(bench=d, held=1)) or M.hits("Rails", "Wheel_BR", M.pose(bench=d, held=1)) or bad.append(f"the grooves have no end: the bench rolls to {d:.2f}")
    for n in ("Wheel_FR", "Wheel_BL"): M.hits("Rails", n, {**M.pose(), n: C.move(.006, 0, 0)}) or bad.append(f"{n} isn't guided: it moves 6 mm sideways")
    for n in ("R", "L"):
        gap = lambda h: min((C.bvh(C.apply(M.pose(held=h)["Brake_"+n], P["Brake_"+n]["t"])).find_nearest(v)[3] or 9) for v in P["Wheel_B"+n]["t"].reshape(-1, 3)[::2])
        q = P["Brake_"+n]["at"]; tree = M.tree("Brake_"+n, M.pose()); near = [tree.find_nearest((q[0]+d, 4.95+math.sqrt(.098**2-(z-.1)**2), z))[3] for z in np.arange(.074, .1441, .007) for d in (-.013, .013)]
        sum(v < .0025 for v in near) >= 18 or bad.append(f"Brake_{n}'s shoe follows the tread over {sum(v < .0025 for v in near)/2*7:.0f} mm, 60 asked")
        gap(0) < .0025 or bad.append(f"Brake_{n} is {gap(0)*1000:.1f} mm off its wheel at rest"); gap(1) > .002 or bad.append(f"Brake_{n} still touches with the bar held")
    b = P["Bail"]["t"]; q = C.apply(M.pose(held=1)["Bail"], b); q = q[(q[..., 0].min(1) < .1) & (q[..., 0].max(1) > -.1)].reshape(-1, 3) if len(q) else q; far = np.hypot(q[:, 1]-5.28, q[:, 2]-1.02).min(); (.019 < far < .024) or bad.append(f"the bail, held, is {far*1000:.0f} mm from the push bar's middle, 19 to 24 asked")
    bad += list(M.seen.values())
def main(argv):
    out = Path(argv[argv.index("--out")+1]) if "--out" in argv else HERE/"output"; P, total = {}, 0
    for name in SPEC:
        bad = []; P.update(look(name, out, bad)); total += len(bad); [print("  FAULT", b) for b in bad[:14]]
    bad = []
    if len(P) == sum(len(d["nodes"]) for d in SPEC.values()): motion(P, bad)
    else: bad.append("motions not tried: a node is missing")
    total += len(bad); [print("  FAULT", b) for b in bad[:16]]; print("ALL PASS" if not total else f"{total} FAULTS")
    if total: raise SystemExit(1)
if __name__ == "__main__": main(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else [])
