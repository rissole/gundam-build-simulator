"""The roll ring. x out, y forward, z up. Run with draw for the list and two drawings.
The drawings use the centre mark. The fitted wheel starts on the outward dog."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit
from kit import Page, Piece, Sub, box, prism, rod, turned
from motor import Kitbag, cyl, pol, O, X, Y, Z, neg

P = Kitbag()
add, screws = P.add, P.screws
UP = [(0, 0, -.15)]
DOWN = [(0, 0, .15)]
AL = "aluminium alloy"
CENTRE = (.330, 0, 0)
BOLTS = [22.5+45*i for i in range(8)]
LOWER = [pol(.300, a, -1.74) for a in BOLTS]
DRIVE = {"drive", "field", "rotor", "lid", "wire", "mesh"}


def tube(a, b, radius, bore=0, centre=(0, 0)):
    return cyl(-b, -a, radius, bore, centre, m=48)


def sector(a, b, inner, outer, t0, t1, n=1):
    """Keep every corner inside the turning circle."""
    angles = [a+(b-a)*i/n for i in range(n+1)]
    return [prism([pol(r, t)[:2] for r, t in ((inner, i), (outer, i), (outer, j), (inner, j))],
                  "z", -t1, -t0) for i, j in zip(angles, angles[1:])]


def spin(shapes, angle):
    return kit._put(shapes, turned(O, Z, angle))


def gear(c, lo, hi, n, module, phase=0, bore=0):
    """Matching involute teeth with 20 degree pressure angle. Each flank
    gives up 0.06 mm at the pitch line. A radial land closes each root."""
    pitch = n*module/2
    root, tip = pitch-1.2*module, pitch+.95*module
    alpha = math.radians(20)
    base = pitch*math.cos(alpha)
    step = 2*math.pi/n
    ref = math.radians(phase)
    neutral = step/4 + math.tan(alpha)-alpha - .00006/pitch

    def half(radius):
        if radius <= base:
            return neutral
        t = math.acos(base/radius)
        return neutral+t-math.tan(t)

    def depth(q):
        x, y = q[0]-c[0], q[1]-c[1]
        r = math.hypot(x, y)
        a = (math.atan2(y, x)-ref+step/2) % step-step/2
        flank = (half(min(r,tip))-abs(a))*min(base,r)
        return min(q[2]-lo, hi-q[2], r-bore, tip-r, max(root-r,flank))

    def polar(r, a, z):
        return c[0]+r*math.cos(a), c[1]+r*math.sin(a), z

    radii = [root] if root < base else []
    start = max(root,base)
    radii += [start+(tip-start)*i/6 for i in range(7)]
    faces = []
    for i in range(n):
        centre = ref+i*step
        profile = [(r,centre-s*half(r)) for s in (1,-1)
                   for r in (radii if s == 1 else reversed(radii))]
        profile += [(root,centre+step-half(root))]
        for a,b in zip(profile,profile[1:]):
            faces.append(("soft", [polar(*a, lo), polar(*b, lo), polar(*b, hi), polar(*a, hi)]))
        # Divide each end face at the root so the flank is never filled
        # across the gap to its neighbour.
        for z in (lo,hi):
            faces.append(("soft", [polar(*v,z) for v in profile[:-1]]))
            for a,b in ((profile[0][1],profile[-2][1]), (profile[-2][1], profile[-1][1])):
                faces.append(("soft", [polar(bore,a,z),polar(root,a,z),polar(root,b,z),polar(bore,b,z)]))
        for a,b in ((profile[0][1],profile[-2][1]), (profile[-2][1], profile[-1][1])):
            faces.append(("soft", [polar(bore,a,lo),polar(bore,b,lo),polar(bore,b,hi),polar(bore,a,hi)]))
    return kit.Shape((c[0]-tip,c[1]-tip,lo),(c[0]+tip,c[1]+tip,hi),depth,faces)


# Each of these three stationary members screws straight into AR-159 from below.
# The wheel's weight hangs on the bottom collar, leaving room for the wire.
post = add("AR-201", "Hollow post", "post", [
    tube(1.58, 1.60, .231, .08), tube(1.60, 1.694, .117, .08),
    box(.214, .423, -.090, .090, -1.60, -1.58)],
    "Takes the arm load into the bone and carries the drive", "Eight screws into the foot flange",
    "Supported on the cart pad", cut=[tube(1.575, 1.605, .067, centre=CENTRE[:2])],
    way=UP, mat="dark", made=AL, carry="two-hand", apart=(0, 0, .94))
screws("post", "post", [pol(.21, a, -1.60) for a in BOLTS], Z, 16, .045,
       "Hold the post against the flange", [post], apart=(0, 0, .73))
stop = add("AR-202", "Stop block", "stop", sector(129, 141, .305, .339, 1.58, 1.646),
           "Catches the two cast stops", "Two recessed screws into the flange", "Held by hand",
           way=UP, mat="steel", made="hardened steel", apart=(-.28, .28, .64))
screws("dog", "stop", [pol(.322, a, -1.634) for a in (131.5, 138.5)], Z, 10, .075,
       "Keep the block square to both stops", [stop], sunk=True, apart=(-.28, .28, .50))

# Build the pin loose on the bench, then mount it. A spring bears on the
# shoulder. Push the thumb pin up, then across into the bayonet slot to hold it clear.
INDEX = pol(.322, 315)[:2]
def index(a, b, r):
    return tube(a, b, r, centre=INDEX)


case = add("AR-203", "Index block", "index", sector(309, 321, .304, .340, 1.58, 1.649),
           "Guides the pin that finds the centre mark", "Two recessed screws into the flange",
           "In the bench cradle", cut=[index(1.57, 1.64, .0105), index(1.64, 1.66, .0072)],
           way=UP, mat="dark", apart=(.34, -.34, .48))
pin = add("AR-204", "Index pin", "index", [index(1.630, 1.640, .010), index(1.640, 1.670, .007)],
          "Drops into the turning plate", "Shoulder above the block lip", "Trapped in the bore",
          way=DOWN, mat="steel", made="hardened steel", carry="pocket", apart=(.34, -.34, .64))
add("AR-205", "Pin spring", "index", [tube(1.590, 1.630, .009, .006, INDEX)],
    "Presses on the pin shoulder", "Compressed by the plug", "In the bore",
    way=DOWN, mat="steel", made="spring steel", carry="pocket", apart=(.34, -.34, .73))
add("AR-206", "Spring plug", "index", [index(1.58, 1.59, .0105)],
    "Sets the spring load", "Fine thread in the block", "Caught on the first thread",
    way=DOWN, mat="steel", carry="pocket", apart=(.34, -.34, .82))
# Radial thumb peg. The upper branch of the slot parks it sixteen mm high.
IU = pol(1, 315)
PA = (.322*IU[0], .322*IU[1], -1.635)
case.cut += spin([box(.322, .350, -.0032, .0032, -1.6382, -1.6158),
                  box(.322, .35, -.0032, .018, -1.6222, -1.6158)], 315)
pin.cut += [rod(PA, IU, .012, .003)]
thumb = add("AR-228", "Thumb peg", "index", [rod(PA, IU, .031, .003),
            rod(pol(.352, 315, -1.635), IU, .009, .009)],
            "Parks the pin clear until the arm comes back", "Screwed into the index pin",
            "Through the side slot", way=[pol(.05, 315)], mat="yellow", carry="pocket",
            apart=(.45, -.45, .58))
screws("click", "click", [pol(.322, a, -1.634) for a in (311.5, 318.5)], Z, 10, .075,
       "Hold the pin block under the second corner", [case], sunk=True, apart=(.34, -.34, .35))

# Build a wheel on the bench. A recessed head below every other tooth group
# leaves the spur free to descend during the last operation.
moving_start = len(P)
wheel = add("AR-207", "Turning plate", "wheel", [
    tube(1.660, 1.684, .344, .128), tube(1.610, 1.660, .178, .128),
    *sector(63, 69, .306, .339, 1.617, 1.66), *sector(161, 167, .306, .339, 1.617, 1.66)],
    "Carries the lower arm and sets both ends of travel", "Runs on the post between thrust rings",
    "In the bench cradle", cut=[index(1.655, 1.674, .0073)], way=UP,
    mat="frame", made=AL, carry="two-hand", apart=(0, 0, .04))
add("AR-208", "Journal bush", "wheel", [tube(1.610, 1.684, .128, .1172)],
    "Takes side load on the post", "Press fit inside the plate", "Caught in the bore",
    way=UP, mat="brass", made="bronze", tool="mallet", carry="two-hand", apart=(0, 0, -.23))
crown = add("AR-209", "Roll gear", "teeth", [gear((0, 0), -1.660, -1.620, 90, .006, bore=.229)],
            "Turns the whole lower arm from the twenty-tooth pinion", "Eight screws from below",
            "In the bench cradle", way=UP, mat="steel", made="hardened steel",
            carry="two-hand", apart=(0, 0, .40))
screws("teeth", "teeth", [pol(.245, i*45, -1.671) for i in range(8)], Z, 10, .040,
       "Tie the toothed rim to the plate", [wheel, crown], sunk=True, apart=(0, 0, -.54))
moving_end = len(P)

# The top washer goes on first. The bottom one and collar go on with the
# supporting cart still under the plate. All eight collar bolts face the floor.
for where, t, offset in (("upper", 1.600, .56), ("lower", 1.684, -.25)):
    add("AR-210@"+where, "Thrust ring", where, [tube(t, t+.010, .177, .1172)],
        "Takes the end load as the arm swings", "Trapped between post and plate",
        "On the cart pad around the post", way=UP, mat="brass", made="bronze",
        carry="two-hand", apart=(0, 0, offset))
collar = add("AR-211", "Retaining collar", "lower", [tube(1.694, 1.732, .178, .080)],
             "Hangs the arm from the hollow post", "Eight socket screws into the post",
             "On the centre pad of the cart", way=UP, mat="dark",
             made="titanium alloy", carry="two-hand", apart=(0, 0, -.44))
screws("collar", "lower", [pol(.100, 45*i, -1.714) for i in range(8)], Z, 16, .045,
       "Retain the wheel under the post", [collar, post], sunk=True, apart=(0, 0, -.68))

# Rim castings share one bolt pattern. Their inner faces carry the eight M16
# tapped holes for the elbow. The two capstan seats are 2.5 degrees off the
# flange pattern so their centre lines lie at 70 and 250 degrees.
def casting(socket):
    common = sector(-18, 18, .284, .357, 1.684, 1.740, 3)
    common += sector(-22.35, 22.35, .564, .580, 1.614, 1.720, 8)
    common += sector(-8, 8, .348, .570, 1.692, 1.718, 2)
    if socket:
        common += spin([box(.368, .578, -.042, .042, -1.705, -1.618)], 2.5)
    return common


spokes_start = len(P)
for k, socket in enumerate((False, True)):
    angles = [a for a in BOLTS if (a in (67.5, 247.5)) == socket]
    holes = [rod((.300, 0, -1.741), Z, .029, .008)]
    if socket:
        holes += spin([rod((.380, 0, -1.660), X, .23, .0302)], 2.5)
    for a in angles:
        name = "Capstan seat" if socket else "Rim spoke"
        q = add(f"AR-{212+k}@{int(a)}", name, "sockets" if socket else "rim"+str(angles.index(a)//3),
                spin(casting(socket), a), "Takes the turning bar" if socket else "Spreads the load from the lower bone",
                "Two recessed screws and a threaded hole for the elbow", "Held against the plate by hand",
                way=UP, cut=spin(holes, a), made=AL, mat="ochre" if socket else "dark",
                carry="two-hand", apart=pol(.30, a, -.22))
        screws("rim"+str(int(a)), q.page, [pol(.320, a+d, -1.719) for d in (-10, 10)], Z, 12, .055,
               "Secure the spoke to the plate", [wheel, q], sunk=True, apart=pol(.30, a, -.42))
MOVING = [p.pn for p in P[moving_start:moving_end]+P[spokes_start:]]

# Motor assembled on the bench. Lower it as one through the window in the
# post once the wheel has been walked. The cover of the arm goes on later.
def motor(a, b, radius, bore=0):
    return tube(a, b, radius, bore, CENTRE[:2])


def stack(shapes):
    return kit._put(shapes, (kit.I3, CENTRE))


# One flat down the arm's side of the foot, the sleeve and the head. Their four screws alone
# would let the sleeve sit a quarter turn wrong and the head half a turn.
def flat(a, b):
    return box(CENTRE[0]-.070, CENTRE[0]-.062, -.030, .030, -b, -a)


# The lead feeds every second joint of the ring of coils: three phases, 120 degrees apart.
FEEDS = (90, 210, 330)
def motor_hole(angle, a, b, radius):
    x, y = pol(.050, angle)[:2]
    return tube(a, b, radius, centre=(CENTRE[0]+x, CENTRE[1]+y))


bearing = add("AR-214", "Drive foot", "drive", [
    motor(1.565, 1.58, .087, .022), motor(1.544, 1.565, .064, .022)],
    "Centres the drive over the teeth", "Four bolts through the flange", "In the bench cradle",
    cut=[motor(1.544, 1.562, .032), box(.20, .251, -.10, .10, -1.59, -1.55), flat(1.543, 1.565)], way=DOWN, mat="dark", made=AL, apart=(.66, 0, .24))
for tag, page, t, offset in (("foot", "drive", 1.544, .31), ("head", "lid", 1.142, .92)):
    add("AR-215@"+tag, "Rotor bearing", page, [motor(t, t+.018, .032, .018)],
        "Guides the rotor", "Pressed into the end plate", "Held by the stepped bore",
        way=DOWN, carry="pocket", tool="centre plug" if tag == "foot" else "mallet", mat="steel", ready="Sealed ball race",
        apart=(.66, 0, offset))

# Six wound poles. Each iron shoe has a tooth with parallel sides. It is pushed through the
# window of its coil on the bench and stands 2 mm proud at the back. That rib slides down one
# of six slots in the sleeve, which sets the pole's angle.
TOOTH, SLOT, WINDOW = .0080, .00805, .0081    # half widths: 0.05 mm of room in the slot, 0.1 in the coil
JOIN, TOP = .050, 1.148
sleeve = add("AR-216", "Motor sleeve", "field", [motor(1.160, 1.544, .064, .055)],
             "Closes the magnetic path around the poles", "Four long studs through both ends",
             "On the drive foot in the bench cradle", way=[(0, 0, .40)],
             cut=[flat(1.159, 1.545)]+[q for i in range(6) for q in stack(spin([box(.050, .057, -SLOT, SLOT, -1.545, -1.159)], 60*i))],
             mat="dark", made="soft iron", carry="two-hand", apart=(.66, .25, .53))
# The turns run round the iron tooth. Each coil's start and finish stand up as copper
# posts at its two flanks, coated with resin except on the flank. Six coils stand
# post to post in a closed ring. A half round groove down each bare flank leaves a
# 4 mm hole at every joint.


# The ways of these two happen on the bench: the shoe goes into its own coil from inside.
# POLES then takes each finished pair down the sleeve. check_steps follows both.
coil = add("AR-218", "Field winding", "field", stack(sector(-29.9, 29.9, .045, .0548, 1.16, 1.544, 12)
    +[q for a, b in ((-30, -21.5), (21.5, 30)) for q in sector(a, b, .046, .054, TOP, 1.162, 2)]),
    "Pulls the rotor round", "Round its iron tooth, clamped between the end plates", "In the winding cradle", way=[(0, 0, .40)],
    cut=stack([box(.044, .056, -WINDOW, WINDOW, -1.5246, -1.1794)]
              +[tube(TOP-.001, 1.1585, .002, centre=pol(JOIN, a)[:2]) for a in (-30, 30)]),
    around=(6, CENTRE, Z), mat="copper", made="copper in resin", apart=(.30, 0, .53))
shoe = add("AR-217", "Pole shoe", "field", stack(
    sector(-29.9, 29.9, .040, .045, 1.16, 1.544, 12)+[box(.0445, .0569, -TOOTH, TOOTH, -1.524, -1.180)]),
    "Concentrates the flux", "Tooth through its coil into a slot in the sleeve", "Its tooth in the coil",
    way=[(-.014, 0, 0)], around=(6, CENTRE, Z), mat="steel", made="laminated iron",
    apart=(.16, 0, .53))
POLES = [(f"Pole {i+1}", "field", [coil.placed[i], shoe.placed[i]], [(0, 0, .40), (0, 0, 0)]) for i in range(6)]
# A bench tool, no part of the arm. It drives the lower bearing home, then stays standing: spigot in the bearing,
# shoulder on the foot. Between plug and sleeve there is room for one pole and half a millimetre, so no pole can tip
# inwards and no shoe can leave its winding. It lifts out once the sixth pole locks the ring.
PLUG = Piece("plug", "Centre plug", "field", [motor(1.140, 1.544, .0395), motor(1.100, 1.140, .025), motor(1.543, 1.580, .01795)],
             "Holds the poles upright until all six are in", "Loose in the lower bearing", "Shoulder on the drive foot",
             way=[(0, 0, .45)], made="aluminium")
shaft = add("AR-219", "Rotor shaft", "rotor", [
    motor(1.142, 1.160, .018), motor(1.16, 1.544, .021), motor(1.544, 1.645, .018)],
    "Takes the rotor through the lower bearing to the pinion", "Bearing shoulders and end screw",
    "Upright in the winding cradle", way=[(0, 0, .53)], mat="steel", made="hardened steel",
    cut=[box(.343, .355, -.004, .004, -1.526, -1.141),
         box(.344, .355, -.004, .004, -1.646, -1.601)], apart=(.66, -.20, .58))
rotor_key = add("AR-220", "Rotor key", "rotor", [box(.343, .355, -.004, .004, -1.526, -1.16)],
    "Stops the rotor slipping", "In the two keyways", "Press fit in the shaft",
    way=[(0, 0, .4)], tool="mallet", mat="steel", apart=(.66, -.29, .58))
rotor = add("AR-221", "Magnet drum", "rotor", [motor(1.160, 1.544, .033, .021)],
            "Carries the magnetic poles", "Keyed to the shaft", "On the shaft in the winding cradle",
            cut=[box(.342, .355, -.004, .004, -1.545, -1.159)], way=[(0, 0, .4)],
            mat="dark", made="iron", apart=(.66, -.43, .58))
# All eight are the same: north faces out on one half and south on the other, painted red and white on both ends.
# Every second one goes on the other way up. So red lies beside red and white beside white: eight poles in turn, one number.
magnet = add("AR-222", "Rotor magnet", "rotor", stack(sector(-22.4, 22.4, .033, .039, 1.16, 1.544, 12)),
    "Eight alternating magnetic poles: red half beside red half", "Bond to the drum", "Attracted to the drum",
    way=[(.015, 0, 0)], around=(8, CENTRE, Z), mat="frame", made="ceramic", apart=(.19, 0, .86))
# Built on the bench with its magnets on: no hand reaches down the 7 mm between shoes and drum. It goes in as one.
ROTOR = ("Rotor", "rotor", [shaft.placed[0], rotor_key.placed[0], rotor.placed[0], *magnet.placed], [(0, 0, .53), (0, 0, 0)])
def flare(angle):
    """The mouth of one pocket: straight sides that open by 0.8 mm each from t 1157.5 to the face at 1160."""
    def ring(t, out):
        return [tuple(v+s*out*w for v, w in zip(pol(r, angle+8.6*s, -t), pol(1, angle+8.6*s+90)))
                for r, s in ((.0457, -1), (.0543, -1), (.0543, 1), (.0457, 1))]
    return kit.loft(ring(1.1575, 0), ring(1.1610, .0008*3.5/2.5))


head = add("AR-223", "Drive head", "lid", [motor(1.124, 1.160, .064)],
           "Closes the drive after the spin test", "Four tie screws to the foot",
           "On the sleeve in the bench cradle", cut=[motor(1.142, 1.161, .032), flat(1.123, 1.161)]
           # Six pockets hold the pairs of posts together. Their mouths flare by 0.8 mm on each side to
           # gather them. Three pockets open upwards for the lead.
           +stack([q for i in range(6) for q in sector(30+60*i-8.6, 30+60*i+8.6, .0457, .0543, 1.146, 1.161, 3)]
                  +[flare(30+60*i) for i in range(6)])
           +[motor_hole(a, 1.123, 1.147, .005) for a in FEEDS],
           way=DOWN, mat="dark", made=AL, apart=(.66, 0, 1.02))
def bolt_circle(r, t, phase):
    return [(.330+x, y, z) for x,y,z in (pol(r, phase+90*i, -t) for i in range(4))]


screws("ties", "lid", bolt_circle(.0595, 1.124, 45), neg(Z), 6, .436,
       "Clamp the stator between the end plates", [head, sleeve, bearing], apart=(.66, 0, 1.23))
add("AR-224", "Pinion key", "pinion", [box(.344, .352, -.004, .004, -1.645, -1.602)],
    "Turns the pinion with the shaft", "Captured in the pinion", "Press fit in the shaft",
    way=[(.045, 0, 0)], mat="steel", carry="pocket", tool="mallet", apart=(.85, 0, .08))
pinion = add("AR-225", "Roll pinion", "pinion", [gear(CENTRE[:2], -1.645, -1.602, 20, .006, 9, bore=.018)],
             "Moves the large gear by twenty teeth per revolution", "Parallel key and end washer",
             "Over the key in the bench cradle", cut=[box(.344, .352, -.004, .004, -1.646, -1.601)],
             way=UP, mat="steel", made="hardened steel", apart=(.66, 0, .02))
washer = add("AR-226", "End washer", "pinion", [motor(1.645, 1.649, .025, .005)],
             "Traps both key and pinion", "Socket screw", "Held by hand",
             way=UP, mat="steel", carry="pocket", apart=(.66, 0, -.08))
screws("end", "pinion", [(.33, 0, -1.649)], Z, 10, .025,
       "Lock the washer against the shaft", [shaft], low=True, apart=(.66, 0, -.17))
screws("drive", "mesh", bolt_circle(.077, 1.565, 45), neg(Z), 8, .030,
       "Fasten the drive to the post", [bearing, post], apart=(0, 0, .28))
def leg(angles):
    """Points along the lead's inner legs, which lie on the head."""
    return [(CENTRE[0]+x, CENTRE[1]+y, -1.1205) for x, y in (pol(JOIN, a)[:2] for a in angles)]


# From the gland to the first plug, and on from there to the other two.
RUN = [(.205, -.045, -1.04), (.205, -.045, -1.1175), (CENTRE[0]+JOIN*math.cos(math.radians(210)), -.025, -1.1175)]
LEGS = {330: leg(range(210, 331, 20)), 90: leg(range(210, 89, -20))}
lead = add("AR-227", "Drive lead", "wire", [
    # The run stays low: the whole lead rises 34 mm to clear its pins, still under the gland.
    *kit.pipe(RUN, .005), *kit.pipe(LEGS[330], .003), *kit.pipe(LEGS[90], .003),
    *[motor_hole(a, 1.1175, 1.146, .005) for a in FEEDS], *[motor_hole(a, 1.145, 1.158, .002) for a in FEEDS]],
    "Carries three phases from the rear gland to the coils", "Three pins wedged between the coil posts",
    "Hooked through the gland", way=[(0, 0, .034)], mat="rubber", made="copper in rubber",
    apart=(.55, 0, .94))

# Subassembly tests below treat the motor in its bench frame until the full
# approach. Its foot is wider than the passage and must meet the post last.
DRIVE.add("pinion")
BENCH = DRIVE-{"wire", "mesh"}
# Preassemble the pinion on the shaft before lowering the motor. The upper
# bearing goes onto the shaft before the head closes over it.

def page(key, title, action, cue, view, kind="build", extra=0):
    return Page(key, title, action, "bench" if key in BENCH or key in ("index", "spin") else "mast",
                cue, view, kind=kind, extra=extra)


PAGES = [
    page("post", "Hollow post", "bolts", "Bolt the post under the arm bone.", "The cable hole stays open"),
    page("stop", "Stop block", "seat", "Fasten the stop block.", "One dark corner carries both stops"),
    page("index", "Centre pin", "wind in", "Build the centre pin.", "The spring pushes the steel tip out"),
    page("click", "Pin block", "park", "Park the centre pin.", "The yellow peg turns into its upper slot"),
    page("upper", "Top thrust ring", "slide", "Fit the top thrust ring.", "Bronze against the shoulder"),
    page("teeth", "Roll gear", "lift", "Lift the roll gear.", "Teeth all the way round"),
    page("wheel", "Turning plate", "press", "Press the bush into the turning plate.", "Two stops straddle the block"),
    page("toothbolts", "Rim screws", "torque", "Fasten the roll gear.", "The teeth sit on the plate"),
    page("lower", "Lower collar", "trap", "Fit the lower collar.", "The arm hangs from the post"),
    page("rim0", "First three spokes", "bolt", "Bolt on three rim spokes.", "The rim takes shape"),
    page("sockets", "Bar sockets", "align", "Fit both bar sockets.", "Two ochre mouths opposite each other"),
    page("rim1", "Close the rim", "torque", "Bolt on the remaining spokes.", "Eight seats below the rim"),
    page("walk", "Walk the ring", "capstan", "Walk the ring to the stop and back to the mark.",
         "The yellow peg drops at centre", "test", 28),
    page("drive", "Drive foot", "press", "Set down the Drive foot. Drive in the Rotor bearing with the centre plug. Leave the plug standing.", "A bright bearing in a dark foot"),
    page("field", "Motor poles", "slot", "Lower the Motor sleeve, white line over white line. Push each Pole shoe through a Field winding. Slide each pair down a slot, copper posts up. Lift out the centre plug.",
         "Six copper windings line the sleeve", extra=8),
    page("rotor", "Rotor", "key", "Bond the rotor magnets to the drum. Lower the rotor into the sleeve.", "Red beside red, white beside white"),
    page("pinion", "Roll pinion", "lock", "Key the roll pinion.", "Twenty teeth turn with the rotor"),
    page("spin", "Spin the shaft", "spin", "Turn the pinion by hand.", "The drum spins inside the poles", "test", 6),
    page("lid", "Top bearing", "tie", "Fit the Rotor bearing, then the Drive head.", "White line over white line"),
    page("mesh", "Mesh the drive", "lower", "Lower the drive into the post.", "The pinion meets the big teeth"),
    page("wire", "Drive lead", "plug", "Connect the drive lead.", "The lead bends into the rear gland")
]
for piece in P:
    if piece.pn.endswith("@teeth"):
        piece.page = "toothbolts"
P.sort(key=lambda p: [page.id for page in PAGES].index(p.page))
ROOM = (-.58, .58, -.58, .58, -1.74, -1.03)
SUB = Sub("ring", "Roll ring", (201, 249), ROOM, PAGES, P, view=(34, 27))

def shapes(piece):
    return [q for p in P if kit.short(p.pn) == piece for q in p.placed]


def check_mounts():
    """Sample material on both sides of each interface, not just centre lines."""
    import bone
    flange = bone.flange.placed[0]
    upper = shapes("AR-201")+shapes("AR-202")+shapes("AR-203")
    for positions, radius, t0, t1 in ((bone.M16, .008, 1.595, 1.558),
                                     (bone.DOG+bone.CLICK, .005, 1.625, 1.560)):
        for x,y,z in positions:
            assert abs(z+1.58) < 1e-6
            screw, = [q for q in (q for p in P for q in p.placed)
                      if q.key.startswith("H-") and q.depth((x,y,-t1)) > .0005]
            for a in range(0,360,45):
                dx, dy, _ = pol(radius+.001, a)
                assert flange.depth((x+dx,y+dy,-t1)) > .0001
                assert max(b.depth((x+dx,y+dy,-t0)) for b in upper) > .0001
            assert flange.depth((x,y,-t1)) < -.004
            assert max(b.depth((x,y,-t0)) for b in upper) < -.004
            assert screw.depth((x,y,-t0)) > 0
    rim = shapes("AR-212")+shapes("AR-213")
    for x,y,z in LOWER:
        assert max(q.depth((x,y,z+.025)) for q in rim) < -.0029
        assert max(q.depth((x,y,z+.029)) for q in rim) > .0005
        for a in range(0,360,30):
            dx,dy,_ = pol(.010,a)
            assert max(q.depth((x+dx,y+dy,z+.005)) for q in rim) > .001
    for piece in P:
        for q in piece.placed:
            if q.key in MOVING or q.key in ("AR-201", "AR-211"):
                for x,y,z in (v for f in q.faces() for v in f[0]):
                    assert math.hypot(x,y) <= .580001, (q.key, x, y)
    for t in range(1580,1741,4):
        for a in range(0,360,15):
            pt = pol(.0799,a,-t/1000)
            for q in shapes("AR-201")+shapes("AR-211"):
                assert q.depth(pt) <= 0
    print("Flange: eight M16 and four M10, lower eight M16, 160 mm passage and turning envelope clear")


def check_sweep():
    """Check both stops and the travel of the two bar sockets in arm space."""
    # On the +X arm a positive turn brings the forearm in. The ring is fitted
    # at -20 degrees. After 80 degrees the other stop strikes the fixed dog.
    # Lift before turning the peg into the upper branch of the bayonet
    # slot. Only the compressible spring changes length in this stroke.
    for lift in range(17):
        for a in (pin,thumb):
            q = a.placed[0].moved((0,0,.001*lift))
            assert not kit.meet(q,case.placed[0]), (a.pn,lift)
    for phase in range(33):
        q = thumb.placed[0].moved(turned(PA,Z,phase,(0,0,.016)))
        assert not kit.meet(q,case.placed[0]), phase
    fixed_stop = stop.placed[0]
    for angle in range(-20,61):
        w = wheel.placed[0].moved(turned(O,Z,angle))
        for edge in (129,141):
            assert fixed_stop.depth(pol(.322,edge,-1.633)) > -1e-7
            assert w.depth(pol(.322,edge,-1.633)) <= 1e-7
        if angle == -20 or angle == 60:
            edge = 141 if angle==-20 else 129
            assert abs(w.depth(pol(.322,edge,-1.633))) < 1e-7
        for i,a in enumerate((70,250)):
            casting_ = shapes("AR-213")[i].moved(turned(O,Z,angle))
            # The bar tip is at 400 mm, leaving 20 mm at the socket bottom.
            axis = pol(1,a+angle)
            for r in (.390,.400,.460,.520,.561,.575):
                x,y,z = pol(r,a+angle,-1.660)
                for b in range(0,360,45):
                    u,v,_ = pol(.030,b)
                    assert casting_.depth((x-axis[1]*u,y+axis[0]*u,z+v)) <= 1e-7
            assert casting_.depth(pol(.379,a+angle,-1.66)) > 0
            assert casting_.depth(pol(.399,a+angle,-1.628)) > 0
        # A withdrawn pin clears the plate. Only the home mark lines up.
        assert w.depth(pol(.322,315,-1.654)) <= 0
        if angle == 0:
            assert w.depth(pol(.322,315,-1.668)) < -.005
        elif abs(angle) > 1:
            assert w.depth(pol(.322,315,-1.661)) > .0009
    for angle,edge in ((-21,140.5),(61,129.5)):
        assert wheel.placed[0].moved(turned(O,Z,angle)).depth(pol(.322,edge,-1.633)) > .002
        assert fixed_stop.depth(pol(.322,edge,-1.633)) > .002
    print("Walk: both socket bores at 81 angles, 180 mm engagement, both stops and 1 degree overrun witnesses")

def check_teeth():
    """Test both flanks, with an intentional small overrun as a contact witness.
    The tooth outlines repeat every 4 degrees on the wheel and 18 on the pinion.
    """
    def profile(piece):
        return {(x,y,-1.632) for face in piece.add[0].faces for x,y,z in face[1]
                if .25 < x < .28 and abs(y) < .065}

    large, small = profile(crown), profile(pinion)
    assert large and small
    low, high = 1, -1
    for i in range(81):
        angle = i/20
        for extra in (0, .18, -.18):
            drive = -angle*4.5+extra
            def nearest(points, centre, turn, other, origin, reverse):
                R, delta = turned(centre,Z,turn)
                S, offset = turned(origin,Z,-reverse)
                RS = kit._mm(S,R)
                d = tuple(x+y for x,y in zip(kit._mv(S,delta),offset))
                return max(other.depth(tuple(x+y for x,y in zip(kit._mv(RS,p),d))) for p in points)
            peak = max(nearest(large,O,angle,pinion.add[0],CENTRE,drive),
                       nearest(small,CENTRE,drive,crown.add[0],O,angle))
            if extra:
                assert peak > 0, ("missed tooth", angle, extra, peak)
            else:
                low, high = min(low,peak), max(high,peak)
                assert peak < 0, ("flank collision", angle, peak)
    print(f"Teeth: 81 positions per pitch, {-1000*high:.3f} to {-1000*low:.3f} mm clearance, contact either way within 0.18 degree")


DRIVE_WAY = [(.45,0,.10),(0,0,.10),O]


def check_drive():
    """The assembled drive comes from outside the arm, then straight down."""
    fixed = [q for p in P if p.page not in DRIVE for q in p.placed]
    drive = [q for p in P if p.page in BENCH for q in p.placed]
    for o in [*kit._steps(DRIVE_WAY),O]:
        for a in drive:
            for b in fixed:
                if kit.meet(a,b,o,budget=160):
                    raise ValueError(f"Drive insertion {a.key} into {b.key} at {o}")
    print("Drive seated through the post with the wheel on the centre mark")


ROUND = [kit._unit((x, y, z)) for x in (-1, 0, 1) for y in (-1, 0, 1) for z in (-1, 0, 1) if x or y or z]
def skin(q, pitch=.003):
    """Points on the metal's own surface, corners and edges first. Long straight faces get five stations."""
    if not hasattr(q, "_skin"):
        q._skin = []
        for shape in (*q.piece.add, *q.piece.cut):
            for face in shape.faces:
                face = [q.put(v) for v in (face[1] if face[0] == "soft" else face)]
                mid = tuple(sum(v)/len(face) for v in zip(*face))
                quads = [face] if len(face) == 4 else [(u, v, mid, mid) for u, v in zip(face, face[1:]+face[:1])]
                for c in quads:
                    i, j = (max(1, min(4 if l > .05 else 999, math.ceil(l/pitch))) for l in
                            (max(math.dist(c[0], c[1]), math.dist(c[3], c[2])), max(math.dist(c[1], c[2]), math.dist(c[0], c[3]))))
                    for x in (k/i for k in range(i+1)):
                        for y in (k/j for k in range(j+1)):
                            p = tuple((1-y)*((1-x)*c[0][k]+x*c[1][k])+y*((1-x)*c[3][k]+x*c[2][k]) for k in range(3))
                            if q.depth(p) > -1e-6:
                                q._skin.append(p)
        # Keep what has metal right beside it on one side and none on the other. That drops a hole's open
        # mouth, the seams between two solids of one piece and the flats of a round hole drawn with corners.
        def edge(p):
            near = lambda r: (q.depth(tuple(v+r*w for v, w in zip(p, d))) for d in ROUND)
            return any(v > 0 for v in near(.00002)) and any(v < 0 for v in near(.0003))
        q._skin = [p for p in dict.fromkeys(tuple(round(v, 7) for v in p) for p in q._skin) if edge(p)]
    return q._skin


def inside(points, lo, hi):
    (x0, y0, z0), (x1, y1, z1) = lo, hi
    return [p for p in points if x0 <= p[0] <= x1 and y0 <= p[1] <= y1 and z0 <= p[2] <= z1]


def bite(a, b, o=O, sa=None, sb=None, least=.00003):
    """How deep a, moved by o, and b cut into each other, measured from both skins. 0 up to 0.03 mm."""
    lo, hi = [max(a.lo[i]+o[i], b.lo[i]) for i in range(3)], [min(a.hi[i]+o[i], b.hi[i]) for i in range(3)]
    if any(h-l < least for l, h in zip(lo, hi)):
        return 0
    moved = [(x+o[0], y+o[1], z+o[2]) for x, y, z in (skin(a) if sa is None else sa)]
    worst = max((b.depth(p) for p in inside(moved, lo, hi)), default=0)
    worst = max(worst, max((a.depth(p, o) for p in inside(skin(b) if sb is None else sb, lo, hi)), default=0))
    return worst if worst > least else 0


def scaled(v, k): return tuple(k*x for x in v)
def stations(way, near=.015, fine=.00025, far=.006):
    """Every 0.25 mm over the last 15 mm of a way in, every 6 mm before that."""
    left = sum(math.dist(a, b) for a, b in zip(way, way[1:]))
    for a, b in zip(way, way[1:]):
        n, at = math.dist(a, b), 0
        while at < n-1e-9:
            yield tuple(u+(v-u)*at/n for u, v in zip(a, b))
            at = min(n, at+(fine if left-at <= near+1e-9 else min(far, left-at-near)))
        left -= n
    yield way[-1]


def check_steps(pieces=None, poles=None):
    """Follow the motor's pieces in small steps, to 0.03 mm. The kit's own check looks at the last 12 mm only at
    the start and the end, and lets 1.5 mm pass. A shoe meets nothing but its coil on the bench. The finished
    pole then goes down between plug and sleeve beside those already there, and the plug comes out past all six.
    The rotor's pieces meet each other on the bench, then go in as one. Without poles each piece goes in by itself."""
    pieces = P if pieces is None else pieces
    poles = [*POLES, ROTOR] if poles is None else poles; plug = PLUG.placed[0]
    pole = {id(q): i for i, (_, _, pair, _) in enumerate(poles) for q in pair}
    down, home = [], set()

    def follow(group, way, near, name, thin=False):
        if len(way) < 2 or math.dist(way[-1], O) > 1e-9:         # a way that ends short of the seat proves nothing about the rest
            raise ValueError(f"{name}: its way in stops {math.dist(way[-1], O)*1000:.0f} mm from its place")
        steps = [*kit._steps(way), way[-1]] if thin else list(stations(way))
        least, most = ([f(o[i] for o in way) for i in range(3)] for f in (min, max))
        for a in group:
            for b in near:                           # only the points that ever come near the other piece
                sa = inside(skin(a), [b.lo[i]-most[i] for i in range(3)], [b.hi[i]-least[i] for i in range(3)])
                sb = inside(skin(b), [a.lo[i]+least[i] for i in range(3)], [a.hi[i]+most[i] for i in range(3)])
                for o in steps if sa or sb else ():
                    deep = bite(a, b, o, sa, sb)
                    if deep:
                        raise ValueError(f"{name} cuts {deep*1000:.2f} mm into {b.piece.name} {b.key}, {math.dist(o, O)*1000:.2f} mm from its place")

    for page_ in [g for g in PAGES if g.id in BENCH or g.id == "wire"]:
        if page_.id == "field":
            follow([plug], [plug.turn(o) for o in PLUG.way], down, "Centre plug")
            down.append(plug)
        for piece in [p for p in pieces if p.page == page_.id]:
            for q in piece.placed:
                way = [q.turn(o) for o in piece.way]
                if id(q) in pole:                    # on the bench, against its own partner only
                    follow([q], way, [b for b in poles[pole[id(q)]][2] if id(b) in home], f"{piece.name} {q.key}")
                    home.add(id(q))
                else:
                    follow([q], way, down, f"{piece.name} {q.key}")
                    down.append(q)
        now = [load for load in poles if load[1] == page_.id]
        for i, (name, _, group, way) in enumerate(now):      # the last pole has a neighbour on both sides
            follow(group, way, down, name, thin=0 < i < len(now)-1)
            down += group
        if page_.id == "field":
            down.remove(plug)
            follow([plug], [plug.turn(o) for o in PLUG.way], down, "Centre plug on its way out")
    print("Motor: every piece in at 0.25 mm steps, none cuts more than 0.03 mm. Six poles down six slots past the plug, "
          "the last between two others, then the plug out and the rotor in as one")


PUSH = 5                                             # newtons: a light nudge at the top of a pole
def check_plug(pieces=None, plug=None):
    """What keeps a pole up before the ring is closed. Every pole is tried alone in its slot, as the first one stands there."""
    pieces = P if pieces is None else pieces
    plug = PLUG.placed[0] if plug is None else plug
    coils, shoes, case, race = ([q for p in pieces if p.pn == n for q in p.placed] for n in ("AR-218", "AR-217", "AR-216", "AR-215@foot"))
    case, race = case[0], race[0]
    heavy = lambda q: 9.81*kit.weight(q.piece, 4000)
    # Alone it stands on the inner corners of its foot, and its own weight is all that rights it.
    load, foot = heavy(coils[0])+heavy(shoes[0]), .040*math.cos(math.radians(29.9))
    out = sum(heavy(q)*(kit.centre(q, 4000)[0]-CENTRE[0]) for q in (coils[0], shoes[0]))/load
    alone = load*(out-foot)/.384
    # Against the plug a push has to lift the plug's own weight over the edge of its shoulder as well.
    held = alone+heavy(plug)*.0395/.384
    if held < PUSH:
        raise ValueError(f"A push of {held:.1f} N tips a pole over, plug and all")
    lean, drop = 0, 0
    for i, (c, s) in enumerate(zip(coils, shoes)):
        a = 60*i
        inward, side = pol(-1, a), pol(1, a+90)
        if bite(c, plug) or bite(s, plug):
            raise ValueError(f"The plug cuts into the pole at {a} degrees")
        # Straight inwards: the shoe meets the plug while its tooth is still in winding and slot.
        go = next((k/1e4 for k in range(1, 160) if bite(s, plug, scaled(inward, k/1e4))), 1)
        if go > .0008:
            raise ValueError(f"Nothing stops the pole at {a} degrees: it moves in {go*1000:.1f} mm" if go < 1 else f"Nothing stops the pole at {a} degrees from falling inwards")
        base = tuple(o+u for o, u in zip(CENTRE, pol(foot, a, -1.544)))
        tip = next((k/50 for k in range(1, 150) if bite(s.moved(turned(base, side, -k/50)), plug)), 9)
        if tip > .3:
            raise ValueError(f"The pole at {a} degrees leans {tip:.2f} degrees inwards")
        # As far in as the plug lets it, its slot still holds it: it can't twist, nor lean to one side.
        near = s.moved((kit.I3, scaled(inward, .0005)))
        for name, axis, d in (("twist", Z, .5), ("lean sideways", inward, .3)):
            if not all(bite(near.moved(turned(tuple(o+u for o, u in zip(CENTRE, pol(.047, a, -1.544))), axis, k*d)), case) for k in (1, -1)):
                raise ValueError(f"The pole at {a} degrees can {name}")
        lean, drop = max(lean, tip), max(drop, go)
    if not all(bite(plug, race, scaled(pol(1, a), .0003)) for a in range(0, 360, 45)):
        raise ValueError("Nothing centres the plug")
    # With all six in, each shoe can still fall in 0.4 mm before the ring locks. The plug comes out past them all the same.
    if any(bite(s, plug, scaled(pol(-1, 60*i), .0004)) for i, s in enumerate(shoes)):
        raise ValueError("The plug sticks between the shoes")
    print(f"Plug: a pole alone tips at {alone:.1f} N, against the plug it stands {held:.1f}. It moves in {drop*1000:.1f} mm or leans {lean:.2f} degrees, its tooth stays in winding and slot")


def check_poles(pieces=None):
    """One closed path of iron through each coil, an angle set by a slot, and a ring of shoes that can't fall in."""
    pieces = P if pieces is None else pieces
    coils, shoes, case, end = ([q for p in pieces if p.pn == n for q in p.placed] for n in ("AR-218", "AR-217", "AR-216", "AR-223"))
    case, end = case[0], end[0]
    if (len(coils), len(shoes)) != (6, 6):
        raise ValueError(f"{len(coils)} coils and {len(shoes)} shoes")
    for i, (c, s) in enumerate(zip(coils, shoes)):
        a = 60*i
        u, v = pol(1, a), pol(1, a+90)
        at = lambda r, side, t: tuple(o+r*x+side*y+z for o, x, y, z in zip(CENTRE, u, v, (0, 0, -t)))
        for t in (1.182, 1.25, 1.352, 1.45, 1.522):
            for side in (-.0075, 0, .0075):
                if any(s.depth(at(r/1000, side, t)) <= 0 for r in range(41, 57)):
                    raise ValueError(f"The shoe at {a} degrees has no iron tooth through its coil")
                if any(c.depth(at(r/1000, side, t)) > 0 for r in range(46, 55)):
                    raise ValueError(f"The coil at {a} degrees has no window for its tooth")
                if case.depth(at(.0575, side, t)) <= 0:
                    raise ValueError(f"The tooth at {a} degrees stops short of the sleeve")
            if min(c.depth(at(.050, k*.010, t)) for k in (-1, 1)) <= 0:
                raise ValueError(f"The coil at {a} degrees doesn't run round its tooth")
        if min(c.depth(at(.050, 0, t)) for t in (1.170, 1.534)) <= 0:
            raise ValueError(f"The coil at {a} degrees doesn't close at both ends")
        if bite(s, case) or bite(s, c):
            raise ValueError(f"The tooth at {a} degrees doesn't fit its {'slot in the sleeve' if bite(s, case) else 'coil'}")
        if not all(bite(s.moved(turned(CENTRE, Z, d)), case) for d in (.2, -.2)):
            raise ValueError(f"Nothing sets the angle of the pole at {a} degrees")
    # Turned by itself a pole meets its slot long before its posts miss the mouths in the head.
    loose = next(k/100 for k in range(1, 99) if bite(shoes[0].moved(turned(CENTRE, Z, k/100)), case))+math.degrees((WINDOW-TOOTH)/JOIN)
    mouth = next(k/100 for k in range(1, 900) if end.depth(tuple(o+w for o, w in zip(CENTRE, pol(JOIN, 38.5+k/100, -1.1598)))) > 0)
    if loose > mouth/2:
        raise ValueError(f"The posts stand {loose:.2f} degrees out, the head gathers {mouth:.2f}")
    # A magnet pulls the shoe inwards. Its neighbours stop it long before the 1 mm air gap closes.
    fall = next((k/100 for k in range(1, 100) if bite(shoes[0], shoes[1], (-k/1e5, 0, 0))), 9)
    if fall > .5:
        raise ValueError("A shoe can fall on to the magnets")
    # The same flat on foot, sleeve and head, and only on one side.
    for q, t in ((next(q for p in pieces if p.pn == "AR-214" for q in p.placed), 1.555), (case, 1.35), (end, 1.135)):
        if [a for a in range(0, 360, 90) if q.depth(tuple(o+w for o, w in zip(CENTRE, pol(.063, a, -t)))) <= 0] != [180]:
            raise ValueError(f"{q.piece.name} doesn't show which way round it goes")
    print(f"Poles: {loose:.2f} degrees of play in slot and window, the head's mouths gather {mouth:.2f}. A shoe locks after {fall:.2f} mm")


def check_wiring(pieces=None):
    """Follow the current: along the lead to three pins, each snug in every second joint, and round six joined coils."""
    pieces = P if pieces is None else pieces
    coils, end, wire = ([q for p in pieces if p.pn == n for q in p.placed] for n in ("AR-218", "AR-223", "AR-227"))
    end, wire = end[0], wire[0]
    at = lambda r, a, t: tuple(u+v for u, v in zip(CENTRE, pol(r, a, -t)))
    joints = {}
    for i in range(6):
        angle = 30+60*i
        sides = []
        for d in (-.4, .4):
            # Both bare flanks, inside and outside the pin's hole.
            has = [k for k, q in enumerate(coils)
                   if all(q.depth(at(r, angle+d, t)) > 0 for r in (.0465, .0475, .0525, .0535) for t in (1.149, 1.158))]
            if len(has) != 1:
                raise ValueError(f"Coil joint at {angle} degrees has no post on its {'far' if d > 0 else 'near'} side")
            sides += has
        if sides != [i, (i+1) % 6]:
            raise ValueError(f"Coil joint at {angle} degrees links coils {sides}")
        joints[angle] = sides
        for r, a in ((.0459, angle), (.0541, angle), (.050, angle-8.55), (.050, angle+8.55)):
            if end.depth(at(r, a, 1.153)) > 0:
                raise ValueError(f"Drive head bites the posts at {angle} degrees")
        if min(end.depth(at(.050, angle+k*8.8, 1.153)) for k in (-1, 1)) < 0:
            raise ValueError(f"Drive head does not hold the posts together at {angle} degrees")
    fed = [a for a in joints if wire.depth(at(JOIN, a, 1.157)) > 0]
    if fed != list(FEEDS):
        raise ValueError(f"Lead pins reach the joints at {fed}, not {FEEDS}")
    # One unbroken run from the gland to every pin, clear of the head's metal.
    plug = lambda a: [at(JOIN, a, t) for t in (1.1205, 1.1575)]
    run = [RUN[0], *((x, y, z-.0015) for x, y, z in RUN[1:])]       # low in the run, where its end lies inside the first plug
    for a, path in ((210, run+plug(210)), (330, LEGS[330]+plug(330)), (90, LEGS[90]+plug(90))):
        for p, q in zip(path, path[1:]):
            n = max(1, math.ceil(math.dist(p, q)/.0005))
            for k in range(2 if p == run[0] else 0, n+1):            # not the cut end itself
                here = tuple(u+(v-u)*k/n for u, v in zip(p, q))
                if wire.depth(here) <= .0003:
                    raise ValueError(f"The lead is broken on its way to the pin at {a} degrees")
                if end.depth(here) > 0:
                    raise ValueError(f"The lead cuts the head on its way to the pin at {a} degrees")
    for a in fed:
        def radius(solids, t, first):
            """Out from the pin's middle: where solids end, or where they begin. Never along the joint, where two flanks meet."""
            return [next(r/1e5 for r in range(0, 900) if first == any(q.depth(tuple(u+v for u, v in zip(at(JOIN, a, t), pol(r/1e5, a+d)))) > 0 for q in solids))
                    for d in (30, 60, 120, 150, 210, 240, 300, 330)]
        for name, t, solids in (("pin", 1.1505, coils), ("pin", 1.1565, coils), ("plug", 1.130, [end]), ("plug", 1.143, [end])):
            peg, hole = max(radius([wire], t, False)), min(radius(solids, t, True))
            if not -.00002 <= hole-peg <= .00015:
                raise ValueError(f"The lead's {name} at {a} degrees is {peg*2000:.1f} mm thick in a {hole*2000:.1f} mm hole")
    # Eight magnets put neighbouring coils 240 electrical degrees apart.
    legs = [sum(complex(math.cos(math.radians(240*k)), math.sin(math.radians(240*k)))
                for k in ((f-30)//60+1, (f-30)//60+2)) for f in fed]
    if max(abs(sum(legs)), *(abs(abs(v)-1) for v in legs)) > 1e-9:
        raise ValueError("The three phases do not balance")
    print("Wiring: one lead to three snug pins 10 mm deep, in every second of six joints, phases balanced")


def check():
    # Motor parts build on a separate bench. Their individual approach
    # vectors apply on that bench, before the grouped approach above.
    for build in (True,False):
        pages = [g for g in PAGES if (g.id in BENCH or g.id=="spin")==build]
        pieces = [p for p in P if (p.page in BENCH)==build]
        sub = Sub("ring", "Drive bench" if build else "Mast", (201,249), ROOM, pages, pieces, loads=[*POLES, ROTOR] if build else ())
        if kit.check(sub):
            raise SystemExit(1)
    check_mounts()
    check_sweep()
    check_teeth()
    check_drive()
    check_poles()
    check_plug()
    check_wiring()
    check_steps()


if __name__ == "__main__":
    kit._turn()
    check()
    kit.table(SUB)
    if "draw" in sys.argv:
        kit.draw(SUB, os.path.join(kit.HERE,"ring-apart.jpg"), size=(1900,1460))
        kit.draw(SUB, os.path.join(kit.HERE,"ring-together.jpg"), 0, names=False, size=(1200,940))
    totals = kit.counts(SUB)
    print(f"{totals['pieces']} pieces, {totals['numbers']} numbers, {totals['pages']} pages, {totals['minutes']:.1f} minutes")
    print("All checks pass.")
