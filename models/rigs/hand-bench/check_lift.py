"""Checks the lifting head: blender -b --factory-startup --python-exit-code 1 --python models/rigs/hand-bench/check_lift.py [-- --out DIR]
Places, rooms, pads and moves come from spec_lift.json; the bench, its bridge and rollers from the finished hand_bench.glb; the side arms from
spec_palm.json, as the boxes they are built in. Reading, rooms, solids and touch come from check_bench.py and check_palm.py."""
import itertools, json, math, struct, sys
from pathlib import Path
sys.dont_write_bytecode = True; HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import numpy as np
import check_palm as K
B, C = K.B, K.C; S = json.loads((HERE/"spec_lift.json").read_text()); NAME = "hand_bench_lifting_head"; NODES = S[NAME]["nodes"]; RUN, ACROSS = S["bridge_run"], S["across"]
B.SPEC, B.LOOSE, K.NODES = {NAME: S[NAME]}, S["loose"], NODES; HARD = set(B.MATS)
LOW, HIGH = NODES["Rise"]["move"]["z"]; WITH = NODES["Rise"]["move"]["with_thumb"]
stroke = lambda o: ACROSS*(1+math.tan(math.radians(90*o-45))); late = lambda o: max(0, min(1, (o-.45)/.5))
def under(n):
    while n: yield n; n = NODES[n]["parent"] if n in NODES else None
RISES = [n for n in NODES if "Rise" in under(n)]; STAYS = [n for n in NODES if n not in RISES and n != "Leg_Clamp"]
def cube(lo, hi):
    c = np.array(list(itertools.product(*zip(lo, hi)))); return c[[[0, 1, 3], [0, 3, 2], [4, 6, 7], [4, 7, 5], [0, 4, 5], [0, 5, 1], [2, 3, 7], [2, 7, 6], [0, 2, 6], [0, 6, 4], [1, 5, 7], [1, 7, 3]]]
def drawn(path, node):
    """The faces of a node's second shape, in the bench's metres; None if there is none."""
    raw = path.read_bytes(); size = struct.unpack_from("<I", raw, 12)[0]; j = json.loads(raw[20:20+size]); data = raw[28+size:]
    kind = {5121: "u1", 5123: "<u2", 5125: "<u4", 5126: "<f4"}
    def take(view, off, ct, n, wide): v = j["bufferViews"][view]; return np.frombuffer(data, kind[ct], n*wide, v.get("byteOffset", 0)+off).reshape(n, wide)
    def read(i):
        a = j["accessors"][i]; wide = {"SCALAR": 1, "VEC3": 3}[a["type"]]; out = take(a["bufferView"], a.get("byteOffset", 0), a["componentType"], a["count"], wide).astype(float) if "bufferView" in a else np.zeros((a["count"], wide)); s = a.get("sparse")
        if s: out = out.copy(); out[take(s["indices"]["bufferView"], s["indices"].get("byteOffset", 0), s["indices"]["componentType"], s["count"], 1).ravel()] = take(s["values"]["bufferView"], s["values"].get("byteOffset", 0), a["componentType"], s["count"], wide)
        return out
    n = next((n for n in j["nodes"] if n.get("name") == node), None); me = j["meshes"][n["mesh"]] if n and "mesh" in n else None
    if not me or any(len(p.get("targets", [])) != 1 for p in me["primitives"]) or me.get("extras", {}).get("targetNames") != ["drawn"]: return None
    t = np.concatenate([(read(p["attributes"]["POSITION"])+read(p["targets"][0]["POSITION"]))[read(p["indices"]).ravel().astype(int)].reshape(-1, 3, 3) for p in me["primitives"]])
    return C.apply(C.Glb(path).nodes[node].world, t) @ C.C3.T
class Lift(K.Palm):
    def faces(s, n, m, small=False):
        if "delta" not in s.P[n]:
            return super().faces(n, m, small)
        t = s.P[n]["t"]+m["draw"]*s.P[n]["delta"]
        return C.apply(m[n], K.thin(t) if small else t)

    def tree(s, n, m, small):
        if "delta" not in s.P[n]:
            return super().tree(n,m,small)
        key = n, small, m[n].round(7).tobytes(), m["draw"]
        if key not in s.kept:
            t = s.faces(n,m,small)
            s.kept[key] = C.bvh(t), t.min((0,1)), t.max((0,1))
        return s.kept[key]

    def world(s, v):
        """v: bridge 0..1 of its way, dz of the head, o the handle 0..1, q the squeeze lever, t the rocker -1..1 (1: up cord pulled); slide and leg only to try them apart."""
        m, on, o, q, t = {}, C.move(0, RUN*v.get("bridge", 0), 0), v.get("o", 0), v.get("q", 0), v.get("t", 0)
        def of(n):
            if n in m: return m[n]
            if n not in NODES: m[n] = on if n.startswith(("Bridge", "Trigger", "Roller", "Track")) else np.eye(4); return m[n]
            d = NODES[n]; go = d.get("move") or {}; w = of(d["parent"]) if d["parent"] else on if d["on"] == "Bridge" else np.eye(4)
            if n == "Rise": w = w @ C.move(0, 0, v.get("dz", 0))
            elif n == "Slide": w = w @ C.move(0, stroke(v.get("slide", o)), 0)
            elif n.startswith("Pilot"): w = w @ C.move(0, 0, go["z"]*late(o))
            elif n == "Trip_Rollers": w = w @ C.move(go["x"]*(0 < o < 1), 0, 0)
            elif n == "Feeler": w = w @ C.move(0, go["s"]*(v.get("bridge", 0) > 0), 0)
            elif "turn" in go: axis, deg = go["turn"]; w = w @ B.about({"z": "h"}.get(axis, axis), deg*(o if axis == "z" else q if n == "Squeeze" else t), d["at"])
            elif n.startswith("Cord"): w = w @ C.move(0, 0, go["z"]*t)
            elif n in ("Link", "Handle_Pin"): w = w @ C.move(0, go.get("s", 0)*q, go.get("z", 0)*q)
            m[n] = w; return w
        for n in s.P: of(n)
        m["draw"] = late(o)
        return m
    def bump(s, a, b, m):
        """Do these two run into each other here? For what must hold."""
        return bool(s.tree(a, m, True)[0].overlap(s.tree(b, m, False)[0]))
def pilots(P, bad, targets):
    """Opening a pilot pulls both cheeks in. Only the parent supplies the rise."""
    for n,t in targets.items():
        d = NODES[n]
        if t is None or t.shape != P[n]["t"].shape:
            bad.append(f"{n}: missing drawn jaw shape")
            continue
        want = P[n]["t"].copy()
        x,s,z = d["at"]
        jaws = want[...,2] < z+.04
        want[...,1][jaws] -= np.sign(want[...,1][jaws]-s)*d["move"]["contraction"]
        if not jaws.any() or np.max(abs(t-want)) > .00004:
            bad.append(f"{n}: jaws do not contract by 0.6 mm")
        else:
            P[n]["delta"] = t-P[n]["t"]

def motion(P, bad, far):
    M = Lift(P, bad); own = list(NODES); rest = [n for n in P if n not in NODES]; ride = STAYS+RISES
    go = lambda what, movers, others, **v: M.meet(what, movers, others, M.world(v))
    swept = [n for n in ride if n != "Coil"]
    go("waiting", own, own+rest)
    for i in range(45): dz = LOW+(HIGH-LOW)*i/44; go(f"head at {dz:+.2f}, bridge at its rear stop", RISES, own+rest, dz=dz)
    for i in range(20): dz = HIGH*i/19; [go(f"head at {dz:+.2f} over the palm, handle {o:.0%} open", RISES, own+rest, dz=dz, o=o, bridge=1) for o in (0, 1)]
    for dz, br in ((0, 1), (HIGH, 1), (HIGH, 0)):
        for i in range(25): go(f"handle turned {i/24:.0%}, head at {dz:+.2f}", RISES+["Trip_Rollers"], own+rest, dz=dz, o=i/24, q=1, bridge=br)
    for i in range(9): [go(f"squeezed {i/8:.0%}", RISES, own, q=i/8, o=o) for o in (0, 1)]
    for i in range(80):                          # past the frame, posts and side arms: thumb high, empty and open, then low enough to test the way down
        for dz, o in ((WITH, 0), (HIGH, 1)): go(f"bridge {i/79:.0%} of its way, head at {dz:+.2f}", swept, rest+["Leg_Clamp"], bridge=i/79, dz=dz, o=o)
    hang = [n for n in STAYS if n.startswith(("Rocker", "Cord", "Grip"))]
    for i in range(13): t = i/6-1; go(f"rocker tipped {t:+.0%}", hang, own+rest, t=t)
    # what must hold
    say = lambda ok, text: ok or bad.append(text)
    for o, turn in ((0, .06), (1, .94)): say(M.bump("Handle_Pin", "Rise", M.world(dict(o=turn))), f"the dropped handle pin doesn't hold the handle at {o:.0%}")
    for dz in (LOW, -.3, .2, WITH): say(M.bump("Trip", "Head_Base", M.world(dict(o=.5, dz=dz, q=1))), f"the trip rod turns with the head at {dz:+.2f}")
    for leg in ("Leg_R", "Leg_L", "Trip"): [say(M.bump(leg, "Slide", M.world(dict(o=o, slide=o+d))), f"the slide doesn't turn {leg} at {o:.0%}") for o, d in ((.1, .12), (.5, .1), (.9, -.12))]
    for p in [n for n in NODES if n.startswith("Pilot")]:
        x, s, _ = NODES[p]["at"]; t = P[p]["t"].reshape(-1, 3); j = t[t[:, 2] < NODES[p]["rooms"][0][1][2]+.001]; r = np.hypot(j[:, 0]-x, j[:, 1]-s).max() if len(j) else 0
        say(.00652 < r < .00665, f"{p}: jaws are {2000*r:.2f} mm across, 13.2 asked")
    for state, o in (("shut", 0), ("open", 1)):   # the rollers find each groove as deep as it should be
        t = C.bvh(M.faces("Trip", M.world(dict(o=o)))); wrong = []; at = NODES["Trip"]["at"]
        for off, a, e in S["grooves"][state]:
            for k in range(118):
                d = .004+.01*k; hit = t.ray_cast((at[0]-.0095, at[1]+.8*off, NODES["Rise"]["rooms"][4][0][2]-d), (1, 0, 0), .02)[3]
                if min(abs(d-a), abs(d-e), *(abs(d-n) for n in S["necks"])) < .009: continue
                if hit is None or abs(hit-(.0045 if a < d < e else .0015)) > .0003: wrong.append(d)
        say(not wrong, f"trip rod, handle {state}: {len(wrong)} places wrong, the first {1000*wrong[0] if wrong else 0:.0f} mm under the head plate")
    for name, d in S["pads"].items():
        K.SOFT = {"nylon", "bronze", "rubber"} if name.startswith("AR-") else HARD
        for hand, say_ in ((1, "left hand"), (-1, "right hand")) if name.startswith("AR-") else ((1, "at rest"),): M.touch(f"{name}, {say_}", [n[:-1]+{"L": "R", "R": "L"}[n[-1]] if hand < 0 else n for n in d["nodes"]], M.world({}), d["at"], hand)
    # the coil, drawn out
    if far is None: bad.append("Coil has no second shape called `drawn`"); return
    near = P["Coil"]["t"]
    if near.shape != far.shape: bad.append("Coil: its second shape has other faces"); return
    R = np.array(NODES["Coil"]["drawn"]); p = far.reshape(-1, 3); out = np.min([np.maximum(np.maximum(lo-p, p-hi), 0).max(1) for lo, hi in R], axis=0); say(out.max() < .001, f"Coil, drawn: {(out > .001).sum()} corners out of its rooms, the worst {1000*out.max():.1f} mm")
    for lo, hi in R: q = p[((p > lo-.001) & (p < hi+.001)).all(1)]; say(len(q) > 8 and (np.ptp(q, axis=0) > .55*(hi-lo)).all(), f"Coil, drawn: nothing much in {C.fmt(lo)} to {C.fmt(hi)}")
    say(abs(far[..., 1].min()-near[..., 1].min()) < .0006, "Coil: its front end leaves the air block"); say(abs(far[..., 1].max()+RUN-near[..., 1].max()) < .0006, "Coil: its rear end leaves the clamp")
    others = [n for n in rest if not n.startswith(("Bridge", "Trigger", "Roller", "Track"))]
    for i in range(1, 9):
        u = i/8; t = C.apply(C.move(0, RUN*u, 0), K.thin(near+(far-near)*u)); x = C.bvh(t); w = M.world(dict(bridge=u))
        for n in others+["Leg_Clamp", "Bridge", "Air", "Head_Base", "Feeler"]: x.overlap(M.tree(n, w, False)[0]) and bad.append(f"Coil runs into {n} with the bridge {u:.0%} of its way")
def bench():
    """What it hangs on and passes: the finished bench and bridge, the posts and side arms as boxes."""
    P = {}; g = C.Glb(HERE/"output/hand_bench.glb")
    for n, q in g.nodes.items():
        if q.tris is not None: P[n] = dict(t=C.apply(q.world, q.tris) @ C.C3.T, mats=q.mats)
    arms = json.loads((HERE/"spec_palm.json").read_text())["hand_bench_side_arm"]["nodes"]
    for s in "RL": t = np.concatenate([cube(*r) for n, d in arms.items() if n.endswith("_"+s) for r in d["rooms"]+d["spare"]]); P["Side_Arm_"+s] = dict(t=t, mats=np.array(["yellow"]*len(t), object))
    t = np.concatenate([cube(*r) for r in S["posts"]]); P["Posts"] = dict(t=t, mats=np.array(["yellow"]*len(t), object)); return P
def planted(P,targets):
    """Corrupt the decoded fixture. Require the specific refusal for each fault."""
    faults = []
    P = {n: dict(q) for n,q in P.items()}
    P["Leg_R"]["mats"] = np.full_like(P["Leg_R"]["mats"],"steel")
    P["Grip"]["t"] = P["Grip"]["t"] + (0,0,.6)
    P["Handle_Pin"]["t"] = P["Handle_Pin"]["t"] + (0,0,.04)
    P["Trip"]["t"] = P["Trip"]["t"] + (.05,0,0)
    P["Slide"]["t"] = P["Slide"]["t"] + (0,0,.07)
    pilots(P,faults,{**targets,"Pilot_FL":P["Pilot_FL"]["t"]})
    motion(P,faults,None)
    for reason in ("bare steel","Head_Base runs into Grip","dropped handle pin",
                   "trip rod, handle shut","slide doesn't turn Leg_L",
                   "jaws do not contract","Coil has no second shape"):
        if not any(reason in failure for failure in faults):
            raise AssertionError(f"missed planted fault: {reason}, got {faults[:10]}")
        print("REFUSED",reason)

def main(argv):
    out = Path(argv[argv.index("--out")+1]) if "--out" in argv else HERE/"output"; bad = []; P = B.look(NAME, out, bad)
    [bad.append(f"{n}: {len(P[n]['t'])} triangles, {d['most']} allowed") for n, d in NODES.items() if n in P and len(P[n]["t"]) > d["most"]]; K.short(NODES, P, bad); total = len(bad); [print("  FAULT", b) for b in bad[:16]]
    bad = []
    if set(P) != set(NODES):
        bad.append("motions not tried: a node is missing")
    else:
        path = out/f"{NAME}.glb"
        targets = {n: drawn(path,n) for n in P if n.startswith("Pilot")}
        pilots(P,bad,targets)
        P.update(bench())
        motion(P,bad,drawn(path,"Coil"))
        if "--faults" in argv and not total and not bad:
            planted(P,targets)
    total += len(bad); [print("  FAULT", b) for b in bad[:24]]; print("ALL PASS" if not total else f"{total} FAULTS")
    if total: raise SystemExit(1)
if __name__ == "__main__": main(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else [])
