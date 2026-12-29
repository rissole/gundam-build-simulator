#!/usr/bin/env python3
"""The mast, the arm's rig: solids to size, the checks behind mast.md, and its pictures (Pillow only; plain blocks, not the look).

    python3 design/game/rig-redesign/mast.py            checks
    python3 design/game/rig-redesign/mast.py pictures   mast-*.jpg beside this file, and the painter's guides

Mast frame, metres: x to the right of somebody looking out along the forearm, f forward (away from the column), h up; 0 on the floor under the ball.
The arm is A3's frozen interfaces as blocks (design/arms/parts/README.md): t down from the ball, e out = x, f forward. B is the ball's height.
"""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, "..", "..", "..")
sys.path[:0] = [os.path.join(ROOT, "design/arms"), os.path.join(ROOT, "design/torso/chest")]
import arm_pictures as P
K, box, tube, move = P.K, P.box, P.tube, P.K.move
SLATE, DEEP, YEL, STEEL, RUB, OCH = (93, 106, 120), (57, 70, 75), (246, 173, 34), (179, 185, 191), (28, 32, 37), (187, 137, 59)
EYE, REACH, BODY, TIGHT = 1.63, 2.35, .26, .10                              # and the least room round somebody standing
B_LOAD, B_RING, B_WORK, B_TOP, DROP = .99, 3.00, 4.50, 7.80, .50
BED, CART = .74, 2.25                                                        # the cart's foot pad height and length
LEAVE, FLIGHT = 1.85, 15.0                                                  # advance clear of open head, then rise
DECK_X, DECK_H, BEAM_H = 2.70, -2.12, 1.68                                  # relative to ball, both arms
JAW, EYE_R, LEG = (.17, .32), .105, (.115, .150)                               # the jaws' yellow half rings, t; the fork's eye round the stub; the tongs' width along x
GLOVE = (1.7075, 4.25)                                                        # the gloves' posts, x and f
PLATE = [(-1.02, 1.02, -2.55, -1.80), (-1.66, 1.95, -1.80, 1.20)]            # the floor plate: a tail under the rakers, the rest under what you work at
PLAN = {"uprights, rakers, tank": (-.98, .98, -2.52, -1.30), "carriage and fork, when low": (-.70, .70, -1.42, .13), "low step": (-1.66, -.84, -1.80, .10), "buttons' post": (.98, 1.37, -1.32, -.80),
        "glove 1": (GLOVE[0]-.0925, GLOVE[0]+.0925, GLOVE[1]-.12, GLOVE[1]+.12), "glove 2": (-GLOVE[0]-.0925, -GLOVE[0]+.0925, GLOVE[1]-.12, GLOVE[1]+.12)}   # what stands between ankle and head, for the hall's check
def bolts(pts, r=.03, h=.03): return [q for p in pts for q in tube(p, (0, 0, 1), [(0, r), (h, r)], STEEL, 6)]
def frame():
    f = [q for r in PLATE for q in box(*r, 0, .02, DEEP)]
    f += box(.34, .70, -1.80, -1.40, .06, 8.50, SLATE, .02)+box(-.70, -.34, -1.80, -1.40, .06, 8.50, SLATE, .02)
    for s in (1, -1):
        X = lambda a, b: sorted((s*a, s*b))
        f += box(*X(.24, .98), -2.06, -1.30, .02, .06, DEEP)+bolts([(s*x, y, .06) for x in (.80, .92) for y in (-1.98, -1.72, -1.46)], .035, .05)
        f += [([(s*.70, y, .06), (s*.95, y, .06), (s*.70, y, .80)], SLATE) for y in (-1.70, -1.50)]+box(*X(.70, .95), -1.72, -1.68, .06, .34, SLATE)+box(*X(.70, .95), -1.52, -1.48, .06, .34, SLATE)
        f += K.G.beam((s*.52, -1.84, 2.85), (s*.52, -2.36, .16), .20, .18, SLATE)+box(*X(.34, .70), -2.52, -2.14, .02, .08, DEEP)
        f += box(*X(.47, .57), -1.40, -1.34, .45, 8.36, STEEL)+box(*X(.38, .43), -1.40, -1.37, .45, 8.36, OCH)
    for z in (.55, 2.25, 3.95, 5.65, 7.35): f += box(-.70, .70, -1.94, -1.80, z-.13, z+.13, SLATE, .01)
    f += box(-.80, .80, -1.98, -1.34, 8.50, 8.68, SLATE, .02)+[q for x in (-.16, .16) for q in tube((x-.04, -1.52, 8.66), (1, 0, 0), [(0, .20), (.08, .20)], STEEL, 18)]
    f += box(-.42, .42, -2.50, -2.06, .10, .62, DEEP, .02)+tube((-.30, -2.28, .78), (1, 0, 0), [(0, .15), (.45, .15)], SLATE, 16)                      # oil tank, pump motor
    return f
# Where the chain and the oil buttons are worked from. "side" is the design; "front" is the first one (the arm behind the player's back), "behind" the other one compared.
LAYOUTS = {"side": dict(stand=(2.45, -2.00), press=(2.45, -2.00), chain=[(1.746, -1.512), (1.746, -1.798)], wheel=((1.70, -1.655, 2.52), (1, 0, 0)), post=(1.25, -0.92)),
           "front": dict(stand=(1.35, -.40), press=(1.55, -.35), chain=[(1.157, -1.215), (1.443, -1.215)], wheel=((1.30, -1.24, 2.52), (0, 1, 0)), post=(1.80, -1.15)),
           "behind": dict(stand=(1.90, -2.75), press=(1.90, -1.95), chain=[(1.443, -1.985), (1.157, -1.985)], wheel=((1.30, -2.01, 2.52), (0, 1, 0)), post=(1.85, -.72))}
LAYOUT = LAYOUTS[os.environ.get("MAST_LAYOUT", "side")]
GAZE = [1.1, 1.4, 1.7, 2.0]                                                   # heights at which the eye may rest on the chain
def buttons_turn():
    """How far the button post is turned about its own axis from facing f, so that it faces the player."""
    (x, f), (a, b) = LAYOUT["press"], LAYOUT["post"]; return 0 if LAYOUT is LAYOUTS["front"] else math.degrees(math.atan2(-(x-a), f-b))
def button(which):
    """The top of a button's cap: Down is the one nearer the player."""
    (x, f), t = LAYOUT["post"], math.radians(buttons_turn()); k, h = {"Down": (.150, .97), "Up": (-.049, 1.06)}[which]; return (x-k*math.sin(t), f+k*math.cos(t), h)
def driver():
    """Right side: the chain's bevel box on its bracket, chain, and the two oil buttons on their post."""
    f = box(.70, 1.46, -1.62, -1.46, 2.42, 2.60, SLATE, .01)+K.G.beam((.70, -1.54, 1.95), (1.28, -1.54, 2.44), .10, .10, SLATE)+box(1.18, 1.44, -1.64, -1.38, 2.38, 2.66, DEEP, .02)
    if LAYOUT is not LAYOUTS["front"]: f = move(f, (0, -.10, 0))                 # as modelled
    f += tube(*LAYOUT["wheel"], [(0, .16), (.05, .16)], YEL, 18)+[q for x, y in LAYOUT["chain"] for q in tube((x, y, .85), (0, 0, 1), [(0, .022), (1.67, .022)], STEEL, 6)]
    post = box(-.05, .05, -.05, .05, .02, .88, SLATE)+box(-.15, .15, -.15, .15, .02, .05, DEEP)+K.pitch(box(-.115, .115, -.23, .23, .90, .97, DEEP, .01), 0, .9, -25)+K.pitch([q for y in (-.11, .11) for q in tube((0, y, .97), (0, 0, 1), [(0, .075), (.05, .07)], RUB, 14)], 0, .9, -25)
    t = math.radians(buttons_turn()); c, z = math.cos(t), math.sin(t); return f+move(P.mp(post, lambda p: (p[0]*c-p[1]*z, p[0]*z+p[1]*c, p[2])), (*LAYOUT["post"], 0))
def frame_of(eye, aim, p):
    """Where p stands in the picture while the eye rests on aim: degrees to the right and up, against 53 and 37 at the edges."""
    f = [a-b for a, b in zip(aim, eye)]; n = math.hypot(*f); f = [v/n for v in f]; r = (f[1], -f[0], 0); k = math.hypot(*r); r = [v/k for v in r]; u = (r[1]*f[2]-r[2]*f[1], r[2]*f[0]-r[0]*f[2], r[0]*f[1]-r[1]*f[0])
    d = [a-b for a, b in zip(p, eye)]; x, y, z = (sum(a*b for a, b in zip(d, v)) for v in (r, u, f)); return math.degrees(math.atan2(x, z)), math.degrees(math.atan2(y, z))
def in_view(eye, aims, load):
    """The best resting place for the eye on the control: (worst share of the half picture, 1 is the edge; aim; angles)."""
    best = None
    for a in aims:
        v = [frame_of(eye, a, p) for p in load]; w = max(max(abs(x)/53.7, abs(y)/37.5) for x, y in v); best = min(best, (w, a, v)) if best else (w, a, v)
    return best
def moving(s=1):
    """What moves while each control is worked, at the start, on the way and at the end: {step: (control, points)}. Step 20 starts overhead, so only its second half is asked."""
    o = lambda p: (s*p[0], p[1], p[2]); el = lambda e, B, a: o(at((.43, 0, -e), B, a)); foot = lambda B: (.30*s, 1.07*math.sin(math.radians(raising(B)[0])), B-1.07*math.cos(math.radians(raising(B)[0])))
    return {"4 haul the bone up": ("chain", [foot(1.5), foot(2.35), foot(3.0), (0, .46, 3.0)]), "8 haul up to work": ("chain", [(.4*s, .4, 1.34), (.4*s, .4, 2.84)]), "13 oil up and down": ("press", [el(4.23, B2, 90), el(4.23, B2, 100), (.67*s, .2, B2-2.75)]),
            "19 haul to the top": ("chain", [el(6, B2, 90), el(6, 6., 90), (.67*s, .2, B2-2.75)]), "20 let it sink straight": ("press", [el(6, B3, a) for a in (20, 10, 0)])}
def views():
    """The arm in the picture while the eye rests on the control. Returns the number of steps that fail."""
    bad = 0; print("The moving joint in the picture with the eye on the control (1.00 is its edge, at most 0.95)")
    for s in (1, -1):
        for name, (kind, load) in moving(s).items():
            eye = (*LAYOUT["stand" if kind == "chain" else "press"], EYE); aims = [(*LAYOUT["chain"][0], h) for h in GAZE] if kind == "chain" else [button("Down"), button("Up")]
            w, a, v = in_view(eye, aims, load); bad += w > .95; print(f"  {'ok ' if w <= .95 else 'BAD'} {name+' ('+arm_name(s)+' arm)':40} {w:.2f}  "+", ".join(f"{x:+.0f}/{y:+.0f}" for x, y in v))
    return bad
def step():
    f = box(-1.66, -.84, -1.80, -.65, .43, .51, DEEP)+box(-1.66, -.84, -.67, -.62, .45, .515, YEL)+[q for x in (-1.61, -.94) for y in (-1.75, -.75) for q in box(x-.0, x+.10, y-.05, y+.05, .02, .43, SLATE)]
    for i in (1, 2): f += box(-1.66, -.84, -.65+.36*(i-1), -.65+.36*i-.02, .51-.17*i-.04, .51-.17*i, DEEP)+box(-1.66, -.84, -.65+.36*i-.04, -.65+.36*i, .51-.17*i-.045, .51-.17*i+.005, YEL)
    f += [q for x in (-1.56, -.94) for q in K.G.beam((x, -.66, .40), (x, .06, .06), .10, .04, SLATE)]
    r = lambda a, b: K.G.beam(a, b, .024, .024, OCH)
    return f+[q for y in (-1.775, -1.22, -.66) for q in r((-1.62, y, .51), (-1.62, y, 1.61))]+r((-1.62, -1.775, 1.61), (-1.62, -.64, 1.61))+r((-1.62, -1.775, 1.06), (-1.62, -.64, 1.06))
def carriage(B):
    f = box(-.66, .66, -1.32, -1.20, B-.72, B+.58, YEL, .02)+[q for s in (1, -1) for z in (B-.62, B+.36) for q in box(*sorted((s*.44, s*.62)), -1.42, -1.32, z, z+.20, DEEP)]
    for s in (1, -1):
        for x0, x1 in ((.54, .70),):
            a, b = sorted((s*x0, s*x1)); side = [(-.85, B-.085), (-.08, B-.085), (0, B-EYE_R-.02), (.09, B-.085), (.13, B), (.10, B+.08), (0, B+.125), (-.75, B+.20), (-1.20, B+.36), (-1.20, B-.50)]
            f += [([(x, y, z) for y, z in (side if x == b else side[:1]+side[:0:-1])], YEL) for x in (a, b)]+[([(a, *p), (b, *p), (b, *q), (a, *q)], YEL) for p, q in zip(side, side[1:]+side[:1])]
    return f+box(-.26, .26, -1.72, -1.46, 8.60-B-.75, 8.60-B+.75, DEEP, .02)                                                    # the counterweight comes down as it goes up
def head(B, tip=0, open_=0, handle=0):
    """tip 90: mouth forward, to take a lying bone. open_: jaws, degrees. handle 0 closed (stands out), 90 open (hangs)."""
    f = tube((0, 0, .46), (0, 0, -1), [(0, .20), (.06, .34), (.20, .46), (.57, .46), (.57, .36), (.46, .35)]+[(.46-.35*math.sin(math.radians(i)), .35*math.cos(math.radians(i))) for i in range(10, 81, 10)], YEL, 28)+tube((0, 0, .54), (0, 0, -1), [(0, .09), (.09, .09)], STEEL, 6)
    f += [q for s in (1, -1) for q in tube((s*.45, 0, 0), (s, 0, 0), [(0, .08), (.30, .08), (.30, .12), (.34, .12)], STEEL, 18)]+box(-.24, .24, -.58, -.40, -.42, .12, YEL, .02)
    for s in (1, -1):
        n = 15; a = [math.radians(-60+150*i/n) for i in range(n+1)]; j = []
        for z0, z1, r0, r1 in ((-JAW[1], -JAW[0], math.sqrt(.338**2-JAW[0]**2), .48), (-.42, -.32, .110, .20)):
            # Tangent facets, with the rear arc relieved so the hinge cannot drive a corner through the ball.
            r0 /= math.cos((a[1]-a[0])/2)
            for p, q in zip(a, a[1:]):
                c = lambda r, t, z: (s*r*math.cos(t), r*math.sin(t), z)
                j += [([c(r0, p, z), c(r1, p, z), c(r1, q, z), c(r0, q, z)], YEL if z0 > -.36 else RUB) for z in (z0, z1)]+[([c(r, p, z0), c(r, q, z0), c(r, q, z1), c(r, p, z1)], YEL if r == r1 and z0 > -.36 else RUB) for r in (r0, r1)]
        px, py, w = s*.16, -.50, math.radians(-s*open_); cw, sw = math.cos(w), math.sin(w)
        f += P.mp(j, lambda p: (px+(p[0]-px)*cw-(p[1]-py)*sw, py+(p[0]-px)*sw+(p[1]-py)*cw, p[2]))
    f += box(.40, .62, .20, .40, .22, .38, DEEP, .02)
    g = math.radians(handle); d = (math.cos(g), 0, -math.sin(g)); f += tube((.60, .30, .30), d, [(0, .035), (.35, .035)], YEL, 10)+[q for q in tube((.60+.35*d[0], .15, .30+.35*d[2]), (0, 1, 0), [(0, .022), (.30, .022)], RUB, 8)]
    return move(P.rotx(f, 0, 0, tip), (0, 0, B))
def cart(f0, prop=True):
    """Two narrow trestles under the bone. Swap the removable supports in the bay for the spine saddle."""
    f = box(-.40, .40, f0+.07, f0+2.05, .14, .22, YEL, .01)
    f += [q for x in (-.44, .36) for y in (.25, 1.80) for q in tube((x, f0+y, .11), (1, 0, 0), [(0, .11), (.08, .11)], RUB, 16)]
    supports = [(.50, .65, .060, .84), (1.49, 1.54, .055, BED)] if prop else [(1.65, 1.95, .16, B_WORK-2.75-.5/math.sqrt(2)-.50)]
    for a, b, w, top in supports:
        f += box(-w, w, f0+a, f0+b, .22, top-.02, YEL)+box(-w, w, f0+a, f0+b, top-.02, top, RUB)
    return f+[q for s in (1, -1) for q in K.G.beam((s*.36, f0+2.00, .21), (s*.36, f0+2.23, 1.0), .05, .05, SLATE)]+tube((-.42, f0+2.25, 1.02), (1, 0, 0), [(0, .022), (.84, .022)], RUB, 10)
def capstan(B, g): a = math.radians(g); d = (math.cos(a), math.sin(a), 0); return tube((d[0]*.40, d[1]*.40, B-1.66), d, [(0, .03), (.95, .03)], STEEL, 10)+tube((d[0]*1.10, d[1]*1.10, B-1.66), d, [(0, .042), (.40, .042)], RUB, 10)
# Straight arm. Each removable end shoe has a blind socket for the bar.
# Sign along f, cuff strut centre, distance to the near face of the seat.
ENDS = {"front": (1, .95, 1.08), "rear": (-1, .80, 1.00)}
INSERT = .040

def tie_parts():
    def seat(sign, near):
        # Square steel shoe with a 16-sided blind bore. The 100 mm end of
        # the bar steps down to a 70 mm spigot at the mouth of the bore.
        def ring(depth, radius=None):
            points = []
            for i in range(16):
                angle = sign * math.pi*i/8
                x,z = math.cos(angle), -math.sin(angle)
                r = radius or .10/max(abs(x),abs(z))
                points.append((-.24+r*x, sign*(near+depth), -6.86+r*z))
            return points
        return K.loft([ring(.10),ring(0),ring(0,.035),ring(INSERT,.035)], DEEP)

    front = ENDS["front"][2]
    origin = -ENDS["rear"][2]-INSERT
    stations = [(0, .035),(INSERT, .035),(INSERT, .05),
                (-.75-origin, .05),(-.75-origin, .08),(.90-origin, .08),(.90-origin, .05),
                (front-origin, .05),(front-origin, .035),(front+INSERT-origin, .035)]
    parts = {"bar": tube((-.24, origin, -6.86), (0,1,0), stations, YEL, 16)}
    for end, (sign, r, near) in ENDS.items():
        parts["seat "+end] = seat(sign,near)
        parts["holder "+end] = K.G.beam((-.24, sign*r, -6.86), (0, sign*r, -5.36), .06, .03, YEL)
        parts["pin "+end] = tube((0, sign*.56, -5.40), (0,sign,0),
                                      [(0,.02),(r-.48,.02),(r-.48,.05),(r-.46,.05)], STEEL, 10)
    return parts

def tiebar():
    return [face for part in tie_parts().values() for face in part]

def glove(side, f=GLOVE[1]):
    x = side*GLOVE[0]; c = move(box(-.05, .05, -.05, .05, .02, .92, SLATE)+box(-.15, .15, -.15, .15, 0, .03, DEEP)+box(-.13, .13, -.12, .12, .92, 1.0, DEEP, .01), (x, f, 0))
    h = P.mp(P.hand(False, 25), lambda p: (x-side*(p[1]*.26), f+p[0]*.26, 1.02-(p[2]+1.0)*.24)); return c+h+tube((x, f, 1.0), (0, 0, 1), [(0, .075), (.10, .06)], RUB, 12)
# ---- the arm, A3's frozen interfaces as blocks -------------------------------------------------------
GM, GD, IV, OC = P.GM, P.GD, P.IV, P.OC
def lifting_lugs():
    # AR-169 bears on a plate against the box, from A3 bone.py lift().
    return {end: box(0,.148,*sorted((sign*.150,sign*.168)), -.898,-.742,GM)
                 + box(.08,.20,*sorted((sign*.168,sign*.33)), -.86,-.78,GM)
            for end,(sign,_,_) in ENDS.items()}
def bone(): return P.ball((0, 0, 0), .338, STEEL)+tube((0, 0, -.28), (0, 0, -1), [(0, .11), (.17, .11)], STEEL)+box(-.15, .15, -.15, .15, -1.55, -.45, GD)+box(-.25, .25, -.25, .25, -1.58, -1.55, GM)+[q for lug in lifting_lugs().values() for q in lug]+[q for sign in (-1,1) for q in box(.262,.300,*sorted((sign*.31, sign*.41)),-1.215,-.745,GD)]+tube((.15, 0, -1.07), (1, 0, 0), [(0, .30), (.41, .30)], GD, 20)
def axes():
    for g, h in ((100, 145), (180, 225), (260, 305)):
        a = (.46*math.cos(math.radians(g)), .46*math.sin(math.radians(g)), -.64); b = (.34*math.cos(math.radians(h)), .34*math.sin(math.radians(h)), -1.5); yield a, b
def motors():
    f = []
    for a, b in axes():
        n = math.dist(a, b)
        d = [(y-x)/n for x, y in zip(a, b)]
        f += tube(a, d, [(0, .05), (.30, .05), (.30, .075), (n, .075)], OC, 12)
    return f
def ring(): return tube((0, 0, -1.58), (0, 0, -1), [(0, .58), (.07, .58), (.07, .54), (.09, .54), (.09, .58), (.16, .58)], P.TURN, 28)
def lower(): return box(-.36, .36, -.40, .30, -2.06, -1.74, GD)+box(-.11, .11, -.36, .30, -2.74, -2.06, GD)+[q for x in (-.12, .06) for q in tube((x, -.38, -2.0), (0, -1, 0), [(0, .035), (.10, .035)], STEEL, 8)]
def link():
    f = [q for z in (-2.75, -3.25) for q in tube((-.66, .2, z), (1, 0, 0), [(0, .20), (.06, .25), (1.26, .25), (1.32, .20)], GM, 20)]
    return f+[q for s in (1, -1) for q in box(*sorted((s*.44, s*.54)), -.02, .42, -3.30, -2.70, GD, .03)+box(*sorted((s*.26, s*.38)), -.76, 0, -3.10, -2.94, GD)]
def rams(el):
    f = []; ear = P.rotx([([(0, -.68, -3.02)], 0)], .2, -2.75, el/2)[0][0][0]
    for x in (-.32, .32):
        a = (x, -.44, -1.86); b = (x, ear[1], ear[2]); n = math.dist(a, b); d = [(q-p)/n for p, q in zip(a, b)]; f += tube(a, d, [(0, .13), (.95, .13), (.95, .06), (n, .06)], P.RAM, 14)
    return f
def spine(): return box(-.17, .17, -.30, .30, -4.22, -3.40, GD)+tube((0, 0, -4.22), (0, 0, -1), [(0, .45), (.03, .45)], GM, 24)
def tray(out=0): return box(-.45, .45, .25+out, .82+out, -4.22, -3.78, OC, .02)+[q for s in (1, -1) for q in box(*sorted((s*.45, s*.52)), .28+out, .32+out, -4.16, -3.84, RUB)]
def cooler(): return box(.64, .95, -.42, .42, -4.68, -3.72, GM, .02)
def wrist(): return tube((0, 0, -4.25), (0, 0, -1), [(0, .60), (.10, .60), (.10, .45), (.80, .45), (.80, .50), (1.05, .50)], GD, 24)+tube((0, 0, -5.3), (0, 0, -1), [(0, .43), (.50, .43)], RUB, 20)
def shells():
    R8 = lambda t, e0, e1, f0, f1, c, j: [((e0+e1)/2+p, (f0+f1)/2+q, -(t+j*((f0+f1)/2+q))) for p, q in [(w-c, -h) for w, h in [((e1-e0)/2, (f1-f0)/2)]]+[(w, c-h) for w, h in [((e1-e0)/2, (f1-f0)/2)]]+[(w, h-c) for w, h in [((e1-e0)/2, (f1-f0)/2)]]+[(w-c, h) for w, h in [((e1-e0)/2, (f1-f0)/2)]]+[(c-w, h) for w, h in [((e1-e0)/2, (f1-f0)/2)]]+[(-w, h-c) for w, h in [((e1-e0)/2, (f1-f0)/2)]]+[(-w, c-h) for w, h in [((e1-e0)/2, (f1-f0)/2)]]+[(c-w, -h) for w, h in [((e1-e0)/2, (f1-f0)/2)]]]
    L = [(3.515, -.72, .84, -.78, .64, .2, .32), (3.90, -.925, 1.075, -.925, .925, .34, 0), (4.60, -.925, 1.075, -.925, .925, .34, 0), (5.20, -.76, .86, -.78, .80, .28, 0), (5.36, -.62, .66, -.64, .68, .22, 0)]
    G = [(-.80, 2.94), (-.52, 2.52), (.62, 2.52), (.92, 2.94), (1.02, 3.9), (-.90, 3.9)]
    return P.loft([R8(*l) for l in L], IV)+[([(e, y, -t) for e, t in (G if y < -.8 else G[::-1])], IV) for y in (-.925, -.64)]+[([(a[0], -.925, -a[1]), (b[0], -.925, -b[1]), (b[0], -.64, -b[1]), (a[0], -.64, -a[1])], IV) for a, b in zip(G, G[1:]+G[:1])]+tube((0, 0, -5.30), (0, 0, -1), [(0, .61), (.20, .61)], GD, 24)
def upper(): return P.loft([P.ring(1.78, .60, .56, .56), P.ring(2.0, .65, .60, .60), P.ring(2.50, .62, .58, .58)], IV)
def hand(curl=(66, 84, 84)):
    f = box(-.42, .44, -.56, .56, -6.50, -5.80, GD, .04)+box(.44, .60, -.62, .62, -6.44, -5.80, IV, .04)+box(.46, .58, -.55, .55, -6.62, -6.44, OC)
    for i, y in enumerate((-.42, -.14, .14, .42)):
        x, z, a = .06, -6.60, 0
        for L, g in zip((.49 if i in (0, 3) else .52, .40, .28), curl):
            a += math.radians(g); d = (-math.sin(a), -math.cos(a)); n = (math.cos(a), -math.sin(a)); c = lambda u, v: (x+d[0]*u+n[0]*v, z+d[1]*u+n[1]*v); q = [c(0, -.2), c(L-.03, -.2), c(L-.03, .2), c(0, .2)]
            f += [([(p[0], y+w, p[1]) for p in (q if w < 0 else q[::-1])], GM) for w in (-.135, .135)]+[([(p[0], y-.135, p[1]), (r[0], y-.135, r[1]), (r[0], y+.135, r[1]), (p[0], y+.135, p[1])], GM) for p, r in zip(q, q[1:]+q[:1])]; x, z = c(L, 0)
    return f+box(-.24, .10, .56, .76, -6.55, -5.95, GD, .03)
def arm(what, B, el=90, curl=(66, 84, 84)):
    f = [q for n in what if n in ("bone", "motors", "ring", "lower", "upper") for q in globals()[n]()]+(rams(el) if "rams" in what else [])+(P.rotx(link(), .2, -2.75, el/2) if "link" in what else [])
    g = [q for n in what if n in ("spine", "tray", "cooler", "wrist", "shells") for q in globals()[n]()]+(hand(curl) if "hand" in what else [])+(tiebar() if "tie" in what else [])
    return move(f+P.bend(g, el), (0, 0, B))
def at(p, B, el=0): q = P.bend([([p], 0)], el)[0][0][0] if p[2] < -3.1 else p; return (q[0], q[1], q[2]+B)
def lying(): return move(P.rotx(bone(), 0, 0, 90), (0, 0, B_LOAD))
def raising(B):
    """A cam on the hoist holds the head level until both pads are clear. It meters the tilt through 90 degrees."""
    u = min(1., max(0., (B-1.90)/1.05))
    angle = 90 * (1-u*u*(3-2*u))
    return angle, 1.58*math.sin(math.radians(angle))
# ---- looking and touching ------------------------------------------------------------------------
def tris(fs): return [(q[0][0], q[0][i], q[0][i+1]) for q in fs for i in range(1, len(q[0])-1)]
sub = lambda a, b: (a[0]-b[0], a[1]-b[1], a[2]-b[2]); dot = lambda a, b: sum(x*y for x, y in zip(a, b)); cross = lambda a, b: (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])
def seen(eye, p, T, slack=.10):
    d = sub(p, eye); n = math.sqrt(dot(d, d))
    for a, b, c in T:
        e1, e2 = sub(b, a), sub(c, a); h = cross(d, e2); k = dot(e1, h)
        if abs(k) < 1e-12: continue
        s = sub(eye, a); u = dot(s, h)/k
        if not 0 <= u <= 1: continue
        q = cross(s, e1); v = dot(d, q)/k
        if v < 0 or u+v > 1: continue
        w = dot(e2, q)/k
        if .02 < w < 1-slack/n: return False
    return True
def pts(fs, n=6):
    out = []
    for a, b, c in tris(fs):
        m = max(1, min(40, int(max(math.dist(a, b), math.dist(b, c), math.dist(a, c))/.08)))
        out += [tuple(a[k]+(b[k]-a[k])*i/m+(c[k]-a[k])*j/m for k in range(3)) for i in range(m+1) for j in range(m+1-i)]
    return out
def body(stand, S, floor=0): return min((math.dist(p[:2], stand) for p in S if floor+.10 < p[2] < floor+1.70), default=9)-BODY
def room(A, C):
    """Nearest sample pair up to 100 mm. Larger gaps report a lower bound."""
    r = .10
    def cells(points):
        buckets = {}
        for x, y, z in points:
            buckets.setdefault((math.floor(x/r), math.floor(y/r), math.floor(z/r)), set()).add((x,y,z))
        return buckets
    g = cells(C)
    best = r
    for (x,y,z), group in cells(A).items():
        for i in (-1, 0, 1):
            for j in (-1, 0, 1):
                for k in (-1, 0, 1):
                    nearby = g.get((x+i, y+j, z+k))
                    if nearby:
                        best = min(best, min(math.dist(p,q) for p in group for q in nearby))
    return best
RIG = lambda B, tip=0, open_=0, handle=0: frame()+driver()+step()+carriage(B)+head(B, tip, open_, handle)
B1, B2, B3 = B_RING, B_WORK, B_TOP
RINGED, ELBOW = ["bone", "motors", "ring", "lower"], ["bone", "motors", "ring", "lower", "link", "spine"]
CLAD = ELBOW+["rams", "upper"]; LIMB = CLAD+["tray", "cooler", "wrist"]; ALL = LIMB+["hand", "shells", "tie"]; HALF = (30, 38, 38)
LATCH = [(.905, .755, -t) for t in (3.78, 4.08, 4.38, 4.68)]                # on the forearm's front outer corner
r_ = lambda n, g, B, t: (n*math.cos(math.radians(g)), n*math.sin(math.radians(g)), B-t)
def tip(i): q = min((p for f in hand(HALF) for p in f[0] if abs(p[1]-(-.42+.28*i)) < .14 and p[2] < -6.6), key=lambda p: p[0]); return (q[0], -.42+.28*i, q[2])
def arm_name(side):
    return "Right" if side>0 else "Left"

def steps(s=1):
    """s 1: the right arm, its outside on the chain's side; -1: the left arm, the other way about. The mast itself stays.
    Each: name, scene, stand (x, f), floor under the feet, points to be seen and reached, points only to be seen."""
    m = lambda fs: fs if s > 0 else P.mp(fs, lambda p: (-p[0], p[1], p[2])); A = lambda *a: m(arm(*a)); o = lambda p: (s*p[0], p[1], p[2]); O = lambda *ps: [o(p) for p in ps]; r = lambda *a: o(r_(*a)); L = lambda x, f: (s*x, f)
    lean = raising(2.35)[0]; foot = (.56 if s > 0 else .15, 1.07*math.sin(math.radians(lean)), 2.35-1.07*math.cos(math.radians(lean)))
    return [
    ("2 roll the bone in", lambda: RIG(B_LOAD, 90, 80, 90)+cart(.65)+move(m(lying()), (0, .6, 0)), (0, 3.45), 0, [(.25, 2.85, 1.04)], [(0, .10, B_LOAD+.40)]),
    ("3 close the jaws", lambda: RIG(B_LOAD, 90, 80, 90)+cart(.05)+m(lying()), (1.50, .50), 0, [(.60, .05, B_LOAD+.30)], [(.30, .30, B_LOAD+.16)]),
    ("4 haul the bone up", lambda: RIG(2.35, lean)+cart(.05)+move(m(P.rotx(bone(), 0, 0, lean)), (0, 0, 2.35)), LAYOUT["stand"], 0, [(*LAYOUT["chain"][0], 1.4)], [foot]),
    ("5 pull the cart away", lambda: RIG(B1)+cart(.05)+A(["bone"], B1), (0, 2.85), 0, [(.25, 2.25, 1.04)], O((.10, .25, B1-1.56))),
    ("6 motors, ring: outer side", lambda: RIG(B1)+A(["bone", "motors", "ring"], B1), L(1.20, .60), 0, [r(.58, 10, B1, 1.66), r(.58, 80, B1, 1.66), r(.38, 305, B1, 1.42)], []),
    ("6 motors, ring: inner side", lambda: RIG(B1)+A(["bone", "motors", "ring"], B1), L(-1.10, .75), 0, [r(.58, 170, B1, 1.66), r(.41, 145, B1, 1.42), r(.42, 200, B1, 1.0)], []),
    ("6 motors, ring: from the step", lambda: RIG(B1)+A(["bone", "motors", "ring"], B1), (-1.15, -.95), .51, [r(.58, 260 if s > 0 else 280, B1, 1.66), r(.41, 225, B1, 1.42)] if s > 0 else [r(.58, 280, B1, 1.66)], []),
    ("7 capstan, one end", lambda: RIG(B1)+A(["bone", "motors", "ring"], B1)+m(capstan(B1, 50)), L(1.35, .85), 0, [r(1.30, 50, B1, 1.66)], [r(.58, 30, B1, 1.66)]),
    ("7 capstan, other end", lambda: RIG(B1)+A(["bone", "motors", "ring"], B1)+m(capstan(B1, 130)), L(-.72, 1.55), 0, [r(1.30, 130, B1, 1.66)], [r(.58, 110, B1, 1.66)]),
    ("8 haul up to work", lambda: RIG(4.0)+A(RINGED[:3], 4.0), LAYOUT["stand"], 0, [(*LAYOUT["chain"][0], 1.5)], [r(.58, 340 if s > 0 else 200, 4.0, 1.66)]),
    ("9 lower bone, bolts from below", lambda: RIG(B2)+A(RINGED, B2), L(1.25, .60), 0, [r(.40, 30, B2, 1.745), r(.40, 60, B2, 1.745)], []),
    ("9 the same, inner side", lambda: RIG(B2)+A(RINGED, B2), L(-1.25, .60), 0, [r(.40, 150, B2, 1.745)], []),
    ("10 roll the forearm in", lambda: RIG(B2)+A(ELBOW, B2)+cart(-.45, False), (0, 2.45), 0, [(.25, 1.80, 1.04)], O((.30, .44, B2-2.74))),
    ("11 draw the axles in", lambda: RIG(B2)+A(ELBOW, B2)+cart(-.45, False), (1.55, .40), 0, [(.67, .20, B2-2.75), (.67, .554, B2-3.104)], []),
    ("12 rams, upper pins, hoses", lambda: RIG(B2)+A(ELBOW+["rams"], B2)+cart(-.45, False), (1.30, -.15), 0, [(.44, -.42, B2-1.86)], []),
    ("12 the same from the step", lambda: RIG(B2)+A(ELBOW+["rams"], B2)+cart(-.45, False), (-1.05, -1.05), .51, [(-.44, -.42, B2-1.86), (-.12, -.48, B2-2.0)], []),
    ("13 oil up and down", lambda: RIG(B2)+A(ELBOW+["rams"], B2, 100)+cart(-.45, False), LAYOUT["press"], 0, [button("Down"), button("Up")], [(.67, .20, B2-2.75), at((.43, 0, -4.23), B2, 100)]),
    ("14 upper shells: outer side", lambda: RIG(B2)+A(CLAD, B2), L(1.45, .50), 0, O((.62, .10, B2-1.90), (.62, .10, B2-2.45)), []),
    ("14 upper shells: front", lambda: RIG(B2)+A(CLAD, B2), L(.95, 1.35), 0, O((.35, .59, B2-1.90), (0, .59, B2-2.30)), []),
    ("14 upper shells: back, from the step", lambda: RIG(B2)+A(CLAD, B2), (-1.05, -1.25), .51, [(-.40, -.59, B2-1.95), (-.62, -.1, B2-2.4)], []),
    ("15 pull the tray down", lambda: RIG(B2)+A(CLAD, B2)+move(m(P.bend(tray(.45), 90)), (0, 0, B2)), L(1.20, 1.60), 0, O(at((.52, .75, -4.0), B2, 90)), O(at((.30, .28, -4.225), B2, 90))),
    ("16 cooler, wrist and hand", lambda: RIG(B2)+A(LIMB+["hand"], B2, 90, (0, 0, 0)), L(1.35, 3.45), 0, O(at((.95, .1, -4.6), B2, 90), at((.60, 0, -6.1), B2, 90), at((.27, .42, -6.9), B2, 90), at((.27, -.42, -6.9), B2, 90)), []),
    ("17 forearm shells, latches", lambda: RIG(B2)+A(LIMB+["hand", "shells"], B2, 90, (0, 0, 0)), L(1.65, 1.60), 0, O(*[at(p, B2, 90) for p in LATCH]), []),
    ("18 glove", lambda: RIG(B2)+A(LIMB+["hand", "shells", "tie"], B2, 90, HALF)+glove(-1)+glove(1), L(-2.18, 4.90), 0, O((-GLOVE[0], GLOVE[1], 1.15)), O(at((-.30, .70, -6.86), B2, 90), at(tip(0), B2, 90), at(tip(3), B2, 90))),
    ("19 haul to the top", lambda: RIG(6.5)+A(ALL, 6.5), LAYOUT["stand"], 0, [(*LAYOUT["chain"][0], 1.5)], O((.62*s, 0, 6.5-2.2), at((1.08*s, 0, -4.2), 6.5, 90)) if s > 0 else [(.62, 0, 6.5-2.2), at((.93, 0, -4.2), 6.5, 90)]),
    ("20 let it sink straight", lambda: RIG(B3)+A(ALL, B3, 45), LAYOUT["press"], 0, [button("Down")], [(.67, .2, B3-2.75), at((1.08 if s > 0 else .93, 0, -4.2), B3, 45)]),
    ("21 open the jaws, from the crane's deck", lambda: RIG(B3)+A(ALL, B3, 0)+rigging(s), (DECK_X, 0), B3+DECK_H, [(.95, .30, B3+.30), (.60, .30, B3-.05)], [(.45, .10, B3-.22)]),
    ]
# ---- lift gear. Boxes are x0,x1,f0,f1,h0,h1 relative to the shoulder centre. ----
def yoke(side, stowed=False, gripping=True, travel=1.):
    """Hang on the east side of the mast. Only the four extensions change for the second arm."""
    boxes = {
        "upright": (-1.43, -1.27, -.10, .10, -.60, 1.56),
        "rail": (-1.43, -1.27, -1.10, 1.18, -.66, -.54),
        "beam": (-1.43, .12, -.10, .10, 1.50, BEAM_H),
        "hook": (-.35, .35, -.35, .35, BEAM_H, BEAM_H+.78),
        "hanger": (0, DECK_X, -.80, .80, BEAM_H, BEAM_H+.78),
        "posts and deck": (DECK_X-.83, DECK_X+.80, -.80, .80, DECK_H-.10, BEAM_H+.78)
    }
    lo, hi = sorted(side*x for x in LEG)
    if stowed:
        lo, hi = -.915, -.88
    # Close toes under the lugs before lifting 10 mm to the shoulder.
    # The stays pay out to the flat tops of the seats at the same time.
    travel = travel if gripping and not stowed else 0.
    toe = .62-.38*min(2*travel,1)
    rise = .010*max(2*travel-1,0)
    shoe_top = -.66-6.04*travel
    for sign in (-1, 1):
        suffix = " front" if sign>0 else " rear"
        f0, f1 = sorted((sign*.64, sign*.72))
        boxes["arm"+suffix] = (-1.75, hi, f0, f1, -.66, -.56)
        boxes["leg"+suffix] = (lo, hi, f0, f1, -.93, -.56)
        boxes["toe"+suffix] = (lo, hi, *sorted((sign*toe, sign*.72)), -.93+rise, -.87+rise)
        line_f = 1.13 if sign>0 else -1.05
        x = -.92 if stowed else -.24*side
        boxes["stay arm"+suffix] = (-1.75, x+.04, line_f-.04, line_f+.04, -.66, -.56)
        boxes["shoe"+suffix] = (x-.04, x+.04, line_f-.04, line_f+.04, shoe_top-.06, shoe_top)
        boxes["stay"+suffix] = (x-.02, x+.02, line_f-.02, line_f+.02, shoe_top, -.60)
    return boxes

def rigging(side):
    # The rider stands inside the deck envelope. Draw only its inboard rail in the sight test.
    parts = yoke(side)
    del parts["posts and deck"]
    parts["rail at rider"] = (DECK_X-.76, DECK_X-.64, -.76, .76, DECK_H, DECK_H+1.12)
    return move([q for b in parts.values() for q in box(*b, DEEP)], (0,0,B_TOP))

def envelope(shapes):
    return tuple(x for axis in zip(*(p for face in shapes for p in face[0])) for x in (min(axis),max(axis)))

def sweep(bounds, start, end):
    # Exact union for an axis-aligned box translating along a single axis.
    assert sum(a!=b for a,b in zip(start,end)) <= 1
    return tuple(v+d for i,(a,b) in enumerate(zip(start,end)) for v,d in zip(bounds[2*i:2*i+2],sorted((a,b))))

def separation(a,b):
    return max(max(a[i]-b[i+1], b[i]-a[i+1]) for i in (0,2,4))

def departure(side):
    """Bounds for the whole stroke, including the return route in reverse."""
    pickup = (0,0,B_TOP)
    dropped = (0,0,B_TOP-DROP)
    clear = (0,LEAVE,B_TOP-DROP)
    high = (0,LEAVE,FLIGHT)
    folded = yoke(side, True)
    deployed = yoke(side)
    # Split the straight arm by height. The shoulder sphere uses its design
    # radius even though the low-poly illustration falls short at the equator.
    limb = arm([part for part in ALL if part not in ("tie","hand")],0,0)
    lower = envelope([q for q in limb if max(p[2] for p in q[0]) <= -.58])
    palm, bar = envelope(hand()), envelope(tiebar())
    if side<0:
        lower = (-lower[1], -lower[0], *lower[2:])
        palm = (-palm[1], -palm[0], *palm[2:])
        bar = (-bar[1], -bar[0], *bar[2:])
    load = {
        "ball and neck": (-.338,.338,-.338,.338,-.45,.338),
        "box": (-.15,.15,-.15,.15,-1.55,-.45),
        "limb": lower,
        "hand": palm, "tie": bar,
    }
    def stroke(a,b):
        return {k:tuple((min if i%2==0 else max)(low,high)
                        for i,(low,high) in enumerate(zip(a[k],b[k]))) for k in a}
    ready = yoke(side, gripping=False)
    yield "lower", folded, (0,0,FLIGHT), pickup
    yield "extend", stroke(folded,ready), pickup, pickup
    yield "engage", stroke(ready,deployed), pickup, pickup
    yield "drop", {**deployed, **load}, pickup, dropped
    yield "advance", {**deployed, **load}, dropped, clear
    yield "rise", {**deployed, **load}, clear, high

def contact_checks(gap):
    """Measure the mating faces, including the commanded movement before loading."""
    tie = tie_parts()
    def vertices(part):
        return {tuple(round(v,8) for v in p) for face in part for p in face[0]}
    shaft = envelope(tie["bar"])
    # Full matching rings at both ends of each socket. A bounding-box
    # intersection alone could pass with the spigot missing or off axis.
    for end,(sign,_,_) in ENDS.items():
        shared = vertices(tie["bar"]) & vertices(tie["seat "+end])
        planes = sorted({sign*p[1] for p in shared})
        matches = len(planes)==2 and all(sum(sign*p[1]==y for p in shared)==16 for y in planes)
        depth = planes[-1]-planes[0] if matches else 0.
        gap(end+" socket engagement",depth,.040-1.e-8)
        if not matches or not math.isclose(depth,.040):
            raise AssertionError(f"{end} spigot misses its seat")
    # Exclude only the specified magnetic contact face from the approach
    # clearance. Check each shoe against the remaining tie parts as well.
    pieces = arm([part for part in ALL if part!="tie"],0,0)
    for end in ENDS:
        shoe = yoke(1)["shoe "+end]
        raised = yoke(1, travel=0)["shoe "+end]
        path = (*shoe[:5], raised[5])
        others = pieces+[q for k,faces in tie.items() if k!="seat "+end for q in faces]
        gap(end+" magnetic shoe to remaining load",min(separation(path,envelope([q])) for q in others))
    def overlap(a,b,axis):
        return min(a[axis+1],b[axis+1])-max(a[axis],b[axis])
    for side in (1,-1):
        def bound(part):
            q = envelope(part)
            return q if side>0 else (-q[1],-q[0],*q[2:])
        for end in ENDS:
            # Only the projecting ledge receives a toe. AR-169's backing
            # plate extends 38 mm lower, inboard of the toe path.
            faces = lifting_lugs()[end]
            ledge = [q for q in faces if max(abs(p[1]) for p in q[0])>.17]
            lug = bound(ledge)
            seat = bound(tie["seat "+end])
            name = arm_name(side)+" "+end
            # Check that each load path reaches the hook on both arms.
            residual = 0.
            for i in range(21):
                phase = i/20
                gear = yoke(side,travel=phase)
                shoe,stay,toe = [gear[k+" "+end] for k in ("shoe","stay","toe")]
                chain = ("hook","beam","upright","rail")
                paths = (chain+("stay arm "+end,"stay "+end,"shoe "+end),
                         chain+("arm "+end,"leg "+end,"toe "+end))
                for path in paths:
                    for a,b in zip(path,path[1:]):
                        residual = max(residual, separation(gear[a],gear[b]))
                # The entire line end must be on the magnet. The magnet
                # lands flat inside the receiver, never beside or below it.
                for axis in (0,2):
                    residual = max(residual, shoe[axis]-stay[axis],stay[axis+1]-shoe[axis+1],
                                   seat[axis]-shoe[axis],shoe[axis+1]-seat[axis+1])
                residual = max(residual, abs(stay[4]-shoe[5]), abs(shoe[4]-seat[5]-6.04*(1-phase)),
                               abs(lug[4]-toe[5]-.01*min(1,2*(1-phase))))
                if phase>=.50:
                    residual = max(residual, .035-overlap(lug,toe,0),.090-overlap(lug,toe,2))
            if residual>1.e-8:
                raise AssertionError(f"{name} load path misses contact by {residual:.6f} m")
            print(name+" grip reaches seat and lug, 21 positions")
            # Shaft, two holders and two pins carry the load into the cuff.
            # Test the shaft centre at each holder and the pin axis through it.
            holder = tie["holder "+end]
            pin = bound(tie["pin "+end])
            for ring in (holder[-2][0],holder[-1][0]):
                x,y,z = (sum(axis)/len(ring) for axis in zip(*ring))
                x *= side
                if z < -6:
                    connected = (abs(x-side*(shaft[0]+shaft[1])/2)<1.e-8
                                 and abs(z-(shaft[4]+shaft[5])/2)<1.e-8
                                 and shaft[2]<y<shaft[3])
                else:
                    # At t=5.40 the pin runs along f through the top of the strut.
                    connected = (abs(x-(pin[0]+pin[1])/2)<1.e-8 and pin[2]<y<pin[3]
                                 and abs((pin[4]+pin[5])/2-z+.04)<1.e-8)
                if not connected:
                    raise AssertionError(name+" holder disconnected")

def departure_checks(gap):
    structure = frame()+step()+driver()+carriage(B_TOP)+glove(-1)+glove(1)
    fixed = [envelope([q]) for q in structure]
    closed = [envelope([q]) for q in head(B_TOP)]
    opened = [envelope([q]) for q in head(B_TOP,0,80,90)]
    # The lower crossarms sit below all jaw sectors. Only the upright
    # comes up beside them. Include their changing width at mid-throw.
    half_width = max(abs(p[0]) for angle in range(81) for q in head(0,0,angle) for p in q[0])
    gap("Moving jaws beside yoke upright", -yoke(1)["upright"][1]-half_width)
    for side in (1,-1):
        limb = arm(ALL,0,0)
        body = [envelope([q]) for q in limb]
        if side<0:
            body = [(-q[1],-q[0],*q[2:]) for q in body]
        for phase, parts, start, end in departure(side):
            clearances = []
            for name, bounds in parts.items():
                swept = sweep(bounds,start,end)
                obstacles = fixed
                if phase in ("lower","extend","engage"):
                    obstacles = fixed+closed
                    # Toe and shoe strokes reach their actual bearing faces.
                    # Test those contacts separately below.
                    if phase!="engage" or not name.startswith(("toe ", "shoe ")):
                        d = min(separation(swept,sweep(q,(0,0,B_TOP),(0,0,B_TOP))) for q in body)
                        clearances.append((d,name+" to arm"))
                elif phase!="drop" or name!="ball and neck":
                    # During the coaxial drop the sphere starts inside the bell.
                    # Its bore, rear bracket and open jaw radii are checked separately.
                    obstacles = fixed+opened
                clearances.append((min(separation(swept,q) for q in obstacles),name))
            distance, closest = min(clearances)
            gap(f"{arm_name(side)} {phase} ({closest})",distance)

STEPS = steps()
# ---- checks --------------------------------------------------------------------------------------
def checks():
    bad = 0
    print("Stands: reach from the eye (at most %.2f), look up or down, sight, room round the body" % REACH)
    for name, scene, (x, y), fl, need, see in [(n+f" ({arm_name(side)} arm)", *q) for side in (1,-1) for n, *q in steps(side)]:
        S = scene(); T = tris(S); e = (x, y, fl+EYE)
        # Only faces inside the stand envelope can disqualify this pose.
        solid = pts([q for q in S if min(p[0] for p in q[0]) <= x+.60 and max(p[0] for p in q[0]) >= x-.60
                     and min(p[1] for p in q[0]) <= y+.60 and max(p[1] for p in q[0]) >= y-.60])
        r = max(math.dist(e, p) for p in need); up = max(need, key=lambda p: abs(p[2]-e[2])); a = math.degrees(math.atan2(up[2]-e[2], math.dist(up[:2], e[:2])))
        v = [seen(e, p, T) for p in need]; w = [seen(e, p, T) for p in see]; b = body((x, y), solid, fl); ok = r <= REACH and all(v) and all(w) and b >= TIGHT; bad += not ok
        print(f"  {'ok ' if ok else 'BAD'} {name:50} stand ({x:5.2f}, {y:5.2f}) reach {r:.2f} look {a:+3.0f}  sees {sum(v)}/{len(v)} parts, {sum(w)}/{len(w)} load  room {b:.2f}")
    bad += views()
    fixed = pts(frame()+step()+driver())
    print("Surface sample gaps capped at 0.10 m")
    def gap(label, distance, minimum=.02):
        nonlocal bad
        bad += distance < minimum
        print(f"{'BAD ' if distance < minimum else ''}{label} {distance:.3f} m")
    gap("Counterweight under crown", 8.50-(8.60-B_LOAD+.75))
    gap("Counterweight above plate", 8.60-B_TOP-.75-.02)
    # For each straight jaw facet find the closest point to the lift axis.
    # Test both the sphere and its neck through opening and through axial release.
    limit, released = 1., 1.
    for angle in range(81):
        for face in head(0, 0, angle):
            points = face[0]
            t = -points[0][2]
            if not (math.isclose(t, JAW[0]) or math.isclose(t, JAW[1])): continue
            for a, b in zip(points, points[1:]+points[:1]):
                if abs(a[2]-b[2]) > 1.e-6: continue
                x, y = a[:2]
                dx, dy = b[0]-x, b[1]-y
                fraction = min(1., max(0., -(x*dx+y*dy)/(dx*dx+dy*dy)))
                radial = math.hypot(x+fraction*dx, y+fraction*dy)
                limit = min(limit, math.hypot(radial, t)-.338, radial-.11)
                if angle == 80: released = min(released, radial-.338)
    gap("Jaw to ball and neck, closed contact permitted", limit, -1.e-8)
    gap("Open jaws to passing ball", released)

    # Rear pauldron ears and motor lugs extend BELOW the flange on a lying bone.
    # Bound the whole rotating bone during the swing, including the furthest rear lug.
    lift = []
    for i in range(106):
        B = 1.90+i*.01
        a = math.radians(raising(B)[0])
        lift.append(B-1.60*math.cos(a)-.41*math.sin(a))
    print("Bone swing: bottom above floor %.3f, trestles at %.3f" % (min(lift), B_LOAD-.15))
    bad += min(lift) < B_LOAD-.15+.03
    for B, bends, what, why in ((B_WORK, range(90, 101, 5), ["link", "spine", "rams"], "lifting off the cart"), (B_WORK, (90,), ALL, "finished, bent 90"), (B_TOP, range(0, 91, 5), ALL, "sinking straight")):
        qs = [pts(arm([w for w in what if w != "upper"], B, b)) for b in bends]
        gap(why+" above floor", min(min(p[2] for p in q) for q in qs))
        frame_points = fixed+pts(carriage(B))
        gap(why+" to frame", min(room([p for p in q if p[2] < B-1.75], frame_points) for q in qs))
    gap("Elbow over cart at seating", room(pts(arm(["link", "lower", "rams"], B_WORK)), pts(cart(-.45, False))))
    pad = at((0,-.30,-3.90),B_WORK,90)
    saddle = cart(-.45,False)
    deck = [p[1] for q in saddle if q[1]==RUB for p in q[0] if abs(p[2]-pad[2])<1.e-5]
    gap("Spine supported length", min(max(deck),at((0,-.30,-4.20),B_WORK,90)[1])-max(min(deck),pad[1]),.295)
    gap("Flange over moving saddle at 100 degrees",at((0,-.45,-4.22),B_WORK,100)[2]-pad[2],.05)
    low = min(p[2] for p in pts(arm(ALL, B_TOP, 0))); print("At the top: lowest %.2f, %.2f after the arm drops %.2f out of the head (its ball needs %.2f)" % (low, low-DROP, DROP, .338+.11))
    gap("Dropped arm above floor", low-DROP)
    gap("Ball clear of bell", DROP-.338-.11)
    gap("Ball through faceted bell", .35*math.cos(math.pi/28)*math.cos(math.radians(5))-.338, .008)
    gap("Ball past rear bracket", .40-.338)
    contact_checks(gap)
    departure_checks(gap)
    # A sampled point-to-point test missed a toe cutting the rear motor.
    # Instead bound both cylinder sections by capsules. Subtract a full step
    # from the distance to the swept toe boxes to cover between samples.
    toe_room = 1.
    for a, b in axes():
        length = math.dist(a,b)
        ds = length/10000
        for i in range(10001):
            x, f, z = (u+(v-u)*i/10000 for u,v in zip(a,b))
            radius = .05 if (i+1)*ds < .30 else .075
            d = math.hypot(max(LEG[0]-x,0,x-LEG[1]), max(.24-abs(f),0,abs(f)-.72), max(.86+z,0,-z-.93))
            toe_room = min(toe_room, d-radius-ds)
    gap("Toe sweep to motor envelopes", toe_room)
    gap("Toes below ears inside rear flange", .172-max(LEG))
    gap("Toe seating width", min(.20, max(LEG))-max(.08, min(LEG)), .034)
    gap("Toe seating depth", .33-yoke(1)["toe front"][2], .089)
    grip = yoke(1)
    for end in ("front","rear"):
        lug = grip["stay "+end]
        distance = min(separation(lug,envelope([q])) for q in arm([part for part in ALL if part!="tie"],0,0))
        gap("Stay to arm "+end,distance)
    line = [(-.24, y, z/20) for y in (1.13, -1.05) for z in range(21,145)]; gap("Lines at tie bar ends", room(line, fixed+pts(carriage(B_TOP)+head(B_TOP)+arm([w for w in ALL if w != "tie"], B_TOP, 0))))
    gap("Jaws opening under fork", min(room(pts([q for q in head(0, 0, o) if max(p[2] for p in q[0]) <= .001-JAW[0]]), pts(carriage(0))) for o in range(0, 81, 10)))
    man = lambda g, s: (1.35*math.cos(math.radians(g))+s*.45*math.sin(math.radians(g)), 1.35*math.sin(math.radians(g))-s*.45*math.cos(math.radians(g))); print("Capstan walk, bar at 50 to 130 degrees, either side of the bar: room %.2f; 80 in and 60 back is %.1f m" % (min(body(man(g, s), fixed) for g in range(50, 131, 5) for s in (1, -1)), 1.4*math.radians(140)))
    print("Uprights 1:%.0f, carriage top %.2f under the crown at 8.50, floor %.2f x %.2f, top %.2f" % (8.44/.36, B_TOP+.58, PLATE[1][1]+GLOVE[0]+.0925, 2.55+4.70, 8.86)); print("BAD: %d" % bad if bad else "all stands ok"); return bad
if __name__ == "__main__":
    if "pictures" in sys.argv: import mast_pictures; mast_pictures.main()
    else: sys.exit(1 if checks() else 0)
