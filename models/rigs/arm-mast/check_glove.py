"""Checks the arm mast's gloves and their stand: blender -b --factory-startup --python-exit-code 1 --python models/rigs/arm-mast/check_glove.py [-- --out DIR]
Numbers are those of brief-glove.md; reading, solids, edges and planes come from check.py."""
import math, sys
from pathlib import Path
sys.dont_write_bytecode = True; HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import numpy as np
import check as C
LONG, SHORT, MID = .078, .07332, .060; ROW = (-.063, -.021, .021, .063); MATS = {"yellow", "steel", "graphite", "rubber", "deep_slate", "bronze", "lamp"}
LIM = {"mast_glove_r": (5000, 11000, 420), "mast_glove_l": (5000, 11000, 420), "mast_glove_stand": (1200, 3000, 140)}
def tree():
    """Node: parent, place on the parent, room lo, room hi, for the right glove; an empty has no room."""
    t = {"Glove": (None, (0, 0, 0), (-.095, -.095, -.133), (.095, .100, .245))}
    for i, y in enumerate(ROW):
        L = SHORT if i in (0, 3) else LONG; n = f"Finger{i+1}_"
        t[n+"A"] = ("Glove", (.009, y, -.120), (-.025, -.0195, -L-.013), (.0235, .0195, .013)); t[n+"B"] = (n+"A", (0, 0, -L), (-.0205, -.0195, -MID-.013), (.0225, .0195, .013)); t[n+"C"] = (n+"B", (0, 0, -MID), (-.019, -.0195, -.0425), (.017, .0195, .013))
    t["Thumb_A"] = ("Glove", (-.006, .1095, -.030), (-.022, -.0215, -.118), (.022, .022, .015)); t["Thumb_B"] = ("Thumb_A", (0, 0, -.105), (-.0195, -.0155, -.0425), (.018, .022, .013)); t["Lens"] = ("Glove", (.090, 0, -.060), (-.004, -.012, -.012), (.006, .012, .012))
    t["Loom"] = ("Glove", (0, -.082, .225), None, None); return t
STAND = {"Stand": (None, (0, 0, 0), None, None), "Mount_Glove": ("Stand", (0, 1.02, -.12), None, None), "Loom_Post": ("Stand", (0, .62, -.055), None, None)}
ROOMS = [((-.0925, 0, -.12), (.0925, .065, .12)), ((-.055, 0, -.055), (.055, .905, .055)), ((-.05, .80, -.325), (.05, .905, .055)), ((-.0925, .86, -.19), (.0925, 1.036, -.15)), ((-.0925, .86, -.30), (.0925, 1.036, -.26)), ((-.03, .59, -.075), (.03, .65, 0))]   # (x, y up, z = -f)
ry = lambda d: np.array([[math.cos(d), 0, math.sin(d), 0], [0, 1, 0, 0], [-math.sin(d), 0, math.cos(d), 0], [0, 0, 0, 1.]])
def shift(p): m = np.eye(4); m[:3, 3] = p; return m
def go(m, t): return t @ m[:3, :3].T+m[:3, 3]
def poses(T, m, s, bar=0):
    """Every node's matrix with the fingers m closed (the little finger first) and the thumb s across."""
    a = {}
    for i in range(4):
        p = max(0, min(1, m*1.36-i*.12)); a.update({f"Finger{i+1}_{k}": v*p for k, v in zip("ABC", (66, 84, 84))})
    if bar:
        for i in range(4): p = max(0, min(1, m*1.36-i*.12)); a.update({f"Finger{i+1}_A": 7*min(1, p/.2), f"Finger{i+1}_B": (80 if i in (0, 3) else 90)*p, f"Finger{i+1}_C": (74 if i in (0, 3) else 62)*p})
    a["Thumb_A"], tip = (41*s/.6, 30*s/.6) if s <= .6 else (41+8*(s-.6)/.4, 30+40*(s-.6)/.4); a["Thumb_B"] = -tip; W = {}
    for n, (up, at, *_) in T.items(): W[n] = (W[up] if up else np.eye(4)) @ shift(at) @ ry(math.radians(a.get(n, 0)))
    return W
def meet(A, B): return [(i, j) for i, j in A.overlap(B)]
def model(name, out):
    bad = []; path = out/f"{name}.glb"
    if not path.exists(): return [f"no GLB at {path.name}"], ""
    g = C.Glb(path); left = name.endswith("_l"); T = STAND if name.endswith("stand") else tree(); flip = np.array([-1 if left else 1, 1, 1]); P = {}
    if g.twice: bad.append(f"two nodes share a name: {g.twice[:3]}")
    for n in g.nodes:
        if n not in T: bad.append(f"node {n} is not in the brief")
    for n, (up, at, lo, hi) in T.items():
        d = g.nodes.get(n)
        if d is None: bad.append(f"node {n} is missing"); continue
        if d.parent != up: bad.append(f"{n} hangs on {d.parent}, not {up}")
        if np.abs(d.local[:3, 3]*flip-at).max() > .0004: bad.append(f"{n} stands at {np.round(d.local[:3, 3], 4)} on {up}")
        if not np.allclose(d.local[:3, :3], np.eye(3), atol=1e-4): bad.append(f"{n} is turned or scaled at rest")
        if lo is None and n != "Stand":
            if d.tris is not None: bad.append(f"{n} must be an empty")
            continue
        if d.tris is None: bad.append(f"{n} has no mesh"); continue
        t = d.tris*flip; t = t[:, ::-1] if left else t; P[n] = t
        for x in set(d.mats): x in MATS or (name.endswith("stand") and x == "slate") or bad.append(f"{n}: material {x}")
        if lo is not None:
            over = max((np.array(lo)-t.reshape(-1, 3)).max(), (t.reshape(-1, 3)-np.array(hi)).max()); over > .0006 and bad.append(f"{n} leaves its room by {over*1000:.1f} mm")
            size = np.ptp(t.reshape(-1, 3), axis=0)/(np.array(hi)-lo); size.min() < .70 and n != "Lens" and bad.append(f"{n} fills only {size.min()*100:.0f} % of its room")
            if n == "Glove":
                q = t.reshape(-1, 3); r = np.hypot(q[:, 0], q[:, 1])-np.interp(q[:, 2], (-.012, .026, .030, .070, .140, .180, .240), (.050, .051, .058, .058, .072, .072, .080)); band = ((q[:, 2] > .03) & (q[:, 2] < .07)) | ((q[:, 2] > .14) & (q[:, 2] < .18))
                if (r[band] > .0006).any(): bad.append(f"the sleeve stands {r[band].max()*1000:.1f} mm out of its round where the cradle holds it")
                skin = C.bvh(t)
                for z, rad in [(z, .058) for z in (.035, .050, .065)]+[(z, .072) for z in (.145, .160, .175)]:
                    hits = [skin.ray_cast((.15*math.cos(w), .15*math.sin(w), z), (-math.cos(w), -math.sin(w), 0))[0] for w in (k*math.pi/8 for k in range(16))]; wide = [math.hypot(h[0], h[1]) if h else 0 for h in hits]
                    if min(wide) < rad-.001 or max(wide) > rad+.001: bad.append(f"the sleeve's radius at z {z} is {min(wide):.4f} to {max(wide):.4f}, not {rad}")
        else:
            far = min(np.maximum(np.maximum(np.array(a)-t.reshape(-1, 3), t.reshape(-1, 3)-np.array(b)), 0).max(1) for a, b in ROOMS) if len(ROOMS) == 1 else np.min([np.maximum(np.maximum(np.array(a)-t.reshape(-1, 3), t.reshape(-1, 3)-np.array(b)), 0).max(1) for a, b in ROOMS], axis=0)
            far.max() > .0006 and bad.append(f"the stand leaves its rooms by {far.max()*1000:.1f} mm")
            tree_ = C.bvh(t); down = lambda x, z: (tree_.ray_cast((x, 1.2, z), (0, -1, 0))[0] or (0, 0, 0))[1]
            for z, rad in ((-.17, .058), (-.28, .072)):
                under = lambda x: 1.02-math.sqrt(rad*rad-x*x)
                if any(down(x, z+k) > under(x)-.0003 for x in (-.05, -.03, 0, .03, .05) for k in (-.012, 0, .012)): bad.append(f"the cradle at z {z} stands in the sleeve's way")
                if not under(0)-.004 < down(0, z): bad.append(f"the cradle at z {z} doesn't carry the sleeve")
        h = t @ C.C3.T; sol, open_ = C.solids(h)[:2]; len(open_) and bad.append(f"{n}: {len(open_)} open edges")
        loose = C.floating(sol, n == "Stand"); loose and bad.append(f"{n}: {len(loose)} loose solids"); sq = C.square_edges(sol); sq and bad.append(f"{n}: {len(sq)} square edges, one at {np.round(sq[0][1], 3)}")
        flat = C.one_plane(h, d.mats, sol); flat and bad.append(f"{n}: two colours in one plane, {list(flat)[0]}")
        v = float(np.einsum("ij,ij->i", t[:, 0], np.cross(t[:, 1], t[:, 2])).sum()/6); v <= 0 and bad.append(f"{n} is inside out")
    tris = sum(len(t) for t in P.values()); lo, hi, kb = LIM[name]
    if not lo <= tris <= hi: bad.append(f"{tris} triangles, {lo} to {hi} asked")
    if g.kb > kb: bad.append(f"{g.kb:.0f} KB, {kb} allowed")
    if g.textured: bad.append("it carries textures")
    if len(P) == 16: bad += motion(T, P)
    return bad, f"{tris} triangles, {g.kb:.0f} KB"
def crossing(a, b):
    """Where two triangles cut each other: the ends of the cut."""
    out = []
    for s, t in ((a, b), (b, a)):
        n = np.cross(t[1]-t[0], t[2]-t[0]); L = np.linalg.norm(n)
        if L < 1e-14: continue
        n = n/L; h = (s-t[0])@n
        for i in range(3):
            p, q, u, v = s[i], s[(i+1) % 3], h[i], h[(i+1) % 3]
            if u*v > 0 or abs(u-v) < 1e-12: continue
            x = p+(q-p)*u/(u-v)
            if all(np.cross(t[(k+1) % 3]-t[k], x-t[k])@n >= -1e-10 for k in range(3)): out.append(x)
    return out
def motion(T, P):
    """The fingers every 2 degrees of the middle knuckle, free and round the bar, and the thumb across at four of their poses: parts meet only inside their shared knuckle."""
    seen = {}; hinge = lambda a, b: T[b][0] == a
    for m, s, bar in [(i/62, 0, 0) for i in range(63)]+[(i/8, k/35, 0) for i in (0, 3, 5, 8) for k in range(36)]+[(i/45, .6, 1) for i in range(46)]:
        W = poses(T, m, s, bar); Q = {n: go(W[n], t) for n, t in P.items() if n != "Lens"}; B = {n: C.bvh(t) for n, t in Q.items()}; box = {n: (t.reshape(-1, 3).min(0), t.reshape(-1, 3).max(0)) for n, t in Q.items()}; N = list(Q)
        for i, a in enumerate(N):
            for b in N[i+1:]:
                if (a, b) in seen or (box[a][0] > box[b][1]).any() or (box[b][0] > box[a][1]).any(): continue
                hit = meet(B[a], B[b])
                if hit and hinge(a, b):
                    o = W[b][:3, 3]; ax = W[b][:3, 1]
                    far = lambda t: np.linalg.norm(np.cross(t-o, ax), axis=2).max(1) > .0165; fa, fb = far(Q[a]), far(Q[b])
                    hit = [1 for x, y in hit if fa[x] and fb[y] and any(np.linalg.norm(np.cross(c-o, ax)) > .0165 for c in crossing(Q[a][x], Q[b][y]))]
                if hit: seen[(a, b)] = f"{b} runs into {a} with the fingers {m:.2f} shut, the thumb {s:.2f} across"
    return list(seen.values())
def cradle(out, name):
    """The finished glove in the finished stand, lying and lifted straight up, 5 mm at a time: nothing may touch."""
    try: g, s = C.Glb(out/f"{name}.glb"), C.Glb(out/"mast_glove_stand.glb")
    except FileNotFoundError: return []
    flip = np.array([-1 if name.endswith("_l") else 1, 1, 1]); T = tree(); st = [C.bvh(d.tris) for d in s.nodes.values() if d.tris is not None]; bad = []
    for m in (0, .5, 1):
        W = poses(T, m, 0)
        for n, d in g.nodes.items():
            if d.tris is None or n not in W or n == "Lens": continue
            for k in range(21):
                rest = shift((0, 1.02+k*.005, -.12)) @ ry(math.pi); t = C.bvh(go(rest, go(W[n], d.tris*flip)))
                if any(t.overlap(x) for x in st): bad.append(f"{n} cuts into the stand, lifted {k*5} mm, fingers {m} shut"); break
    return bad
def main(argv):
    out = Path(argv[argv.index("--out")+1]) if "--out" in argv else HERE/"output"; total = 0
    for name in [a for a in argv if a in LIM] or LIM:
        bad, line = model(name, out); bad += cradle(out, name) if "_stand" not in name else []; total += len(bad); print(f"{name}: {line}"); [print("  FAULT", b) for b in bad[:14]]
    print("ALL PASS" if not total else f"{total} FAULTS")
    if total: raise SystemExit(1)
if __name__ == "__main__": main(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else [])
