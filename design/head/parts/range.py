#!/usr/bin/env python3
"""The head's range finder on its folding mast. Page: range.md. Run: see kit.py. `more` holds its own checks (swing, light, lead, spring).
Load it with importlib under a name of your own (`range` is a Python word). Local axes: x as the robot's, y forward and z up from the hinge line; in the head, v forward from the hinge and w up from the slot's middle."""
import importlib.util, math, os, sys
_DIR = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, _DIR)
import kit
from kit import Piece, Page, Sub, Shape, box, prism, rod, turned
def _load(name, alias):
    s = importlib.util.spec_from_file_location(alias, os.path.join(_DIR, name+".py")); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
C = _load("camera", "camera_for_range")                           # its gear, glass, screws and geared motor: the same parts
# --- the brow may still move: change these, everything above the hinge follows ------------------------------------------
SLOT_Z, SLOT_HALF_H, SLOT_HALF_W, BROW_Y, BROW_OUT = 16.740, .018, .090, .908, .934   # slot's middle, half its height and width, the brow's inner and outer face there
HY, HZ = .60, 16.23                                               # hinge line, along X
MAST = SLOT_Z-HZ                                                  # hinge line to the middle of the glasses
REACH, LIP, PLATE_Z = .595, 16.46, 16.204
# --- what moves in the game, t from 0 to 1 ---------------------------------------------------------------------------
def SWING(t): return 90*(1-t)                                     # degrees back from upright: 0 lies back, 1 stands
def SWEEP(t): return 360*t                                        # degrees of the turning prism; its pinion turns the other way, 54/14 as fast
STOP, CLEAR = .0120, .005                                         # the receiver's nose, half its opening; what every beam keeps free to the slot's edge. An echo from the ring comes in 2 degrees askew and uses just that much
AIM_WAY = .0005                                                   # one turn of the aiming screw
# --- shapes ----------------------------------------------------------------------------------------------------------
X, Y, Z, DOWN = (1, 0, 0), (0, 1, 0), (0, 0, 1), (0, 0, -1)
def p(x, y, z): return x, HY+y, HZ+z
def h(x, v, w): return x, HY+v, SLOT_Z+w
def B(x0, x1, y0, y1, z0, z1): return box(x0, x1, HY+y0, HY+y1, HZ+z0, HZ+z1)
def HB(x0, x1, v0, v1, w0, w1): return box(x0, x1, HY+v0, HY+v1, SLOT_Z+w0, SLOT_Z+w1)
def U(z0, z1, r, r0=0, c=(0, 0), m=24): return rod(p(*c, z0), Z, z1-z0, r, r0, m=m)
def A(x0, x1, r, r0=0, c=(0, 0), m=24): return rod(p(x0, *c), X, x1-x0, r, r0, m=m)                 # along the hinge
def T(x, v0, v1, r, r0=0, m=32): return rod(h(x, v0, 0), Y, v1-v0, r, r0, m=m)                      # along the light
def YZ(pts, x0, x1): return prism([(HY+a, HZ+b) for a, b in pts], "x", x0, x1)
def lens(x, v0, v1, r, front, back): g = C.glass(0, v1-v0, r, front, back); return kit._put(g, (kit.I3, (x-C.AX, HY+v0-C.AY, SLOT_Z-C.LZ)))
def frame4(x, v0, v1, w, t): return [HB(-x, x, v0, v1, w-t, w), HB(-x, x, v0, v1, -w, t-w), HB(-x, t-x, v0, v1, -w, w), HB(x-t, x, v0, v1, -w, w)]
P = C.Kitbag(); C.add = P.add                                     # camera.py's helpers now fill this list
def add(pn, name, page, solids, job, joint, holds, way, apart, mat, made="steel", **k): k.setdefault("carry", "pocket"); return P.add(pn, name, page, solids, job, joint, holds, way=[way], apart=apart, mat=mat, made=made, **k)
def low(tag, page, pts, d, mm, job, hosts, apart, **k): C.screws(tag, page, pts, d, mm, job, hosts, low=True, apart=apart, **k)
XS, XR, XM = -.048, .040, -.014                                   # sender, receiver, motor
TX = .030                                                         # mast tubes
M8 = [(s*.050, y) for s in (1, -1) for y in (-.085, -.010)]

# ==== 1 foot ==========================================================================================================
foot = add("HD-661", "Range finder foot", "foot", [B(-.068, .068, -.110, .0148, -.026, -.014), YZ([(.0115, -.015), (.0115, .006), (.006, .054), (-.006, .054), (-.040, .040), (-.054, .006), (-.054, -.015)], .024, .032), YZ([(.0115, -.015), (.0115, .006), (.005, .0115), (-.005, .0115), (-.025, -.015)], -.032, -.024)],
    "stands on the bridge plate and carries the hinge", "four M8 screws into the bridge plate, from above", "stands on the bench", (0, 0, .2), (0, 0, -.13), "dark", "aluminium, milled, black", carry="hand")
foot.cut += [U(-.03, 0, .0045, c=c, m=16) for c in M8]+[U(-.0190, 0, .0075, c=c, m=16) for c in M8]+[U(-.03, 0, .0153, c=(0, -.05)), U(-.0235, 0, .0186, c=(0, -.05)), U(-.0194, -.0177, .0197, c=(0, -.05)), A(-.04, .04, .0065)]
CONES = [rod(p(.0236, *c), X, .0090, .0034, r2=.0047, m=16) for c in ((0, .045), (-.045, 0))]; foot.cut += CONES
add("HD-662", "Socket", "foot", [U(-.050, -.0235, .015, .0085, c=(0, -.05)), U(-.040, -.0235, .0145, c=(0, -.05)), U(-.0235, -.0195, .0182, c=(0, -.05))], "takes the bridge's plug from below, like the camera's", "a step in the foot, a spring ring over it", "lies in its step", (0, 0, .1), (0, -.10, .02), "green", "plastic, contacts inside", ready="sealed contacts")
add("R-38", "Spring ring 38", "foot", [U(-.0193, -.0178, .0194, .0165, c=(0, -.05))], "keeps the socket down when the plug is pushed on", "springs into its groove", "springs into its groove", (0, 0, .1), (0, -.10, .05), "steel", "spring steel", tool="ring pliers")
add("HD-664", "Buffer", "foot", [U(-.0140, -.0122, .005, c=(TX, -.080), m=16), U(-.022, -.0140, .003, c=(TX, -.080), m=12)], "the mast lies down on them without a knock", "a rubber stem pressed into its hole", "the press fit", (0, 0, .06), (0, 0, .06), "rubber", "rubber", at=[(0, 0, 0), (-2*TX, 0, 0)])
foot.cut += [U(-.0225, 0, .003, c=(s*TX, -.080), m=12) for s in (1, -1)]
# ==== 2 hinge =========================================================================================================
add("HD-667", "Hinge bush", "hinge", [A(.024, .032, .0065, .005), A(.032, .0332, .0095, .005)], "lets the mast turn without play or grease", "pressed into the foot's ears", "the press fit", (.05, 0, 0), (.09, 0, -.08), "brass", "bronze", mirror="x", tool="mallet")
SPRING_IN = .0075
add("HD-665", "Counter-spring", "hinge", [A(.0035, .0215, .0105, SPRING_IN), rod(p(.0185, -.009, -.001), Z, .086, .0015, m=10), rod(p(.005, 0, -.0122), (0, -1, 0), .028, .0015, m=10)], "carries most of the head's weight, so that it can't drop on your hand", "coiled round the hinge pin, one end on the foot, the other in the mast's base", "stands between the ears", (0, 0, .12), (0, .02, -.02), "steel", "spring steel wire 3 mm, six turns", mirror="x")
def tubeholes(z0, z1): return [U(z0, z1, .008, c=(s*TX, 0)) for s in (1, -1)]
LEG = [(-.0085, -.0085), (.006, -.0138), (.0135, -.0138), (.0140, .02), (.0145, .072), (-.012, .072), (-.012, 0)]
base = add("HD-666", "Mast base", "hinge", [YZ(LEG, .0335, .0395), YZ(LEG, -.0395, -.0335), B(-.0425, .0425, -.012, .0145, .070, .090)], "holds the two tubes, turns on the pin; its toes stop it upright", "the hinge pin through both legs", "stands over the ears", (0, 0, .15), (0, 0, .07), "dark", "aluminium, milled, black", carry="hand")
base.cut += [A(-.05, .05, .005), U(.06, .1, .0032), *[U(.06, .0855, .0017, c=(s*.0185, -.009), m=10) for s in (1, -1)], *tubeholes(.076, .1)]
add("HD-668", "Hinge pin", "hinge", [A(-.0425, .0418, .005), A(-.0430, -.0397, .0068)], "the mast turns on it", "spring ring in its groove", "sits in legs, bushes and springs", (-.10, 0, 0), (-.11, 0, 0), "steel", "steel, ground", tool="hand").cut += [A(.0397, .0408, .0060, .0043)]
add("R-10", "Spring ring 10", "hinge", [A(.0398, .0407, .0068, .0043)], "keeps the pin in", "springs into its groove", "springs into its groove", (.05, 0, 0), (.13, 0, 0), "steel", "spring steel", tool="ring pliers")
# ==== 3 catch =========================================================================================================
K = (0, .045); base.cut.append(A(.03, .05, .0060, c=K))
add("HD-671", "Catch sleeve", "catch", [A(.0335, .0570, .0060, .0050, c=K), A(.0395, .0420, .0085, .0055, c=K), A(.0555, .0570, .0060, .0024, c=K)], "guides the catch bolt", "M12 fine thread in the mast's right leg", "its thread", (.06, 0, 0), (.07, 0, .04), "steel", tool="wrench")
add("HD-670", "Mast catch spring", "catch", [A(.0406, .0554, .0047, .0027, c=K, m=16)], "snaps the bolt into its hole", "squeezed in the sleeve", "lies in the sleeve", (-.05, 0, 0), (.10, 0, .04), "steel", "spring steel")
add("HD-669", "Catch bolt", "catch", [rod(p(.0255, *K), X, .0070, .0036, r2=.0046, m=16), A(.0325, .0405, .0049, c=K), A(.0405, .0640, .0022, c=K)], "its cone seats in the foot's ear without play: one hole for upright, one for lying", "runs in the sleeve, pushed by its spring", "lies in the sleeve", (-.05, 0, 0), (.045, 0, .04), "steel", "hardened steel")
add("HD-672", "Mast release knob", "catch", [A(.0585, .0685, .0085, c=K)], "pull it and the mast is free", "M4 thread on the bolt's end", "its thread", (.04, 0, 0), (.14, 0, .04), "yellow", "aluminium, knurled", cut=[A(.05, .0641, .0022, c=K)])
# ==== 4 mast ==========================================================================================================
TOP = MAST-.040                                                   # the head's underside
add("HD-673", "Mast tube", "mast", [U(.076, TOP-.004, .008, .006, c=(TX, 0))], "carries the head up to the slot", "clamped at base, rungs and top block", "sits in the base", (0, 0, .5), (0, 0, .10), "steel", "aluminium tube 16 by 2", at=[(0, 0, 0), (-2*TX, 0, 0)])
RUNGS = [.090+(TOP-.030-.090)*k/3-.007 for k in (1, 2)]
rung = add("HD-674", "Rung", "mast", [B(-.0425, .0425, -.012, .0145, RUNGS[0], RUNGS[0]+.014)], "ties the tubes together, and the cable runs through it", "one clamp screw to each tube", "a hand, on the tubes", (0, 0, .5), (0, 0, .13), "dark", "aluminium, black", at=[(0, 0, 0), (0, 0, RUNGS[1]-RUNGS[0])])
rung.cut += [U(.0, 1, .0032), *tubeholes(0, 1)]
top = add("HD-675", "Top block", "mast", [B(-.0425, .0425, -.012, .0145, TOP-.030, TOP-.010), B(-.056, .056, -.012, .050, TOP-.012, TOP)], "the head stands on it", "one clamp screw to each tube", "sits on the tubes' ends", (0, 0, .2), (0, 0, .17), "dark", "aluminium, milled, black", cut=[U(0, 1, .0032), *tubeholes(0, TOP-.004)])
back = (0, -1, 0)
for tag, z, g in (("base", .080, base), ("rung", RUNGS[0]+.007, rung), ("top", TOP-.021, top)):
    low(tag, "mast", [p(s*TX, .0145, z) for s in (1, -1)], back, 6, "clamp a tube", [g], (0, .06, .07 if g is base else .13 if g is rung else .17))
q = P[-2]; q.placed += [kit.Placed(q, (a.off[0], a.off[1], a.off[2]+RUNGS[1]-RUNGS[0]), a.rot) for a in list(q.placed)]
# ==== 5 sender ========================================================================================================
BV = .1482                                                        # middle of the sender's ball: it tilts about this
UPH = (0, 0, .16)
def ap(v, w=.16, x=0): return x, v, w
HOLLOW = T(XS, .080, .1505, .0080)
send = add("HD-676", "Sender tube", "sender", [T(XS, .085, .158, .0100), kit.ball(h(XS, BV, 0), .0145)], "makes a narrow beam of the lamp's light", "its ball in the lens plate, a threaded ring behind it", "lies on the bench", (0, -.14, 0), ap(-.10, .34), "dark", "aluminium, turned, black", cut=[HOLLOW, T(XS, .14, .17, .0068), HB(XS-.02, XS+.02, .158, .17, -.02, .02)])
g = [("HD-677", "Sender glass", [lens(XS, .1455, .1505, .0079, .0006, .0008)], "narrows the light", "glass", "glass", "lies on the step", .01), ("HD-678", "Sender spacer", [T(XS, .1285, .1455, .0079, .0064)], "keeps the glasses apart", "brass", "brass tube", "lies on the glass", .04)]
for k in (0, 1):
    for pn, name, s, job, mat, made, holds, a in g: add(pn+"@2"*k, name, "sender", kit._put(s, (kit.I3, (0, -.022*k, 0))), job, "held by the lamp's stem behind them", holds, (0, -.06, 0), ap(-.22-a-.06*k, .34), mat, made)
add("HD-679", "Sender lamp", "sender", [T(XS, .078, .085, .0098), T(XS, .085, .1065, .0079), T(XS, .1065, .112, .0035)], "sends a flash too short to see; on the bench a red spot beside it", "its stem pressed into the tube", "the press fit", (0, -.06, 0), ap(-.38, .34), "green", "plastic board, diode in a brass can", ready="diode set in its can to a hair")
# ==== 6 receiver ======================================================================================================
recv = add("HD-680", "Receiver tube", "receiver", [T(XR, .085, .150, .0215, .0180), T(XR, .150, .1555, .0195, .0165), T(XR, .1555, .158, .0195, STOP)], "keeps all other light off the catcher; its narrow nose keeps the light clear of the brow", "M39 fine thread in the lens plate", "stands on its nose on the bench", (0, -.12, 0), ap(-.10, .24), "dark", "aluminium, turned, black", cut=[T(XR, .149, .1555, .0180), T(XR, .1149, .1166, .0196)])
add("HD-681", "Receiver glass", "receiver", [lens(XR, .1465, .1555, .0179, .0020, .0030)], "gathers the light that comes back", "against the step", "lies on the step", (0, -.09, 0), ap(-.20, .24), "glass", "glass")
add("HD-682", "Receiver spacer", "receiver", [T(XR, .1206, .1465, .0179, .0160)], "sets the distance", "between glass and filter", "lies on the glass", (0, -.09, 0), ap(-.25, .24), "brass", "brass tube")
add("HD-683", "Filter", "receiver", [T(XR, .1166, .1206, .0179)], "lets only the lamp's own colour through; you see the room dark red", "the spring ring behind it", "lies on the spacer", (0, -.09, 0), ap(-.29, .24), "red", "glass, dark red")
add("R-38@recv", "Spring ring 38", "receiver", [T(XR, .1150, .1165, .0194, .0165)], "keeps glass, spacer and filter in", "springs into its groove", "springs into its groove", (0, -.09, 0), ap(-.32, .24), "steel", "spring steel", tool="ring pliers")
add("HD-684", "Catcher", "receiver", [T(XR, .080, .085, .0215), T(XR, .085, .096, .0179), T(XR, .096, .099, .005), T(XR, .0775, .080, .003)], "feels the light come back; the small lamp behind goes from amber to green when the spot is on it", "snaps into the tube", "snaps in", (0, -.06, 0), ap(-.39, .24), "green", "plastic board, chip", ready="light chip soldered on its board")
# ==== 7 lens plate ====================================================================================================
plate = add("HD-685", "Lens plate", "aim", [HB(-.0785, .0785, .150, .158, -.0355, .0355), T(XS, .134, .150, .0175), T(XS, .158, .168, .0150)], "everything that sees sits in it, so nothing shifts", "four screws into the housing", "lies on the bench", (0, .1, 0), ap(.02), "frame", "aluminium, milled", carry="hand", cut=[T(XS, .13, .157, .0147), T(XS, .15, .17, .0115), T(XR, .14, .16, .0195), T(XM, .14, .17, .0035)])
add("HD-686", "Ball ring", "aim", [T(XS, .1354, .1394, .0147, .0115)], "holds the sender's ball so that it still tilts", "M30 fine thread in the plate", "its thread", (0, -.09, 0), ap(-.05, .34), "yellow", "brass", tool="pin wrench", cut=[HB(XS-.02, XS+.02, .135, .1365, -.0015, .0015)])
# ==== 8 aiming ========================================================================================================
AV = .092
brk = add("HD-690", "Aiming bracket", "aim", [HB(-.077, -.067, .086, .150, -.019, .019), HB(-.068, -.0265, .086, .098, -.0165, -.0108), HB(-.068, -.0265, .086, .098, .0108, .0165), HB(-.032, -.0265, .086, .098, -.0165, .0165)], "goes round the sender's tail", "two screws through the lens plate", "a hand, against the plate", (0, -.10, 0), ap(-.12, .06, -.07), "frame", "aluminium, milled")
brk.cut += [rod(h(-.0330, AV, 0), X, .0044, .0036, m=14), rod(h(-.08, AV, 0), X, .02, .0030, m=12)]
low("bracket", "aim", [h(-.072, .1538, s*.012) for s in (1, -1)], back, 16, "hold the aiming bracket", [plate, brk], ap(.05, .10, -.09), sunk=True)
add("HD-691", "Aiming spring", "aim", [rod(h(-.0379, AV, 0), X, .0090, .0034, .0022, m=14)], "presses the sender's tail against the screw, so there is no play", "squeezed in its pocket", "sits in its pocket", (-.004, -.06, 0), ap(-.22, .04, 0), "steel", "spring steel")
add("HD-692", "Aiming screw", "aim", [rod(h(-.0775, AV, 0), X, .0193, .0030, m=12), rod(h(-.0815, AV, 0), X, .0040, .0088, m=20)], "one turn walks the sender's spot on to the receiver's", "M6 fine thread in the bracket", "its thread", (-.04, 0, 0), ap(-.16, .06, -.15), "yellow", "brass, knurled")
# ==== 9 prism =========================================================================================================
add("HD-687", "Prism bearing", "prism", [T(XS, .1590, .1650, .0195, .0150)], "the prism runs on it", "pressed on the plate's hub", "the press fit", (0, .05, 0), ap(.08), "steel", ready="ground balls in sealed races", tool="mallet")
ring = add("HD-688", "Prism ring, 54 teeth", "prism", [C.gear(h(XS, .1630, 0), Y, .0050, 54, .001, 0, .0196), T(XS, .1595, .1690, .0256, .0195), T(XS, .1685, .1815, .0256, .0125)], "turns the prism", "pressed on the bearing", "the press fit", (0, .06, 0), ap(.13), "brass", "bronze, teeth cut", tool="mallet", cut=[T(XS, .1705, .19, .0146), T(XS, .1784, .1797, .0154)])
add("HD-689", "Prism", "prism", [T(XS, .1705, .1783, .0145)], "bends the beam by two degrees; as it turns, the beam draws a ring", "a spring ring in front of it", "lies in the ring", (0, .06, 0), ap(.18), "glass", "glass, ground to a wedge", cut=[prism([(XS-.016, HY+.1745), (XS+.016, HY+.1780), (XS+.016, HY+.19), (XS-.016, HY+.19)], "z", SLOT_Z-.02, SLOT_Z+.02)])
add("R-30", "Spring ring 30", "prism", [T(XS, .1785, .1796, .0152, .0128)], "keeps the prism in", "springs into its groove", "springs into its groove", (0, .06, 0), ap(.22), "steel", "spring steel", tool="ring pliers")
ears = C.motor("sweep", "prism", h(XM, .150, 0), Y, Z, "turns the prism", ap(-.12, .16), (0, -.09, 0))
low("sweep", "prism", ears, Y, 8, "hold the motor", [plate], ap(-.20, .16))
add("HD-626", "Pinion, 14 teeth", "prism", [C.gear(h(XM, .1630, 0), Y, .0052, 14, .001, 180+180/14, .003)], "ties the prism to its motor", "pressed on the motor's shaft", "a tight fit on the shaft", (0, .06, 0), ap(.09, .13, .02), "steel", "hardened steel", tool="mallet")
# ==== 10 housing ======================================================================================================
BOLT = [(s*.048, v) for s in (1, -1) for v in (.012, .040)]; S4 = [(s*.076, u*.030) for s in (1, -1) for u in (1, -1)]; FL = [(s*.0910, u*.018) for s in (1, -1) for u in (1, -1)]; BW = -.0255
shell = add("HD-694", "Range finder housing", "house", [HB(-.086, .086, -.008, .200, .036, .040), HB(-.086, .086, -.008, .200, -.040, -.036), HB(-.086, -.082, -.008, .200, -.040, .040), HB(.082, .086, -.008, .200, -.040, .040),
    *[HB(min(a, b), max(a, b), .138, .150, min(c, d), max(c, d)) for s in (1, -1) for u in (1, -1) for a, b, c, d in ((s*.070, s*.083, u*.024, u*.037),)], *[HB(x-.008, x+.008, .004, .048, -.037, -.0310) for x in (.048, -.048)],
    *[HB(min(s*.057, s*.083), max(s*.057, s*.083), .004, .078, -.030, -.021) for s in (1, -1)], *[HB(min(s*.070, s*.083), max(s*.070, s*.083), -.008, .008, .004, .016) for s in (1, -1)], *[HB(min(s*.085, s*.097), max(s*.085, s*.097), .184, .200, -.026, .026) for s in (1, -1)]],
    "keeps rain and dust off, and holds it all to the mast", "four screws into it from the lens plate", "stands on the bench", (0, -.20, 0), ap(-.10, .02), "frame", "aluminium, cast, painted dark grey", carry="hand", cut=[HB(-.0624, .0624, -.01, .0745, -.0267, -.0243), rod(h(0, 0, -.05), Z, .02, .0045, m=16)])
low("plate", "house", [h(x, .158, w) for x, w in S4], back, 16, "hold the lens plate", [plate, shell], ap(.12, .10))
board = add("HD-695", "Measuring board", "house", [HB(-.062, .062, .012, .074, BW-.001, BW+.001), HB(-.0545, .0545, .021, .029, BW+.001, -.0120), HB(.010, .040, .040, .065, BW+.001, -.0195)], "counts the time from flash to echo: seven thousand-millionths of a second for a metre there and back", "slides in two grooves; the rear cap keeps it in", "its grooves", (0, -.10, 0), ap(-.24, -.03), "green", "plastic board, chips", ready="chips soldered on their board")
PX = [-.045, -.015, .015, .045]
add("HD-659", "Cable plug", "house", [T(PX[0], .0125, .0205, .0052, m=16)], "joins a cable to the board; a small lamp beside it goes green", "contacts and a snap", "snaps in", (0, -.05, 0), ap(-.38, -.02), "yellow", "plastic", ready="sealed contacts", at=[(x-PX[0], 0, -.0178) for x in PX], cut=[T(PX[0], .012, .021, .0023, m=10)])
def soft(tag, pts): add(f"HD-693@{tag}", "Short cable", "house", kit.pipe([h(*a) for a in pts], .0018, m=8), "current one way, pulses the other", "a plug at each end", "clicks on its contacts", (0, -.09, 0), ap(-.30, .05), "green", "plastic round copper")
LEADS = {"lamp": [(XS, .0777, 0), (XS, .040, .010), (-.045, .006, .004), (-.045, .006, -.0178), (-.045, .0195, -.0178)], "motor": [(XM, .1035, .004), (XM, .060, .008), (-.015, .006, .002), (-.015, .006, -.0178), (-.015, .0195, -.0178)], "catcher": [(XR, .0773, 0), (XR, .040, .012), (.045, .006, .004), (.045, .006, -.0178), (.045, .0195, -.0178)]}
for k, v in LEADS.items(): soft(k, v)
# ==== 11 window =======================================================================================================
front = add("HD-698", "Front frame", "window", [HB(-.0860, .0860, .200, .215, -.040, .040), HB(-.0970, .0970, .200, .212, -.026, .026)], "shows two round dark glasses and nothing else", "four screws into the housing's flange", "a hand, against the housing", (0, .08, 0), ap(.36, .16), "dark", "aluminium, milled, black", carry="hand", cut=[HB(-.0770, .0770, .19, .2105, -.0290, .0290), T(XS, .2, .22, .0165), T(XR, .2, .22, .0175)])
add("HD-696", "Window seal", "window", frame4(.0769, .2005, .2104, .0289, .0036)+[HB(-.0769, .0769, .2085, .2104, w0, w1) for w0, w1 in ((-.0289, -.0220), (.0220, .0289))], "holds the glass like a car's windscreen and keeps rain out", "a rubber frame pressed into its recess", "the press fit", (0, -.06, 0), ap(.31, .16), "rubber", "rubber, moulded")
add("HD-697", "Window", "window", [HB(-.0732, .0732, .2045, .2084, -.0252, .0252)], "dark from outside, clear for the lamp's own colour", "clamped in the rubber frame", "the rubber", (0, -.05, 0), ap(.27, .16), "glass", "glass, nearly black")
low("window", "window", [h(x, .212, w) for x, w in FL], back, 20, "hold the front frame", [front, shell], ap(.42, .16))
# ==== 12 onto the mast ================================================================================================
low("head", "join", [h(x, v, -.052) for x, v in BOLT], Z, 20, "hold the head on the mast", [top, shell], (0, 0, .10))
RISE = .0705                                                      # where the lead enters the base, up from the hinge line
def bend(deg, n=20):
    """Middle line of the lead at the hinge with the mast deg back: it leaves the socket upwards and enters the base along the mast. The bow grows as the mast lies down, so that its length stays."""
    a = math.radians(deg); s, e, d = (-.050, -.0195), (-RISE*math.sin(a), RISE*math.cos(a)), (-math.sin(a), math.cos(a))
    def curve(k): c = [s, (s[0], s[1]+k), (e[0]-k*d[0], e[1]-k*d[1]), e]; return [tuple(sum(m*q[i] for m, q in zip(((1-t)**3, 3*t*(1-t)**2, 3*t*t*(1-t), t**3), c)) for i in (0, 1)) for t in (j/n for j in range(n+1))]
    lo, hi = .001, .30
    for _ in range(40): m = (lo+hi)/2; lo, hi = (m, hi) if long(curve(m)) < LOOP else (lo, m)
    return curve(lo)
def long(q): return sum(math.dist(a, b) for a, b in zip(q, q[1:]))
LOOP = .112                                                       # length of the bow at the hinge
def bow(deg): return kit.pipe([p(0, y, z) for y, z in bend(deg)], .0022, m=8)
add("HD-663", "Mast cable", "join", bow(0)+kit.pipe([p(0, 0, RISE), h(0, 0, -.026), h(.015, .004, -.0178), h(.015, .0195, -.0178)], .0022, m=8)+[rod(h(0, 0, -.0400), Z, .0040, .0044, m=14)], "current up, distances down", "a plug at each end; a rubber lip where it enters the head", "threaded through base, rungs and top block", (0, -.03, 0), (-.14, 0, 0), "green", "plastic round copper")
rcap = add("HD-699", "Range finder rear cap", "join", [HB(-.086, .086, -.015, -.008, -.040, .040), *frame4(.0690, -.008, -.003, .0350, .003)], "closes the head", "two sunk screws into the housing", "its rim sits in the housing", (0, -.08, 0), ap(-.46, .0), "ivory", "aluminium, cast")
add("OR-1502", "Round seal 150", "join", frame4(.0712, -.0079, -.0052, .0359, .0021), "keeps rain out", "stretched round the cap's rim, squeezed by the housing", "sits on the cap's rim", (0, -.07, 0), ap(-.42, .0), "rubber", "rubber"); P.insert(-2, P.pop())
low("cap", "join", [h(s*.0765, -.0106, .010) for s in (1, -1)], Y, 16, "hold the rear cap", [rcap, shell], ap(-.52, .0), sunk=True)

# ==== pages ===========================================================================================================
def G(id, title, control, tell, see, **k): return Page(id, title, control, "bench", tell, see, **k)
PAGES = [G("foot", "Range finder foot with its socket", "spring ring", "Fit the socket into the range finder foot.", "A black foot with two ears, a green socket looking down"),
  G("hinge", "Hinge", "push a pin through", "Pin the mast base to the range finder foot.", "Two springs lift the mast's base against its stop; push it down and it comes back", extra=6),
  G("catch", "Catch", "wind in, then let it snap", "Wind the catch sleeve into the mast base.", "Swing the base: click upright, click lying down; pull the yellow knob and it is free", extra=8),
  G("mast", "Mast", "slide on, then clamp", "Clamp the rungs and top block on the mast tubes.", "A ladder of two tubes, half a metre high, without any play"),
  G("sender", "Sender", "drop in", "Drop the glasses into the sender tube.", "Glass, brass, glass, brass, then the lamp shuts the tube", waits=[]),
  G("receiver", "Receiver", "close a spring ring", "Drop the glass and filter into the receiver tube.", "A big glass at one end, dark red inside: look through and the room is red", waits=[]),
  G("aim", "Lens plate, and aiming", "screw in by hand, then turn one screw", "Fit both tubes in the lens plate, then aim the sender.", "Two eyes side by side, the small one tilts in its ball. On the bench cable a red spot stands beside the ring on the bench card. One turn walks it into the ring and the small lamp behind the receiver goes from amber to green", waits=["sender", "receiver"], extra=20),
  G("prism", "Turning prism", "press, then spin with a finger", "Fit the prism to the lens plate.", "Spin the bronze ring: the red spot draws a ring on the bench card", extra=8),
  G("house", "Range finder housing and cables", "slide in, then plug", "Slide the lens plate into the range finder housing.", "The works vanish into the housing; four yellow plugs in a row, the last one waits for the mast", extra=4),
  G("window", "Window", "press into rubber", "Fit the window to the range finder housing.", "Two small dark glasses, and behind the left one a glint that moves"),
  G("join", "Range finder on its mast, and a first swing", "bolts, then swing", "Screw the range finder housing onto the mast.", "Pull the knob, lay the mast down, lift it: it comes up nearly by itself and clicks; then the prism starts to turn", waits=["mast", "window"], extra=30)]
pl = lambda s: [q for a in P if a.pn in s for q in a.placed]
PG = lambda *n: {a.pn for a in P if a.page in n}
key = lambda *n: {a.pn for a in P if kit.short(a.pn) in n or a.pn in n}
SOFT = key("HD-693", "HD-663"); STILL = PG("foot") | key("HD-667"); TWIST = key("HD-665")
SWINGS = {a.pn for a in P}-STILL-TWIST-{"HD-663"}
LOADS = [("the mast", "join", pl(PG("foot", "hinge", "mast")), [(0, 0, -.12)]), ("the catch", "catch", pl(PG("catch")), [(.06, 0, 0)]), ("the mast's lead", "join", pl({"HD-663"}), [(0, 0, .1)]), ("the sender", "aim", pl(PG("sender")), [(0, -.12, 0)]), ("the receiver", "aim", pl(PG("receiver")), [(0, -.12, 0)]),
         ("the works", "house", pl(PG("aim", "prism")), [(0, .15, 0)]), ("the housing", "house", pl(PG("house")-SOFT), [(0, -.2, 0)]), ("the leads", "house", pl(SOFT-{"HD-663"}), [(0, -.1, 0)]), ("the front", "window", pl(PG("window")), [(0, .1, 0)]), ("the rear cap and the head's screws", "join", pl(PG("join")-SOFT), [(0, -.1, 0)])]
FITS = [("OR-1502", "HD-694", "squeezed"), ("HD-696", "HD-694", "squeezed")]
# --- stand-ins for the neighbours, as the README has them; the brow is the real one from bowl.py -------------------------
bowl = _load("bowl", "bowl_for_range")
_pl = box(-.66, .66, .02, .62, 16.192, PLATE_Z); _holes = [rod((0, .55, 16.1), Z, .2, .018)]+[rod(p(x, y, -.1), Z, .2, .0034) for x, y in M8]
PLATE = Shape(_pl.lo, _pl.hi, lambda q: min(_pl.depth(q), *[-c.depth(q) for c in _holes]), _pl.faces)
M8HEADS = [rod(p(x, y, -.0190), Z, .0044, .0065) for x, y in M8]
NEAR = [PLATE, *M8HEADS, box(.13, .47, .20, .575, PLATE_Z, 16.462), box(-.47, -.13, .20, .575, PLATE_Z, 16.462), box(-.30, .30, -.50, -.10, 16.140, 16.420), box(-.5, .5, .35, .75, 16.850, 16.90), *bowl.b_all]
HINGE = ((0, HY, HZ), X)
MOVES = [("mast, lying to upright", SWINGS-{"HD-669"}, lambda t: turned(*HINGE, SWING(t)), key("HD-663", "HD-665", "HD-669")), ("prism", key("HD-688", "HD-689", "R-30"), lambda t: turned(h(XS, 0, 0), Y, SWEEP(t)), key("HD-626"))]
SHARED = {"HD-620", "HD-626", "HD-659"}                          # the camera's own parts, used again; the kit takes one span of numbers, `more` checks the rest
SUB = Sub("range", "Range finder", (620, 699), (-.10, .10, .48, .83, 16.180, 16.80), PAGES, P, fits=FITS, fixed=NEAR, moves=MOVES, loads=LOADS, view=(-38, 16), down={"bench": DOWN})
def points(q): return [q.put(v) for a in q.piece.add for f in a.faces for v in (f[1] if f[0] == "soft" else f)]
def more():
    """The range finder's own checks; returns what fails."""
    bad = []; mine = SWINGS | TWIST; hit = lambda a, b, o=(0, 0, 0): frozenset((a.key, b.key)) not in {frozenset(f[:2]) for f in FITS} and kit.meet(a, b, o, 250)
    # 1 room of the swing
    cloud = [v for q in pl(SWINGS) for v in points(q)]; far = max(math.hypot(v[1]-HY, v[2]-HZ) for v in cloud); wide = max(abs(v[0]) for v in cloud); flat = [(v[1]-HY)+HZ for v in cloud]
    print(f"  swing: {far:.4f} from the hinge line, |X| {wide:.3f}; lying Z{min(flat):.3f}..{max(flat):.3f}")
    if far > REACH: bad.append(f"the swing needs {far:.4f}, more than {REACH}")
    if wide > .10: bad.append("wider than 0.10")
    if max(flat) > LIP: bad.append(f"lying it stands up to Z{max(flat):.3f}, over the brow's lip")
    bad += [f"{a.pn} is neither ours nor shared" for a in P if a.pn.startswith("HD-") and not 661 <= int(a.pn[3:6]) <= 699 and kit.short(a.pn) not in SHARED]
    if len({kit.short(a.pn) for a in P if a.pn.startswith("HD-")}-SHARED) != 39: bad.append("not 39 numbers of our own")
    # 2 loads into each other, and hand-fed ways the bench loads leave out
    works, case, mast = pl(PG("sender", "receiver", "aim", "prism")), pl(PG("house")-SOFT-key("HD-695", "HD-659", "L-06016@plate", "L-06016@plate1")), pl(PG("foot", "hinge", "catch", "mast"))
    head = works+case+pl(PG("window")); plate_ = pl({"HD-685", "HD-686"})
    def together(name, a, b, d, n=20):
        s = {(q.key, r.key) for i in range(n+1) for q in a for r in b if hit(q, r, tuple(c*(1-i/n) for c in d))}; bad.extend(f"{name}: {i} hits {j}" for i, j in s)
    together("catch into the leg", pl(PG("catch")-{"HD-669"}), pl(PG("foot", "hinge")), (.06, 0, 0)); together("sender into the plate", pl(PG("sender")), pl({"HD-685"}), (0, -.12, 0)); together("receiver into the plate", pl(PG("receiver")), pl({"HD-685"} | PG("sender")), (0, -.12, 0)); together("ball ring over the tail", pl({"HD-686"}), pl(PG("sender", "receiver") | {"HD-685"}), (0, -.10, 0))
    together("bracket", pl({"HD-690"}), pl(PG("sender", "receiver")) + plate_, (0, -.12, 0)); together("prism and motor", pl(PG("prism")-key("HD-620", "L-06008")), works[:0]+pl(PG("sender", "receiver", "aim"))+plate_, (0, .06, 0)); together("motor", pl(key("HD-620", "L-06008")), pl(PG("sender", "receiver", "aim"))+plate_, (0, -.09, 0))
    together("works into the housing", works, case, (0, .15, 0)); together("board", pl({"HD-695", "HD-659"}), works+case, (0, -.10, 0)); together("front", pl({"HD-696", "HD-697", "HD-698"}), works+case, (0, .08, 0)); together("head on the mast", head, mast, (0, 0, .10)); together("rear cap", pl({"HD-699", "OR-1502"}), head+pl({"HD-695", "HD-659"}), (0, -.08, 0))
    # 3 light: the edge of every beam leaves through the slot, and nothing of the head stands in it
    inn, outer = BROW_Y, BROW_OUT; hole = lambda v: abs(v[0]) <= SLOT_HALF_W and abs(v[2]-SLOT_Z) <= SLOT_HALF_H; near = 9
    slot = box(-SLOT_HALF_W, SLOT_HALF_W, .7, 1.2, SLOT_Z-SLOT_HALF_H, SLOT_Z+SLOT_HALF_H); own = pl(PG("window", "house", "prism")-key("HD-697", "HD-689"))
    for name, x, r, tilt, v0 in (("sender", XS, .0068, 2, .179), ("receiver", XR, STOP, 0, .158)):
        for i in range(24):
            for j in range(12 if tilt else 1):
                a, e = math.radians(15*i), math.radians(30*j); d = (math.tan(math.radians(tilt))*math.cos(e), math.tan(math.radians(tilt))*math.sin(e))
                for k in range(61):
                    y = v0+(outer+.02-HY-v0)*k/60; v = h(x+r*math.cos(a)+d[0]*(y-v0), y, r*math.sin(a)+d[1]*(y-v0))
                    if any(q.depth(v) > 1e-4 for q in own): bad.append(f"the {name}'s light meets its own head"); break
                    if inn <= v[1] <= outer:
                        near = min(near, SLOT_HALF_W-abs(v[0]), SLOT_HALF_H-abs(v[2]-SLOT_Z))
                        if not hole(v): bad.append(f"the {name}'s light misses the slot"); break
                    if any(s.depth(v) > 1e-4 for s in bowl.b_all) and slot.depth(v) < 0: bad.append(f"the {name}'s light meets the brow"); break
    print(f"  light: both beams leave through the slot, {1000*near:.1f} mm to its nearest edge"); bad = list(dict.fromkeys(bad))+([f"only {1000*near:.1f} mm between light and slot"] if near < CLEAR else [])
    # 4 the lead at the hinge
    size = []
    for i in range(11):
        deg = SWING(i/10); q = bend(deg); size.append(long(q)); M = turned(*HINGE, deg); others = pl(PG("foot", "hinge", "catch"))
        for s in bow(deg)[1:]:
            for b in others:
                if b.key != "HD-662" and kit.meet(kit._Wall(s, "lead"), b if b.key in STILL | TWIST else b.moved(M), budget=250): bad.append(f"lead at {deg:.0f} degrees cuts {b.key}")
        for w in M8HEADS:
            if any(kit.meet(kit._Wall(s, "lead"), kit._Wall(w, "screw")) for s in bow(deg)): bad.append("the lead meets a foot screw")
    print(f"  lead: its bow is {1000*min(size):.1f} to {1000*max(size):.1f} mm long over the swing, top Z{HZ+max(z for y, z in bend(90)):.3f} lying")
    if max(size)-min(size) > .001: bad.append("the lead's length changes with the swing")
    # 5 catch: the cone finds a hole at both ends, nowhere between, and holds
    bolt, ft = pl({"HD-669"})[0], pl({"HD-661"})[0]
    for deg, want in ((0, 0), (90, 0), (5, 1), (45, 1), (85, 1)):
        if bool(kit.meet(bolt.moved(turned(*HINGE, deg)), ft)) != bool(want): bad.append(f"catch at {deg} degrees: {'nothing holds it' if want else 'the bolt has no hole'}")
    pull = .0079
    for a in range(0, 91, 5):
        if kit.meet(bolt.moved(turned(*HINGE, a, (pull, 0, 0))), ft): bad.append(f"pulled, the bolt still catches at {a} degrees")
    if any(hit(bolt, b, (pull, 0, 0)) for b in pl({"HD-671", "HD-666"})): bad.append("the bolt can't be pulled far enough")
    legs = [base.placed[0].moved(turned(*HINGE, a)) for a in (-12, 93)]
    if not all(any(kit.meet(g, b) for b in pl(PG("foot"))) for g in legs): bad.append("a stop is missing at one end")
    # 6 the springs against the weight
    up = [(kit.weight(a, 3000), a) for a in P if a.pn in SWINGS]; load = 9.81*sum(w*(kit.centre(q, 800)[2]-HZ) for w, a in up for q in a.placed); kg = sum(w*len(a.placed) for w, a in up)
    wire, coil, turns, start = .003, .018, 6, 15; push = lambda deg: 2*2.06e11*wire**4/(64*coil*turns)*math.radians(deg+start); stress = 32*push(90)/2/math.pi/wire**3/1e6
    print(f"  swinging part {kg:.1f} kg, pulls {load:.1f} Nm lying down; the two springs carry {push(90):.1f} Nm of it (wire at {stress:.0f} N/mm2), {(load-push(90))/.51/9.81:.1f} kg left for a hand at the head")
    if not .4*load < push(90) < .97*load: bad.append("the springs don't suit the weight")
    # 7 aiming: one turn against what the parts need
    print(f"  aiming: one turn moves the tail {1000*AIM_WAY:.1f} mm, the beam {math.degrees(AIM_WAY/(BV-AV)):.2f} degrees")
    for d in (AIM_WAY, -AIM_WAY):
        M = turned(h(XS, BV, 0), Z, math.degrees(d/(BV-AV)))
        bad += [f"tilted sender hits {b.key}" for q in pl(PG("sender")) for b in pl({"HD-685", "HD-686", "HD-690", "HD-680", "HD-687"}) if kit.meet(q.moved(M), b)]
    return bad
if __name__ == "__main__":
    if not kit.ONLY:
        wrong = more(); print(*(f"  FAIL {b}" for b in wrong), sep="\n") if wrong else print("  own checks pass")
        if wrong and "draft" not in sys.argv: kit.check(SUB); sys.exit(1)
    kit.main(SUB)
