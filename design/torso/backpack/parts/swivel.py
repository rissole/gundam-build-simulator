"""The drive behind each round waist disc: a worm turns a toothed sector on a slotted hub, and the hub turns the engine 14 degrees in its cups. Page: swivel.md.

Booster axes (P outward, Q forward, A up), written for the right side; the left one is made of the same pieces, turned half round its own line and with the sector laid other face up. Built lying on its back plate, P up.
`python3 swivel.py` checks (outline first), `draw` also draws, `torque` prints the hand calculation. How it meets the arm is checked in arms.py.
"""
import math, os, sys
import kit
from kit import Page, Piece, Sub, ball, box, hexa, pipe, prism, rod, turned

X, Y, Z, O = (1, 0, 0), (0, 1, 0), (0, 0, 1), (0, 0, 0)
neg = lambda v: tuple(-a for a in v)
def at(r, a, p=0): return (p, r*math.cos(math.radians(a)), r*math.sin(math.radians(a)))
def T(p0, p1, r, r0=0, m=48, r2=None): return rod((p0, 0, 0), X, p1-p0, r, r0, r2, m)
def soft(gs):
    for g in gs: g.faces = [f if f[0] == "soft" else ("soft", f) for f in g.faces]
    return gs
def pie(r0, r1, a0, a1, p0, p1, step=4):
    n = max(1, math.ceil((a1-a0)/step)); A = [a0+(a1-a0)*i/n for i in range(n+1)]
    return soft([prism([at(r, a)[1:] for r, a in ((r0, u), (r1, u), (r1, v), (r0, v))], "x", p0, p1) for u, v in zip(A, A[1:])])
def screw(o, d, n, dia): return [rod(o, d, n, dia/2, m=12), rod(o, neg(d), dia, dia*.75, m=14)]
def bore(o, d, n, r): return rod(o, d, n, r+.0003, m=14)
def sunk(o, d, n, dia, deep=.002): return [bore(o, d, n, dia/2), rod(o, neg(d), dia+deep, dia*.75+.0008, m=14)]

SWING, MOD, Z360 = 14, .004, 180                                 # degrees; tooth size; teeth if the sector went all round
RP, RW = MOD*Z360/2, .028                                        # pitch radius of sector and worm
AW, MIDP = -(RP+RW), .947                                        # the worm's height and the teeth's middle plane
C0 = 270+SWING/2                                                 # the sector's middle at rest: it hangs down and swings back through straight down
PILL = [22.5, 157.5, 202.5, 247.5, 292.5, 337.5]                 # the arm has no metal at 67.5 and 112.5
SEC = (.930, .966)
WH = .1445                                                       # bevel wheel's back; the motor's axis stands at QM
QM = .168; MB = (-.338, -.2325)

P, D = [], {}
def add(pn, name, page, shapes, job, joint, holds, **k): p = Piece(pn, name, page, shapes, job, joint, holds, **k); P.append(p); D[pn] = p; return p

# ==== 1 back plate and stop blocks ====
plate = add("BP-411", "Back plate", "plate", [T(.900, .914, .490, .1623, 60)], "everything is built up on it; it is screwed flat against the arm's round flange", "six long screws into the arm, at the end", "lies on the bench", carry="two-hand", mat="dark", cut=[bore(at(.24, a, .89), X, .04, .006) for a in PILL])
add("BP-415", "Hub ring", "plate", [T(.900, .914, .162, .1505), T(.914, .920, .185, .1505)], "bronze: the hub turns in it, and its rim keeps the hub off the plate", "pressed into the back plate", "its tight fit", way=[(.12, 0, 0)], mat="copper", made="bronze", tool="mallet", apart=(.10, 0, 0))
block = add("BP-419", "Stop block", "plate", [box(.914, .966, .075, .105, .202, .256)], "holds a stop screw at the end of the swing", "two screws from behind", "one hand", way=[(.12, 0, 0)], mirror="y", mat="steel", carry="pocket")
SB = [(.09, a) for a in (.212, .246)]
add("H-10020@stop", "Screw M10×20", "plate", screw((.910, *SB[0]), X, .02, .01), "holds a stop block, head sunk", "thread in the block, 16 mm deep", "its thread", way=[(-.1, 0, 0)], at=[O, (0, 0, SB[1][1]-SB[0][1])], mirror="y", carry="pocket", tool="torque wrench", mat="yellow")
# ==== 2 worm ====
worm = add("BP-414", "Worm", "worm", [rod((MIDP, -.048, AW), Y, .096, .0232, m=28), *[rod((MIDP, k*MOD*math.pi-.0045, AW), Y, .0045, .0245, r2=.032, m=28) for k in range(-3, 4)], *[rod((MIDP, k*MOD*math.pi, AW), Y, .0045, .032, r2=.0245, m=28) for k in range(-3, 4)], rod((MIDP, -.096, AW), Y, .096+WH, .0125, m=20), box(MIDP-.0085, MIDP+.0085, WH, WH+.010, AW-.0085, AW+.0085), rod((MIDP, WH+.010, AW), Y, .014, .008, m=16)],
           "a screw that pushes the sector's teeth along; so flat that the teeth can't push it back round", "trapped between two bearings", "two hands, with its bearings and blocks on", way=[(.2, 0, 0)], mat="steel", made="hardened steel", carry="two-hand")
add("B-25047", "Bearing 25×47", "worm", [rod((MIDP, .0485, AW), Y, .0145, .0235, .0126, m=28)], "takes the sector's push along the worm", "loose on the shaft, trapped by a block", "the shaft", way=[(0, .16, 0)], mirror="y", carry="pocket", mat="steel", ready="a sealed ball thrust bearing, 47 mm across")
add("BP-413", "Worm bush", "worm", [rod((MIDP, .0635, AW), Y, .028, .015, .0126, m=24)], "the worm's shaft runs in it", "pressed into a worm block", "its tight fit", way=[(0, .16, 0)], mirror="y", mat="copper", made="bronze", carry="pocket", tool="mallet", apart=(0, .13, 0))
wb = add("BP-412", "Worm block", "worm", [box(.914, .975, .0635, .0915, -.425, -.3625), box(.914, .930, .0915, .138, -.425, -.3625)], "holds one end of the worm; its long foot keeps it from tipping", "two screws from behind", "one hand under the plate", way=[(0, .18, 0)], mirror="y", carry="hand", mat="frame", cut=[rod((MIDP, .06, AW), Y, .04, .0150, m=24)])
WS = [(.0725, AW), (.127, AW)]
add("H-10020", "Screw M10×20", "worm", screw((.910, *WS[0]), X, .02, .01), "holds a worm block, head sunk", "thread in the block, 16 mm deep", "its thread", way=[(-.1, 0, 0)], at=[O, (0, WS[1][0]-WS[0][0], 0)], mirror="y", carry="pocket", tool="torque wrench", mat="yellow")
for q, a in SB+WS:
    for s in (1, -1): plate.cut += sunk((.910, s*q, a), X, .02, .01)
block.cut += [bore((.91, q, a), X, .021, .005) for q, a in SB]; wb.cut += [bore((.91, q, a), X, .0205, .005) for q, a in WS]
# ==== 3 hub and sector ====
cap_ = [at(.15, a)[1:] for a in range(-70, 71, 10)]; cap_ = [(.051, -.141), *cap_, (.051, .141)]
hub = add("BP-416", "Hub", "hub", [*soft([prism([(s*q, a) for q, a in cap_], "x", .870, .902) for s in (1, -1)]), T(.902, .930, .150), T(.920, .930, .185), box(.930, .9555, -.08, .08, -.08, .08)], "the engine's axle ends in a flat tongue that drops into this slot; what turns the hub turns the engine", "its square in the sector's square hole, a keeper plate over it", "lies in the hub ring", way=[(.25, 0, 0)], carry="two-hand", mat="steel", made="hardened steel")
teeth = [prism([at(r, C0+k*2+w)[1:] for r, w in ((.354, -.75), (RP+MOD*.95, -.33), (RP+MOD*.95, .33), (.354, .75))], "x", *SEC) for k in range(-7, 8)]
sect = add("BP-418", "Toothed sector", "hub", [T(*SEC, .186), *pie(.15, .285, C0-11, C0+11, *SEC), *pie(.28, .355, C0-15, C0+15, *SEC), *teeth, *pie(.17, .250, C0-180-5, C0-180+5, *SEC, 5)], "a slice of a very big gear wheel: long arm, little force; the finger on its other side meets the stops", "its square hole on the hub's square, a keeper plate over it", "drops over the hub's square", way=[(.2, 0, 0)], carry="two-hand", mat="ochre", made="hardened steel", cut=[box(.929, .967, -.0803, .0803, -.0803, .0803), T(.929, .9405, .1205), T(.9555, .967, .1205)])
S4 = [(.055*s, .055*t) for s in (1, -1) for t in (1, -1)]
keep = add("BP-429", "Keeper plate", "hub", [T(.956, .9715, .1195, .006)], "holds the sector on the hub's square; the sector fits either face up, one way for each booster", "four screws into the hub", "lies in the sector's round recess", way=[(.15, 0, 0)], mat="steel", cut=[g for q, a in S4 for g in sunk((.9615, q, a), neg(X), .04, .010)])
add("H-10040", "Screw M10×40", "hub", screw((.9615, *S4[0]), neg(X), .04, .010), "holds the keeper plate, head sunk level", "thread in the hub, 34 mm deep", "its thread", way=[(.15, 0, 0)], at=[(0, q-.055, a-.055) for q, a in S4], carry="pocket", tool="torque wrench", mat="yellow")
hub.cut += [bore((.96, q, a), neg(X), .042, .005) for q, a in S4]+[bore((.945, 0, 0), X, .02, .0055)]
add("BP-417", "Face ring", "hub", [T(.966, .972, .185, .155)], "bronze: the cover presses on it, so the engine can't push the hub out", "trapped between sector and cover", "lies on the sector", way=[(.15, 0, 0)], mat="copper", made="bronze")
# ==== 4 stops ====
TIP = -(.23*math.tan(math.radians(12))+.0022)                    # the screw's round nose on the finger's flank at rest
add("H-16060", "Screw M16×60", "stops", [rod((MIDP, TIP-.004, .23), neg(Y), .056, .008, m=14), rod((MIDP, TIP, .23), neg(Y), .004, .0045, r2=.008, m=14), rod((MIDP, TIP-.060, .23), neg(Y), .016, .012, m=16)], "its round nose stops the finger; turn it to set the angle", "thread in the stop block", "its thread", way=[(0, -.12, 0)], mirror="y", tool="hand", mat="yellow", carry="pocket")
add("N-16", "Nut M16", "stops", [rod((MIDP, -.0745, .23), Y, .013, .0139, .0083, m=6)], "locks a stop screw where it was set", "thread on the stop screw", "its thread", way=[(.1, 0, 0)], mirror="y", tool="torque wrench", mat="yellow", carry="pocket")
block.cut += [rod((MIDP, .07, .23), Y, .04, .0083, m=14)]
# ==== 5 bevel wheel ====
bev = add("BP-420", "Bevel wheel", "wheel", [rod((MIDP, WH, AW), Y, .0095, .027, m=36), *[prism([(at(r, a)[1]+MIDP, at(r, a)[2]+AW) for r, a in ((.019, 15*k-3), (.027, 15*k-4), (.027, 15*k+4), (.019, 15*k+3))], "y", WH+.0095, WH+.0135) for k in range(24)]], "turns the worm; big enough to turn with your fingers", "a square on the worm's end and a nut", "the square", way=[(0, .1, 0)], mat="ochre", carry="pocket", cut=[box(MIDP-.0088, MIDP+.0088, WH-.001, WH+.0101, AW-.0088, AW+.0088)])
add("N-16@wheel", "Nut M16", "wheel", [rod((MIDP, WH+.0104, AW), Y, .013, .0139, .0083, m=6)], "holds the bevel wheel on", "thread on the worm's end", "its thread", way=[(0, .1, 0)], tool="torque wrench", mat="yellow", carry="pocket")
# ==== 7 motor ====
CA, CB = (-.298, -.258), .030
half_ = [(MIDP-CB*math.cos(math.radians(a)), QM+CB*math.sin(math.radians(a))) for a in range(-90, 91, 15)]
clamp = add("BP-423", "Motor clamp", "motor", soft([prism([(.9142, u[1]), u, v, (.9142, v[1])], "z", *CA) for u, v in zip(half_, half_[1:])])+[box(.9142, MIDP-.0003, *q, *CA) for q in ((QM-.0425, QM-CB), (QM+CB, QM+.0425))], "one half of the motor's clamp; the same part below and above", "two long screws through both halves into the back plate", "stands on the plate, one hand", way=[(-.0, 0, 0)], mat="frame", carry="pocket", tool="hand")
clamp.way = [(0, 0, .05), O]; clamp.placed = [clamp.placed[0], clamp.placed[0].moved(turned((MIDP, QM, 0), Z, 180))]
motor = add("BP-422", "Drive motor", "motor", [rod((MIDP, QM, MB[0]), Z, MB[1]-MB[0], .029, m=30), rod((MIDP, QM, MB[0]), neg(Z), .019, .006, m=14)], "turns the worm through the bevel gears", "gripped by its clamp", "slides into its clamp", way=[(.15, 0, .105), (0, 0, .105)], mat="green", ready="a sealed motor with its own small gearbox, 125 mm with its shaft")
pin = add("BP-425", "Pinion", "motor", [rod((MIDP, QM, -.3655), Z, .0125, .0075, .0063, .0112, m=20), rod((MIDP, QM, -.353), Z, .012, .0112, .0063, m=20)], "the small bevel gear: three turns of it for one of the worm", "pressed on the motor's flattened shaft", "its tight fit", way=[(.15, 0, .115), (0, 0, .115)], mat="ochre", carry="pocket", tool="mallet", apart=(0, 0, -.06))
CS = [(QM-.0365, -.278), (QM+.0365, -.278)]
add("H-06060@clamp", "Screw M6×60", "motor", screw((.964, *CS[0]), neg(X), .06, .006), "pulls both clamp halves and the motor onto the plate", "thread in the back plate", "its thread", way=[(.12, 0, 0)], at=[(0, q-CS[0][0], 0) for q, a in CS], carry="pocket", tool="torque wrench", mat="yellow")
for q, a in CS: clamp.cut += [bore((.90, q, a), X, .1, .003), rod((.900, q, a), X, .0305, .0053, m=12)]; plate.cut += [bore((.90, q, a), X, .02, .003)]
SOCK = (.40, .10); TAP = (.205, .0)
LOOP = [(.40, .10), (.385, .145), (.30, .272), (.16, .372), (0, .405)]; LOOP += [(-q, a) for q, a in LOOP[-2::-1]]      # over the top of the works, from the front plug to the one behind
CLIP = [(.08, .3885), (-.08, .3885)]
clip = add("BP-436", "Lead clip", "motor", [rod((.914, 0, 0), X, .003, .011, m=14), rod((.900, 0, 0), X, .014, .004, m=10), *[box(.917, .945, -.004, .004, *sorted((t*.0062, t*.0090))) for t in (1, -1)]], "keeps the lead against the plate, clear of the sector", "its stem pressed into the back plate; two fingers spring over the lead", "its tight fit", way=[(.10, 0, 0)], mat="ochre", made="plastic", carry="pocket", apart=(.05, 0, .05))
clip.placed = [kit.Placed(clip, o, R) for R, o in (turned(O, X, -11.65, (0, *CLIP[0])), turned(O, X, 11.65, (0, *CLIP[1])))]
add("BP-432", "Motor lead", "motor", [*pipe([(.935, QM, MB[1]), (.935, QM, -.200), (.935, .280, -.045), (.935, *SOCK)], .005), *pipe([(.935, *p) for p in LOOP], .005), *[rod((.900, s*SOCK[0], SOCK[1]), X, .040, .016, m=18) for s in (1, -1)], *pipe([(.935, .295, -.025), (.935, *TAP)], .004), rod((.930, *TAP), X, .022, .008, m=14)], "power to the motor, with a tap for the angle sensor; it has a plug at both edges, so the drive takes its power from in front on either side of the robot", "both plugs snap into the back plate, level with its back; two clips over the top", "its plugs", way=[(.12, 0, 0)], mat="rubber", made="copper wire in rubber, three plugs", tool="hand", cut=[rod((.899, s*SOCK[0], SOCK[1]), X, .015, .0085) for s in (1, -1)])
plate.cut += [bore((.89, *p), X, .03, .004) for p in CLIP]
plate.cut += [bore((.89, s*SOCK[0], SOCK[1]), X, .03, .016) for s in (1, -1)]
# ==== 8 cover ====
R8 = [at(.479, 22.5+45*i) for i in range(8)]
rim = add("BP-426", "Rim ring", "cover", [T(.914, .960, .490, .468, 60)], "the drive's round wall", "trapped between plate and cover by eight long screws", "stands on the plate", way=[(.2, 0, 0)], carry="two-hand", mat="dark", cut=[bore((.90, *r[1:]), X, .07, .003) for r in R8])
add("BP-427", "Pillar", "cover", [rod(at(.24, a, .914), X, .071, .013, .0065, m=20) for a in PILL[:1]], "a long screw to the arm runs through it, so tightening can't squash the drive", "trapped between plate and cover", "stands over its hole", way=[(.15, 0, 0)], around=None, at=[tuple(c-d for c, d in zip(at(.24, a, 0), at(.24, PILL[0], 0))) for a in PILL], carry="pocket", mat="steel")
cover = add("BP-428", "Round cover", "cover", [T(.960, .970, .4998, .4355, 60), T(.970, .985, .4395, .4355, 60), T(.985, .990, .4395, .24, 60), T(.985, .998, .2475, 0, 60), T(.972, .985, .186, 0)], "shuts the drive; its thick middle holds the hub in against the engine's push", "eight long screws through the rim into the back plate", "its thick middle on the face ring", way=[(.25, 0, 0)], carry="two-hand", mat="frame", made="aluminium",
            cut=[bore(at(.24, a, .98), X, .03, .006) for a in PILL]+[g for r in R8 for g in sunk((.964, *r[1:]), neg(X), .06, .006)]+[rod((.96, 0, 0), X, .05, .0125, m=16), rod((.96, *TAP), X, .05, .0095, m=14), rod((MIDP, WH-.004, AW), Y, .021, .0285, m=36)])       # the last is a pocket for the bevel wheel, 5 mm of cover left outside it
add("H-06060", "Screw M6×60", "cover", screw((.964, *R8[0][1:]), neg(X), .06, .006), "one screw holds cover, rim and plate, head sunk", "thread in the back plate", "its thread", way=[(.12, 0, 0)], at=[tuple(c-d for c, d in zip(r, R8[0])) for r in R8], carry="pocket", tool="torque wrench", mat="yellow")
plate.cut += [bore((.90, *r[1:]), X, .02, .003) for r in R8]
# ==== 9 on the arm ====
add("H-12130", "Screw M12×130", "arm", screw(at(.24, PILL[0], .998), neg(X), .13, .012), "holds the whole drive to the arm; the ochre boss will hide it", "thread in the arm's round flange, 32 mm deep", "its thread", way=[(.2, 0, 0)], at=[tuple(c-d for c, d in zip(at(.24, a, 0), at(.24, PILL[0], 0))) for a in PILL], tool="torque wrench", mat="yellow")
# ==== 10 sensor and boss ====
add("BP-431", "Angle sensor", "boss", [rod((.998, 0, 0), X, .028, .026, m=24), box(.998, 1.004, -.043, .043, -.010, .010), rod((.956, 0, 0), X, .042, .0055, m=14)], "reads how far the hub has turned; its shaft sits in the hub's middle", "two screws; its shaft in the hub's middle hole", "its shaft", way=[(.1, 0, 0)], mat="green", carry="pocket", ready="a sealed electronic sensor, 86 mm across", cut=[bore((.99, s*.036, 0), X, .02, .003) for s in (1, -1)])
add("H-06016", "Screw M6×16", "boss", screw((1.004, .036, 0), neg(X), .016, .006), "holds the sensor", "thread in the cover, 10 mm deep", "its thread", way=[(.1, 0, 0)], mirror="y", carry="pocket", tool="torque wrench", mat="yellow")
cover.cut += [bore((1.0, s*.036, 0), neg(X), .013, .003) for s in (1, -1)]
add("BP-433", "Sensor lead", "boss", [*pipe([(1.018, .026, 0), (1.018, .034, 0), (1.018, TAP[0], 0), (.960, *TAP)], .004), rod((.9525, *TAP), X, .018, .008, m=14)], "joins the sensor to the motor lead below", "plugs down through the cover", "its plug", way=[(.12, 0, 0)], mat="rubber", made="copper wire in rubber, two plugs", carry="pocket")
add("BP-434", "Boss spring", "boss", [T(.9905, .9935, .2495, .2475, 60)], "a wire ring the boss snaps over", "sprung round the cover's middle", "its spring", way=[(.12, 0, 0)], mat="yellow", made="spring steel", tool="hand")
add("BP-435", "Ochre boss", "boss", [T(.9905, 1.034, .260, .2505, 60), T(1.034, 1.038, .260, .06, 60), T(1.034, 1.036, .062, 0, 30), T(.9905, .9925, .2505, .2490, 60)], "hides screws and sensor: the round ochre eye of the waist", "snaps over the boss spring; pull it off to reach the screws", "its snap", way=[(.15, 0, 0)], mat="ochre", made="aluminium", tool="hand")

for a, b in (("H-16060", "N-16"), ("BP-422", "BP-425")): P.remove(D[a]); P.insert(P.index(D[b])+1, D[a])
pages = [
    Page("plate", "Back plate", "press", "bench", "Press the hub ring into the back plate first.", "A round plate with a bronze ring in its middle and two small blocks near its edge."),
    Page("worm", "Worm", "thread on and screw", "bench", "Screw both worm blocks to the back plate first.", "A fat screw with a bearing, a bush and a block slid on from each end; the whole row is laid on the plate.", extra=10),
    Page("hub", "Hub and sector", "line up and drop", "bench", "Drop the sector onto the hub's square first.", "A slotted hub, then a slice of a huge gear: its teeth settle into the worm. A keeper plate shuts them together."),
    Page("stops", "End stops", "set and lock", "bench", "Set both stop screws first.", "Two screws point at a finger from both sides; a nut locks each."),
    Page("wheel", "Bevel wheel", "spin on", "bench", "Put the bevel wheel on the worm first.", "A small toothed wheel on the worm's end."),
    Page("turn", "Turn it by hand", "turn", "bench", "Turn the sector from stop to stop first.", "Seven turns of the wheel swing the sector 14 degrees, to a click on the stop. Now push the sector itself: nothing moves.", kind="test", extra=20),
    Page("motor", "Motor", "clamp", "bench", "Clamp the motor beside the worm first.", "The little gear on the motor bites into the bevel wheel. The drive can no longer be turned by hand."),
    Page("cover", "Round cover", "long screws", "bench", "Screw the round cover on first.", "Wall, six pillars, cover: the works disappear."),
    Page("arm", "On the arm", "torque wrench", "rig", "Bolt the drive to the arm first.", "The hub slips into the outer cup, its slot straight up, waiting for the engine."),
    Page("boss", "Sensor and boss", "snap", "rig", "Snap the ochre boss on first.", "A lamp on the sensor, then the ochre eye snaps over it."),
]
FITS = (("BP-414", "BP-418", "worm and sector mesh; the worm's thread is drawn as rings, so it only truly matches at the two ends of the swing"), ("BP-420", "BP-425", "bevel teeth mesh"), ("BP-434", "BP-435", "the boss's lip snaps over the spring"))
MOVE = ("BP-416", "BP-418", "BP-429", "H-10040")
SUB = Sub("swivel", "Swivel drive", (411, 439), (.866, 1.0405, -.501, .501, -.501, .501), pages, P, fits=FITS, moves=[("bells back 14 degrees", MOVE, lambda t: turned(O, X, -SWING*t))], view=(28, 22), units=2)

def own():
    """Nothing outside the disc: radius .50 to P .97, .44 to .99, .26 to 1.04, .15 below .90; shut width 2.99 from the middle."""
    bad = []; wide = 0
    for p in P:
        for q in p.placed:
            for g in p.add:
                for f in g.faces:
                    for v in (f[1] if f[0] == "soft" else f):
                        w = q.put(v); r = math.hypot(w[1], w[2]); lim = .154 if w[0] < .8995 and p.pn == "BP-416" else .25 if w[0] < .8995 else .5 if w[0] <= .9701 else .44 if w[0] <= .9901 else .26
                        if r > lim+.0002 or w[0] > 1.0401: bad.append(f"{p.pn} {p.name} leaves the disc's outline: radius {r:.3f} at P {w[0]:.3f}")
                        wide = max(wide, kit.to_robot(w)[0])
    print(f"  widest at X {wide:.3f} of 2.99")
    if wide > 2.99: bad.append("wider than 2.99")
    return sorted(set(bad))
def torque():
    g = 9.81; W = 2500*g; lean = math.degrees(math.atan2(.0731, .975)); lam = math.atan(MOD*math.pi/(2*math.pi*RW)); print(f"  worm's slope {math.degrees(lam):.1f} degrees; it holds by itself when friction is over {math.tan(lam):.3f} (greased steel on steel about 0.10 to 0.15)")
    for n, M in (("bells back, standing: 0.3 m × sin(4.3 + 14)", W*.3*math.sin(math.radians(lean+14))), ("the whole 0.3 m across, or bells back at three times", W*.3)):
        F = M/RP
        for mu in (.10, .15):
            Tw = F*RW*math.tan(lam+math.atan(mu)); print(f"  {n}: {M/1e3:.1f} kNm, {F/1e3:.1f} kN at the teeth; friction {mu:.2f}: worm {Tw:.0f} Nm, motor {Tw/3/.95:.1f} Nm")
        print(f"     tooth bending, two teeth sharing {F/2/(.036*MOD*.45)/1e6:.0f} MPa; sector's arm {F*.17/(.036*.09**2/6)/1e6:.0f} MPa; tongue in its slot {M/(4/3*.14*.13/2)/.030/.13/1e6*.13/.14:.0f} MPa; worm block's inner screw {F*(MIDP-.914)/.0655/58e-6/1e6:.0f} MPa; arm screws' grip needed {M/.24/6/1e3:.1f} kN each")
    print(f"  swing: {RP*math.radians(14)/(MOD*math.pi):.1f} turns of the worm, {RP*math.radians(14)/(MOD*math.pi)*3:.0f} of the motor")
WORKS = {"BP-411": (-.45, 0, 0), "H-10020@stop": (-.85, 0, 0), "H-10020": (-.85, 0, 0), "BP-415": (0, 0, 0), "BP-419": (.30, 0, .06), "H-16060": (.30, -.10, .06), "N-16": (.30, -.03, .06), "BP-414": (.46, 0, -.20), "B-25047": (.46, .06, -.20), "BP-413": (.46, .11, -.20), "BP-412": (.46, .16, -.20), "BP-420": (.46, .22, -.20), "N-16@wheel": (.46, .28, -.20),
         "BP-416": (.62, 0, 0), "BP-418": (1.0, 0, 0), "BP-429": (1.35, 0, 0), "H-10040": (1.55, 0, 0), "BP-423": (.62, .42, 0), "BP-422": (.76, .42, 0), "BP-425": (.76, .42, -.07), "H-06060@clamp": (1.12, .42, 0), "BP-432": (.36, .42, .06)}      # how far each piece is pulled along (P, Q, A); Q outward from the middle for pairs
HOUSE = {"BP-417": (-.05, 0, 0), "BP-427": (.15, 0, 0), "BP-426": (.45, 0, 0), "BP-428": (.85, 0, 0), "H-06060": (1.10, 0, 0), "BP-434": (1.25, 0, 0), "H-12130": (1.50, 0, 0), "BP-436": (.62, 0, .10), "BP-431": (1.55, 0, 0), "H-06016": (1.70, 0, 0), "BP-433": (1.70, .10, 0), "BP-435": (2.15, 0, 0)}
def moved(pns, f, name, only=None):
    out = []
    for p in P:
        if p.pn not in pns: continue
        n = Piece(p.pn, p.name, p.page, p.add, p.job, p.joint, p.holds, mat=p.mat); n.placed = []; n.apart = O
        for i, q in enumerate(p.placed): g = q.moved(f(p, q, i)); g.piece = n; n.placed.append(g)
        out.append(n)
    return Sub("x", name, (0, 0), (), [], out)
def explode(table):
    def f(p, q, i):
        d = table[p.pn]; pair = p.pn in ("BP-419", "H-16060", "N-16", "B-25047", "BP-413", "BP-412"); s = -1 if pair and q.lo[1]+q.hi[1] < 0 else 1
        if p.pn == "H-16060": s = -s
        return (d[0]+(.22*i if p.pn == "BP-423" else 0), s*d[1], d[2])
    return f
def pictures():
    from PIL import Image
    S = os.environ.get("SCRATCH") or __import__("tempfile").mkdtemp(); at_ = lambda n: os.path.join(S, n); allp = [p.pn for p in P]
    assert set(WORKS) | set(HOUSE) == set(allp), set(allp) ^ (set(WORKS) | set(HOUSE))
    for n, t, name, h in (("x1", WORKS, "1  The works, pulled apart along the engine's axle", 1180), ("x2", HOUSE, "2  What closes over them, and what holds the drive on the arm", 1050)): kit.draw(moved(list(t), explode(t), name), at_(n+".png"), 0, view=(-46, 20), size=(2000, h), fit=.72)
    out = Image.new("RGB", (2000, 2230)); out.paste(Image.open(at_("x1.png")), (0, 0)); out.paste(Image.open(at_("x2.png")), (0, 1180)); out.save(os.path.join(kit.HERE, "swivel-apart.jpg"), quality=88)
    still = lambda p, q, i: O; works = [p.pn for p in P if p.page in ("plate", "worm", "hub", "stops", "wheel", "motor")]
    back = lambda p, q, i: turned(O, X, -SWING) if p.pn in MOVE else O
    for n, pns, f, t, v in (("s1", works, still, "Before it closes: bells down", (62, 12)), ("s2", works, back, "Sector swung: bells back 14 degrees", (62, 12)), ("s3", allp, still, "Finished, from outside", (55, 14)), ("s4", allp, still, "From the arm's side: the slot waits for the engine", (240, 14))):
        kit.draw(moved(pns, f, t), at_(n+".png"), 0, names=False, view=v, size=(900, 800), fit=.86)
    out = Image.new("RGB", (1800, 1600)); [out.paste(Image.open(at_(f"s{i+1}.png")), (900*(i % 2), 800*(i//2))) for i in range(4)]; out.save(os.path.join(kit.HERE, "swivel-together.jpg"), quality=88)
if __name__ == "__main__":
    if "torque" in sys.argv: torque(); sys.exit()
    if "pictures" in sys.argv: pictures(); sys.exit()
    turn = kit._turn(); bad = own(); print(*(f"  FAIL {x}" for x in bad), sep="\n"); bad = kit.check(SUB)+bad; kit.table(SUB)
    if "draw" in sys.argv: pictures()
    print("All checks pass." if not bad else f"{len(bad)} FAILED"); sys.exit(bool(bad))
