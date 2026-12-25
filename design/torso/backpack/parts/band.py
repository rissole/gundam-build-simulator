"""The clamp band that joins a booster's top to its engine: eight V shoes on a sprung strap, a hinge in front, an over-centre handle behind. See band.md.

Booster axes, drawn shut on the joint (both flanges, A 0.165 to 0.215, touch at A 0.190). `Band(g)` works out where everything is when the band stands open by g metres.
"""
import copy, math, os, sys, tempfile
import kit
from kit import Page, Piece, Placed, Shape, bar, box, prism, rod, turned
from thrust import OCT, plate

O, UP, MID = (0, 0, 0), (0, 0, 1), .190
def screw(p, d, n, dia, m=10): return [rod(p, d, n, dia/2, m=m), rod(p, tuple(-a for a in d), dia, dia*.78, m=12)]
def post(x, y, a0, a1, r, r0=0, m=16): return rod((x, y, a0), UP, a1-a0, r, r0, m=m)
def rad(a): return math.radians(a)
def over(d): return turned((0, 0, MID), (0, 1, 0), d)                # turned over about the fore-and-aft line through the joint: right half to left half

# --- where things are ------------------------------------------------------------------------------------------------
TAN, C22 = math.tan(rad(15)), math.cos(rad(22.5))
OPEN = .022                                                     # how far the open band stands off
D, TH, R = .0235, .0025, .120                                   # strap: its middle outside the flange's edge, thickness (two leaves), bend over a shoe
REACH = .020                                                    # how far the jaws grip over the flanges
TALL = (.166, .214)                                             # strap, bottom and top
CORNERS = [((.43, .41), 67.5), ((.69, .15), 22.5), ((.69, -.27), -22.5), ((.43, -.53), -67.5)]   # right half: corner of the flanges, and where it points
EYE0, EYE1 = (0, .41+D), (.330, -.576)                          # the strap's front and rear eyes
ROW = EYE1[1]                                                   # the line of pull: both rear eyes, pivot and hook lie on it
PIV, E, PAST = (.100, ROW), .097, 5                             # handle's pivot, crank length, degrees past the middle
HOOK = (.210, ROW)                                              # where the spring cup's two pegs sit
TURN = 155                                                      # how far the handle swings
CRANK = (PIV[0]-E*math.cos(rad(PAST)), ROW+E*math.sin(rad(PAST)))
def arc_k(k, g): (x, y), b = CORNERS[k]; m = (D+g)/C22-R/C22; return (x+m*math.cos(rad(b)), y+m*math.sin(rad(b)))   # middle of the strap's bend over shoe k
def path(g=0, eye=EYE1):
    """The right half strap's middle line from eye to eye, the band standing open by g."""
    pts = [(EYE0[0], EYE0[1]+g)]
    for k in range(4):
        c = arc_k(k, g); a0, a1 = 90-45*k, 45-45*k
        if k == 3:                                               # leaves the last shoe straight for the eye
            lo, hi = -90., -45.
            for _ in range(50):
                a = (lo+hi)/2; d = (eye[0]-c[0])*math.cos(rad(a))+(eye[1]-c[1])*math.sin(rad(a))-R; lo, hi = (a, hi) if d > 0 else (lo, a)
            a1 = (lo+hi)/2
        pts += [(c[0]+R*math.cos(rad(a0+(a1-a0)*i/8)), c[1]+R*math.sin(rad(a0+(a1-a0)*i/8))) for i in range(9)]
    return pts+[eye]
def long(p): return sum(math.dist(a, b) for a, b in zip(p, p[1:]))
LENGTH = long(path())
def rear_eye(g):
    """The strap can't stretch: standing open, its rear eye is drawn round towards the corner."""
    lo, hi = EYE1[0]-.01, EYE1[0]+.095
    for _ in range(50): m = (lo+hi)/2; lo, hi = (m, hi) if long(path(g, (m, ROW-g))) > LENGTH else (lo, m)
    return ((lo+hi)/2, ROW-g)
def ribbon(pts, th, z0, z1):
    """A thin upright strip along a line of points."""
    def depth(p):
        d = 9
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            u, v = x1-x0, y1-y0; t = min(1, max(0, ((p[0]-x0)*u+(p[1]-y0)*v)/(u*u+v*v))); d = min(d, (p[0]-x0-t*u)**2+(p[1]-y0-t*v)**2)
        return min(th/2-math.sqrt(d), p[2]-z0, z1-p[2])
    N = []
    for i in range(len(pts)):
        a, b = pts[max(0, i-1)], pts[min(len(pts)-1, i+1)]; n = math.dist(a, b); N.append((-(b[1]-a[1])/n*th/2, (b[0]-a[0])/n*th/2))
    at = lambda i, s, z: (pts[i][0]+s*N[i][0], pts[i][1]+s*N[i][1], z); fs = []
    for i in range(len(pts)-1):
        fs += [("soft", [at(i, s, z0), at(i+1, s, z0), at(i+1, s, z1), at(i, s, z1)]) for s in (1, -1)]+[("soft", [at(i, 1, z), at(i+1, 1, z), at(i+1, -1, z), at(i, -1, z)]) for z in (z0, z1)]+[[at(i, 1, z), at(i+1, 1, z)] for z in (z0, z1)]
    fs += [[at(i, 1, z0), at(i, -1, z0), at(i, -1, z1), at(i, 1, z1)] for i in (0, len(pts)-1)]
    return kit._hull([v for f in fs for v in (f[1] if f[0] == "soft" else f)], depth, fs)
KN = [(TALL[0]+.012*i+.0003, TALL[0]+.012*(i+1)-.0003) for i in range(4)]        # four knuckles in every eye: two are the strap's, two its partner's
def knuckles(eye, to, which):
    return [s for i in which for s in (post(*eye, *KN[i], .0145, .0084, m=20), bar((*eye, sum(KN[i])/2), (*to, sum(KN[i])/2), TH*1.6, KN[i][1]-KN[i][0], up=UP))]
def strap(g=0):
    pts = path(g, rear_eye(g) if g else EYE1)
    def short(a, b): n = math.dist(a, b); return tuple(p+(q-p)*.0165/n for p, q in zip(a, b))
    a, b = short(pts[0], pts[1]), short(pts[-1], pts[-2]); return [ribbon([a, *pts[1:-1], b], TH, *TALL), *knuckles(pts[0], a, (0, 2)), *knuckles(pts[-1], b, (0, 2))], [post(*e, .15, .23, .0084) for e in (pts[0], pts[-1])]

# --- a shoe, its corner of the flanges at zero, pointing along +x ------------------------------------------------------
def leg(sec, s, n=.050):
    """One half of a bent bar: outline sec as (distance out from the flange's edge, height), from the bend to its end n along the edge. s: 1 or -1, which side."""
    t = rad(22.5); N, T = (math.cos(t), s*math.sin(t)), (-math.sin(t), s*math.cos(t)); area = sum(a[0]*b[1]-b[0]*a[1] for a, b in zip(sec, sec[1:]+sec[:1])); sec = sec if area > 0 else sec[::-1]
    E = [(-(b[1]-a[1])/math.dist(a, b), (b[0]-a[0])/math.dist(a, b), a) for a, b in zip(sec, sec[1:]+sec[:1])]
    def depth(p): u, v = p[0]*N[0]+p[1]*N[1], p[0]*T[0]+p[1]*T[1]; return min(min(i*(u-a[0])+j*(p[2]-a[1]) for i, j, a in E), n-v, s*p[1]+.0002)
    put = lambda u, v, a: (u*N[0]+v*T[0], u*N[1]+v*T[1], a); A = [put(u, -u*math.tan(t), a) for u, a in sec]; B = [put(u, n, a) for u, a in sec]; m = len(sec)
    return kit._hull(A+B, depth, [B]+[[A[i], A[(i+1) % m], B[(i+1) % m], B[i]] for i in range(m)])
TIP = MID+.025-.040*TAN                                         # height of the sloping face right at the edge
jaw = [(-REACH, TIP+REACH*TAN+.0002), (-REACH, .2240), (-.006, .2285), (.0020, .2285), (.0020, TIP-.0020*TAN+.0002)]
under = [(u, 2*MID-a) for u, a in jaw]
web = [(.0014, .1515), (.0014, .2285), (.0222, .2285), (.0222, .1515)]
BACK = (D/C22-R/C22, 0)                                         # middle of its rounded back
def channel():
    return Shape((-.05, -.1, .1655), (.05, .1, .2145), lambda p: min(math.hypot(p[0]-BACK[0], p[1]-BACK[1])-(R-TH/2-.0003), p[2]-.1655, .2145-p[2]), [])
APEX = BACK[0]+R; PINX = APEX+TH/2+.0084                    # 4 mm behind the strap: standing open, the strap leaves the last shoe early and needs that room
shoe = [leg(x, s) for x in (jaw, under, web) for s in (1, -1)]+[box(.004, PINX+.0095, -.016, .016, *z) for z in ((.1515, .1652), (.2148, .2285))]
def at_corners(piece, g=0):
    piece.placed = []
    for (x, y), b in CORNERS:
        for a, px in ((b, x), (180-b, -x)): m = g/C22; piece.placed.append(Placed(piece, (px+m*math.cos(rad(a)), y+m*math.sin(rad(a)), 0), turned(O, UP, a)[0]))
    return piece

# --- link, brackets, handle --------------------------------------------------------------------------------------------
u = kit._unit((HOOK[0]-CRANK[0], HOOK[1]-CRANK[1], 0)); LT = math.dist(CRANK, HOOK)   # along the rod, from crank pin to pegs
def on(t, up=0): return (CRANK[0]+t*u[0], CRANK[1]+t*u[1], MID+up)
def tube(t0, t1, r, r0=0, m=32): return rod(on(t0), u, t1-t0, r, r0, m=m)
DISCS, DT = 10, .0033; T0 = LT-.0670                          # the springs start here, against the cup's end wall
def cup_springs(piece):
    """Ten dished washers, each turned the other way from its neighbour."""
    piece.placed = [Placed(piece, tuple(c*DT*i for c in u)) for i in range(DISCS)]
    for i in range(1, DISCS, 2): piece.placed[i] = piece.placed[0].moved(turned(on(T0+DT*(i+1)/2), (0, 0, 1), 180))
    return piece
def hull2(P):
    P = sorted(set(P)); H = []
    for S in (P, P[::-1]):
        h = []
        for p in S:
            while len(h) > 1 and (h[-1][0]-h[-2][0])*(p[1]-h[-2][1])-(h[-1][1]-h[-2][1])*(p[0]-h[-2][0]) <= 0: h.pop()
            h.append(p)
        H += h[:-1]
    return H
def ring(c, r, n=12): return [(c[0]+r*math.cos(2*math.pi*i/n), c[1]+r*math.sin(2*math.pi*i/n)) for i in range(n)]
CHEEK = [(.1630, .1750), (.2050, .2170)]; PLATES = [(.1505, .1620), (.2180, .2295)]; HOLD = -.200; RAIL = (-.6240, -.6000)
rail = [prism(hull2(ring(PIV, .0225)+ring(CRANK, .0185)+[(-.070, RAIL[0]), (-.070, RAIL[1])]), "z", *CHEEK[1]), box(-.520, -.068, *RAIL, *CHEEK[1])]
GRIPS = (-.300, -.430)
lbracket = [box(-.308, .122, -.5925, -.5365, *z) for z in PLATES]+[box(-.308, .122, -.5420, -.5365, .155, .225), box(-.308, -.298, -.5925, -.5365, .155, .225), box(-.214, -.186, -.6235, -.5380, .1840, .1960)]
lbracket += [s for i in (1, 3) for z in [(2*MID-KN[i][1], 2*MID-KN[i][0])] for s in (post(-EYE1[0], ROW, *z, .0145, .0084, m=20), box(-EYE1[0]+.010, -.300, ROW-.006, ROW+.006, *z))]
rbracket = [box(.180, .312, -.5665, -.5365, *z) for z in ((.1505, .1568), (.2232, .2295))]
rbracket += [box(x0, x1, -.6000, -.5660, *z) for x0, x1 in ((.180, HOOK[0]-.0086), (HOOK[0]+.0086, .312)) for z in ((.1505, .1568), (.2232, .2295))]+[box(.190, .312, -.5405, -.5365, .152, .228), box(.302, .312, -.5925, -.5365, .152, .228)]
rbracket += [s for i in (1, 3) for s in (post(*EYE1, *KN[i], .0145, .0084, m=20), box(.304, EYE1[0]-.010, ROW-.006, ROW+.006, *KN[i]))]

# --- keepers: a sprung pad behind the strap, on an arm screwed to the engine ---------------------------------------------
KX, KS, KA, FACE = .330, .300, .120, (.3602, -.4802)            # the pad's middle in front, the screw, the height of both; front and rear faces of the frame
KR = 2*KS-KX                                                    # behind, the arm is turned over: the pad sits on the other side of its screw, where cradle and claw pass, shut and open
PADQ = .4317                                                    # the pad's outer face as it is written
def keepers(arm, pad, spring, scr, g=0):
    half, flip = turned(O, UP, 180), turned((0, 0, KA), (0, 1, 0), 180); turnover = turned((KS, 0, KA), (0, 1, 0), 180); padover = turned((KX, 0, KA), (0, 1, 0), 180)
    def put(p, *T):
        q = Placed(p, O)
        for t in T: q = q.moved(t)
        return q
    dy = FACE[1]+FACE[0]; f, r = EYE0[1]+g-TH/2-.0004-PADQ, -.5365-g+.0004+PADQ       # in front the pad pushes the strap, behind it pushes cradle and claw
    for p in (arm, scr): p.placed = [put(p), put(p, flip), put(p, turnover, half, (0, dy, 0)), put(p, turnover, flip, half, (0, dy, 0))]
    pad.placed = [put(pad, (0, f, 0)), put(pad, (-2*KX, f, 0)), put(pad, padover, (KR-KX, 0, 0), half, (0, r, 0)), put(pad, padover, (-KR-KX, 0, 0), half, (0, r, 0))]
    spring.placed = [put(spring), put(spring, (-2*KX, 0, 0)), put(spring, (KR-KX, 0, 0), half, (0, dy, 0)), put(spring, (-KR-KX, 0, 0), half, (0, dy, 0))]

pages = [
    Page("d1", "Eight shoes", "mallet", "bench", "Pin all eight shoes to the straps first.", "Eight equal shoes with a V-shaped mouth, four on each springy strap. They still slide along it a little.", waits=[]),
    Page("d2", "Spring link", "stack and wind", "bench", "Wind both nuts onto the pull rod first.", "Ten dished washers, back to back, in a cup: together a spring that needs a tonne. Two nuts lock against each other at the painted line.", waits=[], extra=12),
    Page("d3", "Three hinges", "push through and bend", "bench", "Fit all three hinge pins first.", "The two halves hang together and open like a book. One end has claws, the other a cradle for the handle.", waits=["d1", "d2"], extra=8),
    Page("d4", "Handle", "line up and screw", "bench", "Screw in both pivot screws first.", "Two rails, two yellow grips side by side: one for each hand. The rod hangs from a pin just beside the pivot.", extra=6),
    Page("d5", "Snap it shut", "swing with both hands", "bench", "Snap the empty band shut on the bench first.", "Hook the cup in the claws and swing the handle over: it goes slack, tight, and past the middle it stays by itself. The red pin locks it.", extra=20),
    Page("d6", "Keepers", "torque wrench", "engine", "Screw all four keepers to the engine first.", "Four small arms with sprung pads. Push one: it comes back.", waits=[]),
    Page("d7", "Round the engine", "carry", "engine", "Lay the band round the engine first.", "Let go of the handle and the band springs open. Lower it over the engine's edge: it lies on four pads and stands off all round, waiting for the top.", waits=["d6", "d5"], kind="move", extra=40),
]
sa, sc = strap()
STRAP = Piece("BP-301", "Strap half", "d1", sa, "Pulls four shoes inward; two thin leaves of spring steel, so it can wrap round them and springs open again", "An eye at each end, with a pin through it", "Lies in the shoes' backs", cut=sc, way=[(.15, 0, 0)], carry="two-hand", mat="steel", made="spring steel, two leaves", apart=(.10, 0, 0))
STRAP.placed = [Placed(STRAP, O), Placed(STRAP, O).moved(over(180))]
SHOE = at_corners(Piece("BP-302", "Shoe", "d1", shoe, "Its sloping jaws grip the edges of both flanges: pushed inward, they squeeze the flanges together", "Hangs on the strap by a dowel behind it, free to slide a little", "Held in the hand, the strap in its back", cut=[channel(), post(PINX, 0, .1590, .24, .0040)], way=[(-.09, 0, 0)], mat="dark", made="bronze-faced steel", apart=(-.17, 0, 0)))
SHOEPIN = at_corners(Piece("D-08060", "Dowel 8×60", "d1", [post(PINX, 0, .1595, .2195, .0040, m=12)], "Keeps the strap in the shoe", "Driven through both ears of the shoe, behind the strap", "Tight in the ears", way=[(0, 0, .10)], tool="mallet", mat="brass", made="hardened steel", carry="pocket", apart=(-.10, 0, .20)))
off = (0, -.34, 0)
pieces = [
    STRAP, SHOE, SHOEPIN,
    # d2 link
    Piece("BP-306", "Pull rod", "d2", [rod(on(0, -.0130), UP, .026, .0185, .0101, m=24), tube(.0165, LT+.0095, .0118)], "Pulls the two halves of the band together", "Crank pin at one end, two nuts at the other", "Lies on the bench", way=[(0, -.2, 0)], mat="steel", made="hardened steel", apart=off),
    Piece("BP-307", "Spring cup", "d2", [tube(T0-.0080, T0, .0318, .0124), tube(T0, LT+.0110, .0318, .0288), *[rod(on(LT, s*.0300), (0, 0, s), .0092, .0080, m=16) for s in (1, -1)]], "Holds the springs; its two pegs hook into the claws", "Its pegs in the claws, once the band is shut", "Slides on the rod", way=[tuple(.086*c for c in u)], mat="ochre", made="steel", apart=(.12, -.34, 0)),
    cup_springs(Piece("BP-308", "Cup spring", "d2", [tube(T0, T0+.0030, .0205, .0143, 24), tube(T0+.0003, T0+.0033, .0280, .0200, 24)], "Ten together give the pull: 11.5 kN, squeezed 10 mm", "Squeezed between cup and nuts", "Slides on the rod, in at the cup's open end", mat="yellow", made="spring steel", carry="pocket", apart=(.24, -.34, 0))),
    Piece("W-24", "Washer M24", "d2", [tube(T0+.0330, T0+.0370, .0220, .0122, 24)], "Spreads the nut's push over the springs", "Under the nut", "On the rod", way=[tuple(.072*c for c in u)], mat="steel", carry="pocket", apart=(.30, -.34, 0)),
    Piece("N-24", "Nut M24", "d2", [rod(on(T0+.0370), u, .0190, .0207, .0117, m=6)], "Sets how hard the band pulls; the second one locks the first", "Thread M24 on the rod", "Its thread", at=[O, tuple(.0190*c for c in u)], way=[tuple(.072*c for c in u)], tool="torque wrench", mat="yellow", carry="pocket", apart=(.36, -.34, 0)),
    # d3 brackets
    Piece("BP-303", "Handle cradle", "d3", lbracket, "Carries the handle's pivot on one end of the band; its tongue takes the safety pin", "A hinge pin through strap and cradle", "Its knuckles between the strap's", cut=[post(PIV[0], ROW, .14, .24, .0120, m=20), post(*CRANK, .14, .24, .0108), post(HOLD, -.612, .17, .21, .0053), post(-EYE1[0], ROW, .15, .23, .0084)], way=[(0, .16, 0)], mat="frame", made="forged steel", apart=(-.02, -.16, 0)),
    Piece("BP-304", "Claw", "d3", rbracket, "The cup's pegs hook into its two claws", "A hinge pin through strap and claw", "Its knuckles between the strap's", cut=[post(*EYE1, .15, .23, .0084), box(.3080, .32, -.5545, -.53, .14, .24)], way=[(0, .16, 0)], mat="frame", made="forged steel", apart=(.14, -.10, 0)),
    Piece("BP-305", "Hinge pin", "d3", [post(*EYE0, .1530, .2235, .0080), post(*EYE0, .2235, .2290, .0125)], "Turns, and carries the whole pull", "Runs through four knuckles; a split pin keeps it in", "Its fit in the knuckles", cut=[rod((-.02, EYE0[1], .1570), (1, 0, 0), .04, .0018, m=8)], at=[O, (EYE1[0], ROW-EYE0[1], 0), (-EYE1[0], ROW-EYE0[1], 0)], way=[(0, 0, .15)], mat="steel", made="hardened steel", carry="pocket", apart=(0, 0, .20)),
    Piece("P-03025", "Split pin 3×25", "d3", [rod((-.0125, EYE0[1], .1570), (1, 0, 0), .025, .0015, m=8)], "Keeps a hinge pin in", "Its legs bent apart", "Its fit in the hole", at=[O, (EYE1[0], ROW-EYE0[1], 0)], way=[(.045, 0, 0)], mat="steel", made="soft steel", carry="pocket", apart=(.06, 0, -.06)),
    Piece("P-03025@cradle", "Split pin 3×25", "d3", [rod((-.0125, EYE0[1], .1570), (1, 0, 0), .025, .0015, m=8)], "Keeps a hinge pin in", "Its legs bent apart", "Its fit in the hole", at=[(-EYE1[0], ROW-EYE0[1], 0)], way=[(-.045, 0, 0)], mat="steel", made="soft steel", carry="pocket", apart=(.06, 0, -.06)),
    # d4 handle
    Piece("BP-309", "Handle rail", "d4", rail, "Half of the lever: 0.10 m on the short side, 0.6 on the long one", "Pivot screw at one end, two grips between the rails", "Laid in the cradle's slot", cut=[post(*PIV, .15, .23, .0101), post(*CRANK, .15, .23, .0100), post(HOLD, -.612, .15, .23, .0053)]+[post(x, -.612, .15, .23, .0044) for x in GRIPS], at=[O, (0, 0, CHEEK[0][0]-CHEEK[1][0])], way=[(0, -.16, 0)], mat="dark", made="steel", apart=(-.06, -.52, 0)),
    Piece("D-20055", "Dowel 20×55", "d4", [post(*CRANK, .1626, .2174, .0100, m=20)], "The rod pulls on this: the crank pin", "Driven through both rails and the rod's eye", "Tight in the rails", way=[(0, 0, .12)], tool="mallet", mat="brass", made="hardened steel", carry="pocket", apart=(-.03, -.43, .20)),
    Piece("BP-310", "Pivot screw", "d4", [post(*PIV, .2050, .2178, .0100, m=20), post(*PIV, .2178, .2292, .0119, m=20)], "The handle turns on its smooth nose, and the middle stays free for the rod", "Threads in the cradle", "Its thread", around=(2, (PIV[0], ROW, MID), (1, 0, 0)), way=[(0, 0, .10)], tool="torque wrench", mat="yellow", made="hardened steel", carry="pocket", apart=(.02, -.30, .20)),
    Piece("BP-311", "Grip", "d4", [box(GRIPS[0]-.056, GRIPS[0]+.056, -.6250, -.5995, .1752, .2048), box(GRIPS[0]-.056, GRIPS[0]+.056, -.6480, -.6245, .1600, .2200)], "One for each hand, side by side", "A screw from each rail", "Fits between the rails", at=[O, (GRIPS[1]-GRIPS[0], 0, 0)], cut=[post(GRIPS[0], -.612, .15, .23, .0042)], way=[(0, -.12, 0)], mat="yellow", made="rubber on steel", carry="pocket", apart=(-.06, -.66, 0)),
    Piece("H-08025@grip", "Screw M8×25", "d4", [post(GRIPS[0], -.612, .1920, .2170, .0040, m=10), post(GRIPS[0], -.612, .2170, .2250, .0062, m=12)], "Holds a grip", "Threads in the grip", "Its thread", at=[O, (GRIPS[1]-GRIPS[0], 0, 0)], around=(2, (0, -.612, MID), (1, 0, 0)), way=[(0, 0, .08)], tool="torque wrench", mat="yellow", carry="pocket", apart=(-.06, -.52, .16)),
    # d5 safety pin
    Piece("BP-312", "Safety pin", "d5", [post(HOLD, -.612, .1600, .2175, .0050, m=12), post(HOLD, -.612, .2175, .2215, .0100, m=16), *[bar(a, b, .004, .004) for a, b in (((HOLD-.018, -.612, .2235), (HOLD-.018, -.642, .2235)), ((HOLD-.018, -.642, .2235), (HOLD+.018, -.642, .2235)), ((HOLD+.018, -.642, .2235), (HOLD+.018, -.612, .2235)), ((HOLD+.018, -.612, .2235), (HOLD-.018, -.612, .2235)))]],
          "The handle can't open while it is in, and it only goes in when the handle is right over", "Through both rails and the cradle's tongue", "A sprung ball in its tip", way=[(0, 0, .10)], mat="red", made="steel", carry="pocket", apart=(-.14, -.40, .22)),
    # d6 keepers
    Piece("BP-313", "Keeper arm", "d6", [box(.2870, .3440, FACE[0], .3720, KA-.0150, KA+.0150), rod((KX, .3720, KA), (0, 1, 0), .0372, .0098, .0072)], "Guides the pad", "One screw into the engine's frame", "Held in the hand", cut=[rod((KX, .30, KA), (0, 1, 0), .10, .0072), rod((KS, .30, KA), (0, 1, 0), .10, .0044)], way=[(0, .15, 0)], mat="frame", carry="pocket", apart=(0, .16, -.22)),
    Piece("H-08025@keeper", "Screw M8×25", "d6", screw((KS, .3720, KA), (0, -1, 0), .025, .008), "Holds a keeper", "Threads in the engine's frame", "Its thread", way=[(0, .12, 0)], tool="torque wrench", mat="yellow", carry="pocket", apart=(0, .24, -.22)),
    Piece("BP-314", "Keeper spring", "d6", [rod((KX, .3720, KA), (0, 1, 0), .0555, .0135, .0108, m=16)], "Pushes the band outward, clear of the flanges", "Clips onto arm and pad", "Sits round the arm's guide", way=[(0, .10, 0)], mat="yellow", made="spring steel", carry="pocket", apart=(0, .24, -.22)),
    Piece("BP-315", "Keeper pad", "d6", [rod((KX, .3762, KA), (0, 1, 0), .0518, .0070), box(KX-.0145, KX+.0145, .4277, PADQ, KA-.0550, KA+.0800), box(KX-.0145, KX+.0145, PADQ-.0005, .4445, KA+.0395, KA+.0455), box(KX-.0145, KX+.0145, PADQ-.0005, .4445, KA-.0302, KA-.0242)], "Pushes the band out and carries it on a shelf. Its two ends differ: long end up in front, short end up behind", "Its rod in the arm, the spring clipped to it", "Its rod in the guide", mat="ochre", made="steel", carry="pocket", apart=(0, .32, -.22)),
]
SHAPE = {p.pn: p for p in pieces}
keepers(SHAPE["BP-313"], SHAPE["BP-315"], SHAPE["BP-314"], SHAPE["H-08025@keeper"])
fits = [("BP-314", "BP-315", "one spring in front and behind: behind, the pad stands closer and squeezes it 15 mm more")]
SUB = kit.Sub("band", "Clamp band: eight shoes, sprung strap, over-centre handle, keepers", (301, 319), (-.73, .73, -.66, .45, .035, .230), pages, pieces, fits=fits, view=(205, 32), units=2)

# --- extra checks ----------------------------------------------------------------------------------------------------
class Thing:
    def __new__(cls, name, add, cut=()): return Piece("BP-319", name, "", add, "x", "x", "x", cut=cut).placed[0]
LEFTS = {"BP-303", "BP-309", "BP-310", "BP-311", "BP-312", "H-08025@grip", "D-20055"}; LINK = ["BP-306", "BP-307", "BP-308", "W-24", "N-24"]; HANDLE = ["BP-309", "BP-311", "H-08025@grip", "D-20055"]
def top_flange():
    """The top's joint flange: the engine's, the other way up."""
    return Thing("the top's flange", [upside(plate(OCT, .270, .165, .190, .040))])
def upside(s):
    f = lambda v: (v[0], v[1], 2*MID-v[2]); fs = [("soft", [f(v) for v in x[1]]) if x[0] == "soft" else [f(v) for v in x] for x in s.faces]
    return kit._hull([v for x in fs for v in (x[1] if x[0] == "soft" else x)], lambda p: s.depth(f(p)), fs)
def spread_open(g):
    """The whole band standing open by g, its handle thrown and the cup unhooked."""
    e = rear_eye(g); dx = e[0]-EYE1[0]; out = []
    a, c = strap(g); half = Thing("strap half", a, c); half.piece.mat = "steel"; out += [half, half.moved(over(180))]
    for p in (SHOE, SHOEPIN): q = at_corners(copy.copy(p), g); out += q.placed
    for q in (q for p in pieces if p.page in ("d2", "d3", "d4") for q in p.placed):
        if q.key in LINK or q.key == "BP-312": continue
        if q.key in HANDLE: q = q.moved(turned((*PIV, 0), UP, TURN))
        front = q.key in ("BP-305", "P-03025") and q.hi[1] > 0; right = q.key == "BP-304" or q.key in ("BP-305", "P-03025") and q.lo[0] > .2
        out.append(q.moved((0, g, 0) if front else (dx if right else -dx, -g, 0)))
    ks = [copy.copy(SHAPE[n]) for n in ("BP-313", "BP-315", "BP-314", "H-08025@keeper")]; keepers(*ks, g); return out+[q for p in ks for q in p.placed if p.pn != "BP-314"], dx
def clash(A, B, what):
    bad = {}
    for a in A:
        for b in B:
            if a is b: continue
            v = kit.meet(a, b, budget=600)
            if v: k = (what, a.piece.name, b.piece.name); bad[k] = max(v, bad.get(k, 0))
    return [f"{w}: {a} meets {b} by {v*1000:.1f} mm" for (w, a, b), v in bad.items()]
def checks():
    import thrust as TH_
    bad = []; every = [q for p in pieces for q in p.placed]; engine = [q for p in TH_.pieces for q in p.placed if q.hi[2] > .08]
    top = top_flange(); body = Thing("the top's body", [box(-.64, .64, -.48, .36, .215, .26)]); cheeks = [Thing("the arm's cheek", [box(*sorted((s*.76, s*.90)), -.20, .60, -.30, .26)]) for s in (1, -1)]
    bad += clash(every, engine+[top]+cheeks, "shut")
    shoes = SHOE.placed; flange = TH_.one("BP-201").placed[0]
    if not all(kit.meet(top.moved((0, 0, .004)), q, budget=3000) for q in shoes): bad.append("a shoe doesn't hold the top's flange down")
    if not all(kit.meet(flange.moved((0, 0, -.004)), q, budget=3000) for q in shoes): bad.append("a shoe doesn't hold the engine's flange up")
    wide, dx = spread_open(OPEN); bad += clash(wide, engine+cheeks, "open")+clash(wide, wide, "open")
    for k in range(16): bad += clash([q for q in wide if not q.piece.pn == "BP-314"], [top.moved((0, 0, .010*k))], "the top coming down past the open band")
    P = max(max(-q.lo[0], q.hi[0]) for q in wide)
    if P > .755: bad.append(f"open, the band is {P:.3f} wide each side")
    # closing it: the shoes come in evenly, the jaws' mouths take both flanges
    for g in (.018, .014, .010, .006, .003):
        s = at_corners(copy.copy(SHOE), g).placed; bad += clash(s, [top, flange], f"closing, {g*1000:.0f} mm to go")
    mouth_ = 2*(TIP+REACH*TAN-MID)-2*(TIP-MID)                                                                    # how much further apart than shut the flanges may be when the jaws first reach them
    # the pads slide into their arms before the band is there; the kit has the band in place already, so their way in is checked here
    pads = SHAPE["BP-315"].placed; rest = [q for n in ("BP-313", "H-08025@keeper") for q in SHAPE[n].placed]
    for k in range(1, 9): bad += clash([q.moved((0, math.copysign(.010*k, q.lo[1]), 0)) for q in pads], rest+engine, "putting in a keeper pad")
    # put on the engine the same way: the open band, held level, comes down over the flange onto its keepers
    held = [q for q in wide if q.piece.page == "d6"]; free_ = [q for q in wide if q.piece.page != "d6"]
    for k in range(1, 13): bad += clash([q.moved((0, 0, .010*k)) for q in free_], engine+held, "lowering the open band onto its keepers")
    # the handle: from shut to thrown, with the rod still hooked; the right half is as far off as the rod lets it
    left = [q for q in every if (q.key == "BP-303" or q.key == "BP-310")]+[STRAP.placed[1]]+[q for q in SHOE.placed+SHOEPIN.placed if q.hi[0] < 0]; mine = [q for p in pieces if p.pn in HANDLE for q in p.placed]; link = [q for p in pieces if p.pn in LINK for q in p.placed]; hook = SHAPE["BP-304"].placed[0]
    free = LT-.0098
    for i in range(1, 31):
        w = TURN*i/30; T = turned((*PIV, 0), UP, w); c = kit._mv(T[0], (*CRANK, 0)); c = (c[0]+T[1][0], c[1]+T[1][1]); n = LT if i < 3 else free
        if abs(c[1]-ROW) >= n: break
        x = c[0]+math.sqrt(n*n-(c[1]-ROW)**2); a = math.degrees(math.atan2(ROW-c[1], x-c[0])-math.atan2(u[1], u[0])); L = turned((*CRANK, 0), UP, a, (c[0]-CRANK[0], c[1]-CRANK[1], 0)); shift = (x-HOOK[0], 0, 0)
        rods = [(q.moved(tuple(-(LT-n)*c for c in u)) if q.key == "BP-307" else q).moved(L) for q in link if q.key != "BP-308"]; swung = [q.moved(T) for q in mine]; bad += clash(swung, left+[TH_.one("BP-201").placed[0], top]+[hook.moved(shift)]+rods[:2], f"handle at {w:.0f} degrees")+clash(rods, left+[hook.moved(shift), TH_.one("BP-201").placed[0], top], f"rod with the handle at {w:.0f} degrees")
    c = turned((*PIV, 0), UP, TURN); c = tuple(a+b for a, b in zip(kit._mv(c[0], (*CRANK, 0)), c[1])); gap = HOOK[0]+2*dx; reach = c[0]+math.sqrt(free**2-(c[1]-ROW)**2)
    if reach < gap: bad.append(f"thrown right back, the cup is {1000*(gap-reach):.0f} mm short of the claws")
    return bad, dict(half=P, draw=2*dx, spare=reach-gap, mouth=mouth_, wide=wide)
def numbers(draw):
    """Hand calculation, printed: forces in the open and shut band."""
    T = 11500.; k = T/.0098; best = max(((T-k*E*(1-math.cos(rad(a))))*E*math.sin(rad(a)), a) for a in range(1, 40)); arm = [math.hypot(PIV[0]-x, .04) for x in GRIPS]; A = sum(arm)/2
    hold = (T-k*E*(1-math.cos(rad(PAST))))*E*math.sin(rad(PAST)); m, a, hgt = 1200., 3*9.81, 1.7; F = m*a; M = F*hgt
    worst = []
    for name, ds in (("sideways", (1.38, 1.38, 1.12, 1.12, .26, .26)), ("fore and aft", (.94, .94, .68, .68, .26, .26))):   # shoes' distances from the edge it would tip over; its own weight, which helps, is left out
        f = M*ds[0]/sum(d*d for d in ds); worst.append((name, f, *(f*math.tan(rad(15)-math.atan(mu))/math.tan(rad(22.5)) for mu in (0, .1))))
    # one shoe: strap pull T gives 2T sin 22.5 inward, shared by two legs; a leg's inward push N squeezes the flanges with N/2/tan(15 + friction angle) on each side
    N = 2*math.sin(rad(22.5))*T/(2*C22); squeeze = [2*N/2/math.tan(rad(15)+math.atan(mu)) for mu in (0, .1)]; area = 2*.00125*.048; leaf = 206e9*.00125/(2*R)/1e6
    print(f"  Handle: {T/1000:.1f} kN in the rod, springs squeezed 9.8 mm; crank {E*1000:.0f} mm, hands {A:.2f} m from the pivot. Hardest at {best[1]} degrees before the middle: {best[0]:.0f} Nm, {best[0]/A:.0f} N, {best[0]/A/2:.0f} N a hand.")
    print(f"  {PAST} degrees past the middle the pull holds the handle shut with {hold:.0f} Nm: {hold/A:.0f} N to open it. The rod draws {draw*1000:.0f} mm in all.")
    print(f"  Strap: {T/area/1e6:.0f} MPa pull and {leaf:.0f} MPa from bending a leaf round a shoe. A shoe squeezes with {squeeze[1]/1000:.1f} kN (friction 0.1) to {squeeze[0]/1000:.1f} kN.")
    for name, f, t, t1 in worst: print(f"  1.2 t at 3 g {name}, 1.7 m above the joint: {F/1000:.0f} kN, {M/1000:.0f} kNm; worst shoe lifts {f/1000:.1f} kN, which needs {t/1000:.1f} kN in the strap with no friction at all, {t1/1000:.1f} kN with 0.1.")
    print(f"  Going round four greased shoes (0.05) the strap loses {100-100*math.exp(-.05*math.pi):.0f}%: {T*math.exp(-.05*math.pi)/1000:.1f} kN at the front hinge. The springs are solid 3 mm further on; the strap itself would hold {area*1500e6/1000:.0f} kN.")
    print(f"  Side push {F/1000:.0f} kN against friction: the shoes' eight squeezes give {8*squeeze[1]*.15/1000:.0f} kN at 0.15; the rest bears on the shoes' webs.")

# --- pictures --------------------------------------------------------------------------------------------------------
def named(group, title, view, where=None):
    ps = []; a, e = map(math.radians, view); d = (math.sin(a)*math.cos(e), math.cos(a)*math.cos(e), math.sin(e)); alone = []
    for p in group:                                              # turned-over pieces of one kind are pulled the same way as the rest, the lower ones downward
        if p.pn not in ("BP-308", "BP-310", "H-08025@grip", "BP-313", "BP-314", "BP-315", "H-08025@keeper"): alone.append(p); continue
        for z in p.placed:
            q = copy.copy(p); q.placed = [z]; x, y, h = p.apart; k = p.page == "d6"
            q.apart = kit._mv(z.back, (0, y if z.lo[1]+z.hi[1] > 0 else -y, h) if k else (x, y, h if p.pn == "BP-308" or z.rot[2][2] > 0 else -h)); alone.append(q)
    for p in alone:
        q = copy.copy(p); q.placed = [copy.copy(z) for z in p.placed]; ps.append(q)
        for z in q.placed:
            z.piece = q; mids = [[sum(v[i] for v in f[0])/len(f[0]) for i in range(3)] for f in z.faces() if len(f[0]) > 2]; z.lo = z.hi = tuple(max(mids, key=lambda m: kit._dot(m, d)))
    return kit.Sub("band", title, SUB.numbers, SUB.room, pages, ps, view=view)
def pictures(wide=None):
    from PIL import Image
    S = os.environ.get("SCRATCH") or tempfile.mkdtemp()
    def one(name, i, sub, view, fit, w, h, names): kit.draw(sub, f"{S}/{name}{i}.jpg", int(names), view=view, size=(w, h), names=names, fit=fit); return Image.open(f"{S}/{name}{i}.jpg")
    v = (200, 36)
    if "together" not in sys.argv:
        ims = [one("band-apart", 0, named([p for p in pieces if p.page in ("d1", "d6")]+[SHAPE["BP-305"], SHAPE["P-03025"]], "Shoes, straps, hinge and keepers", v), v, .66, 1500, 1000, True), one("band-apart", 1, named([p for p in pieces if p.page in ("d2", "d3", "d4", "d5") and p.pn not in ("BP-305", "P-03025")], "Spring link and handle", (188, 34)), (188, 34), .66, 1500, 900, True)]
        im = Image.new("RGB", (1500, 1900), kit.PAPER); im.paste(ims[0], (0, 0)); im.paste(ims[1], (0, 1000)); im.save(os.path.join(kit.HERE, "band-apart.jpg"), quality=86)
    if "apart" not in sys.argv:
        wide = wide or spread_open(OPEN)[0]
        def plain(qs, extra, title):
            ps = {}
            for q in qs: r = ps.setdefault(id(q.piece), copy.copy(q.piece)); r.placed = [z for z in r.placed if getattr(z, "mine", 0)]+[mark(q, r)]
            return kit.Sub("band", title, SUB.numbers, SUB.room, pages, list(ps.values())+extra)
        def mark(q, r): q = copy.copy(q); q.piece = r; q.mine = 1; return q
        eng = Piece("BP-319", "x", "d1", [plate(OCT, .270, .165, .190, .040), box(-.60, .60, -.46, .34, .02, .165)], "x", "x", "x", mat="ghost"); tp = Piece("BP-319", "x", "d1", [upside(plate(OCT, .270, .165, .190, .040))], "x", "x", "x", mat="ghost")
        ims = [one("band-together", 0, plain([q for p in pieces for q in p.placed], [eng, tp], "Shut on both flanges, from behind"), v, .90, 1200, 900, False), one("band-together", 1, plain(wide, [eng], "Open on its four keepers, before the top comes down"), v, .90, 1200, 900, False)]
        im = Image.new("RGB", (2400, 900), kit.PAPER); [im.paste(x, (1200*i, 0)) for i, x in enumerate(ims)]; im.save(os.path.join(kit.HERE, "band-together.jpg"), quality=86)

if __name__ == "__main__":
    if "pictures" in sys.argv: pictures(); sys.exit()
    bad, n = checks(); print("\n".join("  FAIL "+b for b in bad) if bad else "  Shut: grips both flanges at all eight corners. Open: the top's flange comes straight down past it, clear of the arm. The handle swings from shut to thrown and the cup reaches the claws.")
    print(f"  Open it reaches {n['half']*1000:.0f} mm each side (limit 755), the two rear ends draw {n['draw']*1000:.0f} mm apart, the cup reaches {n['spare']*1000:.0f} mm past the claws; the jaws catch flanges still {n['mouth']*1000:.0f} mm apart.")
    numbers(n["draw"])
    if bad and "quick" not in sys.argv: sys.exit(1)
    if "draw" in sys.argv: pictures(n["wide"]); sys.argv.remove("draw")
    kit.main(SUB)
