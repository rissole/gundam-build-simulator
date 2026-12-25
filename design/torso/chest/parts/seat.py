"""The pilot's seat and its harness. See seat.md.

The back leans 15 degrees. L(x, s, n) is a point s up the back's front face and n behind it; the pan uses the same distances, lying down. Drawn with the headrest at its lowest click,
the slide in the middle and the harness laid ready: its four tongues are 40 mm short of the buckle.
"""
import math
import kit
from kit import Page, Piece, Placed, Sub, ball, bar, box, prism, rod
SN, CS = math.sin(math.radians(15)), math.cos(math.radians(15)); U, V = (0, -SN, CS), (0, -CS, -SN)
UP, DOWN, AX, IN, AY = (0, 0, 1), (0, 0, -1), (1, 0, 0), (-1, 0, 0), (0, 1, 0)
Y0, Z0, F = -.02, 12.95, 12.67                                 # where the back meets the pan; the cockpit's floor
def L(x, s, n): return (x, Y0+s*U[1]+n*V[1], Z0+s*U[2]+n*V[2])
def LB(x0, x1, s0, s1, n0, n1): x, n = (x0+x1)/2, (n0+n1)/2; return bar(L(x, s0, n), L(x, s1, n), x1-x0, n1-n0, V)
def LR(x, s0, s1, n, r, r0=0): return rod(L(x, s0, n), U, s1-s0, r, r0)
def LX(x0, x1, s, n, r, r0=0): return rod(L(x0, s, n), AX, x1-x0, r, r0)
def al(s, n=0): return tuple(s*a+n*b for a, b in zip(U, V))    # an offset along the back (and away from it)
def PB(x0, x1, t0, t1, n0, n1): return box(x0, x1, t0, t1, Z0+.002-n1, Z0+.002-n0)          # the same box on the pan: t is Y, n is depth below its top
def tube(pts, r, r0=0): return [rod(a, [q-p for p, q in zip(a, b)], math.dist(a, b), r, r0, m=14) for a, b in zip(pts, pts[1:])]+[ball(p, r, r0, n=6) for p in pts[1:-1]]
def screw(p, d, n, m, head=None): return [rod(p, d, n, m/2, m=10), rod([a-m*b for a, b in zip(p, d)], d, m, .75*m, m=12)]
def hole(p, d, n, r): return rod([a-.0005*b for a, b in zip(p, d)], d, n, r, m=10)
def hang(a, b, w, t=.002, up=UP): return bar(a, b, t, w, up)   # a length of strap standing on edge
P, M = [], dict(mirror="x")
def add(pn, *a, **k): p = Piece(pn, *a, **k); P.append(p); return p
S = dict(tool="torque wrench", mat="yellow", carry="pocket")

N, T = .062, .0125                                             # the frame tubes: their middle below the pads, their radius
XF, XG, XS, NG = .225, .200, .2655, .100                       # frame legs, guides, struts, and how far behind the back the last two run
C = L(0, 0, 0)[1]; YC, ZC = Y0-(-.0455)*SN-N*CS, Z0+.002-N      # the corner where back and pan meet
TOP = .74; HY, HZ = L(0, TOP, N)[1:]                           # the back hoop's top bar
WEB_B, WEB_P = (.125, .255, .42, .52, .62), (.06, .222, .31)
STROKE = .09; EYE = (-.185, .335)
hoop = tube([L(XF, -.030, N), L(XF, .68, N), L(.165, TOP, N), L(-.165, TOP, N), L(-XF, .68, N), L(-XF, -.030, N)], T, .0102)
pan = tube([(XF, YC+.018, ZC), (XF, .335, ZC), (.190, .372, ZC), (-.190, .372, ZC), (-XF, .335, ZC), (-XF, YC+.018, ZC)], T, .0102)

# --- the frame -------------------------------------------------------------------------------------------------------
add("CH-715", "Back hoop", "blocks", hoop, "The shape of your back", "a pin in each corner lug", "lies on the bench", cut=[hole(L(s*.249, b, N), [-s, 0, 0], .036, .0031) for s in (1, -1) for b in (.07, .335)]+[rod(L(s*XF, .20, .085), [-a for a in V], .02, .0031) for s in (1, -1)]
    +[hole((s*.11, HY+.02, HZ), (0, -1, 0), .05, .0031) for s in (1, -1)]+[rod(L(s*.02, .775, N), [-a for a in U], .04, .0031) for s in (1, -1)]+[rod(L(s*.205, 0, N), AX, .04, .0031) for s in (1, -1)], carry="two-hand", made="bent steel tube, 25 mm", apart=al(.0, .0))
def block(s, ear):
    a = [LB(.180, .243, s-.02, s+.02, .046, .121)]
    return a+([LB(.243, .251, s-.02, s+.02, .088, .112), LB(.243, .272, s+.012, s+.02, .090, .110)] if ear else [])
def bcut(s, ear): return [LR(XF, s-.03, s+.03, N, T), LR(XG, s-.03, s+.03, NG, .0185), hole(L(.249, s, N), IN, .04, .0031)]+([LX(.24, .26, s, NG, .0051)] if ear else [])
add("CH-718-B", "Eared block", "blocks", block(.335, 1), "Same, with an ear: its ledge comes to rest on the strut", "one screw through block and tube", "tight on the tube", cut=bcut(.335, 1), way=[al(-.38)], mat="steel", made="aluminium", apart=al(-.03, .10), hands=True, **M)
add("CH-718-A", "Guide block", "blocks", block(.07, 0), "Runs down a guide tube when the seat strokes", "one screw through block and tube", "tight on the tube", cut=bcut(.07, 0), way=[al(-.12)], mat="dark", made="aluminium", apart=al(-.13, .06), **M)
for t, s, a in (("", .07, al(-.19, .06)), ("@upper", .335, al(-.09, .10))):
    add("CH-719"+t, "Guide bush", "blocks", [LR(XG, s-.02, s+.02, NG, .0185, .015)], "Bronze for the guide tube to slide in", "pressed into the block", "tight in its bore", way=[al(-.06)], tool="mallet", carry="pocket", mat="brass", made="bronze", apart=a, **M)
for t, s, a in (("@block", .07, al(-.13, .06)), ("@upper", .335, al(-.03, .10))):
    add("H-06025"+t, "M6 × 25 screw", "blocks", screw(L(.243, s, N), IN, .025, .006), "Fixes a block to the tube", "thread in the tube", "its thread", way=[(.05, 0, 0)], apart=tuple(p+q for p, q in zip(a, (.07, 0, 0))), **S, **M)
bar_b = [LB(-.243, .243, .185, .215, .0745, .0825)]; bar_p = [box(-.243, .243, .155, .185, ZC-.0205, ZC-.0125)]
add("CH-720", "Cross bar", "bar", bar_b, "Stiffens the back; the belt reel hangs on it", "two screws into the hoop", "lies on the hoop", cut=[rod(L(s*XF, .20, .09), [-a for a in V], .03, .0031) for s in (1, -1)]+[rod(L(s*.044, .20, .09), [-a for a in V], .03, .0031) for s in (1, -1)]+[rod(L(0, .20, .09), [-a for a in V], .03, .005)], way=[al(0, .10)], mat="dark", apart=al(0, .11))      # both cross bars have all five holes: one part
add("H-06025@bar", "M6 × 25 screw", "bar", screw(L(XF, .20, .0825), [-a for a in V], .025, .006), "Holds the cross bar", "thread in the hoop", "its thread", way=[al(0, .06)], apart=al(0, .16), **S, **M)
lug = [ball((XF, YC, ZC), .0165), rod((XF, YC, ZC), AY, .070, .0165), LR(XF, -.0455, .025, N, .0165)]
add("CH-717", "Corner lug", "lugs", lug, "Joins back and pan; the lap belt pulls on it", "a pin through each tube", "pushed onto the hoop's leg", cut=[rod((XF, YC+.018, ZC), AY, .06, T), LR(XF, -.030, .03, N, T), rod((.205, -.02, ZC), AX, .04, .003), LX(.205, .245, 0, N, .003), rod((.20, YC, ZC), AX, .050, .005)], way=[al(-.10)], mat="steel", made="cast steel", apart=(0, .0, -.13), **M)
add("D-06030", "Ø6 × 30 pin", "lugs", [LX(.210, .240, 0, N, .003)], "Locks the lug to the hoop", "driven through lug and tube", "tight in its hole", way=[(.06, 0, 0)], tool="mallet", carry="pocket", mat="yellow", apart=(.08, 0, -.13), **M)
P[0].cut += [LX(s*.225-.02, s*.225+.02, 0, N, .003) for s in (1, -1)]
add("CH-716", "Pan hoop", "pan", pan, "The shape you sit on", "a pin in each corner lug", "pushed into both lugs", cut=[rod((s*XF-.02, -.02, ZC), AX, .04, .003) for s in (1, -1)]+[rod((s*XF, .17, ZC-.02), UP, .02, .0031) for s in (1, -1)]+[rod((-XF, .28, ZC-.03), UP, .03, .0031)], way=[(0, .12, 0)], carry="two-hand", made="bent steel tube, 25 mm", apart=(0, .20, -.13))
add("D-06030@pan", "Ø6 × 30 pin", "pan", [rod((.210, -.02, ZC), AX, .030, .003)], "Locks the lug to the pan", "driven through lug and tube", "tight in its hole", way=[(.06, 0, 0)], tool="mallet", carry="pocket", mat="yellow", apart=(.08, .06, -.13), **M)
add("CH-720@pan", "Cross bar", "panbar", bar_p, "Stiffens the pan; the strap between your legs pulls on it", "two screws into the pan", "held up by hand until the first screw bites", cut=[rod((s*XF, .17, ZC-.03), UP, .03, .0031) for s in (1, -1)]+[rod((s*.044, .17, ZC-.03), UP, .03, .0031) for s in (1, -1)]+[rod((0, .17, ZC-.03), UP, .03, .005)], way=[(0, 0, -.10)], mat="dark", apart=(0, .20, -.23))
add("H-06025@panbar", "M6 × 25 screw", "panbar", screw((XF, .17, ZC-.0205), UP, .025, .006), "Holds the cross bar", "thread in the pan", "its thread", way=[(0, 0, -.06)], apart=(0, .20, -.28), **S, **M)
def web(m, t):                                                 # hooks over the front half of both tubes
    half = [m(s*.2255-.0145, s*.2255+.0145, t-.018, t+.018, N-T-.003, N) for s in (1, -1)]
    return [m(-.215, .215, t-.018, t+.018, N-T-.003, N-T)]+half
add("CH-721", "Web strap", "web", web(LB, WEB_B[0]), "Carries your back; it gives a little", "steel hooks over both tubes, stretched tight", "its first hook", cut=tube([L(XF, -.03, N), L(XF, .68, N)], T)+tube([L(-XF, -.03, N), L(-XF, .68, N)], T), way=[al(0, -.10)], at=[al(s-WEB_B[0]) for s in WEB_B], mat="green", made="woven belt, steel hooks", carry="pocket", apart=al(0, -.13))
add("CH-721@pan", "Web strap", "web", web(PB, WEB_P[0]), "Carries your weight", "steel hooks over both tubes", "its first hook", cut=tube([(XF, -.05, ZC), (XF, .40, ZC)], T)+tube([(-XF, -.05, ZC), (-XF, .40, ZC)], T), way=[(0, 0, .10)], at=[(0, t-WEB_P[0], 0) for t in WEB_P], mat="green", made="woven belt, steel hooks", carry="pocket", apart=(0, .20, -.03))

# --- the belt reel ---------------------------------------------------------------------------------------------------
RS, RN = .205, .115; PV = (RS+.033, RN+.022); XR = (.0365, .0415)          # shaft, the pawl's pivot, the ratchet wheel's plane
def sn(p): return L(0, *p)[1:]
def turn(p, c, a): x, y = p[0]-c[0], p[1]-c[1]; return (c[0]+x*math.cos(a)-y*math.sin(a), c[1]+x*math.sin(a)+y*math.cos(a))
def tip(r, l=.030): d = math.dist(PV, (RS, RN)); return math.acos((d*d+l*l-r*r)/(2*d*l))
FREE, HELD = tip(.0222), tip(.0182)                            # the pawl's angle off the line to the shaft: clear of the teeth, and in them
def pawl(a):
    e = [(RS-PV[0])/.03966, (RN-PV[1])/.03966]; q = turn((PV[0]+.030*e[0], PV[1]+.030*e[1]), PV, a); w = turn((PV[0]-.012*e[0], PV[1]-.012*e[1]), PV, a)
    f = ((q[0]-PV[0])/.030, (q[1]-PV[1])/.030); k = (-f[1], f[0]); m = lambda b, c: sn((PV[0]+b*f[0]+c*k[0], PV[1]+b*f[1]+c*k[1]))
    return [rod(L(XR[0], *PV), AX, .005, .006), prism([m(0, -.003), m(.024, -.003), m(.030, -.001), m(.030, .001), m(.024, .003), m(0, .003)], "x", *XR), prism([m(-.016, -.006), m(-.004, -.006), m(-.004, .006), m(-.016, .006)], "x", *XR)]
TOOTH = ((.015, -.0035), (.015, .0030), (.0205, .0030))              # steep face forward: the belt, pulled out, pushes it square against the pawl
teeth = [prism([sn(turn((RS+r, RN+o), (RS, RN), i*math.pi/6)) for r, o in TOOTH], "x", *XR) for i in range(12)]
add("CH-722", "Reel frame", "spool", [LB(-.051, .051, .165, .245, .0825, .0855)]+[LB(*sorted((s*.031, s*.036)), .165, .245, .0825, .145) for s in (1, -1)]+[LB(*sorted((s*.038, s*.050)), .19, .21, .0825, .0905) for s in (1, -1)], "Carries the shaft and the pawl", "two screws through the cross bar", "lies on the bench", cut=[LX(-.06, .06, RS, RN, .0052), LX(.03, .054, *PV, .003)]+[rod(L(s*.044, .20, .092), [-a for a in V], .02, .003) for s in (1, -1)], way=[al(0, .12)], mat="dark", apart=al(0, .30))
add("CH-723", "Spool", "spool", [LX(-.029, .029, RS, RN, .011)]+[LX(a, a+.0025, RS, RN, .028) for a in (-.029, .0265)], "The belt winds on it", "a flat on the shaft", "between the frame's two walls", cut=[LX(-.03, .03, RS, RN, .005)], way=[al(0, .09)], mat="steel", apart=al(0, .42))
add("CH-729", "Reel belt", "spool", [LX(-.020, .020, RS, RN, .026, .0112), LB(-.020, .020, RS, .475, .088, .0900), LB(-.078, .078, .47, .50, .0875, .0903)], "Joins both shoulder straps to the reel", "its end is caught in the spool", "wound on by hand", cut=[LB(*sorted((s*.0445, s*.0655)), .4815, .4885, .08, .10) for s in (1, -1)], way=[al(0, .09)], mat="red", made="woven belt with a steel yoke", apart=al(0, .54))
add("CH-724", "Reel shaft", "spool", [LX(-.046, .048, RS, RN, .005)], "Belt, ratchet and spring turn as one on it", "a spring ring at one end, the spring cover at the other", "in both walls", cut=[LX(.0418, .0432, RS, RN, .006, .0043)], way=[(.12, 0, 0)], mat="steel", carry="pocket", apart=al(0, .42)[:0]+(.17, *al(0, .42)[1:]))
add("CH-725", "Ratchet wheel", "ratchet", [LX(*XR, RS, RN, .0165)]+teeth, "Twelve teeth for the pawl to catch", "a flat on the shaft; a spring ring keeps it on", "on the shaft", cut=[LX(.03, .05, RS, RN, .005)], way=[(.05, 0, 0)], mat="steel", carry="pocket", made="hardened steel", apart=(.23, *al(0, .42)[1:]))
add("R-10", "Spring ring for Ø10", "ratchet", [LX(.0420, .0430, RS, RN, .0085, .0045)], "Keeps wheel and shaft in", "snaps into the shaft's groove", "its groove", way=[(.04, 0, 0)], mat="yellow", carry="pocket", made="spring steel", apart=(.28, *al(0, .42)[1:]))
add("D-06020", "Ø6 × 20 pin", "ratchet", [LX(.0325, .0525, *PV, .003)], "The pawl swings on it", "driven into the frame's wall", "tight in its hole", way=[(.05, 0, 0)], tool="mallet", mat="steel", carry="pocket", apart=(.33, *al(.10, .42)[1:]))
add("CH-726", "Weighted pawl", "ratchet", pawl(FREE), "Its weight holds it clear of the teeth; a jerk throws it in", "a push-on fit over the pin's ridge", "on its pin", cut=[LX(.03, .05, *PV, .003)], way=[(.05, 0, 0)], mat="brass", carry="pocket", apart=(.28, *al(.10, .42)[1:]))
add("CH-727", "Clock spring", "clock", [rod(L(-.0365, RS, RN), IN, .0085, .019, .006)], "Winds the slack back in", "its inner end in the shaft's slot, its outer end in the cover", "hooked on the shaft", way=[(-.05, 0, 0)], mat="steel", carry="pocket", made="spring steel strip", apart=(-.12, *al(0, .42)[1:]))
add("CH-728", "Spring cover", "clock", [rod(L(-.0363, RS, RN), IN, .0127, .022)], "Winds the spring up when you turn it, and closes it in", "a quarter turn under two studs", "pushed on by hand", cut=[rod(L(-.036, RS, RN), IN, .0105, .0195)], way=[(-.06, 0, 0)], mat="ochre", carry="pocket", apart=(-.19, *al(0, .42)[1:]))
add("H-06016", "M6 × 16 screw", "reelon", screw(L(.044, .20, .0745), V, .016, .006), "Holds the reel to the cross bar", "thread in the reel frame", "its thread", way=[al(0, -.05)], apart=al(0, .20), **S, **M)

# --- the crash struts -------------------------------------------------------------------------------------------------
E0, E1 = EYE
add("CH-713", "Strut rod", "rod", [LR(XS, -.040, .326, NG, .006), LX(XS-.010, XS+.010, E1, NG, .012)], "The seat hangs on its eye", "the piston on its other end", "lies on the bench", cut=[LX(.25, .28, E1, NG, .005)], way=[(.12, 0, 0)], mat="steel", apart=(.18, *al(.24, .0)[1:]), **M)
add("CH-714", "Strut cap", "rod", [LR(XS, -.025, 0, NG, .011), LR(XS, 0, .006, NG, .0135)], "Guides the rod and shuts the tube", "thread in the tube", "loose on the rod", cut=[LR(XS, -.03, .01, NG, .006)], way=[al(-.10)], mat="brass", carry="pocket", made="bronze", apart=(.18, *al(.14)[1:]), **M)
add("CH-712", "Piston", "rod", [LR(XS, -.040, -.025, NG, .0108)], "Pushes on the rings", "thread on the rod", "its thread", cut=[LR(XS, -.05, -.02, NG, .006)], way=[al(-.08)], mat="steel", carry="pocket", apart=(.18, *al(.10)[1:]), **M)
add("CH-711", "Crush ring", "rings", [LR(XS, -.160, -.130, NG, .0105, .0085)], "Folds up once, in a crash, and takes the blow", "stacked between tube and piston", "drops into the tube", way=[al(-.20)], at=[al(.03*i) for i in (3, 2, 1, 0)], mat="copper", carry="pocket", made="soft aluminium, copper coloured", apart=(.18, *al(-.02)[1:]), **M)
add("CH-710", "Strut tube", "rings", [LR(XS, -.174, 0, NG, .0135), LX(XS-.010, XS+.010, E0, NG, .012)], "Holds the rings in line", "the cap's thread", "slides over rod and rings", cut=[LR(XS, -.160, .01, NG, .011), LX(.25, .28, E0, NG, .005)], way=[al(-.25)], made="steel tube", apart=(.18, *al(-.11)[1:]), **M)

# --- base: rails, slide, lock, guides ---------------------------------------------------------------------------------
X, RY0, RY1 = .200, -.296, .292; PIN = (.171, .10); FLOOR = [(X, -.28), (X, .26)]; LOCK = [.06, .08, .10, .12, .14]; TX = (.171, .229)
lock_x = [s*(PIN[0]-X)+X for s in (1, -1)]
add("CH-701", "Floor rail", "rails", [box(X-.038, X+.038, RY0, RY1, F, F+.032)], "The seat slides in it", "two M12 into the cockpit's floor", "stands on the bench",
    cut=[box(X-.021, X+.021, RY0-.01, RY1+.01, F+.006, F+.027), box(X-.010, X+.010, RY0-.01, RY1+.01, F+.026, F+.033)]+[rod((x, y, F+.020), UP, .02, .013) for x, y in FLOOR]+[rod((x, y, F-.001), UP, .01, .0063) for x, y in FLOOR]
    +[rod((x, y, F+.016), UP, .02, .0048) for x in lock_x for y in LOCK]+[rod((x, y, F+.016), d, .021, .003) for x in TX for y, d in ((RY0, AY), (RY1, (0, -1, 0)))], way=[(0, 0, .12)], carry="two-hand", made="drawn aluminium", apart=(0, 0, -.30), **M)
def tie(y0, y1, z0, z1): return [box(-.238, .238, y0, y1, z0, z1)]
add("CH-703", "Tie bar", "rails", tie(RY0-.012, RY0, F, F+.032), "Holds the rails apart and stops the slide", "two screws in each rail", "stands behind the rails", cut=[rod((s*x, RY0-.02, F+.016), AY, .03, .003) for s in (1, -1) for x in TX], way=[(0, -.08, 0)], mat="dark", made="aluminium", apart=(0, -.12, -.30))
add("H-06025@rear", "M6 × 25 screw", "rails", screw((TX[0], RY0-.012, F+.016), AY, .025, .006), "Holds a tie bar", "thread in the rail", "its thread", way=[(0, -.05, 0)], at=((0, 0, 0), (TX[1]-TX[0], 0, 0)), apart=(0, -.17, -.30), **S, **M)
bz = F+.054                                                    # top of the slide beam
ear = [box(.243, .251, YC-.019, YC+.015, F+.040, F+.087)]; EY, EZ = L(0, E0, NG)[1:]
add("CH-702", "Slide beam", "slide", [box(X-.0195, X+.0195, -.20, .20, F+.019, F+.0265), box(X-.008, X+.008, -.20, .20, F+.0265, F+.034), box(.155, .245, -.20, .20, F+.034, bz), LR(XG, -.215, -.155, NG, .022), rod((*PIN, bz), UP, .028, .010), box(.184, .200, .010, .030, bz, F+.107), box(.243, .251, EY-.013, EY+.013, F+.040, EZ+.013)],
    "Runs in the rail and carries everything above", "its foot is caught in the rail", "in the rail's slot", cut=[LR(XG, -.20, -.14, NG, .015), LX(.17, .23, -.178, NG, .004), rod((*PIN, F+.03), UP, .02, .0048), rod((*PIN, F+.042), UP, .05, .0078), rod((.17, .020, F+.099), AX, .032, .004), LX(.24, .26, E0, NG, .005)]
    +[rod((x, y, F+.035), UP, .03, .003) for x in TX for y in (-.174, .151)], way=[(0, .45, 0)], mat="steel", made="steel", carry="two-hand", apart=(0, 0, -.22), hands=True, **M)
for t, y, a in (("@slide", -.190, (0, -.0, -.13)), ("@slide2", .135, (0, 0, -.13))):
    add("CH-703"+t, "Tie bar", "bridge", tie(y, y+.032, bz, bz+.012), "Makes the two beams one slide", "two screws in each beam", "lies on the beams", cut=[rod((s*x, y+.016, bz-.001), UP, .02, .003) for s in (1, -1) for x in TX], way=[(0, .0, .06)], mat="dark", made="aluminium", apart=a)
add("H-06025@slide", "M6 × 25 screw", "bridge", screw((TX[0], -.174, bz+.012), DOWN, .025, .006), "Holds a tie bar", "thread in the beam", "its thread", way=[(0, 0, .05)], at=[(x, y, 0) for x in (0, TX[1]-TX[0]) for y in (0, .325)], apart=(0, 0, -.09), **S, **M)
add("CH-704", "Lock pin", "lock", [rod((*PIN, F+.018), UP, .102, .0045), rod((*PIN, F+.042), UP, .004, .0075)], "Drops into one of five holes and stops the slide", "caught under its cap", "stands in its hole", way=[(0, 0, .06)], cut=[rod((PIN[0], PIN[1]-.01, F+.114), AY, .02, .0016)], mat="yellow", carry="pocket", made="hardened steel", apart=(0, 0, -.15), **M)
add("CH-705", "Click spring", "lock", [rod((*PIN, F+.046), UP, .029, .0073, .005)], "Pushes the pin down", "squeezed by the cap", "round the pin", way=[(0, 0, .08)], mat="steel", carry="pocket", made="spring steel", apart=(0, 0, -.12), **M)
add("CH-706", "Spring cap", "lock", [rod((*PIN, F+.075), UP, .007, .0078), rod((*PIN, F+.082), UP, .005, .0105)], "Holds spring and pin in", "thread in the beam", "its thread", cut=[rod((*PIN, F+.07), UP, .02, .0048)], way=[(0, 0, .08)], mat="ochre", carry="pocket", apart=(0, 0, -.09), **M)
arm = lambda s: [box(*sorted((s*.161, s*.181)), .028, .335, F+.096, F+.102), box(*sorted((s*.176, s*.1835)), .010, .030, F+.087, F+.111)]
add("CH-707", "Pull bar", "pull", arm(1)+arm(-1)+[rod((-.181, .335, F+.099), AX, .362, .008)], "Lift it and both lock pins come up", "two pivot screws; a split pin over each lock pin", "lies on the caps, over both pins", cut=[box(*sorted((s*.1655, s*.1765)), .088, .112, F+.09, F+.11) for s in (1, -1)]+[rod((-.19, .020, F+.099), AX, .38, .004)], way=[(0, 0, .04)], mat="yellow", carry="hand", apart=(0, .22, -.10))
add("H-08025", "M8 × 25 screw", "pull", screw((.176, .020, F+.099), AX, .025, .008), "The bar turns on it", "thread in the beam's post", "its thread", way=[(-.04, 0, 0)], apart=(-.06, .10, -.10), **S, **M)
add("P-03020", "Ø3 × 20 split pin", "pull", [rod((PIN[0], PIN[1]-.010, F+.114), AY, .020, .0015)], "The bar lifts the lock pin by it", "legs bent apart", "through the pin's hole", way=[(0, .04, 0)], mat="steel", carry="pocket", apart=(0, .16, -.06), **M)
add("CH-703@front", "Tie bar", "front", tie(RY1, RY1+.012, F, F+.032), "Closes the rails: the slide can't come out", "two screws in each rail", "stands against the rails", cut=[rod((s*x, RY1-.01, F+.016), AY, .03, .003) for s in (1, -1) for x in TX], way=[(0, .08, 0)], mat="dark", made="aluminium", apart=(0, .16, -.30))
add("H-06025@front", "M6 × 25 screw", "front", screw((TX[0], RY1+.012, F+.016), (0, -1, 0), .025, .006), "Holds a tie bar", "thread in the rail", "its thread", way=[(0, .05, 0)], at=((0, 0, 0), (TX[1]-TX[0], 0, 0)), apart=(0, .21, -.30), **S, **M)
add("CH-708", "Guide tube", "guides", [LR(XG, -.20, .39, NG, .015, .011), LR(XG, .385, .42, NG, .015)], "Lets the seat move one way only: down along the back", "a pin through foot and tube", "stands in its socket", cut=[LX(.17, .23, -.178, NG, .004), LR(XG, .40, .43, NG, .003)], way=[al(.60)], mat="steel", carry="hand", made="polished steel tube", apart=al(.08, .22), **M)
add("D-08040", "Ø8 × 40 pin", "guides", [LX(.180, .220, -.178, NG, .004)], "Locks the guide's foot", "driven through the socket", "tight in its hole", way=[(-.06, 0, 0)], tool="mallet", mat="yellow", carry="pocket", apart=(-.07, *al(-.04, .22)[1:]), **M)
SC = lambda s, x0, t: [rod((x0, *L(0, s, NG)[1:]), IN, .035, .005, m=10), rod((x0, *L(0, s, NG)[1:]), AX, .010, .0075, m=12)]
def wash(s): return [rod((.2755, *L(0, s, NG)[1:]), AX, .002, .010, .0052)]
add("H-10035@low", "M10 × 35 screw", "feet", SC(E0, .2775, 0), "The strut's lower hinge", "thread in the beam's ear", "its thread", way=[(.05, 0, 0)], apart=(.26, *al(-.11)[1:]), **S, **M)
add("W-10@low", "M10 washer", "feet", wash(E0), "Under the hinge screw's head", "under the screw", "on the screw", way=[(.05, 0, 0)], mat="steel", carry="pocket", apart=(.225, *al(-.11)[1:]), **M)
add("H-10035", "M10 × 35 screw", "drop", SC(E1, .2775, 0), "The strut's upper hinge", "thread in the block's ear", "its thread", way=[(.05, 0, 0)], apart=(.26, *al(.24)[1:]), **S, **M)
add("W-10", "M10 washer", "drop", wash(E1), "Under the hinge screw's head", "under the screw", "on the screw", way=[(.05, 0, 0)], mat="steel", carry="pocket", apart=(.225, *al(.24)[1:]), **M)
add("CH-709", "Guide head", "drop", [LR(s*XG, .395, .432, NG, .018) for s in (1, -1)]+[LB(-.19, .19, .40, .428, .099, .111)], "Ties both guides together; the seat can't come off the top", "a screw down each guide", "sits on both tubes", cut=[LR(s*XG, .39, .42, NG, .015) for s in (1, -1)]+[LR(s*XG, .41, .44, NG, .003) for s in (1, -1)], way=[al(.10)], mat="dark", made="aluminium", apart=al(.17, .22))
add("H-06025@head", "M6 × 25 screw", "drop", screw(L(XG, .432, NG), [-a for a in U], .025, .006), "Holds the guide head", "thread in the guide", "its thread", way=[al(.05)], apart=al(.24, .22), **S, **M)

# --- pads --------------------------------------------------------------------------------------------------------------
add("CH-734", "Seat pad", "pads", [box(-.195, .195, .012, .392, 12.906, 12.950), box(-.17, .17, .3865, .398, 12.886, 12.907)], "You sit on it", "its lip over the pan's front; two press studs", "its lip", cut=[box(-.022, .022, .190, .206, 12.88, 12.96)], way=[(0, 0, .16)], carry="hand", mat="leather", made="foam in a leather cover", apart=(0, .20, .12))
add("CH-735", "Back pad", "pads", [LB(-.195, .195, .03, .66, 0, .0455)]+[LB(*sorted((s*.14, s*.16)), .65, .757, .040, .0455) for s in (1, -1)]+[LB(*sorted((s*.14, s*.16)), .7535, .757, .040, .078) for s in (1, -1)], "You lean on it", "two hooks over the hoop; two press studs", "hangs by its hooks", way=[al(.03, -.10), al(.03, 0)], carry="hand", mat="leather", made="foam in a leather cover", apart=al(0, -.30))
def bolster(m, c): return [m(.2445, .2885, c-.15, c+.15, -.030, .044)]+[g for t in (-.064, .064) for g in (m(.2420, .2640, c+t-.008, c+t+.008, .040, .076), m(.2255, .2425, c+t-.008, c+t+.008, .0465, .0775))]
for t, m, c, cut, a in (("", PB, .188, tube([(XF, -.05, ZC), (XF, .40, ZC)], T), (.14, .20, .06)), ("@back", LB, .24, tube([L(XF, -.05, N), L(XF, .7, N)], T), (.17, *al(0, -.20)[1:]))):
    add("CH-737"+t, "Bolster", "bolster", bolster(m, c), "Holds you from the side; the same four all round", "two spring clips over the tube", "its clips", cut=cut, way=[(.06, 0, 0)], mat="leather", made="foam in a leather cover, steel clips", apart=a, **M)

# --- harness -----------------------------------------------------------------------------------------------------------
BZ, OUTB = 13.06, .040                                         # middle of the buckle; how far the tongues are drawn short of it
def tongue(o): return [o(.016, .046, -.011, .011, .206, .209), o(.0447, .066, -.017, .017, .206, .209)], [o(.0225, .0295, -.0035, .0035, .20, .215), o(.0496, .0564, -.0106, .0106, .20, .215)]
lap = lambda a0, a1, b0, b1, y0, y1: box(a0+OUTB, a1+OUTB, y0, y1, BZ-.016+b0, BZ-.016+b1)
sho = lambda a0, a1, b0, b1, y0, y1: box(.0185+b0, .0185+b1, y0, y1, BZ+a0+OUTB, BZ+a1+OUTB)
def lock(o): return [o(.045, .061, -.015, .015, .2095, .212), o(.0502, .0558, -.010, .010, .2010, .2100)]
add("CH-740", "Leg strap", "lap", [box(-.015, .015, .155, .199, ZC-.0125, ZC-.0095), box(-.015, .015, .197, .199, ZC-.0125, BZ-.040), box(-.020, .020, .195, .201, BZ-.043, BZ-.037)], "Stops you sliding out under the lap belt; the buckle sits on it", "one screw into the pan's cross bar", "its plate lies on the bar", cut=[rod((0, .17, ZC-.02), UP, .02, .005)], way=[(0, -.0, .16)], mat="red", made="woven belt, steel ends", apart=(0, .20, .02))
add("H-10035@leg", "M10 × 35 screw", "lap", screw((0, .17, ZC-.0095), DOWN, .035, .010), "Anchors the leg strap", "thread in the cross bar", "its thread", way=[(0, 0, .06)], apart=(0, .15, .02), **S)
a0, a1 = (.205, YC, ZC), (.205, .075, 13.012); a2 = (.0930, .2040, BZ-.016)
add("CH-738", "Lap strap", "lap", [rod((.2035, YC, ZC), AX, .003, .014), hang(a0, a1, .030), hang((.205, .073, 13.011), a2, .030), box(.082, .101, .2030, .2050, BZ-.031, BZ-.001)], "Holds your hips", "a swivel screw into the corner lug", "its eye on the screw", cut=[rod((.19, YC, ZC), AX, .03, .0052), box(.0895, .0965, .19, .2075, BZ-.0265, BZ-.0055)], way=[(-.0, .05, .10), (-.012, 0, 0)], mat="red", made="woven belt, steel eye", apart=(-.0, .13, .16), **M).soft = "a belt lies either way round"
add("H-10035@lap", "Lap anchor, M10 × 35", "lap", screw((.2035, YC, ZC), AX, .035, .010), "The lap belt pulls on it", "thread in the corner lug", "its thread", way=[(-.05, 0, 0)], apart=(-.08, .06, .10), **S, **M)
XH, NB = .055, .0855; pz = BZ+.0532+OUTB
A, B, D = L(XH, .7610, N), L(XH, .7540, NB), L(XH, .476, NB); H1, H2, H3 = (.0185, .204, pz-.010), (XH, .155, 13.45), (XH, -.13, 13.700)
flat = lambda a, b: bar(a, b, .030, .002, V)
add("CH-739", "Shoulder strap", "shoulder", [flat(H1, H2), flat(H2, H3), flat(H3, A), flat(A, B), LB(XH-.015, XH+.015, .474, .7545, NB-.001, NB+.001), box(.0035, .0335, .2030, .2050, pz-.012, pz+.008)], "Holds your chest back", "a strap lock at each end", "hangs over the hoop", cut=[LB(XH-.0105, XH+.0105, .4815, .4885, .06, .10), box(.0080, .0290, .18, .2055, pz-.0035, pz+.0035)], way=[al(.30)], mat="red", made="woven belt", apart=(.10, *al(.10, -.40)[1:]), **M).soft = "a belt lies either way round"
def ylock(): return [LB(XH-.015, XH+.015, .477, .493, .0905, .0930), LB(XH-.010, XH+.010, .4822, .4878, .0820, .0910)]
add("CH-743@yoke", "Strap lock", "shoulder", ylock(), "Pins a strap to the plate behind it", "its bar snaps through both slots", "pushed through by hand", way=[al(0, .05)], mat="yellow", carry="pocket", made="spring steel", apart=al(0, .54), **M)
add("CH-741", "Strap guide", "guide", [LB(-.088, .088, .7665, .773, .050, .074)]+[LB(a, b, .744, .768, .050, .074) for a, b in ((-.088, -.075), (-.035, .035), (.075, .088))], "Keeps the straps on your shoulders", "two screws into the hoop", "sits astride the hoop", cut=[rod(L(-.17, TOP, N), AX, .34, T)]+[LR(s*.02, .74, .78, N, .003) for s in (1, -1)], way=[al(.08)], mat="steel", made="polished steel", apart=al(.18, -.10))
add("H-06040", "M6 × 40 screw", "guide", screw(L(.02, .773, N), [-a for a in U], .040, .006), "Holds the strap guide", "thread in the hoop", "its thread", way=[al(.06)], apart=al(.25, -.10), **S, **M)
for t, o, w, a in (("", lap, (.05, 0, 0), (.10, .22, .12)), ("@shoulder", sho, (0, 0, .05), (.05, .26, .26))):
    add_, cut_ = tongue(o); add("CH-742"+t, "Tongue", "tongues", add_, "Clicks into the buckle; four alike", "a strap lock through both slots", "held against its strap", cut=cut_, way=[(0, .06, 0)], mat="steel", carry="pocket", made="hardened steel", apart=a, **M)
    add("CH-743"+t, "Strap lock", "tongues", lock(o), "Pins strap and tongue together", "its bar snaps through both slots", "pushed through by hand", way=[(0, .08, 0)], mat="yellow", carry="pocket", made="spring steel", apart=(a[0], a[1]+.07, a[2]), **M)
w = .0125
bx = [box(-.044, .044, .190, .193, BZ-.046, BZ+.042), box(-.044, -.041, .190, .211, BZ-.046, BZ+.042), box(.041, .044, .190, .211, BZ-.046, BZ+.042), box(-.044, .044, .190, .211, BZ+.039, BZ+.042), box(-.044, .044, .190, .211, BZ-.046, BZ-.0435)]+[box(*sorted((s*.031, s*.042)), .192, .211, BZ-.045, BZ-.032) for s in (1, -1)]
add("CH-744", "Buckle box", "buckle", bx, "Everything clicks into it", "hangs on the leg strap's steel end; the cover shuts it in", "hooked on the strap", cut=[box(-.016, .016, .1955, .22, BZ-.05, BZ-.042)]+[box(*sorted((s*.040, s*.046)), .2050, .2105, BZ-.016-w, BZ-.016+w) for s in (1, -1)]+[box(s*.0185-w, s*.0185+w, .2050, .2105, BZ+.038, BZ+.043) for s in (1, -1)]+[rod((s*.0365, .195, BZ-.0385), AY, .02, .003) for s in (1, -1)], way=[(0, -.05, .0)], mat="dark", made="steel", apart=(0, .08, .10))
add("CH-746", "Buckle spring", "buckle", [rod((0, .193, BZ), AY, .008, .012, .009)], "Pushes the latch plate forward", "squeezed under the plate", "stands in the box", way=[(0, .06, 0)], mat="steel", carry="pocket", made="spring steel", apart=(0, .20, .10))
add("CH-745", "Latch plate", "buckle", [box(-.038, .038, .201, .204, BZ-.030, BZ+.037)]+[prism([(s*.0232, .2035), (s*.0288, .2035), (s*.0288, .2055), (s*.0252, .210), (s*.0232, .210)], "z", BZ-.019, BZ-.013) for s in (1, -1)]+[prism([(.2035, BZ+.0232), (.2035, BZ+.0288), (.2055, BZ+.0288), (.210, BZ+.0252), (.210, BZ+.0232)], "x", s*.0185-.003, s*.0185+.003) for s in (1, -1)], "Four sloped pins: a tongue pushes them down, they spring up through its hole", "caught under the cover", "lies on the spring", way=[(0, .06, 0)], mat="brass", carry="pocket", made="hardened steel, brass coloured", apart=(0, .30, .10))
add("CH-747", "Release button", "buckle", [rod((0, .204, BZ), AY, .0055, .006), rod((0, .2095, BZ), AY, .0015, .015), rod((0, .211, BZ), AY, .010, .013)], "Pushes the plate back: all four tongues let go", "its rim is caught under the cover", "stands on the plate", way=[(0, .06, 0)], mat="yellow", carry="pocket", made="aluminium", apart=(0, .40, .10))
add("CH-748", "Buckle cover", "buckle", [box(-.044, .044, .211, .214, BZ-.046, BZ+.042)], "Shuts the buckle", "two screws", "pressed on by hand until a screw bites", cut=[rod((0, .21, BZ), AY, .01, .0135)]+[rod((s*.0365, .205, BZ-.0385), AY, .02, .003) for s in (1, -1)], way=[(0, .06, 0)], mat="steel", carry="pocket", apart=(0, .48, .10))
add("H-06016@buckle", "M6 × 16 screw", "buckle", screw((.0365, .214, BZ-.0385), (0, -1, 0), .016, .006), "Holds the buckle's cover", "thread in the box", "its thread", way=[(0, .05, 0)], apart=(0, .54, .10), **S, **M)

# --- headrest ----------------------------------------------------------------------------------------------------------
HX, PY = .110, -.315; HR = 13.755                               # the posts, and the lower edge of the headrest at its lowest click
add("CH-730", "Headrest block", "hblock", [box(HX-.018, HX+.018, -.333, HY, HZ-.034, HZ+.034), rod((HX+.010, PY, HZ), AX, .044, .0105)], "A post slides through it and clicks", "one screw through the hoop", "its half-round seat on the hoop", cut=[rod((.08, HY, HZ), AX, .06, T), rod((HX, PY, HZ-.05), UP, .1, .008), rod((HX, PY, HZ), AX, .018, .0042), rod((HX+.0135, PY, HZ), AX, .05, .0078), rod((HX, HY, HZ), (0, -1, 0), .030, .003)], way=[(0, -.08, 0)], mat="dark", made="aluminium", apart=(0, -.16, .06), **M)
add("H-06040@headrest", "M6 × 40 screw", "hblock", screw((HX, HY+T, HZ), (0, -1, 0), .040, .006), "Holds a headrest block", "thread in the block", "its thread", way=[(0, .05, 0)], apart=(0, .10, .06), **S, **M)
add("CH-733", "Click plunger", "hblock", [rod((HX+.0065, PY, HZ), AX, .012, .004), rod((HX+.0140, PY, HZ), AX, .004, .0075)], "Its round nose drops into the post's grooves", "caught under its cap", "in its bore", way=[(.07, 0, 0)], mat="yellow", carry="pocket", made="hardened steel", apart=(.06, -.16, .06), **M)
add("CH-705@headrest", "Click spring", "hblock", [rod((HX+.0180, PY, HZ), AX, .029, .0073, .005)], "Pushes the plunger into the groove", "squeezed by the cap", "behind the plunger", way=[(.07, 0, 0)], mat="steel", carry="pocket", made="spring steel", apart=(.10, -.16, .06), **M)
add("CH-706@headrest", "Spring cap", "hblock", [rod((HX+.047, PY, HZ), AX, .007, .0078), rod((HX+.054, PY, HZ), AX, .005, .0105)], "Holds spring and plunger in", "thread in the block", "its thread", cut=[rod((HX+.04, PY, HZ), AX, .03, .0048)], way=[(.07, 0, 0)], mat="ochre", carry="pocket", apart=(.15, -.16, .06), **M)
add("CH-731", "Headrest post", "posts", [rod((HX, PY, HZ-.449), UP, .600, .008)], "Eleven grooves, 40 mm apart: eleven heights", "thread in the headrest plate", "the plunger's click", cut=[rod((HX, PY, HZ-.04*i-.004), UP, .008, .010, .0062) for i in range(11)], way=[(0, 0, .55)], mat="steel", made="polished steel", apart=(0, -.16, .30), **M)
add("CH-732", "Headrest plate", "posts", [box(-.135, .135, -.327, -.303, HR, HR+.170)], "Carries the pad", "thread on both posts", "its threads", cut=[rod((s*HX, PY, HR-.001), UP, HZ+.151-HR+.001, .008) for s in (1, -1)], way=[(0, 0, .10)], mat="dark", made="aluminium", apart=(0, -.16, .42))
add("CH-736", "Headrest pad", "posts", [box(-.120, .120, -.303, -.268, HR-.003, HR+.176), box(-.110, .110, -.332, -.303, HR+.170, HR+.176), box(-.110, .110, -.332, -.327, HR+.150, HR+.176)], "Your helmet rests on it", "hooks over the plate; two press studs", "its hook", way=[(0, 0, .08)], mat="leather", made="foam in a leather cover", apart=(0, -.03, .42))

# --- the suit plug and the floor screws ---------------------------------------------------------------------------------
add("CH-749-A", "Suit socket", "suit", [box(-.245, -.205, .262, .298, ZC-.034, ZC-.006), rod((-.225, .298, ZC-.024), AY, .014, .0095)], "The pilot's suit plugs in here", "one screw up into the pan tube", "its half-round seat under the tube", cut=[rod((-XF, .2, ZC), AY, .15, T), rod((-XF, .28, ZC-.04), UP, .04, .003)], way=[(0, 0, -.06)], mat="brass", carry="pocket", made="sealed connector", ready="a sealed connector, bought tested", apart=(-.12, .20, -.16))
add("H-06025@suit", "M6 × 25 screw", "suit", screw((-XF, .28, ZC-.034), UP, .025, .006), "Holds the suit socket", "thread in the pan tube", "its thread", way=[(0, 0, -.05)], apart=(-.12, .20, -.22), **S)
add("CH-749-B", "Suit lead", "suit", tube([(-.238, .262, ZC-.028), (-.238, .10, ZC-.034), (-.264, .04, ZC-.060), (-.264, .04, ZC-.08)], .004)+[rod((-.264, .04, ZC-.125), UP, .05, .010)], "Power, air sensor and voice for the suit", "plugs into the socket's back", "its plug", way=[(-.0, -.06, -.0)], mat="copper", made="braided cable with a plug", apart=(-.20, .06, -.10))
add("H-12040", "M12 × 40 screw", "bolt", screw((X, -.28, F+.0085), DOWN, .040, .012), "Holds the seat to the cockpit", "thread in the cockpit's floor", "its thread", way=[(0, 0, .04)], at=((0, 0, 0), (0, .54, 0)), apart=(0, 0, -.18), **S, **M)
add("W-12", "M12 washer", "bolt", [rod((X, -.28, F+.006), UP, .0025, .012, .0062)], "Under a floor screw's head", "under the screw", "lies in the rail", way=[(0, 0, .04)], at=((0, 0, 0), (0, .54, 0)), mat="steel", carry="pocket", apart=(0, 0, -.21), **M)
P.sort(key=lambda p: p.pn == "H-12040")                        # washers before their screws
order = {"W-10": "H-10035", "W-10@low": "H-10035@low"}
for w_, h in order.items():
    i, j = [next(k for k, p in enumerate(P) if p.pn == n) for n in (w_, h)]
    if i > j: P[i], P[j] = P[j], P[i]

b = "bench"
G = [Page("blocks", "Back hoop and guide blocks", "press and slide", b, "Slide the four guide blocks onto the back hoop first.", "One bent tube, and you already see a seat's back. Four blocks with bronze in them; two have an ear."),
     Page("bar", "Cross bar", "bolts", b, "Bolt the cross bar to the back hoop first.", "The back is stiff."),
     Page("lugs", "Corner lugs", "mallet", b, "Drive a corner lug onto each leg first.", "Two steel elbows point forward, waiting for the pan."),
     Page("pan", "Pan hoop", "push in and pin", b, "Pin the pan hoop into the lugs first.", "It stands up: a chair, drawn in tube."),
     Page("panbar", "Pan bar", "bolts from below", b, "Bolt the pan's cross bar on first.", "The same bar again, now under the pan."),
     Page("web", "Webbing", "stretch and hook", b, "Hook on the eight web straps first.", "Each strap snaps tight. Push a hand into them: they give."),
     Page("spool", "Reel: spool", "wind by hand", b, "Fit spool, belt and shaft into the reel frame first.", "The belt goes round the spool, the shaft goes through both.", waits=[]),
     Page("ratchet", "Reel: ratchet and pawl", "slide and snap", b, "Fit the ratchet wheel and the pawl first.", "Pull the belt slowly: teeth run past the pawl."),
     Page("clock", "Reel: clock spring", "quarter turn", b, "Fit the clock spring and its cover first.", "Twist the cover and the belt winds itself in.", extra=10),
     Page("tug", "Tug test", "pull", b, "Pull the reel's belt slowly, then jerk the belt.", "Slowly, it follows your hand. Jerk it: the pawl drops in and it stops dead.", kind="test", extra=20),
     Page("reelon", "Reel on the back", "bolts", b, "Bolt the reel to the cross bar first.", "The belt's yoke hangs behind the back.", waits=["web", "tug"]),
     Page("rod", "Strut: rod and piston", "wind on", b, "Wind a piston onto each strut rod first.", "A rod with an eye, a cap loose on it, a piston on the end.", waits=[]),
     Page("rings", "Strut: crush rings", "drop in", b, "Drop four crush rings into each strut tube first.", "Four copper rings, thin enough to dent with a thumb. They are what saves the pilot's back.", extra=10),
     Page("rails", "Floor rails", "bolts", b, "Bolt the rear tie bar to both rails first.", "Two rails with a row of holes, open in front.", waits=[]),
     Page("slide", "Slide beams", "slide", b, "Slide a beam into each rail first.", "They run right to the back and clack."),
     Page("bridge", "Slide ties", "bolts", b, "Tie the two slide beams together first.", "Now both run as one."),
     Page("lock", "Lock pins", "drop in and wind", b, "Fit both lock pins first.", "Each pin snaps down into a hole. The slide won't move any more."),
     Page("pull", "Pull bar", "hook over and pin", b, "Fit the pull bar over the lock pins first.", "A yellow bar right across. Lift it: both pins rise."),
     Page("front", "Front tie bar", "bolts", b, "Bolt the front tie bar on first.", "The slide can't come out any more."),
     Page("clicks", "Five clicks", "lift and push", b, "Lift the pull bar and push the slide to its front hole.", "Let go anywhere: it runs to the next hole and clicks.", kind="test", extra=20),
     Page("guides", "Guide tubes", "mallet", b, "Pin both guide tubes into their sockets first.", "Two polished tubes lean back, like the seat they wait for."),
     Page("feet", "Strut feet", "bolts", b, "Bolt a strut to each beam first.", "The struts stand beside the guides.", waits=["guides", "rings"]),
     Page("drop", "Seat onto its guides", "lower and bolt", b, "Lower the seat frame over both guide tubes first.", "It slides down with a sigh and stops by itself: each ear rests on a strut. The guide head shuts the top.", waits=["reelon", "feet"], extra=25),
     Page("lap", "Leg strap and lap straps", "bolts", b, "Bolt on the leg strap and both lap straps first.", "One red strap stands up through the pan; two more swing on the corners."),
     Page("pads", "Seat and back pads", "hook and press", b, "Hook on the seat pad and the back pad first.", "The tube disappears. It is a seat."),
     Page("bolster", "Bolsters", "snap", b, "Snap on the four bolsters first.", "Four times the same one: two beside your hips, two beside your ribs."),
     Page("shoulder", "Shoulder straps", "lay over and snap", b, "Snap both shoulder straps to the reel's yoke first.", "Pull one down: the reel lets it out and takes it back.", waits=["bolster"]),
     Page("guide", "Strap guide", "bolts", b, "Bolt the strap guide over the straps first.", "The straps stay where your shoulders will be."),
     Page("hblock", "Headrest blocks", "drop in and wind", b, "Fit both headrest blocks to the hoop first.", "The same spring and cap as the lock pins."),
     Page("posts", "Headrest", "push down", b, "Push the headrest onto its posts first.", "Click, click, click: eleven heights.", extra=15),
     Page("tongues", "Tongues", "snap", b, "Snap a tongue onto each strap first.", "Four steel tongues, all alike.", waits=["guide", "lap"]),
     Page("buckle", "Buckle", "stack and bolt", b, "Close the buckle first.", "Box, spring, plate with four pins, button, cover. Press it: the pins sink."),
     Page("suit", "Suit socket", "plug", b, "Fit the suit socket under the pan first.", "A socket by your left knee, a loose lead to the floor.", waits=["panbar", "front"]),
     Page("sit", "Sit down", "sit and buckle", b, "Sit in the seat and click in all four tongues.", "Four clicks. Lean forward slowly and the reel lets you; throw yourself forward and it doesn't. Press the button, and all four fall away.", waits=["buckle", "posts", "suit", "drop"], kind="test", extra=60),
     Page("carry", "Into the cockpit", "carry", "floor", "Lay the straps on the pad and carry the seat to the cockpit.", "Over the sill, upright, right to the back, then down.", kind="carry", extra=40),
     Page("bolt", "Floor screws", "bolts", "floor", "Bolt the seat to the cockpit's floor first.", "Four screws through round windows in the rails. Your place.")]
w0, zc = .0075, F+.0
def slabs():                                                    # the cockpit's floor with its four thread holes left open, sill, lintel, sides of the way in, walls, rear wall and pad, roof
    xs = [-.58, -X-w0, -X+w0, X-w0, X+w0, .58]; ys = [-.43, -.28-w0, -.28+w0, .26-w0, .26+w0, .92]
    f = [box(xs[i], xs[i+1], ys[j], ys[j+1], F-.05, F) for i in range(5) for j in range(5) if not (i % 2 and j % 2)]
    return f+[box(-.70, .70, .92, 1.0, 12.55, 13.0), box(-.70, .70, .92, 1.0, 14.40, 14.75), box(-.70, -.48, .92, 1.0, 13.0, 14.4), box(.48, .70, .92, 1.0, 13.0, 14.4), box(-.70, -.58, -.55, .92, 12.55, 14.63), box(.58, .70, -.55, .92, 12.55, 14.63), box(-.7, .7, -.55, -.43, 12.55, 14.75), box(-.7, .7, -.43, .92, 14.63, 14.75)]
FIX = slabs(); GO = .37; MOUNT = [(0, 1.6-.2*i, GO) for i in range(9)]
STILL = {"CH-701", "CH-703", "CH-703@front", "H-06025@rear", "H-06025@front", "H-12040", "W-12"}                                 # stays on the floor when the slide moves
BASE = STILL | {"CH-702", "CH-703@slide", "CH-703@slide2", "H-06025@slide", "CH-704", "CH-705", "CH-706", "CH-707", "H-08025", "P-03020", "CH-708", "D-08040", "CH-709", "H-06025@head", "CH-710", "CH-711", "CH-714", "H-10035@low", "W-10@low"}
ALL = {p.pn for p in P}; BUCKET = ALL-BASE; HEAD = {"CH-731", "CH-732", "CH-736"}; NOFLOOR = {f"neighbour {i+1}" for i in range(len(FIX))}
SUB = Sub("seat", "Pilot's seat", (701, 749), (-.29, .29, -.42, .44, F-.05, 14.45), G, P, fits=[("CH-729", "CH-723", "the belt is wound on, which a straight way in can't show; turning() checks it at rest"), ("CH-734", "CH-738", "the soft lap strap is held aside while the pad goes in; turning() checks both at rest")], fixed=FIX, mount=MOUNT, moves=[
    ("the slide goes forward", ALL-STILL-{"CH-704"}, lambda t: (0, .04*t, 0), {"CH-704"}), ("the slide goes back", ALL-STILL-{"CH-704"}, lambda t: (0, -.04*t, 0), {"CH-704"}),
    ("the seat strokes down in a crash", BUCKET, lambda t: al(-STROKE*t), {"CH-711"}), ("the headrest rises", HEAD, lambda t: (0, 0, .40*t), {"CH-733"}),
    ("the lock pins rise", {"CH-704", "P-03020"}, lambda t: (0, 0, .015*t), {"CH-705", "CH-707"}), ("the button is pressed", {"CH-745", "CH-747"}, lambda t: (0, -.005*t, 0), {"CH-746"}),
    ("the seat is lowered onto its guides", {p.pn for p in P if p.page in ("blocks", "bar", "lugs", "pan", "panbar", "web", "spool", "ratchet", "clock", "reelon")}, lambda t: al(.42*(1-t)), (ALL-BASE-{"CH-713"}) | {"CH-709", "H-06025@head"})], view=(38, 20))

def turning():
    """Movements that turn, and the tongues: what the kit's straight moves can't show."""
    by = {p.pn: p.placed for p in P}; bad = []
    def fine(a, q, oa=(0, 0, 0)):                              # these pieces are thinner than twice the kit's tolerance
        keep, kit.TOL = kit.TOL, .0002
        try: return kit.meet(a, q, oa, 1500)
        finally: kit.TOL = keep
    def hit(what, a, bs, oa=(0, 0, 0), look=lambda a, q, o: kit.meet(a, q, o, 500)):
        for q in bs:
            if look(a, q, oa): bad.append(f"{what}: {a.key} meets {q.key}")
    hit("at rest", by["CH-729"][0], by["CH-723"], look=fine); hit("at rest", by["CH-734"][0], by["CH-738"])
    free, held = [Placed(Piece("CH-726", "Pawl", "ratchet", pawl(a), "x", "x", "x", cut=[LX(.03, .05, *PV, .003)]), (0, 0, 0)) for a in (FREE, HELD)]
    wheel = lambda a: Placed(Piece("CH-725", "Wheel", "ratchet", [LX(*XR, RS, RN, .0165)]+[prism([sn(turn((RS+r, RN+o), (RS, RN), i*math.pi/6+a)) for r, o in TOOTH], "x", *XR) for i in range(12)], "x", "x", "x"), (0, 0, 0))
    turns = [wheel(i*math.pi/6/24) for i in range(24)]
    for t in turns: hit("belt running free", t, [free], look=fine)
    into = [bool(fine(t, held)) for t in turns]; ok1 = any(into) and not all(into)
    for i in range(9): hit("pawl swinging", Placed(Piece("CH-726", "Pawl", "r", pawl(FREE+(HELD-FREE)*i/8), "x", "x", "x", cut=[LX(.03, .05, *PV, .003)]), (0, 0, 0)), by["CH-722"]+by["R-10"]+by["CH-723"]+by["CH-724"])
    for i in range(11):                                         # the pull bar turns about its two screws; the lock pin's split pin rides on it
        a = math.radians(11)*i/10; c, s = math.cos(a), math.sin(a); py, pz_ = .020, F+.099; rot = lambda y, z: (py+(y-py)*c-(z-pz_)*s, pz_+(y-py)*s+(z-pz_)*c)
        B4 = lambda y0, y1, z0, z1: [rot(y0, z0), rot(y1, z0), rot(y1, z1), rot(y0, z1)]
        g = [prism(B4(.028, .335, F+.096, F+.102), "x", *sorted((k*.161, k*.181))) for k in (1, -1)]+[prism(B4(.010, .030, F+.087, F+.111), "x", *sorted((k*.176, k*.1835))) for k in (1, -1)]+[rod((-.181, *rot(.335, F+.099)), AX, .362, .008)]
        cut = [prism(B4(.088, .112, F+.09, F+.11), "x", *sorted((k*.1655, k*.1765))) for k in (1, -1)]+[rod((-.19, .020, F+.099), AX, .38, .004)]
        hit(f"pull bar at {i*10}%", Placed(Piece("CH-707", "Pull bar", "pull", g, "x", "x", "x", cut=cut), (0, 0, 0)), [q for n, l in by.items() if n not in ("CH-707", "CH-704", "P-03020") for q in l])
    lift = .080*math.sin(math.radians(11))
    for n in ("CH-742", "CH-742@shoulder"):                    # tongues go in while the plate gives way, and are held once it springs back
        for q in by[n]:
            d = (lambda t: (-.040*t*q.flip[0], 0, 0)) if n == "CH-742" else (lambda t: (0, 0, -.040*t))
            for i in range(21): hit("tongue going in", q, by["CH-744"]+by["CH-748"]+by["CH-747"]+by["CH-740"], d(i/20))
            plate = by["CH-745"][0]; hit("tongue home", q, [plate], d(1), fine)
            [hit("button pressed, tongue leaving", q, [plate], [d(1-j/10)[k]-(0, -.005, 0)[k] for k in range(3)], fine) for j in range(11)]
            back = [d(.96)[k] for k in range(3)]
            if not fine(q, plate, back): bad.append(f"{n} is not held by the plate")
    print(f"  Pawl {math.degrees(FREE-HELD):.0f} degrees from clear to caught: {'catches a tooth' if ok1 else 'NEVER CATCHES'}. Pull bar lifts the pins {lift*1000:.0f} mm. Tongues go in, are held within 2 mm, and let go with the button pressed.")
    tool = [("floor screw front", (X, .26), .15), ("floor screw rear", (X, -.28), .30)]
    for n, (x, y), h in tool: hit(f"wrench over the {n}, slide {'back' if y > 0 else 'forward'}", Placed(Piece("H-12040", "wrench", "bolt", [rod((x, y, F+.0215), UP, h, .011)], "x", "x", "x"), (0, 0, 0)), [q for k, l in by.items() if k not in STILL for q in l], (0, .04 if y > 0 else -.04, 0))
    if not ok1: bad.append("the pawl never meets a tooth")
    print(*(f"  FAIL {x}" for x in sorted(set(bad))), sep="\n") if bad else print("  All turning checks pass."); return bad
def pictures():
    """Seven sets of loose parts and the back view on one sheet; front and back side by side for the finished seat."""
    import os
    from PIL import Image
    tmp = os.path.join(kit.HERE, "seat-apart.jpg"); W, H = 1200, 940; on = lambda *g: {p.pn for p in P if p.page in g}
    mid = lambda a, b: tuple((p+q)/2 for p, q in zip(a, b)); spot = {"CH-715": L(-XF, .56, N), "CH-716": (XF, .20, ZC), "CH-739": mid(H2, H3), "CH-738": mid(a1, a2), "CH-749-B": (-.238, .18, ZC-.031), "CH-707": (0, .335, F+.099)}
    for p in P:                                                 # the kit points at a piece's middle; for bent pieces that is thin air
        for q in p.placed if p.pn in spot else (): q.lo = q.hi = tuple(f*v+o for f, v, o in zip(q.flip, spot[p.pn], q.off))
    BUCK = on("buckle"); GS = on("guides", "feet", "drop", "rod", "rings")
    def one(only, title, view, apart=1.0, names=True, size=(W, H), fit=.56): kit.draw(SUB, tmp, apart, only=only, title=title, view=view, names=names, size=size, fit=fit); return Image.open(tmp).copy()
    ims = [one(on("blocks", "bar", "lugs", "pan", "panbar", "web"), "1 Frame and webbing, from behind", (215, 18)), one(on("spool", "ratchet", "clock", "reelon"), "2 Belt reel, from behind", (205, 22)),
           one(GS, "3 Guides and crash struts", (52, 14)), one(on("rails", "slide", "bridge", "lock", "pull", "front", "bolt"), "4 Rails, slide, lock pins, pull bar", (38, 24)),
           one(on("pads", "bolster", "suit"), "5 Pads, bolsters, suit socket", (38, 16)), one(on("hblock", "posts"), "6 Headrest", (38, 14)),
           one(on("lap", "shoulder", "guide", "tongues"), "7 Harness", (38, 14)), one(BUCK, "8 Buckle", (62, 16))]
    out = Image.new("RGB", (2*W, 4*H), (248, 246, 240)); [out.paste(im, (W*(i % 2), H*(i//2))) for i, im in enumerate(ims)]
    two = [one(None, t, v, 0, False, (900, 900), .8) for t, v in (("Pilot's seat", (38, 18)), ("From behind", (212, 18)))]
    both = Image.new("RGB", (1800, 900)); [both.paste(im, (900*i, 0)) for i, im in enumerate(two)]; both.save(os.path.join(kit.HERE, "seat-together.jpg"), quality=86); out.save(tmp, quality=84)
if __name__ == "__main__":
    import sys
    draw = "draw" in sys.argv; sys.argv[1:] = [a for a in sys.argv[1:] if a != "draw"]; bad = turning()
    try: kit.main(SUB)
    except SystemExit as e:
        if draw: pictures()
        sys.exit(bool(bad) or e.code)
