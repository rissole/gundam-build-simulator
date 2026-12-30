#!/usr/bin/env python3
"""The shoulder motor (three of the same), drawn on its own axis: z runs from the upper pin (0) to the lower pin (0.82 run in, 1.11 run out), x along the pins. Page: motor.md.
Run: see kit.py; `more` puts three of them on the arm and tries them against bone, cap, chest and each other; `numbers` prints the hand calculation."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit
from kit import box, prism, rod, ball, bar, hexa, Shape, Piece, Page, Sub, turned
X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1); O = (0, 0, 0)
neg = lambda d: tuple(-v for v in d)
def cyl(z0, z1, r, r0=0, c=(0, 0), m=24, r2=None): return rod((*c, z0), Z, z1-z0, r, r0, r2, m=m)
def pol(r, a, z=0): return (r*math.cos(math.radians(a)), r*math.sin(math.radians(a)), z)
def gear(c, z0, z1, n, m, phase=0, bore=0, rim=0):
    """Spur gear with n real teeth of module m about an upright axis; phase: degrees to the middle of a tooth. rim: outer radius of a ring with its teeth inside."""
    r = n*m/2; s = -1 if rim else 1; root, tip = r-1.1*m*s, r+.95*m*s; half = math.pi*m/4*.97; T = math.tan(math.radians(20)); p = 2*math.pi/n; f0 = math.radians(phase); far = rim or tip
    def depth(q):
        x, y = q[0]-c[0], q[1]-c[1]; rr = math.hypot(x, y); a = (math.atan2(y, x)-f0+p/2) % p-p/2
        v = max((root-rr)*s, min((tip-rr)*s, (half-(rr-r)*s*T-abs(rr*math.sin(a)))*.94)); v = min(v, q[2]-z0, z1-q[2])
        return min(v, rim-rr) if rim else min(v, rr-bore) if bore else v
    at = lambda rr, a, z: (c[0]+rr*math.cos(a), c[1]+rr*math.sin(a), z); fs = []; back = rim or bore
    for i in range(n):
        a = f0+i*p; u, w = (half+1.1*m*T)/root, (half-.95*m*T)/tip; Q = [(root, a-u), (tip, a-w), (tip, a+w), (root, a+u), (root, a+p-u)]
        fs += [("soft", [at(*g, z0), at(*h, z0), at(*h, z1), at(*g, z1)]) for g, h in zip(Q, Q[1:])]
        for z in (z0, z1): fs += [("soft", [at(*g, z) for g in Q[:4]]), ("soft", [at(back, a-u, z), at(root, a-u, z), at(root, a+u, z), at(back, a+u, z)]), ("soft", [at(back, a+u, z), at(root, a+u, z), at(root, a+p-u, z), at(back, a+p-u, z)])]
        # The bore or rim has a corner wherever the end faces have one.
        if back: fs += [("soft", [at(back, g, z0), at(back, h, z0), at(back, h, z1), at(back, g, z1)]) for g, h in ((a-u, a+u), (a+u, a+p-u))]
    return Shape((c[0]-far, c[1]-far, z0), (c[0]+far, c[1]+far, z1), depth, fs)
class Kitbag(list):
    """Pieces in the order they are fitted."""
    def add(s, *a, **k): q = Piece(*a, **k); s.append(q); return q
    def screws(s, tag, page, pts, d, dia, n, job, hosts, way=None, sunk=False, low=False, apart=None, mat="yellow", through=0):
        """Cap screws with their heads' under side at pts, driven along d (one direction, or one a screw); cuts their holes in the hosts. sunk: the head lies in the host too. through: how much longer the holes are than the screw."""
        D = [d]*len(pts) if not isinstance(d[0], tuple) else list(d); m = dia/1000; hr, hh = (.8*m, .7*m) if low else (.75*m, m)
        for p, e in zip(pts, D):
            c = [rod(tuple(a-.0005*b for a, b in zip(p, e)), e, n+.002+through, m/2)]+([rod(p, neg(e), .08, hr+.001)] if sunk else [])
            for h in hosts: h.cut += c
        kinds = list(dict.fromkeys(D))
        for k, e in enumerate(kinds):
            ps = [p for p, g in zip(pts, D) if g == e]; p0 = ps[0]; no = f"{'L' if low else 'H'}-{dia:02d}{round(n*1000):03d}"; no = {"H-12030": "C-12030", "H-12040": "C-12040", "H-12050": "C-12050"}.get(no, no)
            s.add(f"{no}@{tag}{k or ''}", f"Screw M{dia}×{round(n*1000)}"+(" low" if low else ""), page, [rod(p0, neg(e), hh, hr, m=12), rod(p0, e, n, m/2, m=10)], job, f"M{dia} thread", "its thread, turned in by hand",
                  way=way or [tuple(-(n+.02)*v for v in e)], at=[tuple(a-b for a, b in zip(p, p0)) for p in ps], tool="torque wrench", mat=mat, carry="pocket", apart=apart)
P = Kitbag(); add, screws = P.add, P.screws

# 1 bearing block: carries the push and pull of the whole motor
B45 = [45, 135, 225, 315]
block = add("AR-101", "Bearing block", "block", [cyl(.3175, .3335, .0468), cyl(.3335, .347, .070)], "holds screw, gears, motor and guide tube in line; all force goes through here", "everything is screwed to it", "stands on its flat face on the bench", way=[(0, 0, .2)], cut=[cyl(.31, .3236, .0135), cyl(.3235, .35, .026)], mat="dark", made="steel, turned", apart=(0, 0, -.02))
add("AR-102", "Screw bearing", "block", [cyl(.3235, .3345, .026, .010)], "one takes the push, the other the pull", "press fit, ring above", "the press fit", way=[(0, 0, .06)], at=[O, (0, 0, .011)], mat="steel", ready="ground balls in a sealed race", carry="pocket", tool="mallet", apart=(0, 0, .03))
add("R-52", "Spring ring 52", "block", [cyl(.3455, .3469, .0262, .0215)], "keeps both bearings in the block", "springs into its groove", "springs into its groove", way=[(0, 0, .06)], mat="steel", made="spring steel", carry="pocket", apart=(0, 0, .055))
block.cut.append(cyl(.3454, .347, .0275))
# 2 lead screw
add("AR-103", "Lead screw", "screw", [cyl(.298, .3455, .010), cyl(.3455, .353, .0145), cyl(.353, .700, .012)], "turns and drives the nut along, 10 mm a turn", "shoulder on one side of the bearings, ring nut on the other", "its shoulder on the bearing", way=[(0, 0, .2)], cut=[box(.0072, .06, -.003, .003, .305, .3165)], mat="steel", made="steel, ground thread", apart=(0, 0, .17))
add("AR-104", "Gear key", "screw", [box(.0072, .0125, -.003, .003, .305, .3165)], "makes screw and gear turn as one", "sits in both keyways", "a tight fit in the screw", way=[(.03, 0, 0)], mat="yellow", carry="pocket", apart=(.05, 0, -.03))
add("AR-105", "Big gear, 42 teeth", "screw", [gear((0, 0), .305, .3165, 42, .0052/6, 180/42, bore=.010)], "slows the drive 2.3 times and turns the screw", "key and ring nut", "the key", way=[(0, 0, -.06)], cut=[box(.009, .0127, -.0031, .0031, .30, .32)], mat="steel", made="hardened steel", apart=(0, 0, -.045))
add("AR-106", "Ring nut", "screw", [cyl(.298, .3049, .0155, .010)], "pulls gear, bearings and screw into one", "M20 fine thread, its thin edge bent into a slot", "its thread", way=[(0, 0, -.05)], cut=[box(-.0015, .0015, .012, .02, .29, .31), box(-.0015, .0015, -.02, -.012, .29, .31)], tool="torque wrench", mat="yellow", carry="pocket", apart=(0, 0, -.07))
# 3 twin gears, on a circle of 26 mm
add("D-10042", "Gear pin", "twins", [cyl(.2805, .3225, .005, c=(.026, 0), m=12)], "a twin gear turns on each", "pressed into the block, its nose in the gear plate", "the press fit", way=[(0, 0, -.06)], around=(3, O, Z), mat="steel", tool="mallet", carry="pocket", apart=(.02, 0, -.10))
block.cut += [cyl(.31, .3226, .005, c=pol(.026, a)[:2]) for a in (0, 120, 240)]
add("AR-107", "Gear bush", "twins", [cyl(.2845, .3165, .0068, .005, c=(.026, 0), m=14)], "lets the gear run on its pin", "pushed on the pin", "the pin", way=[(0, 0, -.06)], around=(3, O, Z), mat="brass", made="bronze", carry="pocket", apart=(.03, 0, -.14))
add("AR-108", "Twin gear", "twins", [gear((.026, 0), .2845, .2955, 36, .0065/6, 5, bore=.0068), gear((.026, 0), .2955, .3165, 18, .0052/6, 180, bore=.0068)], "takes 3 turns of the motor and hands on one; three share the load", "runs on its bush between block and plate", "the pin", way=[(0, 0, -.06)], around=(3, O, Z), mat="steel", made="hardened steel", apart=(.045, 0, -.10))
add("W-10", "Washer 10", "twins", [cyl(.2823, .2843, .010, .0052, c=(.026, 0), m=14)], "the gear's face runs on it", "trapped by the gear plate", "lies on the gear", way=[(0, 0, -.06)], around=(3, O, Z), mat="steel", carry="pocket", apart=(.03, 0, -.165))
# 4 gear plate
add("AR-109", "Pillar", "plate", [rod(pol(.036, 60, .281), Z, .0365, .007, .003, m=14)], "keeps the plate off the block, with room for the gears", "the long screws go through it", "stands on the block", way=[(0, 0, -.06)], around=(3, O, Z), mat="steel", carry="pocket", apart=(*pol(.05, 60)[:2], -.10))
plate = add("AR-110", "Gear plate", "plate", [cyl(.268, .281, .0466)], "front end of the motor, and the far bearing of the gear pins", "three screws through the pillars", "sits on pillars and pin noses", way=[(0, 0, -.06)], cut=[cyl(.26, .2771, .013), cyl(.27, .29, .0105), rod(pol(.043, 90, .26), Z, .03, .0028)]+[cyl(.2803, .29, .005, c=pol(.026, a)[:2]) for a in (0, 120, 240)], mat="dark", apart=(0, 0, -.185))
add("AR-111", "Front bearing", "plate", [cyl(.268, .277, .013, .008)], "carries the motor shaft next to its teeth", "press fit", "the press fit", way=[(0, 0, -.06)], mat="steel", ready="ground balls in a sealed race", tool="mallet", carry="pocket", apart=(0, 0, -.21))
screws("plate", "plate", [pol(.036, a, .274) for a in (60, 180, 300)], Z, 6, .050, "hold the plate, through the pillars, to the block", [plate, block], sunk=True, way=[(0, 0, -.06)], apart=(0, 0, -.24))
block.cut += [rod(pol(.043, 90, .31), Z, .05, .0028)]
# 5 stator
T6 = [math.radians(60*i) for i in range(6)]
core = add("AR-112", "Stator core", "stator", [cyl(.214, .254, .0466, .038, m=30)]+[bar((.024*math.cos(t), .024*math.sin(t), .234), (.0384*math.cos(t), .0384*math.sin(t), .234), .012, .040) for t in T6]+[rod(pol(.0425, a, .2538), Z, .0142, .0038, m=10) for a in (30, 150, 270)], "iron teeth that the coils turn into magnets", "three long bolts from the rear plate", "rests on three feet on the gear plate", way=[(0, 0, -.12)], mat="dark", made="thin steel sheets, glued", apart=(0, 0, -.32))
add("AR-113", "Coil", "stator", [box(.0265, .0365, -.0122, .0122, .2065, .2615)], "fed in turn, they pull the rotor round", "pressed over its iron tooth", "a snug fit on the tooth", way=[(-.022, 0, -.12), (-.022, 0, 0)], cut=[box(.02, .04, -.0061, .0061, .2138, .2542)], around=(6, O, Z), mat="copper", made="copper wire in tape", carry="pocket", apart=(.05, 0, -.32))
add("AR-114", "Motor wires", "stator", kit.pipe([pol(.043, 90, .262), pol(.043, 90, .3505), pol(.0615, 90, .3505)], .0025), "bring current to the coils and the brake", "pushed through gear plate and block, bent over at the end", "stiff enough to stay", mat="rubber", made="copper in rubber", carry="pocket", apart=(0, .06, -.20))
# 6 rotor
tile = lambda r, a: pol(r, a)[:2]
add("AR-115", "Motor shaft", "rotor", [cyl(.1715, .204, .006, m=16), cyl(.204, .267, .010, m=16), cyl(.267, .283, .008, m=16), gear((0, 0), .283, .2955, 12, .0065/6, 0)], "carries the magnets; twelve teeth on its end", "runs in the front and rear bearing", "sits in the front bearing, its teeth between the gears", way=[(0, 0, -.14)], mat="steel", made="hardened steel", apart=(0, 0, -.46))
add("AR-116", "Magnet", "rotor", [prism([tile(.01145, 29), tile(.01145, -29), tile(.0218, -29), tile(.0224, -10), tile(.0224, 10), tile(.0218, 29)], "z", .212, .256)], "pulled round by the coils", "glued, and held in by the sleeve", "clings to the shaft by itself", way=[(0, 0, -.14)], around=(6, O, Z), mat="ochre", made="magnet steel", carry="pocket", apart=(.035, 0, -.46))
add("AR-117", "Magnet sleeve", "rotor", [cyl(.211, .257, .0236, .0225)], "keeps the magnets on at full speed", "a tight fit over all six", "a tight fit", way=[(0, 0, -.14)], mat="steel", made="steel, thin", carry="pocket", apart=(0, 0, -.55))
# 7 brake: springs close it, current opens it
add("AR-119", "Rear bearing", "brake", [cyl(.196, .204, .011, .006)], "carries the shaft's other end", "press fit in the rear plate", "sits on the shaft", way=[(0, 0, -.08)], mat="steel", ready="ground balls in a sealed race", carry="pocket", apart=(0, 0, -.50))
rear = add("AR-118", "Rear plate", "brake", [cyl(.193, .204, .0466)]+[rod(pol(.0425, a, .2035), Z, .0105, .0038, m=10) for a in (30, 150, 270)], "rear end of the motor, and the face the brake presses on", "three long bolts into the gear plate", "its three feet sit on the stator", way=[(0, 0, -.08)], cut=[cyl(.196, .21, .011), cyl(.19, .20, .0078)], mat="dark", apart=(0, 0, -.53))
screws("tie", "brake", [pol(.0425, a, .1995) for a in (30, 150, 270)], Z, 6, .075, "clamp rear plate, stator and gear plate together", [rear, core, plate], sunk=True, low=True, way=[(0, 0, -.09)], apart=(0, 0, -.63))
add("AR-120", "Brake hub", "brake", [hexa((0, 0, .1865), Z, .0063, .0140)], "turns with the shaft; the disc slides on its six flats", "flat on the shaft, spring ring", "the flat", way=[(0, 0, -.05)], cut=[cyl(.18, .20, .006)], mat="steel", carry="pocket", apart=(0, 0, -.585))
add("R-12", "Spring ring 12", "brake", [cyl(.1850, .1863, .0095, .0057)], "keeps the hub on the shaft", "springs into its groove", "springs into its groove", way=[(0, 0, -.05)], mat="steel", made="spring steel", carry="pocket", apart=(0, 0, -.605))
add("AR-121", "Brake disc", "brake", [cyl(.1875, .1928, .034)], "squeezed between two iron faces it stops the shaft", "slides on the hub's six flats", "the hub", way=[(0, 0, -.05)], cut=[hexa((0, 0, .18), Z, .02, .0144)], mat="ochre", made="steel with brake lining", carry="pocket", apart=(0, 0, -.62))
add("AR-122", "Brake plate", "brake", [cyl(.1832, .1873, .0445, .0125)], "springs push it on the disc, the coil pulls it off", "slides on the three pot screws", "lies on the disc", way=[(0, 0, -.05)], cut=[rod(pol(.040, a, .17), Z, .03, .0033) for a in (90, 210, 330)], mat="steel", apart=(0, 0, -.65))
add("AR-125", "Brake spring", "brake", [rod(pol(.040, 30, .1737), Z, .0094, .0038, .0026, m=10)], "closes the brake when the power is off", "squeezed between pot and plate", "stands on the brake plate", way=[(0, 0, -.05)], around=(3, O, Z), mat="steel", made="spring steel", carry="pocket", apart=(0, 0, -.68))
add("AR-124", "Brake coil", "brake", [cyl(.1717, .1818, .0325, .0205)], "with current in it the brake lets go", "pressed into the pot", "lies on the brake plate", way=[(0, 0, -.05)], mat="copper", made="copper wire in resin", carry="pocket", apart=(0, 0, -.70))
pot = add("AR-123", "Brake pot", "brake", [cyl(.1675, .1822, .0445)], "iron cup for coil and springs", "three screws into the rear plate", "stands on the springs", way=[(0, 0, -.05)], cut=[cyl(.1715, .19, .033, .020), cyl(.17, .19, .0075)]+[rod(pol(.040, a, .1735), Z, .02, .0042) for a in (30, 150, 270)], mat="dark", apart=(0, 0, -.73))
screws("pot", "brake", [pol(.040, a, .1735) for a in (90, 210, 330)], Z, 6, .025, "draw the pot down against its springs", [pot, rear], sunk=True, apart=(0, 0, -.77))
# 8 motor tube and fixed eye
F6 = range(0, 360, 60)
tube = add("AR-126", "Motor tube", "tube", [cyl(.150, .3335, .050, .047)], "covers motor and gears and carries their pull to the eye", "six screws into the block", "slides on to the block's rim", way=[(0, 0, -.25)], mat="dark", made="steel tube, blackened", apart=(.22, 0, -.40))
screws("tube", "tube", [pol(.050, a, .3285) for a in F6], [neg(pol(1, a)) for a in F6], 6, .012, "hold the tube on the block", [tube, block], low=True)
def eye(z):
    """A ring 16 wide with a round seat 78 across, and the way in for its ball: two notches, cut from the open face (+x)
    to the middle. They lie across the shaft, so the push and pull never run through them."""
    mouth = math.sqrt(.039**2-.008**2)            # 76.3 across at both faces, the ball 77.8: a whole lip at the closed face, two arcs of it at the open one
    way_in = rod((0, 0, z), X, .009, .03905, m=30); deep = way_in.depth
    way_in.depth = lambda p: min(deep(p), .0312-abs(p[2]-z))
    return [rod((-.008, 0, z), X, .016, .045, mouth, m=30)], [ball((0, 0, z), .039), way_in]
def eyeball(z): return [ball((0, 0, z), .0389)], [box(-.05, -.031, -.05, .05, z-.05, z+.05), box(.031, .05, -.05, .05, z-.05, z+.05), rod((-.05, 0, z), X, .10, .020)]
add("AR-127", "End cap", "tube", [cyl(.140, .150, .050), cyl(.150, .1665, .047)], "closes the tube and carries the eye", "thread 94 mm wide into the tube", "its thread", way=[(0, 0, -.12)], cut=[cyl(.13, .17, .012), rod((0, -.0205, .158), Y, .08, .003)], mat="dark", tool="torque wrench", apart=(0, 0, -.83))
ring, way_in = eye(0); add("AR-128", "Fixed eye", "tube", [*ring, cyl(.0435, .140, .014), cyl(.140, .1665, .012)], "holds the motor on the chest's pin", "M24 thread and a cross pin", "its thread", way=[(0, 0, -.12)], cut=[rod((0, -.0205, .158), Y, .08, .003), *way_in], mat="steel", made="steel, forged", apart=(0, 0, -.95))
add("D-06070", "Pin 6×70", "tube", [rod((0, -.020, .158), Y, .070, .003, m=10)], "locks tube, cap and eye at once", "a push fit, level with the tube", "the push fit", mat="yellow", carry="pocket", tool="mallet", way=[(0, .08, 0)], apart=(0, .09, -.86))
tube.cut.append(rod((0, .02, .158), Y, .05, .003))
a, c = eyeball(0); add("AR-129", "Eye ball", "tube", a, "lets the motor lean any way on its pin", "goes in edge first through two notches, then a quarter turn", "the quarter turn", way=[(.08, 0, 0)], cut=c, mat="steel", made="hardened steel", carry="pocket", apart=(.09, 0, -.95))
# 9 travelling nut and rod
nut = add("AR-130", "Travelling nut", "nut", [cyl(.356, .366, .036, .012), cyl(.366, .3995, .018, .012)], "climbs the screw", "wound on to the screw", "the screw's thread", way=[(0, 0, .36)], mat="brass", made="bronze", apart=(0, 0, .42))
slide = add("AR-131", "Slide", "nut", [cyl(.366, .382, .0540, .0181)], "guides the nut in the tube and may not turn", "clamped between nut and rod", "lies on the nut's flange", way=[(0, 0, .36)], cut=[box(-.0054, .0054, -.06, -.0492, .36, .39), cyl(.371, .377, .06, .0508), rod((0, .043, .374), Y, .02, .004)], mat="dark", apart=(0, 0, .47))
add("AR-132", "Slide ring", "nut", [cyl(.3712, .3768, .0547, .0509)], "keeps metal off metal in the tube", "sprung into its groove", "springs into the groove", way=[(0, 0, .36)], cut=[box(-.0054, .0054, -.06, -.045, .36, .39), rod((0, .043, .374), Y, .02, .004)], mat="ivory", made="plastic", carry="pocket", apart=(.10, 0, .47))
add("AR-133", "Switch magnet", "nut", [rod((0, .0432, .374), Y, .0112, .0038, m=12)], "tells the end switches where the rod is", "pressed into the slide's rim", "a tight fit", way=[(0, 0, .36)], mat="red", ready="sealed magnet", made="magnet steel", carry="pocket", apart=(0, .12, .47))
rodp = add("AR-134", "Output rod", "nut", [cyl(.382, .394, .036), cyl(.394, .762, .022)], "pushes and pulls the arm", "four screws into the nut", "stands on the slide", way=[(0, 0, .40)], cut=[cyl(.38, .4015, .0182), cyl(.40, .728, .0145), cyl(.70, .77, .012), rod((0, -.03, .748), Y, .06, .003)], mat="steel", made="steel, hard chrome", apart=(0, 0, .52))
screws("rod", "nut", [pol(.029, a, .394) for a in B45], neg(Z), 8, .035, "clamp rod, slide and nut together", [rodp, slide, nut], way=[(0, 0, .42)], apart=(0, 0, .60))
# 10 guide tube
big = add("AR-135", "Guide tube", "guide", [cyl(.347, .694, .070, .055)], "the slide runs in it; keeps dirt out", "four screws from the block", "stands on the block", way=[(0, 0, .45)], cut=[box(-.0051, .0051, -.0605, -.05, .355, .694), box(-.0065, .0065, .05, .07, .362, .387), box(-.0065, .0065, .05, .07, .652, .677), box(-.0030, .0030, .058, .07, .347, .66), box(-.0032, .0032, .05, .06, .347, .354), box(-.0122, .0122, .0664, .08, .3478, .6902)], mat="dark", made="aluminium, black", apart=(0, 0, .98))
key = add("AR-136", "Guide key", "guide", [box(-.005, .005, -.0605, -.0497, .355, .692)], "lets the nut slide but not turn", "in its groove, two screws from outside", "a snug fit in the groove", way=[(0, 0, .36)], mat="steel", apart=(0, -.16, .98))
screws("key", "guide", [(0, -.0650, z) for z in (.42, .62)], Y, 6, .010, "hold the key", [big, key], sunk=True, low=True, apart=(0, -.10, 1.06))
screws("guide", "guide", [pol(.0625, a, .3335) for a in B45], Z, 8, .025, "hold the guide tube", [block, big], apart=(0, 0, -.10))
# 11 switches and lead
add("AR-137", "End switch", "switch", [box(-.0064, .0064, .0562, .0660, .3625, .3865)], "stops the motor at either end", "clicks into its window", "its two spring lips", way=[(0, .08, 0)], at=[O, (0, 0, .290)], mat="green", ready="sealed contacts", made="plastic, contacts inside", carry="pocket", apart=(0, .16, .98))
add("AR-138", "Switch wire", "switch", [rod((0, .0638, .3875), Z, .264, .0022, m=8), rod((0, .0638, .3505), Z, .0115, .0022, m=8)], "joins both switches to the lead", "laid in its groove, clicks on both switches", "the groove", way=[(0, .08, 0)], mat="rubber", made="copper in rubber", apart=(0, .20, .98))
strip = add("AR-139", "Cover strip", "switch", [box(-.012, .012, .0665, .0720, .348, .690)], "shuts groove and windows", "four screws", "lies in the groove's edges", way=[(0, .08, 0)], mat="dark", made="aluminium, black", apart=(0, .25, .98))
screws("strip", "switch", [(s*.0085, .0690, z) for s in (1, -1) for z in (.41, .63)], neg(Y), 6, .010, "hold the strip", [strip, big], low=True, sunk=True, apart=(0, .30, .98))
add("AR-140", "Motor lead", "switch", [rod((0, .0615, .3335), Z, .0165, .0026, m=8), *kit.pipe([(0, .0615, .3334), (0, .0615, .322), (0, .080, .296), (0, .10, .24)], .0045)], "current and signals from the chest", "clicks on to the wires in the block", "a rubber plug in the block", way=[(0, 0, -.10)], mat="rubber", made="copper in rubber", apart=(0, .16, -.02))
add("AR-141", "Lead plug", "switch", [cyl(.190, .240, .014, c=(0, .10)), cyl(.196, .204, .0165, c=(0, .10))], "goes into the chest's motor plug", "clicks on to the lead's end", "clicks on the lead", way=[(0, 0, -.06)], mat="yellow", ready="sealed contacts", made="plastic, contacts inside", carry="pocket", apart=(0, .16, -.10))
block.cut += [cyl(.32, .35, .0030, c=(0, .0615)), box(-.0028, .0028, .043, .0645, .3462, .352)]
# 12 nose
add("OR-115", "Round seal 115", "nose", [cyl(.6935, .6967, .0580, .0553)], "keeps water out of the guide tube", "squeezed in the nose's groove", "sits in the groove", way=[(0, 0, .12)], mat="rubber", made="rubber", carry="pocket", apart=(0, 0, 1.06))
add("AR-143", "Rod bush", "nose", [cyl(.6945, .717, .0265, .022)], "the rod slides in it", "press fit in the nose", "the press fit", way=[(0, 0, .12)], mat="brass", made="bronze", tool="mallet", carry="pocket", apart=(0, 0, 1.03))
nose = add("AR-142", "Nose", "nose", [cyl(.694, .706, .070), cyl(.706, .738, .038)], "guides the rod where it comes out", "four screws into the guide tube", "sits on the tube's end", way=[(0, 0, .12)], cut=[cyl(.69, .717, .0265), cyl(.71, .7255, .0225), cyl(.725, .74, .029), cyl(.6935, .6968, .0581, .0552), rod((.050, 0, .69), Z, .02, .003)], mat="dark", apart=(0, 0, 1.09))
add("AR-144", "Rod seal", "nose", [cyl(.7255, .7315, .029, .0219)], "keeps grease in", "pressed into the nose, lip inwards", "the press fit", way=[(0, 0, .12)], mat="rubber", made="rubber", carry="pocket", apart=(0, 0, 1.14))
add("AR-145", "Dust ring", "nose", [cyl(.7318, .7378, .029, .0219)], "scrapes dirt off the rod", "pressed in on top of the seal", "the press fit", way=[(0, 0, .12)], mat="leather", made="felt in a brass rim", carry="pocket", apart=(0, 0, 1.17))
screws("nose", "nose", [pol(.0625, a, .706) for a in B45], neg(Z), 8, .025, "hold the nose", [nose, big], apart=(0, 0, 1.17))
add("G-01", "Grease nipple", "nose", [cyl(.7062, .7142, .0045, c=(.050, 0), m=10), cyl(.698, .7062, .003, c=(.050, 0), m=10)], "grease for screw and nut", "M6 thread in the nose", "its thread", way=[(0, 0, .06)], mat="yellow", carry="pocket", apart=(.05, 0, 1.17))
# 13 rod eye
ring, way_in = eye(.820); add("AR-146", "Rod eye", "eye", [*ring, cyl(.762, .7775, .018), cyl(.732, .762, .012)], "holds the motor on the arm bone's pin", "M24 thread and a cross pin", "its thread", way=[(0, 0, .10)], cut=[rod((0, -.0205, .748), Y, .041, .003), *way_in], mat="steel", made="steel, forged", apart=(0, 0, 1.16))
add("D-06040@rod", "Pin 6×40", "eye", [rod((0, -.020, .748), Y, .040, .003, m=10)], "the rod eye can't unscrew", "a push fit across the rod", "the push fit", way=[(0, .07, 0)], mat="yellow", tool="mallet", carry="pocket", apart=(0, .09, 1.14))
a, c = eyeball(.82); add("AR-129@rod", "Eye ball", "eye", a, "lets the arm lean any way on its pin", "goes in edge first through two notches, then a quarter turn", "the quarter turn", way=[(.08, 0, 0)], cut=c, mat="steel", made="hardened steel", carry="pocket", apart=(.09, 0, 1.16))

ROD = {"AR-130", "AR-131", "AR-132", "AR-133", "AR-134", "H-08035@rod", "AR-146", "D-06040@rod", "AR-129@rod"}
G = lambda id, title, control, tell, see, **k: Page(id, title, control, "bench", tell, see, **k)
PAGES = [G("block", "Bearing block", "press", "", "Two bearings go into a steel block, a ring snaps in over them"),
  G("screw", "Lead screw", "wind on", "Fit the bearings first.", "A long bright thread; spin it with a finger, it can't slide"),
  G("twins", "Three twin gears", "push on", "Fit the big gear first.", "Three gears on pins round the big one; turn one and all turn"),
  G("plate", "Gear plate", "bolts", "Fit the twin gears first.", "Gears in an open cage"),
  G("stator", "Stator", "push in", "Fit the gear plate first.", "Six copper coils on six iron teeth"),
  G("rotor", "Rotor", "snap", "Fit the coils first.", "Magnets jump on to the shaft; its small teeth find the three gears", extra=8),
  G("brake", "Brake", "stack", "Fit the rotor first.", "Before: a flick of the shaft runs the screw. After: nothing turns, the springs hold it", extra=8),
  G("tube", "Motor tube and fixed eye", "screw in", "Fit the brake first.", "The motor disappears into a black tube; the eye's ball goes in with a quarter turn"),
  G("nut", "Travelling nut and rod", "wind down", "Fit the motor tube first.", "The bronze nut climbs down the thread, the bright rod on it", extra=8),
  G("guide", "Guide tube", "slide over", "Fit the output rod first.", "The key finds its slot in the slide; four screws from below"),
  G("switch", "End switches and lead", "click in", "Fit the guide tube first.", "Two green windows, a strip over them, a lead with a yellow plug"),
  G("nose", "Nose and seals", "seal", "Fit the cover strip first.", "The rod comes out through a black nose"),
  G("eye", "Rod eye, and a first run", "run", "Fit the nose first.", "On the bench plug the rod runs out 0.29 and back; pull the plug half way and it stands still", extra=30)]
FITS = [("AR-101", "R-52", "the ring stands in its groove"), ("AR-108", "AR-105", "teeth"), ("AR-108", "AR-115", "teeth"), ("OR-115", "AR-142", "squeezed"), ("OR-115", "AR-135", "squeezed"), ("AR-114", "AR-140", "contacts"), ("AR-138", "AR-140", "contacts"), ("AR-138", "AR-114", "contacts"), ("AR-138", "AR-137", "contacts"), ("AR-134", "AR-144", "lip"), ("AR-134", "AR-145", "lip")]
# The nominal 290 mm stroke has setting travel inside each 24 mm switch
# window. Check those two physical extremes as well as the working stroke.
IN_STOP, OUT_STOP = -.0025, .2905
SUB = Sub("motor", "Shoulder motor", (101, 149), (-.075, .075, -.075, .12, -.046, .867), PAGES, P, fits=FITS, moves=[("switch to switch", ROD, lambda t: (0, 0, IN_STOP+(OUT_STOP-IN_STOP)*t))], view=(28, 8), units=3, down={"bench": (0, 0, 1)})

def tilt(d, w, tw, p):
    """A point of the arm (its own axes, ball's centre at 0) after leaning d degrees toward w and twisting tw."""
    q = kit._mv(turned(O, Z, -tw)[0], p); a = math.radians(w); return kit._mv(turned(O, (math.sin(a), -math.cos(a), 0), d)[0], q)
def seat(g, d=0, w=0, tw=0, drop=0):
    """Where motor g (0..2) stands, in the chest's axes: turn, shift, run-out; and how far its two balls lean from square on their pins, in degrees."""
    ga = 100+80*g; A = pol(.46, ga, -.64-drop); B = tilt(d, w, tw, pol(.34, ga+45, -1.50)); n = math.dist(A, B); v = tuple((b-a)/n for a, b in zip(A, B))
    # Both eyes rotate together. Project both pin axes across the shaft,
    # choosing the nearer of the two equivalent directions of the rod pin.
    # The rod fork has less room than the chest fork. Splitting the angle
    # exactly in half clips AR-160 at the forward limit of the rear motor.
    pin = tilt(d, w, tw, pol(1, ga+45+90))
    x = kit._unit(tuple(a-kit._dot(Y, v)*b for a, b in zip(Y, v)))
    y = kit._cross(v, x)
    if kit._dot(pin, x) < 0:
        pin = neg(pin)
    angle = math.degrees(math.atan2(kit._dot(pin, y), kit._dot(pin, x)))
    R = kit._mm(tuple(zip(x, y, v)), turned(O, Z, .53*angle)[0])
    return R, A, n-.82, math.degrees(math.asin(abs(kit._dot(Y, v)))), math.degrees(math.asin(abs(kit._dot(pin, v))))
def placed(keys, R, A, out): return [kit.Placed(q.piece, tuple(a+b for a, b in zip(kit._mv(R, tuple(q.off[i]+(out if i == 2 and q.key in ROD else 0) for i in range(3))), A)), kit._mm(R, q.rot), q.key) for p in P if p.pn in keys for q in p.placed]
OUTSIDE = {"AR-126", "AR-127", "AR-128", "AR-101", "AR-135", "AR-139", "AR-140", "AR-141", "AR-142", "AR-134", "AR-146", "H-08025@guide", "H-08025@nose"}
# the shoulder ball's range (direction.md): from the delivered 15 degrees up to 15 further out, 10 forward or back, never toward the chest, 15 in all, twisted 5
POSES = [(math.hypot(o, f), math.degrees(math.atan2(f, o)), t) for o in (0, 5, 10, 15) for f in (-10, -5, 0, 5, 10) for t in (-5, 0, 5) if math.hypot(o, f) <= 15]
# Additional extrema missed by the 5-degree grid. On the forward edge the
# forward component is 10 degrees. On the outward arc the full lean is 15.
POSES += [(10/math.sin(math.radians(71.7)), 71.7, 5), (15, -14.8, -5),
          (15, -41.8, -5), (15, 41.8, -5)]
def ball_seats(g, pose, R, A, out):
    """Two centres and bore axes. The swivel balls stay coaxial with the
    pins while the two eye housings follow the actuator body's rotation."""
    shaft = kit._mv(R, Z)
    rod = tuple(a+(.82+out)*d for a, d in zip(A, shaft))
    return ((A, Y), (rod, tilt(*pose, pol(1, 235+80*g))))


def pin_clearance(g, pose):
    """Minimum radial room for either 40 mm pin through its tilted eye.
    The projected cylinder has a major radius of 20/cos mm and its centre
    walks 8*tan mm at either face of the 16 mm thick eye."""
    R, A, out, *_ = seat(g, *pose)
    axis = kit._mv(R, X)
    room = []
    for _, pin in ball_seats(g, pose, R, A, out):
        cosine = abs(kit._dot(axis, pin))
        sine = math.sqrt(max(0, 1-cosine**2))
        room.append(.039-(.020+.008*sine)/cosine)
    return min(room)


DELIVERY_DROP = .020


def delivery(g, drop=DELIVERY_DROP):
    """Park the eye directly below its fork during the 1.13 m socket entry.
    The upper ball faces the pin. The lower ball stays on its own pin."""
    R, A, out, *_ = seat(g, drop=drop)
    assert IN_STOP <= out <= OUT_STOP
    pieces = placed(OUTSIDE, R, A, out)
    ball = next(p for p in P if p.pn == "AR-129")
    for position, axis in ball_seats(g, (0, 0, 0), R, A, out):
        axes = tuple(zip(axis, kit._cross(Z, axis), Z))
        pieces.append(kit.Placed(ball, position, axes))
    return pieces


def mounts(so, W, origin, bone):
    """Measure the actual pins through both swivel balls, not a proxy fork."""
    top = [q for p in so.P if p.pn.startswith("CH-837@") for q in p.placed]
    bottom = [q for p in bone.P if p.pn == "AR-163" for q in p.placed]
    assert len(top) == len(bottom) == 3
    hits = set()
    for g in range(3):
        balls = delivery(g, drop=0)[-2:]
        for index, (ball, pins) in enumerate(zip(balls, (top, bottom))):
            for depth in (-.030, 0., .030):
                for angle in range(0, 360, 45):
                    def probe(r):
                        y, z, _ = pol(r, angle)
                        pt = ball.put((depth, y, z))
                        at = pt if index else tuple(a+b for a,b in zip(kit._mv(W, pt), origin))
                        return max(pin.depth(at) for pin in pins), ball.depth(pt)
                    inside, bore = probe(.0199)
                    outside, metal = probe(.0201)
                    if min(inside, -bore, -outside, metal) <= 0:
                        hits.add((g, "upper" if index == 0 else "lower"))
    print("FAIL" if hits else "ok  ", "six 40 mm pin seats in both sets of swivel balls", sorted(hits))
    return sorted(hits)


def approach():
    """Check the three actuator assemblies in transit, then lift all three
    eyes through the final 20 mm on the rod ends. No chest pins until seated."""
    import bone, ring
    so, W, origin = bone.chest()
    present = [q for part in bone.receivers(so) if part.page != "pins" and part.pn != "CH-825"
               for q in part.placed]
    frame = [q for part in [*bone.P, *ring.P] if part.pn not in bone.PINS
             for q in part.placed]
    # The A5 toes take up 10 mm below the lugs. Their raised stops bear
    # against the outer ends of the lugs and must clear the bone on entry.
    hits = set()
    for sign in (-1, 1):
        lo, hi = sorted((sign*.24, sign*.72))
        frame.append(kit._Wall(box(.115, .150, lo, hi, -.93, -.835), "crane toe sweep"))
        inner, outer = sorted((sign*.33, sign*.72))
        stop = kit._Wall(box(.115, .150, inner, outer, -.87, -.835), "toe stop")
        for part in bone.P:
            for q in part.placed:
                if kit.meet(q, stop, budget=1500):
                    hits.add((sign, q.key, stop.key, 0))
    for index in range(10, -1, -1):
        drop = DELIVERY_DROP*index/10
        others = []
        for g in range(3):
            group = delivery(g, drop)
            for q in group:
                for b in frame+others:
                    if kit.meet(q, b, budget=500):
                        hits.add((g, q.key, b.key, round(drop, 4)))
                m = q.moved((W, origin))
                stations = range(96) if index == 10 else [0]
                for i in stations:
                    offset = so.D(1.13*i/95)
                    for b in present:
                        if kit.meet(m, b, offset, 500):
                            hits.add((g, q.key, b.key, round(drop, 4)))
            others.extend(group)
    print("FAIL" if hits else "ok  ", "motor entry, crane toes, drive and final eye extension", sorted(hits)[:12])
    return sorted(hits)+mounts(so, W, origin, bone)


def check_eyes(pieces=None):
    """Each ball goes in edge first through its two notches, turns, and can't come out. On the solids, to 0.05 mm."""
    pieces = P if pieces is None else pieces; fine = .00005
    for ring, pn, z in (("AR-128", "AR-129", 0), ("AR-146", "AR-129@rod", .820)):
        hold, core = (next(q for p in pieces if p.pn == n for q in p.placed) for n in (ring, pn))
        # The ring's inner skin, just inside the metal: every 2 degrees round and 1 mm across.
        skin = []
        for i in range(180):
            c, d = math.cos(math.radians(2*i)), math.sin(math.radians(2*i))
            for x in [-.0079]+[k/1000 for k in range(-7, 8)]+[.0079]:
                at = next((v for v in (.0378+k*.00001 for k in range(200)) if hold.depth((x, v*c, z+v*d)) > 0), None)
                if at is None: raise ValueError(f"{ring} has no seat at {2*i} degrees")
                skin.append((x, at*c, at*d))
        def bite(turn, shift=0):
            """How deep the ring cuts the ball, turned about the line through the notches and shifted out of the open face."""
            R = turned(O, Y, -turn)[0]
            return max(core.depth(tuple(a+b for a, b in zip(kit._mv(R, (x-shift, y, w)), (0, 0, z)))) for x, y, w in skin)
        if any(abs(math.hypot(*p)-.039) > .0001 for p in skin if p[0] < -.0005): raise ValueError(f"The notches of {ring} go past its middle, into the closed face")
        lip = [.0389-math.hypot(y, w) for x, y, w in skin if x == -.0079]; arcs = 2*sum(math.hypot(y, w) < .0389 for x, y, w in skin if x == .0079)
        if min(lip) < .0005 or arcs < 120: raise ValueError(f"The lip of {ring} is {min(lip)*1000:.2f} mm at the closed face and covers {arcs} degrees of the open one")
        if bite(0, .010) < .0005: raise ValueError(f"The ball falls straight out of {ring}")
        if max(bite(90, -.001*k) for k in range(1, 11)) < .0005: raise ValueError(f"The ball goes out through the back of {ring}")
        for k in range(81):
            if bite(90, .001*k) > fine: raise ValueError(f"The ball jams {k} mm before its seat in {ring}: {bite(90, .001*k)*1000:.2f} mm")
        for t in range(0, 91, 3):
            if bite(t) > fine: raise ValueError(f"The ball jams in {ring} after turning {90-t} degrees")
        for x in (-.007, .007):
            if min(hold.depth((x, 0, z+k*.0386)) for k in (-1, 1)) < 0: raise ValueError(f"The notches of {ring} lie in the line of the push")
        for lean in range(0, 33, 4):              # the furthest lean on a pin is 32.0 degrees
            for way in range(0, 360, 30):
                R = turned(O, (0, math.cos(math.radians(way)), math.sin(math.radians(way))), lean)[0]
                # Just inside the round seat there must be ball everywhere, right to both edges.
                if min(core.depth(tuple(a+.99*b for a, b in zip((0, 0, z), kit._mv(R, p)))) for p in skin if math.hypot(*p) < .03902) < 0:
                    raise ValueError(f"The ball leaves its seat in {ring} at {lean} degrees")
    print(f"  Both eyes: ball in edge first through two notches 0.88 deep, quarter turn, then held by {min(lip)*1000:.2f} all round at the closed face and on two arcs of {arcs//2} degrees at the open one; 32 degrees of lean stay on the seat.")
def more():
    import bone, ring
    bad = approach()
    def say(name, hits): print(f"{'FAIL' if hits else 'ok  '} {name}"+(f" ({len(hits)}): "+", ".join(sorted(hits)[:10]) if hits else "")); bad.extend(hits)
    ok = [p for p in POSES if all(IN_STOP <= seat(g, *p)[2] <= OUT_STOP for g in range(3))]
    say(f"{len(ok)} of {len(POSES)} leans within switch travel", {str(p) for p in POSES if p not in ok})
    runs = [seat(g, *p) for p in POSES for g in range(3)]
    print(f"pin centres {.82+min(r[2] for r in runs):.6f} to {.82+max(r[2] for r in runs):.6f} m")
    print(f"shaft to square on the chest pin up to {max(r[3] for r in runs):.1f} deg, on the bone pin up to {max(r[4] for r in runs):.1f}")
    clear = {(g, pose): pin_clearance(g, pose) for g in range(3) for pose in POSES}
    say(f"both pins clear the tilted eyes by at least {min(clear.values())*1000:.2f} mm",
        {str(key) for key, room in clear.items() if room <= 0})
    # The centre of the travelling magnet must still cross each active window.
    switches = next(p for p in P if p.pn == "AR-137").placed
    magnet = next(p for p in P if p.pn == "AR-133").placed[0]
    mid = (magnet.lo[2]+magnet.hi[2])/2
    say("magnet reaches both switches", {f"{mid+stop:.5f} m" for switch, stop in zip(switches, (IN_STOP, OUT_STOP), strict=True)
                                         if not switch.lo[2] < mid+stop < switch.hi[2]})
    hit = set()
    for p in ok:
        S = [placed(OUTSIDE, *seat(g, *p)[:3]) for g in range(3)]
        for i, j in ((0, 1), (1, 2), (0, 2)): hit |= {f"{a.key}/{i} into {b.key}/{j}" for a in S[i] for b in S[j] if kit.meet(a, b, budget=150)}
    say("motors clear each other", hit)
    B = [q for part in [*bone.P, *ring.P] if part.pn not in bone.PINS
         for q in part.placed if q.lo[2] < -.45]
    hit = {}
    for p in ok:
        BK = tuple(tilt(*p, e) for e in (X, Y, Z))         # from the chest's axes back to the arm's
        for g in range(3):
            R, A, out, *_ = seat(g, *p)
            for m in placed(OUTSIDE, kit._mm(BK, R), kit._mv(BK, A), out):
                for b in B:
                    if kit.meet(m, b, budget=1200 if m.key == "AR-146" else 150): hit.setdefault(f"{m.key}/{g} into {b.key}", []).append(p)
    say("motors clear the bone, roll ring and drive", {f"{k} in {len(v)} leans, first {v[0]}" for k, v in hit.items()})
    so, W, o = bone.chest()
    skip = set().union(so.of("pins"), so.of("ringhalf", "ringkeys", "ringlip"), so.of("hang"), {"CH-825"})-{"OR-754"}; C = [q for p in so.P for q in p.placed if q.key not in skip]; hit = set()
    for p in ok:
        for g in range(3):
            R, A, out, *_ = seat(g, *p)
            for m in placed(OUTSIDE, kit._mm(W, R), tuple(a+b for a, b in zip(kit._mv(W, A), o)), out): hit |= {f"{m.key}/{g} into {c.key} at {p}" for c in C if kit.meet(m, c, budget=1200 if m.key == "AR-128" else 150)}
    say("motors clear the chest's C-bridge and ring", hit); return bad
def numbers():
    lead, ratio = .010, 7; kw, rpm = 1.2, 3000; T = kw*1000/(rpm*2*math.pi/60)*ratio; eff = .35; F = T*2*math.pi*eff/lead
    print(f"gears {ratio}:1; motor {rpm} a minute: rod {rpm/ratio/60*lead*1000:.0f} mm/s, whole stroke {.29/(rpm/ratio/60*lead):.1f} s; push at {eff:.0%} efficiency {F/1000:.1f} kN; stress in the screw's core {F/(math.pi*.0095**2)/1e6:.0f} MPa; thread climbs {math.degrees(math.atan(lead/(math.pi*.022))):.1f} deg")
def pictures():
    """Apart in two stages, so every name can be read: the drive on its block, then what goes over and on to it."""
    from PIL import Image
    first = {"block", "screw", "twins", "plate", "stator", "rotor", "brake"}; f = os.path.join(kit.HERE, "motor-apart.jpg"); ims = []
    for t, on in (("Shoulder motor 1: block, screw, gears, motor, brake", lambda p: p.page in first), ("Shoulder motor 2: tubes, nut and rod, switches, nose, eyes", lambda p: p.page not in first)):
        kit.draw(SUB, f, only={p.pn for p in P if on(p)}, title=t, size=(1536, 1150)); ims.append(Image.open(f).copy())
    out = Image.new("RGB", (1536, 2300)); [out.paste(i, (0, 1150*k)) for k, i in enumerate(ims)]; out.save(f, quality=85)
if __name__ == "__main__":
    if "more" in sys.argv: sys.exit(bool(more()))
    if "numbers" in sys.argv: sys.exit(numbers())
    if not kit.ONLY: check_eyes()
    try: kit.main(SUB)
    finally: "draw" in sys.argv and pictures()
