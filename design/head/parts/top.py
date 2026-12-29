#!/usr/bin/env python3
"""The top of head A's frame and every seat the armour is fixed to. Robot axes, metres; the right side is drawn, the left is the same part turned round. See top.md.
ASKS: the holes the hoops and bowl rings need. TAPS: the threads the posts need. One seat (HD-570) carries hoops and lower ring alike."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit
import bowl, guards
from kit import Page, Piece, Placed, Sub, box, chunk, prism, rod
from shell import Shell, go, hole, low, sink, tap
Z, DOWN = (0, 0, 1), (0, 0, -1)
# --- the seats' places -----------------------------------------------------------------------------------------------
R, KEEL, TILT, SUNK = .015, .024, math.radians(13.5), .0015      # the seat's round nose; nose over ledge; its thread looks up by this much; how far a screw's head lies under the outer face
FLAT = math.radians(62)                                          # the same for the upper ring's seat
HOOP = {t: Shell(*[guards.ring(t, z, .014, guards.WALL) for z in guards.HZ[t]]) for t in (1, 2, 3)}
RING = {"low": Shell(*[(bowl.at(z, .0135), z, .016, 0) for z in bowl.LOW]), "high": Shell(*[(bowl.up(z, .026), z, .030, 0) for z in bowl.HIGH])}
class Seat:
    """The place of a round nose of radius R that touches side i of a hoop or ring from inside, its middle `up` over the underside. pick: X, Y or the way along the side (axis 0, 1 or 's')."""
    def __init__(s, part, shell, i, under, axis, pick, tilt=TILT, up=KEEL):
        p, n = shell.spot(i, .5, under+.01); h = kit._unit((n[0], n[1], 0)); v = (-h[1], h[0], 0); z = under+up; dot = kit._dot
        d = (dot(n, shell.inn[0][i])-R-n[2]*z)/dot(n, h); k = pick if axis == "s" else (pick-h[axis]*d)/v[axis]
        s.part, s.h, s.v, s.n, s.d, s.s = part, h, v, n, d, k; s.c = (h[0]*d+v[0]*k, h[1]*d+v[1]*k, z)
        s.out = (h[0]*math.cos(tilt), h[1]*math.cos(tilt), math.sin(tilt)); f = (dot(n, shell.out[0][i])-dot(n, s.c))/dot(n, s.out); s.p = go(s.c, s.out, f-SUNK)       # where the head's top lies
    def pose(s, side=1): x, y = s.h[0]*side, s.h[1]; return (s.c[0]*side, s.c[1], s.c[2]), ((x, -y, 0), (y, x, 0), (0, 0, 1))
S = {(t, w): Seat(f"HD-11{t}", HOOP[t], i, guards.HZ[t][0], a, k) for t in (3, 2, 1) for w, i, a, k in (("front", 2, 1, .27), ("corner", 1, "s", .08), ("rear", 0, 0, .46))}
S |= {("low", w): Seat("HD-211", RING["low"], i, bowl.LOW[0], a, k) for w, i, a, k in (("side", 2, 1, .355), ("rear", 1, 0, .575), ("front", 4, 0, .30))}
S |= {("high", w): Seat("HD-212", RING["high"], i, bowl.HIGH[0], a, k, FLAT, -.010) for w, i, a, k in (("side", 2, 1, .08), ("rear", 0, 0, .065), ("front", 4, 0, .15))}
# What the armour has to get: (part, which seat, place of the head's top on the right side, way out, screw). Cut it with shell.hole(place, way, 10): counterbore 18 wide from the place outwards, 11.2 right through. The left half gets the mirror image.
ASKS = [(s.part, k[1], tuple(round(c, 4) for c in s.p), tuple(round(c, 4) for c in s.out), "L-10030") for k, s in S.items()]
P = []
def add(*a, **k): P.append(Piece(*a, **k)); return P[-1]
def pose(piece, places): piece.placed = [Placed(piece, o, r) for o, r in places]; return piece          # the same part at any angle: way and apart turn with it
def both(k): return [S[k].pose(1), S[k].pose(-1)]
# ==== arms that carry the hoops ======================================================================================
SHANK = .212                                                     # nose to the end of the square shank
def seat_solid(): return [rod((0, -.025, 0), (0, 1, 0), .050, R, m=24), box(-.030, 0, -.025, .025, -KEEL-.014, .015), box(0, .008, -.025, .025, -KEEL-.014, -.012), box(-.030, .032, -.025, .025, -KEEL-.014, -KEEL), box(-SHANK, -.029, -.013, .013, -.013, .013)]
SEATCUT = [rod((-.012*math.cos(TILT), 0, -.012*math.sin(TILT)), (math.cos(TILT), 0, math.sin(TILT)), .06, .005, m=12)]
def seats(tag, page, keys, label=False):
    return pose(add("HD-570"+tag, "Seat", page, seat_solid(), "Its ledge bears a hoop or ring, its round nose lies against the inside whatever the slope", "Square shank, pinched in its socket by one screw", "The square socket", way=[(.16, 0, 0)], cut=SEATCUT, mat="steel", made="steel, forged, thread M10", label=label), keys)
SO = .024                                                        # half a socket's width
def leg(a, b, w=.012, h=.022): return kit.bar((*a[:2], a[2]), (*b[:2], b[2]), w, 2*h, up=Z)
FX = (.800, .862)                                                # front socket
def front(z): return [box(FX[0], FX[1], .27-SO, .27+SO, z-SO, z+SO), box(.817, .845, .232, .27-SO+.001, z-.014, z+.014)]
def front_cut(z): return [box(.78, .87, .27-.0133, .27+.0133, z-.0133, z+.0133), rod((.831, .22, z), (0, 1, 0), .05, .005, m=12)]
DC, SC = (.935, 1.000), S[3, "corner"].s                          # corner socket: along its axis, and sideways
H = S[3, "corner"].h; V = S[3, "corner"].v
def cor(d, s, z=0): return (H[0]*d+V[0]*s, H[1]*d+V[1]*s, z)
def rear(z): return [box(.46-SO, .46+SO, -.905, -.840, z-SO, z+SO), box(.483, .498, -.8865, -.8585, z-.014, z+.014), kit.bar(cor(DC[0], SC, z), cor(DC[1], SC, z), 2*SO, 2*SO, up=Z), kit.bar(cor(.9675, SC+SO-.001, z), cor(.9675, SC+SO+.014, z), .028, .028, up=Z),
                     leg((.566, -.630, z), (.446, -.845, z)), leg((.652, -.630, z), (.474, -.845, z)), leg((.666, -.627, z), cor(.985, SC-.022, z)), leg((.668, -.562, z), cor(.948, SC-.022, z), .008)]
def rear_cut(z): return [box(.46-.0133, .46+.0133, -.92, -.78, z-.0133, z+.0133), rod((.51, -.8725, z), (-1, 0, 0), .05, .005, m=12), kit.bar(cor(.90, SC, z), cor(1.02, SC, z), .0266, .0266, up=Z), rod(cor(.9675, SC+.05, z), tuple(-c for c in V), .05, .005, m=12)]
def hug(z): return [box(.555, .674, -.634, -.620, -z, z), box(.660, .674, -.634, -.545, -z, z)]
TIE = [box(.454, .466, -.890, -.855, -.052, .052), kit.bar(cor(.9675, SC, -.052), cor(.9675, SC, .052), .012, .035, up=H)]
ZL = S[3, "front"].c[2]; Z2, Z1 = S[2, "front"].c[2], S[1, "front"].c[2]; ZU, GAP = (Z1+Z2)/2, (Z1-Z2)/2
FP = {"low": (.040, [ZL]), "up": (.100, [ZU])}; RP = {"low": .040, "up": GAP+.040}          # post screws: so far over and under the bracket's middle
way14 = lambda p, n: hole(p, n, 10)
BR = [(f, n) for f, n in (((.804, .36), (1, 0, 0)), ((.610, -.634), (0, -1, 0)), ((.674, -.582), (1, 0, 0)))]
def bolts(q, n, h): return [((*q, z), n) for z in (h, -h)]
FL, FU, RL, RU = [bolts(*BR[0], .040), bolts(*BR[0], .100), *[[((*q, h), n) for q,n in BR[1:]] for h in (.040,0)]]
plate = lambda h, c=.018: prism([(.246, -h+c), (.246+c, -h), (.408-c, -h), (.408, -h+c), (.408, h-c), (.408-c, h), (.246+c, h), (.246, h-c)], "x", .790, .804)
lift = lambda z: [(0, 0, z)]
cuts = lambda B: [c for b in B for c in hole(*b, 10)]
IN = (.10, 0, 0); HUG = (.09, -.09, 0)
LIP = rod((.782, .332, 0), (1,0,0), .010, .007, m=16)
ARMS = [("HD-571", "Front arm", [LIP, plate(.060)]+front(0), cuts(FL)+front_cut(0), ZL, "Holds the lower hoop off the front post", "Two screws into the post"),
        ("HD-572", "Front arm, double", [LIP, plate(GAP+.055)]+front(-GAP)+front(GAP), cuts(FU)+front_cut(-GAP)+front_cut(GAP)+[rod((.78, .36, 0), (1, 0, 0), .04, .026)], ZU, "Holds the two upper hoops off the front post", "Two screws into the post"),
        ("HD-573", "Rear arm", hug(.055)+rear(0), cuts(RL)+rear_cut(0), ZL, "Reaches back and out to the lower hoop", "Two screws round the post's corner"),
        ("HD-574", "Rear arm, double", hug(RP["up"]+.015)+rear(-GAP)+rear(GAP)+TIE, cuts(RU)+rear_cut(-GAP)+rear_cut(GAP), ZU, "Reaches back and out to the two upper hoops", "Two screws round the post's corner")]
TURN = ((-1, 0, 0), (0, 1, 0), (0, 0, -1))                       # half a turn about Y: the arms are alike above and below, so the left one is the right one turned over
for side, tag, page in ((1, "", "right"), (-1, "@l", "left")):
    for pn, name, solid, cut, z, job, joint in ARMS:
        pose(add(pn+tag, name, page, solid, job, joint, "The bench, then its first screw", way=[(.14, 0, 0)], cut=cut, carry="two-hand" if "double" in name else "hand", made="steel, forged", label=side == 1), [((0, 0, z), kit.I3 if side == 1 else TURN)])
def posts(k):
    # The left casting turns over, so the lower rear holes move below the web.
    for group, height in ((FL, ZL), (FU, ZU), (RL, ZL), (RU, ZU)):
        for (x,y,z), (a,b,c) in group:
            yield (k*x,y,height+k*z), (k*a,b,c)

def post_name(p): return "front post" if p[1] > 0 else "rear post"
TAPS = [(post_name(p)+", "+side, go(p,n,-.014), n, "M10", .012)
        for k, side in ((1,"right"),(-1,"left")) for p,n in posts(k)]
LIPS = [(f"front post, {side}", (k*.790,.332,z), (k,0,0), "D15", .010) for z in (ZL,ZU) for k,side in ((1,"right"),(-1,"left"))]
def pinch(p, d): return [rod(go(p, d, -.010), d, .0101, .008, m=12), rod(p, d, .025, .005, m=12)]
PIN = {"front": lambda z: ((.831, .232, z), (0, 1, 0)), "rear": lambda z: ((.498, -.8725, z), (-1, 0, 0)), "corner": lambda z: (cor(.9675, SC+SO+.014, z), tuple(-c for c in V))}
for side, tag, page in ((1, "r", "right"), (-1, "l", "left")):
    seats("@"+tag, page, [S[t, w].pose(side) for t in (3, 2, 1) for w in ("front", "corner", "rear")], side == 1)
    for w, f in PIN.items():
        p, d = f(0); pose(add(f"H-10025@{w}{tag}", "Cap screw M10 x 25", page, pinch(p, d), "Pinches a seat in its socket", "Thread", "Its thread", way=[go((0, 0, 0), d, -.06)], carry="pocket", tool="hex key", mat="steel", label=w == "front" and side == 1), [((0, 0, z), kit.I3 if side == 1 else TURN) for z in (ZL, Z2, Z1)])
for k,page in ((1,"hangr"),(-1,"hangl")):
    for j,(pos,axis) in enumerate(posts(k)):
        add(f"L-10020@p{j}{page[-1]}", "Cap screw M10 x 20, low head", page, low(pos, axis, 10, 20), "Ties an arm to its post", "Thread", "Its thread", way=[sink(axis, .06)], carry="pocket", tool="driver", mat="dark", label=j == 0 and k==1)
# ==== the two cross beams: cheeks with a lifting block between them ====================================================
BASE, DECK = 16.860, 16.940                                      # post caps; top of sills, crest beam and rear tie
BY = [y for _, y in bowl.EYES]; CZ = (17.215, 17.335); G = .011   # beams' Y; cheeks' bottom and top; half the gap between them
KB, TP = (.028, 17.275), (.335, .395)                            # keel bolts; taper pins
def screw(p, d, dia, l):
    h, r = dia, {12: .009, 16: .012}[dia]; return [rod(go(p, d, -h/1000), d, h/1000+.0001, r, m=16), rod(p, d, l/1000, dia/2000, m=12)]
cheek = [prism([(-.46, CZ[0]+.045), (-.40, CZ[0]), (.40, CZ[0]), (.46, CZ[0]+.045), (.46, 17.306), (.425, CZ[1]), (-.425, CZ[1]), (-.46, 17.306)], "y", G, G+.012)]
RS = {w: S["high", w].c for w in ("side", "rear", "front")}
BK = [((RS["side"][0], BY[0]+.023), 1), ((-RS["side"][0], BY[0]+.023), 1), ((RS["rear"][0], BY[1]-.023), -1), ((-RS["rear"][0], BY[1]-.023), -1)]        # roof brackets: foot of each on its cheek, which way it looks
LEDGE_X = bowl.ROW[2][0]-.017  # one pair of taps fits both feet, including the rear diagonal
BKZ = (17.237, 17.257); LFZ = 17.314; FRX = (.107, .165); FRS = (.147, (17.255, 17.303))
Y1 = (0, 1, 0); Y9 = (0, -1, 0)
drill = [rod((x, 0, KB[1]), Y1, .05, .0084, m=12) for x in (.028, -.028)]+[rod((k*x, 0, 17.275), Y1, .05, .0080, m=16) for k in (1, -1) for x in TP]+[rod((k*x, 0, 17.275), Y1, .05, .026) for k in (1, -1) for x in (.215, .280)]
own = [rod((k*x, 0, z), Y1, .05, .005, m=12) for k in (1, -1) for x, zs in ((FRS[0], FRS[1]), (RS["side"][0], BKZ), (RS["rear"][0], BKZ), (LEDGE_X-.014, (LFZ,)), (LEDGE_X+.014, (LFZ,))) for z in zs]
BACK = ((-1, 0, 0), (0, -1, 0), (0, 0, 1))                       # half a turn about Z
pose(add("HD-575", "Beam cheek", "beams", cheek, "Two of them are one cross beam; the head hangs from it", "Two bolts through the lifting block", "It lies on the bench", way=[(0, .12, 0)], cut=drill+own, carry="two-hand", made="steel plate 12 mm, S355, cut and drilled"), [((0, y, 0), r) for y in BY for r in (kit.I3, BACK)])
add("HD-576", "Lifting block", "beams", [prism([(-.095, 17.350), (-.080, CZ[1]), (.080, CZ[1]), (.095, 17.350), (.095, 17.360), (-.095, 17.360)], "y", -.023, .023), box(-.055, .055, -G, G, 17.225, 17.475), box(-.095, .095, -.045, .045, 17.470, 17.540)], "Takes a lifting eye M30; the whole head hangs from two", "Two bolts through both cheeks", "Its shoulders lie on the cheeks", way=[(0, 0, .14)],
    cut=[rod((0, 0, 17.492), Z, .06, .015)]+[rod((k*.075, 0, 17.524), Z, .03, .010) for k in (1, -1)]+[rod((k*.028, -.05, KB[1]), Y1, .1, .0084, m=12) for k in (1, -1)], at=[(0, y, 0) for y in BY], carry="two-hand", mat="steel", made="steel, milled, thread M30")
add("H-16060", "Cap screw M16 x 60", "beams", screw((KB[0], .023, KB[1]), Y9, 16, 60), "Carries a quarter of the head", "Nut", "Its hole", way=[(0, .09, 0)], at=[(dx, y, 0) for y in BY for dx in (0, -.056)], carry="pocket", tool="torque wrench", mat="steel")
add("N-16", "Nut M16", "beams", [kit.hexa((KB[0], -.0231, KB[1]), Y9, .013, .024)], "Shuts the beam", "Thread", "Its thread", way=[(0, -.07, 0)], cut=[rod((KB[0], 0, KB[1]), Y9, .05, .008, m=12)], at=[(dx, y, 0) for y in BY for dx in (0, -.056)], carry="pocket", tool="spanner", mat="steel")
add("HD-577", "Quarter-turn seat", "beams", [rod((.075, 0, 17.5241), Z, .0056, .0099, .0082), rod((.075, 0, 17.5296), Z, .0103, .0099, .0053)], "Catches the ears of the lid's stud (HD-208)", "Pressed in", "Its bevel", way=[(0, 0, .08)], cut=[box(.0670, .0830, -.0029, .0029, 17.529, 17.55)], at=[(dx, y, 0) for y in BY for dx in (0, -.15)], carry="pocket", tool="mallet", mat="brass", made="bronze, two ramps inside")
# ==== sills and arches ================================================================================================
SX, US = .68, -.073; CAPS = {"front": [(.745, .335), (.745, .385)], "rear": [(.61, -.605), (.61, -.555)]}
RY = [y+k*.031 for y in BY for k in (1, -1)]                     # rib foot screws
def ibeam(a, b, z0, z1, w=.050, t=.012, web=.010): return [kit.bar((*a, z0+t/2), (*b, z0+t/2), w, t, up=Z), kit.bar((*a, z1-t/2), (*b, z1-t/2), w, t, up=Z), kit.bar((*a, (z0+z1)/2), (*b, (z0+z1)/2), web, z1-z0-.002, up=Z)]
SIDE = {"front": (.314, .336), "rear": (-.458, -.436)}           # screws of crest beam and rear tie into the side beam's inner side
sill = ibeam((SX, -.590), (SX, .405), BASE+.0002, DECK, .060)+[box(.65, .787, .312, .408, BASE+.0002, BASE+.020), box(.563, .695, -.622, -.538, BASE+.0002, BASE+.020), box(.65, .71, .294, .405, BASE+.001, DECK), box(.65, .71, -.520, -.424, BASE+.001, DECK)]+[box(.664, .696, y-.05, y+.05, BASE+.001, DECK) for y in BY]
Q = [[(.653, 16.954), (.707, 16.954), (.700, 17.10), (.640, 17.10)], [(.640, 17.10), (.700, 17.10), (.490, 17.323), (.46, 17.227)], [(.315, 17.227), (.46, 17.227), (.490, 17.323), (.315, 17.323)]]
add("HD-579", "Rib", "arches", [prism(q, "y", -G+.0002, G-.0002) for q in Q]+[box(.651, .709, -.045, .045, DECK, 16.956)], "Stands on the side beam and holds up a beam's end, bent like the bowl", "Tongue between the cheeks, two taper pins; two screws at its foot", "Its tongue, between the cheeks", way=[(.18, 0, 0)],
    cut=[rod((x, -.05, 17.275), Y1, .1, .0080, m=16) for x in TP]+[rod((SX, k*.031, 16.93), Z, .05, .0066, m=12) for k in (1, -1)]+[rod((x, -.05, z), Y1, .1, r) for x, z, r in ((.671, 17.05, .014), (.640, 17.135, .016), (.575, 17.195, .018))], at=[(0, y, 0) for y in BY], mirror="x", carry="two-hand", made="steel plate 22 mm and foot, welded")
add("HD-580", "Taper pin 16", "arches", [rod((TP[0], .029, 17.275), Y9, .058, .0079, m=16)], "Ties rib and beam", "Driven in", "Its taper", way=[(0, .10, 0)], at=[(dx, y, 0) for y in BY for dx in (0, TP[1]-TP[0])], mirror="x", carry="pocket", tool="mallet", mat="steel", made="steel, ground, 1 in 50")
# ==== crest beam, rear tie, front ribs ================================================================================
F, AX = bowl.STUD[0], bowl.STUD[1]; SH = go(F, AX, .0995)        # the stud's shoulder
A0, A1 = (.113, .537), (.637, .3575); on = lambda x: A0[1]+(x-A0[0])*(A1[1]-A0[1])/(A1[0]-A0[0])
face = lambda k: (SH[1]-AX[2]*k, SH[2]+AX[1]*k)
add("HD-581", "Crest block", "crest", [prism([face(-.050), face(.054), (.500, 16.938), (.500, 16.852), (.592, 16.852)], "x", -.100, .100)], "Holds the crest: its stud screws in here and its collar bears on the face", "Two arms, a pin through each", "It lies on the bench", way=[(0, .15, 0)],
    cut=[rod(go(F, AX, -.05), AX, .2, .024)]+[rod((k*.05, .540, 16.900), (k, 0, 0), .06, .0201) for k in (1, -1)]+[rod((k*.077, .540, 16.84), Z, .13, .0060, m=12) for k in (1, -1)], carry="two-hand", mat="steel", made="steel, milled, thread M48")
EAR = (.262, .412, .630)                                         # the ear for ring post and brow arm: X from, to, front
arm = ibeam(A0, A1, BASE, DECK)+[rod((.13, .540, 16.900), (-1, 0, 0), .075, .020), box(.104, .150, .514, .562, 16.876, 16.924), box(.638, .650, .296, .400, BASE, DECK), box(EAR[0], EAR[1], .465, EAR[2], DECK-.014, DECK), box(.272, .328, .49, EAR[2], BASE+.02, DECK-.001), box(EAR[0], EAR[1], EAR[2]-.022, EAR[2], 16.872, DECK), box(.395, .407, .46, EAR[2], 16.885, DECK-.001), box(.130, .165, on(.147)-.025, on(.147)+.025, DECK-.022, DECK)]
# The offset arm and its pin holes have a definite hand.
kit.ONE_SHAPE.discard("HD-582")  # inherited exception for the backpack drawing of that number
kit.HANDED_ALSO.add("HD-582")
add("HD-582", "Crest arm", "crest", arm, "Ties crest block and sill; its ear bears the ring and the brow", "Spigot with a pin; two screws into the side beam", "Its spigot, in the block", way=[(.10, 0, 0)],
    cut=[rod((.077, .540, 16.84), Z, .13, .0060, m=12)]+[c for y in SIDE["front"] for c in hole((.638, y, 16.900), (-1, 0, 0), 10)]+[rod((.30, S["low", "front"].c[1]+US, DECK-.032), Z, .05, .010, m=16)]+[rod((x, EAR[2]+.01, 16.900), Y9, .024, .005, m=12) for x in (.337, .393)]+[rod((x, y, DECK-.018), Z, .05, .005, m=12) for x, y in ((.139, .533), (.160, .533))]
    +[rod((x, on(x)-.05, 16.900), Y1, .1, .020) for x in (.205, .45, .51)], mirror="x", carry="two-hand", made="steel, forged")
add("HD-583", "Pin 12", "crest", [rod((.077, .540, 16.855), Z, .086, .0060, m=16)], "Ties arm and crest block", "Driven in", "Its hole", way=[(0, 0, .12)], mirror="x", carry="pocket", tool="mallet", mat="steel", made="steel, slotted spring pin")
T0, T1 = (.530, -.602), (.637, -.490)
tie = ibeam((-.54, T0[1]), (.54, T0[1]), BASE+.004, DECK, .070)+[g for k in (1, -1) for g in ibeam((k*T0[0], T0[1]+.012), (k*T1[0], T1[1]), BASE+.022, DECK, .030)+[box(*sorted((k*.638, k*.650)), -.516, -.424, BASE+.021, DECK), box(*sorted((k*.495, k*.545)), -.637, -.567, DECK-.036, DECK)]]
RP3 = S["low", "rear"]; RPX = go(RP3.c, RP3.h, US)
add("HD-584", "Rear tie", "sills", tie, "Keeps the side beams apart at the back and bears the lower ring", "Two screws into each sill", "It lies on the bench", way=[(0, -.02, -.2), (0, 0, -.1)], cut=[c for k in (1, -1) for y in SIDE["rear"] for c in hole((k*.638, y, 16.900), (-k, 0, 0), 10)]+[rod((k*RPX[0], RPX[1], DECK-.032), Z, .05, .010, m=16) for k in (1, -1)]+[rod((x, -.65, 16.902), Y1, .12, .020) for x in (-.42, -.35, -.28, -.21, -.14, -.07, 0, .07, .14, .21, .28, .35, .42)],
    carry="two-hand", made="steel, forged beam with holes")
add("HD-578", "Side beam", "sills", sill, "Lies along the tops of two posts and spreads the load", "Two screws at each end and one locating pin, into the posts", "It lies on the bench", way=[(.20, 0, 0)],
    cut=[rod((x, y, BASE-.01), Z, .05, .0066, m=12) for v in CAPS.values() for x, y in v]+[rod((v[0][0], (v[0][1]+v[1][1])/2, BASE-.01), Z, .05, .005, m=12) for v in CAPS.values()]+[rod((SX, y, DECK-.030), Z, .05, .006, m=12) for y in RY]+[rod((.645, y, 16.900), (1, 0, 0), .025, .005, m=12) for v in SIDE.values() for y in v]
    +[rod((S["low", "side"].c[0]+US, .355, DECK-.032), Z, .05, .010, m=16)]+[rod((.60, y, 16.900), (1, 0, 0), .2, .022) for y in (.245, .175, .105, -.085, -.155, -.225, -.295)], mirror="x", carry="crane", tool="floor hoist", made="steel, forged beam with holes")
for w, v in SIDE.items():
    add(f"L-10020@{w}", "Cap screw M10 x 20, low head", "sills", low((.638, v[0], 16.900), (-1, 0, 0), 10, 20), "Ties a cross member to its side beam", "Thread", "Its thread", way=[(-.07, 0, 0)], at=[(0, y-v[0], 0) for y in v], mirror="x", carry="pocket", tool="driver", mat="dark", label=False)
add("C-12030@rib", "Cap screw M12 x 30", "sills", screw((SX, 0, 16.956), DOWN, 12, 30), "Ties a rib to its side beam", "Thread", "Its thread", way=[(0, 0, .07)], at=[(0, y, 0) for y in RY], mirror="x", carry="pocket", tool="torque wrench", mat="steel")
C = RS["front"]; ch = BY[0]+.023
P1 = [[(.513, 16.950), (.553, 16.950), (.455, 17.200), (.412, 17.185)], [(.412, 17.185), (.455, 17.200), (.375, 17.304), (.320, 17.262)], [(ch+.01, 17.255), (.320, 17.262), (.375, 17.304), (ch+.01, 17.304)]]
add("HD-585", "Front rib", "roof", [prism(q, "x", FRX[0], FRX[0]+.016) for q in P1]+[box(FRX[0], .123, C[1]-.026, C[1]+.030, 17.275, 17.448)]+[box(FRX[0], .172, .508, .558, DECK, DECK+.012), box(FRX[0], .172, C[1]-.026, C[1]+.030, 17.443, 17.455), box(*FRX, ch, ch+.014, 17.236, 17.322)], "Runs over the forehead from the crest beam to the front beam and bears the upper ring", "Two screws at each end", "It stands on the crest arm", way=[(0, .02, .16)],
    cut=[c for p in ((.139, .533, DECK+.012), (.160, .533, DECK+.012)) for c in hole(p, Z, 10)]+[c for z in FRS[1] for c in hole((FRS[0], ch+.014, z), Y1, 10)]+[rod((C[0], C[1], 17.43), Z, .04, .0084, m=12)]+[rod((.10, y, z), (1, 0, 0), .04, r) for y, z, r in ((bowl.ROW[4][1]+.006, 17.284, .005), (.515, 17.00, .011), (.487, 17.07, .012), (.460, 17.135, .013), (.265, 17.280, .013), (.17, 17.280, .013))], mirror="x", carry="hand", made="steel plate 16 mm and three pads, welded")
add("L-10020@ff", "Cap screw M10 x 20, low head", "roof", low((.139, .533, DECK+.012), Z, 10, 20), "Ties the front rib down", "Thread", "Its thread", way=[(0, 0, .06)], at=[(0, 0, 0), (.021, 0, 0)], mirror="x", carry="pocket", tool="driver", mat="dark", label=False)
add("L-10020@ft", "Cap screw M10 x 20, low head", "roof", low((FRS[0], ch+.014, FRS[1][0]), Y1, 10, 20), "Ties the front rib to the beam", "Thread", "Its thread", way=[(0, .06, 0)], at=[(0, 0, 0), (0, 0, FRS[1][1]-FRS[1][0])], mirror="x", carry="pocket", tool="driver", mat="dark", label=False)
# ==== the upper ring's seats ==========================================================================================
SHELF = 17.455
pose(add("HD-586", "Roof bracket", "arches", [box(-.022, .022, 0, .014, 17.224, SHELF), box(-.022, .022, 0, .106, SHELF-.012, SHELF)]+[chunk([(x, y, z) for x in (k*.0185, k*.022) for y, z in ((.012, 17.235), (.012, 17.445), (.098, 17.445))]) for k in (1, -1)], "Carries a roof seat beside its beam", "Two screws into the cheek", "A hand, until its first screw", way=[(0, .08, 0)],
    cut=[rod((x,-.001,17.275),Y1,.009,.009,m=16) for x in (TP[1]-RS["side"][0],RS["side"][0]-TP[1])]+[box(-.0084, .0084, .028, .096, 17.43, 17.47)]+[c for z in BKZ for c in hole((0, .014, z), Y1, 10)]), [((x, y, 0), kit.I3 if k > 0 else BACK) for (x, y), k in BK])
pose(add("L-10020@rb", "Cap screw M10 x 20, low head", "arches", low((0, .014, BKZ[0]), Y1, 10, 20), "Ties the bracket to its beam", "Thread", "Its thread", way=[(0, .10, 0)], carry="pocket", tool="driver", mat="dark", label=False), [((x, y, dz), kit.I3 if k > 0 else BACK) for (x, y), k in BK for dz in (0, BKZ[1]-BKZ[0])])
hi = [S["high", w].pose(k) for w in RS for k in (1, -1)]
pose(add("HD-587", "Roof seat", "roof", [rod((0, -.020, 0), Y1, .040, R, m=24), box(-.017, .017, -.020, .020, -.030, 0), rod((0, 0, -.030), DOWN, .030, .008, m=12)], "Its round nose bears the upper ring from inside", "Its stem, through the shelf, with a nut", "It stands on the shelf", way=[(0, 0, .10)], cut=[rod((-.009*math.cos(FLAT), 0, -.009*math.sin(FLAT)), (math.cos(FLAT), 0, math.sin(FLAT)), .06, .005, m=12)], mat="steel", made="steel, turned and milled, thread M10"), hi)
pose(add("N-16@seat", "Nut M16", "roof", [kit.hexa((0, 0, -.0425), DOWN, .013, .024)], "Holds the roof seat", "Thread", "Its thread", way=[(0, 0, -.022)], cut=[rod((0, 0, 0), DOWN, .08, .008, m=12)], carry="pocket", tool="spanner", mat="steel", label=False), hi)
# ==== the roof plate's ledge ==========================================================================================
LZ = (17.528, 17.540); LIN, LOUT = bowl.up(17.550, .044), bowl.up(17.550, .018)          # 26 wide, 10 inside the upper ring; the screws' row runs down its middle
def ledge():
    I = [(.112, LIN[0][1]), *LIN[1:5], (.006, LIN[5][1])]; O = [(.112, LOUT[0][1]), *LOUT[1:5], (.006, LOUT[5][1])]
    return [chunk([(*p, z) for p in (I[i], I[i+1], O[i], O[i+1]) for z in LZ]) for i in range(5)]
LF = [((LEDGE_X, BY[0]-.023), (0, -1, 0)), ((LEDGE_X, BY[1]+.023), (0, 1, 0))]                      # its feet on the beams: place on the cheek, way out
def foot_(p, n):
    # Narrow the rear upright above its two screws to clear the sloping HD-212 corner.
    x, y = p
    high = LZ[0]+.001
    outside = x+.026
    profile = [(x-.026,17.288), (outside,17.288)]
    if n[1]>0:
        profile.append((outside,17.350))
        outside = x+.006
    return prism(profile+[(outside,high),(x-.026,high)], "y",
                 *sorted((y+n[1]*.0002,y+n[1]*.014)))
LT = (.123, bowl.ROW[4][1]+.006, 17.284)                         # and on the front rib
lheads = [((p[0]+dx, p[1]+n[1]*.014, LFZ), n) for p, n in LF for dx in (-.014, .014)]+[((LT[0]+.014, LT[1], LT[2]), (1, 0, 0))]
add("HD-592", "Roof ledge", "ledge", ledge()+[foot_(*f) for f in LF]+[box(LT[0]+.0002, LT[0]+.014, LT[1]-.026, LT[1]+.014, 17.264, LZ[0]+.001)], "Bears the roof plate all round, 26 wide", "Three feet: two screws into each beam, one into the front rib", "Its feet, between the beams", way=[(0, 0, .16)],
    cut=[c for p, n in lheads for c in hole(p, n, 10)]+[c for p in bowl.ROOFS for c in tap(p, Z, 8)], mirror="x", carry="hand", made="steel bar 26 x 12, bent; three feet welded on")
for j, (p, n) in enumerate(lheads): add(f"L-10020@l{j}", "Cap screw M10 x 20, low head", "ledge", low(p, n, 10, 20), "Ties the ledge to a beam" if j < 4 else "Ties the ledge to the front rib", "Thread", "Its thread", way=[sink(n, .06)], mirror="x", carry="pocket", tool="driver", mat="dark", label=False)
# ==== on the posts ====================================================================================================
for w, v in CAPS.items():
    add(f"C-12030@{w}", "Cap screw M12 x 30", "down", screw((*v[0], BASE+.020), DOWN, 12, 30), "Ties the top to a post", "Thread", "Its thread", way=[(0, 0, .09)], at=[(0, y-v[0][1], 0) for _, y in v], mirror="x", carry="pocket", tool="torque wrench", mat="steel", label=False)
    add(f"D-1040@{w}", "Locating pin 10 x 40", "down", [rod(((1 if w=="front" else -1)*v[0][0], (v[0][1]+v[1][1])/2, BASE-.020), Z, .040, .005, m=12)], "Sets the top on its post", "Pressed in", "Its hole in the post's cap", way=[(0, 0, .09)], carry="pocket", tool="mallet", mat="steel", label=w == "front")
# ==== the lower ring's posts ==========================================================================================
lo = [S["low", w].pose(k) for w in ("side", "rear", "front") for k in (1, -1)]; DZ = DECK-S["low", "side"].c[2]
pose(add("N-20", "Lock nut M20", "ring", [kit.hexa((US, 0, DZ+.0002), Z, .014, .030)], "Locks the post where it looks", "Thread", "The post's thread", way=[(0, 0, .12)], cut=[rod((US, 0, -.2), Z, .3, .010, m=16)], carry="pocket", tool="spanner", mat="steel"), lo)
pose(add("HD-588", "Ring post", "ring", [box(US-.031, US+.031, -SO, SO, -SO, SO), box(US-.014, US+.014, SO-.001, SO+.014, -.014, .014), rod((US, 0, -.023), DOWN, .045, .017, m=20), rod((US, 0, -.060), DOWN, abs(DZ)-.060+.030, .010, m=16)], "Holds a seat under the lower ring; you turn it until it looks outwards", "Thread M20 and a lock nut", "Its thread", way=[(0, 0, .12)],
    cut=[box(US-.05, US+.05, -.0133, .0133, -.0133, .0133), rod((US, .06, 0), Y9, .055, .005, m=12)], made="steel, turned and milled"), lo)
seats("@ring", "ring", lo)
pose(add("H-10025@ring", "Cap screw M10 x 25", "ring", pinch((US, SO+.014, 0), Y9), "Pinches a seat in its post", "Thread", "Its thread", way=[(0, .06, 0)], carry="pocket", tool="hex key", mat="steel", label=False), lo)
# ==== the brow's arms =================================================================================================
BROW = bowl.BS; IN14 = .0136
def pad(j, w=.040, deep=.030): p, n = BROW[j]; q = go(p, n, -IN14-.0004); return [kit.bar(q, go(q, n, -deep), w, w, up=Z)], [rod(go(p, n, .01), tuple(-c for c in n), .0475, .005, m=12)], go(q, n, -deep+.004)
s0, c0, e0 = pad(0); s1, c1, e1 = pad(1, .036); s2, c2, e2 = pad(2)
FY = .4101; FT = [(.745, FY, z) for z in (16.602, 16.638, 16.722, 16.758)]
TAPS += [("front post, "+side, (k*x, .410, z), (0, 1, 0), "M10", .012) for x, _, z in FT for k, side in ((1, "right"), (-1, "left"))]
flange = lambda a, b: box(.705, .785, FY, FY+.014, a, b)
add("HD-589", "Brow arm, long", "brow", [flange(16.535, 16.655), kit.bar((.745, FY+.008, 16.562), e1, .022, .036, up=Z)]+s1, "Holds the brow's front corner", "Two screws into the post", "Its first screw", way=[(0, .15, 0)], cut=c1+[c for q in FT[:2] for c in hole((q[0], FY+.014, q[2]), Y1, 10)], mirror="x", carry="hand", made="steel, forged")
add("HD-590", "Brow arm, short", "brow", [flange(16.665, 16.775), kit.bar((.745, FY+.008, 16.688), (.786, .535, 16.692), .022, .036, up=Z), kit.bar((.780, .520, 16.692), e0, .022, .036, up=Z)]+s0, "Holds the brow's side", "Two screws into the post", "Its first screw", way=[(0, .15, 0)], cut=c0+[c for q in FT[2:] for c in hole((q[0], FY+.014, q[2]), Y1, 10)], mirror="x", carry="hand", made="steel, forged")
add("HD-591", "Brow arm, middle", "brow", [box(.325, .405, EAR[2], EAR[2]+.014, 16.872, DECK-.002), kit.bar((.365, EAR[2]+.008, 16.892), (e2[0], e2[1]-.02, 16.796), .022, .036, up=Z), kit.bar((e2[0], e2[1]-.04, 16.798), e2, .022, .036, up=Z)]+s2, "Holds the brow over the eyes", "Two screws into the crest arm's ear", "Its first screw", way=[(0, .15, 0)], cut=c2+[c for x in (.337, .393) for c in hole((x, EAR[2]+.014, 16.900), Y1, 10)], mirror="x", carry="hand", made="steel, forged")
add("L-10020@bp", "Cap screw M10 x 20, low head", "brow", low((FT[0][0], FY+.014, FT[0][2]), Y1, 10, 20), "Ties a brow arm to the post", "Thread", "Its thread", way=[(0, .06, 0)], at=[(0, 0, q[2]-FT[0][2]) for q in FT], mirror="x", carry="pocket", tool="driver", mat="dark", label=False)
add("L-10020@be", "Cap screw M10 x 20, low head", "brow", low((.337, EAR[2]+.014, 16.900), Y1, 10, 20), "Ties the middle arm to the ear", "Thread", "Its thread", way=[(0, .06, 0)], at=[(0, 0, 0), (.056, 0, 0)], mirror="x", carry="pocket", tool="driver", mat="dark", label=False)
# --- pages ------------------------------------------------------------------------------------------------------------
pages = [Page("right", "Hoop arms, right", "slide, then pinch", "bench", "Pinch the seats in the right hoop arms.", "Nine small ledges on four arms, all looking outwards", waits=[]),
         Page("hangr", "Right arms", "hang, then torque", "stand", "Hang the right arms on the posts and tighten the screws.", "Front lips seat in the holes, rear arms hug the corners"),
         Page("left", "Hoop arms, left", "slide, then pinch", "bench", "Pinch the seats in the left hoop arms.", "The same again, turned over"),
         Page("hangl", "Left arms", "hang, then torque", "stand", "Hang the left arms and tighten the screws.", "Ledges stand out at three heights"),
         Page("beams", "Two lifting beams", "bolts, then quarter turn", "bench", "Bolt the lifting blocks between the cheeks and try a lid stud.", "HD-208 clicks in its bronze seat", extra=10),
         Page("arches", "Arches", "mallet", "bench", "Drive the pins through ribs and beams.", "Two arches: the inside of a helmet", waits=["beams"], extra=40),
         Page("crest", "Crest beam", "drive pins", "bench", "Pin the crest arms to the block.", "Two shoulders on the stud block"),
         Page("sills", "Side beams", "push in, then screws", "bench", "Shut the crest beam and the rear tie between the side beams.", "A square frame closes under the arches", extra=20),
         Page("roof", "Front ribs and roof seats", "spanner", "bench", "Screw on the front ribs and nut the roof seats down.", "Two ribs run over the forehead, six round noses on top"),
         Page("ledge", "Roof ledge", "hang in, then driver", "bench", "Hang the roof ledges between the beams and screw them on.", "A flat rim runs round the top: the roof lies on it"),
         Page("down", "Set the top down", "pins, hoist, torque", "stand", "Lower the top on the posts and screw it down.", "The head has its skull", waits=["ledge", "hangl"], extra=90),
         Page("ring", "Ring posts", "wind in", "stand", "Wind in the ring posts and turn the seats outwards.", "Six posts, each turned to look out"),
         Page("brow", "Brow arms", "hang, then driver", "stand", "Screw the brow arms on.", "Six short arms reach forward")]
TOPPAGES = ("beams", "arches", "crest", "sills", "roof", "ledge")
TAPS += [(f"{w} post, {side}", (k*x, y, BASE), Z, "M12", .020) for w, v in CAPS.items() for x, y in v for k, side in ((1, "right"), (-1, "left"))]
DOWELS = [(f"{w} post, {side}", (k*v[0][0], (v[0][1]+v[1][1])/2, BASE), Z, "D10", .020) for w, v in CAPS.items() for k, side in ((1, "right"), (-1, "left")) if (w=="front")== (k==1)]
def re_num(t): return int("".join(c for c in t if c.isdigit()))
def drilled(s, holes):
    """A stand-in with its holes."""
    return kit.Shape(s.lo, s.hi, lambda p: min([s.depth(p)]+[-h.depth(p) for h in holes]), s.faces)
def stand_ins():
    """The posts by the brief's skeleton, with the holes TAPS asks for, and what has to stay free: mast, bridge, box and fan, the brow's inner metal."""
    out = []
    for w, x0, x1, y0, y1 in (("front", .70, .79, .31, .41), ("rear", .56, .66, -.62, -.54)):
        for k, side in ((1, "right"), (-1, "left")):
            H = [rod(go(p, n, .002), tuple(-c for c in n), d+.002, re_num(t)/2000, m=12) for q, p, n, t, d in TAPS+DOWELS+LIPS if q == f"{w} post, {side}"]; out.append(drilled(box(*sorted((k*x0, k*x1)), y0, y1, 15.50, BASE), H))
    rails = [box(*sorted((k*.68, k*.70)), -.53, .30, 16.80, BASE) for k in (1, -1)]
    mast = rod((-.10, .60, 16.23), (1, 0, 0), .20, .595, m=48)
    foot = [chunk([(k*x, y, z) for x, y, z in ((0, 1.0045, 16.511), (0, .9595, 16.511), (.86, .885, 16.485), (.86, .93, 16.485), (0, 1.0, 16.525), (0, .955, 16.525), (.86, .885, 16.499), (.86, .93, 16.499))]) for k in (1, -1)]
    rim = [box(*sorted((k*.888, k*.932)), .501, .531, 16.485, 16.875) for k in (1, -1)]
    return out+rails+[mast]+[box(-.67, .67, -.02, 1.0, 16.14, 16.46), box(-.30, .30, -.64, -.10, 16.14, 16.42)]+foot+rim
fits = [("HD-577", "HD-576", "pressed in"), ("HD-580", "HD-579", "taper pin"), ("HD-580", "HD-575", "taper pin"), ("HD-583", "HD-581", "spring pin"), ("HD-583", "HD-582", "spring pin")]
LOADS = [(side+" arms", page, [q for p in P if p.page == side for q in p.placed if (q.lo[1]>0)==front], [IN if front else HUG]) for side,page in (("right","hangr"),("left","hangl")) for front in (True,False)]+[("the top", "down", [q for p in P if p.page in TOPPAGES for q in p.placed], [(0, 0, .30)])]
SUB = Sub("top", "Top and armour seats", (570, 599), [-1.10, 1.10, -1.10, .95, 16.05, 17.55], pages, P, fits=fits, fixed=stand_ins(), view=(-32, 26), loads=LOADS)
MEETS = []
# How thick each joint is, screw by screw: (screw, outer metal along the screw under its head, thread it has in the frame), metres. L-10030 reaches .0355 below the top of its head, the head takes .0055.
def grip(p, d, solids, deep=.0055):
    k = deep
    while k < .06 and max(a.depth(go(p, d, -k-.0002)) for a in solids) > 0: k += .0005
    return k-deep
def joints():
    out = []; solid = {q.pn: q.add for q in guards.pieces+bowl.pieces}
    for part, w, p, d, _ in ASKS:
        side = go(p, kit._unit((-d[1], d[0], 0)), .0); t = grip(side, d, solid[part]); out.append((f"{part} {w}", round(t, 4), round(.030-t, 4)))
    for j, (p, n) in enumerate(bowl.BS): t = grip(p, n, solid["HD-221"]); out.append((f"HD-221 {j}", round(t, 4), round(.030-t, 4)))
    return out
def lips():
    """The armour's inner metal that its files don't show: lips behind the bowl's seams (22 deep, 10 clear of the rings), rims at the guards' upright ends (30 deep, 14 thick)."""
    out = []; c = bowl.bowl
    for i in range(6):
        for a, b, z in ((0, 1, .17), (1, 2, 0)):
            lo, hi = c.out[a][i], c.out[b][i]
            for k in [j/40 for j in range(41)]:
                q = [u+(v-u)*k for u, v in zip(lo, hi)]; m = math.hypot(q[0], q[1]) or 1
                if any(u-.010 < q[2] < v+.010 for u, v in (bowl.LOW, bowl.HIGH)): continue
                out += [(q[0]-q[0]/m*d, q[1]-q[1]/m*d, q[2]) for d in (.010, .020, .030)]
    J = [j/24 for j in range(25)]
    out += [(.27*k, y+a, z) for k in J for y in (-.13, -.27) for a in (-.0065, 0, .0065) for z in (17.529, 17.535)]                                    # two ribs under the roof plate
    for i in range(5):                                                                                                                              # a rib along the knee's middle
        u, v = c.out[1][i], c.out[1][i+1]; n = kit._unit((v[1]-u[1], u[0]-v[0], 0)); n = n if n[0]*u[0]+n[1]*u[1] < 0 else tuple(-e for e in n)
        out += [(u[0]+(v[0]-u[0])*k+n[0]*d, u[1]+(v[1]-u[1])*k+n[1]*d, u[2]+a) for k in J for d in (.012, .020, .029) for a in (-.006, .006)]
    ST = bowl.STUD; f = go(ST[0], ST[1], .265); e = (0, -ST[1][2], ST[1][1])                                                                          # a collar round the crest stud, inside the front plate
    out += [q for k in J for r in (.063, .074) for d in (-.030, -.022, -.010) for q in [tuple(m+r*(math.cos(6.2832*k)*x+math.sin(6.2832*k)*y)+d*w for m, x, y, w in zip(f, (1, 0, 0), e, ST[1]))] if q[2] < 17.0]
    for t, ((_, _, yf, _, z1), (_, _, yl, _, z0)) in guards.TIERS.items():
        x = {1: .851, 2: .825, 3: .810}[t]
        out += [(x+a, (yl+(yf-yl)*k)-b, z0+(z1-z0)*k) for k in [j/20 for j in range(21)] for a in (.001, .013) for b in (.008, .023, .038)]
    return out
def more():
    """Own checks: the way in of arms and top as one thing, a thread round every outer screw, hidden inner metal, the outer parts themselves."""
    bad = []; walls = [kit._Wall(w, f"stand-in {i+1}") for i, w in enumerate(SUB.fixed)]; every = [q for p in P for q in p.placed]; right = [q for q in every if q.hi[0] > -.2]
    before = {"hangr": walls, "hangl": walls, "down": walls+[q for p in P if p.page in ("right", "left", "hangr", "hangl") for q in p.placed]}
    for name, page, qs, (way,) in LOADS:
        for i in range(11):
            o = tuple(c*i/10*(-1 if name == "left arms" and j == 0 else 1) for j, c in enumerate(way)); hits = {(q.key, b.key) for q in qs for b in before[page] if kit.meet(q, b, o, 200)}
            if hits: bad.append(f"{name}, {i*10} % out: {sorted(hits)[:3]}"); break
    screws = [(f"{a[0]} {a[1]}", a[2], a[3]) for a in ASKS]+[(f"HD-221 {j}", p, n) for j, (p, n) in enumerate(bowl.BS)]
    for (name, p, d), (_, t, thread) in zip(screws, joints()):
        v = kit._unit((-d[1], d[0], .01)); w = kit._cross(v, d); at = [go(p, d, -(.0055+t+.003+k*.002)) for k in range(int((thread-.003)/.002))]
        held = min(sum(max(q.depth(go(c, e, .0062)) for q in right) > 0 for c in at) for e in (v, w, tuple(-c for c in v), tuple(-c for c in w)))
        if held*2 < 10: bad.append(f"{name}: only {held*2} mm of thread")
        if any(max(q.depth(c) for q in right) > 0 for c in at): bad.append(f"{name}: no hole for its screw")
    for c in lips():
        for q in right:
            if q.depth(c) > 0: bad.append(f"{q.key} stands in the armour's inner metal at {[round(v, 3) for v in c]}")
    armour = [q for m in (guards, bowl) for p in m.pieces if p.pn[:5] not in ("HD-11",) and p.pn not in ("HD-211", "HD-212") for q in p.placed]
    bad += [f"{q.key} meets {b.key}" for q in every for b in armour if kit.meet(q, b, budget=300)]
    return bad
if __name__ == "__main__":
    kit._turn(); print("  Joints (screw, metal under its head, thread):", *(f"{a} {b*1000:.0f}/{c*1000:.0f}" for a, b, c in joints())); wrong = more(); print(*(f"  FAIL {b}" for b in dict.fromkeys(wrong)), sep="\n") if wrong else print("  own checks pass")
    kit.main(SUB)
