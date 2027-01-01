"""The booster engine's nozzle bell: a neck that screws into the engine, a wall of twelve panels cooled by 72 tubes between two hollow rings, a lip to turn it by. See bell.md.

Bell axes at home in the engine: X outward as the bell leans, Z up into the engine, mouth at Z -1.53. Built MOUTH UP on a low turntable, standing on its neck,
so parts come from -Z; on the last page the crane turns it over. Both engines take the same bell.
"""
import copy, math, os, sys, tempfile
import kit
from kit import Page, Piece, Placed, Shape, box, hexa, prism, rod, turned
from chamber import lathe, pol, post, ring_of, spin, spoke

O, UP = (0, 0, 0), (0, 0, 1)
def down(d): return (0, 0, -d)                                                                      # from the mouth, which is above while it is built
def screw(p, d, n, dia, m=10): return [rod(p, d, n, dia/2, m=m), rod(p, tuple(-a for a in d), dia, dia*.78, m=12)]

# --- the wall's curve: inside radius of the panels at each height ----------------------------------------------------
CURVE = [(-.217, .4335), (-.240, .4335), (-.300, .462), (-.400, .518), (-.517, .571), (-.650, .616), (-.800, .657), (-1.000, .702), (-1.200, .742), (-1.345, .770)]
def W(z):
    for (z1, r1), (z0, r0) in zip(CURVE, CURVE[1:]):
        if z >= z0: return r1+(r0-r1)*(z1-z)/(z1-z0)
    return CURVE[-1][1]
def skin(top, low, di, do):
    """A sheet that follows the wall between two heights, di to do outside its inner face, as segments for lathe."""
    zs = [top]+[z for z, _ in CURVE if low < z < top]+[low]; return [(b, W(b)+di, W(b)+do, a, W(a)+di, W(a)+do) for a, b in zip(zs, zs[1:])]
HOT, COLD = .0145, .0165                                       # how far the middle of a tube lies outside the panel's inner face
TUBES = [(3.75, HOT, .0090), (8.25, COLD, .0070), (12.75, HOT, .0090), (17.25, HOT, .0090), (21.75, COLD, .0070), (26.25, HOT, .0090)]     # bearing in a panel, place, radius
RT, RB = .4620, W(-1.33)                                       # tubes leave the upper ring at RT; at the lower end they stand at RB + HOT or COLD
def sweep(tubes, m=10):
    """Bent tubes, each in the upright plane of its bearing: (bearing, [(radius, height)], tube radius)."""
    T = [(math.cos(math.radians(a)), math.sin(math.radians(a)), pts, rad) for a, pts, rad in tubes]
    def depth(p):
        best = -9
        for c, s, pts, rad in T:
            y = c*p[1]-s*p[0]
            if rad-abs(y) <= best: continue
            x, z = c*p[0]+s*p[1], p[2]; d = 9
            for (x0, z0), (x1, z1) in zip(pts, pts[1:]):
                u, v = x1-x0, z1-z0; t = min(1, max(0, ((x-x0)*u+(z-z0)*v)/(u*u+v*v))); d = min(d, (x-x0-t*u)**2+(z-z0-t*v)**2)
            d = math.sqrt(d+y*y); best = max(best, min(rad-d, d-rad+.0022, pts[0][1]-z, z-pts[-1][1]))      # a real tube, bored through
        return best
    fs = []
    for c, s, pts, rad in T:
        rings = []
        for i, (x, z) in enumerate(pts):
            a, b = pts[max(0, i-1)], pts[min(len(pts)-1, i+1)]; n = math.dist(a, b); u, v = (b[1]-a[1])/n, -(b[0]-a[0])/n   # across the tube, in its plane
            rings.append([(c*(x+u*rad*math.cos(t))-s*rad*math.sin(t), s*(x+u*rad*math.cos(t))+c*rad*math.sin(t), z+v*rad*math.cos(t)) for t in (2*math.pi*j/m for j in range(m))])
        fs += [("soft", [a[j], a[(j+1) % m], b[(j+1) % m], b[j]]) for a, b in zip(rings, rings[1:]) for j in range(m)]+[rings[0], rings[-1]]
    return kit._hull([v for f in fs for v in (f[1] if f[0] == "soft" else f)], depth, fs)
def drilled(spots, z0, z1, every=30):
    """Upright holes at (bearing, radius, hole radius), repeated every so many degrees round: for cuts only."""
    P = [(*pol(a+k*every, r)[:2], h) for a, r, h in spots for k in (-1, 0, 1)]
    def depth(p):
        v = min(p[2]-z0, z1-p[2])
        if v < -.02: return v
        r = math.hypot(p[0], p[1]); a = math.radians(math.degrees(math.atan2(p[1], p[0])) % every); x, y = r*math.cos(a), r*math.sin(a); return min(v, max(h-math.hypot(x-c, y-d) for c, d, h in P))
    return Shape((-1, -1, z0), (1, 1, z1), depth, [])
def at_places(piece, places):
    """The same piece at (bearing, outward, up) from where it is written."""
    piece.placed = [Placed(piece, pol(az, dr, dz), turned(O, UP, az)[0]) for az, dr, dz in places]; return piece

RS = .4655                                                      # the banks' own screws, a little outside the tubes
BOLT = .4265                                                    # circle of the twelve screws between neck and upper ring
PLATE = (-.2345, -.2165)                                        # tube plate
STUD, HOOPS = -.700, (-.565, -.800, -1.030)                     # height of the shield's studs; the three hoop bands
W3 = W(HOOPS[2]); LUG = (15, 75, 135)                           # bearings of the hoops' bolts, all between the ribs
RING = (-1.445, -1.3475)                                        # lower ring
seat = [(a, RT, r+.0006) for a, _, r in TUBES]; foot = [(a, RB+o, r+.0006) for a, o, r in TUBES]
def hoop(z, h, extra=()):
    """Half a hoop band with a lug at each end, written with its seam on the first axis; `around` makes the other half."""
    r = W(z); return [lathe([(z-h, W(z-h)+.0248, W(z-h)+.0305, z+h, W(z+h)+.0248, W(z+h)+.0305)], 36, sec=(90, 89.6))]+([lathe(extra, 32, sec=(90, 80))] if extra else [])+[box(*sorted((s*(r+.0285), s*(r+.0590))), .004, .018, z-.0145, z+.0145) for s in (1, -1)]
def lugholes(z): return [rod((s*(W(z)+.0455), 0, z), (0, 1, 0), .03, .0054, m=10) for s in (1, -1)]
def petal(lo, hi, half):                                        # the last stretch stands upright so that the lip can grip it
    e = W(-1.20)+lo; b = .7455+(lo+.0145); t = hi-lo; return [lathe(skin(-.195, -1.20, lo, hi)+[(-1.345, b, b+t, -1.20, e, e+t), (-1.4735, b, b+t, -1.345, b, b+t)], 10, sec=(15, half))]
SEG, HALF = 22.5, 29.95                                         # a lip segment's middle and half its width
liphole = [(a, .814) for a in (7.5, 22.5, 37.5)]
def sector(z0, i0, o0, z1, i1, o1, m=14): return lathe([(z0, i0, o0, z1, i1, o1)], m, sec=(SEG, HALF))

pages = [
    Page("b1", "Neck ring", "press and snap", "floor", "Snap all four rollers onto the neck ring first.", "A heavy ring on a low turntable. Four rollers spin on their pins, four bright eyes wait for the engine's catch, a thin sleeve drops in and shuts the pins in."),
    Page("b2", "Upper ring", "torque wrench round the circle", "floor", "Fit the tube plate to the upper ring first.", "A hollow ring round the neck. A plate with 72 holes closes it, held by one great spring ring; a soft ring with the same holes waits on top."),
    Page("b3", "Wall panels", "stand in and screw", "floor", "Stand all twelve wall panels in the upper ring first.", "Twelve curved panels rise like the petals of a flower. Now it is waist high and wider than your arms."),
    Page("b4", "Seams", "snap on", "floor", "Snap a strip over each of the twelve seams first.", "The gaps vanish one by one and the flower turns into a wall."),
    Page("b5", "Cooling tubes", "swing in and screw", "floor", "Screw in all twelve tube banks first.", "Seventy-two tubes run up the wall. Four fat ones in each bank lie against it, two thin ones stand clear in the air."),
    Page("b6", "Hoop bands", "bolt and nut", "floor", "Bolt all three hoop bands shut first.", "Three hoops of three sizes: each fits at one height only, and squeezes the tubes to the wall."),
    Page("b7", "Lower ring", "crane, then drive wedges", "mobile platform", "Drive in all twelve wedges first.", "The crane lowers a ring onto 72 tube ends. Twelve tongues come up through it and a wedge through each pulls it down.", extra=20),
    Page("b8", "Fill it", "pour and watch", "mobile platform", "Fill the cooling tubes first.", "Pour at one hole until it runs clear at the other: every joint you made has to be dry. Two plugs and a small valve close it.", extra=35),
    Page("b9", "Heat shield", "quarter turn", "mobile platform", "Fasten all twelve shield petals first.", "Copper petals line the inside: six wide apart, then six that cover the gaps. One stud holds each, a quarter turn."),
    Page("b10", "Ribs", "hook in", "mobile platform", "Hook all twelve ribs into the largest hoop first.", "Each rib goes up under the big hoop and drops its foot over the lower ring."),
    Page("b11", "Lip", "screws", "mobile platform", "Screw on all six lip segments first.", "Six ochre segments make the rim. They trap the ribs and the petals; long holes show where your hands go."),
    Page("b12", "Turn it over", "crane", "crane", "Turn the bell over with the crane first.", "It comes down mouth first on the three rollers of its cradle. Lay the seal on the neck, then walk it round once by the rim.", extra=60),
]
pieces = [
    # b1 neck
    Piece("BP-251", "Neck ring", "b1", [lathe([(-.160, .408, .455, -.125, .408, .455), (-.125, .4395, .455, .206, .4395, .455), (.206, .400, .455, .220, .400, .455)], 64), *[s for a in ring_of(4) for s in spin([spoke(.435, .445, .183, .0225)], a)]], "Screws the whole bell up into the engine; everything else hangs from it", "Four rollers in the engine's screw ring", "Stands on the turntable, top face down",
          cut=[lathe([(-.161, .39, .419, -.1568, .39, .419)]), lathe([(-.161, .4445, .4495, -.1560, .4445, .4495)]), lathe([(.2145, .4145, .4375, .23, .4145, .4375)]), post(0, .4475, -.17, -.13, .0001)]+[post(a, BOLT, -.17, -.12, .0063) for a in ring_of(12)]+[s for a in ring_of(4) for s in spin([spoke(.39, .47, .19, .0082)], a)]+[s for a in ring_of(4, 45) for s in spin([spoke(.39, .47, .10, .0170)], a)],
          way=[down(.4)], carry="crane", mat="steel", made="forged titanium", apart=(0, 0, .62)),
    Piece("BP-252", "Catch eye", "b1", spin([spoke(.4395, .4548, .10, .0168, .0120)], 45), "A hard steel hole for the engine's catch: the catch would wear one in titanium", "Pressed into the neck", "Tight in its hole", around=(4, O, UP), way=[pol(45, .10)], tool="mallet", mat="brass", made="hardened steel", carry="pocket", apart=pol(45, .16, .62)),
    Piece("BP-253", "Roller pin", "b1", [spoke(.4265, .4350, .19, .0140), spoke(.4350, .4815, .19, .0080, m=14)], "Axle of a roller; its head is inside, so the pull can't draw it out", "Its head behind the wall, a spring ring outside", "Its fit in the hole",
          cut=[spoke(.4769, .4786, .19, .010, .00745)], around=(4, O, UP), way=[pol(0, -.10)], mat="steel", made="hardened steel", carry="pocket", apart=(-.16, 0, .62)),
    Piece("BP-254", "Roller", "b1", [spoke(.4565, .4765, .19, .0180, .0083)], "Climbs the track in the engine's screw ring, a quarter turn for 100 mm", "Runs on its pin", "Slides on the pin", around=(4, O, UP), way=[(.08, 0, 0)], mat="copper", made="bronze", carry="pocket", apart=(.12, 0, .62)),
    Piece("R-16", "Spring ring Ø16", "b1", [spoke(.4770, .4785, .19, .0115, .0076)], "Keeps the roller on", "Snaps into the pin's groove", "Its own spring", around=(4, O, UP), way=[(.08, 0, 0)], mat="steel", made="spring steel", carry="pocket", apart=(.20, 0, .62)),
    Piece("BP-255", "Neck sleeve", "b1", [lathe([(-.210, .401, .405, -.160, .401, .405), (-.160, .401, .418, -.1568, .401, .418), (-.1568, .401, .405, .2045, .401, .405)], 64)], "Keeps the hot gas off the neck, and the roller pins in", "Its collar is trapped between neck and upper ring", "Its collar lies in a step", way=[down(.4)], mat="copper", made="titanium sheet, copper-plated", apart=(0, 0, .16)),
    # b2 upper ring
    Piece("OR-898", "Round seal Ø898", "b2", [lathe([(-.160, .445, .449, -.156, .445, .449)], 64)], "Keeps hot gas out of the joint", "Squeezed between neck and upper ring", "Lies in the neck's groove", way=[down(.3)], mat="rubber", made="graphite", carry="hand", apart=(0, 0, .30)),
    Piece("BP-256", "Upper ring", "b2", [lathe([(-.176, .407, .466, -.160, .407, .466), (-.160, .4565, .466, -.150, .4565, .466), (-.150, .4565, .556, -.1325, .4565, .556), (-.203, .545, .556, -.150, .545, .556), (-.2165, .520, .556, -.203, .520, .556), (-.240, .545, .556, -.2165, .545, .556), (-.2165, .4378, .447, -.176, .4378, .447)], 64)],
          "Hollow: the hot coolant from the wall gathers here and turns back down", "Twelve screws into the neck", "Sits on the neck's end", cut=[post(a, BOLT, -.18, -.15, .0063) for a in ring_of(12)]+[lathe([(-.2165, .4400, .4442, -.2125, .4400, .4442)]), lathe([(-.2165, .5223, .5267, -.2125, .5223, .5267)]), lathe([(-.2387, .54, .5497, -.2345, .54, .5497)]), post(0, .5375, -.24, -.212, .0042)],
          way=[down(.4)], carry="crane", mat="frame", made="cast titanium", apart=(0, 0, 0)),
    Piece("H-12035", "Screw M12×35", "b2", screw(pol(0, BOLT, -.176), UP, .035, .012), "Holds the upper ring to the neck", "Threads in the neck", "Its thread", around=(12, O, UP), way=[down(.15)], tool="torque wrench", mat="yellow", carry="pocket", apart=(0, 0, -.13)),
    Piece("OR-884", "Round seal Ø884", "b2", [lathe([(-.2165, .4402, .4440, -.2126, .4402, .4440)], 64)], "Keeps the coolant in, inner edge", "Squeezed by the tube plate", "Lies in its groove", way=[down(.2)], mat="rubber", made="rubber", apart=(0, 0, -.19)),
    Piece("OR-1050", "Round seal Ø1050", "b2", [lathe([(-.2165, .5225, .5265, -.2126, .5225, .5265)], 72)], "Keeps the coolant in, outer edge", "Squeezed by the tube plate", "Lies in its groove", way=[down(.2)], mat="rubber", made="rubber", apart=(0, 0, -.19)),
    Piece("BP-257", "Tube plate", "b2", [lathe([(PLATE[0], .4378, .5445, PLATE[1], .4378, .5445)], 72)], "Closes the upper ring; each of its 72 holes feeds or drains one tube", "Pushed on two seals by the plate ring", "Lies on the seals, turned by the dowel", cut=[drilled(seat, -.25, -.21), post(0, .5375, -.24, -.21, .0041)]+[s for a in ring_of(12, 15) for s in spin([spoke(.43, .4555, -.2255, .0042, m=10)], a)]+[post(a, RS, -.25, -.2215, .0042) for a in ring_of(12, 15)],
          way=[down(.2)], carry="two-hand", mat="cockpit", made="titanium", apart=(0, 0, -.27)),
    Piece("D-08020", "Dowel 8×20", "b2", [post(0, .5375, -.2335, -.2135, .0040)], "Turns the plate so tubes and panels line up with the rollers", "Tapped through the plate", "Tight in its hole", way=[down(.1)], tool="mallet", mat="brass", made="hardened steel", carry="pocket", apart=(0, 0, -.35)),
    Piece("BP-258", "Plate ring", "b2", [lathe([(-.2385, .532, .5494, -.2347, .532, .5494)], 72, sec=(180, 178.6))], "Holds the tube plate against the coolant's push", "Snaps outward into a groove", "Its own spring", way=[down(.2)], mat="steel", made="spring steel", apart=(0, 0, -.37)),
    Piece("BP-261", "Upper tube seal", "b2", [lathe([(-.2360, .4500, .4738, PLATE[0], .4500, .4738)], 64)], "Seals 72 tube ends at once", "Squeezed by the tube banks", "Lies on the tube plate, inside the ring's edge", cut=[drilled(seat, -.24, -.23), *[post(a, RS, -.24, -.23, .0050) for a in ring_of(12, 15)]], way=[down(.2)], mat="rubber", made="graphite sheet", apart=(0, 0, -.43)),
    # b3 wall
    Piece("BP-259", "Wall panel", "b3", [lathe(skin(-.217, -1.343, .0008, .0040), 6, sec=(15, 14.97)), *[lathe(skin(-.246, -1.340, .003, .018), 1, sec=(15+s*14.80, .16)) for s in (1, -1)], *spin([box(.7550, .7612, -.0195, .0195, -1.478, -1.290), spoke(W(STUD)-.0080, W(STUD)+.003, STUD, .0150)], 15)], "One twelfth of the wall: sheet with an edge folded out on each side, a boss for the shield's stud, and a tongue for the lower ring",
          "One screw at its foot; seam strips and hoops tie all twelve together", "One hand, until the screw at its foot is in; the tube plate's edge backs the foot", cut=spin([spoke(.42, .45, -.2255, .0044, m=10), spoke(W(STUD)-.02, W(STUD)+.02, STUD, .0046, m=12), box(W(STUD)-.02, W(STUD)+.02, -.0025, .0025, STUD-.0092, STUD+.0092), box(.75, .77, -.0125, .0125, -1.4622, -1.4450)], 15),
          around=(12, O, UP), way=[down(.45)], carry="two-hand", mat="dark", made="titanium sheet", apart=pol(15, .14, -.42)),
    # The flat under the head meets the panel's inner facet, 0.5 mm
    # beyond the nominal wall curve. The shank ends at a radius of 450 mm.
    Piece("H-08016", "Screw M8×16", "b3", spin(screw((.434, 0, -.2255), (1, 0, 0), .016, .008), 15), "Holds a panel's foot", "Threads in the tube plate, between two tubes", "Its thread", around=(12, O, UP), way=[pol(15, -.10)], tool="torque wrench", mat="yellow", carry="pocket", apart=pol(15, -.13, -.42)),
    # b4 seams
    Piece("BP-260", "Seam strip", "b4", [lathe(skin(-.258, -1.338, .0186, .0232), 1, sec=(0, .95)), *[lathe(skin(-.258, -1.338, .0050, .0200), 1, sec=(s*.70, .25)) for s in (1, -1)]], "Pinches the folded edges of two panels together", "Its sides spring over both edges; the hoops keep it down", "Its own spring", around=(12, O, UP), way=[(.12, 0, 0)], tool="mallet", mat="steel", made="spring steel", apart=(.34, 0, -.42)),
    # b5 tubes
    Piece("BP-262", "Tube bank", "b5", [sweep([(a, [(RT, -.2360), (RT, -.262), *[(W(z)+o, z) for z in (-.300, -.400, -.517, -.650, -.800, -1.000, -1.200, -1.330)], (RB+o, -1.385)], r) for a, o, r in TUBES]), lathe([(-.2490, .4508, .4740, -.2360, .4508, .4740)], 6, sec=(15, 12.9)), lathe([(-1.345, .7755, .7960, -1.332, .7750, .7960)], 6, sec=(15, 12.9))],
          "Four fat tubes lie on the hot wall: coolant boils up through them. Two thin ones stand clear of it and bring the cooled coolant back", "One screw through its head; its lower ends stand in the lower ring", "Its head on the seal, hooked under the upper ring's edge", cut=[post(15, RS, -.26, -.23, .0044)], around=(12, O, UP), way=[pol(15, .16, -.20)], carry="two-hand", mat="frame", made="titanium tube", apart=pol(15, .56, -.42)),
    Piece("H-08025@bank", "Screw M8×25", "b5", screw(pol(15, RS, -.2490), UP, .025, .008), "Holds a tube bank and squeezes the seal under it", "Threads in the tube plate", "Its thread", around=(12, O, UP), way=[pol(15, .10, -.026), (0, 0, -.026)], tool="torque wrench", mat="yellow", carry="pocket", apart=pol(15, .56, -.52)),
    # b6 hoops
    *[Piece(f"BP-{263+i}", name, "b6", spin(hoop(z, h, extra), LUG[i]), job, "Two bolts with nuts pull its halves together", "The cone of the wall: it fits at one height only", cut=spin(lugholes(z), LUG[i])+cut, around=(2, O, UP), way=[pol(LUG[i]+90, .25)], carry="two-hand", mat="steel", made="steel", apart=pol(LUG[i]+90, .80 if i < 2 else .74, (-.30, -.40, -.55)[i]))
      for i, (name, z, h, extra, job, cut) in enumerate((
          ("Small hoop", HOOPS[0], .018, [], "Squeezes tubes and panels together where the wall is steepest", []),
          ("Middle hoop", HOOPS[1], .024, [(HOOPS[1]+s*.021-.003, W(HOOPS[1])+.029, W(HOOPS[1])+.044, HOOPS[1]+s*.021+.003, W(HOOPS[1])+.029, W(HOOPS[1])+.044) for s in (1, -1)], "Stops the wall going oval; two edges make it stiff", []),
          ("Large hoop", HOOPS[2], .026, [(-1.012, W3+.026, W3+.0520, -1.004, W3+.026, W3+.0520), (-1.037, W3+.0465, W3+.0520, -1.004, W3+.0465, W3+.0520)], "Holds the wide part; the ribs hook in under its edge", [])))],
    at_places(Piece("H-10050", "Screw M10×50", "b6", screw((W(HOOPS[0])+.0455, .020, HOOPS[0]), (0, -1, 0), .050, .010), "Pulls a hoop shut", "A nut on the far lug", "Its fit in the lugs", way=[(0, .08, 0)], tool="torque wrench", mat="yellow", carry="pocket", apart=(.42, .10, 0)), [(LUG[i]+k, W(z)-W(HOOPS[0]), z-HOOPS[0]) for i, z in enumerate(HOOPS) for k in (0, 180)]),
    at_places(Piece("W-10", "Washer M10", "b6", [rod((W(HOOPS[0])+.0455, .018, HOOPS[0]), (0, 1, 0), .002, .0105, .0052, m=16)], "Spreads the bolt's pull", "Under the bolt's head", "On the bolt", way=[(0, .08, 0)], mat="steel", carry="pocket", apart=(.42, .055, 0)), [(LUG[i]+k, W(z)-W(HOOPS[0]), z-HOOPS[0]) for i, z in enumerate(HOOPS) for k in (0, 180)]),
    at_places(Piece("N-10", "Nut M10", "b6", [rod((W(HOOPS[0])+.0455, -.018, HOOPS[0]), (0, -1, 0), .0085, .0098, .0049, m=6)], "Pulls the lugs together", "Thread on the bolt", "Its thread", way=[(0, -.08, 0)], tool="torque wrench", mat="yellow", carry="pocket", apart=(.42, -.10, 0)), [(LUG[i]+k, W(z)-W(HOOPS[0]), z-HOOPS[0]) for i, z in enumerate(HOOPS) for k in (0, 180)]),
    # b7 lower ring
    Piece("BP-266", "Lower tube seal", "b7", [lathe([(RING[1], .7755, .7960, -1.345, .7755, .7960)], 72)], "Seals the 72 lower tube ends", "Squeezed by the lower ring", "Threads over the tube ends", cut=[drilled(foot, -1.36, -1.34)], way=[down(.3)], mat="rubber", made="graphite sheet", apart=(0, 0, -.62)),
    Piece("BP-267", "Lower ring", "b7", [lathe([(-1.3610, .7625, .822, RING[1], .7625, .822), (-1.433, .7625, .7720, -1.3610, .7625, .7720), (-1.433, .8060, .822, -1.3610, .8060, .822), (RING[0], .7625, .822, -1.433, .7625, .822)], 72)], "Hollow: cold coolant spreads all round here before it climbs the wall again", "Twelve wedges through the panels' tongues", "Its 72 holes on the tube ends", cut=[drilled(foot, -1.37, -1.34), drilled([(a, r, .0042) for a, r in liphole], -1.45, -1.420), post(22.5, .7885, -1.45, -1.43, .0098), post(202.5, .7885, -1.45, -1.43, .0098), post(142.5, .7885, -1.45, -1.43, .0098)],
          way=[down(.5)], carry="crane", tool="crane", mat="frame", made="titanium, rolled and welded", apart=(0, 0, -.72)),
    Piece("BP-268", "Wedge", "b7", spin([prism([(.7533, -1.4618), (.7533, -1.4450), (.8000, -1.4450), (.8000, -1.4550)], "y", -.0118, .0118)], 15), "Pulls the lower ring down on its seal", "Driven through a panel's tongue; the shield petals stand behind it", "Tight in the tongue", around=(12, O, UP), way=[pol(15, -.12)], tool="mallet", mat="yellow", made="hardened steel", carry="pocket", apart=pol(15, -.20, -.80)),
    # b8 fill
    Piece("BP-269", "Filler plug", "b8", [post(22.5, .7885, -1.449, -1.432, .0095), rod(pol(22.5, .7885, -1.4575), UP, .0085, .0125, m=6)], "Closes a filling hole; opened again through the lip to top up", "Taper thread in the lower ring", "Its thread", around=(2, O, UP), way=[down(.1)], tool="torque wrench", mat="yellow", made="brass", carry="pocket", apart=(0, 0, -.92)),
    Piece("BP-270", "Relief valve", "b8", [post(142.5, .7885, -1.449, -1.432, .0095), rod(pol(142.5, .7885, -1.4575), UP, .0085, .0125, m=6), post(142.5, .7885, -1.492, -1.4575, .0095)], "Lets a little out if the coolant ever gets too hot", "Taper thread in the lower ring", "Its thread", way=[down(.1)], tool="torque wrench", mat="red", made="brass", carry="pocket", ready="Sealed and set by its maker, 60 mm", apart=(0, 0, -.92)),
    # b9 heat shield
    Piece("BP-271", "Outer petal", "b9", petal(-.0110, -.0086, 14.5)+spin([spoke(W(STUD)-.0140, W(STUD)-.0055, STUD, .0180, m=20)], 15), "Shields the wall; the inner petals cover its edges", "One quarter-turn stud; the lip holds its lower edge", "Its boss on the panel's", cut=spin([spoke(W(STUD)-.0084, W(STUD), STUD, .0158, m=20), spoke(W(STUD)-.03, W(STUD), STUD, .0046, m=12), box(W(STUD)-.03, W(STUD), -.0025, .0025, STUD-.0092, STUD+.0092)], 15), around=(6, O, UP), way=[(*pol(15, -.012)[:2], -.4), pol(15, -.012)], mat="copper", made="titanium sheet, copper-plated", apart=(0, 0, -1.55)),
    Piece("BP-272", "Inner petal", "b9", spin(petal(-.0145, -.0120, 16.8), 30)+spin([spoke(W(STUD)-.0170, W(STUD)-.0120, STUD, .0150, m=20)], 45), "Covers the gap between two outer petals, free to grow as it heats", "One quarter-turn stud; the lip holds its lower edge", "Its edges lie on the outer petals", cut=spin([spoke(W(STUD)-.03, W(STUD)-.0145, STUD, .0118, m=20), spoke(W(STUD)-.03, W(STUD), STUD, .0046, m=12), box(W(STUD)-.03, W(STUD), -.0025, .0025, STUD-.0092, STUD+.0092)], 45), around=(6, O, UP), way=[down(.4)], mat="copper", made="titanium sheet, copper-plated", apart=(0, 0, -2.20)),
    Piece("BP-273", "Quarter-turn stud", "b9", spin([spoke(W(STUD)-.0190, W(STUD)-.0146, STUD, .0110, m=16), spoke(W(STUD)-.0146, W(STUD)+.0085, STUD, .0040, m=12), box(W(STUD)+.0050, W(STUD)+.0085, -.0085, .0085, STUD-.0022, STUD+.0022)], 15), "Holds a petal, and lets it be changed in a minute", "Through petal and boss, then a quarter turn: its two ears lie behind the wall", "Its ears, once turned", around=(12, O, UP), way=[pol(15, -.08)], mat="yellow", made="steel", carry="pocket", apart=pol(15, -.20, -1.85)),
    # b10 ribs
    Piece("BP-274", "Rib", "b10", [box(W3+.0352, W3+.0445, -.005, .005, -1.050, -1.0160), prism([(.7465, -1.043), (.7650, -1.043), (.8020, -1.100), (.7570, -1.100)], "y", -.005, .005), prism([(.7570, -1.100), (.8020, -1.100), (.8320, -1.305), (.7965, -1.305)], "y", -.005, .005), prism([(.7965, -1.305), (.8320, -1.305), (.8345, -1.322), (.8235, -1.322)], "y", -.005, .005),
          box(.8235, .8345, -.005, .005, -1.450, -1.320), box(.8030, .8345, -.005, .005, -1.450, -1.4455)], "Ties the large hoop to the lower ring so the thin wall can't shake", "Hooked under the hoop; the lip traps its foot", "Its hook, and the foot over the ring", cut=[rod((.783, -.01, -1.125), (0, 1, 0), .02, .0100), rod((.792, -.01, -1.180), (0, 1, 0), .02, .0110), rod((.803, -.01, -1.240), (0, 1, 0), .02, .0110)],
          around=(12, O, UP), way=[(.12, 0, -.025), (.001, 0, -.025), (.001, 0, -.004)], mat="ochre", made="titanium", apart=(.20, 0, -.72)),
    # b11 lip
    Piece("BP-275", "Lip segment", "b11", [sector(-1.4560, .772, .8515, -1.4465, .772, .8505), sector(-1.530, .765, .773, -1.4465, .765, .773), sector(-1.490, .7385, .766, -1.480, .7385, .766), sector(-1.490, .7385, .7443, -1.456, .7385, .7443), sector(-1.530, .765, .824, -1.519, .765, .8355), sector(-1.519, .823, .8355, -1.500, .8455, .858), sector(-1.467, .8430, .8545, -1.4465, .8415, .8522), *[lathe([(-1.500, .8455, .858, -1.467, .8430, .8545)], 3, sec=(SEG+a, h)) for a, h in ((-28.075, 1.875), (-15, 3.75), (0, 3.75), (15, 3.75), (28.075, 1.875))]],
          "The rim: its flat underside runs on the cradle's rollers, its long holes are where the hands pull", "Three screws into the lower ring", "Its edge inside the petals", cut=[post(a, r, -1.46, -1.44, .0044) for a, r in liphole]+[post(a, r, -1.54, -1.51, .0105, m=14) for a, r in liphole]+[post(SEG, .7885, -1.49, -1.44, .0150, m=16)]+[s for a in (0, 30) for s in spin([box(.795, .838, -.0065, .0065, -1.4510, -1.44)], a)]
          +[s for a in (15, 45) for s in spin([box(.750, .803, -.0150, .0150, -1.4640, -1.44)], a)], around=(6, O, UP), way=[down(.3)], carry="two-hand", mat="ochre", made="titanium", apart=(0, 0, -2.36)),
    at_places(Piece("H-08025@lip", "Screw M8×25", "b11", screw(pol(0, .814, -1.4560), UP, .025, .008), "Holds the lip", "Threads in the lower ring", "Its thread", way=[down(.12)], tool="torque wrench", mat="yellow", carry="pocket", apart=(0, 0, -2.50)), [(a+60*k, 0, 0) for k in range(6) for a, _ in liphole]),
    # b12 turned over
    Piece("BP-276", "Neck seal", "b12", [lathe([(.2147, .4150, .4370, .2398, .4150, .4370)], 64)], "Closes the gap to the engine: squeezed from 26 to 20 mm above the neck when the bell is home", "Squeezed in the last 10 degrees of the turn", "Lies in the neck's groove", way=[(0, 0, .2)], mat="rubber", made="carbon composite round a wire spring", apart=(0, 0, .80)),
]
SHAPE = {p.pn: p for p in pieces}
fits = [("BP-273", "BP-259", "it goes through the slot upright, then turns a quarter so that its ears lie behind the boss: studs() checks it"), ("BP-273", "BP-271", "the same slot in the petal"), ("BP-273", "BP-272", "the same slot in the petal")]
# BP-255 (neck sleeve) rests by its collar, 10 mm wide and 3 mm thick, in the neck ring's step all the way round; the kit's exact search finds it.
SUB = kit.Sub("bell", "Nozzle bell: neck, tube wall, hoops, heat shield, lip", (251, 289), (-.862, .862, -.862, .862, -1.531, .2405), pages, pieces, fits=fits, view=(28, 10), units=2)

# --- extra checks ----------------------------------------------------------------------------------------------------
def every(): return [q for p in pieces for q in p.placed]
def points(q): return (q.put(v) for s in q.piece.add for f in s.faces for v in (f[1] if f[0] == "soft" else f))
def studs():
    """A stud passes petal and panel with its ears upright, and can't be drawn out once turned."""
    q = SHAPE["BP-273"].placed; bad = []
    for i, wall in ((0, "BP-271"), (1, "BP-272")):
        rest = [SHAPE["BP-259"].placed[i], SHAPE[wall].placed[0]]; axis = pol(15+30*i, 1); up = q[i].moved(turned(pol(0, 0, STUD), axis, 90))
        for k in range(13):
            if any(kit.meet(up.moved(tuple(-.005*k*c for c in axis)), r) for r in rest): bad.append(f"stud {i+1} meets the wall on its way through, {5*k} mm back"); break
        if not kit.meet(q[i].moved(tuple(-.004*c for c in axis)), rest[0], budget=4000): bad.append("a turned stud isn't held")
    return bad
def outline():
    """Every corner of every piece against the README: neck, rollers, collar, bell, lip."""
    P = [(.24, .455), (-.13, .455), (-.1301, .56), (-.24, .56), (-.2401, .48), (-.273, .48), (-.517, .628), (-.542, .660), (-.933, .764), (-.958, .792), (-1.50, .860), (-1.530, .826)]; over = {}
    for q in every():
        for x, y, z in points(q):
            r = math.hypot(x, y); lim = .482 if .17 < z < .21 and q.key in ("BP-253", "BP-254", "R-16") else next((r0+(r1-r0)*(z0-z)/(z0-z1) for (z0, r0), (z1, r1) in zip(P, P[1:]) if z1 <= z <= z0), 9)
            if r-lim > .0008 or not -1.5305 <= z <= .2405: over[q.key] = max(over.get(q.key, 0), round((r-lim)*1000, 1))
    return [f"{k} stands {v} mm out of the outline" for k, v in over.items()]
def climbs():
    """The whole finished bell against the chamber's real screw ring, wedge ring and catch, on both engines: 0.10 low, a quarter turn up, caught."""
    import chamber as C
    bad = []; mine = [q for q in every() if q.hi[2] > -.05 and q.key != "BP-276"]; low = [q for q in every() if q.hi[2] <= -.05]
    for s in (1, -1):
        R, o = kit.BELL[s]; back = (tuple(zip(*R)), tuple(-c for c in kit._mv(tuple(zip(*R)), o)))                    # the engine's pieces in the bell's own axes, where the bell only turns about Z
        def there(q, shift=O): q = q.moved(shift); return (q if s == 1 else q.moved(turned(O, UP, 202.5))).moved(back)
        still = [there(q) for n in ("BP-151", "BP-156", "D-10030", "H-12035@wedge", "BP-154") for q in C.one(n).placed]; pin = there(C.one("BP-152").placed[0]); held = there(C.one("BP-152").placed[0], C.away(.0135))
        side = "right" if s == 1 else "left"
        def look(what, turn, dz, others, group):
            T = turned(O, UP, turn-90, (0, 0, dz))
            for q in group:
                g = q.moved(T)
                for r in others:
                    v = kit.meet(g, r, budget=900)
                    if v: bad.append(f"{side} engine, {what}: {q.piece.name} meets {r.piece.name} by {v*1000:.1f} mm")
        for i in range(8): look(f"{140-20*i} mm under its waiting place", 0, -.10-.14+.02*i, still+[held], mine)
        for i in range(19): look(f"after {5*i} degrees", 5*i, C.climb(5*i)-C.HOME, still+[held], mine+(low if i % 6 == 0 else []))
        look("home, catch in", 90, 0, still+[pin], mine)
        if not any(kit.meet(q.moved(turned(O, UP, -6)), pin) for q in mine): bad.append(f"{side} engine: the catch doesn't hold the bell")
        if not all(kit.meet(q.moved((0, 0, -.006)), still[0], budget=4000) for q in SHAPE["BP-254"].placed): bad.append(f"{side} engine: the tracks don't carry all four rollers")
    return bad
def mouth():
    """Smallest gap between any corner of the bell and the inside of the lower armour's mouth, at home, waiting, and on the way."""
    H, best = [(-2.30, .620, .525, .28), (-1.55, .81, .59, .36)], (9, "")
    for s in (1, -1):
        R, o = kit.BELL[s]
        for dz in (0, -.05, -.10):
            for q in every():
                if q.hi[2] < -.28: continue
                for v in points(q):
                    p = tuple(a+b for a, b in zip(kit._mv(R, (v[0], v[1], v[2]+dz)), o))
                    if p[2] < -2.30: continue
                    t = (p[2]+2.30)/.75; w, d, c = (a+(b-a)*t for a, b in zip(H[0][1:], H[1][1:])); x, y = abs(p[0]), abs(p[1]); g = min(w-x, d-y, (w+d-c-x-y)/math.sqrt(2))-.025
                    if g < best[0]: best = (g, f"{q.piece.name}, {'right' if s == 1 else 'left'} engine, {-dz*1000:.0f} mm low")
    top = max(kit._mv(kit.BELL[s][0], v)[2]+kit.BELL[s][1][2] for s in (1, -1) for v in ((.556*math.cos(t/9), .556*math.sin(t/9), -.1325) for t in range(57)))
    return best, -2.30-top

# --- pictures --------------------------------------------------------------------------------------------------------
def faces_mid(q, d):
    mids = [[sum(v[i] for v in f[0])/len(f[0]) for i in range(3)] for f in q.faces() if len(f[0]) > 2]; return tuple(max(mids, key=lambda m: kit._dot(m, d)))
def copy_of(group, title, view, flip=False, names=False):
    ps = []; a, e = map(math.radians, view); d = (math.sin(a)*math.cos(e), math.cos(a)*math.cos(e), math.sin(e))
    for p in group:
        q = copy.copy(p); q.placed = [z.moved(turned((0, 0, 0), (1, 0, 0), 180)) if flip else copy.copy(z) for z in p.placed]; ps.append(q)
        for z in q.placed:
            z.piece = q
            if names: z.lo = z.hi = faces_mid(z, d)
    return kit.Sub("bell", title, SUB.numbers, SUB.room, pages, ps, view=view)
IDS = [p.id for p in pages]
def upto(n): return [p for p in pieces if IDS.index(p.page)+1 <= n]
def table_top(): return Piece("BP-289", "Turntable", "b1", [rod((0, 0, -.300), UP, .075, .62, m=48), rod((0, 0, -.225), UP, .004, .50, .38, m=48)], "x", "x", "x", mat="ghost")
def holes():
    """The 72 holes of tube plate and seal, which the kit cuts but doesn't draw."""
    return [([(pol(a+30*k, RT)[0]+h*math.cos(t), pol(a+30*k, RT)[1]+h*math.sin(t), z+.0006) for t in (math.pi*j/4 for j in range(8))], (30, 32, 34), "soft") for z in (PLATE[1]+NECK["BP-257"][2], PLATE[0]+NECK["BP-261"][2]) for k in range(12) for a, _, h in TUBES]
def moved_apart(p, where): q = copy.copy(p); q.apart = where; return q
NECK = {"BP-276": (0, 0, 1.36), "BP-251": (0, 0, 1.05), "BP-252": pol(45, .13, 1.05), "BP-253": (-.17, 0, 1.05), "BP-254": (.09, 0, 1.05), "R-16": (.16, 0, 1.05), "BP-255": (0, 0, .47), "OR-898": (0, 0, .27), "BP-256": (0, 0, .04), "H-12035": down(.14), "OR-884": down(.36), "OR-1050": down(.44), "BP-257": down(.60), "D-08020": down(.74), "BP-258": down(.86), "BP-261": down(1.08)}
WALL = {"H-08016": pol(15, .02, .12), "BP-259": pol(15, .06), "BP-260": down(1.32), "H-08025@bank": pol(15, .02, -2.40), "BP-262": pol(15, .04, -2.52), "BP-263": pol(LUG[0]+90, .10, -3.62), "BP-264": pol(LUG[1]+90, .10, -3.60), "BP-265": pol(LUG[2]+90, .10, -3.60), "H-10050": (.02, .08, -3.61), "W-10": (.02, .045, -3.61), "N-10": (.02, -.08, -3.61)}
MOUTH = {"BP-274": (.06, 0, .52), "BP-266": (0, 0, .10), "BP-267": down(.10), "BP-268": pol(15, -.03, -.26), "BP-269": down(.36), "BP-270": down(.36), "BP-271": down(1.70), "BP-273": pol(15, .06, -1.62), "BP-272": down(3.02), "BP-275": down(3.22), "H-08025@lip": down(3.42)}
def pictures():
    from PIL import Image
    S = os.environ.get("SCRATCH") or tempfile.mkdtemp()
    def pair(name, shots, w, h, names=False):
        page = Image.new("RGB", (sum(x[3] for x in shots), h), kit.PAPER); x = 0
        for i, (sub, view, fit, ww) in enumerate(shots): kit.draw(sub, f"{S}/{name}{i}.jpg", int(names), view=view, size=(ww, h), names=names, fit=fit, extra=holes() if names and i == 0 else ()); page.paste(Image.open(f"{S}/{name}{i}.jpg"), (x, 0)); x += ww
        page.save(os.path.join(kit.HERE, name+".jpg"), quality=86)
    if "together" not in sys.argv:
        v = (28, 14); a = [p for p in pieces if IDS.index(p.page)+1 in (1, 2, 12)]; b = [p for p in pieces if IDS.index(p.page)+1 in (3, 4, 5, 6)]; c = [p for p in pieces if IDS.index(p.page)+1 in (7, 8, 9, 10, 11)]
        for group, where in ((a, NECK), (b, WALL), (c, MOUTH)):
            assert {p.pn for p in group} == where.keys(), {p.pn for p in group} ^ where.keys()
        a, b, c = ([moved_apart(p, where[p.pn]) for p in g] for g, where in ((a, NECK), (b, WALL), (c, MOUTH)))
        pair("bell-apart", [(copy_of(g, t, v, names=True), v, f, w) for g, t, f, w in ((a, "Neck and upper ring", .62, 1300), (b, "Wall, tubes and hoops", .64, 1350), (c, "Lower ring, ribs, heat shield and lip", .64, 1350))], 0, 2600, True)
    if "apart" not in sys.argv:
        half = copy_of(upto(6), "Half built, mouth up on the turntable", (28, 26), flip=True); half.pieces.append(table_top())
        pair("bell-together", [(half, (28, 24), .86, 1000), (copy_of(pieces, "The finished bell", (28, 12)), (28, 12), .86, 1000), (copy_of(pieces, "Its mouth", (28, -38)), (28, -38), .86, 1000)], 0, 1000)

if __name__ == "__main__":
    if "pictures" in sys.argv: pictures(); sys.exit()
    (gap, who), collar = mouth(); bad = studs()+outline()+climbs()+([f"{who} is {gap*1000:.0f} mm from the armour's mouth"] if gap < .008 else [])+([f"the upper ring is {collar*1000:.0f} mm from the armour's edge"] if collar < .010 else [])
    print("\n".join("  FAIL "+b for b in bad) if bad else "  The finished bell enters 100 mm low, climbs a quarter turn into the real screw ring and is caught, on both engines; it stays in its outline; the shield's studs lock.")
    kg = kit.kilos(SUB); print(f"  Nearest to the armour's mouth: {gap*1000:.0f} mm ({who}); the upper ring stays {collar*1000:.0f} mm below the armour's edge.")
    print(f"  {kg:.0f} kg. To climb 100 mm in a quarter turn: {kg*9.81*.10/(math.pi/2*.85):.0f} N at the rim, before friction.", ", ".join(f"{p.name} {kit.weight(p):.0f}" for p in pieces if kit.weight(p) > 4))
    if bad and "quick" not in sys.argv: sys.exit(1)
    if "draw" in sys.argv: pictures(); sys.argv.remove("draw")
    kit.main(SUB)
