"""The intake fan in the top of a booster: eighteen blades on an electric motor, held in the middle of the air way by eleven guide vanes. See fan.md.

Booster axes, installed place: the shaft is the A axis, spinner up. Built standing up on the bench from the tail cone, everything from above. Air goes down through it.
Seen from the spinner the blades turn anticlockwise.
"""
import copy, math, os, sys, tempfile
import kit
from kit import Page, Piece, Shape, bar, box, hexa, prism, rod, turned

UP, DN, O = (0, 0, 1), (0, 0, -1), (0, 0, 0)
cs = lambda a: (math.cos(math.radians(a)), math.sin(math.radians(a)))
def at(r, a, z): return (r*cs(a)[0], r*cs(a)[1], z)
def T(z0, z1, r, r0=0, m=32, r2=None): return rod((0, 0, z0), UP, z1-z0, r, r0, r2, m)      # round thing on the shaft line
def V(r, a, z0, z1, d, m=10): return rod(at(r, a, z0), UP, z1-z0, d, m=m)                    # upright hole or pin at an angle
def R(a, r0, r1, w, z0, z1): return bar(at(r0, a, (z0+z1)/2), at(r1, a, (z0+z1)/2), w, z1-z0, up=UP)  # block standing out from the shaft line at an angle
def screw(p, n, dia, d=DN): return [rod(p, d, n, dia/2, m=10), rod(p, tuple(-a for a in d), dia, dia*.8, m=12)]
def ups(d): return (0, 0, d)
def skin(P, edges):
    """Faces for a curved sheet given as a closed loop of points at each station, with ink lines only along `edges` and round both ends."""
    n = len(P[0]); fs = [("soft", [a[i], a[(i+1) % n], b[(i+1) % n], b[i]]) for a, b in zip(P, P[1:]) for i in range(n)]
    for L in (P[0], P[-1]): fs += [("soft", [L[i], L[i+1], L[n-2-i], L[n-1-i]]) for i in range(n//2-1)]+[[L[i], L[(i+1) % n]] for i in range(n)]
    return fs+[[a[i], b[i]] for i in edges for a, b in zip(P, P[1:])]
def solid(P, edges, depth): v = [q for L in P for q in L]; return Shape([min(q[i] for q in v) for i in range(3)], [max(q[i] for q in v) for i in range(3)], depth, skin(P, edges))
def arc(r0, r1, a0, a1, z0, z1, n=None):
    """Part of a round wall, from angle a0 to a1 (under 180 degrees), truly round."""
    n = n or max(1, round((a1-a0)/5)); c, s = cs(a0), cs(a1)
    def depth(p): r = math.hypot(p[0], p[1]); return min(r-r0, r1-r, p[2]-z0, z1-p[2], c[0]*p[1]-c[1]*p[0], s[1]*p[0]-s[0]*p[1])
    P = [[at(r0, a, z0), at(r1, a, z0), at(r1, a, z1), at(r0, a, z1)] for a in (a0+(a1-a0)*i/n for i in range(n+1))]; g = solid(P, range(4), depth)
    k = 1.0005; g.lo = tuple(v-abs(v)*(k-1)-.002 for v in g.lo); g.hi = tuple(v+abs(v)*(k-1)+.002 for v in g.hi); return g

def plain(g): g.faces = [f for f in g.faces if f[0] == "soft"]; return g      # without ink lines, which would show through a thin wall

# --- the numbers ---------------------------------------------------------------------------------------------------
NB, NV, NT, NM = 18, 11, 12, 10                                 # blades, guide vanes, motor teeth, magnets: blades and vanes share no factor, so no humming
HUB, TIP, RUB, WALL = .155, .485, .4878, .452                   # hub, blade tips, inside of the rub strips, inside of the seat ring
SPIG, SKIRT, VS = .4885, 1.105, .925                           # outside of the seat ring's collar; height of the casing's screws; of the vanes' screws
B1, B2 = .840, 1.106                                            # undersides of the two bearings, 16 high
C0, C1 = .893, .973                                             # stator core, and the magnets beside it
DECK, JOINT, DISC, FACE = 1.105, 1.070, 1.187, 1.265            # top of the drum; seat ring to fan casing; underside and top of the blade roots
MID = (DISC+FACE)/2; TOP, LIP = 1.300, 1.449                    # middle of the blades; fan casing to intake lip; the very top
VA = [270+360*i/NV for i in range(NV)]; VM = [a+180/NV for a in VA]      # guide vanes, the first at the back; and the middles between them
SEAT = [45*i for i in range(8)]; JS = [22.5+45*i for i in range(8)]      # topframe's M12; the casing joint's M8
KEY, LUG, EYES, EYEZ = 294, 15, (VM[4], VM[6]), 1.036           # the core's dowels; how far the lip turns; the lifting eyes and their height (close to the balance point)

def fan_blade():
    """Twisted, cambered blade standing along +P: steep at the hub, flat at the tip, leading edge up and on the side it turns to."""
    r0 = HUB-.0005
    def sec(r): t = (r-r0)/(TIP-r0); return math.radians(70-44*t+5*math.sin(math.pi*t)), .085+.080*t, .013-.008*t, .006+.004*t      # pitch, chord, thickness, camber
    def depth(p):
        r = math.hypot(p[0], p[1]); e = min(r-r0, TIP-r)
        if p[0] <= 0: return -math.hypot(p[0], .05)
        b, c, th, m = sec(min(max(r, r0), TIP)); z = p[2]-MID; u = p[1]*math.cos(b)+z*math.sin(b); n = z*math.cos(b)-p[1]*math.sin(b); k = min(1, (2*u/c)**2)
        return .75*min(e, c/2-abs(u), th/2*(1-.8*k)-abs(n-m*(1-k)))
    P = []
    for i in range(13):
        r = r0+(TIP-r0)*i/12; b, c, th, m = sec(r); up, lo = [], []
        for j in range(9):
            u = c*(j/8-.5); k = (2*u/c)**2
            for side, L in ((1, up), (-1, lo)): n = m*(1-k)+side*th/2*(1-.8*k); y = u*math.cos(b)-n*math.sin(b); L.append((math.sqrt(r*r-y*y), y, MID+u*math.sin(b)+n*math.cos(b)))
        P.append(up+lo[::-1])
    return solid(P, (0, 8), depth)
VZ = (.900, 1.052)
def vane_body(r0=HUB-.0005, r1=WALL+.0005):
    """Curved plate from hub to wall along +P: its top edge leans back to meet the turning air, its lower edge stands straight."""
    lean = lambda z: math.radians(8*(4/9-((z-VZ[0])/.150)**2)); th = lambda z: .0025+.0065*math.sin(math.pi*min(1, max(0, (z-VZ[0])/(VZ[1]-VZ[0])))**.6 if VZ[0] < z < VZ[1] else 0)
    def depth(p):
        r = math.hypot(p[0], p[1])
        if p[0] <= 0: return -math.hypot(p[0], .05)
        return .7*min(r-r0, r1-r, p[2]-VZ[0], VZ[1]-p[2], th(p[2])/2-r*abs(math.atan2(p[1], p[0])-lean(p[2])))
    P = []
    for i in range(7):
        r = r0+(r1-r0)*i/6; up, lo = [], []
        for j in range(11):
            z = VZ[0]+(VZ[1]-VZ[0])*j/10
            for side, L in ((1, up), (-1, lo)): a = lean(z)+side*th(z)/2/r; L.append((r*math.cos(a), r*math.sin(a), z))
        P.append(up+lo[::-1])
    return solid(P, (0, 10), depth)
def foot(e=0, z0=VZ[0], z1=DECK): return prism([(.147-e, -.008-e), (.1555+e, -.005-e), (.1555+e, .005+e), (.147-e, .008+e)], "z", z0, z1)      # a vane's wedge-shaped inner foot
def post():                                                      # the metal of the disc between two roots
    c, s = cs(20); return prism([(.118, .0149), (.1505, .0074), (.1505*c+.0074*s, .1505*s-.0074*c), (.118*c+.0149*s, .118*s-.0149*c)], "z", DISC-.001, FACE)
def cone(z0, z1, out, r0, r1, m=64):
    """Ring with a straight outside and an inside that opens from r0 to r1."""
    g = T(z0, z1, out, r0, m); k = 1/math.hypot(1, (r1-r0)/(z1-z0)); old = g.depth; fix = lambda v: v if math.hypot(v[0], v[1]) > (r0+out)/2 or v[2] < (z0+z1)/2 else (v[0]*r1/r0, v[1]*r1/r0, v[2])
    g.depth = lambda p: min(old(p), (math.hypot(p[0], p[1])-r0-(r1-r0)*(p[2]-z0)/(z1-z0))*k); g.faces = [("soft", [fix(v) for v in f[1]]) for f in g.faces]; return g
def drilled(p, r):
    """Ink for a hole seen from above; the hole itself is in the piece's cuts."""
    return [[tuple(a+b for a, b in zip(at(r*k/6, 30*i, 0), p)), tuple(a+b for a, b in zip(at(r*k/6, 30*i+30, 0), p))] for k in range(1, 7) for i in range(12)]
def spun(shapes, a): return kit._put(shapes, turned(O, UP, a))
def root(e=0, z0=DISC, z1=FACE): return prism([(.118-e, -.0145-e), (.1505+e, -.007-e), (.1505+e, .007+e), (.118-e, .0145+e)], "z", z0, z1)     # a blade's root
def vane(hollow=False): return [vane_body(), foot(), R(0, WALL-.0008, .460, .016, VZ[0], JOINT)]+([rod(at(HUB-.0005, 0, 1.0), (1, 0, 0), WALL-HUB+.001, .0135)] if hollow else [])
NOSE = [(1.275, .155), (1.310, .1495), (1.345, .134), (1.380, .108), (1.412, .073), (1.4425, .026)]       # spinner: height and radius
def cones(P, less=0, soft=True):
    out = [T(a, b, r-less, m=48, r2=q-less) for (a, r), (b, q) in zip(P, P[1:])]
    for g in out: g.faces = [f if f[0] == "soft" else ("soft", f) for f in g.faces]
    return out
def nose_at(r):
    for (a, p), (b, q) in zip(NOSE, NOSE[1:]):
        if q <= r <= p: return a+(b-a)*(p-r)/(p-q), (p-q, b-a)
def swirl():
    P = []
    for i in range(41): r = .040+.098*(i/40); z, (dr, dz) = nose_at(r); k = math.hypot(dr, dz); a = 330*(i/40)**.8; P.append((at(r, a, z), (*[dz/k*c for c in cs(a)], dr/k), .008+.014*i/40))
    out = [bar(p, q, w, .0014, up=n) for (p, n, w), (q, _, _) in zip(P, P[1:])]
    for g in out: g.faces = [("soft", f) for f in g.faces]
    return out
def eyeat(r, a, d): return tuple(p+q for p, q in zip(at(r, a, EYEZ), at(d, a+90, 0)))
def eye(z=EYEZ): return [R(0, .4655, .480, .088, z-.017, z+.017), R(0, .4655, .4995, .014, z-.017, z+.017)]

pages = [
    Page("p1", "Motor housing", "press and screw from the side", "bench", "Screw the motor drum to the tail cone first.", "A cone standing on its blunt end, a bearing in its middle, a smooth drum on top. Eleven slots down the drum: for what?"),
    Page("p2", "Motor core", "stack on a dowel", "bench", "Stack the four core rings in the motor drum first.", "Four toothed iron rings go down one line of dowels, tooth over tooth. A big spring ring snaps in above them."),
    Page("p3", "Coils", "push outward from the middle", "bench", "Push all twelve coils onto their teeth first.", "Copper fills the drum: each coil goes down the middle and out over one tooth."),
    Page("p4", "Wedges and coil ring", "slide down and plug", "bench", "Plug the coil ring onto the coils first.", "Thin strips close the gaps so no coil can creep inward; one ring joins all twelve, with a socket at the back for the power."),
    Page("p5", "Guide vanes", "drop into two slots, one screw each", "bench", "Slide all eleven guide vanes into their slots first.", "The seat ring stands round the drum with nothing between; every vane is a bridge, held by one screw from outside. With the last one in, hub and ring are one wheel."),
    Page("p6", "Magnet rotor", "snap on", "bench", "Fit the magnets and their band first.", "Beside the drum. Ten magnets jump the last bit onto the ten flats, and a cup slides over them so they can't fly off."),
    Page("p7", "Motor together", "lower in and press", "bench", "Lower the rotor into the drum and close the motor cover first.", "The shaft finds the lower bearing. Turn it with two fingers: it clicks from magnet to magnet. The cover also shuts the vanes in their slots.", extra=15),
    Page("p8", "Fan disc", "tighten one nut", "bench", "Tighten the fan nut on the disc first.", "One nut squeezes disc, bearing, spacer and rotor against the shaft's collar. A tab bent up holds it."),
    Page("p9", "Fan blades", "slide in, one opposite another", "bench", "Slide in all eighteen fan blades and screw on the blade ring first.", "The fan opens like a flower, blade by blade; one ring spins on like a jar lid and shuts all eighteen slots."),
    Page("p10", "Spinner", "one long screw, then a push", "bench", "Screw on the spinner and spin the fan first.", "The nose cone, its white swirl, one long screw through the tip. Then push a blade: a metre of fan turns in the open, motor clicking, the swirl winding inward.", extra=20),
    Page("p11", "Fan casing", "lower over, sunk screws", "bench", "Screw the fan casing to the seat ring and slide in the rub strips first.", "A big ring comes down round the blades. Six strips slide in between tips and wall and leave a gap as thin as a coin.", extra=10),
    Page("p12", "Intake lip", "drop and turn", "bench", "Turn the intake lip until the two grooves at the back line up first.", "Eight lugs drop through eight gaps; a short turn and the ring is caught all round.", extra=4),
    Page("p13", "Plugs and lifting eyes", "push through and plug", "bench", "Plug in the power cable and the tip sensor first.", "The cable goes right through the one hollow vane. The sensor snaps into the groove across the joint, so it also locks the lip. Two eyes for the hoist, and up it goes.", extra=12),
]

ZC = 1.0                                                        # height of the power line
pieces = [
    # p1: motor housing
    Piece("BP-511", "Tail cone", "p1", [T(.800, .870, .080, m=48, r2=HUB), T(.868, C0, .1405, .122, 48), T(.806, B1+.016, .042, .020)]+[R(60*i+30, .036, .110, .008, .806, .838) for i in range(6)], "Foot of the motor: carries the lower bearing and lets the air close behind the hub", "Six screws through the drum", "Stands on the bench on its flat end",
          cut=[T(.8065, .874, .0715, .0425, 48, r2=.147), T(.862, .90, .122, 0, 48), T(B1, .90, .0310), T(.832, .90, .020)]+[rod(at(.12, 60*i, .8805), at(1, 60*i, 0), .03, .003) for i in range(6)], way=[ups(.20)], carry="two-hand", mat="frame", made="cast aluminium"),
    Piece("B-30062", "Bearing 30×62", "p1", [T(B1, B1+.016, .031, .015)], "Lets the shaft turn; its outer ring can creep a little when the motor gets warm", "Pressed in the tail cone", "Tight in its bore", way=[ups(.20)], mat="steel", made="bearing steel", ready="Sealed ball bearing, 62 mm", carry="pocket"),
    Piece("BP-512", "Motor drum", "p1", [T(.870, VZ[0], HUB, .141, 48), T(VZ[0]-.001, DECK, .1472, .141, 48)]+[arc(.1465, HUB, a+2.05, a+360/NV-2.05, VZ[0]-.001, DECK) for a in VA], "Holds the motor's core inside and the guide vanes outside", "Six screws into the tail cone, from the side", "Its lower end over the tail cone's collar",
          cut=[spun(foot(.0004, VZ[0]-.0004, 1.2), a) for a in VA]+[rod(at(.13, 60*i, .8805), at(1, 60*i, 0), .04, .003) for i in range(6)]+[rod(at(.149, 60*i, .8805), at(1, 60*i, 0), .02, .0052) for i in range(6)]+[V(.1408, KEY, C0-.0002, 1.2, .0031), T(.9730, .9766, .1426, .13, 48), T(1.1007, 1.2, .1446, .13, 48)]
          +[V(.1492, a, DECK-.012, 1.2, .003) for a in VM]+[rod(at(.13, 270, ZC), at(1, 270, 0), .04, .0085)], way=[ups(.25)], carry="two-hand", mat="steel", made="aluminium"),
    Piece("H-06016@drum", "Screw M6×16", "p1", screw(at(.149, 0, .8805), .016, .006, (-1, 0, 0)), "Holds drum and tail cone together, its head flush in the wall", "Threads in the tail cone's collar", "Its thread", way=[(.06, 0, 0)], around=(6, O, UP), mat="yellow", carry="pocket", tool="torque wrench"),
    # p2: core
    Piece("D-06040@core", "Dowel 6×40", "p2", [V(.1408, KEY, C0, C0+.040, .003)], "Lies half in the drum and half in the core: lines the rings up tooth over tooth and stops them turning", "Trapped between the two", "Its groove in the drum", way=[ups(.25)], at=(O, ups(.040)), mat="brass", carry="pocket", made="hardened steel"),
    Piece("BP-513", "Core ring", "p2", [T(C0, C0+.020, .1405, .115, 48)]+[R(360*i/NT, .0765, .1165, .018, C0, C0+.020) for i in range(NT)], "Thin iron sheets, pressed into a toothed ring: leads the magnetism of the coils", "On the dowels, one on another", "The tail cone's collar", cut=[V(.1408, KEY, .8, 1.2, .0031)]+[R(30*i+15, .0773, .0797, .0263, .8, 1.2) for i in range(NT)],
          way=[ups(.25)], at=[ups(.020*i) for i in range(4)], mat="dark", made="silicon steel sheet"),
    Piece("R-282", "Spring ring Ø282", "p2", [T(.9733, .9763, .1424, .134, 48)], "Keeps the four rings pressed together", "Snaps into the drum's groove", "Its own spring", way=[ups(.25)], mat="steel", made="spring steel"),
    # p3, p4: coils
    Piece("BP-515", "Coil", "p3", [box(.0805, .1135, s*.0132-.0038, s*.0132+.0038, .881, .985) for s in (1, -1)]+[box(.0805, .1135, -.017, .017, a, a+.0115) for a in (.881, .9735)]+[V(.102, 0, .985, .9905, .003)], "Copper wire wound on a frame; pulls and pushes the magnets as the power goes round", "Slipped over a tooth, shut in by two wedges", "Its tooth",
          way=[(-.070, 0, .22), (-.070, 0, 0)], around=(NT, O, UP), mat="copper", carry="pocket", made="copper"),
    Piece("BP-516", "Slot wedge", "p4", [R(15, .0775, .0795, .0258, C0, .9755)], "Keeps the two coils beside it from creeping inward", "Slides down grooves in two teeth", "Its grooves", way=[ups(.20)], around=(NT, O, UP), mat="ivory", carry="pocket", made="glass plastic"),
    Piece("BP-517", "Coil ring", "p4", [T(.9855, .9925, .121, .085, 48), box(-.016, .016, -.139, -.112, .9855, 1.0135)], "Joins the twelve coils into three groups and brings them out to one socket at the back", "Twelve sockets pushed over the coils' pins", "The pins", cut=[V(.102, 30*i, .98, 1.0, .0033) for i in range(NT)]+[rod((0, -.16, ZC), (0, 1, 0), .045, .0053), rod((0, -.16, ZC), (0, 1, 0), .0245, .0072)], way=[ups(.20)], mat="green", made="plastic with copper bars"),
    # p5: guide vanes
    Piece("BP-518", "Seat ring", "p5", [T(.800, .814, .540, WALL, 64), T(.800, VZ[0], .466, WALL, 64), T(VZ[0]-.001, JOINT, .466, .4604, 64), T(JOINT-.014, JOINT, .500, .4604, 64), T(JOINT-.001, 1.078, SPIG, WALL, 64), cone(1.078, 1.160, SPIG, WALL, .4875), box(-.042, .042, -.478, -.455, ZC-.042, ZC+.042)]+[R(a, .464, .495, .008, .812, .860) for a in JS]+[plain(arc(WALL, .4610, a+1.04, a+360/NV-1.04, VZ[0]-.001, JOINT)) for a in VA], "Foot of the whole fan: its flange sits on the booster's frame, its wall holds the vanes", "Eight M12 screws of the top frame, last of all", "Stands on the bench round the drum",
          cut=[R(a, WALL-.01, .4604, .0166, VZ[0]-.0004, 1.2) for a in VA]+[V(.520, a, .79, .82, .0067) for a in SEAT]+[rod(at(.46, a, SKIRT), at(1, a, 0), .04, .003) for a in JS]+[rod(at(.45, a, VS), at(1, a, 0), .03, .0033) for a in VA]+[rod((0, -.44, ZC), (0, -1, 0), .05, .0085), box(-.0072, .0072, -.51, -.4940, JOINT-.02, 1.1)]
          +[rod((x, -.45, z), (0, -1, 0), .04, .003) for x in (-.032, .032) for z in (ZC-.032, ZC+.032)]+[rod(eyeat(.45, a, d), at(1, a, 0), .03, .004) for a in EYES for d in (-.031, .031)], way=[ups(.40)], carry="crane", mat="frame", made="cast aluminium"),
    Piece("BP-519", "Guide vane", "p5", spun(vane(), VA[1]), "Catches the turning air and sends it straight down; together they carry the hub in the middle", "Its inner foot in a wedge-shaped slot of the drum, its outer foot in a slot of the seat ring with a screw from outside", "Both slots", cut=[rod(at(.448, VA[1], VS), at(1, VA[1], 0), .02, .003)], way=[ups(.30)], around=(NV-1, O, UP, 360/NV), mat="brass", made="aluminium"),
    Piece("BP-520", "Hollow vane", "p5", spun(vane(True), 270), "The vane at the back: has a pipe through it for the power cable", "The same two feet and screw as its neighbours", "Both slots", cut=[rod((0, -.14, ZC), (0, -1, 0), .33, .0085), rod(at(.448, 270, VS), at(1, 270, 0), .02, .003)], way=[ups(.30)], mat="ochre", made="aluminium"),
    Piece("H-06016@vanes", "Screw M6×16", "p5", screw(at(.466, VA[0], VS), .016, .006, at(-1, VA[0], 0)), "Holds a guide vane against the pull of the fan", "Through the seat ring's wall into the vane's outer foot", "Its thread", way=[at(.06, VA[0], 0)], around=(NV, O, UP), mat="yellow", carry="pocket", tool="torque wrench"),
    # p6: rotor (built beside the drum; the kit checks each piece going down inside it, which is tighter)
    Piece("BP-521", "Fan shaft", "p6", [T(.837, B1+.016, .015), T(B1+.016, .880, .019), T(.880, .889, .026), T(.889, .977, .018), T(.977, 1.250, .015), T(1.250, 1.285, .012)], "Joins motor and fan", "Runs in two bearings; one nut pulls everything against its collar", "Stands in the hole of the bench tray", cut=[V(.018, 0, .9368, 1.0, .0031), V(.015, 0, 1.2098, 1.3, .0031)]+[T(1.250, 1.30, .006)], way=[ups(.45)], mat="steel", made="hardened steel"),
    Piece("BP-522", "Magnet wheel", "p6", [prism([at(.0605/math.cos(math.pi/NM), 18+36*i, 0)[:2] for i in range(NM)], "z", .889, .9735), T(.889, .977, .028), T(.889, C0, .0725, m=40)]+[R(18+36*i, .058, .0675, .0035, C0, C1) for i in range(NM)], "Ten flats with a rib between them, one for each magnet", "A dowel half in the shaft; squeezed by the fan nut", "The shaft's collar",
          cut=[T(.899, 1.0, .0500, .0280, 40), T(.8, 1.2, .018), V(.018, 0, .9368, 1.0, .0031)]+[V(.0553, 120*i, .955, 1.0, .003) for i in range(3)], way=[ups(.45)], mat="dark", made="steel"),
    Piece("D-06040@rotor", "Dowel 6×40", "p6", [V(.018, 0, .937, .977, .003)], "Hands the magnets' pull to the shaft", "Dropped in a round hole, half in the shaft, half in the wheel; the spacer shuts it in", "Its hole", way=[ups(.45)], mat="brass", carry="pocket", made="hardened steel"),
    Piece("BP-523", "Magnet", "p6", [box(.0605, .0705, -.0150, .0150, C0, C1)], "Pulled round by the coils. Neighbours go in opposite way up: the blue dot shows on every second one", "Its own pull, two ribs, and the band outside", "Sticks to its flat by itself", way=[ups(.40)], around=(NM, O, UP), mat="glass", carry="pocket", made="magnet steel"),
    Piece("BP-524", "Magnet band", "p6", [T(C0, .9775, .0742, .0725, 48), T(.9735, .9775, .0742, .0490, 48)], "Keeps the magnets on when the motor runs fast", "Slides over all ten; three screws through its lid", "Close fit round the magnets", cut=[V(.0553, 120*i, .95, 1.0, .003) for i in range(3)], way=[ups(.40)], mat="cockpit", carry="pocket", made="carbon composite"),
    Piece("H-06016@band", "Screw M6×16", "p6", screw(at(.0553, 0, .9775), .016, .006), "Holds the band's lid down on the magnets", "Threads in the magnet wheel", "Its thread", way=[ups(.35)], around=(3, O, UP), mat="yellow", carry="pocket", tool="torque wrench"),
    # p7: motor together
    Piece("BP-525", "Spacer tube", "p7", [T(.977, B2, .020, .015)], "Sets the distance from magnet wheel to upper bearing", "Squeezed between them by the fan nut", "Stands on the magnet wheel", way=[ups(.35)], mat="brass", carry="pocket", made="aluminium"),
    Piece("OR-288", "Round seal Ø288", "p7", [T(1.1010, DECK, .1444, .1404, 48)], "Keeps rain out of the motor", "Squeezed under the motor cover", "Lies in a step of the drum", way=[ups(.20)], mat="rubber", made="rubber"),
    Piece("BP-526", "Motor cover", "p7", [T(DECK, DECK+.006, HUB, .040, 48), T(1.096, 1.130, .043)]+[R(60*i, .040, .136, .008, 1.094, DECK+.001) for i in range(6)], "Closes the motor, holds the upper bearing, and shuts the vanes' feet in their slots", "Eleven screws, one between each two vanes", "The drum's top",
          cut=[T(1.09, B2, .0215), T(B2, 1.2, .0310), T(1.1223, 1.1241, .0342, .02), T(1.1241, 1.2, .0362)]+[V(.1492, a, 1.09, 1.12, .0033) for a in VM], way=[ups(.25)], mat="frame", made="cast aluminium"),
    Piece("H-06016@cover", "Screw M6×16", "p7", screw(at(.1492, VM[0], DECK+.006), .016, .006), "Holds the motor cover", "Threads in the drum's wall", "Its thread", way=[ups(.15)], around=(NV, O, UP), mat="yellow", carry="pocket", tool="torque wrench"),
    Piece("B-30062@top", "Bearing 30×62", "p7", [T(B2, B2+.016, .031, .015)], "Carries the fan's weight and pull", "Pressed in the cover and on the shaft", "Tight in its bore", way=[ups(.20)], mat="steel", made="bearing steel", ready="Sealed ball bearing, 62 mm", carry="pocket"),
    Piece("R-62", "Spring ring Ø62", "p7", [T(1.1225, 1.1239, .0338, .0285)], "Keeps the upper bearing, and with it the whole rotor, in the cover", "Snaps into the cover's groove", "Its own spring", way=[ups(.20)], mat="steel", made="spring steel", carry="pocket"),
    # p8: disc
    Piece("BP-527", "Fan disc", "p8", [T(1.180, FACE, .1183, .105, 54), T(1.180, DISC, .150, .105, 54)]+[spun(post(), 20*i) for i in range(NB)]+[T(1.205, 1.230, .110, .020, 40), T(1.122, 1.250, .023, .010), T(1.124, 1.182, .150, .140, 54), T(1.230, 1.2755, .098, .088, 54)], "Carries eighteen blades in eighteen slots", "A dowel half in the shaft, and one nut", "Rests on the upper bearing's inner ring",
          cut=[T(1.0, 1.4, .015), V(.015, 0, 1.2098, 1.3, .0031)]+[V(.127, a, 1.252, 1.30, .003) for a in (10, 190)]+[V(.066, 60*i+30, 1.19, 1.24, .016, 16) for i in range(6)], way=[ups(.30)], carry="two-hand", mat="dark", made="forged titanium"),
    Piece("D-06040@disc", "Dowel 6×40", "p8", [V(.015, 0, 1.210, 1.250, .003)], "Turns the fan disc with the shaft", "Dropped in a round hole, half in the shaft, half in the disc; the tab washer shuts it in", "Its hole", way=[ups(.25)], mat="brass", carry="pocket", made="hardened steel"),
    Piece("BP-528", "Tab washer", "p8", [T(1.250, 1.252, .0215, .012), box(-.006, .006, .0196, .0216, 1.2505, 1.262)], "Its tab is bent up against the nut's flat, so the nut can't come loose", "Under the fan nut", "Lies on the disc", way=[ups(.20)], mat="brass", carry="pocket", tool="mallet", made="soft steel"),
    Piece("BP-529", "Fan nut", "p8", [hexa((0, 0, 1.252), UP, .018, .036)], "One nut that squeezes disc, bearing, spacer and magnet wheel against the shaft's collar", "Threads on the shaft", "Its thread", cut=[T(1.2, 1.3, .012)], way=[ups(.15)], mat="yellow", carry="pocket", tool="torque wrench"),
    # p9: blades
    Piece("BP-530", "Fan blade", "p9", [fan_blade(), root(), arc(.1498, HUB, -9.8, 9.8, DISC, FACE, 6)], "Twisted, because its tip runs three times as fast as its foot; throws the air down", "Its root widens inward and slides down into a slot of the disc", "Its slot", way=[ups(.25)], around=(NB, O, UP), mat="steel", made="carbon composite on a metal root"),
    Piece("BP-531", "Blade ring", "p9", [T(FACE, FACE+.010, .150, .098, 54)], "Lid over all eighteen slots", "Screws onto the disc's collar by hand, like a jar lid", "Its thread", cut=[V(.127, 10+20*i, 1.2, 1.3, .0033) for i in range(NB)], way=[ups(.20)], mat="ochre", made="titanium"),
    Piece("H-06016@blades", "Screw M6×16", "p9", screw(at(.127, 10, FACE+.010), .016, .006), "Stops the blade ring turning back: there is always a hole of its eighteen over the thread", "Threads in the disc", "Its thread", way=[ups(.12)], around=(2, O, UP), mat="yellow", carry="pocket", tool="torque wrench"),
    # p10: spinner
    Piece("BP-532", "Spinner", "p10", cones(NOSE)+[T(NOSE[0][0]-.0003, NOSE[0][0]+.0005, HUB, .149, 64)], "Leads the air to the blades and covers nut and roots", "One long screw through its tip into the shaft; two notches over the screws of the blade ring", "Its two notches",
          cut=[T(a, b+.0001, r-.005, .013 if b < 1.42 else 0, 48, r2=q-.005) for (a, r), (b, q) in zip([(1.270, .118), (1.2865, .1175)], [(1.2865, .1175), (1.2866, .1175)])]+[T(a, b+.0002, r-.006, .0125, 48, r2=q-.006) for (a, r), (b, q) in zip([(1.2865, .1528), *NOSE[1:4]], NOSE[1:5])]
          +[T(1.26, 1.45, .0065), T(1.4305, 1.45, .0102), T(1.26, 1.2872, .030)]+[V(.127, a, 1.27, 1.2835, .0062) for a in (10, 190)], way=[ups(.20)], mat="dark", made="glass composite"),
    Piece("H-12160", "Screw M12×160", "p10", screw((0, 0, 1.4308), .160, .012), "Holds the spinner", "Threads in the end of the shaft", "Its thread", way=[ups(.20)], mat="yellow", carry="pocket", tool="torque wrench", made="steel"),
    Piece("BP-533", "Swirl mark", "p10", swirl(), "Shows from far off that the fan is turning", "Stuck on", "Its glue", way=[ups(.10)], mat="ivory", made="plastic film", carry="pocket"),
    # p11: casing
    Piece("BP-534", "Fan casing", "p11", [T(JOINT, 1.162, .500, SPIG, 64), T(1.160, TOP, .500, .4922, 64)], "Fits close round the blade tips, so no air slips back", "Its skirt over the seat ring's collar, eight sunk screws from the side", "Stands on the seat ring",
          cut=[T(1.2752, 1.31, .4940, .48, 64), T(1.2775, 1.2870, .4970, .48, 64)]+[arc(.480, .4970, a-LUG-4.4, a-LUG+4.4, 1.28, 1.31) for a in JS]+[rod(at(.46, a, SKIRT), at(1, a, 0), .05, .0033) for a in JS]+[rod(at(.4938, a, SKIRT), at(1, a, 0), .05, .0051) for a in JS]
          +[box(-.0072, .0072, -.51, -.4940, 1.06, 1.21), box(-.0104, .0104, -.51, -.4942, 1.2066, 1.31), rod((0, -.48, 1.225), (0, -1, 0), .03, .0073)], way=[ups(.40)], carry="crane", mat="frame", made="aluminium"),
    Piece("H-06016@casing", "Screw M6×16", "p11", screw(at(.4938, JS[0], SKIRT), .016, .006, at(-1, JS[0], 0)), "Holds fan casing and seat ring together, its head flush in the wall", "Threads in the seat ring's collar", "Its thread", way=[at(.06, JS[0], 0)], around=(8, O, UP), mat="yellow", carry="pocket", tool="torque wrench"),
    Piece("BP-535", "Rub strip", "p11", [arc(RUB, .492, 271.2, 328.8, 1.1624, 1.2745)], "Soft wall round the tips: if a blade ever touches, the strip wears and the blade doesn't", "Slides down the casing's step; the intake lip shuts it in", "Its step", way=[ups(.20)], around=(6, O, UP), mat="ochre", made="soft plastic foam"),
    # p12: lip
    Piece("BP-536", "Intake lip", "p12", [T(TOP, 1.436, .500, RUB, 64), T(1.436, LIP, .500, RUB+.0005, 64, r2=.4940), T(1.2752, TOP+.001, .4936, RUB, 64)]+[arc(.4925, .4966, a-4, a+4, 1.2785, 1.2860) for a in JS], "Smooth mouth of the fan; shuts the rub strips in", "Eight lugs under the edge of the casing, a short turn; the tip sensor locks it", "Its lugs",
          cut=[box(-.0104, .0104, -.51, -.4942, 1.29, 1.3180)], way=(), apart=ups(.3), carry="two-hand", mat="cockpit", made="carbon composite"),
    # p13: plugs and eyes
    Piece("BP-537", "Power cable", "p13", [rod((0, -.4775, ZC), (0, 1, 0), .3385, .007), rod((0, -.139, ZC), (0, 1, 0), .021, .005)], "Takes the power through the hollow vane to the coils", "Plugs into the coil ring", "Its plug", way=[(0, -.40, 0)], mat="rubber", made="copper and rubber", carry="pocket"),
    Piece("BP-538", "Power socket", "p13", [box(-.040, .040, -.484, -.478, ZC-.040, ZC+.040), rod((0, -.484, ZC), (0, -1, 0), .015, .030, m=28)], "Where the booster's own plug goes in, from behind", "Pushed onto the cable's end, four screws", "The cable's end", cut=[rod((0, -.489, ZC), (0, -1, 0), .02, .024)]+[rod((x, -.47, z), (0, -1, 0), .02, .0033) for x in (-.032, .032) for z in (ZC-.032, ZC+.032)], way=[(0, -.12, 0)],
          mat="green", made="aluminium and plastic", ready="Sealed connector, 80 mm", carry="pocket"),
    Piece("H-06016@socket", "Screw M6×16", "p13", screw((.032, -.484, ZC+.032), .016, .006, (0, 1, 0)), "Holds the power socket", "Threads in the seat ring's pad", "Its thread", way=[(0, -.06, 0)], at=[(0, 0, 0), (-.064, 0, 0), (0, 0, -.064), (-.064, 0, -.064)], mat="yellow", carry="pocket", tool="torque wrench"),
    Piece("BP-539", "Tip sensor", "p13", [box(-.010, .010, -.4995, -.4945, 1.2070, 1.3175), rod((0, -.4946, 1.225), (0, 1, 0), .0061, .007)], "Feels every blade tip go by, through the gap between two strips: that gives the speed. Its upper end locks the lip", "Snaps into the groove across casing and lip", "Its spring clips", way=[(0, -.08, 0)], mat="green", made="steel and plastic", ready="Sealed electronic sensor, 111 mm", carry="pocket"),
    Piece("BP-540", "Sensor lead", "p13", [box(-.006, .006, -.4995, -.4945, 1.0305, 1.2068)], "Joins the tip sensor to the power socket", "Pressed into its groove; a plug at each end", "Its groove", way=[(0, -.08, 0)], mat="rubber", made="copper and rubber", carry="pocket"),
    Piece("BP-541", "Lifting eye", "p13", spun(eye(), EYES[0]), "The two eyes sit beside the balance point, on the side that is up when the booster's top lies on its back", "Two screws into the seat ring", "Held by hand", cut=[rod(at(.489, EYES[0], EYEZ), at(1, EYES[0]+90, 0), .03, .0068), rod(at(.489, EYES[0], EYEZ), at(-1, EYES[0]+90, 0), .03, .0068)]+[rod(eyeat(.45, EYES[0], d), at(1, EYES[0], 0), .06, .0043) for d in (-.031, .031)],
          way=[at(.10, EYES[0], 0)], around=(2, O, UP, EYES[1]-EYES[0]), mat="yellow", made="forged steel", carry="pocket"),
    Piece("H-08025@eye", "Screw M8×25", "p13", screw(eyeat(.480, EYES[0], .031), .025, .008, at(-1, EYES[0], 0)), "Holds a lifting eye", "Threads in the seat ring", "Its thread", way=[at(.06, EYES[0], 0)], around=(2, O, UP, EYES[1]-EYES[0]), at=(O, at(-.062, EYES[0]+90, 0)), mat="yellow", carry="pocket", tool="torque wrench"),
]
# --- what moves ----------------------------------------------------------------------------------------------------
P = {p.pn: p for p in pieces}
def on(*pp): return [p.pn for p in pieces if p.page in pp]
WHEEL = on("p6"); ROTOR = WHEEL+["BP-525"]+on("p8", "p9", "p10")
def lip(t): return turned(O, UP, -LUG, ups(.05*(1-2*t))) if t < .5 else turned(O, UP, -LUG*(2-2*t))
MOVES = [("spin the fan", ROTOR, lambda t: turned(O, UP, 360*t)), ("lower the magnet rotor in", WHEEL, lambda t: ups(.30*(1-t)), on("p7", "p8", "p9", "p10", "p11", "p12", "p13")), ("drop the intake lip and turn it home", ["BP-536"], lip, on("p13"))]
# the top's frame round it, as the README gives it: seat, the four uprights, the front of its two rims. The top lies on its back, so the open front is up: the fan is let down between the rims, then slides home.
AROUND = [T(.74, .80, .54, .44, 48)]+[box(x-.04, x+.04, y-.04, y+.04, .26, 2.25) for x in (-.64, .64) for y in (-.52, .42)]+[box(-.49, .49, .49 if z < 1 else .61, .52 if z < 1 else .64, z-.015, z+.015) for z in (.50, 1.90)]
P["BP-518"].add[0].faces.extend(f for a in SEAT for f in drilled(at(.520, a, .8144), .0067))
SUB = kit.Sub("fan", "Intake fan", (511, 549), (-.54, .54, -.54, .54, .80, 1.45), pages, pieces, fixed=AROUND, mount=[(0, 1.30, .12), (0, 0, .12)], moves=MOVES, view=(35, 20), units=2)

def extra():
    """What the kit doesn't ask: the round room, the blades' gaps in millimetres, the wrench on the eight seat screws, weight, balance and the blades' pull."""
    bad = []; every = [q for p in pieces for q in p.placed]
    for q in every:
        r = max(math.hypot(*q.put(v)[:2]) for g in q.piece.add for f in g.faces for v in (f[1] if f[0] == "soft" else f)); top = .5401 if q.key == "BP-518" else .5001
        if r > top: bad.append(f"{q.key} reaches radius {r:.4f}")
    b = P["BP-530"].placed; pts = [v for f in P["BP-530"].add[0].faces if f[0] == "soft" for v in f[1]]; pts = list(dict.fromkeys(pts)); spin = set(ROTOR); gap = {}
    far = [v for v in pts if math.hypot(*v[:2]) > .165]
    for q in every:                                              # each corner of a blade taken right round, 1 degree at a time, against everything that stands still
        if q.key in spin or q.hi[2] < 1.12: continue
        for d in range(360):
            c, s = cs(d)
            for x, y, z in far: gap[q.key] = min(gap.get(q.key, 9), -q.depth((c*x-s*y, s*x+c*y, z)))
    near = min(-b[1].depth((x, y, z+k*.005)) for x, y, z in far for k in range(51))        # a blade going down beside one that is in
    say = ", ".join(f"{P[k].name.lower()} {v*1000:.1f}" for k, v in sorted(gap.items(), key=lambda t: t[1])[:3]); print(f"  Blades, a full turn, nearest things standing still, mm: {say}. Between two blades while one slides in: at least {near*1000:.0f} mm.")
    if min(gap.values()) < .002 or near < .004: bad.append("a blade comes too near")
    for a in SEAT:                                               # head, washer and a 20 mm wide socket with its extension, straight up out of the fan
        tool = Piece("H-1", "", "p1", [V(.520, a, .8142, .8167, .012), V(.520, a, .8167, .8290, .010), V(.520, a, .8290, 1.60, .010)], "", "", "").placed[0]
        bad += [f"no room for the wrench at {a}: {q.key}" for q in every if kit.meet(tool, q)]
    W = [(kit.weight(q.piece, 4000), [(l+h)/2 for l, h in zip(q.lo, q.hi)]) for q in every]; m = sum(w for w, _ in W); z = sum(w*c[2] for w, c in W)/m
    turn = sum(kit.weight(p, 4000)*len(p.placed) for p in pieces if p.pn in spin); wb = kit.weight(P["BP-530"], 20000); w = 3000*2*math.pi/60; print(f"  Weight {m:.0f} kg, balance at A {z:.3f} (eyes at {EYEZ}); turning part {turn:.0f} kg; blade {wb:.2f} kg.")
    import random
    r = random.Random(1); g = b[0]; lo, hi = g.lo, g.hi; S = [q for q in ([r.uniform(l, h) for l, h in zip(lo, hi)] for _ in range(40000)) if g.depth(q) > 0]; rc = sum(math.hypot(q[0], q[1]) for q in S)/len(S)
    F = wb*rc*w*w; print(f"  At 3000 turns a minute: tips {TIP*w:.0f} m/s, blade's middle at {rc:.3f} m, pull {F/1000:.1f} kN, {F/(.014*(FACE-DISC))/1e6:.0f} MPa in the root's neck.")
    tilt = math.degrees(math.atan(abs(z-EYEZ)/(.489*math.sin(math.radians(EYES[0]))))); print(f"  Hanging by its eyes it tips {tilt:.1f} degrees from level.")
    if tilt > 5: bad.append("it hangs too crooked")
    print(*("  FAIL "+x for x in bad), sep="\n") if bad else print("  Room, gaps, wrench and balance: clear."); return bad

# --- pictures ------------------------------------------------------------------------------------------------------
LINE = [["H-12160"], ["BP-533"], ["BP-532"], ["BP-536"], ["BP-535"], ["H-06016@blades"], ["BP-531"], ["BP-530"], ["BP-529"], ["BP-528"], ["BP-527"], ["D-06040@disc"], ["BP-534"], ["H-06016@casing"], ["R-62"], ["B-30062@top"], ["H-06016@cover"], ["BP-526"], ["OR-288"], ["BP-525"],
        ["H-06016@band"], ["BP-524"], ["BP-523"], ["BP-522"], ["D-06040@rotor"], ["BP-521"], ["BP-517"], ["BP-516"], ["BP-515"], ["R-282"], ["BP-513", 3], ["BP-513", 2], ["BP-513", 1], ["BP-513", 0], ["D-06040@core"], ["BP-519", "BP-520"], ["BP-518"], ["H-06016@drum"], ["BP-512"], ["B-30062"], ["BP-511"]]      # top to bottom
def picture_sub(title, moves):
    """A copy for a picture: (part number, which places or None, offset) for each entry."""
    ps = []
    for pn, which, o in moves:
        q = copy.copy(P[pn]); q.placed = [copy.copy(z) for z in (q.placed if which is None else [q.placed[i] for i in which])]; ps.append(q)
        for z in q.placed: z.piece = q; z.off = tuple(a+b for a, b in zip(z.off, o)); z.lo = tuple(a+b for a, b in zip(z.lo, o)); z.hi = tuple(a+b for a, b in zip(z.hi, o))
        q.apart = O
    return kit.Sub("fan", title, SUB.numbers, SUB.room, pages, ps, view=SUB.view)
def laid_out(el, gap=.014):
    s, c = math.sin(math.radians(el)), math.cos(math.radians(el)); out, level, last, base = [], 0, 0, {}
    for e in LINE:
        pns = [x for x in e if isinstance(x, str)]; which = next(([x] for x in e if isinstance(x, int)), None); Z = [z for pn in pns for z in (P[pn].placed if which is None else [P[pn].placed[i] for i in which])]
        lo, hi = min(z.lo[2] for z in Z), max(z.hi[2] for z in Z); r = max(max(abs(v) for v in z.lo[:2]+z.hi[:2]) for z in Z)
        d = level-(hi*c+min(r, max(last, .02))*s+gap if r <= last else hi*c+r*s+gap)      # a small thing may hang close under a big one, a big one needs room for its far rim
        for pn in pns: out.append((pn, which, ups(d/c))); base[pn] = d/c
        level, last = lo*c+d-r*s, r
    return out, base
VIEW, EL = 145, 14
def pictures():
    from PIL import Image
    S = os.environ.get("SCRATCH") or tempfile.mkdtemp(); every, base = laid_out(EL); s = base["BP-518"]; f = base["BP-534"]
    aside = lambda r, a, z: tuple(p+q for p, q in zip(at(r, a, 0), ups(z)))
    every += [("BP-537", None, aside(.36, 270, s)), ("BP-538", None, aside(.62, 270, s)), ("H-06016@socket", None, aside(.72, 270, s)), ("BP-540", None, aside(.12, 270, f)), ("BP-539", None, aside(.12, 270, f+.06))]
    every += [("H-06016@vanes", [i], aside(.09, a, s)) for i, a in enumerate(VA)]
    every += [(pn, w, aside(d, EYES[0], s-k)) for k in (0, .13) for pn, w, d in (("BP-541", [0], .10), ("H-08025@eye", [0, 2], .17))]      # both drawn on the side that faces us
    assert {e[0] for e in every} == set(P), set(P) ^ {e[0] for e in every}
    kit.draw(picture_sub("Intake fan, pulled apart along its shaft", every), os.path.join(kit.HERE, "fan-apart.jpg"), 0, view=(VIEW, EL), size=(1400, 3400), fit=.62)
    shown = on(*[f"p{i}" for i in range(1, 11)]); views = (("In the open, when it is spun by hand", shown, 30), ("Finished, from the front", list(P), 52), ("Finished, from underneath", list(P), -38))
    page = Image.new("RGB", (2400, 800))
    for i, (t, pns, el) in enumerate(views): kit.draw(picture_sub(t, [(pn, None, O) for pn in pns]), f"{S}/fan-{i}.jpg", 0, view=(VIEW, el), size=(800, 800), names=False, fit=.94); page.paste(Image.open(f"{S}/fan-{i}.jpg"), (800*i, 0))
    page.save(os.path.join(kit.HERE, "fan-together.jpg"), quality=88)
if __name__ == "__main__":
    if "draw" in sys.argv: pictures(); sys.argv.remove("draw")
    if "look" in sys.argv: sys.exit()
    if extra(): sys.exit(1)
    kit.main(SUB)
