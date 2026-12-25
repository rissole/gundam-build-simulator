#!/usr/bin/env python3
"""The neck: the head's fixed mount. A box of plates on a foot, a flange, a hollow spoke. Page: neck.md. Run: see kit.py."""
import os, sys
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
add("CH-351", "Long web", "nest", [box(.238, .262, -.925, .455, 14.875, 15.315)], "the box's inner wall; carries the head's weight back to the foot", "half laps, open at the top, for the cross webs; two screws from the front, two from the back", "the four shoes on the trestles", way=[(0, 1.0, 0)], mirror="x", carry="two-hand", apart=(.32, 0, -.42),
    cut=[*[box(.23, .27, y-.0125, y+.0125, 15.095, 15.33) for y in (-.23, .23)], *[bore(p, neg(X), .03, 12) for p in CR], *[bore((.25, .455, z), neg(Y), .04, 12) for z in WE], *[bore((.25, -.925, z), Y, .04, 12) for z in WE]])
add("CH-352", "Cross web", "nest", [box(-.44, .44, .218, .242, 14.875, 15.315)], "stiffens the box in front of and behind the spoke; its window lets the cables by", "half laps over the long webs; the top plate shuts them in", "hangs in the long webs' laps", way=[(0, 0, .5)], mirror="y", carry="two-hand", mat="dark", apart=(0, .16, 0),
    cut=[*[box(*sorted((s*.2375, s*.2625)), .21, .25, 14.86, 15.095) for s in (1, -1)], box(-.07, .07, .21, .25, 14.86, 14.94)])
add("CH-353", "Spoke carrier", "nest", [box(-.238, .238, -.218, .218, 14.96, 15.00)], "holds the spoke's lower end; the ring nut pulls against it", "four screws through the long webs", "the floor hoist, on two eyes in its top, until its four screws are in", way=[(0, 0, .4)], cut=[rod((0, 0, 14.95), Z, .06, .1505), *[bore((s*.238, y, 14.98), (-s, 0, 0), .04, 12) for s in (1, -1) for y in (-.12, .12)], bore((.172, 0, 14.96), Z, .03, 8), *[bore((s*.19, s*.17, 15.00), neg(Z), .025, 12) for s in (1, -1)]], mat="dark", carry="hoist", apart=(0, 0, 0))
screw("carrier", "nest", CR, neg(X), 12, 50, "holds the carrier", "x", apart=.55)
# ---- top plate, flange, spoke ----
FS = [(.36, y, 15.315) for y in (-.10, .10)]; SC = lambda y, z: (.467, y, z)
add("CH-354", "Top plate", "flange", [box(-.455, .455, -.925, .455, 15.315, 15.34)], "the box's lid; the flange sits on it", "screws through the side plates", "its weight on the webs", way=[(0, 0, .3)], carry="two-hand", apart=(0, 0, .28),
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
# Four lugs stand up from it inside the side plates; two pins a side go through plate and lug and carry the pull (the sum: neck.md, "How it works"). The rear pins stand in line with the M24; front and rear ones aren't alike far from the foot's middle, so a foot turned round doesn't take them.
NB = [(s*x, -.90) for s in (1, -1) for x in (.16, .38)]; PY, PZ = (-.905, -.685), 14.745
add("CH-361", "Foot", "foot", [box(-.48, .48, -.95, -.65, 14.62, 14.66), *[box(*sorted((s*.411, s*.4545)), y-.045, min(y+.045, -.65), 14.66, 14.805) for s in (1, -1) for y in PY]], "the neck's only stand on the shoulder beam; its four lugs hold the side plates", "four M24 into the beam; two thick pins a side through plate and lug", "the bench, then two straps of the crane", carry="two-hand", made="forged steel", apart=(0, -.05, -.62), mat="dark",
    cut=[*[bore((x, y, 14.62), Z, .04, 24) for x, y in NB], rod((0, -.90, 14.61), Z, .06, .04), box(-.485, .485, -.82, -.78, 14.61, 14.64), *[bore((s*.24, -.80, 14.64), Z, .015, 6) for s in (1, -1)], *[c for s in (1, -1) for y in PY for c in (rod((s*.4555, y, PZ), (-s, 0, 0), .0285, .02), bore((s*.427, y, PZ), (-s, 0, 0), .017, 8))], bore((.435, -.95, 14.705), Y, .018, 10)])
add("CH-362", "Cross key", "foot", [box(-.48, .48, -.82, -.78, 14.60, 14.64)], "half in the foot, half in the beam: takes the push when the head swings forward", "tapped into its slot, two small screws", "a tight slot", way=[(0, 0, -.1)], cut=[bore((s*.24, -.80, 14.60), Z, .04, 6) for s in (1, -1)]+[rod((s*.24, -.80, 14.599), Z, .011, .0055) for s in (1, -1)], tool="mallet", mat="yellow", apart=(0, -.05, -.78))
screw("key", "foot", [(.24, -.80, 14.61)], Z, 6, 40, "keeps the key in the foot", "x", apart=(0, -.05, -.88))
# ---- plates ----
add("CH-363", "Bottom plate", "plates", [box(-.455, .455, -.65, .455, 14.85, 14.875)], "closes the box over the cockpit's way in", "screws through the side plates", "the two trestles, under the webs", way=[(0, 0, -.2)], carry="two-hand", apart=(0, 0, -.62),
    cut=[rod((0, 0, 14.84), Z, .05, .2005), *[box(-.021, .021, *sorted((s*.19, s*.213)), 14.84, 14.88) for s in (1, -1)], *[bore((s*.455, y, 14.8625), (-s, 0, 0), .04, 12) for s in (1, -1) for y in (-.40, .30)], *[bore((0, y, 14.875), neg(Z), .02, 6) for y in (-.60, -.30)]])
add("CH-364", "Front plate", "plates", [box(-.455, .455, .455, .48, 14.85, 15.34)], "the front wall", "four screws into the long webs, then the side plates", "its first screw", way=[(0, .2, 0)], carry="two-hand", apart=(0, .55, 0), cut=[*[c for s in (1, -1) for z in WE for c in (bore((s*.25, .48, z), neg(Y), .03, 12), cbore((s*.25, .467, z), neg(Y), 12))], *[bore((s*.455, .4675, z), (-s, 0, 0), .04, 12) for s in (1, -1) for z in (15.00, 15.25)]])
add("CH-365", "Rear plate", "plates", [box(-.455, .455, -.95, -.925, 14.90, 15.34)], "the rear wall, with a window; it stops short so a wrench can reach the foot", "four screws into the long webs, then the side plates", "its first screw", way=[(0, -.2, 0)], carry="two-hand", apart=(0, -.45, 0),
    cut=[box(-.14, .14, -.96, -.92, 14.96, 15.24), *[c for s in (1, -1) for z in WE for c in (bore((s*.25, -.95, z), Y, .03, 12), cbore((s*.25, -.937, z), Y, 12))], *[bore((s*.455, -.9375, z), (-s, 0, 0), .04, 12) for s in (1, -1) for z in (15.00, 15.25)], *[bore((a*.16, -.95, z), Y, .03, 8) for a in (1, -1) for z in (14.98, 15.22)], bore((.435, -.95, 14.945), Y, .025, 10)])
screw("front", "plates", [(.25, .467, z) for z in WE], neg(Y), 12, 50, "holds the front plate", "x", apart=.78); screw("rear", "plates", [(.25, -.937, z) for z in WE], Y, 12, 50, "holds the rear plate", "x", apart=.72)
add("CH-366", "Cable tray", "tray", [box(-.05, .05, -.64, -.25, 14.875, 14.880), box(-.05, -.045, -.64, -.25, 14.875, 14.896), box(.045, .05, -.64, -.25, 14.875, 14.896)], "leads the cables from the foot's hole to the spoke", "two small screws", "lies in the box", way=[(0, -.40, 0)], cut=[bore((0, y, 14.875), Z, .01, 6) for y in (-.60, -.30)], mat="brass", made="brass sheet", apart=(0, -.10, -.42))
screw("tray", "tray", [(0, y, 14.880) for y in (-.60, -.30)], neg(Z), 6, 20, "holds the tray", way=False, apart=(0, -.10, -.33))
SP = [SC(y, z) for y, z in ((-.40, 14.8625), (.30, 14.8625), (.4675, 15.00), (.4675, 15.25), (-.9375, 15.00), (-.9375, 15.25), (-.60, 15.3275), (.20, 15.3275))]
add("CH-367", "Side plate", "sides", [box(.455, .48, -.95, .48, 14.85, 15.34), box(.455, .48, -.95, -.65, 14.66, 14.85)], "the outer wall; it reaches down to the foot and carries everything into it", "eight screws into the plates' edges, two pins into the foot's lugs", "the floor hoist, until the first screws are in the bottom plate and the walls", way=[(.2, 0, 0)], mirror="x", hands=True, carry="two-hand", apart=(.80, 0, 0),
    cut=[*[bore((.48, p[1], p[2]), neg(X), .03, 12) for p in SP], *[cbore(p, neg(X), 12) for p in SP], *[rod((.454, y, PZ), X, .027, .02) for y in PY]])
screw("side", "sides", SP, neg(X), 12, 50, "clamps a side plate to a wall's edge", "x", apart=1.0)
add("CH-368", "Foot pin", "footup", [rod((.480, PY[0], PZ), neg(X), .053, .02)], "carries the pull when the head tips the neck forward: two a side, the rear ones up to 21 t each", "a tight fit through the side plate into the foot's lug; one screw keeps it in", "its own tight fit", way=[(.12, 0, 0)], at=[(0, 0, 0), (0, PY[1]-PY[0], 0)], mirror="x",
    cut=[bore((.480, PY[0], PZ), neg(X), .053, 8), cbore((.472, PY[0], PZ), neg(X), 8)], tool="mallet", mat="yellow", made="hardened steel", carry="hand", apart=(1.0, 0, -.30))
screw("footpin", "footup", [(.472, y, PZ) for y in PY], neg(X), 8, 60, "keeps a foot pin in, head sunk", "x", apart=(1.18, 0, -.30))
# ---- closing ----
add("OR-400", "Round seal", "cover", [rod((0, 0, 14.866), Z, .008, .2005, .194, m=32)], "keeps dust and wet out of the box", "squeezed between cover and plate", "a groove in the cover's edge", mat="rubber", made="rubber", carry="pocket", apart=(0, 0, -.82))
add("CH-371", "Underside cover", "cover", [rod((0, 0, 14.85), Z, .025, .2005, .06, m=32), *[box(-.02, .02, *sorted((s*.185, s*.212)), 14.8765, 14.884) for s in (1, -1)], *[box(-.02, .02, *sorted((s*.17, s*.199)), 14.874, 14.884) for s in (1, -1)]], "the way to the ring nut; its middle hole is the way in for the cables from below", "a quarter turn: two lugs hook over the bottom plate", "its lugs", cut=[rod((0, 0, 14.865), Z, .009, .30, .1935)], mat="dark", apart=(0, 0, -.98))
add("CH-372", "Bore bush", "cover", [rod((0, 0, 15.555), Z, .025, .062, .048)], "a soft edge, so the spoke can't chafe the cables", "pressed in; it bulges into a groove", "its own grip", way=[(0, 0, .1)], mat="rubber", made="rubber", carry="pocket", apart=(0, 0, .15))
add("OR-280", "Window seal", "window", [box(-.18, .18, -.953, -.949, 14.94, 15.26)], "seals the window", "squeezed under the window cover", "sticks to the cover", way=[(0, -.2, 0)], cut=[box(-.14, .14, -.96, -.94, 14.96, 15.24), *[bore((a*.16, -.96, z), Y, .02, 8) for a in (1, -1) for z in (14.98, 15.22)]], mat="rubber", made="rubber", carry="pocket", apart=(0, -.70, 0))
add("CH-373", "Window cover", "window", [box(-.18, .18, -.963, -.9525, 14.94, 15.26)], "open it to see or pull the cables", "four screws", "its first screw", way=[(0, -.2, 0)], cut=[bore((a*.16, -.963, z), Y, .02, 8) for a in (1, -1) for z in (14.98, 15.22)], mat="ivory", made="painted steel", apart=(0, -.88, 0))
screw("window", "window", [(a*.16, -.963, z) for a in (1, -1) for z in (14.98, 15.22)], Y, 8, 30, "holds the window cover", apart=1.05)
add("CH-374", "Earth strap", "strap", [box(.415, .455, -.954, -.95, 14.68, 14.97)], "carries stray current from the head to the frame, past the painted joints", "two screws, both from behind", "its first screw", way=[(0, -.2, 0)], cut=[bore((.435, -.954, z), Y, .004, 10) for z in (14.705, 14.945)], mat="copper", made="copper", carry="pocket", apart=(0, -.70, -.30))
screw("strap", "strap", [(.435, -.954, z) for z in (14.705, 14.945)], Y, 10, 20, "holds the earth strap", apart=(0, -.84, -.30))
add("CH-375", "Front key", "frontkey", [box(-.04, .04, .14, .20, 15.42, 15.56), prism([(.14, 15.56), (.20, 15.56), (.18, 15.58), (.14, 15.58)], "x", -.04, .04)], "the head only slides down facing forward", "let into the pilot, two screws", "a snug slot", way=[(0, .2, 0)], cut=[a for z in (15.46, 15.52) for a in (bore((0, .20, z), neg(Y), .07, 8), cbore((0, .172, z), neg(Y), 8))], tool="mallet", mat="yellow", apart=(0, .25, 1.10))
screw("fkey", "frontkey", [(0, .172, z) for z in (15.46, 15.52)], neg(Y), 8, 60, "holds the front key, head sunk", apart=(0, .42, 1.10))
add("W-24", "M24 washer", "land", [rod((.16, -.90, 14.66), Z, .004, .022, .0123)], "spreads the head's load", "clamped under the screw", "the screw, threaded through it", way=[(0, -.15, .02), (0, 0, .02)], at=[(0, 0, 0), (.22, 0, 0)], mirror="x", mat="steel", carry="pocket", apart=(0, -.05, -.44))
screw("beam", "land", [(.16, -.90, 14.664), (.38, -.90, 14.664)], neg(Z), 24, 100, "holds the neck on the shoulder beam", "x", apart=(0, -.05, -.32))

PAGES = [
 Page("nest", "Nest of webs", "hoist, then bolts", "bench", "Put the webs together first.", "Two long plates slide off the trolley into the trestles' four shoes, slots up; a knob on each presses them upright. The hoist lowers two cross plates into the slots until all four are level, then holds the carrier in the middle square until its four screws are in.", up=(0, 0, 1)),
 Page("flange", "Top and flange", "mallet", "bench", "Set the flange on the top plate first.", "A big round plate lands on two dowels."),
 Page("flangebolts", "Flange screws", "bolts", "bench", "Screw the flange down first.", "Reach in from the side, under the top plate: the four heads are where nobody will see them again."),
 Page("spoke", "Spoke", "crane", "bench", "Lower the spoke in first.", "The cone slides in and stops dead, flush with the flange.", extra=30),
 Page("ring", "Ring nut", "wind", "bench", "Wind the ring nut up first.", "The last hair of gap round the cone closes."),
 Page("foot", "Foot and key", "mallet", "bench", "Tap the cross key into the foot first.", "A yellow bar stands half out of the foot's underside.", waits=[], up=(0, 0, -1)),
 Page("plates", "Walls", "crane, then bolts", "bench", "Screw the front and rear walls on first.", "The crane lifts the nest, the four shoes come off, the bottom plate goes on the trestles, the nest comes down on it. Then a front and a back with a window.", waits=["ring"], extra=30),
 Page("tray", "Cable tray", "slide", "bench", "Slide the cable tray in first.", "A brass gutter runs from the back to the spoke, through the webs' windows."),
 Page("sides", "Side plates", "hoist, then bolts", "bench", "Screw both side plates on first.", "The side plates close the box. Behind it they reach down further, with two big holes in each.", waits=["tray"], up=(0, 0, 1)),
 Page("footup", "Foot up", "crane, then mallet", "bench", "Pin the foot under the neck first.", "The crane pulls the foot up in two straps until its four lugs stand between the side plates and the holes line up. Two thick yellow pins a side go home, flush, with a small screw in each; the crane lets go.", waits=["sides", "foot"], extra=30, up=(0, 0, 1)),
 Page("cover", "Underside cover", "turn", "bench", "Turn the underside cover shut first.", "Seal on, push up, quarter turn. A rubber bush presses into the top of the spoke.", up=(0, 0, 1)),
 Page("strap", "Earth strap", "bolts", "bench", "Screw the earth strap on first.", "A copper bridge from wall to foot."),
 Page("frontkey", "Front key", "press", "bench", "Press the front key into the spoke first.", "One yellow key at the front: the head can only go on facing forward."),
 Page("cable", "Cable line", "pull", "bench", "Pull a line through the neck first.", "In at the foot, along the tray, out of the top of the spoke.", kind="test", extra=20),
 Page("window", "Window", "bolts", "bench", "Close the window first.", "The last opening shuts."),
 Page("carry", "Over to the lift", "crane", "lift down", "Hook the neck onto the crane first.", "The neck flies over the skeleton and down onto the shoulder beam; the key drops into its slot.", kind="move", extra=60),
 Page("land", "Neck on", "bolts", "lift down", "Bolt the neck to the shoulder beam first.", "Four big screws from behind. The crane holds the neck until the last one is tight, then lets go: the skeleton has a neck."),
]
beam = [box(-1.53, 1.53, -1.10, -.821, 14.18, 14.62), box(-1.53, 1.53, -.779, -.65, 14.18, 14.62), box(-1.53, 1.53, -.821, -.779, 14.18, 14.60)]
def holed(b): return kit.Shape(b.lo, b.hi, lambda p, d=b.depth: min(d(p), *(-bore((x, y, 14.53), Z, .10, 24).depth(p) for x, y in NB)), b.faces)
FIXED = [holed(beam[0]), *beam[1:], *[box(*sorted((s*1.04, s*1.41)), *y, 14.76, 14.90) for s in (1, -1) for y in ((.56, .74), (-.74, -.56))], box(-1.58, 1.58, .96, 1.12, 14.96, 15.12), box(-.98, .98, -.55, 1.0, 12.5, 14.85)]
kit.ways(P, {'D-20060': [(0, 0, 0.1)], 'H-06020@tray': [(0, 0, 0.08)], 'OR-400': [(0, 0, -0.1)], 'CH-371': [(0, 0, -0.1)]})
# ---- what the neck stands on at the bench ----
# The boosters' pair of trestles, crosswise under the box: free between them for ring nut and cover, free behind them for the foot. The long webs stand on them first, from "Walls" on the bottom plate.
def trestles(top): return [box(-.50, .50, *y, top-.10, top) for y in ((-.58, -.48), (.31, .41))]
def shoes(top): return [box(*sorted((s*a, s*b)), *y, top, top+.12) for s in (1, -1) for a, b in ((.212, .236), (.264, .288)) for y in ((-.58, -.48), (.31, .41))]      # four, clipped on the beams up to "Walls": two cheeks each, 28 mm apart, a knob in the outer one; without them a long web, 112 kg, stands on an edge 24 mm wide
STRAPS = [b for y in ((-.87, -.83), (-.77, -.73)) for b in (box(-.488, .488, *y, 14.616, 14.62), box(.482, .488, *y, 14.616, 15.70), box(-.488, -.482, *y, 14.616, 15.70))]      # round the foot, either side of its key and clear of the pins, up to the 2.0 m sling bar
SUB = Sub("neck", "Neck mount", (351, 399), (-.482, .482, -.98, .482, 14.56, 15.585), PAGES, P, fits=[("CH-372", "CH-356", "a rubber bush pressed into a groove"), ("OR-400", "CH-371", "a squeezed seal"), ("OR-400", "CH-363", "a squeezed seal"), ("OR-280", "CH-365", "a squeezed seal"), ("OR-280", "CH-373", "a squeezed seal")],
          fixed=FIXED, mount=[(0, 0, .6)], view=(215, 18))
def pictures():
    """Apart in two halves, so every name can be read."""
    from PIL import Image
    B = {"foot", "sides", "footup", "tray", "cover", "window", "strap", "land"}; ims = []
    for t, on, v in (("Neck mount: spoke, flange, webs, walls", lambda p: p.page not in B, (35, 18)), ("Neck mount: foot, sides, covers, cables", lambda p: p.page in B, (215, 18))):
        f = os.path.join(kit.HERE, "neck-apart.jpg"); kit.draw(SUB, f, only={p.pn for p in P if on(p)}, title=t, view=v, size=(1536, 1000)); ims.append(Image.open(f).copy())
    out = Image.new("RGB", (1536, 2000)); [out.paste(im, (0, 1000*i)) for i, im in enumerate(ims)]; out.save(f, quality=86)
if __name__ == "__main__":
    try: kit.main(SUB)
    finally: "draw" in sys.argv and pictures()
