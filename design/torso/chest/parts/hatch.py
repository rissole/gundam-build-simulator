"""The sternum hatch, shut, in robot axes. `python3 hatch.py [draw]`; the hooks and the whole swing are checked at the end.
Everything is given in the hatch's own frame: (x, s, t) with x to the robot's right, s down the hatch from the hinge line, t outwards from the rim of the chest's tunnel. The frame leans 4 degrees."""
import itertools, math, os, sys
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
add("CH-885-A", "Opener motor", "gears", [ox(-.290, -.190, .035), ox(-.190, -.181, .0452), ox(-.181, -.166, .006)], "Drives the opener. Its brake closes by a spring when the power is off, and holds the gears still", "bolt", "The bench", [(-.1, 0, 0)], mat="dark", ready="A sealed electric motor with its brake inside, 124 mm; the fan's motor is the one you wind yourself")
add("CH-885-B", "Ring gear", "gears", [ox(-.1808, -.070, .0457, .0364)], "Teeth on the inside: the planets climb round it", "bolt", "It stands on the motor", right(.2), mat="steel")
screw("H-06016", "gears", [(-.190, OS+.0408*math.cos(math.radians(a)), OT+.0408*math.sin(math.radians(a))) for a in (90, 210, 330)], 6, X1, .016, ["CH-885-A", "CH-885-B"])
add("CH-885-C", "Motor gear", "planets", [ox(-.1805, -.153, .0100)], "A small gear on the motor's shaft", "press", "The motor's shaft", right(.2), mat="steel", carry="pocket", tool="mallet")
P[-1].cut = [ox(-.1806, -.1655, .0062)]
P[0].add = P[0].add
for k in range(3):
    c = -.165+.034*k
    for a in (30, 150, 270): add(f"CH-885-D@{k}{a}", "Planet gear", "planets", [ox(c-.010, c+.010, .0125, .0057, a, .0231)], "Three share the load and roll round the ring", "gear teeth", "The gears around it", right(.25), mat="brass", carry="pocket", made="bronze")
    add(f"CH-885-E@{k}", "Planet carrier", "planets", [ox(c+.0106, c+.0154, .033), *[ox(c-.010, c+.011, .0055, 0, a, .0231) for a in (30, 150, 270)], ox(c+.015, c+.045, .0100)], "Three pins for the planets, and the middle gear of the next round (the last one drives the clutch): each round is almost five times slower and stronger", "gear teeth", "The planets' holes", right(.25), mat="steel", carry="pocket")
CX = -.0640
add("CH-886-A", "Clutch hub", "clutch", [ox(CX, CX+.004, .034), ox(CX, -.0165, .0150)], "The gears turn this", "teeth in a socket", "The last carrier", right(.2), cut=[ox(-.09, -.051, .0102)], mat="steel", carry="pocket")
for k in range(3):
    c = CX+.0042+.0084*k; add(f"CH-886-B@{k}", "Bronze plate", "clutch", [ox(c, c+.004, .034, .0152)], "Turns with the hub", "teeth on the hub", "The hub", right(.2), mat="brass", carry="pocket", made="bronze"); add(f"CH-886-C@{k}", "Steel plate", "clutch", [ox(c+.0042, c+.0082, .0402, .0185)], "Turns with the cup", "tabs in the cup", "The stack", right(.2), mat="steel", carry="pocket")
add("CH-886-D", "Cone spring", "clutch", [ox(-.0344, -.0268, .030, .0152)], "Squeezes the plates: they grip until you pull hard, then slip", "nut", "The hub", right(.2), mat="yellow", carry="pocket", made="spring steel")
add("CH-886-E", "Clutch nut", "clutch", [ox(-.0266, -.0176, .021, .0152)], "Sets how hard the clutch grips", "thread", "Its thread", right(.2), mat="brass", carry="pocket")
add("CH-887-A", "Clutch cup", "cup", [ox(-.0586, -.0110, .0448, .0405), ox(-.0112, -.0050, .0448), ox(-.0052, .018, .020)], "Takes the turn from the steel plates to the shaft", "driven pin", "The plates' tabs", right(.3), cut=[ox(-.0050, .02, SR+.0002)], mat="frame", carry="hand")
add("CH-887-B", "Opener shaft", "cup", [ox(-.0045, .4300, SR)], "Carries the turn out of the tube to the pinion", "driven pin", "The cup", right(.3), mat="steel")
drill(["CH-887-A", "CH-887-B"], R((.007, OS-.05, OT), (0, 1, 0), .1, .003)); add("D-06036@cup", "pin", "cup", [R((.007, OS-.018, OT), (0, 1, 0), .036, .003)], "Locks the cup to the shaft", "driven pin", "A tap with the mallet", [vec(0, -.05, 0)], carry="pocket", tool="mallet", mat="steel")
for s, n in ((-1, "l"), (1, "r")): add(f"CH-887-C@{n}", "Tube disc", "tube", [ox(*sorted((s*.3565, s*.4000)), .0457)], "Stiffens the tube's end; the frame's screws pull on it, and one of the two carries the shaft", "bolt", "A close fit in the tube", right(s*.3), cut=[ox(-1, 1, .0141)], mat="frame", carry="hand", made="aluminium")
for k, x in enumerate((.3585, .3785)): add(f"CH-883@o{k}", "Bush", "tube", [ox(x, x+.020, .014, SR+.0002)], "Two in a row hold the shaft straight beside the pinion", "press", "A tight hole", right(.3), mat="brass", carry="pocket", tool="mallet", made="bronze")
add("CH-887-D", "Opener tube", "tube", [ox(-.4275, .4005, .050, .0460)], "The dark roller across the hatch's top edge, with the opener inside", "bolt", "The bench", right(1.0), mat="dark", carry="two-hand", made="aluminium tube")
screw("H-06012", "tube", [(x, OS+.050, OT) for x in (-.3785, -.16, -.09, .3785)], 6, (0, -1, 0), .012, ["CH-887-D", "CH-885-B", "CH-887-C@l", "CH-887-C@r"])
kx = lambda x0, x1, d=0: B(x0, x1, OS-.0025-d, OS+.0025+d, OT+.0055-d, OT+.0115+d); drill(["CH-887-B"], kx(.4048, .4262, .0002))
add("CH-889-A", "Pinion key", "pinion", [kx(.405, .426)], "Makes the pinion turn with the shaft", "key", "Its slot", [(.10, *vec(0, 0, .012)[1:]), vec(0, 0, .012)], mat="yellow", carry="pocket")
add("CH-889-B", "Pinion", "pinion", [ox(.4035, .4275, .0308, SR+.0002)], "Climbs round the fixed gear on the chest and takes the hatch with it", "key", "The shaft", [(.10, 0, 0)], cut=[kx(.4, .5, .0002)], mat="steel", carry="pocket")
drill(["CH-887-B"], ox(.4277, .4299, .02, .008)); add("R-18@p", "ring", "pinion", [ox(.4278, .4298, .0125, .0081)], "Stops the pinion sliding off", "spring ring", "Its groove", [(.05, 0, 0)], mat="steel", carry="pocket", cut=[B(.4, .5, OS, OS+.03, OT-.003, OT+.003)]); fits("R-18", "CH-887-B", "the ring opens to pass over the shaft")
# --- frame, armour ----------------------------------------------------------------------------------------------------------
RIBS = (.36, .54, .70, 1.06, 1.22, 1.42); WX = .5405
rt = [B(-.4995, .4995, -.020, .020, .072, .1318), *[B(*sorted((s*.499, s*.566)), -.012, .012, .074, .086) for s in (1, -1)]]
mvs = lambda q, ds: [loft(*[[tuple(a+b for a, b in zip(p, vec(0, ds, 0))) for p in f] for f in s.faces[:2]]) for s in q]
PKT = [(-.383, .383)]+[tuple(sorted((s*.417, s*.485))) for s in (1, -1)]             # a rib is a trough: 5 mm walls, solid only round the bolts and at the ends
SLOT = lambda s0: [B(*sorted((s*WX, s*(WX+.0125))), s0-.0045, s0+.0045, 0, .2) for s in (1, -1)]
for k, s0 in enumerate(RIBS): add(f"CH-890-A@{k}", "Cross rib", "frame", mvs(rt, s0), "Stops the armour from bending", "tongue and wedge", "The stand", [DN(.0), vec(0, 0, -.0)], cut=SLOT(s0)+[B(a, b, s0-.015, s0+.015, .07, .1258) for a, b in PKT], mat="frame", carry="hand", made="aluminium")
HS = .134                                                                       # the head rib carries the roller on two hollow saddles; the links pass under it
add("CH-890-D", "Head rib", "frame", [B(-.4995, .4995, .118, .150, .074, .120), *[B(*sorted((s*.499, s*.566)), HS-.012, HS+.012, .074, .086) for s in (1, -1)], *[B(*sorted((s*.3565, s*.4000)), .098, .1185, .074, .098) for s in (1, -1)]], "Joins the posts at the top and carries the roller in its two saddles", "tongue and wedge", "The posts' tongue holes", [(0, 0, 0)], cut=SLOT(HS)+[ox(-1, 1, .0502)]+[B(*sorted((s*.468, s*.4940)), .1, .16, .07, .0860) for s in (1, -1)]+[B(-.345, .345, .123, .145, .07, .114)], mat="frame", carry="hand", made="aluminium")
ALLR = [HS, *RIBS]; GROOVE = 1.525                                                    # the groove holds the spring while it is still long: 1.12 m, a cap and two nuts
for s, n in ((1, "r"), (-1, "l")):
    sx = lambda a, b: sorted((s*a, s*b)); add(f"CH-899-{n.upper()}", "Side post", "frame", [B(*sx(.500, .540), .108, 1.695, .0140, .0905)], "One long side of the hatch's frame", "tongue and wedge", "The ribs' tongues", [(s*.08, 0, 0)], cut=[B(-1, 1, q-.0123, q+.0123, .0737, .0863) for q in ALLR]+[B(*sx(.49, .5277), 0, .3702, 0, .0725), B(*sx(.49, .5100), .37, GROOVE, 0, .0725)], mat="frame", carry="two-hand", made="aluminium")
    for k, s0 in enumerate(ALLR): add(f"CH-890-C@{n}{k}", "Wedge", "wedges", [loft(*[[H.pt(x, s0+y, t) for x, y in ((s*(WX+.0002), -.0043), (s*(WX+w), -.0043), (s*(WX+w), .0043), (s*(WX+.0002), .0043))] for t, w in ((.050, .0123), (.0955, .0095))])], "Driven through the tongue, it pulls the post tight", "wedge", "A tap", [DN(.06)], mat="yellow", carry="pocket", tool="mallet")
# --- hinge arms, lifting springs, swan-neck links ---------------------------------------------------------------------------
LX, PT, PS = .4815, .043, .247; FE, FD = .056, math.radians(-10); FS, FT = -FE*math.cos(FD), FE*math.sin(FD)      # link and spring lie at |x| LX; the link's lower pin at (PS, PT) when shut; its upper one on the chest, FE from the hinge line
def linkage(d):
    """Hatch opened by d degrees: how far the rods have moved, how the link has turned in the hatch, the pull's lever arm about the hinge, the rod's pull for one unit in the link."""
    L = math.hypot(PS-FS, PT-FT); a = FD+math.radians(d); fs, ft = -FE*math.cos(a), FE*math.sin(a); s = fs+math.sqrt(L*L-(PT-ft)**2); u = ((s-fs)/L, (PT-ft)/L)
    return s-PS, math.degrees(math.atan2(PT-ft, s-fs)-math.atan2(PT-FT, PS-FS)), u[0]*ft-u[1]*fs, u[0]
SPRING = dict(rate=75e3, shut=18400, wire=.0135, coils=59); OPEN = 94                 # N/m of one spring, its push with the hatch shut, its wire, all its coils (57 of them work); the angle at which the hatch stops
SEAT, SHUT = .3704, .870; LEVEL = SHUT+linkage(OPEN)[0]; FREE = SHUT+SPRING["shut"]/SPRING["rate"]; CAP = SEAT+SHUT+.0002      # where the spring stands, and how long it is: hatch shut, level, not yet wound
FOOT = PS+.040+linkage(OPEN)[0]                                                    # the arm's foot begins where the fork ends with the hatch level: that is the stop
for s, n in ((1, "r"), (-1, "l")):
    sx = lambda a, b: sorted((s*a, s*b)); bx = lambda a, b, *q: B(*sx(a, b), *q); al = lambda s0, l, r, r0=0: R((s*LX, s0, PT), (0, 1, 0), l, r, r0); w = (s*.15, 0, 0)
    add(f"CH-888-{n.upper()}", "Hinge arm", "arms", [R((sx(.4945, .5275)[0], 0, 0), X1, .033, .027), slab(*sx(.4945, .5275), [(0, .027), (0, -.020), (.0278, -.003), (.055, .0148), (.055, .042)]), slab(*sx(.4945, .5275), [(.054, .0148), (.14, .0148), (.14, .0715), (.10, .0715), (.054, .0415)]), bx(.5035, .5275, .139, .370, .0148, .0715), bx(.4545, .5275, FOOT, .370, .0148, .0715), bx(.4605, .504, .222, .328, .0148, .0268)], "Reaches over the seal to the hinge line; its foot is the spring's seat and the hatch's stop, the fork slides on its shelf", "bolt", "It lies in the post's step", [vec(0, -.40, 0)], mat="frame", carry="hand",
        cut=[R((-1, 0, 0), X1, 2, SR+.0005), R((s*.5009, 0, 0), (s, 0, 0), .2, .0141), al(.3, .1, .0085)])
    add(f"CH-883@h{n}", "Bush", "arms", [R((s*.511-.010, 0, 0), X1, .020, .014, SR+.0002)], "The hatch swings on this", "press", "A tight hole", [w], mat="brass", carry="pocket", tool="mallet", made="bronze")
    add(f"CH-889-C@{n}", "Lifting spring", "springs", [al(SEAT, SHUT, .0280, .0145)], "Pushed together by the hatch coming down, it carries the hatch's weight going up", "seat and cap", "The post's groove", [DN(.12)], mat="yellow", carry="hand", made="spring wire, 13.5 mm, wound hot")
    add(f"CH-889-D@{n}", "Guide tube", "springs", [al(SEAT, SHUT-.030, .0135, .0086)], "Keeps the long spring from bowing out", "seat", "It lies in the spring", [(0, 0, 0)], mat="steel", carry="hand", made="aluminium")
    add(f"CH-889-E@{n}", "Spring cap", "springs", [al(CAP, .014, .0268)], "Passes the spring's push to the rod", "nut", "The spring's end", [DN(.12)], cut=[al(CAP-.1, .2, .0085)], mat="steel", carry="pocket")
    add(f"CH-889-G@{n}", "Rod fork", "rods", [bx(LX-.021, LX-.011, PS-.016, PS+.025, PT-.016, PT+.016), bx(LX+.011, LX+.021, PS-.016, PS+.025, PT-.016, PT+.016), bx(LX-.021, LX+.021, PS+.024, PS+.040, PT-.016, PT+.016)], "Joins rod and link, and slides on the arm's shelf; when the hatch is level it rests against the arm's foot and stops it", "slide", "The arm's shelf", [vec(0, -.075, -.12), vec(0, -.075, 0)], cut=[R((-1, PS, PT), X1, 2, .0081), al(PS+.02, .1, .0083)], mat="frame", carry="hand")
    add(f"CH-889-F@{n}", "Pull rod", "rods", [al(PS+.0238, SHUT+.3232, .0079), bx(LX-.0108, LX+.0108, PS+.0165, PS+.0238, PT-.0108, PT+.0108)], "Pulls the fork by its square head, which can't turn between the fork's cheeks; the long thread lets the spring be wound up", "square head", "Fork, seat, tube and cap", [vec(0, -1.45, 0)], mat="steel", carry="hand")
    NECK = [(FS, FT), (-.022, .0225), (.012, .0285), (.060, .0305), (.120, .034), (PS, PT)]
    for k in (0, 1): bk = sx(LX-.010*(1-k), LX+.010*k); add(f"CH-889-H@{n}{k}", "Swan-neck link", "rods", [bar(H.pt(sum(bk)/2, *a), H.pt(sum(bk)/2, *b), .010, .024, up=vec(0, 0, 1)) for a, b in zip(NECK, NECK[1:])]+[R((bk[0], *q), X1, .010, r) for q, r in ((NECK[0], .020), (NECK[1], .012), (NECK[2], .012), (NECK[3], .012), (NECK[4], .012), (NECK[5], .016))], "Pulls the hatch up from a pin on the chest; its bend goes round the hinge pin. Two lie side by side: if one breaks, the other holds alone", "pin", "The fork", [vec(0, -.40, 0)], cut=[R((-1, FS, FT), X1, 2, .0141), R((-1, PS, PT), X1, 2, .0082)], mat="yellow", carry="hand")
    add(f"CH-883@k{n}", "Bush", "rods", [R((sx(LX-.010, LX+.010)[0], FS, FT), X1, .020, .014, SR+.0002)], "The two links turn on the chest's pin", "press", "A tight hole", [(-s*.05, 0, 0)], mat="brass", carry="pocket", tool="mallet", made="bronze")
    add(f"D-16042@{n}", "pin", "rods", [R((sx(LX-.021, LX+.021)[0], PS, PT), X1, .042, .008)], "Joins links and fork", "press", "A tap with the mallet", [(-s*.06, 0, 0)], carry="pocket", tool="mallet", mat="steel")
    for k in range(2): add(f"N-16@{n}{k}", "nut", "wind", [R((s*LX, CAP+.0142+.0132*k, PT), (0, 1, 0), .013, .0135, .0083, None, 6)], ("Winds the spring up", "Locks the first nut")[k], "thread", "The rod's thread", [vec(0, FREE-SHUT, 0)], carry="pocket", tool="torque wrench", mat="yellow")
_12 = kit.screwno(12, 35); screw(_12, "arms", [(.540, .170, .046), (.540, .270, .046)], 12, (-1, 0, 0), .035, ["CH-899-R", "CH-899-L", "CH-888-R", "CH-888-L"], mirror="x", job="Holds the hinge arm in the post")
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
screw("H-12060", "catch-in", [(.455, 1.596, .044), (.455, 1.654, .044)], 12, X1, .060, ["CH-884@r", "CH-884@l", "CH-899-R", "CH-899-L"], mirror="x", job="Holds the shaft block to the post")
screw("H-10075", "opener-in", [(x, .150, .085) for s in (1, -1) for x in (s*.3665, s*.3900)], 10, (0, -1, 0), .075, ["CH-890-D", "CH-887-D", "CH-887-C@r", "CH-887-C@l"], job="Pulls the roller into its saddle")
drill(["CH-899-R", "CH-899-L"], *[R((-1, q, t), X1, 2, .006) for q, t in ((1.596, .044), (1.654, .044))])      # tapped right through, so one post does both sides
drill(["CH-893-B@u"], *[R((s*.17, .225, .100), IN, .019, .003) for s in (1, -1)]); drill(["CH-893-B@l"], *[R((s*.17, 1.545, .100), IN, .019, .003) for s in (1, -1)])      # the same depth in both bars
# --- lamp, switch, wires, back, seal ----------------------------------------------------------------------------------------
add("CH-894-A", "Shut switch", "lamp", [B(.385, .415, 1.690, 1.716, .0140, .050), R((.40, 1.7085, .0), IN, .0142, .004)], "Its button meets the sill when the hatch is home", "bolt", "Your hand", [DN(.08)], mat="dark", carry="pocket", ready="A sealed switch, 50 mm")
add("CH-894-B", "Shut lamp", "lamp", [R((.10, 1.522, .062), IN, .033, .008), R((.10, 1.522, .062), IN, .0232, .012)], "Glows green in the recess when the hatch is home, dark while it isn't", "thread", "Its hole", [DN(.08)], mat="green", carry="pocket", ready="A sealed lamp, 33 mm")
def line(pts, r): return [rod(H.pt(*a), [q-p for p, q in zip(H.pt(*a), H.pt(*b))], math.dist(a, b)-.0003, r) for a, b in zip(pts, pts[1:])]
add("CH-894-C", "Wires", "lamp", line([(.40, 1.703, .0504), (.40, 1.685, .066), (.40, 1.53, .066), (.40, 1.50, .062), (.10, 1.4950, .062), (-.435, 1.40, .055), (-.435, .33, .050), (-.435, .125, .012), (-.435, .125, .030)][:7], .0035)+line([(.10, 1.495, .062), (.10, 1.5095, .066)], .0035)+line([(-.435, .33, .050), (-.31, .128, .060), (-.303, .080, .062)], .0035)+line([(-.435, .33, .050), (-.435, .335, .0185), (-.485, .335, .0185), (-.485, .335, -.012), (-.53, .24, -.045)], .0035), "From the switch to the lamp and the opener, then out to the chest", "plug", "Clips on the frame", [DN(.1)], mat="rubber", carry="pocket", made="wire")
_a, _b = H.pt(-.31, .128, .060), H.pt(-.303, .080, .062); next(p for p in P if p.pn == "CH-887-D").cut.append(rod([p-.1*(q-p) for p, q in zip(_a, _b)], [q-p for p, q in zip(_a, _b)], 1.2*math.dist(_a, _b), .0045))      # the motor's wires go in through a hole of their own
FITS += [("CH-894-C", q, "soft wires, threaded past") for q in ("CH-887-D", "CH-885-A", "CH-895-A", "CH-885-B", "CH-882@r", "CH-881-A", "CH-894-A")]
FITS += [("CH-896", b, "earlier: the gear is on the chest before the hatch comes") for b in ("CH-887-C@r", "CH-887-D", "CH-889-B", "CH-883@o1", "CH-883@o0", "R-18@p", "CH-887-B")]
add("CH-895-A", "Back plate", "back", [B(-.587, .587, .0605, 1.7365, .0045, .0138)], "Closes the works in; only the hooks, the red lever and the switch's button come through", "bolt", "It lies on the posts", [DN(.12)], mat="cockpit", carry="two-hand", made="sandwich: two light-metal skins on honeycomb, solid at the rim and round the ten screws, 9 mm",
    cut=[*[B(s*.30-.017, s*.30+.017, 1.588, 1.682, -.1, .1) for s in (1, -1)], B(-.011, .011, 1.565, 1.620, -.1, .1), R((.40, 1.7085, -.1), IN, .2, .0045), R((-.485, .335, -.1), IN, .2, .005), *[B(*sorted((s*.4405, s*.4995)), .05, .070, .0, .1) for s in ()]]+
    [B(*q, -.1, .0079) for q in ((-.5828, .5828, .0762, .0938), (-.5828, .5828, 1.7132, 1.7308), (-.5828, -.5652, .09, 1.72), (.5652, .5828, .09, 1.72))]+[ox(-.4500, .4500, .0508)])      # and a shallow trough behind the roller
fits("CH-895-A", "CH-881-B", "the hooks are lifted by hand to pass their slots") if 0 else None
screw("H-08025", "back", [(s*.52, q, .0045) for s in (1, -1) for q in (.145, .50, .88, 1.30, 1.68)], 8, IN, .025, ["CH-895-A", "CH-899-R", "CH-899-L", "CH-888-R", "CH-888-L"])
add("CH-895-B", "Red knob", "seal", [ball(H.pt(0, 1.603, -.070), .0135)], "The pilot's hand finds this in the dark", "thread", "Its thread", [DN(.05)], cut=[B(-.0072, .0072, 1.59, 1.615, -.0622, .1)], mat="red", carry="pocket", tool="hand", made="plastic")
add("CH-895-C", "Rubber seal", "seal", [B(*q, 0, .0077) for q in ((-.5825, .5825, .0765, .0935), (-.5825, .5825, 1.7135, 1.7305), (-.5825, -.5655, .0935, 1.7135), (.5655, .5825, .0935, 1.7135))], "Presses on the rim of the way in and keeps rain out", "groove", "Its groove", [DN(.05)], mat="rubber", carry="hand", made="rubber")
# --- on the chest --------------------------------------------------------------------------------------------------------------
LUGX = ((.4305, .4685), (.530, .560)); FP = H.pt(0, FS, FT); lugs = []            # the same solids as the chest front's CH-920
class Holed:
    def __init__(s, q, cuts): s.lo, s.hi, s.faces = q.lo, q.hi, q.faces; s.depth = lambda p: min(q.depth(p), *[-c.depth(p) for c in cuts])
GB = [(.030*math.cos(math.radians(a)), .030*math.sin(math.radians(a))) for a in (0, 60, 120, 180)]
HOLES = [R((-1, 0, 0), X1, 2, .0092), R((-1, FS, FT), X1, 2, .0092)]+[R((.42, *q), X1, .0275, .0041) for q in GB]
for s in (1, -1):
    for (a, b), r in zip(LUGX, (.037, .024)): a, b = sorted((s*a, s*b)); lugs += [Holed(q, HOLES) for q in (R((a, 0, 0), X1, b-a, r), R((a, FS, FT), X1, b-a, .019), bar(((a+b)/2, 2.12, 14.60), ((a+b)/2, *FP[1:]), b-a, .030, up=(0, 1, 0)), box(a, b, 1.94, 2.105, 14.573, 14.612))]
add("CH-896", "Hinge gear", "gear", [R((.4035, 0, 0), X1, .0240, .0560)], "Stands still on the chest while the pinion climbs round it", "bolt", "Its first screw", [(0, .25, 0)], cut=[R((.4, 0, 0), X1, .1, .0112), R((.4, FS, FT), X1, .1, .0112)], mat="yellow", carry="hand")
screw("H-08035", "gear", [(.4115, *q) for q in GB], 8, X1, .035, ["CH-896"], sunk=True, job="Stops the hinge gear from turning")
for m, page, y, z, job in (("h", "hang", 0, 0, "The hatch hangs and swings on these two"), ("k", "links", FS, FT, "The links pull on these two")):
    for s, n in ((1, "r"), (-1, "l")):
        add(f"CH-898@{m}{n}", "Hinge pin", page, [R((s*.4270, y, z), (s, 0, 0), .1365, SR), R((s*.4270, y, z), (s, 0, 0), .003, .0099)], job, "pin and spring ring", "A push", [(-s*.17, 0, 0)], mat="yellow", carry="hand")
        drill([f"CH-898@{m}{n}"], R((s*.5603, y, z), (s, 0, 0), .0024, .02, .008)); add(f"R-18@{m}{n}", "ring", page, [R((s*.5605, y, z), (s, 0, 0), .0020, .0125, .0081)], "Keeps the pin in", "spring ring", "Its groove", [vec(0, -.04, 0)], cut=[B(-1, 1, y, y+.03, z-.003, z+.003)], mat="steel", carry="pocket")
fits("R-18", "CH-898", "the ring opens to pass over the pin")
add("CH-897", "Hatch plug", "hang", [rod((-.5245, 1.985+.03, 14.36), (-1, 0, 0), .035, .014)], "Power for the lamp and the opener", "quarter turn", "The socket", [(.06, 0, 0)], mat="yellow", carry="pocket", ready="A sealed connector, 35 mm")
fits("CH-894-C", "CH-897", "the wires end in the plug")

def G(id, title, control, tell, see, waits=None, **k): return kit.Page(id, title, control, k.pop("where", "bench"), tell, see, waits, **k)
PAGES = [G("hooks", "One shaft, five hubs", "slide and pin", "Pin the hooks, arms and lever to the catch shaft first.", "Lever in the middle, then the handle arms, then the hooks", []),
    G("hooks-ends", "Springs and blocks", "push together", "Fit the springs and blocks to the catch shaft first.", "Turn a hook: it springs back"),
    G("gears", "Motor and ring gear", "bolts, small wrench", "Bolt the ring gear to the opener motor first.", "A drum with teeth inside", []),
    G("planets", "Planets, three rounds", "drop in", "Fit the three rounds of planet gears first.", "The last one won't turn: the motor's brake holds it. Plug in the test lead, the brake clicks open, and the motor's gear races"),
    G("clutch", "The clutch", "stack and wind", "Stack the clutch first.", "Bronze, steel, bronze, steel: a spring and a nut squeeze them"),
    G("cup", "Cup and shaft", "mallet", "Pin the clutch cup to its shaft first.", "Hold the cup and turn the shaft hard: it slips, evenly"),
    G("tube", "Into the tube", "slide", "Slide the opener into its tube first.", "All that work, and a plain dark roller"),
    G("pinion", "The pinion", "key and ring", "Fit the pinion first.", "The one gear that shows"),
    G("frame", "Two posts, seven ribs", "push together", "Push the two posts onto the ribs first.", "A light ladder. The top rib has two hollow saddles", []),
    G("wedges", "Fourteen wedges", "mallet", "Drive in the wedges first.", "Each blow pulls a joint shut"),
    G("arms", "Two hinge arms", "bolts, from outside", "Bolt both hinge arms to the posts first.", "Two steel arms sit in the posts' steps, each with a foot that has a hole"),
    G("rubber", "Rubber sheet", "lay on", "Lay the rubber sheet on the frame first.", "Knock on it: no ring"),
    G("armour", "Three armour plates", "set down, then strap", "Strap the three armour plates on first.", "Suddenly it is a hatch. Two straps round all of it hold the loose plates", extra=30),
    G("recess", "Ochre recesses", "press in", "Press in the two ochre recesses first.", "The first colour"),
    G("armour-bolts", "Bolts from behind", "crane, then wrench", "Tighten the armour bolts first.", "The crane takes both straps, turns the hatch over and lays it on its face across two trestles: twelve holes in the ribs, not one in the face. After the last bolt the straps come off", extra=80),
    G("catch-in", "Catch into the frame", "bolts, long wrench", "Bolt the catch shaft into the frame first.", "The handle arms go down through their slots", ["recess", "armour-bolts", "hooks-ends"]),
    G("springs", "Two big springs", "lay in", "Lay both lifting springs in the posts first.", "Two yellow springs as long as your arm, a tube inside each", ["arms", "armour-bolts"]),
    G("rods", "Rods and swan necks", "push through, then pin", "Pin the swan-neck links to their pull rods first.", "The fork goes on its shelf first. Then the rod slides through fork, arm, tube, spring and cap until its square head sits in the fork; two yellow links bent like swans' necks hang side by side on its fork"),
    G("handles", "Two bars", "hold and screw", "Screw on both handle bars first.", "One turns, one stays"),
    G("try-catch", "Try the catch", "pull", "Pull the handle and try the hooks first.", "Handle out: both hooks and the inside lever rise. Let go: clack", kind="test", extra=10),
    G("wind", "Wind the springs", "wind, long pull", "Wind both springs up first.", "The cap creeps along by a hand's length and the coils close up, until the fork sits against the arm. The second nut locks the first", ["rods"], extra=40),
    G("opener-in", "Opener into the frame", "torque wrench", "Bolt the opener into the frame first.", "The roller settles into its saddles along the top edge", ["armour-bolts", "pinion"]),
    G("lamp", "Switch and lamp", "plug", "Fit the switch, lamp and wires first.", "Press the button: green", ["opener-in", "try-catch"]),
    G("back", "Back plate", "bolts, all round", "Bolt on the hatch's back plate first.", "Only hooks, lever and button come through"),
    G("seal", "Seal and red knob", "press", "Press in the seal and screw on the red knob first.", "A black line all round"),
    G("gear", "The fixed gear", "four small bolts", "Bolt the hinge gear to the chest front first.", "A yellow gear that can't turn", [], where="lift down"),
    G("hang", "Hang the hatch", "crane", "Hang the hatch and push in both hinge pins first.", "The crane goes on holding it level", ["seal", "gear", "wind"], where="lift down", extra=60),
    G("links", "Swan necks to the chest", "push through, spring ring", "Pin the swan-neck links to the chest first.", "The eyes line up while the crane holds the hatch level. Lower the hook a hand's width, the strap still round the bar: the springs take over and the hatch stays up", where="lift down", extra=10),
    G("shut", "Pull it shut", "pull down", "Pull the hatch shut first.", "It comes down slowly. Click, clack. Its lamp stays dark until the chest has power", kind="test", where="lift down", extra=12)]
order = [g.id for g in PAGES]; P.sort(key=lambda p: order.index(p.page))
# --- the chest front as boxes: rim of the way in, lugs, strikers, its roller, the plates beside it and the top above --------------
STR = [R((s*.30-.03, 1.670, -.0185), X1, .06, .008) for s in (1, -1)]; LEG = [B(*sorted((s*a, s*b)), 1.662, 1.704, -.0265, -.0105) for s in (1, -1) for a, b in ((.265, .2715), (.3285, .335))]
RIM = [B(*sorted((s*.560, s*.600)), .06, 1.784, -.06, 0) for s in (1, -1)]+[B(-.6, .6, 1.704, 1.784, -.06, 0), B(-.6, .6, .060, .100, -.04, 0)]
FIXED = RIM+STR+LEG+lugs+[rod((-.40, 2.06, 14.60), X1, .80, .05), box(.62, 2.4, 1.12, 2.30, 12.55, 14.80), box(-2.4, -.62, 1.12, 2.30, 12.55, 14.80), box(-.59, .59, 1.14, 2.10, 14.67, 14.80), rod((-.56, 2.015, 14.36), (-1, 0, 0), .03, .014)]
SUB = kit.Sub("hatch", "Hatch", (881, 899), (-.601, .601, 1.90, 2.30, 12.82, 14.68), PAGES, P, fits=FITS, fixed=FIXED, view=(28, 18))
ON_CHEST = ("CH-896", "H-08035", "CH-898", "R-18@h", "R-18@k", "CH-897")
def middle(q, n=9000):
    """A piece's true middle, from a grid of about n points inside its box."""
    e = [h-l for l, h in zip(q.lo, q.hi)]; c = (e[0]*e[1]*e[2]/n)**(1/3); k = [max(3, min(90, round(v/c))) for v in e]; at = [[l+(i+.5)*v/m for i in range(m)] for l, v, m in zip(q.lo, e, k)]
    g = [p for p in itertools.product(*at) if q.depth(p) > 0]; return [sum(v)/len(g) for v in zip(*g)] if g else [(a+b)/2 for a, b in zip(q.lo, q.hi)]
def sums():
    """The hatch's weight and its true middle from its parts' own volumes, and what is left over between weight and springs at every angle."""
    W = S = T_ = 0
    for p in P:
        if p.pn.startswith(ON_CHEST): continue
        k = 8.85 if p.pn.startswith("CH-889-C") else kit.kg(p)                      # a spring is drawn as a tube: weigh its 7.9 m of 13.5 mm wire
        for q in p.placed: c = [a-o for a, o in zip(middle(q) if k > .25 else [(a+b)/2 for a, b in zip(q.lo, q.hi)], H.o)]; W += k; S += k*sum(a*b for a, b in zip(c, vec(0, 1, 0))); T_ += k*sum(a*b for a, b in zip(c, vec(0, 0, 1)))
    S /= W; T_ /= W; left = []
    for d in range(0, OPEN+1):
        ds, _, arm, u = linkage(d); a = math.radians(d-4); g = W*9.81*(S*math.sin(a)+T_*math.cos(a)); f = SPRING["shut"]-SPRING["rate"]*ds; left.append((2*f/u*arm-g, d, g, f))
    lo, hi = min(left), max(left); w = SPRING["wire"]; D = .056-w; c = D/w; tau = 8*SPRING["shut"]*D/math.pi/w**3
    print(f"  Weight {W:.0f} kg, its middle {S:.3f} m down and {T_:.3f} m out from the hinge; level it pulls {left[-1][2]:.0f} Nm. Springs less weight: {lo[0]:.0f} Nm at {lo[1]} deg to {hi[0]:.0f} Nm at {hi[1]} deg; one spring pushes {left[0][3]/1000:.1f} kN shut, {left[-1][3]/1000:.1f} kN level, stroke {linkage(OPEN)[0]*1000:.0f} mm")
    print(f"  Spring {FREE*1000:.0f} mm long unwound, {LEVEL*1000:.0f} level, {SHUT*1000:.0f} shut: {(FREE-LEVEL)*1000:.0f} mm of winding; coil gaps when shut {(SHUT-SPRING['coils']*w)/(SPRING['coils']-1)*1000:.1f} mm; coil ratio {c:.2f}; shut {tau*(1+.5/c)/1e6:.0f} MPa, {tau*((4*c-1)/(4*c-4)+.615/c)/1e6:.0f} with the full curvature factor")
    print("  Short by, Nm:", {d: round(-l) for l, d, _, _ in left if d in (0, 30, 63, 94)}); return [f"springs and weight differ by {q[0]:.0f} Nm at {q[1]} deg" for q in (lo, hi) if abs(q[0]) > 60]
def states():
    """What the drawn places don't show: the fork stops the hatch at OPEN degrees and there the links' eyes meet their pins; the unwound spring, and the wound one with the hatch level, fit the frame, the rod reaches through its nuts, a spanner swings on both, and the rod's square head can't turn in the fork. Finer than the kit's 1.5 mm."""
    keep, kit.TOL = kit.TOL, .0002; bad = []; one = {p.pn: p.placed[0] for p in P}; ds = linkage(OPEN)[0]; before = [p for p in P if order.index(p.page) <= order.index("wind") and not p.pn.startswith(("CH-889", "N-16", "D-16042"))]
    def al(x, s0, l, r, r0=0): return R((x, s0, PT), (0, 1, 0), l, r, r0)
    for n, x, arm in (("r", LX, "CH-888-R"), ("l", -LX, "CH-888-L")):
        fork, foot = one["CH-889-G@"+n], one[arm]; touch = math.inf      # slide the fork's lower faces down the hatch, point by point, until one is inside the arm
        for i, j in itertools.product(range(-10, 11), range(-7, 8)):
            c = lambda s: H.pt(x+.0021*i, s, PT+.0021*j); end = next((s/1e4 for s in range(2900, 2300, -5) if fork.depth(c(s/1e4)) > 0), None); m = 0
            while end and m < .090 and foot.depth(c(end+m)) <= 0: m += max(1e-5, -foot.depth(c(end+m)))
            if end and m < .090: touch = min(m-(PS+.040-end), touch)
        stop = next((d/10 for d in range(600, 1200) if linkage(d/10)[0] >= touch-1e-4), None); print(f"  {arm}: the fork meets the foot after {touch*1000:.1f} mm, the links' eyes need {ds*1000:.1f}; the hatch stops at {stop} deg")
        if stop is None or abs(stop-OPEN) > .6 or abs(touch-ds) > .0005: bad.append(f"{arm}: no stop at {OPEN} deg, or the links' eyes miss their pins by {abs(touch-ds)*1000:.1f} mm")
        for what, l in (("unwound", FREE), ("wound, level", LEVEL)):
            e = SEAT+l+.0002; own = [("spring", al(x, SEAT, l, .0280, .0145)), ("cap", al(x, e, .014, .0268)), ("first nut", al(x, e+.0142, .013, .0135))]+[("second nut", al(x, e+.0274, .013, .0135))]*(l < FREE)
            for name, q in own+[("rod", al(x, PS+.0238+ds, SHUT+.3232, .008))]:
                for p in before:
                    for o in p.placed:
                        if kit.meet(kit._Wall(q, name), o, budget=2500): bad.append(f"{what}: {name} meets {o.key}")
            last = e+(.0142 if l == FREE else .0274)+.013
            if PS+.0238+ds+SHUT+.3232 < last: bad.append(f"{what}: the rod does not reach through its last nut")
            for at in ([last-.0065] if l == FREE else [last-.0065, last-.0197]):      # a 24 mm spanner on each nut: its head, then how far its handle swings, from flat towards the middle (0) to straight up (90) and past it
                free = [a for a in range(-20, 131, 10) if not any(kit.meet(kit._Wall(q, "spanner"), o, budget=900) for p in before for o in p.placed for q in (al(x, at-.0055, .011, .027), bar(H.pt(x, at, PT), H.pt(x-math.copysign(.30*math.cos(math.radians(a)), x), at, PT-.30*math.sin(math.radians(a))), .009, .024, up=vec(0, 1, 0))))]
                print(f"  {arm}, {what}: spanner at {at:.3f} swings freely from {min(free, default=0)} to {max(free, default=0)} deg")
                if len(free) < 8 or len(free) != (free[-1]-free[0])//10+1: bad.append(f"{what}: no room for a spanner at {at:.3f}: {free}")
        for a in (3, -3):                                                      # the rod's square head, turned a little in the fork
            c, k = math.cos(math.radians(a)), math.sin(math.radians(a)); deep = max(fork.depth(H.pt(x+.0108*(i*c-j*k), PS+.020, PT+.0108*(i*k+j*c))) for i, j in itertools.product((-1, 1), (-1, 1)))
            if deep <= 0: bad.append(f"{arm}: the rod's head turns {a} deg in the fork")
    kit.TOL = keep; print("  Stop, unwound and wound springs: "+("fit" if not bad else "")); [print("  FAIL", b) for b in bad]; return bad
def turning():
    """The hooks lifted 15 degrees inside the finished hatch; then the hatch from shut to open, against the chest front and the fixed gear."""
    every = [q for p in P for q in p.placed]; ok = {frozenset(f[:2]) for f in FITS if not f[2].startswith("earlier")}; bad = set(); walls = [kit._Wall(w, f"neighbour {i+1}") for i, w in enumerate(FIXED)]; soft = {"CH-894-C", "CH-897"}
    def go(M, S, label):
        for m in M:
            for r in S:
                if frozenset((m.key, r.key)) not in ok and kit.meet(m, r, budget=300): bad.add(f"{label}: {m.key} meets {r.key}")
    C = [q for q in every if q.key.startswith("CH-881") or q.key in ("CH-893-B@l", "CH-895-B") or q.key.startswith("H-06080") or q.key.startswith("D-06036@881")]; rest = [q for q in every if q not in C and not q.key.startswith(("CH-882", "CH-889-C"))]; ax = H.pt(0, CS, CT)
    for d in (3, 6, 9, 12, 15): go([Spin(q, ax, (1, 0, 0), -d) for q in C], rest+(walls if d == 15 else []), f"handle {d} deg")
    free = min(kit.math.inf, *[0 if kit.meet(Spin(q, ax, (1, 0, 0), -15), w) else 1 for q in C if "881-B" in q.key for w in walls[len(RIM):len(RIM)+2]]); print("  Hooks clear of the strikers when lifted:", bool(free))
    still = walls+[q for q in every if q.key in ("CH-896", "CH-898@hr", "CH-898@hl", "CH-898@kr", "CH-898@kl", "R-18@hr", "R-18@hl", "R-18@kr", "R-18@kl") or q.key.startswith("H-08035")]; move = [q for q in every if q.key not in {s.key for s in still} and q.key not in soft]; top = 0
    LINK = [q for q in move if q.key.startswith(("CH-889-H@", "CH-883@k"))]; ROD = [q for q in move if q.key.startswith(("CH-889-E", "CH-889-F", "CH-889-G", "D-16042", "N-16"))]; BODY = [q for q in move if q not in LINK+ROD and not q.key.startswith("CH-889-C")]
    for d in [2, 4, 7, 10]+list(range(16, OPEN+1, 6)):
        S = [Spin(Spin(q, ax, (1, 0, 0), -15) if q in C and d < 8 else q, H.o, (1, 0, 0), d) for q in BODY]; ds, dphi = linkage(d)[:2]; v = vec(0, ds, 0)
        rods = [Spin(kit.Placed(q.piece, tuple(a+b for a, b in zip(q.off, v)), q.flip), H.o, (1, 0, 0), d) for q in ROD]; links = [Spin(q, H.pt(0, FS, FT), (1, 0, 0), d+dphi) for q in LINK]
        go(S, still, f"swing {d} deg"); go(rods, still+S, f"swing {d} deg"); go(links, still+S+rods, f"swing {d} deg"); S += rods+links; top = max(top, max(q.hi[2] for q in S))
    if top > 14.85: bad.add(f"the open hatch reaches Z{top:.3f}, over 14.85")
    print(f"  Highest point in the swing Z{top:.3f}; hooks and swing: "+("clear" if not bad else "")); [print("  FAIL", b) for b in sorted(bad)[:40]]; return bad
def pictures():
    def at(x=0, s=0, t=0): v = vec(0, s, t); return (x, v[1], v[2])
    def sd(x, s=0, t=0):                                                       # x away from the middle, each piece to its own side
        v = vec(0, s, t); return lambda p: ((x if p.placed[0].lo[0]+p.placed[0].hi[0] > 0 else -x), v[1], v[2])
    def wide(k, s=0, t=0):                                                     # spread along the tube, k times its own place
        v = vec(0, s, t); return lambda p: (k*(p.placed[0].lo[0]+p.placed[0].hi[0])/2, v[1], v[2])
    g = lambda pre, o: {p.pn: o for p in P if p.pn.startswith(pre)}; F = [f"CH-892-{c}" for c in "ABC"]
    panels(SUB, os.path.join(kit.HERE, "hatch-apart.jpg"), [
        ("1  Armour on its frame, seen from in front", (32, 16), {**{n: at(0, (i-1)*.10, .75) for i, n in enumerate(F)}, "CH-891-A": at(0, 0, .45), "CH-890-A": at(), "CH-899-R": at(.16), "CH-899-L": at(-.16), "CH-890-D": at(), "CH-890-C": sd(.10, 0, -.16), "H-10075": at(0, 0, -.22), "CH-893-A": at(0, 0, 1.05), "CH-893-B": at(0, 0, 1.25), "CH-893-C": at(0, 0, -.12), "H-06060": at(0, 0, -.22), "H-06080": at(0, 0, -.30)}, .62),
        ("2  The catch, seen from behind", (208, 22), {"CH-881-A": at(), "CH-881-B": sd(.0, .16, 0), "CH-881-C": at(0, .16, -.03), "CH-881-D": sd(0, -.14, .05), "D-06036@881-B@r": at(0, .26), "D-06036@881-B@l": at(0, .26), "D-06036@881-C": at(0, .26), "D-06036@881-D@r": at(0, .06), "D-06036@881-D@l": at(0, .06), "CH-882": sd(.10), "CH-883@cr": sd(.13), "CH-883@cl": sd(.13), "CH-884": sd(.22), "H-12060@catch-in0": at(.10), "H-12060@catch-in1": at(.10), "CH-895-B": at(0, .16, -.10)}, .66),
        ("3  The opener, in the order they line up (the tube lifted off)", (28, 24), {"CH-885-A": at(-.75), **g("H-06016", at(-.86)), "CH-885-C": at(-.52), **{p.pn: at((-.46 if "885-D" in p.pn else -.42)+.09*int(p.pn.split("@")[1][0])) for p in P if p.pn[:8] in ("CH-885-D", "CH-885-E")},
            "CH-885-B": at(-.12), "CH-886-A": at(), **{p.pn: at((.06 if "886-B" in p.pn else .09)+.055*int(p.pn[-1])) for p in P if p.pn[:8] in ("CH-886-B", "CH-886-C")}, "CH-886-D": at(.28), "CH-886-E": at(.33), "CH-887-A": at(.42), "D-06036@cup": at(.42, .10), "CH-887-B": at(.52), "CH-887-C@l": at(-.55, .10), "CH-883@o0": at(.42, .13), "CH-883@o1": at(.46, .13), "CH-887-C@r": at(.34, .13), "CH-887-D": at(0, -.25), **g("H-06012", at(0, -.13)),
            "CH-889-A": at(.66, 0, .10), "CH-889-B": at(.74), "R-18@p": at(.82)}, .66),
        ("4  What carries the hatch: arm, spring and link of the right side", (118, 20), {"CH-899-R": at(.45), _12+"@arms0": at(.62), _12+"@arms1": at(.62), "CH-888-R": at(.24), "CH-883@hr": at(.24, -.07), "CH-889-C@r": at(-.06), "CH-889-D@r": at(-.24), "CH-889-E@r": at(-.06, .10), "N-16@r0": at(-.06, .16), "N-16@r1": at(-.06, .20), "CH-889-F@r": at(-.42, -.10), "CH-889-G@r": at(-.42, .02), "D-16042@r": at(-.52, -.16), "CH-889-H@r0": at(-.42, -.24), "CH-889-H@r1": at(-.34, -.24), "CH-883@kr": at(-.52, -.24), "CH-898@kr": at(-.70, -.24), "R-18@kr": at(-.22, -.24)}, .62),
        ("5  Closing up, and hanging it on the chest, seen from behind", (208, 18), {**{n: at() for n in ("CH-881-A", "CH-890-A", "CH-899-R", "CH-899-L", "CH-890-D", "CH-887-D")}, "CH-894-A": at(0, 0, -.12), "CH-894-B": at(0, 0, -.12), "CH-894-C": at(0, 0, -.12), "CH-897": at(0, 0, -.22), "CH-895-A": at(1.45), "H-08025": at(1.45, 0, -.10), "CH-895-C": at(1.45, 0, -.24), "CH-896": at(.10, -.18, -.05), "H-08035": at(-.02, -.18, -.05), "CH-898@hr": at(-.10, -.10, -.05), "CH-898@hl": at(.10, -.10, -.05), "R-18@hr": at(.08, -.10, -.05), "R-18@hl": at(-.08, -.10, -.05)}, .62)])
    from PIL import Image
    a, b = os.path.join(os.environ.get("TMPDIR", "/tmp"), "h.jpg"), os.path.join(kit.HERE, "hatch-together.jpg"); on = {p.pn for p in P} - {p.pn for p in P if p.pn.startswith(ON_CHEST)}
    kit.draw(SUB, b, 0, names=False, size=(1000, 1100), view=(28, 14)); kit.draw(SUB, a, 0, only=on, names=False, size=(1000, 1100), view=(208, 14), title="and from inside"); w = Image.new("RGB", (2000, 1100)); w.paste(Image.open(b), (0, 0)); w.paste(Image.open(a), (1000, 0)); w.save(b, quality=84); os.remove(a)
if __name__ == "__main__":
    quick = "quick" in sys.argv; quick and kit.check(SUB); wrong = [*sums(), *states(), *turning()]
    if "draw" in sys.argv: pictures(); sys.argv.remove("draw")
    if not quick: kit.main(SUB, wrong)
    sys.exit(bool(wrong))
