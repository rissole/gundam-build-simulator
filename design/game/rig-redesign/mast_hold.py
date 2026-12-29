#!/usr/bin/env python3
"""The arm mast's elbow hold: its settled solids as moving parts, and the proofs behind "The elbow hold" in mast_cart.md.

    python3 -B design/game/rig-redesign/mast_hold.py            all proofs, about 3 minutes
    python3 -B design/game/rig-redesign/mast_hold.py quick      without mast_cart.py's own long checks
    python3 -B design/game/rig-redesign/mast_hold.py picture    mast-elbow-hold.jpg

Mast metres (x, f, h). A side is s = 1 (right) or -1. The hold's place is the drum it stands under: f, h; `open_` is the
shoe's way out along x, 0 closed. It pushes level and nothing else: the links keep the lower axle on its arc.
"""
import math, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import mast_cart as C
import mast as M
from mast import K
import kit
from mast_cart import block, clear, steps, bare, drum, shift, lower, add
from frame_fit import gauge

PARK, OPEN, TOP, LOW = -.846, .170, 1.3964, 1.25                             # shoe's middle when parked; way out; carrier's stops
BEAM, S1, S2 = 1.32, .74, .6596                                              # beam's middle; how far each stage runs, 1.3996 together
WHEEL = (-.04, -.075)                                                         # wheel's axis from the drum's
GRIP, STANDOFF = -.286, .80                                                   # drawer grip's height from the drum's; carrier's outer face
STAND = {"d": [(.95, .10), (.95, 1.45)], "e": [(1.55, .36)], "g": [(1.65, .35)], "home": [(1.50, .95), (1.50, -.10)]}


def hold(f, h=TOP, open_=0, sides=(1, -1), wheel=True, beam=True, both=True):
    """Every solid of the hold standing at f, h. The left arm is the right one mirrored, so by default both sides carry the wheel and
    the grip, which the machine has on the right only: one run then proves both arms."""
    out = []
    for s in sides:
        def b(name, x0, x1, f0, f1, h0, h1, o=0, F=f, H=h): out.append(block(name, *sorted((s*(x0+o), s*(x1+o))), F+f0, F+f1, H+h0, H+h1))
        b("sole", .545, .622, -.295, .295, -.31, -.25, open_)
        b("front stop", .545, .622, .25, .295, -.25, .012, open_)
        b("aft stop", .545, .80, -.295, -.25, -.25, .012, open_)
        for y in (-.25, .205): b("lip", .612, .622, y, y+.045, -.06, .012, open_)          # stands before the rim's end face: keeps the shoe from being drawn in
        b("shoe handle", .80, .90, -.285, -.26, -.22, -.06, open_)
        b("drawer grip", .5415, .6315, .29, .395, GRIP-.015, GRIP+.015, open_)
        b("carrier", .72, .80, -.345, -.297, -.25, .15)
        b("pin", .72, .80, -.297, -.245, .014, .08)
        b("lamp", .80, .878, -.366, -.274, .16, .31)
        if wheel and (both or s > 0):
            b("wheel arm", .72, .80, -.245, .03, .02, .08); b("wheel plate", .72, .80, -.11, .03, -.11, .02)
            out.append(handwheel(add((s*STANDOFF, f, h), (0, *WHEEL)), s))
        if beam: out += beams(f, s)
    return out


def handwheel(at, s=1):
    """The kit's wheel, its flange at `at`, axis out: flange, hub, rim with spokes, spinner's circle, lamp's bracket."""
    x, y, z = at; X = (s, 0, 0); e = lambda d: (x+s*d, y, z)
    return gauge("hand wheel", [kit.rod(at, X, .060, .065), kit.rod(e(.060), X, .040, .030), kit.rod(e(.100), X, .055, .202), kit.rod(e(.155), X, .100, .202), kit.box(*sorted((x, x+s*.046)), y-.010, y+.010, z+.06, z+.246)])


def beams(f, s):
    """Sleeve, two stages, nose, hose reel and hose. Both stages share the way out in step."""
    u = (f-PARK)/(S1+S2); a, c = -1.30+S1*u, f-.42; out = []
    def b(name, x0, x1, *r): out.append(block(name, *sorted((s*x0, s*x1)), *r))
    b("sleeve", .705, .81, -2.50, -1.34, BEAM-.07, BEAM+.07)
    b("stage 1", .722, .798, a-1.20, a, BEAM-.06, BEAM+.06)
    b("stage 2", .730, .790, c-1.20, c, BEAM-.052, BEAM+.052)
    b("nose", .722, .798, c, f-.345, BEAM-.08, BEAM+.08)
    b("reel", .745, .795, -1.425, -1.285, 1.085, 1.225)
    b("hose", .762, .778, -1.355, f-.36, 1.209, 1.225)
    return out


def at_angle(a, open_=0, **k): f, h = drum(a); return hold(f, h, open_, **k)
def seats(a=90, slide=0):
    """What mast_cart.py calls the saddles, with the wheel on."""
    f, h = drum(a); return hold(f, h, slide)


def mast(hooks=True):
    """Everything fixed that stands near: uprights, gussets, rakers, step, hoist, and the hooks with what hangs in them."""
    out = []
    for s in (1, -1):
        def b(n, x0, x1, *r): out.append(block(n, *sorted((s*x0, s*x1)), *r))
        b("upright", .34, .70, -1.80, -1.40, .06, 8.5); b("rail", .37, .58, -1.40, -1.34, .06, 8.5); b("raker", .42, .62, -2.55, -1.80, .02, 3.0); b("feet, gussets", .28, .98, -2.06, -1.30, .02, .85)
    out += [block("step", -1.66, -.84, -1.80, .08, .02, .52), block("handrail", -1.66, -1.58, -1.80, -.62, .4, 1.635), block("hoist", .70, 1.46, -1.78, -1.42, 1.86, 2.69)]
    if hooks:
        out += [block("hook plate", .70, .725, -1.78, -1.42, *r) for r in ((.97, 1.17), (1.44, 1.56))]
        out += [gauge(n, [kit.rod((x, f, a), C.Z, b-a, r)]) for n, x, f, r, a, b in (("tie bar", .97, -1.43, .10, .30, 2.46), ("turning bar", 1.12, -1.62, .045, .40, 1.58), ("draw screw", .95, -1.72, .05, .22, 1.52), ("draw screw's wheel", .95, -1.72, .205, 1.60, 1.72))]
    return out


def carriage(B):
    return [block(n, *r, B+a, B+b) for n, *r, a, b in (("plate", -.66, .66, -1.32, -1.13, -.72, .58), ("shoes", -.62, .62, -1.398, -1.3, -.64, .58), ("fork R", .535, .705, -1.21, .15, -.52, .37), ("fork L", -.705, -.535, -1.21, .15, -.52, .37), ("turner", -.80, -.53, -.125, .125, -.125, .207), ("pin's housing", .70, .81, -.27, -.135, -.06, .06))]


def refuse(what, a, b, *d):
    """A planted wrong case has to be caught."""
    try: clear(a, b, what, *d)
    except AssertionError: return
    raise SystemExit("not caught: "+what)


def gap(A, D, least=9):
    """The nearest two boxes: a lower bound of the room between two groups."""
    return min(((max(max(p.lo[i]-q.hi[i], q.lo[i]-p.hi[i]) for i in range(3)), p.key, q.key) for p in A for q in D), default=(least, "", ""))


# ---- 1. statics -----------------------------------------------------------------------------------------------------
def push(a, load, da=.25):
    """Level push that holds the load at a: the work of the weights over the way of the lower axle. Links turn a/2, the forearm a."""
    f = lambda x: drum(x)[0]; lo, hi = max(0, a-da), min(90, a+da)
    return -9.81*(load(hi)-load(lo))/(f(hi)-f(lo))


def statics():
    def weigh(extra=()):
        rest = [(kit.weight(q.piece), kit.centre(q, 300), C.elbow.group(q)) for p in C.elbow.P for q in p.placed if C.elbow.group(q)]+[(kit.weight(q.piece), kit.centre(q, 300), 2) for q in [*C.frame.FRAME, *extra]]
        def height(a):
            T = [None, C.elbow.carrier(a), C.elbow.pose(a)]; return sum(m*C.put(T[g], c)[2] for m, c, g in rest)
        return height, sum(m for m, _, _ in rest)
    height, mass = weigh(); P = [-push(a, height) for a in range(91)]; turn = next(a for a in range(91) if P[a] > 0)
    # One f, one angle: the shut oil fixes the arm at every degree, whichever way it pushes. Near straight the weight bends the elbow a little by itself, so there the front stop pulls.
    assert all(drum(a+1)[0]-drum(a)[0] > .003 for a in range(90)) and 45e3 < P[90] < 52e3 and 0 < turn < 30 and min(P) > -10e3, (P[0], turn, P[90])
    import tray, cooler, wrist
    full, heavy = weigh([*C.shells.forearm(), *C.parts(tray.SUB), *C.parts(cooler.SUB), *C.parts(wrist.SUB)]); Q = -push(90, full); assert abs(Q/P[90]-1) > .2
    print(f"Statics. Bare arm {mass:.0f} kg moving: push {P[90]/1000:.1f} kN at 90°, {P[70]/1000:.1f} at 70°, {P[45]/1000:.1f} at 45°, none at {turn}°, a pull of {-P[0]/1000:.1f} at straight. With tray, cooler, wrist and shells {heavy:.0f} kg: {Q/1000:.1f} kN")
    worst = {}
    for name, N in (("bare", P[90]/2), ("shells on, the arm's own oil dead", Q/2)):
        E, e = 2.1e11, .760-.5775; L1, L2 = S1-.04, drum(90)[0]-.345-(S1-1.30); box = lambda b, h, t: ((h*b**3-(h-2*t)*(b-2*t)**3)/12, b*h-(b-2*t)*(h-2*t))
        I1, A1 = box(.076, .120, .006); I2, A2 = box(.060, .104, .006); m = N*e; up = N*(TOP-BEAM); s1, s2 = m*.038/I1+N/A1+up*.060/box(.120, .076, .006)[0], m*.030/I2+N/A2+up*.052/box(.104, .060, .006)[0]     # the push also stands above the beam at 90°
        t1 = m*L1/E/I1; sag = m*L1**2/2/E/I1+t1*L2+m*L2**2/2/E/I2; hold_ = sag/(L1**3/3/E/I1+L1**2*L2/E/I1+L1*L2**2/E/I1+L2**3/3/E/I2)
        euler = math.pi**2*E*I2/(2*(L1+L2))**2; p = N/(math.pi*.018**2)     # one ram a stage: two abreast would each need the whole way, and only 1.27 m is free
        print(f"  {name}: {N/1000:.1f} kN a side, {e*1000:.0f} mm beside the beam's middle: {s1/1e6:.0f} and {s2/1e6:.0f} MPa in the stages, tip {sag*1000:.1f} mm inward if free; the lip holds it with {hold_/1000:.1f} kN. Buckling {euler/1000:.0f} kN. Two rams, bore 36: {p/1e6:.1f} MPa")
        worst[name] = (max(s1, s2)/1e6, euler/N, p/1e6)
    assert worst["bare"][0] < 235 and worst["bare"][1] > 3 and worst["bare"][2] < 25, worst
    # The settled ram and stage: a barrel Ø45 doesn't go into a stage 45 wide with 6 mm walls.
    assert .045 > .045-2*.006 and .036+2*.004 <= .060-2*.006 and 2*(.036+2*.004) <= .104-2*.006
    return P


# ---- 2. motion ------------------------------------------------------------------------------------------------------
def follow():
    fixed = mast()+carriage(4.5); near = (9,)
    for i in range(181):
        a = i/2; arm = bare(a); me = at_angle(a); clear(me, arm+fixed, f"elbow at {a}")
        f, h = drum(a); rims = [p for p in arm if p.key == "AR-259" and abs((p.lo[1]+p.hi[1])/2-f) < 1e-6 and abs((p.lo[2]+p.hi[2])/2-h) < 1e-6]
        assert len(rims) == 2 and all(any(q.depth((s*.5775, f+y, h+z)) > 0 for q in rims) for s in (1, -1) for y, z in ((-.249, 0), (.249, 0), (0, -.249))), a
        near = min(near, (*gap([p for p in me if p.key in ("hand wheel", "wheel plate", "wheel arm", "carrier", "nose", "stage 1", "stage 2")], arm), a))
    assert abs(drum(0)[0]-.2) < 1e-6 and abs(drum(90)[0]-.55355) < 1e-4
    clear([p for a in (90, 70) for p in at_angle(a) if p.lo[1] > -1.3], C.deck()+C.pads(eye=False), "cart under the hold")
    refuse("a shoe 5 mm late", hold(drum(60)[0]-.005, drum(60)[1]), bare(60)); refuse("a shoe that stays up", hold(drum(0)[0], TOP), bare(0))
    print("Elbow 90 to 0 in 181 poses with the hold under it: touches rim behind, before and below; wheel, carrier and beams stay %.0f mm from the arm (%s, %s, at %s°)." % (near[0]*1000, *near[1:]))


def draw():
    arms = {"bare": lambda a: bare(a), "rams": lambda a: bare(a)+shift(__import__("ram").moving(a), C.UP), "shells": lambda a: C.handoff_load()+lower(C.shells.forearm())}
    for name, angles in (("bare", (90,)), ("rams", (0, 90)), ("shells", (90,))):
        for a in angles:
            load = arms[name](a); f1 = drum(a)[0]; n = math.ceil((f1-PARK)/.01); fixed = mast()+carriage(4.5)
            for f in steps(PARK, f1, n): clear(hold(f, TOP, OPEN), load+fixed, f"drawer, {name}, {a}")
            for o in steps(0, OPEN, math.ceil(OPEN/.005)): clear(at_angle(a, o), load+fixed, f"shoes, {name}, {a}")
            if a == 0:
                for h in steps(drum(0)[1], TOP, 15): clear(hold(f1, h, OPEN), load+fixed, "the spring lifts the open shoe")
    refuse("home with the shoes half open", hold(.2, TOP, .06), bare(90)); refuse("134 mm open past the fork", hold(PARK, TOP, .134), carriage(1.8)); refuse("a wide shoe inside the shells' guard", [block("sole", -.834, -.668, .26, .84, 1.086, 1.146)], arms["shells"](90))
    near = (9,)
    for i in range(682):
        c = carriage(.99+.01*i); me = hold(PARK, TOP, OPEN); clear(me, c+mast(), "parked"); near = min(near, gap(me, c))
    print("Drawer in 10 mm steps, shoes in 5 mm steps: bare at 90°, with rams at 0° and 90°, with shells at 90°. Parked, the carriage passes at 682 heights, %.0f mm free (%s, %s)." % (near[0]*1000, *near[1:]))


def haul():
    arm = C.handoff_load()+lower(C.shells.forearm()); near = (9,)
    for i in range(331):
        d = (0, 0, .01*i); me = hold(PARK, TOP, OPEN); clear(arm, me, "haul", d)
    straight = shift(C.elbow.moving(0)+C.shells.upper()+__import__("ram").moving(0), (0, 0, 7.8))+[p.moved((C.elbow.pose(0)[0], add(C.elbow.pose(0)[1], (0, 0, 7.8)))) for p in [*C.frame.FRAME, *C.shells.forearm()]]
    clear(straight, hold(PARK, TOP, OPEN), "straight at the top")
    for a in range(0, 91, 2): T = C.elbow.pose(a); clear([p.moved((T[0], add(T[1], (0, 0, 7.8)))) for p in C.shells.forearm()], hold(PARK, TOP, OPEN), f"straightening at {a}")
    print("The finished arm passes the parked hold from B 4.50 to 7.80 in 331 steps and straightens above it in 46.")


# ---- 3. the player --------------------------------------------------------------------------------------------------
def player():
    def room(at, solids): return min(math.hypot(*(max(0, q.lo[i]-at[i], at[i]-q.hi[i]) for i in (0, 1))) for q in solids if q.lo[2] < 1.70 and q.hi[2] > .10)-M.BODY
    def sight(eye, p, solids, own):
        for q in solids:
            if q.key in own: continue
            for k in range(2, 96):
                r = tuple(u+(v-u)*k/100 for u, v in zip(eye, p))
                if all(a < b < c for a, b, c in zip(q.lo, r, q.hi)) and q.depth(r) > .0005: return q.key
    least = {}; views = {}
    def stand(name, at, target, solids, own=()):
        # `solids` is (mast, arm with hold). For the left arm the player and the mast keep their places and the arm is mirrored: the same as mirroring those two.
        eye = (*at, M.EYE); fixed_, solids = solids; mirror = (-at[0], at[1]); r = min(room(at, fixed_), room(at, solids), room(mirror, solids)); assert r > 0, (name, at, r); assert math.dist(eye, target) < M.REACH, (name, math.dist(eye, target))
        block_ = sight(eye, target, fixed_+solids, own) or sight((-eye[0], *eye[1:]), (-target[0], *target[1:]), solids, own); assert not block_, (name, at, target, block_); least[name] = min(least.get(name, (9,)), (r, math.dist(eye, target)))
    joint = lambda s, a: [(s*.61, *drum(a)), (s*.61, .20, 1.75), M.el(s, a)]
    M.el = lambda s, a: (lambda q: (s*.43, q[1], q[2]))(M.at((0, 0, -4.23), 4.5, a))
    hung = bare(0)+shift(__import__("ram").moving(0), C.UP)     # step j. Open: with the shells on, the guard AR-732 hides the grip on one arm
    clad = C.handoff_load()+lower(C.shells.forearm())
    for layout, L in M.LAYOUTS.items():
        if layout == "behind": continue
        M.LAYOUT = L; x, y = L["post"]; fix = mast()+[block("buttons' post", x-.24, x+.24, y-.24, y+.24, .02, 1.12), block("chain", min(p[0] for p in L["chain"])-.03, max(p[0] for p in L["chain"])+.03, min(p[1] for p in L["chain"])-.03, max(p[1] for p in L["chain"])+.03, .85, 2.5)]
        (x, f0), (_, f1) = STAND["d"]; n = math.ceil((f1-f0)/.05); cart = C.deck()+C.pads()
        for k, f in enumerate(steps(f0, f1, n)):
            g = PARK+k*(drum(90)[0]-PARK)/n; stand("d", (x, f), (.5865+OPEN, g+.38, TOP+GRIP), (fix+cart, bare(90)+hold(g, TOP, OPEN)), ("drawer grip",))
        for s in (1, -1):
            for o in (OPEN, OPEN/2, 0): stand("e", (s*1.55, .36), (s*(.89+o), drum(90)[0]-.272, TOP-.14), (fix+cart if s > 0 else fix, bare(90)+at_angle(90, o)), ("shoe handle",))
        for s, at in ((1, (1.55, 0.)), (-1, (-1.55, .36))):         # step j at straight: beside the wheel on the right, which would hide the handle
            for o in (0, OPEN/2, OPEN): stand("j, handle", at, (s*(.89+o), drum(0)[0]-.272, LOW-.14), (fix, hung+hold(drum(0)[0], LOW, o, wheel=s > 0)), ("shoe handle",))
            for o in (0, OPEN/2, OPEN):
                stand("j, pull", (s*1.40, .80), (s*(.5865+o), drum(0)[0]+.38, LOW+GRIP), (fix, hung+hold(drum(0)[0], LOW, o, wheel=s > 0)), ("drawer grip",))
        for k, f in enumerate(steps(*[p[1] for p in STAND["home"]], 24)):
            g = drum(0)[0]-k*(drum(0)[0]-PARK)/24; stand("j", (STAND["home"][0][0], f), (.5865+OPEN, g+.38, TOP+GRIP), (fix, hung+hold(g, TOP, OPEN)), ("drawer grip",))
        at, eye = STAND["g"][0], (*STAND["g"][0], M.EYE); worst = old = 0
        for a in range(0, 91, 5):
            f, h = drum(a); w = (STANDOFF+.17, f+WHEEL[0], h+WHEEL[1]); stand("g, i", at, w, (fix, bare(a)+at_angle(a)), ("hand wheel",))
            for s in (1, -1): worst = max(worst, M.in_view(eye, [w], joint(s, a)[:1]+joint(s, a)[2:])[0]); old = max(old, M.in_view((1.35, -.48, M.EYE), [(.80, -.835, 1.)], joint(s, a)[:1]+joint(s, a)[2:])[0])
            if s and a in (0, 90): assert M.in_view(eye, [w], joint(1, a)[:1])[0] < .95
        views[layout] = (worst, old); assert worst <= .95 < old, views
    M.LAYOUT = M.LAYOUTS["side"]
    assert room((.95, 1.45), clad) < 0, "the old walking path is inside the shells"
    print("Player: "+"; ".join(f"{k} {v[0]*1000:.0f} mm round him, reach {v[1]:.2f}" for k, v in least.items())+". Joint in the picture, 1.00 is the edge: "+"; ".join(f"{k}: new stand {a:.2f}, old {b:.2f}" for k, (a, b) in views.items()))


# ---- 4. mast_cart.py's own checks with this hold --------------------------------------------------------------------
def replay():
    real = C.seats, C.park, C.release
    def park(angle, load):
        for f in steps(drum(angle)[0], PARK, 70): clear(hold(f, TOP, OPEN), load, "home")
    def release():
        full = C.handoff_load()+lower(C.shells.forearm())
        for o in steps(0, OPEN, 24): clear(seats(90, o), full, "release after the shells")
        park(90, full)
    C.seats, C.park, C.release = seats, park, release
    try:
        for f in (C.exchange, C.shell_access, C.tooling, C.mount, C.release): print("  "+f.__name__, end=": ", flush=True); f() if f is not C.release else (f(), print("clear."))
        print("  runners: ", end=""); C.runners(C.door_support())
    finally: C.seats, C.park, C.release = real


def picture():
    """Three moments, plain blocks: parked, drawn out under the elbow, half way down with the player at the wheel."""
    import mast_pictures as MP
    from PIL import Image
    colour = {"sleeve": M.SLATE, "stage 1": M.STEEL, "stage 2": M.STEEL, "nose": M.DEEP, "reel": M.DEEP, "hose": M.RUB, "lamp": (70, 200, 110), "pin": M.STEEL, "lip": M.STEEL, "drawer grip": M.RUB, "shoe handle": M.RUB}
    def faces(f, h, o):
        out = []
        for q in hold(f, h, o):
            if q.key == "hand wheel": x, y, z = STANDOFF, f+WHEEL[0], h+WHEEL[1]; out += M.tube((x, y, z), (1, 0, 0), [(0, .065), (.10, .065)], M.DEEP, 12)+M.tube((x+.10, y, z), (1, 0, 0), [(0, .20), (.05, .20)], M.YEL, 20)+M.tube((x+.15, y+.14, z+.10), (1, 0, 0), [(0, .02), (.10, .02)], M.RUB, 8)
            elif q.key != "pin": out += M.box(*(v for i in range(3) for v in (q.lo[i], q.hi[i])), colour.get(q.key, M.YEL))
        return out
    base = [q for q in M.RIG(4.5) if max(p[2] for p in q[0]) < 8]; cards = []; W, H = 600, 760; v = MP.V(60, 14, 128, (330, 660), (0, 0, 0)); f45, h45 = drum(45)
    for a, me, who, name in ((90, faces(PARK, TOP, OPEN), MP.man(.95, .12, 270, (.80, -.44, 1.25)), "1  Parked on the mast"), (90, faces(drum(90)[0], TOP, 0), MP.man(1.55, .60, 180, (.90, .28, 1.26)), "2  Drawn out, shoes closed on the elbow"), (45, faces(f45, h45, 0), MP.man(1.65, .35, 180, (.97, f45-.04, h45-.04)), "3  The wheel lets the forearm down")):
        card = K.Panel(W, H); card.draw(base+M.arm(M.ELBOW, 4.5, a)+me+who, v); card.say(14, 10, name, 20, bold=True); cards.append(card.im.resize((W, H), Image.LANCZOS))
    page = Image.new("RGB", (1800, H), "white"); [page.paste(c, (i*W, 0)) for i, c in enumerate(cards)]; page.save(HERE/"mast-elbow-hold.jpg", quality=88)


def check():
    kit._turn(); statics(); follow(); draw(); haul(); player()
    if "quick" not in sys.argv: print("mast_cart.py's checks with this hold, its wheel on:"); replay()
    print("ALL PASS")


if __name__ == "__main__":
    picture() if "picture" in sys.argv else check()
