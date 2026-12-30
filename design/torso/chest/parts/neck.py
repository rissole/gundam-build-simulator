#!/usr/bin/env python3
"""The neck: the head's fixed mount. A box of plates on a foot, a flange, a hollow spoke. Page: neck.md. Run: see kit.py."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit
from kit import box, rod, prism, Piece, Page, Sub
X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
neg = lambda d: tuple(-v for v in d)
def bore(p, d, n, dia): return rod(tuple(p[i]-.001*d[i] for i in range(3)), d, n+.002, dia/2000)
def cbore(p, d, dia, deep=.06): return rod(p, neg(d), deep, dia*.00075+.001)
P = []
def add(*a, **k): P.append(Piece(*a, **k)); return P[-1]
def screw(tag, page, pts, d, dia, n, job, mirror="", way=True, apart=.15, head=None):
    m = dia/1000; p = pts[0]
    return add(f"{kit.screwno(dia, n)}@{tag}", f"M{dia} × {n} screw", page, [rod(p, neg(d), m, m*.75, m=12), rod(p, d, n/1000, m/2, m=12)], job, f"M{dia} thread", "its thread, turned in by hand", way=[tuple(-(n/1000+.02)*v for v in d)] if way else [],
               at=[tuple(a-b for a, b in zip(q, p)) for q in pts], mirror=mirror, tool="torque wrench", mat="yellow", carry="pocket", apart=apart if isinstance(apart, tuple) else tuple(-apart*v for v in d))

# ---- the nest of webs that holds the spoke ----
CR = [(.262, y, 14.98) for y in (-.12, .12)]; WE = (15.00, 15.25)      # the long webs' end screws: two an end, up to 33 kN there (neck.md, "How it works")
# Their top edge is 24 wide, an eye's foot 30: 25 mm either side of a thread it keeps no bevel, or too little of the foot stands on steel (eyes_on_models.py).
add("CH-351", "Long web", "nest", [box(.238, .262, -.925, .455, 14.875, 15.315)], "the box's inner wall; carries the head's weight back to the foot", "half laps, open at the top, for the cross webs; two screws from the front, two from the back", "the four shoes on the trestles", way=[(0, 0, .3)], mirror="x", carry="hoist", apart=(.32, 0, .42),
    cut=[*[box(.23, .27, y-.0125, y+.0125, 15.095, 15.33) for y in (-.23, .23)], *[bore(p, neg(X), .03, 12) for p in CR], *[bore((.25, .455, z), neg(Y), .04, 12) for z in WE], *[bore((.25, -.925, z), Y, .04, 12) for z in WE]])
add("CH-352", "Cross web", "nest", [box(-.44, .44, .218, .242, 14.875, 15.315)], "stiffens the box in front of and behind the spoke; its window lets the cables by", "half laps over the long webs; the top plate shuts them in", "hangs in the long webs' laps", way=[(0, 0, .5)], mirror="y", carry="hoist", mat="dark", apart=(0, .16, 0),
    cut=[*[box(*sorted((s*.2375, s*.2625)), .21, .25, 14.86, 15.095) for s in (1, -1)], box(-.07, .07, .21, .25, 14.86, 14.94)])
add("CH-353", "Spoke carrier", "nest", [box(-.238, .238, -.218, .218, 14.96, 15.00)], "holds the spoke's lower end; the ring nut pulls against it", "four screws through the long webs", "the floor hoist, on two eyes in its top, until its four screws are in", way=[(0, 0, .4)], cut=[rod((0, 0, 14.95), Z, .06, .1505), *[bore((s*.238, y, 14.98), (-s, 0, 0), .04, 12) for s in (1, -1) for y in (-.12, .12)], bore((.172, 0, 14.96), Z, .03, 8)], mat="dark", carry="hoist", apart=(0, 0, 0))
screw("carrier", "nest", CR, neg(X), 12, 50, "holds the carrier", "x", apart=.55)
# ---- top plate, flange, spoke ----
FS = [(.36, y, 15.315) for y in (-.10, .10)]; SC = lambda y, z: (.467, y, z)
add("CH-354", "Top plate", "flange", [box(-.455, .455, -.925, .455, 15.315, 15.34)], "the box's lid; the flange sits on it", "screws through the side plates", "its weight on the webs", way=[(0, 0, .3)], carry="crane", apart=(0, 0, .28),
    cut=[rod((0, 0, 15.30), Z, .05, .2005), *[bore((s*.36, y, 15.315), Z, .03, 16) for s in (1, -1) for y in (-.10, .10)], *[bore((0, y, 15.315), Z, .03, 20) for y in (-.36, .36)], *[bore((s*.455, y, 15.3275), (-s, 0, 0), .04, 12) for s in (1, -1) for y in (-.60, .20)]])
add("D-20060", "Dowel", "flange", [rod((0, .36, 15.315), Z, .06, .01)], "sets the flange square, so the head faces forward", "a tight fit in plate and flange", "its own tight fit", mirror="y", tool="mallet", mat="yellow", carry="pocket", apart=(0, 0, .38))
add("CH-355", "Flange", "flange", [rod((0, 0, 15.34), Z, .06, .44, m=40)], "the seat the head stands on, with the four M24 threads for the head", "two dowels set its place; four screws from inside the box", "the dowels", way=[(0, 0, .3)], carry="two-hand", made="forged steel", apart=(0, 0, .50),
    cut=[rod((0, 0, 15.34), Z, .0601, .20, r2=.22), *[bore((a*.27, b*.27, 15.34), Z, .06, 24) for a in (1, -1) for b in (1, -1)], *[bore((s*.36, y, 15.34), Z, .036, 16) for s in (1, -1) for y in (-.10, .10)], *[bore((0, y, 15.34), Z, .035, 20) for y in (-.36, .36)], box(-.015, .015, -.24, -.19, 15.37, 15.41)])
screw("flange", "flangebolts", FS, Z, 16, 60, "pulls the flange down on the top plate", "x", apart=(0, 0, .12))
add("CH-356", "Spoke", "spoke", [rod((0, 0, 14.915), Z, .085, .15, m=32), rod((0, 0, 15.00), Z, .34, .20, m=32), rod((0, 0, 15.34), Z, .06, .20, r2=.22, m=32), rod((0, 0, 15.40), Z, .18, .16, m=32)], "the neck itself: a cone that seats in the flange, and the round pilot the head slides down over; the cables run through it",
    "its cone in the flange; a ring nut pulls it down", "the cone", way=[(0, 0, .6)], cut=[rod((0, 0, 14.90), Z, .70, .06), box(-.015, .015, -.24, -.19, 15.37, 15.41), box(-.04, .04, .14, .17, 15.42, 15.59), *[bore((0, .14, z), neg(Y), .04, 8) for z in (15.46, 15.52)], box(-.0601, .0601, -.07, .07, 14.90, 14.9155)], carry="crane", made="forged steel", mat="steel", apart=(0, 0, 1.10))
add("CH-357", "Spoke key", "spoke", [box(-.015, .015, -.235, -.195, 15.37, 15.40)], "stops the spoke turning in the flange", "sits half in each, level with the top; the head's plate shuts it in", "a snug slot", way=[(0, 0, .2)], tool="mallet", mat="yellow", carry="pocket", apart=(0, -.22, 1.0))
add("CH-358", "Ring nut", "ring", [rod((0, 0, 14.925), Z, .035, .195, .15, m=32)], "pulls the cone tight into the flange", "one big thread on the spoke's lower end", "its thread", way=[(0, 0, -.3)], cut=[bore((.172, 0, 14.925), Z, .04, 8)], tool="torque wrench", mat="copper", made="bronze", apart=(0, 0, -.92))
screw("lock", "ring", [(.172, 0, 14.925)], Z, 8, 50, "locks the ring nut to the carrier", apart=(0, 0, -1.04))
# ---- foot ----
# Four lugs stand up from it inside the side plates; two pins a side go through plate and lug and carry the pull (the sum: neck.md, "How it works"). The rear pins stand in line with the M24. A tooth on each edge, in a notch of the side plate, sets the foot fore and aft; it is off the foot's middle, so a foot turned round stays 25 mm too low for any pin (`footing` below).
NB = [(s*x, -.90) for s in (1, -1) for x in (.16, .38)]; PY, PZ = (-.905, -.685), 14.745; TY = (-.740, -.715)      # TY: the tooth, 25 high; its notch has 0.5 mm more at each end
add("CH-361", "Foot", "foot", [box(-.48, .48, -.95, -.65, 14.62, 14.66), *[prism([(s*.411, 14.66), (s*.4545, 14.66), (s*.4545, 14.795), (s*.4445, 14.805), (s*.411, 14.805)], "y", y-.045, min(y+.045, -.65)) for s in (1, -1) for y in PY],
    *[prism([(TY[0], 14.65), (TY[1], 14.65), (TY[1], 14.675), (TY[1]-.007, 14.685), (TY[0]+.007, 14.685), (TY[0], 14.675)], "x", *sorted((s*.4445, s*.48))) for s in (1, -1)]], "the neck's only stand on the shoulder beam; its four lugs hold the side plates, a tooth each side sets it", "four M24 into the beam; two thick pins a side through plate and lug", "the bench, then two straps of the crane, one through both holes of each side's lugs", way=[(0, 0, -.3)], carry="two-hand", made="steel 42CrMo4, forged in one, quenched and tempered", apart=(0, -.05, -.62), mat="dark",
    cut=[*[bore((x, y, 14.62), Z, .04, 24) for x, y in NB], rod((0, -.90, 14.61), Z, .06, .04), box(-.485, .485, -.82, -.78, 14.61, 14.64), *[bore((s*.24, -.80, 14.64), Z, .015, 6) for s in (1, -1)], *[c for s in (1, -1) for y in PY for c in (rod((s*.4555, y, PZ), (-s, 0, 0), .0355, .02), bore((s*.420, y, PZ), (-s, 0, 0), .010, 8))], bore((.435, -.95, 14.705), Y, .018, 10)])
add("CH-362", "Cross key", "foot", [box(-.48, .48, -.82, -.78, 14.60, 14.64)], "half in the foot, half in the beam: takes the push when the head swings forward", "tapped into its slot, two small screws", "a tight slot", way=[(0, 0, -.1)], cut=[bore((s*.24, -.80, 14.60), Z, .04, 6) for s in (1, -1)]+[rod((s*.24, -.80, 14.599), Z, .011, .0055) for s in (1, -1)], tool="mallet", mat="yellow", apart=(0, -.05, -.78))
screw("key", "foot", [(.24, -.80, 14.61)], Z, 6, 40, "keeps the key in the foot", "x", apart=(0, -.05, -.88))
# ---- plates ----
add("CH-363", "Bottom plate", "plates", [box(-.455, .455, -.65, .455, 14.85, 14.875)], "closes the box over the cockpit's way in", "screws through the side plates", "the two trestles, under the webs", way=[(0, 0, -.2)], carry="hoist", apart=(0, 0, -.62),
    cut=[rod((0, 0, 14.84), Z, .05, .2005), *[box(-.021, .021, *sorted((s*.19, s*.213)), 14.84, 14.88) for s in (1, -1)], *[bore((s*.455, y, 14.8625), (-s, 0, 0), .04, 12) for s in (1, -1) for y in (-.40, .30)], *[bore((0, y, 14.875), neg(Z), .02, 6) for y in (-.60, -.30)]])
add("CH-364", "Front plate", "plates", [box(-.455, .455, .455, .48, 14.85, 15.34)], "the front wall", "four screws into the long webs, then the side plates", "its first screw", way=[(0, .2, 0)], carry="two-hand", apart=(0, .55, 0), cut=[*[c for s in (1, -1) for z in WE for c in (bore((s*.25, .48, z), neg(Y), .03, 12), cbore((s*.25, .467, z), neg(Y), 12))], *[bore((s*.455, .4675, z), (-s, 0, 0), .04, 12) for s in (1, -1) for z in (15.00, 15.25)]])
add("CH-365", "Rear plate", "plates", [box(-.455, .455, -.95, -.925, 14.90, 15.34)], "the rear wall, with a window; it stops short so a wrench can reach the foot", "four screws into the long webs, then the side plates", "its first screw", way=[(0, -.2, 0)], carry="two-hand", apart=(0, -.45, 0),
    cut=[box(-.14, .14, -.96, -.92, 14.96, 15.24), *[c for s in (1, -1) for z in WE for c in (bore((s*.25, -.95, z), Y, .03, 12), cbore((s*.25, -.937, z), Y, 12))], *[bore((s*.455, -.9375, z), (-s, 0, 0), .04, 12) for s in (1, -1) for z in (15.00, 15.25)], *[bore((a*.16, -.95, z), Y, .03, 8) for a in (1, -1) for z in (14.98, 15.22)], bore((.435, -.95, 14.945), Y, .025, 10)])
screw("front", "plates", [(.25, .467, z) for z in WE], neg(Y), 12, 50, "holds the front plate", "x", apart=.78); screw("rear", "plates", [(.25, -.937, z) for z in WE], Y, 12, 50, "holds the rear plate", "x", apart=.72)
add("CH-366", "Cable tray", "tray", [box(-.05, .05, -.64, -.25, 14.875, 14.880), box(-.05, -.045, -.64, -.25, 14.875, 14.896), box(.045, .05, -.64, -.25, 14.875, 14.896)], "leads the cables from the foot's hole to the spoke", "two small screws", "lies in the box", way=[(0, -.40, 0)], cut=[bore((0, y, 14.875), Z, .01, 6) for y in (-.60, -.30)], mat="brass", made="brass sheet", apart=(0, -.10, -.42))
screw("tray", "tray", [(0, y, 14.880) for y in (-.60, -.30)], neg(Z), 6, 20, "holds the tray", way=False, apart=(0, -.10, -.33))
SP = [SC(y, z) for y, z in ((-.40, 14.8625), (.30, 14.8625), (.4675, 15.00), (.4675, 15.25), (-.9375, 15.00), (-.9375, 15.25), (-.60, 15.3275), (.20, 15.3275))]
add("CH-367", "Side plate", "sides", [box(.455, .48, -.95, .48, 14.85, 15.34), box(.455, .48, -.95, -.65, 14.66, 14.85)], "the outer wall; it reaches down to the foot and carries everything into it", "eight screws into the plates' edges, two pins into the foot's lugs", "the floor hoist, until the first screws are in the bottom plate and the walls", way=[(.2, 0, 0)], mirror="x", hands=True, carry="hoist", apart=(.80, 0, 0),
    cut=[*[bore((.48, p[1], p[2]), neg(X), .03, 12) for p in SP], *[cbore(p, neg(X), 12) for p in SP], *[rod((.454, y, PZ), X, .027, .02) for y in PY], box(.45, .485, TY[0]-.0005, TY[1]+.0005, 14.65, 14.69)])
screw("side", "sides", SP, neg(X), 12, 50, "clamps a side plate to a wall's edge", "x", apart=1.0)
add("CH-368", "Foot pin", "footup", [rod((.480, PY[0], PZ), neg(X), .052, .02), rod((.428, PY[0], PZ), neg(X), .008, .02, r2=.015)], "carries the pull when the head tips the neck forward: two a side, the rear ones up to 21 t each", "a tight fit through the side plate into the foot's lug; one screw keeps it in; its nose finds a hole up to 5 mm out", "its own tight fit", way=[(.12, 0, 0)], at=[(0, 0, 0), (0, PY[1]-PY[0], 0)], mirror="x",
    cut=[bore((.480, PY[0], PZ), neg(X), .060, 8), cbore((.472, PY[0], PZ), neg(X), 8)], tool="mallet", mat="yellow", made="steel 42CrMo4, quenched and tempered", carry="hand", apart=(1.0, 0, -.30))
screw("footpin", "footup", [(.472, y, PZ) for y in PY], neg(X), 8, 60, "keeps a foot pin in, head sunk", "x", apart=(1.18, 0, -.30))
# ---- closing ----
add("CH-371", "Underside cover", "cover", [rod((0, 0, 14.85), Z, .025, .2005, .06, m=32), *[box(-.02, .02, *sorted((s*.185, s*.212)), 14.8765, 14.884) for s in (1, -1)], *[box(-.02, .02, *sorted((s*.17, s*.199)), 14.874, 14.884) for s in (1, -1)]], "the way to the ring nut; its middle hole is the way in for the cables from below", "a quarter turn: two lugs hook over the bottom plate", "its lugs", cut=[rod((0, 0, 14.849), Z, .0095, .30, .1935)], mat="dark", apart=(0, 0, -.82))
add("OR-400", "Round seal", "cover", [rod((0, 0, 14.850), Z, .008, .2005, .194, m=32)], "keeps dust and wet out of the box; pull it out first to open the cover", "pressed into the step round the cover's lower edge, squeezed against the plate", "its own squeeze", mat="rubber", made="rubber", carry="pocket", apart=(0, 0, -.98))      # it goes in last: set first, the lugs would have to come up through it, and the quarter turn would drag it over the edges of the two slots
add("CH-372", "Bore bush", "cover", [rod((0, 0, 15.555), Z, .025, .062, .048)], "a soft edge, so the spoke can't chafe the cables", "pressed in; it bulges into a groove", "its own grip", way=[(0, 0, .1)], mat="rubber", made="rubber", carry="pocket", apart=(0, 0, .15))
add("OR-280", "Window seal", "window", [box(-.18, .18, -.953, -.949, 14.94, 15.26)], "seals the window", "squeezed under the window cover", "sticks to the cover", way=[(0, -.2, 0)], cut=[box(-.14, .14, -.96, -.94, 14.96, 15.24), *[bore((a*.16, -.96, z), Y, .02, 8) for a in (1, -1) for z in (14.98, 15.22)]], mat="rubber", made="rubber", carry="pocket", apart=(0, -.70, 0))
add("CH-373", "Window cover", "window", [box(-.18, .18, -.963, -.9525, 14.94, 15.26)], "open it to see or pull the cables", "four screws", "its first screw", way=[(0, -.2, 0)], cut=[bore((a*.16, -.963, z), Y, .02, 8) for a in (1, -1) for z in (14.98, 15.22)], mat="ivory", made="painted steel", apart=(0, -.88, 0))
screw("window", "window", [(a*.16, -.963, z) for a in (1, -1) for z in (14.98, 15.22)], Y, 8, 30, "holds the window cover", apart=1.05)
add("CH-374", "Earth strap", "strap", [box(.415, .455, -.954, -.95, 14.68, 14.97)], "carries stray current from the head to the frame, past the painted joints", "two screws, both from behind", "its first screw", way=[(0, -.2, 0)], cut=[bore((.435, -.954, z), Y, .004, 10) for z in (14.705, 14.945)], mat="copper", made="copper", carry="pocket", apart=(0, -.70, -.30))
screw("strap", "strap", [(.435, -.954, z) for z in (14.705, 14.945)], Y, 10, 20, "holds the earth strap", apart=(0, -.84, -.30))
add("CH-375", "Front key", "frontkey", [box(-.04, .04, .14, .20, 15.42, 15.56), prism([(.14, 15.56), (.20, 15.56), (.18, 15.58), (.14, 15.58)], "x", -.04, .04)], "the head only slides down facing forward", "let into the pilot, two screws", "a snug slot", way=[(0, .2, 0)], cut=[a for z in (15.46, 15.52) for a in (bore((0, .20, z), neg(Y), .07, 8), cbore((0, .172, z), neg(Y), 8))], tool="mallet", mat="yellow", apart=(0, .25, 1.10))
screw("fkey", "frontkey", [(0, .172, z) for z in (15.46, 15.52)], neg(Y), 8, 60, "holds the front key, head sunk", apart=(0, .42, 1.10))
add("W-24", "M24 washer", "land", [rod((.16, -.90, 14.66), Z, .004, .022, .0123)], "spreads the head's load", "clamped under the screw", "the screw, threaded through it", way=[(0, -.15, .02), (0, 0, .02)], at=[(0, 0, 0), (.22, 0, 0)], mirror="x", mat="steel", carry="pocket", apart=(0, -.05, -.44))
screw("beam", "land", [(.16, -.90, 14.664), (.38, -.90, 14.664)], neg(Z), 24, 100, "holds the neck on the shoulder beam; class 10.9", "x", apart=(0, -.05, -.32))

PAGES = [
 Page("nest", "Nest of webs", "hoist, then bolts", "bench", "Put the webs together first.", "Lower both long webs into the shoes, slots up, and turn the knobs. Lower the cross webs into the slots. Screw the carrier into the middle.", up=(0, 0, 1)),
 Page("flange", "Top and flange", "crane, then mallet", "bench", "Set the flange on the top plate first.", "A big round plate lands on two dowels."),
 Page("flangebolts", "Flange screws", "bolts", "bench", "Screw the flange down first.", "Reach in from the side, under the top plate: the four heads are where nobody will see them again."),
 Page("spoke", "Spoke", "crane", "bench", "Lower the spoke in first.", "The cone slides in and stops dead, flush with the flange.", extra=30),
 Page("ring", "Ring nut", "wind", "bench", "Wind the ring nut up first.", "The last hair of gap round the cone closes."),
 Page("plates", "Walls", "crane, then bolts", "bench", "Screw the front and rear walls on first.", "Lift the nest, take the four shoes off, lay the bottom plate on the trestles and lower the nest onto it. Then screw on front and rear wall.", waits=["ring"], extra=30),
 Page("tray", "Cable tray", "slide", "bench", "Slide the cable tray in first.", "A brass gutter runs from the back to the spoke, through the webs' windows."),
 Page("sides", "Side plates", "hoist, then bolts", "bench", "Screw both side plates on first.", "The side plates close the box. Behind it they reach down further, with two big holes in each.", waits=["tray"], up=(0, 0, 1)),
 Page("cover", "Underside cover", "turn", "bench", "Turn the underside cover shut first.", "Push it up, a quarter turn, then press the seal into the step round it. A rubber bush presses into the top of the spoke.", up=(0, 0, 1)),
 Page("frontkey", "Front key", "press", "bench", "Press the front key into the spoke first.", "One yellow key at the front: the head can only go on facing forward."),
 Page("cable", "Cable line", "pull", "bench", "Pull a line through the neck first.", "In at the foot, along the tray, out of the top of the spoke.", kind="test", extra=20),
 Page("window", "Window", "bolts", "bench", "Close the window first.", "The last opening shuts."),
 Page("foot", "Foot and key", "mallet", "bench", "Tap the cross key into the foot first.", "A yellow bar stands half out of the foot's underside.", waits=[], up=(0, 0, -1)),
 Page("carry", "Over to the lift", "crane", "lift down", "Hook the foot onto the crane first.", "The crane turns the foot over in the air and lowers it onto the shoulder beam; the key drops into its slot.", waits=["foot"], kind="move", extra=60, up=(0, 0, 1)),
 Page("land", "Foot on", "bolts", "lift down", "Bolt the foot to the shoulder beam first.", "Four big screws, straight down, nothing over them yet. Then the crane lets go."),
 Page("footup", "Neck on", "crane, then mallet", "lift down", "Pin the neck to its foot first.", "The neck flies over the skeleton and comes down over the four lugs until the foot's teeth stand in their notches. Drive in the four yellow pins, then their small screws. Then the crane lets go: the skeleton has a neck.", waits=["window", "land"], extra=60, up=(0, 0, 1)),
 Page("strap", "Earth strap", "bolts", "lift down", "Screw the earth strap on first.", "A copper bridge from wall to foot."),
]
beam = [box(-1.53, 1.53, -1.10, -.821, 14.18, 14.62), box(-1.53, 1.53, -.779, -.65, 14.18, 14.62), box(-1.53, 1.53, -.821, -.779, 14.18, 14.60)]
def holed(b): return kit.Shape(b.lo, b.hi, lambda p, d=b.depth: min(d(p), *(-bore((x, y, 14.53), Z, .10, 24).depth(p) for x, y in NB)), b.faces)
FIXED = [holed(beam[0]), *beam[1:], *[box(*sorted((s*1.04, s*1.41)), *y, 14.76, 14.90) for s in (1, -1) for y in ((.56, .74), (-.74, -.56))], box(-1.58, 1.58, .96, 1.12, 14.96, 15.12), box(-.98, .98, -.55, 1.0, 12.5, 14.85)]
kit.ways(P, {'D-20060': [(0, 0, 0.1)], 'H-06020@tray': [(0, 0, 0.08)], 'OR-400': [(0, 0, -0.1)], 'CH-371': [(0, 0, -0.1)]})
# ---- what the neck stands on at the bench ----
# The boosters' pair of trestles, crosswise under the box: free between them for ring nut and cover. The long webs stand on them first, from "Walls" on the bottom plate.
def trestles(top): return [box(-.50, .50, *y, top-.10, top) for y in ((-.58, -.48), (.31, .41))]
def shoes(top): return [box(*sorted((s*a, s*b)), *y, top, top+.12) for s in (1, -1) for a, b in ((.212, .236), (.264, .288)) for y in ((-.58, -.48), (.31, .41))]      # four, clipped on the beams up to "Walls": two cheeks each, 28 mm apart, a knob in the outer one; without them a long web, 78 kg, stands on an edge 24 mm wide
STRAPS = [box(*sorted((s*a, s*b)), y-.015, y+.015, PZ-.005, 15.80) for s in (1, -1) for y in PY for a, b in ((.403, .409), (.4565, .4625))]      # 30 wide, one a side, through both of its lugs' pin holes and up either side of each lug to the lifting bar; they hang free of the foot whichever way up it is
P += kit.plugs(P)
SUB = Sub("neck", "Neck mount", (351, 399), (-.482, .482, -.98, .482, 14.56, 15.585), PAGES, P, fits=[("CH-372", "CH-356", "a rubber bush pressed into a groove"), ("OR-400", "CH-371", "a squeezed seal"), ("OR-400", "CH-363", "a squeezed seal"), ("OR-280", "CH-365", "a squeezed seal"), ("OR-280", "CH-373", "a squeezed seal")],
          fixed=FIXED, mount=[(0, 0, .6)], view=(215, 18))
def footing():
    """The foot under the side plates: its teeth stop it fore and aft, the neck comes straight down over it, and turned round it takes no pin where it belongs."""
    foot = next(p for p in P if p.pn == "CH-361").placed[0]; bad = []; mid = -.80; x = .4675; plate = next(q for p in P+SUB.lefts if p.page == "sides" and p.pn.startswith("CH-367") for q in p.placed if q.lo[0] > 0)
    points = lambda t, top: [(y, z) for y, z in ((-.95+t*(i+.5), 14.66+t*(j+.5)) for i in range(int(.3/t)) for j in range(int(top/t))) if plate.depth((x, y, z)) > 0]; coarse, fine = points(.002, .19), points(.001, .03)      # the plate's lower end, cut open along its middle: foot, tooth and notch are the same all through it
    def say(t, ok): print(f"  {'' if ok else 'FAIL '}{t}"); ok or bad.append(t)
    def into(d=0, tilt=0, y0=0, turned=False):
        """How deep the foot stands in the plate, in mm: moved d along Y, or first turned round about the upright through its middle; tilted about a pin at (y0, PZ)."""
        c, n = math.cos(math.radians(tilt)), math.sin(math.radians(tilt)); best = 0
        for y, z in coarse if tilt else fine:
            u, w = y0+c*(y-y0)+n*(z-PZ), PZ-n*(y-y0)+c*(z-PZ)
            if w < 14.69: best = max(best, foot.depth((x, 2*mid-u+d if turned else u-d, w)))
        return 2000*best
    stop = min(into(s*d/1000) for d in (2, 3, 5, 10, 20, 30) for s in (1, -1)); say(f"Foot in its place: {into():.1f} mm into the side plates; pushed 2 to 30 mm fore or aft, {stop:.1f} mm or more: the teeth stop it, and a pin's nose takes 5", into() == 0 and stop > 0)
    late = ("foot", "land", "footup", "strap"); was = [q for p in P+SUB.lefts if p.page not in late for q in p.placed]; stands = [foot, *(q for p in P+SUB.lefts if p.page in ("foot", "land") and p.pn != "CH-361" for q in p.placed)]
    hit = sorted({f"{a.key} meets {b.key}" for a in was for b in stands for i in range(31) if kit.meet(a, b, (0, 0, .02*i))}); say("The finished neck, from 0.6 m above straight down over the foot and its four screws: "+(", ".join(hit) or "clear"), not hit)
    hit = sorted({f"{b.name if hasattr(b, 'name') else b.key} meets {q.key}" for b in (kit._Wall(b, "a strap") for b in STRAPS) for q in stands if q is not foot and kit.meet(b, q, (0, 0, 0))}); say("The foot's two straps, on the beam: "+(", ".join(hit) or "clear of its key"), not hit)
    d = sum(PY)-2*mid; low = into(d, turned=True); say(f"Turned round, all four holes in line: {low:.0f} mm into the side plates", low > 15)
    one = {y0: min(into(d, t, y0, True) for t in range(-30, 31, 3)) for y0 in PY}; say("Turned round, on its rear or its front pins alone and tilted up to 30 degrees: "+" and ".join(f"{v:.0f}" for v in one.values())+" mm or more into them", min(one.values()) > 2)
    return bad
def pictures():
    """Apart in two halves, so every name can be read."""
    from PIL import Image
    B = {"foot", "sides", "footup", "tray", "cover", "window", "strap", "land"}; ims = []
    for t, on, v in (("Neck mount: spoke, flange, webs, walls", lambda p: p.page not in B, (35, 18)), ("Neck mount: foot, sides, covers, cables", lambda p: p.page in B, (215, 18))):
        f = os.path.join(kit.HERE, "neck-apart.jpg"); kit.draw(SUB, f, only={p.pn for p in P if on(p)}, title=t, view=v, size=(1536, 1000)); ims.append(Image.open(f).copy())
    out = Image.new("RGB", (1536, 2000)); [out.paste(im, (0, 1000*i)) for i, im in enumerate(ims)]; out.save(f, quality=86)
if __name__ == "__main__":
    try: kit.main(SUB, footing())
    finally: "draw" in sys.argv and pictures()
