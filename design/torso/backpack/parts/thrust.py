"""The booster engine's thrust frame: what holds pump and chamber, carries their push to the two axles, and joins them into one engine. See thrust.md.

Booster axes: (sideways, forward, up the booster), zero in the middle of the axles. Built UPSIDE DOWN on the engine cart: the joint flange lies face down on
the cart, so "from above" is along +A and every `way` starts at a lower A. Pump and chamber are neighbours: their real pieces are used in joining(), never listed.
    python3 thrust.py          the kit's check and this file's own (joining, spanner room, axle tongues, outlines, covers, finger)
    python3 thrust.py draw     also the four pictures
"""
import copy, math, os, sys, tempfile
import chamber as CH, kit, pump as PU
from chamber import lathe, plus, pol, ring_of, spin
from kit import Page, Piece, Placed, Shape, ball, bar, box, chain, chunk, loft, meet, pipe, prism, rib, rod, turned, web

O, UP, DN, R3 = (0, 0, 0), (0, 0, 1), (0, 0, -1), (1, 0, 0)
FEET = (90, 210, 330)
def screw(p, d, n, dia, m=10): return [rod(p, d, n, dia/2, m=m), rod(p, tuple(-a for a in d), dia, dia*.78, m=12)]
def post(x, y, a0, a1, r, r0=0, m=16): return rod((x, y, a0), UP, a1-a0, r, r0, m=m)
def down(d): return (0, 0, -d)                                                                      # in from above, as the engine stands on its cart
def bbox(x0, x1, *r): return [box(x0, x1, *r), box(-x1, -x0, *r)]                                   # the same box on both sides
def quad(pts, z0, z1): return [prism(pts, "z", z0, z1), prism([(-x, y) for x, y in pts], "z", z0, z1)]
def spots(piece, where):
    """Puts a piece at (bearing turned to, offset) places that no even ring gives."""
    piece.placed = []
    for deg, o in where:
        T = turned(O, UP, deg); piece.placed.append(Placed(piece, tuple(a+b for a, b in zip(kit._mv(T[0], o), T[1])), T[0]))
    return piece
def plate(pts, r, z0, z1, slope=0, m=96):
    """Flat plate with a round hole in the middle, drawn with its hole. slope: how far in from the edge its lower side rises at 15 degrees."""
    area = sum(a[0]*b[1]-b[0]*a[1] for a, b in zip(pts, pts[1:]+pts[:1])); pts = pts if area > 0 else pts[::-1]; E = []; t = math.tan(math.radians(15)); k = math.cos(math.radians(15))
    for a, b in zip(pts, pts[1:]+pts[:1]): n = math.dist(a, b); E.append((-(b[1]-a[1])/n, (b[0]-a[0])/n, a))
    inside = lambda x, y: min(u*(x-a[0])+v*(y-a[1]) for u, v, a in E)
    def depth(p): i = inside(p[0], p[1]); q = min(p[2]-z0, z1-p[2], i, math.hypot(p[0], p[1])-r); return min(q, (p[2]-z0-(slope-i)*t)*k) if slope else q
    A = sorted({2*math.pi*j/m for j in range(m)} | {math.atan2(y, x) % (2*math.pi) for x, y in pts}); A.append(A[0]+2*math.pi)
    def edge(a, cut=0): c, s = math.cos(a), math.sin(a); return min(((u*q[0]+v*q[1]+cut)/(u*c+v*s) for u, v, q in E if u*c+v*s < -1e-9), default=9)
    at = lambda a, d, z: (d*math.cos(a), d*math.sin(a), z); fs = []; lo = z0+slope*t
    for a, b in zip(A, A[1:]):
        e, f = edge(a), edge(b); g, h = (edge(a, slope), edge(b, slope)) if slope else (e, f)
        fs += [("soft", [at(a, r, z1), at(b, r, z1), at(b, f, z1), at(a, e, z1)]), ("soft", [at(a, r, z0), at(b, r, z0), at(b, h, z0), at(a, g, z0)]), ("soft", [at(a, e, lo), at(b, f, lo), at(b, f, z1), at(a, e, z1)]), ("soft", [at(a, r, z0), at(b, r, z0), at(b, r, z1), at(a, r, z1)]),
               [at(a, e, z1), at(b, f, z1)], [at(a, e, lo), at(b, f, lo)], [at(a, r, z1), at(b, r, z1)], [at(a, r, z0), at(b, r, z0)]]
        if slope: fs += [("soft", [at(a, g, z0), at(b, h, z0), at(b, f, lo), at(a, e, lo)]), [at(a, g, z0), at(b, h, z0)]]
    return kit._hull([v for f in fs for v in (f[1] if f[0] == "soft" else f)], depth, fs)
def arc(r, a0, a1, z, step=10): n = max(1, round(abs(a1-a0)/step)); return [pol(a0+(a1-a0)*i/n, r, z) for i in range(n+1)]

# --- the numbers ---------------------------------------------------------------------------------------------------
FL0, FL1, BASE, RIM = .165, .190, (-.360, -.340), (-.385, -.360)       # joint flange; base plate; the round rim under it that the barrel grips
SEAM = -30                                                             # the barrel's seams are at this bearing and opposite: 15 degrees from the nearest M16 screw
MID = SEAM+90                                                          # so its two windows look at bearings 60 and 240
WIN = (-.86, -.63, 26)                                                 # a window: lowest, highest, half its width in degrees
M16 = ring_of(12, 15)
FUEL, GAS = (.18, .18), (-.18, -.18)
FUELPTS = [tuple(plus((*FUEL, 0), pol(a, .055))) for a in (45, 135, 225, 315)]; GASPTS = [tuple(plus((*GAS, 0), pol(a, .055))) for a in (90, 210, 330)]
CORNER = FUELPTS[2]                                                    # the fuel flange's inner corner: the valve's pad for the actuator leaves only 18 mm under it, too little for a screw from below
BOLTED = [p for p in FUELPTS+GASPTS if p != CORNER]
PLUG, POWER, SOCK = (0, .34), (0, -.44), -.18                          # fuel plug, power plug, height of the rear socket
ARM, WIRE = .386, -.500                                                # the wiring loom runs round at this radius and height
FOOT = [(s*.525, t*q) for s in (1, -1) for t in (1, -1) for q in (.165, .203)]+[(s*.33, q) for s in (1, -1) for q in (.314, -.432)]   # screws from the frame into the flange
TOPS = [(s*.62, t*q) for s in (1, -1) for t in (1, -1) for q in (.07, .17)]+[(s*x, .3475) for s in (1, -1) for x in (.30, .42)]+[(s*x, -.4675) for s in (1, -1) for x in (.12, .36)]   # base plate into the frame

pages = [
    Page("t1", "Stub axles", "lower over the taper", "bench", "Set both side plates on their axles first.", "Each axle stands on its flat tongue, a cone pointing up. The heavy plate drops over it and stops dead: the cone fits.", extra=8),
    Page("t2", "Axle nuts", "spin on, then torque", "bench", "Tighten both axle nuts first.", "A nut as big as a dinner plate goes on by hand. Five small screws through it do the pulling: a click on each, and the axle can't move.", extra=6),
    Page("t3", "Fuel plug", "press and screw", "bench", "Put the fuel plug together first.", "Press the valve with a thumb and it opens; let go and it shuts itself. The top's plug will do just that.", waits=[], extra=4),
    Page("t4", "Joint flange", "crane and spring ring", "engine cart", "Lay the joint flange on the engine cart first.", "The face the top will sit on, lying face down. Two plugs drop in, fuel at the front, power at the back, and the round air way stands up in its groove.", waits=["t2", "t3"]),
    Page("t5", "Side plates", "screws", "engine cart", "Screw both side plates to the joint flange first.", "The axles stick out left and right: now it has a shape."),
    Page("t6", "Cross beams", "slide down and drive pins", "engine cart", "Slide both cross beams into the side plates first.", "Each beam's ends slide down slots in the plates, then a pin through each joint: a box that no longer twists."),
    Page("t7", "Fuel pipe and rear socket", "push and thread", "engine cart", "Fit the rear socket first.", "The pipe disappears down a channel in the front beam. At the back a finger-thick loom clicks on the power plug and meets the big socket that faces the spine."),
    Page("t8", "Base plate", "crane and screws", "engine cart", "Screw down the base plate first.", "The box is closed and the air way trapped without a screw of its own. The round rim on top is what the barrel will grip."),
    Page("t9", "Pump brackets", "hook over and screw", "engine cart", "Fit all three pump brackets first.", "The fuel elbow plugs into its pipe and leans inward. Three stirrups stand up round the air way, the front one astride the elbow."),
    Page("t10", "Pump in", "hoist and bolts", "engine cart", "Bolt the pump to its three brackets first.", "The pump comes down between the stirrups; its inlet slides over the elbow's nose and squeezes the seal by itself.", extra=60),
    Page("t11", "Wiring loom", "press into clips", "engine cart", "Press the loom into its five clips first.", "The loom goes right round the pump, a tail for every place that needs a wire. A short lead reaches in to the speed sensor."),
    Page("t12", "Under the chamber", "reach up inside", "engine cart", "Hang the six flange screws in the chamber first.", "Land the chamber on the service forks and release the lifting frame. Fit six screws from below, hook the clip nut over the inner corner and plug the lead into the actuator.", extra=60),
    Page("t13", "Pump meets chamber", "lower by crane, wind up", "engine cart", "Tighten all seven flange screws first.", "Seat both seals on the pump. Land the chamber on the four cart shoes and release the lifting frame. Connect the lead, wind the six screws from their tips and drive the corner screw into its clip nut.", extra=80),
    Page("t14", "Barrel", "close from both sides", "engine cart", "Close the barrel and push in both long pins first.", "Last sight of the works. Two halves close round them and grip the rim; a long pin runs down each seam like a door hinge.", extra=6),
    Page("t15", "Twelve big screws", "torque in a star", "engine cart", "Tighten the twelve big screws first.", "Tighten all twelve screws and prove the barrel carries the chamber before lowering and clearing the cart shoes.", extra=8),
    Page("t16", "Outside leads", "plug", "engine cart", "Plug in both igniters and the pressure sensor first.", "A socket block fills the notch in each side of the barrel; short leads run past the big ring to the igniters and the sensor."),
    Page("t17", "Armour ring", "fit the arcs, drive pins", "engine cart", "Close the armour ring first.", "Four arcs on four posts, each one's tongue in the next one's fork, a pin through each pair: a ring."),
    Page("t18", "Last spin and covers", "fingertip, then quarter turns", "engine cart", "Turn the pump by a fingertip, then close both windows first.", "Reach in through the window: the turbine still turns freely. Then the covers, four quarter turns each. The crane lifts the engine off and turns it the right way up.", extra=75),
]

# --- side plate, beams, flange, base plate -------------------------------------------------------------------------------
side = [box(.62, .64, -.25, .25, -.34, .125), box(.62, .64, -.136, .136, .125, FL0), box(.60, .64, -.21, .21, -.34, -.30), rod((.545, 0, 0), R3, .095, .163, m=48), box(.545, .62, -.030, .030, -.205, -.14), box(.60, .62, -.21, .21, .085, .105)]
for t in (1, -1): side += [box(.58, .64, *sorted((t*.21, t*.25)), -.34, .125), box(.545, .60, *sorted((t*.145, t*.172)), .085, FL0), box(.505, .545, *sorted((t*.145, t*.222)), .143, FL0)]
# The frame the user chose, B: forged relief on every outside, 26 to 34 deep. Below A +0.10, clear of the band's keepers.
LOW, TOP = -.318, .076                                                 # middle lines of the lower and upper rail
def outside(k):
    """A beam's outside: edge frame, a post at each bend, uprights, two slanting ribs a bay that carry the push up to the flange, gussets. k as in beam()."""
    y, x1, T, x0 = (.360, .480, .262, .068) if k > 0 else (-.480, .460, .285, .104); H, m = .032, (x0+x1)/2; out = []
    A, B = (x1, abs(y)), (.628, T); L = math.dist(A, B); d = [(q-p)/L for p, q in zip(A, B)]; n = (-d[1], d[0]); mit = math.tan(math.acos(n[1])/2)
    for s in (1, -1):
        wall = lambda u, v, h: (s*u, y+k*h, v); end = lambda u, v, h: (s*(A[0]+d[0]*u+n[0]*h), k*(A[1]+d[1]*u+n[1]*h), v)
        if k > 0: out += [g for v, w in ((LOW, .044), (TOP, .040)) for g in rib(wall, (x0, v), (x1-.010, v), w, H, swell=0)]
        out += rib(wall, (x0, LOW-.022+.004), (x0, TOP+.020-.004), .036, H, swell=0)
        out += [g for v, w in ((LOW, .044), (TOP, .040)) for g in rib(end, (.010, v), (L-.006, v), w, H, H-.006, swell=0)]+rib(end, (L-.022, LOW-.018), (L-.022, TOP+.016), .034, H-.006, swell=0)
        post_ = [wall(x1-.026, 0, -SINK)[:2], wall(x1-.022, 0, H)[:2], wall(x1+(H+.002)*mit-.005, 0, H+.002)[:2], end(-(H+.002)*mit+.005, 0, H+.002)[:2], end(.022, 0, H)[:2], end(.026, 0, -SINK)[:2]]
        out.append(prism(post_, "z", LOW-.022, TOP+.020))
        out += [g for x in ((x0+m)/2+.002, (m+x1)/2-.002) for g in rib(wall, (x, LOW+.010), (x, TOP-.010), .022, .026)]+[g for x in (x0+.008, x1-.008) for g in rib(wall, (x, LOW+.012), (m, TOP-.014), .024, .028)]
        out += [web(wall, [(x, LOW+.016), (x+q*.086, LOW+.016), (x, LOW+.102)], .016) for x, q in ((x1-.014, -1), (x0+.014, 1))]+[web(end, [(.014, LOW+.016), (L-.034, LOW+.016), (.014, LOW+.110)], .016), web(end, [(.014, TOP-.016), (L-.034, TOP-.016), (.014, TOP-.110)], .016)]
        lean = .066 if k > 0 else .038; out.append(loft(*[[end(u+q*j, z, h) for q, h in ((-1, i), (1, i), (1, i-.020), (-1, i-.020))] for z, i, u, j in ((.100, -.001, .088, .042), (FL0, .010-lean, .088, .026))]))      # a knee from the slanting end in to the flange, behind the band's lip
    if k < 0: out += [g for v, w in ((LOW, .044), (TOP, .040)) for g in rib(lambda u, v, h: (u, y-h, v), (-x1+.010, v), (x1-.010, v), w, H, swell=0)]
    return out
SINK = kit.SINK
def flank(u, v, h): return (.64+h, u, v)
DOWEL = [(t*.229, -.12) for t in (1, -1)]
side += [g for t in (1, -1) for g in rib(flank, (t*.231, LOW-.004), (t*.231, .096), .036, .030, swell=0)]+rib(flank, (-.230, LOW-.001), (.230, LOW-.001), .040, .030, swell=0)
side += [kit._put(lathe([(.637, .156, .204, .666, .156, .204), (.666, .156, .204, .674, .156, .197)], 40, sec=(0, 116)), turned(O, (0, 1, 0), 90))]      # open at the top, where the band's keepers reach in
side += [rod((.637, *p), R3, .031, .0210, m=20) for p in DOWEL]
for a_ in (-90, -118, -62, -146, -34):
    c_, q_ = math.cos(math.radians(a_)), math.sin(math.radians(a_)); far = min(.300/abs(q_), .214/max(1e-6, abs(c_))); side += rib(flank, (.194*c_, .194*q_), (far*c_, far*q_), .024, .030, .026)
side += [g for t in (1, -1) for g in rib(flank, (t*.150, .070), (t*.216, .078), .026, .026)]
sidecut = [rod((.640, *p), R3, .06, .0130, m=16) for p in DOWEL]      # a way in for the dowel and its punch
def tenon(y, k): return [x for a in ((.602, .618, *sorted((y, y-k*.0145))), (.592, .628, *sorted((y-k*.0145, y-k*.0285)))) for x in bbox(*a, -.34, .12)]
def beam(y, k):
    """A cross beam: wall 12 mm thick with a thick edge under the base plate, ribs, feet on the flange, slanting ends, a T to slide in each side plate. y: its outer face, k: 1 in front, -1 behind."""
    q = lambda a, b: sorted((y-k*a, y-k*b)); x1 = .48 if k > 0 else .46; T = .2505
    end = [(x1, y-k*.018), (.598, k*T), (.628, k*T), (.628, k*(.262 if k > 0 else .285)), (x1, y)]
    return [*bbox(.05, x1, *q(0, .012), -.31, .125), *bbox(.05, .41, *q(0, .012), .125, FL0), *bbox(.05, x1, *q(0, .025), -.34, -.31), *bbox(.05, .29, *q(.012, .055), .150, FL0), *[g for x in (.17, .285) for g in bbox(x, x+.012, *q(.012, .055), -.31, .150)],
            *bbox(.30, .36, *q(0, .065), .143, FL0), *bbox(.285, .315, *q(0, .025), .105, .135), *bbox(.41, x1, *q(0, .025), .105, .125), *quad(end, -.34, .125), *tenon(k*T, k), *outside(k)]
fore = beam(.36, 1)+[*bbox(.03, .05, .285, .36, -.34, FL0), box(-.05, .05, .285, .306, -.34, FL0)]
aft = beam(-.48, -1)+[box(-.05, .05, -.48, -.468, -.31, .08), box(-.05, .05, -.48, -.469, -.34, -.31)]+[box(s*.056-.014, s*.056+.014, -.470, -.455, SOCK-.075, SOCK+.075) for s in (1, -1)]
slot = [b for t in (1, -1) for b in (box(.6015, .6185, *sorted((t*.234, t*.26)), -.35, .125), box(.5915, .6285, *sorted((t*.2215, t*.2365)), -.35, .125))]
def tap(pts, a0, a1, r=.0062): return [post(x, y, a0, a1, r, m=10) for x, y in pts]
OCT = [(.69, .15), (.43, .41), (-.43, .41), (-.69, .15), (-.69, -.27), (-.43, -.53), (.43, -.53), (.69, -.27)]
FRAME = [(.64, .25), (.48, .36), (-.48, .36), (-.64, .25), (-.64, -.275), (-.465, -.48), (.465, -.48), (.64, -.275)]

# Under the base plate, B again: an inner rail 50 in from the edge, clear of the sunk screws, and ribs from the rim out to it. Only on two of the four wings:
# the barrel's halves close along bearings 60 and 240 and pass right under the other two, whose ribs stand on the upper side instead, inside the box.
def under(u, v, h): return (u, v, BASE[0]-h)
def above(u, v, h): return (u, v, BASE[1]+h)
def runs(at, pts, w, h, swell=0): return [g for a, b in zip(pts, pts[1:]) for g in rib(at, a, b, w, h, swell=swell)]+[prism([at(x+w*.62*math.cos(i*math.pi/4), y+w*.62*math.sin(i*math.pi/4), 0)[:2] for i in range(8)], "z", *sorted((at(0, 0, -SINK)[2], at(0, 0, h)[2]))) for x, y in pts[1:-1]]
RAILS = ([(.590, .085), (.590, -.257), (.442, -.430), (.310, -.430)], [(-.590, -.085), (-.590, .224), (-.464, .310), (-.375, .310)])
base = [g for r in RAILS for g in runs(under, r, .032, .030)]
base += [g for a, b in (((.462, -.120), (.580, .010)), ((.412, -.226), (.580, -.110)), ((.408, -.236), (.512, -.342)), ((.338, -.340), (.440, -.424)),
                        ((-.462, .120), (-.580, -.010)), ((-.412, .226), (-.580, .110)), ((-.402, .245), (-.528, .260)), ((-.365, .285), (-.455, .304))) for g in rib(under, a, b, .024, .026)]
base += [g for a, b in (((.300, .020), (.570, .020)), ((.265, .150), (.560, .235)), ((.215, .215), (.420, .295)), ((.170, -.255), (.225, -.405)), ((.270, -.150), (.560, -.235))) for s in (1, -1) for g in rib(above, (s*a[0], a[1]), (s*b[0], b[1]), .022, .026)]

# --- one barrel half, about bearing MID ----------------------------------------------------------------------------------
def wallpart(segs, a0, a1, m=None): return lathe(segs, m or max(2, round(abs(a1-a0)/5)), sec=(MID+(a0+a1)/2, (a1-a0)/2))       # bearings from the middle of the half
W0, W1, WA = WIN; BLK = 30                                                                                               # the socket block's notch, from the middle: bearing 90
KN = ((-.500, -.420), (-.610, -.500), (-.720, -.610), (-.830, -.720), (-.900, -.830))                                          # the five knuckles of a seam, one half's and the other's in turn
half = [wallpart([(-.400, .395, .440, -.3865, .395, .440), (-.3865, .427, .440, -.3705, .427, .440), (-.3705, .407, .440, -.3605, .407, .440)], -89.9, 89.9, 36),              # the grip round the rim
        wallpart([(W1, .432, .440, -.400, .432, .440)], -88.4, 88.4, 36), wallpart([(-.880, .432, .440, W0, .432, .440)], -88.4, 88.4, 36), wallpart([(W0, .432, .440, W1, .432, .440)], -88.4, -WA), wallpart([(W0, .432, .440, W1, .432, .440)], WA, 88.4),
        wallpart([(-.905, .432, .440, -.880, .432, .440)], -88.4, BLK-5), wallpart([(-.905, .432, .440, -.880, .432, .440)], BLK+5, 88.4),
        wallpart([(-.930, .352, .4195, -.905, .352, .4195)], -89.9, 89.9, 36), wallpart([(-.930, .4195, .440, -.905, .4195, .440)], -89.9, BLK-5), wallpart([(-.930, .4195, .440, -.905, .4195, .440)], BLK+5, 89.9),
        wallpart([(-.565, .404, .433, -.535, .404, .433)], -88.4, 88.4, 36)]
half += [wallpart([(-.905, .402, .433, -.400, .402, .433)], a-.8, a+.8, 1) for a in (-86, -60, -37, 37, 60, 86)]                      # upright ribs
half += [wallpart([(z0, .420, .430, z1, .420, .430)], -WA, WA) for z0, z1 in ((W0, W0+.020), (W1-.020, W1))]+[wallpart([(W0, .420, .430, W1, .420, .430)], *a, 1) for a in ((-WA, -WA+2.4), (WA-2.4, WA))]       # the ledge the cover lies on
half += [wallpart([(z0, .420, .433, z1, .420, .433)], -WA-1.6, WA+1.6) for z0, z1 in ((W0-.012, W0), (W1, W1+.012))]+[wallpart([(W0, .420, .433, W1, .420, .433)], *sorted((s*WA, s*(WA+1.6))), 1) for s in (1, -1)]
half += [wallpart([(z0, .422, .440, z1, .422, .440)], *sorted((s*88.3, s*91.4)), 1) for s, ks in ((1, KN[::2]), (-1, KN[1::2])) for z0, z1 in [(a+.0006, b-.0006) for a, b in ks]]
half += [spin([rod((.404, 0, -.55), R3, .032, .022, m=20)], a) for a in (45, 135)] and [g for a in (45, 135) for g in spin([rod((.404, 0, -.55), R3, .032, .022, m=20)], a)]
# Outside, B: two bands, a deep frame round the window that runs up to the upper band, a post beside each seam, an A of slanting ribs in each bay. All stay 6 inside the armour arcs, 52 clear of the armour posts.
def onwall(b, r, z): return pol(MID+b, r, z)
def band(z0, z1, a0, a1, r, d=.0028): return wallpart([(z0, .434, .4370, z0+d, .434, r), (z0+d, .434, r, z1-d, .434, r), (z1-d, .434, r, z1, .434, .4370)], a0, a1)
def upright(b, z0, z1, w, r): e = math.degrees(w/2/.44); f = e-math.degrees((r-.44)*kit.DRAFT/.44); return chunk([onwall(b+s*q, *p) for s in (1, -1) for q, g in ((e, .435), (f, r)) for p in ((g, z0), (g, z1))])
def slant(a, b, w, r, n=3):
    """A rib across the round wall from (bearing, height) a to b, in n flat lengths, one solid."""
    up = w/2*math.hypot(1, (b[1]-a[1])/(math.radians(b[0]-a[0])*.44)); cut = [(a[0]+(b[0]-a[0])*i/n, a[1]+(b[1]-a[1])*i/n) for i in range(n+1)]; thin = (r-.44)*kit.DRAFT*up/w*2
    return [chain([[onwall(c, g, z+s*q) for s in (1, -1) for g, q in ((.435, up), (r, up-thin))] for c, z in cut])]
BAND, RIB, UPTO, DOWNTO = .464, .462, (-.4500, -.4140), (-.9030, -.8640)
half += [band(*UPTO, -88, 88, BAND), band(*DOWNTO, -88, BLK-6.5, BAND), band(*DOWNTO, BLK+6.5, 88, BAND), band(-.8785, DOWNTO[1], BLK-7, BLK+7, BAND), band(W1+.0035, W1+.0300, -30, 30, RIB)]
half += [upright(b, DOWNTO[1]-.006, UPTO[0]+.006, w, RIB) for b, w in ((-84.6, .026), (-29.2, .024), (29.2, .024), (84.6, .026))]
half += [g for m_, f_ in ((-57, -26), (-57, 23), (57, 26), (57, -19.5)) for g in slant((m_+.12*f_, UPTO[0]+.004), (m_+f_, DOWNTO[1]-.004), .022, RIB-.002)]+slant((26, W1+.024), (3, UPTO[0]+.004), .022, RIB-.002)
STUDS = [(a, z) for a in (-24.4, 24.4) for z in (W0+.0115, W1-.0115)]
def studslot(r0, r1): return [g for a, z in STUDS for g in spin([box(r0, r1, -.0044, .0044, z-.0095, z+.0095)], MID+a)]
halfcut = [post(*pol(a, .39)[:2], -.94, -.90, .0081, m=12) for a in M16]+[post(*pol(a, .431)[:2], -.94, -.41, .0053, m=12) for a in (SEAM, SEAM+180)]+[g for a in (45, 135) for g in spin([rod((.40, 0, -.55), R3, .05, .0081, m=12)], a)]+studslot(.41, .431)
halfcut += [rod((s*.027, .40, -.917), (0, 1, 0), .03, .0031, m=8) for s in (1, -1)]+[post(*pol(SEAM, .431, 0)[:2], -.94, -.90, .001)]
PINEND = plus(pol(150, .431), pol(240, .034))[:2]; halfcut.append(post(*PINEND, -.94, -.90, .0031, m=8)); halfcut.append(post(*kit._mv(turned(O, UP, 180)[0], (*PINEND, 0))[:2], -.94, -.90, .0031, m=8))

# An armour arc, bearing 2 to 88: a channel open to the barrel, two flanges and a web, solid at its post and at both joints, a stiffener between.
def ring_(z0, z1, r0, a0, a1): return lathe([(z0, r0, .500, z1, r0, .500)], max(1, round((a1-a0)/5)), sec=((a0+a1)/2, (a1-a0)/2))
ARC = [ring_(-.565, -.535, .4855, 2.1, 87.9), ring_(-.565, -.5575, .470, 2.1, 87.9), ring_(-.5425, -.535, .470, 2.1, 87.9), ring_(-.565, -.535, .470, 39.5, 50.5), ring_(-.565, -.535, .470, 2.1, 6.5), ring_(-.565, -.535, .470, 83.5, 87.9)]+[ring_(-.560, -.540, .474, a-.8, a+.8) for a in (17.5, 28.5, 61.5, 72.5)]
LOOM = [pipe(arc(ARM, 270, 90, WIRE), .006, m=8), pipe(arc(ARM, 270, 360, WIRE), .006, m=8), pipe([(0, -.372, -.425), (0, -ARM, -.450), (0, -ARM, -.866)], .006, m=8), pipe([(0, ARM, WIRE), (0, ARM, -.866)], .006, m=8), pipe([(ARM, 0, WIRE), (ARM, 0, -.795)], .006, m=8),
        spin([rod((ARM, 0, -.625), UP, .125, .006, m=8), rod((ARM, 0, -.640), UP, .024, .009, m=12)], 150), [post(0, -.372, -.430, -.3865, .0245, .0200)], [post(0, s*ARM, -.8835, -.860, .009, m=12) for s in (1, -1)], [post(ARM, 0, -.812, -.780, .009, m=12)]]
SPEED = spin([rod((.0815, 0, -.7205), R3, .020, .0095, m=12)]+pipe([(.10, 0, -.7205), (ARM, 0, -.7205), (ARM, 0, -.655)], .004, m=8)+[rod((ARM, 0, -.6640), UP, .0235, .009, m=12)], 150)
LEAD = [rod(pol(45, .066, -.95), pol(45, 1), .0255, .013, m=12)]+pipe([pol(45, .068, -.95), (.030, .010, -.937), (.200, 0, -.935), (.325, 0, -.9185), (.327, 0, -.885), (ARM, 0, -.860), (ARM, 0, -.835)], .004, m=8)+[post(ARM, 0, -.838, -.8125, .009, m=12)]
SENSOR = [post(.011, .4305, -.940, -.9185, .006, m=10)]+pipe([(.011, .4305, -.938), (.018, .4290, -.958), pol(84, .402, -.984), pol(78, .368, -.984), *arc(.361, 72, 36, -.9705), pol(30, .350, -.980), pol(30, .350, -1.186), pol(30, .336, -1.19)], .004, m=8)+spin([rod((.302, 0, -1.19), R3, .036, .016, .0125, m=14), rod((.3185, 0, -1.19), R3, .020, .013, m=12)], 30)

two = (2, O, UP); half_turn = dict(around=two)
pieces = [
    # t1
    Piece("BP-203", "Stub axle", "t1", [rod((.485, 0, 0), R3, .060, .100, m=40), rod((.545, 0, 0), R3, .090, .120, r2=.150, m=48), rod((.635, 0, 0), R3, .235, .150, m=48), box(.870, .900, -.050, .050, -.1410, .1410)], "The whole engine hangs and pushes on these two; its flat tongue is what the swivel drive turns", "Its cone is pulled into the side plate by the axle nut", "Stands on its tongue on the bench",
          cut=[rod((.48, 0, 0), R3, .17, .070), rod((.64, 0, 0), R3, .22, .120), box(.57, .63, -.0121, .0121, .118, .16)], way=[(-.45, 0, 0)], carry="two-hand", mat="steel", made="forged titanium", apart=(.34, 0, 0), **half_turn),
    Piece("BP-204", "Axle key", "t1", [box(.5705, .6295, -.012, .012, .118, .150)], "Keeps the tongue upright: axle and plate can only go together one way", "Trapped in its slot in axle and plate", "Lies in its slot", way=[(0, 0, .10)], mat="brass", made="hardened steel", carry="pocket", apart=(.20, 0, .10), **half_turn),
    Piece("BP-202", "Side plate", "t1", side, "Carries an axle and ties flange, beams and base plate together", "The cone of its axle; screws and slots to the rest", "Sits on the cone",
          cut=[rod((.545, 0, 0), R3, .090, .120, r2=.150, m=48), rod((.52, 0, 0), R3, .03, .12), rod((.634, 0, 0), R3, .02, .1502), box(.565, .66, -.0122, .0122, .05, .1505), *slot, rod((.54, 0, -.176), R3, .04, .0041), *tap(FOOT[:4], .13, .17, .0063), *tap(TOPS[:4], -.35, -.312, .0062)]+[rod((.58, t*.229, -.12), R3, .08, .0060, m=10) for t in (1, -1)]+sidecut,
          way=[(-.40, 0, 0)], carry="two-hand", mat="dark", made="forged titanium", apart=(.10, 0, 0), **half_turn),
    # t2
    Piece("BP-205", "Thrust ring", "t2", [rod((.537, 0, 0), R3, .008, .148, .1012, m=40)], "A hard face for the small screws to push on", "Trapped under the axle nut", "Lies on the side plate", way=[(-.25, 0, 0)], mat="brass", made="hardened steel", apart=(-.02, 0, 0), **half_turn),
    Piece("BP-206", "Axle nut", "t2", [rod((.495, 0, 0), R3, .041, .148, .1001, m=12)], "Pulls the axle's cone into the plate", "Thread on the axle; five screws through it push it back off the ring, so it grips", "Its thread, spun on by hand", cut=[box(.49, .54, -.0085, .0085, -.16, -.139)]+[g for p in [(.124*math.sin(math.radians(a)), .124*math.cos(math.radians(a))) for a in ring_of(5)] for g in (rod((.49, *p), R3, .06, .0051, m=10), rod((.49, *p), R3, .0072, .0084, m=14))],
          way=[(-.25, 0, 0)], carry="two-hand", mat="dark", made="steel", apart=(-.09, 0, 0), **half_turn),
    spots(Piece("H-10040", "Screw M10×40", "t2", screw((.497, 0, .124), R3, .040, .010), "Pushes on the thrust ring and stretches the axle's thread tight", "Threads in the axle nut", "Its thread", way=[(-.12, 0, 0)], tool="torque wrench", mat="yellow", carry="pocket", apart=(-.17, 0, 0)), [(0, O)]),
    Piece("BP-207", "Lock plate", "t2", [box(.520, .545, -.018, .018, -.192, -.1520), box(.520, .535, -.008, .008, -.1525, -.1405)], "Its tooth sits in a notch of the axle nut, so the nut can't turn back", "One screw to the side plate", "Its tooth in the notch", cut=[rod((.51, 0, -.176), R3, .04, .0042)], way=[(-.15, 0, 0)], mat="ochre", made="steel", carry="pocket", apart=(-.13, 0, -.03), **half_turn),
    Piece("H-08040", "Screw M8×40", "t2", screw((.520, 0, -.176), R3, .040, .008), "Holds the lock plate", "Threads in the side plate", "Its thread", way=[(-.12, 0, 0)], tool="torque wrench", mat="yellow", carry="pocket", apart=(-.19, 0, -.03), **half_turn),
    # t3 fuel plug, lying mouth up on the bench
    Piece("BP-215", "Fuel plug body", "t3", [post(*PLUG, .168, .187, .0398, m=32), post(*PLUG, .118, .168, .0195, m=24), post(*PLUG, .094, .118, .0138, m=20)], "The fuel from the top's tank comes in here", "A spring ring in the joint flange", "Lies on the bench", cut=[post(*PLUG, .1695, .20, .0258), post(*PLUG, .142, .18, .0147), post(*PLUG, .08, .15, .0100), post(*PLUG, .1035, .1065, .02, .0121)], way=[(0, 0, .2)], mat="green", made="stainless steel", carry="pocket", apart=(0, .16, 0)),
    Piece("BP-217", "Valve spring", "t3", [post(*PLUG, .1425, .1715, .0135, .0085)], "Pushes the valve shut", "Trapped behind the valve", "Stands in the body", way=[(0, 0, .15)], mat="yellow", made="spring steel", carry="pocket", apart=(0, .16, .065)),
    Piece("BP-216", "Fuel valve", "t3", [post(*PLUG, .1718, .1775, .0190), post(*PLUG, .1500, .1718, .0060), post(*PLUG, .1775, .1865, .0110)], "Shuts by itself when the top comes off, so no fuel runs out; the top's plug pushes it open", "Trapped under the seat ring", "Stands on its spring", way=[(0, 0, .15)], mat="brass", made="bronze", carry="pocket", apart=(0, .16, .105)),
    Piece("OR-038", "Round seal Ø38", "t3", [post(*PLUG, .1775, .1812, .0190, .0150)], "The valve shuts against it", "Squeezed under the seat ring", "Lies on the valve", way=[(0, 0, .15)], mat="rubber", made="rubber", carry="pocket", apart=(0, .16, .135)),
    Piece("BP-218", "Seat ring", "t3", [post(*PLUG, .1812, .1868, .0256, .0145, m=24)], "Holds valve and spring in", "Screws into the body", "Its thread", way=[(0, 0, .15)], mat="steel", made="steel", carry="pocket", apart=(0, .16, .165)),
    # t4
    Piece("BP-201", "Joint flange", "t4", [plate(OCT, .270, FL0, FL1, .040)], "The top sits on it and the clamp band grips its sloping edge", "Twelve screws from the frame", "Lies on the engine cart's four pads", cut=[rod((0, 0, .160), UP, .0112, .2768, m=48), post(*PLUG, .160, .1872, .0400, m=24), post(*PLUG, .1652, .1681, .0425, m=24), post(*PLUG, .180, .20, .0350), post(*POWER, .160, .20, .0302), *[post(x, -.06, .160, .195, .0125) for x in (-.58, .58)], *tap(FOOT, .160, .1845), *tap([(-.038, -.44), (.038, -.44)], .160, .175, .0031)],
          way=[(0, 0, .2)], carry="crane", mat="frame", made="forged aluminium", apart=(0, 0, .52)),   # it lies there first: the kit, with both axle units already in place, brings it to them; joining() lowers them onto it
    Piece("R-80", "Spring ring Ø80", "t4", [post(*PLUG, .1655, .1678, .0420, .0300, m=24)], "Keeps the fuel plug in the flange", "Snaps into a groove", "Its own spring", way=[down(.2)], mat="steel", made="spring steel", carry="pocket", apart=(0, .16, -.05)),
    Piece("BP-222", "Power plug", "t4", [post(*POWER, FL0, FL1, .030, m=24), box(-.045, .045, -.468, -.412, .155, FL0), post(*POWER, .115, .155, .022, m=20)], "Gives the fan and the lights in the top their power", "Two screws to the flange", "Its shoulder on the flange", cut=tap([(-.038, -.44), (.038, -.44)], .15, .17, .0032), way=[down(.2)], mat="red", made="steel and plastic", carry="pocket", ready="Sealed connector, 90 mm", apart=(0, -.16, .30)),
    Piece("H-06016", "Screw M6×16", "t4", screw((.038, -.44, .155), UP, .016, .006), "Holds the power plug", "Threads in the flange", "Its thread", at=[O, (-.076, 0, 0)], way=[down(.1)], tool="torque wrench", mat="yellow", carry="pocket", apart=(0, -.16, .22)),
    Piece("OR-552", "Round seal Ø552", "t4", [rod((0, 0, .168), UP, .003, .2762, .2702, m=48)], "Keeps the air way tight against the flange", "Squeezed by the base plate", "Lies in the flange's groove", way=[down(.4)], mat="rubber", made="rubber", apart=(0, 0, .435)),
    Piece("BP-210", "Air way", "t4", [rod((0, 0, -.3510), UP, .5190, .2760, .2700, m=56)], "Leads the fan's air through the middle of the frame to the pump and the fire", "Trapped between flange and base plate, a seal at each end", "Stands in the flange's groove", way=[down(.6)], carry="two-hand", mat="cockpit", made="aluminium", apart=(0, 0, .18)),
    # t5
    Piece("H-12040@side", "Screw M12×40", "t5", screw((*FOOT[0], .143), UP, .040, .012), "Holds the side plate to the flange", "Threads in the flange", "Its thread", at=[(x-FOOT[0][0], y-FOOT[0][1], 0) for x, y in FOOT[:8]], way=[down(.2)], tool="torque wrench", mat="yellow", carry="pocket", apart=(0, 0, .25)),
    # t6
    Piece("BP-208", "Fore beam", "t6", fore, "Front wall of the box; the fuel pipe runs in its channel, the band's front keepers screw into it", "Its ends slide in the side plates' slots, a pin through each", "Its slots", cut=[*tap(FOOT[8:], .13, .17, .0063), *tap(TOPS[8:], -.35, -.312)]+[rod((s*.30, .33, .12), (0, 1, 0), .04, .0042) for s in (1, -1)]+[rod((s*.57, .229, -.12), (s, 0, 0), .08, .0060, m=10) for s in (1, -1)], way=[down(.50)], carry="two-hand", made="forged aluminium", apart=(0, .30, 0)),
    Piece("BP-209", "Aft beam", "t6", aft, "Rear wall of the box; carries the rear socket, the band's rear keepers screw into it", "Its ends slide in the side plates' slots, a pin through each", "Its slots", cut=[*tap(FOOT[8:], .13, .17, .0063), *tap(TOPS[8:], -.35, -.312), rod((0, -.50, SOCK), (0, 1, 0), .06, .0555)]+[rod((s*.30, -.50, .12), (0, 1, 0), .06, .0042) for s in (1, -1)]+[rod((s*x, -.50, SOCK+t*x), (0, 1, 0), .06, .0042) for s in (1, -1) for t in (1, -1) for x in (.056,)]+[rod((s*.57, -.229, -.12), (s, 0, 0), .08, .0060, m=10) for s in (1, -1)],
          way=[down(.50)], carry="two-hand", made="forged aluminium", apart=(0, -.40, 0)),
    Piece("D-12040", "Dowel 12×40", "t6", [rod((.600, .229, -.12), R3, .040, .006, m=12)], "Locks a beam's end in the side plate", "Driven through plate and beam", "Tight in its hole", mirror="xy", way=[(.12, 0, 0)], tool="mallet", mat="brass", made="hardened steel", carry="pocket", apart=(.30, 0, 0)),
    Piece("H-12040@beam", "Screw M12×40", "t6", screw((*FOOT[8], .143), UP, .040, .012), "Holds the beam to the flange", "Threads in the flange", "Its thread", at=[(x-FOOT[8][0], y-FOOT[8][1], 0) for x, y in FOOT[8:]], way=[down(.52)], tool="torque wrench", mat="yellow", carry="pocket", apart=(0, 0, .25)),
    # t7
    Piece("OR-028", "Round seal Ø28", "t7", [post(*PLUG, .1035, .1065, .0142, .0121)], "Seals the fuel plug's tail in the pipe", "Squeezed in its groove", "Stretched into its groove", way=[down(.55)], mat="rubber", made="rubber", carry="pocket", apart=(0, .16, -.09)),
    Piece("BP-219", "Fuel pipe", "t7", [post(*PLUG, -.3848, .1175, .0190, .0140, m=20)], "Brings the fuel down past the frame", "Plugs over the fuel plug's tail; the elbow holds it there", "Its fit on the tail", way=[down(.55)], mat="green", made="stainless steel", apart=(0, .16, -.12)),
    Piece("BP-223", "Socket housing", "t7", [rod((0, -.488, SOCK), (0, -1, 0), .068, .062, .0503, m=32), box(-.070, .070, -.488, -.480, SOCK-.070, SOCK+.070)], "Holds the rear socket clear of the frame, where the spine's line can reach", "Four screws to the aft beam", "Its flange against the beam", cut=[rod((0, -.60, SOCK), (0, 1, 0), .2, .0503)]+[rod((s*.056, -.50, SOCK+t*.056), (0, 1, 0), .06, .0042) for s in (1, -1) for t in (1, -1)], way=[(0, -.2, 0)], made="aluminium", apart=(0, -.55, 0)),
    Piece("H-08025@housing", "Screw M8×25", "t7", screw((.056, -.488, SOCK-.056), (0, 1, 0), .025, .008), "Holds the socket housing", "Threads in the aft beam", "Its thread", at=[(x, 0, z) for x in (0, -.112) for z in (0, .112)], way=[(0, -.12, 0)], tool="torque wrench", mat="yellow", carry="pocket", apart=(0, -.68, 0)),
    Piece("BP-225", "Upper loom", "t7", pipe([(0, -.44, .088), (0, -.405, .055), (0, -.372, 0), (0, -.372, -.350)], .008, m=8)+pipe([(0, -.372, SOCK), (0, -.445, SOCK)], .008, m=8)+[post(*POWER, .083, .142, .0275, .0222, m=20), post(*POWER, .083, .114, .0225, m=20), rod((0, -.4515, SOCK), (0, 1, 0), .022, .030, m=20), post(0, -.372, -.412, -.345, .0198, m=20)], "Joins the rear socket to the power plug and to the engine's own wiring", "Cap over the power plug's tail; the rear socket and the base plate hold it", "Its cap", way=[down(.55)], mat="red", made="rubber and copper", carry="pocket", apart=(0, -.17, -.02)),
    Piece("BP-224", "Rear socket", "t7", [rod((0, -.570, SOCK), (0, 1, 0), .118, .050, m=32), rod((0, -.570, SOCK), (0, 1, 0), .0135, .058, m=32)], "The spine's coiled power line plugs in here", "Thread in the housing", "Its thread", way=[(0, -.2, 0)], cut=kit.contacts((0, -.571, SOCK), (0, 1, 0), .001+kit.CONTACT[3], play=kit.CONTACT[4]), mat="ochre", made="steel and plastic", carry="pocket", ready="Sealed connector, 118 mm", apart=(0, -.86, 0)),
    # t8
    Piece("OR-552@base", "Round seal Ø552", "t8", [rod((0, 0, -.3540), UP, .003, .2762, .2702, m=48)], "Keeps the air way tight against the base plate", "Squeezed by the base plate", "Lies on the air way's edge", way=[down(.4)], mat="rubber", made="rubber", apart=(0, 0, -.13)),
    Piece("BP-212", "Base plate", "t8", [plate(FRAME, .270, *BASE), lathe([(RIM[0], .285, .405, -.372, .285, .405), (-.372, .285, .405, RIM[1], .285, .405)], 64), lathe([(RIM[0], .404, .425, -.372, .404, .425)], 64)]+base, "Closes the box; its round rim takes the barrel's push", "Sixteen screws to side plates and beams", "Its weight, on the frame",
          cut=[rod((0, 0, -.3540), UP, .02, .2768, m=48), post(*PLUG, -.39, -.33, .0194), post(0, -.372, -.39, -.33, .0205), *tap(TOPS, -.37, -.33, .0064), *tap(TOPS, -.37, -.348, .0102), *tap([(s*.033, .34) for s in (1, -1)], -.39, -.362, .0041)]+[post(*plus(pol(b, .335), pol(b+90, s*.084))[:2], -.39, -.359, .0062, m=10) for b in FEET for s in (1, -1)],
          way=[down(.40)], carry="crane", mat="frame", made="forged aluminium", apart=(0, 0, -.22)),
    Piece("H-12035@base", "Screw M12×35", "t8", screw((*TOPS[0], -.348), UP, .035, .012), "Holds the base plate; its head is sunk so the barrel slides over", "Threads in side plates and beams", "Its thread", at=[(x-TOPS[0][0], y-TOPS[0][1], 0) for x, y in TOPS], way=[down(.2)], tool="torque wrench", mat="yellow", carry="pocket", apart=(0, 0, -.33)),
    # t9
    Piece("BP-220", "Fuel elbow", "t9", [post(*PLUG, -.392, -.352, .0137, m=20), box(-.0445, .0445, .318, .362, -.392, -.385)]+pipe([(*PLUG, -.390), (*PLUG, -.4115), (0, .18, -.4115), (0, .18, -.42)], .0190, m=20)+[post(0, .18, -.470, -.3935, .0325, m=28)], "Leads the fuel inward to the pump's inlet", "Two screws to the base plate; its two ends plug in", "Its spigot in the pipe", cut=[post(*PLUG, -.41, -.34, .010), post(0, .18, -.48, -.41, .022), post(*PLUG, -.3680, -.3650, .02, .0121), post(0, .18, -.4590, -.4550, .04, .0296), *tap([(s*.033, .34) for s in (1, -1)], -.40, -.38, .0042)], way=[down(.25)], mat="green", made="stainless steel", apart=(0, .16, -.47)),
    Piece("OR-028@elbow", "Round seal Ø28", "t9", [post(*PLUG, -.3680, -.3650, .0142, .0121)], "Seals the elbow in the fuel pipe", "Squeezed in its groove", "Stretched into its groove, before the elbow goes in", mat="rubber", made="rubber", carry="pocket", apart=(0, .16, -.42)),
    Piece("H-08025@elbow", "Screw M8×25", "t9", screw((.033, .34, -.392), UP, .025, .008), "Holds the fuel elbow", "Threads in the base plate", "Its thread", at=[O, (-.066, 0, 0)], way=[down(.15)], tool="torque wrench", mat="yellow", carry="pocket", apart=(0, .16, -.62)),
    Piece("OR-066", "Round seal Ø66", "t9", [post(0, .18, -.4590, -.4550, .0333, .0296, m=24)], "Seals the elbow in the pump's inlet", "Squeezed in its groove", "Stretched into its groove, before the elbow goes in", mat="rubber", made="rubber", carry="pocket", apart=(0, .16, -.69)),
    Piece("BP-214", "Pump bracket", "t9", [box(.300, .370, *sorted((s*.045, s*.105)), -.397, -.385) for s in (1, -1)]+[box(.300, .370, *sorted((s*.045, s*.0625)), -.565, -.397) for s in (1, -1)]+[box(.300, .370, -.0625, .0625, -.600, -.565)], "A foot of the pump screws to it", "Two screws to the base plate", "Two pegs of its screws", cut=[post(.340, 0, -.61, -.56, .0062, m=10)]+[post(.335, s*.084, -.40, -.38, .0064, m=10) for s in (1, -1)]+[rod((.355, s*.054, -.4985), R3, .03, .0041, m=8) for s in (1, -1)],
          way=[down(.25)], made="titanium", apart=(.10, 0, -.42)),
    Piece("H-12035@bracket", "Screw M12×35", "t9", screw((.335, .084, -.397), UP, .035, .012), "Holds a pump bracket", "Threads in the base plate", "Its thread", way=[down(.2)], tool="torque wrench", mat="yellow", carry="pocket", apart=(.10, 0, -.50)),
    # t10
    Piece("W-12", "Washer M12", "t10", [post(.340, 0, -.6230, -.6202, .012, .0064)], "Spreads the screw's pull", "Under its screw", "Lies on the pump's foot", around=(3, O, UP), way=[down(.2)], mat="steel", made="steel", carry="pocket", apart=(.10, 0, -.62)),
    Piece("H-12040@foot", "Screw M12×40", "t10", screw((.340, 0, -.6230), UP, .040, .012), "Holds the pump by a foot", "Threads in the bracket", "Its thread", around=(3, O, UP), way=[down(.2)], tool="torque wrench", mat="yellow", carry="pocket", apart=(.10, 0, -.66)),
    # t11
    Piece("BP-226", "Wire clip", "t11", [rod((.3565, 0, -.4985), R3, .0140, .004, m=8), box(.3702, .3742, -.007, .007, -.512, -.489), box(.3742, .3915, -.007, .007, -.4925, -.489), box(.3885, .3915, -.007, .007, -.5075, -.4925), box(.3875, .3915, -.007, .007, -.5085, -.5075)], "Holds the loom clear of everything that turns or gets hot", "Its peg presses into a pump bracket", "Its peg", way=[(.08, 0, 0)], mat="yellow", made="spring steel", carry="pocket", apart=(.20, 0, -.55)),
    Piece("BP-227", "Lower loom", "t11", [g for part in LOOM for g in part], "Wires for igniters, sensors and the fuel valve's actuator", "A cap on the upper loom, five clips", "Its cap", way=[down(.45)], mat="red", made="rubber and copper", apart=(0, 0, -.80)),
    Piece("BP-221", "Speed lead", "t11", SPEED, "Tells how fast the pump turns", "Plugs at both ends", "Its plugs", way=[pol(150, .35)], mat="glass", made="rubber and copper", carry="pocket", apart=pol(150, .25, -.80)),
    # t12
    Piece("BP-228", "Flange screw", "t12", [post(*FUELPTS[0][:2], -.914, -.886, .0050, m=12), post(*FUELPTS[0][:2], -.920, -.914, .0075, m=6)], "Pulls a pipe flange of pump and chamber together. The key fits in its tip, because a wrench can't get at the head", "M10 thread in the pump's flange, wound from the pump's side", "Hangs by its head in the chamber's flange", cut=[post(*FUELPTS[0][:2], -.892, -.88, .0029, m=6)],
          at=[(x-FUELPTS[0][0], y-FUELPTS[0][1], 0) for x, y, _ in BOLTED], way=[down(.012)], tool="torque wrench", mat="yellow", made="steel", carry="pocket", apart=(0, 0, -1.08)),
    Piece("BP-241", "Clip nut", "t12", [post(*CORNER[:2], -.921, -.9142, .0075, .0040, m=6), *spin([box(.1705, .194, -.0055, .0055, -.921, -.9185), box(.1705, .1755, -.0055, .0055, -.9185, -.9025)], 45)], "Takes the one screw that has no room from below", "Thread for the M8 screw", "Its springy ear hooks over the flange's corner", way=[pol(225, .06)], mat="ochre", made="spring steel", carry="pocket", apart=pol(225, .12, -1.08)),
    Piece("BP-229", "Actuator lead", "t12", LEAD, "Brings the fuel valve's actuator out to the loom", "Cap on the actuator, plug in the loom", "Its cap", way=[down(.30)], mat="red", made="rubber and copper", carry="pocket", apart=(0, 0, -.74)),
    # t13
    Piece("OR-080", "Round seal Ø80", "t13", [post(*FUEL, -.9013, -.8987, .040, .0335, m=24)], "Keeps the high-pressure fuel in", "Squeezed between the two flanges", "Lies on the pump's flange", way=[down(.2)], mat="rubber", made="rubber", carry="pocket", apart=(0, 0, -.96)),
    Piece("BP-230", "Gas seal", "t13", [post(*GAS, -.9013, -.8987, .040, .0315, m=24)], "Keeps the hot gas in; rubber would burn", "Crushed between the two flanges", "Lies on the pump's flange", way=[down(.2)], mat="copper", made="soft copper", carry="pocket", apart=(0, 0, -.96)),
    Piece("H-08035", "Screw M8×35", "t13", screw((*CORNER[:2], -.884), DN, .035, .008), "Pulls the fuel flange's inner corner together", "Through the pump's flange into the clip nut", "Its thread", way=[(0, 0, .05)], tool="torque wrench", mat="yellow", carry="pocket", apart=pol(225, .12, -.99)),
    # t14
    Piece("BP-231", "Barrel half", "t14", half, "Carries the fire's push from the chamber to the frame, and leads the air down round the pump", "Grips the base plate's rim; two long pins down the seams, twelve screws below", "Its groove on the rim", cut=halfcut, around=two, way=[pol(MID, .55)], carry="two-hand", mat="dark", made="forged aluminium", apart=pol(MID, .40, -1.10)),
    Piece("BP-232", "Seam pin", "t14", [post(*pol(150, .431)[:2], -.940, -.425, .0049, m=12), rod((*pol(150, .431)[:2], -.9352), pol(240, 1), .044, .0045, m=8)], "Holds the two halves together like a door hinge", "Runs through five knuckles; its bent end is screwed to the flange", "Its fit in the knuckles", cut=[post(*PINEND, -.95, -.92, .0032, m=8)], around=two, way=[down(.55)], mat="steel", made="hardened steel", apart=(*pol(150, .30)[:2], -1.10)),
    Piece("H-06016@pin", "Screw M6×16", "t14", screw((*PINEND, -.9397), UP, .016, .006), "Keeps the long pin in", "Threads in the barrel's flange", "Its thread", around=two, way=[down(.12)], tool="torque wrench", mat="yellow", carry="pocket", apart=(*pol(150, .30)[:2], -1.20)),
    # t15
    Piece("W-16", "Washer M16", "t15", [post(*pol(15, .39)[:2], -.9630, -.9602, .015, .0083)], "Spreads the screw's pull", "Under its screw", "Lies on the chamber's ring", around=(12, O, UP), way=[down(.2)], mat="steel", made="steel", carry="pocket", apart=down(1.30)),
    Piece("H-16055", "Screw M16×55", "t15", screw((*pol(15, .39)[:2], -.9630), UP, .055, .016), "Holds the chamber to the barrel; all the push goes through this ring", "Threads in the barrel's flange", "Its thread", around=(12, O, UP), way=[down(.2)], tool="torque wrench", mat="yellow", carry="pocket", apart=down(1.36)),
    # t16
    Piece("BP-233", "Socket block", "t16", [box(-.034, .034, .4205, .4372, -.930, -.882), box(-.025, .025, .373, .4205, -.904, -.884)], "Brings two wires out through the barrel's edge", "Two screws to the barrel's flange; the loom's tail plugs in behind", "Its tongue in the notch", cut=[post(s*.011, .4305, -.935, -.918, .0062, m=10) for s in (1, -1)]+[rod((s*.027, .40, -.917), (0, 1, 0), .05, .0031, m=8) for s in (1, -1)]+[rod((s*.027, .4275, -.917), (0, 1, 0), .05, .0048, m=10) for s in (1, -1)],
          around=two, way=[(0, .15, 0)], mat="ochre", made="steel and plastic", carry="pocket", ready="Sealed connector, 68 mm", apart=(0, .38, -1.10)),
    Piece("H-06016@block", "Screw M6×16", "t16", screw((.027, .4275, -.917), (0, -1, 0), .016, .006), "Holds a socket block", "Threads in the barrel's flange", "Its thread", around=two, at=[O, (-.054, 0, 0)], way=[(0, .10, 0)], tool="torque wrench", mat="yellow", carry="pocket", apart=(0, .47, -1.10)),
    Piece("BP-234", "Igniter lead", "t16", [post(-.011, .4305, -.940, -.9185, .006, m=10)]+pipe([(-.011, .4305, -.938), (-.011, .4295, -.958), (-.004, .405, -.985), (0, .362, -1.0), (0, .350, -1.0)], .004, m=8)+[rod((0, .306, -1.0), (0, 1, 0), .036, .0145, .0111, m=14), rod((0, .3305, -1.0), (0, 1, 0), .022, .0120, m=12)], "Takes the spark's current past the chamber's ring", "Plugs at both ends", "Its plugs", around=two, way=[(0, .06, -.03), (0, 0, -.03)], mat="red", made="rubber and copper", carry="pocket", apart=(0, .33, -1.25)),
    Piece("BP-235", "Sensor lead", "t16", SENSOR, "Tells the pilot's screen that the fire burns", "Plugs at both ends", "Its plugs", way=[(.05, .13, -.03), (0, 0, -.03)], mat="glass", made="rubber and copper", carry="pocket", apart=(.26, .33, -1.28)),
    # t17
    Piece("BP-236", "Armour post", "t17", spin([rod((.412, 0, -.55), R3, .029, .0080, m=12), rod((.4403, 0, -.55), R3, .0295, .0150, m=6)], 45), "Holds the armour ring clear of the barrel", "Thread M16 in the barrel's rib", "Its thread", cut=spin([rod((.43, 0, -.55), R3, .05, .0051, m=10)], 45), around=(4, O, UP), way=[pol(45, .12)], tool="torque wrench", mat="steel", made="steel", carry="pocket", apart=pol(45, .46, -1.10)),
    Piece("BP-237", "Armour arc", "t17", ARC+[lathe([(-.5545, .470, .500, -.5455, .470, .500)], 2, sec=(90, 2.2))]+[lathe([(z, .470, .500, z+.0100, .470, .500)], 2, sec=(.15, 2.2)) for z in (-.565, -.545)], "The lower armour's ribs grip over the ring it makes", "One sunk screw to its post, a pin through each joint", "Its tongue in the next one's fork", cut=spin([rod((.46, 0, -.55), R3, .05, .0052, m=10), rod((.4899, 0, -.55), R3, .03, .0085, m=12)], 45)+[post(*pol(a, .485)[:2], -.57, -.53, .0041, m=10) for a in (0, 90)],
          around=(4, O, UP), way=[pol(45, .15)], mat="frame", made="steel", apart=pol(45, .60, -1.10)),
    Piece("H-10035@arc", "Screw M10×35", "t17", spin(screw((.4899, 0, -.55), (-1, 0, 0), .035, .010), 45), "Holds an armour arc; its head is sunk so the armour slides over", "Threads in the post", "Its thread", around=(4, O, UP), way=[pol(45, .12)], tool="torque wrench", mat="yellow", carry="pocket", apart=pol(45, .74, -1.10)),
    Piece("D-08030", "Dowel 8×30", "t17", [post(*pol(90, .485)[:2], -.565, -.535, .004, m=10)], "Joins two arcs", "Driven through fork and tongue", "Tight in its hole", around=(4, O, UP), way=[down(.12)], tool="mallet", mat="brass", made="hardened steel", carry="pocket", apart=pol(90, .20, -1.20)),
    # t18
    Piece("BP-239", "Window seal", "t18", [wallpart([(z0, .430, .432, z1, .430, .432)], -WA+.1, WA-.1) for z0, z1 in ((W0+.0005, W0+.020), (W1-.020, W1-.0005))]+[wallpart([(W0+.0005, .430, .432, W1-.0005, .430, .432)], *a, 1) for a in ((-WA+.1, -WA+2.4), (WA-2.4, WA-.1))], "Keeps the air in", "Squeezed under the cover", "Lies on the window's ledge", cut=studslot(.42, .44), around=two, way=[pol(MID, .15)], mat="rubber", made="rubber", carry="pocket", apart=pol(MID, .60, -1.10)),
    Piece("BP-238", "Window cover", "t18", [wallpart([(W0+.0006, .4320, .4395, W1-.0006, .4320, .4395)], -WA+.1, WA-.1)], "Closes the window; opened again to reach the pump's flange screws", "Four quarter-turn studs", "Lies in the window", cut=studslot(.42, .44)+[g for a, z in STUDS for g in spin([rod((.4355, 0, z), R3, .01, .0085, m=12)], MID+a)], around=two, way=[pol(MID, .18)], mat="ochre", made="titanium", apart=pol(MID, .72, -1.10)),
    spots(Piece("BP-240", "Quarter-turn stud", "t18", [rod((.4355, 0, 0), R3, .0044, .0080, m=16), rod((.4120, 0, 0), R3, .0240, .0040, m=10), rod((.4150, -.009, 0), (0, 1, 0), .018, .0030, m=8)], "Holds the cover: press, turn a quarter, and its cross pin catches behind the ledge", "Its cross pin behind the ledge", "Pressed in its slot", way=[(.10, 0, 0)], tool="hand", mat="yellow", made="steel", carry="pocket", apart=(.86, 0, -1.10)), [(MID+h+a, (0, 0, z)) for h in (0, 180) for a, z in STUDS]),
]
def one(pn): return next(p for p in pieces if p.pn == pn)
JACK = one("H-10040"); JACK.placed = []
for s in (0, 180):
    for a in ring_of(5): A, B = turned(O, UP, s), turned(O, R3, a); JACK.placed.append(Placed(JACK, O, kit._mm(A[0], B[0])))
spots(one("BP-214"), [(b, O) for b in FEET]); spots(one("H-12035@bracket"), [(b, (0, t, 0)) for b in FEET for t in (0, -.168)])
for pn in ("W-12", "H-12040@foot"): spots(one(pn), [(b, O) for b in FEET])
spots(one("BP-226"), [(b, (0, t*.054, 0)) for b, t in ((210, 1), (210, -1), (330, 1), (330, -1), (90, 1))])

fits = [("BP-235", "H-16055", "the lead is soft and bends round the screw heads on its way in; at rest joining() checks it"),
        ("BP-226", "BP-227", "the loom is pressed past the clip's springy lip"),
        *[("BP-240", b, "its cross pin goes in through a slot, turned a quarter from home: quarter() checks it") for b in ("BP-231", "BP-238", "BP-239")],
        ("BP-217", "BP-216", "the spring is wound round the valve's stem and drawn as a tube")]
SUB = kit.Sub("thrust", "Thrust frame: axles, frame, barrel, and pump and chamber joined", (201, 249), (-.90, .90, -.57, .50, -1.21, .19), pages, pieces, fits=fits, view=(35, 18), units=2)

# --- pump and chamber go in ----------------------------------------------------------------------------------------------
PUMP, CHAMB = ([q for p in m.pieces for q in p.placed] for m in (PU, CH)); IDS = [p.id for p in pages]
def mine(a, b): return [q for p in pieces if a <= IDS.index(p.page)+1 <= b for q in p.placed]
def say(q): return f"{q.key} {q.piece.name}"
def clash(A, B, way, why, skip=()):
    """Every piece of A moved along `way` (ending at rest) against every piece of B."""
    bad, seen = [], set()
    for o in [*kit._steps([*way, O]), O]:
        for a in A:
            for b in B:
                if (a.key, b.key) in seen or (a.key, b.key) in skip: continue
                v = meet(a, b, o, 700 if o == O else 300)
                if v: seen.add((a.key, b.key)); bad.append(f"{why}: {say(a)} meets {say(b)} by {v*1000:.1f} mm, {[round(x, 3) for x in o]} from its place")
    return bad
FIRST = {"OR-080", "BP-230"}                                    # the two seals of t13: laid on the pump's flanges before the chamber comes down on them, so against the chamber only their place counts
SOFT = {"BP-234", "BP-235"}                                     # leads that bend on their way in: only their place is checked
def later(first, B, why, there=()):
    """My pieces from page `first` on, each along its own way, against a neighbour that is already there."""
    bad = []
    for q in mine(first, 99): bad += clash([q], B, [] if q.key in SOFT or q.key in there else [q.turn(w) for w in q.piece.way[:-1]], why, {(q.key, b.key) for b in B} if q.key == "BP-240" else ())
    return bad
def screwpath(p, c, clear):
    """Way of a flange screw into the hanging chamber: up from below beside the flange, over it, round the pipe if it must, down into its hole."""
    a0 = math.degrees(math.atan2(p[1]-c[1], p[0]-c[0])); a1 = math.degrees(math.atan2(-c[1], -c[0])); best = []
    for turn in (75, -75, 60, -60, 90, -90, 0):
        n = 8; end = a1+turn; d = (end-a0+180) % 360-180; ring = [plus((*c, .0), pol(a0+d*i/n, .061), (0, 0, 0)) for i in range(n+1)]; up = -.0325
        path = [(ring[-1][0]+math.cos(math.radians(end))*clear, ring[-1][1]+math.sin(math.radians(end))*clear, z) for z in (.30, up)]+[(x, y, up) for x, y, _ in ring[::-1]]+[(p[0], p[1], up), (p[0], p[1], 0)]
        best.append([tuple(a-b for a, b in zip(q, (p[0], p[1], 0))) for q in path])
    return best
def joining():
    bad = clash(mine(1, 2), mine(4, 4), [down(.60)], "axle units onto the flange")+clash(PUMP, mine(1, 9), [down(.60)], "pump going in")+later(10, PUMP, "after the pump")
    hang = one("BP-228").placed
    for i, q in enumerate(hang):                                                                                          # t12, from underneath, into the chamber alone
        c = FUEL if i < 3 else GAS
        if all(clash([q], CHAMB, path[:-1], "") for path in screwpath([(l+h)/2 for l, h in zip(q.lo, q.hi)][:2], c, .055 if i < 3 else .045)): bad.append(f"flange screw {i+1} can't be put into the hanging chamber from below")
    nut = one("BP-241"); bad += clash(nut.placed, CHAMB, [(*pol(225, .06)[:2], .35), pol(225, .06)], "clip nut into the hanging chamber")
    bad += clash(one("BP-229").placed, CHAMB, [(0, 0, .35)], "actuator lead into the hanging chamber")
    gang = CHAMB+hang+nut.placed+one("BP-229").placed; there = mine(1, 11)+mine(13, 13)+PUMP
    bad += clash(gang, there, [down(.60)], "chamber coming down")+later(13, CHAMB, "after the chamber", FIRST)
    return bad
# --- room for hands and tools ----------------------------------------------------------------------------------------------
class Tool:
    def __new__(cls, add): return Piece("BP-249", "tool", "t1", add, "x", "x", "x").placed[0]
def blocked(add, others): t = Tool(add); return [say(q) for q in others if meet(t, q, budget=1500)]
def wrenches():
    bad = []
    for b in FEET:
        x, y, _ = pol(b, .340); hit = blocked([post(x, y, -1.05, -.6375, .0110)], mine(1, 10)+PUMP); bad += [f"no wrench on the pump's foot at {b}: {hit}"] if hit else []
    for i, (x, y, _) in enumerate(FUELPTS+GASPTS):                                                                          # a 5 mm key in the tip, its long arm 60 mm up, swinging outside
        rest = mine(1, 13)+PUMP+CHAMB; free = []; top = -.876 if (x, y) == CORNER[:2] else -.884
        for a in range(0, 360, 10):
            if not blocked([rod((x, y, top), UP, -.844-top, .0030, m=8), bar((x, y, -.844), tuple(plus((x, y, -.844), pol(a, .26))), .007, .007)], rest): free.append(a)
        if i == HIDDEN:                                                                                                      # that one by its head: a flat open spanner, 5 mm thick, slid in over the chamber's ring
            print("  CLASH with pump: the tip of one gas screw is under the gas pipe" + (", though a key gets there after all." if free else "; it is turned by its head.")); z = -.9170
            free = [a for a in range(0, 360, 10) if not blocked([bar(plus((x, y, z), pol(a, -.003), pol(a+90, s*.0100)), plus((x, y, z), pol(a, .012), pol(a+90, s*.0100)), .004, .005) for s in (1, -1)]+[bar(plus((x, y, z), pol(a, .010)), plus((x, y, z), pol(a, .46)), .022, .005)], rest)]
        run = max((sum((a+10*k) % 360 in free for k in range(7)) for a in free), default=0); SWING.append(60 if run >= 7 else 10*(run-1))
        if run < 4: bad.append(f"flange screw {i+1}: the key can't swing 30 degrees ({free})")
    for a in M16:
        x, y, _ = pol(a, .39); hit = blocked([post(x, y, -1.30, -.9635-.0160, .0135)], mine(1, 15)+PUMP+CHAMB); bad += [f"no wrench on the big screw at {a}: {hit}"] if hit else []
    for t, pts, a in ((8, FOOT[:8], .1305), (8, FOOT[8:], .1305), (8, TOPS, -.3605)):                                            # each with only what is there on its page
        n = 5 if pts is not TOPS and pts[0] == FOOT[0] else 6 if pts is not TOPS else 8
        for x, y in pts:
            hit = blocked([post(x, y, a-.75, a, .0095)], mine(1, n)); bad += [f"no wrench on the frame screw at {x, y}: {hit}"] if hit else []
    return bad
SWING, HIDDEN = [], None            # the gas screw whose tip is under the pump's gas pipe
def quarter():
    """The cover's studs go in with the cross pin along the slot, turn a quarter and are held."""
    s = one("BP-240").placed[0]; wall, seal, cov = (one(n).placed[0] for n in ("BP-231", "BP-239", "BP-238")); a, z = STUDS[0]; ax = pol(MID+a, 1); c = pol(MID+a, .43, z); bad = []
    for o in (.05, .03, .02, .01, .005, 0):
        for b in (wall, seal, cov):
            if meet(s.moved(turned(c, ax, 90, tuple(o*v for v in ax))), b, budget=2000): bad.append(f"a cover stud can't go in: {say(b)}")
    if any(meet(s.moved(turned(c, ax, t)), b, budget=2000) for t in range(0, 91, 10) for b in (wall, seal, cov)): bad.append("a cover stud can't turn home")
    if not meet(s.moved(tuple(.005*v for v in ax)), wall, budget=4000): bad.append("the ledge doesn't hold a cover stud")
    return bad
def finger():
    """Through an open window an arm and one finger reach the top edges of the turbine's blades through the openings of the exhaust ring; the pump still spins with everything round it."""
    rest = [q for q in mine(1, 17)+PUMP+CHAMB if q.key != "BP-102"]; blades = [q for q in PUMP if q.key == "BP-102"]; ways = []
    for b in [*range(36, 86, 2), *range(216, 266, 2)]:
        for z in (-.785, -.775):
            tip, knuckle = pol(b, .125, -.8035), pol(b, .215, z)
            if not blocked([rod(knuckle, [q-p for p, q in zip(knuckle, tip)], math.dist(knuckle, tip), .007, m=12), bar(knuckle, pol(b, .48, z+.02), .070, .045)], rest): ways.append(b)
    hub = [q for q in PUMP if q.key in PU.ROTOR]; bad = [] if ways else ["no finger reaches the turbine through a window"]
    for t in range(0, 19, 3): bad += [f"turning the pump: {say(q)} meets {say(m)}" for q in hub for m in mine(1, 18) if meet(q.moved(turned(O, UP, t)), m)]
    print("  A finger reaches the turbine at bearings", sorted(set(ways))) if ways else None; return bad
def tongues():
    """The axles against the README: 0.30 across from 0.50 to 0.90 (thinner where the cone sits inside the frame), the last 30 mm a tongue within 0.05 each side of the middle."""
    bad = []
    for q in one("BP-203").placed:
        s = 1 if q.hi[0] > 0 else -1; probe = lambda x, y, z: q.depth((s*x, y, z)) > -1e-6
        if abs(max(abs(q.lo[0]), abs(q.hi[0]))-.900) > 1e-6 or not probe(.8999, .0499, 0) or not probe(.8701, 0, .1409) or probe(.8701, .0505, 0) or probe(.8999, .0505, .05): bad.append("an axle's tongue isn't the README's")
        if not (probe(.76, .1499, 0) and probe(.86, 0, .1499)) or probe(.80, .1505, 0): bad.append("an axle isn't 0.30 across where the arm grips it")
    return bad
def outline():
    """Every corner of my pieces against the README: waist block, barrel, the taper below it; axles, armour ring, joint flange and rear socket as given there."""
    over = {}; low = [(-.38, .44), (-.95, .44), (-1.20, .36), (-1.38, .36)]
    for p in pieces:
        for q in p.placed:
            for g in p.add:
                for f in g.faces:
                    for v in f[1] if f[0] == "soft" else f:
                        x, y, z = q.put(v); d = 0; r = math.hypot(x, y)
                        if p.pn == "BP-203": d = max(abs(x)-.90, math.hypot(y, z)-.15)
                        elif p.page == "t17": d = max(r-.50, 0 if r < .44 else abs(z+.55)-.015)
                        elif p.pn in ("BP-202", "BP-208", "BP-209") and z < .0985: d = max(abs(x)-.676, y-.394, -y-.514, abs(x)+y-.93, abs(x)-y-1.02)
                        elif p.pn == "BP-212" and z >= -.392: d = max(abs(x)-.64, y-(.44 if r < .4402 else .36), -y-(.44 if r < .4402 else .48), abs(x)+y-.90, abs(x)-y-1.02)
                        elif p.pn == "BP-231" and -.905 < z < -.41: d = r-.465
                        elif z >= -.38: d = max(abs(x)-(.69 if p.pn == "BP-201" else .64), y-(.41 if p.pn == "BP-201" else .44 if r < .4402 else .36), -y-(.53 if p.pn == "BP-201" else .57 if p.pn in ("BP-223", "BP-224", "H-08025@housing") else .44 if r < .4402 else .48), abs(x)+y-.90, abs(x)-y-1.02, z-.19)
                        else: d = r-next((r0+(r1-r0)*(z-z0)/(z1-z0) for (z0, r0), (z1, r1) in zip(low, low[1:]) if z1 <= z <= z0), .44)
                        if .1415 < z < .165 and p.pn != "BP-201" and p.page != "t17" and p.pn != "BP-203": d = max(d, .045-min((.69-abs(x)), .41-y, y+.53, (.84-abs(x)-y)/math.sqrt(2), (.96-abs(x)+y)/math.sqrt(2)))   # room for the band's lip
                        if d > .0015: over[say(q)] = max(over.get(say(q), 0), round(d*1000, 1))
    return [f"{k} stands {v} mm out of the outline" for k, v in over.items()]

# --- pictures --------------------------------------------------------------------------------------------------------------
def view_of(groups, title="", flip=False):
    """A copy for a picture: pieces of several sub-assemblies together, each at its place, or all upside down."""
    ps = []
    for p in groups:
        q = copy.copy(p); q.apart = O; q.placed = [z.moved(turned(O, (0, 1, 0), 180)) if flip else copy.copy(z) for z in p.placed]
        for z in q.placed: z.piece = q
        ps.append(q)
    return kit.Sub("thrust", title, SUB.numbers, SUB.room, pages, ps, view=SUB.view)
def upto(a, b=99, leave=()): return [p for p in pieces if a <= IDS.index(p.page)+1 <= b and p.pn not in leave]
def cart():
    """The engine cart as pale blocks under the upside-down flange, for scale only: four padded arms at the flange's corners, so both plugs and the air way hang free."""
    z = -FL1; pads = [box(*sorted((s*.44, s*.60)), *y, z-.10, z-.001) for s in (1, -1) for y in ((-.30, -.20), (.08, .18))]
    add = pads+[box(*sorted((s*.44, s*.60)), -.42, .30, z-.16, z-.10) for s in (1, -1)]+[box(-.60, .60, *y, z-.22, z-.16) for y in ((-.40, -.30), (.18, .28))]
    add += [rod((s*.52-.025, y, z-.38), R3, .05, .07, m=20) for s in (1, -1) for y in (-.35, .23)]+[box(s*.52-.04, s*.52+.04, y-.03, y+.03, z-.30, z-.22) for s in (1, -1) for y in (-.35, .23)]
    q = Piece("BP-248", "Engine cart", "t1", add, "x", "x", "x", mat="ghost"); return q
FUELS, POWERS = (-.79, .62), (.74, -.58)                       # the fuel line hangs beside the frame on one side of the picture, the power line on the other
LEFT = {"BP-201": (0, 0, 1.30), "OR-552": (0, 0, 1.05), "BP-210": (0, 0, .62), "H-12040@side": (0, 0, .42), "H-12040@beam": (0, 0, .42), "BP-208": (0, .34, 0), "BP-209": (0, -.42, 0), "D-12040": (.34, 0, 0), "BP-203": (.42, 0, 0), "BP-204": (.26, 0, .16), "BP-202": (.12, 0, 0), "BP-205": (-.03, 0, 0), "BP-206": (-.10, 0, 0),
        "H-10040": (-.20, 0, 0), "BP-207": (-.10, 0, -.12), "H-08040": (-.18, 0, -.14), "OR-552@base": (0, 0, -.62), "BP-212": (0, 0, -.82), "H-12035@base": (0, 0, -1.02), "BP-214": (.12, 0, -1.10), "H-12035@bracket": (.12, 0, -1.32),
        **{pn: (*FUELS, z) for pn, z in (("BP-218", 1.36), ("OR-038", 1.27), ("BP-216", 1.17), ("BP-217", 1.05), ("BP-215", .92), ("R-80", .78), ("OR-028", .68), ("BP-219", .42), ("OR-028@elbow", .22), ("BP-220", .02), ("H-08025@elbow", -.12), ("OR-066", -.22))},
        **{pn: (*POWERS, z) for pn, z in (("BP-222", 1.20), ("H-06016", 1.06), ("BP-225", .60), ("BP-223", .05), ("H-08025@housing", -.20), ("BP-224", -.62))}}
RIGHT = {"W-12": (0, 0, 1.74), "H-12040@foot": (0, 0, 1.66), "BP-226": (.10, 0, 1.37), "BP-227": (0, 0, 1.18), "BP-221": (*pol(150, .30)[:2], 1.18), "BP-229": (0, 0, 0.90), "H-08035": (0, 0, 0.79), "OR-080": (0, 0, 0.68), "BP-230": (0, 0, 0.68), "BP-241": (0, 0, 0.54), "BP-228": (0, 0, 0.56),
         "BP-231": pol(MID, .30, -.32), "BP-239": pol(MID, .46, -.32), "BP-238": pol(MID, .60, -.32), "BP-240": (.76, 0, -.32), "BP-232": (*pol(150, -.02)[:2], -.92), "H-06016@pin": (*pol(150, -.02)[:2], -.98), "W-16": down(.92), "H-16055": down(1.0),
         "BP-233": (0, .10, -1.18), "H-06016@block": (0, .22, -1.18), "BP-234": (0, .10, -1.32), "BP-235": (0, 0, -1.36), "BP-236": pol(45, .10, -2.30), "BP-237": pol(45, .24, -2.30), "H-10035@arc": pol(45, .40, -2.30), "D-08030": pol(90, .24, -2.17)}
def spread(title, where, view):
    """A copy with other places for a pulled-apart picture. Each label points at the middle of the face nearest the reader, not at the middle of an open shape."""
    ps = []; a, e = map(math.radians, view); d = (math.sin(a)*math.cos(e), math.cos(a)*math.cos(e), math.sin(e))
    for p in pieces:
        if p.pn not in where: continue
        q = copy.copy(p); q.apart = where[p.pn]; q.placed = [copy.copy(z) for z in p.placed]; ps.append(q)
        for z in q.placed:
            z.piece = q; mids = [[sum(v[i] for v in f[0])/len(f[0]) for i in range(3)] for f in z.faces() if len(f[0]) > 2]
            z.lo = z.hi = tuple(max(mids, key=lambda m: kit._dot(m, d)))
    return kit.Sub("thrust", title, SUB.numbers, SUB.room, pages, ps, view=view)
def pictures():
    from PIL import Image
    S = os.environ.get("SCRATCH") or tempfile.mkdtemp()
    def pair(name, shots, w, h, names=False):
        page = Image.new("RGB", (w*len(shots), h), kit.PAPER)
        for i, (sub, view, fit) in enumerate(shots): kit.draw(sub, f"{S}/{name}{i}.jpg", int(names), view=view, size=(w, h), names=names, fit=fit); page.paste(Image.open(f"{S}/{name}{i}.jpg"), (w*i, 0))
        page.save(os.path.join(kit.HERE, name+".jpg"), quality=88)
    assert not {p.pn for p in pieces} ^ (LEFT.keys() | RIGHT.keys()), {p.pn for p in pieces} ^ (LEFT.keys() | RIGHT.keys())
    pair("thrust-apart", [(spread("The frame, from joint flange to pump brackets", LEFT, (38, 17)), (38, 17), .66), (spread("Where pump and chamber join, and the barrel round them", RIGHT, (-30, 17)), (-30, 17), .62)], 1500, 1900, True)
    if "apart" in sys.argv: return
    on_cart = view_of(upto(1, 9), "The frame, upside down on the engine cart, ready for the pump", True); on_cart.pieces.append(cart())
    pair("thrust-together", [(on_cart, (35, 24), .84), (view_of(pieces, "The finished frame, the right way up"), (35, 16), .84)], 1000, 1000)
    inside = ("BP-231", "BP-232", "H-06016@pin", "BP-233", "H-06016@block")
    ring = copy.copy(CH.one("BP-151")); g = copy.copy(ring.add[0]); R, o = kit.BELL[1]                                      # the screw ring without the tracks behind its wall, whose lines would show through
    g.faces = [f for f in g.faces if all(math.hypot(*kit._mv(tuple(zip(*R)), [c-b for c, b in zip(v, o)])[:2]) > CH.ROUT-.002 for v in (f[1] if f[0] == "soft" else f))]; ring.add = [g, *ring.add[1:]]
    every = PU.pieces+[ring if p.pn == "BP-151" else p for p in CH.pieces]
    pair("engine-together", [(view_of(pieces+every, "One booster engine"), (35, 14), .80), (view_of([p for p in upto(1, 16) if p.pn not in inside]+every, "The same without its barrel: pump above, fire below"), (35, 14), .80)], 1100, 1500)

if __name__ == "__main__":
    if "pictures" in sys.argv: pictures(); sys.exit()                                                                       # look at the pictures without the checks
    quick = "quick" in sys.argv
    bad = tongues()+outline()+quarter()+([] if quick else wrenches()+finger()+joining())
    print("\n".join("  FAIL "+b for b in bad) if bad else "  Quick look only." if quick else "  Pump and chamber go in past my pieces and fit. Every wrench has room; tongues and outlines are the README's; the covers' studs lock.")
    print("  Flange screws, swing of the key in degrees:", SWING) if SWING else None
    print(f"  Weights: thrust {kit.kilos(SUB):.0f} kg, pump {kit.kilos(PU.SUB):.0f} kg, chamber {kit.kilos(CH.SUB):.0f} kg.", ", ".join(f"{p.name} {kit.weight(p):.0f}" for p in pieces if kit.weight(p) > 4))
    if bad and not quick: sys.exit(1)
    if "draw" in sys.argv: pictures(); sys.argv.remove("draw")
    kit.main(SUB)
