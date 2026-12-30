#!/usr/bin/env python3
"""The arm bone, in arm axes (x = e out, y = f forward, z = -t). It lies on its rear face on two trestles while it is built. Page: bone.md.
Run: see kit.py; `more` takes it up through the shoulder's ring and past the C-bridge; `motor.py more` tries the three motors against it."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit
from kit import box, prism, rod, ball, bar, hexa, Piece, Page, Sub, turned
from motor import cyl, pol, neg, Kitbag, X, Y, Z, O
P = Kitbag(); add, screws = P.add, P.screws
def bx(e0, e1, f0, f1, t0, t1): return box(e0, e1, f0, f1, -t1, -t0)
def tcyl(t0, t1, r, r0=0, c=(0, 0), m=36): return cyl(-t1, -t0, r, r0, c, m)
over = lambda shapes: kit._put(shapes, turned(O, X, 180))
SL = .0004                                                             # play round a tab in its slot
RIBS = (.66, .95, 1.24)                                                # middles of the three ribs
# 1 neck in its plate
T4 = lambda t0, t1, g=0: [bx(*sorted((s*(.128-g), s*(.150+g))), -.03-g, .03+g, t0-g, t1+g) for s in (1, -1)]+[bx(-.03-g, .03+g, *sorted((s*(.132-g), s*(.150+g))), t0-g, t1+g) for s in (1, -1)]      # four tabs, or the slots for them
nplate = add("AR-151", "Neck plate", "neck", [bx(-.13, .13, -.134, .134, .45, .475)]+T4(.45, .475), "top end of the box; the whole arm hangs on it", "four tabs in the plates, screws all round", "slides down over the neck", way=[(0, 0, .8)], cut=[tcyl(.4, .5, .1102)], mat="dark", carry="two-hand", apart=(0, 0, .16))
neck = add("AR-152", "Neck", "neck", [tcyl(.235, .4751, .110), tcyl(-.236, .235, .070), tcyl(-.284, -.236, .060), bx(-.127, .127, -.127, .127, .475, .495)], "carries the ball; round, so the ring in the chest can lean round it", "its square foot under the neck plate, four screws", "lies in blocks on the bench", way=[(0, 0, -.3)], cut=[tcyl(-.3, .5, .040), bx(.0619, .071, -.0101, .0101, -.25, .17)], mat="steel", made="steel, turned from one bar", carry="crane", apart=(0, 0, -.08))
screws("neck", "neck", [(x, y, -.495) for x in (-.1, .1) for y in (-.1, .1)], Z, 16, .040, "pull the neck's foot against its plate", [neck, nplate], apart=(0, 0, -.22))
dow = [(.121, -.05), (-.121, .05)]
add("D-10035", "Pin 10×35", "neck", [cyl(-.494, -.459, .005, c=dow[0], m=12)], "stop the neck from turning in its plate", "press fit", "the press fit", at=[O, (dow[1][0]-dow[0][0], dow[1][1]-dow[0][1], 0)], way=[(0, 0, -.06)], mat="steel", carry="pocket", tool="mallet", apart=(0, 0, -.18))
for h in (neck, nplate): h.cut += [cyl(-.4960, -.4585, .005, c=c) for c in dow]
# 2 rear plate and ribs
def big(s):                                                            # rear (-1) or front (+1) plate with its four slots
    a, b = sorted((s*.134, s*.150)); o, i = s*.150, s*.134; e = o-s*.004
    return [prism([(-.150, i), (.150, i), (.150, e), (.146, o), (-.146, o), (-.150, e)], "z", -1.55, -.45)], [bx(-.03-SL, .03+SL, a-.002, b+.002, t0-SL, t1+SL) for t0, t1 in [(.44, .475), (1.515, 1.552)]+[(t-.008, t+.008) for t in RIBS]]
TABS = (.58, .82, 1.08, 1.38)                                          # tabs of the side plates in the rear plate
a, c = big(-1); rear = add("AR-153", "Rear plate", "ribs", a, "rear wall of the box; the cart carries the bone by it", "tabs, eight cross pins, screws", "lies on two trestles", way=[(0, -.3, 0)], cut=c+[bx(*sorted((s*(.130-SL), s*.151)), -.151, -.133, t-.03-SL, t+.03+SL) for s in (1, -1) for t in TABS], mat="frame", carry="two-hand", apart=(0, -.34, -.16))
rib = lambda t0, t1: [bx(-.130, .130, -.134, .134, t0, t1)]+T4(t0, t1)
add("AR-154", "Rib", "ribs", rib(RIBS[0]-.008, RIBS[0]+.008), "keeps the box square; hoses and cables pass through its hole", "a tab in each of the four plates", "its tab stands in the rear plate's slot", at=[(0, 0, RIBS[0]-t) for t in RIBS], way=[(0, .35, 0)], cut=[tcyl(.6, .7, .08)], mat="dark", carry="two-hand", apart=(0, .06, -.16))
foot = add("AR-155", "Foot rib", "ribs", rib(1.515, 1.55), "thick, because the motors' lugs and the foot flange are screwed into it", "a tab in each plate, lug screws, flange screws", "its tab stands in the rear plate's slot", way=[(0, .35, 0)], cut=[tcyl(1.5, 1.6, .08)], mat="dark", carry="two-hand", apart=(0, .06, -.16))
# 3 side plates
def side(s): return [bx(*sorted((s*.130, s*.150)), -.134, .134, .45, 1.55)]+[bx(*sorted((s*.130, s*.150)), -.150, -.133, t-.03, t+.03) for t in TABS], [bx(*sorted((s*.129, s*.151)), -.03-SL, .03+SL, t0-SL, t1+SL) for t0, t1 in [(.44, .475), (1.515, 1.552)]+[(t-.008, t+.008) for t in RIBS]]
a, c = side(-1); inner = add("AR-156", "Inner side plate", "sides", a, "wall on the chest's side", "tabs, cross pins, screws", "pushed on to the ribs' tabs", way=[(-.12, 0, 0)], cut=c, carry="two-hand", apart=(-.34, 0, -.16))
a, c = side(1); outer = add("AR-157", "Outer side plate", "sides", a, "outer wall; bracket and junction box go on it", "tabs, cross pins, screws", "pushed on to the ribs' tabs", way=[(.12, 0, 0)], cut=c+[rod((.12, .05, -.925), X, .04, .0145)], carry="two-hand", apart=(.34, 0, -.16))
# A3f. The gland lead returns through its own grommet below the junction box.
outer.cut.append(rod((.129,.080,-1.125), X, .022, .007))
add("D-08060", "Pin 8×60", "sides", [rod((.090, -.142, -t), X, .060, .004, m=10) for t in TABS[:1]], "run through a side plate's tab into the edge of the rear plate", "press fit, level with the plate", "the press fit", at=[(0, 0, TABS[0]-t) for t in TABS], mirror="x", way=[(.09, 0, 0)], mat="yellow", carry="pocket", tool="mallet", apart=(.44, 0, -.16))
for h in (rear, inner, outer): h.cut += [rod((s*.0895, -.142, -t), (s, 0, 0), .07, .004) for s in (1, -1) for t in TABS]
# 4 front plate
a, c = big(1); front = add("AR-158", "Front plate", "front", a, "closes the box", "tabs and screws", "sits on tabs and side plates", way=[(0, .3, 0)], cut=c+[rod((-.05, .12, -.60), Y, .04, .0145)], carry="two-hand", apart=(0, .34, -.16))
screws("front", "front", [(x, .150, -t) for x in (-.138, .138) for t in (.53, .70, .98, 1.15, 1.40)], neg(Y), 10, .040, "pull the front plate on to the edges of the side plates", [front, inner, outer], apart=(0, .46, -.16))
screws("neckfront", "front", [(x, .150, -.4625) for x in (-.06, .06)], neg(Y), 10, .040, "hold the neck plate", [front, nplate], apart=(0, .46, -.10))
# 5–6 foot flange, screws all round
SIDES = [neg(X), X, Y]
screws("neckside", "edges", [(-.150, y, -.4625) for y in (-.06, .06)]+[(.150, y, -.4625) for y in (-.06, .06)]+[(x, -.150, -.4625) for x in (-.06, .06)], [X]*2+[neg(X)]*2+[Y]*2, 10, .040, "hold the neck plate on the other three sides", [inner, outer, rear, nplate], apart=None)
screws("footside", "edges", [(.150, .06, -1.5325), (.06, .150, -1.5325)], [neg(X), neg(Y)], 10, .040, "hold the foot rib at the corner that has no motor lug", [outer, front, foot])
M16 = [pol(.21, 22.5+45*i, -1.58) for i in range(8)]                   # threads for the roll ring's long screws
DOG, CLICK = [pol(.322, a, -1.58) for a in (131.5, 138.5)], [pol(.322, a, -1.58) for a in (311.5, 318.5)]      # threads for the ring's fixed stop and its click pin
flange = add("AR-159", "Foot flange", "foot", [bx(-.25, .25, -.25, .25, 1.55, 1.58)], "the roll ring is screwed under it; its solid rear edge rolls on the cart", "eight screws up into the foot rib, two pins", "hangs on its two pins", way=[(0, 0, -.2)], cut=[tcyl(1.5, 1.6, .08)]+[rod(p, Z, .031, .008) for p in M16]+[rod(p, Z, .025, .005) for p in DOG+CLICK], mat="dark", carry="two-hand", apart=(0, 0, -.34))
dow = [(.10, .10), (-.10, -.10)]; add("D-12040", "Pin 12×40", "foot", [cyl(-1.570, -1.530, .006, c=dow[0], m=12)], "take the roll drive's twist off the screws", "press fit in the foot rib", "the press fit", at=[O, (-.2, -.2, 0)], way=[(0, 0, -.06)], mat="steel", carry="pocket", tool="mallet", apart=(0, 0, -.26))
screws("flange", "foot", [(x, y, -1.568) for x, y in [(sx*.075, sy*.075) for sx in (1, -1) for sy in (1, -1)]+[(.104, 0), (-.104, 0), (0, .104), (0, -.104)]], Z, 12, .040, "carry the forearm's weight up into the box", [flange, foot], sunk=True, apart=(0, 0, -.50))
for h in (flange, foot): h.cut += [cyl(-1.5810, -1.5295, .006, c=c) for c in dow]
# 7 motor lugs: corner saddles with two cheeks; the outer two are one part, turned over
PT, PR = 1.50, .34; LA = (145, 225, 305)
def lug(g):
    cg, sg = pol(1, g)[:2]; at = lambda r, v: (r*cg-v*sg, r*sg+v*cg); a = []
    def foot_(v):
        r = 0
        while max(map(abs, at(r, v))) < .160: r += .0005
        return at(r, v)
    for s in (1, -1):
        i, o = s*.040, s*.052; a += [prism([foot_(i), foot_(o), at(PR, o), at(PR, i)], "z", -PT-.034, -PT+.034), rod((*at(PR, i), -PT), (-s*sg, s*cg, 0), .012, .034, m=28), rod((*at(PR, s*.0311), -PT), (-s*sg, s*cg, 0), .010, .0265, m=24)]      # 62 wide only at the pin, so the eye can turn
    return a
saddle = lambda sx, sy, ex, ey: [bx(*sorted((sx*.150, sx*.172)), *sorted((sy*ey, sy*.172)), PT-.046, PT+.046), bx(*sorted((sx*ex, sx*.172)), *sorted((sy*.150, sy*.172)), PT-.046, PT+.046)]
eyes = [rod((*[PR*c-s*.12*d for c, d in zip(pol(1, g), (-math.sin(math.radians(g)), math.cos(math.radians(g))))], -PT), (-s*math.sin(math.radians(g)), s*math.cos(math.radians(g)), 0), .24, .024) for g in LA for s in (1,)]
JL = "clamps the box's corner to the foot rib and holds a motor's lower pin between its cheeks"
la = add("AR-160", "Corner lug", "lugs", saddle(-1, 1, .075, .012)+lug(145), JL, "four screws, two of them into the foot rib", "hooked over the corner, by hand", way=[(-.12, .12, 0)], cut=[eyes[0]], mat="dark", made="steel, forged", carry="two-hand", apart=(-.16, .16, -.30))
lb = add("AR-160@outer", "Corner lug", "lugs", saddle(1, -1, .012, .075)+lug(305), JL+"; the same part turned over", "four screws, two of them into the foot rib", "hooked over the corner, by hand", way=[(.12, -.12, 0)], cut=[eyes[2]], mat="dark", made="steel, forged", carry="two-hand", apart=(.16, -.16, -.30))
lc = add("AR-161", "Middle lug", "lugs", saddle(-1, -1, .050, .050)+lug(225), JL, "four screws, two of them into the foot rib", "hooked over the corner, by hand", way=[(-.12, -.12, 0)], cut=[eyes[1]], mat="dark", made="steel, forged", carry="two-hand", apart=(-.16, -.16, -.30))
LS = [((-.172, .030), X, la), ((-.092, .172), neg(Y), la), ((.172, -.092), neg(X), lb), ((.030, -.172), Y, lb), ((-.172, -.066), X, lc), ((-.066, -.172), Y, lc)]
for t, n, w in ((1.53, .060, "through lug and plate into the foot rib"), (1.468, .040, "hold the lug on the plate")): screws(f"lug{round(t*100)}", "lugs", [(*p, -t) for p, _, _ in LS], [d for _, d, _ in LS], 12, n, w, [la, lb, lc, inner, outer, front, rear, foot])
# 8 bushes and pins
g = math.radians(145); V = (-math.sin(g), math.cos(g), 0); pin = pol(PR, 145, -PT); on = lambda v: tuple(a+v*b for a, b in zip(pin, V)); A3 = dict(around=(3, O, Z, 80)); up = tuple(.10*c for c in pol(1, 145))
for s, k in ((1, ""), (-1, "@far")): add("AR-162"+k, "Lug bush", "pins", [rod(on(s*.0312), tuple(s*c for c in V), .0198, .024, .020, m=20)], "the motor's pin turns in it", "press fit in the cheek", "the press fit", way=[tuple(s*.05*c for c in V)], mat="brass", made="bronze", carry="pocket", tool="mallet", apart=tuple(a*.6+s*.06*c for a, c in zip(up, V)), **A3)
add("AR-163", "Motor pin", "pins", [rod(on(-.0575), V, .115, .020, m=24)], "carries a motor's rod eye; it comes out again when the motor arrives", "a spring ring at each end", "slides through both bushes", way=[tuple(.16*c for c in V)], cut=[rod(on(s*.0530), tuple(s*c for c in V), .0018, .03, .0186) for s in (1, -1)], mat="yellow", made="hardened steel", apart=tuple(a*1.6 for a in up), **A3)
for s, k in ((1, ""), (-1, "@far")): add("R-40"+k, "Spring ring 40", "pins", [rod(on(s*.0530), tuple(s*c for c in V), .0016, .026, .0186, m=20)], "keeps the pin in", "springs into its groove", "springs into its groove", way=[tuple(s*.03*c for c in V)], mat="steel", made="spring steel", carry="pocket", apart=tuple(a*1.6+s*.09*c for a, c in zip(up, V)), **A3)
PINS = {"AR-163", "R-40", "R-40@far"}
# 9 ball: one half shell used twice, on the neck, under a nut
D3 = [pol(.330, a) for a in (0, 120, 240)]
# ball() keeps the enclosing sphere's box even for a hemisphere. Derive
# the stock size from the half-shell faces before turning the second copy.
shell = kit._put(ball(O, .338, .322, half=(0, 0, -1)), (kit.I3, O))
HA = [shell, cyl(-.235, 0, .100, .0702, m=30)]+[bar((*pol(.095, a)[:2], -.10), (*pol(.312, a)[:2], -.10), .014, .05) for a in range(30, 360, 60)]
HC = [cyl(-.4, -.236, .1103), bx(.06, .0825, -.0101, .0101, -.17, .17)]+[rod((*p[:2], -.0155), Z, .031, .004) for p in D3]
add("AR-164", "Ball half", "ball", HA, "half of the ball the arm hangs by; hollow, with six webs", "shoulder below, nut above, a key against turning", "slides on to the neck up to the shoulder", way=[(0, 0, .75)], cut=HC, mat="steel", made="steel, cast and ground", carry="crane", apart=(0, 0, .42))
add("AR-165", "Ball key", "ball", [bx(.062, .082, -.010, .010, -.168, .168)], "one key for both halves: the ball can't turn on the neck", "sits in neck and halves", "a snug fit in the neck", way=[(0, 0, .6)], mat="yellow", apart=(.16, 0, .62))
add("D-08030", "Pin 8×30", "ball", [rod((*D3[0][:2], -.015), Z, .030, .004, m=10)], "line the two halves up, so no edge is left on the ball", "push fit in both halves", "the push fit", around=(3, O, Z), way=[(0, 0, .4)], mat="steel", carry="pocket", apart=(.02, 0, .62))
add("AR-164@top", "Ball half", "ball", over(HA), "the same half turned over", "nut above, key and three pins", "slides on to the neck and over the pins", way=[(0, 0, .7)], cut=over(HC), mat="steel", made="steel, cast and ground", carry="crane", apart=(0, 0, .80))
halves = [p for p in P if p.pn.split("@")[0] == "AR-164"]
assert len(halves) == 2 and all(tuple(round(n*1000) for n in p.size) == (676, 676, 338)
                                for p in halves), "AR-164 must use the same half-shell stock twice"
add("AR-166", "Ball washer", "ball", [cyl(.235, .243, .098, .0605, m=28)], "spreads the nut's pull over the ball's hub", "under the nut", "lies on the thread's shoulder", way=[(0, 0, .3)], mat="steel", apart=(0, 0, 1.0))
nut = add("AR-167", "Ball nut", "ball", [hexa((0, 0, .243), Z, .040, .150)], "holds the ball, and with it the arm", "M120 fine thread, locked by a screw", "its thread, turned in by hand", way=[(0, 0, .3)], cut=[cyl(.2, .3, .0598)], mat="yellow", tool="torque wrench", carry="two-hand", apart=(0, 0, 1.12))
screws("nutlock", "ball", [(-.060, 0, .2841)], neg(Z), 8, .020, "sits half in the nut, half in the neck, so the nut can't work loose", [nut, neck], apart=(-.12, 0, 1.20))
add("AR-168", "Pole cap", "ball", [cyl(.293, .3195, .1098, m=36), cyl(.3195, .332, .1093, r2=.062, m=36)], "makes the ball round again over the nut", "fine thread in the shell, turned with a two-pin key", "its thread, turned in by hand", way=[(0, 0, .2)], cut=[rod((x, 0, .31), Z, .03, .005) for x in (-.045, .045)], mat="steel", apart=(0, 0, 1.28))
# 10 lifting lugs
def lift(s): return [bx(0, .148, *sorted((s*.150, s*.168)), .742, .898), bx(.08, .20, *sorted((s*.168, s*.33)), .78, .86)]
JW = "the crane's tongs hold the arm by it; flat underneath, 0.12 wide"
fl = add("AR-169", "Lifting lug", "lift", lift(1), JW, "four screws", "held against the plate by hand", way=[(0, .12, 0)], mat="ochre", made="steel, forged", carry="two-hand", apart=(.05, .24, 0))
rl = add("AR-169@rear", "Lifting lug", "lift", lift(-1), JW+"; the same part turned over", "four screws", "held against the plate by hand", way=[(0, -.12, 0)], mat="ochre", made="steel, forged", carry="two-hand", apart=(.05, -.24, 0))
LP = [(x, t) for x in (.028, .112) for t in (.760, .880)]
screws("lift", "lift", [(x, s*.168, -t) for s in (1, -1) for x, t in LP], [neg(Y)]*4+[Y]*4, 12, .030, "carry the whole arm while the crane has it", [fl, rl, front, rear])
# 11–12 bracket for the pauldron
BC = 1.07; inT = lambda r, a, e: (e, r*math.cos(math.radians(a)), -BC+r*math.sin(math.radians(a)))      # round the bracket's middle: 0 forward, 90 up
ring = add("AR-170", "Bracket ring", "bracket", [rod((.150, 0, -BC), X, .022, .260, .200, m=48)], "carries the pauldron's two ears and the cap", "eight screws into the outer plate", "held against the plate by hand", way=[(.25, 0, 0)], mat="dark", carry="two-hand", apart=(.24, 0, 0))
screws("ring", "bracket", [inT(math.hypot(f, u), math.degrees(math.atan2(u, f)), .172) for f, u in [(sx*x, sy*y) for sx in (1, -1) for sy in (1, -1) for x, y in ((.045, .223), (.100, .190))]], neg(X), 12, .040, "hold the ring on the bone", [ring, outer], apart=(.36, 0, 0))
def ear(s): return [bx(.262, .300, *sorted((s*.31, s*.41)), .745, 1.215), bx(.172, .263, *sorted((s*.31, s*.338)), .88, 1.08), bx(.172, .200, *sorted((s*.165, s*.338)), .90, 1.06)]
EH = [(s, t) for s in (1, -1) for t in (.80, 1.16)]; er = {}
for s, k in ((1, ""), (-1, "@rear")): er[s] = add("AR-171"+k, "Pauldron ear", "ears", ear(s), "the pauldron is screwed on from outside, two screws an ear", "four screws into the ring", "hooked on the ring by hand", way=[(.25, 0, 0)], cut=[rod((.25, s*.36, -t), X, .06, .0182) for t in (.80, 1.16)], mat="dark", made="steel, forged", carry="two-hand", apart=(.42, s*.14, 0))
screws("ear", "ears", [(.200, s*f, -t) for s in (1, -1) for f, t in ((.185, .92), (.185, 1.04), (.185, .98), (.225, .98))], neg(X), 12, .050, "hold the ears on the ring", [er[1], er[-1], ring], apart=(.50, 0, 0))
# 13 blocks for the cap, thread sleeves
BL = [rod(inT(.246, 90, .172), X, .031, .013, m=16), bar(inT(.233, 90, .217), inT(.290, 90, .217), .028, .030, up=X)]; q8 = [rod(inT(.270, 90, .217), Z, .03, .0062)]
UP = dict(around=(3, (0, 0, -BC), X, 35)); LO = dict(around=(2, (0, 0, -BC), X, 90))
spin = lambda sh, d: kit._put(sh, turned((0, 0, -BC), X, d))
for k, d, ar in (("", -35, UP), ("@low", 135, LO)): add("AR-172"+k, "Cap block", "blocks", spin(BL, d), "a quarter-turn screw of the cap bites in it", "one long screw into the ring", "stands on its screw", way=[(.08, 0, 0)], cut=spin(q8+[rod(inT(.246, 90, .14), X, .10, .004), rod(inT(.246, 90, .2235), X, .02, .0066)], d), mat="steel", carry="pocket", apart=(.14, 0, 0), **ar)
KA = (55, 90, 125, 225, 315); screws("block", "blocks", [inT(.246, a, .2235) for a in KA], neg(X), 8, .065, "hold the cap blocks", [ring], low=True, apart=(.22, 0, 0))
for i in (0,): add("AR-173", "Thread sleeve M24", "blocks", [rod((.254, .36, -.80), X, .046, .018, .012, m=20), rod((.254, .36, -.80), X, .008, .022, .012, m=20)], "hard thread for the pauldron's screws; its collar sits behind the ear", "press fit from behind", "the press fit", at=[(0, s*.36-.36, .80-t) for s, t in EH], way=[(-.05, 0, 0)], mat="yellow", made="hardened steel", carry="pocket", tool="mallet", apart=(-.06, 0, 0))
# 14 junction box
tub = add("AR-174", "Junction tub", "jbox", [bx(.150, .246, -.095, .095, .905, 1.055)], "dry room where the arm's cable is shared out", "four screws into the outer plate", "held against the plate by hand", way=[(.2, 0, 0)], cut=[bx(.156, .25, -.087, .087, .927, 1.033), bx(.156, .25, -.071, .071, .913, 1.047), rod((.14, .05, -.925), X, .03, .0145)]+[rod((.205, f, -1.06), Z, .03, .010) for f in (-.045, .045)], mat="dark", made="aluminium, cast", apart=(.16, 0, 0))
screws("tub", "jbox", [(.156, f, -t) for f in (-.078, .078) for t in (.936, 1.024)], neg(X), 8, .020, "hold the tub", [tub, outer], way=[(.12, 0, 0)], apart=(.30, 0, 0))
rail = add("AR-175", "Clip rail", "jbox", [bx(.156, .163, -.066, .066, .972, .988)], "the clamps snap on to it", "two screws into the tub's floor", "stands on its screws", way=[(.12, 0, 0)], mat="steel", carry="pocket", apart=(.36, 0, 0))
screws("rail", "jbox", [(.163, f, -.980) for f in (-.060, .060)], neg(X), 6, .012, "hold the rail", [rail, tub, outer], way=[(.12, 0, 0)], apart=(.42, 0, 0))
add("AR-176", "Wire clamp", "jbox", [bx(.1632, .200, -.052, -.034, .955, 1.005)], "joins one wire of the arm to its branches", "snaps on to the rail", "snaps on to the rail", at=[(0, .021*i, 0) for i in range(5)], way=[(.12, 0, 0)], mat="ivory", made="plastic with a brass clamp", carry="pocket", ready="sprung contacts in plastic", apart=(.48, 0, 0))
add("AR-177", "Cable gland", "jbox", [rod((.205, -.045, -1.0665), Z, .022, .0098, .006, m=14), hexa((.205, -.045, -1.0665), Z, .0112, .024)], "lets a cable out and keeps water out; one for the roll drive, one for the forearm", "nut inside the tub", "pushed through its hole", cut=[rod((.205, -.045, -1.07), Z, .03, .006)], at=[O, (0, .09, 0)], way=[(0, 0, -.06)], mat="brass", carry="pocket", apart=(.16, 0, -.08))
add("AR-187", "Gland nut", "jbox", [rod((.205, -.045, -1.0465), Z, .0055, .015, .0098, m=6)], "holds a gland", "M20 thread", "its thread, turned in by hand", at=[O, (0, .09, 0)], way=[(.09, 0, .004), (0, 0, .004)], mat="steel", carry="pocket", apart=(.40, 0, -.03))
# 15 arm cable
gro = lambda p, d: [rod(p, d, .024, .0145, .011, m=16), rod(p, neg(d), .003, .019, .011, m=16)]
add("AR-178", "Grommet", "cable", [rod((-.05, .134, -.60), Y, .016, .0145, .011, m=16), rod((-.05, .150, -.60), Y, .003, .019, .011, m=16)], "rubber edge: the plate can't cut the cable", "its lip snaps over the edge", "pushed into its hole", way=[(0, .06, 0)], mat="rubber", made="rubber", carry="pocket", apart=(0, .16, 0))
CB = [(.180, .05, -.940), (.180, .05, -.925), (.06, .045, -.925), (.0, .03, -.70), (-.05, .04, -.60), (-.05, .186, -.60), (-.05, .186, -1.16), (-.105, .186, -1.16), (-.105, .186, -.80)]
cable = add("AR-179", "Arm cable", "cable", kit.pipe(CB, .0108), "the arm's one cable: power and signals from the chest", "clamps in the junction box, clips on the bone", "stiff enough to stay in both grommets", way=[(0, .008, 0)], mat="rubber", made="copper in rubber", apart=(-.06, .30, 0))
add("AR-180", "Arm plug", "cable", [rod((-.105, .186, -.80), Z, .060, .019, m=20), rod((-.105, .186, -.74), Z, .010, .027, .019, m=20), rod((-.105, .186, -.74), Z, .030, .0185, m=20)], "goes into the chest's arm plug", "its screw collar on the cable", "clicks on the cable", way=[(0, .10, 0)], cut=[rod((-.105, .186, -.801), Z, .02, .0109)], mat="yellow", made="sealed plug", carry="pocket", ready="sealed contacts", apart=(-.06, .34, .10))
def clip(x, t, r): return [bx(x-.026, x+.026, .150, .162, t-.010, t+.010)]+[bx(*sorted((x+s*(r+.0002), x+s*(r+.005))), .150, .192, t-.010, t+.010) for s in (1, -1)]
clips = add("AR-181", "Cable clip", "cable", clip(-.05, .69, .0108), "parks the cable on the bone until the arm hangs on the chest", "one screw; two sprung fingers", "held on the plate by hand", at=[O, (0, 0, -.24), (-.055, 0, -.24)], way=[(0, .06, 0)], mat="steel", made="spring steel", carry="pocket", apart=(0, .20, 0))
screws("clip", "cable", [(-.030, .162, -.69), (-.030, .162, -.93), (-.125, .162, -.93)], neg(Y), 6, .016, "hold the clips", [front], low=True, apart=(0, .24, 0)); clips.cut.append(rod((-.030, .14, -.69), Y, .03, .003)); clips.cut.append(rod((-.070, .14, -.69), Y, .03, .003))
add("AR-182", "Lid seal", "cable", [bx(.246, .248, -.095, .095, .905, 1.055)], "keeps the junction box dry", "squeezed under the lid", "lies on the tub's edge", way=[(.08, 0, 0)], cut=[bx(.2, .3, -.087, .087, .927, 1.033), bx(.2, .3, -.071, .071, .913, 1.047)], mat="rubber", made="rubber", carry="pocket", apart=(.55, 0, 0))
lid = add("AR-183", "Junction lid", "cable", [bx(.248, .253, -.095, .095, .905, 1.055)], "closes the junction box", "four screws", "lies on the seal", way=[(.08, 0, 0)], mat="ivory", made="aluminium", apart=(.62, 0, 0))
screws("lid", "cable", [(.253, f, -t) for f in (-.083, .083) for t in (.916, 1.044)], neg(X), 6, .020, "squeeze the seal", [lid, tub, P[-2]], apart=(.68, 0, 0))
# 16 cap, after the ring's drive
SK = [rod((.200, 0, -BC), X, .300, .297, .293, m=48), rod((.500, 0, -BC), X, .055, .297, .240, r2=.246, m=48), rod((.535, 0, -BC), X, .005, .243, m=48)]
cap = add("AR-184", "Cap", "cap", SK, "dished cover over roll drive and junction box", "five quarter-turn screws", "stands on the cap blocks", way=[(.35, 0, 0)], cut=[rod((.499, 0, -BC), X, .036, .292, r2=.250), bx(.19, .46, -.12, .12, 1.28, 1.40)], mat="dark", made="aluminium, spun", carry="two-hand", apart=(.80, 0, 0))
cap.cut += [rod(inT(.28, a, .217), tuple(b-c for b, c in zip(inT(1, a, 0), inT(0, a, 0))), .03, .0062) for a in KA]
QS = [rod(inT(.274, 90, .217), Z, .0232, .006, m=12), rod(inT(.2971, 90, .217), Z, .003, .012, m=16)]
for k, d, ar in (("", -35, UP), ("@low", 135, LO)): add("AR-185"+k, "Quarter-turn screw", "cap", spin(QS, d), "holds the cap; comes off without a wrench", "a cross pin turns under a ramp", "pushed into its hole", way=[tuple(kit._mv(turned(O, X, d)[0], (0, 0, .06)))], mat="yellow", carry="pocket", ready="", apart=tuple(a+b for a, b in zip((.80, 0, 0), kit._mv(turned(O, X, d)[0], (0, 0, .10)))), **ar)
add("AR-186", "Cap edge", "cap", [bx(.456, .466, -.118, .118, 1.355, 1.362)], "rubber edge over the drive's opening", "pushed on to the cap's edge", "grips the edge", way=[(.06, 0, 0)], mat="rubber", made="rubber", carry="pocket", apart=(.80, 0, -.10))
G = lambda i, t, c, tell, see, **k: Page(i, t, c, "mast" if i == "cap" else "bench", tell, see, **k)
PAGES = [G("neck", "Neck", "slide on", "", "A bright turned neck stands through a thick plate"),
  G("ribs", "Rear plate and ribs", "slot in", "Screw the neck to its plate first.", "Five cross walls stand in their slots like the ribs of a boat"),
  G("sides", "Side plates", "mallet", "Fit the ribs first.", "Tabs come through the slots; eight pins driven in from the sides end level"),
  G("front", "Front plate", "bolts", "Pin the side plates first.", "The box closes; two bare holes stay for cables", extra=10),
  G("edges", "Plate edges", "wind the cradle", "Fit the front plate first.", "The bone rolls on its trestles to expose the side and rear screws", extra=20),
  G("foot", "Foot flange", "pin and torque", "Secure the plate edges first.", "Two pins locate the flange while the eight screws go in"),
  G("lugs", "Motor lugs", "hook on", "Fit the foot flange first.", "Three forks hug three corners; two are the same part turned over"),
  G("pins", "Bushes and motor pins", "press", "Fit the motor lugs first.", "Bronze in black forks, yellow pins turn in them with a finger", extra=8),
  G("ball", "Ball", "wind on", "Fit the pins first.", "Two bowls close to a ball 0.68 across; the nut goes down inside, a cap makes the ball whole", extra=20),
  G("lift", "Lifting lugs", "torque", "Fit the ball first.", "Two ochre lugs, front and rear", extra=5),
  G("bracket", "Bracket ring", "hold and bolt", "Fit the lifting lugs first.", "A ring on the outer side"),
  G("ears", "Pauldron ears", "hook on", "Secure the bracket ring first.", "One ear in front and one behind"),
  G("blocks", "Cap blocks and thread sleeves", "drive in", "Secure the pauldron ears first.", "Four yellow threads look outwards"),
  G("jbox", "Junction box", "click in", "Fit the cap blocks first.", "Five clamps snap side by side on a rail"),
  G("cable", "Arm cable", "thread through", "Fit the junction box first.", "The cable goes in at the front and comes out in the box; its yellow plug is parked on the bone", extra=15),
  G("cap", "Cap", "quarter turn", "Fit the roll drive first.", "Drive and box disappear; five quarter turns")]
FITS = [("AR-179", n, "soft cable, bent through") for n in ("AR-158", "AR-178", "AR-157", "AR-154", "AR-174", "AR-180", "AR-181", "AR-153", "AR-151", "AR-155", "AR-176", "AR-156")]+[("AR-180", "AR-181", "sprung fingers"), ("AR-186", "AR-184", "rubber edge grips")]
SUB = Sub("bone", "Arm bone", (151, 199), (-.40, .565, -.415, .415, -1.585, .34), PAGES, P, fits=FITS, view=(38, 12), borne={"AR-153", "AR-159"}, down={"bench": (0, -1, 0)})
COVER = {"bracket", "ears", "blocks", "jbox", "cable", "cap"}
def chest():
    """The shoulder socket as another builder keeps it, loaded with its own kit, and the move from arm axes to the robot's."""
    import importlib.util
    f = os.path.join(kit.HERE, "..", "..", "torso", "chest", "parts", "sockets.py"); mine = sys.modules.pop("kit"); path = sys.path[:]; sys.path.insert(0, os.path.dirname(f))
    try: sp = importlib.util.spec_from_file_location("sockets", f); so = importlib.util.module_from_spec(sp); sp.loader.exec_module(so)
    finally: sys.path[:] = path; sys.modules["kit"] = mine
    o = so.L(0, 0, 0); return so, tuple(zip(*[tuple(a-b for a, b in zip(so.L(*e), o)) for e in ((0, 1, 0), (0, 0, 1), (-1, 0, 0))])), o


def receivers(so):
    """Both hands share the local arm frame. Include each different parked
    position of the common retaining halves, keys and liners on the peg."""
    opposite = so.kit.other(so.SUB)
    flipped = [p for p in opposite.pieces if p.alike is not None]
    assert any(p.pn.startswith("CH-841") for p in flipped)
    return [*so.P, *flipped]


def ear_threads():
    """Four M24 sleeves, outside face e 0.30. Probe the bore and wall
    near each end, then check room for the driver outside both ears."""
    sleeves = [q for p in P if p.pn == "AR-173" for q in p.placed]
    hits = []
    for sign, t in ((s, h) for s in (-1, 1) for h in (.80, 1.16)):
        mount = (.30, sign*.36, -t)
        for e in (.255, .26, .265, .295, .299):
            for angle in range(0, 360, 30):
                y, z, _ = pol(1, angle)
                def material(r):
                    return max(q.depth((e, sign*.36+r*y, -t+r*z)) for q in sleeves)
                if material(.0119) >= 0 or material(.0121) <= 0:
                    hits.append(("M24 bore", mount, e))
                    break
        tool = kit._Wall(rod(mount, X, .4, .027), "M24 driver")
        hits.extend((mount, q.key) for p in P for q in p.placed if kit.meet(q, tool))
    print("FAIL" if hits else "ok  ", "four M24 pauldron seats and outside driver access", hits[:6])
    return hits


def cap_shut():
    """The cap closes the front over the drive, and stays hollow behind it. Drawn
    with the hollow running on through the front, as it once was, it must be refused."""
    import copy
    def faults(q):
        front = [(r, a) for r in (0, .06, .12, .18, .235) for a in range(0, 360, 30) if q.depth(inT(r, a, .5375)) <= 0]
        return front+[("filled", r) for r in (0, .10, .20) if q.depth((.530, r, -BC)) >= 0]
    old = copy.copy(cap); old.cut = [rod((.499, 0, -BC), X, .042, .292, r2=.243), *cap.cut[1:]]
    bad = faults(cap.placed[0]); assert faults(kit.Placed(old, O)), "an open cap passes"
    print("FAIL" if bad else "ok  ", "cap closed in front, hollow behind; the open one is refused", bad[:4])
    return bad


def lower_plate(roll):
    """Size the future elbow's first plate against the real spokes at B 4.50.
    Install before the blade because four socket axes nearly touch its sides."""
    face, back = 1.74, 1.76
    centre = 4.50
    fixed = [q for p in roll.P for q in p.placed]
    plate = kit._Wall(bx(-.36, .36, -.40, .30, face, back), "Lower plate envelope")
    hits = set()
    for d in [*kit._steps([(0, 0, -.350), O]), O]:
        for q in fixed:
            if kit.meet(plate, q, d):
                hits.add(("plate", q.key))
    screws = [pol(.30, 22.5+45*k, -back) for k in range(8)]
    for e, f, z in screws:
        # 17.6 mm bores, 24 mm heads. Allow a 36 mm socket around each.
        assert min(.36-abs(e), .30-f, .40+f) >= .018
        assert math.hypot(e, f) >= .080+.018
        shaft = kit._Wall(rod((e, f, z), Z, .045, .008), "H-16045")
        tool = kit._Wall(rod((e, f, z), neg(Z), .320, .018), "M16 driver")
        for q in fixed:
            if kit.meet(shaft, q) or kit.meet(tool, q):
                hits.add(("bolt", q.key))
        for radius in (.010, .012):
            for angle in range(0, 360, 45):
                x, y, _ = pol(radius, angle)
                if max(q.depth((e+x, f+y, -face+.001)) for q in fixed) <= 0:
                    hits.add(("missing seat", (e, f)))
    print("FAIL" if hits else "ok  ", f"lower plate at B {centre:.2f}, holes at h {centre-back:.2f}, eight M16 from below", sorted(hits))
    return sorted(hits)


def more():
    bad = ear_threads()+cap_shut()
    so, W, o = chest()
    stay = [q for p in receivers(so) if p.pn != "CH-825" and p.page != "pins"
            for q in p.placed]
    print("Both socket hands with retaining halves parked, dust cap and upper pins out")
    def travel(name, pieces):
        mine = [kit.Placed(q.piece, tuple(a+b for a, b in zip(kit._mv(W, q.off), o)), kit._mm(W, q.rot), q.key) for p in pieces for q in p.placed]; hit = {}
        for i in range(96):
            d = 1.13*(1-i/95); v = so.D(d)
            for m in mine:
                for b in stay:
                    if (m.key, b.key) not in hit and kit.meet(m, b, v, 250): hit[m.key, b.key] = d
        print(("FAIL " if hit else "ok   ")+name+": "+", ".join(f"{a} into {b} with {d:.2f} to go" for (a, b), d in sorted(hit.items(), key=lambda h: -h[1])[:12])); bad.extend(hit)
    travel("all bone pages including ears, parked cable, junction box and cap", P)
    import ring as roll
    bad.extend(lower_plate(roll))
    drive = [p for p in roll.P if p.page in roll.DRIVE]
    if not {"AR-214", "AR-225", "AR-227"} <= {p.pn for p in drive}:
        raise ValueError("Missing drive foot, pinion or lead in the insertion check")
    travel("roll ring, drive and lead", roll.P)
    # Check the assembled motor on the same approach as the roll ring.
    installed = [q for part in P if part.page != "cap" for q in part.placed]
    hits = set()
    for part in drive:
        for q in part.placed:
            if part.page in roll.BENCH:
                path = roll.DRIVE_WAY
            else:
                path = [q.turn(d) for d in part.way]
            for d in kit._steps(path):
                for other in installed:
                    if kit.meet(q, other, d):
                        hits.add((q.key, other.key))
    print("FAIL" if hits else "ok  ", "drive and fastener approach to the open bone", sorted(hits))
    bad.extend(hits)
    # The drive is on the fixed post, then the dished cap slides over it.
    # Its bottom opening must also pass the body while the cap is in motion.
    hits = set()
    for part in P:
        for q in part.placed:
            path = [q.turn(d) for d in part.way]
            offsets = [*kit._steps(path), O] if part.page == "cap" else [O]
            for d in offsets:
                for component in drive:
                    for other in component.placed:
                        if kit.meet(q, other, d):
                            hits.add((q.key, other.key))
    print("FAIL" if hits else "ok  ", "drive against the bone and through the cap opening", sorted(hits))
    bad.extend(hits)
    far = max(math.hypot(q.put(v)[0], q.put(v)[1]) for p in P if p.page not in COVER | {"lift"} for q in p.placed for a in p.add for f in a.faces for v in (f[1] if f[0] == "soft" else f) if -1.04 < q.put(v)[2] < -.45); print(f"furthest from the arm's line between t 0.45 and 1.04, lifting lugs apart: {far:.3f}")
    return bad
def pictures():
    from PIL import Image
    f = os.path.join(kit.HERE, "bone-apart.jpg"); ims = []; one = {"neck", "ribs", "sides", "front"}; two = {"edges", "foot", "lugs", "pins", "ball", "lift"}
    for t, on, v in (("Arm bone 1: neck, ribs, four plates", one, (38, 14)), ("Arm bone 2: foot flange, motor lugs, ball, lifting lugs", two, (205, 16)), ("Arm bone 3: bracket, junction box, cable, cap", COVER, (52, 14))):
        kit.draw(SUB, f, only={p.pn for p in P if p.page in on}, title=t, view=v, size=(1536, 1150)); ims.append(Image.open(f).copy())
    out = Image.new("RGB", (1536, 1150*len(ims))); [out.paste(i, (0, 1150*k)) for k, i in enumerate(ims)]; out.save(f, quality=85)
if __name__ == "__main__":
    if "more" in sys.argv: sys.exit(bool(more()))
    try: kit.main(SUB)
    finally: "draw" in sys.argv and pictures()
