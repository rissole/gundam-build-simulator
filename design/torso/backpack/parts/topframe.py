#!/usr/bin/env python3
"""A booster top's skeleton: joint flange with its plugs, uprights, ring tank, air duct, fan seat, armour rims, neck. Page: topframe.md.

Booster axes (sideways, forward, up the booster). It lies on its BACK on the rig, so whatever "comes from above" here slides in level from the neck end.
    python3 topframe.py            the kit's check and this file's own (outlines, engine under it, the real fan's two ways in, tank going in)
    python3 topframe.py draw       also the pictures;   strength   prints the hand calculation
"""
import copy, math, os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit
from kit import Page, Piece, Placed, box, hexa, meet, prism, rod, turned
from thrust import plate                                                 # flat plate with a round hole and a sloping edge: the engine's own flange is made with it
O, X, Y, Z = (0, 0, 0), (1, 0, 0), (0, 1, 0), (0, 0, 1)
neg = lambda d: tuple(-v for v in d)
rad = math.radians
up = lambda d: (0, 0, d)
def pol(a, r, z=0): return (r*math.cos(rad(a)), r*math.sin(rad(a)), z)
def post(x, y, a0, a1, r, r0=0, m=16): return rod((x, y, a0), Z, a1-a0, r, r0, m=m)
def bore(p, d, n, r): return rod(tuple(p[i]-.001*d[i] for i in range(3)), d, n+.002, r, m=10)
def cone(a0, a1, z0, z1, ri, ro, step=7.5):
    """Sheet rolled into a cone: from bearing a0 to a1 (less than 180 apart, or a full 360), z0..z1. ri, ro: inner and outer radius as functions of z."""
    k = 1/math.hypot(1, (ro(z1)-ro(z0))/(z1-z0)); full = a1-a0 >= 360; u, v = (-math.sin(rad(a0)), math.cos(rad(a0))), (math.sin(rad(a1)), -math.cos(rad(a1)))
    def depth(p):
        r = math.hypot(p[0], p[1]); d = min(p[2]-z0, z1-p[2], (r-ri(p[2]))*k, (ro(p[2])-r)*k); return d if full else min(d, u[0]*p[0]+u[1]*p[1], v[0]*p[0]+v[1]*p[1])
    n = max(1, round((a1-a0)/step)); A = [a0+(a1-a0)*i/n for i in range(n+1)]; fs = []
    for a, b in zip(A, A[1:]):
        for f, g, y, z in ((ri, ri, z0, z1), (ro, ro, z0, z1), (ri, ro, z0, z0), (ri, ro, z1, z1)): fs.append(("soft", [pol(a, f(y), y), pol(b, f(y), y), pol(b, g(z), z), pol(a, g(z), z)]))
    if not full: fs += [[pol(a, ri(z0), z0), pol(a, ro(z0), z0), pol(a, ro(z1), z1), pol(a, ri(z1), z1)] for a in (a0, a1)]
    return kit._hull([q for f in fs for q in (f[1] if f[0] == "soft" else f)], depth, fs)
def octo(p, q0, q1, c): return [(p, q0+c), (p, q1-c), (p-c, q1), (-p+c, q1), (-p, q1-c), (-p, q0+c), (-p+c, q0), (p-c, q0)]        # edge 0 is +P, 1 its front corner, 2 the front, then round
def band(o, t, i, z0, z1, f0=0, f1=1):
    """Edge i of the octagon o as a bar or sheet t thick, inside it; f0..f1: only that part of it."""
    m = len(o); a, b = o[i], o[(i+1) % m]; k = math.tan(rad(22.5))*t; L = math.dist(a, b); d = ((b[0]-a[0])/L, (b[1]-a[1])/L); n = (-d[1], d[0]); e = lambda f: (a[0]+d[0]*L*f, a[1]+d[1]*L*f)
    p, q = e(f0), e(f1); i0, i1 = (k if f0 == 0 else 0), (k if f1 == 1 else 0)
    return prism([p, q, (q[0]+n[0]*t-d[0]*i1, q[1]+n[1]*t-d[1]*i1), (p[0]+n[0]*t+d[0]*i0, p[1]+n[1]*t+d[1]*i0)], "z", z0, z1)
MX, MY, MZ = ((-1, 0, 0), (0, 1, 0), (0, 0, 1)), ((1, 0, 0), (0, -1, 0), (0, 0, 1)), ((1, 0, 0), (0, 1, 0), (0, 0, -1))
S4, HALF = [(kit.I3, O)], ((-1, 0, 0), (0, -1, 0), (0, 0, 1))
def put(piece, places):
    """Puts a piece at each (rotation, offset): places that no `at`, `mirror` or `around` gives."""
    piece.placed = [Placed(piece, o, R) for R, o in places]; return piece
def times(A, B): return (kit._mm(A[0], B[0]), tuple(p+q for p, q in zip(kit._mv(A[0], B[1]), A[1])))
def grid(T, *Ms):
    for M in Ms: T = T+[times(M, t) for t in T]
    return T
def screw(p, d, n, dia, m=10): return [rod(p, d, n, dia/2, m=m), rod(p, neg(d), dia, dia*.75, m=12)]
P = []
def add(*a, **k): q = Piece(*a, **k); P.append(q); return q
def screws(tag, page, pts, d, dia, n, job, into=None, **k):
    into = P if into is None else into; m = dia/1000; p0 = pts[0]; k = dict(tool="torque wrench", mat="yellow", carry="pocket", way=[tuple(-(n+.03)*v for v in d)]) | k
    if len(pts) > 1: k["at"] = [tuple(a-b for a, b in zip(p, p0)) for p in pts]
    q = Piece(f"H-{dia:02d}{round(n*1000):03d}{'@'+tag if tag else ''}", f"Screw M{dia}×{round(n*1000)}", page, screw(p0, d, n, m), job, f"M{dia} thread", "its thread, turned in by hand", **k); into.append(q); return q

# ---- the numbers ----
FL0, FL1, BP0, BP1 = .190, .215, .260, .275                              # joint flange, base plate
FUEL, POWER = (0, .34), (0, -.44)
SEATZ = (.757, .785)                                                     # the two fan seat screws in an upright, one above the other
RP, RQ, RW, RD = .575, .33, .050, .060                                   # the four uprights: middle at (±RP, ±RQ), 50 x 60 mm
R0, RM, R1 = .300, 1.1275, 1.955                                         # their foot, joint, head
NK0, NK1 = 1.980, 2.005                                                  # neck plates
TEN = [(.62, -.42), (.56, .42)]                                          # tenons (README)
LOW, HIGH = .50, 1.90                                                    # middle of the armour rims
duct = lambda z: .27+.18*(z-.19)/.58                                     # inside of the air duct (README)
SL = .18/.58                                                             # its slope
TI = lambda z: duct(z)+.019                                              # inside of the tank's inner wall
RIML, RIMU = octo(.82, -.66, .52, .33), octo(.82, -.70, .64, .33)
NECK = octo(.75, -.67, .67, .30)
SPOTS = [(s*x, y) for s in (1, -1) for x, y in ((.56, -.20), (.35, -.42), (.335, .31))]
POSTQ = (-.24, .10)
pages = [
    Page("t1", "Uprights", "lay in line, screw from both sides", "bench", "Splice the four uprights first.", "Eight short rails become four long ones. The two plates of a joint are the same part: one screw goes in from the left, one from the right.", waits=[]),
    Page("t2", "Feet and heads", "push in, knock a pin", "bench", "Pin the feet and heads into the uprights first.", "The same casting closes both ends of every upright.", extra=5),
    Page("t3", "Rack", "crane and bolts", "rig", "Screw the base plate and the side ties to the uprights first.", "The uprights lie in the rig's saddles; a plate on their feet and four ties make a rack 1.7 m long.", extra=20),
    Page("t4", "Tank plug", "put together by thumb", "bench", "Put the tank plug together first.", "Press the valve and it springs back. The engine's own plug will press it open.", waits=[]),
    Page("t5", "Joint flange", "slide over, pull up with long screws", "rig", "Put the joint flange on its six spacers first.", "The flange swallows both plugs and stands off on six pillars, so pipe and lead find room behind. Two tapered pins stand out: they will find the engine in the dark.", waits=["t3", "t4"]),
    Page("t6", "Tank ring", "drop in slots", "bench", "Stand the eight baffles in the tank first.", "A cone in a ring, then eight plates with holes round it, like slices.", waits=[]),
    Page("t7", "Tank shut", "long screws, a little each", "bench", "Pull the tank shut with its eight long screws first.", "Wall over, ring on, and eight screws as long as a forearm squeeze it all against the seals.", extra=25),
    Page("t8", "Tank in", "slide home, turn the cap", "rig", "Slide the tank into the rack first.", "Its outlet clicks into the fuel pipe. Sensor in, lead on, and a cap that faces up, ready to fill.", waits=["t4", "t7"], extra=30),
    Page("t9", "Air duct", "slide in, drive on cleats", "rig", "Shut the air duct with the fan's seat first.", "Four curved sheets lie in the tank's cone. A strip drives over each pair of edges, and the seat ring traps them all.", extra=8),
    Page("t10", "Rim posts", "screw in by hand", "rig", "Screw the side bars to their posts first.", "Eight round posts reach out; now you see how fat the armour will be.", waits=["t3"]),
    Page("t11", "Cross braces", "wind nuts until they ring", "rig", "Wind up both cross braces first.", "Four rods meet in a slotted ring on each side. Tap one: it hums. The rack no longer gives.", extra=15),
    Page("t12", "Armour rims", "slide on, lock", "rig", "Slide all four bows onto the side bars first.", "One bow, used four times, closes two rings."),
    Page("t13", "Neck", "bolts from below", "rig", "Bolt the neck plates and tenons on first.", "Four square pegs stand at the end. One pin on the outer side says which nose may sit here.", waits=["t9", "t12"]),
    Page("t14", "Neck skins", "hang on, screw", "rig", "Screw the neck skins on first.", "Four dark sheets close the neck. Four big holes wait for the nose's screws."),
    Page("t15", "Fan bolts and sleeve", "torque in a star", "rig", "Bolt the fan to its seat first.", "Eight screws in a star; the fan's plug clicks in from behind; then the sleeve slides past the neck and makes one smooth tunnel.", waits=["t14"], extra=20),
]
# ---- 1 uprights ----
FEET = [(s*RP, t*y) for s in (1, -1) for t in (1, -1) for y in (.2815, .3785)]
rail = add("BP-551", "Rail", "t1", [box(RP-RW/2, RP+RW/2, RQ-RD/2, RQ+RD/2, R0, RM)], "half an upright: 50 by 60 mm tube with 8 mm walls", "a splice plate each side; a pinned casting at the other end", "the bench", way=[(.4, 0, 0)], carry="two-hand",
    cut=[box(RP-.017, RP+.017, RQ-.022, RQ+.022, R0-.01, RM+.01), bore((.55, RQ, RM-.04), X, .05, .006), bore((.55, RQ, .325), X, .05, .006), bore((.55, .315, LOW), X, .05, .006), bore((.55, .315, .355), X, .05, .006)]+[bore((RP, .29, z), Y, .03, .006) for z in SEATZ])      # drilled through both sides, so one rail serves all eight places
R8 = grid(S4, (MZ, up(2*RM)), (MX, O), (MY, O)); put(rail, R8)
splice = add("BP-552", "Splice plate", "t1", [box(.600, .615, .300, .374, RM-.0775, RM+.0775), box(.580, .600, .360, .374, RM-.0775, RM+.0775)], "joins two rails; its folded edge lies along both so they can't bend at the joint. One hole plain, one threaded", "two M12 screws, one from each side", "its folded edge",
    cut=[bore((.59, RQ, RM+s*.04), X, .03, .006) for s in (1, -1)], way=[(.2, 0, 0)], mat="dark")
FLIP = (((-1, 0, 0), (0, 1, 0), (0, 0, -1)), (2*RP, 0, 2*RM))             # half a turn: the same plate on the other face
S8 = grid(S4, FLIP, (MX, O), (MY, O)); put(splice, S8)
put(screws("", "t1", [(.615, RQ, RM-.04)], neg(X), 12, .080, "pulls the two splice plates together through the rail"), S8)
# ---- 2 feet ----
foot = add("BP-553", "Rail foot", "t2", [box(.525, .625, .265, .395, .275, .300), box(.5585, .5915, .3085, .3515, .300, .390)], "ends an upright in a flat face that a plate can be screwed to", "a pin through rail and plug", "a tight push fit", way=[up(-.13)], mat="dark", made="cast steel",
    cut=[bore((.55, RQ, .325), X, .05, .006), bore((.55, .315, .355), X, .05, .0064)]+[bore((RP, y, .27), Z, .03, .0062) for y in (.2815, .3785)]); put(foot, R8)
put(add("D-12050", "Dowel 12×50", "t2", [rod((.55, RQ, .325), X, .05, .006, m=12)], "locks a foot in its rail", "driven through, flush both sides", "its nose in the hole", way=[(.08, 0, 0)], tool="mallet", mat="yellow", carry="pocket"), R8)
# ---- 3 rack ----
base = add("BP-554", "Base plate", "t3", [plate(octo(.64, -.52, .405, .06), .315, BP0, BP1)], "the floor everything stands on: uprights, tank and joint flange", "eight screws from the uprights' feet", "the crane, until two screws are in", way=[up(-.4)], carry="crane", made="forged aluminium",
    cut=[bore((*q, BP0), Z, .02, .006) for q in FEET]+[bore((*q, BP0), Z, .02, .0062) for q in SPOTS]+[box(-.0245, .0245, .30, .406, .25, .28), box(-.049, .049, -.471, -.405, .25, .28)]+[bore(pol(a, .507, BP0), Z, .02, .006) for a in (45, 135, 225, 315)])
screws("", "t3", [(*q, .300) for q in FEET], neg(Z), 12, .040, "holds an upright's foot to the base plate")
T4 = grid(S4, (kit.I3, up(HIGH-LOW)), (MX, O))
put(add("BP-555", "Side tie", "t3", [prism([(.600, -.345), (.612, -.345), (.625, -.332), (.625, .332), (.612, .345), (.600, .345)], "z", LOW-.03, LOW+.03)], "joins a front and a rear upright into a ladder and carries an armour rim", "one screw into each upright", "held by hand until its first screw", way=[(.2, 0, 0)], carry="two-hand", mat="dark", made="forged aluminium",
    cut=[c for s in (1, -1) for c in (bore((.59, s*.315, LOW), X, .04, .0062), rod((.613, s*.315, LOW), X, .02, .0095))]+[bore((.59, s*.285, LOW), X, .04, .0072) for s in (1, -1)]+[bore((.602, y, LOW), X, .03, .0102) for y in POSTQ]), T4)
put(screws("tie", "t3", [(.613, .315, LOW)], neg(X), 12, .040, "holds a side tie, its head sunk"), grid(S4, (MY, O), (kit.I3, up(HIGH-LOW)), (MX, O)))
# ---- 4 joint flange: the fuel plug from its small parts, then the flange over it, all from the foot end ----
F = lambda *a, **k: post(*FUEL, *a, **k)
add("BP-556", "Tank plug body", "t4", [F(.197, .2095, .0398, m=28), F(.1905, .197, .0335, m=24), F(.2095, .247, .0195, m=20), F(.247, .264, .0138)], "the fuel leaves the tank through it, down into the engine's own plug", "a spring ring in the joint flange", "lies in the hand", mat="dark", made="stainless steel", carry="pocket", way=[up(-.05)],
    cut=[F(.18, .1965, .0242), F(.19, .2085, .0205), F(.20, .233, .0147), F(.23, .27, .0100)])
add("BP-557", "Valve spring", "t4", [F(.2042, .2328, .0135, .0085)], "pushes the valve shut", "trapped behind the valve", "stands in the body", mat="yellow", made="spring steel", carry="pocket", way=[up(-.08)])
add("BP-558", "Tank plug valve", "t4", [F(.2002, .2040, .0188), F(.1778, .2002, .0080), F(.2040, .2250, .0060)], "shuts by itself when the top comes off; the engine's valve pushes it open", "trapped above the nose ring", "sits on its spring", mat="brass", made="bronze", carry="pocket", way=[up(-.12)])
add("OR-038", "Round seal Ø38", "t4", [F(.1966, .2002, .0188, .0148)], "the valve shuts against it", "squeezed by the nose ring", "sits on the valve", mat="rubber", made="rubber", carry="pocket", way=[up(-.12)])
add("BP-559", "Nose ring", "t4", [F(.1908, .1964, .0238, .0117, m=24), F(.1780, .1908, .0140, .0117)], "holds the valve in. Its nose reaches 12 mm into the engine's plug, so the top only goes on the right way round", "screws into the body", "its thread", mat="steel", made="steel", carry="pocket", way=[up(-.12)])
add("BP-562", "Spacer", "t5", [post(*SPOTS[0], FL1, BP0, .020, .0065)], "holds flange and base plate 45 mm apart, room for pipe and lead", "a long screw through it", "the screw, hung in the base plate", at=[(x-SPOTS[0][0], y-SPOTS[0][1], 0) for x, y in SPOTS], way=[up(-.2)], mat="steel", carry="pocket")
FO = octo(.69, -.53, .41, .26)
add("BP-560", "Joint flange", "t5", [kit._put(plate(FO, .270, -FL1, -FL0, .040), (MZ, O))], "sits on the engine's flange; the clamp band grips its sloping edge", "six long screws through six spacers", "the rig's foot plate carries it", way=[up(-.3)], carry="crane",
    cut=[rod((0, 0, .200), Z, .02, .2815, m=48), F(.197, .22, .0400, m=24), F(.18, .20, .0340, m=24), F(.2097, .2126, .0425, m=24), *[post(s*.58, -.06, .18, .2101, .012) for s in (1, -1)], post(*POWER, .18, .22, .0302, m=24)]+[bore((*q, .194), Z, .03, .006) for q in SPOTS]+[bore((s*.038, POWER[1], .205), Z, .02, .003) for s in (1, -1)])
add("R-80", "Spring ring Ø80", "t5", [F(.2100, .2123, .0420, .0300, m=24)], "keeps the fuel plug in the flange", "snaps into a groove", "its own spring", way=[up(.035)], mat="steel", made="spring steel", carry="pocket")
add("BP-561", "Top power plug", "t5", [post(*POWER, FL0+.0003, FL1, .030, m=24), box(-.045, .045, -.468, -.412, FL1, .222), post(*POWER, .222, .250, .022, m=20)], "brings the engine's power up for fan, sensor and nose; its sprung contacts press flat on the engine's", "two screws to the flange", "its shoulder", cut=[bore((s*.038, POWER[1], .214), Z, .01, .0032) for s in (1, -1)],
    way=[up(.12)], mat="red", made="steel and plastic", carry="pocket", ready="Sealed connector with sprung contacts, 90 mm")
add("D-24040", "Dowel 24×40", "t5", [rod((.58, -.06, .180), Z, .030, .012), rod((.58, -.06, .170), Z, .010, .008, r2=.012)], "tapered pin: guides the top onto the engine and takes the sideways push", "pressed 20 mm into the joint flange", "its tight fit", mirror="x", way=[up(-.08)], tool="mallet", mat="yellow", carry="pocket")
screws("", "t5", [(s*.038, POWER[1], .222) for s in (1, -1)], neg(Z), 6, .016, "holds the power plug", way=[up(.10)])
screws("flange", "t5", [(*q, BP1) for q in SPOTS], neg(Z), 12, .080, "pulls joint flange, spacer and base plate together")
add("BP-563", "Fuel pipe", "t5", kit.pipe([(*FUEL, .2485), (*FUEL, .262), (0, .383, .296), (0, .383, .318)], .0185), "carries the fuel round the duct's foot", "plugs over the fuel plug's tail and the tank's outlet", "its fit on the tail", cut=[F(.24, .2645, .0140), F(.26, .27, .010), post(0, .383, .3045, .32, .0140), post(0, .383, .29, .31, .010)], way=[up(.15)], mat="green", made="stainless steel", carry="pocket")
add("BP-564", "Lower lead", "t5", [post(*POWER, .2240, .2510, .0275, .0222, m=20), post(*POWER, .2510, .262, .0275, m=20)]+kit.pipe([(*POWER, .262), (*POWER, .290), (0, -.500, .300), (0, -.500, .727), (0, -.556, .738)], .008, m=8)+[box(-.014, .014, -.570, -.542, .730, .757), box(-.013, .013, -.516, -.500, .385, .415)], "brings the power up behind the tank, with a socket for the level sensor and one at the top", "its boot over the power plug's tail", "the boot", cut=[rod((0, -.571, .7435), Y, .012, .009)], way=[up(.20)], mat="rubber", made="copper and rubber")
# ---- 5 tank ----
LUGS = (45, 135, 225, 315); TIES = [22.5+45*k for k in range(8)]; T1 = .700
def spun(sh, a): return kit._put(sh, turned(O, Z, a))
lug = lambda a: [spun(box(.470, .532, -.032, .032, .320, .332), a), spun(box(.4815, .532, -.032, .032, .332, .344), a)]
add("BP-565", "Tank floor ring", "t6", [cone(0, 360, .320, .332, lambda z: .3293, lambda z: .4797), *[g for a in LUGS for g in lug(a)], post(0, .383, .306, .322, .0136)], "bottom of the tank: four lugs to stand on, one outlet", "eight long screws right through the tank", "the bench", mat="ochre", made="cast aluminium", way=[up(.5)], carry="two-hand",
    cut=[bore(pol(a, .507, .31), Z, .04, .0062) for a in LUGS]+[bore(pol(a, .4615, .3215), Z, .02, .004) for a in TIES]+[cone(0, 360, .3285, .34, lambda z: .3285, lambda z: TI(z)+.0035), rod((0, 0, .3285), Z, .01, .4805, .4735, m=48), post(0, .383, .30, .34, .0095)]+[spun(box(.3345, .4735, -.0022, .0022, .3295, .34), 11.25+45*k) for k in range(8)])
add("OR-672", "Round seal Ø672", "t6", [cone(0, 360, .3286, .3322, lambda z: TI(.332)+.0002, lambda z: TI(.332)+.0032)], "seals the inner wall's foot", "squeezed under the wall", "lies in its groove", mat="rubber", made="rubber", carry="pocket", way=[up(.4)])
add("OR-956", "Round seal Ø956", "t6", [rod((0, 0, .3286), Z, .0036, .4800, .4742, m=48)], "seals the outer wall's foot", "squeezed under the wall", "lies in its groove", mat="rubber", made="rubber", carry="pocket", way=[up(.4)])
add("BP-566", "Tank inner wall", "t6", [cone(0, 360, .3323, .6878, TI, lambda z: TI(z)+.003)], "a cone: the air duct lies inside, the fuel outside", "squeezed between the two rings", "stands in the groove", mat="cockpit", made="spun aluminium", way=[up(.45)], carry="two-hand")
add("BP-567", "Baffle", "t6", [spun(prism([(TI(.3297)+.0045, .3297), (.4730, .3297), (.4730, .6900), (TI(.690)+.0045, .6900)], "y", -.002, .002), 11.25)], "stops the fuel sloshing when the robot turns; holds the walls apart", "its feet and head in slots of the two rings", "its slot",
    cut=[spun(rod((r, -.01, z), Y, .02, q), 11.25) for r, z, q in ((.415, .38, .028), (.430, .47, .020), (.441, .56, .015))], around=(8, O, Z), mat="steel", made="aluminium", way=[pol(11.25, .115, .45), pol(11.25, .115, .004), up(.004)])      # down outside the cone, in to it, down into its slot
# ---- 6 tank shut ----
FILL, SEN, SZ = .630, 303, .400
sen = lambda r0, n, *r, **k: rod(pol(SEN, r0, SZ), pol(SEN, 1), n, *r, **k)
add("BP-568", "Tank outer wall", "t7", [rod((0, 0, .3323), Z, .3555, .4798, .4745, m=48), rod((0, .4760, FILL), Y, .022, .036, .027), sen(.4765, .017, .026, .0162)], "the tank's outside, with a filler mouth and a sensor mouth cast in", "squeezed between the two rings", "stands in the groove, held upright by the baffles", mat="cockpit", made="cast aluminium", carry="two-hand", way=[up(.45)],
    cut=[rod((0, .46, FILL), Y, .05, .0270), sen(.46, .06, .0162)])
RO = TI(.688)+.0002
add("OR-890", "Round seal Ø890", "t7", [cone(0, 360, .6880, .6916, lambda z: RO, lambda z: RO+.0030)], "seals the inner wall's head", "squeezed by the head ring", "lies on the wall", mat="rubber", made="rubber", carry="pocket", way=[up(.3)])
add("OR-956@head", "Round seal Ø956", "t7", [rod((0, 0, .6880), Z, .0036, .4800, .4742, m=48)], "seals the outer wall's head", "squeezed by the head ring", "lies on the wall", mat="rubber", made="rubber", carry="pocket", way=[up(.3)])
add("BP-569", "Tank head ring", "t7", [cone(0, 360, .6860, T1, lambda z: RO-.0007, lambda z: .4800)], "lid of the tank", "eight long screws", "its groove over both walls", mat="ochre", made="cast aluminium", carry="two-hand", way=[up(.3)],
    cut=[cone(0, 360, .68, .6916, lambda z: .1, lambda z: TI(.688)+.0035), rod((0, 0, .68), Z, .0116, .49, .4735, m=48), *[bore(pol(a, .4615, .68), Z, .03, .0043) for a in TIES], *[spun(box(.43, .4735, -.0022, .0022, .68, .6903), 11.25+45*k) for k in range(8)]])
add("W-08", "Washer M8", "t7", [post(*pol(22.5, .4615)[:2], T1, T1+.002, .0085, .0042)], "brass, so it seals round the screw", "under the screw's head", "lies on the ring", around=(8, O, Z), mat="brass", made="brass", carry="pocket", way=[up(.3)])
screws("", "t7", [pol(22.5, .4615, T1+.002)], neg(Z), 8, .380, "pulls the whole tank shut", around=(8, O, Z))
# ---- 7 tank in ----
add("BP-570", "Tank foot", "t8", [post(*pol(45, .507)[:2], BP1, .320, .024, .0065)], "soft pillar, so the tank shakes less than the engine", "the screw through it", "slid under the lug, a tight fit", around=(4, O, Z), mat="rubber", made="rubber on a steel tube", carry="pocket", way=[pol(45, .07)])
screws("tank", "t8", [pol(45, .507, .344)], neg(Z), 12, .080, "holds the tank to the base plate", around=(4, O, Z))
add("BP-571", "Level sensor", "t8", [sen(.405, .089, .0155), sen(.4940, .010, .024, m=6), sen(.5040, .010, .010)], "tells when the fuel is nearly out", "screws into the sensor mouth, with a flat seal of its own", "its thread", mat="green", made="steel and plastic", ready="Sealed float switch, 109 mm", carry="pocket", way=[pol(SEN, .16)])
add("BP-572", "Sensor lead", "t8", [sen(.5045, .021, .013, .0104), sen(.5145, .012, .013)]+kit.pipe([pol(SEN, .526, SZ), (.17, -.538, SZ), (.0, -.538, SZ)], .005, m=8)+[box(-.012, .012, -.543, -.5165, .388, .412)], "joins the sensor to the lower lead", "a plug at each end", "its plugs", mat="rubber", made="copper and rubber", carry="pocket", way=[(.03, -.14, 0)])
add("BP-573", "Filler cap", "t8", [rod((0, .4985, FILL), Y, .020, .040, m=8), rod((0, .470, FILL), Y, .0285, .0262)], "shuts the tank; faces up while the top lies on its back", "a third of a turn in the mouth's thread", "its thread", mat="yellow", made="aluminium", carry="pocket", way=[(0, .10, 0)])
# ---- 8 duct ----
def lipat(a, w): return cone(a-w, a+w, .216, .762, lambda z: duct(z)+.0025, lambda z: duct(z)+.013, 1)
add("BP-574", "Duct panel", "t9", [cone(-44.99, 44.99, .2005, .7695, duct, lambda z: duct(z)+.003), lipat(-44.75, .23), lipat(44.75, .23)], "a quarter of the air duct, rolled, its long edges folded out", "two cleats over its folded edges; the seat ring traps it", "the lowest lies in the tank's cone, the next lean on its long edges, the last closes the arch", around=(4, O, Z), mat="steel", made="aluminium", carry="two-hand", way=[up(.75)])
add("BP-575", "Drive cleat", "t9", [cone(44, 46, .218, .755, lambda z: duct(z)+.0035, lambda z: duct(z)+.0155, 1)], "a folded strip driven over two edges, which makes them one", "slides on tight, tapped home", "its grip on the edges", cut=[lipat(45, .60)], around=(4, O, Z), tool="mallet", mat="brass", made="spring steel", way=[pol(45, .62*SL, .62)])
add("BP-576", "Fan seat ring", "t9", [rod((0, 0, .770), Z, .030, .5400, .4400, m=64)]+[box(*sorted((s*.450, s*.600)), *sorted((t*.283, t*.2985)), .742, .800) for s in (1, -1) for t in (1, -1)], "the fan stands on it; it ties the four uprights and shuts the duct", "two screws into each upright", "its ears between the uprights", mat="ochre", made="steel", carry="crane", way=[up(.9)],
    cut=[bore(pol(45*k, .52, .77), Z, .04, .006) for k in range(8)]+[bore((s*RP, t*.27, z), (0, t, 0), .04, .0062) for s in (1, -1) for t in (1, -1) for z in SEATZ])
screws("seat", "t9", [(RP, .283, z) for z in SEATZ], Y, 12, .040, "holds the fan seat to an upright", mirror="xy", way=[(0, -.06, 0)])
# ---- 9 rim posts ----
add("BP-577", "Rim post", "t10", [rod((.625, POSTQ[0], LOW), X, .165, .018), rod((.603, POSTQ[0], LOW), X, .022, .010)], "holds an armour rim 165 mm out from a side tie", "its threaded end in the tie", "its thread, by hand", cut=[bore((.727, POSTQ[0], LOW), X, .065, .006)], at=[(0, y-POSTQ[0], z) for y in POSTQ for z in (0, HIGH-LOW)], mirror="x", way=[(.12, 0, 0)], mat="steel")
STUB = .040
def sidebar(pn, name, o, lev):
    y0, y1 = o[0][1]+STUB, o[1][1]-STUB
    add(pn, name, "t10", [box(.790, .820, y0, y1, lev-.015, lev+.015), rod((.805, y0-.034, lev), Y, .034, .009), rod((.805, y1, lev), Y, .034, .009)], "side of an armour rim: the shells' claws grip it", "two long screws into its posts", "held on the posts by hand", mirror="x", mat="dark", made="forged aluminium", way=[(.2, 0, 0)],
        cut=[c for y in POSTQ for c in (rod((.83, y, lev), neg(X), .022, .0098), bore((.785, y, lev), X, .03, .0062))]+[bore((.79, y, lev), X, .03, .0031) for y in (y0-.02, y1+.02)])
sidebar("BP-578", "Lower side bar", RIML, LOW); sidebar("BP-579", "Upper side bar", RIMU, HIGH)
screws("rim", "t10", [(.808, y, z) for y in POSTQ for z in (LOW, HIGH)], neg(X), 12, .080, "holds a side bar to its post, its head sunk", mirror="x")
# ---- 10 braces ----
MID = (LOW+HIGH)/2; BX = .6435; H = (BX, .285, LOW); d = kit._unit((0, -.285, MID-LOW)); Lr = math.dist(H, (BX, 0, MID)); T8 = grid(S4, (MY, O), (MZ, up(2*MID)), (MX, O))
put(add("BP-582", "Brace rod", "t11", [rod(H, d, Lr-.028, .006), kit.ball(H, .007), rod((.603, .285, LOW), X, BX-.603, .007)], "keeps the rack square when the top is lifted or turned", "its hook in a side tie, a nut in the ring", "its hook", mat="steel", made="spring steel", way=[(.10, 0, 0)]), T8)
add("BP-581", "Brace ring", "t11", [rod((BX-.013, 0, MID), X, .026, .062, .049, m=32)], "four rods pull at it from four corners, so none can go slack alone", "the four nuts inside it", "hung over the four rods by its slots", mirror="x", mat="ochre", carry="pocket", way=[(.1, 0, 0)],
    cut=[kit.bar((BX-.010, .040*a*d[1], MID+.040*b*d[2]), (BX-.010, .070*a*d[1], MID+.070*b*d[2]), .0129, .033, up=X) for a in (1, -1) for b in (1, -1)])
put(add("N-12", "Nut M12", "t11", [hexa(tuple(H[i]+d[i]*(Lr-.0485) for i in range(3)), d, .010, .018)], "winds the rods tight", "the rod's thread", "its thread, from inside the ring", cut=[rod(H, d, Lr, .006)], mat="yellow", carry="pocket", tool="torque wrench", way=[(.10, .022*d[1], .022*d[2]), (0, .022*d[1], .022*d[2])]), T8)
xs = lambda i, *f: band(RIML, .030, i, LOW-.015, LOW+.015, *f)
cy = RIML[1][1]; e = STUB/math.dist(RIML[0], RIML[1])
bow = add("BP-580", "Bow", "t12", [xs(0, 1-e, 1), xs(1), xs(2), xs(3), xs(4, 0, e)], "front or back of an armour rim, one bent bar; the same four times", "slides over the side bars' round ends, one lock screw each", "its fit on the round ends", mat="dark", made="forged aluminium", carry="two-hand", way=[(0, .25, 0)],
    cut=[rod((s*.805, cy-STUB-.001, LOW), Y, .036, .0092) for s in (1, -1)]+[bore((s*.785, cy-STUB+.02, LOW), (s, 0, 0), .03, .0031) for s in (1, -1)])
BOWS = [(kit.I3, O), (kit.I3, (0, .12, HIGH-LOW)), (HALF, (0, -.14, 0)), (HALF, (0, -.18, HIGH-LOW))]; put(bow, BOWS)
put(screws("bow", "t12", [(.7895, cy-STUB+.02, LOW)], X, 6, .016, "locks a bow on a side bar, from the inside"), [times(b, m) for b in BOWS for m in ((kit.I3, O), (MX, O))])
# ---- 13 neck ----
flat = lambda *pts: prism(list(pts), "z", NK0, NK1); u = 1/math.sqrt(2)
add("BP-583", "Neck plate", "t13", [flat((.548, -.560), (.742, -.366), (.742, .366), (.548, .560)), flat((.4605, .400), (.549, .400), (.549, .559), (.4605, .6475)), flat((.4605, -.6475), (.549, -.559), (.549, -.400), (.4605, -.400))], "ties front and rear uprights at the top and carries two tenons; turned over it fits the other side, its threads run right through", "four screws up through the uprights' heads", "lies on the heads", mat="dark", made="forged aluminium", carry="two-hand", way=[up(.3)], mirror="x",
    cut=[bore((RP, t*y, NK0), Z, NK1-NK0, .006) for t in (1, -1) for y in (.2815, .3785)]+[bore((x+dx, y, NK0), Z, .03, .0062) for x, y in TEN for dx in (-.02, .02)]+[post(.66, 0, NK0-.01, NK1+.01, .010)]+[bore((.745, s*.15, 1.9925), neg(X), .03, .003) for s in (1, -1)]+[bore((.598, t*.518, 1.9925), (-u, -t*u, 0), .02, .003) for t in (1, -1)]+[bore((.575, t*.175, NK1), neg(Z), NK1-NK0, .003) for t in (1, -1)])
screws("neck", "t13", [(*q, R1) for q in FEET], Z, 12, .040, "holds a neck plate to an upright's head")
HOUSE = [(-.040, -.040), (.010, -.040), (.040, -.010), (.040, .010), (.010, .040), (-.040, .040)]
def tenon(k0, k1, c=0): return prism([(TEN[0][0]+x*(1-c), TEN[0][1]+y*(1-c)) for x, y in HOUSE], "z", k0, k1)
put(add("BP-584", "Tenon", "t13", [tenon(NK1, 2.285), tenon(2.285, 2.300, .15)], "the nose drops over it; its V finds the middle", "two screws from under the neck plate", "one hand, until its two screws are in from below", mat="ochre", made="forged steel", way=[up(.2)], cut=[rod((TEN[0][0]+.05, TEN[0][1], 2.19), neg(X), .10, .010)]+[bore((TEN[0][0]+dx, TEN[0][1], NK1), Z, .02, .006) for dx in (-.02, .02)]),
    [(kit.I3, O), (kit.I3, (-.06, .84, 0)), (HALF, (0, -.84, 0)), (HALF, (.06, 0, 0))])
screws("tenon", "t13", [(x+dx, y, NK0) for x, y in TEN for dx in (-.02, .02)], Z, 12, .040, "holds a tenon to the neck plate", mirror="x", way=[up(-.045)])
add("D-20300", "Dowel 20×300", "t13", [post(.66, 0, NK0+.002, 2.282, .010)], "the side key: only a nose with its hole on this side sits down. Outer side on each top", "pressed into the neck plate", "its nose in the hole", way=[up(.33)], tool="mallet", mat="yellow", carry="pocket")
# ---- 14 skins ----
N0, N1, NT = 2.090, 2.250, .005; ns = lambda i: band(NECK, NT, i, N0, N1); leg = lambda i, a, b: band(NECK, NT, i, 1.985, N0, a, b)
add("BP-585", "Neck end skin", "t14", [ns(1), ns(2), ns(3), leg(1, .36, .64), leg(3, .36, .64)], "front or back of the neck; two holes let the nose's big screws through", "two screws into the neck plates' cut corners", "hooks over the tenons' shoulders by hand", mirror="y", mat="dark", made="aluminium", carry="two-hand", way=[(0, .25, 0)],
    cut=[rod((s*.66, .42, 2.19), (s, 0, 0), .09, .0175) for s in (1, -1)]+[bore((s*.602, .522, 1.9925), (-s, -1, 0), .02, .0032) for s in (1, -1)])
add("BP-586", "Neck side skin", "t14", [ns(0), leg(0, .22, .38), leg(0, .62, .78)], "side of the neck", "two screws into the neck plate's edge", "stands between the end skins", cut=[bore((.75, s*.15, 1.9925), neg(X), .02, .0032) for s in (1, -1)], mirror="x", mat="dark", made="aluminium", way=[(.25, 0, 0)])
screws("corner", "t14", [(.6000, .5200, 1.9925)], (-u, -u, 0), 6, .016, "holds a neck end skin", mirror="xy")
screws("side", "t14", [(.750, s*.15, 1.9925) for s in (1, -1)], neg(X), 6, .016, "holds a neck side skin", mirror="x")
# ---- 15 fan ----
FT = .814
add("W-12", "Washer M12", "t15", [post(.52, 0, FT, FT+.0025, .0118, .0062)], "spreads the screw's grip on the fan's flange", "under the screw's head", "lies on the flange", around=(8, O, Z), mat="steel", carry="pocket", way=[up(.10)])
screws("fan", "t15", [(.52, 0, FT+.0025)], neg(Z), 12, .040, "holds the fan on its seat", around=(8, O, Z), way=[up(.10)])
add("BP-588", "Upper lead", "t15", [box(-.014, .014, -.586, -.5703, .730, .772), rod((0, -.5703, .7435), Y, .0100, .0085)]+kit.pipe([(0, -.578, .770), (0, -.578, .790), (0, -.556, .830), (0, -.556, 2.070), (0, -.585, 2.10), (0, -.585, 2.125)], .008, m=8)+[rod((0, -.556, 1.0), Y, .054, .008, m=8), rod((0, -.532, 1.0), Y, .0425, .0235, m=20), rod((0, -.532, 1.0), Y, .0327, .028, m=20), post(0, -.585, 2.125, 2.200, .024, m=20)], "takes the power to the fan and on to the neck, where the nose plugs in", "a plug at the foot and one in the fan, both pushed in from behind, a clip on the sleeve", "its plugs", cut=[post(0, -.585, 2.1885, 2.201, .015)], mat="rubber", made="copper and rubber", way=[(0, -.05, 1.5), (0, -.05, 0)])
add("BP-587", "Intake sleeve", "t15", [rod((0, 0, 1.470), Z, .660, .504, .500, m=64)]+[box(*sorted((s*.481, s*.600)), *sorted((t*.15, t*.20)), NK1, NK1+.006) for s in (1, -1) for t in (1, -1)]+[box(-.022, .022, -.556, -.5015, 2.020, 2.050)], "smooth tunnel from the nose down to the fan", "four screws into the neck plates", "its four ears lie on the neck plates", mat="cockpit", made="aluminium", carry="two-hand", way=[up(.70)],
    cut=[rod((0, -.556, 2.01), Z, .05, .0090)]+[bore((s*.575, t*.175, 2.0), Z, .02, .0032) for s in (1, -1) for t in (1, -1)])
screws("sleeve", "t15", [(s*.575, t*.175, NK1+.006) for s in (1, -1) for t in (1, -1)], neg(Z), 6, .016, "holds the intake sleeve", way=[up(.10)])
rig = [box(a, a+.05, -.95, -.3605, z, z+.09) for a in (-.60, .55) for z in (.86, 1.50)]
TANK = [p.pn for p in P if p.page in ("t6", "t7")]; LATE = [p.pn for p in P if int(p.page[1:]) >= 8]
SUB = kit.Sub("topframe", "Booster top: skeleton", (551, 589), (-.82, .82, -.70, .67, .170, 2.30), pages, P, fixed=rig, mount=[(0, .4, 0)], view=(145, 18), units=2,
    down={"rig": (0, -1, 0)},      # it lies on its back on the rig
    moves=[("slide the finished tank in", TANK, lambda t: up(1.6*(1-t)), LATE), ("press the fuel valve", ["BP-558", "OR-038"], lambda t: up(.004*t), ["BP-557"])])

# --- this file's own checks ---------------------------------------------------------------------------------------
def within(o, x, y): return min(((b[0]-a[0])*(y-a[1])-(b[1]-a[1])*(x-a[0]))/math.dist(a, b) for a, b in zip(o, o[1:]+o[:1]))      # o runs anticlockwise
def corners(q): return (q.put(w) for a in q.piece.add for f in a.faces for w in (f[1] if f[0] == "soft" else f))
def extra():
    bad = []; every = [q for p in P for q in p.placed]
    BODY = octo(.64, -.48, .36, .231); lerp = lambda z, lv: next(tuple(p+(q-p)*(z-a[0])/(b[0]-a[0]) for p, q in zip(a[1:], b[1:])) for a, b in zip(lv, lv[1:]) if a[0] <= z <= b[0]+1e-6)
    LV = [(.24, .83, .67, .56, .34), (.30, .90, .73, .60, .36), (.95, .91, .76, .60, .36), (2.02, .92, .81, .81, .36), (2.09, .846, .742, .742, .34)]      # the shells' outside, boosters.top()
    worst = 9
    for q in every:
        r = 9
        for x, y, z in corners(q):
            if z < .19: r = min(r, max(.0258-math.hypot(x-FUEL[0], y-FUEL[1]), .0121-math.hypot(abs(x)-.58, y+.06)))
            elif z <= .2151: r = min(r, within(FO, x, y))
            elif z < .2599: r = min(r, within(BODY, x, y), within(FO, x, y)-.022)
            elif z < 2.085 and q.key != "BP-585": w, dq, fr, c = lerp(max(z, .24), LV); r = min(r, within(octo(w, -dq, dq, c), x, y), fr-y)
            else: r = min(r, within(NECK, x, y))
        worst = min(worst, r)
        if r < -.0012 and not q.key.startswith("H-06"): bad.append(f"{q.key} stands {-r*1000:.0f} mm out of the outline")
    import band as BD, thrust as TH, fan as FN
    low = {q.key: q for q in every if q.lo[2] < .23}; eng = [q for p in TH.pieces if p.pn in ("BP-215", "BP-218", "OR-038", "BP-201", "BP-222", "R-80") for q in p.placed]
    for o in [up(.3*i/40) for i in range(41)]:
        for q in low.values(): bad += [f"going down on the engine: {q.key} meets {b.key} {o[2]*1000:.0f} mm up" for b in eng if meet(q, b, o, 250)]
    shut = [q for p in BD.SUB.pieces for q in p.placed]
    bad += [f"{q.key} meets the shut clamp band's {b.key}" for q in every if q.lo[2] < .30 and q.key != "BP-560" for b in shut if meet(q, b)]
    for c in (O, (0, -.06, 0)):                                  # turned half round, about its own middle and about the flange's middle
        if not any(meet(Placed(Piece("BP-559", "nose", "t4", [F(.1780, .1964, .0140)], "", "", ""), O).moved(turned(c, Z, 180)), b) for b in eng): bad.append("the top can go on backwards")
    before = [q for q in every if q.piece.page != "t15"]+[kit._Wall(w, "saddle") for w in rig]; fan = [q for p in FN.pieces if p.pn in ("BP-511", "BP-518", "BP-534", "BP-536", "BP-538", "BP-539", "BP-541", "H-08025@casing", "H-08025@eye", "H-06016@socket") for q in p.placed]
    for name, way in (("along the booster", [up(1.55), O]), ("from the front, 0.12 high, then home", [(0, 1.3, .12), (0, 0, .12), O])):
        for o in [*kit._steps(way), O]:
            for f in fan: bad += [f"the fan ({f.key}) {name} meets {b.key}" for b in before if meet(f, b, o, 250)]
    last = [q for q in every if q.piece.page == "t15"]
    bad += [f"{q.key} meets the fan's {f.key}" for q in last for f in fan if meet(q, f)]
    bad += [f"no room for the socket: {b.key}" for a in range(8) for b in before+fan if meet(kit._Wall(post(*pol(45*a, .52)[:2], .8290, 1.6, .010), "socket"), b)]
    bad = list(dict.fromkeys(bad)); print(*("  FAIL "+x for x in bad), sep="\n") if bad else print(f"  Outline kept (closest {worst*1000:.1f} mm); engine's flange and plugs met straight, wrong way round refused; clear of the shut band; the real fan in by both ways; socket reaches its eight screws: clear."); return bad
def strength():
    m = kit.kilos(SUB); fan, shells = 170, 350
    try: import nose; n = kit.kilos(nose.SUB)
    except ImportError: n = 400
    fuel = math.pi*sum(.4745**2-(TI(.332+.0356*(i+.5))+.003)**2 for i in range(10))*.0356*800; tot = m+fan+shells+n
    print(f"  Skeleton {m:.0f} kg, fuel {fuel:.0f}, fan {fan}, shells {shells}, nose {n:.0f}: a top {tot:.0f} kg dry, {tot+fuel:.0f} full.")
    G = 9.81*3; under = (tot+fuel-n)*G/4; A = RW*RD-.034*.044; I = (RW*RD**3-.034*.044**3)/12
    print(f"  Hanging by the nose, three times rest: {under/1000:.1f} kN on each tenon and upright: tube {under/A/1e6:.0f} MPa, splice screw {under/(2*92.1e-6)/1e6:.0f} MPa shear, foot pin {under/(2*113e-6)/1e6:.0f} shear, neck plate at a tenon {under*.09/(.12*.025**2/6)/1e6:.0f}, M12 pair under a tenon {under/2/84.3e-6/1e6:.0f}, M20 through a tenon {under/225e-6/1e6:.0f} shear.")
    L = 4.2; eyes = tot*9.81*.5; M = tot*9.81*3*1.9/8/2; print(f"  Tipping it up, foot on its pivot: {eyes/1000:.1f} kN at the eyes at rest. Between them it is a beam; each side ladder takes {M/1000:.1f} kNm at three times rest: {M/.66/A/1e6:.0f} MPa in its uprights, {tot*9.81*3/4/math.cos(math.atan(.7/.285))/2/84.3e-6/1e6:.0f} in a brace rod.")
# --- pictures ------------------------------------------------------------------------------------------------------
def sheet_of(sub, name, panels, title, cols=3, size=(860, 640)):
    """One picture with a panel for each page: its pieces pulled apart and named. panels: page, view, {part number: offset}, {part number: which of them to show}."""
    from PIL import Image
    tmp = os.environ.get("SCRATCH") or tempfile.mkdtemp(); w, h = size; rows = math.ceil(len(panels)/cols); im = Image.new("RGB", (w*cols, h*rows+50), kit.PAPER); im.paste(kit.Panel(w*cols, 50).im.resize((w*cols, 50)), (0, 0))
    head = kit.Panel(w*cols, 50); head.say(24, 10, title, 26, bold=True); im.paste(head.im.resize((w*cols, 50), Image.LANCZOS), (0, 0))
    for n, (pid, view, off, which, *also) in enumerate(panels):
        g = next(p for p in sub.pages if p.id == pid); ps = []
        for p in sub.on(g)+[p for p in sub.pieces if also and p.pn in also[0]]:
            q = copy.copy(p); q.apart = off.get(p.pn, p.apart); q.placed = [copy.copy(z) for z in (p.placed if p.pn not in which else [p.placed[i] for i in which[p.pn]])]; ps.append(q)
            for z in q.placed: z.piece = q
            if p.pn in which: q.name = f"{p.name} ({len(p.placed)} in all)"
        one = kit.Sub(sub.name, "", sub.numbers, sub.room, [g], ps, view=view); f = f"{tmp}/{name}-{n}.jpg"; kit.draw(one, f, 1, view=view, size=size, title=f"{n+1}  {g.title}", fit=.40)
        im.paste(Image.open(f), (w*(n % cols), 50+h*(n//cols)))
    im.save(os.path.join(kit.HERE, name+"-apart.jpg"), quality=86)
def together(sub, name, shots, size=(820, 1000)):
    from PIL import Image
    tmp = os.environ.get("SCRATCH") or tempfile.mkdtemp(); im = Image.new("RGB", (size[0]*len(shots), size[1]), kit.PAPER)
    for n, (title, view, skip) in enumerate(shots): f = f"{tmp}/{name}-t{n}.jpg"; kit.draw(sub, f, 0, view=view, size=size, title=title, names=False, fit=.86, only={p.pn for p in sub.pieces if p.page not in skip and p.pn not in skip}); im.paste(Image.open(f), (size[0]*n, 0))
    im.save(os.path.join(kit.HERE, name+"-together.jpg"), quality=88)
def pictures():
    v = (145, 18)
    sheet_of(SUB, "topframe", [
        ("t1", v, {"BP-551": (0, 0, -.12)}, {"BP-551": [0, 1], "BP-552": [0, 1], "H-12080": [0, 1]}),
        ("t2", v, {}, {"BP-553": [0, 2, 4, 6], "D-12050": [0, 2, 4, 6]}),
        ("t3", v, {}, {}), ("t4", v, {"BP-556": O, "BP-557": up(-.035), "BP-558": up(-.075), "OR-038": up(-.095), "BP-559": up(-.115)}, {}), ("t5", v, {}, {}), ("t6", v, {}, {}), ("t7", v, {"BP-568": O, "OR-890": up(.14), "OR-956@head": up(.10), "BP-569": up(.22), "W-08": up(.30), "H-08380": up(.74)}, {}), ("t8", v, {}, {}), ("t9", v, {}, {}), ("t10", v, {}, {}), ("t11", v, {}, {}), ("t12", v, {"BP-580": (0, .25, 0), "H-06016@bow": (-.12, 0, 0)}, {}), ("t13", v, {}, {}), ("t14", v, {}, {}), ("t15", v, {"BP-587": up(.10), "BP-588": (0, -.45, .10), "W-12": up(.40), "H-12040@fan": up(.50), "H-06016@sleeve": up(.22)}, {})],
        "Booster top: skeleton, page by page")
    together(SUB, "topframe", [("Before the neck is closed", (145, 16), ("t14", "t15")), ("Finished, from behind", (145, 16), ()), ("Finished, from in front", (35, 20), ())])
if __name__ == "__main__":
    if "strength" in sys.argv: strength(); sys.exit()
    if "draw" in sys.argv: pictures(); sys.argv.remove("draw")
    if "look" in sys.argv: sys.exit()
    if extra(): sys.exit(1)
    kit.main(SUB)
