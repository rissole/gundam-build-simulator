#!/usr/bin/env python3
"""The backpack's hinge frame without its arms: spine box, two cross beams with hinge eyes, pad hooks, back plates, covers. Page: spine.md. Run: see kit.py; `strength` prints the hand calculation."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit
from kit import box, prism, bar, rib, rod, hexa, Piece, Placed, Page, Sub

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
TAB = (0, .50, 1.00, 1.30, 1.60, 1.95)                                       # tabs along the lower beam's plates

# ==== 1 the first plate: lower beam as an open trough ====
def tabs(y0, y1, z0, z1): return [box(x*s-.04, x*s+.04, y0, y1, z0, z1) for x in TAB for s in ((1, -1) if x else (1,))]
TF, TR = (-1.53, YF), (YR, -1.688)
DX = (.60, 1.10, 1.65)
# The user's frame B on what shows: rails along both edges, a post over each diaphragm, slanting ribs between. Behind, from the chin's panel out to the eye's dowels; the wrench holes, dowels and
# the diaphragms' tabs stay clear. In front, where the chest's pads start 50 ahead, less deep and broken for the hooks and the power tubes. The underside stays flat: it lies on the rig.
def behind(u, v, h): return (u, YR-h, v)
def ahead(u, v, h): return (u, YF+h, v)
def lid(u, v, h): return (u, v, 12.99+h)
RL, RU = RAILS = 12.7295, 12.961                                      # middles of the lower and the upper rail, 26 wide
def ribs(at, h, rails, posts, slants, w=.022, wide=.026): return [g for a, b in rails for z in (RL, RU) for g in rib(at, (a, z), (b, z), wide, h, swell=0)]+[g for x, z0, z1 in posts for g in rib(at, (x, z0), (x, z1), .026, h-.004)]+[g for a, b in slants for g in rib(at, a, b, w, h-.004)]
PZ = (RL+.010, RU-.010)
rearribs = both(*ribs(behind, .030, [(.587, 2.327)], [(x, *PZ) for x in (.600, 1.10, 1.65, 2.125, 2.314)], [((.640, 12.743), (.856, 12.948)), ((1.062, 12.743), (.900, 12.948)), ((1.140, 12.743), (1.355, 12.948)), ((1.610, 12.743), (1.395, 12.948)), ((1.690, 12.948), (2.085, 12.743))]))
rearribs += [g for z in (RU,) for g in rib(behind, (-.195, z), (.195, z), .026, .026, swell=0)]+rib(behind, (0, 12.760), (0, PZ[1]), .026, .022)
frontribs = ribs(ahead, .024, [(-.720, .720)], [(0, *PZ)], [])+both(*ribs(ahead, .024, [(1.032, 2.327)], [*[(x, *PZ) for x in (.200, .480, .706, 1.046, 2.125, 2.314)], (1.65, PZ[0], 12.803), (1.65, 12.887, PZ[1])], [((.030, 12.743), (.165, 12.948)), ((1.150, 12.743), (1.355, 12.948)), ((1.605, 12.743), (1.395, 12.948)), ((1.695, 12.948), (2.085, 12.743))]))
lidribs = both(*[g for y in (-1.671, -1.547) for g in rib(lid, (1.050, y), (2.115, y), .020, .020, swell=0)], *[g for a, b in (((1.060, -1.664), (1.060, -1.554)), ((1.375, -1.664), (1.375, -1.554)), ((2.105, -1.664), (2.105, -1.554)), ((1.150, -1.664), (1.340, -1.556)), ((1.600, -1.664), (1.410, -1.556)), ((1.700, -1.556), (2.070, -1.662))) for g in rib(lid, a, b, .018, .016)])
bottom = add("BP-321", "Lower bottom plate", "first", [box(-2.34, 2.34, YR, YF, 12.70, 12.715)], "the first plate: the underside of the lower beam", "tabs of the front and rear plate stand in its notches; six long screws end in it", "the rig, flat under it", way=[(0, 0, .3)],
    cut=[t for e in (TF, TR) for t in tabs(*e, 12.70, 12.715)], made="steel, 690 MPa grade", carry="crane")
front = add("BP-322", "Lower front plate", "first", [box(-2.34, 2.34, *TF, 12.715, 12.975), *tabs(*TF, 12.70, 12.715), *tabs(*TF, 12.975, 12.99), *frontribs], "20 mm thick, ribbed in front: the hooks and the lower four chest bolts pull on it", "eleven tabs in the bottom plate's notches", "the notches, and the diaphragms leaning on it", way=[(0, 0, .3)],
    made="steel, 690 MPa grade", carry="crane")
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
rear = add("BP-326", "Lower rear plate", "shut", [box(-2.34, 2.34, *TR, 12.715, 12.975), *tabs(*TR, 12.70, 12.715), *tabs(*TR, 12.975, 12.99), *rearribs], "shuts the trough; two big holes a side let the wrench reach the chest bolts", "eleven tabs in the bottom plate's notches", "the crane, until the top plate is on: its ribs pull it backwards", way=[(0, 0, .3)], made="steel, 690 MPa grade", carry="crane",
    cut=[box(-.10, .10, YR, -1.688, 12.72, 12.732)])
drill([rear], [rod((x, -1.72, BOLT["low"]), Y, .05, .03) for x in (.82, .94)]); drill([front], [bore((x, YF, BOLT["low"]), neg(Y), .02, .013) for x in (.82, .94)])
top = add("BP-327", "Lower top plate", "shut", [box(-2.14, 2.14, YR, YF, 12.975, 12.99), *lidribs], "closes the lower beam into a box", "drops over twenty-two tabs; six long screws", "the tabs", way=[(0, 0, .3)], cut=[t for e in (TF, TR) for t in tabs(*e, 12.975, 12.99)], made="steel, 690 MPa grade", carry="crane")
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
# Frame B on the spine's box, as on the lower beam: rails along the edges, slanting ribs from knot to knot, and where a rib or shelf butts on the far side of a plate its line runs on. How much room each face has: models/boosters/src/room.py.
def webout(u, v, h): return (.23+h, u, v)
def webin(u, v, h): return (.21-h, u, v)
def run(at, h, w, *lines, swell=.008): return [g for a, b in lines for g in rib(at, a, b, w, h, swell=swell)]
WF, WR = -1.568, -2.337                                               # middles of the web's front and rear rail
webribs = run(webout, .020, .026, ((WR, 13.115), (WR, 14.115)), ((WR, 14.500), (WR, 14.795)), ((-2.072, 12.750), (-2.318, 13.122)), ((-2.060, 12.752), (-1.718, 12.752)), ((-1.718, 12.752), (-1.718, 13.018)), ((-1.718, 13.018), (WF, 13.018)), ((WF, 13.018), (WF, 13.345)), ((WF, 13.495), (WF, 14.004)),
    ((WF, 14.004), (-1.718, 14.004)), ((-1.718, 14.004), (-1.718, 14.256)), ((-1.718, 14.256), (WF, 14.256)), ((WF, 14.256), (WF, 14.800)), ((-2.190, 14.843), (-1.575, 14.843)), swell=0)+run(webout, .011, .026, ((WR, 14.115), (WR, 14.500)), ((WR, 14.304), (-1.985, 14.304)), swell=0)       # 11 where the drop beam's guides go in past it
webribs += run(webout, .016, .022, ((-2.030, 12.790), (-1.600, 13.150)), ((-2.315, 13.625), (-1.965, 13.228)), ((-1.935, 13.228), (-1.600, 13.622)), ((-2.325, 13.660), (-1.945, 13.660)), ((-2.310, 13.692), (-1.885, 14.380)), ((-1.600, 13.692), (-1.722, 13.990)), ((-1.735, 14.270), (-1.850, 14.380)), ((-1.870, 14.440), (-1.870, 14.832)))
webribs += run(webin, .016, .026, ((WR, 13.958), (WR, 14.795)), ((WR, 13.958), (WF, 13.958)), ((-2.190, 14.843), (-1.690, 14.843)), ((WF, 14.256), (WF, 14.800)), swell=0)+run(webin, .012, .022, ((-2.315, 13.980), (-2.020, 14.290)), ((-1.870, 14.250), (-1.870, 14.832)))        # inside only above the gears
web = add("BP-329", "Web", "webs", [*webribs, prism([(YR, 12.732), (-2.084, 12.732), (-2.326, 13.10), (YR, 13.10)], "x", .21, .23), box(.21, .23, YR, -1.55, 13.00, 13.10), box(.21, .23, -2.35, -1.55, 13.10, 14.02), box(.21, .23, -2.35, YR, 14.02, 14.24), box(.21, .23, -2.35, -1.55, 14.24, 14.80),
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
def under(u, v, h): return (u, v, SHZ-h)
def star(at, c, r, ends, w, h, swell): return [g for e in ends for g in rib(at, tuple(m+(q-m)*r/math.dist(c, e) for m, q in zip(c, e)), e, w, h, swell=swell)]      # ribs from a ring round c out to the ends
shelfribs = run(under, .018, .016, ((.245, -2.291), (.453, -2.291)), ((.453, -2.291), (.453, -1.936)), ((.453, -1.936), (.544, -1.936)), ((.544, -1.789), (.245, -1.789)), swell=0)+[rod((*ROD, SHZ-.018), Z, .020, .050, m=20)]+star(under, ROD, .046, [(.258, -2.276), (.250, -1.985), (.256, -1.808), (.440, -2.276), (.536, -1.870)], .016, .014, .006)
shelf = add("BP-336", "Spring shelf", "ribs", [*shelfribs, box(.23, .462, -2.30, -1.78, SHZ, SHZ+.02), box(.462, .553, -1.97, -1.78, SHZ, SHZ+.02), box(.21, .23, -2.10, -1.95, SHZ, SHZ+.02), box(.553, .568, -1.92, -1.82, SHZ, SHZ+.02)], "the drop beam's springs and guide rod stand on it; the wires pass its cut corner", "a tab in the web, a tab in the side plate", "its tab, a tight fit in the web", way=[(.3, 0, 0)],
    cut=[rod((*ROD, SHZ-.03), Z, .06, .034), rod((*ROD, SHZ+.012), Z, .02, .045)], mirror="x", carry="two-hand")
add("BP-337", "Rod cup", "ribs", [rod((*ROD, 13.14), Z, .052, .034), rod((*ROD, 13.192), Z, .008, .045)], "holds the foot of a guide rod", "a fine thread in the shelf, screwed down flush", "its thread", way=[(0, 0, .2)], cut=[rod((*ROD, 13.15), Z, .06, .020)], mirror="x", mat="yellow")
WIN = (.38, -1.78)
def ribup(u, v, h): return (u, v, RIBZ[0]+.0075+h)
def ribdown(u, v, h): return (u, v, RIBZ[0]-.0075-h)
ribribs = [g for at in (ribup, ribdown) for g in star(at, WIN, .080, [(.254, -1.910), (.250, -1.660), (.300, -1.584), (.410, -1.584), (.505, -1.690), (.524, -1.916)], .014, .010, .005)]+[rod((*WIN, RIBZ[0]-.0195), Z, .039, .086, m=24)]
plate = add("BP-338", "Rib", "ribs", [*ribribs, prism([(.23, -1.93), (.536, -1.93), (.536, -1.71), (.42, -1.57), (.23, -1.57)], "z", RIBZ[0]-.0075, RIBZ[0]+.0075), box(.536, .553, -1.93, -1.745, RIBZ[0]-.0075, RIBZ[0]+.0075), *[box(*x, -1.90, -1.80, RIBZ[0]-.0075, RIBZ[0]+.0075) for x in ((.21, .23), (.553, .568))]], "holds web and side plate apart and stops both from bowing", "a tab in the web, a tab in the side plate",
    "its tab, a tight fit in the web", way=[(.3, 0, 0)], cut=[rod((.38, -1.78, 13.6), Z, .12, .07), box(.225, .254, -1.584, -1.56, 13.6, 13.7)], at=[(0, 0, 0), (0, 0, RIBZ[1]-RIBZ[0])], mirror="x", mat="dark")

# ==== 6 front of the spine ====
fold = lambda z0, z1: [prism([(.41, -1.5512), (.43, -1.55), (.553, -1.673), (.538, -1.6792)], "z", z0, z1), box(.538, .553, -1.74, -1.673, z0, z1)]
SL = math.sqrt(.5)
def slope(u, v, h): return (.43+SL*(u+h), -1.55-SL*(u-h), v)
def panel(at, h, w, u0, u1, zs, slants, thin): return run(at, h, w, *[((u, zs[0]), (u, zs[-1])) for u in (u0, u1)], *[((u0, z), (u1, z)) for z in (zs[0], zs[-1])], swell=0)+run(at, h-.002, thin, *[((u0+.006, z), (u1-.006, z)) for z in zs[1:-1]], *slants, swell=.005)
cornerribs = panel(slope, .012, .018, .020, .154, (13.030, 13.345), [((.036, 13.052), (.138, 13.323))], .016)+panel(slope, .012, .018, .020, .154, (13.675, 13.990), [((.138, 13.697), (.036, 13.968))], .016)
corner = add("BP-335", "Corner plate", "front", [*cornerribs, box(.36, .43, -1.565, -1.55, 13.00, 14.02), *fold(13.015, 14.005)], "a folded plate that turns the spine's front corner; the cross shaft leaves through its long hole", "two screws from the front plate, two from the side plate", "the hoist, until its first two screws are in", way=[(.25, 0, 0)],
    cut=[box(.35, .60, -1.665, -1.575, 13.42, 13.60), *[rod((.35, HY, z), X, .25, .045) for z in (13.42, 13.60)]], mirror="x", carry="crane")
def fore(u, v, h): return (u, -1.535+h, v)
frontplate = both(*run(fore, .024, .026, ((0, 13.020), (.365, 13.020)), ((.365, 13.020), (.365, 14.000)), ((.365, 14.000), (0, 14.000)), swell=0), *run(fore, .020, .022, ((.092, WHEEL), (.352, WHEEL)), ((.050, WHEEL-.077), (.350, 13.040)), ((.050, WHEEL+.077), (.155, 13.985))))+run(fore, .020, .022, ((0, WHEEL-.092), (0, 13.035)))+[rod((0, -1.537, WHEEL), Y, .018, .102, .083, m=28)]
fplate = add("BP-333", "Spine front plate", "front", [*frontplate, box(-.43, .43, -1.55, -1.535, 13.00, 14.02), *both(box(.26, .34, -1.55, -1.535, 12.975, 13.00))], "the front of the spine, between the two beams; stiffens both webs", "two feet in the lower beam's top; screws into webs and corner plates", "its feet in their slots", way=[(0, .3, .027), (0, 0, .027)], carry="crane", cut=[rod((0, -1.56, WHEEL), Y, .04, .055)])
drill([top], [box(.26, .34, -1.55, -1.535, 12.97, 13.0)])
screws("front", "front", [(.22, -1.535, 13.15), (.22, -1.535, 13.86), (.395, -1.535, 13.12), (.395, -1.535, 13.90)], neg(Y), 10, .025, "holds the front plate to a web or a corner plate", [fplate, web, corner])
wseat = add("BP-334", "Wheel shaft seat", "front", [rod((0, -1.535, WHEEL), Y, .013, .078, m=28), rod((0, -1.55, WHEEL), Y, .015, .055, m=28)], "a blind bore for the front end of the hand wheel's shaft", "its spigot in the front plate; three screws", "its spigot", way=[(0, .2, 0)], cut=[rod((0, -1.56, WHEEL), Y, .032, .035, m=28)], mat="steel")
S3 = add("H-08020@seat", "Screw M8×20", "front", [rod((0, -1.529, WHEEL+.066), Y, .006, .006, m=12), rod((0, -1.529, WHEEL+.066), neg(Y), .02, .004, m=12)], "holds the wheel shaft seat, head sunk", "M8 thread", "its thread, turned in by hand", way=[(0, .05, 0)], around=(3, (0, 0, WHEEL), Y), tool="torque wrench", mat="yellow", carry="pocket")
for i in range(3):
    a = 2*math.pi*i/3; p = (.066*math.sin(a), 0, WHEEL+.066*math.cos(a)); c = [rod((p[0], -1.555, p[2]), Y, .03, .004), rod((p[0], -1.529, p[2]), Y, .02, .007)]; wseat.cut += c; fplate.cut += c[:1]

# ==== 7 side plates ====
def flank(u, v, h): return (.568+h, u, v)
SF, SR, SI = -1.740, -2.155, -2.012                                   # middles of its front rail, its rear rail and the one that steps in beside the power socket; the screws stand outside them
sideribs = run(flank, .024, .026, ((SF, 13.128), (SF, 14.772)), ((SF, 14.772), (SR, 14.772)), ((SR, 14.772), (SR, 13.700)), ((SR, 13.700), (SI, 13.700)), ((SI, 13.700), (SI, 13.128)), ((SI, 13.128), (SF, 13.128)), swell=0)
sideribs += run(flank, .020, .022, ((SI+.006, 13.700), (SF-.006, 13.700)), ((SR+.006, 14.380), (SF-.006, 14.380)), ((-1.998, 13.250), (-1.758, 13.672)), ((-2.136, 13.722), (-1.758, 14.030)), ((-1.758, 14.052), (-2.136, 14.356)), ((-1.758, 14.404), (-2.136, 14.750)))
side = add("BP-339", "Side plate", "sides", [*sideribs, box(.553, .568, -2.20, YR, 13.10, 14.80), box(.553, .568, YR, -1.673, 13.10, 14.02), box(.553, .568, YR, -1.673, 14.24, 14.80)], "closes a side; the round hole takes the power socket, the notch the upper beam", "over the tabs of shelf and ribs; screws into the corner plates", "the three tabs in its slots", way=[(.25, 0, 0)],
    cut=[rod((.5654, -2.10, 13.35), X, .01, .0748, m=32), bore((.553, -2.10, 13.35), X, .015, .06), *[box(.55, .57, -1.90, -1.80, z-.0075, z+.0075) for z in RIBZ], box(.55, .57, -1.92, -1.82, SHZ, SHZ+.02)], mirror="x", carry="crane")
def rearslope(u, v, h): return (.463+SL*(u+h), -2.322+SL*(u-h), v)
rcorner = add("BP-340", "Rear corner plate", "sides", [*panel(rearslope, .012, .016, .014, .112, (13.112, 13.700, 14.380, 14.788), [((.030, 13.134), (.098, 13.680)), ((.098, 13.720), (.030, 14.360)), ((.030, 14.400), (.098, 14.768))], .014), prism([(.463, -2.322), (.553, -2.232), (.553, -2.215), (.463, -2.305)], "z", 13.10, 14.80), box(.541, .553, -2.225, -2.166, 13.10, 14.80)], "stiffens the side plate's free edge and turns the rear corner", "two screws from outside", "the hoist, until its two screws are in", way=[(0, -.25, 0)], mirror="x", carry="crane")
screws("side", "sides", [(.568, -1.708, 13.20), (.568, -1.708, 13.94), (.568, -2.187, 13.22), (.568, -2.187, 14.62)], neg(X), 10, .025, "holds a side plate to a corner plate", [side, corner, rcorner])

# ==== 8 upper beam, hung in the notches ====
UP = 1.45
wide = lambda y0, y1: [box(-1.05, 1.05, y0, y1, 14.02, 14.24), *both(prism([(1.05, 14.02), (2.34, zb(2.34)), (2.34, zt(2.34)), (1.05, 14.24)], "y", y0, y1))]
# Frame B here too: rails along both edges, bent with the plate, posts at the bend, over the outer diaphragm and beside the dowels, slanting ribs from the hooks to webs and eyes. Bare: webs, side plates and cleats behind; hooks, nuts and dowels in front.
eU, eL = lambda x: (x, zt(x)-.029), lambda x: (x, zb(x)+.029)         # middles of the upper and lower rail, inside the slots of the flanges' tabs, whose ends show
def beamribs(at, h, rails, posts, slants): return run(at, h, .026, *[(e(a-.008*(a == 1.05)), e(b+.008*(b == 1.05))) for a, b in rails for e in (lambda x, a=a: (x, eU(max(x, a) if a >= 1.05 else min(x, 1.05))[1]), lambda x, a=a: (x, eL(max(x, a) if a >= 1.05 else min(x, 1.05))[1]))], swell=0)+run(at, h-.004, .026, *[((x, eL(x)[1]+.008), (x, eU(x)[1]-.008)) for x in posts])+run(at, h-.004, .022, *slants)
inU, inL = lambda x: (x, zt(x)-.045), lambda x: (x, zb(x)+.045)       # where a slanting rib meets a rail
upback = both(*beamribs(behind, .020, [(.277, .530), (.621, 1.050), (1.050, 2.326)], [.277, .530, .621, 1.05, 1.62, 2.125, 2.313], [(inL(.300), inU(.507)), (inL(.646), inU(.815)), (inL(1.022), inU(.852)), (inL(1.082), inU(1.315)), (inL(1.586), inU(1.355)), (inU(1.654), inL(2.092))]))+run(behind, .020, .026, *[((-.116, z), (.116, z)) for z in (14.049, 14.211)], swell=0)+run(behind, .016, .026, ((0, 14.057), (0, 14.203)))      # between the cleats; the middle rails in one piece: two ends that meet in the middle only touch
nut = lambda x: [((x, eL(x)[1]+.008), (x, (zt(x)+zb(x))/2-.036)), ((x, (zt(x)+zb(x))/2+.036), (x, eU(x)[1]-.008))]
upfront = both(*beamribs(ahead, .024, [(1.052, 2.326)], [.222, .480, .708, 1.052, 2.125, 2.313], [(inU(.026), inL(.196)), (inL(.452), inU(.250)), (inL(1.082), inU(1.315)), (inL(1.586), inU(1.355)), (inU(1.654), inL(2.092))]), *run(ahead, .020, .026, *nut(1.62)))+run(ahead, .024, .026, *[((-.708, z), (.708, z)) for z in (14.049, 14.211)], swell=0)+run(ahead, .020, .026, ((0, 14.057), (0, 14.203)))
urear = add("BP-341", "Upper rear plate", "upper", [*upback, *wide(YR, -1.688)], "the back of the upper beam; its ends droop with the boosters' waists", "slides into the notches of webs and side plates; two screws from each cleat", "the four notches", way=[(0, .4, 0)], carry="crane")
screws("up", "upper", [(.16, -1.712, CZ[1]+d) for d in (.045, -.045)], Y, 10, .025, "holds the upper beam to a cleat", [urear])
TIE = [(.60, 14.13), (1.62, (zt(1.62)+zb(1.62))/2)]
MT = [box(x*s-.04, x*s+.04, *y, 14.02, 14.032) for x in (0, .40) for s in ((1, -1) if x else (1,)) for y in (TF, TR)]
cap = add("BP-342", "Middle flange", "upper", [box(-1.05, 1.05, -1.688, -1.53, 14.02, 14.032), *MT], "top and bottom of the upper beam between the bends; the same plate twice", "tabs through the rear plate, later the front plate; slots for the hooks' wedges", "its tabs in the rear plate", way=[(0, .3, 0)], at=[(0, 0, 0), (0, 0, .208)], carry="two-hand")
MC = [box(x*s-.04, x*s+.04, y0-.001, y1+.001, *z) for x in (0, .40) for s in ((1, -1) if x else (1,)) for y0, y1 in (TF, TR) for z in ((14.018, 14.032), (14.228, 14.242))]      # their slots, open past the plates' edges
urear.cut += MC
sl = math.atan(.19/1.45); sb = math.atan(.17/1.45); TOPC = (1.056, 0, zt(1.056))
def outer(up=0, down=0, y_=0):                                                           # the upper outer flange, along its slope
    d = (math.cos(sl), 0, -math.sin(sl)); n = (math.sin(sl), 0, math.cos(sl)); at = lambda t: tuple(TOPC[i]+d[i]*t-n[i]*(.006+(down-up)/2)+(0, -1.609, 0)[i] for i in range(3)); shift = lambda p, y: (p[0], y, p[2])
    return bar(at(0), at(1.045), .158, .012), [bar(shift(at(t), y), shift(at(t+.08), y), w+2*y_, .012+up+down) for t in (.25, .80) for y, w in ((-1.52, .02), (-1.694, .012))]
OB, OT = outer(); RL, OL = kit.turned(TOPC, Y, math.degrees(sb-sl), (0, 0, zb(1.056)+.012/math.cos(sb)-zt(1.056)))
OC, OCL = outer(.002, 0, .001)[1], outer(0, .002, .001)[1]             # the slots for its tabs, above and below
ocap = add("BP-343", "Outer flange", "upper", [OB, *OT], "top and bottom of a drooping end; the same plate four times", "tabs through the rear plate, later the front plate", "its tabs in the rear plate", way=[(0, .3, 0)], mirror="x", carry="two-hand")
ocap.placed += [Placed(ocap, kit._mv(F, OL), kit._mm(F, RL)) for F in (kit.I3, ((-1, 0, 0), (0, 1, 0), (0, 0, 1)))]
urear.cut += both(*OC, *kit._put(OCL, (RL, OL)))
eyeup = eye("BP-346", "Upper eye", 13.85, .20, [prism([(2.10, zb(2.10)), (2.42, zb(2.42)), (2.42, zt(2.42)), (2.10, zt(2.10))], "y", -1.688, -1.53)], [prism([(2.09, zb(2.09)+.03), (2.30, zb(2.30)+.03), (2.30, zt(2.30)-.03), (2.09, zt(2.09)-.03)], "y", -1.66, -1.56)],
    page="upper", words=("the upper end of a hinge: takes the booster's sideways pull; shorter than the lower one", "its tongue lies against the rear plate; two tapered dowels right through", "two dowels, driven in from behind"))

D2 = [(x, (zb(x)+zt(x))/2+d) for x, d in ((2.17, -.045), (2.27, .045))]
add("D-20190@up", "Dowel 20×190", "upper", [rod((D2[0][0], YR, D2[0][1]), Y, .19, .01)], "locks an upper eye in the beam", "driven right through both plates and the eye, flush", "its nose in the hole", way=[(0, -.22, 0)], at=[(0, 0, 0), (D2[1][0]-D2[0][0], 0, D2[1][1]-D2[0][1])], mirror="x", tool="mallet", mat="yellow")
drill([urear, eyeup], [bore((x, YR, z), Y, .19, .01) for x, z in D2])

# ==== 9 upper beam shut ====
add("BP-345", "Tie rod", "ties", [rod((.60, YR, 14.13), Y, .19, .006, m=12)], "runs through the beam and pulls front and rear plate together", "M12 thread in the rear plate, a nut in front", "its thread, turned in by hand", way=[(0, .25, 0)], at=[(x-.60, 0, z-14.13) for x, z in TIE], mirror="x", mat="yellow", carry="pocket")
add("BP-344", "Upper diaphragm", "ties", [box(.59, .61, -1.688, -1.53, 14.055, 14.205), rod((.60, -1.688, 14.13), Y, .158, .02)], "keeps front and rear plate apart when the nut is pulled up", "threaded on a tie rod, clamped by its nut", "the tie rod through it", way=[(0, .25, 0)], cut=[bore((.60, -1.688, 14.13), Y, .158, .0065)], at=[(x-.60, 0, z-14.13) for x, z in TIE], mirror="x", mat="dark")
ufront = add("BP-347", "Upper front plate", "ties", [*upfront, *wide(-1.53, YF)], "20 mm thick: the upper hooks pull on it", "over all the tabs and four tie rods; four nuts", "the tie rods' ends through it", way=[(0, .3, 0)], carry="crane")
ufront.cut += MC+both(*OC, *kit._put(OCL, (RL, OL)))
drill([urear], [bore((x, YR, z), Y, .012, .006) for x, z in TIE]); drill([ufront], [bore((x, YR, z), Y, .19, .01) for x, z in D2]+[c for x, z in TIE for c in (bore((x, -1.53, z), Y, .02, .0065), rod((x, -1.5225, z), Y, .02, .0145))])
add("W-12", "Washer M12", "ties", [rod((.60, -1.5225, 14.13), Y, .0025, .012, .0062)], "spreads the nut's load", "clamped under the nut", "the tie rod", way=[(0, .05, 0)], at=[(x-.60, 0, z-14.13) for x, z in TIE], mirror="x", mat="steel", carry="pocket")
add("N-12", "Nut M12", "ties", [hexa((.60, -1.52, 14.13), Y, .010, .018)], "pulls the upper beam's plates together, sunk level with the front", "M12 thread on the tie rod", "its thread, turned on by hand", way=[(0, .06, 0)], cut=[rod((.60, -1.53, 14.13), Y, .03, .006, m=12)], at=[(x-.60, 0, z-14.13) for x, z in TIE], mirror="x", tool="torque wrench", mat="yellow", carry="pocket")
# ==== 10 bushes ====
add("BP-325", "Hinge bush", "bushes", [rod((HX, HY, 12.70), Z, .09, .087, .080, m=28)], "the hinge post turns in it; a gap between each pair holds grease", "pressed into an eye, flush", "its tight fit", way=[(0, 0, .36)], at=[(0, 0, z-12.70) for z in (12.70, 12.91, 13.85, 13.96)], mirror="x", mat="copper", made="bronze", tool="mallet")
add("G-01", "Grease nipple", "bushes", [rod((HX+.093, HY, 12.85), neg(X), .010, .004, m=8), rod((HX+.093, HY, 12.85), X, .010, .005, m=8)], "grease goes in here, between the two bushes", "thread in the eye's end, sunk below its surface", "its thread", way=[(.1, 0, 0)], at=[(0, 0, 0), (0, 0, 13.95-12.85)], mirror="x", mat="brass", made="brass", carry="pocket", ready="a sealed valve with a ball and spring, 20 mm long")

# ==== 11 pad hooks ====
def hook(z1, z0, tz): return [box(.76, 1.00, YF, -1.46, z0, z1+.04), box(.76, 1.00, YF, -1.366, z1, z1+.04), box(.76, 1.00, -1.416, -1.366, z1-.055, z1+.04), box(.855, .905, -1.60, YF, tz, tz+.05)]
def hookcut(zb_, tz): return [*[bore((x, YF, zb_), Y, .05, .013) for x in (.82, .94)], box(.868, .892, -1.557, -1.525, tz-.01, tz+.06)]
drill([front], [box(.855, .905, *TF, 12.86, 12.91)]); drill([ufront], [box(.855, .905, -1.532, YF+.002, 14.10, 14.15)])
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
K1, K2 = math.hypot(.25, .38), math.hypot(.12, .38)
def lean(u, v, h): h -= .0095; return (u, -2.10-(.25*v+.38*h)/K1, 12.72+(.38*v-.25*h)/K1)          # the leaning rear, v up along it
def leanside(u, v, h): h -= .0095; return (.46+(.12*v+.38*h)/K2, u, 12.72+(.38*v-.12*h)/K2)         # and the leaning side, u along Y
HV = .10*K1/.38                                                       # the tube hole's middle up the leaning plate
hem = [(.2425, .026), (.2425, HV), *[(.35-.1075*math.cos(math.radians(a)), HV+.1075*K1/.38*math.sin(math.radians(a))) for a in (22, 44, 66, 86)]]      # a collar round the tube's hole, as far as this face goes
chinribs = run(lean, .009, .018, ((.018, .024), (.018, .432)), ((.018, .432), (.400, .432)), ((.018, .024), hem[0]), *zip(hem, hem[1:]), swell=0)+run(lean, .008, .016, ((.250, .215), (.030, .398)), ((.234, .100), (.030, .040)), swell=.004)
chinribs += run(leanside, .009, .018, ((-1.738, .036), (-1.738, .286)), ((-1.738, .036), (-1.990, .036)), ((-1.990, .036), (-2.172, .376)), ((-2.172, .376), (-1.765, .376)), swell=0)+run(leanside, .008, .016, ((-1.750, .048), (-2.152, .364)), swell=.004)
def chin(s):
    a, b = 12.72, 13.098; f = [sheet((rim(a, k, .0095), rim(a, k+1, .0095), rim(b, k+1, .0095), rim(b, k, .0095)), -.010) for k in range(3)]; ear = prism([(.28, 13.094), (.438, 13.094), (.438, 13.41)], "y", -2.345, -2.333); return [flip(s, g) for g in f+[ear]+chinribs]
NR = kit._unit((0, .38, .25)); NS = kit._unit((-.38, 0, .12))           # inward from the leaning rear and side
CH = [(.22, rim(z, 0, .0095)[1], z) for z in (12.96, 13.06)]; CS = (rim(12.7265, 2, .0095)[0], -1.80, 12.7265)
for s, h in ((1, "R"), (-1, "L")):
    q = add(f"BP-355-{h}", f"Chin half, {'right' if s > 0 else 'left'}", "chin", chin(s), "folded plate: closes the narrow lower end round a power tube", "two screws into the web, one into the floor", "the power tube through its hole", way=[(0, -.3, 0)], carry="two-hand", mat="dark"); q.mirrored = True
    q.cut += [flip(s, c) for c in [rod((.35, -2.36, 12.82), Y, .46, .0975, m=36), box(.2525, .4475, -2.36, -1.95, 12.70, 12.82), *[bore(p, NR, .025, .005) for p in CH], bore(CS, neg(X), .02, .003), box(.52, .60, -1.742, -1.70, 13.01, 13.12), box(.445, .70, -2.5, -1.4, 13.098, 13.2)]]       # the last planes the leaning plates' top edge level, 2 mm under the side plate
web.cut += [bore(p, NR, .025, .005) for p in CH]; drill([floor], [rod((.35, -2.36, 12.82), Y, .375, .0975, m=36)]); drill([floor], [bore(CS, neg(X), .02, .003)])
screws("chin", "chin", CH, NR, 10, .025, "holds a chin half to its web", [])
screws("chinlow", "chin", [CS], neg(X), 6, .02, "holds a chin half to the floor's edge", [])
topribs = run(fore, .024, .026, *[((-.392, z), (.392, z)) for z in (14.262, 14.778)], swell=0)+both(*run(fore, .024, .026, ((.392, 14.262), (.392, 14.778)), swell=0), *run(fore, .020, .022, ((.014, 14.752), (.374, 14.508)), ((.374, 14.476), (.014, 14.288))), *panel(slope, .012, .018, .020, .154, (14.256, 14.518, 14.784), [((.036, 14.278), (.138, 14.496)), ((.138, 14.540), (.036, 14.762))], .016))+run(fore, .020, .022, ((0, 14.268), (0, 14.772)))
ftop = add("BP-356", "Top front plate", "chin", [*topribs, box(-.43, .43, -1.55, -1.535, 14.24, 14.80), *both(*fold(14.24, 14.80))], "front of the spine above the upper beam, folded round both corners", "two screws into the webs, two from the side plates", "stands on the upper beam, between the side plates", way=[(0, 0, .3)], carry="crane")
screws("ftop", "chin", [(.22, -1.535, 14.55)], neg(Y), 10, .025, "holds the top front plate to a web", [ftop, web])
screws("fside", "chin", [(.568, -1.708, 14.55)], neg(X), 10, .025, "holds a side plate to the top front plate", [side, ftop])
RT = [(-.455, -2.035), (-.325, -2.158), (.325, -2.158), (.455, -2.035), (.455, -1.675), (.325, -1.545), (-.325, -1.545), (-.455, -1.675)]
roof = add("BP-357", "Roof", "chin", [prism(RT, "z", 14.86, 14.875), *both(prism([(.453, 14.875), (.566, 14.803), (.55, 14.803), (.462, 14.859)], "y", -2.02, -1.70), prism([(.453, 14.875), (.462, 14.859), (.453, 14.86)], "y", -2.02, -1.70))], "ties the webs' tops; the guide rods go in through its two small holes, the drive is oiled through the big one", "four sunk screws into the webs", "lies on both webs", way=[(0, 0, .25)], cut=[*both(rod((*ROD, 14.85), Z, .04, .021)), box(-.18, .18, -2.00, -1.74, 14.85, 14.88)], carry="crane")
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
    B(.57, 2.34, -1.73, -1.70, 12.715, 12.975); B(0, .21, -1.726, -1.70, 12.74, 12.975); B(0, .735, -1.51, -1.486, 12.715, 12.975); B(1.02, 2.34, -1.51, -1.486, 12.715, 12.975); B(1.04, 2.14, -1.69, -1.53, 13.00, 13.01)      # frame B's ribs on the lower beam
    for x0, x1, y0, y1 in ((0, 2.34, -1.721, -1.70), (0, .735, -1.51, -1.4855), (1.02, 2.34, -1.51, -1.4855)): o.append(max(x0-x, x-x1, y0-y, y-y1, zb(x)-z, z-zt(x)))      # on the upper one
    B(0, .41, -1.54, -1.5105, 14.24, 14.80)                            # and on the top front plate
    B(.56, .5925, -2.18, -1.72, 13.11, 14.79); B(0, .385, -1.54, -1.5105, 13.00, 14.02); o.append(max(x-.58, y+2.20, (x-.58-2.35-y+.14)/1.42-.010, 13.10-z, z-14.80))      # and on the spine's side, front and rear corner
    for z0, z1 in ((12.70, 13.00), (13.85, 14.05)): o.append(max(math.hypot(x-HX, y-HY)-.105, z0-z, z-z1))
    return max(0, min(o))
def own():
    bad = [f"{p.pn} has a solid with nothing in it" for p in P for a in p.add if not any(a.depth([l+(h-l)*t for l, h, t in zip(a.lo, a.hi, (i/12, j/12, k/12))]) > 0 for i in range(1, 12) for j in range(1, 12) for k in range(1, 12))]; every = [q for p in P for q in p.placed]
    for q in every:
        v = max((outside(p) for f in q.faces() for p in f[0]), default=0)
        if v > .0015: bad.append(f"{q.key} {q.piece.name} stands {v*1000:.1f} mm out of the outline")
    pads = [s for z0, z1 in ((12.72, 12.98), (14.15, 14.60)) for s in both(box(.76, 1.00, -1.46, -1.36, z0, z1-.06), box(.76, 1.00, -1.46, -1.42, z1-.06, z1))]
    keep = {"power tube": both(rod((.35, -2.30, 12.82), Y, .80, .0799)), "wiring": both(box(.47, .54, -2.20, -2.00, 13.08, 13.45), box(.47, .494, -2.08, -2.00, 12.90, 13.08)),   # README: |X| .54 from Z 12.90, but spine() itself is only .517 wide there
            "worm box": [box(-.20, .20, -2.35, -1.55, 13.15, 13.80)], "beam guides": both(box(.252, .46, -2.33, -1.95, 13.20, 14.86), box(.2415, .46, -2.33, -2.10, 14.12, 14.49)),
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
FIELD = {"front": (.008, .004), "rear": (.003, .003), "flat": (.0045, .0045)}      # the deepest fields the model may cut: into the front plate's front and back, each face of the rear plate, each face of bottom and top plate; 220 and 140 high at most
INNER = {"front": (.004, .003), "rear": (.003, .003), "flat": (.003, .003)}        # the same from the middle to just beyond the pads
PADS, FULL = 1.05, (.26, .44)                                         # INNER holds up to here; no field at all round the power tubes, where the beam works hardest
def lowsection(x, fields=True):
    """The lower beam cut through at |X| x: its plates, rails and holes as rectangles (Y0, Y1, Z0, Z1, sign). The slanting ribs and the diaphragms aren't counted."""
    lid = x < 2.14; hook = .74 < x < 1.02; R = [(YR, YF, 12.70, 12.715, 1), (-1.53, YF, 12.715, 12.975, 1), (YR, -1.688, 12.715, 12.975, 1)]+[(YR, YF, 12.975, 12.99, 1)]*lid
    if not hook: R += [(YF, YF+.024, z-.013, z+.013, 1) for z in RAILS]
    if x > .59: R += [(YR-.030, YR, z-.013, z+.013, 1) for z in RAILS]
    if lid and x > 1.05: R += [(y-.010, y+.010, 12.99, 13.01, 1) for y in (-1.671, -1.547)]
    if hook: R += [(-1.53, YF, 12.86, 12.91, -1), (YR, -1.688, 12.77, 12.83, -1)] if .85 < x < .91 else [(-1.53, YF, 12.787, 12.813, -1), (YR, -1.688, 12.77, 12.83, -1)]        # the hook's tenon; a bolt; the wrench hole
    if abs(x-.35) < .086: h = math.sqrt(.086**2-(x-.35)**2); R += [(YR, -1.688, 12.82-h, 12.82+h, -1), (-1.53, YF, 12.82-h, 12.82+h, -1)]          # the power tube
    if min(abs(x-d) for d in DX) < .010: R += [(-1.53, YF, 12.82, 12.87, -1)]                                                             # a diaphragm's tab
    if fields and not FULL[0] < x < FULL[1]:
        deep = INNER if x < PADS else FIELD; f, g = deep["front"]; r, q = deep["rear"]; t, u = deep["flat"]; mid = lambda k: (12.845-k/2, 12.845+k/2)
        R += [(-1.53, -1.53+g, *mid(.22), -1), (YR, YR+r, *mid(.205), -1), (-1.688-q, -1.688, *mid(.22), -1), (-1.675, -1.535, 12.70, 12.70+t, -1), (-1.675, -1.535, 12.715-u, 12.715, -1)]+([(YF-f, YF, *mid(.205), -1)])
        if lid: R += [(-1.661, -1.557, 12.99-t, 12.99, -1), (-1.675, -1.535, 12.975, 12.975+u, -1)]
    return R
HF = {"front": (.005, .004), "rear": (.003, .003), "flat": (.003, .003)}           # the deepest fields of the upper beam: outside and inside of its plates; none in front at the hooks
def highsection(x, fields=True):
    """The upper beam cut through at |X| x, as lowsection: plates and rails; no slanting rib, no diaphragm."""
    t, b = zt(x), zb(x); hook = .72 < x < 1.04; R = [(-1.53, YF, b, t, 1), (YR, -1.688, b, t, 1), (-1.688, -1.53, b, b+.012, 1), (-1.688, -1.53, t-.012, t, 1)]
    for z in (b+.029, t-.029): R += ([] if hook else [(YF, YF+.024, z-.013, z+.013, 1)])+([(YR-.020, YR, z-.013, z+.013, 1)] if x < .116 or .277 < x < .530 or x > .621 else [])
    if .855 < x < .905: R += [(-1.53, YF, 14.10, 14.15, -1)]
    if fields:
        (f, g), (r, q), (o, i) = HF.values(); at = lambda *n: any(a < x < b for a, b in n)
        R += [(YR, YR+r, b+.055, t-.055, -1)]*(not at((.103, .290), (.517, .634)))+[(-1.688-q, -1.688, b+.030, t-.030, -1)]*at((0, .13), (.235, .565), (.64, 1.03), (1.075, 1.59), (1.65, 2.08))+[(YF-f, YF, b+.055, t-.055, -1)]*(not hook)+[(-1.53, -1.53+g, b+.030, t-.030, -1)]*at((0, .195), (.235, .565), (.64, .80), (.96, 1.03), (1.075, 1.59), (1.65, 2.08))
        if at((0, .195), (.245, .535), (.59, .818), (.942, 1.035), (1.09, 2.06)): R += [(-1.675, -1.568, b, b+o, -1), (-1.675, -1.568, b+.012-i, b+.012, -1), (-1.675, -1.568, t-o, t, -1), (-1.675, -1.568, t-.012, t-.012+i, -1)]
    return R
def bend(R, mv, mh):
    """Largest stress in the section under a moment that bends it down, mv, and one that bends it sideways, mh."""
    A = sum(k*(b-a)*(d-c) for a, b, c, d, k in R); y0 = sum(k*(b-a)*(d-c)*(a+b)/2 for a, b, c, d, k in R)/A; z0 = sum(k*(b-a)*(d-c)*(c+d)/2 for a, b, c, d, k in R)/A
    Iy = sum(k*(b-a)*((d-z0)**3-(c-z0)**3)/3 for a, b, c, d, k in R); Iz = sum(k*(d-c)*((b-y0)**3-(a-y0)**3)/3 for a, b, c, d, k in R); Iyz = sum(k*((b-y0)**2-(a-y0)**2)*((d-z0)**2-(c-z0)**2)/4 for a, b, c, d, k in R); D = Iy*Iz-Iyz**2
    s = lambda y, z: ((mv*Iz+mh*Iyz)*(z-z0)+(mh*Iy+mv*Iyz)*(y-y0))/D
    return max(abs(max(s(y, z) for a, b, c, d, k in R if k > 0 for y in (a, b) for z in (c, d))), abs(min(s(y, z) for a, b, c, d, k in R if k > 0 for y in (a, b) for z in (c, d)))), s
def strength():
    """Hand calculation. The booster and arm are those of arms.py: 3.6 t, 0.9 m from the post, and the arm's own weight and lever."""
    import arms
    g = 9.81; load = round(sum(arms.LOAD.values()), 1)*1000; AW = [(kit.weight(p, 4000), [(a+b)/2 for a, b in zip(q.lo, q.hi)]) for p in arms.P if p.pn not in arms.FIXED for q in arms.right(p)]; aw = sum(w for w, _ in AW); ax, ay = (sum(w*c[i] for w, c in AW)/aw for i in (0, 1)); W = (load+aw)*g
    k = .9/math.hypot(HX-1.92, 2.32+HY); M = math.hypot(load*(2.32+HY)*k+aw*(HY-ay), load*(HX-1.92)*k+aw*(HX-ax))*g; F = M/(13.95-12.85); MP = 1e6; bad = []
    def row(n, s, lim): print(f"{n:72s}{s/MP:6.0f} MPa at rest {3*s/MP:6.0f} at three times; may be {lim}{'' if 3*s/MP <= lim else '   TOO MUCH'}"); bad.extend([n]*(3*s/MP > lim))
    print(f"one booster {load*g/1e3:.1f} kN, with its arm of {aw:.0f} kg {W/1e3:.1f} kN, {M/1e3:.1f} kNm about its post, {F/1e3:.1f} kN across each eye"); row("post, all of it in bending", M/(math.pi*.16**3/32), 355)
    own_ = [(kit.weight(p, 4000), q) for p in P if p.pn in ("BP-321", "BP-322", "BP-326", "BP-327", "BP-323", "BP-324") for q in p.placed]; line = sum(w for w, q in own_)/4.80          # the beam's own weight along it
    HIGH, SHEAR = 690, 400
    for fields in (False, True):
        best = {}
        for i in range(217):
            x = i/100; L = HX-max(x, .88); s, _ = bend(lowsection(x, fields), W*L+line*g*L*L/2, F*L); n = "at the power tubes" if FULL[0] < x < FULL[1] else "between the pads" if x < .74 else "at the pads" if x < PADS else "beyond them"; best[n] = max(best.get(n, (0, 0)), (s, x))
        for n, (s, x) in best.items(): row(f"lower beam {n}, X {x:.2f}, {'fields at their deepest' if fields else 'as drawn'}", s, HIGH)
    L = HX-.88; mv = W*L+line*g*L*L/2; print(f"  its own {line:.0f} kg a metre bring {line*g*L*L/2/mv*100:.1f}% of what bends it down")
    R = lowsection(.88, False); n = sum(.88 < x < 2.14 for x in TAB)                        # what pulls along the lid and along the rear plate goes through the tabs between the pads and the eye, half of it at each long edge
    along = lambda mv, mh, mine: abs(sum(k*(b-a)*(d-c)*bend(R, mv, mh)[1]((a+b)/2, (c+d)/2) for a, b, c, d, k in R if mine(a, b, c, d)))
    for name, t, plate in (("rear", .012, lambda a, b, c, d: b < -1.68 and c > 12.71 and d < 12.98), ("front", .020, lambda a, b, c, d: a > -1.54 and c > 12.71 and d < 12.98)):
        f = (along(mv, 0, lambda a, b, c, d: c > 12.97)+along(0, F*L, plate))/2/n; row(f"{name} plate's tabs, {n} from pad to eye, sheared ({f/1e3:.0f} kN each)", f/(.08*t), SHEAR); row(f"{name} plate's tabs, pressed against their slots", f/(t*.015), 1035)
    def sec(h, tf, tr, tc, d=.19):                                    # box: front tf, rear tr, flanges tc; its modulus sideways
        hw = h-2*tc; A = [(tf, hw, d/2-tf/2, 0), (tr, hw, -d/2+tr/2, 0), (d, tc, 0, h/2-tc/2), (d, tc, 0, -h/2+tc/2)]; a = sum(b*k for b, k, *_ in A); y0 = sum(b*k*y for b, k, y, _ in A)/a; return sum(k*b**3/12+b*k*(y-y0)**2 for b, k, y, z in A)/(d/2+abs(y0))
    row("upper beam at the pads, sideways", F*L/sec(.22, .020, .012, .012), 355)
    for fields in (False, True):
        x = max((i/100 for i in range(215)), key=lambda x: (HX-max(x, .88))*bend(highsection(x, fields), 0, 1)[0]); row(f"upper beam at X {x:.2f}, {'fields at their deepest' if fields else 'as drawn'}", F*(HX-max(x, .88))*bend(highsection(x, fields), 0, 1)[0], 355)
    for z, holes_ in ((13.42, [(HY-.055, HY+.055)]), (13.95, []), (14.13, [(YR, -1.55)])):          # the spine's box, on the rig with both engines in their cups: the upper eyes pull it backwards, the webs alone take it (front, sides and corners aren't counted), fields 7 deep on both faces
        R = [r for x in (.21, -.23) for r in [(-2.35, -1.55, x, x+.02, 1), (-2.32, -1.585, x, x+.007, -1), (-2.32, -1.585, x+.013, x+.02, -1), *[(a, b, x+.007, x+.013, -1) for a, b in holes_]]]; m = 2*F*max(.05, 14.13-z+.11)
        row(f"both webs at Z {z:.2f}, fields 7 deep on both faces, a finished booster on each arm", bend(R, 0, m)[0], 355)
    land = 9e3; r = land*(.553-ROD[0])/.323                               # beam.md: what the drop beam's rubber takes when it falls, all of it on one shelf, fields 3 above and 5 below
    row("spring shelf beside its cup, the drop beam landing on it alone", bend([(-2.14, -1.94, SHZ+.005, SHZ+.017, 1), *[(y-.008, y+.008, SHZ-.014, SHZ+.005, 1) for y in (-2.10, -1.99)]], r*(ROD[0]-.050-.23), 0)[0], 355); row("its tab in the web, sheared", r/(.15*.02), 200)
    fw = [(kit.weight(p, 4000), (q.lo[1]+q.hi[1])/2) for p in P for q in p.placed]; own_w = sum(w for w, _ in fw)*g; oy = sum(w*y for w, y in fw)/sum(w for w, _ in fw); rest = 250*g          # drive and lifting beam, a guess
    T = (2*load*g*(2.48-1.46)+2*aw*g*(-1.46-ay)+own_w*(-1.46-oy)+rest*.55)/(14.57-12.85)/2; V = (2*W+own_w+rest)/2
    print(f"frame {own_w/g:.0f} kg, its middle {-1.46-oy:.2f} behind the pads; tipping pulls {T/1e3:.1f} kN on each upper hook; {V/1e3:.1f} kN down on a hook if only two carry"); m = T*(14.57-14.255); row("upper hook, its plate alone, at the gusset's foot", m/(.24*.05**2/6), 355); print(f"  (the same hook if its gusset, screwed down before the crane comes, did nothing: {3*T*(14.57-14.13)/(.24*.05**2/6)/MP:.0f} at three times)"); row("upper hook under it, its faces relieved 3, the beam behind it doing nothing", T*(14.57-14.19)/(((.136*.047**3+.104*.05**3)/12)/.025), 355); row("upper hook, finger root", T*.0475/(.24*.04**2/6), 355); row("hook tenon, shear", math.hypot(T, V)/(.05*.05), 200); row("wedge, shear across two faces", T/(2*.02*.05), 200)
    row("eye wall at the bush, pull", F/(2*.018*.20), 355); print(*([f"TOO MUCH: {n}" for n in bad] or ["Strength: all within what the steel may bear."]), sep="\n"); return bad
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
