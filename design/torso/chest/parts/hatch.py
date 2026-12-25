"""The sternum hatch, shut, in robot axes. `python3 hatch.py [draw]`; the hooks and the whole swing are checked at the end.
Everything is given in the hatch's own frame: (x, s, t) with x to the robot's right, s down the hatch from the hinge line, t outwards from the rim of the chest's tunnel. The frame leans 4 degrees."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit
from kit import Piece, box, rod, bar, ball, _unit
from intake import Axes, Spin, loft, panels
A4 = math.radians(4); H = Axes((0, 2.12, 14.60), (1, 0, 0), (0, -math.sin(A4), -math.cos(A4)), (0, math.cos(A4), -math.sin(A4)))
B, R = H.box, H.rod; vec = H.vec
def slab(x0, x1, st): return loft(*[[H.pt(x, s, t) for s, t in st] for x in (x0, x1)])          # outline in (s, t), pushed along x
P, FITS = [], []
def add(*a, **k): p = Piece(*a, **k); P.append(p); return p
def drill(pns, *cuts):
    for p in P:
        if p.pn in pns: p.cut += cuts
def fits(a, b, why): FITS.extend((p.pn, q.pn, why) for p in P for q in P if kit.short(p.pn) == a and kit.short(q.pn) == b)
def screw(pn, page, pts, d, into, length, targets, way=.05, job="Holds it down", holds="Its thread, started by hand", sunk=False, mirror="", tool="torque wrench", mat="steel"):
    r, h = d/2000, d/1000; back = tuple(-v for v in into); f = R
    sh = [f(q, v, *a) for q in pts for v, a in ((back, (h, .75*h)), (into, (length, r)))]
    for q in pts:
        for m in ((1, -1) if mirror else (1,)):
            q2, i2, b2 = (m*q[0], *q[1:]), (m*into[0], *into[1:]), (m*back[0], *back[1:]); drill(targets, f(tuple(c-w*.0005 for c, w in zip(q2, i2)), i2, length+.002, r), *([f(q2, b2, h+.1, .75*h+.0008)] if sunk else []))
    for j, q in enumerate(pts): add(f"{pn}@{page}{j}", "screw", page, sh[2*j:2*j+2], job, "bolt", holds, [vec(*[way*v for v in back])], mirror=mirror, carry="pocket", tool=tool, mat=mat)
IN, BK, X1 = (0, 0, 1), vec(0, 0, -1), (1, 0, 0)
UP = lambda d: tuple(d*v for v in vec(0, 0, 1)); DN = lambda d: UP(-d)
# --- catch shaft: two hooks, handle arms, springs, inside lever ------------------------------------------------------------
CS, CT, SR = 1.625, .045, .009; sh = lambda x0, x1, r, r0=0: R((x0, CS, CT), X1, x1-x0, r, r0)
bore = sh(-1, 1, SR+.0002)
add("CH-881-A", "Catch shaft", "hooks", [sh(-.4775, .4775, SR)], "Everything in the catch turns with this one shaft", "bush", "The bench", [(0, 0, 0)], mat="steel", carry="two-hand")
HOOK = [B(-.0135, .0135, 1.612, 1.6585, -.0, .040), B(-.0135, .0135, 1.632, 1.6585, -.083, .010), slab(-.0135, .0135, [(1.658, -.0285), (1.6755, -.0285), (1.658, -.049)]), slab(-.0135, .0135, [(1.658, -.0685), (1.6755, -.0685), (1.658, -.083)])]
def pinned(pn, name, page, x, shapes, w, job, mat="frame", carry="hand", r=.019, side=1, cut=()):
    """Something with a hub on the catch shaft, held by a pin driven through hub and shaft."""
    mv = lambda: [R((x-w, CS, CT), X1, 2*w, r)]+shapes
    p = add(pn, name, page, mv(), job, "driven pin", "A tight slide on the shaft", [(side*.30, 0, 0)], cut=[bore, *cut], mat=mat, carry=carry); q = (x, CS-.0195, CT-.0) ; drill([pn, "CH-881-A"], R((x, CS-.05, CT), (0, 1, 0), .1, .003))
    add(f"D-06036@{pn[3:]}", "pin", page, [R((x, CS-.018, CT), (0, 1, 0), .036, .003)], "Locks it to the shaft", "driven pin", "A tap with the mallet", [vec(0, .05, 0)], carry="pocket", tool="mallet", mat="steel")
def shift(shapes, dx):                                                  # the same shapes further along x
    return [loft(*[[(p[0]+dx, *p[1:]) for p in f] for f in s.faces[:2]]) for s in shapes]
pinned("CH-881-C", "Inside lever", "hooks", 0, [B(-.007, .007, 1.594, 1.612, -.062, .040)], .015, "The pilot's way out: lift the red knob and the hooks let go", mat="steel")
for s, n in ((1, "r"), (-1, "l")):
    arm = [B(-.007, .007, 1.541, 1.613, .036, .054), B(-.007, .007, 1.536, 1.554, .0355, .109)]
    pinned(f"CH-881-D@{n}", "Handle arm", "hooks", s*.17, shift(arm, s*.17), .015, "Joins the handle to the shaft", side=s)
for s, n in ((1, "r"), (-1, "l")): pinned(f"CH-881-B@{n}", "Hook", "hooks", s*.30, shift(HOOK, s*.30), .016, "Two teeth: the far one catches first, the near one pulls the hatch home", mat="yellow", side=s)
WIRE, LEG_T = .0021, .0190                                                 # both legs lie in one plane through the shaft, so one spring fits either side: wound up on one, unwound on the other
leg = lambda x0, x1, t: R((min(x0, x1), CS, CT+t), X1, abs(x1-x0), WIRE)
for n, x in (("r", .30), ("l", -.30)): drill([f"CH-881-B@{n}"], R((x-.02, CS, CT+.0139), X1, .04, WIRE+.0005))
BLK = lambda s: (lambda a, b: B(min(a, b), max(a, b), 1.583, 1.667, .016, .072))(s*.455, s*.4993)
for s, n in ((1, "r"), (-1, "l")):
    add(f"CH-882@{n}", "Catch spring", "hooks-ends", [sh(*sorted((s*.36, s*.42)), .016, .0118), leg(s*.306, s*.362, .0139), leg(s*.418, s*.465, LEG_T), R((s*.418, CS, CT+.0139), IN, LEG_T-.0139, WIRE)], "Pushes the hooks down over their strikers", "spring; a leg in the hook's hub, a leg in the shaft block", "It sits on the shaft", [(s*.2, 0, 0)], mat="steel", carry="pocket", made="spring wire")
    add(f"CH-883@c{n}", "Bush", "hooks-ends", [sh(*sorted((s*.4552, s*.4752)), .014, SR+.0002)], "A slippery sleeve for the shaft", "press", "A tight hole", [(s*.2, 0, 0)], mat="brass", carry="pocket", tool="mallet", made="bronze")
    add(f"CH-884@{n}", "Shaft block", "hooks-ends", [BLK(s)], "Carries one end of the shaft", "bolt", "The shaft", [(s*.2, 0, 0)], cut=[sh(-1, 1, SR+.0005), sh(*sorted((s*.40, s*.4753)), .0141), R((min(s*.45, s*.467), CS, CT+LEG_T), X1, .017, WIRE+.0005)], mat="frame")
# --- opener: motor, three rounds of planets, clutch, all in one tube between the hinge arms --------------------------------
OS, OT = .062, .062; ox = lambda x0, x1, r, r0=0, a=0, d=0: R((x0, OS+d*math.cos(math.radians(a)), OT+d*math.sin(math.radians(a))), X1, x1-x0, r, r0); right = lambda d: [(d, 0, 0)]
add("CH-885-A", "Opener motor", "gears", [ox(-.290, -.190, .035), ox(-.190, -.181, .0452), ox(-.181, -.166, .006)], "Drives the opener", "bolt", "The bench", [(-.1, 0, 0)], mat="dark", ready="A sealed electric motor, 124 mm; the fan's motor is the one you wind yourself")
add("CH-885-B", "Ring gear", "gears", [ox(-.1808, -.070, .0457, .0364)], "Teeth on the inside: the planets climb round it", "bolt", "It stands on the motor", right(.2), mat="steel")
screw("H-06016", "gears", [(-.190, OS+.0408*math.cos(math.radians(a)), OT+.0408*math.sin(math.radians(a))) for a in (90, 210, 330)], 6, X1, .016, ["CH-885-A", "CH-885-B"])
add("CH-885-C", "Motor gear", "planets", [ox(-.1805, -.153, .0100)], "A small gear on the motor's shaft", "press", "The motor's shaft", right(.2), mat="steel", carry="pocket", tool="mallet")
P[-1].cut = [ox(-.1806, -.1655, .0062)]
P[0].add = P[0].add
for k in range(3):
    c = -.165+.034*k
    for a in (30, 150, 270): add(f"CH-885-D@{k}{a}", "Planet gear", "planets", [ox(c-.010, c+.010, .0125, .0036, a, .0231)], "Three share the load and roll round the ring", "gear teeth", "The gears around it", right(.25), mat="brass", carry="pocket", made="bronze")
    add(f"CH-885-E@{k}", "Planet carrier", "planets", [ox(c+.0106, c+.0154, .033), *[ox(c-.010, c+.011, .0034, 0, a, .0231) for a in (30, 150, 270)], ox(c+.015, c+.045, .0100)], "Three pins for the planets, and the middle gear of the next round (the last one drives the clutch): each round is almost five times slower and stronger", "gear teeth", "The planets' holes", right(.25), mat="steel", carry="pocket")
CX = -.0640
add("CH-886-A", "Clutch hub", "clutch", [ox(CX, CX+.004, .034), ox(CX, -.0165, .0150)], "The gears turn this", "teeth in a socket", "The last carrier", right(.2), cut=[ox(-.09, -.051, .0102)], mat="steel", carry="pocket")
for k in range(3):
    c = CX+.0042+.0084*k; add(f"CH-886-B@{k}", "Bronze plate", "clutch", [ox(c, c+.004, .034, .0152)], "Turns with the hub", "teeth on the hub", "The hub", right(.2), mat="brass", carry="pocket", made="bronze"); add(f"CH-886-C@{k}", "Steel plate", "clutch", [ox(c+.0042, c+.0082, .0402, .0185)], "Turns with the cup", "tabs in the cup", "The stack", right(.2), mat="steel", carry="pocket")
add("CH-886-D", "Cone spring", "clutch", [ox(-.0344, -.0268, .030, .0152)], "Squeezes the plates: they grip until you pull hard, then slip", "nut", "The hub", right(.2), mat="yellow", carry="pocket", made="spring steel")
add("CH-886-E", "Clutch nut", "clutch", [ox(-.0266, -.0176, .021, .0152)], "Sets how hard the clutch grips", "thread", "Its thread", right(.2), mat="brass", carry="pocket")
add("CH-887-A", "Clutch cup", "cup", [ox(-.0586, -.0110, .0448, .0405), ox(-.0112, -.0050, .0448), ox(-.0052, .018, .020)], "Takes the turn from the steel plates to the shaft", "driven pin", "The plates' tabs", right(.3), cut=[ox(-.0050, .02, SR+.0002)], mat="frame", carry="hand")
add("CH-887-B", "Opener shaft", "cup", [ox(-.0045, .5295, SR)], "Carries the turn out through the hinge arm", "driven pin", "The cup", right(.3), mat="steel")
drill(["CH-887-A", "CH-887-B"], R((.007, OS-.05, OT), (0, 1, 0), .1, .003)); add("D-06036@cup", "pin", "cup", [R((.007, OS-.018, OT), (0, 1, 0), .036, .003)], "Locks the cup to the shaft", "driven pin", "A tap with the mallet", [vec(0, -.05, 0)], carry="pocket", tool="mallet", mat="steel")
add("CH-883@o", "Bush", "tube", [ox(.100, .120, .014, SR+.0002)], "Holds the shaft in the middle", "press", "A tight hole", right(.5), mat="brass", carry="pocket", tool="mallet", made="bronze")
add("CH-887-C", "Shaft disc", "tube", [ox(.1002, .1198, .0457)], "Holds the bush in the middle of the tube", "bolt", "The tube", right(.5), cut=[ox(0, 1, .0141)], mat="frame", carry="pocket")
add("CH-887-D", "Opener tube", "tube", [ox(-.4475, .4475, .050, .0460), *[B(x, x+.006, OS+.0465, OS+.0585, OT-.006, OT+.006) for x in (-.4475, .4415)]], "The dark roller across the hatch's top edge, with the opener inside", "two slots", "The bench", right(1.0), mat="dark", carry="two-hand")
P[-1].way = [(1.0, 0, 0), (0, 0, 0)]
screw("H-06012", "tube", [(x, OS+.050, OT) for x in (-.16, -.09, .110)], 6, (0, -1, 0), .012, ["CH-887-D", "CH-885-B", "CH-887-C"])
ARM = lambda a, b: [R((a, 0, 0), X1, b-a, .028), slab(a, b, [(-.010, .026), (.008, -.0268), (.0278, -.003), (.055, .0148), (.055, .110), (.030, .108)]), slab(a, b, [(.054, .0148), (.31, .0148), (.31, .080), (.115, .116), (.054, .110)])]
for s, n in ((1, "r"), (-1, "l")):
    a, b = sorted((s*.445, s*.490)); w = (s*.15, 0, 0)
    add(f"CH-883@h{n}", "Bush", "hinge-arms", [R((s*.4675-.010, 0, 0), X1, .020, .014, SR+.0002)], "The hatch swings on this", "press", "A tight hole", [w], mat="brass", carry="pocket", tool="mallet", made="bronze")
    add(f"CH-888-{n.upper()}", "Hinge arm", "hinge-arms", ARM(a, b)+[B(*sorted((s*.4895, s*.4995)), .125, .31, .0148, .080)], "Reaches over the seal to the hinge line and holds one end of the tube", "bolt", "The tube's tongue", [w], mat="frame", carry="two-hand",
        cut=[R((-1, 0, 0), X1, 2, SR+.0005), R((s*.4574, 0, 0), (s, 0, 0), .2, .0141), ox(*sorted((s*.40, s*.448)), .0503), B(*sorted((s*.40, s*.448)), OS+.04, OS+.059, OT-.0063, OT+.0063), ox(-1, 1, SR+.0005), ox(*sorted((s*.4551, s*.6)), .0141)])
add("CH-883@a", "Bush", "hinge-arms", [ox(.4552, .4752, .014, SR+.0002)], "Holds the opener's shaft where it comes out", "press", "A tight hole", [(.15, 0, 0)], mat="brass", carry="pocket", tool="mallet", made="bronze")
P[-1], P[-3], P[-2], P[-4], P[-5] = [next(p for p in P[-5:] if p.pn == n) for n in ("CH-883@a", "CH-883@hr", "CH-883@hl", "CH-888-L", "CH-888-R")]
kx = lambda x0, x1, d=0: B(x0, x1, OS-.0025-d, OS+.0025+d, OT+.0055-d, OT+.0115+d); drill(["CH-887-B"], kx(.4988, .5212, .0002))
add("CH-889-A", "Pinion key", "pinion", [kx(.499, .521)], "Makes the pinion turn with the shaft", "key", "Its slot", [(.10, *vec(0, 0, .012)[1:]), vec(0, 0, .012)], mat="yellow", carry="pocket")
add("CH-889-B", "Pinion", "pinion", [ox(.4965, .5235, .0308, SR+.0002)], "Climbs round the fixed gear on the chest and takes the hatch with it", "key", "The shaft", [(.10, 0, 0)], cut=[kx(.4, .6, .0002)], mat="steel", carry="pocket")
drill(["CH-887-B"], ox(.5238, .5262, .02, .008)); add("R-18@p", "ring", "pinion", [ox(.5240, .5260, .0125, .0081)], "Stops the pinion sliding off", "spring ring", "Its groove", [(.05, 0, 0)], mat="steel", carry="pocket", cut=[B(.5, .6, OS, OS+.03, OT-.003, OT+.003)]); fits("R-18", "CH-887-B", "the ring opens to pass over the shaft")
# --- frame, armour ----------------------------------------------------------------------------------------------------------
RIBS = (.36, .54, .70, 1.06, 1.22, 1.42); WX = .5405
rt = [B(-.4995, .4995, -.020, .020, .072, .1318), *[B(*sorted((s*.499, s*.566)), -.012, .012, .074, .086) for s in (1, -1)]]
mvs = lambda q, ds: [loft(*[[tuple(a+b for a, b in zip(p, vec(0, ds, 0))) for p in f] for f in s.faces[:2]]) for s in q]
for k, s0 in enumerate(RIBS): add(f"CH-890-A@{k}", "Cross rib", "frame", mvs(rt, s0), "Stops the armour from bending", "tongue and wedge", "The stand", [DN(.0), vec(0, 0, -.0)], cut=[B(*sorted((s*WX, s*(WX+.0125))), s0-.0045, s0+.0045, 0, .2) for s in (1, -1)], mat="frame", carry="hand")
for s, n in ((1, "r"), (-1, "l")):
    add(f"CH-890-B@{n}", "Side post", "frame", [B(*sorted((s*.500, s*.540)), .12, 1.695, .0140, .0905)], "One long side of the hatch's frame", "tongue and wedge", "The ribs' tongues", [(s*.08, 0, 0)], cut=[B(-1, 1, q-.0123, q+.0123, .0737, .0863) for q in RIBS], mat="frame", carry="two-hand")
    for k, s0 in enumerate(RIBS): add(f"CH-890-C@{n}{k}", "Wedge", "wedges", [loft(*[[H.pt(x, s0+y, t) for x, y in ((s*(WX+.0002), -.0043), (s*(WX+w), -.0043), (s*(WX+w), .0043), (s*(WX+.0002), .0043))] for t, w in ((.050, .0123), (.0955, .0095))])], "Driven through the tongue, it pulls the post tight", "wedge", "A tap", [DN(.06)], mat="yellow", carry="pocket", tool="mallet")
FITS += [(f"CH-890-A@{k}", f"CH-890-B@{n}", "tongue through the post") for k in () for n in "rl"]
def plate(s0, s1, top=False, bot=False):
    a0, a1 = (.14, .04) if top else (s0, s0); b0, b1 = (1.64, 1.74) if bot else (s1, s1); q = [B(-.5, .5, a0, b0, .138, .150)]; two = lambda f: [loft([H.pt(*c) for c in f], [H.pt(c[0], c[1], c[2]-.012) for c in f])]
    for s in (1, -1): q += two([(s*.5, a0, .15), (s*.6, a1, .08), (s*.6, b1, .08), (s*.5, b0, .15)])+[B(*sorted((s*.5885, s*.6)), max(a1, .046), b1, .003, .0705)]
    if top: q += two([(-.5, .14, .15), (.5, .14, .15), (.6, .04, .08), (-.6, .04, .08)])
    if bot: q += two([(-.5, 1.64, .15), (.5, 1.64, .15), (.6, 1.74, .08), (-.6, 1.74, .08)])
    return q
PAN = lambda s0, d=0: B(-.226-d, .226+d, s0+.031-d, s0+.119+d, 0, .3)
add("CH-891-A", "Rubber sheet", "rubber", [B(-.495, .495, .145, 1.635, .1320, .1378)], "Keeps the armour from ringing when something hits it", "glue spots", "Its own weight", [UP(.2)], cut=[PAN(.15, .001), PAN(1.47, .001)], mat="rubber", carry="two-hand", made="rubber")
for c, n, a in (("A", "top", (.04, .5985, True)), ("B", "middle", (.6000, 1.1590)), ("C", "bottom", (1.1605, 1.74, False, True))):
    add(f"CH-892-{c}", f"Armour, {n}", "armour", plate(*a), "What the world sees", "bolt", "Its own weight, then two straps", [UP(.2)], mat="dark", carry="crane" if 0 else "two-hand", made="aluminium armour plate, 12 mm",
        cut=([ox(-.4515, .4515, .0545), *[B(*sorted((s*.4405, s*.5305)), 0, .118, 0, .2) for s in (1, -1)], PAN(.15, .0005)] if c == "A" else [PAN(1.47, .0005)] if c == "C" else []))
AP = [f"CH-892-{c}" for c in "ABC"]
screw("H-10075", "armour-bolts", [(x, s, .072) for s in RIBS for x in (-.40, .40)], 10, IN, .075, [f"CH-890-A@{k}" for k in range(6)]+["CH-891-A"]+AP, job="Pulls armour, rubber and rib together from inside")
# --- into the frame: catch, opener, handles --------------------------------------------------------------------------------
ink = lambda s0: [B(*q, t0, t1) for t0, t1, d in ((.1502, .155, 0),) for q in ((-.28, .28, s0, s0+.034), (-.28, .28, s0+.116, s0+.15), (-.28, -.223, s0+.034, s0+.116), (.223, .28, s0+.034, s0+.116))]+[B(*q, .088, .1503) for q in ((-.226, .226, s0+.031, s0+.034), (-.226, .226, s0+.116, s0+.119), (-.226, -.223, s0+.034, s0+.116), (.223, .226, s0+.034, s0+.116))]+[B(-.226, .226, s0+.031, s0+.119, .0855, .0885)]
SL = [B(s*.17-.0095, s*.17+.0095, s0+.052, s0+.1115, 0, .1) for s in (1, -1) for s0 in (1.47,)]
for s0, n in ((.15, "u"), (1.47, "l")):
    c = s0+.075; add(f"CH-893-A@{n}", "Handle recess", "recess", ink(s0), "An ochre rim round a dark pocket for your fingers", "bolt", "Its rim on the armour", [UP(.1)], cut=[B(s*.17-.0095, s*.17+.0095, s0+.060, s0+.1065, 0, .1) for s in (1, -1)]+[R((.10, s0+.052, 0), IN, .1, .0085)], mat="ochre", carry="hand", made="aluminium")
    add(f"CH-893-B@{n}", "Handle bar", "handles", [R((-.20, c, .1205), X1, .40, .0112)], "What you hold", "bolt", "Your hand", [UP(.08)], mat="ochre", carry="hand", made="steel, ochre")
screw("H-06012", "recess", [(x, s0+.1175-.043, .0855) for s0 in () for x in (0,)], 6, IN, .012, []) if 0 else None
for s, n in ((1, "r"), (-1, "l")): add(f"CH-893-C@{n}", "Bar foot", "handles", [R((s*.17, .225, .0560), IN, .0530, .0075), B(s*.17-.02, s*.17+.02, .200, .256, .0795, .0850)], "Fixes the upper bar, which carries the hatch on the crane", "bolt", "The recess", [DN(.08)], cut=[], mat="steel", carry="pocket")
screw("H-06060", "handles", [(s*.17, .225, .0560) for s in (1, -1)], 6, IN, .060, ["CH-893-C@r", "CH-893-C@l", "CH-893-B@u"], job="Holds the upper bar")
screw("H-06080", "handles", [(s*.17, 1.545, .0350) for s in (1, -1)], 6, IN, .080, ["CH-881-D@r", "CH-881-D@l", "CH-893-B@l"], job="Holds the pull bar")
FITS += [(f"CH-893-A@{n}", a, "the recess goes in first; the arm swings into its slot") for n in "ul" for a in ("CH-881-D@r", "CH-881-D@l")]
screw("H-12060", "catch-in", [(.455, 1.596, .044), (.455, 1.654, .044)], 12, X1, .060, ["CH-884@r", "CH-884@l", "CH-890-B@r", "CH-890-B@l"], mirror="x", job="Holds the shaft block to the post")
screw("H-12060", "opener-in", [(.445, .170, .046), (.445, .270, .046)], 12, X1, .060, ["CH-888-R", "CH-888-L", "CH-890-B@r", "CH-890-B@l"], mirror="x", job="Holds the hinge arm to the post")
drill(["CH-890-B@r", "CH-890-B@l"], *[R((-1, q, t), X1, 2, .006) for q, t in ((1.596, .044), (1.654, .044), (.170, .046), (.270, .046))])      # tapped right through, so one post does both sides
drill(["CH-893-B@u"], *[R((s*.17, .225, .100), IN, .019, .003) for s in (1, -1)]); drill(["CH-893-B@l"], *[R((s*.17, 1.545, .100), IN, .019, .003) for s in (1, -1)])      # the same depth in both bars
# --- lamp, switch, wires, back, seal ----------------------------------------------------------------------------------------
add("CH-894-A", "Shut switch", "lamp", [B(.385, .415, 1.690, 1.716, .0140, .050), R((.40, 1.7085, .0), IN, .0142, .004)], "Its button meets the sill when the hatch is home", "bolt", "Your hand", [DN(.08)], mat="dark", carry="pocket", ready="A sealed switch, 50 mm")
add("CH-894-B", "Shut lamp", "lamp", [R((.10, 1.522, .062), IN, .033, .008), R((.10, 1.522, .062), IN, .0232, .012)], "Glows green in the recess when the hatch is home, dark while it isn't", "thread", "Its hole", [DN(.08)], mat="green", carry="pocket", ready="A sealed lamp, 33 mm")
def line(pts, r): return [rod(H.pt(*a), [q-p for p, q in zip(H.pt(*a), H.pt(*b))], math.dist(a, b)-.0003, r) for a, b in zip(pts, pts[1:])]
add("CH-894-C", "Wires", "lamp", line([(.40, 1.703, .0504), (.40, 1.685, .066), (.40, 1.53, .066), (.40, 1.50, .062), (.10, 1.4950, .062), (-.435, 1.40, .055), (-.435, .33, .050), (-.435, .125, .012), (-.435, .125, .030)][:7], .0035)+line([(.10, 1.495, .062), (.10, 1.5095, .066)], .0035)+line([(-.435, .33, .050), (-.31, .128, .060), (-.303, .080, .062)], .0035)+line([(-.435, .33, .050), (-.485, .335, .040), (-.485, .335, -.012), (-.53, .24, -.045)], .0035), "From the switch to the lamp and the opener, then out to the chest", "plug", "Clips on the frame", [DN(.1)], mat="rubber", carry="pocket", made="wire")
_a, _b = H.pt(-.31, .128, .060), H.pt(-.303, .080, .062); next(p for p in P if p.pn == "CH-887-D").cut.append(rod([p-.1*(q-p) for p, q in zip(_a, _b)], [q-p for p, q in zip(_a, _b)], 1.2*math.dist(_a, _b), .0045))      # the motor's wires go in through a hole of their own
FITS += [("CH-894-C", q, "soft wires, threaded past") for q in ("CH-887-D", "CH-885-A", "CH-888-L", "CH-895-A", "CH-885-B", "CH-882@r", "CH-881-A", "CH-894-A")]
EARLY = [(a, b, "earlier: the gear is on the chest before the hatch comes") for a in ("CH-896", "D-06024@0", "D-06024@180") for b in ("CH-888-R", "CH-889-B", "CH-883@hr")]; FITS += EARLY
add("CH-895-A", "Back plate", "back", [B(-.587, .587, .0605, 1.7365, .0045, .0138)], "Closes the works in; only the hooks, the red lever and the switch's button come through", "bolt", "It lies on the posts", [DN(.12)], mat="cockpit", carry="two-hand", made="aluminium, 9 mm",
    cut=[*[B(s*.30-.017, s*.30+.017, 1.588, 1.682, -.1, .1) for s in (1, -1)], B(-.011, .011, 1.565, 1.620, -.1, .1), R((.40, 1.7085, -.1), IN, .2, .0045), R((-.485, .335, -.1), IN, .2, .005), *[B(*sorted((s*.4405, s*.4995)), .05, .070, .0, .1) for s in ()]]+
    [B(*q, -.1, .0079) for q in ((-.5828, .5828, .0762, .0938), (-.5828, .5828, 1.7132, 1.7308), (-.5828, -.5652, .09, 1.72), (.5652, .5828, .09, 1.72))]+[ox(-.4500, .4500, .0508)])      # and a shallow trough behind the roller
fits("CH-895-A", "CH-881-B", "the hooks are lifted by hand to pass their slots") if 0 else None
screw("H-08025", "back", [(s*.52, q, .0045) for s in (1, -1) for q in (.145, .50, .88, 1.30, 1.68)], 8, IN, .025, ["CH-895-A", "CH-890-B@r", "CH-890-B@l"])
add("CH-895-B", "Red knob", "seal", [ball(H.pt(0, 1.603, -.070), .0135)], "The pilot's hand finds this in the dark", "thread", "Its thread", [DN(.05)], cut=[B(-.0072, .0072, 1.59, 1.615, -.0622, .1)], mat="red", carry="pocket", tool="hand", made="plastic")
add("CH-895-C", "Rubber seal", "seal", [B(*q, 0, .0077) for q in ((-.5825, .5825, .0765, .0935), (-.5825, .5825, 1.7135, 1.7305), (-.5825, -.5655, .0935, 1.7135), (.5655, .5825, .0935, 1.7135))], "Presses on the rim of the way in and keeps rain out", "groove", "Its groove", [DN(.05)], mat="rubber", carry="hand", made="rubber")
# --- on the chest --------------------------------------------------------------------------------------------------------------
def holed(s):                                                            # a lug with the two small holes for the gear's pins
    d0, c = s.depth, [R((-1, r*.017, 0), X1, 2, .0032) for r in (1, -1)]; s.depth = lambda p: min(d0(p), *[-h.depth(p) for h in c]); return s
LUGX = ((.420, .4405), (.530, .560)); lugs = []
for s in (1, -1):
    for i, (a, b) in enumerate(LUGX): a, b = sorted((s*a, s*b)); lugs += [holed(R((a, 0, 0), X1, b-a, .024, .0092))]+[box(a, b, 1.98, 2.105, 14.578, 14.588)]
DW = [(.4985, .035, a) for a in (90, 270)]
add("CH-896", "Hinge gear", "gear", [R((.4965, 0, 0), X1, .0270, .0560, .0095)], "Stands still on the chest while the pinion climbs round it", "two pins and the hinge pin", "Its two pins", [(-.022, .25, 0), (-.022, 0, 0)], cut=[R((.51, .017*math.cos(math.radians(a)), .017*math.sin(math.radians(a))), X1, .1, .0032) for a in (0, 180)], mat="yellow", carry="hand")
for a in (0, 180): add(f"D-06024@{a}", "pin", "gear", [R((.5125, .017*math.cos(math.radians(a)), .017*math.sin(math.radians(a))), X1, .024, .003)], "Stops the hinge gear from turning", "press", "A tight hole in the lug", [(-.05, .25, 0), (-.05, 0, 0)], mat="steel", carry="pocket", tool="mallet")
P[-1], P[-2], P[-3] = P[-3], P[-1], P[-2]
for s, n in ((1, "r"), (-1, "l")):
    add(f"CH-898@{n}", "Hinge pin", "hang", [R((s*.4040, 0, 0), (s, 0, 0), .150, SR), R((s*.4040, 0, 0), (s, 0, 0), .003, .0105)], "The hatch hangs and swings on these two", "pin and spring ring", "A push", [(-s*.16, 0, 0)], mat="yellow", carry="hand")
    drill([f"CH-898@{n}"], R((s*.4168, 0, 0), (s, 0, 0), .0024, .02, .008)); add(f"R-18@h{n}", "ring", "hang", [R((s*.4170, 0, 0), (s, 0, 0), .0020, .0125, .0081)], "Keeps the pin in", "spring ring", "Its groove", [vec(0, .04, 0)], cut=[B(-1, 1, -.03, 0, -.003, .003)], mat="steel", carry="pocket")
fits("R-18", "CH-898", "the ring opens to pass over the pin")
add("CH-897", "Hatch plug", "hang", [rod((-.5245, 1.985+.03, 14.36), (-1, 0, 0), .035, .014)], "Power for the lamp and the opener", "quarter turn", "The socket", [(.06, 0, 0)], mat="yellow", carry="pocket", ready="A sealed connector, 35 mm")
fits("CH-894-C", "CH-897", "the wires end in the plug")

def G(id, title, control, tell, see, waits=None, **k): return kit.Page(id, title, control, k.pop("where", "bench"), tell, see, waits, **k)
PAGES = [G("hooks", "One shaft, five hubs", "slide and pin", "Pin the hooks, arms and lever to the catch shaft first.", "Lever in the middle, then the handle arms, then the hooks", []),
    G("hooks-ends", "Springs and blocks", "push together", "Fit the springs and blocks to the catch shaft first.", "Turn a hook: it springs back"),
    G("gears", "Motor and ring gear", "bolts, small wrench", "Bolt the ring gear to the opener motor first.", "A drum with teeth inside", []),
    G("planets", "Planets, three rounds", "drop in", "Fit the three rounds of planet gears first.", "Turn the last one: the motor's gear races"),
    G("clutch", "The clutch", "stack and wind", "Stack the clutch first.", "Bronze, steel, bronze, steel: a spring and a nut squeeze them"),
    G("cup", "Cup and shaft", "mallet", "Pin the clutch cup to its shaft first.", "Hold the cup and turn the shaft hard: it slips, evenly"),
    G("tube", "Into the tube", "slide", "Slide the opener into its tube first.", "All that work, and a plain dark roller"),
    G("hinge-arms", "Hinge arms", "press on", "Fit the hinge arms to the tube first.", "Two strong arms with a roller between"),
    G("pinion", "The pinion", "key and ring", "Fit the pinion first.", "The one gear that shows"),
    G("frame", "Two posts, six ribs", "push together", "Push the two posts onto the ribs first.", "A ladder", []),
    G("wedges", "Twelve wedges", "mallet", "Drive in the wedges first.", "Each blow pulls a joint shut"),
    G("rubber", "Rubber sheet", "lay on", "Lay the rubber sheet on the frame first.", "Knock on it: no ring"),
    G("armour", "Three armour plates", "set down, then strap", "Strap the three armour plates on first.", "Suddenly it is a hatch. Two straps round all of it hold the loose plates", extra=30),
    G("recess", "Ochre recesses", "press in", "Press in the two ochre recesses first.", "The first colour"),
    G("armour-bolts", "Bolts from behind", "crane, then wrench", "Tighten the armour bolts first.", "The crane takes both straps, turns the hatch over and lays it on its face across two trestles: twelve holes in the ribs, not one in the face. After the last bolt the straps come off", extra=80),
    G("catch-in", "Catch into the frame", "bolts, long wrench", "Bolt the catch shaft into the frame first.", "The handle arms go down through their slots", ["recess", "armour-bolts", "hooks-ends"]),
    G("handles", "Two bars", "hold and screw", "Screw on both handle bars first.", "One turns, one stays"),
    G("try-catch", "Try the catch", "pull", "Pull the handle and try the hooks first.", "Handle out: both hooks and the inside lever rise. Let go: clack", kind="test", extra=10),
    G("opener-in", "Opener into the frame", "torque wrench", "Bolt the opener into the frame first.", "The roller sits in its notch along the top edge", ["armour-bolts", "pinion"]),
    G("lamp", "Switch and lamp", "plug", "Fit the switch, lamp and wires first.", "Press the button: green", ["opener-in", "try-catch"]),
    G("back", "Back plate", "bolts, all round", "Bolt on the hatch's back plate first.", "Only hooks, lever and button come through"),
    G("seal", "Seal and red knob", "press", "Press in the seal and screw on the red knob first.", "A black line all round"),
    G("gear", "The fixed gear", "tap in", "Fit the hinge gear to the chest front first.", "A yellow gear that can't turn", [], where="lift down"),
    G("hang", "Hang the hatch", "crane", "Hang the hatch and push in both hinge pins first.", "Unhook: it stays level", ["seal", "gear"], where="lift down", extra=60),
    G("shut", "Pull it shut", "pull down", "Pull the hatch shut first.", "It comes down slowly. Click, clack. Its lamp stays dark until the chest has power", kind="test", where="lift down", extra=12)]
order = [g.id for g in PAGES]; P.sort(key=lambda p: order.index(p.page))
# --- the chest front as boxes: rim of the way in, lugs, strikers, its roller, the plates beside it and the top above --------------
STR = [R((s*.30-.03, 1.670, -.0185), X1, .06, .008) for s in (1, -1)]; LEG = [B(*sorted((s*a, s*b)), 1.662, 1.704, -.0265, -.0105) for s in (1, -1) for a, b in ((.265, .2715), (.3285, .335))]
RIM = [B(*sorted((s*.560, s*.600)), .06, 1.784, -.06, 0) for s in (1, -1)]+[B(-.6, .6, 1.704, 1.784, -.06, 0), B(-.6, .6, .060, .100, -.04, 0)]
FIXED = RIM+STR+LEG+lugs+[rod((-.40, 2.06, 14.60), X1, .80, .05), box(.62, 2.4, 1.12, 2.30, 12.55, 14.80), box(-2.4, -.62, 1.12, 2.30, 12.55, 14.80), box(-.59, .59, 1.14, 2.10, 14.67, 14.80), rod((-.56, 2.015, 14.36), (-1, 0, 0), .03, .014)]
SUB = kit.Sub("hatch", "Hatch", (881, 899), (-.601, .601, 1.90, 2.30, 12.82, 14.66), PAGES, P, fits=FITS, fixed=FIXED, view=(28, 18))
def turning():
    """The hooks lifted 15 degrees inside the finished hatch; then the hatch from shut to open, against the chest front and the fixed gear."""
    every = [q for p in P for q in p.placed]; ok = {frozenset(f[:2]) for f in FITS if not f[2].startswith("earlier")}; bad = set(); walls = [kit._Wall(w, f"neighbour {i+1}") for i, w in enumerate(FIXED)]; soft = {"CH-894-C", "CH-897"}
    def go(M, S, label):
        for m in M:
            for r in S:
                if frozenset((m.key, r.key)) not in ok and kit.meet(m, r, budget=300): bad.add(f"{label}: {m.key} meets {r.key}")
    C = [q for q in every if q.key.startswith("CH-881") or q.key in ("CH-893-B@l", "CH-895-B") or q.key.startswith("H-06080") or q.key.startswith("D-06036@881")]; rest = [q for q in every if q not in C and not q.key.startswith("CH-882")]; ax = H.pt(0, CS, CT)
    for d in (3, 6, 9, 12, 15): go([Spin(q, ax, (1, 0, 0), -d) for q in C], rest+(walls if d == 15 else []), f"handle {d} deg")
    free = min(kit.math.inf, *[0 if kit.meet(Spin(q, ax, (1, 0, 0), -15), w) else 1 for q in C if "881-B" in q.key for w in walls[len(RIM):len(RIM)+2]]); print("  Hooks clear of the strikers when lifted:", bool(free))
    still = walls+[q for q in every if q.key in ("CH-896", "D-06024@0", "D-06024@180", "CH-898@r", "CH-898@l", "R-18@hr", "R-18@hl")]; move = [q for q in every if q.key not in {s.key for s in still} and q.key not in soft]; top = 0
    for d in [2, 4, 7, 10]+list(range(16, 95, 6)):
        S = [Spin(Spin(q, ax, (1, 0, 0), -15) if q in C else q, H.o, (1, 0, 0), d) for q in move] if d < 8 else [Spin(q, H.o, (1, 0, 0), d) for q in move]
        go(S, still, f"swing {d} deg"); top = max(top, max(q.hi[2] for q in S))
    print(f"  Highest point in the swing Z{top:.3f}; hooks and swing: "+("clear" if not bad else "")); [print("  FAIL", b) for b in sorted(bad)[:40]]; return bad
def pictures():
    def at(x=0, s=0, t=0): v = vec(0, s, t); return (x, v[1], v[2])
    def sd(x, s=0, t=0):                                                       # x away from the middle, each piece to its own side
        v = vec(0, s, t); return lambda p: ((x if p.placed[0].lo[0]+p.placed[0].hi[0] > 0 else -x), v[1], v[2])
    def wide(k, s=0, t=0):                                                     # spread along the tube, k times its own place
        v = vec(0, s, t); return lambda p: (k*(p.placed[0].lo[0]+p.placed[0].hi[0])/2, v[1], v[2])
    g = lambda pre, o: {p.pn: o for p in P if p.pn.startswith(pre)}; F = [f"CH-892-{c}" for c in "ABC"]
    panels(SUB, os.path.join(kit.HERE, "hatch-apart.jpg"), [
        ("1  Armour on its frame, seen from in front", (32, 16), {**{n: at(0, (i-1)*.10, .75) for i, n in enumerate(F)}, "CH-891-A": at(0, 0, .45), "CH-890-A": at(), "CH-890-B": sd(.16), "CH-890-C": sd(.10, 0, -.16), "H-10075": at(0, 0, -.22), "CH-893-A": at(0, 0, 1.05), "CH-893-B": at(0, 0, 1.25), "CH-893-C": at(0, 0, -.12), "H-06060": at(0, 0, -.22), "H-06080": at(0, 0, -.30)}, .62),
        ("2  The catch, seen from behind", (208, 22), {"CH-881-A": at(), "CH-881-B": sd(.0, .16, 0), "CH-881-C": at(0, .16, -.03), "CH-881-D": sd(0, -.14, .05), "D-06036@881-B@r": at(0, .26), "D-06036@881-B@l": at(0, .26), "D-06036@881-C": at(0, .26), "D-06036@881-D@r": at(0, .06), "D-06036@881-D@l": at(0, .06), "CH-882": sd(.10), "CH-883@cr": sd(.13), "CH-883@cl": sd(.13), "CH-884": sd(.22), "H-12060@catch-in0": at(.10), "H-12060@catch-in1": at(.10), "CH-895-B": at(0, .16, -.10)}, .66),
        ("3  The opener and the hinge arms, in the order they line up (the tube lifted off)", (28, 24), {"CH-888-L": at(-.70), "CH-883@hl": at(-.82), "CH-885-A": at(-.75), **g("H-06016", at(-.86)), "CH-885-C": at(-.52), **{p.pn: at((-.46 if "885-D" in p.pn else -.42)+.09*int(p.pn.split("@")[1][0])) for p in P if p.pn[:8] in ("CH-885-D", "CH-885-E")},
            "CH-885-B": at(-.12), "CH-886-A": at(), **{p.pn: at((.06 if "886-B" in p.pn else .09)+.055*int(p.pn[-1])) for p in P if p.pn[:8] in ("CH-886-B", "CH-886-C")}, "CH-886-D": at(.28), "CH-886-E": at(.33), "CH-887-A": at(.42), "D-06036@cup": at(.42, .10), "CH-887-B": at(.52), "CH-883@o": at(.40, .16), "CH-887-C": at(.50, .16), "CH-887-D": at(0, -.25), **g("H-06012", at(0, -.13)),
            "CH-888-R": at(.72), "CH-883@hr": at(.82), "CH-883@a": at(.82), "CH-889-A": at(.80, 0, .10), "CH-889-B": at(.90), "R-18@p": at(.97)}, .66),
        ("4  Closing up, and hanging it on the chest, seen from behind", (208, 18), {**{n: at() for n in ("CH-881-A", "CH-890-A", "CH-890-B", "CH-887-D")}, "CH-894-A": at(0, 0, -.12), "CH-894-B": at(0, 0, -.12), "CH-894-C": at(0, 0, -.12), "CH-897": at(0, 0, -.22), "CH-895-A": at(1.45), "H-08025": at(1.45, 0, -.10), "CH-895-C": at(1.45, 0, -.24), "CH-896": at(.10, -.18, -.05), "D-06024": at(.18, -.18, -.05), "CH-898": sd(-.10, -.10, -.05), "R-18@hr": at(-.06, -.17, -.05), "R-18@hl": at(.06, -.17, -.05)}, .62)])
    from PIL import Image
    a, b = os.path.join(os.environ.get("TMPDIR", "/tmp"), "h.jpg"), os.path.join(kit.HERE, "hatch-together.jpg"); on = {p.pn for p in P} - {"CH-896", "CH-897", "D-06024@0", "D-06024@180"}
    kit.draw(SUB, b, 0, names=False, size=(1000, 1100), view=(28, 14)); kit.draw(SUB, a, 0, only=on, names=False, size=(1000, 1100), view=(208, 14), title="and from inside"); w = Image.new("RGB", (2000, 1100)); w.paste(Image.open(b), (0, 0)); w.paste(Image.open(a), (1000, 0)); w.save(b, quality=84); os.remove(a)
if __name__ == "__main__":
    quick = "quick" in sys.argv; quick and kit.check(SUB); turning()
    if "draw" in sys.argv: pictures(); sys.argv.remove("draw")
    if not quick: kit.main(SUB)
