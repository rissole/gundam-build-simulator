"""The two foot pedals on one floor plate, each with its own spring and air damper under the heel plate. See pedals.md."""
import math, os, sys
import kit
from kit import Page, Piece, Sub, bar, box, prism, rod
from sticks import Turned, drilled
CY, CZ = .52, 12.67                                           # sizes below are millimetres: x from the middle, y forward from the pilot's edge of the plate, z up from the floor
at = lambda x, y, z: (x/1000, CY+y/1000, CZ+z/1000)
def B(x0, x1, y0, y1, z0, z1): a, b = at(x0, y0, z0), at(x1, y1, z1); return box(a[0], b[0], a[1], b[1], a[2], b[2])
def R(x, y, z, n, r, r0=0, d=(1, 0, 0), r2=None): return rod(at(x, y, z), d, n/1000, r/1000, r0/1000, None if r2 is None else r2/1000)
def line(pts, r): return [R(*p, math.dist(p, q), r, d=[b-a for a, b in zip(p, q)]) for p, q in zip(pts, pts[1:])]
def screw(x, y, z, d, n, m): return [R(x, y, z, n, m/2, d=d), R(*(a-m*b for a, b in zip((x, y, z), d)), m, .75*m, d=d)]
IN, FWD, UP, DN = (-1, 0, 0), (0, 1, 0), (0, 0, 1), (0, 0, -1)
P = []
def add(pn, *a, twin=False, spots=((0, 0, 0),), way=(), apart=None, **k):
    mm = lambda v: tuple(c/1000 for c in v)
    P.append(Piece(pn, *a, way=[mm(w) for w in way], at=[mm(s) for s in spots], mirror="x" if twin else "", apart=mm(apart) if apart else None, **{"carry": "pocket", **k})); return P[-1]
PY, PZ, LEAN, PUSH = 262, 75, math.radians(8), 12             # pivot line, how far a pedal leans forward at rest, how far it is pushed
C, S = math.cos(LEAN), math.sin(LEAN); on = lambda x, r, t: at(x, PY+r*S+t*C, PZ+r*C-t*S)      # r up the pedal, t forward of its middle
X, AXZ, PIN = 160, 28, 267                                    # each pedal's middle, height of its damper, its front pin
STROKE = PIN-PY-(PIN-PY)*math.cos(math.radians(PUSH))+(PZ-AXZ)*math.sin(math.radians(PUSH))
SENSE = (PY-54*math.cos(math.radians(35)), PZ-54*math.sin(math.radians(35)))
FLOOR = [(s*250, y) for s in (1, -1) for y in (60, 320)]
def flatted(x, n, r, h): s = R(x, PY, PZ, n, r); d = s.depth; s.depth = lambda p: min(d(p), h/1000-abs(p[2]-CZ-PZ/1000)); return s
# --- one damper, from the inside out (its twin beside it) ---
D = dict(twin=True)
add("CH-790", "Piston rod", "piston", [R(X, 142, AXZ, 98, 4, d=FWD), R(X, 128, AXZ, 14, 3, d=FWD)], "Carries the pedal's push into the cylinder", "The piston on its thin end, the fork on the other", "In your hand", carry="hand", mat="steel", apart=(0, 60, 120), **D)
add("CH-791", "Piston", "piston", [R(X, 130, AXZ, 11.8, 9.9, d=FWD)], "Pushes air through a small hole: slow and soft", "Thread on the rod's end", "Thread", way=[(0, -40, 0)], mat="brass", made="brass", cut=[R(X, 129, AXZ, 14, 3, d=FWD), R(X, 134.8, AXZ, 2.6, 11, 8.2, d=FWD)], apart=(0, 20, 120), **D)
add("OR-020", "Seal ring 20", "piston", [R(X, 135, AXZ, 2.2, 10.2, 8.2, d=FWD)], "Keeps the air in front of the piston", "Rolled into the piston's groove", "In its groove", way=[(0, -40, 0)], mat="rubber", made="rubber", apart=(0, -10, 120), **D)
add("OR-008", "Seal ring 8", "gland", [R(X, 165, AXZ, 2.2, 6.2, 4, d=FWD)], "Seals the sliding rod", "Rolled into the gland", "In its groove", way=[(0, 60, 0)], mat="rubber", made="rubber", apart=(0, 100, 120), **D)
add("CH-792", "Gland", "gland", [R(X, 160, AXZ, 18, 9.9, d=FWD), R(X, 178, AXZ, 6, 13, d=FWD)], "Guides the rod and closes the cylinder", "Thread in the cylinder", "Slid on the rod", way=[(0, 80, 0)], mat="brass", made="brass", cut=[R(X, 159, AXZ, 26, 4.1, d=FWD), R(X, 164.8, AXZ, 2.6, 6.2, d=FWD)], apart=(0, 115, 120), **D)
add("CH-789", "Cylinder", "cylinder", [R(X, 58, AXZ, 120, 13, d=FWD), R(X, 100, AXZ, 6, 17, d=FWD), B(X-6, X+6, 34, 60, 18, 38), R(X, 66, 30, 12, 6, d=UP)], "The air is trapped in here", "The gland screws into it; a pin through its tail", "Held in your hand", way=[(0, -150, 0)], carry="hand", mat="steel",
    cut=[R(X, 72, AXZ, 107, 10, d=FWD), R(X-10, 45, AXZ, 20, 4.05), R(X, 66, 31, 13, 3, d=UP)], apart=(0, -90, 120), **D)
add("CH-795", "Air screw", "cylinder", [R(X, 66, 32, 10, 3, d=UP), R(X, 66, 42, 8, 6, d=UP)], "Lets the air out faster or slower: turn it by hand", "Thread in the cylinder's tail", "Thread", way=[(0, 0, 40)], mat="yellow", apart=(0, -90, 165), **D)
add("CH-793", "Pedal spring", "spring", [R(X, 106, AXZ, 110, 17, 14, d=FWD)], "Pushes the pedal back up", "Squeezed between cylinder and fork", "Slid over the cylinder", way=[(0, 150, 0)], mat="ochre", made="spring steel", apart=(0, 120, 60), **D)
add("N-08", "Nut", "spring", [R(X, 209.5, AXZ, 6.5, 7.5, 4.1, d=FWD)], "Locks the fork, and so the pedal's angle", "Thread on the rod", "Thread", way=[(0, 80, 0)], tool="torque wrench", mat="yellow", apart=(0, 145, 60), **D)
add("CH-794", "Fork", "spring", [R(X, 216, AXZ, 6, 17, d=FWD), B(X-11, X+11, 221, 243, 18, 38), B(X-11, X-6.5, 243, 277, 18, 38), B(X+6.5, X+11, 243, 277, 18, 38)], "Joins the damper to the pedal; screw it in or out to set the pedal's angle", "Thread on the rod, locked by the nut", "Thread, against the spring", way=[(0, 80, 0)], carry="hand", mat="steel", cut=[R(X, 215, AXZ, 27, 4, d=FWD), R(X-12, PIN, AXZ, 24, 4)], apart=(0, 175, 60), **D)
# --- the frame ---
BUF = [(195, 232), (195, 292)]
LUG = [B(X+a, X+b, 35, 55, 9, 41) for a, b in ((-12, -7), (7, 12))]
add("CH-781", "Floor plate", "buffers", [B(-285, 285, 0, 345, 0, 10), *LUG, *[B(-X+a, -X+b, 35, 55, 9, 41) for a, b in ((-12, -7), (7, 12))]], "Carries everything; its ears hold the dampers", "Four screws into the cockpit's floor", "Lies on the bench", carry="hand", mat="cockpit", made="aluminium", apart=(0, 0, -110),
    cut=[R(x, y, -1, 12, 5.3, d=UP) for x, y in FLOOR]+[R(s*x, y, -1, 12, 4, d=UP) for s in (1, -1) for x, y in BUF+[(30, 205), (262, 248), (262, 276)]]+[R(s*X-13, 45, AXZ, 26, 4) for s in (1, -1)])
add("CH-782", "Buffer", "buffers", [R(*BUF[0], 0.5, 10, 4, d=UP), R(*BUF[0], 10, 41, 7, d=UP), R(*BUF[0], 50, 12, 9, d=UP)], "Rubber stop: the rear one for the pedal at rest, the front one for full push", "Thread in the floor plate", "Thread", spots=[(0, 0, 0), (0, 60, 0)], way=[(0, 0, 90)], mat="rubber", made="steel post with a rubber head", apart=(0, 0, 10), **D)
add("CH-783", "Centre bracket", "brackets", [B(-70, 70, 165, 290, 10, 20)]+[b for s in (1, -1) for b in (B(*sorted((s*62, s*70)), 165, 290, 20, 92), B(*sorted((s*62, s*70)), 240, 290, 91, 105), B(*sorted((s*38, s*62.5)), 168, 188, 82, 95))], "Holds the shaft's middle, both sensors and the heel plate", "Two screws into the floor plate", "Stands on the plate", way=[(0, 0, 120)], carry="hand", mat="cockpit", made="aluminium", apart=(0, 0, 40),
    cut=[R(s*30, 205, 9, 12, 4.1, d=UP) for s in (1, -1)]+[R(-71, PY, PZ, 142, 10.05)]+[R(-71, SENSE[0], SENSE[1]+q, 142, 3) for q in (24, -24)]+[R(s*50, 178, 81, 15, 3, d=UP) for s in (1, -1)])
add("CH-784", "Side bracket", "brackets", [B(238, 248, 234, 290, 10, 105), B(247, 275, 234, 290, 10, 20)], "Holds an end of the shaft; same part both sides", "Two screws into the floor plate", "Stands on the plate", way=[(0, 0, 120)], carry="hand", mat="cockpit", made="aluminium", cut=[R(237, PY, PZ, 12, 10.05)]+[R(262, y, 9, 12, 4.1, d=UP) for y in (248, 276)], apart=(70, 0, 20), **D)
add("H-08020", "Screw", "brackets", screw(262, 248, 20, DN, 20, 8), "Holds a bracket", "Thread in the floor plate", "Thread", spots=[(0, 0, 0), (0, 28, 0), (-232, -43, 0)], way=[(0, 0, 60)], tool="torque wrench", mat="yellow", apart=(70, 0, 90), **D)
# --- pedals ---
ST = [(x, r) for x in (125, 195) for r in (60, 220)]
add("CH-786", "Pedal", "bushes", [bar(on(X, 8, 0), on(X, 250, 0), .108, .010, up=(0, 1, 0)), R(105, PY, PZ, 110, 18), flatted(84, 152, 15, 13), B(154, 166, 256, 278, 17, 75)]+[b for a, c in ((110, 146), (174, 210)) for b in (B(a, c, PY, 302, 68, 80), B(a, c, 222, PY, 62, 78))], "Your foot pushes it 12 degrees forward", "Turns on the cross shaft", "Lies on the bench", carry="hand", mat="dark", made="cast aluminium", apart=(40, 0, 330),
    cut=[R(83, PY, PZ, 154, 10.3), R(83, PY, PZ, 23, 12.5), R(214, PY, PZ, 23, 12.5), R(150, PIN, AXZ, 20, 4.05)]+[rod(on(x, r, -8), (0, C, -S), .02, .004) for x, r in ST], **D)
add("CH-787", "Bush", "bushes", [R(84.5, PY, PZ, 21, 12.5, 10)], "The pedal turns on it without squeaking", "Pressed into the pedal's hub", "Tight in the hub", tool="mallet", mat="brass", made="bronze", apart=(-15, 0, 330), **D)
add("CH-787@2", "Bush", "bushes", [R(214.5, PY, PZ, 21, 12.5, 10)], "The pedal turns on it without squeaking", "Pressed into the pedal's hub", "Tight in the hub", tool="mallet", mat="brass", made="bronze", apart=(95, 0, 330), label=False, **D)
FAN = [math.radians(a) for a in range(-53, -28, 4)]
add("CH-788", "Pedal sector", "sectors", [prism([at(0, y, z)[1:] for y, z in [(PY, PZ-15), *[(PY-46*math.cos(a), PZ+46*math.sin(a)) for a in FAN], (PY-13, PZ+8)]], "x", .084, .094), R(84, PY, PZ, 10, 19)], "Its teeth turn the sensor's small gear", "Pressed on the two flats of the pedal's hub", "Tight on the flats", tool="mallet", mat="brass", made="bronze", cut=[flatted(83, 12, 15, 13)], apart=(-45, 0, 330), **D)
add("CH-785", "Cross shaft", "shaft", [R(-253, PY, PZ, 506, 10)], "Both pedals turn on it", "A spring ring at each end", "In the brackets", way=[(540, 0, 0)], carry="hand", mat="steel", cut=[R(s*249-.8, PY, PZ, 1.6, 11, 9.3) for s in (1, -1)], apart=(0, 0, 215))
add("R-20", "Spring ring", "shaft", [R(248.3, PY, PZ, 1.4, 13, 9.3)], "Keeps the shaft from sliding out", "Snaps into the shaft's groove", "Snaps", way=[(40, 0, 0)], mat="yellow", made="spring steel", apart=(35, 0, 215), **D)
add("D-08030", "Pin", "dampers", [R(X-15, PIN, AXZ, 30, 4)], "Joins a damper to pedal or floor plate", "Tight in the fork or the ears, free in the middle", "Tight in its hole", way=[(-46, 0, 0)], tool="mallet", mat="yellow", apart=(0, 60, 0), **D)
add("D-08030@tail", "Pin", "dampers", [R(X-15, 45, AXZ, 30, 4)], "Joins a damper to the floor plate", "Tight in the ears, free in the middle", "Tight in its hole", way=[(-60, 0, 0)], tool="mallet", mat="yellow", apart=(0, -100, 20), label=False, **D)
SY, SZ = SENSE
add("CH-771", "Angle sensor", "sensors", [B(70, 82, SY-19, SY+19, SZ-17, SZ+17), B(70, 76, SY-8, SY+8, SZ-31, SZ+31), R(82, SY, SZ, 2.5, 4), R(84, SY, SZ, 10, 8)], "Tells the robot how far the pedal is pushed; the same sensor as in the sticks", "Two screws into the centre bracket", "Held flat by hand", way=[(0, -60, 70), (0, -60, 0)], mat="green", made="sealed sensor with a small gear", ready="A sealed sensor, 62 mm", cut=[R(69, SY, SZ+q, 8, 3.1) for q in (24, -24)], apart=(45, -170, 60), **D)
add("H-06016", "Screw", "sensors", screw(76, SY, SZ+24, IN, 16, 6), "Holds a sensor", "Thread in the bracket", "Thread", spots=[(0, 0, 0), (0, 0, -48)], way=[(20, -60, 0), (20, 0, 0)], tool="torque wrench", mat="yellow", apart=(75, -170, 60), **D)
add("CH-798", "Pedal lead", "lead", [b for s in (1, -1) for b in (B(*sorted((s*71, s*81)), SY-29, SY-19, SZ-7, SZ+7), *line([(s*76, SY-28, SZ), (s*76, 150, 26), (0, 100, 26)], 3))]+line([(0, 100, 26), (0, 48, 26)], 4)+[R(0, 22, 26, 28, 11, d=FWD)], "Joins both sensors to the cockpit's floor", "Three plugs", "Its plugs click", way=[(0, -60, 0)], mat="copper", made="three plugs and copper in rubber", apart=(0, -300, -90))
add("CH-796", "Tread", "treads", [bar(on(X, 32, -8), on(X, 250, -8), .112, .006, up=(0, 1, 0))]+[rod(on(x, r, -6), (0, C, -S), .012, .004) for x, r in ST], "Grip for your boot", "Four rubber studs pop through the pedal", "Its studs", way=[(0, -60, 8)], mat="rubber", made="ribbed rubber", apart=(40, -190, 430), **D)
# --- in the cockpit ---
add("W-10", "Washer", "floor", [R(250, 60, 10, 2, 10, 5.2, d=UP)], "Spreads the screw's load", "Under the screw's head", "On the screw", spots=[(0, 0, 0), (0, 260, 0)], way=[(0, 0, 80)], mat="steel", apart=(60, -20, -40), **D)
add("H-10030", "Screw", "floor", screw(250, 60, 12, DN, 30, 10), "Holds the pedals on the floor", "Thread in the cockpit's floor", "Thread", spots=[(0, 0, 0), (0, 260, 0)], way=[(0, 0, 80)], tool="torque wrench", mat="yellow", apart=(60, -20, 0), **D)
add("CH-797", "Heel plate", "heel", [B(-285, 285, 2, 238, 95, 98), B(-285, -20, 2, 5, 10, 95), B(20, 285, 2, 5, 10, 95), B(-20, 20, 2, 5, 42, 95), B(282, 285, 2, 230, 10, 95), B(-285, -282, 2, 230, 10, 95)], "Your heels rest on it; it hides springs, dampers and sensors", "Two screws into the centre bracket", "Stands on the floor plate", way=[(0, 0, 150)], carry="hand", mat="ivory", made="ribbed aluminium", cut=[R(s*50, 178, 94, 6, 3.2, d=UP) for s in (1, -1)]+[B(*sorted((s*237, s*249)), 234, 239, 94, 99) for s in (1, -1)], apart=(0, -560, -230))
add("H-06016@heel", "Screw", "heel", screw(50, 178, 98, DN, 16, 6), "Holds the heel plate", "Thread in the centre bracket", "Thread", way=[(0, 0, 50)], tool="torque wrench", mat="yellow", label=False, apart=(0, -560, -170), **D)

W, T, H = "torque wrench", "bench", "floor"
PAGES = [
 Page("piston", "Pistons", "screw together, by hand", T, "Screw a piston on each piston rod first.", "A brass disc with a black ring on a thin rod", waits=[]),
 Page("gland", "Glands", "slide on", T, "Slide a gland on each piston rod first.", "The seal grips the rod a little"),
 Page("cylinder", "Cylinders", "push in, screw in", T, "Screw both cylinders shut first.", "The rod goes in with a sigh of air"),
 Page("puff", "First puff", "push", T, "Push a piston rod in once first.", "Air hisses at the yellow screw. Screw it in: the rod turns slow", kind="test", extra=12),
 Page("spring", "Springs and forks", "squeeze, wind on", T, "Fit both pedal springs, nuts and forks first.", "Push the fork: it comes back by itself, slowly", extra=6),
 Page("buffers", "Buffers", "screw in, by hand", T, "Screw the four buffers into the floor plate first.", "Two pairs of rubber heads", waits=[]),
 Page("brackets", "Brackets", W, T, "Screw the three brackets to the floor plate first.", "Three holes in one line"),
 Page("bushes", "Pedals", "mallet", T, "Tap two bushes into each pedal first.", "Bronze rings flush in the hub", waits=[]),
 Page("sectors", "Pedal sectors", "press on", T, "Press a pedal sector on each pedal first.", "Press it on one end or the other: that makes a left or a right pedal"),
 Page("shaft", "Cross shaft", "push through", T, "Push the cross shaft through brackets and pedals first.", "Five holes and two pedals on one rod; both pedals flop about", waits=["brackets", "sectors"]),
 Page("dampers", "Dampers in", "mallet", T, "Pin both dampers in first.", "Each pedal springs up against its rubber", waits=["spring", "shaft"]),
 Page("stomp", "First stomp", "push", T, "Push both pedals down once first.", "Down to the rubber, slowly back up. Each on its own", kind="test", extra=12),
 Page("sensors", "Sensors", W, T, "Screw on both angle sensors first.", "The small gears run with the pedals"),
 Page("lead", "Pedal lead", "plug", T, "Plug in the pedal lead first.", "A copper Y between the dampers"),
 Page("treads", "Treads", "press on", T, "Press both treads on first.", "Pop, pop, pop, pop", waits=["stomp"]),
 Page("carry", "Into the cockpit", "carry", H, "Set the pedals on the cockpit floor first.", "Four holes over four threads", waits=["treads", "lead"], kind="carry", extra=25),
 Page("floor", "Floor screws", W, H, "Screw the pedals to the floor first.", "Two behind, two in front"),
 Page("plugin", "Plug in", "plug", H, "Plug the pedal lead into the floor first.", "One click behind your heels", kind="test", extra=6),
 Page("heel", "Heel plate", "lower on, torque wrench", H, "Screw on the heel plate first.", "The works are gone; two pedals over a step"),
]
FLOORBOX = drilled(box(-.6, .6, .44, .92, 12.63, 12.67), *[R(x, y, -45, 46, 5.1, d=UP) for x, y in FLOOR])
SEAT = box(-.29, .29, -.42, .44, 12.67, 14.45); STICKS = [box(*sorted((s*.32, s*.56)), -.18, .50, 12.92, 13.50) for s in (1, -1)]
FIXED = [FLOORBOX, SEAT, *STICKS, box(-.60, .60, .92, 1.0, 12.67, 13.00), box(.48, .60, .92, 1.0, 13.0, 14.40), box(-.60, -.48, .92, 1.0, 13.0, 14.40), box(-.6, .6, .92, 1.0, 14.40, 14.55)]
FITS = [("CH-788", "CH-771", "gears"), ("OR-020", "CH-789", "squeezed seal"), ("OR-008", "CH-790", "squeezed seal"), ("CH-791", "OR-020", "squeezed seal"), ("OR-008", "CH-792", "squeezed seal")]
next(p for p in P if p.pn == "CH-781").cut.append(kit.box(-.021, .021, .50, .542, 12.60, 12.80))     # the floor socket stands in this notch
kit.ways(P, {'CH-781': [(0, 0, -0.1)], 'CH-786': [(0, 0, 0.1)], 'CH-787': "pressed into the pedal's hub before the pedal goes between its brackets; go_in() tries the press", 'CH-787@2': "the same, from the other end", 'CH-788': "pressed on the pedal's hub before the pedal goes between its brackets"})
SUB = Sub("pedals", "Pedals (both)", (771, 799), (-.29, .29, .52, .90, 12.65, 13.02), PAGES, P, fits=FITS, fixed=FIXED, mount=[], view=(-150, 30))
every = [q for p in P for q in p.placed]; C0 = (at(0, PY, 0)[1], at(0, 0, PZ)[2])
TURNS, SLIDES = {"CH-786", "CH-787", "CH-787@2", "CH-788", "CH-796"}, {"CH-790", "CH-791", "OR-020", "CH-794", "N-08", "D-08030"}
SCREWED = {"H-10030", "W-10", "CH-797", "H-06016@heel"}
def push():
    bad = set(); fits = {frozenset(f[:2]) for f in FITS}; walls = [kit._Wall(s, f"neighbour {i+1}") for i, s in enumerate(FIXED)]
    boots = [kit._Wall(box(*sorted((s*.105, s*.215)), .52, .765, 12.7695, 13.02), "a boot") for s in (1, -1)]; stay = [q for q in every if q.key not in TURNS|SLIDES|{"CH-793"}]
    for a in range(0, PUSH+1, 2):
        t = math.radians(a); o = (0, -((PIN-PY)*(1-math.cos(t))+(PZ-AXZ)*math.sin(t))/1000, 0); go = [Turned(q, a, C0) for q in every if q.key in TURNS]; slide = [q for q in every if q.key in SLIDES]
        for q in go:
            for b in stay+walls+boots:
                v = 0 if frozenset((q.key, b.key)) in fits else kit.meet(q, b, budget=400)
                if v and not (a == PUSH and (q.key, b.key) == ("CH-786", "CH-782") and v <= .003): bad.add(f"pushed {a}: {q.key} runs into {b.key}")      # at full push the pedal squeezes the front buffer's rubber, up to 3 mm
            for b in slide:
                if kit.meet(q, b, tuple(-v for v in o), 400): bad.add(f"pushed {a}: {q.key} jams on {b.key}")
            pts = [p for f in q.faces() for p in f[0]]
            if max(p[1] for p in pts) > .9005 or max(p[2] for p in pts) > 13.0205 or max(abs(p[0]) for p in pts) > .2905: bad.add(f"pushed {a}: {q.key} leaves the room")
        for q in slide:
            for b in stay+walls:
                if frozenset((q.key, b.key)) not in fits and kit.meet(q, b, o, 400): bad.add(f"pushed {a}: {q.key} runs into {b.key}")
    for q in every:
        if q.key != "CH-796":
            for b in boots:
                if kit.meet(q, b, budget=400): bad.add(f"{q.key} is where a boot goes")
    print(f"Pushed {PUSH} degrees, a pedal's top moves {250*math.sin(math.radians(PUSH)):.0f} mm and its piston {STROKE:.0f} mm."); return bad
def go_in():
    bad = set(); walls = [kit._Wall(s, f"neighbour {i+1}") for i, s in enumerate(FIXED)]; unit = [q for q in every if q.key not in SCREWED]
    for o in [*kit._steps([(0, 1.0, .45), (0, 0, .45), (0, 0, 0)]), (0, 0, 0)]:
        for q in unit:
            for b in walls:
                if kit.meet(q, b, o, 250): bad.add(f"carried in: {q.key} meets {b.key} at {[round(v, 3) for v in o]}")
    alone = {k: next(q for q in every if q.key == k and q.flip[0] == 1) for k in ("CH-786", "CH-787", "CH-787@2", "CH-788")}      # pressed on while the pedal still lies beside the plate
    for k, side in (("CH-787", -1), ("CH-787@2", 1), ("CH-788", -1)):
        if any(kit.meet(alone[k], alone["CH-786"], (side*i/200, 0, 0), 500) for i in range(13)): bad.add(f"{k} doesn't go on the pedal")
    for x, y in FLOOR:
        w = kit._Wall(R(x, y, 23, 250, 10, d=UP), "wrench")
        for b in unit+walls:
            if kit.meet(w, b, budget=400): bad.add(f"wrench at {x},{y} meets {b.key}")
    for q in unit:
        if q.lo[2] < CZ-.0005: bad.add(f"{q.key} sticks into the floor")
    return bad
def pictures():
    from PIL import Image
    import tempfile
    tmp = os.path.join(tempfile.mkdtemp(), "x.png"); dark = (38, 40, 43); real, keep = {p.pn: p.placed for p in P}, {p.pn: p.apart for p in P}
    ring = lambda x, y, z, r, ax: [tuple(a+b for a, b in zip(at(x, y, z), [(0, r*math.cos(t*math.pi/12)/1000, r*math.sin(t*math.pi/12)/1000), (r*math.cos(t*math.pi/12)/1000, r*math.sin(t*math.pi/12)/1000, 0)][ax])) for t in range(24)]
    def shot(title, off, size, view, fit, names=True, apart=1, right=False, extra=()):
        for p in P:
            if off is not None: p.apart = tuple(v/1000 for v in off.get(p.pn, (0, 0, 0)))
            if right: p.placed = [q for q in p.placed if q.flip[0] == 1]
        kit.draw(SUB, tmp, apart, only=set(off) if off is not None else None, view=view, size=size, title=title, names=names, extra=extra, fit=fit); im = Image.open(tmp).convert("RGB").copy()
        for p in P: p.placed, p.apart = real[p.pn], keep[p.pn]
        return im
    dam = {"CH-789": (0, 0, 0), "CH-795": (0, 0, 30), "OR-020": (0, 60, 0), "CH-791": (0, 85, 0), "CH-790": (0, 110, 0), "OR-008": (0, 200, 0), "CH-792": (0, 215, 0), "CH-793": (0, 310, 0), "N-08": (0, 335, 0), "CH-794": (0, 355, 0)}
    rest = {p.pn: tuple(v*1000 for v in p.apart) for p in P if p.pn not in dam}
    ex = [([tuple(a+b for a, b in zip(v, (0, 0, -.11))) for v in ring(x, y, 10.3, 5.3, 1)], dark) for x, y in FLOOR]
    a, b = shot("1  One damper, twice", dam, (1700, 620), (-115, 24), .62, right=True), shot("2  Frame and pedals", rest, (1700, 1500), (-155, 26), .56, extra=ex)
    im = Image.new("RGB", (1700, 2120), "white"); im.paste(a, (0, 0)); im.paste(b, (0, 620)); im.save(os.path.join(kit.HERE, "pedals-apart.jpg"), quality=88)
    c = shot("Finished", {p.pn: (0, 0, 0) for p in P}, (850, 760), (-155, 30), .84, False, 0); t = math.radians(PUSH)
    for p in P:
        if p.pn in TURNS: real[p.pn], p.placed = p.placed, [Turned(q, PUSH, C0) if q.lo[0] > 0 else q for q in p.placed]
    keepers, now = dict(real), {p.pn: p.placed for p in P}; real.update(now)
    d = shot("Heel plate off, one pedal pushed", {p.pn: (0, 0, 0) for p in P if p.pn not in ("CH-797", "H-06016@heel")}, (850, 760), (-155, 30), .84, False, 0)
    for p in P: p.placed = keepers[p.pn]
    im = Image.new("RGB", (1700, 760), "white"); im.paste(c, (0, 0)); im.paste(d, (850, 0)); im.save(os.path.join(kit.HERE, "pedals-together.jpg"), quality=88)
if __name__ == "__main__":
    pick = sys.argv[sys.argv.index("pick")+1:] if "pick" in sys.argv else ()
    if pick: sys.exit(bool(kit.check(SUB, pick=pick)))
    bad = kit.check(SUB); kit.table(SUB); own = sorted(push()|go_in())
    print(*(f"  FAIL {b}" for b in own), sep="\n") if own else print("Both pedals reach the rubber clear of everything, boots included. The unit goes in with seat and sticks already there; the wrench reaches all four floor screws.")
    if "draw" in sys.argv: pictures()
    sys.exit(bool(bad or own))
