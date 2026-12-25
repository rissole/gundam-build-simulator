#!/usr/bin/env python3
"""One fin: a root spar with two keyhole plates and a sprung catch, ribs, edge bars, two riveted skins and an ochre tip. Page: fins.md.

Booster axes, written for the fin on the +P side, hanging on its four studs. Built lying flat on the bench. `python3 fins.py` checks, `draw` also draws, `pictures` only draws.
"""
import copy, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit
from kit import Page, Piece, Placed, Sub, box, prism, rod

X, Y, UP, O = (1, 0, 0), (0, 1, 0), (0, 0, 1), (0, 0, 0)
OUT = [(.76, -.62), (1.02, -.80), (1.48, -1.90), (1.48, -2.85), (1.28, -2.85), (.60, -2.10)]                 # fin() in boosters.py: outward, up; |Q| to .13, the last 50 mm of it bevelled
TIP = [(1.26, -2.42), (1.50, -2.32), (1.50, -2.88), (1.26, -2.88)]                                          # its ochre end, |Q| to .145
def side(a): return .89-.08*(-.42-a)/1.13 if a > -1.55 else .81-.19*(-1.55-a)/.75                               # half width of the lower armour
def inset(pts, d):
    """The outline drawn in by d on every edge."""
    L = []; area = sum(a[0]*b[1]-b[0]*a[1] for a, b in zip(pts, pts[1:]+pts[:1])); s = 1 if area > 0 else -1; out = []
    for a, b in zip(pts, pts[1:]+pts[:1]): m = math.dist(a, b); e = (-(b[1]-a[1])/m*s, (b[0]-a[0])/m*s); L.append((*e, e[0]*a[0]+e[1]*a[1]+d))
    for i in range(len(L)): (a, b, k), (c, e, l) = L[i-1], L[i]; z = a*e-b*c; out.append(((k*e-b*l)/z, (a*l-k*c)/z))
    return out
def cutoff(pts, p, n):
    """The part of a convex outline on the n side of the line through p."""
    f = lambda q: (q[0]-p[0])*n[0]+(q[1]-p[1])*n[1]; out = []
    for a, b in zip(pts, pts[1:]+pts[:1]):
        u, v = f(a), f(b)
        if u >= 0: out.append(a)
        if u*v < 0: out.append(tuple(x+(y-x)*u/(u-v) for x, y in zip(a, b)))
    return out
def plate(pts, q0, q1): return prism(pts, "y", q0, q1)
def slab(p3, t, inside):
    """Flat plate t thick on the inner side of a flat 3D outline."""
    u = kit._unit([b-a for a, b in zip(p3[0], p3[1])]); n = kit._unit(kit._cross(u, [b-a for a, b in zip(p3[0], p3[2])])); n = n if kit._dot(n, [b-a for a, b in zip(p3[0], inside)]) > 0 else tuple(-c for c in n); v = kit._cross(n, u)
    return kit._put(prism([(kit._dot(d, u), kit._dot(d, v)) for d in ([b-a for a, b in zip(p3[0], p)] for p in p3)], "z", 0, t), (tuple(zip(u, v, n)), tuple(p3[0])))
P = []
def add(*a, **k): p = Piece(*a, **k); P.append(p); return p

# --- the root: spar, keyhole plates, catch ---
STUD = ((.875, -1.05), (.765, -1.85)); DROP = .05
SL = .1375; spar = lambda a: .9225+SL*(a+1.05)                                                             # middle of the root spar, 12 mm thick
FACE = -.0085                                                                                              # a keyhole plate's outer face, measured from the stud's tip: just behind the head
S0, S1 = -.87, -2.10
hole = lambda p, q, a, r, n=.05: rod((p-n/2, q, a), X, n, r, m=20)
RIBS = (-1.30, -1.65, -2.05)
add("BP-671", "Root spar", "f1", [plate([(spar(a)+d, a) for a, d in ((S0, -.006), (S0, .006), (S1, .006), (S1, -.006))], -.110, .110)], "The fin's backbone: all it weighs hangs on this", "Everything else screws to it", "Lies on the bench", carry="two-hand", made="aluminium",
    cut=[hole(spar(-1.10), -.07, -1.10, .0121)]+[hole(spar(a), q, a, .0043) for t, z in STUD for a in (z+.002, z-.080) for q in (-.094, .094)]+[hole(spar(a+.020), q, a+.020, .0043) for a in RIBS for q in (-.05, .05)], way=[(0, 0, .3)], apart=(0, 0, 0))
def keyplate(t, z):
    k = t+FACE; top, bot, big, r, w = z+.013, z-.092, z-DROP, .0170, .0098                                    # one plate with two keyholes, made of the strips round them
    f = lambda q0, q1, a0, a1: box(k-.006, k, q0, q1, a0, a1); s = []
    s += [f(-.108, .108, z+.0098, top), f(-.108, .108, bot, big-r)]
    for g in (1, -1):
        e = lambda a, b: sorted((g*a, g*b)); s += [f(*e(0, .07-r), big-r, z+.0098), f(*e(.07+r, .108), big-r, z+.0098), f(*e(.07-r, .07-w), big+r, z+.0098), f(*e(.07+w, .07+r), big+r, z+.0098)]
    sp = lambda a: spar(a)-.0062
    s += [plate([(k-.006, top), (sp(top), top), (sp(bot), bot), (k-.006, bot)], *sorted((g*.102, g*.108))) for g in (1, -1)]                             # two cheeks out to the spar, a lug in each corner
    return s+[plate([(sp(a+.010)-.012, a+.010), (sp(a+.010), a+.010), (sp(a-.010), a-.010), (sp(a-.010)-.012, a-.010)], *sorted((g*.084, g*.103))) for g in (1, -1) for a in (z+.002, z-.080)]
add("BP-672", "Keyhole plate", "f1", keyplate(*STUD[0]), "Two keyholes: the studs' heads go in at the bottom, the fin drops 50 mm and hangs", "Four screws through the spar", "Lies on the spar", way=[(-.12, 0, 0)], at=[O, (STUD[1][0]-STUD[0][0], 0, STUD[1][1]-STUD[0][1])], mat="steel", made="steel", apart=(-.30, 0, 0),
    cut=[hole(spar(a)-.015, q, a, .0041) for a in (-1.048, -1.130) for q in (-.094, .094)])
t = kit._unit((1, 0, -SL)); neg = lambda v: tuple(-c for c in v)
def screw(p, d, n, dia): return [rod(p, d, n, dia/2, m=12), rod(p, neg(d), dia, dia*.75, m=12)]
p0 = (spar(-1.048)+.0061, .094, -1.048)
add("H-08016", "Screw M8×16", "f1", screw(p0, neg(X), .016, .008), "Holds a keyhole plate to the spar", "M8 thread in the plate's lug", "Its thread", way=[(.05, 0, 0)], at=[(spar(z+dz)-spar(-1.048), q, z+dz+1.048) for _, z in STUD for dz in (.002, -.080) for q in (0, -.188)], mat="yellow", tool="torque wrench", carry="pocket", apart=(.16, 0, 0))
C = -1.10; cp = spar(C)
add("BP-679", "Guide bush", "f2", [rod((cp-.007, -.07, C), X, .030, .012, .0066, m=20)], "The catch slides in it", "Pressed into the spar", "Sits in its bore", way=[(.10, 0, 0)], mat="brass", made="bronze", tool="mallet", carry="pocket", apart=(.10, 0, -.0))
FACE_IN = STUD[0][0]+FACE-.0055
add("BP-680", "Catch bolt", "f2", [rod((FACE_IN, -.07, C), X, .011, .0155, m=24), rod((FACE_IN+.011, -.07, C), X, .118, .006, m=14)], "Snaps out into the empty end of a keyhole once the fin has dropped, so it can't lift again", "In the bush, held by the release bar's nut", "Pushed through the keyhole", way=[(-.14, 0, 0)], mat="yellow", made="hardened steel", carry="pocket", apart=(-.42, 0, 0))
P.insert(-1, Piece("BP-681", "Catch spring", "f2", [rod((FACE_IN+.0115+.006*i, -.07, C), X, .0022, .0105, .0085, m=18) for i in range(6)]+[rod((FACE_IN+.0125, -.07+.0095*math.cos(k*math.pi/2), C+.0095*math.sin(k*math.pi/2)), X, .031, .0009, m=6) for k in range(4)], "Pushes the bolt out", "Trapped between bolt and bush", "Held in the keyhole", way=[(-.12, 0, 0)], mat="copper", made="spring steel", carry="pocket", apart=(-.36, 0, 0)))
RB = FACE_IN+.098
add("BP-682", "Release bar", "f2", [box(RB, RB+.012, -.119, .119, C-.013, C+.013)]+[box(RB-.004, RB+.016, *sorted((g*.117, g*.121)), C-.016, C+.016) for g in (1, -1)], "Pull its end, on either side of the fin, and the bolt draws back", "On the bolt's flat, one nut", "Slides over the bolt", cut=[hole(RB+.006, -.07, C, .0062)], way=[(.12, 0, 0)], mat="yellow", carry="pocket", apart=(.22, 0, 0))
add("N-12", "Nut M12", "f2", [kit.hexa((RB+.0122, -.07, C), X, .010, .018)], "Locks the release bar on the bolt", "M12 thread on the bolt's end", "Its thread", cut=[hole(RB+.02, -.07, C, .006)], way=[(.06, 0, 0)], mat="yellow", tool="torque wrench", carry="pocket", apart=(.34, 0, 0))

# --- ribs and edges ---
I1, I2 = inset(OUT, .014), inset(OUT, .031)
def edge_at(a, d): L = inset(OUT, d); return L[1][0]+(L[2][0]-L[1][0])*(a-L[1][1])/(L[2][1]-L[1][1]) if a > L[2][1] else L[2][0]
for n, (a, nm) in enumerate(zip(RIBS, ("Short rib", "Middle rib", "Long rib"))):
    p, e = spar(a)+.0063, edge_at(a, .0315)
    s = [plate([(spar(a+.004)+.0064, a+.004), (edge_at(a+.004, d), a+.004), (edge_at(a-.004, d), a-.004), (spar(a-.004)+.0064, a-.004)], -w, w) for d, w in ((.076, .112), (.0315, .076))]
    s += [plate([(spar(a+.018)+.0064, a+.018), (edge_at(a+.018, .075), a+.018), (edge_at(a+.018, .075), a-.018), (spar(a-.018)+.0064, a-.018)], *sorted((g*.111, g*.1202))) for g in (1, -1)]
    s += [plate([(spar(a+.036)+.0064, a+.036), (spar(a+.036)+.0164, a+.036), (spar(a)+.0164, a), (spar(a)+.0064, a)], -.080, .080), plate([(e-.030, a-.004), (edge_at(a-.004, .0315), a-.004), (edge_at(a+.014, .0315), a+.014), (e-.030, a+.014)], -.03, .03)]
    add(f"BP-{673+n}", nm, "f3", s, "Keeps the two skins apart and in shape", "Two screws through the spar, one through the edge bar", "Stands on the spar by hand", made="aluminium", way=[(.14, 0, 0)], cut=[hole(spar(a+.020)+.012, q, a+.020, .0041) for q in (-.05, .05)]+[hole(e-.02, 0, a+.007, .0041)], apart=(.24, 0, 0))
p1 = (spar(RIBS[0]+.020)-.0061, .05, RIBS[0]+.020)
add("H-08016@ribs", "Screw M8×16", "f3", screw(p1, X, .016, .008), "Holds a rib to the spar", "M8 thread in the rib's foot", "Its thread", way=[(-.04, 0, 0)], at=[(spar(a+.020)-spar(RIBS[0]+.020), q, a-RIBS[0]) for a in RIBS for q in (0, -.10)], mat="yellow", tool="torque wrench", carry="pocket", apart=(-.14, 0, 0))
seg = lambda i, lo=None: [I1[i], I1[(i+1) % 6], I2[(i+1) % 6], I2[i]]
E = [cutoff(seg(0), (.905, 0), (1, 0)), seg(1), cutoff(seg(2), (0, -2.78), (0, 1))]
add("BP-676", "Edge bar", "f3", [plate(e, -.076, .076) for e in E], "One bent bar round the top and outside: the edge that meets the air", "One screw into each rib", "Lies against the ribs' ends", made="composite with threaded inserts", mat="ivory", carry="two-hand", way=[(.20, 0, 0)], apart=(.62, 0, .0),
    cut=[c for a in RIBS for c in (hole(edge_at(a+.007, .025), 0, a+.007, .0043), rod((edge_at(a+.007, .0265), 0, a+.007), X, .06, .0065, m=16))])
add("H-08025@edge", "Screw M8×25", "f3", screw((edge_at(RIBS[0]+.007, .0265), 0, RIBS[0]+.007), neg(X), .025, .008), "Holds the edge bar to a rib; its head is sunk", "M8 thread in the rib's end", "Its thread", way=[(.06, 0, 0)], at=[(edge_at(a+.007, .0265)-edge_at(RIBS[0]+.007, .0265), 0, a-RIBS[0]) for a in RIBS], mat="yellow", tool="torque wrench", carry="pocket", apart=(.80, 0, 0))
B = cutoff(cutoff(seg(4), (spar(-2.12)+.014, 0), (1, 0)), (1.275, 0), (-1, 0)); foot = [plate([(spar(-2.055)+.0064, -2.056), (spar(-2.055)+.030, -2.056), (spar(-2.055)+.030, -2.0565), (spar(-2.055)+.0064, -2.0565)], -.01, .01)]
add("BP-677", "Lower edge bar", "f3", [plate(B, -.076, .076), plate([(1.255, -2.772), (1.275, -2.772), (1.275, -2.60), (1.255, -2.60)], -.076, .076)], "Closes the fin below and reaches into the tip", "Rivets through both skins, a screw into the tip", "Held by hand until the skins are on", made="composite", mat="ivory", way=[(.10, 0, -.20)], apart=(.24, 0, -.40))

# --- skins, rivets, tip ---
def skin(g):
    """A pressed tray: a flat face with sloping edges, its root cut to clear the armour while the fin is still 50 mm high."""
    r = lambda a: side(a+DROP)+.008; F = inset(OUT, .074); q0, q1 = sorted((g*.1208, g*.1248)); s = []
    up = cutoff(cutoff(F, (0, -1.55), (0, 1)), (r(-1.55), -1.55), (1, -.0707)); dn = cutoff(cutoff(F, (0, -1.55), (0, -1)), (r(-1.60), -1.60), (1, -.2533))
    def window(pts):                                                                                    # strips of the upper half round the release bar's window
        x0, x1, a0, a1 = RB-.012, RB+.036, C-.020, C+.020; band = cutoff(cutoff(pts, (0, a0), (0, 1)), (0, a1), (0, -1)); return [cutoff(pts, (0, a1), (0, 1)), cutoff(pts, (0, a0), (0, -1)), cutoff(band, (x0, 0), (-1, 0)), cutoff(band, (x1, 0), (1, 0))]
    s += [plate(p, q0, q1) for p in window(up)+[dn]]; lo, hi = inset(OUT, .013), inset(OUT, .0705); mid = (1.1, 0, -1.7)
    for i in (0, 1, 2, 3, 4):
        a, b = lo[i], lo[(i+1) % 6]; c, d = hi[(i+1) % 6], hi[i]; quad = [a, b, c, d]
        if i == 0: quad = cutoff(quad, (r(-.75)+.02, 0), (1, 0))
        if i == 4: quad = cutoff(quad, (.70, 0), (1, 0))
        e = lambda p: (.0785 if min(math.dist(p, z) for z in (a, b)) < 1e-9 else None)
        n = ((b[1]-a[1]), -(b[0]-a[0])); m = math.hypot(*n); f = lambda p: abs((p[0]-a[0])*n[0]+(p[1]-a[1])*n[1])/m
        s.append(slab([(p[0], g*(.0785+(.1248-.0785)*f(p)/(.0705-.013)), p[1]) for p in quad], .004, mid))
    return s
RIV = [(1.00, RIBS[0]), (1.11, RIBS[0]), (1.02, RIBS[1]), (1.24, RIBS[1]), (.98, RIBS[2]), (1.32, RIBS[2])]
for g, n in ((1, "F"), (-1, "B")):
    add("BP-678-"+n, "Skin, front" if g > 0 else "Skin, rear", "f4", skin(g), "Armour; one is the mirror of the other", "Six drive rivets into the ribs", "Lies on the ribs", made="composite", mat="ivory", carry="two-hand", way=[(0, g*.18, 0)], cut=[rod((p, -.2, a), Y, .4, .0042, m=12) for p, a in RIV], apart=(.0, g*.46, 0))
for z in P:
    if z.pn in ("BP-673", "BP-674", "BP-675"): z.cut += [rod((p, -.2, a), Y, .4, .0041, m=12) for p, a in RIV]
add("BP-683", "Drive rivet", "f4", [rod((RIV[0][0], .1249, RIV[0][1]), Y, .003, .008, m=16), rod((RIV[0][0], .1249, RIV[0][1]), neg(Y), .014, .0040, m=12)], "Joins skin and rib for good", "One blow drives its core in and spreads its end", "Sits in its hole", way=[(0, .06, 0)], at=[(p-RIV[0][0], 0, a-RIV[0][1]) for p, a in RIV], mirror="y", mat="yellow", made="aluminium", tool="mallet", carry="pocket", apart=(0, .62, 0))
def tip():
    s = []; f = inset(TIP, .030); lo = inset(TIP, .003); far = cutoff
    s += [plate([(1.292, f[0][1]), *f[1:3], (1.292, f[2][1])], *sorted((g*.1310, g*.1360))) for g in (1, -1)]
    s += [box(1.492, 1.497, -.112, .112, -2.877, -2.335), box(1.263, 1.497, -.112, .112, -2.877, -2.872)]
    for g in (1, -1): s += [slab([(1.497, g*.110, -2.877), (1.497, g*.110, -2.335), (1.470, g*.136, f[1][1]), (1.470, g*.136, -2.850)], .005, (1.35, 0, -2.6)), slab([(1.292, g*.110, -2.877), (1.497, g*.110, -2.877), (1.470, g*.136, -2.850), (1.292, g*.136, -2.850)], .005, (1.35, 0, -2.6))]
    return s
add("BP-684", "Tip", "f5", tip(), "The ochre end; the fin stands on it, so it can be changed", "Slides over both bars' ends, two screws", "Its own grip on the skins", mat="ochre", made="composite", way=[(0, 0, -.30)], apart=(.18, 0, -.62), cut=[rod((1.44, q, -2.60), X, .08, .0046, m=12) for q in (-.04, .04)])
add("H-08025@tip", "Screw M8×25", "f5", screw((1.4915, .04, -2.60), neg(X), .025, .008)[:1]+[rod((1.4898, .04, -2.60), X, .0068, .0065, m=12)], "Holds the tip; its head lies in the tip's wall", "M8 thread in the edge bar", "Its thread", way=[(.06, 0, 0)], at=[O, (0, -.08, 0)], mat="yellow", tool="torque wrench", carry="pocket", apart=(.36, 0, -.62))
next(p for p in P if p.pn == "BP-676").cut += [rod((1.40, q, -2.60), X, .12, .0041, m=12) for q in (-.04, .04)]
next(p for p in P if p.pn == "BP-684").cut += [rod((1.4895, q, -2.60), X, .02, .0068, m=12) for q in (-.04, .04)]

pages = [
    Page("f1", "Spar and keyholes", "bolts", "bench", "Screw both keyhole plates to the root spar first.", "One long flat bar; two plates with two keyholes each stand off its lower face."),
    Page("f2", "Catch", "press, push through, nut", "bench", "Fit the catch bolt and its release bar first.", "A fat bolt fills one keyhole from behind. Push it with a thumb: it springs back. Pull the yellow bar: it draws in.", extra=12),
    Page("f3", "Ribs and edge", "stand on, screw", "bench", "Fit the ribs and both edge bars first.", "Three ribs, each longer than the last, and one bent bar round them all: the fin's shape."),
    Page("f4", "Skins", "mallet", "bench", "Rivet both skins on first.", "A tray over each side, twelve rivets, one blow each. The yellow bar's ends look out of two small windows."),
    Page("f5", "Tip", "slide on, screw", "bench", "Slide the tip on first.", "The ochre end slides over the bars and the fin stands on its own.")]
SUB = Sub("fins", "Fin", (671, 689), (.655, 1.503, -.1455, .1455, -2.885, -.62), pages, P, view=(40, 16), units=2)

# --- extra checks ---
def deep(poly, p): return min(((b[0]-a[0])*(a[1]-p[1])-(b[1]-a[1])*(a[0]-p[0]))/math.dist(a, b) for a, b in zip(poly, poly[1:]+poly[:1]))
def outline():
    bad = {}; mid = lambda pts, k: [(x+(sum(q[0] for q in pts)/len(pts)-x)*k*1.3/math.hypot(x-sum(q[0] for q in pts)/len(pts), y-sum(q[1] for q in pts)/len(pts)), y+(sum(q[1] for q in pts)/len(pts)-y)*k*1.3/math.hypot(x-sum(q[0] for q in pts)/len(pts), y-sum(q[1] for q in pts)/len(pts))) for x, y in pts]
    for p in P:
        for z in p.placed:
            for f in z.faces():
                for v in (f[0]):
                    q = abs(v[1]); g = -9
                    for pts, t, b in ((OUT, .13, .05), (TIP, .145, .03)):
                        o = mid(pts, max(0, q-(t-b))); o = o if sum(a[0]*c[1]-c[0]*a[1] for a, c in zip(o, o[1:]+o[:1])) < 0 else o[::-1]; g = max(g, min(t-q, deep(o, (v[0], v[2]))))
                    if g < -.0012 and v[0] > side(v[2])+.0: bad.setdefault(p.pn, f"{p.pn} {p.name} stands {-g*1000:.0f} mm out of the outline at {[round(c, 3) for c in v]}")
    return list(bad.values())
def hang():
    """On to the real shell: straight in 50 mm high with the bolt pushed back, down 50 mm, the bolt snaps out; then it can't lift."""
    import shells as S
    bad = {}; near = [z for p in S.P for z in p.placed if z.hi[0] > .60 and z.lo[2] < -.36]; moving = ("BP-680", "BP-682", "N-12"); back = .0165; gap = 9
    path = [(d, 0, DROP) for d in (.25, .18, .12, .08, .05, .035, .025, .018, .012, .006, 0)]+[(0, 0, DROP-.005*i) for i in range(1, 11)]
    for o in path:
        for p in P:
            if p.pn == "BP-681": continue
            for z in p.placed:
                e = (o[0]+(back if p.pn in moving and (o[2] > .012 or o[0]) else 0), o[1], o[2])
                for n in near:
                    if (p.pn, n.key) not in bad and kit.meet(z, n, e, 400): bad[(p.pn, n.key)] = f"{p.pn} {p.name} meets {n.key} {n.piece.name}, {[round(c, 3) for c in o]} from home"
    bolt = next(z for p in P if p.pn == "BP-680" for z in p.placed); studs = [z for p in S.P if p.pn == "BP-667" for z in p.placed]
    lift = next((u for u in range(1, 60) if any(kit.meet(bolt, s, (0, 0, u*.001)) for s in studs)), None)
    if lift is None or lift > 35: bad["lock"] = "the catch bolt doesn't stop the fin lifting"
    out = kit.meet(next(z for p in P if p.pn == "BP-672" for z in p.placed), studs[0], (.006, 0, 0)) or max(kit.meet(z, s, (.006, 0, 0)) for p in P if p.pn == "BP-672" for z in p.placed for s in studs)
    if not out: bad["pull"] = "the studs' heads don't hold the keyhole plates"
    return list(bad.values()), lift
def own():
    b, lift = hang(); bad = outline()+b; kg = sum(kit.weight(p, 12000)*len(p.placed) for p in P); m = kg*9.81*3
    print(f"  Goes over the four studs 50 mm high and drops; the catch lets it lift {lift} mm, it needs 50 to come off.\n  {kg:.0f} kg, one pair of hands. At 3 g: {m:.0f} N, {m/4:.0f} N a stud; stud Ø18 bent over 25 mm {m/4*25*32/(math.pi*18**3):.0f} MPa; pull on the upper pair {m*.30/.80/2:.0f} N each.")
    return bad
def pictures():
    from PIL import Image, ImageDraw
    S = os.environ.get("SCRATCH") or __import__("tempfile").mkdtemp()
    def shot(sub, apart, names, view, size, fit, title): kit.draw(sub, f"{S}/fin.jpg", apart, view=view, size=size, names=names, fit=fit, title=title); return Image.open(f"{S}/fin.jpg").copy()
    def only(ids, scale=None):
        s = copy.copy(SUB); s.pieces = [copy.copy(p) for p in P if p.page in ids or p.pn in ids]
        for p in s.pieces:
            p.placed = [copy.copy(z) for z in p.placed]
            for z in p.placed: z.piece = p
        return s
    if "together" not in sys.argv:
        a = shot(only([p.id for p in pages]), 1, {p.pn for p in P if p.page != "f2"}, (48, 14), (1500, 1500), .64, "Fin, pulled apart")
        c = only(("f2", "BP-672")); K = next(p for p in c.pieces if p.pn == "BP-672"); K.placed = K.placed[:1]
        for p in c.pieces: p.apart = {"BP-672": (-.10, 0, 0), "BP-681": (-.13, 0, 0), "BP-680": (-.24, 0, 0), "BP-679": (.02, 0, 0), "BP-682": (.06, 0, 0), "N-12": (.12, 0, 0)}[p.pn]
        b = shot(c, 1, True, (-38, 18), (1500, 760), .66, "The catch, enlarged, seen from the armour's side"); out = Image.new("RGB", (1500, 2260), kit.PAPER); out.paste(a, (0, 0)); out.paste(b, (0, 1500)); out.save(os.path.join(kit.HERE, "fins-apart.jpg"), quality=86)
    if "apart" not in sys.argv:
        import shells; HID = ("BP-673", "BP-674", "BP-675"); outside = tuple(p.pn for p in P if p.pn not in HID)
        low = copy.copy(SUB); low.pieces = [p for p in P if p.pn not in HID]+[p for p in shells.P if p.page in ("a3", "b2") or p.pn in ("BP-667", "BP-647") or p.pn in ("BP-665", "BP-665-B")]
        low.pieces = [copy.copy(p) for p in low.pieces]
        for p in low.pieces: p.placed = [z for z in p.placed if z.lo[2] < -.3]
        low.pieces = [p for p in low.pieces if p.placed]
        a = shot(low, 0, False, (128, 10), (900, 1000), .84, "On the lower armour, from behind"); b = shot(only(outside), 0, False, (40, 14), (700, 1000), .84, "The fin"); c = shot(only([p.id for p in pages]), 0, False, (-62, 14), (700, 1000), .84, "Its root: keyholes and catch")
        out = Image.new("RGB", (2300, 1000), kit.PAPER); out.paste(a, (0, 0)); out.paste(b, (900, 0)); out.paste(c, (1600, 0)); out.save(os.path.join(kit.HERE, "fins-together.jpg"), quality=86)
if __name__ == "__main__":
    if "own" in sys.argv: print(*("  FAIL "+b for b in own()), sep="\n"); sys.exit()
    if "pictures" in sys.argv: pictures(); sys.exit()
    turn = kit._turn(); bad = own(); bad += kit.check(SUB); kit.table(SUB)
    if "draw" in sys.argv: pictures()
    print("\n".join("  FAIL "+b for b in bad) if bad else "  All checks pass."); sys.exit(bool(bad))
