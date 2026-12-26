"""Chest base: waist flange, feet, lower legs, ledges, spine legs, track and deck. Built on the lift while it is up. See base.md."""
import sys
import kit
from kit import Page, Piece, Placed, Sub, box, prism, rod
HEAD = {.010: .0075, .012: .009, .016: .012, .020: .015, .024: .018}      # cap screw head radius; it is as high as the thread is wide
def screw(o, d, n, m): e = kit._unit(d); return [rod(o, d, n, m/2), rod([a-m*b for a, b in zip(o, e)], d, m, HEAD[m])]
def hole(o, d, n, m, back=.03): e = kit._unit(d); return [rod(o, d, n+.004, m/2), rod([a-back*b for a, b in zip(o, e)], d, back, HEAD[m]+.001)]
def also(p, *spots):
    """The same part again, turned: flip is per axis, off is where its origin goes."""
    for off, flip in spots: p.placed.append(Placed(p, off, flip))
    return p
X, Y, Z, DN = (1, 0, 0), (0, 1, 0), (0, 0, 1), (0, 0, -1); IN, BK = (-1, 0, 0), (0, -1, 0)
P = []
def add(*a, **k): p = Piece(*a, **k); P.append(p); return p
WRENCH = "torque wrench"

# --- flange, Z11.30..11.40 -----------------------------------------------------------------------------------------
dove = lambda s: prism([(.66, s*.48), (.78, s*.44), (.78, s*.70), (.66, s*.66)], "z", 11.35, 11.40)
kdove = lambda s: prism([(-.032, s*.39), (.032, s*.39), (.052, s*.47), (-.052, s*.47)], "z", 11.35, 11.40)
KS = [(.92, s*y, 11.447) for s in (1, -1) for y in (.145, .355)]            # key block screws
FB = [(1.12, s*y, 11.34) for s in (1, -1) for y in (.39, .70)]             # foot bolts
KEYS = [box(.985, 1.015, *sorted((s*.47, s*.63)), 11.325, 11.355) for s in (1, -1)]
add("CH-101", "Side beam", "first", [box(.66, 1, -.75, .75, 11.30, 11.40)], "Stands on two of the lift's pads; the waist bolts go through it", "sits on the pads; the four waist bolts hold it on the robot", "own weight; the lift's keys stand in its windows",
    way=[(0, 0, .5)], mirror="x", carry="crane", tool="crane", apart=(.55, 0, 0),
    cut=[dove(1), dove(-1), box(.66, .69, -.42, .42, 11.37, 11.40), rod((.80, 0, 11.30), Z, .1, .056)]+KEYS+[c for s in (1, -1) for c in (rod((.84, s*.58, 11.30), Z, .1, .019), box(.86, .98, *sorted((s*.165, s*.335)), 11.30, 11.40), *hole((.72, s*.57, 11.379), DN, .06, .02))]+[c for o in KS for c in hole(o, DN, .09, .012)]+[c for o in FB for c in hole(o, IN, .16, .02)])
add("CH-103", "Key block", "keys", [box(.845, .995, .12, .38, 11.40, 11.46), box(.86, .98, .165, .335, 11.30, 11.40)], "Grips one tapered key of the waist, so the chest can only land one way", "wedges on the key; two screws", "the taper grips the key",
    way=[(0, 0, .25)], mirror="xy", tool="mallet", mat="steel", apart=(.55, 0, .30), cut=[box(.878, .962, .188, .312, 11.30, 11.44)]+[c for o in KS[:2] for c in hole(o, DN, .09, .012)])
CB = [(x, y, 11.40) for x in (-.38, .38) for y in (.48, .52)]
add("CH-102", "Cross beam", "cross", [box(-.66, .66, .39, .75, 11.30, 11.40), dove(1), prism([(-.66, .48), (-.78, .44), (-.78, .70), (-.66, .66)], "z", 11.35, 11.40)], "Ties the side beams together; the core dock screws into it", "dovetails into both side beams, one screw in each", "the dovetails: it can only lift out",
    way=[(0, 0, .4)], mirror="y", carry="crane", tool="crane", apart=(0, .32, .24), cut=[kdove(1), box(.06, .69, 0, .42, 11.37, 11.40), box(-.69, -.06, 0, .42, 11.37, 11.40), *hole((0, .43, 11.379), DN, .06, .02)]+[c for s in (1, -1) for c in hole((s*.72, .57, 11.379), DN, .06, .02)]+[rod(o, DN, .06, .010) for o in CB])
add("CH-104", "Keel", "cross", [box(-.09, .09, -.39, .39, 11.30, 11.40), kdove(1), kdove(-1)], "Ties the two cross beams together down the middle", "a dovetail at each end, one screw in each", "the dovetails", way=[(0, 0, .4)], carry="trolley", apart=(0, 0, .50),
    cut=[box(.06, .1, -.4, .4, 11.37, 11.40), box(-.1, -.06, -.4, .4, 11.37, 11.40)]+[c for s in (1, -1) for c in hole((0, s*.43, 11.379), DN, .06, .02)])
add("CH-105", "Flange floor", "cross", [box(.06, .69, -.42, .42, 11.37, 11.40)], "Closes the flange; lifts out to reach the waist below", "drops into a step cut all round the opening", "own weight, flush in its step", way=[(0, 0, .4)], mirror="x", carry="trolley", apart=(.12, 0, .40))
add("H-12090", "M12 × 90 screw", "flange", screw(KS[0], DN, .09, .012), "Holds a key block down", "thread in the side beam", "thread", way=[(0, 0, .2)], mirror="xy", carry="pocket", tool=WRENCH, mat="yellow", apart=(.55, 0, .30), at=((0, 0, 0), (0, .21, 0)))
also(add("H-20060", "M20 × 60 screw", "flange", screw((.72, .57, 11.379), DN, .06, .02), "Holds a dovetail down in its seat", "thread in the beam below", "thread", way=[(0, 0, .2)], mirror="xy", carry="pocket", tool=WRENCH, mat="yellow", apart=(0, .32, .30)),
     *[((-.72, y, 0), (1, 1, 1)) for y in (-.14, -1.0)])

# --- feet, Z11.30..11.38 -------------------------------------------------------------------------------------------
also(add("CH-108", "Shear key", "shear", [KEYS[0]], "Carries the feet's weight into the flange, so the bolts only pull", "tight in a slot in the side beam, then in the foot", "tight in its slot", way=[(.15, 0, 0)], mirror="xy", carry="pocket", tool="mallet", mat="steel", apart=(.82, 0, 0)))
LY = (1.00, -.71)                                             # middle of the front and rear legs
foot_cut = KEYS+[c for o in FB for c in hole(o, IN, .16, .02, .07)]+[rod((1.09, 0, 11.30), Z, .08, .010)]+[c for y in LY for c in (rod((1.10, y, 11.30), Z, .08, .030), rod((1.10, y-.082, 11.30), Z, .08, .010))]
add("CH-107", "Rear foot", "feet", [box(1.00, 1.18, -1.10, -.06, 11.30, 11.38), box(1.18, 1.32, -1.10, -.80, 11.30, 11.38), box(.76, 1.00, -1.10, -.755, 11.30, 11.38), box(1.00, 1.18, -.06, .06, 11.30, 11.327), box(1.00, 1.18, -.06, .06, 11.353, 11.38)], "Carries a rear leg and a spine leg", "shear key and two bolts", "the shear key carries it",
    way=[(.35, 0, 0)], mirror="x", carry="hoist", apart=(1.0, -.25, 0), cut=foot_cut+[rod((1.20, -.96, 11.30), Z, .08, .018), rod((1.28, -.96, 11.30), Z, .08, .010)])
add("CH-106", "Front foot", "feet", [box(1.00, 1.18, .06, 1.11, 11.30, 11.38), box(1.00, 1.18, -.06, .06, 11.327, 11.353)], "Carries a front leg", "shear key and two bolts; its tongue is pinned in the rear foot's fork", "the shear key and the fork carry it", way=[(.35, 0, 0)], mirror="x", carry="trolley", apart=(1.0, .25, 0), cut=foot_cut)
add("D-20080", "Ø20 × 80 pin", "feet", [rod((1.09, 0, 11.30), Z, .08, .010)], "Locks the front and rear foot into one rail", "tapped into a tight hole", "tight in its hole", way=[(0, 0, .2)], mirror="x", carry="pocket", tool="mallet", mat="steel", apart=(1.0, 0, .2))
add("H-20160", "M20 × 160 screw", "footbolts", screw(FB[0], IN, .16, .02), "Pulls a foot against the flange", "thread in the side beam", "thread", way=[(.3, 0, 0)], mirror="xy", at=((0, 0, 0), (0, .31, 0)), carry="pocket", tool=WRENCH, mat="yellow", apart=(1.38, 0, 0))

# --- four legs, Z11.38..12.45 --------------------------------------------------------------------------------------
L4 = ((0, 0, 0), (0, -1.71, 0)); up = lambda z: (.62, 0, z)
wedge = prism([(1.005, 11.49), (1.19, 11.49), (1.19, 11.525), (1.005, 11.515)], "y", 1.0, 1.02)
add("CH-110", "Leg shoe", "shoes", [box(1.02, 1.18, .89, 1.11, 11.38, 11.42), box(1.04, 1.16, .945, 1.09, 11.42, 11.60), rod((1.10, 1.00, 11.356), Z, .024, .030)], "The foot of a leg; its blade stands up inside the post", "peg in the foot, one screw", "the peg stands in its hole", way=[(0, 0, .3)], at=L4, mirror="x", hands=True, carry="two-hand", mat="steel", apart=up(.10), cut=[wedge, *hole((1.10, .918, 11.40), DN, .06, .02, .1)])
add("H-20060@shoe", "M20 × 60 screw", "shoes", screw((1.10, .918, 11.40), DN, .06, .02), "Holds a leg shoe down and stops it turning", "thread in the foot", "thread", way=[(0, 0, .25)], at=L4, mirror="x", carry="pocket", tool=WRENCH, mat="yellow", apart=up(.40), label=False)
POST = box(1.04, 1.16, .91, 1.09, 11.42, 12.37); BOLT = (1.184, 1.00, 12.285)
CORB = [(1.10, 1.23, z) for z in (12.335, 12.25)]
add("CH-111", "Leg post", "posts", [box(1.02, 1.18, .89, 1.11, 11.42, 12.37)], "A square tube: one lower leg", "a wedge through post and blade", "slides down over the blade and stands on the shoe", way=[(0, 0, .35)], at=L4, mirror="x", carry="two-hand", apart=up(.50), cut=[POST, box(1.005, 1.19, 1.0, 1.02, 11.49, 11.525), rod((1.19, 1.0, 12.285), IN, .18, .012)]+[c for o in CORB for c in hole(o, BK, .16, .02)])
add("CH-112", "Leg wedge", "wedges", [wedge], "Pulls the post down hard onto its shoe", "a slow taper: it can't work back out", "its own taper", way=[(.3, 0, 0)], at=L4, mirror="x", carry="pocket", tool="mallet", mat="yellow", apart=(.95, 0, .35))
TEN = box(1.06, 1.16, .96, 1.04, 12.22, 12.55); BRK = [(1.12, .846, 12.41)]
add("CH-113", "Leg head", "heads", [box(1.02, 1.28, .89, 1.11, 12.37, 12.45), box(1.04, 1.16, .91, 1.09, 12.20, 12.37)], "The flat seat for a rib; its plug fills the top of the post", "one bolt through post, plug and tenon", "the plug stands in the post", way=[(0, 0, .3)], at=L4, mirror="x", hands=True, carry="two-hand", mat="steel", apart=up(.80),
    cut=[TEN, rod((1.19, 1.0, 12.285), IN, .147, .012)]+[c for o in CORB for c in hole(o, BK, .16, .02)]+[c for y, d in ((.846, Y), (1.154, BK)) for c in hole((1.12, y, 12.41), d, .08, .016)])
add("CH-114", "Rib tenon", "heads", [TEN], "Stands up into the rib that comes later, which is pinned through its hole", "the same bolt goes through it", "drops into the slot in the head", way=[(0, 0, .35)], at=L4, mirror="x", mat="steel", apart=up(1.10), cut=[rod((1.11, .95, 12.50), Y, .1, .020), rod((1.19, 1.0, 12.285), IN, .147, .012)])
add("W-24", "M24 washer", "headbolts", [rod((1.18, 1.0, 12.285), X, .004, .022, .0123)], "Spreads the bolt's load on the thin post", "under the bolt head", "on the bolt", way=[(.25, 0, 0)], at=L4, mirror="x", carry="pocket", mat="steel", apart=(.88, 0, .5))
add("H-24140", "M24 × 140 screw", "headbolts", screw(BOLT, IN, .14, .024), "Locks post, head and tenon together", "thread in tenon and plug", "thread", way=[(.3, 0, 0)], at=L4, mirror="x", carry="pocket", tool=WRENCH, mat="yellow", apart=(1.0, 0, .5))

# --- spine legs: blocks on a tie rod, Z11.38..12.70 ----------------------------------------------------------------
SX, SY = 1.20, -.96; sp = lambda z: (.95, -.45, z)
bore = lambda z, n: [rod((SX, SY, z), Z, n, .030)]
add("CH-130", "Tie rod", "rods", [rod((SX, SY, 11.30), Z, 1.03, .018)], "Squeezes the spine leg's blocks into one post", "screws into the rear foot", "thread", way=[(0, 0, .15)], mirror="x", carry="two-hand", mat="steel", apart=sp(.15), made="steel, M36 at both ends")
add("D-20080@spine", "Ø20 × 80 pin", "rods", [rod((1.28, SY, 11.32), Z, .08, .010)], "Stops the first block turning", "half in the foot, half in the block", "tight in the foot", way=[(0, 0, .2)], mirror="x", carry="pocket", tool="mallet", mat="steel", apart=(1.15, -.45, .15), label=False)
add("CH-131", "Spine block", "spine", [box(1.08, 1.32, -1.10, -.82, 11.38, 11.74), rod((1.28, SY, 11.74), Z, .03, .010)], "One storey of the spine leg", "threaded on the tie rod, squeezed by its nut", "the rod runs up through it; a peg stops it turning", way=[(0, 0, 1.0)], at=((0, 0, 0), (0, 0, .36)), mirror="x", carry="crane", tool="crane", apart=sp(.40), cut=bore(11.37, .4)+[rod((1.28, SY, 11.37), Z, .042, .010)])
SC = (1.055, -1.07, 12.57)
add("CH-132", "Spine head", "spine", [box(1.08, 1.32, -1.10, -.82, 12.10, 12.70)], "The seat for the bar across the frame's back; the tie rod's nut sits in its window", "the tie rod's nut", "the rod and a peg", way=[(0, 0, .9)], mirror="x", carry="crane", tool="crane", apart=sp(.62),
    cut=bore(12.09, .2)+[box(1.155, 1.33, -1.005, -.915, 12.28, 12.40), box(1.07, 1.112, -1.11, -.81, 12.398, 12.452), box(1.07, 1.14, -1.11, -.81, 12.47, 12.535), rod((1.28, SY, 12.09), Z, .042, .010), *hole(SC, X, .08, .016), *hole((1.055, -.85, 12.57), X, .08, .016)]
    +[rod((SX, y, 12.64), Z, .07, .020) for y in (-1.03, -.89)]+[rod((x, SY, 12.62), Z, .09, .012) for x in (1.13, 1.27)])
W36 = [(.22, 0, .055), (0, 0, .055)]
add("W-36", "M36 washer", "spinenut", [rod((SX, SY, 12.28), Z, .006, .033, .0181)], "Spreads the nut's load", "under the nut", "on the rod", way=W36, mirror="x", carry="pocket", mat="steel", apart=(1.35, -.45, .62))
add("N-36", "M36 nut", "spinenut", [rod((SX, SY, 12.286), Z, .029, .031, .0181, m=6)], "Squeezes the whole spine leg tight", "thread on the tie rod", "thread", way=W36, mirror="x", carry="pocket", tool=WRENCH, mat="yellow", apart=(1.55, -.45, .62))
add("D-40120", "Ø40 × 120 dowel", "dowels", [rod((SX, -1.03, 12.64), Z, .12, .020)], "Finds the bar across the frame's back", "tapped into a tight hole", "tight in its hole", way=[(0, 0, .3)], mirror="x", at=((0, 0, 0), (0, .14, 0)), tool="mallet", mat="steel", apart=sp(.80))

# --- ledges: two rails on brackets, |X| 1.02..1.28, Y-0.60..+0.89 ---------------------------------------------------
lg = lambda x, z: (1.30+x, 0, .55+z)
PIN = lambda y: rod((1.022, y, 12.46), X, .25, .008)
also(add("CH-115", "Ledge bracket", "brackets", [box(1.04, 1.26, .83, .89, 12.39, 12.49)], "Hangs the end of a ledge on a leg", "one screw into the leg head; the rails and their pin stop it turning", "held up by hand, then the screw", way=[(0, -.2, 0)], mirror="x", hands=True, mat="steel", apart=(1.30, -.12, .30), cut=[PIN(.86), *hole((1.12, .846, 12.41), Y, .08, .016)]),
     ((0, .29, 0), (1, -1, 1)), ((0, .29, 0), (-1, -1, 1)))
also(add("H-16080", "M16 × 80 screw", "brackets", screw((1.12, .846, 12.41), Y, .08, .016), "Holds a ledge bracket on its leg", "thread in the leg head", "thread", way=[(0, -.25, 0)], mirror="x", carry="pocket", tool=WRENCH, mat="yellow", apart=(1.30, -.30, .30)),
     ((0, .29, 0), (1, -1, 1)), ((0, .29, 0), (-1, -1, 1)))
GS = [(x, y, 12.509) for x in (1.07, 1.23) for y in (-.50, .79)]
also(add("CH-116", "Ledge rail", "rails", [box(1.02, 1.04, -.60, .89, 12.38, 12.50), box(1.04, 1.12, -.60, .89, 12.38, 12.39), box(1.04, 1.12, -.60, .89, 12.49, 12.50)], "Half a ledge: a channel the arms hang from", "a long pin through both rails and the bracket", "its lips hook over the brackets", way=[(-.20, 0, 0)], mirror="x", carry="two-hand", apart=lg(-.09, 0), cut=[rod((1.0, y, 12.46), X, .30, .008) for y in (.86, -.57)]+[c for o in GS for c in hole(o, DN, .025, .010)]),
     ((2.30, 0, 0), (-1, 1, 1)), ((-2.30, 0, 0), (1, 1, 1)))
AY = (-.30, .33, .705, 1.225)                                 # middles of the arms under track and deck
add("CH-117", "T-nut", "tnuts", [box(1.045, 1.255, -.029, .029, 12.39, 12.43)], "A nut for an arm, inside the ledge", "the arm's screw pulls it down on the rails' lips", "turned across the slot, it can't drop out", at=[(0, y, 0) for y in AY[:3]], mirror="x", carry="pocket", mat="steel", apart=lg(0, .16), cut=[rod((1.15, 0, 12.38), Z, .06, .010)])
also(add("D-16250", "Ø16 × 250 taper pin", "ledgepins", [PIN(.86)], "Goes through rail, bracket and rail", "a slow taper, driven tight", "tight in its hole", way=[(.32, 0, 0)], mirror="x", tool="mallet", mat="yellow", apart=lg(.32, 0)), ((0, -1.43, 0), (1, 1, 1)), ((0, -1.43, 0), (-1, 1, 1)))
add("CH-138", "Ledge tread", "treads", [box(1.02, 1.28, -.60, .89, 12.50, 12.52)], "Closes the ledge; a step with grip", "two screws", "sits on both rails", way=[(0, 0, .3)], mirror="x", carry="two-hand", mat="dark", apart=lg(0, .30), cut=[c for o in GS for c in hole(o, DN, .025, .010)])
also(add("H-10025", "M10 × 25 screw", "treads", screw(GS[1], DN, .025, .010), "Holds a tread down", "thread in the ledge rail", "thread", way=[(0, 0, .15)], mirror="x", carry="pocket", tool=WRENCH, mat="yellow", apart=lg(0, .40)), ((.16, -1.29, 0), (1, 1, 1)), ((-.16, -1.29, 0), (-1, 1, 1)))

# --- arms and track ------------------------------------------------------------------------------------------------
RS = 12.206                                                   # heads of the rail screws, let into the arms' toes
arm = [prism([(.69, 12.19), (1.02, 12.19), (1.28, 12.28), (1.28, 12.36), (.69, 12.36)], "y", -.025, .025), box(.58, .70, -.025, .025, 12.19, 12.22), box(1.02, 1.28, -.025, .025, 12.36, 12.38), box(1.121, 1.179, -.025, .025, 12.38, 12.39)]
SS = ((.95, 0), (.95, -.012), (.88, .012))                    # deck strip screws in an arm
add("CH-118", "Track arm", "arms", arm, "Reaches in from the ledge to carry deck and track", "one screw up into its T-nut; the front pair bolt to the front legs", "its tongue up in the ledge's slot and a clamp from the armour stand round both, until the screw is in", way=[(0, 0, -.25)], at=[(0, y, 0) for y in AY], mirror="x", hands=True, carry="two-hand", apart=(.62, 0, -.42),
    cut=[*hole((1.15, 0, 12.26), Z, .16, .020, .1)]+[c for x, y in SS for c in hole((x, y, 12.345), Z, .05, .012, .2)]+[c for x in (.605, .665) for c in hole((x, 0, RS), Z, .16, .016)]+[c for z in (12.335, 12.25) for c in hole((1.10, .005, z), BK, .16, .02)])
add("CH-119", "Front spacer", "arms", [box(1.02, 1.18, 1.11, 1.20, 12.21, 12.36)], "Carries the front arm forward of the front leg", "two long screws go through it into the leg", "held with the arm until the screws bite", way=[(0, .25, 0)], mirror="x", mat="steel", apart=(.62, .20, -.12), cut=[c for o in CORB for c in hole(o, BK, .16, .02)])
P.insert(-1, P.pop())                                         # the spacer goes on before the arms
also(add("H-20160@arm", "M20 × 160 screw", "arms", screw((1.15, AY[0], 12.26), Z, .16, .02), "Holds an arm", "thread in the T-nut, or in the front leg's head", "thread", way=[(0, 0, -.25)], at=[(0, y-AY[0], 0) for y in AY[:3]], mirror="x", carry="pocket", tool=WRENCH, mat="yellow", apart=(.62, 0, -.75), label=False))
add("H-20160@front", "M20 × 160 screw", "arms", screw(CORB[0], BK, .16, .02), "Holds a front arm and its spacer", "thread in the front leg's head", "thread", way=[(0, .3, 0)], at=((0, 0, 0), (0, 0, -.085)), mirror="x", carry="pocket", tool=WRENCH, mat="yellow", apart=(.62, .55, -.42), label=False)
tr = lambda z: (-.02, 0, z); BS = [(.5745, y, 12.28) for y in (-.10, .55)]; SILL = (.7475, 1.2275)
RSC = [(.665, AY[0]), (.605, AY[1]), (.665, AY[2]), (.605, AY[3]), (.665, AY[3])]
rsc = [c for x, y in RSC for c in hole((x, y, RS), Z, .16, .016, .01)]
turn = lambda y: (y, .76-y)                                   # a beam's holes are drilled from both ends, so all four beams are one part
beamcut = [c for x, y in RSC for t in turn(y) for c in hole((x, t, RS), Z, .16, .016, .01)]+[c for o in BS for t in turn(o[1]) for c in hole((o[0], t, o[2]), X, .05, .012)]
beamcut += [box(.57, .595, t-.012, t+.012, 12.26, 12.34) for y in SILL for t in turn(y)]+[*hole((.605, -.49, 12.30), Y, .025, .010), *hole((.605, 1.25, 12.30), BK, .025, .010)]
also(add("CH-120", "Track beam", "beams", [box(.58, .69, -.49, .38, 12.22, 12.33)], "Carries the rails the cockpit rolls in on", "the rail screws, through arm, beam and rail", "lies on the toes of the arms", way=[(0, 0, .5)], mirror="x", hands=True, carry="hoist", apart=tr(.02), cut=beamcut),
     ((0, .76, 0), (1, -1, 1)), ((0, .76, 0), (-1, -1, 1)))
gz = lambda x, y0, y1, a, b: [prism([(y0, 12.33), (y1, 12.33), (y1-b, 12.40), (y0+a, 12.40)], "x", x, x+.05)]
RL = [(0, 0, .3)]
for pn, nm, sh, job in (("CH-121", "Inner rail", gz(.58, -.345, 1.25, .07, 0), "The rear wheels run on it and drop off its rear end"), ("CH-122", "Outer rail, rear", gz(.64, -.49, .845, 0, .07), "Fills the outer lane; its sloped end is one side of the front wheels' dip"), ("CH-123", "Outer rail, front", gz(.64, .955, 1.25, .07, 0), "The front wheels run in on it and drop off its end")):
    add(pn, nm, "rails2", sh, job, "screws from below, through arm and beam", "lies on the beam", way=RL, mirror="x", carry="two-hand" if pn != "CH-123" else "hand", mat="steel", apart=tr(.30), made="hardened steel", cut=[*rsc, *hole((.625, .74, 12.39), DN, .01, .01)][:-2])
add("CH-126", "Gauge bar", "gauge", [box(-.58, .58, .725, .77, 12.24, 12.36), box(-.595, .595, .7355, .7595, 12.26, 12.33)], "Holds the two tracks exactly the right distance apart and carries the front floor", "its ends drop into slots in the beams; the rails close the slots", "own weight, in its slots", way=[(0, 0, .3)], at=((0, 0, 0), (0, .48, 0)), carry="two-hand", mat="steel", apart=(0, 0, .02), cut=[c for x in (-.3, .3) for c in hole((x, .7475, 12.345), Z, .09, .012, .12)])
add("H-16160", "M16 × 160 screw", "railbolts", screw((.605, .33, RS), Z, .16, .016), "Clamps arm, beam and rail together from below", "thread in the rail, so the top stays smooth", "thread", way=[(0, 0, -.2)], mirror="x", at=[(x-.605, y-.33, 0) for x, y in RSC], carry="pocket", tool=WRENCH, mat="yellow", apart=(-.02, 0, -.72))
add("CH-124", "Wheel stop", "railbolts", [box(.58, .63, -.50, -.49, 12.27, 12.40)], "Ends the rear wheels' dip", "one screw", "held by hand, then the screw", way=[(0, -.2, 0)], mirror="x", carry="pocket", mat="steel", apart=(-.02, -.30, .10), cut=[rod((.605, -.51, 12.30), Y, .03, .005)])
add("H-10025@stop", "M10 × 25 screw", "railbolts", screw((.605, -.50, 12.30), Y, .025, .010), "Holds a wheel stop", "thread in the end of the track beam", "thread", way=[(0, -.2, 0)], mirror="x", carry="pocket", tool=WRENCH, mat="yellow", apart=(-.02, -.45, .02), label=False)
add("CH-125", "Plank bearer", "bearers", [box(.562, .580, -.56, .72, 12.24, 12.40), box(.562, .572, -.56, .72, 12.40, 12.458), box(.53, .562, -.56, .72, 12.45, 12.458)], "A thin lip along the track for the planks; it also joins the two beams", "two screws, one each side of the beams' joint", "its hook lies against the beam; one screw holds it", way=[(-.2, 0, 0)], mirror="x", hands=True, carry="two-hand", mat="steel", apart=(-.17, 0, .20), cut=[c for o in BS for c in hole(o, X, .05, .012)])
add("C-12050", "M12 × 50 screw", "bearers", screw(BS[0], X, .05, .012), "Holds a plank bearer", "thread in the track beam", "thread", way=[(-.25, 0, 0)], mirror="x", at=((0, 0, 0), (0, .65, 0)), carry="pocket", tool=WRENCH, mat="yellow", apart=(-.30, 0, .10))

# --- deck ----------------------------------------------------------------------------------------------------------
flat = "steel, grip on both faces"; light = "aluminium, grip on both faces"      # what lies up at 2.1 m beside and behind the track is light enough for two hands
STR = [(.95, AY[0]), (.95, AY[1]-.012), (.88, AY[1]+.012), (.95, AY[3])]
strc = [c for x, y in STR for c in hole((x, y, 12.345), Z, .05, .012)]+[rod((x, y, 12.35), Z, .06, .006) for x, y in STR]      # threads right through, so the front strip can be turned over for the other side
MT = [rod((.82, c+s*.055, 12.35), Z, .06, .006) for c in (-.30, .70) for s in (1, -1)]
add("CH-136", "Rear strip", "strips", [box(.70, 1.02, -.60, .33, 12.36, 12.40)], "Floor beside the track; a cockpit mount screws into it", "screws from below, through the arms", "lies on two arms", way=[(0, 0, .5)], mirror="x", carry="two-hand", mat="dark", made=light, apart=(.10, -.10, .62), cut=strc+MT)
add("CH-137", "Front strip", "strips", [box(.70, 1.02, .33, 1.25, 12.36, 12.40), box(1.02, 1.28, 1.115, 1.198, 12.36, 12.40)], "Floor beside the track, and round the front leg; the other mount screws into it", "screws from below, through the arms", "lies on three arms", way=[(0, 0, .5)], mirror="x", carry="two-hand", mat="dark", made=light, apart=(.10, .10, .62), cut=strc+MT+[box(1.015, 1.2, .88, 1.1149, 12.3, 12.5)])
add("C-12050@strip", "M12 × 50 screw", "stripbolts", screw((.95, AY[0], 12.345), Z, .05, .012), "Holds a strip down", "thread in the strip", "thread", way=[(0, 0, -.25)], mirror="x", at=[(x-.95, y-AY[0], 0) for x, y in STR], carry="pocket", tool=WRENCH, mat="yellow", apart=(.10, 0, -.60), label=False)
CABLE = (.84, -.90)
add("CH-133", "Rear floor", "rearfloor", [box(.655, 1.02, -1.10, -.565, 12.40, 12.45), box(1.02, 1.108, -1.10, -.822, 12.40, 12.45)], "Closes the gap beside the spine leg", "its edge sits in a slot in the spine head; the kerb's screws hold it", "one edge in the slot, the other on the rear strip", way=[(-.12, -.6, 0), (-.12, 0, 0)], mirror="x", hands=True, carry="two-hand", mat="dark", made=light, apart=(.10, -.62, .35),
    cut=[rod((*CABLE, 12.39), Z, .07, .056)]+[c for x in (.69, .95) for c in hole((x, -1.07, 12.413), Z, .09, .012)])
also(add("CH-140", "Cable ring", "rearfloor", [rod((.80, 0, 11.376), Z, .024, .056, .045), rod((.80, 0, 11.40), Z, .006, .064, .045)], "Keeps the cables that come later off the sharp edge", "squeezed into its hole", "its own grip", way=[(0, 0, .2)], mirror="x", carry="pocket", mat="rubber", made="rubber", apart=(.55, 0, .20)),
     *[((s*.04, CABLE[1], 12.40+11.40), (s, 1, -1)) for s in (1, -1)])
add("CH-127", "Front floor", "front", [box(-.57, .57, .72, 1.25, 12.36, 12.40)], "Floor in front of the core dock", "four screws from below, through the gauge bars", "lies on both gauge bars", way=[(0, 0, .4)], carry="crane", tool="crane", mat="dark", made=flat, apart=(0, .15, .62), cut=[c for x in (-.3, .3) for y in SILL for c in hole((x, y, 12.345), Z, .09, .012)])
add("CH-128", "Step edge", "front", [box(-.56, .56, .722, .772, 12.40, 12.47)], "Closes the step up to the planks and stops them sliding forward", "the two rear screws go on up into it", "stands on the front floor; the rear screws catch it", way=[(0, 0, .4)], carry="two-hand", mat="yellow", apart=(0, .10, .85), cut=[c for x in (-.3, .3) for c in hole((x, SILL[0], 12.345), Z, .09, .012)])
add("H-12090@front", "M12 × 90 screw", "front", screw((.3, SILL[0], 12.345), Z, .09, .012), "Holds step edge, floor and gauge bar together", "thread in the step edge", "thread", way=[(0, 0, -.25)], mirror="x", carry="pocket", tool=WRENCH, mat="yellow", apart=(0, 0, -.35), label=False)
add("C-12050@front", "M12 × 50 screw", "front", screw((.3, SILL[1], 12.345), Z, .05, .012), "Holds the front floor down", "thread in the front floor", "thread", way=[(0, 0, -.25)], mirror="x", carry="pocket", tool=WRENCH, mat="yellow", apart=(0, 0, -.35), label=False)
PK = 1.28/3
add("CH-129", "Floor plank", "planks", [box(-.53, .53, .72-PK, .72, 12.45, 12.47), box(-.56, .56, .72-PK, .72, 12.458, 12.47)], "Floor over the place where the core dock goes later; carries a person on its own", "trapped between the step edge and the rear plank", "its ends ride on the bearers", way=[(0, -1.5, 0)], at=[(0, -PK*i, 0) for i in range(3)], carry="two-hand", mat="dark", made="aluminium tread plate, 20 mm", apart=(0, -.35, .62))
add("CH-134", "Rear plank", "rearplank", [box(-.72, .72, -1.10, -.56, 12.45, 12.47)], "The last piece of floor; locks the planks in", "clamped under the kerb", "lies on both rear floors", way=[(0, -.3, .3), (0, 0, .3)], carry="two-hand", mat="dark", made="aluminium tread plate, 20 mm", apart=(0, -.60, .62), cut=[rod((s*.69, -1.07, 12.44), Z, .04, .006) for s in (1, -1)])
kcut = [box(.955, 1.055, -1.11, -1.03, 12.545, 12.61), *hole(SC, X, .08, .016)]+[c for x in (.69, .95) for c in hole((x, -1.07, 12.413), Z, .09, .012)]
scarf = [c for x in (-.05, .05) for c in hole((x, -1.0875, 12.535), Y, .05, .012)]
also(add("CH-135", "Kerb half", "rearplank", [box(.10, 1.08, -1.10, -1.04, 12.47, 12.60), box(-.10, .10, -1.10, -1.07, 12.47, 12.60), box(.72, 1.08, -1.10, -1.04, 12.45, 12.47)], "A low wall along the rear edge, so nothing rolls off onto the core; it also carries the rear plank", "laps its other half, two screws; one screw into each spine head", "stands on the floor plates", way=[(0, 0, .3)], carry="hand", mat="yellow", made="aluminium", apart=(.20, -.75, .85), cut=kcut+scarf), ((0, -2.14, 0), (-1, -1, 1)))
P[-1].cut += [rod((x, -1.03, 12.535), BK, .08, .006) for x in (-.05, .05)]
add("C-12050@kerb", "M12 × 50 screw", "kerb", screw((.05, -1.0875, 12.535), Y, .05, .012), "Clamps the two kerb halves together", "thread in the front half", "thread", way=[(0, -.2, 0)], mirror="x", carry="pocket", tool=WRENCH, mat="yellow", apart=(0, -1.0, .85), label=False)
add("H-16080@kerb", "M16 × 80 screw", "kerb", screw(SC, X, .08, .016), "Ties the kerb to a spine leg", "thread in the spine head", "thread", way=[(0, 0, .15)], mirror="x", carry="pocket", tool=WRENCH, mat="yellow", apart=(.20, -.75, 1.05), label=False)
P[-1].way = [(-.083, 0, .15), (-.083, 0, 0), (0, 0, 0)]
add("H-12090@kerb", "M12 × 90 screw", "kerb", screw((.69, -1.07, 12.413), Z, .09, .012), "Clamps kerb and rear floor, with the rear plank between", "thread in the kerb", "thread", way=[(0, 0, -.25)], mirror="x", at=((0, 0, 0), (.26, 0, 0)), carry="pocket", tool=WRENCH, mat="yellow", apart=(.10, -.75, .10), label=False)
add("CH-139", "Gap strip", "seals", [box(.691, .703, -.49, .29, 12.372, 12.40)], "Keeps small screws from falling through beside the track", "squeezed into the gap", "its own grip", way=[(0, 0, .2)], mirror="x", carry="pocket", mat="rubber", made="rubber", apart=(.03, -.05, .95))
also(P[-1], *[((0, .7801, 0), (s, 1, 1)) for s in (1, -1)])

PAGES = [
 Page("first", "First beam", "crane", "lift up", "Land both side beams on the lift first.", "The empty lift with its four yellow keys. The beam comes down, the keys rise through its windows, and it lands with a clunk", waits=[]),
 Page("keys", "Key blocks", "mallet", "lift up", "Drive in the four key blocks first.", "Each block slides down a key, sticks, then sinks flush with a few blows"),
 Page("cross", "Cross beams and keel", "crane", "lift up", "Drop in the cross beams and the keel first.", "Dovetails drop into dovetails; the frame closes into one table"),
 Page("flange", "Flange screws", "torque wrench, down", "lift up", "Tighten the flange screws first.", "The dovetails pull down flush"),
 Page("shear", "Shear keys", "tap in", "lift up", "Tap in the four shear keys first.", "Steel bars stand half out of the table's sides"),
 Page("feet", "Feet", "slide on, tap the pin", "lift up", "Slide on the four feet first.", "The feet slide over the keys; tongue meets fork; one pin locks both"),
 Page("footbolts", "Foot bolts", "torque wrench, sideways", "lift up", "Tighten the foot bolts first.", "The gaps close"),
 Page("shoes", "Leg shoes", "drop in, one screw", "lift up", "Fit the four leg shoes first.", "Four upright blades at the corners"),
 Page("posts", "Leg posts", "lift over and lower", "lift up", "Lower the leg posts on first.", "Each tube swallows its blade; you now look up at the chest"),
 Page("wedges", "Leg wedges", "mallet", "lift up", "Drive in the leg wedges first.", "The post jumps down the last 2 mm; the sound turns from thud to ring"),
 Page("heads", "Heads and tenons", "drop in", "lift up", "Fit the leg heads and tenons first.", "Flat seats with a tongue standing out of each"),
 Page("headbolts", "Head bolts", "torque wrench, sideways", "lift up", "Tighten the head bolts first.", "One bolt locks three parts"),
 Page("rods", "Tie rods", "screw in by hand", "lift up", "Screw in both tie rods first.", "Two long rods stand up at the back", waits=["footbolts"]),
 Page("spine", "Spine blocks", "crane, thread on", "lift up", "Stack the spine blocks first.", "Blocks run down the rod like rings on a peg"),
 Page("spinenut", "Spine nuts", "spin on, then torque", "lift up", "Tighten both spine nuts first.", "The nut goes in by a window; the joints between the blocks vanish"),
 Page("brackets", "Ledge brackets", "torque wrench, level", "lift up", "Screw on the ledge brackets first.", "Two hooks face each other on each side", waits=["headbolts"]),
 Page("rails", "Ledge rails", "hang", "lift up", "Hang the ledge rails first.", "The channels hook over the brackets and leave a slot below"),
 Page("tnuts", "T-nuts", "push up, quarter turn", "lift up", "Turn in the six T-nuts first.", "Each nut goes up through the slot, turns across it and stays"),
 Page("ledgepins", "Ledge pins", "mallet", "lift up", "Drive in the ledge pins first.", "The slack goes out of the ledge", waits=["rails"]),
 Page("arms", "Track arms", "clamp and screw", "lift up", "Screw up the track arms first.", "Eight arms reach in over the empty middle", waits=["tnuts", "ledgepins"]),
 Page("beams", "Track beams", "hoist, lay in", "lift up", "Lay the track beams first.", "They lie in the arms' toes: the way in for the cockpit is drawn"),
 Page("gauge", "Gauge bars", "drop in", "lift up", "Drop in both gauge bars first.", "They only drop in if both tracks are true"),
 Page("rails2", "Rails", "lay in", "lift up", "Lay in the rails first.", "Two lanes a side, with one gap in each: the dips"),
 Page("railbolts", "Rail screws and stops", "torque wrench, upwards", "lift up", "Tighten the rail screws first.", "The top stays smooth: no screw heads in the wheels' way"),
 Page("bearers", "Plank bearers", "hook on, two screws", "lift up", "Fit both plank bearers first.", "A thin lip along the inside of each track"),
 Page("strips", "Side floors", "lift over, lay in", "lift up", "Lay the four side strips first.", "Floor on both sides of the track"),
 Page("stripbolts", "Side floor screws", "torque wrench, upwards", "lift up", "Tighten the strip screws first.", "Worked from underneath"),
 Page("rearfloor", "Rear floors", "slide and press", "lift up", "Slide in both rear floors first.", "Each edge disappears into a slot; four rubber rings pop into the cable holes", waits=["stripbolts", "spinenut"]),
 Page("front", "Front floor", "crane, then screws", "lift up", "Fit the front floor and its step edge first.", "The front closes"),
 Page("planks", "Floor planks", "slide", "lift up", "Slide in the three floor planks first.", "One pushes the next along like drawers, up to the yellow edge"),
 Page("rearplank", "Rear plank and kerb", "set down", "lift up", "Fit the rear plank and the kerb first.", "The last hole closes"),
 Page("kerb", "Kerb screws", "torque wrench", "lift up", "Tighten the kerb screws first.", "The floor stops rattling"),
 Page("down", "Send it down", "pendant: hold Down", "lift up", "Send the base down first.", "What you built overhead sinks and stops level with the floor. Walk out onto it", kind="move", extra=40),
 Page("dowels", "Spine dowels", "mallet", "lift down", "Drive in the four spine dowels first.", "Four bright pegs, waist high, wait for the frame"),
 Page("treads", "Ledge treads", "torque wrench, down", "lift down", "Screw down both ledge treads first.", "The open ledges close", waits=["down"]),
 Page("seals", "Gap strips", "press in", "lift down", "Press in the four gap strips first.", "The last thin gaps go black", waits=["down"]),
]
LAYER = dict.fromkeys(("first", "keys", "cross", "flange", "shear", "feet", "footbolts"), -.75)      # the picture's layers: flange, legs, track, deck
LAYER |= dict.fromkeys(("shoes", "rods"), -.55)|dict.fromkeys(("wedges", "headbolts", "posts", "heads"), -.30)|dict.fromkeys(("spine", "spinenut"), -.20)|dict.fromkeys(("rails", "tnuts", "ledgepins", "treads", "brackets"), .15)
LAYER |= {"gauge": .10, "rails2": .12, "bearers": .30, "strips": .75, "stripbolts": .10, "rearfloor": .50, "front": .75, "planks": .95, "rearplank": .95, "kerb": .95, "seals": 1.0}
for p in P: p.apart = (p.apart[0], p.apart[1], p.apart[2]+LAYER.get(p.page, 0))
LIFT = [box(*sorted((a*.72, a*1.0)), *sorted((b*.44, b*.72)), 11.20, 11.30) for a in (1, -1) for b in (1, -1)]+[box(*sorted((a*.881, a*.959)), *sorted((b*.191, b*.309)), 11.20, 11.42) for a in (1, -1) for b in (1, -1)]
ROOM = (-1.36, 1.36, -1.12, 1.27, 11.29, 12.78)
kit.ways(P, {'CH-117': "goes up into the rail's slot crosswise, then a quarter turn"})
P += kit.plugs(P)
SUB = Sub("base", "Chest base", (101, 149), ROOM, PAGES, P, fits=[("CH-140", "CH-101", "squeezed rubber"), ("CH-140", "CH-133", "squeezed rubber")]+[("CH-139", n, "squeezed rubber") for n in ("CH-122", "CH-123", "CH-136", "CH-137")], fixed=LIFT, view=(40, 22))

def keep_clear():
    """What the finished base must leave open: the settled dock, the waist bolts and their tool, the ways in for the rib pins and the core, the seated cockpit and its wheels."""
    both = lambda n, x0, x1, *r: [(n, box(x0, x1, *r)), (n, box(-x1, -x0, *r))]
    K = [("the core dock", box(-.56, .56, -1.16, .72, 11.4305, 12.45)), ("the core's way in", box(-.65, .65, -2.0, -1.15, 11.30, 12.60)), ("the open middle behind Y-0.60", box(-.65, .65, -1.16, -.60, 11.405, 12.45)),
         ("the seated cockpit", box(-.70, .70, -.55, 1.0, 12.55, 13.0)), ("the cockpit rolling in", box(-.70, .70, -.55, 3.0, 12.60, 13.0))]
    for y in (-.58, .58): K += both("a waist bolt's head", .807, .873, y-.033, y+.033, 11.40, 11.46)+[("a waist bolt's tool", rod((x, y, 11.46), Z, .89, .09)) for x in (-.84, .84)]
    for y0, y1 in ((.755, 1.20), (-1.20, -.755)): K += both("a waist-bolt window", .72, 1.0, y0, y1, 11.40, 12.36)
    for y0, y1 in ((1.05, 1.6), (-1.6, -.76)): K += [("a rib pin's way in", rod((x, y0, 12.50), Y, y1-y0, .020)) for x in (-1.11, 1.11)]
    for x0, w0, w1 in ((.58, -.40, 1.25), (.64, .90, 1.25)): K += [f for s in (0, 1) for x in [x0 if not s else -x0-.05] for f in (("a seated wheel", rod((x, w0, 12.44), X, .05, .09)), ("a wheel rolling in", box(x, x+.05, w0, w1, 12.402, 12.58)))]
    for y in (-.30, .70): K += both("a cockpit mount", .74, .90, y-.08, y+.08, 12.40, 12.50)
    bad = {(q.key, n) for p in P for q in p.placed for n, w in K if kit.meet(q, kit._Wall(w, n))}
    print("Kept clear: "+", ".join(sorted({n for n, _ in K}))) if not bad else print(*(f"  FAIL {k} stands in {n}" for k, n in sorted(bad)), sep="\n")
    solid = [(q.lo, q.hi) for p in P for q in p.placed if q.hi[2] > 12.35 and p.pn != "CH-114"]; best = (0,)
    for i in range(56):                                       # biggest round hole left in the floor, before the lift goes down
        for j in range(116):
            x, y = i*.02, -1.08+j*.02; d = min(max(0, sum(max(a[k]-(x, y)[k], 0, (x, y)[k]-b[k])**2 for k in (0, 1)))**.5 for a, b in solid)
            best = max(best, (d, x, y))
    print(f"Biggest hole in the floor: {2*best[0]*1000:.0f} mm across, at X{best[1]:.2f} Y{best[2]:.2f}")
    print("Longest pieces: "+", ".join(f"{p.name} {p.size[0]:.2f}" for p in sorted(P, key=lambda p: -p.size[0])[:4])); return bool(bad) or 2*best[0] > .10
def openings(apart):
    """The kit draws solids without their holes; these dark patches show the side beams' windows, bolt and cable holes and the spine heads' nut windows."""
    import math
    dx, _, dz = next(p.apart for p in P if p.pn == "CH-101"); hx, hy, hz = next(p.apart for p in P if p.pn == "CH-132"); c = (38, 40, 43); out = []
    for s in (1, -1):
        for y in (.58, -.58, 0)[:3 if apart else 2]: out.append(([(s*((.84 if y else .80)+dx*apart)+(.019 if y else .056)*math.cos(a*math.pi/12), y+(.019 if y else .056)*math.sin(a*math.pi/12), 11.401+dz*apart) for a in range(24)], c))
        if apart: out += [([(s*(x+dx), t*y, 11.401+dz) for x, y in ((.86, .165), (.98, .165), (.98, .335), (.86, .335))], c) for t in (1, -1)]
        out.append(([(s*(1.321+hx*apart), y+hy*apart, z+hz*apart) for y, z in ((-1.005, 12.28), (-.915, 12.28), (-.915, 12.40), (-1.005, 12.40))], c))
    return out
if __name__ == "__main__":
    draw = kit.draw; kit.draw = lambda sub, path, apart=1.0, **k: draw(sub, path, apart, extra=openings(apart), **{"size": (1640, 1420), **k})      # a taller sheet: 53 names need the room
    if keep_clear(): print("  FAIL the base stands in something, or leaves a hole")
    kit.main(SUB)
