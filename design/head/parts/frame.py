#!/usr/bin/env python3
"""The frame of head A: the skeleton every other part of the head is fixed to. Page: frame.md. Hub, baseplate, two sides, bridge rails, shelf; latch.py and top.py are bolted to it.
Run: see kit.py. `more` holds the frame's own checks. Robot axes, metres; the right side is drawn, `mirror` gives the left."""
import importlib.util, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit, bridge, shell, wiring
from kit import Page, Piece, Sub, bar, box, hexa, prism, rod
X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1); IN, DOWN, BACK = (-1, 0, 0), (0, 0, -1), (0, -1, 0)
go = lambda p, d, n: tuple(a+b*n for a, b in zip(p, d))
# --- the skeleton ----------------------------------------------------------------------------------------------------
PLATE, HUB_TOP, EDGE = (15.400, 15.430), 15.620, (.720, -.620, .500)          # baseplate: |X|, rear, front
PILOT, KEY, PLAY = (.160, 15.580), (.040, .200, 15.570), .0008                 # the neck's and the stand's: radius, top; half width, outer end, top
NECK = [(x, y) for x in (.27, -.27) for y in (.27, -.27)]                      # plain holes for the fitting's M24: left empty on purpose
TOP, CAPZ, RT = 16.860, 16.800, 16.140                                        # caps' top, posts' top end, top of bridge rails and shelf
CAPS = {"front": (.745, .360), "rear": (.610, -.580)}                         # middles of the posts
CAP_TAPS = [(f"{n} cap, {s}", (k*x, y+d, TOP), Z, t, e) for n, (x, y) in CAPS.items() for s, k in (("right", 1), ("left", -1)) for d, t, e in ((-.025, "M12", .028), (0, "D10", .020), (.025, "M12", .028)) if d or (n=="front")== (k==1)]     # threads and locating pin holes for top.py
A, B = (.701, -.452, 15.492), (.701, .268, 16.430)                            # the brace's two eyes
LONG = math.dist(A, B); BD = tuple((q-p)/LONG for p, q in zip(A, B)); BV = (0, -BD[2], BD[1]); on = lambda s, v=0: tuple(a+s*d+v*e for a, d, e in zip(A, BD, BV))
RA, RB = (.610, -.540, 16.830), (.745, .310, 16.830); RL = math.dist(RA, RB); RU = tuple((q-p)/RL for p, q in zip(RA, RB)); RN = (RU[1], -RU[0], 0)      # upper side rail: along, and out
BEAMS, SHELF_X = (-.14, -.46), (.180, .300)              # the shelf's mounting: its two beams' middles along Y (notches, pockets, plates and screws follow; 20 mm either way), its plates' |X|
SHELF_FEET = [h[1:] for h in wiring.HOLES if h[0] == "shelf"]      # the signal box's threads in it: place, way out, thread, depth
# --- what moves in the game, t from 0 to 1 ---------------------------------------------------------------------------
SHORT, PITCH = .012, .003                                  # each eye stands this much inside its place before you turn
def TURN(t): return 360*SHORT/PITCH*t                      # degrees the turnbuckle has turned: four times round
def BODY(t): return tuple(-SHORT*(1-t)*c for c in BD)      # turnbuckle and nut, with the lower eye already on its pin
def UPPER(t): return tuple(-2*SHORT*(1-t)*c for c in BD)   # upper eye rod, walking up into the collar's ears
TILT = 12                                                  # degrees the brace leans back when its lower eye goes in, from the rear; then it swings forward under the upper rail
def HOME(t): return (0, 0, .30*(1-t))                      # hub and baseplate going down over pilot and key
def LOWER(t): return (0, 0, .30*(1-t))                     # a finished side going down over its two locating pins
# --- what the neighbours ask for -------------------------------------------------------------------------------------
latch, top_ = (importlib.import_module(n) if importlib.util.find_spec(n) else None for n in ("latch", "top"))
TTAPS = getattr(top_, "TAPS", []) + getattr(top_, "LIPS", [])                         # (part, place, way out, thread, depth) in front and rear posts, for the top's arms
ARMS = lambda part, s: [bore(t[-4:], s < 0) for t in TTAPS if t[0].startswith(part) and t[1][0]*s > 0]
LTAPS = [t[-4:] for t in getattr(latch, "TAPS", [])]      # (place, way out, thread, depth) in the front posts
WIRE = lambda part: [h[1:] for h in wiring.HOLES if h[0] == part]
def bore(t, flip=False):
    p, n, th, d = t; k = -1 if flip else 1; p, n = (k*p[0], *p[1:]), (k*n[0], *n[1:]); return rod(go(p, n, .001), tuple(-c for c in n), d+.001, int(th[1:])/2000, m=12)
MEETS = []                                                # planned touches: ("frame", number, "guards", number or "", why)
P, BITES = [], []
def add(*a, **k): P.append(Piece(*a, **k)); return P[-1]
def pair(no, *a, cuts, **k):
    """A part of both sides. cuts: what the neighbours want in the right one and in the left one (drawn on the right). If those differ, it is two part numbers."""
    k["cut"] = list(k.get("cut", ())); key = lambda c: sorted(tuple(round(v, 4) for v in s.lo+s.hi) for s in c)
    if key(cuts[0]) == key(cuts[1]): k["cut"] += cuts[0]; return [add(no, *a, mirror="x", **k)]
    out = []
    for i, s in enumerate("RL"): p = add(f"{no}-{s}", *a, mirror="x", **{**k, "cut": k["cut"]+cuts[i]}); p.placed = p.placed[i:i+1]; out.append(p)
    return out
SCREW = {"H": {8: (.0065, .008), 10: (.008, .010), 12: (.009, .012)}, "L": shell.HEADS}
def screw(pn, page, pts, d, hosts, job, mirror="x", tool="hex key", sink=False, joint="Thread", **k):
    """Screws with the face they lie on at pts, going in along d; cuts their holes. sink: the head goes down until it is level with pts, or that deep."""
    kind, dia, n = pn[0], int(pn[2:4]), int(pn.split("@")[0][4:])/1000; r, h = SCREW["L" if kind == "L" else "H"][dia]; s = (h if sink is True else sink) or 0
    for g in hosts: g.cut += [rod(go(p, d, -.002), d, n+s+.0035, dia/2000+.0001, m=12) for p in pts]+([rod(go(p, d, -.002), d, s+.002, r+.0008, m=16) for p in pts] if s else [])
    o = go(pts[0], d, s); q = add(pn, f"Cap screw M{dia} x {n*1000:.0f}"+(", low head" if kind == "L" else ""), page, [rod(go(o, d, -h), d, h+.0002, r, m=12), rod(o, d, n, dia/2000, m=12)], job, joint, "Its thread", at=[tuple(a-b for a, b in zip(p, pts[0])) for p in pts], mirror=mirror,
        way=[tuple(-.08*c for c in d)], carry="pocket", tool=tool, mat="steel", **k); BITES.append((q, go(o, d, n-.004), d, dia/2000)); return q
def pin(pn, name, page, pts, d, n, r, hosts, job, holds, **k):
    for g in hosts: g.cut += [rod(go(p, d, -.002), d, n+.004, r+.0001, m=16) for p in pts]
    q = add(pn, name, page, [rod(pts[0], d, n, r, m=16)], job, "Driven through both, tight by its taper", holds, at=[tuple(a-b for a, b in zip(p, pts[0])) for p in pts], mirror="x", way=[tuple(-.12*c for c in d)], carry="pocket", tool="mallet", mat="steel", **k); BITES.append((q, go(pts[0], d, .005), d, r)); return q
# ==== 1 hub and baseplate: upside down on the bench ==================================================================
r, top = PILOT; w, out, _ = KEY
neck = lambda: [rod((0, 0, PLATE[0]-.01), Z, top+PLAY-PLATE[0]+.01, r+PLAY, m=40), box(-w-PLAY, w+PLAY, .10, out+PLAY, PLATE[0]-.01, top+PLAY)]
BOLTS = [(.192*math.cos(math.radians(a)), .192*math.sin(math.radians(a)), PLATE[0]) for a in (0, 45, 135, 180, 225, 270, 315)]      # none at the key
EASE = [(s*.625, y, .058) for s in (1, -1) for y in (.150, -.010, -.170)]+[(x, -.535, .050) for x in (-.34, -.17, 0, .17, .34)]      # lightening holes: x, y, radius
hub = add("HD-501", "Hub", "hub", [rod((0, 0, PLATE[1]), Z, HUB_TOP-PLATE[1], .220, m=48)], "Slides down over the neck's pilot and carries the whole head's push", "Seven screws up through the baseplate", "It stands on the bench, top down", way=[(0, 0, .30)],
    cut=neck()+[rod((0, 0, 15.5), Z, .2, .068, m=32)], carry="crane", tool="floor hoist", mat="frame", made="steel, turned, one slot for the key")
base = add("HD-502", "Baseplate", "hub", [box(-EDGE[0], EDGE[0], *EDGE[1:], *PLATE)], "Lies on the neck's flange; both sides stand on it", "The hub's screws", "It lies on the hub on the bench, slot over slot", way=[(0, 0, -.30)],
    cut=neck()+[bore(t) for t in WIRE("baseplate")]+[rod((*c, PLATE[0]-.01), Z, .05, .013) for c in NECK]+[rod((*c, PLATE[1]-.001), Z, .01, .024) for c in NECK]+[rod((x, y, 15.39), Z, .05, q, m=28) for x, y, q in EASE],
    carry="crane", tool="floor hoist", mat="dark", made="steel plate 30 mm, milled")
screw("H-10040", "hub", BOLTS, Z, [base, hub], "Ties hub and baseplate", mirror="", tool="torque wrench", sink=.0115)
# ==== 2 the lead's ring ==============================================================================================
add("HD-503", "Cable ring", "hub", [rod((0, 0, HUB_TOP-.030), Z, .024, .0679, .060, m=32), rod((0, 0, HUB_TOP-.006), Z, .006, .0679, .060, r2=.0640, m=32)], "A soft edge for the neck's cable, 0.120 clear", "Pressed into the hub's bore", "Its bevelled rim finds the bore", way=[(0, 0, .15)], tool="mallet", mat="rubber", made="hard plastic, turned")
# ==== 3 what the front posts carry, put on while they lie alone ======================================================
F, S = (.700, .790, .310, .410), (15.823, 16.380); near = lambda s: [bore(t, s < 0) for t in LTAPS if t[0][0]*s > 0]
fpost = pair("HD-504", "Front post", "dress", [box(*F, 15.760, CAPZ)], "Carries the top, the face's hinge or catch, the bridge and the brace", "Knee below, cap above, a pin or screws through each", "It lies on the bench",
    cuts=(near(1)+ARMS("front", 1), near(-1)+ARMS("front", -1)), cut=[box(.710, .780, .320, .400, 15.75, 16.81)]+[rod((.69, .338, z), X, .11, .0165) for z in (15.930, 16.210, 16.290, 16.580, 16.640)]+[rod((.758, .30, B[2]), Y, .025, .0082)], way=[(0, 0, .4)], carry="two-hand", tool="two hands", made="square steel tube 100 x 90, wall 10, cut and drilled")
strip = pair("HD-505", "Thread strip", "dress", [box(.7106, .7794, .372, .3995, *S)], "Gives the hinge's and the catch's screws something to bite", "Two sunk screws from the front", "The tube round it", cuts=(near(1), near(-1)), way=[(0, 0, -.62)], tool="slide", mat="steel", made="steel bar 69 x 27")
screw("L-08020@strip", "dress", [(.745, .410, z) for z in (15.892, 16.368)], BACK, fpost+strip, "Holds the strip against the front wall", sink=True)
# The two counterbores are at different heights. Turning a right seat
# over to put its ledge on the left reverses the hole pattern.
kit.HANDED_ALSO.add("HD-506")
seat = add("HD-506", "Rail seat", "dress", [box(.6606, .6995, .322, .398, 16.000, 16.128), box(.590, .6615, .322, .398, 16.058, 16.0795), prism([(.600, 16.059), (.662, 16.059), (.662, 16.004)], "y", .352, .368)], "A ledge under the bridge rail's front end", "Two screws into the post", "A hand", mirror="x",
    cut=[rod((.65, .360, 16.030), X, .06, .012)], way=[(-.12, 0, 0)], mat="dark", made="steel, milled, one rib")
screw("H-10030@seat", "dress", [(.6606, .340, 16.105), (.6606, .383, 16.022)], X, [seat]+fpost, "Holds the seat on the post", sink=.0195)
CZ = (B[2]-.028, B[2]+.028)
colr = add("HD-507", "Collar half with ears", "dress", [box(.676, .814, .296, .3095, *CZ), box(.676, .6995, .3085, .358, *CZ), box(.7905, .814, .3085, .358, *CZ), rod((.758, .309, B[2]), Y, .0095, .008)]+[box(a, b, .246, .297, B[2]-.022, B[2]+.022) for a, b in ((.6865, .6945), (.7075, .7155))], "Upper end of the brace; its nib keeps the collar from sliding on the post", "Clamped round the post", "Its nib in the post's hole", mirror="x",
    cut=[rod((.68, B[1], B[2]), X, .04, .0081)], way=[(0, -.12, 0)], mat="dark", made="steel, milled")
colf = add("HD-508", "Collar half", "dress", [box(.676, .814, .4105, .424, *CZ), box(.676, .6995, .362, .4115, *CZ), box(.7905, .814, .362, .4115, *CZ)], "Closes the collar", "Two long screws into the other half", "A hand", mirror="x", way=[(0, .12, 0)], mat="dark", made="steel, milled")
screw("H-10100", "dress", [(x, .424, B[2]) for x in (.688, .802)], BACK, [colf, colr], "Clamps the collar, a gap of 4 mm between the halves")
# ==== 4 feet =========================================================================================================
G = (.560, .660, -.620, -.540); KD, RD = (.660, .360), (.625, -.505)      # locating pins of knee and rear foot
knee = add("HD-509", "Knee", "dress", [box(.600, .720, .300, .420, 15.430, 15.450), prism([(.606, 15.449), (.718, 15.449), (.718, 15.661), (.6755, 15.661)], "y", .348, .372), prism([(.675, 15.659), (.718, 15.659), (.790, 15.742), (.702, 15.742)], "y", .348, .372), box(.704, .718, .304, .404, 15.449, 15.660),
    prism([(.704, 15.656), (.718, 15.656), (.790, 15.742), (.772, 15.742)], "y", .304, .404), prism([(.606, 15.449), (.620, 15.449), (.716, 15.742), (.702, 15.742)], "y", .334, .386), box(.700, .790, .310, .410, 15.741, 15.760), box(.7105, .7795, .3205, .3995, 15.759, 15.820)],
    "Leads the front post's load inboard, through the collar's opening", "Tenon in the post, a taper pin through both; four screws in the baseplate", "Its tenon in the post", mirror="x", cut=near(1)+[rod((.674, .34, 15.535), Y, .04, .021), rod((.725, .34, 15.705), Y, .04, .0125)], way=[(0, 0, -.14)], carry="two-hand", tool="mallet", mat="frame", made="cast steel, web and flanges")
wall = lambda y0, y1: [rod((.610, y0, z), Y, y1-y0, .024) for z in (15.600, 15.680, 15.760, 15.840, 15.920, 16.230, 16.310, 16.390, 16.575, 16.650)]
rpost = pair("HD-511", "Rear post", "feet", [box(*G, 15.450, CAPZ), box(.5695, .582, -.596, -.564, 16.329, 16.361)], "Carries the top, the bridge rail and the wiring", "Tenons below and above, a pin or screws through each", "It lies on the bench", cuts=(ARMS("rear", 1), ARMS("rear", -1)+[bore(t, True) for t in WIRE("rear post, left")]),
    cut=[box(.582, .650, -.610, -.550, 15.44, 16.81), box(.569, .583, -.610, -.550, 15.44, 16.329), box(.569, .583, -.610, -.550, 16.361, 16.81), box(.569, .583, -.610, -.596, 16.32, 16.37), box(.569, .583, -.564, -.550, 16.32, 16.37)]+wall(-.63, -.53), way=[(0, 0, .4)], carry="two-hand", tool="two hands", made="square steel tube 100 x 80, wall 10, cut and drilled")
foot = add("HD-510", "Rear foot", "feet", [box(.560, .720, -.620, -.420, 15.430, 15.4498), box(.5706, .6494, -.6094, -.5506, 15.449, 15.510)]+[box(a, b, -.476, -.428, 15.449, 15.514) for a, b in ((.6865, .6945), (.7075, .7155))], "Spreads the rear post's load; lower end of the brace", "Tenon in the post, a taper pin through both; four screws in the baseplate", "Its tenon in the post", mirror="x",
    cut=[rod((.68, A[1], A[2]), X, .04, .0081)], way=[(0, 0, -.12)], tool="mallet", mat="dark", made="steel, milled")
pin("HD-512", "Taper pin 12 x 90", "feet", [(.790, .360, 15.790)], IN, .090, .006, fpost+[knee], "Locks the knee's tenon in the post", "Its hole", made="steel, ground, 1:50")
pin("HD-513", "Taper pin 12 x 100", "feet", [(.660, -.580, 15.480)], IN, .100, .006, rpost+[foot], "Locks the foot's tenon in the post", "Its hole", made="steel, ground, 1:50")
add("D-12030", "Locating pin 12x30", "feet", [rod((*KD, 15.415), Z, .030, .006, m=16)], "Shows the side its place and takes the push sideways", "Pressed into the foot, half of it stands out below", "Its hole", at=[(0, 0, 0), (RD[0]-KD[0], RD[1]-KD[1], 0)], mirror="x", way=[(0, 0, -.08)], carry="pocket", tool="mallet", mat="steel")
# ==== 5 upper side rail ==============================================================================================
h = .026/RU[1]
rail = add("HD-514", "Upper side rail", "lintel", [prism([(RA[0]-h, RA[1]), (RA[0]+h, RA[1]), (RB[0]+h, RB[1]), (RB[0]-h, RB[1])], "z", CAPZ, TOP)], "Ties the two posts' heads", "Both caps' tongues in its ends, two screws each", "It lies on the bench", mirror="x",
    cut=[bar(go(RA, RU, -.05), go(RB, RU, .05), .036, .044)]+[rod((RA[0]+RU[0]*s, RA[1]+RU[1]*s, 16.79), Z, .08, .013) for s in (.20, .28, .36, .44, .52, .60, .68)], way=[(0, 0, .15)], carry="hand", made="steel tube 60 x 52, wall 8, ends cut to the posts")
def cap(no, name, n, box0, spig, a, u):
    x, y = CAPS[n]
    return pair(no, name, "lintel", [box(*box0, CAPZ, TOP), box(*spig, 16.738, 16.801), bar(go(a, u, -.004), go(a, u, .080), .0355, .0435)], "Closes the post and carries the top: two M12 threads and a diagonal locating position", "Tongue in the rail, spigot in the post", "Its tongue in the rail", cuts=tuple([rod((x,y,TOP+.001), DOWN, .021, .005, m=16)] if n==end else [] for end in ("front","rear")),
        cut=[rod((x, y+d, TOP+.001), DOWN, e+.001, q, m=16) for d, q, e in ((-.025, .006, .028), (.025, .006, .028))]+[rod((x, y, 16.73), Z, .055, .016)], way=[tuple(.14*-c for c in u)], tool="slide", mat="dark", made="steel, milled")
fcap = cap("HD-515", "Front post cap", "front", F, (.7105, .7795, .3205, .3995), RB, tuple(-c for c in RU)); rcap = cap("HD-516", "Rear post cap", "rear", G, (.5705, .6495, -.6095, -.5505), RA, RU)
screw("L-08020@rail", "lintel", [go(go(q, RU, s), RN, .026) for q, s in ((RA, .024), (RA, .060), (RB, -.024), (RB, -.060))], tuple(-c for c in RN), [rail]+fcap+rcap, "Holds the tongues in the rail", sink=True)
screw("C-12030@cap", "lintel", [(.790, y, 16.768) for y in (.336, .384)]+[(.660, y, 16.768) for y in (-.603, -.557)], IN, fpost+rpost+fcap+rcap, "Holds the cap in the post; the whole head hangs on these", tool="torque wrench")
# ==== 6 bridge rail ==================================================================================================
flip = lambda s: [bore(t, s < 0) for t in bridge.TAPS if t[0][0]*s > 0]+[box(min(s*a[0], s*a[1])-.001, max(s*a[0], s*a[1])+.001, *b, *c) for _, a, b, c in bridge.HOLES if a[0]*s > 0]
brail = pair("HD-517", "Bridge rail", "slide", [box(.585, .660, -.5398, .420, 16.080, RT), box(.648, .660, -.020, .420, RT-.001, 16.165), box(.592, .640, -.602, -.539, 16.088, 16.132)], "The bridge slides on it; the shelf hangs in it", "Tenon in the rear post, a taper pin through both; two screws from the seat", "Rear post and seat",
    cuts=(flip(1), flip(-1)), cut=[box(.597, .640, a, b, 16.079, 16.128) for a, b in ((BEAMS[1]+.035, -.300), (-.285, BEAMS[0]-.040), (BEAMS[0]+.040, .010), (.025, .150), (.165, .300))]+[box(.584, .6262, c-.0205, c+.0205, 16.1038, 16.15) for c in BEAMS], way=[(0, .16, 0)], carry="two-hand", tool="slide", mat="steel", made="steel bar, milled out from below, top face ground")
for q in rpost: q.cut.append(box(.5915, .6405, -.551, -.539, 16.0875, 16.1325))
pin("HD-513@rail", "Taper pin 12 x 100", "slide", [(.660, -.556, 16.110)], IN, .100, .006, rpost+brail, "Locks the rail's tenon in the post", "Its hole", made="steel, ground, 1:50")
screw("H-10040@seat", "slide", [(.614, y, 16.058) for y in (.336, .384)], Z, [seat]+brail, "Draws the rail down on its seat")
gus = add("HD-518", "Gusset", "slide", [prism([(-.616, 16.078), (-.3405, 16.078), (-.530, 15.900), (-.616, 15.900)], "x", .6603, .6683), box(.6603, .6683, -.529, -.330, 16.077, 16.136)], "Keeps the corner of rail and rear post square", "Four screws", "A hand; its bottom corner lies on the post", mirror="x", cut=[rod((.65, -.500, 16.030), X, .03, .024), rod((.65, -.435, 16.085), X, .03, .011)], way=[(.10, 0, 0)], mat="ochre", made="steel plate 8 mm, two lightening holes")
screw("H-08020", "slide", [(.6683, y, z) for y, z in ((-.580, 15.920), (-.580, 16.055), (-.480, 16.112), (-.350, 16.114))], IN, [gus]+rpost+brail, "Holds the gusset")
# ==== 7 brace ========================================================================================================
S0, S1 = .340, .580
ends = [hexa(on(S0), BD, .042, .042, None), hexa(on(S1-.042), BD, .042, .042, None)]
body = add("HD-519", "Turnbuckle", "brace", ends+[bar(on(S0+.04, v), on(S1-.04, v), .020, .008, BV) for v in (.0165, -.0165)], "Turning it draws both eyes in or lets them out, right-hand thread below, left-hand above", "Threads on both rods, locked by its nut", "It lies on the bench, held between two fingers", mirror="x", cut=[rod(on(S0-.01), BD, .27, .0121)], way=[(.10, 0, 0)], mat="yellow", made="steel, forged, open middle")
def eye(no, name, s, k, far):
    a = on(s); d = tuple(k*c for c in BD)
    return add(no, name, "brace", [rod(go(a, X, -.006), X, .012, .022), bar(a, go(a, d, .045), .012, .030, BV), rod(go(a, d, .040), d, far-.040, .012)], "One end of the brace", "Thread in the turnbuckle, pin through its eye", "The turnbuckle's thread", mirror="x", cut=[rod(go(a, X, -.02), X, .04, .0082)], way=[tuple(-.16*c for c in d)], tool="screwed in", mat="steel", made="steel, forged eye, M24 thread")
nut = add("N-24019", "Locknut M24", "brace", [hexa(on(S0-.0195), BD, .019, .036)], "Locks the turnbuckle", "Thread, tight against the turnbuckle", "A hand holds it before the turnbuckle", mirror="x", cut=[rod(on(S0-.03), BD, .04, .0121)], way=[(.10, 0, 0)], carry="pocket", tool="open wrench", mat="steel")
low = eye("HD-520", "Lower eye rod", 0, 1, .425); high = eye("HD-521", "Upper eye rod", LONG, -1, LONG-.495)
add("HD-522", "Eye pin", "brace", [rod((.6815, *A[1:]), X, .0341, .008), rod((.7155, *A[1:]), X, .0040, .0115)], "Joins eye and ears", "Spring ring on its end", "Ears and eye", at=[(0, 0, 0), tuple(b-a for a, b in zip(A, B))], mirror="x", cut=[rod((.6832, *A[1:]), X, .0022, .010, .0074)], way=[(.07, 0, 0)], carry="pocket", mat="steel", made="steel, turned, one groove")
add("R-16", "Spring ring Ø16", "brace", [rod((.6836, *A[1:]), X, .0014, .0105, .0075)], "Keeps the pin in", "Snaps into the pin's groove", "The pin", at=[(0, 0, 0), tuple(b-a for a, b in zip(A, B))], mirror="x", way=[(-.05, 0, 0)], carry="pocket", tool="ring pliers", mat="steel")
# ==== 8 sides on the baseplate =======================================================================================
for g in (base, knee, foot): g.cut += [rod((s*x, y, 15.4148), Z, .0305, .0061, m=16) for x, y in (KD, RD) for s in ((1, -1) if g is base else (1,))]
FEET = [(x, y, 15.450) for x in (.617, .688) for y in (.318, .402)]+[(.690, -.602, 15.450), (.690, -.525, 15.450), (.583, -.500, 15.450), (.640, -.448, 15.450)]
screw("C-12040@foot", "stand", FEET, DOWN, [base, knee, foot], "Ties a side to the baseplate", tool="torque wrench")
base.cut += [rod((-x, y, 15.452), DOWN, .0435, .0061, m=12) for x, y, _ in FEET]
# ==== 9 shelf ========================================================================================================
beam = add("HD-523", "Shelf beam", "shelf", [box(-.5835, .5835, BEAMS[0]-.025, BEAMS[0]+.025, 16.068, 16.128)]+[box(*sorted((s*.575, s*.6255)), BEAMS[0]-.020, BEAMS[0]+.020, 16.104, 16.128) for s in (1, -1)], "Carries the signal box and holds both sides apart", "Its tongues in the rails' notches, one screw each", "Its tongues lie in both rails", at=[(0, y-BEAMS[0], 0) for y in BEAMS],
    cut=[box(a, b, BEAMS[0]-.019, BEAMS[0]+.019, 16.074, 16.116) for a, b in ((-.570, -.03), (.03, .570))]+[rod((s*x, BEAMS[0]-.03, 16.095), Y, .06, .0155) for s in (1, -1) for x in (.08, .14, .20, .26, .32, .38, .44, .50)], way=[(0, 0, .20)], tool="lay in", mat="frame", made="steel tube 60 x 50, wall 6, drilled")
screw("H-10030@beam", "shelf", [(.606, y, 16.128) for y in BEAMS], DOWN, [beam]+brail, "Holds the beam in its notch", sink=.0105)
for y in BEAMS: beam.cut += [rod((-.606, BEAMS[0], 16.13), DOWN, .05, .0051, m=12), rod((-.606, BEAMS[0], 16.13), DOWN, .0125, .0088, m=16)]
sheet = add("HD-524", "Shelf plate", "shelf", [box(*SHELF_X, BEAMS[1]-.040, BEAMS[0]+.040, 16.128, RT)], "The signal box stands on it", "Four sunk screws into the beams", "It lies on both beams", mirror="x", cut=[bore(t) for t in SHELF_FEET if t[0][0] > 0]+[rod((.240, y, 16.12), Z, .03, .030) for y in (-.225, -.300, -.375)], way=[(0, 0, .15)], mat="dark", made="steel plate 12 mm, three lightening holes")
screw("L-08020@shelf", "shelf", [(x, y, RT) for x in (.195, .285) for y in BEAMS], DOWN, [sheet], "Holds the plate", sink=True)
beam.cut += [rod((s*x, BEAMS[0], 16.13), DOWN, .018, .0041, m=12) for x in (.195, .285) for s in (1, -1)]
# ==== pages ==========================================================================================================
# The posts stand on the knees and rear feet while their hardware goes in.
P.insert(P.index(fpost[0]), P.pop(P.index(knee)))
P.insert(P.index(rpost[0]), P.pop(P.index(foot)))
pages = [Page("hub", "Hub and baseplate", "hoist, bolts, press", "bench", "Bolt the baseplate to the hub and press in the cable ring.", "A heavy ring stands on its plate, one slot at the front", extra=18),
    Page("set", "Baseplate on the stand", "hoist and turn over", "stand", "Set the baseplate on the stand.", "The hub drops over the pilot, its slot over the yellow key", waits=["hub"], kind="carry", extra=90),
    Page("dress", "Two front posts", "slide in, then clamp", "bench", "Clamp the collars round the front posts.", "A bare tube gets a ledge, a collar with two ears, and threads in its front", waits=[], extra=20),
    Page("feet", "Four feet", "mallet", "bench", "Drive the pins into the four feet.", "Each post stands by itself", extra=20),
    Page("lintel", "Upper rails", "hoist down, then bolts", "bench", "Screw the upper rails to the posts.", "Two posts become a gate", extra=30),
    Page("slide", "Bridge rails", "slide", "bench", "Slide the bridge rails into the rear posts.", "The gate gets its middle bar and an ochre corner", extra=20),
    Page("brace", "Braces", "turn", "bench", "Turn the turnbuckles tight.", "As you turn, the upper eye walks into its ears; then the side is stiff", extra=30),
    Page("stand", "Sides on the baseplate", "hoist, two locating pins", "stand", "Set both sides on the baseplate.", "It is the size of a head now", waits=["set", "brace"], extra=150),
    Page("shelf", "Shelf", "lay in", "stand", "Lay the shelf beams into the rails.", "Both sides stop swaying", extra=10)]
def some(s, *pp): return [q for p in P if p.page in pp for q in p.placed if q.lo[0]*s > 0]
brace = lambda s: [q for q in some(s, "brace") if q.piece in (body, low, high, nut)]
lintel = lambda s: [q for q in some(s, "lintel") if q.piece in [rail]+fcap+rcap]
SIDES = {s: some(s, "dress", "feet", "lintel", "slide", "brace") for s in (1, -1)}
loads = [("hub and baseplate", "stand", [q for q in (q for p in P if p.page in ("hub", "ring") for q in p.placed)], (0, 0, .3))]
for s, n in ((1, "right"), (-1, "left")):
    own = {id(q) for q in brace(s)+lintel(s)}
    loads += [(f"{n} side", "stand", [q for q in SIDES[s] if id(q) not in own], (0, 0, .3)), (f"{n} upper rail", "lintel", lintel(s), (0, 0, .15)), (f"{n} brace", "brace", brace(s), (.1*s, 0, 0))]
SUB = Sub("frame", "Frame", (501, 539), [-.83, .83, -.63, .51, 15.395, 16.861], pages, P, view=(-35, 28), borne={"HD-501"}, down={"bench": (0, 0, 1)}, fits=[("HD-503", "HD-501", "pressed in")], loads=loads)
def more():
    """Own checks: what is moved as one thing, what the neighbours ask for, whether every screw and pin bites, and the room round the neck."""
    bad, every = [], [q for p in P for q in p.placed]; turned, meet = kit.turned, kit.meet
    def sweep(what, mine, rest, moves):
        hit = set()
        for T in moves:
            for q in mine:
                g = q.moved(T)
                for b in rest:
                    if (q.key, b.key) not in hit and meet(g, b, budget=300): hit.add((q.key, b.key)); bad.append(f"{what}: {q.key} {q.piece.name} meets {b.key} {b.piece.name}")
    pilot = [rod((0, 0, 15.40), Z, .165, .16, m=40), rod((0, 0, 15.565), Z, .015, .16, r2=.145, m=40), box(-w, w, .14, out, 15.42, KEY[2]), rod((0, 0, 15.30), Z, .10, .44, m=40)]
    bad += [f"{q.key} meets the neck {d*10} mm above home" for d in range(31) for q in every if d == 0 or q.piece.page in ("hub", "ring") for b in pilot if meet(q, kit._Wall(b, "neck"), HOME(1-d/30))]
    for s in (1, -1):
        sweep("side going down", SIDES[s], [q for p in (hub, base) for q in p.placed], [LOWER(i/20) for i in range(20)])
        sweep("upper rail going down", lintel(s), some(s, "dress", "feet"), [(0, 0, .15*(1-i/12)) for i in range(13)])
        home = [q for q in SIDES[s] if q.piece.page != "brace"]; lo, hi, mid = ([q for q in brace(s) if q.piece in g] for g in ((low,), (high,), (body, nut)))
        def put(ts, T):                                    # the brace's three parts at t, then moved together by T
            for mine, o in ((lo, (0, 0, 0)), (mid, BODY(ts)), (hi, UPPER(ts))):
                R, v = T; o = kit._mv(R, o); sweep("brace going in", mine, home, [(R, tuple(a+b for a, b in zip(o, v)))])
        for i in range(13): put(0, turned((s*A[0], *A[1:]), X, TILT, (0, -.10*(1-i/12), 0))); put(0, turned((s*A[0], *A[1:]), X, TILT*(1-i/12)))
        for i in range(13): t = i/12; sweep("turnbuckle", mid, home+lo, [BODY(t)]); sweep("upper eye", hi, home+lo, [UPPER(t)]); sweep("turnbuckle turned", mid, home+lo+hi, [turned((s*A[0], *A[1:]), BD, 15*i)])
    solid = lambda p: max(q.depth(p) for q in every if all(q.lo[i] <= p[i] <= q.hi[i] for i in range(3))) if any(all(q.lo[i] <= p[i] <= q.hi[i] for i in range(3)) for q in every) else -1
    def thread(name, p, d, r, own=None):
        """Empty (or filled by its own screw) in the middle, metal all round."""
        _, e, f = kit._basis(d); rest = every if own is None else [q for q in every if q.piece is not own]; at = lambda c: max([q.depth(c) for q in rest if all(q.lo[i]-.001 <= c[i] <= q.hi[i]+.001 for i in range(3))] or [-1])
        if at(p) > 0: bad.append(f"{name}: no hole")
        n = sum(at(tuple(p[j]+(r+.0012)*(math.cos(k*math.pi/4)*e[j]+math.sin(k*math.pi/4)*f[j]) for j in range(3))) > 0 for k in range(8))
        if n < 6: bad.append(f"{name}: metal on {n} of 8 sides at {[round(c, 3) for c in p]}")
    ask = [(f"wiring, {h[0]}", *h[1:]) for h in wiring.HOLES]+[("bridge, rail", *t) for t in bridge.TAPS]+[("latch, front post", *t) for t in LTAPS]+[("top, "+t[0], *t[1:]) for t in TTAPS]+CAP_TAPS
    for n, p, o, th, dp in ask:
        for k in (.003, dp-.002 if dp > .013 else .008): thread(f"{n} {th}", go(p, o, -k), o, int(th[1:])/2000)
    for _, a, b, c in bridge.HOLES:
        if solid(tuple(sum(v)/2 for v in (a, b, c))) > 0: bad.append("bridge: no window for the latch")
    for q, tip, d, rr in BITES:
        for m in q.placed:
            o0, F0 = m.off, m.rot; thread(f"{q.pn} {q.name}", tuple(a+b for a, b in zip(kit._mv(F0, tip), o0)), kit._mv(F0, d), rr, q)
    for q in every:                                       # the hand and the wrench over the neck's screws; the shelf's two beams are the only thing overhead
        if q.piece in (hub, base) or q.piece.page in ("hub", "ring", "shelf"): continue
        if math.hypot(max(0, q.lo[0], -q.hi[0]), max(0, q.lo[1], -q.hi[1])) < .45: bad.append(f"{q.key} stands over the neck's screws")
    for x, y in NECK:
        if any(q.piece.page == "shelf" and q.lo[2] < 16.06 for q in every): bad.append("shelf hangs lower than Z16.06")
        c = rod((x, y, 15.431), Z, .62, .045); bad += [f"{q.key} in the way of the socket at {x, y}" for q in every if q.piece is not hub and meet(q, kit._Wall(c, "socket"))]
    print(f"  {len(ask)} threads and holes for others, {sum(len(q.placed) for q, *_ in BITES)} screws and pins looked at; latch.py: "+(f"{len(LTAPS)} threads" if latch else "not there yet, no thread cut for it")+f"; top.py: {len(TTAPS)} threads")
    return bad
if __name__ == "__main__":
    kit._turn(); wrong = more(); print(*(f"  FAIL {b}" for b in wrong), sep="\n") if wrong else print("  own checks pass")
    if wrong: kit.check(SUB); kit.table(SUB); sys.exit(1)
    kit.main(SUB)
