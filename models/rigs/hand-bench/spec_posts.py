#!/usr/bin/env python3
"""Writes spec_posts.json: places, rooms, free ways and moves of the finger post and the front post, from the design's own solids.
Run it again when finger_post.py or hand_cart.py changes: python3 -B models/rigs/hand-bench/spec_posts.py
Also writes the geometry inputs for the Blender build under work/posts."""
import json, math
import spec_palm as S
import hand_cart as C, hand_cart_frame as F, finger_post as P
from spec_palm import HERE, box, rod, room, mirror, moved, solid, X, Y, Z
FINGER, FRONT = "hand_bench_finger_post", "hand_bench_front_post"
S.MODELS.clear(); S.MODELS.update({FINGER: {}, FRONT: {}})
XP, HP, BACK = -P.WORK, .95, P.RIDE             # at rest: post at its place for the left hand, carriage at the parking height, bar level, at the ride place
CZ = HP+P.RISE
ROWS = sorted(C.H+v for v in C.ORDER)             # the exact heights; P.ORDER_ROWS rounds them to the millimetre
def node(m, name, parent, at, groups, spare=(), **move): S.node(m, name, parent, at, groups, spare, move or None)
def of(ps, key): return [q for q in ps if q.key == key]
def both(f): return [f(-1), f(1)]
def b2(k, a, b, *r): return box(k*a, k*b, *r)
def plate(axis, lo, hi, hole):
    """A plate lo..hi with one square hole (u0, u1, v0, v1) straight through along axis: four boxes that touch."""
    i, j = [n for n in range(3) if n != axis]; u0, u1, v0, v1 = hole; out = []
    for a, b, c, d in ((lo[i], u0, lo[j], hi[j]), (u1, hi[i], lo[j], hi[j]), (u0, u1, lo[j], v0), (u0, u1, v1, hi[j])):
        p, q = list(lo), list(hi); p[i], q[i], p[j], q[j] = a, b, c, d; out.append(box(p[0], q[0], p[1], q[1], p[2], q[2]))
    return out

# ---- finger post --------------------------------------------------------------------------------------------------------------
CAM, LEV, HOOD = .498, 5.150, 2.221             # height of the cam shaft, s of the lever, top of the hood: the robot's arm hangs at 2.224
LINK, SECTION, FIXED, LOOSE_ = .009525, 8, 5, 11  # 3/8 inch chain; links in a section; sections always seen; sections the game hides
def finger():
    m = FINGER; pt = P.post(XP); fd = P.feed(XP, HP, BACK); on = lambda ps, d=(XP, 0, 0): [moved(p, d) for p in ps]
    rail, = P.place_rail(); r = rail.lo, rail.hi; pin, = of(pt, "place pin"); places = sorted({s*v for s in (-1, 1) for v in (P.WORK, P.PARK)})
    g = [box(r[0][0], r[1][0], r[0][1], r[1][1], r[0][2], pin.lo[2]-.0005)]; at = r[0][0]
    for x in (*places, None): g.append(box(at, r[1][0] if x is None else x-.0065, r[0][1], r[1][1], pin.lo[2]-.0005, r[1][2])); at = x and x+.0065
    node(m, "Place_Rail", None, (0, 5.101, .345), [g], [box(-.44, .44, 5.1, 5.101, .333, .357)])
    foot, cap = of(pt, "saddle")[0], of(pt, "cap")[0]; lug, = of(pt, "pin lug")
    axle = lambda q: rod(((q.hi[0] if q.lo[0] > XP else q.lo[0]-.0063), (q.lo[1]+q.hi[1])/2, (q.lo[2]+q.hi[2])/2), X, .0063, .006)
    # hood over the two chain wheels, and the chains' way up through the cap
    chain = lambda k: (k*.0225-.010, k*.0225+.010, 5.000, 5.020)
    capped = [q for k in (-1, 1) for q in plate(2, (min(0, k*.115), 4.94, cap.lo[2]), (max(0, k*.115), 5.08, cap.hi[2]), chain(k))]
    hood = [box(-.105, .105, 4.972, 4.977, cap.hi[2], HOOD-.005), box(-.105, .105, 5.043, 5.048, cap.hi[2], HOOD-.005), *both(lambda k: b2(k, .100, .105, 4.977, 5.043, cap.hi[2], HOOD-.005)), box(-.105, .105, 4.972, 5.048, HOOD-.005, HOOD)]
    groups = [[solid(foot)], *[[solid(q)] for q in of(pt, "finger post")], on(capped), *[[solid(q)] for q in of(pt, "post rail")], on(hood)]
    groups += [on(plate(1, (-.070, s, CAM-.0095), (.070, s+.012, CAM+.0255), (-.0123, .0123, CAM-.0095, CAM+.0123))) for s in (4.976, 5.012)] + [[solid(of(pt, "yoke plate")[0])]]
    groups += [[rod((XP+k*.040, s, foot.hi[2]), Z, .085, .016)] for k in (-1, 1) for s in (4.96, 5.04)]
    groups += [on(plate(2, (-.012, 5.085, foot.hi[2]), (.012, 5.117, lug.hi[2]), (-.0065, .0065, 5.1005, 5.1135)))]
    spare = [*both(lambda k: b2(k,.114,.120,4.948,5.072,.410,2.14)), box(-.120, .120, 4.9205, 5.0795, .3845, .415), box(-.066, .066, 4.944, 5.056, .486, .512), box(-.0698, .0698, 4.976, 5.024, .45, .56), box(-.115, .115, 4.94, 5.08, cap.lo[2]-.012, cap.lo[2]), box(-.114, .114, 4.94, 5.08, cap.hi[2], cap.hi[2]+.014),
             box(-.090, .090, 4.962, 5.058, cap.hi[2], HOOD), *both(lambda k: b2(k, .115, .120, 4.955, 5.065, .385, .52))]
    node(m, "Finger_Post", None, (XP, 5.0, .365), groups, on(spare), x=.92)
    lever = [q for q in pt if q.key in ("post lever", "post grip")]; a = math.radians(P.LEVER[0]); way = (-math.sin(a), 0, math.cos(a)); turn = P.LEVER[1]-P.LEVER[0]
    low = math.radians(-turn/2); rx, rz = .027*math.cos(low), .027*math.sin(low)                                  # the roller that lifts the place pin
    node(m, "Post_Lever", "Finger_Post", (XP, LEV, CAM), [[rod((XP, 4.950, CAM), Y, .212, .012)], [rod((XP, LEV, CAM), way, .420, .0125)], [rod((XP-.420*math.sin(a), LEV, CAM+.420*math.cos(a)), way, .140, .016)], [rod((XP+rx, 5.1035, CAM+rz), Y, .009, .0038)],
         [box(XP-.012, XP+rx+.006, 5.1118, 5.1175, CAM+rz-.006, CAM+.012)]], on([box(-.026, .026, 5.120, 5.170, CAM-.026, CAM+.026), box(-.075, .0, 5.13, 5.17, CAM, CAM+.12)]), turn=["s", -turn])
    z1 = CAM+rz; up = pin.hi[2]
    node(m, "Place_Pin", "Finger_Post", (XP, 5.107, up), [[solid(pin)], on([box(-.006, .036, 5.1035, 5.1095, up-.012, up), box(.0165, .036, 5.1035, 5.1095, up, z1-.0044), box(.0165, .0202, 5.1035, 5.1095, z1-.0044, z1+.0044), box(.0325, .036, 5.1035, 5.1095, z1-.0044, z1+.0044), box(.0165, .036, 5.1035, 5.1095, z1+.0044, z1+.0134)])], (), z=.016)
    # carriage, its trigger, its chains
    cg = of(fd, "carriage"); groups = [[solid(q)] for q in cg]+[[rod((q.lo[0], (q.lo[1]+q.hi[1])/2, (q.lo[2]+q.hi[2])/2), X, q.hi[0]-q.lo[0], .014), axle(q)] for q in of(fd, "feed roller")]
    shoe = lambda k, j: [b2(k, .042, .051, 4.9905, 5.0295, *sorted((j*.080, j*.130))), *[b2(k, .051, .069, a, b, *sorted((j*.080, j*.130))) for a, b in ((4.9905, 4.999), (5.021, 5.0295))]]
    grip_, = of(fd, "carriage grip"); up = (XP, 0, CZ)
    groups += [on(shoe(k, j), up) for k in (-1, 1) for j in (-1, 1)]+[[solid(grip_)]]+[on([b2(k, .0145, .0305, 5.004, 5.016, .130, .142)], up) for k in (-1, 1)]
    spare = [b2(k, .020, .052, s-.014, s+.014, *sorted((j*.0715, j*.108))) for k in (-1, 1) for s, j in ((4.965, -1), (5.215, 1))]+[b2(k, .062, .0675, 5.09, 5.235, -.122, .122) for k in (-1, 1)]+[b2(k, .046, .062, 4.946, 5.235, *sorted((j*.100, j*.130))) for k in (-1, 1) for j in (-1, 1)]+[box(-.052, .052, 4.941, 4.946, j*.115-.007, j*.115+.007) for j in (-1, 1)]+[box(-.052, .052, 5.235, 5.240, j*.115-.007, j*.115+.007) for j in (-1, 1)]+[box(-.050, .050, 4.985, 5.035, .122, .150), box(-.062, .062, 5.15, 5.235, -.136, -.122)]
    node(m, "Carriage", "Finger_Post", (XP, 5.01, CZ), groups, on(spare, up), z=[round(v-HP, 5) for v in ROWS])
    node(m, "Row_Trigger", "Carriage", (XP, 5.179, CZ-.145), [on([box(-.040, .040, 5.172, 5.186, -.156, -.1335)], up), on([box(-.010, .010, 5.172, 5.180, -.1335, -.1225)], up)], (), s=.008)
    long_ = LINK*SECTION; z0 = .142
    def section(k, at):
        out = [box(k*.0225-.0042, k*.0225+.0042, 5.01+j*.0036-.0006, 5.01+j*.0036+.0006, at, at+long_) for j in (-1, 1)]
        return out+[box(k*.0225-.0025, k*.0225+.0025, 5.007, 5.013, at+(i+.5)*LINK-.0025, at+(i+.5)*LINK+.0025) for i in range(SECTION)]
    node(m, "Chain_00", "Carriage", (XP, 5.01, CZ+z0), [on([q for i in range(FIXED) for q in section(k, z0+i*long_)], up) for k in (-1, 1)])
    for n in range(1, LOOSE_+1): at = z0+(FIXED+n-1)*long_; node(m, "Chain_%02d" % n, "Carriage", (XP, 5.01, CZ+at), [on(section(k, at), up) for k in (-1, 1)], (), hide=HOOD-.0085)
    # beam and ram
    walls = lambda ps: [[solid(q)] for q in ps]
    block_f = [q for q in cg if abs(q.hi[1]-q.lo[1]-.040) < 1e-6][0]; b0, b1 = block_f.lo[1], block_f.hi[1]; out_ = P.HANG-P.RIDE; bm = of(fd, "beam")
    node(m, "Beam", "Carriage", (XP, bm[0].lo[1], CZ), walls(bm)+[on([box(-.024, .024, a, b, -.0855, -.070)], up) for a, b in ((b0-out_-.0145, b0-out_-.0003), (b1+.0003, b1+.0145))],
         on([*both(lambda k: b2(k, .0405, .045, bm[0].lo[1], bm[0].lo[1]+.015, -.060, .060)), *both(lambda k: box(-.045, .045, bm[0].lo[1], bm[0].lo[1]+.015, *sorted((k*.0425, k*.060)))), box(-.050, .050, bm[0].hi[1]-.012, bm[0].hi[1], -.070, .070)], up), s=round(out_, 4))
    rm, = of(fd, "ram"); dp, = of(fd, "drop plate"); rg, = of(fd, "ring"); w, t = P.RAM.s, P.RAM.t; rl, rh = rm.lo, rm.hi
    tube = [[box(rl[0], rh[0], rl[1], rh[1], a, b)] for a, b in ((rl[2], rl[2]+t), (rh[2]-t, rh[2]))]+[[box(a, b, rl[1], rh[1], rl[2]+t, rh[2]-t)] for a, b in ((rl[0], rl[0]+w), (rh[0]-w, rh[0]))]
    node(m, "Ram", "Beam", (XP, dp.lo[1], HP), tube+[[solid(dp)], [rod((XP, rg.hi[1], HP), Y, dp.lo[1]-rg.hi[1], .062)], [rod((XP, rg.lo[1], HP), Y, rg.hi[1]-rg.lo[1], .072)]], [box(XP-.040, XP+.040, rl[1], rl[1]+.0025, rl[2]-.0025, rh[2]+.0025)], s=-P.RIDE)
    head_()

def crank(u, bore):
    """Two arms on the release shaft, 40 up and down, bent back: nothing comes nearer to the cover than 2.8, and the nose passes over the bar's edge."""
    f = 4.168; out = [rod((u-.0125, f, 0), X, .025, .0105, bore)] if bore else [rod((u-.0125, f, 0), X, .025, .0105)]
    for k in (-1, 1): out += [box(u-.0125, u+.0125, f+(.0085 if bore else 0), f+.0113, *sorted((k*(.0 if not bore else .003), k*.0095))), box(u-.0125, u+.0125, f, f+.0113, *sorted((k*.0095, k*.0405))), box(u-.0125, u+.0125, f+.004, f+.0203, *sorted((k*.0405, k*.050)))]
    return out
HUB_R = .0650
def head_():
    m = FINGER; hd = P.head(); H_ = lambda ps: [moved(p, (XP, BACK, HP)) for p in ps]; s_ = lambda q: solid(q); u1 = P.outer(True); at = lambda u, f, z: (XP+u, f+BACK, HP+z)
    ax = lambda q, i, r, bore=0: rod(tuple(q.lo[j] if j == i else (q.lo[j]+q.hi[j])/2 for j in range(3)), (X, Y, Z)[i], q.hi[i]-q.lo[i], r, bore)
    forks = of(hd, "fork"); f0, f1 = forks[0].lo[1], forks[0].hi[1]; yk = of(hd, "yoke")
    def fork(u, bar):
        """Cast: a slot for the crank from the front, two holes for the push rods, and a way for the bar."""
        c, e = .035, .125; mid = .0305 if bar else 0; g = []
        for k in (-1, 1):
            z = lambda a, b: sorted((k*a, k*b))
            g += [box(u-c, u-.0145, f0, 4.205, *z(mid, e)), box(u+.0145, u+c, f0, 4.205, *z(mid, e)), box(u-.0145, u+.0145, f0, 4.205, *z(.058, e))]
            g += [box(u-c, u+c, 4.205, f1, *z(mid, .0345)), box(u-c, u-.0055, 4.205, f1, *z(.0345, .0455)), box(u+.0055, u+c, 4.205, f1, *z(.0345, .0455)), box(u-c, u+c, 4.205, f1, *z(.0455, e))]
        if bar: g += [box(u-c, u-.0145, f0, 4.1895, -mid, mid), box(u+.0145, u+c, f0, 4.1895, -mid, mid), box(u-c, u+c, 4.2265, f1, -mid, mid)]
        return g
    def stem(u, k, i):
        z = k*P.UPRIGHT; tip, mouth, l = P.TIP[i], P.MOUTH[i], P.LONG[i]; end = tip+l+P.PULL+.0005; core = tip+.0165
        # At the heel of the loaded sleeve thicken the stem inside the sliding skirt.
        shaft = [rod((u, core, z), Y, tip+l-core, P.CORE),
                 rod((u, tip+l, z), Y, end-tip-l, .0071)]
        if end < mouth: return [*shaft, rod((u, end, z), Y, mouth-end, .009), rod((u, mouth, z), Y, 4.182-mouth, .013)]
        return [*shaft, rod((u, mouth, z), Y, end-mouth, .013, .0093), rod((u, end, z), Y, 4.182-end, .013)]
    def bearing(u): return [[rod((u+k*.025-.009, 4.168, 0), X, .018, .0115, .0073), box(u+k*.025-.009, u+k*.025+.009, 4.1755, f0, -.009, .009)] for k in (-1, 1)]
    bars = of(hd, "bar"); right, left = sorted(bars, key=lambda q: -q.lo[0]); hub, = of(hd, "hub"); garm = of(hd, "grip arm"); arm0, arm1 = garm; gp, = of(hd, "grip"); end_, = of(hd, "bar end")
    inner = -(abs(u1+P.SPAN[0]-P.SPAN[1])-.035)                                                                       # the fork's inner side at the short place
    def flat(q):
        # Clear the corners of the fixed drop plate through a half turn.
        a,b = q.lo[0],q.hi[0]
        x,y = sorted((.134 if a>0 else -.134, b if a>0 else a))
        return [box(a,b,q.lo[1],4.2155,-.030,.030), box(x,y,4.2155,q.hi[1],-.030,.030)]
    groups = [[ax(hub, 1, .088, HUB_R), rod((0, hub.lo[1], 0), Y, hub.hi[1]-hub.lo[1], HUB_R, .0624)], flat(right), flat(left), [s_(end_)], fork(P.FIX, False), stem(P.FIX, -1, 0), stem(P.FIX, 1, 0), *bearing(P.FIX), [s_(arm0)], [s_(arm1)], [ax(gp, 2, .016)]]
    groups += [[rod((inner+.0002, 4.208, k*.038), X, -.076-inner-.0002, .006, .0042)] for k in (-1, 1)] + [[rod((0, 4.2005, -.100), Z, .020, .012, .0073)]]
    groups += [[box(end_.hi[0], u1-.035-.0003, 4.191, 4.225, *sorted((k*.0305, k*.036)))] for k in (-1, 1)]
    spare = [box(.070, .100, 4.187, 4.2145, -.055, .055), box(-.100, -.070, 4.187, 4.2145, -.055, .055), box(P.FIX-.060, P.FIX-.035, 4.186, 4.232, -.070, .070), box(-.13, -.088, 4.196, 4.220, -.046, .046), box(.240, .310, 4.186, 4.262, -.040, .040), box(.705, .735, 4.380, 4.425, -.078, .078), box(P.FIX-.035, P.FIX+.035, f1, f1+.006, -.030, .030), box(P.FIX-.014, P.FIX+.014, f1, f1+.010, -.1145, -.0865), box(P.FIX-.014, P.FIX+.014, f1, f1+.010, .0865, .1145), box(-.359, -.353, 4.190, 4.226, -.030, .030), box(.249, .315, 4.365, 4.42, -.018, .018)]
    node(m, "Bar", "Ram", at(0, f0, 0), [H_(g) for g in groups], H_(spare), turn=["s", -90])
    node(m, "Hub_Pin", "Bar", at(0, 4.2005, -.106), [H_([rod((0, 4.2005, -.106), Z, .0175, .007)]), H_([rod((0, 4.2005, -.124), Z, .018, .014)])], (), z=-.012)
    groups = [fork(u1, True), stem(u1, -1, 1), stem(u1, 1, 1), *bearing(u1)]
    arms = of(hd, "horn arm"); horns = of(hd, "horn")
    groups += [[s_(q),box(u1+.023,u1+.050,4.171,4.189,q.lo[2],q.hi[2])] for q in arms]+[[s_(q) for q in horns if q.lo[2]*k > 0] for k in (-1, 1)]+[[rod((u1+.035, 4.208, k*.038), X, .146, .004)] for k in (-1, 1)]
    spare = [box(u1+.022, u1+.080, 4.158, 4.1895, *sorted((k*.0335, k*.062))) for k in (-1, 1)]+[box(u1-.035, u1+.035, f1, f1+.006, -.030, .030)]+[box(u1-.014, u1+.014, f1, f1+.010, *sorted((k*.0865, k*.1145))) for k in (-1, 1)]+[box(u1+.110, u1+.157, 4.150, 4.186, *sorted((k*.034, k*.054))) for k in (-1, 1)]
    node(m, "Fork_Out", "Bar", at(u1, f0, 0), [H_(g) for g in groups], H_(spare), x=round(P.SPAN[0]-P.SPAN[1], 4))
    front = [H_([box(u1+.117, u1+.117+.0078*(3-i), P.HORN+P.SLANT/4*i, P.HORN+P.SLANT/4*(i+1), *sorted((k*.034, k*.054)))]) for k in (-1, 1) for i in range(3)]
    S.MODELS[m]["Fork_Out"]["void"] = [room(q) for q in front]
    for name, up, i, u in (("Jaws_Fix", "Bar", 0, P.FIX), ("Jaws_Out", "Fork_Out", 1, u1)):
        y = yk[i]; tip, l = P.TIP[i], P.LONG[i]; mine = [q for q in hd if abs((q.lo[0]+q.hi[0])/2-u) < .001]
        groups = [[s_(y)]]+[[ax(q, 1, .005)] for q in of(mine, "push rod")]+[[rod(((q.lo[0]+q.hi[0])/2, q.lo[1]+.0005, (q.lo[2]+q.hi[2])/2), Y, q.hi[1]-q.lo[1]-.0005, .0025)] for q in of(mine, "jaw rod")]
        groups += [[rod((u, tip, k*P.UPRIGHT), Y, .003, .0078), rod((u, tip+.003, k*P.UPRIGHT), Y, l-.003, .009, .0074)] for k in (-1, 1)]
        node(m, name, up, at(u, y.lo[1], 0), [H_(g) for g in groups], H_([box(u-.007, u+.007, y.hi[1], y.hi[1]+.004, k*z-.007, k*z+.007) for k in (-1, 1) for z in (.040, P.UPRIGHT)]), s=P.PULL)
    sh, = of(hd, "release shaft"); a = math.radians(45); xh = P.FIX+.086
    rods = [[rod((xh, 4.168, 0), (0, math.cos(a), k*math.sin(a)), .198, .007)] for k in (-1, 1)]+[[rod((xh, 4.168+.168*math.cos(a), k*.168*math.sin(a)), (0, math.cos(a), k*math.sin(a)), .032, .014)] for k in (-1, 1)]
    node(m, "Release", "Bar", at(xh, 4.168, 0), [H_(g) for g in ([ax(sh, 0, .007)], *rods, crank(P.FIX, 0))], H_([box(xh-.010, xh+.010, 4.1555, 4.186, -.018, .018), box(-.350, -.342, 4.157, 4.179, -.011, .011), *[box(xh-.014, xh+.014, 4.24, 4.325, *sorted((k*.070, k*.157))) for k in (-1, 1)]]), turn=["x", P.SWING])
    node(m, "Crank_Out", "Fork_Out", at(u1, 4.168, 0), [H_(crank(u1, .0073))], (), turn=["x", P.SWING])

# ---- front post ---------------------------------------------------------------------------------------------------------------
G = F.GATE; T628 = .0212, .0185, .0158, .0134, .0112; T626 = .0182, .0157, .0132     # bores of barrel, A, B, …; each stage is .2 thinner than the bore it runs in
def stages(tag, parent, x, z, f0, f1, bores, go, first=None):
    """Tubes A, B, … at rest f0..f1, each with its share of the way `go`; the last, solid, belongs to the head."""
    n = len(bores); share = [go/n]*n if first is None else [first]+[(go-first)/(n-1)]*(n-1)
    for i in range(n-1): name = "Tube%s_%s" % ("ABCDE"[i], tag); node(FRONT, name, parent, (x, f0, z), [[rod((x, f0, z), Y, f1-f0, round(bores[i]-.0002, 4), bores[i+1])]], (), s=round(-share[i], 5)); parent = name
    return parent, round(bores[-1]-.0002, 4), round(-share[-1], 5)
def front():
    m = FRONT; po, sa, he = F.front_post(); rows = [C.H+v for v in C.palm.ROWS]; px, sb, top = G, 4.25, 1.72; zc = C.H
    on = lambda ps: [moved(p, (px, 0, 0)) for p in ps]
    def wall(f, holes, w, low):
        out = []; at = low
        for z in holes: out += [box(-.050, .050, *f, at, z-w), box(-.050, -w, *f, z-w, z+w), box(w, .050, *f, z-w, z+w)]; at = z+w
        return out+[box(-.050, .050, *f, at, top)]
    zs = sorted(rows); lo = sa.hi[2]
    groups = [[box(sa.lo[0]-px, sa.hi[0]-px, sa.lo[1], 4.31, .365, lo), box(-.080,.080,4.31,4.333,.3675,lo),
               *both(lambda k: b2(k,.012,.080,4.333,4.35,.3675,lo))], wall((sb, 4.256), zs, .0225, .512), wall((4.324, 4.330), zs, .0225, lo), [box(-.050, -.044, 4.256, 4.324, lo, top)], [box(.044, .050, 4.256, 4.324, lo, top)]]
    # The crosshead passes through the front skin.
    groups[1] = [p for p in groups[1] if not p[1][2] < zc < p[2][2]]
    groups[1] += [box(-.050,.050,sb,4.256,a,b) for a,b in ((zs[1]+.0225,he.lo[2]),(he.hi[2],zs[2]-.0225))]
    groups += [[*plate(1, (min(0, k*.160), sb, he.lo[2]), (max(0, k*.160), he.hi[1], he.hi[2]), (k*.080-.0205, k*.080+.0205, zc-.0205, zc+.0205))] for k in (-1, 1)]
    groups += [[rod((0, 4.2505, z), Y, .079, .0225, T628[0]), rod((0, 4.3285, z), Y, .001, .0214)] for z in zs]
    groups += [[rod((k*.080, 4.2505, zc), Y, .2445, .0205, T626[0]), rod((k*.080, 4.4950, zc), Y, .003, .0205)] for k in (-1, 1)]
    groups += [[rod((x, 4.262, lo), Z, .085, .016)] for x in (-.060, -.020, .020, .060)]+[[box(-.079, .079, 4.246, 4.278, lo+.085, lo+.101)]]
    groups += [[box(-.050, .050, 4.250, 4.330, top, top+.006)], *[[b2(k, .056, .070, 4.278, 4.302, top-.03, 1.806), b2(k, .050, .056, 4.278, 4.302, top-.03, top)] for k in (-1, 1)], [rod((-.057, 4.290, 1.790), X, .114, .016)]]
    groups += [plate(2, (-.014, 4.330, .420), (.014, 4.3495, .440), (-.0052, .0052, 4.3345, 4.3452))]
    spare = [box(-.008,.024,4.330,4.3495,.436,.58), box(-.080, .080, 4.2305, 4.3495, .3845, .412), box(-.080, .080, 4.244, 4.282, lo, .512), box(-.050, .050, 4.25, 4.33, .50, .53), *both(lambda k: b2(k, .050, .160, 4.29, 4.33, 1.13, 1.262)), *both(lambda k: b2(k, .0585, .1015, 4.29, 4.3305, zc-.025, zc+.025)), *both(lambda k: b2(k, .050, .160, 4.2505, 4.29, 1.10, 1.146)), *both(lambda k: b2(k, .0585, .1015, 4.488, 4.503, zc-.020, zc+.0215)),
             *both(lambda k: b2(k, .050, .068, 4.335, 4.50, zc, zc+.0215)), *both(lambda k: b2(k, .044, .068, 4.268, 4.345, zc, 1.275)), *both(lambda k: b2(k, .040, .080, 4.272, 4.308, top-.045, 1.810)), box(-.052, .052, 4.2478, 4.3302, top-.004, top+.012), box(-.050, .050, 4.2495, 4.330, zs[0]-.031, zs[0]+.031)]
    node(m, "Front_Post", None, (px, 4.29, .365), [on(g) for g in groups], on(spare), x=round(F.ASIDE-F.GATE, 4))
    node(m, "Front_Places", None, (0, 4.340, .3652), [[rod((x, 4.340, .3652), Z, .0018, .0095, .0058), rod((x, 4.340, .3652), Z, .0006, .0058)] for x in (-F.ASIDE, -G, G, F.ASIDE)])
    node(m, "Front_Grip", "Front_Post", (px, 4.290, 1.758), [on([box(-.050, .050, 4.283, 4.297, 1.752, 1.762)]), on([rod((0, 4.290, 1.7265), Z, .0265, .004)])], (), z=.010)
    node(m, "Front_Pin", "Front_Post", (px, 4.340, .4125), [on([rod((0, 4.340, .3662), Z, .080, .005)]), on([rod((0, 4.340, .398), Z, .009, .0085)])], [box(px-.012, px+.012, 4.331, 4.3495, .440, .475)], z=.012)
    # rail clamps
    qs = [solid(q) for q in C.head("AR-626", 0, 1, (0, 0, 0, 0)) if q.key.startswith("shoe")]; go = C.holders()["AR-626", 0, 1][0][0][1]
    for k, n in ((-1, "L"), (1, "R")):
        mine = [moved(p, (0, go, 0)) for p in qs]; mine = [(p if k < 0 else moved(mirror(p), (2*px, 0, 0))) for p in mine]; x = px+k*.080; o = .004*k
        parent, r, s = stages("626_"+n, "Front_Post", x, zc, 4.2515, 4.4945, T626, go)
        ja, jb, back, nub, peg = mine; peg = rod(((peg[1][0]+peg[2][0])/2, peg[1][1], (peg[1][2]+peg[2][2])/2), Y, peg[2][1]-peg[1][1], .005)
        lo_, hi_ = room([back]); e = lo_[0] if k < 0 else hi_[0]
        node(m, "Clamp_626_"+n, parent, (x, hi_[1], zc), [[jb], [back], [nub], [peg], [rod((x, hi_[1]-.001, zc), Y, 4.4945-hi_[1]+.001, r)]], [whole([jb, back])], s=s)
        c = [sum(v)/2 for v in zip(*room([ja]))]; c[0] += o
        node(m, "Jaw_626_"+n, "Clamp_626_"+n, c, [[moved(ja, (o, 0, 0))]], [box(e+o*.0, e+o+k*.0012, lo_[1]-.030, lo_[1]-.004, zc-.025, zc+.025)], x=-o)
    # knuckle plugs, bottom to top
    go = C.holders()["AR-628", 0, 1][0][0][1]
    for i, z in enumerate(zs):
        tag = "628_%d" % (i+1); pq = [q for q in C.head("AR-628", C.palm.ROWS.index(min(C.palm.ROWS, key=lambda v: abs(C.H+v-z))), 1, (0, 0, 0, 1)) if q.key.startswith("shoe")]; f = pq[0].lo[1]+go; e = .062
        parent, r, s = stages(tag, "Front_Post", px, z, f+.0085, 4.3280, T628, go, .045); B = lambda x0, x1, a, b, z0, z1: box(px+x0, px+x1, f+a, f+b, z+z0, z+z1)
        body = [B(-e, e, 0, .008, -e, .0385), B(-e, -.0395, 0, .008, .0385, e), B(.0395, e, 0, .008, .0385, e), B(-.0095, .0095, 0, .008, .0385, e), *[B(k*.0395 if k < 0 else .0095, -.0095 if k < 0 else .0395, 0, .008, .0515, e) for k in (-1, 1)]]
        body += [B(-e, e, .008, .064, -e, -.055), B(-e, e, .008, .064, .055, e), B(-e, -.055, .008, .064, -.055, .055), B(.055, e, .008, .064, -.055, .055)]
        bush = [[rod((px+k*.015, f+.0145, z+.045), Y, .0455, .0085, .0053), B(k*.015-.004, k*.015+.004, .0145, .060, .0525, .056)] for k in (-1, 1)]
        node(m, "Plug_"+tag, parent, (px, f, z), [body, *bush, [rod((px, f+.007, z), Y, 4.3280-f-.007, r)]], [B(-.040, .040, .008, .0165, .030, .0555), B(-e, e, .050, .064, -e, e), B(-.028, .028, .006, .012, -.028, .028)], s=s)
        S.MODELS[m]["Plug_"+tag]["void"] = [room([B(*sorted((k*.0093, k*.0397)), -.003, .0142, .0383, .0517)]) for k in (-1, 1)]
        for k, n in ((-1, "L"), (1, "R")): node(m, "Nose_%s%s" % (tag, n), "Plug_"+tag, (px+k*.015, f-.038, z+.045), [[B(k*.010, k*.039, -.050, -.038, .039, .051)], [rod((px+k*.015, f-.048, z+.045), Y, .098, .005)]], (), turn=["s", 180], press=.052)
def whole(ps): return S.whole(ps)
finger(); front()
LIMITS = {FINGER: [25000, 60000, 2600], FRONT: [14000, 35000, 1500]}
MOST = dict(Place_Rail=1500, Finger_Post=12000, Post_Lever=2500, Place_Pin=700, Carriage=9000, Row_Trigger=400, Chain_00=1400, Chain_=300, Beam=2500, Ram=4500, Bar=14000, Hub_Pin=700, Fork_Out=9000, Jaws=6000, Release=4500, Crank_Out=700,
            Front_Post=14000, Front_Places=900, Front_Grip=500, Front_Pin=500, Tube=300, Clamp=1200, Jaw=300, Plug=2400, Nose=260)
def most(n): return next(v for k, v in MOST.items() if n.startswith(k))
def spec():
    out = {}
    for m, ns in S.MODELS.items():
        out[m] = dict(limits=LIMITS[m], nodes={n: dict(parent=d["parent"], at=d["at"], rooms=[room(g) for g in d["groups"]], spare=d["spare"], most=most(n), full=[i for i, g in enumerate(d["groups"]) if all(p[0] == "rod" for p in g) and max(b-a for a, b in zip(*room(g))) > .1], **({"move": d["move"]} if d["move"] else {})) for n, d in ns.items()}, empties={},
                      void={n: [[[round(v+.0005, 4) for v in lo], [round(v-.0005, 4) for v in hi]] for lo, hi in d["void"]] for n, d in ns.items() if d.get("void")})
    return out
def rounds():
    """[node, point on the axis at rest, way, length, radius]: the round part's skin must lie at this radius all along; a bore is negative."""
    out = []
    for m, ns in S.MODELS.items():
        for n, d in ns.items():
            for g in d["groups"]:
                for p in g:
                    if p[0] == "rod" and p[3] > .012: out += [[n, [round(v, 5) for v in p[1]], [round(v, 5) for v in p[2]], round(p[3], 4), r] for r in (p[4], -p[5]) if r]
    hidden = ("Finger_Post", .016), ("Bar", P.CORE), ("Bar", .0071), ("Fork_Out", .0071), ("Front_Post", .016), ("Carriage", .014), ("Fork_Out", P.CORE), ("Release", .0105), ("Bar", HUB_R), ("Plug", .0085), ("Fork_Out", .013)
    return [q for q in out if not any(q[0].startswith(a) and abs(abs(q[4])-b) < 1e-6 for a, b in hidden)]
def pads():
    """Where the front post's clamps and plugs touch, on the left hand, at work; the right hand is the mirror image."""
    out = {}
    for p in C.palm.SUB.pieces:
        if p.pn in ("AR-626", "AR-628"):
            for j in range(len(p.placed)):
                got = [[*(round(v, 5) for v in C.mast_point(q[0])), *q[1]] for h in C.group(p.pn, j, 1) for q in h[0]]
                if got: out["%s %d" % (p.pn, 1+sorted(C.palm.ROWS).index(C.palm.ROWS[j]) if p.pn == "AR-628" else 1)] = got
    return out
def recesses():
    """Each cover's screw recess, measured on the finger's own solids: [cover, x, s of its back, height, radius, how deep it is free], left hand."""
    out = {}
    for row in sorted(C.ORDER):
        load = C.knuckle(row, (90, 0, 0)); got = []
        for q in of(C.carrier(row), "stem"):
            x, z = (q.lo[0]+q.hi[0])/2, (q.lo[2]+q.hi[2])/2; pl, = [p for p in load if p.key in ("AR-563", "AR-564") and p.lo[0] < x < p.hi[0] and p.lo[2] < z < p.hi[2]]
            deep = C.full_bore(pl, (x, C.SLEEVE["tip"][pl.key], z), Y, P.HOLE, .12); got.append([pl.key, round(x, 5), round(pl.hi[1], 4), round(z, 5), P.HOLE, round(deep, 4)])
        out["%.3f" % (C.H+row)] = dict(h=round(C.H+row, 5), long=abs(row) < .30, at=got)
    return out
def loads():
    """The front post's drawn tubes, run out: 50 N at the head and the part's weight. 120 MPa and 2 mm are the limits; and the stems' cores."""
    kg = {p.pn: C.kit.weight(p, 1500) for p in C.palm.SUB.pieces if p.pn in ("AR-626", "AR-628")}
    # One rail shares its weight with the lower shoe. Each plug takes one entire block.
    for pn, bores in (("AR-626", T626), ("AR-628", T628)):
        go = C.holders()[pn, 0, 1][0][0][1]; n = len(bores); load = 50+9.81*kg[pn]/(2 if pn == "AR-626" else 1); give = slope = worst = 0; at = go
        for i in range(n):
            r = bores[i]-.0002; bore = bores[i+1] if i+1 < n else 0; I = math.pi*(r**4-bore**4)/4; l = go/n; m1, m0 = load*at, load*(at-l); worst = max(worst, m1*r/I/1e6); slope += (m1+m0)/2*l/F.E/I; at -= l; give += slope*l
        print("%s %.1f kg: tubes %.0f MPa, %.2f mm" % (pn, kg[pn], worst, give*1000)); assert worst < F.STRESS and give < F.SAG
        # Also integrate the cantilever using the actual emerged lengths.
        # The first 628 stage stands proud even at rest. Take the force on the plug face.
        if pn=="AR-628":
            f = S.MODELS[FRONT]["Plug_628_1"]["at"][1]
            at = 4.2505-f+go
            give = worst = 0
            for i,bore in enumerate(bores):
                length = 4.2505-f-.0085+.045 if not i else (go-.045)/4
                r = bore-.0002
                inner = bores[i+1] if i+1<n else 0
                inertia = math.pi*(r**4-inner**4)/4
                worst = max(worst, load*at*r/inertia/1e6)
                give += load*(at**3-(at-length)**3)/(3*F.E*inertia)
                at -= length
            print("AR-628 at plug face %.1f MPa, %.3f mm" % (worst,give*1000))
            assert worst < F.STRESS and give < F.SAG
    stresses = P.stem_stress(152)
    stresses["skirt support"] = 9.81*152/2*(max(P.LONG)/2+P.PULL+.0005)/P.round_z(.0142,.005)/1e6
    print("Stem MPa", stresses)
    assert max(stresses.values()) < F.STRESS
if __name__ == "__main__":
    loads()
    work = HERE/"work"/"posts"
    work.mkdir(parents=True, exist_ok=True)
    (work/"posts.json").write_text(json.dumps(S.MODELS))
    text = json.dumps(dict(places=[-P.PARK, -P.WORK, P.WORK, P.PARK], front_places=[-F.ASIDE, -G, G, F.ASIDE], rows=[round(v, 5) for v in ROWS], rest=[XP, HP, BACK], hang=P.HANG, nose_way=.19, pads=pads(), recess=recesses(), rounds=rounds(), **spec()), separators=(", ", ": "))
    for m in S.MODELS.values():
        for n in m: text = text.replace('"%s": {"parent"' % n, '\n"%s": {"parent"' % n)
    for k in ('"%s"' % FINGER, '"%s"' % FRONT, '"pads"', '"recess"', '"rounds"', '"AR-6', '"void"'): text = text.replace(k, "\n"+k)
    (HERE/"spec_posts.json").write_text("\n".join(line.rstrip() for line in text.splitlines())+"\n")
    print("spec_posts.json: %d nodes, %d rooms" % (sum(map(len, S.MODELS.values())), sum(len(d["groups"]) for m in S.MODELS.values() for d in m.values())))
