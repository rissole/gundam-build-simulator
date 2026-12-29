#!/usr/bin/env python3
"""What holds the face: two hinge lugs on the robot's right, with stop and detent, and two catches on its left that shut by themselves. Robot axes, metres.
A catch: the pin comes along its arc, pushes the open jaw round, the jaw closes in front of it and the sprung pawl drops behind the jaw's tooth. Yellow knob: the pawl lifts, the jaw springs open.
The same catch twice, on two seats. Own checks at the end (`more`). How it works and the pages: latch.md."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit
from kit import Page, Piece, Sub, ball, box, chunk, hexa, prism, rod, turned
Z, DOWN, FRONT, BACK = (0, 0, 1), (0, 0, -1), (0, 1, 0), (0, -1, 0)
POST = .410                                               # the front posts' front faces
ARC = 1.540                                               # from the hinge line to the catch's pin
HINGE = (.770, .470)
A = (-.728, .470)                                         # the jaw turns here ...
B = (-.6855, .4585)                                       # ... and the pawl here
FC, MC = 16.207, 16.0175                                  # undersides of the faceplate's and the mask's catch; each 51 high
HIGH, PL = .051, .006                                     # a catch, and its side plates
WORK = (.0145, .0365)                                     # jaw and pawl, above the underside
# --- what moves in the game, 0 to 1 ----------------------------------------------------------------------------------
JAW_OPEN, RIDE, LIFT = 50, 14.5, 22                       # degrees: the jaw waiting open; the pawl riding on the jaw's rim; the pawl lifted by the knob
def JAW(t): return turned((*A, 0), Z, -JAW_OPEN*(1-t))    # 0 open, 1 shut round the pin
def PAWL(t): return turned((*B, 0), Z, -LIFT*t)           # 0 dropped in behind the tooth, 1 lifted by the yellow knob; RIDE/LIFT while it rides on the rim
SNAP = .0010                                              # the pawl drops when the pin is this far from home
def theta(d): return math.degrees(math.asin(d/ARC))       # degrees the half still stands open when its pin is d in front of home
def jaw_at(d):
    """JAW's t for a pin d in front of home: the pin lies in the jaw's slot and turns it."""
    a = math.radians(theta(d)); x, y = HINGE[0]-ARC*math.cos(a), HINGE[1]+d; return 1-min(JAW_OPEN, math.degrees(math.atan2(y-A[1], A[0]-x)))/JAW_OPEN
def pawl_at(d): return RIDE/LIFT if d > SNAP else 0
def SPRUNG(t): return (0, 0, -.0045*t)                    # the detent's plunger: 0 up, 1 pressed down by the fork's arm
# The catch that holds the mask open, under the fork's lower arm. Written in the open arm's own axes: e along its inboard side, d square to that side, away from it: the way the arm pushes when the mask wants to shut
STOPS, ARM_D = 94.18, .0327                                  # the mask at rest against the stop rod; that side of the arm lies this far from the hinge line
_e = math.radians(39.07); E, D = (math.cos(_e), math.sin(_e), 0), (-math.sin(_e), math.cos(_e), 0)
def he(e, d): return (HINGE[0]+e*E[0]+d*D[0], HINGE[1]+e*E[1]+d*D[1])
HP, HZ = -.040, 15.930                                    # the hold-open hook's pivot lies along d, at this e and height
HOLD_LIFT, HOLD_RIDE, HOLD_SNAP = 13, 10.6, 93.5          # degrees: tab pressed home; nose under the arm; the mask's angle at which the nose is free to spring up
def HOLD(t): return turned((*he(HP, 0), HZ), D, HOLD_LIFT*t)      # 0 dropped in behind the arm, 1 lifted out of its way by the yellow tab (the tab goes down, the nose with it)
def hold_at(o):
    """The mask opening. HOLD's t for it o degrees open: up while the arm hasn't come yet, pressed down along the nose's slope from 22 to 54 degrees, riding under the arm, and snapped in at 93.5."""
    return 0 if o >= HOLD_SNAP else HOLD_RIDE/HOLD_LIFT*min(1, max(0, (o-22)/32))
# Pressed home the tab clicks and stays down by itself (t 1): a sprung ball in the lug finds a dimple in the hook. The mask, nearly shut, pushes back the horn on the hook's shaft: the ball leaves the dimple and the spring throws the hook up
CLICK, BALL, HORN = (.000, 15.907), .004, .002           # the ball's place, along e and in height, and its radius; the horn's face, from the pivot along e
KNOCK, FREE = (11.0, 8.7), 1.9                             # degrees the mask still stands open when its arm meets the horn, and when the hook is thrown up; degrees the hook has to turn for that
def mount_at(distance):
    """Let the tab rise under the approaching fork from 12 to 2 mm out."""
    return min(1, max(0, (distance-.002)/.010))

def shut_at(o):
    """The mask shutting after the tab was pressed: down until the arm meets the horn, then pushed out of its click, then up at once."""
    return 0 if o < KNOCK[1] else 1-FREE/HOLD_LIFT*min(1, max(0, (KNOCK[0]-o)/(KNOCK[0]-KNOCK[1])))
# --- lists for others ------------------------------------------------------------------------------------------------
RIGHT = [(.721, z) for z in (15.808, 15.850, 15.978, 16.112)]+[(.721, 16.178), (.721, 16.290), (.721, 16.352), (.768, 16.352)]
LEFT = [(-x, z) for z in (15.950, 16.120, 16.172, 16.305) for x in (.721, .769)]
TAPS = [("front post, right" if x > 0 else "front post, left", (x, POST, z), FRONT, "M8", .034) for x, z in RIGHT+LEFT]
MEETS = [("latch", "HD-544", "face", f, "the fork's arm presses the sprung plunger down as it passes") for f in ("HD-302", "HD-312")]
P = []
def add(*a, **k): P.append(Piece(*a, **k)); return P[-1]
def at(u, v): return (A[0]+u, A[1]+v)                     # a place in plan, from the jaw's middle
def pol(deg, r): return at(r*math.cos(math.radians(deg)), r*math.sin(math.radians(deg)))
def up(q, z, h, r, r0=0, m=20): return rod((*q, z), Z, h, r, r0, m=m)
def screw6(q, z, l): return [up(q, z-.004, .004, .0052, m=14), up(q, z-.004-l/1000, l/1000+.0005, .003, m=12)]
def hole6(q, z): return [up(q, z-.0041, .02, .0056, m=14), up(q, z-.06, .08, .0033, m=12)]
# ==== the catch ======================================================================================================
PLAN = [[(-.070, -.040), (.0555, -.040), (.0555, -.0133), (-.070, -.0133)], [(-.029, -.014), (.0555, -.014), (.0555, .008), (.034, .052), (.008, .055), (-.022, .050), (-.029, .030)],
        [(-.070, -.014), (-.0555, -.014), (-.0555, .022), (-.062, .036), (-.070, .036)]]          # a side plate: heel, body, and the outer cheek of the mouth the pin runs into
S2 = pol(63.8, .046); HEEL = [at(-.063, -.0345), at(.0475, -.0345)]                 # the front spacer and the heel's two screws
TOOTH, LO, HI = 40, .021, .030                            # the jaw's tooth: its angle when shut, the rim below and above it
PEGS = [pol(135, .040), at(.027, .0125)]                  # where the spring hooks on: jaw, pawl
def lockhole(z): return rod((-.745, .4235, z+HIGH/2+(-.03 if z > 16.1 else .03)), Z if z > 16.1 else DOWN, .20, .0041, m=14)      # the lock pin's: the faceplate's from above, the mask's from below
def catch(z, tag, p1, p2, first):
    w0, w1, top, zc = z+WORK[0], z+WORK[1], z+HIGH, z+HIGH/2; lab = dict(label=first); down = [(0, 0, .055)]; k = lambda n: f"{n}{tag}"
    side = lambda a, b: [prism([at(*q) for q in o], "z", a, b) for o in PLAN]
    add(k("HD-551"), "Lower side plate", p1, side(z, z+PL), "Carries jaw and hook from below; its mouth leads the pin in", "Four screws in its threads", "It lies on the bench", way=down, apart=(0, 0, .16), mat="dark", made="steel plate 6 mm, sawn and drilled",
        cut=[up(A, z-.01, .03, .004, m=12), up(B, z-.01, .03, .0102)]+[up(q, z-.01, .03, .003, m=12) for q in (S2, *HEEL)], **lab)
    add(k("HD-552"), "Heel with its dovetail", p1, [box(at(-.070, 0)[0], at(.0555, 0)[0], .430, .441, z+PL, top-PL), chunk([(x, y, zc+s*h) for x in (-.779, -.700) for y, h in ((.4305, .0110), (.418, .0150)) for s in (1, -1)])],
        "Holds the plates apart and slides into the seat", "Two long screws through both plates", "It stands on the lower plate", way=[(.13, 0, 0)], apart=(0, 0, .16), mat="frame", made="steel, milled", cut=[up(q, z, .06, .0033, m=12) for q in HEEL]+[lockhole(z)], **lab)
    add(k("HD-553"), "Sleeve", p1, [up(A, z+PL, HIGH-2*PL, .008, .0042)], "The jaw turns on it; it keeps the plates apart", "Squeezed between the plates by a screw", "It stands on the plate, over the thread", way=down, apart=(0, 0, .16), carry="pocket", mat="steel", made="steel, hardened and ground", **lab)
    jaw = [prism([A]+[pol(a, HI) for a in (TOOTH, 60, 80, 100, 124)], "z", w0, w1), up(A, w0, w1-w0, LO, m=28), up(A, z+PL+.0003, HIGH-2*PL-.0006, .0135),
           prism([at(-.0092, .0137), at(-.0589, .0137), at(-.0635, .0176), pol(155, .0665), pol(140, .066), pol(124, .060)], "z", w0, w1),
           prism([at(-.008, -.0137), at(-.0665, -.0137), at(-.064, -.023), at(-.050, -.0275), at(-.010, -.0205)], "z", w0, w1)]
    add(k("HD-554"), "Jaw", p1, jaw, "The pin pushes its rear finger round; its front finger closes in front of the pin", "Turns on the sleeve", "The sleeve", way=down, apart=(0, 0, .16), mat="steel", made="tool steel, hardened, polished", cut=[up(A, z, .06, .0102), up(PEGS[0], w0+.008, .03, .002, m=12)], **lab)
    add(k("HD-555"), "Jaw bush", p1, [up(A, z+PL+.0003, HIGH-2*PL-.0006, .0102, .0082)], "Lets the jaw turn easily", "Pressed into the jaw", "Its bevel finds the bore", way=down, apart=(0, 0, .16), carry="pocket", tool="vice", mat="brass", made="bronze, turned", **lab)
    add("D-04016@"+("j2" if tag else "j1"), "Spring peg", p1, [up(PEGS[0], w0+.0085, .016, .002, m=12)], "The spring hooks on it", "Pressed in", "Its hole", way=[(0, 0, .055)], apart=(0, 0, .10), carry="pocket", tool="mallet", mat="steel", made="steel pin, 4 mm", **lab)
    C = pol(TOOTH, .0255); d = kit._unit((B[0]-C[0], B[1]-C[1], 0)); n = (-d[1], d[0]); sw = lambda s, r: (B[0]+s*r*n[0], B[1]+s*r*n[1])
    add(k("HD-556"), "Catch hook", p2, [prism([pol(TOOTH-.8, .0217), pol(TOOTH-.8, .0315), sw(1, .0105), sw(-1, .0055)], "z", w0, w1), up(B, z+PL+.0003, HIGH-2*PL-.0006, .0115), up(B, z, HIGH, .0100)], "Drops behind the jaw's tooth, and the jaw can't go back",
        "Its two journals turn in the side plates", "Its journal in the lower plate", way=down, apart=(0, 0, .16), mat="yellow", made="tool steel, hardened", cut=[hexa((*B, z-.01), Z, .08, .0124), up(PEGS[1], w0+.008, .03, .002, m=12)], **lab)
    add("D-04016@"+("p2" if tag else "p1"), "Spring peg", p2, [up(PEGS[1], w0+.0085, .016, .002, m=12)], "The spring's other end", "Pressed in", "Its hole", way=[(0, 0, .055)], apart=(0, 0, .10), carry="pocket", tool="mallet", mat="steel", made="steel pin, 4 mm", label=False)
    a, b = [(*q, z+.0405) for q in PEGS]; u = kit._unit([q-p for p, q in zip(a, b)]); L = math.dist(a, b)
    add(k("HD-557"), "Jaw spring", p2, [rod((*q, z+.0397), Z, .0016, .0038, .0021, m=14) for q in PEGS]+[rod(tuple(p+.0036*c for p, c in zip(a, u)), u, L-.0072, .0036, .0024, m=14)], "One spring for two jobs: pulls the jaw open and the hook in", "Its hooks on the two pegs", "Its hooks",
        way=[(0, 0, .055)], apart=(0, 0, .12), carry="pocket", tool="spring hook", mat="brass", made="spring steel wire 1.2 mm", **lab)
    add(k("HD-558"), "Front spacer", p2, [up(S2, z+PL, HIGH-2*PL, .0055, .0033, m=16)], "Third leg between the plates", "Squeezed by its screw", "It stands over its thread", way=down, apart=(0, 0, .16), carry="pocket", mat="steel", made="steel, turned", **lab)
    add(k("HD-559"), "Rubber ring", p2, [up(S2, w0, w1-w0, .0080, .0055, m=16)], "The open jaw lands on it", "Pushed over the spacer, a tight fit", "The spacer", way=down, apart=(0, 0, .16), carry="pocket", mat="rubber", made="rubber, moulded", **lab)
    add(k("HD-560"), "Upper side plate", p2, side(top-PL, top), "Shuts the works in; you watch the tooth through its window", "Four long screws", "It lies on heel, sleeve and spacer", way=down, apart=(0, 0, .16), mat="dark", made="steel plate 6 mm, sawn and drilled",
        cut=[up(A, top-.0045, .02, .0070), up(A, top-.02, .03, .0045), up(B, top-.02, .04, .0102), up(pol(36, .0275), top-.02, .04, .0080, m=24)]+[c for q in (S2, *HEEL) for c in hole6(q, top)], **lab)
    add("L-08045@"+("c2" if tag else "c1"), "Cap screw M8 x 45, low head", p2, [up(A, top-.0044, .0044, .0065, m=16), up(A, top-.0494, .0455, .004, m=12)], "Squeezes the sleeve", "Thread in the lower plate", "Its thread", way=[(0, 0, .055)], apart=(0, 0, .14), carry="pocket", tool="driver", mat="steel", label=False)
    add("L-06045@"+("c2" if tag else "c1"), "Cap screw M6 x 45, low head", p2, screw6(S2, top, 45), "Pulls both plates together", "Thread in the lower plate", "Its thread", way=[(0, 0, .055)], apart=(0, 0, .14), at=[(q[0]-S2[0], q[1]-S2[1], 0) for q in (S2, *HEEL)], carry="pocket", tool="driver", mat="steel", label=False)
catch(FC, "", "jaw", "pawl", True)
catch(MC, "@2", "second", "second", False)
# ==== hinge lugs =====================================================================================================
hx = lambda u, v: (HINGE[0]+u, HINGE[1]+v)
ROD = hx(.02677, .02653)                                  # the stop rod, inside the ring that the mask's folded edge sweeps
SPR = {"f": hx(-.0154, .0380), "m": hx(-.0130, .0389)}     # the detents: at the stop the nose is still 1 mm down and pushes the half against the rod. The two forks' arms slant differently
EYE = .032
def lug(z0, z1, foot, horn, wide=None):
    """A foot on the post, a rib behind it, a neck that comes at the eye from inboard, and the horn for click pin and stop rod."""
    h0, h1 = horn; s = [box(.672, .729, POST, .422, *foot), box(.672, .700, .4215, .465, *foot), prism([(.672, .4215), (.700, .4215), (.712, .4438), (.712, .497), (.672, .497)], "z", z0, z1),
         prism([(.7115, .4438), (.750, .4455), (.758, .4960), (.7115, .497)], "z", z0, z1), up(HINGE, z0, z1-z0, EYE, m=36)]
    s += [prism([hx(0, .010)]+[hx(.0515*math.cos(math.radians(a)), .0515*math.sin(math.radians(a))) for a in (90, 97, 104, 112, 120, 128)]+[hx(-.024, .012)], "z", h0, h1),
          prism([hx(.004, .005), hx(.0318, .004), hx(.0330, .0269), hx(.0305, .0320), hx(.0240, .0350), hx(.0030, .0450)], "z", h0, h1)]
    return s+([box(.672, .790, POST, .422, *wide)] if wide else [])
def bushbore(z0, z1): return [up(HINGE, z0-.01, z1-z0+.02, .0166, m=28), up(HINGE, z0-.01, .0120, .0243, m=28)]
def sprbore(q, h1, h0): return [up(q, h1-.0140, .03, .0067, m=16), up(q, h0-.045, h1-.0140-h0+.045, .0080, m=16)]
def headed(x, z, face): return [rod((x, face-.0046, z), FRONT, .06, .0072, m=16), rod((x, .40, z), FRONT, .05, .0045, m=12)]
FL, ML, MH = (16.207, 16.258), (15.997, 16.089), (16.038, 16.089); IN = [(0, .25, 0)]
add("HD-541", "Faceplate hinge lug", "lugs", lug(*FL, (16.160, 16.372), FL, (16.325, 16.372)), "Carries the faceplate: a foot on the post, a neck round behind the mask's edge, an eye for the pin", "Four sunk screws into the post", "It lies on the bench", way=IN, mat="frame", made="steel, forged and milled",
    cut=bushbore(*FL)+sprbore(SPR["f"], FL[1], FL[0])+[up(ROD, 16.1, .3, .0046, m=14)]+[c for q in RIGHT[4:] for c in headed(*q, .422)])
# the hold-open catch's seat, forged on: a root in front of the foot's rib, a floor, a rear ear, and a front wall that backs the pawl right behind its nose
DZ, DT, SPE = 15.872, 15.942, (.000, .0445)               # underside and top; the pawl's spring in e, d
# Clip the outboard corner of the back wall under the folded mask return.
# Keep the entire bearing face at d = 56.5 mm and the click bore.

hold_seat = [prism([(.672, .420), (.712, .420), he(-.052, .017), he(-.052, .031), he(-.052, .075), (.672, .485)], "z", DZ, HZ-.0005), prism([he(-.056, .017), he(-.028, .017), he(-.028, .031), he(-.056, .031)], "z", DZ, DT),
             prism([he(-.056, .0315), he(.011, .0335), he(.011, .060), he(-.056, .060)], "z", DZ, DZ+.012), *[prism([he(a, .0565), he(b, .0565), he(min(b, .015), .075), he(a, .075)], "z", DZ, t) for a, b, t in ((-.056, .023, 15.9195), (-.056, -.0295, DT), (.0035, .023, DT))], prism([he(-.010, .074), he(.010, .074), he(.010, .082), he(-.010, .082)], "z", DZ+.016, 15.9195)]
add("HD-542", "Mask hinge lug", "lugs", lug(*ML, (15.790, 16.130), MH)+[up(SPR["m"], ML[0], MH[0]-ML[0]+.001, .0115)]+hold_seat, "Carries the mask, three times as heavy: a longer foot, a taller eye, and below it the seat of the catch that holds it open", "Four sunk screws into the post", "It lies on the bench", way=IN, mat="frame", made="steel, forged and milled",
    cut=bushbore(*ML)+sprbore(SPR["m"], MH[1], ML[0])+[rod((*he(HP, 0), HZ), D, .10, .0051, m=16), up(he(*SPE), DZ+.008, .02, .0062, m=16), rod((*he(CLICK[0], .055), CLICK[1]), D, .03, .0037, m=16), rod((*he(CLICK[0], .0570), CLICK[1]), D, .03, .0043, m=16)]+[up(ROD, 16.0585, .1, .0046, m=14), up(ROD, 16.030, .05, .004, m=12)]+[c for q in RIGHT[:4] for c in headed(*q, .422)])
def bush(z, d): return [rod((*HINGE, z), (0, 0, d), .0018, .024, .0127, m=28), rod((*HINGE, z), (0, 0, -d), .0234, .0165, .0127, m=28)]
add("HD-543@t", "Flanged bush", "lugs", bush(FL[1], 1), "The fork's upper arm turns on its flange", "Pressed into the eye", "Its bevel finds the bore", way=[(0, 0, .05)], apart=(0, 0, .12), at=[(0, 0, 0), (0, 0, ML[1]-FL[1])], carry="pocket", tool="vice", mat="brass", made="bronze with a slippery lining")
add("HD-543@b", "Flanged bush", "lugs", bush(FL[0]+.0020, -1), "Steadies the pin at the lower end; its flange lies in a recess", "Pressed into the eye", "Its bevel finds the bore", way=[(0, 0, -.05)], apart=(0, 0, -.12), at=[(0, 0, 0), (0, 0, ML[0]-FL[0])], carry="pocket", tool="vice", mat="brass", made="bronze with a slippery lining", label=False)
t0, SP = FL[1], SPR["f"]; two = [(0, 0, 0), (SPR["m"][0]-SP[0], SPR["m"][1]-SP[1], MH[1]-FL[1])]
add("HD-544", "Click pin", "lugs", [ball((*SP, t0-.0005), .0065, n=10), up(SP, t0-.0135, .0130, .0065, m=16), up(SP, t0-.0178, .0038, .0078, m=16)], "Its round nose stands 6 mm out of the lug: the fork's arm presses it down, and it springs up behind the arm", "Its collar can't pass the bore's step", "A finger", way=[(0, 0, -.10)], at=two, carry="pocket", mat="steel", made="steel, hardened, polished")
LOW = MH[0]-ML[0]                                         # the mask's bore goes on down past the horn: room for its longer spring
add("HD-545", "Click spring", "lugs", [up(SP, t0-.0428, .0249, .0062, .0039, m=16)], "Pushes the faceplate's click pin up, 257 N", "Squeezed by the plug", "A finger", way=[(0, 0, -.10)], carry="pocket", mat="steel", made="spring steel wire 2.3 mm, six turns")
m_ = tuple(a+b for a, b in zip((*SP, t0), two[1]))
add("HD-568", "Long click spring", "lugs", [up(m_[:2], m_[2]-.0428-LOW, .0249+LOW, .0068, .0040, m=16)], "Pushes the mask's click pin up, 420 N", "Squeezed by the plug", "A finger", way=[(0, 0, -.10)], carry="pocket", mat="copper", made="spring steel wire 2.8 mm, copper-plated, sixteen turns")
add("HD-546", "Threaded plug M16", "lugs", [up(SP, t0-.0505, .0076, .0079, m=16)], "Closes the bore and loads the spring", "Thread", "Its thread", way=[(0, 0, -.10)], at=[two[0], tuple(a-b for a, b in zip(two[1], (0, 0, LOW)))], cut=[hexa((*SP, t0-.0515), Z, .0055, .008)], carry="pocket", tool="hex key", mat="dark", made="steel, hexagon socket")
# ==== the catch that holds the mask open =============================================================================
quad = lambda pts, z0, z1: prism([he(*q) for q in pts], "z", z0, z1)
NOSE = 15.957                                             # its top; the arm's underside is at 15.945
pawl_ = [rod((*he(HP, .0325), HZ), D, .0233, .010, m=24), quad([(HP, .0332), (.040, .0332), (.040, .0345), (.036, .0405), (.030, .049), (.022, .0555), (HP, .0555)], 15.912, DT),
         quad([(-.0565, .0335), (HP, .0335), (HP, .0553), (-.0565, .0553)], HZ, HZ+.006),                                          # the heel: it lies on the lug's root and stops the nose
         chunk([(*he(e, d), 15.9415) for e, d in ((-.0044, .0332), (.0095, .050), (.029, .050), (.036, .0405), (.040, .0332))]+[(*he(e, d), NOSE) for e, d in ((.024, .0332), (.0276, .0375), (.0375, .0375), (.040, .0332))]),      # the nose: square towards d, a long slope where the arm comes, a short one to the front
         quad([(-.027, .050), (.001, .050), (.001, .107), (-.027, .107)], 15.934, DT), quad([(-.027, .102), (.001, .102), (.001, .107), (-.027, .107)], 15.924, DT),
         quad([(HP-.007, .036), (HP+HORN, .036), (HP+HORN, .054), (HP-.007, .054)], HZ+.004, HZ+.042),                          # the horn: the shutting mask's arm pushes it back
         quad([(-.006, .0508), (.012, .0508), (.012, .0559), (-.006, .0559)], 15.901, DT-.004)]                                   # the cheek the click ball runs on
FACE = .0559                                              # that cheek's face, along d
def pressed(e, z): R, t = HOLD(1); q = [a-b for a, b in zip((*he(e, 0), z), t)]; return tuple(sum(R[i][k]*q[i] for i in range(3)) for k in range(3))      # the place on the hook, drawn up, that lies here when the tab is down
DIM = pressed(*CLICK); DIM = tuple(a+FACE*b for a, b in zip(DIM, D))
IN_ = lambda l, h=0: (l*E[0], l*E[1], h)
add("HD-549", "Hold-open spring", "hold", [up(he(*SPE), DZ+.0082, .0396, .0055, .0043, m=16)], "Pushes the hold-open hook's nose up, 15 N", "Caught between two pockets, in lug and hook", "It stands in the lug's pocket", way=[IN_(.12, .012), (0, 0, .012)], apart=IN_(.12, -.03), carry="pocket", mat="brass", made="spring steel wire 1.2 mm, fifteen turns")
add("HD-548", "Hold-open hook", "hold", pawl_, "Snaps up behind the fork's arm when the mask is open: the mask can't swing back. Press its tab and it lets go", "Turns on its pivot pin; its heel stops it on the lug", "It lies on its spring", way=[IN_(.14, .023), (0, 0, .023)], apart=IN_(.17, .03), mat="yellow", made="tool steel, hardened",
    cut=[rod((*he(HP, 0), HZ), D, .10, .0052, m=16), up(he(*SPE), 15.90, .020, .0062, m=16), rod(tuple(a+.0003*b for a, b in zip(DIM, D)), tuple(-c for c in D), .0030, .0030, r2=.0001, m=16)])
add("HD-569", "Pivot pin", "hold", [rod((*he(HP, .0105), HZ), D, .0645, .005, m=20), rod((*he(HP, .0752), HZ), D, .004, .008, m=20)], "The hold-open hook turns on it", "Its head on one side, a spring ring on the other", "Both ears of the lug", way=[tuple(.09*c for c in D)], cut=[rod((*he(HP, .0149), HZ), D, .0011, .0056, .0043, m=16)], carry="pocket", mat="steel", made="steel, hardened and ground, 10 mm")
add("R-10", "Spring ring 10", "hold", [rod((*he(HP, .0150), HZ), D, .0009, .0068, .0043, m=16)], "Keeps the pivot pin in", "Springs into its groove", "Springs into its groove", way=[tuple(-.012*c for c in D)], apart=tuple(-.05*c for c in D), carry="pocket", tool="ring pliers", mat="steel", made="spring steel", label=True)
BD = FACE+.00295                                          # the ball's middle, along d, lying in the dimple
back = [tuple(.05*c for c in D)]; cq = lambda d: (*he(CLICK[0], d), CLICK[1])
add("B-008", "Steel ball 8", "hold", [ball(cq(BD), BALL, n=10)], "Clicks into the hook's dimple when the tab is pressed home, and holds it down", "The bore's narrow mouth keeps it in", "The bore", way=back, apart=tuple(.05*c for c in D), carry="pocket", mat="steel", made="steel, hardened, polished")
add("HD-550", "Ball spring", "hold", [rod(cq(BD+.0032), D, .0735-BD-.0032, .0036, .0025, m=16)], "Pushes the ball out, 45 N", "Squeezed by the set screw", "The bore", way=back, apart=tuple(.08*c for c in D), carry="pocket", mat="brass", made="spring steel wire 1.1 mm, seven turns")
add("G-10008", "Set screw M10 x 8", "hold", [rod(cq(.0735), D, .008, .005, m=16)], "Shuts the bore and loads the spring", "Thread", "Its thread", way=back, apart=tuple(.11*c for c in D), cut=[hexa(cq(.0775), D, .006, .005)], carry="pocket", tool="hex key", mat="dark", made="steel, hexagon socket")
# ==== seats, and all of it on the posts ==============================================================================
def groove(z): zc = z+HIGH/2; return [chunk([(x, y, zc+s*h) for x in (-.7795, -.690) for y, h in ((.4310, .0111), (.4177, .0153)) for s in (1, -1)]), lockhole(z)]
add("HD-561", "Faceplate catch seat", "posts", [box(-.790, -.700, POST, .430, 16.150, 16.3345), box(-.722, -.6735, POST, .430, 16.3185, 16.3345), prism([(-.722, .429), (-.6735, .429), (-.6735, .468), (-.679, .4715), (-.692, .4715), (-.700, .465)], "z", 16.3185, 16.3345)],
    "A groove for the catch, and a nose above it that carries both release shafts", "Four sunk screws into the post", "Its first screw", way=IN, mat="frame", made="steel, milled", cut=groove(FC)+[up(B, 16.30, .06, .0077)]+[c for q in LEFT[4:] for c in headed(*q, .430)])
add("HD-562", "Mask catch seat", "posts", [box(-.790, -.700, POST, .430, 15.925, 16.145)], "The same groove, lower down on a taller plate", "Four sunk screws into the post", "Its first screw", way=IN, mat="frame", made="steel, milled", cut=groove(MC)+[c for q in LEFT[:4] for c in headed(*q, .430)])
for side_, Q, f in (("r", RIGHT, .422), ("l", LEFT, .430)):
    x, z = Q[0]; add(f"L-08040@{side_}", "Cap screw M8 x 40, low head", "posts", [rod((x, f-.0044, z), FRONT, .0044, .0065, m=16), rod((x, f-.0444, z), FRONT, .0405, .004, m=12)], "Holds lug or seat on the post", "Thread in the post's strip", "Its thread", way=[(0, .20, 0)], at=[(a-x, 0, b-z) for a, b in Q], carry="pocket", tool="torque wrench", mat="steel", label=side_ == "r")
for d, t, e in ((1, "f", 16.3335), (-1, "m", 15.926)):
    add(f"D-08110@{t}", "Taper pin 8 x 110", "catches", [rod((-.745, .4235, e), (0, 0, -d), .110, .004, r2=.0037, m=14)], "Goes through seat and dovetail: the catch can't slide out", "Driven into a tapered hole", "Its hole", way=[(0, 0, .14*d)], carry="pocket", tool="mallet", mat="steel", made="steel taper pin, 8 mm", label=d > 0)
# ==== releases =======================================================================================================
add("HD-563", "Mask release shaft", "catches", [rod((*B, MC-.005), Z, .004, .0100, m=20), hexa((*B, MC-.0011), Z, .0530, .012), up(B, MC+.0515, 16.3640-MC-.0515, .0040, m=16)], "Turns the mask's catch hook from above", "Its hexagon in the catch hook, its lever clamped on top", "Your other hand", way=[(0, 0, -.30)], mat="steel", made="steel, turned, milled hexagon")
add("HD-564", "Faceplate release tube", "catches", [hexa((*B, FC+.0005), Z, .056, .012), up(B, FC+.056, 16.3515-FC-.056, .0074, m=20)], "Turns the faceplate's catch hook; the mask's shaft runs through it", "Its hexagon in the catch hook, its lever clamped on top", "The nose holds it upright", way=[(0, 0, .16)], mat="steel", made="steel tube, turned, milled hexagon", cut=[up(B, FC-.01, .20, .0044, m=16)])
KN = {}
for no, name, tag, z, r, bore, ang, ln, back in (("HD-565", "Faceplate release lever", "f", 16.3348, .0135, .0076, 118, .046, 150), ("HD-566", "Mask release lever", "m", 16.3522, .0125, .0042, 187, .086, 80)):
    pt = lambda deg, u, v, w: (B[0]+u*math.cos(math.radians(deg))-v*math.sin(math.radians(deg)), B[1]+u*math.sin(math.radians(deg))+v*math.cos(math.radians(deg)), w)
    q = pt(ang, ln, 0, 0)[:2]; KN[tag] = (q, z+.012); g = ang+back; o = pt(g, r+.0055, .0082, z+.006); n = kit._unit([b-a for a, b in zip(o, pt(g, r+.0055, -.0082, z+.006))]); on = lambda s: tuple(c+s*e for c, e in zip(o, n))
    add(no, name, "catches", [up(B, z, .012, r, m=24), kit.bar(pt(ang, .006, 0, z+.006), (*q, z+.006), .014, .012), up(q, z, .012, .0095)]+[chunk([pt(g, u, v, w) for u in (.006, r+.012) for v in vs for w in (z, z+.012)]) for vs in ((.0012, .0082), (-.0082, -.0012))],
        "Pull its knob towards you: the catch hook lifts and the jaw springs open", "Clamped on its shaft by one screw", "It lies on the nose" if tag == "f" else "It lies on the lever below", way=[(0, 0, .08)], mat="yellow", made="aluminium, milled",
        cut=[up(B, z-.01, .04, bore), chunk([pt(g, u, v, w) for u in (0, .05) for v in (-.0011, .0011) for w in (z-.01, z+.03)]), up(q, z-.01, .04, .003, m=12), rod(on(-.03), n, .08, .0021, m=12)])
    add(f"H-04016@{tag}", "Cap screw M4 x 16", "catches", [rod(on(-.004), n, .0041, .0035, m=12), rod(o, n, .016, .002, m=12)], "Closes the clamp once the knob points right", "Thread in the far ear", "Its thread", way=[tuple(-.06*c for c in n)], carry="pocket", tool="driver", mat="steel", label=False)
    add(f"HD-567@{tag}", "Face release knob", "catches", [up(q, z+.0121, .022, .0085), ball((*q, z+.0341), .0085, half=Z, n=8), up(q, z+.0015, .0115, .003, m=12)], "What your fingers pull", "Screwed into the lever", "Its thread", way=[(0, 0, .06)], carry="pocket", mat="yellow", made="hard plastic on a steel stud", label=tag == "m")
# ==== the stop, last =================================================================================================
add("HD-547", "Stop rod", "stop", [up(ROD, 16.0590, 16.3180-16.0590, .0045, m=16), up(ROD, 16.0400, .0195, .004, m=12)], "Both halves come to rest against it at 95 degrees", "Its thread in the mask's lug", "The upper lug, which it goes through", way=[(0, 0, .10)], cut=[hexa((*ROD, 16.3125), Z, .02, .005)], carry="pocket", tool="hex key", mat="steel", made="alloy steel, hardened, 9 mm")
# ==== pages ==========================================================================================================
pages = [Page("lugs", "Hinge lugs", "press, then wind in", "bench", "Press in the bushes and load the click pins.", "Push a click pin down: it springs back", waits=[], extra=20),
         Page("hold", "Hold-open hook", "pin, then try the tab", "bench", "Pin the yellow hook to the mask's lug.", "Press the yellow tab: it clicks and stays down. Push its horn back: it snaps up", extra=30),
         Page("posts", "Lugs and seats", "torque", "stand", "Screw the lugs and seats to the front posts.", "Two hooks on the right, two grooved plates on the left", waits=["hold"]),
         Page("jaw", "Jaw", "press, then turn by hand", "bench", "Set the jaw on its sleeve.", "A polished claw turns round its sleeve", waits=[], extra=25),
         Page("pawl", "Catch hook and spring", "hook, then try it", "bench", "Hook the spring from the jaw to the catch hook.", "Borrow HD-303 from the faceplate tray and push the pin in: the claw closes and the yellow hook drops with a snap. Turn the hook: the claw springs open. Return HD-303", extra=45),
         Page("second", "Second catch", "screws", "bench", "Build the second catch.", "Two alike, side by side", waits=["pawl"], extra=20),
         Page("catches", "Catches and releases", "slide, then drive the pin", "stand", "Slide the catches into their seats.", "Two yellow knobs, one above the other; each opens its own claw", waits=["second", "posts"], extra=20),
         Page("stop", "Stop rod", "screw in", "stand", "Screw in the stop rod.", "Each half swings out, clicks, and stands still", waits=["catches"], extra=15)]
import guards, bowl
def post(s):
    """A front post with the threads asked for in TAPS."""
    b = box(s*.745-.045, s*.745+.045, .310, POST, 15.760, 16.860); h = [rod((t[1][0], POST-t[4]-.002, t[1][2]), FRONT, .08, .0041, m=12) for t in TAPS if t[1][0]*s > 0]
    return kit.Shape(b.lo, b.hi, lambda p: min(b.depth(p), *(-c.depth(p) for c in h)), b.faces)
near = [post(1), post(-1)]+[f for sx in (1, -1) for t in (2, 3) for f in guards.skin(t).facet(3, flip=sx < 0)]+bowl.b_all+guards.COLLAR
CATCH = [[q for p in P if p.page in ("jaw", "pawl") for q in p.placed], [q for p in P if p.page == "second" for q in p.placed]]
fits = []
for t, n in (("", "1"), ("@2", "2")): fits += [("HD-555"+t, "HD-554"+t, "pressed in"), ("HD-559"+t, "HD-558"+t, "a tight fit")]+[(f"{a}@c{n}", "HD-551"+t, "thread") for a in ("L-08045", "L-06045")]
fits += [("HD-546", l, "thread") for l in ("HD-541", "HD-542")]+[("HD-547", "HD-542", "thread"), ("R-10", "HD-569", "in its groove"), ("G-10008", "HD-542", "thread")]+[(f"{a}@{t}", l, "thread") for t, l in (("f", "HD-565"), ("m", "HD-566")) for a in ("HD-567", "H-04016")]
SWING = {"": (["HD-554", "HD-555", "D-04016@j1"], ["HD-556", "D-04016@p1"]), "@2": (["HD-554@2", "HD-555@2", "D-04016@j2"], ["HD-556@2", "D-04016@p2"])}
moves = []
for t, (j, w) in SWING.items():
    shaft = ["HD-564", "HD-565", "HD-567@f", "H-04016@f"] if not t else ["HD-563", "HD-566", "HD-567@m", "H-04016@m"]
    moves += [(f"jaw{t}, open to shut, pawl lifted", j, JAW, w+["HD-557"+t]), (f"pawl{t} with its knob, jaw shut", w+shaft, PAWL, ["HD-557"+t])]
moves.append(("hold-open hook, tab up to pressed", ["HD-548"], HOLD, ["HD-549", "B-008"]))
SUB = Sub("latch", "Hinges and catches", (540, 569), [-.802, .802, .375, .56, 15.785, 16.45], pages, P, fits=fits, fixed=near, moves=moves, view=(-30, 32),
          loads=[("the first catch", "catches", CATCH[0], [(.13, 0, 0)]), ("the second catch", "catches", CATCH[1], [(.13, 0, 0)])])
# ==== own checks =====================================================================================================
def sprung(t, j, w):
    """The spring between its pegs with jaw at j and pawl at w, as a fat rod, and its length."""
    z = (MC if t else FC)+.0405; a, b = [tuple(x+y for x, y in zip(kit._mv(T[0], (*q, z)), T[1])) for T, q in ((JAW(j), PEGS[0]), (PAWL(w), PEGS[1]))]; u = kit._unit([q-p for p, q in zip(a, b)]); L = math.dist(a, b)
    return kit._Wall(rod(tuple(p+.004*c for p, c in zip(a, u)), u, L-.008, .0036, m=14), "HD-557"+t), L
def more():
    import face as F
    bad = []; every = [q for p in P for q in p.placed]; by = lambda k: [q for q in every if q.key == k]; fq = {n: [q for p in F.pieces if p.pn in s for q in p.placed] for n, s in (("faceplate", F.FACE_SET), ("mask", F.MASK_SET))}; seen = set(); ok = {frozenset(f[:2]) for f in fits}
    by_page = {q.key: p.page for p in P for q in p.placed}
    hinge = lambda o: turned((*HINGE, 0), Z, -o)
    def hit(what, a, b):
        if (a.key, b.key) in seen or frozenset((a.key, b.key)) in ok or any(min(a.hi[i], b.hi[i])-max(a.lo[i], b.lo[i]) <= kit.TOL for i in range(3)): return
        v = kit.meet(a, b)
        if v: seen.add((a.key, b.key)); bad.append(f"{what}: {a.key} cuts {v*1000:.1f} mm or more into {b.key}")
    # 1 the pin's last 60 mm: half, jaw, pawl and spring against each other and everything else
    for name, t in (("faceplate", ""), ("mask", "@2")):
        J, W = SWING[t]; rest = [q for q in every if q.key not in J+W and q.key != "HD-557"+t]
        for i in range(20):
            d = .060*(1-i/19); j, w = jaw_at(d), pawl_at(d); jj = [q.moved(JAW(j)) for q in every if q.key in J]; ww = [q.moved(PAWL(w)) for q in every if q.key in W]; s, L = sprung(t, j, w); what = f"{name}'s pin {d*1000:.0f} mm from home"
            for f in [f.moved(hinge(theta(d))) for f in fq[name]]:
                for q in rest+jj+ww+[s]: hit(what, f, q)
            for a, b in ((jj, ww+rest), (ww, rest), ([s], [q for q in rest+jj+ww if not q.key.startswith("D-04016")])):
                for q in a:
                    for r in b: hit(what, q, r)
            if i in (0, 19): print(f"  {what}: jaw {JAW_OPEN*(1-j):.0f} degrees open, spring {L*1000:.0f} mm")
        jaw, pawl, pin = by("HD-554"+t)[0], by("HD-556"+t)[0], min((q for q in fq[name] if q.key in ("HD-303", "HD-315")), key=lambda q: q.lo[0]); back = jaw.moved(JAW(1-6/JAW_OPEN))
        if not kit.meet(back, pawl): bad.append(f"{name}: the dropped pawl doesn't hold the jaw")
        if not kit.meet(pin.moved(hinge(theta(.004))), jaw): bad.append(f"{name}: the shut jaw doesn't hold the pin")
        if kit.meet(back, pawl.moved(PAWL(1))): bad.append(f"{name}: the lifted pawl still holds the jaw")
        if kit.meet(jaw.moved(JAW(0)), pawl.moved(PAWL(RIDE/LIFT))): bad.append(f"{name}: the pawl can't lie on the open jaw")
        if not kit.meet(jaw.moved(turned((*A, 0), Z, -JAW_OPEN-5)), by("HD-559"+t)[0]): bad.append(f"{name}: nothing stops the open jaw")
    # 2 the whole swing
    for i in range(39):
        o = F.OPEN*i/38
        for n in fq:
            for f in [f.moved(hinge(o)) for f in fq[n]]:
                for q in every:
                    if q.key not in ("HD-544", "HD-548", "HD-549"): hit(f"{n} {o:.0f} degrees open", f, q)
    # 3 stop and detent
    for n, k, pl, zs in (("faceplate", "HD-302", by("HD-544")[0], (16.18, 16.28)), ("mask", "HD-312", by("HD-544")[1], (16.116,))):
        fork = max((q for q in fq[n] if q.key == k), key=lambda q: q.lo[0]); ring = [(ROD[0]+.0045*math.cos(a), ROD[1]+.0045*math.sin(a), z) for a in [math.pi*i/36 for i in range(72)] for z in zs]
        lim = next(o/4 for o in range(340, 480) if any(fork.moved(hinge(o/4)).depth(p) > 0 for p in ring)); press = [o for o in range(96) if kit.meet(fork.moved(hinge(o)), pl)]
        print(f"  {n}: stops at {lim:.1f} degrees; its arm lies on the detent from {press[0] if press else '-'} to {press[-1] if press else '-'} degrees")
        if abs(lim-F.OPEN) > 1.5: bad.append(f"{n}: stops at {lim} degrees, not {F.OPEN}")
        if not press or press[-1] > 94 or press[0] < 5: bad.append(f"{n}: the detent isn't up behind the open arm")
        if any(kit.meet(fork.moved(hinge(o)), pl.moved(SPRUNG(1))) for o in range(0, 96, 2)): bad.append(f"{n}: the arm can't pass the plunger even when it is down")
    # 3b the catch that holds the mask open, in the position hold_at gives, against both halves at any angle; the mask's fork may lie on it, but not cut into it
    hold, fork, others = by("HD-548")[0], max((q for q in fq["mask"] if q.key == "HD-312"), key=lambda q: q.lo[0]), [q for q in every if q.key not in ("HD-548", "HD-549", "HD-569", "B-008")]
    angles = sorted({2.5*i for i in range(39)}|{HOLD_SNAP-.1, HOLD_SNAP, STOPS})
    for o in angles:
        h = hold.moved(HOLD(hold_at(o)))
        for n in fq:
            for f in [f.moved(hinge(o)) for f in fq[n]]: hit(f"hold-open hook, {n} {o:.1f} degrees open", f, h)
        for t in (hold_at(o), 1):
            for q in others: hit("hold-open hook", hold.moved(HOLD(t)), q)
        for f in [f.moved(hinge(p)) for p in (0, F.OPEN) for f in fq["faceplate"]]: hit("hold-open hook beside the faceplate", f, h)
    # exact, without the kit's 1.5 mm: points all over the arm's inboard side and underside edge that lie inside the pawl
    side = [(*(HINGE[0]+u*math.cos(a)-v*math.sin(a), HINGE[1]+u*math.sin(a)+v*math.cos(a)), z) for a in [_e+math.radians(STOPS)] for u in [.0065+.0005*i for i in range(110)] for v in [ARM_D-.0001-.001*k for k in range(28)] for z in (15.9455, 15.950, 15.956)]
    side = [p for p in side if fork.depth(p) > -1e-4]
    def inside(o, t, check_trip=False):
        # Evaluate the same signed depths, stopping at the first penetration.
        R, shift = hinge(o)
        h = hold.moved(HOLD(t))
        for p in side:
            world = tuple(a+b for a,b in zip(kit._mv(R,p),shift))
            if not h.depth(world)>0: continue
            if check_trip and o <= KNOCK[0]:
                local = kit._mv(h.back,tuple(a-b for a,b in zip(world,h.off)))
                if reset_horn.depth(local)>0 and all(a.depth(local)<=0 for a in pawl_ if a is not reset_horn):
                    continue
            return True
        return False
    free = min(o/20 for o in range(20*90, 20*95) if inside(o/20, 0) <= 0); bite = [o for o in angles if inside(o, hold_at(o)) > 0]; loose = [o for o in range(30, 93, 3) if inside(o, hold_at(o)-1.8/HOLD_LIFT) <= 0]
    print(f"  hold-open hook: its nose comes free at {free:.2f} degrees, the mask rests at {STOPS}: {STOPS-free:.2f} degrees of play")
    if not free <= HOLD_SNAP < STOPS: bad.append(f"the pawl snaps in at {HOLD_SNAP}, but its place is free only from {free}")
    if STOPS-free >= 1 or not all(inside(STOPS-1-i, 0) > 0 for i in range(3)): bad.append("the mask can move back a degree behind the dropped-in pawl")
    reset_horn = pawl_[-2]  # only this face can trip the release, only after first contact
    if any(inside(o/2, 1, check_trip=True) for o in range(191)): bad.append("the pressed nose still holds the mask")
    # Unlike a hook with no reset horn, it cannot remain fully pressed
    # after contact. Test every angle on the actual return stroke.
    if any(inside(o/2, shut_at(o/2)) for o in range(191) if shut_at(o/2)!=1 or o/2<=KNOCK[0]): bad.append("the releasing hook still holds the mask")
    if bite: bad.append(f"the pawl where hold_at has it reaches into the arm at {bite}")
    if loose: bad.append(f"the arm doesn't hold the pawl down at {loose}, though hold_at says it rides")
    # exact again: the click. Points all over the horn, and the ball against the cheek
    horn = [(*he(e, d), z) for e in (HP+HORN, HP-.002, HP-.007) for d in [.036+.001*i for i in range(19)] for z in [15.940+.001*i for i in range(33)]]
    def knock(o, t): (R, a), h = HOLD(t), fork.moved(hinge(o)); return max(h.depth(tuple(x+y for x, y in zip(kit._mv(R, p), a))) for p in horn)
    meets = max(o/10 for o in range(0, 300) if knock(o/10, 1) > 0); frees = max(o/10 for o in range(0, 300) if knock(o/10, 1-FREE/HOLD_LIFT) > 0); gap = -knock(0, 0)
    print(f"  the pressed hook: the shutting arm meets its horn at {meets:.1f} degrees open and has it out of its click at {frees:.1f}; shut, {gap*1000:.1f} mm stay between them")
    if abs(meets-KNOCK[0]) > .15 or abs(frees-KNOCK[1]) > .15: bad.append(f"KNOCK should be {meets}, {frees}")
    if frees < 2: bad.append("the horn is knocked too late to be sure of it")
    if gap < .0003: bad.append("the shut mask lies on the horn")
    if any(knock(o/2, hold_at(o/2)) > 0 for o in range(191)): bad.append("the opening mask touches the horn")
    if any(knock(o/2, 1) > 0 for o in range(24, 191)): bad.append("the open mask is in the horn's way")
    at_ = lambda t: tuple(x+y for x, y in zip(kit._mv(HOLD(t)[0], DIM), HOLD(t)[1])); place = (*he(CLICK[0], FACE), CLICK[1])
    if math.dist(at_(1), place) > .0002: bad.append(f"the dimple misses the ball by {math.dist(at_(1), place)*1000:.1f} mm")
    if math.dist(at_(HOLD_RIDE/HOLD_LIFT), place) < .0015: bad.append("the hook under the arm still sits in its click")
    for i in range(27):
        h = hold.moved(HOLD(i/26)); run = tuple(a-.0004*b for a, b in zip(place, D))
        if math.dist(at_(i/26), place) > .0032 and h.depth(run) <= 0: bad.append(f"the ball runs off the hook's cheek at {i/26:.2f}"); break
    for o in [.5*i for i in range(60)]:
        h = hold.moved(HOLD(shut_at(o)))
        for n in fq:
            for f in [f.moved(hinge(o)) for f in fq[n]]: hit(f"pressed hook, {n} {o:.1f} degrees open", f, h)
    if not any(kit.meet(hold.moved(HOLD(-8/HOLD_LIFT)), q) for q in by("HD-542")): bad.append("nothing stops the pawl going up")
    # Cover every original insertion sample, plus the reset in half-mm steps.
    for distance in sorted({.012*i for i in range(26)} | {.0005*i for i in range(25)}):
        h = hold.moved(HOLD(mount_at(distance)))
        for f in fq["mask"]:
            if f.piece.page != "hangm":
                hit(f"mask {1000*distance:g} mm out", f.moved((0, distance, 0)), h)
    for i in range(26):
        for q in every:
            for t in (0, 1): hit("the mask's pin on its way in", max((f for f in fq["mask"] if f.key == "HD-315"), key=lambda f: f.lo[0]).moved((0, 0, -.012*i)), q.moved(HOLD(t)) if q.key == "HD-548" else q)
    # 3c the tab: seen from the stand's floor and within reach with the mask open, faceplate shut or open; and a thumb's way to it from the front
    tab = (*he(-.013, .090), DT+.001); lot = [q for q in every if q.key != "HD-548"]+[kit._Wall(w, "guard, bowl or post") for w in near]
    for fo in (0, F.OPEN):
        open_ = [q.moved(hinge(STOPS)) for q in fq["mask"]]+[q.moved(hinge(fo)) for q in fq["faceplate"]]; spots = []
        for x in [.05*i for i in range(-4, 17)]:
            for y in [.80+.05*i for i in range(24)]:
                eye = (x, y, 14.65+1.63); far = math.dist(eye, tab)
                if far > 2.35 or any(q.lo[0]-.26 < x < q.hi[0]+.26 and q.lo[1]-.26 < y < q.hi[1]+.26 for q in open_): continue
                ray = [tuple(b+(a-b)*k/300 for a, b in zip(eye, tab)) for k in range(1, 301)]
                if not any(q.depth(p) > 0 for q in open_+lot for p in ray if all(q.lo[i] <= p[i] <= q.hi[i] for i in range(3))): spots.append((x, y))
        print(f"  the tab, faceplate {fo:.0f} degrees open: seen from {len(spots)} places on the floor"+(f", nearest X{min(spots, key=lambda s: math.dist(s, tab[:2]))[0]:+.2f} Y{min(spots, key=lambda s: math.dist(s, tab[:2]))[1]:+.2f}" if spots else ""))
        if not spots: bad.append(f"nobody sees the tab with the faceplate {fo:.0f} degrees open")
        blocked = set()
        for i in range(9):
            b = kit._Wall(ball((tab[0]-.004*i, tab[1]+.018*i, tab[2]+.0135+.008*i), .012), "thumb")
            for q in open_+lot:
                if q.key not in blocked and kit.meet(b, q): blocked.add(q.key); bad.append(f"no room for a thumb on the tab: {q.key}")
    # 4 a hand at the knobs, face shut: a ball of 40 mm goes in from the front to each
    skin = [q for m in (F, guards, bowl) for p in m.pieces for q in p.placed]+[kit._Wall(box(s*.72-.12, s*.72+.12, .471, .531, 16.485, 16.525), "the brow's foot") for s in (1, -1)]      # the last: the turned foot and rim the brow's model gets
    for tag, (q, z) in KN.items():
        own = {f"HD-567@{tag}", {"f": "HD-565", "m": "HD-566"}[tag]}; blocked = set()
        for i in range(9):
            b = kit._Wall(ball((q[0], q[1]+.0085+.0205+.020*i, z+.022), .020), "hand")
            for r in skin+[r for r in every if r.key not in own]:
                if r.key not in blocked and kit.meet(b, r): blocked.add(r.key); bad.append(f"no room for a hand {i*20} mm in front of knob {tag}: {r.key}")
    # 5 each finished catch sliding into its seat from inboard: against everything else of ours, the upper one with the mask's already home
    for t, (mine, d) in enumerate(((CATCH[0], 0), (CATCH[1], 1))):
        others = [q for q in every if q not in mine and by_page[q.key] in ("posts", "lugs", "hold")]+([] if d else CATCH[1])
        for i in range(27):
            for f in [q.moved((.13*(1-i/26), 0, 0)) for q in mine]:
                for q in others: hit(f"catch {t+1} {130*(1-i/26):.0f} mm from home", f, q)
    # 6 every thread asked for has its screw, and the other way round; and the bridge's way in stays free
    if {(round((q.lo[0]+q.hi[0])/2, 4), round((q.lo[2]+q.hi[2])/2, 4)) for q in every if q.key.startswith("L-08040")} != {(round(t[1][0], 4), round(t[1][2], 4)) for t in TAPS}: bad.append("threads in the posts and screws don't match")
    return bad+[f"{q.key} stands in the bridge's way" for q in every if min(abs(q.lo[0]), abs(q.hi[0])) < .670]
PULL = {"HD-551": -.06, "HD-552": -.02, "HD-553": .05, "HD-554": .11, "HD-555": .17, "D-04016@j1": .20, "HD-556": .10, "D-04016@p1": .18, "HD-557": .23, "HD-558": .06, "HD-559": .14, "HD-560": .30, "L-08045@c1": .37, "L-06045@c1": .37}
def shown(apart=False):
    """For the pictures: the left side moved next to the right. Apart: only the first catch, piece over piece, beside its seat."""
    import copy
    s = copy.copy(SUB); s.pieces = [copy.copy(p) for p in P if not (apart and p.page == "second")]
    for p in s.pieces:
        p.placed = [q.moved((1.16 if q.lo[0] < 0 else 0, 0, 0)) for q in p.placed]
        for q in p.placed: q.piece = p
        if apart and p.pn in PULL: p.apart = (.26, 0, PULL[p.pn]-.12); p.label = True
    return s
if __name__ == "__main__":
    turn = kit._turn(); wrong = [] if kit.ONLY else more(); print(*(f"  FAIL {b}" for b in wrong), sep="\n") if wrong else print("  own checks pass")
    bad = kit.check(SUB); kit.table(SUB)
    if "draw" in sys.argv: kit.draw(shown(True), os.path.join(kit.HERE, "latch-apart.jpg")); kit.draw(shown(), os.path.join(kit.HERE, "latch-together.jpg"), 0, names=False, size=(1100, 900))
    sys.exit(bool(bad or wrong))
