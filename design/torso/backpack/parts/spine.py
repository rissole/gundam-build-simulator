#!/usr/bin/env python3
"""The backpack's hinge frame without its arms: spine box, two cross beams with hinge eyes, pad hooks, back plates, covers. Page: spine.md. Run: see kit.py; `strength` prints the hand calculation."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit
from kit import box, prism, bar, rod, hexa, Piece, Placed, Page, Sub

X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
neg = lambda d: tuple(-v for v in d)
flip = lambda s, sh: kit._put(sh, (((s, 0, 0), (0, 1, 0), (0, 0, 1)), (0, 0, 0)))      # a shape for the other side
def both(*sh): return [flip(s, a) for a in sh for s in (1, -1)]
def bore(p, d, n, r): return rod(tuple(p[i]-.001*d[i] for i in range(3)), d, n+.002, r)
def sheet(q, t):
    """Flat plate t thick on the inner side of the four outside corners q (any plane; q runs so that the inside is on the left of q0q1 x q0q3)."""
    u = kit._unit([b-a for a, b in zip(q[0], q[1])]); w = [b-a for a, b in zip(q[0], q[3])]; n = kit._unit(kit._cross(u, w)); v = kit._cross(n, u); l = [[b-a for a, b in zip(q[0], c)] for c in q]
    return kit._put(prism([(kit._dot(c, u), kit._dot(c, v)) for c in l], "z", *sorted((0, t))), (tuple(zip(u, v, n)), tuple(q[0])))
P = []
def add(*a, **k): q = Piece(*a, **k); q.mirrored = bool(k.get("mirror")); P.append(q); return q
def drill(hosts, shapes):
    for h in hosts: h.cut += list(shapes) if h.mirrored else both(*shapes)
WASH = {10: .002, 12: .0025}
def screws(tag, page, pts, d, dia, n, job, hosts, sunk=0):
    """Cap screws under heads at pts (+X side; the other side is mirrored), driven along d into the hosts, whose holes are cut here. sunk: how far the head lies below the face."""
    pts = [tuple(p[i]+sunk*d[i] for i in range(3)) for p in pts]; m = dia/1000; p0 = pts[0]
    drill(hosts, [c for p in pts for c in [bore(p, d, n, m/2)]+([rod(p, neg(d), sunk+.001, m*.75+.001)] if sunk else [])])
    return add(f"H-{dia:02d}{round(n*1000):03d}{'@'+tag if tag else ''}", f"Screw M{dia}×{round(n*1000)}", page, [rod(p0, neg(d), m*.75, m*.75, m=12), rod(p0, d, n, m/2, m=12)], job, f"M{dia} thread", "its thread, turned in by hand",
               way=[tuple(-(n+.02)*v for v in d)], at=[tuple(a-b for a, b in zip(p, p0)) for p in pts], mirror="x", tool="torque wrench", mat="yellow", carry="pocket")

# ---- where the interfaces are (README) ----
HX, HY = 2.45, -1.62                                                  # hinge line
YF, YR = -1.51, -1.70                                                 # front and rear faces of both cross beams
PIN = [(x, z) for x in (2.17, 2.27) for z in (0, .12)]
BOLT = {"low": 12.80, "up": 14.35}                                    # the eight M24 bolts, |X| .82 and .94
SHAFT = (HY, 13.42); WHEEL = 13.62; ROD = (.35, -2.04)                # cross shaft (Y, Z), hand wheel shaft (Z), our proposal for the beam's guide rods (X, Y)
zt = lambda x: 14.24-.19*max(0, x-1.05)/1.45                          # upper beam, top and underside
zb = lambda x: 14.02-.17*max(0, x-1.05)/1.45
TAB = (0, .50, 1.30, 1.95)                                            # tabs along the lower beam's plates

# ==== 1 the first plate: lower beam as an open trough ====
def tabs(y0, y1, z0, z1): return [box(x*s-.04, x*s+.04, y0, y1, z0, z1) for x in TAB for s in ((1, -1) if x else (1,))]
TF, TR = (-1.53, YF), (YR, -1.688)
DX = (.60, 1.10, 1.65)
bottom = add("BP-321", "Lower bottom plate", "first", [box(-2.34, 2.34, YR, YF, 12.70, 12.715)], "the first plate: the underside of the lower beam", "tabs of the front and rear plate stand in its notches; six long screws end in it", "the rig, flat under it", way=[(0, 0, .3)],
    cut=[t for e in (TF, TR) for t in tabs(*e, 12.70, 12.715)], carry="crane")
front = add("BP-322", "Lower front plate", "first", [box(-2.34, 2.34, *TF, 12.715, 12.975), *tabs(*TF, 12.70, 12.715), *tabs(*TF, 12.975, 12.99)], "20 mm thick: the hooks and the lower four chest bolts pull on it", "seven tabs in the bottom plate's notches", "the notches, and the diaphragms leaning on it", way=[(0, 0, .3)],
    carry="crane")
diaph = add("BP-323", "Lower diaphragm", "first", [box(.59, .61, -1.688, -1.53, 12.715, 12.975), rod((.60, -1.609, 12.715), Z, .26, .022), box(.59, .61, -1.53, YF, 12.82, 12.87)], "keeps the beam from folding; its bored post carries a long screw", "a tab through the front plate", "its tab in the slot", way=[(0, -.03, .3), (0, -.03, 0)],
    cut=[bore((.60, -1.609, 12.715), Z, .26, .0065)], at=[(x-.60, 0, 0) for x in DX], mirror="x", mat="dark", made="cast steel")
drill([front], [box(x-.01, x+.01, *TF, 12.82, 12.87) for x in DX])
import brow; bottom.cut += brow.holes()                                # four threads and the catch's hole for the brow

# ==== 2 lower beam shut ====
def eye(pn, name, z0, h, add_, cut, **k):
    return add(pn, name, k.pop("page"), [rod((HX, HY, z0), Z, h, .105, m=28), *add_], *k.pop("words"), way=[(.35, 0, 0)], mirror="x", mat="dark", made="cast steel", carry="crane",
        cut=[rod((HX, HY, z0-.01), Z, h+.06, .087, m=28), rod((HX+.106, HY, z0+h/2), neg(X), .013, .011, m=12), rod((HX+.106, HY, z0+h/2), neg(X), .025, .004, m=8), *cut], **k)
eyelow = eye("BP-324", "Lower eye", 12.70, .30, [box(2.10, 2.40, -1.688, -1.53, 12.715, 12.975), box(2.145, 2.30, -1.688, -1.53, 12.975, 13.00)], [box(2.09, 2.30, -1.66, -1.56, 12.74, 12.955), *[rod((2.22, y, 13.001), neg(Z), .04, .006, m=12) for y in (-1.66, -1.58)]],
    page="shut", words=("the lower end of a hinge: the booster's whole weight stands on its top face; two M12 threads for the cross shaft's bracket", "its tongue slides into the beam's end; two tapered dowels right through", "the trough round its tongue"))
rear = add("BP-326", "Lower rear plate", "shut", [box(-2.34, 2.34, *TR, 12.715, 12.975), *tabs(*TR, 12.70, 12.715), *tabs(*TR, 12.975, 12.99)], "shuts the trough; two big holes a side let the wrench reach the chest bolts", "seven tabs in the bottom plate's notches", "the notches", way=[(0, 0, .3)], carry="crane",
    cut=[box(-.10, .10, YR, -1.688, 12.72, 12.732)])
drill([rear], [rod((x, -1.72, BOLT["low"]), Y, .05, .03) for x in (.82, .94)]); drill([front], [bore((x, YF, BOLT["low"]), neg(Y), .02, .013) for x in (.82, .94)])
top = add("BP-327", "Lower top plate", "shut", [box(-2.14, 2.14, YR, YF, 12.975, 12.99)], "closes the lower beam into a box", "drops over fourteen tabs; six long screws", "the tabs", way=[(0, 0, .3)], cut=[t for e in (TF, TR) for t in tabs(*e, 12.975, 12.99)], carry="crane")
screws("", "shut", [(x, -1.609, 12.99) for x in DX], neg(Z), 12, .29, "pulls top and bottom plate together through a diaphragm", [top, bottom])
D1 = [(x, 12.78+z) for x, z in (PIN[0], PIN[3])]
add("D-20190", "Dowel 20×190", "shut", [rod((D1[0][0], YR, D1[0][1]), Y, .19, .01)], "locks an eye in the beam; slightly tapered, so it draws the joint tight", "driven right through both plates and the eye, flush", "its nose in the hole", way=[(0, -.22, 0)], at=[(0, 0, 0), (D1[1][0]-D1[0][0], 0, D1[1][1]-D1[0][1])], mirror="x", tool="mallet", mat="yellow")
drill([front, rear, eyelow], [bore((x, YR, z), Y, .19, .01) for x, z in D1])

# ==== 3 floor and webs ====
yr = lambda z: -2.10-.25*(z-12.72)/.38                                # the narrowing lower end: rear, side, cut corner
wr = lambda z: .46+.12*(z-12.72)/.38
ch = lambda z: .10+.04*(z-12.72)/.38
floor = add("BP-328", "Floor plate", "webs", [prism([(-.436, YR), (.436, YR), (.436, -1.985), (.35, -2.071), (-.35, -2.071), (-.436, -1.985)], "z", 12.72, 12.732), box(-.10, .10, YR, -1.688, 12.72, 12.732)], "the spine's underside, resting on the rig", "a tongue in the lower beam; the webs' feet stand through it", "the rig, and its tongue", way=[(0, -.3, 0)],
    cut=both(box(.21, .23, -1.95, -1.85, 12.71, 12.74)), carry="two-hand")
RIBZ, SHZ = (13.66, 14.42), 13.18
web = add("BP-329", "Web", "webs", [prism([(YR, 12.732), (-2.084, 12.732), (-2.326, 13.10), (YR, 13.10)], "x", .21, .23), box(.21, .23, YR, -1.55, 13.00, 13.10), box(.21, .23, -2.35, -1.55, 13.10, 14.02), box(.21, .23, -2.35, YR, 14.02, 14.24), box(.21, .23, -2.35, -1.55, 14.24, 14.80),
    prism([(-2.35, 14.80), (-2.20, 14.86), (-1.56, 14.86), (-1.55, 14.80)], "x", .21, .23), box(.21, .23, -1.95, -1.85, 12.72, 12.732)], "one of the spine's two uprights, 20 mm; the drive turns between them and the drop beam's springs stand outside them",
    "notched round the lower beam, its foot through the floor; two cleats", "the notch and the floor's slot, with the crane until its cleat is in", way=[(0, -.35, .013), (0, 0, .013)], mirror="x", carry="crane",
    cut=[bore((.21, *SHAFT), X, .02, .055), box(.20, .24, -2.27, -1.98, 14.32, 14.74), box(.20, .24, -1.76, -1.62, 14.50, 14.74), *[box(.20, .24, -1.90, -1.80, z-.0075, z+.0075) for z in RIBZ], box(.20, .24, -2.10, -1.95, SHZ, SHZ+.02), *[bore((.21, y, z), X, .02, .006) for y in (-2.27, -1.78) for z in (13.28, 13.74)]])
CZ = (12.87, 14.13)
cleat = add("BP-330", "Cleat", "webs", [box(.198, .21, -1.79, YR, CZ[0]-.07, CZ[0]+.07), box(.13, .21, -1.712, YR, CZ[0]-.07, CZ[0]+.07)], "ties a web to a cross beam; the upper pair waits for its beam", "one screw into the web, two into the beam", "one hand, until its web screw", way=[(0, -.2, 0)], at=[(0, 0, 0), (0, 0, CZ[1]-CZ[0])], mirror="x", mat="dark")
def cleatholes(z): return [bore((.16, -1.712, z+d), Y, .025, .005) for d in (.045, -.045)]
cleat.cut += [bore((.198, -1.755, CZ[0]), X, .025, .005), *cleatholes(CZ[0])]
screws("cleat", "webs", [(.198, -1.755, z) for z in CZ], X, 10, .025, "holds a cleat to its web", [web])
screws("low", "webs", [(.16, -1.712, CZ[0]+d) for d in (.045, -.045)], Y, 10, .025, "holds a cleat to the lower beam", [rear])

# ==== 4 power tubes and shaft seats ====
tube = add("BP-331", "Power tube", "tubes", [rod((.35, -2.085, 12.82), Y, .575, .086, .080, m=28), box(.255, .445, -1.712, YR, 12.82, 12.945)], "guides a power plug straight into the chest's socket", "pushed through the lower beam from behind; two screws in its ear", "the two holes it lies in", way=[(0, -.62, 0)], cut=[rod((.35, -1.72, 12.82), Y, .03, .080, m=28)], mirror="x", carry="two-hand", mat="steel")
drill([front, rear], [rod((.35, -1.71, 12.82), Y, .22, .086, m=28)])
screws("tube", "tubes", [(x, -1.712, 12.93) for x in (.272, .428)], Y, 10, .025, "holds a power tube", [tube, rear])
seat = add("BP-332", "Shaft seat", "tubes", [rod((.23, *SHAFT), X, .015, .068, m=28), rod((.201, *SHAFT), X, .029, .055, m=28)], "carries the bearing of the long cross shaft, close beside its gear", "pressed into the web up to its shoulder; a spring ring behind", "its tight fit", way=[(.2, 0, 0)], cut=[rod((.19, *SHAFT), X, .06, .045, m=28), rod((.2045, *SHAFT), X, .004, .058, .0525, m=28)], mirror="x", mat="steel")
add("R-110", "Spring ring Ø110", "tubes", [rod((.2045, *SHAFT), X, .004, .060, .0525, m=28)], "stops a shaft seat coming out", "sprung into the seat's groove", "its spring", way=[(-.06, 0, 0)], mirror="x", mat="yellow", carry="pocket")

# ==== 5 shelves and ribs ====
shelf = add("BP-336", "Spring shelf", "ribs", [box(.23, .462, -2.30, -1.78, SHZ, SHZ+.02), box(.462, .553, -1.97, -1.78, SHZ, SHZ+.02), box(.21, .23, -2.10, -1.95, SHZ, SHZ+.02), box(.553, .568, -1.92, -1.82, SHZ, SHZ+.02)], "the drop beam's springs and guide rod stand on it; the wires pass its cut corner", "a tab in the web, a tab in the side plate", "its tab, a tight fit in the web", way=[(.3, 0, 0)],
    cut=[rod((*ROD, SHZ-.01), Z, .04, .034), rod((*ROD, SHZ+.012), Z, .02, .045)], mirror="x", carry="two-hand")
add("BP-337", "Rod cup", "ribs", [rod((*ROD, 13.14), Z, .052, .034), rod((*ROD, 13.192), Z, .008, .045)], "holds the foot of a guide rod", "a fine thread in the shelf, screwed down flush", "its thread", way=[(0, 0, .2)], cut=[rod((*ROD, 13.15), Z, .06, .020)], mirror="x", mat="yellow")
rib = add("BP-338", "Rib", "ribs", [prism([(.23, -1.93), (.536, -1.93), (.536, -1.71), (.42, -1.57), (.23, -1.57)], "z", RIBZ[0]-.0075, RIBZ[0]+.0075), box(.536, .553, -1.93, -1.745, RIBZ[0]-.0075, RIBZ[0]+.0075), *[box(*x, -1.90, -1.80, RIBZ[0]-.0075, RIBZ[0]+.0075) for x in ((.21, .23), (.553, .568))]], "holds web and side plate apart and stops both from bowing", "a tab in the web, a tab in the side plate",
    "its tab, a tight fit in the web", way=[(.3, 0, 0)], cut=[rod((.38, -1.78, 13.6), Z, .12, .07)], at=[(0, 0, 0), (0, 0, RIBZ[1]-RIBZ[0])], mirror="x", mat="dark")

# ==== 6 front of the spine ====
fold = lambda z0, z1: [prism([(.41, -1.5512), (.43, -1.55), (.553, -1.673), (.538, -1.6792)], "z", z0, z1), box(.538, .553, -1.74, -1.673, z0, z1)]
corner = add("BP-335", "Corner plate", "front", [box(.36, .43, -1.565, -1.55, 13.00, 14.02), *fold(13.015, 14.005)], "a folded plate that turns the spine's front corner; the cross shaft leaves through its long hole; the same part either way up", "two screws from the front plate, two from the side plate", "the hoist, until its first two screws are in", way=[(.25, 0, 0)],
    cut=[box(.35, .60, -1.665, -1.575, 13.42, 13.60), *[rod((.35, HY, z), X, .25, .045) for z in (13.42, 13.60)]], mirror="x", carry="crane")
fplate = add("BP-333", "Spine front plate", "front", [box(-.43, .43, -1.55, -1.535, 13.00, 14.02), *both(box(.26, .34, -1.55, -1.535, 12.975, 13.00))], "the front of the spine, between the two beams; stiffens both webs", "two feet in the lower beam's top; screws into webs and corner plates", "its feet in their slots", way=[(0, .3, .027), (0, 0, .027)], carry="crane", cut=[rod((0, -1.56, WHEEL), Y, .04, .055)])
drill([top], [box(.26, .34, -1.55, -1.535, 12.97, 13.0)])
screws("front", "front", [(.22, -1.535, 13.15), (.22, -1.535, 13.86), (.395, -1.535, 13.12), (.395, -1.535, 13.90)], neg(Y), 10, .025, "holds the front plate to a web or a corner plate", [fplate, web, corner])
wseat = add("BP-334", "Wheel shaft seat", "front", [rod((0, -1.535, WHEEL), Y, .013, .078, m=28), rod((0, -1.55, WHEEL), Y, .015, .055, m=28)], "a blind bore for the front end of the hand wheel's shaft", "its spigot in the front plate; three screws", "its spigot", way=[(0, .2, 0)], cut=[rod((0, -1.56, WHEEL), Y, .032, .035, m=28)], mat="steel")
S3 = add("H-08020@seat", "Screw M8×20", "front", [rod((0, -1.529, WHEEL+.066), Y, .006, .006, m=12), rod((0, -1.529, WHEEL+.066), neg(Y), .02, .004, m=12)], "holds the wheel shaft seat, head sunk", "M8 thread", "its thread, turned in by hand", way=[(0, .05, 0)], around=(3, (0, 0, WHEEL), Y), tool="torque wrench", mat="yellow", carry="pocket")
for i in range(3):
    a = 2*math.pi*i/3; p = (.066*math.sin(a), 0, WHEEL+.066*math.cos(a)); c = [rod((p[0], -1.555, p[2]), Y, .03, .004), rod((p[0], -1.529, p[2]), Y, .02, .007)]; wseat.cut += c; fplate.cut += c[:1]

# ==== 7 side plates ====
side = add("BP-339", "Side plate", "sides", [box(.553, .568, -2.20, YR, 13.10, 14.80), box(.553, .568, YR, -1.673, 13.10, 14.02), box(.553, .568, YR, -1.673, 14.24, 14.80)], "closes a side; the round hole takes the power socket, the notch the upper beam", "over the tabs of shelf and ribs; screws into the corner plates", "the three tabs in its slots", way=[(.25, 0, 0)],
    cut=[rod((.5654, -2.10, 13.35), X, .01, .0748, m=32), bore((.553, -2.10, 13.35), X, .015, .06), *[box(.55, .57, -1.90, -1.80, z-.0075, z+.0075) for z in RIBZ], box(.55, .57, -1.92, -1.82, SHZ, SHZ+.02)], mirror="x", carry="crane")
rcorner = add("BP-340", "Rear corner plate", "sides", [prism([(.463, -2.322), (.553, -2.232), (.553, -2.215), (.463, -2.305)], "z", 13.10, 14.80), box(.541, .553, -2.225, -2.166, 13.10, 14.80)], "stiffens the side plate's free edge and turns the rear corner", "two screws from outside", "the hoist, until its two screws are in", way=[(0, -.25, 0)], mirror="x", carry="crane")
screws("side", "sides", [(.568, -1.708, 13.20), (.568, -1.708, 13.94), (.568, -2.187, 13.22), (.568, -2.187, 14.62)], neg(X), 10, .025, "holds a side plate to a corner plate", [side, corner, rcorner])

# ==== 8 upper beam, hung in the notches ====
UP = 1.45
wide = lambda y0, y1: [box(-1.05, 1.05, y0, y1, 14.02, 14.24), *both(prism([(1.05, 14.02), (2.34, zb(2.34)), (2.34, zt(2.34)), (1.05, 14.24)], "y", y0, y1))]
urear = add("BP-341", "Upper rear plate", "upper", wide(YR, -1.688), "the back of the upper beam; its ends droop with the boosters' waists", "slides into the notches of webs and side plates; two screws from each cleat", "the four notches", way=[(0, .4, 0)], carry="crane")
screws("up", "upper", [(.16, -1.712, CZ[1]+d) for d in (.045, -.045)], Y, 10, .025, "holds the upper beam to a cleat", [urear])
TIE = [(.60, 14.13), (1.62, (zt(1.62)+zb(1.62))/2)]
MT = [box(x*s-.04, x*s+.04, *y, 14.02, 14.032) for x in (0, .40) for s in ((1, -1) if x else (1,)) for y in (TF, TR)]
cap = add("BP-342", "Middle flange", "upper", [box(-1.05, 1.05, -1.688, -1.53, 14.02, 14.032), *MT], "top and bottom of the upper beam between the bends; the same plate twice", "tabs through the rear plate, later the front plate; slots for the hooks' wedges", "its tabs in the rear plate", way=[(0, .3, 0)], at=[(0, 0, 0), (0, 0, .208)], carry="two-hand")
for h in (0, .208): urear.cut += [kit._put(b, (kit.I3, (0, 0, h))) for b in MT]
sl = math.atan(.19/1.45); sb = math.atan(.17/1.45); TOPC = (1.056, 0, zt(1.056))
def outer():                                                           # the upper outer flange, along its slope
    d = (math.cos(sl), 0, -math.sin(sl)); n = (math.sin(sl), 0, math.cos(sl)); at = lambda t: tuple(TOPC[i]+d[i]*t-n[i]*.006+(0, -1.609, 0)[i] for i in range(3)); shift = lambda p, y: (p[0], y, p[2])
    return bar(at(0), at(1.045), .158, .012), [bar(shift(at(t), y), shift(at(t+.08), y), w, .012) for t in (.25, .80) for y, w in ((-1.52, .02), (-1.694, .012))]
OB, OT = outer(); RL, OL = kit.turned(TOPC, Y, math.degrees(sb-sl), (0, 0, zb(1.056)+.012/math.cos(sb)-zt(1.056)))
ocap = add("BP-343", "Outer flange", "upper", [OB, *OT], "top and bottom of a drooping end; the same plate four times", "tabs through the rear plate, later the front plate", "its tabs in the rear plate", way=[(0, .3, 0)], mirror="x", carry="two-hand")
ocap.placed += [Placed(ocap, kit._mv(F, OL), kit._mm(F, RL)) for F in (kit.I3, ((-1, 0, 0), (0, 1, 0), (0, 0, 1)))]
urear.cut += both(*OT, *kit._put(OT, (RL, OL)))
eyeup = eye("BP-346", "Upper eye", 13.85, .20, [prism([(2.10, zb(2.10)), (2.42, zb(2.42)), (2.42, zt(2.42)), (2.10, zt(2.10))], "y", -1.688, -1.53)], [prism([(2.09, zb(2.09)+.03), (2.30, zb(2.30)+.03), (2.30, zt(2.30)-.03), (2.09, zt(2.09)-.03)], "y", -1.66, -1.56)],
    page="upper", words=("the upper end of a hinge: takes the booster's sideways pull; shorter than the lower one", "its tongue lies against the rear plate; two tapered dowels right through", "two dowels, driven in from behind"))

D2 = [(x, (zb(x)+zt(x))/2+d) for x, d in ((2.17, -.045), (2.27, .045))]
add("D-20190@up", "Dowel 20×190", "upper", [rod((D2[0][0], YR, D2[0][1]), Y, .19, .01)], "locks an upper eye in the beam", "driven right through both plates and the eye, flush", "its nose in the hole", way=[(0, -.22, 0)], at=[(0, 0, 0), (D2[1][0]-D2[0][0], 0, D2[1][1]-D2[0][1])], mirror="x", tool="mallet", mat="yellow")
drill([urear, eyeup], [bore((x, YR, z), Y, .19, .01) for x, z in D2])

# ==== 9 upper beam shut ====
add("BP-345", "Tie rod", "ties", [rod((.60, YR, 14.13), Y, .19, .006, m=12)], "runs through the beam and pulls front and rear plate together", "M12 thread in the rear plate, a nut in front", "its thread, turned in by hand", way=[(0, .25, 0)], at=[(x-.60, 0, z-14.13) for x, z in TIE], mirror="x", mat="yellow", carry="pocket")
add("BP-344", "Upper diaphragm", "ties", [box(.59, .61, -1.688, -1.53, 14.055, 14.205), rod((.60, -1.688, 14.13), Y, .158, .02)], "keeps front and rear plate apart when the nut is pulled up", "threaded on a tie rod, clamped by its nut", "the tie rod through it", way=[(0, .25, 0)], cut=[bore((.60, -1.688, 14.13), Y, .158, .0065)], at=[(x-.60, 0, z-14.13) for x, z in TIE], mirror="x", mat="dark")
ufront = add("BP-347", "Upper front plate", "ties", wide(-1.53, YF), "20 mm thick: the upper hooks pull on it", "over all the tabs and four tie rods; four nuts", "the tie rods' ends through it", way=[(0, .3, 0)], carry="crane")
ufront.cut += [kit._put(b, (kit.I3, (0, 0, h))) for h in (0, .208) for b in MT]+both(*OT, *kit._put(OT, (RL, OL)))
drill([urear], [bore((x, YR, z), Y, .012, .006) for x, z in TIE]); drill([ufront], [bore((x, YR, z), Y, .19, .01) for x, z in D2]+[c for x, z in TIE for c in (bore((x, -1.53, z), Y, .02, .0065), rod((x, -1.5225, z), Y, .02, .0145))])
add("W-12", "Washer M12", "ties", [rod((.60, -1.5225, 14.13), Y, .0025, .012, .0062)], "spreads the nut's load", "clamped under the nut", "the tie rod", way=[(0, .05, 0)], at=[(x-.60, 0, z-14.13) for x, z in TIE], mirror="x", mat="steel", carry="pocket")
add("N-12", "Nut M12", "ties", [hexa((.60, -1.52, 14.13), Y, .010, .018)], "pulls the upper beam's plates together, sunk level with the front", "M12 thread on the tie rod", "its thread, turned on by hand", way=[(0, .06, 0)], cut=[rod((.60, -1.53, 14.13), Y, .03, .006, m=12)], at=[(x-.60, 0, z-14.13) for x, z in TIE], mirror="x", tool="torque wrench", mat="yellow", carry="pocket")
# ==== 10 bushes ====
add("BP-325", "Hinge bush", "bushes", [rod((HX, HY, 12.70), Z, .09, .087, .080, m=28)], "the hinge post turns in it; a gap between each pair holds grease", "pressed into an eye, flush", "its tight fit", way=[(0, 0, .36)], at=[(0, 0, z-12.70) for z in (12.70, 12.91, 13.85, 13.96)], mirror="x", mat="copper", made="bronze", tool="mallet")
add("G-01", "Grease nipple", "bushes", [rod((HX+.093, HY, 12.85), neg(X), .010, .004, m=8), rod((HX+.093, HY, 12.85), X, .010, .005, m=8)], "grease goes in here, between the two bushes", "thread in the eye's end, sunk below its surface", "its thread", way=[(.1, 0, 0)], at=[(0, 0, 0), (0, 0, 13.95-12.85)], mirror="x", mat="brass", made="brass", carry="pocket", ready="a sealed valve with a ball and spring, 20 mm long")

# ==== 11 pad hooks ====
def hook(z1, z0, tz): return [box(.76, 1.00, YF, -1.46, z0, z1+.04), box(.76, 1.00, YF, -1.366, z1, z1+.04), box(.76, 1.00, -1.416, -1.366, z1-.055, z1+.04), box(.855, .905, -1.60, YF, tz, tz+.05)]
def hookcut(zb_, tz): return [*[bore((x, YF, zb_), Y, .05, .013) for x in (.82, .94)], box(.868, .892, -1.557, -1.525, tz-.01, tz+.06)]
for host, tz in ((front, 12.86), (ufront, 14.10)): drill([host], [box(.855, .905, *TF, tz, tz+.05)])
hl = add("BP-348", "Lower hook", "hooks", hook(12.98, 12.72, 12.86), "hangs the frame on a lower pad of the chest; two M24 bolts follow on the robot", "its tenon goes through the front plate; a wedge behind it", "its tenon in the slot", way=[(0, .3, 0)], cut=hookcut(BOLT["low"], 12.86), mirror="x", carry="two-hand", made="forged steel", mat="steel")
hu = add("BP-349", "Upper hook", "hooks", hook(14.60, 14.04, 14.10), "hangs the frame on an upper pad and stops it tipping back", "its tenon goes through the front plate; a wedge behind it, then its gusset", "its tenon in the slot", way=[(0, .3, 0)], cut=hookcut(BOLT["up"], 14.10), mirror="x", carry="two-hand", made="forged steel", mat="steel")
add("BP-350", "Wedge", "hooks", [prism([(-1.5505, 12.83), (-1.53, 12.83), (-1.53, 12.995), (-1.560, 12.995)], "x", .87, .89)], "pulls a hook hard against its beam", "driven down through the beam's top and the tenon", "its thin end in the slot", way=[(0, 0, .25)], at=[(0, 0, 0), (0, 0, 1.24)], mirror="x", tool="mallet", mat="yellow")
drill([top], [box(.869, .891, -1.561, -1.53, 12.96, 13.0)]); cap.cut += both(box(.869, .891, -1.561, -1.53, 14.01, 14.04))
gus = add("BP-351", "Hook gusset", "hooks", [prism([(YF, 14.255), (-1.66, 14.255), (-1.66, 14.30), (-1.56, 14.60), (YF, 14.60)], "x", .868, .892), box(.832, .928, -1.66, -1.53, 14.24, 14.255)], "backs the tall upper hook so it can't bend over; shuts its wedge in", "two screws down into the beam, two from the hook's face", "stands on the beam behind the hook", way=[(0, 0, .3)], mirror="x", made="cast steel", mat="dark")
screws("foot", "hooks", [(x, -1.62, 14.255) for x in (.848, .912)], neg(Z), 10, .025, "holds a gusset down", [gus])
cap.cut += both(*[rod((x, -1.62, 14.015), Z, .02, .005) for x in (.848, .912)])
screws("face", "hooks", [(.88, -1.46, z) for z in (14.28, 14.48)], neg(Y), 12, .07, "holds a hook to its gusset, head sunk below the bearing face", [hu, gus], sunk=.013)

# ==== 12 back plates ====
back = add("BP-352", "Back plate", "back", [box(.60, 1.02, -1.545, -1.535, 13.00, 14.005), box(.60, 1.02, -1.57, -1.535, 13.995, 14.005), *[box(*x, -1.545, -1.535, 12.978, 13.00) for x in ((.68, .76), (.93, 1.01))]], "closes the chest's back between the pads, so pads and bolts stay in sight", "two tongues in the lower beam; hangs free on two shoulder screws", "its tongues in their slots", way=[(0, -.25, .014), (0, 0, .014)],
    cut=[bore((x, -1.5565, 13.995), Z, .01, .0085) for x in (.70, .94)], mirror="x", carry="two-hand", mat="ivory")
drill([top], [box(*x, -1.545, -1.535, 12.97, 13.0) for x in ((.68, .76), (.93, 1.01))])
add("BP-353", "Shoulder screw", "back", [rod((.70, -1.5565, 13.995), neg(Z), .007, .0115), rod((.70, -1.5565, 13.995), Z, .025, .008), rod((.70, -1.5565, 14.02), Z, .012, .005)], "carries a back plate but leaves it a millimetre of play, so a bending frame can't tear it", "M10 thread in the upper beam; its smooth shoulder stops it", "its thread, turned in by hand", way=[(0, 0, -.06)], at=[(0, 0, 0), (.24, 0, 0)], mirror="x", tool="torque wrench", mat="yellow", carry="pocket")
cap.cut += both(*[rod((x, -1.5565, 14.01), Z, .03, .005) for x in (.70, .94)])
fill = add("BP-354", "Corner filler", "back", [box(.59, .71, -1.545, -1.535, 14.24, 14.62), box(.59, .71, -1.57, -1.545, 14.24, 14.25)], "closes the gap between spine and upper pad", "two screws in its foot", "stands on the beam", way=[(0, -.03, .25), (0, 0, .25)], mirror="x", mat="ivory")
screws("fill", "back", [(x, -1.5575, 14.25) for x in (.62, .68)], neg(Z), 10, .025, "holds a corner filler", [fill])
cap.cut += both(*[rod((x, -1.5575, 14.015), Z, .02, .005) for x in (.62, .68)])

# ==== 13 chin and roof ====
def rim(z, k, d):                                                      # corners of the narrowing lower end, d inside the outline: middle, rear corner, side corner, front
    y, w, c = yr(z)+d*1.197, wr(z)-d*1.049, ch(z)-d*.35; return [(.0005, y, z), (w-c, y, z), (w, y+c, z), (w, -1.713, z)][k]
def chin(s):
    a, b = 12.72, 13.098; f = [sheet((rim(a, k, .0095), rim(a, k+1, .0095), rim(b, k+1, .0095), rim(b, k, .0095)), -.010) for k in range(3)]; ear = prism([(.28, 13.094), (.438, 13.094), (.438, 13.41)], "y", -2.345, -2.333); return [flip(s, g) for g in f+[ear]]
NR = kit._unit((0, .38, .25)); NS = kit._unit((-.38, 0, .12))           # inward from the leaning rear and side
CH = [(.22, rim(z, 0, .0095)[1], z) for z in (12.96, 13.06)]; CS = (rim(12.7265, 2, .0095)[0], -1.80, 12.7265)
for s, h in ((1, "R"), (-1, "L")):
    q = add(f"BP-355-{h}", f"Chin half, {'right' if s > 0 else 'left'}", "chin", chin(s), "folded plate: closes the narrow lower end round a power tube", "two screws into the web, one into the floor", "the power tube through its hole", way=[(0, -.3, 0)], carry="two-hand", mat="dark"); q.mirrored = True
    q.cut += [flip(s, c) for c in [rod((.35, -2.36, 12.82), Y, .46, .0975, m=36), box(.2525, .4475, -2.36, -1.95, 12.70, 12.82), *[bore(p, NR, .025, .005) for p in CH], bore(CS, neg(X), .02, .003), box(.52, .60, -1.742, -1.70, 13.01, 13.12), box(.445, .70, -2.5, -1.4, 13.098, 13.2)]]       # the last planes the leaning plates' top edge level, 2 mm under the side plate
web.cut += [bore(p, NR, .025, .005) for p in CH]; drill([floor], [rod((.35, -2.36, 12.82), Y, .375, .0975, m=36)]); drill([floor], [bore(CS, neg(X), .02, .003)])
screws("chin", "chin", CH, NR, 10, .025, "holds a chin half to its web", [])
screws("chinlow", "chin", [CS], neg(X), 6, .02, "holds a chin half to the floor's edge", [])
ftop = add("BP-356", "Top front plate", "chin", [box(-.43, .43, -1.55, -1.535, 14.24, 14.80), *both(*fold(14.24, 14.80))], "front of the spine above the upper beam, folded round both corners", "two screws into the webs, two from the side plates", "stands on the upper beam, between the side plates", way=[(0, 0, .3)], carry="crane")
screws("ftop", "chin", [(.22, -1.535, 14.55)], neg(Y), 10, .025, "holds the top front plate to a web", [ftop, web])
screws("fside", "chin", [(.568, -1.708, 14.55)], neg(X), 10, .025, "holds a side plate to the top front plate", [side, ftop])
RT = [(-.455, -2.035), (-.325, -2.158), (.325, -2.158), (.455, -2.035), (.455, -1.675), (.325, -1.545), (-.325, -1.545), (-.455, -1.675)]
roof = add("BP-357", "Roof", "chin", [prism(RT, "z", 14.86, 14.875), *both(prism([(.453, 14.875), (.566, 14.803), (.55, 14.803), (.462, 14.859), (.453, 14.86)], "y", -2.02, -1.70))], "ties the webs' tops; the guide rods go in through its two small holes, the drive is oiled through the big one", "four sunk screws into the webs", "lies on both webs", way=[(0, 0, .25)], cut=[*both(rod((*ROD, 14.85), Z, .04, .021)), box(-.18, .18, -2.00, -1.74, 14.85, 14.88)], carry="crane")
screws("roof", "chin", [(.22, -2.12, 14.875), (.22, -1.62, 14.875)], neg(Z), 10, .025, "holds the roof to a web, head sunk so the lid can swing over it", [roof, web], sunk=.008)
PV = (.36, -1.70); STUD = [(-.36, -1.70), (0, -2.07)]
lid = add("BP-358", "Service lid", "chin", [prism([(-.41, -2.02), (-.335, -2.095), (.335, -2.095), (.41, -2.02), (.41, -1.665), (-.41, -1.665)], "z", 14.875, 14.887)], "keeps the guide rods in and swings aside for the oil can", "turns on one shoulder screw; two quarter-turn studs", "lies on the roof", way=[(0, 0, .2)], cut=[bore((*p, 14.875), Z, .012, .0065) for p in [PV]+STUD], mat="ivory", made="aluminium")
add("BP-359", "Lid pivot", "chin", [rod((*PV, 14.887), Z, .007, .012), rod((*PV, 14.875), Z, .012, .006), rod((*PV, 14.862), Z, .013, .005)], "the lid swings on its smooth shoulder", "M10 thread in the roof", "its thread, turned in by hand", way=[(0, 0, .06)], tool="torque wrench", mat="yellow", carry="pocket")
add("BP-360", "Quarter-turn stud", "chin", [rod((*STUD[0], 14.887), Z, .007, .013), rod((*STUD[0], 14.862), Z, .025, .006), box(STUD[0][0]-.013, STUD[0][0]+.013, STUD[0][1]-.003, STUD[0][1]+.003, 14.894, 14.899)], "locks the lid without a tool", "pushed down and turned a quarter in the roof", "its spring", way=[(0, 0, .06)], at=[(0, 0, 0), (STUD[1][0]-STUD[0][0], STUD[1][1]-STUD[0][1], 0)], mat="yellow", carry="pocket")
roof.cut += [rod((*p, 14.861), Z, .02, .005 if p == PV else .006) for p in [PV]+STUD]

# ==== 14 rear cover, after gears and beam ====
RY = (-2.358, -2.35); LOWER = .28
cover = add("BP-361", "Rear cover", "cover", [prism([(-.458, 13.40), (-.30, 13.107), (.30, 13.107), (.458, 13.40), (.458, 14.14), (-.458, 14.14)], "y", *RY), prism([(-.27, 14.14), (.27, 14.14), (.27, 14.855), (-.27, 14.855)], "y", *RY), *both(prism([(.39, 14.14), (.458, 14.14), (.458, 14.70), (.39, 14.765)], "y", *RY), box(.450, .458, -2.35, -2.341, 13.42, 14.70))], "closes the spine; its slots let the beam's two necks travel, its long hole lets it pass the wheel shaft; both edges folded in",
    "six screws into the webs' rear edges", "the wheel shaft through its hole", way=[(0, -.90, -LOWER), (0, 0, -LOWER)], cut=[box(-.05, .05, -2.37, -2.34, WHEEL, WHEEL+LOWER), *[rod((0, -2.37, z), Y, .03, .05) for z in (WHEEL, WHEEL+LOWER)]], mat="ivory", made="aluminium", carry="two-hand")
screws("cover", "cover", [(.22, -2.358, z) for z in (13.18, 14.05, 14.70)], Y, 10, .025, "holds the rear cover", [cover, web])
sp = add("BP-362", "Wheel plate", "cover", [prism([(-.10, 13.53), (.10, 13.53), (.10, 13.95), (.06, 13.99), (-.06, 13.99), (-.10, 13.95)], "y", -2.368, -2.358)], "shuts the long hole round the wheel shaft", "four screws", "the wheel shaft through it", way=[(0, -.2, 0)], cut=[rod((0, -2.38, WHEEL), Y, .03, .05, m=28)], mat="dark")
screws("plate", "cover", [(.08, -2.368, z) for z in (13.555, 13.93)], Y, 8, .016, "holds the wheel plate", [sp, cover])

pages = [
    Page("first", "First plate", "crane", "rig", "Set the lower bottom plate on the heavy module rig first.", "one long plate on the rig, then an open trough 4.7 m long with six walls in it", []),
    Page("shut", "Lower beam", "bolts", "rig", "Shut the lower beam with its top plate first.", "an eye slides into each end; the trough becomes a box"),
    Page("webs", "Webs", "slide in", "rig", "Stand both webs on the lower beam first.", "two uprights as tall as the player rise from the middle of the beam"),
    Page("tubes", "Tubes and seats", "push in", "rig", "Push both power tubes through the lower beam first.", "you look through each tube and see the chest's side of the room; a ring snaps behind each seat"),
    Page("ribs", "Shelves and ribs", "tab in", "rig", "Fit the shelves and ribs into the webs first.", "shelves stick out both sides like a tree's branches"),
    Page("front", "Spine front", "bolts", "rig", "Bolt the spine front plate on first.", "the spine gets a front and two folded corners"),
    Page("sides", "Side plates", "press", "rig", "Push both side plates onto the ribs' tabs first.", "six tabs come through flush; now it is a box, open behind"),
    Page("upper", "Upper beam", "crane", "rig", "Hang the upper beam in the spine's notches first.", "the second long plate rides in from the front and drops into four notches: the frame has its shape"),
    Page("ties", "Tie rods", "nuts", "rig", "Tighten the upper beam's four nuts first.", "the front plate slides over four rods; four nuts pull it shut"),
    Page("bushes", "Hinge bushes", "press", "rig", "Press the bushes into all four eyes first.", "eight bronze rings; look down both eyes and they line up"),
    Page("hooks", "Pad hooks", "mallet", "rig", "Drive the wedges behind all four hooks first.", "each blow of the mallet pulls a hook tighter against its beam, then a gusset hides the wedge"),
    Page("back", "Back plates", "hang", "rig", "Hang both back plates first.", "the first armour colour: two plates between the beams, pads and bolt holes still open"),
    Page("chin", "Chin and roof", "quarter turn", "rig", "Shut the service lid on the roof first.", "the bottom narrows round the tubes, the top closes; swing the lid once, then lock it", extra=8),
    Page("cover", "Rear cover", "slide up", "rig", "Lift the beam and fit the rear cover first.", "waits for the sub-assemblies gears, beam and lines, and for the beam parked up; hand wheel not yet on. Everything you built inside goes behind one plate"),
]
kit.HANDED_ALSO |= {"BP-329", "BP-335", "BP-336", "BP-339", "BP-340", "BP-352"}      # plates whose holes, or whose tongues, make a right and a left one
SUB = Sub("spine", "Hinge frame: spine and cross beams", (321, 369), (-2.56, 2.56, -2.53, -1.365, 12.699, 14.901), pages, P, view=(205, 22), units=1,
          moves=[("lid swings open", {"BP-358"}, lambda t: kit.turned((*PV, 14.88), Z, 110*t), {"BP-360"})])

# ==== this frame's own checks ====
def octa(z, L):
    for (z0, *a), (z1, *b) in zip(L, L[1:]):
        if z0 <= z <= z1: t = (z-z0)/(z1-z0); return [p+(q-p)*t for p, q in zip(a, b)]
SPINE = [(12.72, .46, -2.10, -1.52, .10), (13.1, .58, -2.35, -1.52, .14), (14.80, .58, -2.35, -1.52, .14), (14.90, .42, -2.10, -1.55, .12)]
def outside(p):
    """How far a point stands out of spine() in boosters.py, with the README's eyes and hooks and the back plates run on to both beams; 0 when inside."""
    x, y, z = abs(p[0]), p[1], p[2]; o = []; a = octa(min(max(z, 12.72), 14.90), SPINE); w, y0, y1, c = a
    o.append(max(x-w, y0-y, y-y1, (x-w+c+max(y0-y+c, y-y1+c)-c)/1.42, 12.72-z, z-14.90))
    B = lambda x0, x1, y0, y1, z0, z1: o.append(max(x0-x, x-x1, y0-y, y-y1, z0-z, z-z1))
    B(0, 2.50, -1.70, -1.51, 12.70, 13.00); o.append(max(x-2.50, -1.70-y, y+1.51, zb(x)-z, z-zt(x))); B(0, .46, -2.52, -2.34, 13.10, 14.86)
    B(.74, 1.00, -1.66, -1.51, 14.20, 14.62); B(.60, 1.02, -1.57, -1.51, 12.98, 14.04); B(.59, .71, -1.57, -1.51, 14.20, 14.62)
    B(.76, 1.00, -1.51, -1.365, 12.72, 13.02); B(.76, 1.00, -1.51, -1.365, 14.04, 14.64)
    for z0, z1 in ((12.70, 13.00), (13.85, 14.05)): o.append(max(math.hypot(x-HX, y-HY)-.105, z0-z, z-z1))
    return max(0, min(o))
def own():
    bad = [f"{p.pn} has a solid with nothing in it" for p in P for a in p.add if not any(a.depth([l+(h-l)*t for l, h, t in zip(a.lo, a.hi, (i/12, j/12, k/12))]) > 0 for i in range(1, 12) for j in range(1, 12) for k in range(1, 12))]; every = [q for p in P for q in p.placed]
    for q in every:
        v = max((outside(p) for f in q.faces() for p in f[0]), default=0)
        if v > .0015: bad.append(f"{q.key} {q.piece.name} stands {v*1000:.1f} mm out of the outline")
    pads = [s for z0, z1 in ((12.72, 12.98), (14.15, 14.60)) for s in both(box(.76, 1.00, -1.46, -1.36, z0, z1-.06), box(.76, 1.00, -1.46, -1.42, z1-.06, z1))]
    keep = {"power tube": both(rod((.35, -2.30, 12.82), Y, .80, .0799)), "wiring": both(box(.47, .54, -2.20, -2.00, 13.08, 13.45), box(.47, .494, -2.08, -2.00, 12.90, 13.08)),   # README: |X| .54 from Z 12.90, but spine() itself is only .517 wide there
            "worm box": [box(-.20, .20, -2.35, -1.55, 13.15, 13.80)], "beam guides": both(box(.24, .46, -2.33, -1.95, 13.20, 14.86)),
            "cross shaft": both(rod((.58, *SHAFT), X, 1.68, .0445)), "socket": both(rod((.55, -2.10, 13.35), X, .03, .0595)), "hinge post": both(rod((HX, HY, 12.60), Z, 1.42, .0799)), "sleeve": both(rod((HX, HY, 13.02), Z, .82, .14)), "shaft bracket": both(box(2.18, 2.26, -1.70, -1.52, 13.001, 13.40)),
            "wrench, lower bolts": both(*[rod((x, -1.95, 12.80), Y, .42, .025) for x in (.82, .94)]), "wrench, upper bolts": both(*[rod((x, -1.95, 14.35), Y, .44, .023) for x in (.82, .94)]), "M24 bolt": both(*[rod((x, -1.53, z), Y, .10, .012) for x in (.82, .94) for z in (12.80, 14.35)])}
    walls = [(n, kit._Wall(s, n)) for n, l in keep.items() for s in l]
    for n, w in walls:
        for q in every:
            v = kit.meet(q, w, budget=900)
            if v: bad.append(f"{q.key} {q.piece.name} stands {v*1000:.0f} mm or more in the room kept free for {n}")
    for w in [kit._Wall(s, "pad") for s in pads]:
        for q in every:
            for i in range(9):
                v = kit.meet(q, w, (0, 0, .08-i*.01), 900)
                if v: bad.append(f"{q.key} {q.piece.name} meets a pad {80-i*10} mm above its place"); break
    parked = [kit._Wall(s, n) for n, s in [("the parked beam", box(-.97, .97, -2.98, -2.58, 14.62, 15.02)), *[("a beam neck", b) for b in both(box(.28, .38, -2.60, -2.30, 14.78, 14.90))], ("the wheel shaft", rod((0, -2.76, WHEEL), Y, .50, .045))]]
    for pn in ("BP-361", "BP-362"):
        q = next(p for p in P if p.pn == pn).placed[0]
        for o in [*kit._steps(q.piece.way), (0, 0, 0)]:
            for w in parked:
                if kit.meet(q, w, o, 600): bad.append(f"{pn} meets {w.key} on its way in at {[round(v, 2) for v in o]}")
    print(*(f"  FAIL own {b}" for b in dict.fromkeys(bad)), sep="\n") if bad else print("  Own checks pass: outline, kept-free rooms, hooks over the pads, wrench to eight bolts, cover past the parked beam."); return bad
def strength():
    g = 9.81; W = 2500*g; arm = .90; M = W*arm; F = M/(13.95-12.85); L = HX-.88; MP = 1e6; row = lambda n, s: print(f"{n:58s}{s/MP:6.0f} MPa at rest {3*s/MP:6.0f} at three times")
    print(f"one booster {W/1e3:.1f} kN, {M/1e3:.1f} kNm about its post, {F/1e3:.1f} kN across each eye"); row("post, all of it in bending", M/(math.pi*.16**3/32))
    def sec(h, tf, tr, tc, d=.19, holes=0):                            # box: front tf, rear tr, flanges tc; returns the two moduli
        hw = h-2*tc; A = [(tf, hw, d/2-tf/2, 0), (tr, hw, -d/2+tr/2, 0), (d, tc, 0, h/2-tc/2), (d, tc, 0, -h/2+tc/2)]; a = sum(b*k for b, k, *_ in A); y0 = sum(b*k*y for b, k, y, _ in A)/a
        Ix = sum(b*k**3/12+b*k*z*z for b, k, y, z in A); Iz = sum(k*b**3/12+b*k*(y-y0)**2 for b, k, y, z in A); return Ix/(h/2), Iz/(d/2+abs(y0))
    a, b = sec(.29, .020, .012, .015); row("lower beam at the pads, weight", W*L/a); row("lower beam at the pads, sideways", F*L/b); row("lower beam at the pads, both together", W*L/a+F*L/b)
    a, b = sec(.22, .020, .012, .012); row("upper beam at the pads, sideways", F*L/b)
    own_w = kit.kilos(SUB)*1.5*g; T = (2*W*(2.48-1.46)+own_w*.4)/(14.57-12.85)/2; V = (2*W+own_w)/2
    print(f"tipping pulls {T/1e3:.1f} kN on each upper hook; {V/1e3:.1f} kN down on a hook if only two carry"); m = T*(14.57-14.255); row("upper hook, its plate alone, at the gusset's foot", m/(.24*.05**2/6)); row("upper hook, finger root", T*.0475/(.24*.04**2/6)); row("hook tenon, shear", math.hypot(T, V)/(.05*.05)); row("wedge, shear across two faces", T/(2*.02*.05))
    row("eye wall at the bush, pull", F/(2*.018*.20))
# ==== pictures: three groups pulled apart, two views put together ====
A = {"BP-321": (0, 0, -1.15), "BP-322": (0, .20, -.70), "BP-323": (0, 0, -.45), "BP-324": (.42, 0, -.45), "BP-326": (0, 0, .02), "BP-327": (0, 0, .42), "H-12290": (0, 0, .62), "D-20190": (.42, -.55, -.35), "BP-328": (0, -1.2, -1.05), "BP-331": (.45, 0, 1.15), "H-10025@tube": (.45, -.35, 1.15),
     "BP-355-R": (.45, -1.5, -1.30), "BP-355-L": (-.45, -1.5, -1.30), "H-10025@chin": (.45, -1.85, -1.30), "H-06020@chinlow": (.75, -1.5, -1.30), "BP-325": (.42, 0, .15), "G-01": (.75, 0, -.45), "BP-348": (.75, .3, 1.05), "BP-350": (.30, .3, 1.15)}
B = {"BP-329": (.35, 0, 0), "BP-330": (.28, -.55, 0), "H-10025@cleat": (.05, -.55, 0), "H-10025@low": (.28, -.85, 0), "BP-332": (.62, 0, .0), "R-110": (.10, -.2, 0), "BP-336": (.85, 0, 0), "BP-337": (.85, 0, .28), "BP-338": (.85, 0, 0), "BP-335": (1.42, .2, 0), "BP-333": (0, 1.3, .30), "H-10025@front": (0, 1.3, .95),
     "BP-334": (0, 1.3, 1.10), "H-08020@seat": (0, 1.3, 1.36), "BP-339": (1.95, 0, 0), "BP-340": (1.55, -.75, 0), "H-10025@side": (2.15, 0, 0), "BP-356": (0, .9, 1.25), "H-10025@ftop": (0, .9, 1.62), "H-10025@fside": (2.15, 0, 0), "BP-357": (0, .2, 1.55), "H-10025@roof": (0, .2, 1.72), "BP-358": (0, .2, 1.95), "BP-359": (0, .2, 2.12), "BP-360": (0, .2, 2.12)}
C = {"BP-341": (0, 0, 0), "H-10025@up": (0, -.35, 0), "BP-342": (0, 0, .48), "BP-343": (.12, 0, .48), "BP-344": (0, 0, .48), "BP-345": (0, -.28, .48), "BP-346": (.55, 0, .48), "D-20190@up": (.55, -.55, .55), "BP-347": (0, .3, .95), "W-12": (0, .3, 1.20), "N-12": (0, .3, 1.32), "BP-325": (.55, 0, .95), "G-01": (.95, 0, .48),
     "BP-349": (.42, .3, 1.55), "H-12070@face": (.42, -.1, 1.55), "BP-350": (-.35, .3, 1.40), "BP-351": (-.05, 0, 1.40), "H-10025@foot": (-.05, 0, 1.75), "BP-352": (.45, 0, -.70), "BP-353": (.45, 0, -.92), "BP-354": (1.15, 0, -.70), "H-10025@fill": (1.15, 0, -.42), "BP-361": (0, -.4, -1.00), "H-10025@cover": (0, -.75, -1.00), "BP-362": (0, -.4, -2.00), "H-08016@plate": (0, -.75, -2.00)}
HOLE = (24, 26, 29)
def holes(put, others=()):
    """The kit draws solids only. This lays each hole's own outline, dark, on the face it opens in, unless another piece fills it."""
    out = []
    for q, o in put:
        solid = lambda p: max(a.depth(p) for a in q.piece.add)
        for c in q.piece.cut:
            for f in c.faces:
                if f[0] == "soft": continue
                n = len(f); m = [sum(v[i] for v in f)/n for i in range(3)]; w = [sum((a[(i+1) % 3]-b[(i+1) % 3])*(a[(i+2) % 3]+b[(i+2) % 3]) for a, b in zip(f, f[1:]+f[:1])) for i in range(3)]
                if not any(w): continue
                d = kit._unit(w); d = d if c.depth([a+b*.001 for a, b in zip(m, d)]) > 0 else neg(d); fall = lambda v, far=60: next((i*.001 for i in range(far) if solid([a+b*i*.001 for a, b in zip(v, d)]) > 0), 0)
                rim = [sum(a)/2 for a in zip(f[0], m)]; k = fall(rim, 400 if q.key.startswith("BP-355") and n > 12 else 60); on = lambda v, k: q.put([a+b*(k-.0025) for a, b in zip(v, d)])
                if not k or solid(m) > 0: continue                     # starts inside the metal, or never meets it
                t = q.put([a+b*(k+.004) for a, b in zip(rim, d)]); g = [on(v, k) for v in f]
                if q.key.startswith("BP-355") and n > 12:              # the tube's hole runs over a fold: lay it on in small pieces
                    ring = [[on(p, fall(p, 400)) for p in ([a+(b-a)*u/5 for a, b in zip(m, v)] for v in f)] for u in range(6)]
                    out += [([tuple(a+b for a, b in zip(v, o)) for v in (x[i], x[(i+1) % n], y[(i+1) % n], y[i])], HOLE, "soft") for x, y in zip(ring, ring[1:]) for i in range(n)]; continue
                if any(z is not q and z.depth(t) > 0 for z in others): continue
                out.append(([tuple(a+b for a, b in zip(v, o)) for v in g], HOLE, "soft"))
    return out
def pictures():
    from PIL import Image
    ims = []
    for i, (t, d, part) in enumerate((("1  Lower beam, floor, power tubes and chin", A, lambda q: q.lo[2] < 13.3), ("2  Spine", B, lambda q: True), ("3  Upper beam, hooks, back plates and rear cover", C, lambda q: q.lo[2] > 13.3 or q.piece.pn not in ("BP-325", "G-01", "BP-350")))):
        ps = [p for p in P if p.pn in d]; keep = {p.pn: (p.placed, p.apart, p.label) for p in ps}
        for p in ps: p.placed, p.apart, p.label = [q for q in p.placed if part(q)], d[p.pn], True
        extra = holes([(q, q.turn(p.apart)) for p in ps for q in p.placed]); f = os.path.join(kit.HERE, f".spine-{i}.jpg")
        kit.draw(SUB, f, only=set(d), size=(2000, 1300), title=t, extra=extra, fit=.70, view=(200, 20)); ims.append(Image.open(f).copy()); os.remove(f)
        for p in ps: p.placed, p.apart, p.label = keep[p.pn]
    stack(ims, "spine-apart.jpg"); ims = []; every = [q for p in P for q in p.placed]; extra = holes([(q, (0, 0, 0)) for q in every], every)
    for z in (13.001, 14.052): extra += [([(s*HX+.08*math.cos(a/14*math.pi), HY+.08*math.sin(a/14*math.pi), z) for a in range(28)], HOLE, "soft") for s in (1, -1)]
    for t, v in (("From behind: the rear cover is the last page", (205, 18)), ("From the chest's side: four hooks, power tubes, back plates", (28, 14))):
        f = os.path.join(kit.HERE, ".spine-t.jpg"); kit.draw(SUB, f, 0, names=False, size=(1600, 900), title=t, extra=extra, fit=.92, view=v); ims.append(Image.open(f).copy()); os.remove(f)
    stack(ims, "spine-together.jpg")
def stack(ims, name):
    from PIL import Image, ImageChops
    for j, i in enumerate(ims):                                        # trim the empty paper above and below, keep the title
        low = i.crop((0, 60, i.width, i.height)); a, b = ImageChops.difference(low, Image.new("RGB", low.size, kit.PAPER)).convert("L").point(lambda v: 255*(v > 24)).getbbox()[1::2]; body = i.crop((0, 60+max(0, a-15), i.width, min(i.height, 60+b+30)))
        ims[j] = Image.new("RGB", (i.width, 60+body.height), kit.PAPER); ims[j].paste(i.crop((0, 0, i.width, 60)), (0, 0)); ims[j].paste(body, (0, 60))
    out = Image.new("RGB", (ims[0].width, sum(i.height for i in ims))); y = 0
    for i in ims: out.paste(i, (0, y)); y += i.height
    out.save(os.path.join(kit.HERE, name), quality=86)
if __name__ == "__main__":
    if "strength" in sys.argv: strength(); sys.exit()
    if "pictures" in sys.argv: pictures(); sys.exit()
    turn = kit._turn(); bad = own()+kit.check(SUB); kit.table(SUB)
    if "draw" in sys.argv: pictures()
    sys.exit(bool(bad))
