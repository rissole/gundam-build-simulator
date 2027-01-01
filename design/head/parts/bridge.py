#!/usr/bin/env python3
"""The head's bridge: the drawer that carries both cameras and the range finder. It slides into the open face, floats on rubber, plugs itself in and locks. Page: bridge.md.
Run: see kit.py. `more` holds the bridge's own checks (the whole way in, latch, rear plug, plugs from below, the face swinging). Robot axes, metres; the right side is drawn, `mirror` gives the left."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit
from kit import Page, Piece, Sub, Shape, Placed, bar, box, prism, rod, turned
X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
UP, DOWN = lambda h: (0, 0, h), lambda h: (0, 0, -h)
back = lambda e: tuple(-c for c in e)
# --- what moves in the game, t from 0 to 1 ---------------------------------------------------------------------------
FAR, OUT = .75, .28                                       # metres in front of home: held before the open face; drawn out like a drawer, keepers bearing it
def SLIDE(t): return (0, FAR*(1-t), 0)                     # the whole bridge going in; 1 is home
OUT_T = 1-OUT/FAR                                         # SLIDE(OUT_T): let go, plug the three leads in from below
def PLUG(t): return (0, 0, -.060*(1-t))                    # a right-angle plug going up into its socket
THROW, ARM = .0095, .0135                                 # the latch bolt's travel; from the wing's shaft to the pin that draws the bolt
SWING = math.degrees(math.asin(THROW/2/ARM))
def LATCH(t): return THROW*t                              # the bolt drawn in towards the middle: 0 caught, 1 free
def WING(t): return math.degrees(math.asin((THROW/2-LATCH(t))/ARM))-SWING     # degrees the wing has turned with it, from level (caught); minus: its outer end is down, on both sides
def latch_at(y):
    """0..1: how far the rail's edge holds the bolt in with the bridge y in front of home. It snaps out over the last 0.5 mm."""
    if y > .42-BY+.007: return 0                          # still in front of the rail
    if y > .42-BY-.007: return min(1, (.42-BY+.007-y)/.0085)          # the bevel climbs on to the edge
    return 1 if y > .0005 else 0
# --- places ----------------------------------------------------------------------------------------------------------
TOP, DK, RT = 16.204, 16.200, 16.140                      # the plate's top, its sheet's underside, the frame's rails
AX, AY, FY = .30, .41, .55                                # cameras' axis; range finder's socket
RX = .607                                                 # rubber mounts, on the runner's middle
MY = (.045, .470)                                         # their places front to back
R0, R1, RZ = .006, .500, 16.161                           # the runner's ends and its top
BY, BZ, SX, SZ = .400, 16.1525, .572, 16.166              # latch: bolt's place and height, the wing's shaft
LZ = 16.156                                               # the leads' height under the plate
PN, PX = 16.170, .0435                                    # rear plug: middle, guide pins (wiring.py)
KY = (-.006, .090, .185, .280, .365)                      # keeper screws, on X 0.654
def front(x): return min(.62, .693-.300*abs(x))           # the plate's front edge: 0.062 behind the shut face
# --- what the frame's two rails need -----------------------------------------------------------------------------------
TAPS = [((s*.654, y, 16.165), Z, "M6", .018) for s in (1, -1) for y in KY]
HOLES = [("window right through the rail's edge, for the latch", (s*.648, s*.660), (.3915, .4085), (16.1470, 16.1585)) for s in (1, -1)]
def drilled(s, holes): return Shape(s.lo, s.hi, lambda p: min(s.depth(p), *[-h.depth(p) for h in holes]), s.faces)
def rails():
    """Stand-ins for the frame's rails: a bar with the edge outside it, with the holes above."""
    out = []
    for s in (1, -1):
        cut = [rod((x, y, z+.001), DOWN(1), d+.001, int(m[1:])/2000, m=12) for (x, y, z), _, m, d in TAPS if x*s > 0]+[box(min(a), max(a), *b, *c) for _, a, b, c in HOLES if a[0]*s > 0]
        a = lambda u, v: sorted((s*u, s*v)); out += [drilled(box(*a(.585, .6479), -.02, .42, 16.115, RT), cut), drilled(box(*a(.648, .660), -.02, .42, 16.115, 16.165), cut)]
    return out
RAILS = rails()
P, FITS = [], []
def add(*a, **k): P.append(Piece(*a, **k)); return P[-1]
def screw(pn, name, page, pts, d, r, h, n, dia, hosts, job, way=None, **k):
    """Screws with the underside of their heads at pts, going in along d; cuts their holes in the hosts."""
    for g in hosts: g.cut += [rod(tuple(a-.0006*b for a, b in zip(p, d)), d, n+.002, dia/2+.0001, m=12) for p in pts]
    return add(pn, name, page, [rod(pts[0], back(d), h, r, m=12), rod(pts[0], d, n, dia/2, m=12)], job, "thread", "its thread, turned in by hand", way=[way or tuple(-(n+.03)*c for c in d)], at=[tuple(a-b for a, b in zip(p, pts[0])) for p in pts], carry="pocket", tool="torque wrench", mat="steel", **k)
def sideways(pts): return [(x, y, z) for x, y, z in pts]+[(-x, y, z) for x, y, z in pts]
# ==== 2 ribs: the sheet is upside down on the bench ====================================================================
slot = lambda a, c: bar((c[0], c[1], 16.19), (c[0]+.044*math.cos(math.radians(a)), c[1]+.044*math.sin(math.radians(a)), 16.19), .014, .04, Z)
def bayonet(c): return [rod((*c, 16.17), Z, .04, .035, m=32)]+[slot(a, c) for a in (90, 210, 330)]+[rod((c[0], c[1]-.052, 16.17), Z, .04, .0042, m=16)]
EYES = [(AX, AY), (-AX, AY)]
RIV = [(x, y) for y in (.497, .3265) for x in (.195, .430, .560, -.195, -.430, -.560)]
deck = add("HD-701", "Plate", "ribs", [prism([(-.635, .02), (.635, .02), (.635, front(.635)), (.2433, .62), (-.2433, .62), (-.635, front(.635))], "z", DK, TOP)]+[box(*sorted((s*.066, s*.50)), .02, .023, 16.178, DK+.0005) for s in (1, -1)],
    "carries the cameras and the range finder", "ribs riveted under it", "the bench, face down", mat="frame", made="aluminium sheet 4 mm, rear edge bent down", carry="two-hand", apart=(0, 0, .30),
    cut=[h for c in EYES for h in bayonet(c)]+[rod((0, FY, 16.17), Z, .05, .018, m=24)]+[box(*sorted((s*.12, s*.49)), .075, .290, 16.19, 16.21) for s in (1, -1)]+[rod((x, y, 16.19), Z, .03, .00255, m=12) for x, y in RIV])
NOTCH = [box(-.022, .022, .3, .52, 16.13, 16.166)]+[box(*sorted((s*(SX-.0065), s*(SX+.0065))), .3, .52, 16.13, 16.1725) for s in (1, -1)]
rib = add("HD-702", "Bridge rib", "ribs", [box(-.580, .580, .4865, .4895, 16.144, DK)]+[box(*sorted((s*.095, s*.580)), .4890, .505, 16.197, DK) for s in (1, -1)], "keeps the thin plate stiff between the runners", "six rivets through its flange", "your other hand holds it on the plate",
    way=[DOWN(.12)], cut=NOTCH+[rod((x, y, 16.19), Z, .03, .00255, m=12) for x, y in RIV[:6]], mat="dark", made="aluminium angle 3 mm", apart=(0, 0, .16), around=(2, (0, .41175, 0), Z))
add("R-5012", "Rivet 5 x 12, flat head", "ribs", [rod((*RIV[0], 16.1955), Z, TOP-.0015-16.1955, .0025, m=12), rod((*RIV[0], TOP-.002), Z, .002, .0025, r2=.0040, m=12), rod((*RIV[0], 16.1935), Z, .0034, .0040, m=12)], "ties rib to plate", "squeezed by the rivet gun", "its hole", way=[UP(.05)], at=[(x-RIV[0][0], y-RIV[0][1], 0) for x, y in RIV], carry="pocket", tool="rivet gun", mat="steel", made="aluminium", apart=(0, 0, .40))
deck.cut += [rod((x, y, TOP-.0022), Z, .0025, .0025, r2=.0043, m=12) for x, y in RIV]; FITS.append(("R-5012", "HD-702", "the rivet's tail is squeezed on the flange"))
# ==== 3 foot pads and handles ==========================================================================================
pad = add("HD-703", "Camera pad", "pads", [box(AX-.072, AX+.072, .3372, .4863, 16.192, DK)]+[box(AX-.072, AX+.072, *y, 16.176, 16.1925) for y in ((.3372, .3492), (.4745, .4863))], "makes the plate 12 mm thick where a camera locks on", "four screws through the ribs into its thick edges", "it lies on the plate between the ribs",
    way=[DOWN(.12)], cut=bayonet((AX, AY)), at=[(0, 0, 0), (-2*AX, 0, 0)], mat="frame", made="aluminium, milled", apart=(0, 0, .02))
seat = add("HD-704", "Range finder pad", "pads", [box(-.086, .086, .4897, .618, 16.192, DK), box(-.086, .086, .4897, .5015, 16.176, 16.1925)], "makes the plate 12 mm thick under the range finder, with its four threads", "two screws through the front rib", "it lies on the plate at the rib", way=[DOWN(.12)], mat="frame", made="aluminium, milled", apart=(0, .06, .02),
    cut=[rod((0, FY, 16.17), Z, .05, .018, m=24)])
FOUR = [(s*.050, y) for s in (1, -1) for y in (.515, .590)]
for x, y in FOUR: seat.cut.append(rod((x, y, 16.17), Z, .05, .004, m=12)); deck.cut.append(rod((x, y, 16.17), Z, .05, .0045, m=12))
PZ = 16.184
screw("H-06010@front", "Cap screw M6 x 10", "pads", [(x, .4895, PZ) for x in (.245, .355, -.245, -.355)], back(Y), .005, .006, .010, .006, [rib, pad], "ties pad to rib", apart=(0, .10, .02))
rib.cut += [rod((x, .48, PZ), Y, .02, .0033, m=12) for x in (.045, -.045, .245, .355, -.245, -.355)]
screw("H-06010@seat", "Cap screw M6 x 10", "pads", [(x, .4865, PZ) for x in (.045, -.045)], Y, .005, .006, .010, .006, [seat], "ties pad to rib", apart=(0, -.05, .02), label=False)
screw("H-06010@rear", "Cap screw M6 x 10", "pads", [(x, .3340, PZ) for x in (.245, .355, -.245, -.355)], Y, .005, .006, .010, .006, [pad], "ties pad to rib", apart=(0, -.10, .02), label=False)
HX, HY, HZ = .520, (.300, .460), 16.436
handle = add("HD-705", "Handle", "pads", [rod((HX, y, TOP), Z, HZ-TOP, .010, m=16) for y in HY]+[rod((HX, y, TOP), Z, .006, .016, m=20) for y in HY]+[rod((HX, HY[0]-.0095, HZ), Y, HY[1]-HY[0]+.019, .010, m=16)], "you lift the whole bridge by the two of them, and push it home", "two screws from below into its feet", "your other hand",
    way=[UP(.20)], mirror="x", mat="yellow", made="steel tube 20 mm, feet with thread", cut=[rod((HX, y, TOP-.01), Z, .032, .005, m=12) for y in HY], apart=(0, 0, .42))
add("W-10@handle", "Washer M10", "pads", [rod((HX, HY[0], DK-.002), Z, .002, .0105, .0053, m=16)], "spreads the load under the thin plate", "under the screw's head", "on the screw", way=[DOWN(.06)], at=[(0, y-HY[0], 0) for y in HY], mirror="x", carry="pocket", mat="steel", apart=(0, 0, .06), label=False)
screw("H-10025@handle", "Cap screw M10 x 25", "pads", sideways([(HX, y, DK-.002) for y in HY]), Z, .008, .010, .025, .010, [deck], "holds the handle", apart=(0, 0, .02))
# ==== 4 runners ========================================================================================================
runner = add("HD-706", "Runner", "runners", [box(.590, .646, R0, R1, 16.145, RZ), box(.590, .627, .352, .438, RZ-.0005, 16.1725)], "slides on the rail and carries the plate", "its hollow side stays under the keeper", "the bench", mirror="x", mat="dark", made="aluminium, milled", carry="hand", apart=(.06, 0, -.16),
    cut=[box(.58, .65, .3925, .4075, 16.1475, 16.1575)])
STUDS = lambda y: [(x, y+d) for x, d in ((.604, .012), (.632, .048))]
SH = (.012, .200, .325)
add("HD-707", "Shoe", "runners", [box(.592, .644, SH[0], SH[0]+.060, RT, 16.145)]+[rod((*q, 16.1445), Z, .0085, .004, m=14) for q in STUDS(SH[0])], "slides on the rail, no grease", "two studs pressed into the runner", "the press fit", way=[DOWN(.05)], at=[(0, y-SH[0], 0) for y in SH], mirror="x", mat="brass", made="bronze-filled plastic", carry="pocket", tool="mallet", apart=(.06, 0, -.25))
add("HD-708", "Top shoe", "runners", [box(.632, .645, .012, .072, RZ, 16.1645)]+[rod((.6385, y, 16.1525), Z, .009, .0025, m=12) for y in (.024, .060)], "runs under the keeper, so a drawn-out bridge can't tip", "two studs pressed into the runner", "the press fit", way=[UP(.05)], mirror="x", mat="brass", made="bronze-filled plastic", carry="pocket", tool="mallet", apart=(.06, 0, -.10))
runner.cut += [rod((*q, 16.14), Z, .0136, .004, m=14) for y in SH for q in STUDS(y)]+[rod((.6385, y, 16.152), Z, .02, .0025, m=12) for y in (.024, .060)]
# ==== 5 latches ========================================================================================================
house = add("HD-709", "Latch housing", "latch", [box(.532, .5898, .372, .428, 16.1432, 16.183)], "guides bolt and shaft", "two long screws into the runner", "your other hand", way=[(-.10, 0, 0)], mirror="x", mat="frame", made="aluminium, milled", carry="pocket", apart=(-.05, 0, -.10),
    cut=[box(.5555, .60, .3926, .4074, 16.1478, 16.1572), rod((.5355, BY, BZ), X, .03, .0045, m=16), rod((SX, .383, SZ), Y, .03, .0042, m=16), box(.546, .590, .4070, .43, 16.1435, 16.1722), box(.5555, .590, .392, .4082, 16.1475, 16.1560)])
add("HD-711", "Bridge latch spring", "latch", [rod((.5358+.0044*i, BY, BZ), X, .0022, .0038, .0026, m=14) for i in range(5)]+[rod((.5358, BY+.0032, BZ), X, .0225, .0006, m=6)], "pushes the bolt out", "shut in behind the bolt", "its bore", way=[(.12, 0, 0)], mirror="x", mat="steel", made="spring steel", carry="pocket", apart=(0, 0, -.02), label=True)
bolt = add("HD-710", "Latch bolt", "latch", [prism([(.5555, .3930), (.6480, .3930), (.6570, .4020), (.6570, .4070), (.5555, .4070)], "z", 16.1480, 16.1570)], "its bevel rides over the rail's edge and it snaps into the window", "the wing's pin stands in its slot", "the housing's bore", way=[(.09, 0, 0)], mirror="x", mat="steel", made="steel, hardened", carry="pocket", apart=(.05, 0, -.02),
    cut=[box(SX+THROW/2-.0022, SX+THROW/2+.0022, .38, .42, 16.140, 16.17), rod((.5545, BY, BZ), X, .0045, .0042, m=16)])
th = math.radians(SWING); pinx, pinz = SX+ARM*math.sin(th), SZ-ARM*math.cos(th)
# The offset arm and its pin holes have a definite hand.
kit.HANDED_ALSO.add("HD-712")
wingshaft = add("HD-712", "Wing shaft", "latch", [rod((SX, .3835, SZ), Y, .1375, .004, m=16), bar((SX-.0012, .4102, SZ+.003), (pinx, .4102, pinz-.0005), .0054, .0085, Y), rod((pinx, .3935, pinz), Y, .0145, .0020, m=12)], "its pin draws the bolt when you turn the wing, and turns the wing when the bolt snaps", "runs in housing and cover", "its bore", way=[(0, .10, 0)], mirror="x", mat="steel", carry="pocket", apart=(0, .06, 0))
wingshaft.add[1] = bar((SX, .4102, SZ), (pinx, .4102, pinz), .0085, .0054, Y)
cover = add("HD-713", "Latch cover", "latch", [box(.532, .5898, .4282, .4312, 16.1432, 16.183)], "keeps the shaft in", "the housing's two screws' neighbours: two short screws", "the shaft goes through it", way=[(0, .10, 0)], mirror="x", mat="dark", made="aluminium 3 mm", carry="pocket", cut=[rod((SX, .42, SZ), Y, .02, .0042, m=16)], apart=(0, .10, 0))
cover.joint = "two low screws into the housing"
house.cut.append(rod((SX, .383, SZ), Y, .05, .0042, m=16))
screw("L-06012@cover", "Cap screw M6 x 12, low head", "latch", sideways([(.5395, .4312, z) for z in (16.1595, 16.1765)]), back(Y), .0048, .0042, .012, .006, [house, cover], "holds the cover", apart=(0, .14, 0))
screw("H-06070", "Cap screw M6 x 70", "latch", [(.532, y, 16.1515) for y in (.379, .4195)], X, .005, .006, .070, .006, [house, runner], "holds the housing on the runner", mirror="x", apart=(-.09, 0, -.12))
wing = add("HD-714", "Wing", "latch", [rod((SX, .5035, SZ), Y, .0155, .0085, m=20), box(SX-.026, SX+.026, .5060, .5165, SZ-.0045, SZ+.0045)], "you see by it that the latch has caught: level. Turn it to let go", "cross pin through the shaft", "the shaft", way=[(0, .06, 0)], mirror="x", mat="yellow", made="aluminium, yellow", carry="pocket", apart=(0, .14, 0), cut=[rod((SX, .50, SZ), Y, .03, .004, m=16)])
add("P-3016", "Spring pin 3 x 16", "latch", [rod((SX, .5113, SZ-.008), Z, .016, .0015, m=10)], "ties wing to shaft", "pressed through both", "the press fit", way=[UP(.04)], mirror="x", mat="steel", made="spring steel", carry="pocket", tool="mallet", apart=(0, .14, .06))
for g in (wing, wingshaft): g.cut.append(rod((SX, .5113, SZ-.012), Z, .024, .0015, m=10))
# ==== 6 rubber mounts ==================================================================================================
AT = [(0, y-MY[0], 0) for y in MY]
def mount(pn, name, shapes, job, joint, holds, h, a, **k): return add(pn, name, "mounts", shapes, job, joint, holds, way=[UP(h)], at=AT, mirror="x", carry="pocket", apart=(.06, 0, a), **k)
U = lambda z0, z1, r, r0=0: rod((RX, MY[0], z0), Z, z1-z0, r, r0, m=24)
mount("HD-715@low", "Cup", [U(RZ, RZ+.0015, .0195, .0053), U(RZ+.001, RZ+.008, .0195, .0180)], "holds the rubber's foot in place", "the mount's bolt goes through it", "the bolt hole", .10, -.02, mat="steel", made="steel, pressed")
mount("HD-716", "Tall rubber", [U(RZ+.0015, DK, .0175, .0080)], "the plate floats on it, so the pictures don't shake", "squeezed by the bolt", "it sits in the cup", .12, .03, mat="rubber", made="rubber")
mount("HD-717", "Bush", [U(RZ+.0015, 16.2130, .0080, .0052)], "stops the bolt from crushing the rubber", "clamped between the two cups", "the rubber's hole", .14, .10, mat="steel")
mount("HD-718", "Flat rubber", [U(TOP, 16.2130, .0175, .0080), U(DK, TOP+.0005, .0123, .0080)], "holds the plate down softly; its neck keeps metal off metal", "squeezed by the bolt", "its neck in the plate's hole", .16, .42, mat="rubber", made="rubber")
P.append(Piece("HD-715@top", "Cup", "mounts", [U(16.2130, 16.2145, .0195, .0053), U(16.2065, 16.2135, .0195, .0180)], "a stop: the plate can rise 2 mm, not jump off", "the bolt", "it sits on the bush", way=[UP(.17)], at=AT, mirror="x", mat="steel", made="steel, pressed", carry="pocket", apart=(.06, 0, .47), label=False))
screw("H-10065", "Cap screw M10 x 65", "mounts", sideways([(RX, y, 16.2145) for y in MY]), DOWN(1), .008, .010, .065, .010, [runner], "holds cups, rubbers, plate and runner together", apart=(0, 0, .56))
runner.cut += [rod((RX, y, 16.144), Z, .03, .005, m=12) for y in MY]
deck.cut += [rod((s*RX, y, 16.19), Z, .03, .0125, m=20) for s in (1, -1) for y in MY]
# ==== 7 rear plug ======================================================================================================
PINS = [(-.030+.015*i, PN+s*.006) for i in range(5) for s in (1, -1)]
body = add("HD-719", "Rear plug", "plug", [box(-.055, .055, .0108, .044, 16.151, 16.189)]+[box(*sorted((s*.054, s*.100)), .0235, .035, 16.1780, 16.1975) for s in (1, -1)], "joins all three cables to the signal box in one push", "two screws into the plate's rear edge", "your other hand", way=[(0, .06, -.04), (0, 0, -.04)], mat="ivory", made="hard plastic", apart=(0, -.04, -.10), carry="hand",
    cut=[rod((x, .009, z), Y, .022, .0011, m=8) for x, z in PINS]+[rod((x, .0300, z), Y, .02, .0018, m=8) for x, z in PINS]+[rod((s*PX, .0100, PN), Y, .030, .0060, m=20) for s in (1, -1)])
add("HD-720", "Guide bush", "plug", [rod((PX, .0112, PN), Y, .0278, .0059, .00425, m=20)], "its wide mouth finds the signal box's guide pin before any contact touches", "pressed in", "the press fit", way=[(0, -.05, 0)], mirror="x", mat="brass", made="bronze", carry="pocket", tool="mallet", apart=(0, -.12, -.10), cut=[rod((PX, .0105, PN), Y, .0045, .0056, r2=.0040, m=20)])
add("HD-721", "Contact pin", "plug", [rod((PINS[0][0], -.0070, PINS[0][1]), Y, .0375, .0010, m=8), rod((PINS[0][0], .0302, PINS[0][1]), Y, .0135, .0017, m=8)], "carries one line", "pressed on its wire, shut in by the cap", "its hole", way=[(0, .06, 0)], at=[(x-PINS[0][0], 0, z-PINS[0][1]) for x, z in PINS], carry="pocket", tool="press-on pliers", mat="copper", made="copper, gilded", apart=(0, .08, -.10))
LO = .013
lead_side = lambda s: kit.pipe([(s*(AX-.022), AY, LZ), (s*.050, AY, LZ), (s*.028, .400, LZ), (s*LO, .375, LZ), (s*LO, .0560, LZ)], .0038, m=10)
lead_mid = kit.pipe([(0, FY-.022, LZ), (0, .0560, LZ)], .0038, m=10)
cap = add("HD-722", "Plug cap", "plug", [box(-.055, .055, .0442, .0560, 16.151, 16.189)]+[box(-.018, .018, .0555, .0640, 16.1515, 16.153)], "shuts the pins in and holds the cables' jackets", "four snap noses into the plug", "the cables", way=[(0, .05, 0)], mat="dark", made="hard plastic", carry="pocket", apart=(0, .14, -.10), cut=[box(-.036, .036, .040, .0500, 16.160, 16.180)])
comb = add("HD-728", "Bridge cable clip", "plug", [rod((0, .13, DK-.0005), Z, .0040, .0040, m=12), box(-.021, .021, .125, .135, 16.151, DK)], "holds one, two or three cables up under the plate", "its split stud snaps into the plate", "the stud", way=[DOWN(.05)], at=[(0, 0, 0), (0, .13, 0)], mat="ivory", made="plastic", carry="pocket", apart=(0, 0, -.04),
    cut=[rod((x, .12, LZ), Y, .02, .0039, m=12) for x in (-LO, 0, LO)]+[box(x-.0030, x+.0030, .12, .14, 16.14, LZ) for x in (-LO, 0, LO)])
z_ = comb.placed[0]; comb.placed += [z_.moved(turned((0, .13, 0), Z, 90, (sx*.150, AY-.13, 0))) for sx in (1, -1)]      # the same clip, turned: a camera's lead lies in its middle slot
deck.cut += [rod((x, y, 16.19), Z, .03, .0040, m=12) for x, y in ((0, .13), (0, .26), (.150, AY), (-.150, AY))]
add("HD-723@right", "Camera cable", "plug", lead_side(1), "power out, picture back", "the pins pressed on to its wires", "the bench", mat="rubber", made="copper in rubber", carry="pocket", way=[DOWN(.05)], apart=(0, .20, -.16))
add("HD-723@left", "Camera cable", "plug", lead_side(-1), "power out, picture back", "the pins pressed on to its wires", "the bench", mat="rubber", made="copper in rubber", carry="pocket", way=[DOWN(.05)], apart=(0, .20, -.16), label=False)
add("HD-724", "Range finder cable", "plug", lead_mid, "power out, distance back", "the pins pressed on to its wires", "the bench", mat="rubber", made="copper in rubber", carry="pocket", way=[DOWN(.05)], apart=(0, .24, -.16))
screw("L-06012@plug", "Cap screw M6 x 12, low head", "plug", [(s*.085, .0200, 16.1878) for s in (1, -1)], Y, .0048, .0042, .012, .006, [deck, body], "holds the plug under the plate", way=(0, -.045, 0), apart=(0, -.12, .04), label=False)
# ==== 8 right-angle plugs =====================================================================================
def three(pn, name, shapes, job, joint, holds, way, apart, cut=(), **k):
    """The same piece on all three leads."""
    q = add(pn, name, "angle", shapes, job, joint, holds, way=[way], cut=cut, carry="pocket", apart=apart, **k); one = q.placed[0]
    q.placed = [one.moved(turned((0, FY, 0), Z, a, (c[0], c[1]-FY, 0))) for c, a in (((0, FY), 0), ((AX, AY), -90), ((-AX, AY), 90))]; return q
V = lambda z0, z1, r, r0=0: rod((0, FY, z0), Z, z1-z0, r, r0, m=24)
three("HD-725", "Angle plug shell", [V(16.1450, 16.1785, .0148), box(-.0075, .0075, FY-.030, FY-.010, 16.1485, 16.1635)], "turns the cable round the corner in 36 mm of height", "a ring snap on the insert", "it is threaded on the cable", (0, .06, 0), (0, 0, -.22), cut=[V(16.1492, 16.18, .0122), rod((0, FY-.035, LZ), Y, .035, .0039, m=12)], mat="yellow", made="hard plastic, yellow")
three("HD-726", "Angle plug insert", [V(16.1530, 16.1784, .0120), V(16.178, 16.1890, .0080)], "stands up in the socket", "snaps into the shell", "the shell", (0, 0, .06), (0, 0, -.16), cut=[box(-.006, .006, FY-.0125, FY+.004, 16.15, 16.162)], mat="copper", made="plastic, contacts inside", ready="contacts gilded and moulded in")
FITS += [("HD-725", "HD-723", "grips the cable"), ("HD-725", "HD-724", "grips the cable"), ("HD-726", "HD-724", "wires inside"), ("HD-726", "HD-723", "wires inside")]
FITS = [(a, b, w) for a, b, w in FITS if b != "HD-723"]+[(a, b+s, w) for a, b, w in FITS if b == "HD-723" for s in ("@right", "@left")]
# ==== 9 the range finder's four screws: range.py leaves them to us; its mast is laid down first =======================
FOOT_Z = 16.211                                           # floor of the counterbores in the range finder's foot (range.py)
screw("L-08020@finder", "Cap screw M8 x 20, low head", "finder", [(x, y, FOOT_Z) for x, y in FOUR], DOWN(1), .0065, .0044, .020, .008, [], "holds the range finder's foot; fitted with its mast lying back", apart=(0, 0, .50))
# ==== 1 keepers and stops, on the frame's rails =========================================================================
keeper = add("HD-727", "Keeper", "keepers", [box(.631, .660, -.020, .4195, 16.165, 16.173), box(.600, .6475, -.020, -.012, 16.1405, 16.173)], "holds the runner down, so a drawn-out bridge can't tip; its bent end is the stop", "five screws into the rail's edge", "it lies on the rail's edge", way=[UP(.15)], mirror="x", mat="steel", apart=(.08, 0, -.16))
add("HD-729", "Rubber stop", "keepers", [rod((.618, -.0120, 16.152), Y, .0178, .0080, m=20), rod((.618, -.0200, 16.152), Y, .0085, .0035, m=14)], "a soft end to the push", "its stem pulled through the keeper's hole", "its stem", way=[(0, .06, 0)], mirror="x", carry="pocket", mat="rubber", made="rubber", apart=(.08, .06, -.16))
keeper.cut.append(rod((.618, -.03, 16.152), Y, .03, .0035, m=14))
screw("L-06020@keeper", "Cap screw M6 x 20, low head", "keepers", sideways([(.654, y, 16.1688) for y in KY]), DOWN(1), .0048, .0042, .020, .006, [keeper], "holds the keeper", apart=(0, 0, -.08))
keeper.cut += [rod((.654, y, 16.1687), Z, .01, .0053, m=14) for y in KY]
pages = [
 Page("keepers", "Keepers", "screws", "stand", "Screw the keepers to the rails.", "Two bright strips over the rails"),
 Page("ribs", "Ribs", "rivet gun", "bench", "Rivet the ribs to the plate.", "Twelve rivets; the floppy sheet is stiff", waits=[]),
 Page("pads", "Camera pads and handles", "bolts", "bench", "Fit the camera pads and handles.", "Three thick seats; you can lift it by two handles"),
 Page("runners", "Runners", "press", "bench", "Press the shoes into the runners.", "Two runners that glide on the bench", waits=[]),
 Page("latch", "Latches", "push in, then snap", "bench", "Build both latches.", "Push the bolt: the yellow wing tilts, then snaps back level"),
 Page("mounts", "Rubber mounts", "stack, then bolt", "bench", "Set the plate on its rubber mounts.", "Press the plate: it gives and comes back", waits=["pads", "latch"]),
 Page("plug", "Rear plug", "press on", "bench", "Build the rear plug.", "Ten bright pins between two bronze mouths", waits=["pads"]),
 Page("angle", "Cables", "snap", "bench", "Put the plugs on the cables.", "Three black cables side by side, three yellow plugs"),
 Page("eyes", "Eyes on the bridge", "drop in and turn", "bench", "Lower both eyes onto the bridge and turn them to lock.", "Each camera turns 30 degrees and its yellow pin drops", kind="move", extra=40, waits=["mounts", "angle"]),
 Page("finder", "Range finder on the bridge", "lay down, then bolts", "bench", "Set the range finder on its pad. Pull the yellow knob, fold the mast down, then drive the four screws.", "The mast lies flat between the two eyes", extra=30, waits=["mounts", "angle"]),
 Page("lift", "Into the rails", "both hands", "stand", "Set the bridge in its rails.", "You let go and it stays, drawn out", kind="move", extra=30, waits=["eyes", "finder", "keepers"]),
 Page("leads", "Three plugs", "plug in", "stand", "Push the three plugs in from below.", "Three clicks; the cables hang in their clips", kind="move", extra=20),
 Page("home", "Bridge home", "push", "stand", "Push the bridge home.", "The wings tilt, both snap level; the plug has gone in by itself", kind="test", extra=15)]
FRAMED = {p.pn for p in P if p.page == "keepers"}
UNDER = ("HD-715@low", "HD-716")                           # stand on the runners before the plate comes down
LOADS = [("plate", "mounts", [q for p in P if p.page not in ("runners", "latch", "keepers") and p.pn not in UNDER for q in p.placed], [(0, 0, .15), (0, 0, 0)]), ("runners", "mounts", [q for p in P if p.page in ("runners", "latch") or p.pn in UNDER for q in p.placed], [(0, 0, 0)]), ("keepers, on the stand", "lift", [q for p in P if p.page == "keepers" for q in p.placed], [(0, 0, 0)])]
key = lambda *n: {p.pn for p in P if kit.short(p.pn) in n}
pl = lambda pns: [q for p in P if p.pn in pns for q in p.placed]
# borne: the keeper lies on the frame's rail, a neighbour the kit doesn't count
SUB = Sub("bridge", "Bridge", (701, 729), (-.662, .662, -.021, .62, 16.1395, 16.462), pages, P, fits=FITS, fixed=RAILS, loads=LOADS, borne=("HD-727",), view=(28, 26), down={"bench": (0, 0, -1)})
CAMS, CAM_AT = 10., [(s*.30, .39, 16.34) for s in (1, -1)]     # kg (camera.md), and about where its weight lies
def finder():
    """The real range finder with its mast lying back, without its soft leads. range.py is named like Python's own range, so it is loaded by its path."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("range_finder", os.path.join(os.path.dirname(os.path.abspath(__file__)), "range.py")); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    T = turned(*m.HINGE, m.SWING(0)); return [q.moved(T) if p.pn in m.SWINGS else q for p in m.P if p.pn not in ("HD-663", "HD-665") for q in p.placed]
def wingturn(s, t):
    """The wing and its shaft at LATCH(t), as a move; s: 1 right, -1 left."""
    return turned((s*SX, 0, SZ), Y, -s*WING(t))
def riding(d):
    """The bridge's pieces d in front of home, latch bolts and wings where the rail's edge puts them."""
    t = latch_at(d); out = []
    for p in P:
        if p.pn in FRAMED: continue
        for q in p.placed:
            s = 1 if (q.lo[0]+q.hi[0]) > 0 else -1
            if p.pn == "HD-710": q = q.moved((-s*LATCH(t), 0, 0))
            elif p.pn in ("HD-712", "HD-714", "P-3016"): q = q.moved(wingturn(s, t))
            out.append(q)
    return out
def more():
    """The bridge's own checks; returns what fails."""
    import bowl, camera, crest, face, guards, wiring
    from whole import opened
    bad = []; wall = kit._Wall; frame = [wall(r, f"rail {i+1}") for i, r in enumerate(RAILS)]+pl(FRAMED)
    armour = [q for m in (guards, bowl, crest) for p in m.pieces for q in p.placed]; shut = [q for p in opened(face.OPEN) for q in p.placed]
    nose = [q for p in wiring.P for q in p.placed if q.hi[1] > -.13 and abs(q.lo[0]+q.hi[0]) < .3 and q.lo[2] > 16.13 and q.hi[2] < 16.45 and p.pn != "HD-775"]
    blocks = [wall(box(s*.30-.17, s*.30+.17, .20, .575, TOP, 16.462), "camera's room") for s in (1, -1)]; RF = finder()
    # 1 nothing of ours stands in the riders' rooms
    bad += [f"{q.key} stands in the {b.key}" for q in riding(0) for b in blocks if kit.meet(q, b)]+[f"{q.key} cuts the lying range finder's {b.key}" for q in riding(0) for b in RF if q.key not in ("HD-725", "HD-726") and kit.meet(q, b)]
    # 2 the whole way in
    way = [FAR-.03*i for i in range(15)]+[.30-.01*i for i in range(25)]+[.05-.0025*i for i in range(21)]; hit = set()
    for d in way:
        for q in riding(d)+blocks+RF:
            for b in frame+armour+shut+nose:
                if (q.key, b.key) not in hit and kit.meet(q, b, (0, d, 0), 250): hit.add((q.key, b.key)); bad.append(f"{d:.4f} before home {q.key} hits {b.key}")
    print(f"  way in: {len(way)} places against {len(frame+armour+shut+nose)} pieces of rails, armour, open face and signal box")
    # 3 the latch: caught at home, free with the wing turned, the wing's pin always in the bolt's slot
    B = [q for q in pl({"HD-710"})]; mv = lambda q, t, d: (-math.copysign(LATCH(t), q.lo[0]), d, 0)
    for q in B:
        if not any(kit.meet(q, b, mv(q, 0, .004)) for b in frame[:4]): bad.append("the latch doesn't hold")
        if any(kit.meet(q, b, mv(q, 1, d/1000)) for b in frame[:4] for d in range(0, 40, 2)): bad.append("the drawn latch doesn't let go")
    for i in range(21):
        a = math.radians(WING(i/20)+SWING); x, z = SX+ARM*math.sin(a), SZ-ARM*math.cos(a)
        if abs(x-(SX+THROW/2-LATCH(i/20))) > .0002 or not 16.1480 < z-.002 < z+.002 < 16.1572: bad.append(f"the wing's pin leaves its slot at {i*5}%")
        moved = {id(q): q for q in riding(0)}
        for q in pl({"HD-712", "HD-714", "P-3016"}):
            s = 1 if q.lo[0] > 0 else -1; g = q.moved(wingturn(s, i/20))
            for b in pl({p.pn for p in P}-{"HD-710", "HD-712", "HD-714", "P-3016", "HD-711"}):
                if (q.key, b.key) not in hit and kit.meet(g, b): hit.add((q.key, b.key)); bad.append(f"the wing's {q.key} runs into {b.key} at {i*5}%")
    tip = lambda q, t: wingturn(1, t); p = Placed(next(p for p in P if p.pn == "HD-712"), (0, 0, 0)).moved(wingturn(1, 1))
    if p.depth((SX-THROW/2, .400, SZ-ARM*math.cos(math.radians(SWING)))) <= 0: bad.append("the wing turns the wrong way for its bolt")
    # 4 rear plug: guide pins first, then contacts, each in its hole
    pin = .035-.0112; first = .010+.0070; print(f"  rear plug: guide pins enter {pin*1000:.0f} mm before home, contacts {first*1000:.0f} mm")
    if pin < first+.004: bad.append("contacts touch before the guide pins lead")
    for s, z in wiring.BRIDGE["guide pins, 8 mm, 25 mm proud"]:
        if not any(abs(math.copysign(PX, s)-s) < .0003 and abs(z-PN) < .0003 for _ in [0]): bad.append("a guide pin misses its bush")
    if {(round(x, 4), round(z, 4)) for x, z in PINS} != {(round(x, 4), round(z, 4)) for x, z in wiring.BRIDGE["contacts, holes of 2.2 mm, 20 mm deep"]}: bad.append("contacts and holes differ")
    # 5 cameras: down turned 30 to the left, then 30 to the right, pin in its hole; then the plugs from below
    plate = pl({"HD-701", "HD-703"}); foot = [q for p in camera.P if p.page == "foot" for q in p.placed if q.lo[2] < TOP+.012]
    for s in (0, -.60):
        F = [q.moved((s, 0, 0)) for q in foot]
        for i in range(41):
            deg, dz = (30, .10*(1-i/20)) if i <= 20 else (30-1.5*(i-20), 0)
            for q in F:
                if q.key != "HD-602" and (r := [b.key for b in plate if kit.meet(q.moved(turned((AX+s, AY, 0), Z, deg, (0, 0, dz+(.0125 if q.key == "HD-603" else 0)))), b)]): bad.append(f"camera at {deg:.0f} degrees, {dz:.3f} up: {q.key} hits {r}")
        if not any(kit.meet(q, b, (0, 0, .004)) for q in F if q.key == "HD-601" for b in plate): bad.append("the camera's lugs don't lock")
        if not any(kit.meet(q.moved(turned((AX+s, AY, 0), Z, 6)), b) for q in F if q.key == "HD-603" for b in plate): bad.append("the camera's pin doesn't stop it turning")
        if [q.key for q in F for b in plate if kit.meet(q, b)]: bad.append("the locked camera cuts the plate")
        for q in pl({"HD-725", "HD-726"}):
            for i in range(21):
                if any(kit.meet(q, b, PLUG(i/20)) for b in F): bad.append(f"{q.key} hits the camera's foot"); break
    for q in pl({"HD-725", "HD-726"}):
        for i in range(21):
            if (r := [b.key for b in RF if kit.meet(q, b, PLUG(i/20))]): bad.append(f"{q.key} on its way up hits the range finder's {r}"); break
    if not any(kit.meet(q, b, (0, 0, -.004)) for q in pl({"L-08020@finder"}) for b in RF if b.key == "HD-661"): bad.append("the four screws don't hold the range finder's foot")
    for q in pl({"HD-725", "HD-726"}):
        for i in range(21):
            u = PLUG(i/20); r = [b.key for b in frame+armour+shut if kit.meet(q, b, (0, OUT, u[2]))]+[b.key for b in pl({p.pn for p in P if p.page in ("ribs", "pads", "runners", "latch")}) if kit.meet(q, b, u)]
            if r: bad.append(f"plug {q.key} from below hits {r}"); break
        if q.lo[2] < 16.142: bad.append("a plug hangs below Z16.142")
    # 6 the face swings past with 10 mm to spare
    home = [q for q in riding(0)]; reach = max(q.hi[1] for q in home)
    for deg in range(0, face.OPEN+1, 5):
        for p in opened(deg):
            for z in p.placed:
                if z.lo[1] > reach+.02: continue
                for o in ((0, -.0115, 0), (.0115, 0, 0), (-.0115, 0, 0)):
                    for q in home:
                        if (z.key, q.key) not in hit and kit.meet(z, q, o, 250): hit.add((z.key, q.key)); bad.append(f"face {deg} degrees open: {z.key} comes within 10 mm of {q.key}")
    # 7 weight, and what bears it drawn out
    own = [(kit.weight(p, 6000), kit.centre(q)) for p in P if p.pn not in FRAMED for q in p.placed]; all_ = own+[(CAMS, c) for c in CAM_AT]+[(kit.weight(q.piece, 1500), kit.centre(q, 1000)) for q in RF]; m = sum(w for w, _ in all_); c = [sum(w*v[i] for w, v in all_)/m for i in range(3)]
    grip = .42-(SH[0]+OUT); arm = c[1]+OUT-.42; lift = m*9.81*arm/(grip*.5)/2
    print(f"  bridge alone {sum(w for w, _ in own):.0f} kg, loaded {m:.0f} kg, its middle at Y{c[1]:.3f}, Z{c[2]:.3f}; drawn out {OUT*1000:.0f} mm it still has {grip*1000:.0f} mm in the rails, each keeper holds down about {lift:.0f} N")
    if not HY[0] < c[1] < HY[1]: bad.append("lifted by its handles it tips")
    if not MY[0] < c[1] < .42: bad.append("at home its weight isn't over the rails")
    return bad
if __name__ == "__main__":
    if not kit.ONLY:
        wrong = more(); print(*(f"  FAIL {b}" for b in wrong), sep="\n") if wrong else print("  own checks pass")
        if wrong: kit.check(SUB); sys.exit(1)
    kit.main(SUB)
