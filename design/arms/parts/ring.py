"""The roll ring. x out, y forward, z up. Run with draw for the list and two drawings.
The drawings use the centre mark. The fitted wheel starts on the outward dog."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit
from kit import Page, Sub, box, prism, rod, turned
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


bearing = add("AR-214", "Drive foot", "drive", [
    motor(1.565, 1.58, .087, .022), motor(1.544, 1.565, .064, .022)],
    "Centres the drive over the teeth", "Four bolts through the flange", "In the bench cradle",
    cut=[motor(1.544, 1.562, .032), box(.20, .251, -.10, .10, -1.59, -1.55)], way=DOWN, mat="dark", made=AL, apart=(.66, 0, .24))
for tag, page, t, offset in (("foot", "drive", 1.544, .31), ("head", "lid", 1.142, .92)):
    add("AR-215@"+tag, "Rotor bearing", page, [motor(t, t+.018, .032, .018)],
        "Guides the rotor", "Pressed into the end plate", "Held by the stepped bore",
        way=DOWN, carry="pocket", tool="mallet", mat="steel", ready="Sealed ball race",
        apart=(.66, 0, offset))

# Six wound poles, each iron foot keyed into the cylindrical case by its
# two flanks. Thin shoulders leave a continuous air gap around the magnets.
sleeve = add("AR-216", "Motor sleeve", "field", [motor(1.160, 1.544, .064, .055)],
             "Closes the magnetic path around the poles", "Four long studs through both ends",
             "On the drive foot in the bench cradle", way=[(0, 0, .40)],
             mat="dark", made="soft iron", carry="two-hand", apart=(.66, .25, .53))
for number, name, ri, ro, a, b, mat, metal, job in (
        (217, "Pole shoe", .040, .045, 1.16, 1.544, "steel", "laminated iron", "Concentrates the flux"),
        (218, "Field winding", .045, .0548, 1.16, 1.544, "copper", "copper in resin", "Pulls the rotor round")):
    add(f"AR-{number}", name, "field", stack(sector(-29.9, 29.9, ri, ro, a, b, 12)),
        job, "Clamped between the end plates", "In the winding cradle", way=[(0, 0, .40)],
        around=(6, CENTRE, Z), mat=mat, made=metal, apart=(.16 if number==217 else .30, 0, .53))
shaft = add("AR-219", "Rotor shaft", "rotor", [
    motor(1.142, 1.160, .018), motor(1.16, 1.544, .021), motor(1.544, 1.645, .018)],
    "Takes the rotor through the lower bearing to the pinion", "Bearing shoulders and end screw",
    "In the lower bearing", way=[(0, 0, .53)], mat="steel", made="hardened steel",
    cut=[box(.343, .355, -.004, .004, -1.526, -1.141),
         box(.344, .355, -.004, .004, -1.646, -1.601)], apart=(.66, -.20, .58))
add("AR-220", "Rotor key", "rotor", [box(.343, .355, -.004, .004, -1.526, -1.16)],
    "Stops the rotor slipping", "In the two keyways", "Press fit in the shaft",
    way=[(0, 0, .4)], tool="mallet", mat="steel", apart=(.66, -.29, .58))
rotor = add("AR-221", "Magnet drum", "rotor", [motor(1.160, 1.544, .033, .021)],
            "Carries the magnetic poles", "Keyed to the shaft", "On the bearing in the cradle",
            cut=[box(.342, .355, -.004, .004, -1.545, -1.159)], way=[(0, 0, .4)],
            mat="dark", made="iron", apart=(.66, -.43, .58))
add("AR-222", "Rotor magnet", "rotor", stack(sector(-22.4, 22.4, .033, .039, 1.16, 1.544, 12)),
    "Eight alternating magnetic poles", "Bond to the drum", "Attracted to the drum",
    way=[(0, 0, .4)], around=(8, CENTRE, Z), mat="frame", made="ceramic", apart=(.19, 0, .86))
head = add("AR-223", "Drive head", "lid", [motor(1.124, 1.160, .064)],
           "Closes the drive after the spin test", "Four tie screws to the foot",
           "On the sleeve in the bench cradle", cut=[motor(1.142, 1.161, .032)],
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
lead = add("AR-227", "Drive lead", "wire", kit.pipe([(.205, -.045, -1.04), (.205, -.045, -1.098),
    (.33, -.045, -1.098), (.33, -.045, -1.124)], .005),
    "Carries current from the rear gland to the motor", "Clamped at both ends",
    "Hooked through the gland", way=[(0, 0, .012)], mat="rubber", made="copper in rubber",
    apart=(.55, 0, .94))

# Subassembly tests below treat the motor in its bench frame until the full
# approach. Its foot is wider than the passage and must meet the post last.
DRIVE.add("pinion")
BENCH = DRIVE-{"wire", "mesh"}
# Preassemble the pinion on the shaft before lowering the motor. The upper
# bearing goes onto the shaft before the head closes over it.

def page(key, title, action, cue, view, kind="build", extra=0):
    return Page(key, title, action, "bench" if key in BENCH or key == "index" else "mast",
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
    page("drive", "Drive foot", "press", "Press in the lower bearing.", "A bright bearing in a dark foot"),
    page("field", "Motor poles", "slot", "Fit the poles and windings.", "Six copper windings line the case"),
    page("rotor", "Rotor", "key", "Fit the rotor and magnets.", "Eight magnets pass six poles"),
    page("pinion", "Roll pinion", "lock", "Key the roll pinion.", "Twenty teeth turn with the rotor"),
    page("spin", "Spin the shaft", "spin", "Turn the pinion by hand.", "The drum spins inside the poles", "test", 6),
    page("lid", "Top bearing", "tie", "Fit the drive head.", "Four long screws pull the ends together"),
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


def check():
    # Motor parts build on a separate bench. Their individual approach
    # vectors apply on that bench, before the grouped approach above.
    for build in (True,False):
        pages = [g for g in PAGES if (g.id in BENCH or g.id=="spin")==build]
        pieces = [p for p in P if (p.page in BENCH)==build]
        sub = Sub("ring", "Drive bench" if build else "Mast", (201,249), ROOM, pages, pieces)
        if kit.check(sub):
            raise SystemExit(1)
    check_mounts()
    check_sweep()
    check_teeth()
    check_drive()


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
