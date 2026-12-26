#!/usr/bin/env python3
"""The chest's skeleton: ribs, spine, shoulder beam, bands, rails, lifting posts, front ties. Page: skeleton.md. Run: see kit.py; add `grows` for skeleton-grows.jpg."""
import copy, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit
from kit import box, prism, bar, rod, Shape, Piece, Placed, Page, Sub

X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
neg = lambda d: tuple(-v for v in d)
def cx(z): return 1.15+.39*(z-12.45)/1.15                              # middle of a leaning lower rib
def lean(z0, z1, a, b, y0=.89, y1=1.11): return prism([(cx(z0)+a, z0), (cx(z0)+b, z0), (cx(z1)+b, z1), (cx(z1)+a, z1)], "y", y0, y1)
def bore(p, d, n, dia): return rod(tuple(p[i]-.001*d[i] for i in range(3)), d, n+.002, dia/2000)
def drilled(s, *holes): return Shape(s.lo, s.hi, lambda p: min(s.depth(p), *(-h.depth(p) for h in holes)), s.faces)
def flipx(s): return Shape((-s.hi[0], s.lo[1], s.lo[2]), (-s.lo[0], s.hi[1], s.hi[2]), lambda p: s.depth((-p[0], p[1], p[2])),
                           [("soft", [(-x, y, z) for x, y, z in f[1]]) if f[0] == "soft" else [(-x, y, z) for x, y, z in f] for f in s.faces])
WASH = {10: 0, **{d: w[2]/1000 for d, w in kit.WASHER.items() if d > 10}}
def screw(p, d, dia, n, wash=False):
    """Cap screw whose head sits on face point p (on a washer if wash) and whose shank runs n along d."""
    m = dia/1000; w = WASH[dia] if wash else 0; q = tuple(p[i]-w*d[i] for i in range(3)); return [rod(q, neg(d), m, m*.75, m=12), rod(q, d, n, m/2, m=12)]
def washer(p, d, dia): r, b, t = kit.WASHER[dia]; return [rod(p, neg(d), t/1000, r/1000, b/1000, m=16)]
def cbore(p, d, dia, deep=.06): return rod(p, neg(d), deep, dia*.00075+.001)
CORNERS = lambda q: setattr(q, "placed", [Placed(q, (0, 0, 0), (1, 1, 1)), Placed(q, (0, 0, 0), (-1, 1, 1)), Placed(q, (0, .29, 0), (1, -1, 1)), Placed(q, (0, .29, 0), (-1, -1, 1))]) or q   # front pair and rear pair: Y+1.00 and -0.71
TURNED = lambda q: setattr(q, "placed", [Placed(q, (0, 0, 0)), Placed(q, (0, 2.0, 0), (-1, -1, 1)), Placed(q, (0, -1.71, 0)), Placed(q, (0, .29, 0), (-1, -1, 1))]) or q      # the same four places, but turned round, never mirrored: one part for all
HEADER = lambda q: setattr(q, "placed", [Placed(q, o, f) for z in q.placed if z.flip == (1, 1, 1) for o, f in ((z.off, (1, 1, 1)), ((-z.off[0], -1.92-z.off[1], z.off[2]), (-1, -1, 1)))]) or q       # the header's left half is its right half turned round, and so is all that sits on it
P, bolts = [], []
def add(*a, corners=False, turned=False, **k):
    q = Piece(*a, **k); P.append(CORNERS(q) if corners else TURNED(q) if turned else q); return q
def bolt(where, page, pts, d, dia, n, job, wash=False, corners=False, mirror="x", way=.12, apart=.28, holds="its thread, turned in by hand"):
    """Screws at face points pts, each driven along d; corners: at all four ribs."""
    w = [tuple(-(n/1000+.03)*v for v in d)] if way else []; out = tuple(-apart*v for v in d)
    for i, p in enumerate(pts if corners else pts[:1]):
        k = dict(corners=True) if corners else dict(at=[tuple(a-b for a, b in zip(q, p)) for q in pts], mirror=mirror); tag = f"@{where}{i+1 if corners else ''}"
        if wash: add(f"W-{dia}{tag}", f"M{dia} washer", page, washer(p, d, dia), "spreads the head's load", "clamped under the screw", "the screw, threaded through it", way=w, mat="steel", carry="pocket", apart=tuple(v*.8 for v in out), **k)
        add(f"{kit.screwno(dia, n)}{tag}", f"M{dia} × {n} screw", page, screw(p, d, dia, n/1000, wash), job, f"M{dia} thread", holds, way=w, tool="torque wrench", mat="yellow", carry="pocket", apart=out, **k)

# ---- front tie, along its own line from the lower bolt to the upper one ----
U = (-.51/2.4927, 0, 2.44/2.4927); T = lambda t: (1.15+t*U[0], 1.085, 12.60+t*U[2]); TOP = 2.4927
def tie_gap(z0, z1, y0, y1):
    e = lambda z, s: 1.15-.51*(z-12.60)/2.44+s*.0614
    return prism([(e(z0, -1), z0), (e(z0, 1), z0), (e(z1, 1), z1), (e(z1, -1), z1)], "y", y0, y1)

# ---- 1 rib feet ----
KN = [(cx(13.38)-.05, .89, 13.38), (cx(13.38)+.05, .89, 13.38)]; HD = [(1.25, 12.77), (1.25, 12.89)]
add("CH-201", "Rib foot", "feet", [lean(12.45, 12.98, -.13, .13), lean(12.98, 13.12, -.10, .10, .915, 1.085)], "stands on the base and starts the rib's lean; the same block at all four corners",
    "drops over the base's tenon; one drift pin through both", "the tenon: it can't tip or turn", way=[(0, 0, .3)], cut=[box(1.06, 1.16, .96, 1.04, 12.44, 12.55), bore((1.11, .89, 12.50), Y, .22, 40), tie_gap(12.535, 13.0, 1.05, 1.12), tie_gap(12.535, 13.0, .88, .95),
    bore((1.15, .89, 12.60), Y, .22, 24), bore((cx(13.05), .89, 13.05), Y, .22, 30), *[bore((x, y, z), d, .055, 16) for x, z in HD for y, d in ((.89, Y), (1.11, neg(Y)))]], corners=True, carry="two-hand", made="cast steel", apart=(.10, 0, -.45))
add("D-40210", "Drift pin", "feet", [rod((1.11, 1.108, 12.50), neg(Y), .18, .02), rod((1.11, .928, 12.50), neg(Y), .03, .02, r2=.013)], "locks a foot to the base; its cone nose draws the foot down as it goes through", "driven through foot and tenon, a tight fit", "its nose in the hole", way=[(0, .25, 0)], tool="mallet", mat="yellow", corners=True, apart=(.10, .35, -.45))
# ---- 2 spine header ----
SF = [(.09, 12.84), (.20, 12.84)]; BR = [(.82, 12.82), (.94, 12.82)]
add("CH-202", "Header half", "header", [box(0, 1.32, -1.10, -.82, 12.70, 12.73), box(0, 1.32, -1.10, -1.075, 12.70, 12.93), box(0, 1.32, -.845, -.82, 12.70, 12.93), box(1.295, 1.32, -1.10, -.82, 12.70, 12.93)], "bridges the base's two spine legs over the core's way in; an open trough for cables; round holes for the backpack's power sockets",
    "sits on two dowels a side; two M24 down into the leg, two M16 forward into the rib foot", "the base's dowels", way=[(0, 0, .3)], mirror="x", carry="two-hand", apart=(.30, -.35, -.30),
    cut=[*[bore((1.20, y, 12.70), Z, .03, 40) for y in (-1.03, -.89)], *[bore((x, -.96, 12.70), Z, .03, 24) for x in (1.13, 1.27)], *[bore((.35, y, 12.82), Y, .025, 120) for y in (-1.10, -.845)],
         *[bore((x, y, z), Y, .025, 16) for x, z in HD+SF for y in (-1.10, -.845)], *[bore((x, y, z), Y, .025, 20) for x, z in BR for y in (-1.10, -.845)]])
bolt("header", "header", [(x, -.96, 12.73) for x in (1.13, 1.27)], neg(Z), 24, 100, "holds the header on the base's spine leg", True, apart=.45)
bolt("rib", "header", [(x, -.845, z) for x, z in HD], Y, 16, 50, "ties the header to the rear rib's foot, from inside the trough", way=0, holds="its thread, turned in by hand through the open top")
# ---- 3, 4 lower ribs and knees ----
add("CH-203", "Lower rib channel", "lower", [lean(12.98, 13.45, -.13, -.10), lean(12.98, 13.45, -.13, .11, .89, .915), lean(12.98, 13.45, -.13, .11, 1.085, 1.11)], "carries the load between foot and knee; open on its outer side", "sleeves over the foot's spigot; one cross pin", "the spigot, 0.14 deep",
    way=[(.25*.3391, 0, .25)], cut=[bore((cx(13.05), .89, 13.05), Y, .22, 30), *[bore((p[0], .89, p[2]), Y, .22, 16) for p in KN], *[rod((cx(z)+.12, y, z), neg(X), .059, .005, m=10) for z, y in ((13.03, .9025), (13.40, 1.0975))]], turned=True, carry="two-hand", apart=(.10, 0, -.17))
add("D-30220", "Cross pin", "lower", [rod((cx(13.05), 1.11, 13.05), neg(Y), .22, .015)], "stops the channel lifting off", "driven right through, flush both sides", "its own tight fit", way=[(0, .25, 0)], tool="mallet", mat="yellow", corners=True, apart=(.10, .32, -.17))
add("CH-204", "Rib knee", "knees", [lean(13.31, 13.45, -.10, .10, .915, 1.085), lean(13.45, 13.60, -.13, .13), box(1.41, 1.67, .89, 1.11, 13.60, 13.72), box(1.44, 1.64, .92, 1.08, 13.72, 13.83), box(1.455, 1.625, .935, 1.065, 13.83, 13.86)], "the bend: turns the leaning rib upright", "spigot down into the channel, two screws; spigot up for the next piece", "its spigot in the channel",
    way=[(.2*.3391, 0, .2)], cut=[*[bore((p[0], .915, p[2]), Y, .05, 16) for p in KN], bore((1.54, .89, 13.79), Y, .22, 30)], corners=True, hands=True, carry="two-hand", made="cast steel", mat="dark", apart=(.12, 0, .12))
bolt("knee", "knees", KN, Y, 16, 50, "clamps the knee in the channel", corners=True, apart=.25)
# ---- 5 rear forks, 9 front posts ----
STRAP = [(1.47, -.60, z) for z in (14.30, 14.50, 14.68)]
add("CH-205", "Rear rib fork", "forks", [box(1.41, 1.67, -.82, -.60, 13.72, 14.10), box(1.41, 1.53, -.82, -.60, 14.10, 14.18), box(1.41, 1.53, -.65, -.60, 14.18, 14.74)], "the seat the shoulder beam drops into; cut back so the shoulder fits beside it", "sleeves over the knee's spigot; one cross pin", "the spigot; the crane until the pin is in",
    way=[(0, 0, .3)], cut=[box(1.44, 1.64, -.79, -.63, 13.71, 13.87), bore((1.54, -.82, 13.79), Y, .22, 30), *[bore(p, neg(Y), .05, 20) for p in STRAP]], mirror="x", hands=True, carry="crane", apart=(.14, 0, .28))
add("D-30220@fork", "Cross pin", "forks", [rod((1.54, -.82, 13.79), Y, .22, .015)], "stops the fork lifting off", "driven right through, flush", "its own tight fit", way=[(0, -.25, 0)], tool="mallet", mat="yellow", mirror="x", apart=(.14, -.32, .28))
HB = [(1.41, y, 14.67) for y in (.96, 1.04)]; FB = [(1.55, 1.11, 13.85), (1.60, 1.11, 14.30)]      # FB: threads for the chest front's two bolts a side
add("CH-206", "Front rib post", "front", [box(1.41, 1.67, .89, 1.11, 13.72, 14.74)], "the straight upper half of a front rib: a square tube with a plate across it, just under the rib head, for the crane's magnet; two threads in its front wall take the chest front's bolts", "sleeves over the knee's spigot; one cross pin", "the spigot, 0.14 deep", way=[(0, 0, .3)], cut=[box(1.44, 1.64, .92, 1.08, 13.71, 14.56), box(1.44, 1.64, .92, 1.08, 14.585, 14.75), bore((1.54, .89, 13.79), Y, .22, 30), *[bore(p, X, .03, 16) for p in HB], *[bore(p, neg(Y), .03, 24) for p in FB]], mirror="x", hands=True, carry="two-hand", apart=(.14, 0, .30))
add("D-30220@post", "Cross pin", "front", [rod((1.54, 1.11, 13.79), neg(Y), .22, .015)], "stops the post lifting off", "driven right through, flush", "its own tight fit", way=[(0, .25, 0)], tool="mallet", mat="yellow", mirror="x", apart=(.14, .32, .30))
add("CH-207", "Rib head", "front", [box(1.44, 1.64, .92, 1.08, 14.60, 14.74), box(1.435, 1.645, .915, 1.085, 14.74, 14.81)], "plugs the post and stands up to locate the band and the rail's riser", "drops into the tube; two screws from the cockpit side", "its shoulder on the tube", way=[(0, 0, .2)], cut=[box(1.47, 1.55, 1.00, 1.08, 14.755, 14.82), bore((1.435, 1.04, 14.785), X, .21, 20), *[bore((1.44, p[1], p[2]), X, .05, 16) for p in HB]], mirror="x", hands=True, mat="dark", apart=(.14, 0, .46))
bolt("head", "front", HB, X, 16, 50, "holds the rib head in the post", apart=.3)
# ---- 6 spine foot, 8 column ----
WIRE = lambda z0, z1: box(-.06, .06, -1.02, -.90, z0, z1)
add("CH-211", "Spine foot", "foot", [box(-.25, .25, -1.075, -.845, 12.73, 12.95), box(-.225, .225, -1.075, -.845, 12.95, 13.09)], "joins the two header halves and starts the column; hollow, so cables can turn upward", "drops into the trough across the joint; four screws in each half", "the trough round it", way=[(0, 0, .3)],
    cut=[WIRE(12.72, 13.10), box(-.26, .26, -1.02, -.90, 12.78, 12.90), *[bore((s*x, y, z), d, .06, 16) for s in (1, -1) for x, z in SF for y, d in ((-1.075, Y), (-.845, neg(Y)))], *[bore((s*.225, y, 13.02), (-s, 0, 0), .06, 16) for s in (1, -1) for y in (-1.045, -.875)]], mat="dark", carry="two-hand", made="cast steel", apart=(0, -.35, -.02))
bolt("splice", "foot", [(x, -1.10, z) for x, z in SF], Y, 16, 50, "clamps a header half to the spine foot", True)
bolt("splice2", "foot", [(x, -.82, z) for x, z in SF], neg(Y), 16, 50, "the same from in front", True)
CS = [(.25, y, z) for z in (13.02, 14.11) for y in (-1.045, -.875)]+[(.25, -.96, z) for z in (13.435, 13.815)]
def halves():
    """The spine goes up one side at a time: right side, rungs, head and their screws, then the left side and its screws."""
    side, screw_ = [next(p for p in P if p.pn == k) for k in ("CH-212", "H-16050@column")]; new = []
    for p in (side, screw_):
        q = copy.copy(p); q.pn += "l" if "@" in p.pn else "@l"; k = len(p.placed)//2; mine = [r for r in p.placed if r.flip[0] < 0]; p.placed = [r for r in p.placed if r.flip[0] > 0]
        for r in mine: r.piece, r.key = q, q.pn
        q.placed = mine; q.label = False; new.append(q)
    side.holds = "the spine foot, and its first screw"; between = [p for p in P if p.pn in ("CH-213", "CH-214")]
    for p in (side, screw_, *between): P.remove(p)
    P.extend([side, *between, screw_, *new])
add("CH-213", "Column rung", "column", [box(-.225, .225, -1.075, -.845, 13.42, 13.45)], "keeps the sides apart and guides the cables through its ring", "one screw through each side", "a snug fit between the right side's lips, then its first screw", way=[(-.5, 0, 0)], cut=[rod((0, -.96, 13.41), Z, .05, .06), *[bore((s*.225, -.96, 13.435), (-s, 0, 0), .06, 16) for s in (1, -1)], *[bore((0, y, 13.435), d, .05, 10) for y, d in ((-1.075, Y), (-.845, neg(Y)))]], at=[(0, 0, 0), (0, 0, .38)], mat="dark", apart=(0, -.35, 0))
add("CH-214", "Column head", "column", [box(-.225, .225, -1.075, -.845, 14.04, 14.18)]+[box(*sorted((s*.11, s*.19)), -1.00, -.88, 14.18, 14.32) for s in (1, -1)], "carries the shoulder beam; its two tongues go up into it", "four screws through the sides", "the floor hoist, on two eyes in its tongues, until two screws are in", way=[(0, 0, .3)],
    cut=[WIRE(14.03, 14.19), *[box(*sorted((s*.135, s*.165)), -1.01, -.87, 14.21, 14.256) for s in (1, -1)], *[bore((s*.225, y, 14.11), (-s, 0, 0), .06, 16) for s in (1, -1) for y in (-1.045, -.875)]], mat="dark", made="cast steel", carry="hoist", apart=(0, -.35, .15))
add("CH-212", "Column side", "column", [box(.225, .25, -1.10, -.82, 12.95, 14.18), box(.13, .25, -1.10, -1.075, 12.95, 14.18), box(.13, .25, -.845, -.82, 12.95, 14.18)], "one of the two uprights of the spine", "clasps the spine foot, the rungs and the column head; six screws", "the spine foot between them", way=[(.2, 0, 0)], cut=[bore(p, neg(X), .025, 16) for p in CS], mirror="x", carry="two-hand", apart=(.22, -.35, .0))
bolt("column", "column", CS, neg(X), 16, 50, "clamps the sides to what stands between them", apart=.45)
halves()
# ---- 7 shoulder beam ----
BP = [(x, z) for x in (.60, .88, 1.42) for z in (14.28, 14.52)]; ROOT = [(x, z) for x in (1.57, 1.66) for z in (14.27, 14.53)]; NB = [(s*x, -.90) for s in (1, -1) for x in (.16, .38)]; NS = [(s*.27, y) for s in (1, -1) for y in (-.97, -.86)]
add("CH-221", "Beam channel", "beam", [box(-1.53, 1.53, -.68, -.65, 14.18, 14.62), box(-1.53, 1.53, -1.06, -.68, 14.59, 14.62), box(-1.53, 1.53, -1.06, -.68, 14.18, 14.21)], "the backbone between the shoulders, in one length so nothing is joined in the middle; open at the back until the works are in",
    "lands on the two forks and the column head", "two floor stands, then the crane, then the three seats", mirror="", carry="crane", apart=(0, 0, .30),
    cut=[*[box(*sorted((s*.11, s*.19)), -1.00, -.88, 14.17, 14.22) for s in (1, -1)], WIRE(14.17, 14.22), rod((0, -.90, 14.58), Z, .05, .05), *[bore((x, y, 14.59), Z, .03, 24) for x, y in NB], *[bore((x, y, 14.59), Z, .03, 12) for x, y in NS], box(-.48, .48, -.82, -.78, 14.60, 14.63),
         *[box(*sorted((s*1.10, s*1.35)), -.86, -.80, 14.58, 14.63) for s in (1, -1)], *[bore((s*1.47, -.65, z), neg(Y), .03, 20) for s in (1, -1) for z in (14.30, 14.50)], *[bore((s*1.45, -.95, z), Z, .03, 30) for s in (1, -1) for z in (14.18, 14.59)]])
add("CH-222", "Shoulder block", "beam", [box(1.53, 1.70, -1.06, -.88, 14.18, 14.62), box(1.38, 1.53, -1.06, -.68, 14.21, 14.59)], "solid end of the beam: four holes take the shoulder's M24 bolts", "slides in from the end; one long pin down through beam and block", "the beam's channel round it", way=[(.3, 0, 0)], cut=[*[bore((x, -1.06, z), Y, .18, 26) for x, z in ROOT], *[bore((1.47, -.68, z), neg(Y), .05, 20) for z in (14.30, 14.50)], bore((1.45, -.95, 14.21), Z, .38, 30),
    *[bore((1.42, -1.06, z), Y, .04, 12) for z in (14.28, 14.52)]], mirror="x", carry="two-hand", mat="dark", apart=(.40, 0, .30))
add("D-30440", "Long pin", "beam", [rod((1.45, -.95, 14.62), neg(Z), .44, .015)], "locks a shoulder block in the beam", "driven down through the top and bottom, flush", "its own tight fit", way=[(0, 0, .5)], tool="mallet", mat="yellow", mirror="x", apart=(.06, 0, .85))
add("CH-223", "Beam web", "beam", [box(.585, .615, -1.06, -.68, 14.21, 14.59)], "stops the beam folding where the backpack pulls on it; a window lets cables by", "slides in from behind; the back plate's screws bite in its edge", "a snug fit between top and bottom", way=[(0, -.45, 0)], cut=[box(.58, .62, -.99, -.75, 14.31, 14.49), *[bore((.60, -1.06, z), Y, .04, 12) for z in (14.28, 14.52)]], at=[(0, 0, 0), (.28, 0, 0)], mirror="x", mat="dark", apart=(0, -.42, .30))
add("CH-224", "Neck pad", "beam", [box(-.45, .45, -1.02, -.74, 14.51, 14.59)], "thick steel under the beam's top with the threads for the neck", "four screws up into the beam's top", "the floor hoist, until two of its screws are in", way=[(0, -.45, -.02), (0, 0, -.02)], cut=[*[bore((x, y, 14.51), Z, .08, 24) for x, y in NB], *[bore((x, y, 14.51), Z, .08, 12) for x, y in NS], rod((0, -.90, 14.50), Z, .1, .05)], mat="dark", carry="two-hand", apart=(0, -.42, .42))
bolt("pad", "beam", [(x, y, 14.51) for x, y in NS], Z, 12, 100, "holds the neck pad up", mirror="", way=0, apart=.10)
P[-1].apart = (0, -.42, .12)
# ---- 11..14 wedges, caps, back plate ----
add("CH-225", "Wedge", "wedges", [prism([(-1.05, 14.21), (-.82, 14.21), (-.82, 14.232), (-1.05, 14.257)], "x", .136, .164)], "pulls the beam hard down on the column", "driven through a tongue's slot; friction, then the back plate shuts it in", "its thin end in the slot", way=[(0, -.3, 0)], tool="mallet", mirror="x", mat="yellow", apart=(0, -.55, 0))
add("CH-226", "Rib cap", "caps", [box(1.41, 1.53, -.82, -.65, 14.62, 14.74), box(1.53, 1.67, -.82, -.60, 14.72, 14.74), box(1.435, 1.645, -.795, -.60, 14.74, 14.81), box(1.53, 1.645, -.60, -.56, 14.72, 14.74)], "shuts the fork over the beam and carries the back end of the band", "one screw through the fork's strap", "its weight on the beam", way=[(0, 0, .2)],
    cut=[box(1.43, 1.65, -.71, -.59, 14.77, 14.82), bore((1.47, -.65, 14.68), neg(Y), .07, 20), bore((1.435, -.77, 14.785), X, .21, 20), *[bore((1.59, y, 14.72), Z, .09, 16) for y in (-.685, -.615)], *[rod((1.59, y, 14.719), Z, .021, .0165) for y in (-.685, -.615)]], mirror="x", hands=True, mat="dark", apart=(.14, 0, .48))
bolt("strap", "caps", STRAP, neg(Y), 20, 120, "clamps fork, beam and cap together", apart=.4)
add("CH-227", "Beam back plate", "back", [box(0, 1.70, -1.10, -1.06, 14.18, 14.62)], "closes the beam into a box; the backpack rails and the shoulder bolts pull on it; the same plate either side, turned over", "six screws into webs and shoulder block", "the floor hoist, until two of its screws are in", way=[(0, -.3, 0)], mirror="x", carry="hoist",
    cut=[*[bore((x, -1.10, z), Y, .04, 26) for x, z in ROOT], *[bore((x, -1.10, z), Y, .04, 12) for x, z in BP], *[cbore((x, -1.087, z), Y, 12) for x, z in BP], *[bore((x, -1.10, 14.40), Y, .04, 20) for x in (.82, .94)]], apart=(.12, -.75, .30))
bolt("back", "back", [(x, -1.087, z) for x, z in BP], Y, 12, 50, "holds the back plate; head flush, so the rails lie flat", apart=.95)
# ---- 15, 21, 22 backpack rails ----
add("CH-231", "Rail channel", "rails", [box(.76, 1.00, -1.13, -1.10, 12.70, 14.65), box(.76, .785, -1.335, -1.10, 12.70, 14.65), box(.975, 1.00, -1.335, -1.10, 12.70, 14.65), box(.785, .975, -1.10, -1.04, 14.62, 14.65)], "one of the two uprights the backpack hangs from", "a hook over the beam; two screws into the beam, two into the header", "its hook on the beam's top", way=[(0, -.4, .06), (0, 0, .06)], mirror="x", carry="hoist",
    cut=[*[bore((x, -1.13, z), Y, .03, 20) for x in (.82, .94) for z in (12.82, 14.40)], *[bore((.76, -1.29, z), X, .24, 20) for z in (12.8225, 13.62, 14.34)]], apart=(.10, -.95, .0))
bolt("rail", "rails", [(x, -1.13, z) for x in (.82, .94) for z in (12.82, 14.40)], Y, 20, 60, "holds a rail to the spine", True, apart=1.45)
add("CH-232", "Rail block", "blocks", [box(.785, .975, -1.335, -1.25, 12.7525, 12.8925)], "solid steel inside the rail for the pads to pull on", "slides in from behind; one pin across", "a snug fit between the rail's sides", way=[(0, -.2, 0)], cut=[bore((.785, -1.29, 12.8225), X, .19, 20), *[bore((.88, -1.335, 12.8225+s*.0675*.83), Y, .085, 16) for s in (1, -1)]], at=[(0, 0, 0), (0, 0, .7975), (0, 0, 1.5175)], mirror="x", mat="dark", apart=(.10, -1.35, 0))
add("D-20240", "Rail pin", "blocks", [rod((1.00, -1.29, 12.8225), neg(X), .24, .01)], "holds a block in the rail", "driven across, flush both sides", "its own tight fit", way=[(.3, 0, 0)], at=[(0, 0, 0), (0, 0, .7975), (0, 0, 1.5175)], mirror="x", tool="mallet", mat="yellow", apart=(.45, -1.35, 0))
LOWP, UPP = [12.8225-.056, 12.8225+.056], [14.34-.056, 14.34+.056]
add("CH-233", "Rail cover", "pads", [box(.76, 1.00, -1.36, -1.335, 12.70, 14.66), box(.76, 1.00, -1.335, -1.10, 14.65, 14.66)], "closes the rail into a box, and its top with it", "one screw in the middle; the pads clamp the rest", "its middle screw", way=[(0, -.2, 0)], mirror="x", carry="two-hand", cut=[*[bore((.88, -1.36, z), Y, .025, 16) for z in [13.62-.056]+LOWP+UPP], box(.78, .98, -1.37, -1.33, 12.8375, 12.8575), box(.78, .98, -1.37, -1.33, 14.3075, 14.3275)], apart=(.10, -1.70, 0))
bolt("cover", "pads", [(.88, -1.36, 13.62-.056)], Y, 16, 50, "holds the cover while the pads go on", apart=1.95)
add("CH-234", "Pad key", "pads", [box(.78, .98, -1.375, -1.335, 12.8375, 12.8575)], "takes the backpack's weight off the screws", "a bar let into both cover and pad", "its slot in the cover", way=[(0, -.2, 0)], at=[(0, 0, 0), (0, 0, 1.47)], mirror="x", mat="steel", apart=(.10, -1.9, 0))
def pad(pn, name, z0, z1, zb, zk, sc):
    add(pn, name, "pads", [box(.76, 1.00, -1.46, -1.36, z0, z1-.06), box(.76, 1.00, -1.46, -1.42, z1-.06, z1)], "the backpack's hook drops behind its lip; two M24 threads take the backpack's bolts", "two screws through the cover into a rail block", "its key", way=[(0, -.2, 0)], mirror="x", mat="dark", carry="hand",
        cut=[*[bore((x, -1.46, zb), Y, .10, 24) for x in (.82, .94)], *[bore((.88, -1.46, z), Y, .10, 16) for z in sc], *[cbore((.88, -1.415, z), Y, 16) for z in sc], box(.78, .98, -1.375, -1.35, zk, zk+.02)], apart=(.10, -2.1, 0))
pad("CH-235", "Lower pad", 12.72, 12.98, 12.80, 12.8375, LOWP); pad("CH-236", "Upper pad", 14.15, 14.60, 14.35, 14.3075, UPP)
bolt("padscrew", "pads", [(.88, -1.415, z) for z in LOWP+UPP], Y, 16, 120, "clamps a pad to its rail block, head sunk below the face", apart=2.35)
# ---- 16..18 bands, brackets ----
BS = [(1.59, y) for y in (.615, .685)]; LS = [(1.53, .70), (1.53, .80)]
band = [box(1.41, 1.67, -.82, 1.11, 14.825, 14.85), box(1.41, 1.435, -.82, 1.11, 14.74, 14.85), box(1.645, 1.67, -.82, 1.11, 14.74, 14.85), box(1.41, 1.67, -.82, -.795, 14.74, 14.85), box(1.41, 1.67, 1.085, 1.11, 14.74, 14.85)]
bcut = [*[box(1.40, 1.44, *y, 14.77, 14.809) for y in ((.59, .71), (-.71, -.59))], box(1.47, 1.55, 1.00, 1.08, 14.82, 14.86), *[bore((1.41, y, 14.785), X, .26, 20) for y in (1.04, -.77)], *[bore((x, s*y, 14.825), Z, .025, 16) for x, y in BS for s in (1, -1)], *[bore((x, s*y, 14.825), Z, .025, 12) for x, y in LS for s in (1, -1)]]
for hand, f in (("R", lambda s: s), ("L", flipx)):
    s = 1 if hand == "R" else -1
    add(f"CH-241-{hand}", f"Top band, {'right' if s > 0 else 'left'}", "bands", [f(a) for a in band], "ties the front and rear rib at shoulder height; its slots face the cockpit, so each side has its own", "drops over the rib head and the rib cap; one pin across at each end", "the two blocks inside it", way=[(0, 0, .3)], cut=[f(a) for a in bcut], carry="crane", apart=(s*.14, 0, .85))
add("CH-242", "Top lug", "bands", [box(1.41, 1.49, .66, .84, 14.85, 15.12), box(1.49, 1.57, .66, .84, 14.85, 14.866)], "the chest's top bolts to these from the side", "two screws down through its foot into the band", "stands on the band", way=[(0, 0, .2)], cut=[*[bore((x, y, 14.866), neg(Z), .016, 12) for x, y in LS], bore((1.41, .75, 15.08), X, .08, 16)], mirror="xy", mat="dark", apart=(.14, 0, 1.12))
bolt("lug", "bands", [(x, y, 14.866) for x, y in LS], neg(Z), 12, 40, "holds a lug by its foot", mirror="xy"); P[-1].apart = (.14, 0, 1.40)
add("D-20260", "Band pin", "bandpins", [rod((1.41, -.77, 14.785), X, .26, .01)], "locks band and rib cap together", "driven across, flush both sides", "its own tight fit", way=[(-.3, 0, 0)], mirror="x", tool="mallet", mat="yellow", apart=(-.20, 0, .85))
add("CH-243", "Lifting bracket", "brackets", [box(1.04, 1.41, .56, .74, 14.76, 14.90), box(1.41, 1.64, .59, .71, 14.77, 14.808)], "carries a lifting post; the whole chest hangs from four of these", "its tongue goes through the band's slot; two screws up through it", "the hoist's strap, then the slot, once the tongue is in", way=[(-.30, 0, 0)], cut=[bore((1.15, .65, 14.76), Z, .14, 36), rod((1.15, .65, 14.86), Z, .041, .0185), *[bore((x, y, 14.77), Z, .04, 16) for x, y in BS]], mirror="xy", carry="hoist", apart=(-.28, 0, .85))
add("CH-244", "Band floor", "floors", [box(1.435, 1.645, -.60, .912, 14.74, 14.765)], "closes the band from below; the brackets' tongues slide in over it", "shut in by the band; the front bracket's screws go up through it", "lies on a ledge at each end, the rib cap's and the top of the front post, and can't slide: a block stands at either end", way=[(0, 0, .3)], cut=[bore((x, y, 14.74), Z, .025, 16) for x, y in BS], mirror="x", carry="crane", apart=(.14, 0, .66))
bolt("bracket", "brackets", [(x, y, 14.74) for x, y in BS], Z, 16, 100, "holds a bracket's tongue in the band", mirror="xy"); P[-1].apart = (.14, 0, .40)
# ---- 19, 20 front rail ----
RS = [(1.44, 1.04), (1.51, 1.10)]
r = add("CH-251", "Front rail half", "railbuild", [box(.15, 1.41, .96, 1.12, 14.96, 15.12), box(1.41, 1.555, .96, 1.12, 14.98, 15.10), box(-.15, .15, .96, 1.12, 15.04, 15.12)], "ties the front ribs together over the cockpit's way in; the chest front hooks over it", "half lap in the middle, two screws; the same bar both sides, one turned over; its end is 40 thinner, for the riser's jaws", "lies balanced on its own floor stand, top 0.85 up", way=[(.35, 0, 0)], carry="hoist",
    cut=[box(.558, .722, 1.05, 1.13, 14.95, 15.13), bore((.64, .96, 15.04), Y, .16, 24), *[bore((x, 1.04, 14.96), Z, .16, 16) for x in (-.09, .09)], *[rod((x, 1.04, z), Z, .021, .013) for x in (-.09, .09) for z in (14.959, 15.10)], *[bore((x, y, 14.98), Z, .12, 16) for x, y in RS], *[rod((x, y, z), Z, .031, .013) for x, y in RS for z in (14.979, 15.07)]], apart=(.10, .10, 1.0))
def over(s): return Shape((s.lo[0], s.lo[1], 30.08-s.hi[2]), (s.hi[0], s.hi[1], 30.08-s.lo[2]), lambda p: s.depth((p[0], p[1], 30.08-p[2])), [("soft", [(x, y, 30.08-z) for x, y, z in f[1]]) if f[0] == "soft" else [(x, y, 30.08-z) for x, y, z in f] for f in s.faces])
r.apart = (.12, .10, 1.0); r2 = copy.copy(r); r2.add, r2.cut = [over(a) for a in r.add], [over(a) for a in r.cut]; r.placed = [Placed(r, (0, 0, 0)), Placed(r2, (0, 0, 0), (-1, 1, 1))]      # the second is the same bar turned over; its shapes are turned, not its place, so it still moves up and down the right way
bolt("lap", "railbuild", [(.09, 1.04, 15.10)], neg(Z), 16, 120, "clamps the half lap, from above, head sunk"); P[-1].apart = (0, .10, 1.35)
add("CH-252", "Rail riser", "railbuild", [box(1.41, 1.58, .96, 1.12, 14.85, 14.98), box(1.555, 1.58, .96, 1.12, 14.98, 15.10), box(1.41, 1.58, .96, 1.12, 15.10, 15.12), box(1.47, 1.55, 1.00, 1.08, 14.757, 14.85)], "lifts the rail clear of the cockpit; its tongue goes down into the band",
    "a clasp: its two jaws slide over the rail's thinner end until it stops; two screws down through the rail into its foot", "its upper jaw, which lies on the rail: it hangs there by itself, its weight right under the jaw", way=[(.18, 0, 0)], cut=[*[bore((x, y, 14.94), Z, .04, 16) for x, y in RS], *[rod((x, y, 15.099), Z, .022, .0135) for x, y in RS], bore((1.47, 1.04, 14.785), X, .08, 20)], mirror="x", hands=True, mat="dark", apart=(.34, .10, 1.0))
bolt("riser", "railbuild", [(x, y, 15.07) for x, y in RS], neg(Z), 16, 120, "holds a riser on the rail, from above, head sunk in the rail"); P[-1].apart = (.34, .10, 1.35)
add("D-20260@rail", "Band pin", "railland", [rod((1.41, 1.04, 14.785), X, .26, .01)], "one pin through band, rib head and riser", "driven across, flush both sides", "its own tight fit", way=[(-.3, 0, 0)], mirror="x", tool="mallet", mat="yellow", apart=(-.20, .10, .72))
# ---- 23 lifting posts ----
add("CH-261", "Lifting post", "posts", [rod((1.15, .65, 14.90), Z, .525, .08), rod((1.15, .65, 15.425), Z, .005, .08, r2=.075), rod((1.15, .65, 14.90), neg(Z), .20, .018)], "the crane lands on it", "its stem screws down through the bracket; a nut underneath", "the smooth top of the bracket's hole, 40 mm deep; then its thread, which you wind down", way=[(0, 0, .3)], cut=[bore((1.15-.018, .65, 14.715), X, .036, 6)], mirror="xy", mat="steel", carry="crane", apart=(-.28, 0, 1.15))
add("W-36", "M36 washer", "posts", washer((1.15, .65, 14.76), Z, 36), "spreads the nut's load", "clamped by the nut", "the nut", way=[(0, 0, -.1)], mirror="xy", mat="steel", carry="pocket", apart=(-.28, 0, .68))
add("CH-262", "Slotted nut", "posts", [rod((1.15, .65, 14.754), neg(Z), .029, .0275, .018, m=6)], "stops the post unscrewing or pulling out", "M36 thread", "its thread", way=[(0, 0, -.1)], mirror="xy", tool="torque wrench", mat="yellow", carry="pocket", apart=(-.28, 0, .60))
add("P-06070", "Split pin", "posts", [rod((1.115, .65, 14.715), X, .07, .003, m=8)], "the nut can't come loose under a hanging chest", "pushed through nut slot and stem, ends bent back", "its spring", way=[(-.12, 0, 0)], mirror="xy", mat="steel", carry="pocket", apart=(-.36, 0, .52))
# ---- 24..26 covers ----
CV = [(cx(z)+.12, y, z) for z, y in ((13.03, .9025), (13.40, 1.0975))]
q = add("CH-271", "Rib cover", "ribcovers", [lean(12.98, 13.45, .11, .13)], "closes a lower rib into a box", "two screws, corner to corner, heads sunk", "the first screw", way=[(.2, 0, 0)], cut=[a for p in CV for a in (bore((p[0]+.02, p[1], p[2]), neg(X), .05, 10), cbore(p, neg(X), 10, .03))], turned=True, apart=(.38, 0, -.17))
for i, p in enumerate(CV): add(f"H-10040@rib{i+1}", "M10 × 40 screw", "ribcovers", screw(p, neg(X), 10, .04), "holds a rib cover", "M10 thread", "its thread", way=[(.1, 0, 0)], turned=True, tool="torque wrench", mat="yellow", carry="pocket", apart=(.55, 0, -.17))
CP = [(0, -1.10, z) for z in (13.435, 13.815)]
q = add("CH-272", "Column plate", "lids", [box(-.13, .13, -1.10, -1.075, 12.95, 14.18)], "closes the column, one in front and one behind", "two screws into the rungs", "the first screw", way=[(0, -.2, 0)], cut=[bore(p, Y, .025, 10) for p in CP], carry="two-hand", apart=(0, -.75, 0))
q.placed = [Placed(q, (0, 0, 0)), Placed(q, (0, -1.92, 0), (1, -1, 1))]
for i, p in enumerate(CP):
    q = add(f"H-10040@plate{i+1}", "M10 × 40 screw", "lids", screw(p, Y, 10, .04), "holds a column plate", "M10 thread", "its thread", way=[(0, -.1, 0)], tool="torque wrench", mat="yellow", carry="pocket", apart=(0, -.95, 0)); q.placed = [Placed(q, (0, 0, 0)), Placed(q, (0, -1.92, 0), (1, -1, 1))]
LD = [(.45, -1.0875, 12.94), (1.15, -.8325, 12.94)]
add("CH-273", "Header lid", "lids", [box(.25, 1.32, -1.10, -.82, 12.93, 12.95)], "closes the header over its bolts and cables", "two screws, corner to corner, heads sunk", "its weight", way=[(.03, 0, .2), (.03, 0, 0)], cut=[a for p in LD for a in (bore((p[0], p[1], 12.95), neg(Z), .03, 10), cbore(p, neg(Z), 10, .03))], mirror="x", apart=(.30, -.35, .05))
for p in P:
    if p.pn in ("CH-202", "CH-273"): HEADER(p)
    if p.pn == "CH-202": p.cut += [rod((x, y, 12.895), Z, .04, .005, m=10) for x, y, _ in LD]
bolt("lid", "lids", LD, neg(Z), 10, 40, "holds a header lid"); HEADER(P[-1]); P[-1].apart = (.30, -.35, .20)
# ---- 27 to 29 front ties; whole.py's sling() tries their way in on the crane ----
def flat(t0, t1): return bar(T(t0), T(t1), .12, .07, Y)
def flush(t): p = T(t); return [bore((p[0], 1.05, p[2]), Y, .07, 24), cbore((p[0], 1.094, p[2]), neg(Y), 24, .03)]
add("CH-281", "Lower tie bar", "tiebuild", [flat(-.05, 1.10), rod(T(1.10), U, .12, .018)], "lower half of a front tie; its stud has an ordinary thread", "screws into the turnbuckle", "the bench", cut=flush(0), mirror="x", apart=(.05, .45, -.15))
add("N-36", "M36 nut", "tiebuild", [rod(T(1.101), U, .029, .031, .0181, m=6)], "jams against the turnbuckle so it stays put", "M36 thread", "its thread", mirror="x", tool="torque wrench", mat="steel", carry="pocket", apart=(.03, .45, -.04))
add("CH-283", "Turnbuckle", "tiebuild", [rod(T(1.13), U, .23, .035, .018)], "turning it pulls both bars together and squares the frame; a window shows both threads", "right-hand thread below, left-hand above", "the two studs", cut=[bar(T(1.19), T(1.30), .10, .022, Y)], mirror="x", mat="yellow", apart=(0, .45, .10))
add("CH-284", "Left-hand lock nut", "tiebuild", [rod(T(1.361), U, .027, .0275, .018, m=6)], "the same at the upper end; a groove round it marks the left-hand thread", "M36 left-hand thread", "its thread", mirror="x", tool="torque wrench", mat="copper", carry="pocket", apart=(-.03, .45, .23))
add("CH-282", "Upper tie bar", "tiebuild", [flat(1.39, TOP+.05), rod(T(1.27), U, .12, .018)], "upper half; its stud has a left-hand thread, marked by a groove", "screws into the turnbuckle", "the bench", cut=flush(TOP), mirror="x", apart=(-.05, .45, .35))
bolt("tie", "ties", [(T(t)[0], 1.094, T(t)[2]) for t in (0, TOP)], neg(Y), 24, 100, "holds a tie's end, head sunk level with the tie", apart=.75)

BOLT = "bolts"
PAGES = [
 Page("feet", "Rib feet", "hoist, then mallet", "lift down", "Stand the rib feet on the base first.", "Four blocks stand in a square round you; each pin's nose pulls its foot down with a last thud."),
 Page("header", "Spine header", "crane, then bolts", "lift down", "Bolt the spine header down first.", "A low bridge joins the rear pair. Its two round holes face the backpack."),
 Page("lower", "Leaning ribs", "slide", "lift down", "Fit the leaning ribs first.", "Four open channels lean out like a claw."),
 Page("knees", "Knees", "hoist, then bolts", "lift down", "Bolt the knees on first.", "The ribs bend and point straight up, at chest height."),
 Page("forks", "Rear forks", "crane", "lift down", "Pin the rear forks on first.", "The rear ribs are taller than you, each with an open step at the back."),
 Page("foot", "Spine foot", "bolts, set in by crane", "lift down", "Bolt the spine foot in first.", "One block closes the gap in the header. You can see through it, both ways and up."),
 Page("column", "Spine column", "hoist, then bolts", "lift down", "Bolt the spine column up first.", "The right side first, then rungs and head screwed onto it, the head let down from above; the left side shuts the ladder. It ends in two tongues.", waits=["foot"]),
 Page("beam", "Shoulder beam", "pins, parts by hoist", "floor", "Build the shoulder beam first.", "Two solid ends and the neck pad fill the long trough; webs go between.", waits=[], up=(0, -1, 0)),
 Page("land", "The beam comes over", "crane", "lift down", "Lower the shoulder beam on first.", "The crane turns the beam upright in its two straps, open back to the rear. 3.4 m of it comes down over you; three seats take it at once.", waits=["beam", "column", "forks"], kind="move", extra=70, up=(0, 0, 1)),
 Page("wedges", "Wedges", "mallet", "lift down", "Drive the two wedges in first.", "Through the beam's open back: each blow closes the last gap on the column."),
 Page("caps", "Rib caps", BOLT, "lift down", "Bolt the rib caps on first.", "The forks shut over the beam. The back half stands by itself."),
 Page("front", "Front ribs", "crane, then slide", "lift down", "Stand the front ribs up first.", "Two square posts slide down over the front knees.", waits=["knees"]),
 Page("back", "Beam back", "bolts, hung by hoist", "lift down", "Screw the beam's back plates on first.", "The beam becomes a closed box; the wedges are shut in.", waits=["wedges"]),
 Page("rails", "Backpack rails", "hoist, hang on", "lift down", "Hang the backpack rails first.", "Each rail hangs from its own hook while you bolt it, top and bottom."),
 Page("floors", "Band floors", "crane, set down", "lift down", "Lay both band floors from rib to rib first.", "A flat bar a side bridges front rib and back rib; a block at each end keeps it there.", waits=["caps", "front"]),
 Page("bands", "Top bands", "bolts, bands by crane", "floor", "Screw the lugs to the top bands first.", "The two floor stands are free again. Two lugs stand on each band, screwed down by their feet.", waits=["land"], up=(0, 0, 1)),
 Page("bandpins", "Bands on", "crane", "lift down", "Lower the top bands on first.", "They come down over the two floors. Front and back become one frame. One pin locks each rear end.", waits=["bands", "floors"], extra=60),
 Page("cable", "Cable line", "pull", "lift down", "Pull the cable line through first.", "Feed a line in at a power hole and pull it out on top of the beam, where the neck will stand.", waits=["back"], kind="test", extra=25),
 Page("brackets", "Lifting brackets", "bolts, hung by hoist", "lift down", "Bolt the lifting brackets in first.", "Four short arms reach in, just wide of the cockpit's way.", waits=["cable", "bandpins"]),
 Page("railbuild", "Front rail", "hoist, push together", "floor", "Join the front rail first.", "Two equal bars, one turned over, make one long rail. A dark clasp slides over each end and hangs there; its screws go in from above.", waits=["bandpins"], up=(0, 0, 1)),
 Page("railland", "Rail on", "crane", "lift down", "Lower the front rail on first.", "Both tongues drop in together. The gateway for the cockpit stands: 2.7 m to the rail.", waits=["railbuild", "bandpins", "brackets"], extra=60),
 Page("ribcovers", "Rib covers", BOLT, "lift down", "Screw the rib covers on first.", "The open ribs close.", waits=["knees"]),
 Page("blocks", "Rail blocks", "mallet", "lift down", "Pin the rail blocks in first.", "Six blocks vanish into the open rails.", waits=["rails"]),
 Page("pads", "Backpack pads", "hoist, then bolts", "lift down", "Bolt the backpack pads on first.", "Four dark pads with a lip: you could hang something heavy there.", waits=["blocks", "brackets"]),
 Page("posts", "Lifting posts", "crane, then wind", "lift down", "Screw the lifting posts in first.", "Each bright post stands in its bracket's smooth collar, the crane lets go, and you wind it down until it sits. They are the highest thing in the frame.", waits=["brackets"]),
 Page("lids", "Spine covers", BOLT, "lift down", "Close the spine first.", "The column and header close. The skeleton is one clean shape."),
 Page("tiebuild", "Front ties", "screw in", "bench", "Put the front ties together first.", "Two ties, one at a time. Turn the middle: both bars creep in at once.", waits=[]),
 Page("ties", "Ties on", "hoist, then bolts", "lift down", "Bolt the front ties first.", "2.6 m of tie hangs from one strap, just above its middle, and leans where you push it. In at both notches, a bolt at each end, and the hoist lets go.", waits=["tiebuild", "railland"], kind="move", extra=110),
 Page("wind", "Wind the ties", "wind", "lift down", "Wind both front ties tight first.", "Turn each turnbuckle until it stops, then jam its two nuts. The frame is square and the way in is shut.", kind="move", extra=30),
]
IDS = [p.id for p in PAGES]
def later(pid): return {p.pn for p in P if IDS.index(p.page) > IDS.index(pid)}
def mine(*pages): return [p.pn for p in P if p.page in pages]
fixed = []
for s in (1, -1):
    m = (lambda a: a) if s > 0 else flipx
    for y in (1.00, -.71): fixed += [m(box(1.02, 1.28, y-.11, y+.11, 12.30, 12.45)), m(drilled(box(1.06, 1.16, y-.04, y+.04, 12.45, 12.55), bore((1.11, y-.04, 12.50), Y, .08, 40)))]
    fixed += [m(drilled(box(1.08, 1.32, -1.10, -.82, 12.45, 12.70), bore((1.11, -1.10, 12.50), Y, .28, 42), *[bore((x, -.96, 12.62), Z, .081, 24) for x in (1.13, 1.27)])), *[m(rod((1.20, y, 12.70), Z, .06, .02)) for y in (-1.03, -.89)], m(box(.70, 1.02, -.60, 1.25, 12.36, 12.40)), m(box(1.02, 1.28, .89, 1.25, 12.36, 12.40))]
fixed.append(box(-.56, .56, -1.10, .72, 12.45, 12.47))
R = (lambda n: [p for p in P if p.pn == n][0])
for p in P:                                            # holes for the shoulder sockets' two locating pins, driven in from behind
    if p.pn in ("CH-222", "CH-227"): p.cut += [bore((1.615, -1.10, z), Y, .30, 40) for z in (14.34, 14.46)]
kit.ways(P, {**{k: [tuple(.2*a for a in U)] for k in ("N-36", "CH-283", "CH-284", "CH-282")}, 'H-16050@rib': [(0, -0.1, 0)], 'H-12100@pad': [(0, 0, -0.15)]})
STANDS_UP, STANDS_X = .85, .787                        # the two floor stands: tops, 0.20 along the rail and 0.70 across, and how far their middles stand from the robot's middle, right under a rail half's weight, so the first half lies still before its other half comes. Straps go outside them, at 1.0, or either side of one, at 0.595 and 0.979. How high: the beam lies on them on its front, open back up, and then the rail. Higher, and the hoist's own mast hides its hook; the beam's top up, and no hook gets to the neck pad (chest_machines.py hoist)
P += kit.plugs(P)
SUB = Sub("skeleton", "Skeleton", (201, 299), (-1.72, 1.72, -1.48, 1.14, 12.44, 15.44), PAGES, P, fixed=fixed, view=(215, 22),
    moves=[("Beam lands", mine("beam"), lambda t: (0, 0, .5*(1-t)), later("land")), ("Bands on", mine("bands"), lambda t: (0, 0, .4*(1-t)), later("bandpins") | set(mine("bandpins"))), ("Rail on", mine("railbuild"), lambda t: (0, 0, .4*(1-t)), later("railland") | set(mine("railland")))])

STAGES = [("Feet and header", "header"), ("Knees", "knees"), ("Forks, spine, beam", "wedges"), ("Front ribs, rails", "rails"), ("Bands and front rail", "railland"), ("Closed, posts in", "lids")]
def grows(path):
    """Six stages side by side with a person on the deck level for scale."""
    sys.path[:0] = [os.path.join(kit.HERE, "..", "..", "images"), os.path.join(kit.HERE, "..")]
    import ch01_guides as G, chest_pictures as C
    from PIL import Image
    w, h = 640, 620; sheet = Image.new("RGB", (w*3, h*2), C.BG)
    for i, (t, last) in enumerate(STAGES):
        on = [q for p in P if IDS.index(p.page) <= IDS.index(last) and p.page != "tiebuild" and not (p.page in ("bands", "railbuild", "beam") and IDS.index({"bands": "bandpins", "railbuild": "railland", "beam": "land"}[p.page]) > IDS.index(last)) for q in p.placed]
        k, at = 1.0, (0, 0, 13.7); mv = lambda pts: [tuple(a-b for a, b in zip(v, at)) for v in pts]
        fs = [f for q in on for f in q.faces((0, 0, 0), 1, at)]+[(mv(f[0]), *f[1:]) for f in C.box(-2.0, 2.0, -1.7, 2.2, 12.33, 12.36, C.PLATE)+C.box(-1.02, 1.02, -.60, 1.25, 12.36, 12.40, C.FRAME)+C.person(-.35, .25, 12.40, 200)]
        g = C.Panel(w, h, C.BG); g.draw(fs, G.View(35, 20, 128, (w/2, h/2+34), (0, 0, 0))); g.say(18, 14, f"{i+1}  {t}", 24, bold=True); sheet.paste(g.im.resize((w, h), Image.LANCZOS), (w*(i % 3), h*(i//3)))
    sheet.save(path, quality=88)
def pictures():
    """Apart in three parts, so every name can be read."""
    from PIL import Image
    A, B = {"feet", "header", "lower", "knees", "forks", "front", "foot", "column", "ribcovers", "lids"}, {"beam", "wedges", "caps", "back", "rails", "blocks", "pads"}; ims = []
    for t, on, v in (("Skeleton 1: ribs and spine", lambda p: p.page in A, (14, 24)), ("Skeleton 2: shoulder beam and backpack rails, from behind", lambda p: p.page in B, (215, 20)), ("Skeleton 3: bands, front rail, lifting posts, ties", lambda p: p.page not in A | B, (35, 22))):
        f = os.path.join(kit.HERE, "skeleton-apart.jpg"); kit.draw(SUB, f, only={p.pn for p in P if on(p)}, title=t, view=v, size=(1536, 1000)); ims.append(Image.open(f).copy())
    out = Image.new("RGB", (1536, 3000)); [out.paste(im, (0, 1000*i)) for i, im in enumerate(ims)]; out.save(f, quality=86)
if __name__ == "__main__":
    if "grows" in sys.argv: grows(os.path.join(kit.HERE, "skeleton-grows.jpg"))
    try: kit.main(SUB)
    finally: "draw" in sys.argv and pictures()
