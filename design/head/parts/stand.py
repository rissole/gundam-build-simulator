#!/usr/bin/env python3
"""The stand the head is built on: a short column whose top copies the robot's neck. Workshop gear, it stands ready; the pages are its assembly for the modeller. Robot axes, metres: the floor lies at FLOOR."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit
from kit import Page, Piece, Sub, box, hexa, prism, rod
SEAT, LIFT = 15.40, .75                                   # top of the flange on the neck; how high it stands over the floor here
FLOOR = SEAT-LIFT                                         # 14.65
Z, UP = (0, 0, 1), lambda z: (0, 0, z)
NECK = [(x, y) for x in (.27, -.27) for y in (.27, -.27)] # the head's four long screws, as in the neck
W, T = .18, .016                                          # half the column's width; its wall
FOOT, CAP = (FLOOR+.012, FLOOR+.052), (SEAT-.070, SEAT-.040)   # foot and cap plate, bottom and top
A = [(x, y) for x in (.40, -.40) for y in (.40, -.40)]+[(x, y) for x, y in ((.40, 0), (-.40, 0), (0, .40), (0, -.40))]       # anchors
CAPS = [(x, y) for x in (.135, -.135) for y in (.135, -.135)]
RING = [(.205, .085), (.205, -.085), (-.205, .085), (-.205, -.085), (.085, .205), (-.085, .205), (.085, -.205), (-.085, -.205)]
PORT = (-.095, FOOT[1]+.12, .055)                          # hole for the neck cable in the column's rear wall, beside its web: x, z, radius
def gusset(s, ax):
    """A web on one side of the column, from its foot to the cap plate, clear of the anchor beside it; ax 0: along X, 1: along Y."""
    q = [(s*(W+.001), FOOT[1]), (s*.335, FOOT[1]), (s*.335, FOOT[1]+.05), (s*.225, CAP[0]), (s*(W+.001), CAP[0])]
    return prism(q, "y" if ax == 0 else "x", -.010, .010)
P = [Piece("HD-901", "Floor plate", "foot", [box(-.65, .65, -.65, .65, FLOOR, FOOT[0])], "Spreads the load and marks the place", "The anchors go through it", "The floor", way=[UP(.5)], cut=[rod((x, y, FLOOR-.01), Z, .05, .0135) for x, y in A], carry="crane", mat="dark", made="steel tread plate 12 mm, corners cut"),
    Piece("HD-902", "Column", "foot", [box(-.45, .45, -.45, .45, *FOOT)]+[box(s*W-(T if s > 0 else 0), s*W+(0 if s > 0 else T), -W, W, FOOT[1], CAP[0]) for s in (1, -1)]+[box(-W+T, W-T, s*W-(T if s > 0 else 0), s*W+(0 if s > 0 else T), FOOT[1], CAP[0]) for s in (1, -1)]+[gusset(s, a) for s in (1, -1) for a in (0, 1)]+[box(-.23, .23, -.23, .23, *CAP)],
        "Carries the head; the neck cable comes in through the round hole behind and goes up inside", "Eight anchors through its foot", "The floor plate, over the anchors", way=[UP(.6)], cut=[rod((x, y, FOOT[0]-.01), Z, .08, .0135) for x, y in A]+[rod((*c, CAP[0]-.02), Z, .08, .008) for c in RING]+[rod((0, 0, CAP[0]-.01), Z, .05, .11), rod((PORT[0], -W-.01, PORT[1]), (0, 1, 0), .04, PORT[2], m=28)], carry="crane", mat="frame", made="steel, welded: box, foot, cap and four webs; the hole's edge rounded"),
    Piece("HD-903", "Anchor", "anchors", [rod((x, y, FLOOR-.18), Z, .262, .012, m=12) for x, y in A[:1]], "Ties the stand to the floor", "Set in the floor", "The floor", at=[(x-A[0][0], y-A[0][1], 0) for x, y in A], way=[UP(.3)], mat="steel", made="stud M24 x 262"),
    Piece("W-24", "Washer M24", "anchors", [rod((*A[0], FOOT[1]), Z, .004, .022, .0123)], "Spreads the nut's load", "Under the nut", "The stud", at=[(x-A[0][0], y-A[0][1], 0) for x, y in A], way=[UP(.1)], carry="pocket", mat="steel"),
    Piece("N-24", "Nut M24", "nuts", [hexa((*A[0], FOOT[1]+.0045), Z, .0215, .036)], "Holds the foot down", "Thread", "Its thread", at=[(x-A[0][0], y-A[0][1], 0) for x, y in A], way=[UP(.1)], cut=[rod((*A[0], FOOT[1]-.01), Z, .06, .0121)], carry="pocket", tool="torque wrench", mat="steel"),
    Piece("HD-904", "Seat flange", "seat", [rod((0, 0, SEAT-.040), Z, .040, .44, m=40)], "What the head stands on: the neck's flange again, with its four threads", "Eight screws up through the cap plate", "It lies on the cap plate", way=[UP(.4)], cut=[rod((*c, SEAT-.05), Z, .038, .006) for c in RING]+[rod((*c, SEAT-.05), Z, .07, .012) for c in NECK]+[rod((0, 0, SEAT-.05), Z, .07, .1002)], carry="crane", mat="dark", made="steel 40 mm, turned"),
    Piece("H-12050", "Cap screw M12 x 50", "seat", [rod((*RING[0], CAP[0]-.012), Z, .012, .009, m=12), rod((*RING[0], CAP[0]-.0005), Z, .050, .006, m=12)], "Holds the flange", "Thread, from below", "Its thread", at=[(x-RING[0][0], y-RING[0][1], 0) for x, y in RING], way=[UP(-.08)], carry="pocket", tool="torque wrench", mat="steel"),
    Piece("HD-905", "Pilot", "pilot", [rod((0, 0, SEAT-.080), Z, .080, .100, .070, m=32), rod((0, 0, SEAT), Z, .165, .16, .070, m=32), rod((0, 0, SEAT+.165), Z, .015, .16, .070, .145, m=32)], "The neck's spoke again: the head slides down over it", "A tight fit in the flange, and its own weight", "It stands in the flange", way=[UP(.4)], cut=[box(-.04, .04, .14, .17, SEAT+.02, SEAT+.19)]+[rod((0, .20, SEAT+z), (0, -1, 0), .10, .004) for z in (.06, .12)], carry="crane", mat="steel", made="steel, turned and bored"),
    Piece("HD-907", "Stand key", "key", [box(-.04, .04, .1402, .20, SEAT+.0202, SEAT+.15), prism([(.1402, SEAT+.15), (.20, SEAT+.15), (.18, SEAT+.17), (.1402, SEAT+.17)], "x", -.04, .04)], "The head goes on facing forward only", "Two screws into the pilot", "A snug slot", way=[(0, .2, 0)], cut=[c for z in (.06, .12) for c in (rod((0, .21, SEAT+z), (0, -1, 0), .08, .0045), rod((0, .21, SEAT+z), (0, -1, 0), .038, .0075))], tool="mallet", mat="yellow", made="steel; as wide as the neck's, 10 mm shorter"),
    Piece("H-08060", "Cap screw M8 x 60", "key", [rod((0, .180, SEAT+.06), (0, -1, 0), .008, .0065, m=12), rod((0, .1725, SEAT+.06), (0, -1, 0), .060, .004, m=12)], "Holds the key", "Thread", "Its thread", at=[(0, 0, 0), (0, 0, .06)], way=[(0, .12, 0)], carry="pocket", tool="torque wrench", mat="steel"),
    Piece("HD-906", "Front edge", "key", [prism([(.4505, FOOT[0]), (.51, FOOT[0]), (.4505, FOOT[1])], "x", -.30, .30)], "One ochre edge: this side is the front", "Two locating pins, pressed in", "The floor plate", way=[(0, .2, 0)], mat="ochre", made="steel bar, bevelled")]
pages = [Page("foot", "Foot", "crane", "floor", "Set the column on the floor plate.", "A short box column with four webs and a round hole behind"), Page("anchors", "Anchors", "drop in", "floor", "Set the anchors.", "Eight studs stand in the foot"), Page("nuts", "Nuts", "torque", "floor", "Tighten the nuts.", "The stand is fixed"),
         Page("seat", "Seat", "crane, then bolts", "floor", "Fit the seat flange.", "A round plate like the neck's"), Page("pilot", "Pilot", "crane", "floor", "Lower the pilot in.", "A bright round peg"), Page("key", "Front key", "mallet", "floor", "Fit the front key.", "Yellow, at the front")]
P[2].way = [UP(.35), (0, 0, 0)]
SUB = Sub("stand", "Head stand", (901, 949), [-.66, .66, -.66, .66, FLOOR-.2, SEAT+.19], pages, P, fits=[("HD-903", "HD-901", "clearance hole"), ("HD-905", "HD-904", "a press fit")], view=(-32, 18), borne={"HD-903", "HD-906"})
def more():
    """The finished neck plug, 90 mm thick and 144 long up to its nut (wiring.py), goes in at the hole, turns up inside the column and comes out of the pilot."""
    R, L, Q = .045, .0718, [q for p in P for q in p.placed]; hit = set(); go = lambda a, b, n: [tuple(u+(v-u)*i/n for u, v in zip(a, b)) for i in range(n+1)]
    x, z, _ = PORT; way = [(c, 0) for c in go((x, -.45, z), (x, -.075, z), 40)]+[(c, 90*i/20) for i, c in enumerate(go((x, -.075, z), (0, 0, z+.06), 20))]+[(c, 90) for c in go((0, 0, z+.06), (0, 0, SEAT+.40), 60)]
    for c, a in way:
        s, k = math.sin(math.radians(a)), math.cos(math.radians(a))
        for i in range(24):
            u, v = R*math.cos(i*math.pi/12), R*math.sin(i*math.pi/12)
            for l in (-L, -L/2, 0, L/2, L):
                p = (c[0]+u, c[1]+l*k-v*s, c[2]+l*s+v*k); hit |= {q.key for q in Q if q.depth(p) > 0}
    print(f"  {'FAIL' if hit else 'ok  '} the neck plug comes in at the column's hole and out at the pilot"+(f": {sorted(hit)}" if hit else "")); return hit
if __name__ == "__main__":
    f = lambda z: z-FLOOR; print(f"  over the floor: seat {f(15.40):.2f}, guards' foot {f(15.70):.2f}, bridge {f(16.20):.2f}, eyes {f(16.36):.2f}, roof {f(17.55):.2f}; your eye 1.63")
    if more(): sys.exit(1)
    kit.main(SUB)
