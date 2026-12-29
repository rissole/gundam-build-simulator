#!/usr/bin/env python3
"""The head's wiring, at its real place: neck plug and socket, signal box, fan, cables. Page: wiring.md. Run: see kit.py.
HOLES is what the frame must have for it: (part of the frame, place, way out, thread, depth)."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit
from kit import box, prism, rod, ball, bar, hexa, chunk, pipe, Shape, Piece, Page, Sub, turned
X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1); neg = lambda d: tuple(-v for v in d)
go = lambda p, n, d: tuple(a+b*d for a, b in zip(p, n))

NECK, INLET = (-.48, .30, 15.92), (-.252, -.40, 16.25)       # where the two connectors' faces meet
CX, PX, LZ, CLIP = -.48, -.542, 15.448, .018                  # cable: along the baseplate, up the post, its middle over the baseplate, over any clip's foot
FEET = [(s*.24, y) for s in (-1, 1) for y in (-.14, -.46)]
RUN = [((-.48, -.09), 0), ((-.4962, -.27), 1), ((-.5184, -.42), 1)]                # clips on the baseplate: place, 1 where the cable slants
RISE = [15.68, 15.88, 16.08]
_sl = kit._unit((PX+.48, -.58+.16, 0)); _sd = (_sl[1], -_sl[0], 0)                 # the slanting stretch, and the way out to the left of it
if _sd[0] > 0: _sd = neg(_sd)
CLIPAT = [((x, y, 15.43), Z, (_sl if k else neg(Y)), (_sd if k else neg(X))) for (x, y), k in RUN]+[((-.56, -.58, z), X, Z, Y) for z in RISE]      # surface, way out, along the cable, side of the screw
STRAP = [(-.212, -.475, 16.345), (-.56, -.58, 16.345)]
HOLES = [("baseplate", (NECK[0]+s*.030, .17, 15.43), Z, "M10", .018) for s in (1, -1)]
HOLES += [("baseplate" if n == Z else "rear post, left", go(p, b, .026), n, "M6", .010) for p, n, a, b in CLIPAT]
HOLES += [("rear post, left", STRAP[1], X, "M8", .016)]+[("shelf", (x, y, 16.14), Z, "M8", .010) for x, y in FEET]

P, FITS, STATIC = [], [], []
def add(pn, name, page, shapes, job, joint, holds, **k): p = Piece(pn, name, page, shapes, job, joint, holds, **k); P.append(p); return p
def fit(a, b, why, apart=False):
    """A pair the kit is to leave alone; apart: at rest they still have to be clear of each other, which `more` checks."""
    FITS.append((a, b, why)); apart and STATIC.append((a, b))
def frame(o, d, up=Z): s = kit._cross(up, d); return tuple(zip(s, up, d)), o
def on(F, shapes):
    for g in shapes: g.faces = g.faces or [[(0, 0, 0)]]        # a cut given only by its depth
    return kit._put(shapes, F)
def tube(a, b, r, r0=0, r2=None, c=(0, 0), m=24): return rod((*c, a), Z, b-a, r, r0, r2, m=m)
def pol(r, a, t=0): return (r*math.cos(math.radians(a)), r*math.sin(math.radians(a)), t)
FP, FS, FB, FI = frame(NECK, Y), frame(NECK, neg(Y)), frame(INLET, neg(X)), frame(INLET, X)   # neck plug, neck socket, box plug, box inlet: t runs back from the face
ALONG = {id(FP): Y, id(FS): neg(Y), id(FB): neg(X), id(FI): X}
FIVE = [90+72*i for i in range(5)]
def track(r0, r1, t0, t1, a0, a1):
    """A cut in a round wall between two angles: for bayonet tracks."""
    m, h = math.radians((a0+a1)/2), math.radians((a1-a0)/2)
    def depth(p): r = math.hypot(p[0], p[1]); a = (math.atan2(p[1], p[0])-m+math.pi) % (2*math.pi)-math.pi; return min(r-r0, r1-r, p[2]-t0, t1-p[2], (h-abs(a))*r0)
    shape = Shape((-r1, -r1, t0), (r1, r1, t1), depth, [])
    # Open diagrams omit the cutter. Close all six surfaces for the socket.
    n = math.ceil((a1-a0)/5)
    rings = [[pol(r, a0+(a1-a0)*i/n, t) for i in range(n+1)]
             for r,t in ((r0,t0),(r1,t0),(r1,t1),(r0,t1))]
    shape.spec = ("faces", [[a[i],b[i],b[i+1],a[i+1]]
                            for a,b in zip(rings,rings[1:]+rings[:1])
                            for i in range(n)]+[[a[i] for a in rings] for i in (0,n)])
    return shape
HEAD = {6: .005, 8: .0065, 10: .008}
def screw(pn, page, pts, n, l, job, low=False, sink=.05, **k):
    """Cap screws, alike and pointing the same way, heads on the faces at pts."""
    d = int(pn[2:4]); r, h = HEAD[d], {8: .0044, 6: .0033}[d] if low else d/1000; p0 = pts[0]
    add(pn, f"Cap screw M{d} x {l}"+(", low head" if low else ""), page, [rod(p0, n, h, r, m=14), rod(go(p0, n, .0003), neg(n), l/1000, d/2000, m=10)], job, "Thread", "Its thread", way=[go((0, 0, 0), n, sink)], at=[tuple(a-b for a, b in zip(p, p0)) for p in pts], carry="pocket", tool="hex key", mat="steel", **k)

# ---- the shared connector: five contacts in a rubber insert, a spring ring, a clamp and a nut on the cable ----------------
CORE = .012
def cores(F, t0):
    """The last 6 cm of a cable: five cores fan out from its jacket to the five contacts."""
    out = []
    for a in FIVE: out += pipe([pol(.030, a, t0), pol(.030, a, .031), pol(.0075, a, .050), pol(.0075, a, .057)], .003, m=8)
    return on(F, out)
def contact5(pn, name, F, page, sprung, apart, **k):
    S = [tube(.007, .034, .005, m=12)] if sprung else [tube(-.007, .014, .006, m=12), tube(.014, .017, .005, m=12), tube(.017, .028, .006, m=12)]
    R, o = F; c = pol(.030, 90); sh = on(F, [rod((c[0], c[1], s.lo[2]), Z, s.hi[2]-s.lo[2], (s.hi[0]-s.lo[0])/2, m=12) for s in S]); d = ALONG[id(F)]
    add(pn, name, page, sh, "Presses on a pin, so a little dirt or play doesn't break the line" if sprung else "Carries one of the five lines: two for power, two for the picture, one to earth", "Pressed onto its core; snaps behind a lip in the insert", "Its core", way=[go((0, 0, 0), d, -.05)],
        cut=on(F, [rod(pol(.030, 90, .027 if sprung else .019), Z, .02, .003, m=10)]), around=(5, o, d), mat="copper", made="copper, silvered"+(", with a spring inside" if sprung else ""), carry="pocket", tool="cable pliers", ready="A sprung contact: button, spring and sleeve are riveted shut" if sprung else "", apart=apart, **k)
def insert(pn, F, page, male, apart, **k):
    key = [bar((0, .0125, -.007), (0, .0125, .004), .014, .005, Y)]; d = ALONG[id(F)]
    S = [tube(0, .0056, .0373), tube(.0056, .028, .0384)]+(key if male else [])
    C = [c for a in FIVE for c in ([rod(pol(.030, a, -.001), Z, .015, .006, m=12), rod(pol(.030, a, .013), Z, .02, .0052, m=12), rod(pol(.030, a, .017), Z, .02, .006, m=12)] if male else [rod(pol(.030, a, -.001), Z, .009, .0065, m=12), rod(pol(.030, a, .001), Z, .04, .0051, m=12)])]
    if not male: C += [bar((0, .0125, -.001), (0, .0125, .008), .015, .006, Y)]
    add(pn, "Five-pin insert" if male else "Five-hole insert", page, on(F, S), "Holds the five contacts apart; "+("its flat key lets it in one way only" if male else "its slot takes the plug's key"), "A shoulder in the shell, a spring ring in front of it", "A snug fit", way=[go((0, 0, 0), d, -.06)], cut=on(F, C), mat="rubber", made="hard rubber", carry="pocket", apart=apart, **k)
def ring75(sfx, F, page, apart, **k): add("R-75"+sfx, "Spring ring Ø75", page, on(F, [tube(.0035, .0055, .0394, .0375)]), "Keeps the insert in its shell", "Springs into a groove", "The groove", way=[go((0, 0, 0), ALONG[id(F)], -.05)], mat="steel", made="spring steel", carry="pocket", tool="ring pliers", apart=apart, **k)
RG = tube(.0033, .0057, .0395)                               # its groove
def nut(sfx, F, G, page, apart, **k):
    add("HD-733"+sfx, "Cable nut", page, on(F, [rod((0, 0, G), Z, .024, .030, m=6), tube(G+.024, G+.034, .018)]), "Drives the two clamp halves into a cone, so a pull on the cable never reaches the contacts", "Wound on the shell", "It hangs on the cable", way=[go((0, 0, 0), ALONG[id(F)], .025)], cut=on(F, [tube(G-.001, G+.0182, .026), tube(G, G+.04, .0135)]), mat="dark", made="aluminium, blackened", tool="open wrench", apart=apart, **k)
def halves(sfx, F, G, page, apart, **k):
    R, o = F; d = ALONG[id(F)]; up = kit._mv(R, Y)
    add("HD-734"+sfx, "Clamp half", page, on(F, [tube(G+.002, G+.0180, .0170, 0, .0195)]), "Grips the cable's jacket", "Squeezed in a cone by the cable nut", "Laid round the cable", way=[tuple(.045*b+.05*a for a, b in zip(d, up)), go((0, 0, 0), d, .05)], cut=on(F, [box(-.03, .03, -.03, .0008, G-.01, G+.03), tube(G, G+.03, .012)]), around=(2, o, d), mat="brass", made="brass", carry="pocket", apart=apart, **k)
    fit("HD-734"+sfx, "HD-733"+sfx, "the nut stands back on the cable while the halves go in", True); fit("HD-734"+sfx, LEAD[sfx], "each half goes round the cable from the side", True)
LEAD = {"": "HD-731", "@s": "HD-747", "@b": "HD-747"}
CONE = lambda G: [tube(G-.014, G+.0025, .015), tube(G+.0018, G+.0165, .0172, 0, .0199)]
def way_of(corners, R, step=12):
    """A cable's middle line: straight runs with round bends of radius R. Returns the points and what is left of each straight."""
    out, left, used = [corners[0]], [], 0
    for i in range(1, len(corners)-1):
        a, b, c = corners[i-1:i+2]; u, v = kit._unit([q-p for p, q in zip(a, b)]), kit._unit([q-p for p, q in zip(b, c)]); th = math.acos(max(-1, min(1, kit._dot(u, v)))); t = R*math.tan(th/2); left.append(math.dist(a, b)-used-t); used = t
        n = kit._unit([q*1-p*kit._dot(u, v) for p, q in zip(u, v)]); s = go(b, u, -t); m = go(s, n, R); k = max(1, round(math.degrees(th)/step))
        out += [tuple(m[j]+R*(math.sin(th*w/k)*u[j]-math.cos(th*w/k)*n[j]) for j in range(3)) for w in range(k+1)]
    left.append(math.dist(corners[-2], corners[-1])-used); return out+[corners[-1]], left
R1, R2 = .140, .125                                           # bend radii of neck cable and head cable; both cables are 24 mm thick
PATH1, LEFT1 = way_of([(0, 0, 15.45), (0, 0, 15.92), (-.19, .665, 15.92), (NECK[0], .665, 15.92), (NECK[0], NECK[1]+.054, 15.92)], R1)
PATH2, LEFT2 = way_of([(NECK[0], NECK[1]-.054, 15.92), (CX, .055, 15.92), (CX, .055, LZ), (CX, -.16, LZ), (PX, -.58, LZ), (PX, -.58, 16.25), (-.418, -.40, 16.25), (INLET[0]-.054, -.40, 16.25)], R2)

# ---- 1 and 2: the neck plug ------------------------------------------------------------------------------------------------
G = .088; Q = lambda t, r=0, w=0: (r, t, w)
STUD = [0, 120, 240]; TURN = 40
grooves = lambda r, n, t0, t1, w: [rod(pol(r, 360/n*(i+.5), t0), Z, t1-t0, w, m=8) for i in range(n)]
add("HD-737", "Neck plug shell", "ring", on(FP, [tube(.0005, .008, .0425), tube(.008, .030, .0400), tube(.030, G-.004, .036), tube(G-.004, G+.016, .026)]), "Body of the plug: everything sits in it or on it", "The coupling ring pulls it to the socket", "The bench", cut=on(FP, [tube(-.01, .028, .0386), tube(.027, .062, .034), tube(.060, .080, .015), RG, tube(-.01, .0010, .0419, .0389), box(-.003, .003, .034, .040, .030, .085), *CONE(G)]), mat="steel", made="aluminium, turned", apart=(0, .10, 0))
add("HD-738", "Wave spring", "ring", on(FP, [tube(.0100, .0118, .0425, .0403), tube(.0132, .0148, .0425, .0403), tube(.0162, .0178, .0425, .0403)]+[rod(pol(.0414, a, .0100), Z, .0078, .0008, m=6) for a in range(0, 360, 60)]), "Pushes the ring back, so its studs click into the end of their tracks", "Trapped between shell and ring", "It lies round the shell", way=[(0, .07, 0)], mat="steel", made="spring steel", carry="pocket", apart=(0, .19, 0))
add("HD-739", "Coupling ring", "ring", on(FP, [tube(-.0215, .0181, .0449, .0428, m=36), tube(.0180, .0255, .0449, .0403, m=36)]), "Push, turn, click: pulls plug and socket together", "Three studs in three bent tracks", "It hangs on the shell", way=[(0, .08, 0)], cut=on(FP, grooves(.0455, 18, -.022, .026, .0016)+[rod(pol(.038, a, -.0105), pol(1, a), .01, .0025, m=10) for a in STUD]), mat="ochre", made="steel", apart=(0, .24, 0))
add("HD-740", "Ring stud", "ring", on(FP, [rod(pol(.0405, STUD[0], -.0105), pol(1, STUD[0]), .0043, .0025, m=10)]), "Runs in the socket's bent track", "Pressed into the ring", "A tight hole", way=[kit._mv(FP[0], pol(.03, STUD[0]))], around=(3, NECK, Y), mat="steel", made="hardened steel", carry="pocket", tool="arbor press", apart=kit._mv(FP[0], pol(.04, STUD[0], .24)))
# The keyed bore is a cylinder minus the tongue. Supply the same cut to
# the solid reader as to the analytical fit test, including the blind end.
# A 24-sided 36.2 bore pinches a 36 shell between vertices. Leave
# radial clearance even at the flats and measure the key on all three
# faces so the distance field agrees with the machining tool.
grip_tool = tube(.030, .0842, .0365)
grip_key = box(-.0027, .0027, .0343, .040, .029, .086)
grip_bore = Shape(grip_tool.lo, grip_tool.hi,
                  lambda p: min(grip_tool.depth(p), -grip_key.depth(p)), [])
if hasattr(grip_tool, "spec"):
    grip_bore.spec = ("cut", grip_tool.spec, [grip_key.spec])
add("HD-741", "Grip", "ring", on(FP, [tube(.0305, .0878, .0445, m=30), tube(.0305, .0335, .0449, m=30)]), "Your hold on the plug", "A tongue in the shell's slot; the cable nut clamps it", "The shell", way=[(0, .09, 0)], cut=on(FP, [grip_bore, tube(.08, .09, .0264)]+grooves(.0470, 10, .036, .089, .0042)), mat="yellow", made="plastic", apart=(0, .36, 0))
add("HD-731", "Neck cable", "pins", cores(FP, .0195)+pipe(PATH1[::-1], CORE, m=14), "Brings power up, takes the picture down", "Five pins pressed onto its cores; the plug's clamp holds its jacket", "It lies on the bench", way=[(0, .05, 0)], cut=[], mat="rubber", made="copper and rubber, cut from the reel", apart=(0, .62, 0))
nut("", FP, G, "pins", (0, .47, 0))
add("HD-732", "Cable boot", "pins", on(FP, [tube(.1125, .165, .023, 0, .0165)]+[tube(.126+.011*i, .131+.011*i, .0225-.0013*i) for i in range(4)]), "Lets the cable bend gently where it leaves the plug", "Pulled over the nut's tail; a lip snaps in", "It hangs on the cable", way=[(0, .03, 0)], cut=on(FP, [tube(.11, .1222, .0181), tube(.12, .17, .0121)]), mat="dark", made="rubber", carry="pocket", apart=(0, .52, 0))
contact5("HD-735", "Plug pin", FP, "pins", False, (0, -.17, 0)); insert("HD-736", FP, "pins", True, (0, -.06, 0))
ring75("", FP, "pins", (0, -.24, 0))
add("OR-080", "Face seal Ø80", "pins", on(FP, [tube(-.0012, .0010, .0417, .0391)]), "Keeps dust out of the contacts", "Squeezed between plug and socket", "Its groove", way=[(0, -.05, 0)], mat="rubber", made="rubber", carry="pocket", apart=(0, -.28, 0))
halves("", FP, G, "pins", (0, .41, .06))
for a, w in (("HD-737", "the cores are drawn spread; bunched, they pass the shell's 30 mm bore"), ("HD-733", "slid along the cable before its cores are spread"), ("HD-732", "slid along the cable before its cores are spread")): fit("HD-731", a, w, True)
fit("HD-731", "HD-741", "the cores are drawn spread; bunched, they pass the grip", True); fit("HD-734", "HD-732", "the boot stands back on the cable until the nut is home", True)
fit("HD-732", "HD-733", "the boot hangs further back on the cable until the nut is home", True); fit("HD-735", "HD-731", "each pin is pressed onto its core"); fit("HD-736", "HD-731", "the cores' ends sit in the pins, inside the insert"); fit("HD-738", "HD-739", "the spring gives when you push the ring")

# ---- 3 and 4: head cable and neck socket -----------------------------------------------------------------------------------
GS, GB = .066, .058
add("HD-747", "Head cable", "ends", cores(FS, .0275)+pipe(PATH2, CORE, m=12)+cores(FB, .0195), "Carries the five lines from the neck socket to the signal box", "Five contacts pressed on at each end, a clamp behind each", "It lies on the bench", mat="rubber", made="copper and rubber, cut from the reel", apart=(0, 0, 0))
nut("@s", FS, GS, "ends", (0, -.12, 0), label=False); nut("@b", FB, GB, "ends", (-.10, 0, 0), label=False)
contact5("HD-744", "Sprung contact", FS, "ends", True, (0, .13, 0)); insert("HD-743", FS, "ends", False, (0, .22, 0))
contact5("HD-735@b", "Plug pin", FB, "ends", False, (.15, 0, 0), label=False); insert("HD-736@b", FB, "ends", True, (.24, 0, 0), label=False)
BAY = [c for a in [180-s for s in STUD] for c in (track(.0401, .05, -.001, .0152, a-TURN-4, a-TURN+4), track(.0401, .05, .0098, .0152, a-TURN-4, a+3.8), track(.0401, .05, .0078, .0152, a-3.8, a+3.8))]        # seen from the socket the angles run the other way
add("HD-742", "Socket body", "ends", on(FS, [tube(.0008, .030, .0425), tube(.030, .035, .050, m=32), tube(.035, GS-.004, .036), tube(GS-.004, GS+.016, .026)]), "Fixed half of the neck's connector: three bent tracks for the plug's studs", "Through the bracket, one big ring nut behind", "It hangs on the cable, its flange on the bracket", way=[(0, .10, 0)], cut=on(FS, [tube(-.01, .028, .0386), tube(.027, .053, .0355), RG, box(-.0033, .0033, -.04, -.0338, .0349, GS), *CONE(GS), *BAY]), mat="steel", made="stainless steel, turned", apart=(0, .10, 0))
bx = NECK[0]; yb = NECK[1]-.035
bracket_tool = rod((bx,.25,15.92), Y, .025, .0363)
bracket_key = box(bx-.003,bx+.003,.24,.28,15.87,15.8858)
bracket_bore = Shape(bracket_tool.lo, bracket_tool.hi,
                     lambda p: min(bracket_tool.depth(p), -bracket_key.depth(p)), [])
if hasattr(bracket_tool, "spec"):
    bracket_bore.spec = ("cut",bracket_tool.spec,[bracket_key.spec])
add("HD-746", "Socket bracket", "ends", [box(bx-.048, bx+.048, .13, .29, 15.43, 15.438), box(bx-.06, bx+.06, yb-.008, yb, 15.43, 15.985), box(bx-.003, bx+.003, yb-.008, yb, 15.882, 15.8858)]+[prism([(yb-.004, 15.434), (.13, 15.434), (yb-.004, 15.80)], "x", *sorted((bx+s*.048, bx+s*.042))) for s in (1, -1)], "Stands on the baseplate and holds the socket towards the face", "Two screws in the baseplate", "The bench", cut=[bracket_bore]+[rod((bx+s*.030, .17, 15.42), Z, .03, .0056) for s in (1, -1)], mat="frame", made="steel plate 8 and 6 mm, folded and welded", apart=(0, 0, -.10))
add("HD-745", "Socket ring nut", "ends", on(FS, [rod((0, 0, .0431), Z, .008, .0462, m=6)]), "Clamps the socket to the bracket", "Wide thread on the socket's body", "Its thread", way=[(0, -.03, 0)], cut=on(FS, [tube(.04, .06, .036)]), mat="dark", made="steel, blackened", tool="open wrench", apart=(0, -.05, 0))
ring75("@s", FS, "socket", (0, .28, 0), label=False); halves("@s", FS, GS, "socket", (0, -.08, .07), label=False)
add("HD-748", "Box plug shell", "ends", on(FB, [tube(.0005, .043, .0415), tube(.043, .054, .036), tube(.054, .074, .026)]), "Body of the cable's other plug, for the signal box", "The box's latch spring drops into its groove", "It hangs on the cable", way=[(-.03, 0, 0)], cut=on(FB, [tube(-.01, .028, .0386), tube(.027, .048, .034), RG, tube(.0338, .0382, .05, .0388), *CONE(GB)]), mat="steel", made="aluminium, turned", apart=(.06, 0, 0))
ring75("@b", FB, "socket", (.30, 0, 0), label=False); halves("@b", FB, GB, "socket", (-.05, 0, .07), label=False)
for a in ("HD-742", "HD-745", "HD-748", "HD-746", "HD-733@s", "HD-733@b"): fit("HD-747", a, "threaded on the cable before its cores are spread", True)
for a, b in (("HD-744", "HD-747"), ("HD-735@b", "HD-747")): fit(a, b, "each contact is pressed onto its core")
for a in ("HD-743", "HD-736@b"): fit(a, "HD-747", "the cores' ends sit in the contacts, inside the insert")
fit("HD-745", "HD-733@s", "both hang on the cable; the cable nut goes on first and passes the ring nut", True); fit("HD-742", "HD-733@s", "the nut hangs back on the cable until the socket is through its bracket", True)
fit("HD-746", "HD-733@s", "the nut passes the hole before the socket goes in", True)
fit("HD-748", "HD-733@b", "the nut hangs back on the cable until the shell is closed", True)
def order(page, *pns):
    """The order on one page: what goes round a cable is on it before its cores get their contacts."""
    mine = [p for p in P if p.page == page]; assert sorted(p.pn for p in mine) == sorted(pns), page; i = iter(sorted(mine, key=lambda p: pns.index(p.pn))); P[:] = [next(i) if p.page == page else p for p in P]
order("pins", "HD-731", "HD-732", "HD-733", "HD-735", "HD-736", "R-75", "OR-080", "HD-734")
order("ends", "HD-747", "HD-733@s", "HD-745", "HD-746", "HD-742", "HD-733@b", "HD-748", "HD-744", "HD-743", "HD-735@b", "HD-736@b")

# ---- 5: signal box: tub, backplane, guides --------------------------------------------------------------------------------
W, YF, YR, ZB, ZT = .212, -.105, -.500, 16.146, 16.404; CARDS = (-.10, -.03, .04); MODX = .163; ZF = 16.279
rib_y = {-1: (-.120, -.185, -.330, -.490), 1: (-.120, -.185, -.330, -.400, -.490)}
corners4 = [(x, y) for x in (-.150, .150) for y in (-.440, -.137)]
PULL = [(x, z) for x in (-.112, .112) for z in (ZF-.112, ZF+.112)]; GZ = (16.21, 16.35)
SINKZ = (16.195, 16.365); LAMPY = (-.220, -.250, -.280); LAMPZ = 16.365; QX = .170
tub = [box(-W, W, YR, YF, ZB, ZB+.006), box(-W, -W+.005, YR, YF, ZB, ZT), box(W-.005, W, YR, YF, ZB, ZT), box(-W, W, YF-.005, YF, ZB, ZT), box(-W, W, YR, YR+.005, ZB, ZT)]
tub += [box(*sorted((s*(W-.002), s*(W+.006))), y-.003, y+.003, ZB, ZT-.004) for s in (1, -1) for y in rib_y[s]]
for s in (1, -1):
    tub += [box(*sorted((s*.205, s*.268)), y-.018, y+.018, 16.140, 16.154) for y in (-.14, -.46)]+[box(*sorted((s*.199, s*.208)), y0, y1, z0, z1) for y0, y1 in ((-.4085, -.4035), (-.3995, -.3945)) for z0, z1 in ((ZB, 16.200), (16.300, 16.395))]
    tub += [box(*sorted((s*.155, s*.185)), -.140, YF-.002, 16.392, 16.397), box(*sorted((s*.066, s*.080)), -.121, YF-.002, 16.167, 16.183)]
tub += on(FB, [tube(-.042, .042, .048, m=30)])
cuts = on(FB, [tube(-.001, .05, .0420), tube(-.028, .01, .0386), tube(-.06, -.02, .0355), tube(-.0057, -.0033, .0395)]+[box(-.06, .06, *sorted((s*.0386, s*.0425)), .0340, .0380) for s in (1, -1)])
cuts += [box(-.036, .036, YF-.01, YF+.01, 16.160, 16.181), rod((0, YR-.01, ZF), Y, .03, .104)]
cuts += [box(a, b, YF-.01, YF+.01, z, z+.016) for a, b in ((-.190, -.115), (-.085, -.045), (-.015, .025), (.055, .145)) for z in (16.235, 16.265, 16.295, 16.325)]
cuts += [rod((x, YF-.0101, z), Y, .02, .0031, m=10) for x in CARDS for z in GZ]+[rod((x, y, ZB-.01), Z, .03, .0031, m=10) for x, y in corners4]+[rod((x, YR-.01, z), Y, .02, .0037, m=10) for x, z in PULL]
cuts += [rod((s*x, y, 16.13), Z, .04, .0046, m=12) for s in (1, -1) for x, y in FEET[:2]]+[rod((s*.073, YF+.01, 16.175), neg(Y), .027, .003, m=10) for s in (1, -1)]+[rod((W-.02, -.26, z), X, .04, .0036, m=10) for z in SINKZ]
cuts += [rod((-W-.01, y, LAMPZ), X, .03, .0051, m=10) for y in LAMPY]+[box(s*QX-.0125, s*QX+.0125, YR-.001, YR+.006, 16.3850, 16.3910) for s in (1, -1)]+[box(s*QX-.0120, s*QX+.0120, -.1295, -.1205, 16.38, 16.40) for s in (1, -1)]
tub += [box(-W-.006, -W+.007, STRAP[0][1]-.0099, STRAP[0][1]+.012, STRAP[0][2]-.012, STRAP[0][2]+.012)]; SP = (-W-.006, STRAP[0][1], STRAP[0][2]); cuts += [rod(go(SP, X, -.01), X, .0235, .004, m=10)]
add("HD-755", "Signal box", "tub", tub, "Houses the boards: air comes in at the front, the fan pulls it out behind", "Four feet on the frame's shelf", "The bench", cut=cuts, carry="two-hand", mat="frame", made="aluminium, cast in one with its ribs", apart=(0, 0, -.10))
add("HD-758", "Snap post", "tub", [rod((*corners4[0], 16.1465), Z, .006, .003, m=10), rod((*corners4[0], 16.152), Z, .008, .005, m=12), rod((*corners4[0], 16.160), Z, .0030, .0022, m=10), rod((*corners4[0], 16.1626), Z, .0035, .0031, 0, .0012, m=10)], "Carries the backplane clear of the floor", "Snaps into the floor", "The snap", way=[(0, 0, .1)], at=[(x-corners4[0][0], y-corners4[0][1], 0) for x, y in corners4], mat="ivory", made="plastic", carry="pocket", apart=(0, 0, .03))
add("HD-756", "Backplane", "tub", [box(-.165, .178, -.455, -.1225, 16.160, 16.1625)], "One board that joins all the others", "Snaps on four posts", "The posts", way=[(0, 0, .2)], cut=[rod((x, y, 16.15), Z, .02, .0024, m=10) for x, y in corners4], mat="green", made="glass fibre plastic with copper lines", apart=(0, 0, .09))
add("HD-757", "Slot connector", "tub", [box(CARDS[0]-.005, CARDS[0]+.005, -.365, -.145, 16.1625, 16.174)], "Takes a board's lower edge", "Its legs snap into the backplane", "The snap", way=[(0, 0, .1)], at=[(x-CARDS[0], 0, 0) for x in (*CARDS, MODX)], cut=[box(CARDS[0]-.0014, CARDS[0]+.0014, -.361, -.149, 16.1655, 16.18)], mat="dark", made="plastic with copper springs", carry="pocket", apart=(0, 0, .14))
win = [(-.180, -.111), (-.089, -.041), (-.019, .029), (.051, .180)]
add("HD-759", "Guide frame", "tub", [box(-.2065, .2065, -.403, -.400, 16.166, 16.390), *[box(*sorted((s*.186, s*.2065)), -.403, -.400, 16.1523, 16.167) for s in (1, -1)]], "Holds the boards' rear edges, and lets the air through", "Slides down two grooves cast in the box", "The grooves", way=[(0, 0, .25)], cut=[box(a, b, -.41, -.39, 16.19, 16.375) for a, b in win]+[box(-.21, -.170, -.41, -.39, 16.203, 16.297)]+[rod((x, -.41, z), Y, .02, .0031, m=10) for x in CARDS for z in GZ], mat="steel", made="aluminium sheet 3 mm", apart=(0, -.03, .33))
x0 = CARDS[0]
for sfx, y, e in (("", -.1262, 1), ("@r", -.3850, -1)):
    b = lambda y0, y1: sorted((y+e*y0, y+e*y1))
    add("HD-760"+sfx, "Board guide", "tub", [box(x0-.006, x0+.006, *b(0, .016), 16.185, 16.375)]+[rod((x0, y+e*.0157, z), (0, e, 0), .0045, .003, m=10) for z in GZ], "A groove for a board's edge", "Two pegs snap into their holes", "The pegs", way=[(0, -e*.02, .25), (0, -e*.02, 0)], cut=[box(x0-.0014, x0+.0014, *b(-.001, .0072), 16.18, 16.38)], at=[(x-x0, 0, 0) for x in CARDS], mat="ivory", made="plastic", carry="pocket", apart=(0, -e*.02, .26), label=e > 0)

# ---- 6: the socket the bridge finds ---------------------------------------------------------------------------------------
ZN = 16.170; NX = .060; PINX = .0435; FACE = .010
BRIDGE = {"face": FACE, "guide pins, 8 mm, 25 mm proud": [(s*PINX, ZN) for s in (1, -1)], "contacts, holes of 2.2 mm, 20 mm deep": [(-.030+.015*i, ZN+s*.006) for i in range(5) for s in (1, -1)]}
add("HD-770", "Socket nose", "nose", [box(-NX, NX, YF+.004, .0018, ZN-.020, ZN+.020), box(-.085, .085, YF, YF+.006, ZN-.020, ZN+.030)], "Brings the socket out to where the bridge stops", "Two screws in the box's front", "Its first screw", way=[(0, .10, 0)], cut=[box(-.057, .057, -.030, .02, ZN-.017, ZN+.017), box(-.036, .036, -.12, -.02, ZN-.010, ZN+.010), box(-.050, .050, -.12, -.034, ZN-.015, ZN+.015)]+[box(*sorted((s*.0581, s*.07)), -.0125, .01, ZN-.0085, ZN+.0085) for s in (1, -1)]+[box(*sorted((s*.056, s*.07)), -.0105, -.0055, ZN-.0055, ZN+.0055) for s in (1, -1)]+[rod((s*.073, YF-.01, 16.175), Y, .03, .0036, m=10) for s in (1, -1)], mat="dark", made="aluminium, cast", apart=(0, .16, 0))
screw("H-06016@n", "nose", [(s*.073, YF+.006, 16.175) for s in (1, -1)], Y, 16, "Hold the nose", apart=(0, .24, 0), label=False)
add("HD-775", "Ribbon cable", "nose", [rod((x, -.012, z), Y, .020, .0019, .0011, m=8) for x, z in BRIDGE["contacts, holes of 2.2 mm, 20 mm deep"]]+[box(-.034, .034, -.0145, -.0118, ZN-.009, ZN+.009), box(-.015, .015, -.140, -.014, ZN-.0006, ZN+.0006), box(-.018, .018, -.150, -.138, 16.1625, 16.1722)], "Ten lines from the bridge to the backplane, soft enough to let the socket move", "Pushed on the backplane; its ten contacts snap into the socket block", "The nose", way=[(0, .15, 0)], mat="copper", made="copper in plastic", apart=(0, .30, 0))
add("HD-773", "Face spring", "nose", [rod((PINX, -.0299+.0055*i, ZN), Y, .0022, .0052, .0036, m=12) for i in range(4)]+[rod((PINX+.0044, -.0299, ZN), Y, .0218, .0008, m=6)], "Pushes the socket block forward; lets it give and tilt", "Trapped behind the block", "It lies in the nose", way=[(0, .08, 0)], mirror="x", mat="steel", made="spring steel", carry="pocket", apart=(0, .34, 0))
add("HD-771", "Socket block", "nose", [box(-.050, .050, -.0080, FACE, ZN-.0125, ZN+.0125), box(-.055, .055, -.0080, .0018, ZN-.015, ZN+.015)], "The face the bridge's plug finds; it floats 2 mm each way", "Held behind the nose frame, on two springs", "The nose", way=[(0, .08, 0)], cut=[rod((x, -.02, z), Y, .05, .0020, m=8) for x, z in BRIDGE["contacts, holes of 2.2 mm, 20 mm deep"]]+[rod((s*PINX, -.0055, ZN), Y, .03, .004, m=12) for s in (1, -1)], mat="ivory", made="hard plastic", apart=(0, .42, 0))
add("HD-772", "Guide pin", "nose", [rod((PINX, -.0055, ZN), Y, .0325, .004, m=14), rod((PINX, .027, ZN), Y, .008, .004, 0, .0012, m=14)], "Enters the bridge's plug first and draws the block into line", "Pressed into the block", "A tight hole", way=[(0, .06, 0)], mirror="x", mat="steel", made="hardened steel", carry="pocket", tool="mallet", apart=(0, .52, 0))
add("HD-774", "Nose frame", "nose", [box(-NX, NX, .0021, .0060, ZN-.020, ZN+.020)]+[s_ for s in (1, -1) for s_ in (box(*sorted((s*.0583, s*NX)), -.0120, .003, ZN-.008, ZN+.008), box(*sorted((s*.0572, s*.0585)), -.0100, -.0060, ZN-.005, ZN+.005))], "Keeps the block in, with play all round", "Two side tongues snap into the nose", "The snap", way=[(0, .06, 0)], cut=[box(-.0525, .0525, -.01, .02, ZN-.0147, ZN+.0147)], mat="ochre", made="spring steel", carry="pocket", apart=(0, .47, 0))
fit("HD-774", "HD-770", "its tongues spring open over the nose", True)

# ---- 7: the inlet ---------------------------------------------------------------------------------------------------------
insert("HD-743@i", FI, "inlet", False, (-.22, 0, 0), label=False); contact5("HD-744@i", "Sprung contact", FI, "inlet", True, (-.30, 0, 0), label=False); ring75("@i", FI, "inlet", (-.38, 0, 0), label=False)
P[-2].way = [(.045, 0, 0), (0, 0, 0)]; fit("HD-744@i", "HD-743@i", "the contacts snap through the insert's lips from inside", True)
add("HD-776", "Inlet spring", "inlet", on(FB, [rod((-.0495, s*.0404, .0360), X, .099, .0015, m=8) for s in (1, -1)]+[rod((-.0495, -.0404, .0360), Y, .0808, .0015, m=8)]), "Snaps into the plug's groove; press its two ends together and the plug comes out", "Lies in two slots of the box's inlet", "The slots", way=[(0, .07, 0)], mat="steel", made="spring steel wire 3 mm", carry="pocket", apart=(-.10, .10, 0))
wires = []
for i, a in enumerate(sorted(FIVE, key=lambda a: -math.cos(math.radians(a)))):
    y, z = INLET[1]+.030*math.cos(math.radians(a)), INLET[2]+.030*math.sin(math.radians(a)); y1 = -.390+.0085*i; wires += pipe([(INLET[0]+.0275, y, z), (-.202, y, z), (-.180, y1, 16.225), (-.178, y1, 16.168), (-.160, y1, 16.167)], .0028, m=8)
add("HD-777", "Inlet wires", "inlet", wires+[box(-.164, -.150, -.396, -.350, 16.1626, 16.1705)], "From the inlet to the backplane", "Pressed into the five contacts; one flat plug on the backplane", "The contacts", way=[(.03, 0, .12)], mat="copper", made="copper in plastic", apart=(.10, 0, .20)); fit("HD-777", "HD-744@i", "each wire is pressed into a contact"); fit("HD-777", "HD-743@i", "their ends come from inside", True); fit("HD-777", "HD-755", "bent round the inlet's edge by hand", True); fit("HD-777", "HD-759", "led through the notch in the guide frame", True)

# ---- 8: boards and power module -------------------------------------------------------------------------------------------
def board(pn, name, xs, job, extra, apart, holes): return add(pn, name, "boards", [box(xs[0]-.001, xs[0]+.001, -.3915, -.1197, 16.1745, 16.385), box(xs[0]-.001, xs[0]+.001, -.359, -.151, 16.1660, 16.1750)]+extra, job, "Lower edge in its slot, side edges in two guides", "The guides", way=[(0, 0, .28)], at=[(x-xs[0], 0, 0) for x in xs], cut=[rod((xs[0]-.01, y, z), X, .02, .0021, m=8) for y, z in holes]+[box(xs[0]-.01, xs[0]+.01, y-.012, y+.012, 16.368, 16.376) for y in (-.33, -.18)], mat="green", made="glass fibre plastic with copper lines", apart=apart)
CH = (-.255, 16.285); PEG = [(CH[0]+s*.029, CH[1]+s*.020) for s in (1, -1)]
parts = lambda x, L: [box(x+.0008, x+.0008+h, y-a, y+a, z-b, z+b) for y, z, a, b, h in L]
board("HD-761", "Clean-up board", (CARDS[0], CARDS[2]), "Cleans up one camera's picture", parts(CARDS[0], [(-.345, 16.23, .010, .016, .006), (-.17, 16.23, .012, .012, .005), (-.17, 16.33, .008, .020, .008), (-.345, 16.33, .012, .010, .004)]), (0, 0, .62), PEG)
board("HD-762", "Joining board", (CARDS[1],), "Lays both pictures and the distance over each other: three signals go in, one comes out", parts(CARDS[1], [(-.355, 16.21, .012, .012, .005), (-.355, 16.25, .012, .012, .005), (-.355, 16.29, .012, .012, .005), (-.165, 16.25, .010, .045, .008)]), (0, 0, .62), PEG)
add("HD-763", "Picture chip", "boards", [box(CARDS[0]+.0011, CARDS[0]+.0061, CH[0]-.020, CH[0]+.020, CH[1]-.014, CH[1]+.014)], "Does one board's sums", "Its legs press into the board", "The legs", way=[(.05, 0, 0)], at=[(x-CARDS[0], 0, 0) for x in (CARDS[0], CARDS[2])], mat="dark", made="ceramic, sealed", ready="A chip: nobody opens one", carry="pocket", apart=(.05, 0, .62))
add("HD-764", "Joining chip", "boards", [box(CARDS[1]+.0011, CARDS[1]+.0061, CH[0]-.0205, CH[0]+.0205, CH[1]-.0145, CH[1]+.0145), box(CARDS[1]+.0011, CARDS[1]+.0040, CH[0]-.010, CH[0]+.010, CH[1]-.028, CH[1]+.028)], "Makes one signal of three", "Its legs press into the board", "The legs", way=[(.05, 0, 0)], mat="ochre", made="ceramic, sealed", ready="A chip: nobody opens one", carry="pocket", apart=(.05, 0, .62))
add("HD-765", "Chip cooler", "boards", [box(CARDS[0]+.0062, CARDS[0]+.0090, CH[0]-.034, CH[0]+.034, CH[1]-.025, CH[1]+.025)]+[box(CARDS[0]+.0088, CARDS[0]+.026, CH[0]-.034, CH[0]+.034, CH[1]-.025+.0116*i, CH[1]-.0214+.0116*i) for i in range(5)]+[rod((CARDS[0]+.007, y, z), neg(X), .0105, .0020, m=8) for y, z in PEG], "Takes the chip's heat into the air; its fins lie along the air's way", "Two sprung pegs through the board", "The pegs", way=[(.06, 0, 0)], at=[(x-CARDS[0], 0, 0) for x in CARDS], mat="steel", made="aluminium", carry="pocket", apart=(.10, 0, .62))
SY = (-.370, -.150); SX = .176
add("HD-767", "Heat sink", "boards", [box(SX, SX+.005, *SY, 16.185, 16.375)]+[box(SX+.004, .200, *SY, z-.0012, z+.0012) for z in [16.215+.013*i for i in range(11)]]+[box(SX+.004, .2068, *SY, z-.008, z+.008) for z in SINKZ], "Takes the power module's heat into the air", "Two screws through the box's right wall", "It stands on the module's edge, in the slot", way=[(0, 0, .28)], cut=[rod((.22, -.26, z), neg(X), .044, .003, m=10) for z in SINKZ]+[box(SX-.01, SX+.01, y-.0024, y+.0024, 16.224, 16.236) for y in (-.3135, -.2065)], mat="steel", made="aluminium", apart=(0, 0, .40))
add("HD-768", "Heat pad", "boards", [box(SX-.0010, SX, -.310, -.210, 16.200, 16.260)], "Fills the gap, so the heat gets across", "Squeezed under the module", "It clings", way=[(-.06, 0, 0)], mat="ochre", made="soft rubber", carry="pocket", apart=(-.05, 0, .40))
add("HD-766", "Power module", "boards", [box(MODX-.012, SX-.0011, -.310, -.210, 16.200, 16.260), box(MODX-.001, MODX+.001, -.300, -.220, 16.1660, 16.201)], "Turns the neck's power into what the boards and the fan need", "One spring clip on the heat sink; its edge in the slot", "The clip", way=[(-.08, 0, 0)], mat="dark", made="ceramic, sealed", ready="A power module: cast in resin against damp and shocks", carry="pocket", apart=(-.10, 0, .40))
add("HD-769", "Module clip", "boards", [box(MODX-.0146, MODX-.0122, -.3150, -.2050, 16.225, 16.235)]+[box(MODX-.0146, SX+.0042, y-.0012, y+.0012, 16.225, 16.235) for y in (-.3138, -.2062)], "Presses the module on the heat sink", "Two arms snap into the heat sink", "The snap", way=[(-.08, 0, 0)], mat="steel", made="spring steel", carry="pocket", apart=(-.15, 0, .40))
screw("H-06016@k", "boards", [(W, -.26, z) for z in SINKZ], X, 16, "Hold the heat sink to the wall", apart=(.10, 0, 0), label=False)

# ---- 9 to 11: the fan ----------------------------------------------------------------------------------------------------
FC = lambda y: (0, y, ZF); fr = lambda y0, y1, r, r0=0, m=24, r2=None: rod(FC(y0), neg(Y), y0-y1, r, r0, r2, m=m); FA = (FC(0), Y)
pf = lambda r, a, y: (r*math.cos(math.radians(a)), y, ZF+r*math.sin(math.radians(a)))
sq = lambda a, h=.127: (lambda c, s: (h*c/max(abs(c), abs(s)), h*s/max(abs(c), abs(s))))(math.cos(math.radians(a)), math.sin(math.radians(a)))
flange = [chunk([(x, y, ZF+z) for y in (-.500, -.506) for x, z in [(sq(a)[0], sq(a)[1]), (sq(a+15)[0], sq(a+15)[1])]+[(.104*math.cos(math.radians(b)), .104*math.sin(math.radians(b))) for b in (a, a+15)]]) for a in range(0, 360, 15)]
add("HD-785", "Fan housing", "coils", flange+[fr(-.5055, -.592, .108, .104, 36), fr(-.508, -.518, .030), fr(-.517, -.566, .0145)]+[bar(pf(.028, a, -.513), pf(.1055, a, -.513), .008, .010, X) for a in (45, 135, 225, 315)], "Tunnel for the air, and the fixed middle of the fan", "Four rubber pins in the box's rear wall", "The bench", cut=[fr(-.49, -.529, .011), fr(-.52, -.56, .009), fr(-.557, -.57, .011)]+[rod((x, -.49, z), neg(Y), .02, .0037, m=10) for x, z in PULL]+[box(-.112, .112, -.5905, -.5835, ZF-.005, ZF+.005), box(-.005, .005, -.5905, -.5835, ZF-.112, ZF+.112)], mat="dark", made="aluminium, cast", apart=(0, -.12, 0))
add("HD-788", "Fan bearing", "coils", [fr(-.522, -.529, .011, .0085), fr(-.522, -.529, .0060, .004), fr(-.5235, -.5275, .0086, .0059)], "Carries the fan's shaft", "Pressed into the housing, one from each side", "A tight fit", way=[(0, .06, 0)], around=(2, FC(-.544), X), mat="steel", made="ball bearing steel", ready="A ball bearing: ground and sealed", carry="pocket", tool="arbor press", apart=(0, .06, 0))
SIX = [60*i for i in range(6)]
add("HD-786", "Stator core", "coils", [fr(-.532, -.550, .0195, .0146)]+[bar(pf(.019, a, -.541), pf(.036, a, -.541), .0075, .018, Y) for a in SIX], "Iron teeth that the coils turn into magnets", "Pressed over the housing's middle", "A tight fit", way=[(0, -.09, 0)], mat="steel", made="thin steel sheets, glued", carry="pocket", tool="arbor press", apart=(0, -.30, 0))
add("HD-787", "Fan coil", "coils", [bar(pf(.0220, 0, -.541), pf(.0345, 0, -.541), .0145, .0255, Y)], "Fed in turn, they pull the rotor round", "Pressed over its tooth", "A snug fit", way=[(.03, 0, 0)], cut=[bar(pf(.02, 0, -.541), pf(.04, 0, -.541), .0076, .0181, Y)], around=(6, *FA), mat="copper", made="copper wire in tape", carry="pocket", apart=(.035, -.30, 0))
pt = [pf(.022, 247, -.5228), pf(.036, 247, -.5228), pf(.036, 247, -.462), (-.020, -.432, 16.205), (-.020, -.432, 16.170)]
add("HD-796", "Fan cable", "coils", pipe(pt, .0016, m=8)+[box(-.028, -.012, -.438, -.426, 16.1626, 16.1735), chunk([pf(r, a, y) for r in (.0205, .0245) for a in (238, 256) for y in (-.5215, -.5265)])], "Feeds the coils", "Soldered to the coils; its little plug goes on the backplane once the fan is on the box", "The coils", way=[(0, .10, 0)], mat="rubber", made="copper in rubber", carry="pocket", apart=(0, .12, -.05))
GROOVE = [72*i+36 for i in range(5)]
add("HD-790", "Fan shaft", "rotor", [fr(-.5175, -.5735, .004, m=16)], "The rotor turns on it", "Pressed into the hub", "A tight fit", way=[(0, .08, 0)], cut=[fr(-.5203, -.5217, .01, .0035)], mat="steel", made="hardened steel", carry="pocket", tool="arbor press", apart=(0, -.44, 0))
P.insert(len(P)-1, add("HD-789", "Rotor hub", "rotor", [fr(-.527, -.5745, .046, .0415, 30), fr(-.5685, -.5745, .0425, .004, 30)], "Cup that carries the magnets inside and the blades outside", "On the shaft", "The bench", cut=[bar(pf(.0480, a, -.533), pf(.0480, a, -.58), .0084, .0076, pf(1, a, 0) and (math.cos(math.radians(a)), 0, math.sin(math.radians(a)))) for a in GROOVE]+[rod(pf(.034, a, -.56), neg(Y), .02, .0021, m=8) for a in (0, 120, 240)], mat="frame", made="steel, drawn", apart=(0, -.52, 0))); P.pop()
tile = lambda r, a: (r*math.cos(math.radians(a)), ZF+r*math.sin(math.radians(a)))
add("HD-791", "Fan magnet", "rotor", [prism([tile(.0390, 18), tile(.0390, -18), tile(.0412, -18), tile(.0414, 0), tile(.0412, 18)], "y", -.553, -.529)], "Pulled round by the coils", "Glued in the hub", "It jumps on by itself and clings", way=[(0, .06, 0)], around=(8, *FA), mat="ochre", made="magnet steel", carry="pocket", apart=(0, -.44, 0))
c0, s0 = math.cos(math.radians(GROOVE[0])), math.sin(math.radians(GROOVE[0])); bl = lambda r, w, y, t: (r*c0-w*s0, y+t, ZF+r*s0+w*c0)
add("HD-792", "Fan blade", "rotor", [chunk([bl(r, w*k, y, t) for r, k in ((.0466, 1), (.1000, 1.35)) for w, y in ((-.012, -.538), (.012, -.566)) for t in (0, .0026)]), bar(bl(.0463, 0, -.5335, 0), bl(.0463, 0, -.5742, 0), .0080, .0038, (c0, 0, s0))], "Moves the air", "Its foot slides into a groove of the hub, the cap shuts the groove", "The groove", way=[(0, -.07, 0)], around=(5, *FA), mat="ivory", made="plastic", carry="pocket", apart=(.04*c0, -.52, .04*s0))
add("HD-793", "Hub cap", "rotor", [fr(-.5747, -.5800, .0480, m=30), fr(-.5798, -.5870, .0420, 0, 30, .030)]+[rod(pf(.034, a, -.566), neg(Y), .010, .0020, m=8) for a in (0, 120, 240)], "Locks the blades", "Three pegs snap into the hub", "The pegs", way=[(0, -.06, 0)], mat="yellow", made="plastic", carry="pocket", apart=(0, -.62, 0))
add("R-08", "Spring ring Ø8", "rotor", [fr(-.5205, -.5215, .0072, .0036, 16)], "Keeps the shaft in its bearings", "Springs into a groove", "The groove", way=[(0, .06, 0)], mat="steel", made="spring steel", carry="pocket", tool="ring pliers", apart=(0, .02, .0))
add("HD-794", "Grille", "fanon", [fr(-.5925, -.5960, r+.0016, r-.0016, 30) for r in (.036, .058, .080, .1025)]+[bar(pf(.110, a, -.5943), pf(.110, a+180, -.5943), .004, .0034, Y) for a in (0, 90)]+[g for a in (0, 90, 180, 270) for g in (bar(pf(.1098, a, -.596), pf(.1098, a, -.5835), .008, .0024, (math.cos(math.radians(a)), 0, math.sin(math.radians(a)))), bar(pf(.1080, a, -.5895), pf(.1080, a, -.5845), .008, .0014, (math.cos(math.radians(a)), 0, math.sin(math.radians(a)))))], "Keeps fingers and cables out of the blades", "Four legs snap over the housing", "The snap", way=[(0, -.06, 0)], mat="steel", made="steel wire, welded", apart=(0, -.72, 0))
add("HD-795", "Rubber pull pin", "fanon", [rod((PULL[0][0], -.506, PULL[0][1]), neg(Y), .004, .008, m=12), rod((PULL[0][0], -.507, PULL[0][1]), Y, .0125, .0036, m=10), rod((PULL[0][0], -.4948, PULL[0][1]), Y, .006, .0055, 0, .002, m=10), rod((PULL[0][0], -.490, PULL[0][1]), Y, .022, .002, m=8)], "Holds the fan and keeps its hum out of the box", "Pulled through until its barb pops out inside", "The barb", way=[(0, -.06, 0)], at=[(x-PULL[0][0], 0, z-PULL[0][1]) for x, z in PULL], mat="red", made="rubber", carry="pocket", apart=(0, -.72, 0))
for a in ("HD-755", "HD-785"): fit("HD-795", a, "its rubber barb is squeezed through the hole", True)
fit("HD-794", "HD-785", "its legs spring open over the housing", True); fit("HD-792", "HD-789", "the foot slides in the hub's groove", True); fit("HD-796", "HD-787", "soldered to the coils"); fit("HD-796", "HD-785", "led round the housing's middle by hand", True)

# ---- 12: lid and lamps ----------------------------------------------------------------------------------------------------
add("HD-778", "Line lamp", "lid", [ball((-W-.0005, LAMPY[0], LAMPZ), .0062, half=neg(X), n=5), rod((-W-.0006, LAMPY[0], LAMPZ), X, .009, .005, m=12), rod((-W+.008, LAMPY[0], LAMPZ), X, .008, .0018, m=8)], "Lights when its line lives: power, picture, joined signal", "Snaps into the wall", "The snap", way=[(-.05, 0, 0)], at=[(0, y-LAMPY[0], 0) for y in LAMPY], mat="green", made="glass and copper", carry="pocket", ready="A lamp: a glowing chip cast in glass", apart=(-.10, 0, 0))
add("HD-779", "Line lamp board", "lid", [box(-.2030, -.2008, -.300, -.200, LAMPZ-.010, LAMPZ+.010)]+pipe([(-.1995, -.206, LAMPZ), (-.1970, -.206, LAMPZ), (-.1970, -.206, 16.172), (-.160, -.206, 16.166)], .0013, m=6), "Feeds the lamps one after the other", "Pushed on the lamps' legs; one little plug on the backplane", "The lamps' legs", way=[(.02, 0, .10), (.02, 0, 0)], cut=[rod((-.21, y, LAMPZ), X, .02, .0018, m=8) for y in LAMPY], mat="green", made="plastic with copper lines", carry="pocket", apart=(0, 0, .20))
rim = lambda z0, z1, w: [box(-W, W, YF-w, YF, z0, z1), box(-W, W, YR, YR+w, z0, z1), box(-W, -W+w, YR+w, YF-w, z0, z1), box(W-w, W, YR+w, YF-w, z0, z1)]
add("HD-781", "Lid seal", "lid", rim(ZT, 16.4055, .005), "The fan has to draw through the front, not under the lid", "Squeezed by the lid", "It lies on the rim", way=[(0, 0, .1)], mat="rubber", made="soft rubber", apart=(0, 0, .78))
add("HD-783", "Press pad", "lid", [box(-.115, .055, -.262, -.248, 16.3848, 16.4052)], "Keeps the boards down in their slots", "Squeezed between boards and lid", "It lies on the boards", way=[(0, 0, .1)], mat="ochre", made="soft rubber", carry="pocket", apart=(0, 0, .72))
add("HD-780", "Box lid", "lid", [box(-W, W, YR, YF, 16.4052, 16.4092)]+[box(-.13, .13, y-.003, y+.003, 16.409, 16.4150) for y in (-.45, -.38, -.31, -.24, -.17)]+[g for s in (1, -1) for g in (box(s*QX-.011, s*QX+.011, -.4940, -.4915, 16.3860, 16.406), box(s*QX-.011, s*QX+.011, -.4995, -.4915, 16.3860, 16.3900))], "Shuts the box", "Two tongues behind, two quarter-turn knobs in front", "Its tongues, in the rear wall", way=[(0, .010, .12), (0, .010, 0)], cut=[box(s*QX-.0120, s*QX+.0120, -.1295, -.1205, 16.40, 16.42) for s in (1, -1)], mat="frame", made="aluminium, cast", apart=(0, 0, .90))
add("HD-782", "Quarter-turn knob", "lid", [rod((QX, -.125, 16.4093), Z, .0055, .014, m=16), bar((QX, -.1375, 16.4165), (QX, -.1125, 16.4165), .005, .006), rod((QX, -.125, 16.3880), Z, .022, .0038, m=12), rod((QX, -.1350, 16.3895), Y, .020, .0022, m=8)], "Locks the lid: its cross pin goes through a slot and turns under it", "A quarter turn", "It stands in its slot", way=[(0, 0, .06)], at=[(0, 0, 0), (-2*QX, 0, 0)], mat="yellow", made="steel", carry="pocket", apart=(0, 0, 1.0))
fit("HD-782", "HD-755", "drawn after its quarter turn", True); fit("HD-782", "HD-780", "drawn after its quarter turn", True); fit("HD-780", "HD-781", "squeezed")
fit("HD-778", "HD-779", "the lamps' legs stick in the strip")

# ---- 13 to 15: on the stand -----------------------------------------------------------------------------------------------
add("W-08", "Washer M8", "mount", [rod((*FEET[0], 16.154), Z, .0016, .008, .0043, m=16)], "Spreads the screw's load over the foot", "Under its screw", "It lies on the foot", way=[(0, 0, .1)], at=[(x-FEET[0][0], y-FEET[0][1], 0) for x, y in FEET], mat="steel", carry="pocket", apart=(0, 0, .05), label=False)
screw("H-08020", "mount", [(*f, 16.1556) for f in FEET], Z, 20, "Hold the signal box on the shelf", sink=.10, apart=(0, 0, .09))
BRACKET = [(bx+s*.030, .17, 15.438) for s in (1, -1)]
screw("H-10025", "run", BRACKET, Z, 25, "Hold the bracket on the baseplate", sink=.12, apart=(0, 0, .16))
S0, S1 = go(SP, X, -.0003), go(STRAP[1], X, .0003); y0, y1, hz = S0[1], S1[1], S0[2]
add("HD-751", "Earth strap", "mount", [rod(S0, neg(X), .0028, .009, .0043, m=16), rod(S1, X, .0028, .009, .0043, m=16)]+[bar(a, b, .014, .0024, u) for a, b, u in (((S0[0]-.0014, y0, hz+.006), (S0[0]-.0014, y0, hz+.032), X), ((S0[0]-.001, y0, hz+.031), (-.40, -.538, hz+.018), Z), ((-.40, -.538, hz+.018), (S1[0]+.001, y1, hz+.031), Z), ((S1[0]+.0014, y1, hz+.032), (S1[0]+.0014, y1, hz+.006), X))], "Joins the box to the frame, so hum and sparks go to the metal and not into the picture", "One screw at each end", "Its first screw", way=[(0, -.10, .02)], mat="copper", made="copper braid, tinned eyes", apart=(-.05, -.18, 0))
screw("L-08016@a", "mount", [go(S0, X, -.0029)], neg(X), 16, "Holds the strap on the box", low=True, apart=(-.13, -.18, 0), label=False); screw("L-08016@p", "mount", [go(S1, X, .0029)], X, 16, "Holds the strap on the post", low=True, apart=(.05, -.18, 0), label=False)
def clip(k, last=False):
    p, n, a, b = CLIPAT[k]; F = (tuple(zip(b, kit._cross(a, b), a)), p); s = 1 if kit._dot(kit._cross(a, b), n) > 0 else -1; h = lambda *v: box(v[0], v[1], *sorted((s*v[2], s*v[3])), v[4], v[5])
    add(f"HD-750@{k}", "Head cable clip", "run", on(F, [h(-.0155, .036, 0, .0045, -.009, .009), h(-.0155, -.0125, .004, .026, -.009, .009), h(.0125, .0155, .004, .026, -.009, .009), chunk([(x, s*y, z) for z in (-.009, .009) for x, y in ((-.0155, .0255), (-.0125, .0255), (-.0088, .0315), (-.0110, .0330))]), chunk([(x, s*y, z) for z in (-.009, .009) for x, y in ((.0155, .0255), (.0125, .0255), (.0088, .0315), (.0110, .0330))])]), "Holds the head cable; press the cable in and it snaps", "One screw", "Its screw", way=[go((0, 0, 0), n, .08)], cut=on(F, [rod((.026, -.02, 0), Y, .04, .0034, m=10)]), mat="ivory", made="plastic", carry="pocket", apart=go(go((0, 0, 0), n, .03), b, .07), label=k == 0)
    screw(f"H-06012@{k}", "run", [go(go(p, b, .026), n, .0045)], n, 12, "Holds a clip", apart=go(go((0, 0, 0), n, .09), b, .07), label=False, sink=.09); fit(f"HD-750@{k}", "HD-747", "the clip's arms spring over the cable", True); fit(f"H-06012@{k}", "HD-747", "screwed on before the cable goes in", True)
for k in range(6): clip(k)

# ---- the frame round it ---------------------------------------------------------------------------------------------------
def drilled(shape, holes, name):
    cut = [rod(go(p, n, .01), neg(n), .01+deep, int(th[1:])/2000, m=12) for part, p, n, th, deep in HOLES if part == name]+holes
    return Shape(shape.lo, shape.hi, lambda p: min(shape.depth(p), *[-c.depth(p) for c in cut]), shape.faces)
SCREWS = [(a*.27, b*.27) for a in (1, -1) for b in (1, -1)]
FRAME = [drilled(box(-.70, .70, -.65, .50, 15.405, 15.43), [rod((0, 0, 15.3), Z, .2, .06)], "baseplate"), drilled(rod((0, 0, 15.43), Z, .19, .22), [rod((0, 0, 15.3), Z, .4, .06)], "hub"),
         *[rod((x, y, 15.43), Z, .37, .035) for x, y in SCREWS], *[rod((x, y, 15.80), Z, .030, .018) for x, y in SCREWS], drilled(box(-.30, -.18, -.50, -.10, 16.125, 16.140), [], "shelf"), drilled(box(.18, .30, -.50, -.10, 16.125, 16.140), [], "shelf"),
         drilled(box(-.66, -.56, -.62, -.54, 15.43, 16.60), [], "rear post, left"), box(-.79, -.70, .31, .41, 15.43, 16.50)]
BRIDGE_ROOM = drilled(box(-.66, .66, .02, .62, 16.142, 16.204), [box(-.065, .065, 0, .045, 16.14, 16.195)], "bridge")
# ---- pages, moves, checks -------------------------------------------------------------------------------------------------
pg = lambda *a, **k: Page(*a, **k)
pages = [pg("ring", "Coupling ring", "press", "bench", "Press the studs into the coupling ring.", "The ring turns on the plug and springs back", waits=[]),
    pg("pins", "Neck plug", "thread on, then wind", "bench", "Fit the plug's five pins and wind the cable nut home.", "Five bright pins in a black face; a tug on the cable moves nothing", extra=8),
    pg("ends", "Head cable", "thread on, then press on", "bench", "Thread both ends of the head cable, then press the contacts on.", "Two ends that fit each other", waits=[], extra=8),
    pg("socket", "Neck socket", "screw in", "bench", "Close both ends of the head cable.", "A socket on its bracket, a plug on the far end", extra=8),
    pg("tub", "Signal box", "snap", "bench", "Snap the backplane into the signal box.", "Three empty lanes in a ribbed box", waits=[]),
    pg("nose", "Floating socket", "bolts", "bench", "Fit the socket nose.", "Push the face: it gives, tilts and comes back"),
    pg("inlet", "Power inlet", "push in", "bench", "Fit the power inlet.", "The same five-hole face, now in the box's side"),
    pg("boards", "Boards", "slide", "bench", "Slide the boards into the signal box.", "Three boards side by side, fins along the air's way", extra=6),
    pg("coils", "Fan coils", "press on", "bench", "Press the coils onto the fan.", "A copper star in a black ring", waits=[]),
    pg("rotor", "Fan rotor", "spin", "bench", "Fit the fan's rotor.", "Magnets jump on; a flick, and it runs on by itself", extra=8),
    pg("fanon", "Fan on the box", "pull through", "bench", "Pull the fan's rubber pins through.", "Four rubber tails pop through the wall", waits=["boards", "rotor"]),
    pg("lid", "Box lid", "quarter turn", "bench", "Turn the lid's knobs.", "Three dark lamps in the wall, a lid shut flush"),
    pg("mount", "Box on the shelf", "bolts", "stand", "Bolt the signal box to its shelf.", "The box sits behind the bridge's place"),
    pg("run", "Cable run", "clip in", "stand", "Clip in the head cable.", "One black line from the neck to the box, six clicks and a last one", waits=["mount", "socket"]),
    pg("plugin", "Neck plug in", "push and turn", "stand", "Push in the neck plug and turn its ring.", "Click: one lamp, two lamps, three; the fan runs up", waits=["run", "pins"], kind="test", extra=10)]
of = lambda *ps: [p.pn for p in P if p.page in ps]; pl = lambda pns: [q for p in P if p.pn in pns for q in p.placed]
PLUG, LEADSET, FAN = of("ring", "pins"), of("ends", "socket"), of("coils", "rotor")
CARD = [f"HD-{n}" for n in (761, 762, 763, 764, 765)]; POWER = [f"HD-{n}" for n in (766, 767, 768, 769)]; BOX = [p for p in of("tub", "nose", "inlet", "boards", "lid", "fanon") if p not in CARD+POWER+["HD-794"]]
RINGSET = ["HD-739", "HD-740"]; BPLUG = [p for p in LEADSET if p.endswith("@b") or p == "HD-748"]; ROTOR = of("rotor"); TURNS = [p for p in ROTOR if p != "R-08"]; HANGS = [p for p in FAN if p != "HD-796"]
I = kit.I3                                                    # moves carry it, so that every piece goes the same way
def push(t): return I, (0, .05*(1-t), 0)
def couple(t):
    """The coupling ring: pushed on with its studs in the straight tracks, turned to the right, let go: the spring clicks it back 2 mm."""
    a, b, c = min(1, t/.5), max(0, min(1, (t-.5)/.4)), max(0, (t-.9)/.1); return turned(NECK, Y, COUPLE*(1-b), (0, .05*(1-a)-.002*(1-c), 0))
COUPLE = TURN*1.0
SUB = Sub("wiring", "Head wiring", (731, 799), [-.62, .30, -.64, .74, 15.40, 16.42], pages, P, fits=FITS, fixed=FRAME, view=(-140, 28),
    loads=[("the neck plug", "plugin", pl(PLUG), [(0, .05, 0)]), ("socket and head cable", "run", pl(LEADSET), [(0, 0, .3)]), ("the signal box", "mount", pl(BOX), [(0, 0, .3)]), *[(f"board {i+1}", "boards", [q for q in pl(CARD) if abs((q.lo[0]+q.hi[0])/2-.01-x) < .025], [(0, 0, .28)]) for i, x in enumerate(CARDS)], ("the power module", "boards", pl(POWER), [(0, 0, .28)]), ("the fan's housing", "fanon", pl([p for p in FAN if p not in TURNS]+["HD-794"]), [(0, -.1, 0)]), ("the fan's rotor", "rotor", pl(TURNS), [(0, -.08, 0)])],
    moves=[("neck plug, pushed in", [p for p in PLUG if p not in RINGSET+["HD-731"]], push, RINGSET+["HD-731"]), ("coupling ring, pushed, turned, clicked", RINGSET, couple, ["HD-737", "HD-738", "HD-741"]),
           ("box plug, pushed in", BPLUG, lambda t: (I, (-.05*(1-t), 0, 0)), ["HD-747", "HD-776"]), ("boards, slid in", CARD, lambda t: (I, (0, 0, .28*(1-t))), of("lid")), ("power module, slid in", POWER, lambda t: (I, (0, 0, .28*(1-t))), of("lid")+["H-06016@k"]),
           ("rotor, pushed in", TURNS, lambda t: (I, (0, -.08*(1-t), 0)), ["R-08", *of("fanon")]), ("fan, brought to the box", HANGS+["HD-794"], lambda t: (I, (0, -.10*(1-t), 0)), ["HD-795", "HD-796", *of("mount", "run"), *LEADSET]), ("fan, turning", ROTOR, lambda t: turned(FC(0), Y, 72*t)), ("signal box, set on its shelf", [*BOX, *CARD, *POWER, *FAN, "HD-794"], lambda t: (I, (0, 0, .25*(1-t))), [*of("mount", "run"), *LEADSET])],
    borne={"HD-731", "HD-747"})                               # cables: they bend, and lie on the bench or in their clips
class Union:
    def __init__(s, pns): s.Q = pl(pns)
    def depth(s, p): return max(q.depth(p) for q in s.Q)
def more():
    bad = []; by = {p.pn: p.placed for p in P}; say = lambda t, hit: (print(f"  {'FAIL' if hit else 'ok  '} {t}"+(f": {hit}" if hit else "")), hit and bad.append(t))
    # Both cable ends are built loose before the plug is pushed into the
    # mounted socket. Check sliding the keyed sleeve and mating separately.
    grip, = pl(["HD-741"])
    for title, others, travel in [("grip slides along shell key", ["HD-737"], .09),
                                  ("grip clears socket and insert", ["HD-742", "HD-743"], .05)]:
        say(title, [(q.key, i) for q in pl(others) for i in range(21)
                    if kit.meet(grip, q, (0, travel*i/20, 0), 500)])
    say("neck plug finds its socket: five pins and the key", kit.reaches(Union(["HD-735", "HD-736"]), Union(["HD-743", "HD-744"]), NECK, neg(Y)))
    say("box plug finds its inlet: five pins and the key", kit.reaches(Union(["HD-735@b", "HD-736@b"]), Union(["HD-743@i", "HD-744@i"]), INLET, X, side=Y))
    say("the plug goes in one way only (tried at 72, 144, 216, 288 and 180 degrees)", [a for a in (72, 144, 180, 216, 288) if not any(kit.meet(q.moved(turned(NECK, Y, a)), r, (0, 0, 0)) for q in pl(["HD-736"]) for r in pl(["HD-743"]))])
    say("nothing on the neck plug is wider than 90 mm", [q.key for q in pl(PLUG) if q.key != "HD-731" and max(q.hi[0]-q.lo[0], q.hi[2]-q.lo[2]) > .0902])
    say("pairs left to the hand on their way are clear at rest", sorted({f"{a} and {b}: {v*1000:.1f} mm" for a, b in STATIC for q in by[a] for r in by[b] if (v := kit.meet(q, r))}))
    for name, left, R in (("neck cable", LEFT1, R1), ("head cable", LEFT2, R2)): say(f"{name}: tightest bend {R*1000:.0f} mm, {R/(2*CORE):.1f} times its thickness; shortest straight between bends {min(left)*1000:.0f} mm", min(left) < 0 or R < 10*CORE)
    pts = [tuple(a+(b-a)*k/12 for a, b in zip(p, q)) for p, q in zip(PATH1, PATH1[1:]) for k in range(13)]
    g = min(math.dist(p, (x, y, min(max(p[2], 15.43), 15.83))) for p in pts for x, y in SCREWS)-CORE-.035; say(f"neck cable stays {g*1000:.0f} mm from the neck screws' tubes", g < .02)
    g = min(.060-math.hypot(p[0], p[1])-CORE for p in pts if p[2] <= 15.62); say(f"and {g*1000:.0f} mm from the hub's bore; its highest point is {(16.14-max(p[2] for p in pts)-CORE)*1000:.0f} mm under the bridge, its foremost at Y{max(p[1] for p in pts)+CORE:+.3f}", g < .005)
    near = lambda g: math.hypot(max(g.lo[0], min(0, g.hi[0])), max(g.lo[1], min(0, g.hi[1])))            # its corner nearest to the middle
    low = sorted({p.pn for p in P if p.pn not in PLUG+["HD-747"] for q in p.placed for g in (p.add if q.plain and not any(q.off) else [q]) if g.lo[2] < 16.120 and near(g) < .45})
    p2 = [tuple(a+(b-a)*k/12 for a, b in zip(p, q)) for p, q in zip(PATH2, PATH2[1:]) for k in range(13)]; g = min(math.hypot(p[0], p[1])-CORE for p in p2 if p[2] < 16.13)
    say(f"hands' room at the neck screws: head cable {g*1000:.0f} mm from the middle, nothing else within 450", low or g < .45)
    hit = [f"{q.key} into {r.key} at {k}" for q0 in pl(["HD-782"]) for k in range(13) for r in pl(["HD-780", "HD-755", "HD-781"]) for m in [((q0.lo[0]+q0.hi[0])/2, -.125, 0)] for q in [q0.moved(turned(m, Z, 90, (0, 0, .005*k)))] if kit.meet(q, r)]; say("the lid's knobs drop through their slots before the quarter turn", hit)
    hit = [f"{q.key} into {r.key} with {dx*1000:+.0f}, {dz*1000:+.0f}" for dx in (-.0018, .0018) for dz in (-.0018, .0018) for y in (0, -.0015) for q0 in pl(["HD-771", "HD-772"]) for q in [q0.moved((dx, y, dz))] for r in pl(["HD-770", "HD-774"]) if kit.meet(q, r) > .0002]; say("the floating socket gives 1.8 mm sideways and up and down, and 1.5 back", hit)
    b = kit._Wall(BRIDGE_ROOM, "bridge"); say("the bridge slides in over plug, cables and socket nose", sorted({q.key for p in P for q in p.placed for k in range(26) if kit.meet(q, b, (0, -.02*k, 0))}))
    say("every thread asked of the frame has its screw, and every screw on the stand its thread", len(HOLES)-sum(len(p.placed) for p in P if p.page in ("mount", "run") and p.pn[:2] in ("H-", "L-"))+1)
    for part in dict.fromkeys(h[0] for h in HOLES): print(f"       {part}: "+"; ".join(f"{th} {d*1000:.0f} deep at ({p[0]:+.3f}, {p[1]:+.3f}, {p[2]:.3f})" for q, p, n, th, d in HOLES if q == part))
    return bad
def pictures(apart):
    from PIL import Image
    T = lambda pns: {p.pn for p in P if p.pn in pns}; f = os.path.join(kit.HERE, f"wiring-{'apart' if apart else 'together'}.jpg"); ims = []; k = 1 if apart else 0
    lamps = ["HD-778"]
    if apart: S = [("Neck plug", T(PLUG)-{"HD-731"}, (-62, 22), True), ("Neck socket, head cable", T(LEADSET+of("run")), (-128, 24), True), ("Signal box", T([p for p in BOX if p != "HD-795"]+CARD+POWER+of("mount")), (-38, 20), True), ("Fan", T(FAN+["HD-794", "HD-795"]), (-52, 18), True)]
    else: S = [("Neck plug in its socket", T(PLUG+LEADSET+of("run")), (-38, 24), False), ("Signal box and fan, lid off", T(BOX+CARD+POWER+FAN+["HD-794"]+of("mount"))-{"HD-780", "HD-781", "HD-782", "HD-783"}, (-40, 42), False), ("Signal box from behind", T(BOX+CARD+POWER+FAN+["HD-794"]+of("mount", "run")+LEADSET), (-140, 26), False), ("All of it at its place, with hub, shelf and post", {p.pn for p in P}, (-52, 34), False)]
    for i, (t, on_, v, nm) in enumerate(S):
        extra = [(fc[1] if fc[0] == "soft" else fc, kit.COL["ghost"]) for w in (FRAME[1], FRAME[10], FRAME[11], FRAME[12]) for fc in w.faces] if not apart and i == 3 else ()
        kit.draw(SUB, f, k, only=on_, view=v, names=nm, title=t, size=(1400, 1050), extra=extra, fit=.62 if apart else .9); ims.append(Image.open(f).copy())
    out = Image.new("RGB", (2800, 2100)); [out.paste(m, (1400*(i % 2), 1050*(i//2))) for i, m in enumerate(ims)]; out.save(f, quality=82)
if __name__ == "__main__":
    kit._turn(); part = [("neck plug", PLUG), ("neck socket, head cable, clips", LEADSET+of("run")), ("signal box", BOX+CARD+POWER+of("mount")), ("fan", FAN+["HD-794"])]
    for n, s in part: ps = [p for p in P if p.pn in s]; print(f"  {n}: {sum(len(p.placed) for p in ps)} pieces, {len({kit.short(p.pn) for p in ps if p.pn.startswith('HD-')})} own numbers, {sum(kit.weight(p)*len(p.placed) for p in ps):.1f} kg")
    extra = [] if kit.ONLY else more()
    if "draw" in sys.argv: pictures(True); pictures(False)
    bad = kit.check(SUB); kit.table(SUB); sys.exit(bool(bad or extra))
