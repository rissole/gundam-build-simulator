#!/usr/bin/env python3
"""A booster top's nose: ribs and stringers, elbow duct, intake grille, rear vent, skins, ochre cheek. The RIGHT one; the left uses the same pieces turned over. Page: nose.md.

Booster axes. It is built standing on a low stand with four stub tenons, 0.45 m high.
    python3 nose.py            the kit's check and this file's own (outline, on and off the neck, louvres);   draw   also the pictures;   strength   the hand calculation
"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit
from kit import Page, Piece, Placed, Shape, box, meet, prism, rod, turned
import topframe as TF
from topframe import HALF, HOUSE, MX, MY, O, S4, X, Y, Z, band, bore, corners, grid, neg, octo, plate, pol, post, put, times, up, within
from spine import sheet                                                  # a flat sheet through four corners, its thickness to the inside
P = []
def add(*a, **k): q = Piece(*a, **k); P.append(q); return q
def screws(*a, **k): return TF.screws(*a, into=P, **k)
pages = [
    Page("n1", "Floor and posts", "drop in, bolts", "low stand", "Screw sleeves and posts to the floor plate first.", "The floor stands on four stub tenons, so the sleeves can only end up where the neck will want them. Four posts rise.", waits=[]),
    Page("n2", "Bushes and collar", "press in by hand", "low stand", "Press the four bushes and the collar in first.", "Four soft liners take the rattle out; a round collar with a fat seal looks down at the fan."),
    Page("n3", "Ribs and stringers", "slot together", "low stand", "Slot all ribs and stringers together first.", "Eight flat ribs, eight straight bars: a cage like an aeroplane's.", waits=["n1"]),
    Page("n4", "Elbow duct", "lower in, push on clips", "low stand", "Clip the elbow duct together first.", "Three bent hoops turn a wide mouth into a round throat, facing down.", waits=["n2", "n3"]),
    Page("n5", "Arches", "bolts from the side", "low stand", "Bolt both arches to the posts first.", "Two crooked arches close the cage: now you see which side is high.", waits=["n4"]),
    Page("n6", "Lifting eyes", "hook under, long screws", "low stand", "Fit both lifting eyes first.", "Each eye hooks under two ties, so the crane pulls straight on the posts."),
    Page("n7", "Grille", "tongues in slots", "bench", "Put the intake grille together first.", "Three thick vanes stand in an ochre frame, a wire screen behind.", waits=[]),
    Page("n8", "Grille on", "hold up, screws from the front", "low stand", "Screw the intake grille to the nose first.", "The nose has a face.", waits=["n4", "n7"], extra=10),
    Page("n9", "Louvres", "pivot in, close the frame", "bench", "Shut the vent's frame round its five louvres first.", "Five blades swing loose on their own ends.", waits=[]),
    Page("n10", "Vent linkage", "push pins", "low stand", "Pin the link bar and the vent motor first.", "One bar ties five blades. Push it: they open together. Then the small motor takes over.", waits=["n3", "n9"], extra=15),
    Page("n11", "Wiring", "plug", "low stand", "Plug in the nose's lead first.", "One plug in the floor feeds vent motor and air sensor; the vent opens once by itself.", waits=["n4", "n10"], extra=12),
    Page("n12", "Side skins", "hang on the ribs, screw", "low stand", "Screw the side skins on first.", "The cage disappears. Between them, three narrow strips.", waits=["n8", "n11"]),
    Page("n13", "Crown", "fit edge to edge, press down", "low stand", "Close the crown first.", "Sloping sheets, then a lid with a slot for the crane's hooks.", waits=["n6", "n12"], extra=5),
    Page("n14", "Ochre cheek", "hook over the edge, screws", "low stand", "Screw the ochre cheek on first.", "Two ribs, a panel and a cap: the first strong colour, on the outer side.", extra=10),
]
# ---- numbers ----
F0, F1 = 2.270, 2.285                                                    # floor plate
T4 = [(kit.I3, O), (kit.I3, (-.06, .84, 0)), (HALF, (0, -.84, 0)), (HALF, (.06, 0, 0))]      # where the four tenons stand, seen from the right rear one
CX, CY = TF.TEN[0]
house = lambda pts, a0, a1: prism([(CX+x, CY+y) for x, y in pts], "z", a0, a1)
grow = lambda g: [(-.040-g, -.040-g), (.010+.41*g, -.040-g), (.040+g, -.010-.41*g), (.040+g, .010+.41*g), (.010+.41*g, .040+g), (-.040-g, .040+g)]
at4 = lambda sh: [kit._put(s, t) for t in T4 for s in sh]
PX, PQ, PT = .655, .300, 3.440                                           # posts
# ---- 1, 2 ----
add("BP-591", "Floor plate", "n1", [plate(octo(.845, -.745, .745, .34), .506, F0, F1)], "bottom of the nose; one hole at the outer side fits the neck's key pin, so the wrong nose stays up", "sleeves and posts are screwed to it", "the low stand", way=[up(.3)], carry="crane", mat="dark", made="aluminium",
    cut=at4([house(grow(.0125), F0-.01, F1+.01)]+[bore((CX, CY+s*.077, F0), Z, .02, .006) for s in (1, -1)])+[bore((s*PX, t*PQ, F0), Z, .02, .0062) for s in (1, -1) for t in (1, -1)]+[post(.66, 0, F0-.01, F1+.01, .0108), post(0, -.585, F0-.01, F1+.01, .0265)]+[bore(pol(45*k+22.5, .533, F0), Z, .02, .003) for k in range(8)]+[bore((s*.036, -.605, F0), Z, .02, .003) for s in (1, -1)])
put(add("BP-592", "Sleeve", "n1", [house(grow(.012), 2.150, F1), box(CX-.052, CX+.052, CY-.095, CY+.095, F1, 2.300)], "drops over a tenon; one M20 through its side will hold it (a later step)", "its flange lies on the floor plate, two screws", "its flange", way=[up(.2)], mat="ochre", made="cast steel",
    cut=[house(grow(.0035), 2.14, 2.31), rod((CX+.03, CY, 2.19), X, .04, .0105), rod((CX+.045, CY, 2.19), X, .03, .0155)]+[bore((CX, CY+s*.077, F1), Z, .02, .0062) for s in (1, -1)]), T4)
put(screws("", "n1", [(CX, CY+.077, 2.300)], neg(Z), 12, .040, "holds a sleeve to the floor plate"), [times(t, m) for t in T4 for m in ((kit.I3, O), (MY, (0, 2*CY, 0)))])
put(add("BP-593", "Anti-rattle bush", "n2", [house(grow(.0033), 2.152, 2.298)], "soft liner, 3 mm: no metal knocks on metal in flight", "pressed into the sleeve", "its tight fit", way=[up(.2)], mat="ivory", made="plastic", carry="pocket", cut=[house(grow(.0003), 2.14, 2.31), rod((CX+.03, CY, 2.19), X, .04, .0105)]), T4)
add("BP-594", "Collar", "n2", [post(0, 0, 2.150, 2.292, .5040, .5000, m=64), post(0, 0, F1, 2.291, .560, .5000, m=64)], "round end of the duct, 20 mm above the top's own sleeve", "the duct's screws go through its flange", "its flange lies on the floor plate", way=[up(.3)], mat="cockpit", made="aluminium", carry="two-hand", cut=[bore(pol(45*k+22.5, .533, F1), Z, .01, .0032) for k in range(8)])
add("OR-1008", "Round seal Ø1008", "n2", [post(0, 0, 2.1305, 2.1495, .5060, .4980, m=64)], "keeps the air in where nose and top meet", "stretched into the collar's lower edge", "its stretch", way=[up(-.05)], mat="rubber", made="rubber", carry="pocket")
# ---- 3 posts, arches ----
add("BP-595", "Post", "n1", [box(PX-.02, PX+.02, PQ-.02, PQ+.02, F1, PT)], "carries the crane's pull from an arch straight down to the floor plate", "one screw from below, two from the side", "stands on the floor plate", mirror="xy", way=[up(.4)], carry="two-hand", mat="steel", made="aluminium",
    cut=[*[bore((PX+.02, PQ, z+.0115), neg(X), .02, .0031) for z in (2.345, 2.700, 3.050, 3.410)], box(PX-.015, PX+.015, PQ-.015, PQ+.015, F1+.06, 3.23), bore((PX, PQ, F1), Z, .05, .006)]+[bore((PX, PQ+.022, z), neg(Y), .045, .006) for z in (3.29, 3.39)])
screws("post", "n1", [(s*PX, t*PQ, F0) for s in (1, -1) for t in (1, -1)], Z, 12, .040, "holds a post", way=[up(-.05)])
def limb(a, b, w):
    L = math.dist(a, b); d = ((b[0]-a[0])/L, (b[1]-a[1])/L); n = (-d[1], d[0]); return prism([a, b, (b[0]+n[0]*w, b[1]+n[1]*w), (a[0]+n[0]*w, a[1]+n[1]*w)], "y", .3205, .3325)
EDGE = [(.905, 3.24), (.905, 3.905), (.8135, 4.168), (.655, 4.315), (-.655, 3.830), (-.815, 3.667), (-.905, 3.485), (-.905, 3.24)]
add("BP-596", "Arch", "n5", [limb(a, b, w) for a, b, w in zip(EDGE, EDGE[1:], (.06, .08, .10, .14, .10, .08, .06))]+[prism([(s*.625, 3.24), (s*.905, 3.24), (s*.905, 3.43), (s*.625, 3.43)], "y", .3205, .3325) for s in (1, -1)], "gives the nose its lopsided crown and hangs it on the crane; turned over it is the left nose's", "two screws into each post", "leans on the posts", at=[O, (0, -.653, 0)], way=[up(.4)], carry="crane", mat="dark", made="forged aluminium",
    cut=[bore((s*PX, .34, z), neg(Y), .03, .0062) for s in (1, -1) for z in (3.29, 3.39)]+[bore((x, .34, z), neg(Y), .03, .0062) for x, z in ((-.10, 3.985), (.10, 4.059))])
screws("arch", "n5", [(s*PX, .3325, z) for s in (1, -1) for z in (3.29, 3.39)], neg(Y), 12, .040, "holds an arch to a post", mirror="y")
P[-2].placed = [Placed(P[-2], O), Placed(P[-2], O, MY)]                  # the rear arch is the front one, pushed back; a flat plate has no front
# ---- 4 eyes ----
add("BP-597", "Arch tie", "n6", [box(-.125, -.075, -.3200, .3200, 3.955, 4.015)], "joins the two arches; the lifting eyes pull at it from below", "one screw through each arch", "held between the arches by hand", at=[O, (.20, 0, .074)], way=[up(-.12)], mat="steel", made="steel", cut=[bore((-.10, s*.3205, 3.985), (0, -s, 0), .03, .006) for s in (1, -1)]+[bore((-.10, s*.12, 3.95), Z, .07, .0062) for s in (1, -1)])
screws("tie", "n6", [(-.10, .3325, 3.985), (.10, .3325, 4.059)], neg(Y), 12, .040, "holds an arch tie", mirror="y")
add("BP-598", "Lifting eye", "n6", [rod((0, .105, 4.010), Y, .030, .055, .028, m=28), box(-.125, -.046, .105, .135, 3.930, 3.9545), box(.046, .125, .105, .135, 4.000, 4.0285)], "the crane's hooks go in here through the slot in the lid", "hooked under both ties, a long screw through each", "its two arms under the ties", mirror="y", way=[up(-.12)], mat="yellow", made="forged steel", carry="hand", cut=[bore((-.10, .12, 3.92), Z, .05, .006), bore((.10, .12, 3.99), Z, .05, .006)])
screws("eye", "n6", [(-.10, .12, 4.015), (.10, .12, 4.089)], neg(Z), 12, .080, "holds a lifting eye up under a tie", mirror="y", way=[up(.10)])
# ---- 5 cage ----
GZ = (2.73, 3.33)                                                        # the grille's screws, as far below its middle as above, so one grille side fits left and right
RB = octo(.915, -.785, .785, .3535); LEV = (2.345, 2.700, 3.050, 3.410); STR = [(.904, .420), (.553, .774)]
rib = lambda z: [band(RB, .045, i, z-.003, z+.003) for i in (7, 0, 1)]+[box(PX+.0205, .880, s*PQ-.02, s*PQ+.02, z-.003, z+.003) for s in (1, -1)]+[box(PX+.0205, PX+.030, s*PQ-.02, s*PQ+.02, z-.003, z+.022) for s in (1, -1)]
add("BP-599", "Side rib", "n3", rib(LEV[0]), "flat plate that gives the skin its shape; the same all the way up, and turned half round on the other side", "slots for four stringers, one screw into a post", "rests against two posts", at=[up(z-LEV[0]) for z in LEV], mirror="x", way=[(.35, 0, 0)], mat="cockpit", made="aluminium",
    cut=[box(x-.0113, x+.0113, s*y-.0113, s*y+.0113, 2.3, 2.4) for x, y in STR for s in (1, -1)]+[box(.84, .9062, *sorted((s*.3195, s*.3335)), 2.3, 2.4) for s in (1, -1)]+[bore((PX+.035, s*PQ, LEV[0]+.0115), neg(X), .02, .0032) for s in (1, -1)])
add("BP-600", "Stringer", "n3", [box(x-.011, x+.011, y-.011, y+.011, 2.325, 3.460) for x, y in STR[:1]], "ties the ribs together; the skins are screwed to it", "threaded down through the slots of four ribs", "its tight slots", at=[O, (STR[1][0]-STR[0][0], STR[1][1]-STR[0][1], 0)], mirror="xy", way=[up(.0)], mat="steel", made="aluminium")
P[-1].cut = [bore((.88, .42, z), X, .04, .0031) for z in (2.42, 3.36)]+[bore((.904, .40, z), Y, .04, q) for z, q in ((2.40, .0031), (2.5515, .0031), (2.83, .0031), (3.27, .0031), *((z, .0041) for z in GZ), (2.93, .0031))]
s = screws("rib", "n3", [(PX+.030, PQ, LEV[0]+.0115)], neg(X), 6, .016, "holds a rib to a post"); put(s, [times(m, (kit.I3, up(z-LEV[0]))) for z in LEV for m in ((kit.I3, O), (MX, O))])
# ---- 6 elbow: its bend's middle line lies along P at (Q .79, A 2.30) ----
BQ, BA = .790, 2.300; A3 = lambda t, r: (BQ-r*math.sin(t*math.pi/2), BA+r*math.cos(t*math.pi/2))
sec = lambda t: (.53-.03*t, .44+.06*t, .73+.06*t, .06+.44*t)               # half width, half height, middle radius, corner radius
def gore(t0, t1, g0=0, g1=.003):
    """Bent sheet duct between two planes through the bend's middle line; from a rounded box (t 0, the mouth) to a circle (t 1). g0..g1: how far outside the duct's inner face."""
    def off(x, r, t):
        a, b, c, k = sec(t); u, v = abs(x)-(a-k), abs(r-c)-(b-k); return math.hypot(max(u, 0), max(v, 0))+min(max(u, v), 0)-k
    def depth(p):
        y, z = BQ-p[1], p[2]-BA; r = math.hypot(y, z); th = math.atan2(y, z); s = off(p[0], r, max(0, min(1, th/(math.pi/2)))); return min((g1-s)*.85, (s-g0)*.85, r*math.sin(max(-1.5, min(1.5, th-t0*math.pi/2))), r*math.sin(max(-1.5, min(1.5, t1*math.pi/2-th))))
    def ring(t, g):
        a, b, c, k = sec(t); out = []
        for j, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
            for i in range(9): w = math.radians(90*j+90*i/8); x, r = sx*(a-k)+(k+g)*math.cos(w), c+sy*(b-k)+(k+g)*math.sin(w); out.append((x, *A3(t, r)))
        return out
    n = max(1, round((t1-t0)*12)); L = [t0+(t1-t0)*i/n for i in range(n+1)]; R = [[ring(t, g) for t in L] for g in (g0, g1)]; m = 36; fs = []
    for S in R: fs += [("soft", [a[i], a[(i+1) % m], b[(i+1) % m], b[i]]) for a, b in zip(S, S[1:]) for i in range(m)]
    fs += [("soft", [R[0][e][i], R[0][e][(i+1) % m], R[1][e][(i+1) % m], R[1][e][i]]) for e in (0, -1) for i in range(m)]
    return kit._hull([v for f in fs for v in f[1]], depth, fs)
J = (1/3, 2/3); lip = .0028
def hoop(pn, name, t0, t1, job, joint, holds, extra=(), **k): return add(pn, name, "n4", [gore(t0, t1), *([gore(t0, t0+lip, .003, .014)] if t0 else [gore(0, .003, .003, .0095)]), *([gore(t1-lip, t1, .003, .014)] if t1 < 1 else []), *extra], job, joint, holds, mat="cockpit", made="aluminium", carry="two-hand", **k)
hoop("BP-601", "Throat hoop", J[1]+.0002, .9999, "the round end of the elbow", "eight screws through the collar into the floor plate", "stands on the collar", [post(0, 0, 2.2925, 2.299, .560, .5005, m=64)], way=[up(1.6)], cut=[bore(pol(45*k+22.5, .533, 2.29), Z, .01, .0032) for k in range(8)])
screws("throat", "n4", [pol(22.5, .533, 2.299)], neg(Z), 6, .025, "holds throat hoop and collar to the floor plate", around=(8, O, Z))
hoop("BP-602", "Middle hoop", J[0]+.0002, J[1]-.0002, "turns the air down", "clips over the folded edges", "lies on the throat hoop", way=[up(1.4)], cut=[])
hoop("BP-603", "Mouth hoop", .0001, J[0]-.0002, "the wide mouth, facing forward", "clips over the folded edges; the grille's screen presses on it", "lies on the middle hoop", way=[up(1.4)])
def clip(t, i):
    a, b, c, k = sec(t); w = math.radians((35, 90, 145, 215, 270, 325)[i]); sx, sy = (round(math.cos(w), 6) > 0)-(round(math.cos(w), 6) < 0), (round(math.sin(w), 6) > 0)-(round(math.sin(w), 6) < 0)
    q = (sx*(a-k)+(k+.0115)*math.cos(w), c+sy*(b-k)+(k+.0115)*math.sin(w)); y, z = A3(t, q[1]); th = t*math.pi/2; er = (0, -math.sin(th), math.cos(th)); n = (math.cos(w), er[1]*math.sin(w), er[2]*math.sin(w)); along = (0, -math.cos(th), -math.sin(th)); return (q[0], y, z), n, along
def clips(t):
    out = []
    for i in range(6): c, n, al = clip(t, i); e = kit._cross(al, n); out.append((tuple(zip(e, al, n)), c))
    return out
put(add("BP-604", "Seam clip", "n4", [box(-.022, .022, -.0095, -.0062, -.006, .010), box(-.022, .022, .0062, .0095, -.006, .010), box(-.022, .022, -.0095, .0095, .0038, .010)], "holds two folded edges together", "pushed on, springs shut", "its spring", way=[up(.05)], mat="yellow", made="spring steel", carry="pocket"), clips(J[0])+clips(J[1]))
# ---- 7, 8 grille ----
GA, GQ = 3.030, .801
pa = lambda pts, q0, q1: prism(pts, "y", q0, q1)
add("BP-605", "Grille side", "n7", [pa([(.53, GA-.58), (.55, GA-.58), (.67, GA-.46), (.67, GA+.46), (.55, GA+.58), (.53, GA+.58)], GQ, .890)], "side of the ochre frame", "two screws into a stringer", "lies on the bench", mirror="x", way=[(.2, 0, 0)], mat="ochre", made="aluminium",
    cut=[box(.566, .662, .809, .882, GA-.44, GA+.44)]+[box(.52, .561, .8295, .8605, GA+s*.51-.0305, GA+s*.51+.0305) for s in (1, -1)]+[c for z in GZ for c in (rod((.553, .812, z), Y, .09, .0085), bore((.553, .80, z), Y, .02, .0042))])
add("BP-606", "Grille rail", "n7", [box(-.5297, .5297, GQ, .890, GA+.4405, GA+.58), box(-.5600, .5600, .830, .860, GA+.48, GA+.54)], "top and bottom of the frame, the same part", "a tongue in each side", "its tongues", way=[up(0)], mat="ochre", made="aluminium", cut=[box(-.50, .50, .809, .882, GA+.466, GA+.572)]+[box(x-.0203, x+.0203, .8397, .8603, GA+.43, GA+.4605) for x in (-.32, 0, .32)])
put(P[-1], [(kit.I3, O), (TF.MZ, up(2*GA))])
VN = [(-.018, .850), (.018, .850), (.050, .895), (.020, .970), (-.020, .970), (-.050, .895)]
add("BP-607", "Intake vane", "n7", [prism([(x, y) for x, y in VN], "z", GA-.40, GA+.40), box(-.020, .020, .840, .860, GA-.460, GA+.460)], "keeps big birds out and straightens the air", "its tongues in both rails", "its lower tongue", at=[(x, 0, 0) for x in (-.32, 0, .32)], way=[up(0)], mat="dark", made="cast aluminium")
W = [rod((x*.0755, .806, GA-.436), Z, .872, .002, m=5) for x in range(-6, 7)]+[rod((-.524, .806, GA+z*.0745), X, 1.048, .002, m=5) for z in range(-5, 6)]
add("BP-608", "Bird screen", "n7", W+[box(-.527, .527, .801, .811, GA+s*.431-.006, GA+s*.431+.006) for s in (1, -1)]+[box(s*.521-.006, s*.521+.006, .801, .811, GA-.437, GA+.437) for s in (1, -1)], "stops small birds and stones", "trapped between vanes and duct", "lies on the bench, the frame goes together round it", way=[(0, .15, 0)], mat="steel", made="stainless wire")
screws("grille", "n8", [(s*.553, .812, z) for s in (1, -1) for z in GZ], neg(Y), 8, .040, "holds the grille to a stringer", way=[(0, .12, 0)])
P[-1].page = "n8"
# ---- 9, 10 vent ----
RAILZ = (2.6475, 3.4525)                                                  # middle of the vent's bottom and top rail
VA, VQ = 3.050, -.790; PIV = [2.745+.1525*k for k in range(5)]
add("BP-609", "Vent jamb", "n9", [box(.455, .500, -.840, -.745, 2.630, 3.470)]+[box(.500, .564, -.7915, -.7855, z-.02, z+.02) for z in (2.83, 3.27)], "side of the vent, with a bearing hole for each louvre", "two screws into each rail; two ears on a stringer", "lies on the bench", mirror="x", way=[(.024, -.2, 0), (.024, 0, 0)], mat="dark", made="aluminium",
    cut=[bore((.45, VQ, z), X, .03, .0083) for z in PIV]+[c for z in RAILZ for c in (bore((.45, -.79, z), X, .06, .0042), rod((.492, -.79, z), X, .02, .0083))]+[bore((.553, -.80, z), Y, .03, .0032) for z in (2.83, 3.27)])
add("BP-610", "Vent rail", "n9", [box(-.4545, .4545, -.840, -.745, 2.630, 2.665)], "top and bottom of the vent, the same part", "a screw at each end, two to be safe", "held between the jambs", at=[O, up(.805)], way=[(0, -.2, 0)], mat="dark", made="aluminium", cut=[bore((s*.455, -.79, RAILZ[0]), (-s, 0, 0), .04, .004) for s in (1, -1)])
blade = [kit._put(b, turned(O, X, -9)) for b in (box(-.3940, .4500, -.0040, .0040, -.079, .079), box(-.4500, -.3935, -.0040, .0040, -.079, -.009))]
at0 = lambda sh: [kit._put(s, (kit.I3, (0, VQ, PIV[0]))) for s in sh]
add("BP-611", "Louvre", "n9", at0(blade+[rod((.449, 0, 0), X, .026, .008), rod((-.393, 0, 0), neg(X), .082, .008)]+[box(-.408, -.400, .000, .058, -.007, .007)]), "lets warm air out of the nose when the booster stands still; shut in flight", "round ends in the jambs' holes", "one jamb, until the second closes the frame", at=[up(z-PIV[0]) for z in PIV], way=[(0, -.2, 0)], mat="dark", made="aluminium", cut=[bore((-.41, VQ+.050, PIV[0]), X, .012, .0042)])
P.sort(key=lambda p: p.pn == "BP-609"); jamb = P.pop(); P.append(jamb)    # the jambs close the frame round the blades
screws("vent", "n9", [(.492, -.79, z) for z in RAILZ], neg(X), 8, .040, "holds a jamb to a rail", mirror="x")
LQ = VQ+.050
add("BP-612", "Link bar", "n10", [box(-.418, -.4085, LQ-.008, LQ+.008, PIV[0]-.02, PIV[-1]+.02), box(-.418, -.4085, LQ-.004, LQ+.040, 2.99, 3.01)], "moves all five louvres together", "a pin through each louvre's arm", "one hand", way=[(0, .1, 0)], mat="ochre", made="aluminium", cut=[bore((-.42, LQ, z), X, .02, .0042) for z in PIV]+[bore((-.42, LQ+.033, 3.0), X, .02, .0042)])
add("D-08025", "Dowel 8×25", "n10", [rod((-.423, LQ, PIV[0]), X, .025, .004, m=10)], "hinge between link bar and louvre", "a push fit in the bar, free in the arm", "its fit", at=[up(z-PIV[0]) for z in PIV]+[(0, .033, 3.0-PIV[0])], way=[(-.02, 0, 0)], mat="yellow", carry="pocket")
add("BP-613", "Vent motor", "n10", [rod((-.402, LQ+.033, 2.900), Z, .070, .017), box(-.4070, -.3990, LQ+.026, LQ+.040, 2.970, 3.008), box(-.425, -.379, LQ+.045, LQ+.053, 2.892, 2.968)], "pushes the link bar 40 mm up; holds still without power", "its rod on the last pin, two screws at its foot", "its pin", way=[(0, .10, 0)], mat="green", made="steel and plastic", carry="pocket", ready="Sealed screw motor, 116 mm", cut=[bore((-.41, LQ+.033, 3.0), X, .02, .0042)])
add("BP-614", "Motor bracket", "n10", [box(-.5435, -.379, LQ+.0535, LQ+.0595, 2.892, 2.968), box(-.5435, -.5375, -.7625, LQ+.0595, 2.892, 2.968), box(-.5635, -.5375, -.7625, -.7565, 2.892, 2.968)], "holds the motor to a stringer", "one screw into the stringer, two into the motor", "held by hand", way=[(0, .10, 0)], mat="dark", carry="pocket", cut=[bore((-.40, LQ+.07, z), neg(Y), .03, .0032) for z in (2.905, 2.955)]+[bore((-.553, -.75, 2.93), neg(Y), .02, .0032)])
screws("motor", "n10", [(-.40, LQ+.0595, z) for z in (2.905, 2.955)], neg(Y), 6, .016, "holds the motor to its bracket"); next(p for p in P if p.pn == "BP-613").cut += [bore((-.40, LQ+.054, z), neg(Y), .0135, .003) for z in (2.905, 2.955)]
screws("bracket", "n10", [(-.553, -.7565, 2.93)], neg(Y), 6, .016, "holds the motor bracket to its stringer")
# ---- 11 wiring ----
SP, SN = (0, *A3(.55, sec(.55)[2]+sec(.55)[1]+.003)), (0, -math.sin(.55*math.pi/2), math.cos(.55*math.pi/2))
add("BP-615", "Air sensor", "n11", [rod(tuple(p-.045*n for p, n in zip(SP, SN)), SN, .046, .0070), rod(tuple(p+.0005*n for p, n in zip(SP, SN)), SN, .022, .014, m=6)], "tells how warm the air is, so the vent knows when to open", "screws into the middle hoop", "its thread", way=[tuple(.12*n for n in SN)], mat="green", made="steel and plastic", carry="pocket", ready="Sealed sensor, 68 mm")
next(p for p in P if p.pn == "BP-602").cut.append(rod(tuple(p-.02*n for p, n in zip(SP, SN)), SN, .04, .0074))
E = tuple(p+.0235*n for p, n in zip(SP, SN))
add("BP-616", "Nose lead", "n11", [post(0, -.585, 2.2003, 2.300, .025, m=20), post(0, -.585, 2.1900, 2.2003, .0145), box(-.046, .046, -.640, -.5625, F1+.0005, 2.293)]+kit.pipe([(0, -.585, 2.300), (0, -.640, 2.360), (0, -.640, 2.800), (-.340, -.600, 2.930), (-.3775, LQ+.033, 2.935)], .006, m=8)+kit.pipe([(0, -.640, 2.800), (0, -.500, 3.10), tuple(p+.03*n for p, n in zip(E, SN)), E], .005, m=8), "brings the power up from the neck; the plug sits down on the top's as the nose is lowered", "its foot plate, two screws; a plug at each end", "its plugs", way=[up(.06)], mat="rubber", made="copper and rubber", cut=[bore((s*.036, -.605, 2.28), Z, .02, .0032) for s in (1, -1)])
screws("plug", "n11", [(s*.036, -.605, 2.293) for s in (1, -1)], neg(Z), 6, .016, "holds the nose's plug to the floor plate")
# ---- 12, 13 skins, 14 cheek ----
W2 = octo(.922, -.792, .792, .3565); W4 = octo(.742, -.592, .592, .337); LO = [(*p, 2.320) for p in W2]; H3 = [(p, q, 3.672+.225*p) for p, q in W2]; H4 = [(p, q, 4.112+.375*p) for p, q in W4]; TH = .005
def gap(q, g=.0015):
    c = [sum(v[i] for v in q)/4 for i in range(3)]; return [tuple(v[i]+(c[i]-v[i])*g/math.dist(v, c) for i in range(3)) for v in q]
face = lambda i, a, b: sheet(gap([a[i], a[(i+1) % 8], b[(i+1) % 8], b[i]]), -TH)
def tri(a, b, c, t):
    """Flat three-cornered sheet, t thick on its inner side (a, b, c anticlockwise seen from outside)."""
    u = kit._unit([q-p for p, q in zip(a, b)]); w = [q-p for p, q in zip(a, c)]; n = kit._unit(kit._cross(u, w)); v = kit._cross(n, u); return kit._put(prism([(0, 0), (math.dist(a, b), 0), (kit._dot(w, u), kit._dot(w, v))], "z", -t, 0), (tuple(zip(u, v, n)), a))
def bent(i, a, b): q = gap([a[i], a[(i+1) % 8], b[(i+1) % 8], b[i]]); return [tri(q[0], q[1], q[2], TH), tri(q[0], q[2], q[3], TH)]      # the crown's sides are slightly twisted
add("BP-617", "Outer side skin", "n12", [face(i, LO, H3) for i in (7, 0, 1)], "one folded sheet: the high side and its two corners", "four screws into the stringers", "hangs on the ribs", way=[(.35, 0, 0)], mat="ivory", made="aluminium", carry="crane")
add("BP-618", "Inner side skin", "n12", [face(i, LO, H3) for i in (3, 4, 5)], "the low side and its two corners", "four screws into the stringers", "hangs on the ribs", way=[(-.35, 0, 0)], mat="ivory", made="aluminium", carry="crane")
add("BP-619", "End strip", "n12", [box(-.562, .562, .786, .792, 2.320, 2.470)], "closes the face under the grille and under the vent", "two screws into the stringers", "held by hand", way=[(0, .12, -.025), (0, 0, -.025)], mat="ivory", made="aluminium", cut=[bore((s*.553, .80, 2.40), neg(Y), .03, .0032) for s in (1, -1)])
put(P[-1], [(kit.I3, O), (MY, up(.1515)), (MY, O)])
SK = [(.922, s*.420, z) for s in (1, -1) for z in (2.42, 3.36)]
for p in P:
    if p.pn in ("BP-617", "BP-618"): p.cut += [bore((k*.93, y, z), (-k, 0, 0), .03, .0032) for _, y, z in SK for k in (1, -1)]
screws("skin", "n12", SK, neg(X), 6, .016, "holds a side skin", mirror="x")
s = screws("strip", "n12", [(.553, .792, 2.40)], neg(Y), 6, .016, "holds an end strip"); put(s, [times(t, m) for t in ((kit.I3, O), (MY, O), (MY, up(.1515))) for m in ((kit.I3, O), (MX, O))])
def lip4(i, j):
    """A crown skin's folded lip along its edge at corner i, 25 mm wide towards corner j, just inside the end skin: that one lies on it."""
    mix = lambda a, b, t: tuple(p+(q-p)*t for p, q in zip(a, b)); lo, hi = (mix(H3[i], H4[i], t) for t in (.06, .92)); o = [mix(H3[k], H4[k], t) for t in (.06, .92) for k in (j,)]
    q = [lo, mix(lo, o[0], .025/math.dist(lo, o[0])), mix(hi, o[1], .025/math.dist(hi, o[1])), hi]; n = kit._unit(kit._cross([b-a for a, b in zip(q[0], q[1])], [b-a for a, b in zip(q[0], q[3])])); n = n if n[2] > 0 else neg(n)
    q = [tuple(a-(TH+.001)*b for a, b in zip(p, n)) for p in q]; f = lambda a, b, c: tri(a, b, c, .003) if kit._dot(kit._cross([y-x for x, y in zip(a, b)], [y-x for x, y in zip(a, c)]), n) > 0 else tri(a, c, b, .003); return [f(q[0], q[1], q[2]), f(q[0], q[2], q[3])]
add("BP-620", "Outer crown skin", "n13", [g for i in (7, 0, 1) for g in bent(i, H3, H4)]+lip4(2, 3)+lip4(7, 6), "the high side leaning in", "folded edge over the wall, two screws into the arches", "lies on the edge of the side skin and on the arches", way=[up(.3)], mat="ivory", made="aluminium", carry="two-hand")
add("BP-621", "Inner crown skin", "n13", [g for i in (3, 4, 5) for g in bent(i, H3, H4)]+lip4(3, 2)+lip4(6, 7), "the low side leaning in", "folded edge over the wall, two screws into the arches", "lies on the edge of the side skin and on the arches", way=[up(.3)], mat="ivory", made="aluminium", carry="two-hand")
# two screws through each crown skin into the arches' sloping edges
CROWN = [("BP-620", (.846, .3265, 4.045), (.9285, 0, .3714)), ("BP-621", (-.848, .3265, 3.585), (-.8825, 0, .4703))]
for pn, o, u in CROWN:
    sk = next(p for p in P if p.pn == pn); out = max(t*.0002 for t in range(-60, 150) if sk.placed[0].depth(tuple(a+t*.0002*b for a, b in zip(o, u))) > 0); o = tuple(a+out*b for a, b in zip(o, u)); d = tuple(-b for b in u)
    P.append(Piece("H-06016@crown"+("" if pn == "BP-620" else "2"), "Screw M6×16", "n13", TF.screw(o, d, .016, .006), "holds a crown skin", "M6 thread in an arch's edge", "its thread, turned in by hand", mirror="y", way=[tuple(.06*b for b in u)], tool="torque wrench", mat="yellow", carry="pocket", apart=tuple(.12*b for b in u)))
    sk.cut += [bore((o[0]+.002*u[0], s*o[1], o[2]+.002*u[2]), d, .03, .0033) for s in (1, -1)]; next(p for p in P if p.pn == "BP-596").cut.append(bore(o, d, .0175, .003))
up4 = [(p, q, 3.482) for p, q in W2]
add("BP-622", "End crown skin", "n13", [sheet(gap([up4[2], up4[3], H3[3], H3[2]], .004), -TH), *bent(2, H3, H4)], "slopes back over the grille; the same over the vent", "its foot behind the face, its top under the lid", "lies on the lips of the two crown skins", mirror="y", way=[up(.3)], mat="ivory", made="aluminium", carry="two-hand")
c, n = math.cos(math.atan(.375)), math.sin(math.atan(.375)); tilt = (((c, 0, -n), (0, 1, 0), (n, 0, c)), (0, 0, 4.1135)); inn = [(x/c*.996, y*.996) for x, y in W4]
lid = lambda pts: kit._put(prism(pts, "z", -.0045, .0005), tilt); SL2, SQ = .085, .165; a, b = inn[0][0], inn[2][1]; k = inn[0][1]; e = inn[2][0]
add("BP-623", "Lid", "n13", [lid([(a, SQ), (a, -k), (e, b), (-e, b), (-a, -k), (-a, SQ)]), lid([(-a, -SQ), (-a, k), (-e, -b), (e, -b), (a, k), (a, -SQ)]), lid([(SL2, -SQ), (a, -SQ), (a, SQ), (SL2, SQ)]), lid([(-a, -SQ), (-SL2, -SQ), (-SL2, SQ), (-a, SQ)])], "shuts the crown; its slot lets the hooks reach the two eyes", "four screws into the arches", "lies on the arches", way=[up(.3)], mat="ivory", made="aluminium", carry="two-hand")
roof = lambda x: 4.1140+.375*x
LS = [(x, .3265, roof(x)) for x in (-.45, .45)]; nn = (n, 0, -c)
q = Piece("H-06016@lid", "Screw M6×16", "n13", TF.screw((LS[0][0], .3265, LS[0][2]+.0005), nn, .016, .006), "holds the lid", "M6 thread in an arch's edge", "its thread, turned in by hand", at=[O, (.90, 0, .3375)], mirror="y", way=[(-.06*n, 0, .06*c)], tool="torque wrench", mat="yellow", carry="pocket"); P.append(q)
for p in P:
    if p.pn == "BP-623": p.cut += [bore(tuple(v[i]-.01*nn[i] for i in range(3)), nn, .03, .0034) for x, y, z in LS for v in ((x, y, z), (x, -y, z))]
    if p.pn == "BP-596": p.cut += [bore(v, nn, .03, .0034) for v in LS]
CR = [[(.9255, 2.970), (.9505, 2.970), (.9505, 3.975), (.9255, 3.905)], [(.9255, 3.905), (.9505, 3.975), (.777, 4.450), (.757, 4.425)], [(.757, 4.425), (.777, 4.450), (.430, 4.450), (.430, 4.310)]]
add("BP-624", "Cheek rib", "n14", [prism(q, "y", .375, .383) for q in CR]+[box(.9255, .9305, .383, .410, z-.02, z+.02) for z in (3.05, 3.45, 3.80)], "gives the cheek its depth and its bend", "three screws through the side skin", "hooks over the crown's edge", mirror="y", way=[(.15, 0, .05), (0, 0, .05)], mat="dark", made="aluminium", cut=[bore((.94, .398, z), neg(X), .03, .0032) for z in (3.05, 3.45, 3.80)])
s = screws("cheek", "n14", [(.9305, .398, z) for z in (3.05, 3.45, 3.80)], neg(X), 6, .016, "holds a cheek rib", mirror="y")
for p in P:
    if p.pn == "BP-617": p.cut += [bore((.93, s_*.398, z), neg(X), .03, .0034) for s_ in (1, -1) for z in (3.05, 3.45, 3.80)]
add("BP-625", "Cheek panel", "n14", [box(.951, .955, -.500, .500, 2.950, 3.975)]+[box(.9245, .951, s*.498-.002, s*.498+.002, 2.950, 3.900) for s in (1, -1)]+[box(.9245, .951, -.496, .496, 2.950, 2.954)], "the big ochre plate, seen from the side", "two screws into the ribs", "hangs on the ribs", way=[(.2, 0, 0)], mat="ochre", made="aluminium", carry="two-hand", cut=[bore((.96, s*.379, 3.25), neg(X), .03, .0032) for s in (1, -1)])
CAP = [[(.955, -.500, 3.979), (.955, .500, 3.979), (.781, .400, 4.460), (.781, -.400, 4.460)], [(.780, -.400, 4.460), (.780, .400, 4.460), (.300, .400, 4.460), (.300, -.400, 4.460)], [(.300, -.400, 4.457), (.300, .400, 4.457), (.418, .400, 4.302), (.418, -.400, 4.302)]]
add("BP-626", "Cheek cap", "n14", [sheet(q, -.004) for q in CAP]+[box(.42, .775, s*.398-.002, s*.398+.002, 4.40, 4.457) for s in (1, -1)], "folds over the top edge: the ochre corner you see from everywhere", "two screws into the ribs", "hooks over the ribs", way=[up(.2)], mat="ochre", made="aluminium", carry="two-hand", cut=[bore((.60, s*.379, 4.47), neg(Z), .03, .0034) for s in (1, -1)])
screws("panel", "n14", [(.955, s*.379, 3.25) for s in (1, -1)], neg(X), 6, .016, "holds the cheek panel")
screws("cap", "n14", [(.60, s*.379, 4.460) for s in (1, -1)], neg(Z), 6, .016, "holds the cheek cap")
for p in P:
    if p.pn == "BP-624": p.cut += [bore((.96, .379, 3.25), neg(X), .03, .0031), bore((.60, .379, 4.47), neg(Z), .04, .0031)]
P.insert(next(i for i, p in enumerate(P) if p.pn == "BP-605"), P.pop(next(i for i, p in enumerate(P) if p.pn == "BP-608")))      # the screen lies on the bench first, the frame round it
order = [p.id for p in pages]; P.sort(key=lambda p: order.index(p.page))
SUB = kit.Sub("nose", "Booster nose, right", (591, 629), (-.93, .961, -.842, .972, 2.130, 4.467), pages, P, view=(-142, 16), units=2)

def louvres(t):
    """Every louvre, the link bar, its pins and the motor's rod at t of the way open."""
    deg = -50*t; out = []
    for q in (q for p in P for q in p.placed if p.pn in ("BP-611", "BP-612", "D-08025")):
        z = next((z for z in PIV if abs(z-(q.lo[2]+q.hi[2])/2) < .03), None); R = turned((0, VQ, PIV[0]), X, deg)
        if q.key == "BP-611": out.append(q.moved(turned((0, VQ, z), X, deg)))
        else: v = turned((0, VQ, 0), X, deg); a = kit._mv(v[0], (0, LQ, 0)); out.append(q.moved(tuple(p_+o-b for p_, o, b in zip(a, v[1], (0, LQ, 0)))))
    return out
def extra():
    bad = []; every = [q for p in P for q in p.placed]
    L = [(2.26, .86, .76, .34, 0), (2.32, .93, .81, .36, 0), (3.68, .93, .80, .36, .225), (4.12, .75, .60, .34, .375)]
    def out(x, y, z):
        """How far a point is outside top()'s nose; its grille, vent and cheek are boxes of their own."""
        if abs(x) <= .671 and .78 <= y <= .891 and 2.449 <= z <= 3.611 or abs(x) <= .372 and .84 <= y <= .971 and 2.56 < z < 3.5 or abs(x) <= .5601 and -.841 <= y <= -.74 and 2.629 <= z <= 3.471: return 0
        if .29 <= x <= .9551 and abs(y) <= .5001 and 2.949 <= z <= 4.461 and z > (4.10+.375*x if x < .75 else 0): return 0
        for a, b in zip(L, L[1:]):
            t = (z-a[0]-a[4]*x)/(b[0]+b[4]*x-a[0]-a[4]*x)
            if t <= 1: t = max(t, 0); w, d, c = (a[i]+(b[i]-a[i])*t for i in (1, 2, 3)); return -within(octo(w, -d, d, c), x, y)
        return max(z-4.12-.375*x, 0)*.94
    worst = 9
    for q in every:
        if q.hi[2] <= 2.301: continue
        v = max(out(*c) for c in corners(q) if c[2] > 2.26); worst = min(worst, -v)
        if v > .0015 and not q.key.startswith("H-06"): bad.append(f"{q.key} {q.piece.name} stands {v*1000:.0f} mm out of the outline")
    neck = [q for p in TF.P for q in p.placed if q.hi[2] > 2.08]; mine = [q for q in every if q.lo[2] < 2.45]
    for o in [up(.25*i/50) for i in range(51)]:
        for q in mine: bad += [f"going down on the neck: {q.key} meets {b.key} {o[2]*1000:.0f} mm up" for b in neck if meet(q, b, o, 300)]
    key = next(q for q in neck if q.key == "D-20300"); floor = next(q for q in mine if q.key == "BP-591")
    if not meet(floor, key.moved(((-1, 0, 0), (0, -1, 0), (0, 0, 1)) and turned(O, Z, 180))): bad.append("the key pin doesn't stop the wrong nose")
    for s in TF.TEN:                                             # the M20 of the later step, with its head
        for f in (1, -1):
            b = kit._Wall(rod((f*(s[0]+.0455), s[1], 2.19), (-f, 0, 0), .060, .0098), "M20"); h = kit._Wall(rod((f*(s[0]+.0455), s[1], 2.19), (f, 0, 0), .020, .0150), "M20 head")
            bad += [f"the {w.key} meets {q.key}" for w in (b, h) for q in neck+mine if meet(w, q)]
    still = [q for q in every if q.key not in ("BP-611", "BP-612", "D-08025", "BP-613")]
    for i in range(11):
        M = louvres(i/10); bad += [f"opening the vent: {q.key} meets {b.key} at {i*10}%" for q in M for b in still if meet(q, b, budget=300)]
        bad += [f"opening the vent: {a.key} meets {b.key} at {i*10}%" for j, a in enumerate(M) for b in M[j+1:] if meet(a, b, budget=300)]
    bad = list(dict.fromkeys(bad)); print(*("  FAIL "+x for x in bad), sep="\n") if bad else print(f"  Outline kept; down over the four tenons, the key pin and the plug; the wrong nose refused; M20 fits; louvres open 50 degrees: clear."); return bad
def strength():
    n = kit.kilos(SUB); tot = n+kit.kilos(TF.SUB)+170+350+64; F = tot*9.81*3
    print(f"  Nose {n:.0f} kg; a full top {tot:.0f} kg: {tot*9.81/1000:.1f} kN at rest, {F/1000:.0f} at three times rest.")
    print(f"  Then: eye {F/2/(2*.027*.030)/1e6:.0f} MPa; arch tie, 0.64 m with the pull 0.12 from its middle {F/4*.20/(.05*.06**2/6)/1e6:.0f}; arch's top beam, 1.3 m, pulled near its middle {F/4*.55/(.012*.14**2/6)/1e6:.0f}; four M12 pairs in the posts {F/4/2/84.3e-6/1e6:.0f} shear; one M12 under a post {F/4/84.3e-6/1e6:.0f}; floor plate between post and sleeve, 0.12 m apart {F/4*.12/2/(.20*.015**2/6)/1e6:.0f}.")
OFF = {"n4": {"BP-601": O, "BP-602": (0, -.10, .30), "BP-603": (0, .25, .62), "BP-604": (0, 0, .16), "H-06025": up(-.30)}, "n8": {"BP-605": O, "BP-606": O, "BP-607": O, "BP-608": O, "H-08040@grille": (0, .45, 0)}, "n5": {"H-12040@arch": (0, .15, 0)},
    "n13": {"BP-620": (.45, 0, 0), "BP-621": (-.45, 0, 0), "BP-622": (0, .45, 0), "BP-623": up(.35), "H-06016@lid": up(.60)}, "n14": {"BP-624": O, "H-06016@cheek": (.12, 0, 0), "BP-625": (.55, 0, -.25), "BP-626": up(.40), "H-06016@panel": (.75, 0, -.25), "H-06016@cap": up(.55)}}
def pictures():
    v = (-142, 16)
    TF.sheet_of(SUB, "nose", [(p.id, v if p.id != "n14" else (35, 14), OFF.get(p.id, {}), {}, *([("BP-605", "BP-606", "BP-607", "BP-608")] if p.id == "n8" else [])) for p in pages], "Booster nose, right: page by page")
    TF.together(SUB, "nose", [("The cage with its duct", (-142, 16), ("n7", "n8", "n9", "n10", "n11", "n12", "n13", "n14")), ("Right nose, from in front", (35, 14), ("BP-599", "BP-600")), ("From behind", (145, 14), ("BP-599", "BP-600"))])
if __name__ == "__main__":
    if "strength" in sys.argv: strength(); sys.exit()
    if "draw" in sys.argv: pictures(); sys.argv.remove("draw")
    if "look" in sys.argv: sys.exit()
    if extra(): sys.exit(1)
    kit.main(SUB)
