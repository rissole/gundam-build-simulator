"""The cockpit's inner door, shut, in robot axes: frame, latch, two gas springs, hinges. `python3 door.py [draw]`; the swing is checked at the end."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit
from kit import Piece, Page, Placed, Shape, box, rod, bar, prism
X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
AX = (1.03, 14.44)                            # hinge axis (y, z)
S0, ZT, ZB, ZC, ZL = 13.08, 14.398, 13.001, 13.92, 13.225   # latch shaft, then the rails: top, bottom, upper cross, lower cross
F0, F1 = 1.008, 1.048                         # back and front of the frame
sealx, sealt, sealb, g = .49, ZT+.011, ZB-.011, .0045
P, HOLES = [], {}
def add(*a, **k): p = Piece(*a, **k); P.append(p); return p
def turned(p, *places):                       # more of the same piece, turned half round: (offset, flip)
    p.placed += [Placed(p, o, f) for o, f in places]; return p
def screw(pn, page, pts, d, into, length, targets, mirror="", job="Holds it down", way=.05, name=None, holds="Its thread, started by hand", tool="torque wrench"):
    """Cap screw with the underside of its head at each point, pointing `into`; drills the targets."""
    r = d/2000; h = d/1000; p = pts[0]; back = tuple(-v for v in into)
    for q in pts:
        for s in ((1, -1) if mirror else (1,)):
            for t in targets: HOLES.setdefault(t, []).append(rod((s*q[0], q[1], q[2]), (s*into[0], into[1], into[2]), length+.002, r))
    return add(pn, name or f"M{d} screw", page, [rod(p, back, h, .8*h), rod(p, into, length, r)], job, "bolt", holds, [tuple(way*v for v in back)], at=[tuple(a-b for a, b in zip(q, p)) for q in pts], mirror=mirror, carry="pocket", tool=tool, mat="yellow" if d > 6 else "steel")

# --- frame -----------------------------------------------------------------------------------------------------------
def stile(s):
    b = lambda x0, x1, *r: box(*sorted((s*x0, s*x1)), *r)
    cut = [b(.470, .496, 1.018, 1.044, 12.9, 14.5), b(sealx-g, sealx+g, 1, 1.014, sealb-g, sealt+g)]+[b(.455, sealx+g, 1, 1.014, z-g, z+g) for z in (sealt, sealb)]
    return [b(.460, .500, F0, F1, ZB-.02, ZT+.02)], cut+[b(.455, .475, 1.018, 1.044, z-.016, z+.016) for z in (ZT, ZB, ZC, ZL)]
def rail(z, groove=None):
    return [box(-.46, .46, F0, F1, z-.02, z+.02)], [box(-.47, .47, 1.018, 1.044, z-.016, z+.016)]+([box(-.47, .47, 1, 1.014, groove-g, groove+g)] if groove else [])
a, c = stile(-1); add("CH-601-L", "Left side post", "posts", a, "Side of the frame; carries the seal groove", "press", "The door stand's two clamps", [(0, 0, .3)], c, carry="two-hand", made="aluminium section")
keys = lambda s, pg, w: add("CH-604" , "Rail key", pg, [box(.418, .470, 1.018, 1.044, z-.016, z+.016) for z in (ZB,)], "Joins a rail to a post", "press, then a cross pin", "Its tight socket in the post", [w], at=[(0, 0, z-ZB) for z in (ZB, ZL, ZC, ZT)], tool="mallet", made="aluminium", mat="steel")
k = keys(1, "posts", (-.08, 0, 0)); k.placed = [Placed(k, q.off, (-1, 1, 1)) for q in k.placed]+k.placed   # all eight keys are the same part
a, c = rail(ZB, sealb); r = add("CH-602", "End rail", "rails", a, "Top and bottom of the frame: one part, turned over", "slides on two keys, cross pins", "The keys", [(.12, 0, 0)], c, carry="two-hand", made="aluminium section"); turned(r, ((0, 0, ZT+ZB), (1, 1, -1)))
a, c = rail(ZL); add("CH-603", "Cross rail", "rails", a, "Carries the latch, screen and springs", "slides on two keys, cross pins", "The keys", [(.12, 0, 0)], c, at=((0, 0, 0), (0, 0, ZC-ZL)), carry="two-hand", made="aluminium section")
a, c = stile(1); add("CH-601-R", "Right side post", "second", a, "Closes the frame", "press", "Its four keys", [(.12, 0, 0)], c, carry="two-hand", tool="mallet", made="aluminium section")
pin = add("D-06030", "Drive pin", "pins", [rod((.430, 1.018, ZB+.011), Y, .030, .003)], "Locks a rail to its key", "driven pin", "A tap to start it", [(0, .04, 0)], at=[(0, 0, z-ZB) for z in (ZB, ZL, ZC, ZT-.022)], mirror="x", carry="pocket", tool="mallet", mat="steel")
for z in (ZB+.011, ZL+.011, ZC+.011, ZT-.011):
    for s in (1, -1):
        for t in ("CH-602", "CH-603"): HOLES.setdefault(t, []).append(rod((s*.430, 1.0, z), Y, .06, .003))
HOLES["CH-604"] = [rod((s*.430, 1.0, ZB+d), Y, .06, .003) for s in (1, -1) for d in (.011, -.011)]
# --- inner sheet, shaft bush, seal -----------------------------------------------------------------------------------
add("CH-605", "Inner sheet", "sheet", [box(-.476, .476, 1.004, 1.008, 13.007, 14.392)], "Closes the inside; makes the frame stiff", "bolt", "Two hooks of the stand", [(0, -.2, 0)], [rod((0, 1, S0), Y, .02, .012)]+[rod((s*.30, .9, ZC), Y, .2, .005) for s in (1, -1)], carry="two-hand", mat="cockpit", made="light sandwich sheet, 4 mm")
P[-1].add.append(rod((0, 1.008, 13.428), Y, .010, .009)); P[-1].cut.append(rod((0, .99, 13.428), Y, .04, .005))
screw("H-06012", "sheet", [(.467, 1.004, z) for z in (13.25, 13.70, 14.15)]+[(.2, 1.004, 14.386), (.2, 1.004, 13.013)], 6, Y, .012, ["CH-605", "CH-601-L", "CH-601-R", "CH-602"], "x", "Holds the inner sheet")
add("CH-607", "Shaft bush", "bush", [rod((0, .994, S0), Y, .007, .020, .008), rod((0, 1.001, S0), Y, .031, .012, .008)], "Carries the handle shaft through the sheet", "thread and nut", "Your hand, from inside", [(0, -.06, 0)], [rod((0, 1.024, S0), Y, .004, .0105)], mat="brass", made="bronze")
add("OR-026", "Seal ring 26", "bush", [rod((0, 1.001, S0), Y, .003, .0155, .0125)], "Keeps air in under the bush", "squeezed seal", "Pushed on the bush", [(0, -.06, 0)], carry="pocket", mat="rubber", made="rubber")
add("N-24", "Ring nut", "bush", [rod((0, 1.008, S0), Y, .012, .018, .012, m=6)], "Pulls the bush tight on the sheet", "thread", "Its thread", [(0, .08, 0)], carry="pocket", tool="torque wrench", mat="yellow")
add("OR-016", "Seal ring 16", "bush", [rod((0, 1.024, S0), Y, .004, .0105, .008)], "Seals the turning shaft", "squeezed seal", "Its groove in the bush", [(0, .06, 0)], carry="pocket", mat="rubber", made="rubber", label=True)
add("CH-606", "Door seal", "seal", [box(-sealx-g, sealx+g, 1.0, 1.014, z-g, z+g) for z in (sealt, sealb)]+[box(s*sealx-g, s*sealx+g, 1.0, 1.014, sealb, sealt) for s in (1, -1)], "Squeezes on the cockpit's front face all round", "pressed in a groove", "The groove grips it", [(0, -.12, 0)], mat="rubber", made="rubber, one loop")
# --- bolts -----------------------------------------------------------------------------------------------------------
sq = lambda x0, x1, e=0: box(x0, x1, 1.007-e, 1.023+e, 12.932-e, 12.948+e); top = ZB-.02
add("CH-608", "Bolt guide", "guides", [box(.150, .180, 1.002, 1.030, 12.922, top), box(.150, .180, 1.030, 1.048, 12.958, top)], "Holds a bolt straight", "bolt", "Your hand, under the bottom rail", [(0, 0, -.05)], [sq(.1, .2)], at=((0, 0, 0), (.172, 0, 0)), mirror="x", made="bronze", mat="brass")
screw("H-06025", "guides", [(x+d, 1.038, 12.958) for x in (.165, .337) for d in (-.008, .008)], 6, Z, .025, ["CH-602"], "x", "Holds a guide", way=.03)
P[-2].cut += [rod((.165+d, 1.038, 12.9), Z, .2, .003) for d in (-.008, .008)]
add("CH-610", "Bolt spring", "bolts", [rod((.180, 1.015, 12.94), X, .105, .0135, .0115)], "Throws the bolt out: the door snaps shut", "trapped on the bolt", "Your hand, between guide and block", [(0, 0, -.05)], mirror="x", carry="pocket", mat="steel", made="spring steel")
add("CH-611", "Push block", "bolts", [box(.285, .305, 1.0035, 1.030, 12.926, 12.954), box(.304, .312, 1.0035, 1.061, 12.926, 12.954), box(.287, .312, 1.055, 1.061, 12.930, 12.950)], "The rod moves the bolt by this", "driven pin", "Your hand, against the spring", [(0, 0, -.05)], [sq(.28, .32), rod((.295, 1.04, 12.94), Y, .04, .003), rod((.295, 1.015, 12.9), Z, .1, .003)], mirror="x", mat="steel")
add("CH-609", "Door bolt", "bolts", [sq(.160, .369), prism([(.369, 1.007), (.385, 1.023), (.369, 1.023)], "z", 12.932, 12.948)], "Goes through the cockpit's striker; the slope pushes it back as the door shuts", "slides in two guides", "The guides", [(-.28, 0, 0)], [rod((.295, 1.015, 12.9), Z, .1, .003)], mirror="x", mat="yellow", made="hard steel")
add("D-06030@block", "Drive pin", "bolts", [rod((.295, 1.015, 12.925), Z, .030, .003)], "Fixes the block to the bolt", "driven pin", "A tap to start it", [(0, 0, -.05)], mirror="x", carry="pocket", tool="mallet", mat="steel")
# --- gear ------------------------------------------------------------------------------------------------------------
add("CH-612", "Gear case", "case", [box(-.055, .055, 1.048, 1.052, 12.985, 13.222), box(-.055, .055, 1.052, 1.0645, S0+.0405, S0+.0565), box(-.055, .055, 1.052, 1.0645, S0-.0565, S0-.0405)], "Carries the gear; its two walls guide the racks", "bolt", "Two dowels on the rail", [(0, .15, 0)], [rod((0, 1, S0), Y, .1, .008)], made="cast aluminium")
screw("H-06012@case", "case", [(.042, 1.052, ZB), (.042, 1.052, 13.213)], 6, (0, -1, 0), .012, ["CH-612", "CH-602", "CH-603"], "x", "Holds the gear case")
add("CH-613", "Latch shaft", "gear", [rod((0, .980, S0), Y, .098, .008), rod((0, 1.052, S0), Y, .002, .012), box(-.0055, .0055, .970, .981, S0-.0055, S0+.0055), box(-.0055, .0055, 1.077, 1.088, S0-.0055, S0+.0055)], "Turns with either handle", "ring, bush, case", "Its collar stops on the case", [(0, .16, 0)], [rod((0, .969, S0), Y, .017, .004), rod((0, 1.072, S0), Y, .017, .004), box(-.0025, .0025, 1.0535, 1.0625, S0+.006, S0+.01)], mat="steel")
add("CH-614", "Drive key", "gear", [box(-.0025, .0025, 1.054, 1.062, S0+.006, S0+.0105)], "Makes gear and shaft turn as one", "key", "Its slot in the shaft", [(0, 0, .03)], carry="pocket", mat="brass", made="brass")
def tooth(t):
    u, v = (math.cos(t), math.sin(t)), (-math.sin(t), math.cos(t)); return prism([(q*u[0]+w*v[0], S0+q*u[1]+w*v[1]) for q, w in ((.0215, -.0031), (.0281, -.0013), (.0281, .0013), (.0215, .0031))], "y", 1.054, 1.062)
add("CH-615", "Gear, 16 teeth", "gear", [rod((0, 1.054, S0), Y, .008, .0222, .008)]+[tooth(math.pi*i/8) for i in range(16)], "Turns the handle's quarter turn into 40 mm of slide", "key, ring", "The shaft", [(0, .10, 0)], [box(-.0025, .0025, 1.05, 1.07, S0, S0+.0105)], mat="yellow", made="hard steel")
add("R-16", "Shaft ring 16", "gear", [rod((0, 1.0622, S0), Y, .0012, .011, .0075)], "Keeps the gear on", "spring ring", "Snaps in its groove", [(0, .05, 0)], carry="pocket", mat="steel", made="spring steel")
rt = [prism([(x-.0034, S0-.0290), (x-.0014, S0-.0229), (x+.0014, S0-.0229), (x+.0034, S0-.0290)], "y", 1.053, 1.063) for x in [.055-.01*i for i in range(8)]]
r = add("CH-616", "Rack", "racks", rt+[box(-.020, .113, 1.053, 1.063, S0-.0405, S0-.0288), box(.097, .113, 1.055, 1.061, S0-.035, S0+.008)], "Slides out as the gear turns", "slides in the case", "The case walls", [(0, .06, 0)], [rod((.105, 1.04, S0), Y, .04, .003)], mat="steel", made="hard steel"); turned(r, ((0, 0, 2*S0), (-1, 1, -1)))
add("CH-617", "Case lid", "racks", [box(-.055, .055, 1.0645, 1.0675, S0-.0565, S0+.0565)], "Keeps the racks in", "bolt", "The shaft through its hole", [(0, .06, 0)], [rod((0, 1.06, S0), Y, .02, .0085)])
screw("H-06012@lid", "racks", [(.045, 1.0675, S0+.0485), (.045, 1.0675, S0-.0485)], 6, (0, -1, 0), .012, ["CH-617", "CH-612"], "x", "Holds the lid")
# --- rods ------------------------------------------------------------------------------------------------------------
A, B = (.105, 1.058, S0), (.295, 1.058, 12.94); n = math.dist(A, B); U = tuple((b-a)/n for a, b in zip(A, B)); on = lambda t, dy=0: (A[0]+U[0]*t, A[1]+dy, A[2]+U[2]*t)
ends = [((A[0]+B[0], 0, A[2]+B[2]), (-1, 1, -1)), ((-A[0]-B[0], 0, A[2]+B[2]), (1, 1, -1))]
turned(add("CH-618", "Fork end", "rods", [bar(on(-.007, d), on(.016, d), .016, .004, Y) for d in (-.005, .005)]+[bar(on(.0145), on(.034), .016, .014, Y)], "Turn it on the rod to set how far the bolt reaches", "thread, lock nut", "Its thread", [tuple(.03*v for v in U)], [rod(on(.010), U, .03, .004), rod((A[0], 1.0, A[2]), Y, .1, .003)], mirror="x", carry="pocket", mat="steel"), *ends)
add("CH-619", "Latch rod", "rods", [rod(on(.020), U, n-.040, .004)], "Pushes the bolt", "thread, lock nut", "The two forks", [(0, .06, 0)], mirror="x", mat="steel")
turned(add("N-08", "M8 nut", "rods", [rod(on(.034), U, .0065, .0075, .004, m=6)], "Locks the fork where you set it", "thread", "Its thread", [tuple(.03*v for v in U)], mirror="x", carry="pocket", tool="torque wrench", mat="yellow"), *ends)
P[-3], P[-2] = P[-2], P[-3]
add("D-06018", "Fork pin", "join", [rod((A[0], 1.047, A[2]), Y, .019, .003), rod((A[0], 1.065, A[2]), Y, .002, .005)], "Joins a rod to its rack or block", "pin with split pin", "Its head", [(0, .04, 0)], at=((0, 0, 0), (B[0]-A[0], 0, B[2]-A[2])), mirror="x", carry="pocket", mat="yellow")
add("P-02012", "Split pin", "join", [rod((A[0], 1.0488, A[2]-.006), Z, .012, .001)], "Keeps the fork pin in", "bent split pin", "Bend its legs", [(0, 0, -.02)], at=((0, 0, 0), (B[0]-A[0], 0, B[2]-A[2])), mirror="x", carry="pocket", mat="steel")
P[-2].cut.append(rod((A[0], 1.0488, A[2]-.01), Z, .02, .001))
# --- handles, covers -------------------------------------------------------------------------------------------------
hd = [rod((0, 1.078, S0), Y, .020, .024), box(-.016, .016, 1.080, 1.096, S0+.015, S0+.120), box(-.024, .024, 1.078, 1.098, S0+.105, S0+.147)]
def handle(pg, flip, name="Handle"):
    p = add("CH-620", name, "inside", hd, "Turns the latch; the same handle on both faces", "square, end screw", "The square on the shaft", [(0, .06, 0)], [box(-.0055, .0055, 1.07, 1.1, S0-.0055, S0+.0055), rod((0, 1.088, S0), Y, .02, .0095)], mat="yellow", made="cast steel"); return p
h = handle("inside", 0); h.placed = [Placed(h, (0, 2.058, 0), (-1, -1, 1))]
HO = Piece("CH-620", "Handle", "outside", hd, h.job, h.joint, h.holds, [(0, .06, 0)], h.cut, mat="yellow", made="cast steel")   # the outside one, same number
s1 = add("H-08012", "M8 screw", "inside", [rod((0, 1.088, S0), Y, .008, .0065), rod((0, 1.088, S0), (0, -1, 0), .012, .004)], "Clamps the handle on the shaft", "bolt", "Its thread, started by hand", [(0, .05, 0)], carry="pocket", tool="torque wrench", mat="yellow"); s1.placed = [Placed(s1, (0, 2.058, 0), (-1, -1, 1))]
boss = [(.48, ZB), (.48, 13.213), (.25, 13.213)]
add("CH-621", "Latch cover", "cover", [box(-.497, .497, 1.048, 1.077, 12.908, 13.229)], "Closes over the latch works", "bolt", "Two pegs of the frame", [(0, .2, 0)], [], carry="two-hand", mat="cockpit", made="aluminium, 3 mm")
hollow = box(-.494, .494, 1.04, 1.074, 12.911, 13.226); bs = [rod((s*x, 1.048, z), Y, .026, .009) for x, z in boss for s in (1, -1)]
P[-1].cut = [Shape(hollow.lo, hollow.hi, lambda p: min(hollow.depth(p), *(-b.depth(p) for b in bs)), hollow.faces), rod((0, 1.07, S0), Y, .02, .010)]+[rod((s*x, 1.067, z), Y, .02, .0055) for x, z in boss for s in (1, -1)]
screw("H-06025@cover", "cover", [(x, 1.067, z) for x, z in boss], 6, (0, -1, 0), .025, ["CH-621", "CH-601-L", "CH-601-R", "CH-602", "CH-603"], "x", "Holds the latch cover")
# --- hinge arms, spring feet, outer skin, padding, studs --------------------------------------------------------------
add("CH-627", "Hinge bush", "arms", [rod((.324, *AX), X, .031, .010, .008)], "The door turns on this", "press", "Its tight bore", [(-.06, 0, 0)], at=((0, 0, 0), (.081, 0, 0)), mirror="x", carry="pocket", tool="mallet", mat="brass", made="bronze")
add("CH-626", "Hinge arm", "arms", [rod((.324, *AX), X, .031, .020), box(.324, .355, 1.036, 1.056, 14.4185, 14.440), box(.324, .355, 1.048, 1.056, 14.380, 14.440)], "Hangs the door on the hinge pin", "bolt", "Your hand, on the top rail", [(0, .10, 0)], [rod((.3, *AX), X, .1, .010)], at=((0, 0, 0), (.081, 0, 0)), mirror="x")
P[-1], P[-2] = P[-2], P[-1]
screw("H-06012@arm", "arms", [(x, 1.056, z) for x in (.3395, .4205) for z in (14.389, 14.408)], 6, (0, -1, 0), .012, ["CH-602"], "x", "Holds a hinge arm"); P[-2].page = P[-3].page
[p.cut.extend(rod((.3395, 1.0, z), Y, .1, .003) for z in (14.389, 14.408)) for p in P if p.pn == "CH-626"]
D, F = (.38, 1.067, ZC), (.38, 1.056, 14.478); L = math.dist(D, F); u = tuple((b-a)/L for a, b in zip(D, F)); at = lambda s: tuple(p+s*v for p, v in zip(D, u))
add("CH-631", "Spring foot", "feet", [box(.342, .418, 1.048, 1.052, ZC-.018, ZC+.018)]+[q for x in (.362, .390) for q in (box(x, x+.008, 1.052, 1.067, ZC-.012, ZC+.012), rod((x, *D[1:]), X, .008, .012))], "Joins a gas spring to the door", "bolt", "Your hand", [(0, .10, 0)], [rod((.3, *D[1:]), X, .2, .005)], mirror="x")
screw("H-06012@foot", "feet", [(.350, 1.052, ZC), (.410, 1.052, ZC)], 6, (0, -1, 0), .012, ["CH-631", "CH-603"], "x", "Holds a spring foot")
add("CH-625", "Screen stud", "feet", [rod((.30, .994, ZC), Y, .024, .005), rod((.30, .990, ZC), Y, .004, .009), rod((.30, 1.0, ZC), Y, .004, .010)], "The main screen hangs on two and locks under the third", "thread", "Its thread", [(0, -.05, 0)], at=((0, 0, 0), (-.60, 0, 0), (-.30, 0, 13.428-ZC)), carry="pocket", mat="yellow")
[HOLES.setdefault("CH-603", []).append(rod((s*.30, 1.0, ZC), Y, .019, .005)) for s in (1, -1)]
sk = [(.48, z) for z in (13.40, 13.80, 14.20)]+[(.15, ZC), (.2, 13.2375)]
add("CH-622", "Outer skin", "skin", [box(-.497, .497, 1.048, 1.052, 13.230, 14.376)], "Closes the outside; two gaps for the gas springs", "bolt", "The latch cover's top edge", [(0, .2, 0)], [box(*sorted((s*.334, s*.426)), 1, 1.1, ZC-.032, 14.4) for s in (1, -1)]+[rod((s*.48, 1, 13.62), Y, .1, .006) for s in (1, -1)], carry="two-hand", mat="cockpit", made="light sandwich sheet, 4 mm")
screw("H-06012@skin", "skin", [(x, 1.052, z) for x, z in sk], 6, (0, -1, 0), .012, ["CH-622", "CH-601-L", "CH-601-R", "CH-603"], "x", "Holds the skin")
add("CH-624", "Pad clip", "pads", [rod((.24, .990, 13.10), Y, .024, .004), rod((.24, .990, 13.10), Y, .004, .009)], "Snaps through the inner sheet", "snap", "Its slot in the pad", [(0, -.05, 0)], at=((0, 0, 0), (.17, 0, .17), (-.18, 0, .98), (-.01, 0, 1.15)), mirror="x", carry="pocket", mat="ivory", made="nylon")
add("CH-623", "Pad", "pads", [box(.20, .45, .965, 1.004, 13.05, 13.32)], "Nothing hard to hit your knees or head on", "snap clips", "The clips", [(0, -.10, 0)], [rod((.24, .98, 13.10), Y, .03, .0095), rod((.41, .98, 13.27), Y, .03, .0095)], at=((0, 0, 0), (-.18, 0, .98)), mirror="x", mat="leather", made="foam in cloth")
HOLES.setdefault("CH-605", []).extend(rod((s*x, 1, z), Y, .02, .004) for s in (1, -1) for x, z in ((.24, 13.10), (.41, 13.27), (.06, 14.08), (.23, 14.25)))
# --- gas springs: they pull, so the rod is out while the door is shut ----------------------------------------------------
al = lambda s, r=.0: tuple(s*v for v in u)
eye = lambda q: rod((.370, *q[1:]), X, .020, .012)
add("CH-635", "Spring rod", "piston", [rod(at(.175), u, L-.211, .008), rod(at(.143), u, .033, .004)], "Comes out as the door shuts", "thread, nut", "Soft jaws of the bench vice", [al(.2)], mirror="x", mat="steel", made="polished steel")
add("CH-634", "Piston", "piston", [rod(at(.155), u, .020, .0150)], "Gas on one side pulls the rod in", "thread, nut", "The step on the rod", [al(-.06)], [rod(at(.15), u, .03, .004), Shape(*[(lambda q: getattr(q, k))(rod(at(.162), u, .006, .0165, .0125)) for k in ("lo", "hi", "depth", "faces")])], mirror="x", mat="brass", made="bronze")
add("N-08@piston", "M8 nut", "piston", [rod(at(.1485), u, .0065, .0075, .004, m=6)], "Holds the piston on", "thread", "Its thread", [al(-.05)], mirror="x", carry="pocket", tool="torque wrench", mat="yellow")
add("OR-026@piston", "Seal ring 26", "piston", [rod(at(.162), u, .006, .0155, .0125)], "Keeps the gas on its side", "squeezed seal", "Its groove", [al(-.06)], mirror="x", carry="pocket", mat="rubber", made="rubber")
add("CH-632", "Spring tube", "tube", [rod(at(.032), u, .330, .018, .0155)], "Holds the gas", "thread", "The piston inside", [al(-.40)], [rod((.34, *at(.325)[1:]), X, .04, .005)], mirror="x", mat="dark", made="steel tube")
add("CH-633", "Tube cap", "tube", [eye(D), rod(at(.008), u, .015, .010), rod(at(.022), u, .010, .018), rod(at(.032), u, .010, .0155)], "Closes the tube; its eye goes on the door", "thread", "Its thread", [al(-.06)], [rod((.3, *D[1:]), X, .2, .005)], mirror="x", mat="frame")
add("OR-016@gland", "Seal ring 16", "gland", [rod(at(.345), u, .005, .0105, .008)], "Seals the sliding rod", "squeezed seal", "Its groove in the nut", [al(.25)], mirror="x", carry="pocket", mat="rubber", made="rubber")
add("OR-026@gland", "Seal ring 26", "gland", [rod(at(.353), u, .005, .0155, .0125)], "Seals the nut in the tube", "squeezed seal", "Its groove on the nut", [al(.25)], mirror="x", carry="pocket", mat="rubber", made="rubber")
add("CH-636", "Rod nut", "gland", [rod(at(.337), u, .025, .0155), rod(at(.362), u, .010, .018, m=6)], "Closes the tube round the rod", "thread", "The rod through it", [al(.22)], [rod(at(.33), u, .05, .008), rod(at(.345), u, .005, .0105), Shape(*[(lambda q: getattr(q, k))(rod(at(.353), u, .005, .0165, .0125)) for k in ("lo", "hi", "depth", "faces")])], mirror="x", tool="torque wrench", mat="brass", made="bronze")
add("CH-638", "Gas valve", "charge", [rod((.3445, *at(.325)[1:]), X, .020, .005)], "Lets gas in and holds it", "thread", "Its thread", [(-.05, 0, 0)], mirror="x", carry="pocket", tool="torque wrench", mat="yellow", made="valve", ready="A sealed valve, 20 mm long; bought like a tyre valve")
add("CH-637", "Rod eye", "charge", [eye(F), rod(at(L-.050), u, .042, .011)], "Joins the rod to the cockpit's hinge plate", "thread", "Its thread", [al(.08)], [rod((.3, *F[1:]), X, .2, .005), rod(at(L-.06), u, .025, .008)], mirror="x")
# --- hanging ----------------------------------------------------------------------------------------------------------
add("CH-628", "Hinge plate", "plates", [box(.30, .46, 1.0, 1.010, 14.430, 14.510)]+[q for x in (.300, .4385) for q in (rod((x, *AX), X, .0215, .020), box(x, x+.0215, 1.005, 1.030, 14.430, 14.448))]+[q for x in (.362, .390) for q in (box(x, x+.008, 1.008, 1.056, F[2]-.012, F[2]+.012), rod((x, *F[1:]), X, .008, .012))], "Fixed half of the hinge; its ears take a gas spring", "bolt", "Your hand, on its seat", [(0, 0, .08)], [rod((.29, *AX), X, .2, .008), rod((.3, *F[1:]), X, .2, .005)]+[rod((x, .99, 14.47), Y, .03, .005) for x in (.34, .42)], mirror="x")
add("W-10", "M10 washer", "plates", [rod((.34, 1.010, 14.47), Y, .002, .010, .005)], "Spreads the screw's load", "bolt", "On the screw", [(0, .05, 0)], at=((0, 0, 0), (.08, 0, 0)), mirror="x", carry="pocket", mat="steel")
screw("H-10025", "plates", [(.34, 1.012, 14.47), (.42, 1.012, 14.47)], 10, (0, -1, 0), .025, [], "x", "Holds a hinge plate on the cockpit")
add("CH-630", "Thrust washer", "hang", [rod((.3215, *AX), X, .0025, .016, .008)], "Keeps steel off steel as the door turns", "trapped by the pin", "Grease in the gap", [(0, .05, 0)], at=((0, 0, 0), (.1145, 0, 0)), mirror="x", carry="pocket", mat="brass", made="bronze")
add("CH-629", "Hinge pin", "hang", [rod((.294, *AX), X, .166, .008), rod((.460, *AX), X, .006, .011)], "The door turns on it", "pin with ring", "Its head", [(.20, 0, 0)], mirror="x", mat="yellow", made="hard steel")
add("R-16@hinge", "Shaft ring 16", "hang", [rod((.2965, *AX), X, .0012, .011, .0075)], "Keeps the hinge pin in", "spring ring", "Snaps in its groove", [(-.04, 0, 0)], mirror="x", carry="pocket", mat="steel", made="spring steel")
two = ((0, 0, 0), (0, F[1]-D[1], F[2]-D[2]))
add("D-10046", "Spring pin", "springs", [rod((.355, *D[1:]), X, .043, .005), rod((.398, *D[1:]), X, .004, .008)], "Joins a gas spring to its ears", "pin with ring", "Its head", [(.05, 0, 0)], at=two, mirror="x", carry="pocket", mat="yellow")
add("R-10", "Shaft ring 10", "springs", [rod((.3580, *D[1:]), X, .001, .0085, .0045)], "Keeps the spring pin in", "spring ring", "Snaps in its groove", [(-.03, 0, 0)], at=two, mirror="x", carry="pocket", mat="steel", made="spring steel")
# the outside handle: same numbers as the inside one, so it goes in as further places of them, on its own page
h2 = add("H-08012@out", "M8 screw", "outside", s1.add, s1.job, s1.joint, s1.holds, [(0, .05, 0)], carry="pocket", tool="torque wrench", mat="yellow")
class Second(Piece): pass
HO.pn = "CH-620"; HO.placed[0].key = "CH-620"
def shifted(q, f): return Shape(q.lo, q.hi, lambda p: q.depth(f(p)), q.faces)
HOLES["CH-602"] += [shifted(q, lambda p: (p[0], p[1], ZT+ZB-p[2])) for q in HOLES["CH-602"]]      # one part, drilled for both ends
HOLES["CH-603"] += [shifted(q, lambda p: (p[0], p[1], p[2]+ZC-ZL)) for q in HOLES["CH-603"]]      # one part, drilled for both places
for p in P: p.cut += HOLES.get(p.pn, [])
for p in [q for q in P if q.pn in ("CH-631",)]: p.way = [(0, 0, -.06), (0, 0, 0)]; p.apart = (0, .1, 0)
P.append(HO); HO.pn = "CH-620@out"            # the kit doesn't know CH-...@place yet; the number is CH-620
G = lambda i, t, c, w, tell, see, **k: Page(i, t, c, w, tell, see, **k)
pages = [
 G("piston", "Rod and piston", "screw in", "bench", "Nut the piston onto the rod first.", "A rod with a bronze piston and one black ring"),
 G("tube", "Tube and cap", "slide", "bench", "Slide the piston into the tube first.", "The rod slides like a pump"),
 G("gland", "Rod nut", "wind on", "bench", "Tighten the rod nut first.", "The tube is closed; the rod drags on its seal"),
 G("charge", "Fill with gas", "plug", "bench", "Fill both gas springs first.", "Push the bench's gas hose on: hiss, and the rod pulls itself in", extra=45),
 G("posts", "Posts and keys", "mallet", "bench", "Drive the rail keys into both posts first.", "Four keys stick out of each post", waits=[]),
 G("rails", "Four rails", "slide", "bench", "Slide on all four rails first.", "A comb, open on the right"),
 G("second", "Second post", "push together", "bench", "Push on the right side post first.", "The comb becomes a frame"),
 G("pins", "Cross pins", "mallet", "bench", "Drive all eight cross pins first.", "Eight pin heads flush; the frame stops wobbling"),
 G("sheet", "Inner sheet", "bolts", "bench", "Bolt on the inner sheet first.", "The frame is square and stiff"),
 G("bush", "Shaft bush", "screw in", "bench", "Tighten the ring nut on the shaft bush first.", "One round bronze hole through the sheet"),
 G("seal", "Door seal", "press", "bench", "Press in the door seal first.", "A black line all round; press it in from corner to corner", extra=30),
 G("guides", "Bolt guides", "bolts", "bench", "Bolt on all four bolt guides first.", "Four square holes in one line under the frame"),
 G("bolts", "Bolts and springs", "slide", "bench", "Pin both bolts to their push blocks first.", "Push a bolt in; it jumps back out"),
 G("case", "Gear case", "bolts", "bench", "Bolt on the gear case first.", "An open case round the shaft hole"),
 G("gear", "Shaft, key and gear", "key and ring", "bench", "Snap the ring on the shaft first.", "Turn the shaft: the gear turns with it"),
 G("racks", "Two racks", "drop in, mark to mark", "bench", "Bolt the lid on the gear case first.", "Turn the gear: one rack goes left, one right"),
 G("rods", "Latch rods", "wind on", "bench", "Wind both forks onto each latch rod first.", "Two rods, a fork and a nut on each end"),
 G("join", "Join the rods", "pin", "bench", "Pin both latch rods first.", "Gear, racks, rods and bolts are one machine"),
 G("inside", "Inside handle", "bolts", "bench", "Screw on the inside handle first.", "Handle up: bolts out", kind="build"),
 G("throw", "Throw the bolts", "turn", "bench", "Throw the bolts once first.", "Handle over: both bolts draw in together. Let go: they snap out and the handle jumps up. Wind a fork if one bolt is short", kind="test", extra=60),
 G("cover", "Latch cover", "bolts", "bench", "Bolt on the latch cover first.", "Only the bolt noses and the shaft still show"),
 G("outside", "Outside handle", "push on", "bench", "Screw on the outside handle first.", "Both handles point up and turn as one"),
 G("arms", "Hinge arms", "bolts", "bench", "Bolt on all four hinge arms first.", "Four arms along the top edge, one line of holes"),
 G("feet", "Spring feet and screen studs", "screw in", "bench", "Screw in both spring feet and the three studs first.", "Two forked feet outside, three mushroom studs inside"),
 G("skin", "Outer skin", "bolts", "bench", "Bolt on the outer skin first.", "The door looks like a door; two gaps wait for the springs"),
 G("pads", "Padding", "snap", "bench", "Snap on all four pads first.", "Soft inside, except where the screen goes"),
 G("plates", "Hinge plates", "bolts", "floor", "Bolt both hinge plates to the cockpit first.", "Two plates over the front opening", waits=["pads"]),
 G("hang", "Hang the door", "crane", "floor", "Push in both hinge pins first.", "The door comes in level, arms between the plates' eyes; two pins and it hangs", extra=60),
 G("springs", "Fit the gas springs", "pin", "floor", "Pin both gas springs first.", "Four pins; unhook the crane and the door stays level", waits=["hang", "charge"]),
 G("shut", "Shut the door", "swing", "floor", "Swing the cockpit door shut once first.", "Pull down: clack. Turn the handle: the door rises by itself", kind="test", extra=40),
]
def holed(shape, *cuts): return Shape(shape.lo, shape.hi, lambda p: min(shape.depth(p), *(-c.depth(p) for c in cuts)), shape.faces)
m10 = [rod((s*x, .9, 14.47), Y, .2, .005) for s in (1, -1) for x in (.34, .42)]
HULL = [holed(box(-.70, .70, .92, 1.0, 14.40, 14.75), *m10), box(-.70, .70, .92, 1.0, 12.55, 13.0), box(-.70, -.48, .92, 1.0, 13.0, 14.4), box(.48, .70, .92, 1.0, 13.0, 14.4)]
STRIKE = [holed(box(*sorted((s*.356, s*.364)), 1.0, 1.03, 12.920, 12.960), box(-1, 1, 1.005, 1.025, 12.930, 12.950)) for s in (1, -1)]
TUNNEL = [box(-.60, .60, 1.12, 2.11, 14.50, 14.65), box(-.60, .60, 1.12, 2.0, 12.82, 12.90), box(-.60, -.56, 1.12, 2.0, 12.86, 14.54), box(.56, .60, 1.12, 2.0, 12.86, 14.54)]
FITS = [("OR-016", "CH-607", "squeezed seal"), ("OR-016", "CH-613", "squeezed seal"), ("OR-026", "CH-607", "squeezed seal"), ("OR-026@piston", "CH-634", "squeezed seal"), ("OR-026@piston", "CH-632", "squeezed seal"), ("OR-016@gland", "CH-636", "squeezed seal"), ("OR-016@gland", "CH-635", "squeezed seal"),
        ("OR-026@gland", "CH-636", "squeezed seal"), ("OR-026@gland", "CH-632", "squeezed seal"), ("R-16", "CH-613", "ring in its groove"), ("R-16@hinge", "CH-629", "ring in its groove"), ("R-10", "D-10046", "ring in its groove")]
WORKS = ["CH-609", "CH-611", "D-06030@block", "CH-616", "CH-618", "CH-619", "N-08", "D-06018", "P-02012"]
SUB = kit.Sub("door", "Cockpit door", (601, 649), (-.50, .50, .92, 1.10, 12.90, 14.52), pages, P, FITS, HULL+STRIKE+TUNNEL, moves=[
    ("handle turned: bolts drawn in 40 mm", WORKS, lambda t: (-.04*t, 0, 0), ["CH-610", "CH-615"])], view=(35, 14))

# --- the swing: everything on the door turns about the hinge pin, the springs follow their two pins ----------------------
class Turn:
    """A placed piece turned by `a` about the X axis through c=(y,z), then moved by o."""
    def __init__(s, q, a, c, o=(0, 0, 0), first=(0, 0, 0)):
        s.q, s.a, s.c, s.o, s.f, s.key = q, a, c, o, first, q.key; pts = [s.out((x+first[0], y+first[1], z+first[2])) for x in (q.lo[0], q.hi[0]) for y in (q.lo[1], q.hi[1]) for z in (q.lo[2], q.hi[2])]
        s.lo, s.hi = tuple(min(p[i] for p in pts) for i in range(3)), tuple(max(p[i] for p in pts) for i in range(3))
    def out(s, p): y, z, k, n = p[1]-s.c[0], p[2]-s.c[1], math.cos(s.a), math.sin(s.a); return (p[0]+s.o[0], s.c[0]+y*k-z*n+s.o[1], s.c[1]+z*k+y*n+s.o[2])
    def depth(s, p, o=(0, 0, 0)):
        y, z, k, n = p[1]-o[1]-s.o[1]-s.c[0], p[2]-o[2]-s.o[2]-s.c[1], math.cos(s.a), math.sin(s.a); return s.q.depth((p[0]-o[0]-s.o[0], s.c[0]+y*k+z*n, s.c[1]+z*k-y*n), s.f)
FIX = {"CH-628", "W-10", "H-10025", "CH-630", "CH-629", "R-16@hinge"}; ROD = {"CH-635", "CH-634", "N-08@piston", "OR-026@piston", "CH-637"}; TUBE = {"CH-632", "CH-633", "OR-016@gland", "OR-026@gland", "CH-636", "CH-638"}
def swing(steps=30):
    every = [q for p in P for q in p.placed]+Piece("CH-681", "Main screen", "x", [box(-.42, .42, .920, .989, 13.35, 14.0)], "x", "x", "x").placed; pins = {id(q) for p in P if p.pn in ("D-10046", "R-10") for q in p.placed if q.off[2] > .1}
    walls = [kit._Wall(w, n) for w, n in zip(HULL+STRIKE+TUNNEL, ["cockpit front"]*4+["striker"]*2+["hatch tunnel"]*4)]; bad, low = set(), None
    for i in range(1, steps+1):
        t = math.pi/2*i/steps; r = lambda y, z: (AX[0]+(y-AX[0])*math.cos(t)-(z-AX[1])*math.sin(t), AX[1]+(z-AX[1])*math.cos(t)+(y-AX[0])*math.sin(t))
        d = r(D[1], D[2]); turn = math.atan2(F[2]-d[1], F[1]-d[0])-math.atan2(F[2]-D[2], F[1]-D[1]); G = {"fix": walls, "door": [], "rod": [], "tube": []}; low = math.dist(d, F[1:])
        for q in every:
            if q.key in FIX or id(q) in pins: G["fix"].append(q)
            elif q.key in TUBE: G["tube"].append(Turn(q, turn, D[1:], (0, d[0]-D[1], d[1]-D[2])))
            elif q.key in ROD: G["rod"].append(Turn(q, turn, F[1:]))
            else: G["door"].append(Turn(q, t, AX, first=(-.04*q.flip[0]*(1 if q.piece.pn not in ("CH-618", "N-08", "CH-616") else (1 if (q.lo[0] > 0) == (q.flip[0] > 0) else -1)), 0, 0) if q.key in WORKS else (0, 0, 0)))
        for a, b in (("door", "fix"), ("tube", "fix"), ("rod", "fix"), ("tube", "door"), ("rod", "door"), ("rod", "tube")):
            for p in G[a]:
                for q in G[b]:
                    if frozenset((p.key, q.key)) in {frozenset(f[:2]) for f in FITS} | {frozenset(("D-10046", k)) for k in ("CH-628", "CH-637", "CH-633", "CH-631")} or (p.key, q.key) in bad: continue
                    v = kit.meet(p, q, (0, 0, 0), 250)
                    if v: bad.add((p.key, q.key)); print(f"  FAIL swing {90*i/steps:.0f} deg: {p.key} {p.q.piece.name} meets {q.key} by {v*1000:.0f} mm")
    print(f"  Swing: {'clear' if not bad else str(len(bad))+' clashes'} over 90 degrees; springs {L:.3f} m shut, {low:.3f} m open, {1000*(L-low):.0f} mm of travel"); return bad
def lift(mass=40, arm=.74, force=4200, more=1.4):
    """Do the springs lift the door? Turning force of both springs less the door's weight, at 5..90 degrees."""
    for deg in (5, 20, 45, 70, 90):
        t = math.radians(deg); y, z = D[1]-AX[0], D[2]-AX[1]; d = (y*math.cos(t)-z*math.sin(t), z*math.cos(t)+y*math.sin(t)); f = (F[1]-AX[0], F[2]-AX[1]); n = math.dist(d, f)
        pull = force*(1+(more-1)*(n-.494)/.064); up = 2*pull*abs(d[0]*(f[1]-d[1])-d[1]*(f[0]-d[0]))/n; print(f"  {deg:2d} deg: springs {up:4.0f} Nm, weight {mass*9.81*arm*math.sin(t):4.0f} Nm")
def again(x, piece): y = object.__new__(Placed); y.__dict__.update(x.__dict__); y.piece = piece; return y
def panels(sub, path, groups, across=2, size=(1300, 980)):
    """One picture made of several: (title, part numbers, view, {part number: offset}, one side only, how much of the width it fills)."""
    from PIL import Image
    ims = []
    for n, (title, pns, view, off, half, fit) in enumerate(groups):
        ps = []
        for p in sub.pieces:
            if p.pn not in pns: continue
            q = object.__new__(Piece); q.__dict__.update(p.__dict__); q.apart = off.get(p.pn, (0, 0, 0)); q.placed = [again(x, q) for x in p.placed if not half or x.lo[0]+x.hi[0] > 0]; ps.append(q)
        t = kit.Sub(sub.name, title, sub.numbers, sub.room, sub.pages, ps)
        im = os.path.join(os.environ.get("TMPDIR", "/tmp"), f"{sub.name}-{n}.jpg"); kit.draw(t, im, 1, view=view, size=size, title=title, fit=fit); ims.append(Image.open(im).copy()); os.remove(im)
    w, h = size; out = Image.new("RGB", (w*across, h*math.ceil(len(ims)/across)), (255, 255, 255))
    for n, im in enumerate(ims): out.paste(im, (n % across*w, n//across*h))
    out.save(path, quality=84)
FRAME = {"CH-601-L": (-.16, 0, 0), "CH-601-R": (.16, 0, 0), "CH-602": (0, 0, -.10), "CH-603": (0, 0, 0), "CH-604": (.07, 0, 0), "D-06030": (0, .10, 0), "CH-605": (0, -.45, 0), "H-06012": (0, -.53, 0), "CH-606": (0, -.22, 0), "CH-622": (0, .40, 0), "H-06012@skin": (0, .48, 0),
         "CH-621": (0, .40, -.10), "H-06025@cover": (0, .48, -.10), "CH-623": (0, -.72, 0), "CH-624": (0, -.62, 0), "CH-625": (0, -.86, 0)}
LATCH = {"CH-620": (0, .30, 0), "H-08012": (0, .36, 0), "CH-607": (0, -.13, 0), "OR-026": (0, -.09, 0), "N-24": (0, -.07, 0), "OR-016": (0, -.045, 0), "CH-612": (0, 0, 0), "H-06012@case": (0, .05, 0), "CH-613": (0, .13, 0), "CH-614": (0, .13, .06), "CH-615": (0, .24, 0), "R-16": (0, .29, 0),
         "CH-616": (.02, .20, -.09), "CH-617": (0, .36, 0), "H-06012@lid": (0, .41, 0), "CH-620@out": (0, .46, 0), "H-08012@out": (0, .52, 0), "CH-608": (0, 0, -.02), "H-06025": (0, 0, -.09), "CH-610": (.06, 0, -.16), "CH-611": (.10, .08, -.10), "D-06030@block": (.10, .08, -.16), "CH-609": (.20, 0, -.22),
         "CH-619": (.10, .20, .06), "CH-618": (.07, .20, .085), "N-08": (.085, .20, .073), "D-06018": (.07, .30, .085), "P-02012": (.07, .16, .06)}
k = lambda v: tuple(v*q for q in u)
SPRING = {"CH-633": k(-.16), "CH-632": k(-.10), "N-08@piston": k(.24), "CH-634": k(.29), "OR-026@piston": (.05, 0, .29), "CH-635": k(.34), "OR-016@gland": k(.62), "OR-026@gland": (.05, 0, .62), "CH-636": k(.66), "CH-637": k(.60), "CH-638": (-.06, 0, -.10)}
HINGE = {"CH-628": (0, 0, 0), "W-10": (0, .05, 0), "H-10025": (0, .10, 0), "CH-630": (0, .07, -.03), "CH-629": (.16, 0, 0), "R-16@hinge": (-.05, 0, 0), "CH-626": (0, .10, -.09), "CH-627": (0, .19, -.09), "H-06012@arm": (0, .17, -.12), "CH-631": (0, .03, .33), "H-06012@foot": (0, .10, .33), "D-10046": (.09, .03, .33), "R-10": (-.06, .03, .33)}
if __name__ == "__main__":
    if "swing" in sys.argv: lift(); sys.exit(bool(swing()))
    if "draw" in sys.argv:
        panels(SUB, os.path.join(kit.HERE, "door-apart.jpg"), [("1  Frame, seal, sheets, padding", set(FRAME), (58, 14), FRAME, False, .60), ("2  Latch", set(LATCH), (58, 20), LATCH, False, .62),
               ("3  Gas spring (build two)", set(SPRING), (62, 8), SPRING, True, .62), ("4  Hinge and spring foot (two of each)", set(HINGE), (52, 20), HINGE, True, .60)])
        kit.draw(SUB, os.path.join(kit.HERE, "door-together.jpg"), 0, names=False, size=(1100, 900)); sys.argv.remove("draw")
    kit.main(SUB)
