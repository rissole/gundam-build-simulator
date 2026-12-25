"""Pilot's stick with its works: one of two, drawn on the robot's right. The left one is the same unit turned round, with the tube put in the other way. See sticks.md."""
import math, os, sys
import kit
from kit import Page, Piece, Placed, Sub, ball, box, prism, rod
AX, AY, AZ = .56, .15, 13.075                                 # where the pivot line meets the wall rail; sizes below are millimetres from here: x from the wall into the cockpit, y forward, z up
at = lambda x, y, z: (AX-x/1000, AY+y/1000, AZ+z/1000)
def B(x0, x1, y0, y1, z0, z1): a, b = at(x1, y0, z0), at(x0, y1, z1); return box(a[0], b[0], a[1], b[1], a[2], b[2])
def R(x, y, z, n, r, r0=0, d=(1, 0, 0), r2=None, m=20): return rod(at(x, y, z), (-d[0], d[1], d[2]), n/1000, r/1000, r0/1000, None if r2 is None else r2/1000, m)
def line(pts, r): return [R(*p, math.dist(p, q), r, d=[b-a for a, b in zip(p, q)], m=10) for p, q in zip(pts, pts[1:])]+[ball(at(*p), r/1000, n=5) for p in pts[1:-1]]
def screw(x, y, z, d, n, m): return [R(x, y, z, n, m/2, d=d), R(*(a-m*b for a, b in zip((x, y, z), d)), m, .75*m, d=d)]
def yz(pts, x0, x1): return prism([at(0, *p)[1:] for p in pts], "x", at(x1, 0, 0)[0], at(x0, 0, 0)[0])
IN, OUT, UP, DN = (-1, 0, 0), (1, 0, 0), (0, 0, 1), (0, 0, -1)
P = []
def add(pn, *a, twin=False, spots=((0, 0, 0),), way=(), **k):
    loc = lambda v: (-v[0]/1000, v[1]/1000, v[2]/1000)
    p = Piece(pn, *a, way=[loc(w) for w in way], at=[loc(s) for s in spots], **{"carry": "pocket", **k}); P.append(p)
    if twin: p.placed += [Placed(p, (q.off[0], 2*AY+q.off[1], q.off[2]), (1, -1, 1)) for q in list(p.placed)]
    return p
HI, LOW = (48, 55), (70, -84)                                 # the four pillars: two high ones that also stop the stick, two low ones
POST = [(s*y, z) for y, z in (HI, LOW) for s in (1, -1)]; four = [(0, y-HI[0], z-HI[1]) for y, z in POST]
SCREWS, SZ = [(s*200) for s in (1, -1)], -55                  # the wall rail's two threads
TOP = [(x, y) for x in (49, 195) for y in (70, -70)]
TURN = 15
# --- the works, from the wall-side cheek outwards ---
plate = lambda x: B(x, x+10, -84, 84, -96, 75)
add("CH-751", "Wall-side cheek", "bearing", [plate(44), R(40, 0, 0, 4, 24)], "One side of the housing; the works are stacked on it", "Four pillars and four feet", "Lies on the bench", carry="hand", mat="cockpit", made="aluminium",
    cut=[R(43, 0, 0, 12, 18.5), R(39, 0, 0, 5, 15), R(43, 0, -60, 12, 6)]+[R(43, y, z, 12, 4.1) for y, z in POST]+[R(43, -54, s*24, 12, 3) for s in (1, -1)]+[R(43, -66, -58, 12, 5)]+[R(49, s*70, 60, 16, 3, d=UP) for s in (1, -1)])
add("CH-753", "Ball bearing", "bearing", [R(43, 0, 0, 9, 18.5, 10)], "Lets the pivot shaft turn without play", "Pressed into its pocket", "Tight in its pocket", way=[(60, 0, 0)], mat="steel", tool="mallet", made="bearing steel, sealed", ready="A bearing: balls and rings are ground to a hair, 37 mm")
add("CH-754", "Pivot shaft", "shaft", [R(17, 0, 0, 24, 8), R(41, 0, 0, 11, 10), R(52, 0, 0, 3, 16), R(55, 0, 0, 24.2, 12), R(79.2, 0, 0, 122.8, 10), R(202, 0, 0, 34, 8)], "Everything that moves turns on it", "A spring ring behind the bearing", "Stands on its collar in the bearing", way=[(120, 0, 0)], carry="hand", mat="steel", cut=[B(99.5, 130.5, -3, 3, 7, 11), B(16, 32, -9, 9, -9, -6.5), B(202, 210, -9, 9, -9, -6.5)])
add("R-20", "Spring ring Ø20", "shaft", [R(41.4, 0, 0, 1.4, 13, 9.3)], "Keeps the shaft from sliding out", "Snaps into the shaft's groove", "Snaps", way=[(-40, 0, 0)], mat="yellow", made="spring steel")
add("CH-760", "Pillar", "pillars", [R(54, *HI, 136, 7), R(34, *HI, 20.5, 4)], "Holds the two cheeks apart", "Its threaded end goes through the cheek into a foot", "Stands in its hole", spots=four, way=[(60, 0, 0)], mat="steel", cut=[R(178, *HI, 13, 4)])
add("CH-761", "Foot", "pillars", [R(14, *HI, 30, 7)], "Nut for a pillar; room behind the cheek for the sensor", "Screwed on the pillar's end", "Thread", spots=four, way=[(-40, 0, 0)], mat="brass", made="brass", cut=[R(13, *HI, 32, 4)])
add("D-12022", "Pin Ø12×22", "arms", [R(44, 0, -60, 22, 6)], "The fixed middle: both arms rest against it", "Tapped into the cheek", "Tight in its hole", way=[(60, 0, 0)], mat="yellow", tool="mallet")
def washer(x): return R(x, 0, 0, 1.4, 19, 12)
def arm(x, s):
    a = [R(x, 0, 0, 9.7, 20, 12.05), B(x, x+9.7, *sorted((s*6, s*16)), -46, -14), B(56.5, 77.5, *sorted((s*6, s*16)), -72, -44), B(56.5, 77.5, *sorted((s*6, s*34)), -76, -70), B(56.5, 77.5, *sorted((s*28, s*34)), -94, -75)]
    return dict(add=a, cut=[R(0, 0, 0, 100, 12.05)]+[R(h, *((27, -86) if s > 0 else (-35, -86)), 8, 1.4, d=(0, 1, 0)) for h in (62, 72)])
add("CH-755", "Thrust washer", "arms", [washer(55)], "Lets the arms slip past each other", "Stacked on the shaft; the yoke keeps the stack in", "On the shaft", way=[(120, 0, 0)], mat="brass", made="bronze")
A1, A2 = arm(56.6, 1), arm(67.8, -1)
add("CH-756", "Centring arm", "arms", A1["add"], "Pushes the stick back to the middle from one side", "Turns on the shaft between thrust washers", "On the shaft, against the fixed pin", cut=A1["cut"], way=[(120, 0, 0)], carry="hand", mat="ochre")
add("CH-755@2", "Thrust washer", "arms", [washer(66.35)], "Lets the arms slip past each other", "Stacked on the shaft", "On the shaft", way=[(120, 0, 0)], mat="brass", made="bronze", label=False)
add("CH-756@2", "Centring arm", "arms", A2["add"], "The same arm turned round, for the other side", "Turns on the shaft between thrust washers", "On the shaft, against the fixed pin", cut=A2["cut"], way=[(120, 0, 0)], carry="hand", mat="ochre", label=False)
add("CH-755@3", "Thrust washer", "arms", [washer(77.6)], "Lets the arms slip past the yoke", "Trapped by the yoke", "On the shaft", way=[(120, 0, 0)], mat="brass", made="bronze", label=False)
add("CH-757", "Centring spring", "springs", [R(62, -27.5, -86, 55, 4, 2.6, d=(0, 1, 0))]+[R(62, 28 if s > 0 else -35, -86, 7, 1.2, d=(0, 1, 0)) for s in (1, -1)], "Pulls both arms together on the pin", "A hook in each arm", "Its hooks", spots=[(0, 0, 0), (10, 0, 0)], mat="steel", made="spring steel")
add("CH-759", "Shaft key", "yoke", [B(100, 130, -3, 3, 7, 12.8)], "Makes yoke and shaft turn as one", "Sunk in both", "Tight in the shaft's slot", way=[(0, 0, 50)], mat="yellow")
BLOCK = B(138, 182, -20, 20, 0, 80)
add("CH-758", "Yoke", "yoke", [R(79.2, 0, 0, 106.8, 14), R(90, 0, 0, 92, 22), B(79.2, 90, -9, 9, -72, 0), BLOCK], "Joins the stick to the shaft; its lower arm pushes the centring arms", "The key; the second cheek keeps it on", "Slid against the shaft's step", way=[(150, 0, 0)], carry="hand", mat="dark", made="cast steel",
    cut=[R(70, 0, 0, 130, 10.05), B(70, 130.5, -3, 3, 7, 13), R(79, 0, -60, 12, 6), R(160, 0, 23, 60, 14.1, d=UP), R(136, 0, 29, 24, 5), R(160, -25, 36, 50, 4, d=(0, 1, 0)), ball(at(184.5, 0, 62), .0041)])
add("D-12022@drive", "Pin Ø12×22", "yoke", [R(68, 0, -60, 22, 6)], "Pushes one arm away, whichever way the stick goes", "Tapped into the yoke's lower arm", "Tight in its hole", way=[(150, 0, 0)], mat="yellow", tool="mallet", label=False)
add("CH-762", "Stop sleeve", "sleeves", [R(142, *HI, 36, 12, 7)], "The yoke lands on it, so the stick stops softly", "Squeezed on a high pillar", "Tight on the pillar", twin=True, way=[(80, 0, 0)], mat="rubber", made="rubber")
add("CH-753@2", "Ball bearing", "cheek", [R(186, 0, 0, 9, 18.5, 10)], "Carries the shaft's other end", "Slides on the shaft; the second cheek closes over it", "On the shaft", way=[(60, 0, 0)], mat="steel", made="bearing steel, sealed", ready="A bearing: balls and rings are ground to a hair, 37 mm", label=False)
add("CH-752", "Cockpit-side cheek", "cheek", [plate(190), R(184, 0, 0, 6, 24), R(184, 0, 62, 22, 9)], "Closes the housing; click, drag and socket sit in it", "Four screws into the pillars", "Sits on the bearing and four pillars", way=[(60, 0, 0)], carry="hand", mat="cockpit", made="aluminium",
    cut=[R(183, 0, 0, 12, 18.5), R(190, 0, 0, 12, 15), R(183, 0, 62, 13, 4.2), R(196, 0, 62, 12, 6), R(189, 0, -72, 12, 12)]+[R(189, y, z, 12, 4.1) for y, z in POST]+[R(195, s*70, 60, 16, 3, d=UP) for s in (1, -1)]+[B(198, 201, s*28-3, s*28+3, -3, 3) for s in (1, -1)])
add("H-08020", "Screw M8×20", "cheek", screw(200, *HI, IN, 20, 8), "Holds a cheek or the wall plate", "Thread in the pillar", "Thread", spots=four, way=[(50, 0, 0)], tool="torque wrench", mat="yellow")
add("CH-763", "Click ball", "click", [ball(at(184.5, 0, 62), .004)], "Drops into a dimple in the yoke: that is the middle", "Trapped by its spring", "In its hole", way=[(60, 0, 0)], mat="steel", made="bearing steel", ready="A bearing ball, bought ground, 8 mm")
add("CH-764", "Click spring", "click", [R(188.5, 0, 62, 8.5, 3.4, 2)], "Pushes the ball into the dimple", "Trapped by the plug", "In its hole", way=[(60, 0, 0)], mat="steel", made="spring steel")
add("CH-765", "Click plug", "click", [R(197, 0, 62, 10, 6)], "Closes the hole; further in makes a harder click", "Thread in the cheek", "Thread", way=[(60, 0, 0)], mat="yellow")
add("CH-766", "Friction ring", "drag", [R(200, 0, 0, 3, 34, 17)]+[B(198.2, 201, s*28-2.8, s*28+2.8, -2.8, 2.8) for s in (1, -1)], "Rubs on the disc: this is the stick's weight in your hand", "Two tabs in the cheek", "Its tabs", way=[(50, 0, 0)], mat="leather", made="brake lining")
add("CH-767", "Drag disc", "drag", [R(203, 0, 0, 5, 36)], "Turns with the shaft against the friction ring", "Its flat bore on the shaft's flat", "On the shaft", way=[(50, 0, 0)], mat="steel", cut=[R(202, 0, 0, 7, 8.05)])
add("CH-768", "Disc spring", "drag", [R(208, 0, 0, 4, 20, r2=13)], "Keeps the squeeze even as the ring wears", "Squeezed by the drag nut", "On the shaft", way=[(50, 0, 0)], mat="steel", made="spring steel", cut=[R(207, 0, 0, 6, 8.1)])
add("CH-769", "Drag nut", "drag", [R(212, 0, 0, 25, 17), R(212, 0, 0, 4, 20)], "Turn it by hand to make the stick heavier or lighter, now or later in the seat", "Thread on the shaft's end; a nylon insert stops it creeping", "Thread", way=[(50, 0, 0)], mat="yellow", made="aluminium with a nylon insert", cut=[R(211, 0, 0, 27, 8)])
add("CH-771", "Angle sensor", "sensor", [B(32, 44, -73, -35, -17, 17), B(38, 44, -62, -46, -31, 31), R(30, -54, 0, 2.5, 4), R(20, -54, 0, 10, 8)], "Tells the robot how far the stick is moved", "Two screws into the cheek", "Held flat by hand", way=[(-45, 0, 0)], mat="green", made="sealed sensor with a small gear", ready="A sealed sensor, 62 mm", cut=[R(37, -54, s*24, 8, 3.1) for s in (1, -1)])
add("H-06016", "Screw M6×16", "sensor", screw(38, -54, 24, OUT, 16, 6), "Holds the angle sensor", "Thread in the cheek", "Thread", spots=[(0, 0, 0), (0, 0, -48)], way=[(-45, 0, 0)], tool="torque wrench", mat="yellow")
SEC = [(-46*math.cos(a), 46*math.sin(a)) for a in [math.radians(-27+6*i) for i in range(10)]]
add("CH-770", "Gear sector", "sector", [yz([(0, -14), *SEC, (0, 14)], 20, 30), R(20, 0, 0, 10, 16), B(20, 30, -8, 8, 12, 33)], "Its teeth turn the sensor's small gear five times as far as the stick", "Split hub, squeezed on the shaft by a screw; a flat sets it straight", "On the shaft", way=[(-45, 0, 0)], mat="brass", made="bronze", cut=[R(19, 0, 0, 12, 8.05), B(19, 31, -1, 1, 8, 34), R(25, -9, 26, 20, 3, d=(0, 1, 0))])
add("H-06016@sector", "Screw M6×16", "sector", screw(25, 8, 26, (0, -1, 0), 16, 6), "Squeezes the sector's hub", "Thread in the hub", "Thread", way=[(-45, 20, 0), (0, 20, 0)], tool="torque wrench", mat="yellow", label=False)
EAR = [B(0, 8, s*160-75, s*160+75, -96, -30) for s in (1, -1)]
add("CH-772", "Wall plate", "plate", [B(0, 14, -88, 88, -96, 75), *EAR, *[B(14, 43.5, *sorted((s*84.5, s*88)), -96, -28) for s in (1, -1)]], "Carries the whole stick; two keyholes hang it on the wall rail", "Four screws into the feet", "Lies on the feet", way=[(-70, 0, 0)], carry="hand", mat="cockpit", made="aluminium",
    cut=[B(-1, 15, *sorted((s*60, s*90)), -28, 76) for s in (1, -1)]+[c for y, z in POST for c in (R(-1, y, z, 16, 4.1), R(-1, y, z, 9.5, 6.4))]+[c for y in SCREWS for c in (R(-1, y, SZ, 10, 5.4), B(-1, 9, y-5.4, y+5.4, SZ-24, SZ), R(-1, y, SZ-24, 10, 10.8))])
add("H-08020@plate", "Screw M8×20", "plate", screw(8.5, *HI, OUT, 20, 8), "Holds the wall plate, its head sunk", "Thread in the foot", "Thread", spots=four, way=[(-70, 0, 0)], tool="torque wrench", mat="yellow", label=False)
# --- the stick ---
PATH = [(160, 0, 26), (160, 0, 116), (160, 170, 262), (160, 170, 322)]
def pipe(r, a=0, b=0): q = [list(p) for p in PATH]; q[0][2] -= a; q[-1][2] += b; return line([tuple(p) for p in q], r)
add("CH-773", "Stick tube", "tube", [*pipe(14)], "What you pull; bent forward so the grip is where your hand is", "A pin through yoke and tube", "Stands in the yoke", way=[(0, 0, 90)], carry="hand", mat="steel", made="steel tube", cut=[*pipe(11, 1, 1), R(160, -25, 36, 50, 4, d=(0, 1, 0)), R(140, 0, 26, 20, 7), R(140, 170, 300, 40, 3.1)])
add("D-08050", "Pin Ø8×50", "tube", [R(160, -25, 36, 50, 4, d=(0, 1, 0))], "Locks the tube in the yoke", "Tapped through both", "Tight in its hole", way=[(0, 100, 0)], mat="yellow", tool="mallet")
add("CH-778-2", "Unit lead", "wires", [R(178, 0, -72, 38, 12), R(200, 0, -72, 3, 15), *line([(179, 0, -72), (168, -62, -58), (60, -66, -58), (37, -66, -58), (37, -62, -36)], 2.8), *line([(126, -64, -58), (126, -62, 5), (126, -45, 29)], 2.8), B(120, 132, -46, -33, 23, 35)], "Brings sensor and grip to one socket on the outside", "Its socket snaps into the cheek, its small plug into the sensor", "Snaps", mat="copper", made="socket and copper in rubber")
add("CH-778-1", "Grip wire", "wires", [*line([(160, 158, 334), (160, 162, 300), (160, 164, 262), (160, 0, 121), (152, 0, 100), (152, 0, 29), (132, 0, 29), (126, -28, 29)], 2.4), B(122, 130, -33, -24, 25, 33)], "Runs from the two switches down the tube", "Its plug clicks into the unit lead", "Hangs in the tube", mat="copper", made="copper in rubber")
add("CH-779-4", "End cover", "ends", [B(44, 200, 84.2, 87, -98, 77), B(44, 200, 62, 84.2, 75.2, 77), B(44, 200, 30, 84.2, -98, -96.2)], "Closes an end and half the bottom; same part both ends", "Its lip lies on the cheeks, squeezed by the top cover", "Hangs by its lip", twin=True, way=[(0, 70, 0)], carry="hand", mat="ivory", made="aluminium sheet", cut=[R(x, 70, 70, 10, 3.2, d=UP) for x in (49, 195)])
OVER = [(0, 170, 335), (0, 170, 190), (0, 0, 30)]
add("CH-779-3", "Top cover", "top", [B(14, 206, -88, 88, 77, 80), R(160, 0, 80, 8, 44, d=UP)], "Closes the top; its raised rim carries the boot", "Four screws, down through the end covers into the cheeks", "Lies on the end covers", way=OVER, carry="hand", mat="ivory", made="aluminium sheet", cut=[R(160, 0, 70, 30, 40, d=UP)]+[R(x, y, 70, 14, 3.2, d=UP) for x, y in TOP])
add("H-06016@top", "Screw M6×16", "top", screw(49, 70, 80, DN, 16, 6), "Holds top and end covers", "Thread in the cheek's top edge", "Thread", spots=[(x-49, y-70, 0) for x, y in TOP], way=[(0, 0, 50)], tool="torque wrench", mat="yellow", label=False)
add("CH-779-1", "Rubber boot", "boot", [R(160, 0, 80.5, 7.5, 48, d=UP), R(160, 0, 88, 5, 48, d=UP, r2=33), R(160, 0, 93, 3, 40, d=UP, r2=30), R(160, 0, 96, 10, 33, d=UP, r2=17), R(160, 0, 106, 8, 17, d=UP)], "Keeps dust and fingers out, and bends with the stick", "The boot ring; its neck grips the tube", "Stretched over the rim", way=OVER, mat="rubber", made="rubber",
    cut=[R(160, 0, 80, 8.2, 44.1, d=UP), R(160, 0, 88, 5, 45, d=UP, r2=30), R(160, 0, 92, 4, 29, d=UP), R(160, 0, 95, 9, 30, d=UP, r2=14), R(160, 0, 100, 15, 14, d=UP)])
add("CH-779-2", "Boot ring", "boot", [R(160, 0, 82, 4.5, 51, 48, d=UP)], "Clamps the boot on its rim", "Snaps round the boot", "Snaps", way=OVER, mat="steel", made="spring steel")
oct_ = lambda s: [(at(x, 0, 0)[0], AY+y/1000) for x, y in ((160, 150), (160+s*13, 150), (160+s*22, 159), (160+s*22, 181), (160+s*13, 190), (160, 190))]
CAV = [*pipe(14.1, 0, .5), B(151.8, 168.2, 161.8, 176.2, 337.8, 352.2), B(151.8, 168.2, 152.8, 167.2, 365.8, 380.2), B(156, 164, 153, 166, 320, 366), B(156.5, 163.5, 175, 185, 341, 349), R(160, 160, 379, 6.3, 8.3, d=UP), R(160, 160, 380, 12, 7.2, d=UP), B(154.2, 165.8, 175.5, 192, 333, 376), R(150, 183, 366, 20, 3), R(144, 170, 300, 34, 3), R(144, 180, 327, 34, 3), R(174, 170, 300, 12, 4.8), R(174, 180, 327, 12, 4.8)]
half = lambda s: [prism(oct_(s), "z", at(0, 0, 285)[2], at(0, 0, 388)[2])]
add("CH-774-R", "Right grip half", "trigger", half(-1), "Half of the handle; pockets inside for switches and trigger", "Two screws from the other half", "Pushed on the tube by hand", way=[(-60, 0, 0)], carry="hand", mat="leather", made="hard rubber on aluminium", cut=CAV)
add("CH-776", "Button switch", "trigger", [B(152, 168, 162, 176, 338, 352), R(160, 176, 345, 2.5, 2.5, d=(0, 1, 0))], "Clicks when the trigger is pulled", "Trapped between the halves", "In its pocket", way=[(60, 0, 0)], mat="green", made="sealed switch", ready="A sealed switch, 16 mm")
add("CH-776@thumb", "Button switch", "trigger", [B(152, 168, 153, 167, 366, 380), R(160, 160, 380, 2.5, 2.5, d=UP)], "The same switch, for the thumb", "Trapped between the halves", "In its pocket", way=[(60, 0, 0)], mat="green", made="sealed switch", ready="A sealed switch, 16 mm", label=False)
add("CH-777", "Thumb button", "trigger", [R(160, 160, 382.5, 2.5, 8, d=UP), R(160, 160, 382.5, 11.5, 7, d=UP)], "What the thumb presses", "Its rim is trapped under the grip's top", "In its pocket", way=[(60, 0, 0)], mat="red", made="nylon")
add("CH-775", "Trigger", "trigger", [B(155, 165, 178, 192, 360, 372), B(155, 165, 186, 204, 338, 372), B(156, 164, 181, 187, 341, 349)], "Two fingers pull it; its foot presses the switch", "A pin through it", "In its slot", way=[(60, 0, 0)], mat="yellow", made="aluminium", cut=[R(154, 183, 366, 12, 3)])
add("D-06020", "Pin Ø6×20", "trigger", [R(150, 183, 366, 20, 3)], "The trigger swings on it", "Trapped between the halves", "In its hole", way=[(60, 0, 0)], mat="steel")
add("CH-774-L", "Left grip half", "grip", half(1), "Closes the handle; it has the screw heads", "Two screws into the other half, one of them through the tube", "Pushed on by hand", way=[(60, 0, 0)], carry="hand", mat="leather", made="hard rubber on aluminium", cut=CAV)
add("H-06030", "Screw M6×30", "grip", screw(174, 170, 300, IN, 30, 6), "Holds the grip together; the lower one also stops it turning", "Thread in the right half", "Thread", spots=[(0, 0, 0), (0, 10, 27)], way=[(50, 0, 0)], tool="torque wrench", mat="yellow")
# --- in the cockpit ---
add("W-10", "Washer M10", "rail", [R(8, 200, SZ, 2, 10, 5.2)], "Spreads the screw's load over the keyhole", "Under the screw's head", "On the screw", spots=[(0, 0, 0), (0, -400, 0)], way=[(50, 0, 0)], mat="steel")
add("H-10030", "Screw M10×30", "rail", screw(10, 200, SZ, IN, 30, 10), "Holds the stick on the wall rail", "Thread in the rail", "Thread, left 5 mm out", spots=[(0, 0, 0), (0, -400, 0)], way=[(50, 0, 0)], tool="torque wrench", mat="yellow")
add("CH-778-3", "Wall lead", "lead", [B(.5, 20, -17, 17, -139, -107), *line([(19, 0, -123), (229, 0, -123), (229, 0, -72)], 4), R(206, 0, -72, 28, 15.5)], "Joins the stick to the robot", "A plug at each end", "Its plugs", way=[(30, 0, 0)], mat="copper", made="two plugs and copper in rubber", cut=[R(205, 0, -72, 12, 12.1)])

W, T, H = "torque wrench", "bench", "floor"
PAGES = [
 Page("bearing", "First bearing", "mallet", T, "Tap the first bearing into the wall-side cheek first.", "A bearing flush in a plate", waits=[]),
 Page("shaft", "Pivot shaft", "drop in", T, "Put in the pivot shaft and its spring ring first.", "Spin the shaft: it runs without a sound"),
 Page("pillars", "Pillars", "screw in, by hand", T, "Screw in the four pillars first.", "Four posts round a shaft, like a small table"),
 Page("arms", "Centring arms", "stack", T, "Stack the two centring arms on the shaft first.", "Two ochre arms hang loose, one each side of a yellow pin", waits=["shaft"]),
 Page("springs", "Centring springs", "hook on", T, "Hook on both centring springs first.", "Snap: both arms close on the pin"),
 Page("yoke", "Yoke", "slide", T, "Slide the yoke on the shaft first.", "Its own yellow pin slips between the arms, in line with the first"),
 Page("push", "First push", "push", T, "Push the yoke once first.", "One arm goes with the yoke, the other stays on the pin. Let go: back to the middle", kind="test", extra=12),
 Page("sleeves", "Stop sleeves", "press on", T, "Press both stop sleeves on the high pillars first.", "Black rubber left and right of the yoke", waits=["pillars", "yoke"]),
 Page("cheek", "Second cheek", W, T, "Screw on the cockpit-side cheek first.", "The works sit between two plates; look in from both ends", waits=["push", "sleeves"]),
 Page("click", "Click", "drop in, screw in", T, "Fit the click ball, spring and plug first.", "Rock the yoke: click, exactly in the middle", waits=["cheek"]),
 Page("drag", "Drag", "stack, wind by hand", T, "Fit the friction ring, drag disc and drag nut first.", "A yellow nut to hold. Tight: the yoke creeps. Loose: it flies back", waits=["cheek"], extra=8),
 Page("sensor", "Angle sensor", W, T, "Screw the angle sensor to the cheek first.", "A tiny gear behind the cheek", waits=["cheek"]),
 Page("sector", "Gear sector", "clamp", T, "Clamp the gear sector on the shaft first.", "Teeth meet; the tiny gear whirls when the yoke moves"),
 Page("plate", "Wall plate", W, T, "Screw the wall plate to the feet first.", "Gears hidden; two keyholes left and right", waits=["sector"]),
 Page("tube", "Stick tube", "mallet", T, "Pin the stick tube in the yoke first.", "Which way the bend points makes it a right-hand or a left-hand stick", waits=["cheek"]),
 Page("swing", "Full swing", "pull and push", T, "Move the stick to both stops first.", "The long tube makes the yoke light. 15 degrees, rubber, back, click", waits=["tube", "click", "drag"], kind="test", extra=15),
 Page("wires", "Wires", "feed, plug", T, "Feed the grip wire down the tube and plug it in first.", "The wire drops out of a window in the yoke; one socket on the outside", waits=["swing", "plate"], extra=10),
 Page("ends", "End covers", "hang on", T, "Hang on both end covers first.", "A last look through the top"),
 Page("top", "Top cover", W, T, "Screw on the top cover first.", "It rides down the bent tube like a ring on a wire game"),
 Page("boot", "Rubber boot", "stretch over", T, "Fit the rubber boot and its ring first.", "The works are closed; only the yellow nut still shows"),
 Page("trigger", "Trigger", "lay in", T, "Lay switches, button and trigger into the grip half first.", "Pull the trigger with a finger: click", waits=["wires", "boot"]),
 Page("grip", "Grip", W, T, "Screw the grip together first.", "Your hand goes round it"),
 Page("second", "Second stick", "your choice", T, "Build the second stick first.", "The same tray again; only the tube goes in the other way round", kind="test"),
 Page("rail", "Rail screws", "screw in, by hand", H, "Start two screws and washers in each wall rail first.", "Two yellow heads standing 5 mm off the rail", waits=[]),
 Page("lead", "Wall lead", "plug", H, "Plug the wall lead in under the wall rail first.", "Its free end hangs into the cockpit", waits=[]),
 Page("hang", "Hang the stick", "hang on", H, "Hang the stick on its two screws first.", "Over both heads, down 24 mm: it stays by itself", waits=["grip", "rail", "lead"], kind="carry", extra=25),
 Page("tight", "Tighten", W, H, "Tighten both rail screws first.", "It is part of the wall", kind="test", extra=12),
 Page("live", "Plug in", "plug", H, "Plug in both sticks first.", "The lead's free end goes into the socket under the yellow nut", kind="test", extra=12),
]
def drilled(s, *holes): d = s.depth; s.depth = lambda p: min(d(p), *(-h.depth(p) for h in holes)); return s
RAIL = drilled(box(.56, .58, -.25, .70, 12.97, 13.07), *[R(-40, y, SZ, 42, 5.1) for y in SCREWS])
SEAT = [box(-.29, .29, -.42, .44, 12.67, 13.15), box(-.29, .29, -.42, -.15, 12.67, 14.45)]
FIXED = [RAIL, box(.5805, .60, -.43, .884, 12.69, 13.298), box(.561, .5795, .13, .17, 12.935, 12.9695), box(-.58, .58, -.45, -.431, 12.672, 13.6), *SEAT, box(-.60, .60, .92, 1.0, 12.67, 13.00), box(.48, .60, .92, 1.0, 13.0, 14.40), box(-.6, .6, .92, 1.0, 14.40, 14.55)]
LOOSE = ("H-10030", "W-10", "CH-778-3")                       # already in the wall when the unit arrives
CARRY = [(-.10, 1.40, .37), (-.10, 0, .37), (-.026, 0, .37), (-.026, 0, .024), (0, 0, .024)]
FITS = [("CH-770", "CH-771", "gears"), ("CH-779-1", "CH-773", "the boot's neck stretches over the tube"), ("CH-779-1", "CH-779-2", "squeezed rubber"), ("CH-779-1", "CH-779-3", "squeezed rubber"), ("CH-762", "CH-760", "squeezed rubber"), ("CH-778-1", "CH-778-2", "plug"), ("CH-779-1", "CH-778-1", "the soft neck pushes the wire's end aside on its way down")]
kit.ways(P, {"CH-757": "each arm is swung out 7 mm, 5 degrees, to slip its hook in; let go, they close on the pin"})
SUB = Sub("sticks", "Pilot's stick (one of two)", (751, 779), (.32, .5805, -.18, .50, 12.92, 13.50), PAGES, P, fits=FITS, fixed=FIXED, mount=(), view=(-34, 22), units=2, second="turned")

class Turned(Placed):
    """A placed piece turned about the pivot line (or the trigger's pin) by some degrees; positive is stick forward."""
    def __init__(s, q, deg, c=(AY, AZ)):
        s.q, s.key, s.piece, s.flip, s.c, s.k, s.s = q, q.key, q.piece, (1, 1, 1), c, math.cos(math.radians(deg)), math.sin(math.radians(deg)); K = [s.go(y, z) for y in (q.lo[1], q.hi[1]) for z in (q.lo[2], q.hi[2])]
        s.lo, s.hi = (q.lo[0], min(k[0] for k in K), min(k[1] for k in K)), (q.hi[0], max(k[0] for k in K), max(k[1] for k in K))
    def go(s, y, z): y, z = y-s.c[0], z-s.c[1]; return s.c[0]+y*s.k+z*s.s, s.c[1]-y*s.s+z*s.k
    def depth(s, p, o=(0, 0, 0)): y, z = p[1]-o[1]-s.c[0], p[2]-o[2]-s.c[1]; return s.q.depth((p[0]-o[0], s.c[0]+y*s.k-z*s.s, s.c[1]+y*s.s+z*s.k))
    def faces(s, o=(0, 0, 0), k=1.0, at=(0, 0, 0)):
        for f in s.q.faces(): yield ([tuple((v+a-b)*k for v, a, b in zip((p[0], *s.go(p[1], p[2])), o, at)) for p in f[0]], *f[1:])
STICK = {"CH-754", "R-20", "CH-759", "CH-758", "D-12022@drive", "CH-767", "CH-768", "CH-769", "CH-770", "H-06016@sector", "CH-773", "D-08050", "CH-774-R", "CH-774-L", "H-06030", "CH-776", "CH-776@thumb", "CH-777", "CH-775", "D-06020"}
BENDS = {"CH-757", "CH-778-1", "CH-779-1", "CH-779-2"}         # springs, wire, boot: they bend, so they aren't checked
every = [q for p in P for q in p.placed]
def where(q, a): return Turned(q, a) if q.key in STICK or (q.key == "CH-756@2" and a > 0) or (q.key == "CH-756" and a < 0) else q
def swing():
    bad = set(); fits = {frozenset(f[:2]) for f in FITS}; walls = [kit._Wall(s, f"neighbour {i+1}") for i, s in enumerate(FIXED)]
    for a in [i*2.5 for i in range(-6, 7)]:
        now = [where(q, a) for q in every if q.key not in BENDS]; go = [q for q in now if isinstance(q, Turned)]; stay = [q for q in now if not isinstance(q, Turned)]
        arms = [q for q in go if q.key.startswith("CH-756")]
        for q in go:
            for b in stay+walls+(arms if q.key[:6] != "CH-756" else []):
                if frozenset((q.key, b.key)) in fits or (q.key == "CH-758" and b.key == "CH-763"): continue
                v = kit.meet(q, b, budget=400)
                if v: bad.add(f"stick at {a:+.1f}: {q.key} runs into {b.key} by {v*1000:.0f} mm")
            pts = [p for f in q.faces() for p in f[0]]
            for i, (l, h) in enumerate(zip(SUB.room[::2], SUB.room[1::2])):
                if min(p[i] for p in pts) < l-kit.TOL or max(p[i] for p in pts) > h+kit.TOL: bad.add(f"stick at {a:+.1f}: {q.key} leaves its room: {min(p[i] for p in pts):.3f}..{max(p[i] for p in pts):.3f} on axis {i}")
    f = lambda a: 48*math.cos(math.radians(a))-55*math.sin(math.radians(a))-20-12
    lo = next(a/10 for a in range(0, 300) if f(a/10) <= 0); print(f"The yoke lands on the rubber at {lo:.1f} degrees each way.")
    if abs(lo-TURN) > .6: bad.add("the stops are in the wrong place")
    pin = (at(0, 183, 0)[1], at(0, 0, 366)[2]); tr = next(q for q in every if q.key == "CH-775")
    for i in range(6):
        for b in every:
            if b.key in ("CH-774-L", "CH-774-R", "CH-776@thumb", "CH-777") and kit.meet(Turned(tr, i*1.5, pin), b, budget=400): bad.add(f"trigger pulled {i*1.5}: runs into {b.key}")
    press = next((i/4 for i in range(80) if Turned(tr, i/4, pin).depth(at(160, 178.4, 345)) > 0), None); print(f"The trigger presses its switch after about {press} degrees.")
    if press is None or press > 14: bad.add("the trigger doesn't reach its switch")
    return bad
def hang():
    """The unit comes in through the front opening with the seat in or out, over the two loose screws, down, and is tightened."""
    bad = set(); unit = [q for q in every if q.key not in LOOSE]; walls = [kit._Wall(s, f"neighbour {i+1}") for i, s in enumerate(FIXED)]; out = (-.005, 0, 0)
    for o in [*kit._steps([*CARRY, (0, 0, 0)]), (0, 0, 0)]:
        for q in unit:
            for b in walls:
                if kit.meet(q, b, o, 250): bad.add(f"carried in: {q.key} meets {b.key} at {[round(v, 3) for v in o]}")
            for b in every:
                if b.key in LOOSE[:2] and kit.meet(q, b, [i-j for i, j in zip(o, out)], 300): bad.add(f"hung on: {q.key} meets loose {b.key} at {[round(v, 3) for v in o]}")
    bad |= {f"{q.key} sticks into the wall rail" for q in unit if q.hi[0] > .5605}
    eyes = [(-.15, .60, 14.10), (.20, .75, 13.95)]; solid = walls+unit      # standing upright, or leaning over the stick
    seen = lambda h: any(all(q.depth([a+(b-a)*t/300 for a, b in zip(e, h)]) <= 0 for t in range(299) for q in solid) for e in eyes)
    for y in SCREWS:
        see = seen(at(21, y, SZ))
        if not see: bad.add(f"the rail screw at y{y} can't be seen")
        wrench = kit._Wall(R(20, y, SZ, 230, 9), "wrench")
        for b in walls+unit:
            if kit.meet(wrench, b, budget=400): bad.add(f"wrench on the screw at y{y} meets {b.key}")
    see = seen(at(217, 0, -72))
    if not see: bad.add("the unit's socket can't be seen")
    plug = [box(.556, .579, .213, .237, 13.05, 13.10), rod((.572, .225, 13.09), (0, 0, 1), .22, .004)]      # the side screen's plug comes later, through the open corner at the front
    for o in [*kit._steps([(-.024, .08, 0), (-.024, 0, 0), (0, 0, 0)]), (0, 0, 0)]:
        for i, w in enumerate(plug[:1] if o[0] else plug):
            for b in every:
                if kit.meet(kit._Wall(w, "plug"), b, o, 500): bad.add(f"the side screen's {('plug', 'cable')[i]} meets {b.key} at {[round(v, 3) for v in o]}")
    return bad

def pictures():
    from PIL import Image
    import tempfile
    tmp = os.path.join(tempfile.mkdtemp(), "x.png"); keep = {p.pn: p.apart for p in P}; dark = (38, 40, 43)
    ring = lambda x, y, z, r: [at(x, y+r*math.cos(a*math.pi/14), z+r*math.sin(a*math.pi/14)) for a in range(28)]
    holes = {"CH-751": [(54.3, 0, 0, 18.5), (54.3, 0, -60, 6), (54.3, -66, -58, 5)]+[(54.3, y, z, 4.5) for y, z in POST], "CH-752": [(200.3, 0, 0, 15), (200.3, 0, -72, 12), (206.3, 0, 62, 6)]+[(200.3, y, z, 4.5) for y, z in POST], "CH-756": [(66.6, 0, 0, 12)], "CH-756@2": [(77.8, 0, 0, 12)], "CH-772": [(8.3, y, SZ-24, 10.8) for y in SCREWS]+[(8.3, y, SZ-k, 5.4) for y in SCREWS for k in (0, 6, 12)]}
    def shot(title, off, size, view, fit=.62, names=True, apart=1):
        for p in P: p.apart = tuple(v/1000*k for v, k in zip(off.get(p.pn, (0, 0, 0)), (-1, 1, 1)))
        shift = {p.pn: [v*apart for v in p.apart] for p in P}
        ex = [([tuple(a+b for a, b in zip(v, shift[k])) for v in ring(*h)], dark) for k in holes if k in off for h in holes[k]] if apart else []
        if "CH-779-3" in off and apart: ex.append(([tuple(a+b for a, b in zip(at(160+40*math.cos(t*math.pi/14), 40*math.sin(t*math.pi/14), 88.4), shift["CH-779-3"])) for t in range(28)], dark))
        kit.draw(SUB, tmp, apart, only=set(off), view=view, size=size, title=title, names=names, extra=ex, fit=fit); im = Image.open(tmp).convert("RGB").copy()
        for p in P: p.apart = keep[p.pn]
        return im
    one = {"CH-772": (-250, 0, 0), "H-08020@plate": (-330, 0, 0), "CH-770": (-160, 0, 0), "H-06016@sector": (-160, 45, 0), "CH-771": (-85, -30, 0), "H-06016": (-150, -30, 0), "CH-761": (-45, 0, 0), "CH-751": (0, 0, 0), "R-20": (-20, 120, -20), "CH-753": (45, 0, 0), "D-12022": (50, 0, 0), "CH-760": (95, 0, 0), "CH-754": (100, 0, 0),
           "CH-755": (310, 0, 0), "CH-756": (335, 0, 0), "CH-755@2": (365, 0, 0), "CH-756@2": (390, 0, 0), "CH-755@3": (420, 0, 0), "CH-757": (360, 0, -55)}
    two = {"D-12022@drive": (-45, 0, 0), "CH-759": (0, 0, 90), "CH-758": (0, 0, 0), "CH-762": (50, 25, 40), "CH-753@2": (45, 0, 0), "CH-752": (110, 0, 0), "H-08020": (165, 0, 0), "CH-763": (140, 0, 0), "CH-764": (160, 0, 0), "CH-765": (180, 0, 0), "CH-766": (190, 0, 0), "CH-767": (235, 0, 0), "CH-768": (275, 0, 0), "CH-769": (315, 0, 0)}
    three = {"CH-773": (0, 0, 0), "D-08050": (0, 150, 25), "CH-778-2": (60, -170, -60), "CH-778-1": (200, 0, 60), "CH-779-4": (0, 110, -330), "CH-779-3": (0, 0, -230), "H-06016@top": (0, 0, -190), "CH-779-1": (0, 0, -125), "CH-779-2": (0, 0, -165), "CH-774-R": (-75, 0, 60), "CH-776": (-5, -20, 60), "CH-776@thumb": (-5, -20, 80), "CH-777": (-5, -20, 115), "CH-775": (-5, 40, 60), "D-06020": (35, 40, 60), "CH-774-L": (110, 0, 60), "H-06030": (160, 0, 60), "CH-778-3": (330, 40, -330), "W-10": (360, -60, -200), "H-10030": (390, -60, -200)}
    def sheet(rows, w, path):
        im = Image.new("RGB", (w, sum(r.size[1] for r in rows)), "white"); y = 0
        for r in rows: im.paste(r, (0, y)); y += r.size[1]
        im.save(path, quality=88)
    sheet([shot("1  Pivot, centring, sensor", one, (1700, 900), (-28, 20), .60), shot("2  Yoke, click, drag", two, (1700, 850), (-32, 20), .52), shot("3  Stick, grip, covers, wall", three, (1700, 1350), (-36, 20), .50)], 1700, os.path.join(kit.HERE, "sticks-apart.jpg"))
    shut = {p.pn: (0, 0, 0) for p in P}; gone = {"CH-752", "H-08020", "CH-763", "CH-764", "CH-765", "CH-766", "CH-767", "CH-768", "CH-769", "CH-779-1", "CH-779-2", "CH-779-3", "CH-779-4", "H-06016@top", "CH-778-3", "CH-774-L", "H-06030", "CH-753@2", "CH-778-2", "CH-757", "CH-778-1"}
    a = shot("Finished", shut, (850, 900), (-50, 24), .74, False, 0); real = {p.pn: p.placed for p in P}
    for p in P: p.placed = [where(q, 15) for q in p.placed]
    b = shot("Pushed forward, open: one arm goes along", {k: v for k, v in shut.items() if k not in gone}, (850, 900), (-68, 14), .74, False, 0)
    for p in P: p.placed = real[p.pn]
    im = Image.new("RGB", (1700, 900), "white"); im.paste(a, (0, 0)); im.paste(b, (850, 0)); im.save(os.path.join(kit.HERE, "sticks-together.jpg"), quality=88)
if __name__ == "__main__":
    pick = sys.argv[sys.argv.index("pick")+1:] if "pick" in sys.argv else ()
    if pick: sys.exit(bool(kit.check(SUB, pick=pick)))
    bad = kit.check(SUB); kit.table(SUB); own = sorted(swing()|hang())
    print(*(f"  FAIL {b}" for b in own), sep="\n") if own else print("The stick swings to both stops clear of everything. The unit goes in with the seat already there; both rail screws and the socket are in sight.")
    if "draw" in sys.argv: pictures()
    sys.exit(bool(bad or own))
