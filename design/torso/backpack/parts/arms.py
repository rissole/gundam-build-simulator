"""The backpack's two swing arms: a bolted box beam, two cheeks with cups and hinged caps for the engine's axles, an upright, a bushed sleeve on a hinge post and the beam hook. Page: arms.md.

Robot axes; the right arm is written, mirror "x" makes the left. What lies tilted with the booster is written in booster axes (P, Q, A) and turned by `add(..., b=True)`.
`python3 arms.py` checks (own checks first: outline, hanging, swing, engine, caps, swivel, beam, then every real piece of a right and a left engine on its way down; about five minutes), `draw` also draws, `strength` prints the hand calculation.
"""
import heapq, itertools, math, os, sys
import kit
from kit import Page, Piece, Placed, Sub, box, hexa, prism, rod, turned

X, Y, Z, O = (1, 0, 0), (0, 1, 0), (0, 0, 1), (0, 0, 0)
neg = lambda v: tuple(-a for a in v)
HX, HY = 2.45, -1.62                                             # hinge line
RB, MID = kit.BOOSTER[1]; IDENT = (kit.I3, O)
bv = lambda v: kit._mv(RB, v)                                    # a direction in booster axes, in robot axes
cs = lambda a: (math.cos(math.radians(a)), math.sin(math.radians(a)))
P, D = [], {}
def add(pn, name, page, shapes, job, joint, holds, way=(), cut=(), at=(O,), apart=None, b=False, mirror="x", spin=None, **k):
    """b: shapes, holes, ways and places are in booster axes. spin: 'half' also puts one half a turn round the booster's own line (the inner cup), 'flip' one mirrored to the inner side."""
    conv = (lambda s: kit.on_booster(s, 1)) if b else (lambda s: s); v = bv if b else tuple
    p = Piece(pn, name, page, conv(list(shapes)), job, joint, holds, [v(w) for w in way], conv(list(cut)), [v(o) for o in at], "", apart=v(apart) if apart else None, **k)
    p.size = sorted((max(g.hi[i] for g in shapes)-min(g.lo[i] for g in shapes) for i in range(3)), reverse=True)
    more = []
    if spin == "half": more = [q.moved(turned(MID, bv(Z), 180)) for q in p.placed]
    if spin == "flip":
        M = kit._mm(kit._mm(RB, ((-1, 0, 0), (0, 1, 0), (0, 0, 1))), tuple(zip(*RB))); o = kit._mv(M, MID); more = [q.moved((M, tuple(a-c for a, c in zip(MID, o)))) for q in p.placed]
    p.placed += more
    if mirror: M = ((-1, 0, 0), (0, 1, 0), (0, 0, 1)); p.placed += [q.moved((M, O)) for q in p.placed]
    P.append(p); D[pn] = p; return p
def screw(o, d, n, dia, head=True): return [rod(o, d, n, dia/2, m=12)]+([rod(o, neg(d), dia, dia*.75, m=14)] if head else [])
def bore(o, d, n, r): return rod(o, d, n, r+.0003, m=14)
def sunk(o, d, n, dia): return [bore(o, d, n, dia/2), rod(o, neg(d), dia+.01, dia*.75+.001, m=14)]
def ray(poly, a):
    """How far a ray at angle a goes before it leaves an outline seen from the axle."""
    c, s = cs(a); best = 0
    for (x0, y0), (x1, y1) in zip(poly, poly[1:]+poly[:1]):
        ex, ey = x1-x0, y1-y0; d = c*ey-s*ex
        if abs(d) < 1e-9: continue
        t, u = (x0*ey-y0*ex)/d, (x0*s-y0*c)/d
        if t > 0 and -1e-6 <= u <= 1+1e-6: best = max(best, t)
    return best
def shoe(p0, p1, poly, a0, a1, r=.155, step=10):
    """A block round the axle: bored r, outside the outline poly (Q, A), from angle a0 to a1 (0 is forward, 90 up)."""
    A = sorted({a0, a1, *[a for a in range(0, 361, step) if a0 < a < a1], *[round(math.degrees(math.atan2(y, x)) % 360, 3) for x, y in poly if a0 < math.degrees(math.atan2(y, x)) % 360 < a1]}); out = []
    for u, v in zip(A, A[1:]):
        g = prism([(cs(u)[0]*r, cs(u)[1]*r), (cs(u)[0]*ray(poly, u+1e-4), cs(u)[1]*ray(poly, u+1e-4)), (cs(v)[0]*ray(poly, v-1e-4), cs(v)[1]*ray(poly, v-1e-4)), (cs(v)[0]*r, cs(v)[1]*r)], "x", p0, p1); g.faces = [("soft", f) for f in g.faces]; out.append(g)
    return out

# ==== front beam: a closed box of four plates, 90 deep: its rear face at Q .510 lets the engine's armour rings (radius .50) past on their way down ====
BR, BF, BT = .510, .600, .016; BM, BI, BJ = (BR+BF)/2, BR+BT, BF-BT      # rear face, front face, web; middle, and the inside between the webs
web = add("BP-379", "Beam web", "box", [box(-.70, .70, BR, BI, -.28, .04)], "one of the two tall sides of the front beam: carries the inner half of the booster across to the outer end", "slots over the flanges' tabs; screws and dowels hold it", "the tabs", way=[(0, -.2, 0)], at=[O, (0, BJ-BR, 0)], b=True, carry="crane", mat="dark", apart=(0, -.22, 0))
TABS = [s*(.0575+.115*i) for i in range(6) for s in (1, -1)]     # twelve a side: the engine twists the box, and the tabs carry that from plate to plate
flange = add("BP-380", "Beam flange", "box", [box(-.70, .70, BI, BJ, -.28, -.264), *[box(p-.025, p+.025, *q, -.28, -.264) for p in TABS for q in ((BR+.002, BI), (BJ, BF-.002))]], "top and bottom of the front beam: turn two webs into a closed box, which can't twist", "tabs in the webs' slots", "its tabs", way=[(0, .2, 0)], at=[O, (0, 0, .304)], b=True, carry="two-hand", apart=(0, 0, -.18))
web.cut += kit.on_booster([box(p-.0255, p+.0255, BR-.001, BI+.0005, a, a+.017) for p in TABS for a in (-.2805, .0235)], 1)
dia = add("BP-381", "Beam diaphragm", "box", [box(.205, .235, BI+.0005, BJ-.0005, -.2635, .0235)], "keeps the box square and gives both webs a thread", "two screws from each web", "stands between the flanges", way=[(0, .2, 0)], at=[O, (-.44, 0, 0)], b=True, mat="dark")
SA = (-.21, -.03)
s12 = add("H-12025", "Screw M12×25", "boxscrews", screw((.22, BR+.012, SA[0]), Y, .025, .012), "holds a web to a diaphragm, head sunk", "thread in the diaphragm, 21 mm deep", "its thread", way=[(0, -.15, 0)], at=[(p, 0, a) for p in (0, -.44) for a in (0, SA[1]-SA[0])], b=True, carry="pocket", tool="torque wrench", mat="yellow")
def rear_front(p):                                               # the same screws again from the front web
    T = turned(kit.to_robot((0, BM, 0)), bv(Z), 180); p.placed = [q for r in (p.placed[:len(p.placed)//2],) for q in r+[g.moved(T) for g in r]]; p.placed += [q.moved((((-1, 0, 0), (0, 1, 0), (0, 0, 1)), O)) for q in p.placed]
rear_front(s12)
H12 = [((p, q, a), d) for p in (-.22, .22) for a in SA for q, d in ((BR+.012, Y), (BF-.012, neg(Y)))]
for o, d in H12: web.cut += kit.on_booster(sunk((o[0], BR+.012, o[2]), Y, .025, .012), 1); dia.cut += kit.on_booster([bore((.22, o[1], o[2]), d, .028, .006)], 1)
# the front web is the rear one turned half round, so its sunk holes face out
T = turned(kit.to_robot((0, BM, -.12)), bv(Z), 180); web.placed = [web.placed[0], web.placed[0].moved(T)]; web.placed += [q.moved((((-1, 0, 0), (0, 1, 0), (0, 0, 1)), O)) for q in web.placed]

# ==== corner blocks and dowels ====
PIN = [(p, a) for p in (.57, .67) for a in (-.23, -.01)]
STEM = [box(2.606, 2.70, -1.81, -1.585, 13.70, 13.98), box(2.606, 2.70, -1.71, -1.585, 13.06, 13.70), box(2.606, 2.70, -1.81, -1.77, 13.06, 13.70), box(2.64, 2.666, -1.77, -1.71, 13.06, 13.70)]
brick = lambda s: [box(*sorted((s*.70, s*.86)), .48, .60, -.28, .04), box(*sorted((s*.54, s*.70)), BI+.001, BJ-.001, -.2635, .0235)]
shoulder = add("BP-371", "Shoulder block", "corners", STEM, "the arm's elbow: beam, outer cheek and upright all meet in this one forging", "its tongue in the beam's end, four dowels right through; its stem between the upright's plates", "its tongue in the box", way=[bv((.25, 0, 0))], carry="crane", mat="steel", made="forged steel, 600 MPa grade")
extra = kit.on_booster(brick(1), 1); shoulder.add += extra
for q in range(len(shoulder.placed)): shoulder.placed[q] = Placed(shoulder, O, kit.I3 if q == 0 else ((-1, 0, 0), (0, 1, 0), (0, 0, 1)))
shoulder.size = [.80, .33, .24]
inner = add("BP-382", "Inner corner", "corners", brick(-1), "closes the beam's inner end and takes the inner cheek's screws", "its tongue in the beam's end, four dowels right through", "its tongue in the box", way=[(-.25, 0, 0)], b=True, carry="two-hand", mat="steel")
add("D-24090", "Dowel 24×90", "corners", [rod((.57, BF, -.23), neg(Y), BF-BR, .012, m=14)], "carries the beam's bending and twist into a corner block", "driven through both webs and the tongue, flush", "its nose in the hole", way=[(0, .18, 0)], at=[(s-.57, 0, a+.23) for p, a in PIN for s in (p, -p)], b=True, carry="pocket", tool="mallet", mat="yellow", made="hardened steel")
for p, a in PIN:
    hole = lambda s: kit.on_booster([bore((s*p, .47, a), Y, .14, .012)], 1); shoulder.cut += hole(1); inner.cut += hole(-1); web.cut += hole(1)+hole(-1)

# ==== cheeks ====
CH = [(q, a) for q in (.51, .57) for a in (-.24, 0)]             # screws into the corner blocks
CU = [(q, a) for q in (-.17, .17) for a in (-.255, -.11)]        # screws into the cups
M12 = [(.24*cs(22.5+45*i)[0], .24*cs(22.5+45*i)[1]) for i in (0, 3, 4, 5, 6, 7)]      # the two at the top have no metal: the engine comes down there
low = [(.20, 0), (-.20, 0), (-.20, -.28), (.20, -.28)]
disc = [(.27*cs(a)[0], .27*cs(a)[1]) for a in range(0, 360, 10)]
horn = [(.155, 0), (.27, 0), (.249, .104), (.19, .19), (.155, .19)]
outer = add("BP-383", "Outer cheek", "cheeks", [*shoe(.86, .90, disc, 180, 360), prism(horn, "x", .86, .90), prism([(-q, a) for q, a in horn], "x", .86, .90), box(.86, .90, -.20, .20, -.28, -.20), box(.86, .90, .20, .60, -.28, 0), box(.86, .90, .235, .60, 0, .04)], "carries the outer cup; its round end is the flange the swivel drive is bolted to", "four screws into the shoulder block", "the hoist, until its four screws are in", way=[(.2, 0, 0)], b=True, carry="crane")
stop = [(.095, 0), (.155, 0), (.13, -.084), (.118, -.10), (.095, -.10)]
incheek = add("BP-384", "Inner cheek", "cheeks", [*shoe(-.90, -.86, low, 180, 360), box(-.90, -.86, .155, .20, 0, .04), box(-.90, -.86, .20, .60, -.28, .04), box(-.90, -.86, -.20, -.155, 0, .08), box(-.90, -.86, -.43, -.20, -.14, .08), prism(stop, "x", -.90, -.872), prism([(-q, a) for q, a in stop], "x", -.90, -.872)],
              "carries the inner cup and the hook arm; two shelves in its bore stop the engine from sliding inward", "four screws into the inner corner", "the hoist, until its four screws are in", way=[(-.2, 0, 0)], b=True, carry="crane")
add("H-20060", "Screw M20×60", "cheeks", screw((.88, *CH[0]), neg(X), .06, .02), "holds a cheek to its corner block, head sunk", "thread in the block, 40 mm deep", "its thread", way=[(.15, 0, 0)], at=[(0, q-CH[0][0], a-CH[0][1]) for q, a in CH], b=True, spin="flip", carry="pocket", tool="torque wrench", mat="yellow")
for s, c, b_ in ((1, outer, shoulder), (-1, incheek, inner)):
    c.cut += kit.on_booster([g for q, a in CU for g in sunk((s*.884, q, a), (-s, 0, 0), .06, .016)]+[g for q, a in CH for g in sunk((s*.88, q, a), (-s, 0, 0), .06, .02)], 1); b_.cut += kit.on_booster([bore((s*.88, q, a), (-s, 0, 0), .062, .01) for q, a in CH], 1)
outer.cut += kit.on_booster([bore((.85, q, a), X, .06, .006) for q, a in M12], 1)

# ==== hinge block ====
def collar():
    """The flange for the arm's gear, cut off flat in front at Y-1.505."""
    out = []; R = lambda a: min(.135, .115/cs(a)[1]) if cs(a)[1] > 0 else .135
    for a in range(0, 360, 10): out.append(prism([(HX+k*cs(b)[0], HY+k*cs(b)[1]) for b, k in ((a, .0903), (a, R(a)), (a+10, R(a+10)), (a+10, .0903))], "z", 13.30, 13.33)); out[-1].faces = [("soft", f) for f in out[-1].faces]
    return out
hinge = add("BP-375", "Hinge block", "hinge", [rod((HX, HY, 13.04), Z, .26, .11, .09, m=36), *collar(), rod((HX, HY, 13.33), Z, .27, .11, .09, m=36), box(2.5415, 2.59, -1.71, -1.53, 13.04, 13.60), *[box(2.503, 2.5415, *sorted((HY+s*.082, HY+s*.09)), 13.04, 13.60) for s in (1, -1)]],
            "the sleeve on the hinge post, with a solid web beside it; its collar carries the arm's gear", "six long screws from the upright", "laid on the bench", carry="crane", mat="steel", way=[(0, 0, .3)])
hinge.cut += [bore((HX+.122*cs(a)[0], HY+.122*cs(a)[1], 13.295), Z, .04, .005) for a in (180, 145, 215)]
bush = add("BP-376", "Sleeve bush", "hinge", [rod((HX, HY, 13.04), Z, .15, .09, .0803, m=36)], "bronze: the sleeve turns on the post in two of them, far apart, with grease between", "pressed in, flush with the sleeve's end", "its tight fit", way=[(0, 0, -.2)], at=[O], mat="copper", made="bronze", tool="mallet", apart=(0, 0, -.3))
bush.placed = [bush.placed[0], bush.placed[0].moved(turned((HX, HY, 13.32), Y, 180))]; bush.placed += [q.moved((((-1, 0, 0), (0, 1, 0), (0, 0, 1)), O)) for q in bush.placed]
add("G-01", "Grease nipple", "hinge", [rod((HX, HY-.1025, 13.24), Y, .012, .004, m=8), rod((HX, HY-.1025, 13.24), neg(Y), .008, .005, m=8)], "grease goes in here, between the two bushes", "thread in the sleeve", "its thread", way=[(0, -.12, 0)], mat="brass", made="brass", carry="pocket", ready="a sealed valve with a ball and spring, 20 mm long")
hinge.cut += [bore((HX, HY-.13, 13.24), Y, .05, .004), rod((HX, HY-.12, 13.24), Y, .014, .0055, m=10)]

# ==== cups ====
cupline = [(.20, 0), (-.20, 0), (-.20, -.30), (.20, -.30)]; SB = (-.179, -.06); HP = (.18, 0)
cup = add("BP-385", "Engine cup", "cups", [*shoe(.76, .797, cupline, 180, 360), *shoe(.823, .86, cupline, 180, 360), *shoe(.797, .823, [(.20, -.024), (-.20, -.085), (-.20, -.30), (.20, -.30)], 209, 351), *[rod((p, *HP), X, .037, .02, m=16) for p in (.76, .823)]], "half round: an axle of the engine lies in it, a quarter of its weight on each screw pair", "four screws through the cheek, in threads that run right through, so that one cup fits all four places", "the hoist, until its four screws are in", way=[(-.2, 0, 0)], b=True, spin="half", carry="crane", mat="steel")
add("H-16060@cup", "Screw M16×60", "cups", screw((.884, *CU[0]), neg(X), .06, .016), "holds a cup to its cheek, head sunk", "thread in the cup, 36 mm deep", "its thread", way=[(.15, 0, 0)], at=[(0, q-CU[0][0], a-CU[0][1]) for q, a in CU], b=True, spin="half", carry="pocket", tool="torque wrench", mat="yellow")
cup.cut += kit.on_booster([bore((.884, q, a), neg(X), .13, .008) for q, a in CU]+[bore((.75, *SB), X, .12, .008), bore((.75, *HP), X, .12, .008)], 1)

# ==== upright ====
LONG = [(y, z) for y in (-1.685, -1.61) for z in (13.10, 13.32, 13.54)]
upr = add("BP-372", "Upright plate", "upright", [box(2.59, 2.606, -1.83, -1.58, 13.04, 13.70)], "one of the two sides of the upright", "clamped by the long screws", "stands against the shoulder block's stem", way=[(-.0, -.35, 0)], at=[O, (.11, 0, 0)], carry="two-hand", mat="dark", apart=(-.16, 0, 0))
add("H-24170", "Screw M24×170", "upright", screw((2.716, *LONG[0]), neg(X), .17, .024), "one screw through four layers: plate, stem, plate, hinge block", "thread in the hinge block, 44 mm deep", "its thread", way=[(.22, 0, 0)], at=[(0, y-LONG[0][0], z-LONG[0][1]) for y, z in LONG], tool="torque wrench", mat="yellow", made="steel, 900 MPa grade", apart=(.35, 0, 0))
for y, z in LONG:
    h = [bore((2.73, y, z), neg(X), .186, .012)]; upr.cut += h+[bore((2.62, y, z), neg(X), .05, .012)]; shoulder.cut += h; hinge.cut += h

# ==== hook ====
LAP, PAD = [(-.32, -.09), (-.395, -.09)], [(-.49, -.06), (-.66, -.06), (-.575, -.12)]
harm = add("BP-394", "Hook arm", "hook", [box(-.86, -.80, -.70, -.205, -.15, -.025)], "reaches back past the engine to where the drop beam lies", "laps the inner cheek's tail: two bolts with nuts", "the hoist, until both bolts are through", way=[(.0, -.3, 0)], b=True, carry="crane")
hook = add("BP-395", "Beam hook", "hook", [box(.89, 1.00, -3.02, -2.55, 14.19, 14.251), box(.89, 1.02, -3.02, -2.97, 14.19, 14.48), box(1.02, 1.045, -3.002, -2.97, 14.37, 14.48), box(.89, 1.008, -2.60, -2.55, 14.19, 14.48)], "an open cradle: the drop beam falls into it from above and ties both boosters together", "three screws through the hook arm", "the hoist, until its three screws are in", way=[bv((-.2, 0, 0))], carry="crane", mat="steel")
hook.add += kit.on_booster([box(-.92, -.86, -.70, -.44, -.15, 0)], 1); hook.placed = [Placed(hook, O), Placed(hook, O, ((-1, 0, 0), (0, 1, 0), (0, 0, 1)))]
add("H-16060@hook", "Screw M16×60", "hook", screw((-.816, *PAD[0]), neg(X), .06, .016), "holds the beam hook to the hook arm, head sunk", "thread in the hook's back, 16 mm deep", "its thread", way=[(.12, 0, 0)], at=[(0, q-PAD[0][0], a-PAD[0][1]) for q, a in PAD], b=True, carry="pocket", tool="torque wrench", mat="yellow")
harm.cut += kit.on_booster([g for q, a in PAD for g in sunk((-.816, q, a), neg(X), .06, .016)]+[bore((-.93, q, a), X, .16, .01) for q, a in LAP], 1); hook.cut += kit.on_booster([bore((-.80, q, a), neg(X), .08, .008) for q, a in PAD], 1)
incheek.cut += kit.on_booster([bore((-.93, q, a), X, .16, .01) for q, a in LAP], 1)
add("H-20120@lap", "Screw M20×120", "hook", screw((-.90, *LAP[0]), X, .12, .02), "clamps hook arm and cheek side by side", "a nut on the far side", "stays in its hole", way=[(-.18, 0, 0)], at=[O, (0, LAP[1][0]-LAP[0][0], 0)], b=True, tool="torque wrench", mat="yellow")
def nut(o, d): return [rod(o, d, .016, .0173, .0098, m=6)]
add("N-20", "Nut M20", "hook", nut((-.80, *LAP[0]), X), "pulls the lap joint tight", "thread on its screw", "its thread", way=[(.12, 0, 0)], at=[O, (0, LAP[1][0]-LAP[0][0], 0)], b=True, carry="pocket", tool="torque wrench", mat="yellow")
seat = add("BP-396", "Hook seat", "hook", [box(.89, .986, -2.9695, -2.6005, 14.251, 14.265)], "hardened plate: the beam lands on this, not on the hook; it can be changed", "two sunk screws", "lies between the hook's lips", way=[(0, 0, .25)], made="hardened steel", mat="yellow")
add("H-10025@seat", "Screw M10×25", "hook", screw((.938, -2.88, 14.255), neg(Z), .025, .01), "holds the seat, head sunk level", "thread in the hook, 21 mm deep", "its thread", way=[(0, 0, .2)], at=[O, (0, .19, 0)], carry="pocket", tool="torque wrench", mat="yellow")
for y in (-2.88, -2.69): seat.cut += sunk((.938, y, 14.255), neg(Z), .025, .01); hook.cut += [bore((.938, y, 14.26), neg(Z), .032, .005)]

# ==== caps ====
capline = [(.20, 0), (.20, .10), (.15, .19), (-.12, .19), (-.155, .135), (-.20, .135), (-.20, 0)]; capmid = capline[:5]+[(-.1665, .135), (-.1665, 0)]
cap = add("BP-387", "Engine cap", "caps", [*shoe(.76, .797, capline, 8, 180), *shoe(.823, .86, capline, 8, 180), *shoe(.7975, .8225, capmid, 0, 180), rod((.7975, *HP), X, .025, .02, m=16)], "swings over an axle and shuts it in", "a hinge pin on one side, a swing bolt on the other", "its hinge pin", way=[(0, 0, .3)], b=True, spin="half", carry="two-hand", mat="steel")
add("D-16100", "Dowel 16×100", "caps", [rod((.76, *HP), X, .10, .008, m=14)], "hinge pin: one for each cap, one for each swing bolt", "tight in the cup, free in what turns on it", "its nose in the hole", way=[(-.15, 0, 0)], at=[O, (0, SB[0]-HP[0], SB[1]-HP[1])], b=True, spin="half", carry="pocket", tool="mallet", mat="steel")
cap.cut += kit.on_booster([bore((.75, *HP), X, .12, .008)], 1)
swing = add("BP-388", "Swing bolt", "caps", [rod((.7985, *SB), X, .023, .019, .0083, m=20), rod((.81, SB[0], SB[1]+.0085), Z, .2195, .010, m=14)], "stays on the cup: swings up into the cap's slot, so nothing can be dropped", "its eye on a pin in the cup", "hangs on its pin", way=[(0, -.15, 0)], b=True, spin="half", mat="yellow", apart=(0, -.12, .12))
shell = add("BP-386", "Bearing shell", "caps", [g for a in range(0, 180, 12) for g in [prism([(cs(-a)[0]*r, cs(-a)[1]*r) for r in (.1503, .1549)]+[(cs(-a-12)[0]*r, cs(-a-12)[1]*r) for r in (.1549, .1503)], "x", .765, .86)]], "thin bronze-faced half shell the axle turns in when the bells swing; the same one above and below", "pressed into cup or cap, held by its spring", "its spring", way=[(-.11, 0, 0)], b=True, spin="half", mat="copper", made="steel with a bronze face", carry="pocket")
for g in shell.add: g.faces = [f if f[0] == "soft" else ("soft", f) for f in g.faces]
half = len(shell.placed)//2; up = [q.moved(turned(MID, bv(X), 180)) for q in shell.placed[:half]]; shell.placed = shell.placed[:half]+up; shell.placed += [q.moved((((-1, 0, 0), (0, 1, 0), (0, 0, 1)), O)) for q in shell.placed]
CT = (.81, SB[0], .135)
add("W-20", "Washer M20", "shut", [rod(CT, Z, .003, .020, .0102, m=20)], "spreads the nut over the cap's slot", "under its nut", "lies on the cap", way=[(0, 0, .1)], b=True, spin="half", carry="pocket")
add("N-20@cap", "Nut M20", "shut", nut((CT[0], CT[1], .138), Z), "holds a cap shut; the only thing to undo when an engine comes out", "thread on the swing bolt", "its thread", way=[(0, 0, .1)], b=True, spin="half", carry="pocket", tool="torque wrench", mat="yellow")

# ==== on the rig: ring, stops, post ====
SP, SA = -.737, -.235                                      # where the shut stop sits on the front beam: robot X 1.15, Z 14.13
add("BP-377", "Thrust ring", "hang", [rod((HX, HY, 13.0), Z, .04, .108, .082, m=36)], "carries the whole booster: the sleeve stands on it, it stands on the lower eye", "trapped between eye and sleeve once the post is in", "lies on the lower eye", way=[(-.35, 0, 0)], mat="copper", made="bronze")
add("BP-397", "Shut stop", "hang", [rod((SP, BF, SA), Y, .0265, .020, m=20), rod((SP, BF, SA), neg(Y), .02, .005, m=10)], "rubber: the arm leans on the upper cross piece through this when it is shut", "its M10 stud in the inner corner block", "its thread", way=[(0, .1, 0)], b=True, carry="pocket", mat="rubber", made="rubber on a steel stud")
inner.cut.append(kit.on_booster(bore((SP, BF+.001, SA), neg(Y), .024, .005), 1))
OT, OZ = 2.54, (13.10, 13.22)
ostop = add("BP-398", "Open stop", "hang", [box(2.515, 2.565, -1.53, -1.505, 13.06, 13.26), prism([(HX+.0176, HY+.115), (HX-.0004, HY+.135), (2.565, HY+.135), (2.565, HY+.115)], "z", 12.86, 13.26)], "a finger that meets the front of the lower eye at 48 degrees", "two screws into the hinge block", "flat on the hinge block, one hand", way=[(0, .15, 0)], mat="ochre", made="hardened steel")
add("H-12040@stop", "Screw M12×40", "hang", screw((OT, -1.512, OZ[0]), neg(Y), .04, .012), "holds the open stop, head sunk", "thread in the hinge block, 22 mm deep", "its thread", way=[(0, .12, 0)], at=[O, (0, 0, OZ[1]-OZ[0])], carry="pocket", tool="torque wrench", mat="yellow")
for z in OZ: ostop.cut += [bore((OT, -1.512, z), neg(Y), .02, .006), rod((OT, -1.512, z), Y, .03, .0095, m=14)]; hinge.cut += [bore((OT, -1.51, z), neg(Y), .044, .006)]
post = add("BP-400", "Hinge post", "post", [rod((HX, HY, 12.62), Z, 1.29, .08, .045, m=36), rod((HX, HY, 12.60), Z, .02, .07, .045, .08, m=36), rod((HX, HY, 13.91), Z, .11, .08, m=36)], "the hinge itself: goes down through eye, sleeve, ring and eye", "hangs from its cap; a cross pin under the lower eye keeps it from riding up", "the crane, then its cap", way=[(0, 0, 1.5)], carry="crane", mat="steel", apart=(0, 0, .5))
pcap = add("BP-401", "Post cap", "post", [prism([(HX+max(-.022, .10*cs(a)[0]), HY+.10*cs(a)[1]) for a in range(-102, 103, 12)], "z", 14.05, 14.065), rod((HX, HY, 14.022), Z, .028, .078, .013, m=32)], "rests on the upper eye and holds the post up; its flat side lies along the beam, so it can't turn", "one big screw into the post", "its rim on the upper eye", way=[(0, 0, .3)])
add("H-24100", "Screw M24×100", "post", screw((HX, HY, 14.065), neg(Z), .10, .024), "pulls the post up against its cap", "thread in the post, 55 mm deep", "its thread", way=[(0, 0, .3)], tool="torque wrench", mat="yellow", apart=(0, 0, .42))
add("D-20190", "Dowel 20×190", "post", [rod((HX, HY-.095, 12.67), Y, .19, .01, m=14)], "locks the post under the lower eye", "driven through the post, tight", "its nose in the hole", way=[(0, .24, 0)], tool="mallet", mat="yellow")
post.cut += [bore((HX, HY-.1, 12.67), Y, .2, .01), bore((HX, HY, 14.03), neg(Z), .07, .012)]; pcap.cut += [bore((HX, HY, 14.07), neg(Z), .06, .0125)]

for a, b in (("BP-379", "BP-381"), ("D-16100", "BP-388")): P.remove(D[a]); P.insert(P.index(D[b])+1, D[a])
pages = [
    Page("box", "Front beam", "slot together", "bench", "Slot the front beam's four plates together first.", "Tabs drop into slots all along, and four loose plates stand up as a box."),
    Page("boxscrews", "Beam screws", "screw down", "bench", "Screw the front beam's webs to its diaphragms first.", "Two screws a side into each diaphragm; the heads sink out of sight.", extra=8),
    Page("corners", "Corner blocks", "mallet", "bench", "Drive the dowels through both corner blocks first.", "A big elbow slides into one end and a plain block into the other. Four dowels go in with a rising note."),
    Page("cheeks", "Cheeks", "torque wrench", "bench", "Screw both cheeks to the front beam first.", "The fork appears: a round-ended cheek outside, one with a tail inside."),
    Page("hinge", "Hinge block", "press", "bench", "Press the bushes into the hinge block first.", "A bronze ring from each end of the sleeve; daylight runs through both."),
    Page("cups", "Engine cups", "line up and screw", "bench", "Screw the engine cups to the cheeks first.", "Two half-round cups, the same part turned half round."),
    Page("upright", "Upright", "long screws", "bench", "Bolt the upright and the hinge block together first.", "One long screw goes through four layers: plate, elbow, plate, sleeve.", waits=["corners", "hinge", "cups"]),
    Page("hook", "Beam hook", "bolt and nut", "bench", "Bolt the hook arm and the beam hook on first.", "The arm grows a tail with an open cradle, and a hard bright seat in it.", waits=["cheeks"]),
    Page("caps", "Engine caps", "swing", "bench", "Pin the caps and swing bolts to the cups first.", "Each cap flaps on its pin, each bolt flips up into the cap's slot. Try them.", waits=["cups"], extra=10),
    Page("shut", "Shut the caps", "spin on", "bench", "Shut both engine caps first.", "Two round eyes, bronze inside: the engine's axles will lie here."),
    Page("hang", "Hang the arm", "crane", "rig", "Hang the arm between its two eyes first.", "The bronze ring lies on the lower eye; the arm comes in from the side until sleeve and eyes line up.", waits=["shut", "hook"], extra=60),
    Page("post", "Hinge post", "lower and drive", "rig", "Drop in the hinge post first.", "One long bar goes down through eye, sleeve, ring and eye. The crane lets go and the arm stays."),
    Page("swing", "First swing", "push", "rig", "Swing the arm open and shut by hand first.", "More than a tonne moves with one hand, out to 48 degrees and back; it stops softly shut and with a knock when open.", kind="test", extra=25),
]
kit.HANDED_ALSO |= {"BP-375", "BP-382", "BP-383", "BP-384", "BP-394"}      # a right and a left one that differ only by holes and steps; the kit finds shoulder block, hook and open stop itself
FIXED = {"BP-377", "BP-400", "BP-401", "H-24100", "D-20190"}      # what stays on the frame when an arm swings
SUB = Sub("arms", "Swing arms", (371, 409), (-2.85, 2.85, -3.03, -1.48, 11.94, 14.63), pages, P, fits=(), view=(205, 20), units=1, borne={"BP-377"})      # borne: it lies on the spine's lower eye

# --- own checks: right arm only, its mirror image is the same ------------------------------------------------------
def right(p): return [q for q in p.placed if (q.lo[0]+q.hi[0]) > 0]
class W(kit._Wall): pass
def walls(d): return [W(s, n) for n, ss in d.items() for s in ss]
SPINE = {"lower cross beam": [box(-2.34, 2.34, -1.70, -1.51, 12.70, 13.00), box(2.10, 2.367, -1.70, -1.53, 12.70, 13.00), box(2.10, 2.41, -1.55, -1.53, 12.70, 13.00)], "lower eye": [rod((HX, HY, 12.70), Z, .30, .105, .08, m=36)], "upper eye": [rod((HX, HY, 13.85), Z, .20, .105, .08, m=36)],
         "upper cross beam": [prism([(-1.05, 14.02), (1.05, 14.02), (1.05, 14.24), (-1.05, 14.24)], "y", -1.70, -1.51), prism([(1.05, 14.02), (2.367, 13.868), (2.367, 14.068), (1.05, 14.24)], "y", -1.70, -1.53)], "spine": [box(-.58, .58, -2.35, -1.52, 12.72, 14.90)], "chest": [box(-2.24, 2.24, -1.50, 0, 12.60, 14.80), box(-1.60, 1.60, -1.15, 0, 11.4, 12.6)]}
octo = lambda p, q0, q1, c: [(-p, q0+c), (-p+c, q0), (p-c, q0), (p, q0+c), (p, q1-c), (p-c, q1), (-p+c, q1), (-p, q1-c)]
AXLE = {"axle": [rod((s*.50, 0, 0), (s, 0, 0), .37, .15, m=36) for s in (1, -1)], "tongue": [prism([(-.05, -.141), (.05, -.141), (.05, .141), (-.05, .141)], "x", *sorted((s*.87, s*.90))) for s in (1, -1)]}
BODY = {"thrust frame": [box(-.64, .64, -.48, .36, -.36, .165), prism([(.676, .254), (.536, .394), (-.536, .394), (-.676, .254), (-.676, -.344), (-.506, -.514), (.506, -.514), (.676, -.344)], "z", -.342, .098), prism(octo(.69, -.53, .41, .26), "z", .165, .19)], "barrel": [rod((0, 0, -.93), Z, .57, .44, m=24), rod((0, 0, -.904), Z, .491, .465, m=24)], "rails under the base plate": [box(.27, .61, -.45, .10, -.391, -.359), box(-.61, -.36, -.10, .33, -.391, -.359)]}
SKIN = {"band": [prism(octo(.73, -.57, .45, .28), "z", .15, .23)], "lower armour": [prism(octo(.82, -.64, .64, .34), "z", -.42, -.36), prism(octo(.89, -.69, .69, .36), "z", -.9, -.42)], "top armour": [prism(octo(.83, -.67, .56, .30), "z", .24, .30), prism(octo(.90, -.73, .60, .30), "z", .30, .6)]}
def engine(*sets):
    """The engine and its neighbours from the README, as things that can be moved."""
    out = []
    for d in sets:
        for k, v in d.items():
            for g in kit.on_booster(v, 1): out.append(Placed(Piece("BP-0", k, "", [g], "", "", ""), O, key=k))
    return out
def outline():
    """arm() in boosters.py with the README's numbers where they differ, as shapes."""
    c = [box(*w, *q, *a) for w in ((-.90, -.76), (.76, .90)) for q, a in (((.155, .60), (-.28, .04)), ((-.20, .20), (-.30, -.155)), ((-.20, -.10), (-.30, .19)), ((.10, .20), (-.30, .19)), ((-.20, .20), (.10, .19)))]
    c += [box(-.90, .90, .48, .60, -.28, .04), box(-.92, -.78, -.70, -.19, -.15, .10), rod((.86, 0, 0), X, .04, .27, m=36), *[rod((p, 0, 0), X, .14, .20, .148, m=36) for p in (.76, -.90)], box(-.90, -.872, -.156, .156, -.12, 0)]
    r = [box(.89, 1.02, -3.02, -2.55, 14.19, 14.48), box(2.59, 2.84, -1.83, -1.58, 12.62, 14.0), box(2.45, 2.60, -1.71, -1.53, 13.04, 13.60), rod((HX, HY, 13.0), Z, .60, .11, m=36), rod((HX, HY, 13.30), Z, .03, .135, m=36), box(1.05, 2.70, -1.785, -1.735, 12.62, 12.92), box(1.06, 1.24, -1.785, -1.675, 11.95, 12.92), rod((HX, HY, 12.60), Z, 1.42, .08, m=36)]
    return kit.on_booster(c, 1)+r
def points(q):
    for g in q.piece.add:
        for f in g.faces:
            v = f[1] if f[0] == "soft" else f; m = tuple(sum(c)/len(v) for c in zip(*v)); yield from (q.put(tuple(a*.999+b*.001 for a, b in zip(w, m))) for w in [*v, m])
def room(a, b, best, tol=.001):
    """The room between two pieces if it is less than `best`, never more than there is; 0 if they touch. Looks for the point nearest to both."""
    lo = [max(p, q)-best for p, q in zip(a.lo, b.lo)]; hi = [min(p, q)+best for p, q in zip(a.hi, b.hi)]
    if any(h <= l for l, h in zip(lo, hi)): return best
    n = itertools.count(); heap = []; half = best/2
    def push(l, h):
        nonlocal half
        c = [(p+q)/2 for p, q in zip(l, h)]; v = max(-a.depth(c), -b.depth(c)); k = math.dist(l, h)/2; half = min(half, max(0, v))
        if v-k < half-tol: heapq.heappush(heap, (v-k, next(n), l, h))
    push(lo, hi)
    while heap and heap[0][0] < half-tol and half:
        _, _, l, h = heapq.heappop(heap); i = max(range(3), key=lambda k: h[k]-l[k]); m = (l[i]+h[i])/2; h2, l2 = list(h), list(l); h2[i] = l2[i] = m; push(l, h2); push(l2, h)
    return max(0, 2*(half-tol)) if 2*half < best else best
def engine_down(open_, sx):
    """Every real piece of an engine down 1.2 m along -A into the open cups, each 20 mm, arms at 0 and 48 degrees; then the caps and swing bolts shut over it. In booster axes, where the engine moves straight down.
    The left engine is the same parts, not a mirror image, so it is held up to the right arm in a mirror; its wedge and screw ring sit nine holes further round."""
    import chamber, gears, pump, spine, swivel, thrust
    R, o = kit.BOOSTER[1]; back = (tuple(zip(*R)), tuple(-c for c in kit._mv(tuple(zip(*R)), o))); flip = (((-1, 0, 0), (0, 1, 0), (0, 0, 1)), O); bad = []
    E = [(p, q) for m in (pump, chamber, thrust) for p in m.SUB.pieces for q in p.placed]; nine = turned(O, Z, 9*22.5)
    load = {"right": [q for p, q in E], "left": [(q.moved(nine) if p in chamber.pieces and p.page in ("c1", "c2") else q).moved(flip) for p, q in E]}
    up = lambda q: q.lo[2]+q.hi[2] > 0; mine = [q.moved(back) for p in P if p.pn not in FIXED for q in right(p)]; top = [q for q in mine if q.key in ("BP-387", "W-20", "N-20@cap") or q.key == "BP-386" and up(q)]; bolts = [q for q in mine if q.key == "BP-388"]
    far = lambda q: 0 if q.lo[0]+q.hi[0] > 0 else 1; into = lambda T: (lambda q: q.moved(kit.BOOSTER[1]).moved(T).moved(back))
    cap = lambda q, d: into(open_(far(q), d))(q); bolt = lambda q, d: into(turned(sx[far(q)], bv(X), (d, -d)[far(q)]))(q)
    wide = [cap(q, 92) for q in top if q.key in ("BP-387", "BP-386")]+[bolt(q, 100) for q in bolts]; still = [q for q in mine if q not in top and q not in bolts]
    swings = still+wide+[q for p in swivel.SUB.pieces for q in p.placed]+[q.moved(back) for p in gears.SUB.pieces if p.pn in gears.ARMGEAR for q in p.placed if q.lo[0] > 2]
    stay = {"right": lambda q: q, "left": lambda q: q.moved(flip)}; frame = [q for p in spine.SUB.pieces for q in p.placed]+[q for p in gears.SUB.pieces for q in p.placed if not (p.pn in gears.ARMGEAR and abs(q.lo[0]) > 2)]+[q for p in P if p.pn in FIXED for q in p.placed]
    for side, L in load.items():
        there = [("arm and swivel", q) for q in swings]+[(f"frame, arm at {d}", stay[side](q).moved(turned((HX, HY, 0), Z, -d)).moved(back)) for d in (0, 48) for q in frame]; hit = {}; least = {}; tight = {}; near = [[t for t in there if all(q.lo[j] < t[1].hi[j]+.08 and t[1].lo[j] < q.hi[j]+.08 for j in (0, 1))] for q in L]      # it only moves up and down
        for i in range(60, -1, -1):
            for q, close in zip(L, near):
                g = q.moved((0, 0, i*.02)) if close else q
                for n, b in close:
                    if g.lo[2] > b.hi[2]+.08 or b.lo[2] > g.hi[2]+.08: continue
                    if (q.key, b.key) not in hit:
                        v = kit.meet(g, b, budget=300)
                        if v: hit[(q.key, b.key)] = f"{side} engine {i*20} mm off its seat: {q.key} {q.piece.name} cuts {v*1000:.0f} mm into {b.key} {b.piece.name}"; continue
                    k = "axle" if q.key == "BP-203" else n                                   # the axles are meant to touch: they lie in the shells and the hub's slot
                    if k != "axle":
                        v = room(g, b, least.get(k, .08))
                        if v < least.get(k, .08): least[k] = v; tight[k] = f"{v*1000:.0f} mm, {q.key} {q.piece.name} past {b.key} {b.piece.name}, {i*20} mm off its seat"
        print(f"  real {side} engine, {len(L)} pieces past {len(there)}, down 1.2 m: {'ok' if not hit else 'FAIL'}"); [print(f"    least room to {k}: {tight.get(k, 'more than 80 mm')}") for k in dict.fromkeys(n for n, b in there)]; bad += hit.values()
        hit = {}; lids = [q for q in top if q.key in ("BP-387", "BP-386")]
        for name, movers, T in [("cap", lids, [(cap, d) for d in range(92, -1, -4)]), ("swing bolt", bolts, [(bolt, d) for d in range(100, -1, -5)])]:
            for f, d in T:
                for q in movers:
                    g = f(q, d)
                    for b in L+(lids if name != "cap" else []):
                        if (q.key, b.key) not in hit and kit.meet(g, b, budget=500): hit[(q.key, b.key)] = f"{side} engine in its cups: {q.key} {q.piece.name} meets {b.key} {b.piece.name}, {d} degrees open"
        for q in top:
            for b in L:
                v = kit.meet(q, b)
                if v: hit[(q.key, b.key)] = f"{side} engine in its cups: {q.key} {q.piece.name} cuts {v*1000:.0f} mm into {b.key} {b.piece.name}, shut"
        print(f"  real {side} engine in place: caps, then swing bolts shut: {'ok' if not hit else 'FAIL'}"); bad += hit.values()
    return bad
def own():
    bad = []; R = {p.pn: right(p) for p in P}; every = [q for l in R.values() for q in l]
    def sweep(name, mine, rest, moves, skip=()):
        hit, n = set(), 0
        for T in moves:
            for q in mine:
                g = q.moved(T)
                for w in rest:
                    if (q.key, w.key) in hit or (q.key, w.key) in skip: continue
                    v = kit.meet(g, w, budget=500)
                    if v: hit.add((q.key, w.key)); bad.append(f"{name}: {q.key} {q.piece.name if hasattr(q, 'piece') else ''} cuts {v*1000:.0f} mm into {w.key} at {[round(c, 3) for c in T[1]] if T[0] == kit.I3 else 'a turn'}")
        print(f"  {name}: {'ok' if not hit else 'FAIL'}")
    shift = lambda v, k: (kit.I3, tuple(c*k for c in v))
    o = outline(); worst = {}
    for q in every:
        if q.key in ("BP-397", "BP-398", "H-12040@stop", "BP-401", "H-24100", "D-20190"): continue      # these stand out on purpose: arms.md says how far
        d = min(max(g.depth(p) for g in o) for p in points(q))
        if d < -.0025: bad.append(f"{q.key} stands {-d*1000:.0f} mm out of the outline")
        worst[q.key] = d
    print("  outline: least", f"{min(worst.values())*1000:.1f} mm")
    sp = walls(SPINE); fixed_ = ("BP-377", "BP-400", "BP-401", "H-24100", "D-20190"); arm = [q for q in every if q.key not in fixed_]
    sweep("hanging, from 0.5 m outside", arm, sp, [shift(X, k/40) for k in range(20, -1, -1)])
    sweep("post, dropped 1.5 m", R["BP-400"], sp+[q for q in every if q.key not in ("BP-400", "BP-401", "H-24100", "D-20190")], [shift(Z, k/12) for k in range(18, -1, -1)])
    sweep("swing 0 to 48", arm, sp+[q for q in every if q.key in fixed_], [turned((HX, HY, 0), Z, d) for d in (*range(0, 48, 4), 47.7)])
    t = next((d/4 for d in range(188, 212) if any(kit.meet(q.moved(turned((HX, HY, 0), Z, d/4)), w) for q in R["BP-398"] for w in sp)), None); c, n = cs(48); touch = max(x*n+y*c for x, y in ((.0176, .115), (-.0004, .135)))+HY; print(f"  open stop: at 48 degrees its face is at Y {touch:.4f}, the eye's block at -1.5300; 1.5 mm of overlap shows at {t} degrees")
    if not t or t > 51 or abs(touch+1.53) > .0005: bad.append("the open stop doesn't stop at 48 degrees")
    caps = R["BP-387"]; ax = {i: kit.to_robot((s*.81, s*HP[0], HP[1])) for i, s in enumerate((1, -1))}
    # which cap is outer: the one further from the middle of the robot
    caps = sorted(caps, key=lambda q: -q.lo[0]); open_ = lambda i, d: turned(ax[i], bv(X), (-d if i == 0 else d))
    shells = [q for q in R["BP-386"] if sum(a*b for a, b in zip([(l+h)/2-m for l, h, m in zip(q.lo, q.hi, MID)], bv(Z))) > 0]; shells.sort(key=lambda q: -q.lo[0])
    nuts = ("W-20", "N-20@cap"); swings = R["BP-388"]; rest = [q for q in every if q not in caps and q not in shells and q.key not in nuts and q not in swings]
    for i in (0, 1): sweep(f"{('outer', 'inner')[i]} cap swings 0 to 92", [caps[i], shells[i]], rest+[w for w in engine(AXLE, BODY)], [open_(i, d) for d in range(0, 93, 4)], {("BP-386", "BP-386"), ("BP-387", "D-16100")})
    swings = sorted(swings, key=lambda q: -q.lo[0]); sx = {i: kit.to_robot((s*.81, s*SB[0], SB[1])) for i, s in enumerate((1, -1))}
    for i in (0, 1): sweep(f"{('outer', 'inner')[i]} swing bolt falls away", [swings[i]], rest+caps, [turned(sx[i], bv(X), (1 if i == 0 else -1)*d) for d in range(0, 101, 5)])
    wide = [c.moved(open_(i, 92)) for i, c in enumerate(caps)]+[c.moved(open_(i, 92)) for i, c in enumerate(shells)]+[s.moved(turned(sx[i], bv(X), (100, -100)[i])) for i, s in enumerate(swings)]
    way = [shift(bv(Z), k/50) for k in range(35, -1, -1)]; sweep("engine down 0.7 m along its own line, caps open", engine(AXLE, BODY), rest+wide, way)
    turn = [turned(MID, bv(X), -d) for d in range(0, 15, 2)]; sweep("bells swing back 14", engine(AXLE, BODY, SKIN), every, turn)
    sweep("beam's tongue in the hook, lifted 0.62", [Placed(Piece("BP-0", "beam tongue", "", [box(.75, .97, -2.94, -2.62, 14.28, 14.42)], "", "", ""), O)], every, [shift(Z, k/50) for k in range(32, -1, -1)])
    try:
        import swivel
        S = [q.moved(kit.BOOSTER[1]) for p in swivel.SUB.pieces for q in p.placed]; sweep("swivel drive in place", S, every, [shift(X, 0)]); sweep("swivel drive put on from outside", S, [q for q in every], [shift(bv(X), k/50) for k in range(10, -1, -1)])
        hub = [q for q in S if q.key in ("BP-411", "BP-415", "BP-416")]; sweep("engine's tongue down into the hub's slot", engine(AXLE), S, way); sweep("hub turns with the tongue", hub[-1:], every, turn)
    except ImportError: print("  swivel.py isn't there yet")
    near = lambda q: q.hi[0] > .85                                # the right side's pieces that come anywhere near the arm
    def load(n):
        try: M = __import__(n); return M, [q for p in M.SUB.pieces for q in p.placed if near(q)]
        except ImportError: print(f"  {n}.py isn't there yet"); return None, []
    go = [turned((HX, HY, 0), Z, d) for d in (*range(0, 48, 6), 47.7)]; here = [shift(X, 0)]
    _, B = load("spine"); sweep("real spine: swing 0 to 48", arm, B, go); sweep("real spine: post in place", [q for q in every if q.key in fixed_], B, here)
    G, g_ = load("gears"); mine = [q for q in g_ if q.key in G.ARMGEAR] if G else []; rest_ = [q for q in g_ if q not in mine]
    sweep("real gears: the arm's own quarter in place", mine, every, here); sweep("real gears: swing 0 to 48", arm, rest_, go); sweep("real gears: the quarter turns past ring and post", mine, [q for q in every if q.key in fixed_], go)
    _, H = load("beam"); sweep("real beam: shut, catch home", H, every, here); sweep("real beam: lifted 0.62 (its catch is drawn first: beam.py)", [q for q in H if q.key != "BP-499"], every, [shift(Z, k/20*.62) for k in range(21)])
    try: import thrust; E = [q.moved(kit.BOOSTER[1]) for p in thrust.SUB.pieces for q in p.placed]; sweep("real thrust frame: in its cups, and turned 14", E, every, [turn[0], turned(MID, bv(X), -7), turned(MID, bv(X), -14)])
    except ImportError: print("  thrust.py isn't there yet")
    return bad+engine_down(open_, sx)
LOAD = {"engine": 1.15, "swivel": .21, "bell": .62, "band": .04, "lower shells": .11, "fin": .05, "top": 1.5}      # tonnes: a finished booster, whole.py's weights
def strength():
    """Hand calculation, MPa. Everything between post and stem carries booster and arm; the fork carries half the booster on its inner cheek."""
    g = 9.81; kg_ = round(sum(LOAD.values()), 1)*1000; arm = [(kit.weight(p), [(a+b)/2 for a, b in zip(q.lo, q.hi)]) for p in P if p.pn not in FIXED for q in right(p)]; kg = sum(w for w, _ in arm); c = [sum(w*m[i] for w, m in arm)/kg for i in (0, 1)]; lever = math.dist(c, (HX, HY))
    print("  "+" + ".join(f"{k} {v}" for k, v in LOAD.items())+f" = {sum(LOAD.values()):.2f} t, taken as {kg_/1000} t, 0.9 m from the post"); print(f"  the arm itself: {kg:.0f} kg, its middle {lever:.2f} m from the post, so it adds {kg*lever/(kg_*.9)*100:.0f}% to the hinge's load (counted in the lines marked +arm) and nothing to the cups'")
    r = lambda n, s, lim: print(f"  {n:66} {s/1e6:6.0f} MPa at rest, {3*s/1e6:6.0f} at three times; may be {lim}{'' if 3*s/1e6 <= lim else '   TOO MUCH'}")
    Wt = kg_*g; dx, dy = HX-1.92, 2.32+HY; k = .9/math.hypot(dx, dy); Mx, My = Wt*dy*k+kg*g*(HY-c[1]), Wt*dx*k+kg*g*(HX-c[0]); M = math.hypot(Mx, My); V = Wt+kg*g; print(f"  booster {Wt/1e3:.1f} kN; with the arm {V/1e3:.1f} kN and {M/1e3:.1f} kNm about the post, {M/1.10/1e3:.0f} kN across each eye")
    PL, SH, B8, B10, HD = 350, 200, 380, 540, 700                # plate; plate, shear; ordinary screws (640), shear; 900 grade, shear; hardened dowel, shear
    half_ = Wt/2; h, t = .32, BT; b = BF-BR; Tw = half_*BM; I = (b*h**3-(b-2*t)*(h-2*t)**3)/12; net = I-2*t*(h**3-(h-.034)**3)/12; r("front beam, box, bending beside the tongue, tab slots taken off", half_*1.45/(net/(h/2)), PL)
    Iw = 2*t*(h**3/12-2*.024*.11**2); r("front beam, webs alone at the first dowels, holes taken off", half_*1.40/(Iw/(h/2)), PL); q = Tw/(2*(b-t)*(h-t)); r("front beam, twist round the closed box", q/t, SH)
    f = q*.115+half_*(b-2*t)*t*(h-t)/2/I/2*.115; r("front beam's tabs, sheared", f/(.05*t), SH); r("front beam's tabs, pressed against their slots", f/(.014*t), 525)
    d_ = math.hypot(.05, .11); m = half_*1.4/(8*d_); n = math.hypot(m*.11/d_, m*.05/d_+half_/8+Tw/(BJ-BI+t)/4); r("front beam's dowels 24, bending and twist, sheared twice", n/(math.pi*.012**2), HD); r("webs round the dowels", n/(.024*t), 525)
    Ix = (.094*.225**3-.068*(.06**3+12*.06*.0125**2))/12/.1125; Iy = (.165*.094**3+.06*.026**3)/12/.047; r("shoulder block's stem, where it is hollowed +arm", Mx/Ix+My/Iy, 600); r("sleeve web, solid 180 × 560: bending +arm", My/(.18*.56**2/6), PL); r("sleeve web, twist +arm", Mx/(.28*.56*.18**2), SH); r("sleeve wall beside the post, 20 mm, two walls +arm", M/.41/(2*.02*.15), PL)
    ym = sum(y for y, z in LONG)/6; ys = [(y-ym, z-13.32) for y, z in LONG]; J = sum(y*y+z*z for y, z in ys); far_ = max(ys, key=lambda c: math.hypot(*c)); fr = Mx*math.hypot(*far_)/J; sh = math.hypot(fr*abs(far_[1])/math.hypot(*far_), fr*abs(far_[0])/math.hypot(*far_)+V/6)
    for dia_, A_ in ((20, 245e-6), (24, 353e-6)): s_, p_ = sh/A_, My/(.44*2)/A_; r(f"long screws M{dia_}{' (old size)' if dia_ == 20 else ''}, sheared if the joint slips, and pulled, together +arm", math.sqrt(p_*p_+3*s_*s_), 900)
    r("cheek at the beam, 40 mm", half_*.40/(.04*.32**2/6), PL); J = 4*(.03**2+.12**2); l = half_*.54*math.hypot(.03, .12)/J; n = math.hypot(l*.12/math.hypot(.03, .12), l*.03/math.hypot(.03, .12)+half_/4)
    for dia_, A_ in ((16, 157e-6), (20, 245e-6)): r(f"cheek screws M{dia_}{' (old size)' if dia_ == 16 else ''}, 4, sheared", n/A_, B8)
    r("cup screws M16, 4, sheared", half_/4/157e-6+half_*.06*.11/(4*.11**2)/157e-6, B8); r("swing bolt M20, half the booster pulling up on it", half_/2/245e-6, 640); r("hinge post, bending +arm", M/1.10*.34/(math.pi*(.16**4-.09**4)/32/.16), PL); r("thrust ring +arm", V/(math.pi*(.108**2-.082**2)), 60)
def spread():
    """Where every piece goes when pulled apart, in two pictures: fork, then hinge side. Offsets in robot metres; a function gives each copy its own."""
    b = bv; far = lambda q: q.lo[0] > 1.92; f = {}
    side = lambda out, up_=0, fw=0: (lambda q: b((out if far(q) else -out, fw, up_)))
    f["BP-379"] = lambda q: b((0, .30 if q.lo[1]+q.hi[1] > 2*kit.to_robot((0, BM, 0))[1] else -.02, .62)); f["BP-380"] = lambda q: b((0, .14, .92 if q.hi[2] > 14.2 and q.lo[2]+q.hi[2] > 2*13.9+.2 else .36)); f["BP-381"] = lambda q: b((0, .14, .62)); f["H-12025"] = lambda q: b((0, .44 if q.lo[1]+q.hi[1] > 2*kit.to_robot((0, BM, 0))[1] else -.16, .62))
    f["BP-382"] = lambda q: b((-.28, .14, .62)); f["D-24090"] = lambda q: b((.14 if far(q) else -.14, .55, .62))
    f["BP-371"] = lambda q: b((.30, .14, .62)); f["BP-383"] = side(.42); f["BP-384"] = side(.42); f["H-20060"] = side(.62); f["H-16060@cup"] = side(.62); f["BP-385"] = side(.10); f["BP-386"] = lambda q: b(((.10 if far(q) else -.10), 0, .12 if up_side(q) else .10))
    f["BP-386"] = lambda q: b(((.10 if far(q) else -.10), 0, .26 if up_side(q) else .10)); f["BP-387"] = side(.10, .46); f["D-16100"] = side(-.12); f["BP-388"] = lambda q: b((.10 if far(q) else -.10, -.18 if far(q) else .18, .02)); f["W-20"] = side(.10, .62); f["N-20@cap"] = side(.10, .70)
    f["BP-394"] = lambda q: b((-.20, -.42, -.12)); f["BP-395"] = lambda q: b((-.52, -.42, -.12)); f["BP-396"] = lambda q: tuple(x+y for x, y in zip(b((-.52, -.42, -.12)), (0, 0, .30))); f["H-10025@seat"] = lambda q: tuple(x+y for x, y in zip(b((-.52, -.42, -.12)), (0, 0, .42))); f["H-16060@hook"] = lambda q: b((-.02, -.42, -.12)); f["H-20120@lap"] = lambda q: b((-.72, 0, -.16)); f["N-20"] = lambda q: b((.10, -.30, -.12))
    g = {"BP-372": lambda q: ((-.20 if q.lo[0] < 2.65 else .24), 0, 0), "BP-371": lambda q: (.02, 0, .10), "H-24170": lambda q: (.52, 0, 0), "BP-375": lambda q: (-.42, 0, 0), "BP-376": lambda q: (-.42, 0, .34 if q.lo[2] > 13.3 else -.26), "G-01": lambda q: (-.42, -.30, 0),
         "BP-398": lambda q: (-.76, 0, .30), "H-12040@stop": lambda q: (-.64, 0, .30), "BP-377": lambda q: (-.42, 0, -.40), "BP-400": lambda q: (-.90, 0, 0), "BP-401": lambda q: (-.90, 0, .12), "H-24100": lambda q: (-.90, 0, .20), "D-20190": lambda q: (-.70, 0, 0),
         "BP-397": lambda q: b((-.30, .30, 0))}
    return f, g
def up_side(q): return sum(a*b for a, b in zip([(l+h)/2-m for l, h, m in zip(q.lo, q.hi, MID)], bv(Z))) > 0
def picture(path, title, moves, view, size, fit=.62, names=True):
    """One arm drawn with every copy at its own offset."""
    new = []
    for p in P:
        if p.pn not in moves: continue
        n = Piece(p.pn, p.name, p.page, p.add, p.job, p.joint, p.holds, mat=p.mat); n.placed = []
        for q in right(p): o = moves[p.pn](q); g = q.moved(tuple(o)); g.piece = n; n.placed.append(g)
        n.apart = O; new.append(n)
    kit.draw(Sub("x", title, (0, 0), (), [], new, view=view), path, 0, names=names, size=size, fit=fit)
def pictures():
    from PIL import Image
    S = os.environ.get("SCRATCH") or __import__("tempfile").mkdtemp(); f, g = spread(); at = lambda n: os.path.join(S, n)
    picture(at("a.png"), "1  The fork, one arm: beam, cheeks, cups and caps, hook", f, (205, 24), (1900, 1080), .70); picture(at("b.png"), "2  Upright and hinge, one arm (behind: the shoulder block again)", g, (205, 20), (1900, 1400), .66)
    ims = [Image.open(at(n)) for n in ("a.png", "b.png")]; out = Image.new("RGB", (1900, 2480)); [out.paste(i, (0, 1080*k)) for k, i in enumerate(ims)]; out.save(os.path.join(kit.HERE, "arms-apart.jpg"), quality=88)
    still = lambda q: O; every = {p.pn: still for p in P}
    kit.draw(SUB, at("c.png"), 0, names=False, size=(1500, 820), title="Both arms, shut, from behind", fit=.92, view=(200, 16)); picture(at("d.png"), "The right arm from outside: round flange, cups, hinge", every, (112, 14), (1500, 820), .5, False)
    ims = [Image.open(at(n)) for n in ("c.png", "d.png")]; out = Image.new("RGB", (1500, 1640)); [out.paste(i, (0, 820*k)) for k, i in enumerate(ims)]; out.save(os.path.join(kit.HERE, "arms-together.jpg"), quality=88)
if __name__ == "__main__":
    if "strength" in sys.argv: strength(); sys.exit()
    if "pictures" in sys.argv: pictures(); sys.exit()
    turn = kit._turn(); bad = own(); print(*(f"  FAIL {x}" for x in bad), sep="\n"); bad = kit.check(SUB)+bad; kit.table(SUB)
    if "draw" in sys.argv: pictures()
    print("All checks pass." if not bad else f"{len(bad)} FAILED"); sys.exit(bool(bad))
