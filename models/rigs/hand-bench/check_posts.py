"""Checks the finger post and the front post: blender -b --factory-startup --python-exit-code 1 --python models/rigs/hand-bench/check_posts.py [-- --only finger|front] [--out DIR]
Places, rooms, pads and moves come from spec_posts.json, what stands around them from spec.json and spec_palm.json, the reading and the solids from check_palm.py and check_bench.py."""
import sys
ARGS = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
ONLY = ARGS[ARGS.index("--only")+1] if "--only" in ARGS else ""; sys.argv = sys.argv[:1]
import json
from pathlib import Path
sys.dont_write_bytecode = True; HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import numpy as np
import check_palm as K
B, C = K.B, K.C; PALM = K.S; S = json.loads((HERE/"spec_posts.json").read_text())
PLACES, FRONTS, ROWS, REST, HANG, NEAR, PADS, RECESS, ROUNDS = (S.pop(k) for k in ("places", "front_places", "rows", "rest", "hang", "nose_way", "pads", "recess", "rounds"))
if ONLY and ONLY not in ("front","finger"): raise SystemExit("Use --only front or finger")
if ONLY: S = {k: v for k, v in S.items() if ONLY in k}
B.SPEC = K.S = S; K.NODES = NODES = {n: d for m in S.values() for n, d in m["nodes"].items()}
B.LOOSE = {"Front_Places": 3, "Jaws_Fix": 2, "Jaws_Out": 2, **{n: 1 for n in NODES if n.startswith("Chain")}}
XP, HP, BACK = REST; G = FRONTS[2]; HANDS = ((1, "left hand"), (-1, "right hand"))
class Posts(K.Palm):
    def __init__(s, P, bad):
        super().__init__(P, bad)
        s.pairs = set()
        s.bounds = {}
        s.corners = {}
        for n,d in P.items():
            t = d["t"]
            s.corners[n] = np.array(list(K.itertools.product(*zip(t.min((0,1)), t.max((0,1))))))
    def limits(s,n,m):
        key = n,m[n].tobytes()
        if key not in s.bounds:
            p = C.apply(m[n],s.corners[n])
            s.bounds[key] = p.min(0),p.max(0)
        return s.bounds[key]
    def meet(s, what, movers, rest, m):
        # Rigidly travelling pairs only need one overlap query per relative pose.
        boxes = {n:s.limits(n,m) for n in set(movers+rest)}
        for a in movers:
            lo,hi = boxes[a]
            inv = C.inverse(m[a])
            for b in rest:
                if a==b or (a,b) in s.seen or (b,a) in s.seen: continue
                l,h = boxes[b]
                if (lo>h).any() or (hi<l).any(): continue
                key = a,b,tuple((inv@m[b]).round(9).flat)
                if key in s.pairs: continue
                s.pairs.add(key)
                super().meet(what,[a],[b],m)
    def rooms(s,what,names,m,rooms,void):
        r=np.asarray(rooms)
        for n in names:
            lo,hi=s.limits(n,m)
            hit=r[((r[:,0]<=hi)&(r[:,1]>=lo)).all(1)]
            if len(hit): super().rooms(what,[n],m,hit,void)
    def world(s, v):
        """v: how far each node has gone, 1 = its whole move; `n pressed` for the noses."""
        m = {}
        def of(n):
            if n in m: return m[n]
            d = NODES[n]; w = of(d["parent"]) if d["parent"] else np.eye(4); go, u = d.get("move") or {}, v.get(n, 0)
            if n == "Carriage": w = w @ C.move(0, 0, u)
            else: w = w @ C.move(*(go.get(k, 0)*u for k in "xsz"))
            if "press" in go: w = w @ C.move(0, go["press"]*v.get(n+" pressed", 0), 0)
            if "turn" in go: w = w @ B.about({"s": "f"}.get(go["turn"][0], go["turn"][0]), go["turn"][1]*u, d["at"])
            m[n] = w; return w
        for n in s.P: of(n)
        return m
    def shown(s, m): return [n for n in s.P if "hide" not in (NODES[n].get("move") or {}) or s.limits(n,m)[1][2] <= NODES[n]["move"]["hide"]+.0002]
def post(x=XP, h=HP, back=BACK, angle=0, swing=0., short=0., lever=0.):
    """The finger post as the design counts it: back 0 seated, HANG hung on; angle of the grip, up 90."""
    ram = min(1, max(0, 1-back/BACK)); beam = max(0, back-BACK)/(HANG-BACK)
    return dict(Finger_Post=(x-XP)/.92, Carriage=h-HP, Beam=beam, Ram=ram, Bar=angle/90, Release=swing, Crank_Out=swing, Jaws_Fix=abs(swing), Jaws_Out=abs(swing), Fork_Out=short, Post_Lever=lever, Place_Pin=lever)
def front(x=G, **v): return {"Front_Post": (x-G)/NODES["Front_Post"]["move"]["x"], **v}
def under(n): return [k for k in NODES if n in K.iter_up(k)]
def run_out(names, u): return {n: u for r in names for n in NODES if n.startswith(("Tube", "Clamp", "Plug")) and r in n}
def around():
    """Boxes of the bench, its bar held or not, and of what stands under and beside it."""
    near = lambda q: [(np.array(a), np.array(b)) for a, b in q]
    b = near(K.BENCH["hand_bench"]["nodes"]["Bench"]["rooms"]); bail = [(np.array([-.70, 5.2441, .9369]), np.array([.70, 5.2601, .9529]))]        # its long bar, let go
    b += bail+[(a+[0, K.RUN, 0], c) for a, c in near(K.BENCH["hand_bench"]["nodes"]["Bridge"]["rooms"])]
    return b+[r for m in ("hand_bench_under", "hand_bench_slots", "hand_bench_side_arm") if m in PALM_ALL for d in PALM_ALL[m]["nodes"].values() for r in near(d["rooms"])], near(K.BENCH["hand_bench"]["void"]["Bench"])
PALM_ALL = PALM
def skin(M, n, m, at, way, long, r, what, bad, slack=.0005):
    """Rays from the axis out (a bore: from outside its wall in): the nearest skin lies at r, seen from eight sides at five depths."""
    at, way = np.array(at), np.array(way, float); a = np.eye(3)[np.abs(way).argmin()]; a = np.cross(way, a); a /= np.linalg.norm(a); b = np.cross(way, a); tree = C.bvh(M.faces(n, m)); out = []
    for t in (.12, .3, .5, .7, .88):
        o = at+way*long*t
        for k in range(8):
            d = np.cos((k+.5)*np.pi/4)*a+np.sin((k+.5)*np.pi/4)*b
            h = tree.ray_cast(o.tolist(), d.tolist(), abs(r)+.02)[3] if r < 0 else None
            if r > 0: q = tree.ray_cast((o+d*(r+.003)).tolist(), (-d).tolist(), r+.003); h = None if q[3] is None else r+.003-q[3]
            low = abs(r)*np.cos(np.pi/12)-slack; out.append(h is not None and low <= h <= abs(r)+slack or (h, t))
    miss = [v for v in out if v is not True]
    if len(miss) > 12: bad.append(f"{n}: {what} {'bore' if r < 0 else 'skin'} asked at radius {abs(r)*1000:.1f}, found {'nothing' if miss[0][0] is None else '%.1f' % (miss[0][0]*1000)} on {len(miss)} of 40 rays")
def moves_finger(M, bad, box, void):
    P = M.P; mine = list(S["hand_bench_finger_post"]["nodes"]); chain = [n for n in mine if n.startswith("Chain")]; rest = M.world({}); solid = [n for n in mine if n not in chain]
    def try_(what, movers, v, others=None):
        m = M.world(v); on = M.shown(m); a = [n for n in movers if n in on]; M.meet(what, a, [n for n in (others or mine) if n in on], m); M.rooms(what, a, m, box, void); return m
    try_("at rest", mine, {}); feed = under("Beam"); bar = under("Bar"); sat = [n for n in mine if n != "Place_Rail"]
    for i in range(11): try_(f"lever held {i/10:.0%}", ["Post_Lever", "Place_Pin"], post(lever=i/10))
    for i in range(63): x = PLACES[0]+(PLACES[3]-PLACES[0])*i/62; try_(f"post slid to {x:.2f}", sat, post(x, angle=90, lever=1), ["Place_Rail"])
    for x in PLACES:
        try_(f"pin home at {x:.2f}", ["Place_Pin"], post(x), ["Place_Rail"])
        for d in (-.004, .004):
            m = M.world(post(x+d)); C.bvh(M.faces("Place_Pin", m)).overlap(C.bvh(M.faces("Place_Rail", m))) or bad.append(f"Place_Pin doesn't hold the post at {x:.2f}: it slides {d*1000:.0f} mm")
    for i in range(43): h = ROWS[0]+(ROWS[3]-ROWS[0])*i/42; try_(f"carriage at {h:.2f}", under("Carriage"), post(h=h))
    for h in (HP, *ROWS):
        m = M.world(post(h=h)); on = M.shown(m)                       # the chain reaches from the carriage into the hood without a gap
        for k in (-1, 1):
            z = np.sort(np.concatenate([(lambda t: t[(t[..., 0]*k > XP*k).all(1)][..., 2])(M.faces(n, m)) for n in chain if n in on]).reshape(-1, 3), axis=1); z = z[z[:, 0].argsort()]; top = z[0, 0]; gap = 0
            for a, _, b in z: gap = max(gap, a-top); top = max(top, b)
            gap > .001 and bad.append(f"chain torn, {gap*1000:.0f} mm, at height {h:.2f}"); top < 2.128 and bad.append(f"chain ends at {top:.2f}, under the hood, with the carriage at {h:.2f}")
    for h in (HP, ROWS[0], ROWS[3]):
        for i in range(37): try_(f"bar turned {i*5} at {h:.2f}", bar, post(h=h, angle=i*5))
    for hand, name in HANDS:
        for h in ROWS:
            for i in range(37): b = HANG*i/36; try_(f"bar {b:.2f} back, row {h:.2f}, {name}", feed, post(XP*hand, h, b, 0 if hand > 0 else 180))
    for short in (0, 1):
        for i in range(17): try_(f"handle {i/8-1:+.0%}", bar, post(swing=i/8-1, short=short), bar)
    for i in range(9): try_(f"fork over {i/8:.0%}", bar, post(short=i/8), bar)
    for i in range(5): try_("hub pin drawn", ["Hub_Pin"], dict(post(), Hub_Pin=i/4))
    for i in range(5): try_("trigger squeezed", ["Row_Trigger"], dict(post(), Row_Trigger=i/4))
    hit = lambda a, b, v: (lambda m: C.bvh(M.faces(a, m)).overlap(C.bvh(M.faces(b, m))))(M.world(v))
    for a, b, v, what in (("Beam", "Carriage", {"Beam": -.004/.36}, "beam runs out in front"), ("Beam", "Carriage", {"Beam": 1+.004/.36}, "beam runs out behind"), ("Fork_Out", "Bar", {"Fork_Out": -.03}, "fork has no long stop"), ("Fork_Out", "Bar", {"Fork_Out": 1.03}, "fork has no short stop")): hit(a, b, v) or bad.append("no stop: "+what)
    for a, b in (("Release", "Jaws_Fix"), ("Crank_Out", "Jaws_Out")):
        for s_ in (-1, 1):
            hit(a, b, {**post(swing=s_), b: 0}) or bad.append(f"{a} turned {s_*17.5:+.1f} doesn't push {b}")
            hit(a, b, {**post(swing=s_), b: .75}) or bad.append(f"{a} turned {s_*17.5:+.1f} pushes {b} less than 9.5 mm")
    for a, b, want in (("Beam", "Ram", .25), ("Carriage", "Beam", .24)):
        m = M.world(post(back=0 if a == "Beam" else HANG)); p, q = M.faces(a, m)[..., 1], M.faces(b, m)[..., 1]; hold = min(p.max(), q.max())-max(p.min(), q.min()); hold < want and bad.append(f"{b} is only {hold*1000:.0f} mm inside {a}")
    for hand, name in HANDS:                                          # each sleeve stands in its cover's recess, on the middle, and is free of it when let go
        for h, d in RECESS.items():
            m = M.world(post(XP*hand, d["h"], 0, 0 if hand > 0 else 180, swing=1, short=0 if d["long"] else 1)); t = np.concatenate([M.faces(n, m) for n in bar]).reshape(-1, 3); jaws = np.concatenate([M.faces(n, m) for n in ("Jaws_Fix", "Jaws_Out")])
            for pn, x, back, z, r, deep in d["at"]:
                q = t[(np.hypot(t[:, 0]-x*hand, t[:, 2]-z) < .02) & (t[:, 1] < back-.0006)]; far = np.hypot(q[:, 0]-x*hand, q[:, 2]-z).max() if len(q) else 1
                far > r-.0004 and bad.append(f"{pn} at {h}, {name}: {(r-far)*1000:.2f} mm between sleeve and recess, 0.4 asked"); front_ = q[:, 1].min() if len(q) else 9
                j = jaws.reshape(-1, 3); j = j[np.hypot(j[:, 0]-x*hand, j[:, 2]-z) < .02]; j = j[j[:, 1] < back+.012]
                if not len(j): bad.append(f"{pn} at {h}, {name}: no sleeve in its recess"); continue
                rub = np.hypot(j[:, 0]-x*hand, j[:, 2]-z).max(); rub < r-.0007 and bad.append(f"{pn} at {h}, {name}: sleeve only radius {rub*1000:.1f}")
                back-front_ > deep and bad.append(f"{pn} at {h}, {name}: the sleeve goes {1000*(back-front_-deep):.0f} mm deeper than its recess")
                step = C.bvh(np.concatenate([M.faces(n, m) for n in ("Bar", "Fork_Out")])); got = [step.ray_cast((x*hand+.0111*c, back-.006, z+.0111*e), (0, 1, 0), .012)[3] for c, e in ((1, 0), (-1, 0), (0, 1), (0, -1))]
                any(g is None or abs(g-.006) > .0006 for g in got) and bad.append(f"{pn} at {h}, {name}: its back doesn't stand on the stem's step")
    for n in ("Jaws_Fix", "Jaws_Out"): "rubber" in P[n]["mats"] or bad.append(f"{n} carries no rubber")                # rubber, not bare bronze, outside
def moves_front(M, bad, box, void):
    mine = list(S["hand_bench_front_post"]["nodes"]); heads = [n for n in mine if n.startswith(("Tube", "Clamp", "Jaw", "Plug", "Nose"))]; on = [n for n in mine if n != "Front_Places"]
    def try_(what, movers, v, others=mine): m = M.world(v); M.meet(what, movers, others, m); M.rooms(what, movers, m, box, void); return m
    try_("at rest", mine, {}); lift = dict(Front_Pin=1, Front_Grip=1)
    for i in range(6): try_("grip squeezed", ["Front_Grip", "Front_Pin"], {k: i/5 for k in lift})
    for i in range(69): x = FRONTS[0]+(FRONTS[3]-FRONTS[0])*i/68; try_(f"front post slid to {x:.2f}", on, front(x, **lift), ["Front_Places"])
    for x in FRONTS:
        m = M.world(front(x)); pin, ring = M.faces("Front_Pin", m), M.faces("Front_Places", m); C.bvh(pin).overlap(C.bvh(ring)) and bad.append(f"Front_Pin sits on its ring at {x:.2f}")
        for d in (-.004, .004): C.bvh(C.apply(C.move(d, 0, 0), pin)).overlap(C.bvh(ring)) or bad.append(f"Front_Pin finds no ring at {x:.2f}")
    turned = {n: 1 for n in mine if n.startswith("Nose")}
    for hand, name in HANDS:
        clamp, shut, still = ("L", "R", "L") if hand > 0 else ("R", "L", "R"); plugs = [n for n in heads if "628" in n]; rail = [n for n in heads if "626_"+clamp in n]
        for i in range(31): u = i/30; try_(f"plugs {u:.0%} out, {name}", plugs, front(G*hand, **run_out(["628"], u)))
        way = NODES["Plug_628_1"]; out = 1-NEAR/sum(-NODES[n]["move"]["s"] for n in K.iter_up("Plug_628_1") if n.startswith(("Tube", "Plug")))
        for u in (out, 1):
            for i in range(13): try_(f"noses turned {i*15}, {name}", [n for n in plugs if n.startswith("Nose")], front(G*hand, **run_out(["628"], u), **{n: i/12 for n in turned if n.endswith(shut)}))
        for i in range(9): try_(f"noses pressed in {i/8:.0%}, {name}", [n for n in plugs if n.startswith("Nose")], front(G*hand, **run_out(["628"], 1), **{n+" pressed": i/8 for n in turned if n.endswith(still)}))
        for i in range(31): try_(f"rail clamp {i/30:.0%} out, {name}", rail, front(G*hand, **run_out(["626_"+clamp], i/30)))
        for i in range(5): m = try_(f"rail clamp shuts, {name}", rail, front(G*hand, **run_out(["626_"+clamp], 1), **{"Jaw_626_"+clamp: i/4}))
        M.touch(f"AR-626, {name}", ["Clamp_626_"+clamp, "Jaw_626_"+clamp], m, PADS["AR-626 1"], hand)
        m = M.world(front(G*hand, **run_out(["628"], 1), **{n: 1 for n in turned if n.endswith(shut)}))
        for i in range(1, 5): M.touch(f"AR-628 plug {i}, {name}", [f"Plug_628_{i}", f"Nose_628_{i}{shut}"], m, PADS[f"AR-628 {i}"], hand)
    m = M.world(run_out(["626", "628"], 1))
    for n in heads:
        if n.startswith(("Tube", "Clamp", "Plug")):
            up = NODES[n]["parent"]; p, q = M.faces(up, m), M.faces(n, m)
            c = NODES[n]["at"]; near = lambda t: t[(np.hypot(t[..., 0]-c[0], t[..., 2]-c[2]) < .0235).all(1)]
            p, q = near(p), near(q); hold = min(q[..., 1].max(), p[..., 1].max())-max(q[..., 1].min(), p[..., 1].min()) if len(p) and len(q) else 0
            hold < .030 and bad.append(f"{n} is only {hold*1000:.0f} mm inside {up} when run out")
def together(M, bad):
    """Post past post: the bar upright at the click, at every distance the two can have, and the four ways back in between."""
    a = under("Carriage")+["Post_Lever"]; f = [n for n in S["hand_bench_front_post"]["nodes"] if n != "Front_Places"]; seen = lambda m: sorted(set(a).intersection(M.shown(m)))
    for i in range(131): x = -1.3+i*.02; m = M.world({**post(angle=90), **front(XP+x)}); M.meet(f"front post {x:+.2f} from the finger post", seen(m), f, m)
    for hand, name in HANDS:                                          # front post aside: ride, turn and feed
        for h in ROWS:
            for i in range(13): m = M.world({**post(XP*hand, h, HANG*i/12, 0 if hand > 0 else 180), **front(FRONTS[3]*hand)}); M.meet(f"bar {HANG*i/12:.2f} back past the front post, {name}", seen(m), f, m)
        for i in range(13): m = M.world({**post(XP*hand, HP, BACK, 90+i*7.5*(-1 if hand > 0 else 1)), **front(FRONTS[3]*hand)}); M.meet(f"bar turned past the front post, {name}", seen(m), f, m)
def planted(P):
    """Independent negative controls on the same meshes, without rewriting any GLBs."""
    def refuse(label, node, delta, check):
        faults = []
        broken = dict(P)
        broken[node] = dict(P[node], t=P[node]["t"]+delta)
        model = Posts(broken,faults)
        check(model,model.world({}),faults)
        if not faults: raise AssertionError("accepted "+label)
        print("Refused",label,"-",faults[0])
    refuse("jammed pin","Front_Pin",(.005,0,0),
           lambda m,w,b:m.meet("locked",["Front_Pin"],["Front_Places"],w))
    refuse("chain outside cap","Chain_01",(.020,0,0),
           lambda m,w,b:m.meet("raised",["Chain_01"],["Finger_Post"],
                               m.world(post(h=1.50))))
    n="TubeA_628_1"
    axis=next(q for q in ROUNDS if q[0]==n and q[-1]<0)
    refuse("off-centre bore",n,(.003,0,0),
           lambda m,w,b:skin(m,n,w,*axis[1:],"barrel",b))
    refuse("misplaced rail pad","Jaw_626_L",(.003,0,0),
           lambda m,w,b:m.touch("rail",["Clamp_626_L","Jaw_626_L"],
                    m.world({**run_out(["626_L"],1),"Jaw_626_L":1}),PADS["AR-626 1"],1))

def main(argv):
    out = Path(argv[argv.index("--out")+1]) if "--out" in argv else HERE/"output"; P, total = {}, 0
    for name in S:
        bad = []; P.update(B.look(name, out, bad)); nodes = S[name]["nodes"]
        bad += [f"{n}: {len(P[n]['t'])} triangles, {d['most']} allowed" for n, d in nodes.items() if n in P and len(P[n]["t"]) > d["most"]]; K.short(nodes, P, bad)
        tris = sum(len(P[n]["t"]) for n in nodes if n in P); kb = (out/f"{name}.glb").stat().st_size if (out/f"{name}.glb").exists() else 0; tris and kb/tris > 45 and tris > 8000 and bad.append(f"{kb/tris:.0f} bytes a triangle, 45 allowed")
        total += len(bad); [print("  FAULT", b) for b in bad[:24]]
    bad = []
    if len(P) == len(NODES):
        M = Posts(P, bad); rest = M.world({}); box, void = around()
        for n, at, way, long, r in ROUNDS:
            if n in P: skin(M, n, rest, at, way, long, r, f"at {C.fmt(np.array(at)+np.array(way)*long/2)}", bad)
        if ONLY != "front": moves_finger(M, bad, box, void)
        if ONLY != "finger": moves_front(M, bad, box, void)
        if not ONLY:
            together(M, bad)
            if "--faults" in argv: planted(P)
    else: bad.append("motions not tried: a node is missing")
    total += len(bad); [print("  FAULT", b) for b in bad[:30]]; print("ALL PASS" if not total else f"{total} FAULTS")
    if total: raise SystemExit(1)
if __name__ == "__main__": main(ARGS)
