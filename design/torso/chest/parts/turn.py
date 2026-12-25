#!/usr/bin/env python3
"""The shoulder's turning joint, the right one; the left is its mirror image. Page: turn.md. Run: see kit.py; add `more` for the whole swing, the stops, the gears and the ball's way in.
It turns about the line along X through Y0, Z14.40. Angles: 0 forward, 90 up, 270 down. Turn 0 is the arm hanging; down swings forward and up to 130."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit
from kit import box, rod, ball, Shape, Piece, Page, Sub

CAP12 = "C"                                  # M12 x 30, 40 and 50 with a socket head: H- is a hex bolt
def cap(dia, n): return f"{CAP12 if (dia, n) in ((12, 30), (12, 40), (12, 50)) else 'H'}-{dia:02d}{n:03d}"
X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1); O = 14.40; OUT, IN = X, (-1, 0, 0)
cs = lambda g: (math.cos(math.radians(g)), math.sin(math.radians(g)))
def at(x, r, g): return (x, r*cs(g)[0], O+r*cs(g)[1])
def ray(g, s=1): return (0, s*cs(g)[0], s*cs(g)[1])
def side(g, s=1): return (0, -s*cs(g)[1], s*cs(g)[0])          # along the rim, the way the arm goes up
def polar(p): return math.hypot(p[1], p[2]-O), math.atan2(p[2]-O, p[1])
def disc(x0, x1, r, r0=0, m=48): return rod((x0, 0, O), X, x1-x0, r, r0, m=m)
def shape(pts, dep, fs, dirs=()): s = Shape([min(p[i] for p in pts) for i in range(3)], [max(p[i] for p in pts) for i in range(3)], dep, fs); s.dirs = list(dirs); return s
def sector(x0, x1, r0, r1, a0, a1):
    """Piece of a flat ring from angle a0 to a1, less than half round."""
    (c0, s0), (c1, s1) = cs(a0), cs(a1); n = max(2, round((a1-a0)/4)); G = [a0+(a1-a0)*i/n for i in range(n+1)]
    def dep(p): y, z = p[1], p[2]-O; r = math.hypot(y, z); return min(p[0]-x0, x1-p[0], r-r0, r1-r, -y*s0+z*c0, y*s1-z*c1)
    fs = [("soft", [at(x0, r, g), at(x0, r, h), at(x1, r, h), at(x1, r, g)]) for g, h in zip(G, G[1:]) for r in (r0, r1)]+[[at(x, r0, g), at(x, r0, h), at(x, r1, h), at(x, r1, g)] for g, h in zip(G, G[1:]) for x in (x0, x1)]+[[at(x0, r0, g), at(x1, r0, g), at(x1, r1, g), at(x0, r1, g)] for g in (a0, a1)]
    pts = [at(x, r, g) for x in (x0, x1) for r in (r0, r1) for g in G+[k for k in range(-360, 721, 90) if a0 < k < a1]]; return shape(pts, dep, fs, [X, ray((a0+a1)/2)])
def torus(x, R, r): return Shape((x-r, -R-r, O-R-r), (x+r, R+r, O+R+r), lambda p: r-math.hypot(p[0]-x, polar(p)[0]-R), [("soft", [at(x-.6*r, R+k*r, g), at(x+.6*r, R+k*r, g), at(x+.6*r, R+k*r, g+15), at(x-.6*r, R+k*r, g+15)]) for k in (-.8, .8) for g in range(0, 360, 15)])
# ==== teeth: module 5, pressure angle 20; a tooth is a little narrower than its gap ====
M, PLAY = .005, .0004; NS, NP, NR = 18, 24, 66; RS, RP, RR = M*NS/2, M*NP/2, M*NR/2; RC = RS+RP; PA = (90, 210, 330)
def gear(n, x0, x1, c=(0, 0), first=0, inside=0, wall=0):
    """n teeth about the line through c = (y, z above the joint's), a tooth at angle `first`. inside: a ring with that outer radius and its teeth inward; wall: an outer gear's root ring, down to its bore."""
    rp, w = M*n/2, 2*math.pi/n; s = -1 if inside else 1; tip, root = rp+s*M, rp-s*1.25*M; f0 = math.radians(first); t20 = math.tan(math.radians(20))
    half = lambda r: math.pi*M/4-PLAY/2-s*(r-rp)*t20            # half a tooth's width at radius r
    def dep(p):
        y, z = p[1]-c[0], p[2]-O-c[1]; r = math.hypot(y, z); u = (math.atan2(z, y)-f0+w/2) % w-w/2; tooth = min(s*(tip-r), (half(r)-abs(u)*r)*.9)
        return min(p[0]-x0, x1-p[0], max(s*(root-r), min(tooth, s*(r-root)+M)), inside-r if inside else r-wall)
    P = lambda x, r, a: (x, c[0]+r*math.cos(a), O+c[1]+r*math.sin(a)); fs, pts = [], []; L = []
    for i in range(n): a = f0+i*w; L += [(root, a-half(root)/root), (tip, a-half(tip)/tip), (tip, a+half(tip)/tip), (root, a+half(root)/root)]
    back = inside or wall
    for (r, a), (q, b) in zip(L, L[1:]+[(L[0][0], L[0][1]+2*math.pi)]): fs += [[P(x0, r, a), P(x0, q, b), P(x1, q, b), P(x1, r, a)], *[("soft", [P(x, back, a), P(x, back, b), P(x, q, b), P(x, r, a)]) for x in (x0, x1)], ("soft", [P(x0, back, a), P(x0, back, b), P(x1, back, b), P(x1, back, a)])]
    far = max(tip, inside); d = shape([(x0, c[0]-far, O+c[1]-far), (x1, c[0]+far, O+c[1]+far)], dep, fs, [X, (0, math.cos(f0), math.sin(f0))]); return d
def sun(x0=1.612, x1=1.667, bore=.018): return gear(NS, x0, x1, first=0, wall=bore)      # the motor's part, for the checks

P = []
def add(*a, **k): P.append(Piece(*a, **k)); return P[-1]
def hole(p, d, n, dia): return rod(tuple(a-.001*b for a, b in zip(p, d)), d, n+.002, dia/2000)
def sink(p, d, dia, deep): return rod(p, tuple(-v for v in d), deep, dia*.00075+.001)
def screws(tag, page, pts, d, dia, n, job, joint="", holds="its thread, turned in by hand", way=None, apart=.3, mat="yellow"):
    m = dia/1000; p = pts[0]
    add(f"{cap(dia, n)}@{tag}", f"M{dia} × {n} screw", page, [rod(p, tuple(-v for v in d), m, m*.75, m=12), rod(p, d, n/1000, m/2, m=12)], job, joint or f"M{dia} thread", holds, way=way or [tuple(-(n/1000+.03)*v for v in d)], at=[tuple(a-b for a, b in zip(q, p)) for q in pts], tool="torque wrench", mat=mat, carry="pocket", apart=apart if isinstance(apart, tuple) else tuple(-apart*v for v in d))
ring = lambda x, r, gs: [at(x, r, g) for g in gs]
SIX, ODD, EIGHT, FIVE = range(0, 360, 60), range(30, 360, 60), [22.5+45*i for i in range(8)], (0, 60, 120, 240, 300)
R_RING, R_DRUM, R_IN, R_OUT, R_STOP = .191, .245, .203, .278, .3275
XB, RB, NB = 1.721, .235, 24                 # the balls: middle, radius of their circle, how many
CAR = [g+s for g in (30, 150, 270) for s in (-12, 12)]; LIDS = [(1.756, y, z) for z in (14.1125, 14.7075) for y in (-.20, .20)]; JB = [(1.773, -.172, z) for z in (14.57, 14.64)]
# the stops: one dog on the plate, two blocks on the web; in the gap between them
DOG, HW = 225, 5.3; RUB = math.degrees(.006/R_STOP); START, END = DOG-HW-RUB-HW, DOG+HW+130+RUB+HW-360; HOLD = 3.2
def block(g, x0, x1): return [sector(x0, x1, .314, .340, g-HW, g+HW)]
def bolts(g, x): return [at(x, R_STOP, g+s*HOLD) for s in (-1, 1)]
PINZ = (.10, 14.755)

# ==== fixed: web, inner race, toothed ring, drum ====
PINS = [hole((1.52, -.77, z), X, .20, 20) for z in (14.25, 14.40, 14.55)]
add("CH-803", "Web", "web", [box(1.675, 1.70, -.85, -.25, 14.18, 14.62), disc(1.675, 1.70, .345), box(1.675, 1.70, .06, .14, 14.68, 14.785)], "the tongue's second wall, and the round flange everything is built on", "three pins at the tongue", "the stand's fork, four clamps on its tail", carry="two-hand", apart=(0, 0, 0),
    cut=[*PINS, disc(1.67, 1.71, .160), *[hole((1.675, *p[1:]), X, .025, 12) for p in ring(0, R_IN, EIGHT)+ring(0, R_RING, SIX)+ring(0, R_RING, PA)+ring(0, R_DRUM, ODD)+bolts(START, 0)+bolts(END, 0)], *[rod((1.67, y, 14.1125), X, .04, .0115) for y in (-.20, .20)], rod((1.67, *PINZ), X, .04, .0102)])
add("CH-807", "Inner race", "inner", [disc(1.700, 1.741, .228, .178)], "the still half of the big ball bearing; the balls run in the groove round it", "eight screws into the web", "lies on the web", way=[(.2, 0, 0)], carry="two-hand", mat="steel", made="hardened steel", apart=(.16, 0, 0), cut=[torus(XB, RB, .0161), *[hole((1.70, *p[1:]), X, .041, 12) for p in ring(0, R_IN, EIGHT)], *[sink(p, IN, 12, .02) for p in ring(1.728, R_IN, EIGHT)]])
screws("inner", "inner", ring(1.728, R_IN, EIGHT), IN, 12, 50, "holds the inner race, head sunk", apart=.24)
add("CH-817", "Toothed ring", "teeth", [gear(NR, 1.615, 1.675, inside=.210)], "66 teeth looking inward; it stands still and the planets climb round it", "three pins and six screws into the web", "its three pins", way=[(-.2, 0, 0)], carry="two-hand", mat="steel", made="hardened steel", apart=(-.42, 0, 0),
    cut=[*[hole((1.615, *p[1:]), X, .06, 12) for p in ring(0, R_RING, SIX)+ring(0, R_RING, PA)], *[rod((1.614, *p[1:]), X, .036, .010) for p in ring(0, R_RING, SIX)]])
add("D-12080", "Ø12 × 80 pin", "teeth", [rod(at(1.620, R_RING, 90), X, .080, .006, m=12)], "takes the teeth's push, so the screws only clamp", "driven through ring and web", "its own tight fit", way=[(-.12, 0, 0)], at=[tuple(a-b for a, b in zip(at(0, R_RING, g), at(0, R_RING, 90))) for g in PA], tool="mallet", mat="steel", carry="pocket", apart=(-.62, 0, 0))
screws("teeth", "drum", ring(1.650, R_RING, SIX), X, 12, 50, "clamps the toothed ring, head deep in the ring", apart=.72, way=[(-.12, 0, 0)])
add("CH-816", "Drum", "drum", [disc(1.555, 1.675, .275, .215)], "a thick hoop between web and long plate: it makes two thin plates one stiff root; its slot lets the arm's cable in", "six screws into the web, five from the long plate", "stands on the web round the toothed ring", way=[(-.25, 0, 0)], carry="two-hand", made="cast steel", mat="dark", apart=(-.80, 0, 0),
    cut=[box(1.55, 1.615, -.29, -.20, 14.37, 14.43), *[hole((1.555, *p[1:]), X, .12, 12) for p in ring(0, R_DRUM, ODD)], *[rod((1.554, *p[1:]), X, .0835, .010) for p in ring(0, R_DRUM, ODD)], *[hole((1.555, *p[1:]), X, .04, 12) for p in ring(0, R_DRUM, FIVE)]])
screws("drum", "drum", ring(1.6375, R_DRUM, ODD), X, 12, 50, "holds the drum, head deep in its wall", apart=1.12, way=[(-.17, 0, 0)])
# ==== the ball ring's turning half ====
add("OR-456", "Ring seal", "outer", [disc(1.701, 1.7035, .242, .228)], "keeps the grease in", "lies in the gap between the races, a lip on each", "its place round the inner race", way=[(.1, 0, 0)], mat="rubber", made="rubber", apart=(.30, 0, 0))
add("CH-809", "Ball cage", "outer", [disc(1.7042, 1.7378, .2410, .2290)], "keeps the 24 balls one ball apart, so none rubs on the next", "the balls hold it", "its place round the inner race", way=[(.15, 0, 0)], mat="copper", made="bronze", carry="two-hand", apart=(.42, 0, 0), cut=[rod(at(XB, .22, i*360/NB), ray(i*360/NB), .03, .0162, m=12) for i in range(NB)])
FILL = 180
add("CH-808", "Outer race", "outer", [disc(1.701, 1.743, .300, .242)], "the turning half of the bearing: the whole arm hangs on it. The hole in its edge is where the balls go in", "the balls: once they are in, it can't come off", "lies on the web round the inner race", way=[(.2, 0, 0)], carry="two-hand", mat="steel", made="hardened steel", apart=(.62, 0, 0),
    cut=[torus(XB, RB, .0161), rod(at(XB, .24, FILL), ray(FILL), .07, .0165), rod((1.70, *at(0, .280, FILL)[1:]), X, .05, .0041), *[hole((1.701, *p[1:]), X, .042, 12) for p in ring(0, R_OUT, EIGHT)], rod(at(XB, .24, 0), Y, .06, .0015), rod(at(XB, .285, 0), Y, .01, .0031), rod(at(XB, .2945, 0), Y, .01, .008)])
add("CH-810@first", "Ball", "balls", [ball(at(XB, RB, FILL), .016, n=6)], "24 of them carry the arm; hard steel, 32 mm", "rolls between the races", "its pocket in the cage", way=[ray(FILL, .15)], mat="steel", made="hardened steel", carry="pocket", apart=(.62, *ray(FILL, .32)[1:]))
add("CH-810@rest", "Ball", "balls", [ball(at(XB, RB, FILL), .016, n=6)], "24 of them carry the arm; hard steel, 32 mm", "rolls between the races", "its pocket in the cage", at=[tuple(a-b for a, b in zip(at(0, RB, i*15), at(0, RB, FILL))) for i in range(NB) if i*15 != FILL], mat="steel", made="hardened steel", carry="pocket", apart=(.80, 0, 0))
P[-1].turned = "each goes in at the same hole like the first one, then the race is turned on to the next pocket"
add("CH-815", "Filler plug", "shut", [rod(at(XB, .2515, FILL), ray(FILL), .0475, .0163, m=16)], "shuts the balls' way in; its inner end carries on the groove", "a pin right through race and plug", "its close fit", way=[ray(FILL, .1)], mat="dark", made="hardened steel", carry="pocket", apart=(.62, *ray(FILL, .22)[1:]), cut=[torus(XB, RB, .0161), rod((1.70, *at(0, .280, FILL)[1:]), X, .05, .0041)])
add("D-08040", "Ø8 × 40 pin", "shut", [rod((1.702, *at(0, .280, FILL)[1:]), X, .040, .004, m=10)], "keeps the plug in; the turning plate then covers it", "driven through, flush", "its own tight fit", way=[(.08, 0, 0)], tool="mallet", mat="yellow", carry="pocket", apart=(.86, 0, 0))
add("OR-456@front", "Ring seal", "grease", [disc(1.7385, 1.741, .242, .228)], "keeps the grease in", "lies in the gap between the races, a lip on each", "its place on the cage", way=[(.1, 0, 0)], mat="rubber", made="rubber", apart=(.94, 0, 0))
add("G-01@race", "Grease nipple", "grease", [rod(at(XB, .290, 0), Y, .0045, .003, m=10), rod(at(XB, .2945, 0), Y, .006, .0045, m=10)], "where the balls' grease goes in", "M6 thread in the race's edge", "its thread, turned in by hand", way=[(0, .06, 0)], mat="brass", made="brass", carry="pocket", apart=(.62, .22, 0))
# ==== turning plate, stops ====
add("CH-827", "Turning plate", "plate", [box(1.743, 1.765, -.275, .275, 14.10, 14.72), box(1.743, 1.765, .06, .14, 14.70, 14.785)], "the arm's side of the joint: motor, planets and the shoulder's box all bolt to it", "eight screws into the outer race", "lies on the outer race", way=[(.25, 0, 0)], carry="two-hand", made="forged steel", hands=True, apart=(1.60, 0, 0),
    cut=[disc(1.74, 1.77, .056), disc(1.761, 1.77, .0703), *[hole((1.743, *p[1:]), X, .022, 12) for p in ring(0, R_OUT, EIGHT)+bolts(DOG, 0)+ring(0, .135, SIX)+LIDS], *[sink((1.752, *p[1:]), IN, 12, .02) for p in ring(0, R_OUT, EIGHT)+bolts(DOG, 0)], *[sink(p, X, 12, .02) for p in LIDS], *[hole((1.743, *p[1:]), X, .022, 16) for p in ring(0, .125, CAR)], *[rod((1.7505, *p[1:]), X, .02, .004) for p in JB], rod((1.74, *PINZ), X, .03, .0102)])
screws("plate", "plate", ring(1.752, R_OUT, EIGHT), IN, 12, 50, "holds the turning plate to the outer race, head sunk", apart=1.78)
for g, tag, s in ((START, "low", 1), (END, "high", -1)):
    add(f"CH-828@{tag}", "Stop block", "stops", block(g, 1.700, 1.741), "stands still on the web; the plate's block swings against it", "two screws", "its first screw", way=[ray(g, .1)], made="steel", mat="yellow", apart=ray(g, .22), cut=[hole((1.700, *p[1:]), X, .041, 12) for p in bolts(g, 0)])
    e = g+s*HW; f = lambda a, b: sorted((e+s*a, e+s*b))
    add(f"OR-828@{tag}", "Rubber face", "stops", [sector(1.700, 1.741, .3112, .3428, *f(0, RUB)), sector(1.700, 1.741, .3112, .314, *f(-2, 0)), sector(1.700, 1.741, .340, .3428, *f(-2, 0))], "takes the knock out of the arm's stop", "its two lips grip the block's end", "its own grip", way=[tuple(a+b for a, b in zip(side(e, s*.03), ray(e, .1))), side(e, s*.03)], mat="rubber", made="rubber", carry="pocket", apart=tuple(a+b for a, b in zip(ray(g, .22), side(g, s*.07))))
    screws(f"stop-{tag}", "stops", bolts(g, 1.675), X, 12, 50, "holds a stop block, from behind the web", apart=tuple(a+b for a, b in zip((-.20, 0, 0), ray(g, .22))))
add("CH-828", "Stop block", "stops", block(DOG, 1.702, 1.743), "two stand still on the web, one goes round with the plate: the arm can't swing past hanging or past 130 degrees", "two screws", "its first screw", way=[ray(DOG, .1)], at=[(0, 0, 0)], made="steel", mat="yellow", apart=(1.60, *ray(DOG, .12)[1:]), cut=[hole((1.702, *p[1:]), X, .041, 12) for p in bolts(DOG, 0)])
screws("dog", "stops", bolts(DOG, 1.752), IN, 12, 40, "holds the plate's block, head sunk", apart=1.78)
# ==== the planets ====
add("CH-818", "Planet carrier", "carrier", [disc(1.667, 1.743, .155, .056)], "carries the three planets and hands their pull on to the turning plate", "six long screws into the turning plate", "stands on the turning plate, inside the web", way=[(-.25, 0, 0)], carry="two-hand", made="forged steel", mat="dark", apart=(-1.35, 0, 0),
    cut=[*[hole((1.667, *p[1:]), X, .076, 16) for p in ring(0, .125, CAR)], *[sink(p, X, 16, .02) for p in ring(1.684, .125, CAR)], *[rod(at(1.660, RC, g), X, .053, .020) for g in PA]])
screws("carrier", "carrier", ring(1.684, .125, CAR), X, 16, 80, "holds the carrier to the turning plate, head sunk", apart=1.62, way=[(-.15, 0, 0)])
def three(pn, name, page, sh, *a, cut=lambda g: [], **k):
    add(pn, name, page, sh(90), *a, at=[tuple(p-q for p, q in zip(at(0, RC, g), at(0, RC, 90))) for g in PA], cut=cut(90), **k)
three("D-40105", "Ø40 × 105 pin", "pins", lambda g: [rod(at(1.607, RC, g), X, .105, .020)], "one planet turns on it", "driven into the carrier", "its own tight fit", way=[(-.13, 0, 0)], tool="mallet", mat="steel", made="hardened steel", carry="hand", apart=(-1.85, 0, 0), cut=lambda g: [rod(at(1.6094, RC, g), X, .0018, .03, .0185)])
three("W-401", "Thrust washer", "pins", lambda g: [rod(at(1.665, RC, g), X, .002, .034, .0202)], "keeps the planet's flank off the carrier", "lies between planet and carrier", "sits on the pin", way=[(-.08, 0, 0)], mat="copper", made="bronze", carry="pocket", apart=(-1.72, 0, 0))
for g in PA:                                  # each planet has a tooth straight outward: the toothed ring has a gap there, and so has the sun on the other side
    add(f"CH-819@{g}", "Planet wheel", "planets", [gear(NP, 1.615, 1.665, (RC*cs(g)[0], RC*cs(g)[1]), first=g, wall=.0252)], "24 teeth; rolls between the motor's little wheel and the toothed ring", "turns on its pin", "the pin, and its teeth in the ring's", way=[(-.12, 0, 0)], mat="steel", made="hardened steel", apart=(-2.10, 0, 0))
three("CH-820", "Planet bush", "planets", lambda g: [rod(at(1.615, RC, g), X, .050, .0252, .0202)], "bronze between wheel and pin", "pressed into the wheel", "its own tight fit", way=[(-.10, 0, 0)], mat="copper", made="bronze", carry="pocket", apart=(-2.28, 0, 0))
three("W-401@out", "Thrust washer", "planets", lambda g: [rod(at(1.613, RC, g), X, .002, .034, .0202)], "keeps the planet off the spring ring", "lies between planet and spring ring", "sits on the pin", way=[(-.08, 0, 0)], mat="copper", made="bronze", carry="pocket", apart=(-2.38, 0, 0))
three("R-40@planet", "Spring ring Ø40", "planets", lambda g: [rod(at(1.6095, RC, g), X, .0016, .026, .0186)], "keeps the planet on its pin", "springs into the pin's groove", "its own spring", way=[(-.06, 0, 0)], mat="steel", made="spring steel", carry="pocket", apart=(-2.46, 0, 0))
# ==== the tongue closes it ====
RT = [(x, z) for x in (1.57, 1.66) for z in (14.27, 14.53)]
add("CH-801", "Tongue head", "tongue", [box(1.53, 1.70, -.88, -.85, 14.18, 14.62), box(1.555, 1.675, -.85, -.74, 14.18, 14.62)], "goes in front of the shoulder beam's end; the four big bolts from behind screw into it", "three pins through both long plates", "its step on the web", way=[(-.25, 0, 0)], carry="two-hand", made="forged steel", mat="dark", apart=(-1.60, -.34, 0),
    cut=[*[hole((x, -.88, z), Y, .10, 24) for x, z in RT], *[hole((1.53, -.77, z), X, .17, 20) for z in (14.25, 14.40, 14.55)], *[hole((1.615, -.88, z), Y, .06, 40) for z in (14.34, 14.46)]])
add("CH-802", "Long plate", "tongue", [box(1.53, 1.555, -.85, -.30, 14.18, 14.62), box(1.53, 1.555, -.30, .30, 14.10, 14.72)], "closes the gears in; one plate from tongue to front, so the pull never crosses a joint. Its round window is for the hand that feeds the arm's cable in", "three pins at the tongue, five screws into the drum", "the tongue head's step", way=[(-.25, 0, 0)], carry="two-hand", apart=(-2.95, 0, 0), hands=True,
    cut=[*PINS, disc(1.52, 1.56, .055), *[hole((1.53, *p[1:]), X, .025, 12) for p in ring(0, R_DRUM, FIVE)], *[sink((1.543, *p[1:]), X, 12, .02) for p in ring(0, R_DRUM, FIVE)]])
add("D-20170", "Tongue pin", "tongue", [rod((1.53, -.77, 14.25), X, .17, .01)], "carries the root's pull from plate to head to plate", "driven through all three, flush", "its own tight fit", way=[(-.20, 0, 0)], at=[(0, 0, 0), (0, 0, .15), (0, 0, .30)], tool="mallet", mat="yellow", carry="pocket", apart=(-3.20, 0, 0))
screws("close", "close", ring(1.543, R_DRUM, FIVE), X, 12, 50, "long plate to drum, head sunk so the root slides along the beam", apart=3.20)
add("D-201", "Lock pin", "brake", [rod((1.672, *PINZ), X, .128, .010), rod((1.7655, *PINZ), X, .007, .016), rod((1.800, *PINZ), X, .012, .020)], "holds the joint still while the shoulder and the arm travel; pulled out before the arm first moves", "slides through both ears, its collar on the outer one", "a spring ball in its nose", way=[(.18, 0, 0)], mat="yellow", carry="pocket", apart=(1.30, 0, .12))

WR = "torque wrench"
ST = "socket stand"; ARM, CHEST = (1, 0, 0), (-1, 0, 0)       # which side lies up: the arm's or the chest's. The stand turns the joint about a line from back to front
JAWS = (-.73, -.43)      # the socket stand's fork grips the web's tail between these Y, up to 80 mm in from both long edges, until the page "Tongue" is done: the head ends at Y-0.74, the turning plate sweeps to Y-0.415, and the long plate leaves 0.12 m of room behind the web
PAGES = [
 Page("web", "Web on the stand", "clamp", ST, "Clamp the web in the socket stand first.", "A round plate with a tail slides on to the stand's fork; four yellow clamps bite its tail.", waits=[], up=ARM),
 Page("inner", "Inner race", WR, ST, "Screw the inner race to the web first.", "A bright ring with a groove goes on, eight heads vanish in it.", up=ARM),
 Page("teeth", "Toothed ring", "hand wheel, then mallet", ST, "Drive the three pins into the toothed ring first.", "Three turns of the wheel and the plate lies the other way up. A ring full of teeth goes on, three pins sing as they go home.", extra=20, up=CHEST),
 Page("drum", "Drum", WR, ST, "Screw the drum to the web first.", "A thick hoop comes down round the teeth, with one slot toward the tail.", up=CHEST),
 Page("outer", "Outer race", "hand wheel, then lower over", ST, "Lower the outer race over the inner one first.", "The wheel brings the bright ring up again. Black seal, bronze cage with 24 round windows, then a second ring over both. It is loose and rattles.", extra=20, up=ARM),
 Page("balls", "Twenty-four balls", "drop in and turn", ST, "Put all 24 balls into the ball ring first.", "A ball goes in at the edge, click; turn the ring one window on, the next. With each one it rattles less, and after the last it glides.", extra=36, up=ARM),
 Page("shut", "Filler plug", "mallet", ST, "Pin the filler plug into the outer race first.", "The hole is gone, the groove runs on. Pull at the outer ring: it can't come off any more.", up=ARM),
 Page("grease", "Grease", "pump", ST, "Pump grease into the ball ring first.", "Second seal, nipple, six strokes while you turn it: the hiss stops and the ring floats.", extra=20, up=ARM),
 Page("plate", "Turning plate", WR, ST, "Screw the turning plate to the outer race first.", "A square plate with a hole lies on the ring. Push a corner and it goes round and round.", up=ARM),
 Page("stops", "Stops", "screw, then swing", ST, "Fit the three stop blocks first.", "Three yellow blocks in the gap, two with rubber faces. Swing the plate: a soft bump at either end.", extra=15, up=ARM),
 Page("carrier", "Planet carrier", "hand wheel, then wrench", ST, "Screw the planet carrier to the turning plate first.", "The teeth come up. Down between them goes a thick wheel with three holes.", extra=20, up=CHEST),
 Page("pins", "Planet pins", "mallet", ST, "Drive the three planet pins into the carrier first.", "Three posts stand up between the teeth, a bronze washer round each.", up=CHEST),
 Page("planets", "Three planets", "slide on, then turn", ST, "Put the three planet wheels on their pins first.", "Teeth find teeth; a ring snaps on each post. Turn the plate below by hand: three wheels walk round inside the big one.", extra=20, up=CHEST),
 Page("tongue", "Tongue", "mallet", ST, "Pin the tongue together first.", "A thick head at the tail, a long plate over the wheels, three yellow pins. The stand's own four bolts go into the head from behind, the way the chest will hold it; the clamps let go and the fork folds away.", extra=30, up=CHEST),
 Page("close", "Shut", WR, ST, "Screw the long plate to the drum first.", "Five heads sink away; it goes stiff. In the round window three wheels wait for a fourth.", up=CHEST),
 # here the hub motor goes in: its own last page, hubmotor.m11, turns the joint arm side up and slides its sun gear in between the planets
 Page("brake", "The brake holds", "press and hold", ST, "Press the motor's yellow brake release and turn the plate, then push the lock pin in first.", "Push the plate: nothing moves any more. Press the yellow release: it turns, slow and heavy. Let go: it stands. A yellow pin through both ears: now it stands still whoever pushes.", kind="test", extra=20, up=ARM),
]
SUB = Sub("turn", "Shoulder's turning joint", ((801, 803), (807, 810), (815, 820), (827, 828)), (1.525, 1.83, -.885, .35, 14.05, 14.79), PAGES, P, view=(28, 16), units=2, second="mirror")

class Spun:
    """A placed piece turned g degrees with the arm: down swings forward and up."""
    def __init__(s, q, g):
        s.q, s.key, s.piece = q, q.key, q.piece; s.c, s.s = cs(g); c = [s.go((x, y, z)) for x in (q.lo[0], q.hi[0]) for y in (q.lo[1], q.hi[1]) for z in (q.lo[2], q.hi[2])]
        s.lo = tuple(min(p[i] for p in c) for i in range(3)); s.hi = tuple(max(p[i] for p in c) for i in range(3))
    def go(s, p): y, z = p[1], p[2]-O; return (p[0], y*s.c-z*s.s, y*s.s+z*s.c+O)
    def depth(s, p, o=(0, 0, 0)): x, y, z = (p[i]-o[i] for i in range(3)); z -= O; return s.q.depth((x, y*s.c+z*s.s, -y*s.s+z*s.c+O))
def still(p):
    """Does this piece stay with the chest when the arm swings?"""
    return p.page in ("web", "inner", "teeth", "drum", "tongue") or p.pn in ("CH-828@low", "CH-828@high", "OR-828@low", "OR-828@high", "OR-456") or p.pn.endswith(("@stop-low", "@stop-high", "@close"))
def thing(name, add, cut=()): return kit.Placed(Piece(name, name, "x", add, "x", "x", "x", cut=cut), (0, 0, 0))
def motor():
    """The hub motor's pieces; until its file is there, a plain one of the size agreed."""
    if os.path.exists(os.path.join(kit.HERE, "hubmotor.py")): import hubmotor; return [q for p in hubmotor.SUB.pieces for q in p.placed], "real"
    return [thing("motor", [disc(1.765, 1.930, .150, .017), disc(1.761, 1.766, .070, .017), disc(1.667, 1.765, .050, .017), sun(bore=.017)])], "a plain one, r 0.150"
def neighbours():
    """The chest's own pieces within the arm's reach, both units of a pair."""
    import importlib; out = []
    for n in ("skeleton", "backs", "front", "top", "intake", "dock", "belly", "neck", "coreframe", "base"):
        S = importlib.import_module(n).SUB; mine = [q for p in S.pieces for q in p.placed]
        if S.units > 1 and S.second: mine = mine+(kit.across(S) if S.second == "mirror" else [kit.Placed(q.piece, (-q.off[0], *q.off[1:]), (-q.flip[0], *q.flip[1:])) for q in mine])
        out += [q for q in mine if q.hi[0] > 1.45 and q.hi[2] > 13.2 and q.lo[2] < 15.7]
    return out
def more():
    """What the kit can't see: the swing, the stops, the walking gears, a ball's way in."""
    import sockets; bad = []; N0 = (0, 0, 0); hub, what = motor(); every = [q for p in P for q in p.placed]
    def say(name, hits): print(f"{'FAIL' if hits else 'ok  '} {name}"+(": "+"; ".join(sorted(hits)) if hits else "")); bad.extend(hits)
    # turning: the ring halves on their peg are left out, they only hang there until the arm is in; the lock pin is out; balls and planets have checks of their own
    hang = {p.pn for p in sockets.P if p.page in ("ringhalf", "ringkeys", "ringlip", "hang")}-{"OR-754"}; late = {p.pn for p in sockets.P if p.page in ("locate", "bolt")}
    turning = [q for q in every if not still(q.piece) and not q.key.startswith(("D-201", "CH-810", "CH-819"))]+hub+[q for p in sockets.P for q in p.placed if p.pn not in hang | late | {"CH-847"}]+[thing("CH-847, arm's end", sockets.AT_)]
    fixed = [q for q in every if still(q.piece)]+[q for p in sockets.P if p.pn in late for q in p.placed]+[thing("CH-847, chest's end", sockets.AF_)]; chest = neighbours(); hits = {}
    for g in range(0, 131, 5):
        for q in turning:
            s = Spun(q, g)
            for b in fixed+chest:
                if (q.key, b.key) not in hits and (v := kit.meet(s, b, N0, 400)): hits[q.key, b.key] = f"{q.key} into {b.key} at {g} degrees, {v*1000:.0f} mm or more"
    say(f"the arm's side ({len(turning)} pieces, hub motor: {what}) swings 0 to 130 degrees in steps of 5 past {len(fixed)} fixed pieces and {len(chest)} of the chest", set(hits.values()))
    dog = [q for q in every if q.key == "CH-828"]; rub = {k: [q for q in every if q.key == "OR-828@"+k] for k in ("low", "high")}; on = lambda g, k: any(kit.meet(Spun(d, g), b, N0, 4000) for d in dog for b in rub[k]+[q for q in every if q.key == "CH-828@"+k])
    say("stops: contact by -1.5 and by 131.5 degrees, none from 0 to 130", {f"no contact at {g}" for g, k in ((-1.5, "low"), (131.5, "high")) if not on(g, k)} | {f"contact at {g} ({k})" for g in range(0, 131) for k in rub if on(g, k)})
    teeth = next(q for q in every if q.key == "CH-817"); hits = set(); s0 = thing("sun", [sun()])
    class Rolled(Spun):                       # carried round by g and rolled on its own middle, which lies at angle a
        def __init__(s, a, g): c = (RC*cs(a+g)[0], RC*cs(a+g)[1]); q = thing(f"planet {a}", [gear(NP, 1.615, 1.665, c, first=a+g*(1-NR/NP), wall=.0252)]); s.q, s.key, s.lo, s.hi, s.depth = q, q.key, q.lo, q.hi, q.depth
    for i in range(8):
        g = 360/NR*i/8; su = Spun(s0, g*(1+NR/NS))
        for a in PA: hits |= {f"planet at {a} into {n}, {g:.1f} degrees on" for n, b in (("toothed ring", teeth), ("sun", su)) if kit.meet(Rolled(a, g), b, N0, 4000)}
    say(f"three planets walk one tooth on between sun and toothed ring; {1+NR/NS:.2f} turns of the sun are one of the arm", hits)
    grip = [thing("the stand's fork", [box(*x, *JAWS, *z)]) for x in ((1.575, 1.675), (1.70, 1.80)) for z in ((14.18, 14.26), (14.54, 14.62))]; ids = [g.id for g in PAGES]; there = [q for q in every if ids.index(q.piece.page) <= ids.index("tongue") and q.key != "CH-803"]
    say("the stand's fork grips the web's tail, clear of the head and of all that turns", {f"{b.key} into {j.key}" for j in grip for q in there for g in (range(0, 131, 5) if not still(q.piece) else (0,)) for b in ([Spun(q, g)] if g else [q]) if kit.meet(b, j, N0, 400)})
    say("the sun slides in from the arm's side between the planets", {f"sun into {b.key}" for o in kit._steps([(.12, 0, 0), N0]) for b in every if b.key != "D-201" and b.piece.page not in ("tongue", "close") and kit.meet(s0, b, o, 1500)})
    race, cage = [next(q for q in every if q.key == k) for k in ("CH-808", "CH-809")]; balls = [q for q in every if q.key.startswith("CH-810")]; b0 = next(q for q in balls if q.key.endswith("first")); hits = set()
    for i in range(NB):                       # the race is turned until its hole is over window i
        hits |= {f"ball {i+1} into {b.key}" for o in kit._steps([ray(FILL+i*15, .1), N0]) for b in (Spun(race, i*15), cage) if kit.meet(Spun(b0, i*15), b, tuple(o), 600)}
    say("each ball goes in at the hole once the race is turned over its window", hits); return bad
def pictures():
    """Apart in three stages, together in two views: open from the chest's side, and shut from the arm's side."""
    from PIL import Image
    A = {"web", "inner", "outer", "balls", "shut", "grease", "plate", "stops"}; B = {"teeth", "drum", "carrier", "pins", "planets"}; web = {"CH-803"}; hub, _ = motor(); solid = lambda keys: [f for q in hub if q.key in keys for f in q.faces()]
    def stack(name, shots):
        ims = []; f = os.path.join(kit.HERE, name)
        for only, title, view, size, apart, names, extra, fit in shots: kit.draw(SUB, f, apart, only=only, title=title, view=view, size=size, names=names, extra=extra, fit=fit); ims.append(Image.open(f).copy())
        wide = name.endswith("together.jpg"); out = Image.new("RGB", (sum(i.width for i in ims), ims[0].height) if wide else (ims[0].width, sum(i.height for i in ims))); at_ = 0
        for i in ims: out.paste(i, (at_, 0) if wide else (0, at_)); at_ += i.width if wide else i.height
        out.save(f, quality=86)
    keep = [(q, q.lo, q.hi) for p in P for q in p.placed]
    for q, lo, hi in keep:                    # a round piece's name points at its rim, not at the air in its middle
        if q.piece.pn not in ("CH-803", "CH-827") and abs(lo[1]+hi[1]) < .004 and abs(lo[2]+hi[2]-2*O) < .004: g = {"CH-818": 40, "CH-817": 15}.get(q.key, 75); r_ = (hi[1]-lo[1])/2-.006; q.lo = q.hi = at((lo[0]+hi[0])/2, r_, g)
    on = lambda pages, more=(): {p.pn for p in P if p.page in pages} | set(more)
    stack("turn-apart.jpg", [(on(A, web), "Turning joint 1: the ball ring, the turning plate and the stops", (52, 14), (1536, 980), 1, True, (), .66), (on(B), "Turning joint 2: the gears, seen from the chest's side", (-52, 14), (1536, 900), 1, True, (), .70),
        (on({"tongue", "close"}, web | {"D-201"} | {"CH-816"}), "Turning joint 3: the tongue closes it", (-46, 16), (1536, 900), .42, True, (), .62)])
    shut = {p.pn for p in P}; stack("turn-together.jpg", [(shut-on({"tongue", "close"}, {"D-201"}), "Open: motor in, turned by hand", (-24, 12), (900, 860), 0, False, solid(("CH-486-B", "CH-486-A", "CH-486-C", "CH-489-B")), .78), (shut, "Shut and locked, with the hub motor", (38, 18), (900, 860), 0, False, [f for q in hub for f in q.faces()], .78)])
    for q, lo, hi in keep: q.lo, q.hi = lo, hi
if __name__ == "__main__":
    if "draw" in sys.argv: pictures(); sys.argv.remove("draw")
    if "more" in sys.argv: sys.exit(bool(more()))
    kit.main(SUB)
