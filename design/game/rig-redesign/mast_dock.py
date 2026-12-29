#!/usr/bin/env python3
"""The arm mast's cart at its dock, and the axle catcher: the settled solids of mast_cart.md as moving parts, and their proofs in fine steps.

    python3 -B design/game/rig-redesign/mast_dock.py            all proofs, under three minutes
    python3 -B design/game/rig-redesign/mast_dock.py picture    mast-cart.jpg beside this file

Cart metres: x across, s away from the mast, z up from the floor its wheels stand on. At the mast that floor is DOCK high, and s 0 lies at
f = o, the cart's place. All else is in mast metres (x, f, h), as in mast_cart.py, whose arm, shoes and steps this file uses.
"""
import heapq, itertools, math, multiprocessing, os, sys, time
import mast_cart as C
import mast as M
from mast_cart import kit, elbow, frame, shells, gauge, shift, steps, X, Y, Z, O, add, scale
box, rod, prism, turned = kit.box, kit.rod, kit.prism, kit.turned

DOCK, DIAG, HOME, BONE = .020, C.STROKE, C.ORIGIN, .05          # the strips' height; 60 mm on the slant; the two stops
BASE, WHEEL = (.25, 1.80), .11                                   # wheels' places along the cart, their radius
STRIP = (1.20, 2.10, 2.25)                                       # floor strips: from the plate, end of the flat, foot of the ramp
HV, HH, LV, LH, LEAN, FLAT = (.9929, .1808), (1.8108, .1808), .947, .604, -3, 90      # posts: hinges with the table down, lengths, angles raised and lying
BAR, GRIP, PUMP, LAID = (2.12, .24), (2.25, 1.00), 35, 77.3      # push bar: hinge, grip's middle; degrees pumped and lying
CAGE = (-.29, .075, .37)                                         # the catcher on the cart: axis x and z, start s
PAD = .11                                                        # the heel pad's outer edge from its middle; the inner one stands at -0.15
SEAT = -.230                                                     # the link's flat round each axle
PILOT, TRAVEL = .82, 1.01                                        # pilot's length; the axle's way in
BUTTON = .60                                                     # release button's place up the push bar's right leg, from the hinge
FAR = 2.50-1.16                                                  # the cart's place when its middle stands at f 2.50


# ---- solids, in cart metres ----------------------------------------------------------------------
def both(name, *shapes, cuts=()):
    """One piece each side: x given as (near, far) from the middle."""
    return [gauge(f"{name} {'RL'[s < 0]}", [f(s) for f in shapes], [f(s) for f in cuts]) for s in (1, -1)]

def bx(x0, x1, *r): return lambda s: box(*sorted((s*x0, s*x1)), *r)
def bar_x(y, z, x0, x1, r): return lambda s: rod((s*x0, y, z), (s, 0, 0), x1-x0, r)
def slot(s0, z0, r):
    """A 45 degree slot through a cheek: a roller's way with the table, from its low place."""
    a, b = (s0, z0), (s0-DIAG, z0+DIAG); m = r/math.sqrt(2)
    quad = [(a[0]-m, a[1]-m), (a[0]+m, a[1]+m), (b[0]+m, b[1]+m), (b[0]-m, b[1]-m)]
    return [lambda s, p=p: rod((s*.19, *p), (s, 0, 0), .035, r) for p in (a, b)]+[lambda s: prism(quad, "x", *sorted((s*.19, s*.225)))]

def bed():
    f = both("channel", bx(.22, .30, .13, 2.05, .14, .22), bx(.22, .30, .07, .13, .21, .22), bx(.22, .30, .07, .13, .14, .144), bx(.22, .23, .07, .13, .14, .22), bx(.21, .305, .07, .08, .14, .22),
             cuts=[bx(.235, .285, .04, .125, .145, .195)])
    f += both("side rail", bx(.36, .40, .385, 1.665, .14, .22), bx(.30, .36, .385, .425, .14, .22), bx(.30, .36, 1.0, 1.04, .14, .22), bx(.30, .36, 1.625, 1.665, .14, .22))
    f += both("corner", bx(.30, .40, 1.92, 2.05, .14, .22), bx(.328, .338, 2.05, 2.145, .16, .265), bx(.382, .392, 2.05, 2.145, .16, .265), cuts=[bar_x(*BAR, .32, .40, .0125)])
    f += both("cheek", bx(.195, .22, .39, .57, .085, .22), bx(.195, .22, 1.44, 1.62, .085, .22), cuts=slot(.50, .135, .0205)+slot(1.55, .135, .0205))
    f += [gauge("front beam", [box(-.30, .30, .15, .21, .08, .14)]), gauge("rear beam", [box(-.30, .30, 2.0, 2.05, .08, .22), box(-.022, -.012, 1.97, 2.0, .095, .145), box(.012, .022, 1.97, 2.0, .095, .145)])]
    for y in BASE: f += both(f"bracket {y}", bx(.22, .295, y-.05, y+.05, .22, .246), bx(.22, .46, y-.05, y+.05, .246, .262), lambda s, y=y: rod((s*.42, y, .262), Z, .013, .016))
    return f+[gauge("pump lug", [box(-.324, -.296, 1.925, 1.955, .22, .243)])]

def cradles():
    """Two rests on the left channel for the catcher's lower rods."""
    x, y, z = CAGE; return [gauge("cradle", [box(-.41, -.17, y+a, y+a+.03, .22, .235)]+[box(x+q-.02, x+q+.02, y+a, y+a+.03, .235, z-.0575-.018) for q in (-.0996, .0996)]) for a in (.050, .955)]

def table(u=0):
    f = both("rail", bx(.14, .19, .35, 1.96, .095, .175))+both("roller", bar_x(.50, .135, .19, .218, .020), bar_x(1.55, .135, .19, .218, .020))
    f += [gauge("cross", [box(-.14, .14, .35, .40, .095, .140), box(-.14, .14, 1.375, 1.405, .095, .140), box(-.14, .14, 1.80, 1.83, .095, .150)]+[box(a, a+.010, *r, .11, .14) for a in (-.022, .012) for r in ((1.335, 1.375), (1.405, 1.445))]
                +[box(a, a+.010, 1.83, 1.857, .088, .112) for a in (-.022, .012)])]
    y, z = HV; lean = math.radians(-LEAN); back = lambda y0, half, zz: y0+half/math.cos(lean)+(zz-HV[1])*math.tan(lean)
    f += both("V lug", bx(.080, .094, .95, 1.045, .095, .21), bx(.094, .14, .97, 1.02, .095, .145))+[gauge("V pin", [rod((-.094, y, z), X, .188, .014)])]
    f += both("V stop", lambda s: prism([(back(y, .03, .165), .165), (1.045, .165), (1.045, .26), (back(y, .03, .26), .26)], "x", *sorted((s*.045, s*.082))))
    y, z = HH[0]-.08, HH[1]
    f += both("heel lug", bx(.072, .086, 1.69, 1.93, .095, .205))+[gauge("heel pin", [rod((-.086, y, z), X, .172, .014)])]+both("rear pin", bar_x(HH[0]+.08, z, .072, .112, .014))
    f += both("heel stop", lambda s: prism([(back(y, .02, .175), .175), (1.774, .175), (1.774, .24), (back(y, .02, .24), .24)], "x", *sorted((s*.052, s*.073))))
    return shift(f, (0, -DIAG*u, DIAG*u))

LEVER = (.060*math.cos(math.radians(226.5)), .060*math.sin(math.radians(226.5)))
def lever(y, z, half):
    p = (y+LEVER[0], z+LEVER[1]); return [rod((-half, y, z), X, 2*half, .026)]+[kit.bar((a, y, z), (a, *p), .024, .010, X) for a in (-.017, .017)]+[rod((-.022, *p), X, .044, .008)]

def v_post(v=LEAN, u=0):
    """Hinge at the origin of its own metres, upright; laid towards the mast by v degrees."""
    f = both("V leg", bx(.045, .075, -.03, .03, 0, .85), bar_x(0, 0, .045, .075, .030), cuts=[bar_x(0, 0, .04, .08, .0145)])
    f += [gauge("V hub", lever(0, 0, .045), [rod((-.05, 0, 0), X, .10, .0145)]), gauge("V tie", [box(-.045, .045, -.015, .015, .42, .46)]), gauge("V head", [box(-.094, .094, -.028, .028, .815, .87)])]
    f += both("V cheek", lambda s: prism([(-.03, .845), (.03, .845), (.082, .920), (.082, .962), (-.082, .956), (-.082, .914)], "x", *sorted((s*.082, s*.094))))
    f += [gauge("V roller", [rod((-.080, y, z), X, .160, .026), rod((-.094, y, z), X, .188, .012)]) for y, z in ((.0599, .9501), (-.0599, .9439))]
    T = turned(O, X, v); return [p.moved((T[0], (0, HV[0]-DIAG*u, HV[1]+DIAG*u))) for p in f]

def heel_post(w=LEAN, u=0):
    a = math.radians(w); T = turned(O, X, w); y0, z0 = HH[0]-DIAG*u, HH[1]+DIAG*u; out = []
    front = both("front link", bx(.050, .070, -.02, .02, 0, LH), bar_x(0, 0, .050, .070, .020), bar_x(LH*0, LH, .050, .070, .020), cuts=[bar_x(0, 0, .04, .08, .0145), bar_x(0, LH, .04, .08, .0125)])
    front += [gauge("heel hub", [rod((-.05, 0, 0), X, .10, .024)]+lever(0, 0, .03)[1:], [rod((-.06, 0, 0), X, .12, .0145)]), gauge("link tie", [rod((-.05, 0, .30), X, .10, .014)])]
    rear = both("rear link", bx(.090, .110, -.02, .02, 0, LH), bar_x(0, 0, .090, .110, .020), bar_x(0, LH, .090, .110, .020), cuts=[bar_x(0, 0, .08, .12, .0145), bar_x(0, LH, .08, .12, .0125)])
    out += [p.moved((T[0], (0, y0-.08, z0))) for p in front]+[p.moved((T[0], (0, y0+.08, z0))) for p in rear]
    y, z = y0-LH*math.sin(a), z0+LH*math.cos(a)
    out += [gauge("heel pad", [box(-.140, .140, y-.15, y+PAD, z+.03, z+.05)])]+both("pad rib", bx(.072, .086, y-.105, y+.100, z-.02, z+.03))
    return out+[gauge("pad pin", [rod((-.086, y-.08, z), X, .172, .012)])]+both("pad stub", bar_x(y+.08, z, .072, .112, .012))

def ram(name, a, b, body, r, rr, long, half=.011):
    """A ram from a to b (s, z): its body stands at a, its rod is long and may not come out behind."""
    n = math.dist(a, b); d = (0, (b[0]-a[0])/n, (b[1]-a[1])/n); assert long+.017 < n < long+body-.02 and n > body+.004, (name, n)
    return [gauge(name, [rod((-half, *a), X, 2*half, .012), rod((0, *a), d, .03, .010), rod(add((0, *a), scale(d, .018)), d, body-.018, r)]), gauge(name+" rod", [rod(add((0, *a), scale(d, n-long)), d, long, rr), rod((-half, *b), X, 2*half, .012)])]
def rams(u=0, v=LEAN, w=LEAN):
    t = lambda p: (p[0]-DIAG*u, p[1]+DIAG*u)
    def tip(h, ang, back=0): q = math.radians(226.5+ang); return t((h[0]-back+.060*math.cos(q), h[1]+.060*math.sin(q)))
    return ram("V ram", t((1.350, .125)), tip(HV, v), .27, .014, .007, .29)+ram("heel ram", t((1.430, .125)), tip(HH, w, .08), .21, .014, .007, .23)+ram("lift ram", (1.985, .12), t((1.845, .100)), .105, .031, .014, .12)

def bar(b=0):
    y, z = BAR; dy, dz = GRIP[0]-y, GRIP[1]-z; f = both("bar leg", lambda s: rod((s*.36, 0, 0), (0, dy, dz), math.hypot(dy, dz), .020), bar_x(0, 0, .338, .382, .022))
    f += [gauge("grip", [rod((-.42, dy, dz), X, .84, .017)])]
    q = math.radians(110); f += [gauge("pump crank", [kit.bar((-.322, 0, 0), (-.322, .045*math.cos(q), .045*math.sin(q)), .020, .008, X), rod((-.345, 0, 0), X, .027, .012), rod((-.326, .045*math.cos(q), .045*math.sin(q)), X, .024, .006)])]
    n = math.hypot(dy, dz); u = (0, dy/n, dz/n); c = (BUTTON*u[1], BUTTON*u[2]); side = (0, -u[2], u[1])          # side: towards the mast, square to the leg
    f += [gauge("button housing", [rod((.382, *c), X, .054, .060), rod((.436, *c), X, .012, .050), rod(add((.36, 0, 0), scale(u, BUTTON-.045)), u, .09, .028)]), gauge("button cap", [rod((.434, *c), X, .026, .040)]),
          gauge("button cable", [rod(add((.36, 0, 0), add(scale(u, .06), scale(side, .024))), u, BUTTON-.10, .004)])]
    T = turned(O, X, -b); return [p.moved((T[0], (0, y, z))) for p in f]
def pump(b=0):
    q = math.radians(110-b); a = (1.940, .257); p = (BAR[0]+.045*math.cos(q), BAR[1]+.045*math.sin(q)); n = math.dist(a, p); d = (0, (p[0]-a[0])/n, (p[1]-a[1])/n)
    return [gauge("pump", [rod((-.316, *a), X, .012, .012), rod((-.310, *a), d, .11, .014)]), gauge("pump rod", [rod(add((-.310, *a), scale(d, n-.14)), d, .14, .007), rod((-.316, *p), X, .012, .011)])]

def wheels(k=0):
    out = []
    for s, y in itertools.product((1, -1), BASE):
        n = f"{'RL'[s < 0]}{y}"; f = [gauge("fork "+n, [box(-.034, .034, -.045, .045, .226, .238), rod((0, 0, .238), Z, .008, .03)]+[box(*sorted((q*.026, q*.034)), -.03, .03, .085, .226) for q in (1, -1)]), gauge("wheel "+n, [rod((-.020, 0, WHEEL), X, .040, WHEEL), rod((-.040, 0, WHEEL), X, .080, .010)])]
        T = turned(O, Z, k); out += [p.moved((T[0], (s*.42, y, 0))) for p in f]
    return out

def catcher(stage=0):
    """Foot ring against the link's flat at x -0.230, axis on (f, h) 0. stage: how far the draw rod's inner stage is out, up to 0.68."""
    pts = [(.115*math.cos(a), .115*math.sin(a)) for a in (math.radians(90+120*i) for i in range(3))]
    return [gauge("foot ring", [rod((SEAT-.020, 0, 0), X, .020, .135, .085)])]+[gauge("cage rod", [rod((-1.435, *p), X, 1.435+SEAT-.015, .018)]) for p in pts]+[gauge("end plate", [rod((-1.450, 0, 0), X, .020, .135, .022), rod((-1.450, 0, 0), X, .025, .05, .022)]),
            gauge("outer stage", [rod((-1.450, 0, 0), X, 1.195, .030, .0225)]), gauge("inner stage", [rod((-1.440+stage, 0, 0), X, 1.17, .022)])]
def stowed():
    """The catcher on the cart: turned a quarter so that its foot ring points at the mast."""
    x, y, z = CAGE; R, d = turned(O, Z, -90); return [p.moved((R, d)).moved((x, y+SEAT, z)) for p in catcher()]

def trestles():
    """Rear one with the nose, and the foot one; tops 0.84 and 0.74 over the mast's floor."""
    f = [gauge("rear trestle", [box(-.30, .30, .50, .65, .22, .27), box(-.060, .060, .50, .65, .27, .82)]), gauge("foot trestle", [box(-.30, .30, 1.47, 1.56, .22, .27), box(-.055, .055, 1.49, 1.54, .27, .72)])]
    f += both("nose arm", bx(.12, .16, -.426, .50, .22, .26)); d = HOME-BONE
    return f+[gauge("nose bar", [box(-.305, .305, .07+d, .13+d, .13, .22)], [bx(.235, .285, .04+d, .125+d, .145, .195)(s) for s in (1, -1)]+[bx(.232, .30, .08+d, .131+d, .144, .21)(s) for s in (1, -1)])]

def hooks(open_=0):
    """In mast metres. Shut they stand level behind the bed's end plates; open they drop 4.8 degrees."""
    f = []
    for s in (1, -1):
        h = gauge("hook", [box(s*.26-.018, s*.26+.018, 0, .235, -.010, .012), box(s*.26-.018, s*.26+.018, .2150, .235, .012, .028), rod((s*.26-.018, 0, 0), X, .036, .018)]); T = turned(O, X, -4.8*open_); f.append(h.moved((T[0], (0, -.58, .198))))
    return f
def dock():
    a, b, c = STRIP
    return both("strip", bx(.34, .54, a, b, 0, DOCK), lambda s: prism([(b, 0), (c, 0), (b, DOCK)], "x", *sorted((s*.34, s*.54))))+both("stop", bx(.20, .33, -.66, -.50, .02, .035), bx(.225, .238, -.61, -.55, .035, .225), bx(.282, .295, -.61, -.55, .035, .225), bx(.208, .230, -.61, -.3768, .170, .210))+[gauge("tie", [box(-.20, .20, -.66, -.58, .02, .030)])]

def cart(u=0, v=LEAN, w=LEAN, b=0, k=0, load="forearm"):
    f = bed()+table(u)+bar(b)+pump(b)+wheels(k)
    if load == "bone": return f+trestles()
    return f+v_post(v, u)+heel_post(w, u)+rams(u, v, w)+cradles()+stowed()


# ---- the floor, the arm, the mast ----------------------------------------------------------------
def floor(f, flat=STRIP[1], foot=STRIP[2]): return DOCK*max(0, min(1, (foot-f)/(foot-flat)))
def lift(f, **k):
    """A wheel over f: how high its foot stands."""
    return max(floor(f+q*.0055, **k)+math.sqrt(WHEEL**2-(q*.0055)**2)-WHEEL for q in range(-20, 21))
def rest(o, **k):
    """The cart's place in mast metres when its origin stands at f = o."""
    a, b = (lift(o+y, **k) for y in BASE); T = turned((0, BASE[0], 0), X, math.degrees(math.asin((b-a)/(BASE[1]-BASE[0])))); return T[0], (T[1][0], T[1][1]+o, T[1][2]+a)
def at(ps, o): T = rest(o); return [p.moved(T) for p in ps]
def mirror(ps, s): return ps if s > 0 else [p.moved((((-1, 0, 0), (0, 1, 0), (0, 0, 1)), O)) for p in ps]

def mast_solids(*fns):
    """mast.py's own boxes, bars and turned pieces as solids, caught while it draws them."""
    out, keep = [], (M.box, M.tube, M.K.G.beam)
    def tb(p, d, prof, *_):
        d = kit._unit(d); out.extend(gauge("mast", [rod(add(p, scale(d, a[0])), d, b[0]-a[0], max(a[1], 1e-4), 0, max(b[1], 1e-4), m=8)]) for a, b in zip(prof, prof[1:]) if b[0]-a[0] > 1e-5); return []
    M.box = lambda x0, x1, y0, y1, z0, z1, *_: out.append(gauge("mast", [box(x0, x1, y0, y1, z0, z1)])) or []; M.tube = tb; M.K.G.beam = lambda a, b, w, h, *_: out.append(gauge("mast", [kit.bar(a, b, w, h)])) or []
    try: [f() for f in fns]
    finally: M.box, M.tube, M.K.G.beam = keep
    return out


# ---- the nearest place of two groups -------------------------------------------------------------
GAPS, AT = {}, {}
def gap(p, q, d, best):
    """Free room between p (moved by d) and q if it is less than best; negative: how deep they cut."""
    lo = [max(a+e, b)-best/2 for a, b, e in zip(p.lo, q.lo, d)]; hi = [min(a+e, b)+best/2 for a, b, e in zip(p.hi, q.hi, d)]
    if any(a >= b for a, b in zip(lo, hi)): return best
    n = itertools.count(); heap = []; top = [-best]
    def push(l, h):
        c = [(a+b)/2 for a, b in zip(l, h)]; i, j = p.depth(c, d), q.depth(c); v = i+j if (i > 0) == (j > 0) else min(i, j); r = math.dist(l, h); top[0] = max(top[0], v)
        if v+r > top[0]+.0008: heapq.heappush(heap, (-v-r*.5, next(n), v+r, l, h))
    push(lo, hi); todo = 260
    while heap and todo:
        _, _, most, l, h = heapq.heappop(heap); todo -= 1
        if most <= top[0]+.0008: continue
        i = max(range(3), key=lambda k: h[k]-l[k]); m = (l[i]+h[i])/2; h2, l2 = list(h), list(l); h2[i] = l2[i] = m; push(l, h2); push(l2, h)
    return -top[0]
def cull(A, B, d=O, m=0.):
    """What of B lies within m of A's one big box: saves nine tenths of the comparing."""
    lo, hi = [min(p.lo[i] for p in A)+d[i]-m for i in range(3)], [max(p.hi[i] for p in A)+d[i]+m for i in range(3)]
    return [q for q in B if all(a < c and b < e for a, b, c, e in zip(q.lo, lo, hi, q.hi))]
def clear(A, B, where, d=O): C.clear(A, cull(A, B, d), where, d)
def near(what, A, B, d=O, touch=(), pos="", least=.0, want=.06):
    """Everything in A (moved by d) against everything in B. touch: pairs that bear on each other by design, judged at the kit's 1.5 mm."""
    best = GAPS.get(what, want); B = cull(A, B, d, best)
    for p in A:
        for q in B:
            if any(a+e-g > best or c-b-e > best for a, b, c, g, e in zip(p.lo, p.hi, q.lo, q.hi, d)): continue
            if any(p.key.startswith(a) and q.key.startswith(b) or p.key.startswith(b) and q.key.startswith(a) for a, b in touch):
                if x := kit.meet(p, q, d, 350): raise AssertionError((what, pos, p.key, q.key, round(x*1000, 1)))
                continue
            g = gap(p, q, d, best)
            if g < best: best = GAPS[what] = g; AT[what] = f"{p.key} to {q.key} {pos}"
            if g < least: raise AssertionError((what, pos, p.key, q.key, f"{g*1000:.1f} mm"))

JOINTS = [("roller", "cheek"), ("V leg", "V stop"), ("V leg", "V pin"), ("V hub", "V pin"), ("V ram", "cross"), ("V ram rod", "V hub"), ("front link", "heel"), ("heel hub", "heel pin"), ("heel hub", "front link"), ("rear link", "rear pin"),
          ("front link", "pad pin"), ("rear link", "pad stub"), ("heel ram", "cross"), ("heel ram rod", "heel hub"), ("lift ram", "cross"), ("lift ram", "rear beam"), ("bar leg", "corner"), ("pump crank", "corner"), ("pump", "pump"), ("button", "button"), ("button", "bar leg"), ("fork", "bracket"), ("wheel", "strip"), ("wheel", "mast"),
          ("strip", "mast"), ("stop", "mast"), ("V roller", "AR-331"), ("heel pad", "AR-"), ("stop", "channel"), ("stop", "nose bar"), ("cage rod", "cradle"), ("screw", "nut plate"), ("nut plate", "AR-257")]
EYE = 1.63
def span(a, b, d): n = max(1, math.ceil(abs(b-a)/d-1e-9)); return steps(a, b, n)
def moved(ps, T): return [p.moved(T) for p in ps]
def fixed(): return mast_solids(M.frame, M.step)+dock()+hooks(1)
def upper(s): return mirror(shift([q for q in elbow.moving(90) if q.piece.page in {"plate", "bone", "ties", "oil", "fixed"}], C.UP), s)
def load(s): return mirror(C.lower(frame.FRAME)+shift([q for q in elbow.moving(90) if q.piece.page == "rolling"], C.UP), s)
def flat(b=0): return cart(0, FLAT, FLAT, b)
def last(o, home): return moved_from(rest(home), rest(o))
def moved_from(A, B):
    """The move that takes a thing carried at place A to place B."""
    R = tuple(zip(*A[0])); S = kit._mm(B[0], R); return S, tuple(b-c for b, c in zip(B[1], kit._mv(S, A[1])))
def carried(ps, o, home):
    """ps as they stand at home, rolled to o: (parts, offset)."""
    T = last(o, home); return (ps, T[1]) if abs(T[0][1][2]) < 1e-9 else (moved(ps, T), O)

def level(flat=STRIP[1], foot=STRIP[2], first=HOME+.60):
    """Four wheels every 20 mm of both trips: level at both stops, and through the forearm's last 0.60 m."""
    worst = 0
    for home, start in ((HOME, first), (BONE, .299)):
        for o in span(2.6, home, .02):
            h = [lift(o+y, flat=flat, foot=foot) for y in BASE]; worst = max(worst, abs(h[0]-h[1]))
            if o <= start: assert max(abs(x-DOCK) for x in h) < 1e-6, ("wheels not level", round(o, 3), h)
    return f"both trips every 20 mm; level at both stops, from {first-HOME:.2f} m before the forearm's and {.299-BONE:.2f} m before the bone's; at most {worst*1000:.0f} mm across the wheels, {math.degrees(worst/1.55):.2f} degrees"

def roll_in(s, front=0, o0=2.4):
    c = at(cart(), HOME)+shift(load(s), (0, DIAG, -DIAG)); F = fixed()+upper(s)+([gauge("mast", [box(-.3, .3, -.3, .2, 0, front)])] if front else [])
    for o in span(o0, HOME, .02): ps, d = carried(c, o, HOME); near("Forearm rolled in", ps, F, d, JOINTS, f"origin {o:.2f}")
def bone_in(o0=1.6, drop=0):
    c = at(cart(load="bone"), BONE); F = fixed()+mast_solids(lambda: M.carriage(M.B_LOAD)); H = [p for p in M.pts(M.head(M.B_LOAD, 90, 80, 90))]; best = 9; rig = [p for p in M.pts(M.head(M.B_LOAD, 90, 80, 90)) if p[2] < 1.4]
    for o in span(o0, BONE, .02):
        ps, d = carried(c, o, BONE); near("Bone rolled in, cart", ps, F, d, JOINTS, f"origin {o:.2f}")
        T = last(o, BONE); q = tuple(a+b for a, b in zip(kit._mv(T[0], (0, 0, M.B_LOAD+drop)), T[1])); g = min(math.dist(p, q) for p in H)-.338
        if g < best: best = g; GAPS["Bone's ball into the open head"] = g; AT["Bone's ball into the open head"] = f"origin {o:.2f}"
        assert g > -.001, ("ball meets the head", o, g)
        if o < .7:
            for p in ps:
                for x in rig:
                    if all(a+e-.05 < v < b+e+.05 for v, a, b, e in zip(x, p.lo, p.hi, d)): v = -p.depth(x, d); assert v > 0, ("cart meets the head", p.key); AT["Bone's cart under the head"] = p.key+f" origin {o:.2f}"
    near("Trestles to the bed", trestles(), bed()+cradles()+table(), touch=[("rear trestle", ""), ("foot trestle", ""), ("nose arm", "front beam"), ("nose arm", "channel")])
    lying = M.pts(M.lying()); tops = [p for p in c if "trestle" in p.key]
    for t in tops: assert min((abs(x[2]-t.hi[2]) for x in lying if t.lo[1] < x[1] < t.hi[1] and abs(x[0]) < .06), default=9) < .012 or max(p.depth(x) for x in lying for p in [t]) < .002, "trestle's top"

def slant(s, back=0, stepped=.002):
    """The last 60 mm: the table with posts and load, at most 2 mm a step."""
    F, U, L = fixed(), upper(s), load(s); still = at(bed()+bar()+pump()+wheels()+cradles()+stowed(), HOME)
    clear(at(v_post(LEAN, 1)+heel_post(LEAN, 1), HOME), L, "posts under the load")
    rl = [p for p in at(v_post(LEAN, 1), HOME) if p.key == "V roller"]
    for p in rl: y, z = [(a+b)/2 for a, b in zip(p.lo, p.hi)][1:]; assert abs(math.dist((y, z), C.EYE[1:])-.216) < .0005, "roller off the eye"
    pad = [p for p in at(heel_post(LEAN, 1), HOME) if p.key == "heel pad"][0]; assert abs(pad.hi[2]-C.HEEL[2]) < .0005 and abs(pad.lo[1]+.15-C.HEEL[1]) < .0005, "pad off the heel"
    near("Forearm to the standing cart", L, still, touch=JOINTS)
    for i in range(math.ceil(.060/stepped)+1):
        u = min(1, i*stepped/.060); d = (0, DIAG*(1-u)+back, -DIAG*(1-u)); clear(L, U, "gear entry", d)
        near("Lift: load to the standing cart", L, still, d, JOINTS, f"{u*60:.0f} mm")
        near("Lift: table and posts to arm and mast", at(table(u)+v_post(LEAN, u)+heel_post(LEAN, u), HOME), U+F, touch=JOINTS, pos=f"{u*60:.0f} mm")

def inside(turned_by=(0,), tube=0):
    """The cart against itself: table, posts, their rams, bar, wheels."""
    still = bed()+cradles()+stowed()+([gauge("tube", [box(-.3, .3, .07, .13, .14, .22)])] if tube else [])
    for i in range(31): u = i/30; near("Table and lift ram in the bed", table(u)+rams(u)[4:], still+wheels(), touch=JOINTS, pos=f"{u*60:.0f} mm"); near("Raised posts to the bed, lifting", v_post(LEAN, u)+heel_post(LEAN, u)+rams(u)[:4], still+rams(u)[4:]+table(u), touch=JOINTS, pos=f"{u*60:.0f} mm")
    A = [LEAN+(FLAT-LEAN)*i/47 for i in range(48)]; V, W = {a: v_post(a) for a in A}, {a: heel_post(a) for a in A}; T = table(); R = lambda v, w: rams(0, v, w)
    for a in A:
        near("V post lying down, to the cart", V[a]+R(a, a)[:2], still+T+R(a, a)[2:], touch=JOINTS, pos=f"{a:.0f} deg"); near("Heel post lying down, to the cart", W[a]+R(a, a)[2:4], still+T+R(a, a)[:2]+R(a, a)[4:], touch=JOINTS, pos=f"{a:.0f} deg")
        near("Links to each other", [p for p in W[a] if p.key.startswith(("front", "heel h", "link"))], [p for p in W[a] if p.key.startswith(("rear", "pad", "heel p"))], touch=JOINTS, pos=f"{a:.0f} deg")
        for v, w in ((a, LEAN), (FLAT, a), (LEAN, a), (a, FLAT), (a, a)): near("V post to heel post", V[v]+R(v, w)[:2], W[w]+R(v, w)[2:4], touch=JOINTS, pos=f"{v:.0f}, {w:.0f} deg")
    for b in span(0, LAID, 2): near("Push bar to the cart", bar(b)+pump(b), bed()+rams()[4:]+wheels()+table()+heel_post()+heel_post(FLAT), touch=JOINTS, pos=f"{b:.0f} deg"); near("Push bar to the pump", bar(b)[:3], pump(b), touch=JOINTS, pos=f"{b:.0f} deg")
    other = [p for p in still if not p.key.startswith("bracket")]
    for k in range(-90, 91, 5):
        w = wheels(k); near("Wheels turned under the bed", w, still+table(0)+table(1)+rams()[4:], touch=JOINTS, pos=f"{k} deg")
        for p in w: x, y = 0, min(BASE, key=lambda q: abs(q-(p.lo[1]+p.hi[1])/2)); assert max(math.hypot(abs(a)-.42, b-y) for a in (p.lo[0], p.hi[0]) for b in (p.lo[1], p.hi[1])) < .175

def posts(s, way=1):
    """The load is on the shoes: the table sinks 60 mm, then both posts lie down; and up again on the second visit."""
    A = mirror(C.bare(90), s)+C.seats(90)
    for i in range(31): u = 1-i/30; near("Table sinking, to arm and shoes", at(table(u)+v_post(LEAN, u)+heel_post(LEAN, u), HOME), A, touch=JOINTS, pos=f"{60-u*60:.0f} mm")
    GAPS.pop("Table sinking, to arm and shoes", 0)
    for i in range(48):
        a = LEAN+(FLAT-LEAN)*i/47; a = a if way > 0 else 2*LEAN-a; near("V post lying down, to arm and shoes", at(v_post(a), HOME), A, pos=f"{a:.0f} deg"); near("Heel post lying down, to arm and shoes", at(heel_post(a), HOME), A, pos=f"{a:.0f} deg")
    near("Flat cart to arm and shoes", at(flat(), HOME), A)
def bend(s, to=70, c=None):
    c = at(c or flat(), HOME)
    for a in range(90, to-1, -1): near("Forearm bent to 70 over the flat cart", mirror(C.bare(a), s)+C.seats(a), c, pos=f"{a} deg")

def wrist(s): return mirror(C.handoff_load()+C.lower(C.shell_stock(9, 12)), s)+C.seats(90)
def bar_work(s):
    A = mirror(C.bare(90), s)+C.seats(90)+upper(s); man = [gauge("player", [rod((x, STAND_B, .02), Z, 1.68, .26)]) for x in (0, PUMP_X)]
    for b in span(0, PUMP, 1): p = at(bar(b), HOME); near("Bar pumped, to the player", p, man, pos=f"{b:.0f} deg", want=.4); near("Bar pumped, to the arm", p, A, pos=f"{b:.0f} deg", want=.4)
    for b in span(0, LAID, 2): near("Bar laid down outwards, to the bare arm", at(bar(b), HOME), A, pos=f"{b:.0f} deg", want=.4)
def walk_out(s, b=LAID, L=None):
    L = L or wrist(s); c = at(flat(b), HOME); F = fixed()
    for o in span(HOME, FAR, .02): ps, d = carried(c, o, HOME); near("Flat cart walked out under wrist and shells", ps, L, d, JOINTS, f"origin {o:.2f}"); near("Flat cart to strips, stop and mast", ps, F, d, JOINTS, f"origin {o:.2f}")

def axles(s):
    J = mirror(shift([p for p in elbow.moving(90) if p.piece.page not in {"caps", "upper", "lower"}], C.UP)+C.lower(frame.FRAME), s); a = [p for p in J if p.key == "AR-257"]; assert len(a) == 2
    return [p for p in J if p.piece.page not in {"press", "washers", "drums", "nuts"}], [(p, *((x+y)/2 for x, y in zip(p.lo, p.hi)))[2:] for p in a], a
def press(s, pilot=PILOT, by=.01):
    """Catcher on from the left, screw from the right, the axle home and the pilot into the catcher; both axes, one at a time."""
    J, axes, new = axles(s); there = at(cart(1), HOME)+fixed()
    for i, (f, h) in enumerate(axes):
        a = (0, f, h); cage = shift(catcher(), (0, f, h)); others = [gauge("pilot", [rod((-pilot/2, *axes[1-i]), X, pilot, .079, .035)])]
        for d in span(-1.2, 0, by): near("Catcher put on from the left", cage, J+others+there, (d, 0, 0), JOINTS+[("foot ring", "AR-255"), ("foot ring", "AR-256")], f"{-d:.2f} m out")
        for q in range(12):
            y, z = .11*math.cos(q*math.pi/6), .11*math.sin(q*math.pi/6); assert any(p.depth((SEAT+.001, f+y, h+z)) > 0 for p in J if p.key in ("AR-255", "AR-256")), ("nothing behind the foot ring", q*30)
        near("Draw rod through the elbow", shift(catcher(.68)[-1:], (0, f, h)), [gauge("pilot", [rod((-pilot/2, f, h), X, pilot, .079, .035)])], want=.02)
        screw = gauge("screw", [rod((.41, f, h), X, 1.29, .030)]); near("Draw screw to the elbow", [screw], J+others+there, want=.10)
        axle = new[i]; first = pilot/2+.60
        tight, loose = [[p for p in J if (p.key in ("AR-255", "AR-256")) == k] for k in (True, False)]          # the bores it fits closely are asked every 50 mm
        for n, e in enumerate(span(TRAVEL+(pilot-PILOT)/2, 0, by)):
            fit = loose+(tight if n % 5 == 0 or e == 0 else []); clear([axle], fit+cage[:-1]+others+[screw], "axle", (e, 0, 0)); p = gauge("pilot", [rod((e-.60-pilot, f, h), X, pilot, .079, .035)]); clear([p], fit+others, "pilot")
            nut = gauge("nut plate", [rod((.60+e, f, h), X, .020, .085, .0305)]); near("Pilot into the catcher", [p], cage, pos=f"{e:.2f} m to go", want=.02); near("Nut plate to the elbow", [nut], J+others+there, pos=f"{e:.2f} m to go", touch=JOINTS)
        assert p.lo[0] >= -1.43+.005 and p.hi[0] <= SEAT-.02-.30, ("pilot isn't held by the catcher", p.lo[0], p.hi[0])
        assert all(q.lo[0] <= -1.42 and q.hi[0] >= -.61 for q in cage if q.key == "cage rod")
        # Off again with the pilot in it, a quarter turn beside the mast, down, in under the links and onto its cradles.
        full = cage[:6]+[p]; way = there+J+others+[axle]; x, y, z = CAGE; mid = (SEAT-1.45)/2; tgt = (x, HOME+y+(1.45+SEAT)/2, z+DOCK)
        for d in span(0, -.80, .02): near("Catcher off, to the elbow", full, way, (d, 0, 0), JOINTS+[("foot ring", "AR-255"), ("foot ring", "AR-256"), ("pilot", "AR-")], f"{-d:.2f} m out")
        c = (mid-.80, f, h)
        for q in span(0, -90, 3): near("Catcher carried past step and cart", moved(full, moved_from((kit.I3, (mid, f, h)), (turned(O, Z, q)[0], c))), way, touch=JOINTS, pos=f"turned {-q:.0f}")
        turnd = moved(full, moved_from((kit.I3, (mid, f, h)), (turned(O, Z, -90)[0], c))); path = [c, (mid-.80, tgt[1], h), (-1.20, tgt[1], .66), (x, tgt[1], .66), tgt]; stand = [p for p in way if p.key not in {"foot ring", "cage rod", "end plate", "outer stage", "inner stage"}]
        for a, b in zip(path, path[1:]):
            for t in span(0, math.dist(a, b), .02): t /= math.dist(a, b); near("Catcher carried past step and cart", turnd, stand, tuple(u+(v-u)*t-w for u, v, w in zip(a, b, c)), JOINTS, f"on its way at x {a[0]+(b[0]-a[0])*t:.2f}")


# ---- the player ----------------------------------------------------------------------------------
def body(name, at_, solids): near("Body room, stand "+name, [gauge("player", [rod((*at_, .10), Z, 1.60, .26)])], solids, want=.6, touch=[])
def reach(name, eye, p): n = math.dist(eye, p); GAPS["Reach left, stand "+name] = min(GAPS.get("Reach left, stand "+name, 9), 2.35-n); assert n < 2.35, ("out of reach", name, n)
def sight(name, eye, p, solids, own=()):
    n = math.dist(eye, p); m = int(n/.012)
    for q in solids:
        if q.key.startswith(tuple(own) or ("\0",)): continue
        if any(max(a, b) < lo or min(a, b) > hi for a, b, lo, hi in zip(eye, p, q.lo, q.hi)): continue
        for i in range(1, m):
            if i*.012 > n-.02: break
            if q.depth(tuple(a+(b-a)*i*.012/n for a, b in zip(eye, p))) > 0: raise AssertionError(("hidden", name, q.key, tuple(round(v, 3) for v in p)))
def picture(name, eye, aims, load):
    w, a, v = M.in_view(eye, aims, load); k = "Share of the half picture, stand "+name; GAPS[k] = max(GAPS.get(k, 0), w); assert w <= .95, ("out of the picture", name, round(w, 2), [tuple(round(x) for x in q) for q in v])
def cart_at(o, *k): return at(cart(*k) if k else flat(), o)
def spot(o, x, y, z): R = rest(o); return tuple(a+b for a, b in zip(kit._mv(R[0], (x, y, z)), R[1]))
MARKS = [(.140, .6432, 1.6426, 1), (.140, .4580, 1.7045, 0)]        # scribed on the front teeth: rolling gear at 70 degrees, fixed gear at -10; the mesh itself hides behind the crest
PUMP_X, STAND_B = .45, 2.75
def grip(o, b=0): r = math.radians(-b); y, z = GRIP[0]-BAR[0], GRIP[1]-BAR[1]; return lambda x: spot(o, x, BAR[0]+y*math.cos(r)-z*math.sin(r), BAR[1]+y*math.sin(r)+z*math.cos(r))
def button(o, b=0): r = math.radians(-b); y, z = (GRIP[0]-BAR[0])*BUTTON/math.dist(BAR, GRIP), (GRIP[1]-BAR[1])*BUTTON/math.dist(BAR, GRIP); return spot(o, .461, BAR[0]+y*math.cos(r)-z*math.sin(r), BAR[1]+y*math.sin(r)+z*math.cos(r))
def hands():
    """Hands on the bar while it is pumped or lying, and a wheel at any turn, against the button; the cap faces away from both."""
    own = lambda b: [p for p in bar(b) if p.key.startswith("button")]
    for b in range(0, PUMP+1, 5):
        g = grip(HOME, b); h = [gauge("hand", [rod(tuple(v-w for v, w in zip(g(x-.05*q), (0, 0, 0))), (q, 0, 0), .10, .055)]) for x, q in ((.25, 1), (-.25, 1), (.29, 1))]; near("Hands pumping, to the button", at(own(b), HOME), h, pos=f"{b} deg", want=.4)
    near("Hand on the lying bar's end, to the button", at(own(LAID), HOME), [gauge("hand", [rod(grip(HOME, LAID)(.35), X, .10, .055)])], want=.4)
    for k in range(-90, 91, 5):
        for b in (0, PUMP, LAID): near("Wheels turned, to the button", own(b), wheels(k), pos=f"{k} deg", want=1.)
def player(s, only=None):
    A = mirror(C.bare(90), s)+C.seats(90)+upper(s); own = ("grip", "bar leg"); push = STAND_B-HOME
    for o in (1.9, .9, .15, HOME):                                                                       # a, h: the bar pushed in loaded, pulled out flat
        for n, c in (("a", at(cart(), o)+moved(shift(load(s), (0, DIAG, -DIAG)), last(o, HOME))), ("h", cart_at(o))):
            e = (0, o+push, EYE); body(n, e[:2], c); g = grip(o); front = [spot(o, x, .08, .22) for x in (-.26, .26)]
            for x in (-.25, .25): reach(n, e, g(x)); sight(n, e, g(x), c, own)
            picture(n, e, [g(0)], front)
    # Check the approach on centre and the working place beside the bar.
    for x_eye in (0, PUMP_X):
        e = (x_eye, STAND_B, EYE); c = at(cart(1), HOME)
        for b in range(0, PUMP+1, 5):
            k = at(cart(1, LEAN, LEAN, b), HOME); body("b", e[:2], k+load(s))
            for x in (-.25, .25): reach("b", e, grip(HOME, b)(x)); sight("b", e, grip(HOME, b)(x), k+load(s), own)
        picture("b", e, [grip(HOME)(0)], [(s*x, f, h) for x, f, h, _ in MARKS])
        for m in MARKS:
            for u in (0, .5, 1): sight("b, gear marks", e, (s*m[0], m[1]+m[3]*DIAG*(1-u), m[2]-m[3]*DIAG*(1-u)), upper(s)+shift(load(s), (0, DIAG*(1-u), -DIAG*(1-u)))+c, ())
    hands(); J, axes, new = axles(s); e = (2.25, .38, EYE)
    for f, h in axes:
        w = [gauge("rim", [rod((1.685, f, h), X, .03, .202, .175)]), gauge("rim", [rod((1.60, f, h), X, .12, .05)])]; body("c", e[:2], J+c+w); reach("c", e, (1.70, f, h-.185)); reach("c", e, (1.70, f, h+.185)); sight("c", e, (1.72, f, h), J+c)
        seen = [any(not_hidden("c", e, (.55+d, f+.081*math.cos(q), h+.081*math.sin(q)), J+w+[gauge("nut plate", [rod((.60+d, f, h), X, .020, .085)])]) for q in range(12)) for d in span(TRAVEL, 0, .10)]
        assert seen[0] and all(seen[-3:]) and sum(seen) >= 7, ("axle's end hidden", seen)
        picture("c", e, [(1.70, f, h)], [(.60, f, h), (.60+TRAVEL, f, h)])
    for n, S, e, t in (("l, button", wrist(s), (1.00, 2.95, EYE), LAID), ("f approach", A, (1.45, 1.95, EYE), 0), ("f", A, (1.30, 1.95, EYE), 0)): b = button(HOME, t); full = S+at(cart(1, b=t), HOME); body(n, e[:2], full); reach(n, e, b); sight(n, e, b, full, ("button cap",))
    picture("f", e, [b], [spot(HOME, 0, *p) for p in ((1.0, 1.17), (.50, .67), (.05, .20), (1.80, .87), (1.21, .23))])
    e = (.95, 2.10, EYE); k = at(cart(1), HOME)+fixed(); body("pin", e[:2], A+k)
    for x in (.53, .62): reach("pin", e, spot(HOME, x, 2.129, .29)); sight("pin", e, spot(HOME, x, 2.129, .29), A+k)
    L = wrist(s); c = flat(LAID)
    for o in span(HOME, FAR, .10):
        e = (1.00, o+2.95-HOME, EYE); k = at(c, o); body("l, walking", e[:2], k+L); g = grip(o, LAID)(.40); reach("l, walking", e, g); sight("l, walking", e, g, k+L, own); picture("l, walking", e, [g], [spot(o, x, y, z) for x, y, z in ((.40, 2.05, .20), (.42, 1.80, .11), (-.30, 2.05, .20))])
def not_hidden(*a):
    try: sight(*a); return True
    except AssertionError: return False


# ---- simple loads ---------------------------------------------------------------------------------
def loads(ram=.050, rod_r=.018):
    g, W = 9.81, 1258; v, h = 501*g, 757*g; s = (v*1.0+h*1.8)/(v+h); r0, r1 = .50-DIAG, 1.55-DIAG; share = (s-r0)/(r1-r0); N = W*g*math.sqrt(2); roll = N*max(share, 1-share)/2; E = 206e9
    push = W*g*(1+math.tan(math.atan(.03)))/(1-.03); p = push/(math.pi/4*ram**2); hertz = .418*math.sqrt(roll/.018*E/.020); pin = roll*.013/(math.pi/32*.024**3)
    tube = lambda a, b, t: (a*b**3-(a-2*t)*(b-2*t)**3)/12; euler = lambda I, L: math.pi**2*E*I/L**2
    V = euler(2*tube(.06, .03, .004), 2*LV)/v; K = euler(.040*.020**3/12, 2*LH)/(h/4); stop = v*LV*math.sin(math.radians(3))/.075; back = h*LH*math.sin(math.radians(3))/.055
    screw = 60*2*math.pi*.4/.2525; cage = 3*euler(math.pi*rod_r**4/4, 1.02)/5000; kg = 7850*(math.pi*(.135**2-.085**2)*.02+3*math.pi*.018**2*1.025+math.pi*.135**2*.02+math.pi*(.030**2-.0225**2)*1.03+math.pi*.022**2*1.02)
    assert p < 8e6 and hertz < 1.2e9 and pin < 250e6 and min(V, K) > 5 and cage > 20, (p, hertz, pin, V, K, cage)
    return [f"rollers: {share*100:.0f} % of the load on the rear pair, {roll/1000:.1f} kN each, {hertz/1e6:.0f} MPa on the slot, axle {pin/1e6:.0f} MPa", f"lift ram: {push/1000:.1f} kN, {p/1e6:.1f} MPa in 50 mm", f"posts against buckling: V {V:.0f} times its load, heel links {K:.0f} times; stops {stop/1000:.1f} and {back/1000:.1f} kN",
            f"catcher: 60 Nm at the wheel is {screw/1000:.1f} kN; its rods stand {cage:.0f} times 5 kN; it weighs {kg:.0f} kg"]


# ---- wrong cases every proof has to refuse --------------------------------------------------------
def refuses(name, fn):
    keep = dict(GAPS), dict(AT)
    try: fn()
    except AssertionError as e: GAPS.clear(); GAPS.update(keep[0]); AT.clear(); AT.update(keep[1]); return f"  refused: {name}: {str(e.args[0])[:110]}"
    raise SystemExit("A planted fault passed: "+name)
def unseated():
    global SEAT; keep, SEAT = SEAT, -.395
    try: press(1, by=.1)
    finally: SEAT = keep
def low_button():
    global BUTTON; keep, BUTTON = BUTTON, .75
    try: hands()
    finally: BUTTON = keep
def plants():
    yield refuses("the button 0.15 higher, under the hand", low_button)
    yield refuses("strips 0.30 shorter", lambda: level(1.80, 1.95))
    yield refuses("something 0.30 high left before the stop", lambda: roll_in(1, .30, HOME+.1))
    yield refuses("bone 20 mm too high for the head", lambda: bone_in(.30, .020))
    yield refuses("load 6 mm out along the arm", lambda: slant(1, .006, .06))
    yield refuses("a straight front beam between the channels", lambda: inside(tube=1))
    yield refuses("posts laid away from the mast", lambda: posts(1, -1))
    yield refuses("forearm bent to 58", lambda: bend(1, 58))
    yield refuses("bar left upright under the wrist", lambda: walk_out(1, 0))
    yield refuses("the old pilot, 0.96 long", lambda: press(1, .96, by=.1))
    yield refuses("the catcher at the old x -0.395", unseated)
    yield refuses("lift ram of 40 mm", lambda: loads(.040))


def picture_file():
    """The loaded cart at the mast with the bar pumped, and the flat cart walked out under the wrist; a 1.70 m person in each."""
    import mast_glove_pictures as Q
    from PIL import Image, ImageDraw, ImageFont
    Y, S, K, G, MAN = M.YEL, M.SLATE, M.RUB, M.STEEL, (36, 84, 140); size = (890, 760)
    tint = (("rail", Y), ("cross", Y), ("V ram", G), ("heel ram", G), ("lift ram", G), ("V roller", G), ("V", Y), ("front link", Y), ("rear link", Y), ("heel pad", K), ("heel", Y), ("pad", Y), ("bar leg", Y), ("grip", K), ("wheel", K), ("button", (196, 60, 42)), ("strip", S), ("hook", Y), ("roller", G), ("foot ring", G), ("cage", G), ("end plate", G), ("sole", Y), ("aft", Y), ("front stop", Y), ("carrier", S), ("rail", S))
    col = lambda p: next((c for k, c in tint if p.key.startswith(k)), S)
    def paint(ps, c=None): return [(f[0], c or col(p)) for p in ps for f in p.faces()]
    def man(x, f, turn, hand): return [([(x+(a-x)*.971, f+(b-f)*.971, h*.971) for a, b, h in q[0]], MAN) for q in M.P.man(x, f, turn, (hand[0], hand[1], hand[2]/.971))]
    plate, tower = M.box(-1.02, 1.6, -1.8, 1.2, 0, .02, M.DEEP), M.box(.34, .70, -1.80, -1.40, .02, 3.2, S)+M.box(-.70, -.34, -1.80, -1.40, .02, 3.2, S)
    a = plate+tower+paint(dock()+hooks())+paint(upper(1), (150, 156, 163))+paint(load(1), (205, 197, 186))+paint(at(cart(1, LEAN, LEAN, 20), HOME))+man(PUMP_X, STAND_B, 180, grip(HOME, 20)(.25))
    b = plate+tower+paint(dock()+hooks(1))+paint(wrist(1), (205, 197, 186))+paint(at(flat(LAID), .95))+man(1.0, .95+2.95-HOME-.1, 150, grip(.95, LAID)(.42))
    im = Image.new("RGB", (1800, 850), (248, 247, 243)); d = ImageDraw.Draw(im); font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 28)
    for i, (fs, t, eye, aim) in enumerate(((a, "Pumping the bar lifts the forearm into the gear", (5.2, 3.6, 2.3), (0, .95, .95)), (b, "Later: flat, and out under the wrist", (6.0, 4.6, 1.5), (0, 1.9, .95)))):
        im.paste(Q.shot(fs, eye, aim, 46, size), (7+i*897, 80)); d.text((16+i*897, 28), t, fill=(30, 34, 40), font=font)
    im.save(os.path.join(os.path.dirname(os.path.abspath(__file__)), "mast-cart.jpg"), quality=88)


def arm(s):
    for fn in (roll_in, slant, posts, bend, bar_work, walk_out, press, player): fn(s)
    return s, GAPS, AT
def main():
    t0 = time.time()
    def say(*a): print(f"{time.time()-t0:5.0f} s ", *a, flush=True)
    say(level()); bone_in(); inside(); say("bone's trip; the cart against itself")
    with multiprocessing.get_context("fork").Pool(2) as pool:                                            # each arm in a process of its own
        for s, G, A in pool.imap(arm, (1, -1)):
            say(M.arm_name(s).lower(), "arm: rolled in, lifted, let go, bent, bar, walked out, axles pressed, player")
            for k, v in G.items():
                if k not in GAPS or (v > GAPS[k]) == k.startswith("Share"): GAPS[k] = v; AT[k] = A.get(k, "")
    for l in loads(): say(l)
    for k in sorted(GAPS): print(f"  {k:52} "+(f"{GAPS[k]:.2f}" if k.startswith("Share") else f"{GAPS[k]*1000:5.0f} mm   {AT.get(k, '')}"))
    for l in plants(): print(l, flush=True)
    say("ALL PASS")

if __name__ == "__main__":
    kit._turn()
    picture_file() if "picture" in sys.argv else main()
