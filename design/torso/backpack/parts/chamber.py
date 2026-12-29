"""The engine's combustion chamber, from the injector down to the ring the bell screws into. See chamber.md.

Booster axes: (sideways, forward, up the booster). Built the right way up, standing on the flare's wide end; at the end it is turned over and stands on its six
guide vanes. The screw ring and the wedge ring are written in bell axes and laid in place with kit.on_bell (the right engine).
"""
import math, sys
import kit
from kit import Page, Piece, Placed, Shape, ball, bar, box, hexa, on_bell, pipe, rod, turned, _put

O, Z = (0, 0, 0), (0, 0, 1)
def pol(az, r, a=0): t = math.radians(az); return (r*math.cos(t), r*math.sin(t), a)          # a point by its bearing, radius and height
def spin(shapes, az): return _put(shapes, turned(O, Z, az))                                     # shapes written along the first axis, turned to a bearing
def out(az, r, up=0): return pol(az, r, up)
def spoke(r0, r1, a, rad, r_in=0, m=20): return rod((r0, 0, a), (1, 0, 0), r1-r0, rad, r_in, m=m)  # round bar pointing outward, on the first axis
def post(az, r, a0, a1, rad, m=12): return rod(pol(az, r, a0), Z, a1-a0, rad, m=m)
def screw(p, d, n, dia, m=10): return [rod(p, d, n, dia/2, m=m), rod(p, tuple(-a for a in d), dia, dia*.78, m=12)]
def ring_of(n, first=0): return [first+i*360/n for i in range(n)]

def lathe(segs, m=48, c=(0, 0), sec=None):
    """Turned part in one shape. segs: (low, inner, outer, high, inner, outer), straight between; inner 0 is solid. sec=(bearing, half its width) keeps a sector."""
    S = []
    for z0, i0, o0, z1, i1, o1 in segs:
        ki, ko = (1/math.hypot(1, (b-a)/(z1-z0)) for a, b in ((i0, i1), (o0, o1))); S.append((z0, z1, i0, (i1-i0)/(z1-z0), ki, o0, (o1-o0)/(z1-z0), ko, i0 or i1))
    def depth(p):
        x, y, z = p[0]-c[0], p[1]-c[1], p[2]; r = math.hypot(x, y); best = -9
        for z0, z1, i0, si, ki, o0, so, ko, hollow in S:
            v = min(z-z0, z1-z, (o0+so*(z-z0)-r)*ko)
            if hollow: v = min(v, (r-i0-si*(z-z0))*ki)
            if v > best: best = v
        if sec:
            d = abs((math.degrees(math.atan2(y, x))-sec[0]+180) % 360-180); w = math.radians(sec[1]-d); best = min(best, r*math.sin(w) if abs(w) < math.pi/2 else math.copysign(r, w))
        return best
    ends = [(q, z) for z0, i0, o0, z1, i1, o1 in segs for q, z in ((i0, z0), (o0, z0), (i1, z1), (o1, z1))]; smooth = {e for e in ends if ends.count(e) > 1}   # where one stretch runs on into the next: no line
    A = [math.radians(sec[0]-sec[1]+2*sec[1]*j/m) for j in range(m+1)] if sec else [2*math.pi*j/m for j in range(m+1)]
    at = lambda t, r, z: (c[0]+r*math.cos(t), c[1]+r*math.sin(t), z); fs = []
    for z0, i0, o0, z1, i1, o1 in segs:
        for a, b in zip(A, A[1:]):
            fs += [("soft", [at(a, o0, z0), at(b, o0, z0), at(b, o1, z1), at(a, o1, z1)])]
            if i0 or i1: fs.append(("soft", [at(a, i0, z0), at(b, i0, z0), at(b, i1, z1), at(a, i1, z1)]))
            fs += [("soft", [at(a, i, z), at(b, i, z), at(b, o, z), at(a, o, z)]) for i, o, z in ((i0, o0, z0), (i1, o1, z1))]+[[at(a, q, z), at(b, q, z)] for q, z in ((i0, z0), (o0, z0), (i1, z1), (o1, z1)) if q and (q, z) not in smooth]
        if sec: fs += [[at(t, i0, z0), at(t, o0, z0), at(t, o1, z1), at(t, i1, z1)] for t in (A[0], A[-1])]
    return kit._hull([v for f in fs for v in (f[1] if f[0] == "soft" else f)], depth, fs)
def wall(pts, di, do): return [(z0, r0+di, r0+do, z1, r1+di, r1+do) for (z1, r1), (z0, r0) in zip(pts, pts[1:])]     # pts from the top down

# --- the screw ring, in bell axes ------------------------------------------------------------------------------------
RIN, RFLOOR, ROUT, Z0, Z1 = .465, .4835, .490, .06, .24         # inside, bottom of the tracks, outside; lower and upper edge
ROLL, LOW, HOME, RISE = .018, .09, .19, (3, 80)                # the neck's rollers: radius, height on the way in and at home; the track climbs between these degrees
H, HALF = .0200, math.degrees(.0200/RIN)                       # half the track's width, along and round
def climb(t): u = min(1, max(0, (t-RISE[0])/(RISE[1]-RISE[0]))); return LOW+(HOME-LOW)*u    # height of the roller after t degrees
def trackring():
    def depth(p):
        r = math.hypot(p[0], p[1]); v = min(p[2]-Z0, Z1-p[2], ROUT-r, r-RIN)
        if v < -.02: return v
        a = math.degrees(math.atan2(p[1], p[0])) % 90; cut = min(H-(p[2]-.09), math.radians(HALF-min(a, 90-a))*RIN)      # the way in, open at the bottom
        for t in (a-90, a, a+90): cut = max(cut, min((H-abs(p[2]-climb(t)))*.985, math.radians(HALF+min(t, 90-t, 0))*RIN if t < 0 or t > 90 else 9))
        return min(v, -min(cut, RFLOOR-r))
    at = lambda t, r, z: (r*math.cos(math.radians(t)), r*math.sin(math.radians(t)), z); fs = []
    q = lambda t0, t1, r, a0, b0, a1, b1: fs.append(("soft", [at(t0, r, a0), at(t1, r, a1), at(t1, r, b1), at(t0, r, b0)]))
    def shelf(t0, t1, z0, z1): fs.extend([("soft", [at(t0, RIN, z0), at(t1, RIN, z1), at(t1, RFLOOR, z1), at(t0, RFLOOR, z0)]), [at(t0, RIN, z0), at(t1, RIN, z1)], [at(t0, RFLOOR, z0), at(t1, RFLOOR, z1)]])
    T = [-HALF, 0, HALF, 8, 14, 20, 26, 32, 38, 44, 50, 56, 62, 68, 74, RISE[1], 90-HALF]
    for k in range(4):
        for t0, t1 in zip(T, T[1:]):
            a, b = 90*k+t0, 90*k+t1; q(a, b, ROUT, Z0, Z1, Z0, Z1); fs += [("soft", [at(a, RIN, Z1), at(b, RIN, Z1), at(b, ROUT, Z1), at(a, ROUT, Z1)]), [at(a, RIN, Z1), at(b, RIN, Z1)], [at(a, ROUT, Z1), at(b, ROUT, Z1)], [at(a, ROUT, Z0), at(b, ROUT, Z0)]]
            mouth = t1 <= HALF+1e-6; ri = RFLOOR if mouth else RIN; fs += [("soft", [at(a, ri, Z0), at(b, ri, Z0), at(b, ROUT, Z0), at(a, ROUT, Z0)]), [at(a, ri, Z0), at(b, ri, Z0)]]
            gaps = [(Z0, LOW+H, Z0, LOW+H), (HOME-H, HOME+H, HOME-H, HOME+H)] if mouth else [(climb(t0)-H, climb(t0)+H, climb(t1)-H, climb(t1)+H)]
            lo0 = lo1 = Z0
            for g0, h0, g1, h1 in gaps:
                q(a, b, RIN, lo0, g0, lo1, g1); q(a, b, RFLOOR, g0, h0, g1, h1); shelf(a, b, h0, h1)
                if g0 > Z0: shelf(a, b, g0, g1)
                lo0, lo1 = h0, h1
            q(a, b, RIN, lo0, Z1, lo1, Z1)
        for t, z0, z1 in ((-HALF, Z0, LOW+H), (HALF, Z0, LOW-H), (HALF, HOME-H, HOME+H)): fs.append([at(90*k+t, RIN, z0), at(90*k+t, RFLOOR, z0), at(90*k+t, RFLOOR, z1), at(90*k+t, RIN, z1)])
    return kit._hull([v for f in fs for v in (f[1] if f[0] == "soft" else f)], depth, fs)
def on45(shapes): return on_bell(spin(shapes, 45))                                              # for the catch: written along the bell's first axis
def bell_dir(v): return kit._mv(kit.BELL[1][0], v)
def bell_pt(p): return tuple(a+b for a, b in zip(bell_dir(p), kit.BELL[1][1]))
OUT45 = bell_dir(pol(45, 1)); BUP = bell_dir(Z); BAX = (bell_pt(O), BUP)
CATCH = .10                                                    # the catch's height
def away(d): return tuple(d*c for c in OUT45)
def plus(*v): return tuple(map(sum, zip(*v)))

# --- the wedge ring --------------------------------------------------------------------------------------------------
TOP, WO, WI = -1.935, (-.0210, .0041), (-.0300, .0058)         # its flat upper face; the middles of its outside and of its bore
def wedge(m=64):
    R, o = kit.BELL[1]; n = tuple(R[i][2] for i in range(3)); low = lambda x, y: o[2]+(.24-n[0]*x-n[1]*y)/n[2]
    def depth(p): return min(TOP-p[2], n[0]*p[0]+n[1]*p[1]+n[2]*(p[2]-o[2])-.24, .4995-math.hypot(p[0]-WO[0], p[1]-WO[1]), math.hypot(p[0]-WI[0], p[1]-WI[1])-.400)
    P = []
    for j in range(m+1):
        t = 2*math.pi*j/m; P.append([(c[0]+r*math.cos(t), c[1]+r*math.sin(t)) for c, r in ((WO, .4995), (WI, .400))])
    fs = []
    for (a, i), (b, k) in zip(P, P[1:]):
        fs += [("soft", [(*a, low(*a)), (*b, low(*b)), (*b, TOP), (*a, TOP)]), ("soft", [(*i, low(*i)), (*k, low(*k)), (*k, TOP), (*i, TOP)]), ("soft", [(*a, TOP), (*b, TOP), (*k, TOP), (*i, TOP)]), ("soft", [(*a, low(*a)), (*b, low(*b)), (*k, low(*k)), (*i, low(*i))])]+[[(*p, h(*p)), (*q, h(*q))] for p, q in ((a, b), (i, k)) for h in (low, lambda *_: TOP)]
    return kit._hull([v for f in fs for v in (f[1] if f[0] == "soft" else f)], depth, fs)
ARROW = -11.25
arrow = [pol(ARROW-3.2, .470), pol(ARROW+3.2, .470), pol(ARROW, .4975)]
pointer = kit.prism([p[:2] for p in arrow], "z", -1.950, -1.938); pointer.faces = [("soft", f) for f in pointer.faces]
holes16 = ring_of(16)

# --- liner, jacket, flare: one line of radii, from the top down ----------------------------------------------------------
LINE = [(-1.08, .25), (-1.12, .25), (-1.29, .15), (-1.345, .15)]
FLARE = [(-1.345, .150), (-1.42, .196), (-1.55, .262), (-1.69, .320), (-1.82, .360), (-1.935, .388)]
def fins(n=30, half=.0028, lo=-1.331, hi=-1.092):
    """The liner's cooling ribs: n thin walls standing on its outside; the fuel runs up between them."""
    s = lathe(wall(LINE, .006, .0145)); pts = [(z, r) for z, r in [(hi, .25), *LINE[1:3], (lo, .15)]]
    def depth(p):
        r = math.hypot(p[0], p[1]); a = (math.degrees(math.atan2(p[1], p[0]))+180/n) % (360/n)-180/n; return min(s.depth(p), p[2]-lo, hi-p[2], half-r*abs(math.sin(math.radians(a))))
    fs = []
    for i in range(n):
        u = pol(i*360/n, 1); v = (-u[1]*half, u[0]*half); at = lambda r, z, k: (u[0]*r+k*v[0], u[1]*r+k*v[1], z)
        for (z0, r0), (z1, r1) in zip(pts, pts[1:]): fs += [[at(r0+.0145, z0, -1), at(r0+.0145, z0, 1), at(r1+.0145, z1, 1), at(r1+.0145, z1, -1)]]+[[at(r0+.006, z0, k), at(r0+.0145, z0, k), at(r1+.0145, z1, k), at(r1+.006, z1, k)] for k in (-1, 1)]
    return kit._hull([v for f in fs for v in f], depth, fs)

FUEL, GAS, TAP, SENSE, CROSS, LEAD = 45, 225, 210, 30, 135, 90   # bearings: main pipe, hot-gas pipe, its tap, the sensor, crossover pipes, igniter leads
VP, PORT, INA, TAPA = .18*math.sqrt(2), -1.02, -1.288, -1.19    # radius of the pump's two pipes; heights: pipes through the casing, fuel inlet, hot-gas tap
JOINTS = [(FUEL, .311, PORT), (FUEL, .272, INA), (GAS, .311, PORT), (TAP, .290, TAPA)]     # the four union nuts: bearing, radius of the joint, height
def many(piece, places):
    """The same piece at places that `around` can't give: (bearing, outward, height), from where it is written."""
    piece.placed = [Placed(piece, pol(az, dr, da), turned(O, Z, az)[0]) for az, dr, da in places]; return piece
def notch(az): return spin([spoke(.27, .36, PORT, .0350), box(.27, .36, -.0350, .0350, PORT, -.95), box(.27, .36, -.0475, .0475, -.990, -.95)], az)
VALVE, SP = (.18, .18), -.950                                   # the valve's middle and its spindle's height
INW = pol(FUEL, -1)                                             # from the valve towards the engine's middle
V6 = math.radians(40)

pages = [
    Page("c1", "Screw ring", "press and pull", "bench", "Fit the catch to the screw ring first.", "Four tracks climb round the inside of a ring. Pull the knob and a round-nosed pin slides back; let go and it snaps in."),
    Page("c2", "Wedge ring", "bolts", "bench", "Bolt the wedge ring to the screw ring first.", "The wedge lies on the screw ring and its top slopes: this is what will make the bell lean. Set the pair aside.", extra=8),
    Page("c3", "Flare", "seat and tighten", "bench", "Bolt the lower fuel ring to the flare first.", "A steel trumpet stands on its wide end; a hollow ring with one mouth goes on its neck.", waits=[]),
    Page("c4", "Armour ring", "screw in", "bench", "Fit the armour ring to the flare first.", "Eight spokes screw into the flare and a wide ring drops round their tips."),
    Page("c5", "Cooling jacket", "drop and turn", "bench", "Turn the cooling jacket into the lower fuel ring first.", "The jacket drops between the ring's teeth and turns a twelfth of a turn under them; two screws stop it turning back.", extra=6),
    Page("c6", "Copper liner", "lower in", "bench", "Lower the copper liner into the cooling jacket first.", "A bright copper funnel with thirty ribs slides into the steel. The gaps between the ribs are where the fuel will run."),
    Page("c7", "Air swirler", "slot in", "bench", "Fit all twelve swirler vanes first.", "Two rings, then twelve slanted vanes dropped in between them: air will come out spinning."),
    Page("c8", "Injector", "thread by hand", "bench", "Screw all eighteen injectors into the plate first.", "Eighteen brass nozzles in two circles. Look up from below and they look like a shower head."),
    Page("c9", "Igniters", "bolts", "bench", "Bolt down the injector cover and fit both igniters first.", "The cover closes over the nozzles; two igniters go in through the top and their tips show in the plate."),
    Page("c10", "Air casing", "clamp round", "bench", "Clamp the air casing to the cooling jacket first.", "The casing slides over the swirler. Two half bands hug the joint and two screws pull it shut."),
    Page("c11", "Crossover pipes", "push in", "bench", "Push in both crossover pipes first.", "Each pipe is a staple with two plugs: warm fuel leaves the jacket through one and enters the injector through the other."),
    Page("c12", "Mounting ring", "mallet", "bench", "Fit the mounting ring and its six guide vanes first.", "Two pipes and two igniter leads drop into the casing's notches, and the thick ring closes over them."),
    Page("c13", "Fuel and hot gas", "union nuts", "bench", "Tighten the four union nuts first.", "Cold fuel goes down one pipe to the lower ring; hot gas goes up the other to drive the pump."),
    Page("c14", "Main valve", "turn", "bench", "Fit the main valve and turn its disc once first.", "Turn the spindle and the disc swings edge-on: you can see through to the pipe. Then the actuator covers it.", extra=10),
    Page("c15", "Turn it over", "crane and bolts", "bench", "Turn the chamber over and bolt on the wedge ring first.", "The crane turns the chamber onto its guide vanes. The wedge ring's yellow arrow goes to this engine's mark: now the end leans.", waits=["c14", "c2"], extra=70),
]

catch_screws = [plus(bell_pt(pol(45, .494, CATCH)), bell_dir(pol(135, s*.0235))) for s in (-1, 1)]
def bscrew(az, r, z, n, dia): return screw(bell_pt(pol(az, r, z)), tuple(-c for c in BUP), n, dia)
el = lambda a: pol(a, .125)
elements = [pol(a, .125) for a in ring_of(12)]+[pol(a, .060) for a in ring_of(6)]
def element(m=12): return [rod((.125, 0, -1.078), Z, .018, .009, m=m), hexa((.125, 0, -1.060), Z, .008, .022), rod((.125, 0, -1.052), Z, .020, .0065, m=m)]

pieces = [
    # c1 the ring the bell climbs into
    Piece("BP-151", "Screw ring", "c1", [on_bell(trackring())], "The bell's four rollers climb its tracks, a quarter turn, 100 mm up", "Four screws and a dowel to the wedge ring", "Stands on its lower edge, tracks open downward",
          cut=on45([spoke(.455, .4735, CATCH, .0113), spoke(.473, .50, CATCH, .0145)])+[rod(p, tuple(-c for c in OUT45), .018, .003) for p in catch_screws]+on_bell([rod(pol(a, .4775, .2195), Z, .03, .006) for a in ring_of(4, 22.5)]+[rod(pol(0, .4775, .223), Z, .03, .005)]),
          way=[(0, 0, -.3)], carry="two-hand", made="titanium", mat="steel", apart=(0, 0, -.98)),
    Piece("BP-152", "Catch pin", "c1", on45([ball((.454, 0, CATCH), .011, half=(-1, 0, 0), n=6), spoke(.454, .4735, CATCH, .011), spoke(.4735, .478, CATCH, .014), spoke(.478, .509, CATCH, .004)]), "Drops into the bell's neck when the bell is home, so the bell can't turn back", "Slides in the ring; the spring and cap keep it in", "Its fit in the bore",
          way=[away(.10)], mat="yellow", made="hardened steel", carry="pocket", apart=plus((0, 0, -.98), away(.07))),
    Piece("BP-153", "Catch spring", "c1", on45([spoke(.478, .501, CATCH, .0125, .0055)]), "Pushes the catch pin inward", "Trapped between pin and cap", "Sits round the pin's stem", way=[away(.10)], mat="steel", made="spring steel", carry="pocket", apart=plus((0, 0, -.98), away(.13))),
    Piece("BP-154", "Catch cap", "c1", on45([spoke(.490, .501, CATCH, .0175, .0148), spoke(.501, .5045, CATCH, .0175, .0045), box(.490, .494, -.030, -.0165, CATCH-.009, CATCH+.009), box(.490, .494, .0165, .030, CATCH-.009, CATCH+.009)]), "Holds the spring down", "Two screws", "Slides over the pin's stem",
          cut=[rod(plus(p, away(.002)), tuple(-c for c in OUT45), .02, .0033) for p in catch_screws], way=[away(.10)], carry="pocket", made="steel", apart=plus((0, 0, -.98), away(.19))),
    Piece("H-06016@catch", "Screw M6×16", "c1", screw(catch_screws[0], tuple(-c for c in OUT45), .016, .006), "Holds the catch cap", "Threads in the screw ring", "Its thread", at=[O, tuple(b-a for a, b in zip(*catch_screws))], way=[away(.10)], mat="yellow", tool="torque wrench", carry="pocket", apart=plus((0, 0, -.98), away(.25))),
    Piece("BP-155", "Pull knob", "c1", on45([spoke(.5045, .5105, CATCH, .010)]), "Pull it to let the bell turn back", "Screws onto the pin's stem", "Its thread", cut=on45([spoke(.50, .5092, CATCH, .004)]), way=[away(.10)], mat="red", made="steel", carry="pocket", apart=plus((0, 0, -.98), away(.30))),
    Piece("D-10030", "Dowel 10×30", "c1", on_bell([rod(pol(0, .4775, .224), Z, .030, .005, m=12)]), "Makes sure the tracks start in the right place", "Pressed in the screw ring's top", "Tight in its hole", way=[tuple(.1*c for c in BUP)], mat="steel", made="hardened steel", tool="mallet", carry="pocket", apart=(0, 0, -.78)),

    # c2 the wedge
    Piece("BP-156", "Wedge ring", "c2", [wedge(), pointer], "Thicker on one side, so the bell leans out from the robot; its painted arrow shows the thin side", "Sixteen screws up to the flare", "The dowel, and its own weight on the screw ring",
          cut=[post(a, .452, -1.9575, -1.93, .006) for a in holes16]+on_bell([rod(pol(a, .4775, .235), Z, .03, .0064) for a in ring_of(4, 22.5)]+[rod(pol(a, .4775, .256), Z, .25, .0102) for a in ring_of(4, 22.5)]+[rod(pol(0, .4775, .235), Z, .0195, .005)]),
          way=[tuple(.3*c for c in BUP)], carry="crane", made="aluminium", mat="cockpit", apart=(0, 0, -.62)),
    Piece("H-12035@track", "Screw M12×35", "c2", bscrew(22.5, .4775, .256, .035, .012), "Holds the screw ring to the wedge ring", "Threads in the screw ring", "Its thread", around=(4, *BAX), way=[tuple(.25*c for c in BUP)], mat="yellow", tool="torque wrench", carry="pocket", apart=(0, 0, -.37)),

    # c3 flare and lower fuel ring
    Piece("BP-157", "Flare", "c3", [lathe(wall(FLARE, 0, .006)), lathe([(-1.365, .160, .285, -1.345, .156, .285)]), lathe([(-1.935, .3885, .478, -1.920, .3865, .478)]), lathe([(-1.765, .3425, .362, -1.735, .3425, .362)])], "Lets the hot gas spread and speed up on its way to the bell", "Screws to the lower fuel ring above and the wedge ring below", "Stands on its wide end",
          cut=[lathe([(-1.3475, .149, .166, -1.34, .149, .166)])]+[post(a, .268, -1.37, -1.34, .005) for a in ring_of(8, 22.5)]+[post(a, .452, -1.94, -1.91, .0065) for a in holes16]+[s for a in ring_of(8, 11.25) for s in spin([spoke(.3445, .37, -1.75, .008)], a)],
          way=[(0, 0, .5)], carry="two-hand", made="titanium", mat="dark", apart=(0, 0, 0)),
    Piece("BP-158", "Throat ring", "c3", [lathe([(-1.3475, .151, .1655, -1.345, .151, .1655)])], "Soft copper: stops hot gas creeping out under the liner", "Squeezed between liner and flare", "Lies in the flare's groove", way=[(0, 0, .2)], mat="copper", made="copper", apart=(0, 0, .60)),
    Piece("BP-159", "Lower fuel ring", "c3", [lathe([(-1.345, .2055, .250, -1.262, .2055, .250), (-1.262, .2185, .250, -1.2375, .2185, .250)]), lathe([(-1.345, .249, .285, -1.330, .249, .285)])]+[lathe([(-1.2495, .2055, .2190, -1.2375, .2055, .2190)], 6, sec=(a, 14.5)) for a in ring_of(6)]+spin([spoke(.246, .272, INA, .034)], FUEL),
          "Cold fuel comes in here and spreads all round the jacket", "Eight screws to the flare", "Sits on the flare's neck", cut=[lathe([(-1.322, .200, .238, -1.278, .200, .238)])]+spin([spoke(.23, .28, INA, .022)], FUEL)+[post(a, .268, -1.35, -1.32, .0055) for a in ring_of(8, 22.5)]+[s for a in (120, 300) for s in spin([spoke(.21, .26, -1.256, .005), spoke(.245, .26, -1.256, .0085)], a)],
          way=[(0, 0, .3)], carry="two-hand", made="steel", apart=(0, 0, .80)),
    Piece("H-10035@fuel", "Screw M10×35", "c3", screw(pol(22.5, .268, -1.330), (0, 0, -1), .035, .010), "Holds the lower fuel ring", "Threads in the flare", "Its thread", around=(8, O, Z), way=[(0, 0, .15)], mat="yellow", tool="torque wrench", carry="pocket", apart=(0, 0, .97)),

    # c4 armour ring
    Piece("BP-160", "Spoke", "c4", spin([spoke(.347, .362, -1.75, .008), spoke(.362, .4695, -1.75, .013), hexa((.366, 0, -1.75), (1, 0, 0), .016, .032)], 11.25), "Carries the armour ring clear of the hot flare", "Thread M16 in the flare's rib", "Its thread", cut=spin([spoke(.450, .48, -1.75, .005)], 11.25), around=(8, O, Z), way=[out(11.25, .16)], mat="steel", tool="torque wrench", carry="pocket", apart=out(11.25, .17)),
    Piece("BP-161", "Armour ring", "c4", [lathe([(-1.765, .462, .500, -1.735, .462, .500)], 64)], "The lower armour's ribs grip over it", "Eight screws into the spokes' ends", "Its lip rests on the spokes' tips, a notch over each", cut=[s for a in ring_of(8, 11.25) for s in spin([spoke(.455, .470, -1.75, .0135), box(.455, .470, -.0135, .0135, -1.77, -1.75)], a)]+[s for a in ring_of(8, 11.25) for s in spin([spoke(.46, .51, -1.75, .0055), spoke(.4895, .51, -1.75, .0085)], a)],
          way=[(0, 0, .55)], carry="two-hand", made="steel", apart=(0, 0, .40)),
    Piece("H-10035@armour", "Screw M10×35", "c4", spin(screw((.490, 0, -1.75), (-1, 0, 0), .035, .010), 11.25), "Holds the armour ring; its head is sunk so the armour slides over", "Threads in a spoke", "Its thread", around=(8, O, Z), way=[out(11.25, .12)], mat="yellow", tool="torque wrench", carry="pocket", apart=out(11.25, .12, .40)),

    # c5 jacket
    Piece("BP-162", "Cooling jacket", "c5", [lathe([(-1.345, .165, .205, -1.29, .165, .205), (-1.29, .165, .205, -1.245, .1915, .205), (-1.29, .165, .173, -1.12, .265, .273), (-1.12, .265, .273, -1.088, .265, .273), (-1.145, .272, .299, -1.137, .272, .299), (-1.137, .291, .299, -1.088, .291, .299), (-1.088, .272, .310, -1.080, .272, .310)])]
          + [lathe([(-1.2615, .200, .2180, -1.2500, .200, .2180)], 6, sec=(a, 14)) for a in ring_of(6)]+[s for a in (TAP, SENSE) for s in spin([spoke(.21, .262, TAPA, .030)], a)],
          "Keeps the fuel close round the liner; the hollow ring at its top collects the fuel again", "Six lugs under the lower fuel ring's teeth, two locking screws", "Its lugs, once turned",
          cut=[lathe([(-1.35, 0, .165, -1.29, 0, .165), (-1.29, 0, .165, -1.12, 0, .265), (-1.12, 0, .265, -1.0885, 0, .265)])]+[s for a in ring_of(8, 0) for s in spin([spoke(.15, .21, -1.30, .010), spoke(.26, .28, -1.108, .008)], a)]+[s for a in (TAP, SENSE) for s in spin([spoke(.19, .27, TAPA, .018)], a)]
          + [s for a in (CROSS, CROSS+180) for s in spin([spoke(.285, .305, -1.118, .0185)], a)]+[s for a in (120, 300) for s in spin([spoke(.2095, .23, -1.256, .005)], a)]+[lathe([(z, .2017, .2060, z+.0045, .2017, .2060)]) for z in (-1.2745, -1.3405)],
          way=[(0, 0, .4)], carry="two-hand", made="titanium", apart=(0, 0, 1.36)),
    Piece("OR-410", "Round seal Ø410", "c5", [lathe([(-1.274, .2020, .2062, -1.270, .2020, .2062)])], "Keeps the fuel inside the lower ring", "Squeezed in the jacket's groove", "Stretched into its groove, before the jacket goes in", at=[O, (0, 0, -.066)], mat="rubber", made="rubber", carry="pocket", apart=(0, 0, 1.24)),
    Piece("H-10035@lock", "Screw M10×35", "c5", spin(screw((.245, 0, -1.256), (-1, 0, 0), .035, .010), 120), "Stops the jacket turning back", "Threads in the lower fuel ring, its tip in a lug", "Its thread", around=(2, O, Z), way=[out(120, .12)], mat="yellow", tool="torque wrench", carry="pocket", apart=out(120, .15, .80)),

    # c6 liner
    Piece("BP-163", "Copper liner", "c6", [lathe(wall(LINE, 0, .007)), fins(), lathe([(-1.345, .150, .1645, -1.331, .150, .1645)]), lathe([(-1.088, .250, .2715, -1.080, .250, .2715)])], "The fire burns in it and squeezes through its throat; copper hands the heat to the fuel behind it", "Its lip is clamped under the swirler", "Its lip rests on the jacket",
          cut=[lathe([(-1.3405, .1603, .17, -1.336, .1603, .17)])]+[s for a in (TAP, SENSE) for s in spin([spoke(.19, .27, TAPA, .018)], a)], way=[(0, 0, .4)], carry="two-hand", made="copper", mat="copper", apart=(0, 0, 1.76)),
    Piece("OR-327@liner", "Round seal Ø327", "c6", [lathe([(-1.340, .1605, .1655, -1.3365, .1605, .1655)])], "Keeps the fuel out of the fire", "Squeezed round the liner's foot", "Stretched into its groove, before the liner goes in", mat="rubber", made="rubber", carry="pocket", apart=(0, 0, 1.66)),

    # c7 swirler
    Piece("BP-164", "Swirler outer ring", "c7", [lathe([(-1.080, .252, .295, -1.066, .252, .295), (-1.066, .252, .295, -1.055, .280, .295)])], "Holds the vanes' outer ends", "Clamped down by the air casing", "Lies on the liner's lip", cut=[s for a in ring_of(12, 15) for s in spin([box(.24, .2650, -.0118, .0118, -1.0755, -1.04)], a)], way=[(0, 0, .25)], made="steel", mat="steel", apart=(0, 0, 1.99)),
    Piece("BP-165", "Swirler inner ring", "c7", [lathe([(-1.080, .163, .185, -1.0765, .163, .185), (-1.0765, .1705, .185, -1.045, .1705, .185)])], "Holds the vanes' inner ends and carries the injector", "The vanes tie it to the outer ring", "Held in the middle by hand until the first vanes are in", cut=[s for a in ring_of(12, 15) for s in spin([box(.1775, .19, -.0118, .0118, -1.0755, -1.04)], a)]+[post(a, .177, -1.0605, -1.04, .004) for a in ring_of(6)],
          way=[(0, 0, .25)], made="steel", mat="steel", apart=(0, 0, 2.07)),
    Piece("BP-166", "Swirler vane", "c7", spin([bar((.180, 0, -1.0660), (.258, 0, -1.0660), .003, .0225, up=(0, math.sin(V6), math.cos(V6))), box(.1782, .1855, -.0112, .0112, -1.0750, -1.0565), box(.2515, .2620, -.0112, .0112, -1.0750, -1.0565)], 15), "Makes the air spin, so it mixes with the fuel", "Tight in a slot at each end; the air pushes it down", "Its slots", around=(12, O, Z), way=[(0, 0, .15)], mat="brass", made="bronze", carry="pocket", apart=(0, 0, 2.18)),

    # c8 injector
    Piece("BP-167", "Injector plate", "c8", [lathe([(-1.076, 0, .1695, -1.060, 0, .1695)])], "Carries the injectors; the fire burns just under it", "Clamped under the injector cover", "Sits on the inner ring's ledge", cut=[rod((x, y, -1.08), Z, .03, .009) for x, y, _ in elements]+[post(a, .0925, -1.08, -1.05, .0085) for a in (LEAD, LEAD+180)]+[lathe([(-1.0635, .1603, .1657, -1.05, .1603, .1657)])],
          way=[(0, 0, .2)], made="copper", mat="copper", apart=(0, 0, 2.33)),
    many(Piece("BP-168", "Injector", "c8", element(), "Sprays fuel as a fine cone into the spinning air", "Thread in the injector plate", "Its thread", way=[(0, 0, .12)], mat="brass", made="brass", carry="pocket", apart=(0, 0, 2.42)), [(a, 0, 0) for a in ring_of(12)]+[(a, -.065, 0) for a in ring_of(6)]),

    # c9 cover and igniters
    Piece("OR-327@cover", "Round seal Ø327", "c9", [lathe([(-1.0630, .1605, .1655, -1.0595, .1605, .1655)])], "Keeps the fuel inside the injector", "Squeezed under the cover", "Lies in the plate's groove", way=[(0, 0, .2)], mat="rubber", made="rubber", carry="pocket", apart=(0, 0, 2.52)),
    Piece("BP-169", "Injector cover", "c9", [lathe([(-1.060, .150, .169, -.998, .150, .169), (-.998, 0, .169, -.990, 0, .169), (-1.045, .160, .185, -1.035, .160, .185)])], "Makes a room full of fuel over the injectors", "Six screws to the swirler's inner ring", "Sits on the plate", cut=[post(a, .177, -1.05, -1.03, .0045) for a in ring_of(6)]+[post(a, .0925, -1.0, -.98, .0082) for a in (LEAD, LEAD+180)]+[s for a in (CROSS, CROSS+180) for s in spin([spoke(.14, .19, PORT, .0185)], a)],
          way=[(0, 0, .2)], made="steel", mat="cockpit", apart=(0, 0, 2.62)),
    Piece("H-08025@cover", "Screw M8×25", "c9", screw(pol(0, .177, -1.035), (0, 0, -1), .025, .008), "Holds the injector cover", "Threads in the swirler's inner ring", "Its thread", around=(6, O, Z), way=[(0, 0, .12)], mat="yellow", tool="torque wrench", carry="pocket", apart=(0, 0, 2.77)),
    Piece("BP-170", "Igniter", "c9", [post(LEAD, .0925, -1.080, -.990, .008), hexa(pol(LEAD, .0925, -.990), Z, .012, .024), post(LEAD, .0925, -.978, -.965, .006)], "Its spark lights the engine; two, in case one fails", "Tapered thread in the injector cover", "Its thread", around=(2, O, Z), way=[(0, 0, .15)], mat="ivory", made="steel and ceramic", ready="Sealed spark igniter, 115 mm", tool="torque wrench", carry="pocket", apart=(0, 0, 2.86)),

    # c10 casing
    Piece("BP-171", "Air casing", "c10", [lathe([(-1.055, .290, .300, -.975, .290, .300), (-1.080, .2955, .300, -1.055, .2955, .300), (-1.080, .2955, .310, -1.072, .2955, .310), (-.975, .290, .345, -.960, .290, .345)])], "Leads the fan's air down round the injector; presses the swirler onto the liner", "Clamp band to the jacket, six screws to the mounting ring", "Slides over the swirler",
          cut=notch(FUEL)+notch(GAS)+[s for a in (LEAD, LEAD+180) for s in spin([spoke(.27, .36, -1.0, .0112), box(.27, .36, -.0112, .0112, -1.0, -.95)], a)]+[s for a in (CROSS, CROSS+180) for s in spin([spoke(.28, .31, PORT, .0185), rod((.28, .034, PORT), (1, 0, 0), .03, .003)], a)]+[post(a, .330, -.98, -.95, .005) for a in ring_of(6)],
          way=[(0, 0, .3)], carry="two-hand", made="aluminium", mat="ochre", apart=(0, 0, 3.33)),
    Piece("BP-172", "Clamp band half", "c10", [lathe([(-1.096, .3105, .318, -1.064, .3105, .318), (-1.096, .3005, .3112, -1.0885, .3005, .3112), (-1.0715, .3005, .3112, -1.064, .3005, .3112)], 32, sec=(90, 88.5))]+[box(.316, .346, .003, .013, -1.092, -1.068), box(-.346, -.316, .003, .013, -1.092, -1.068)], "Hugs the two lips and pulls casing and jacket together", "Two screws draw the halves together", "Hooks over the two lips",
          cut=[rod((x, 0, -1.08), (0, 1, 0), .02, .0043) for x in (-.332, .332)], around=(2, O, Z), way=[(0, .2, 0)], made="steel", mat="steel", apart=(0, .20, 3.23)),
    Piece("H-08025@band", "Screw M8×25", "c10", screw((.332, .013, -1.08), (0, -1, 0), .025, .008), "Pulls the clamp band shut", "Threads in the other half", "Its thread", around=(2, O, Z), way=[(0, .08, 0)], mat="yellow", tool="torque wrench", carry="pocket", apart=(.06, .10, 3.23)),

    # c11 crossovers
    Piece("BP-173", "Crossover pipe", "c11", spin(pipe([(.152, 0, PORT), (.345, 0, PORT), (.345, 0, -1.118), (.285, 0, -1.118)], .018)+[box(.3005, .3055, .012, .044, PORT-.012, PORT+.012)], CROSS), "Takes the warmed fuel from the jacket's top to the injector", "Two plug ends with seals, one screw through its tab", "Its two plug ends",
          cut=spin([spoke(.1568, .1612, PORT, .02, .0155), spoke(.2918, .2962, -1.118, .02, .0155), rod((.30, .034, PORT), (1, 0, 0), .01, .0033)], CROSS), around=(2, O, Z), way=[out(CROSS, .25)], made="steel", mat="steel", apart=out(CROSS, .28, 3.33)),
    Piece("OR-037", "Round seal Ø37", "c11", spin([spoke(.157, .161, PORT, .0189, .0157)], CROSS), "Seals a plug end", "Squeezed in the plug's groove", "Rolled onto the plug, before the pipe goes in", at=[O, out(CROSS, .135, -.098)], around=(2, O, Z), mat="rubber", made="rubber", carry="pocket", apart=out(CROSS, .20, 3.33)),
    Piece("H-06016@cross", "Screw M6×16", "c11", spin(screw((.3055, .034, PORT), (-1, 0, 0), .0155, .006), CROSS), "Stops the crossover pipe backing out", "Threads in the air casing", "Its thread", around=(2, O, Z), way=[out(CROSS, .036), out(CROSS, .010)], mat="yellow", tool="torque wrench", carry="pocket", apart=out(CROSS, .42, 3.33)),

    # c12 elbows, leads, mounting ring
    Piece("BP-174", "Fuel elbow", "c12", spin(pipe([(VP, 0, -.9705), (VP, 0, PORT), (.311, 0, PORT)], .034, m=16), FUEL), "Takes the fuel from the valve out through the casing", "Plugs into the valve above, union nut outside", "Lies in the casing's notch", cut=[rod((*VALVE, -1.0), Z, .04, .030)]+spin([spoke(VP-.03, .32, PORT, .024), rod((VP, 0, -.9800), Z, .0045, .036, .0312)]+[rod((VP-.05, s*.0335, -.984), (1, 0, 0), .1, .0027) for s in (-1, 1)], FUEL),
          way=[(0, 0, .2)], made="steel", mat="green", apart=(0, 0, 3.74)),
    Piece("BP-175", "Hot-gas elbow", "c12", spin(pipe([(VP, 0, -.905), (VP, 0, PORT), (.311, 0, PORT)], .034, m=16)+[rod((VP, 0, -.914), Z, .014, .073, m=28)], GAS), "Brings hot gas up to the pump's turbine", "Three screws to the pump, union nut outside", "Lies in the casing's notch", cut=[rod((-.18, -.18, -1.0), Z, .12, .030)]+[rod(plus((-.18, -.18, -.92), pol(a, .055)), Z, .03, .0055) for a in (90, 210, 330)]+spin([spoke(VP-.03, .32, PORT, .024)], GAS),
          way=[(0, 0, .2)], made="steel", mat="copper", apart=(0, 0, 3.74)),
    Piece("BP-176", "Igniter lead", "c12", spin([rod((.0925, 0, -.974), Z, .026, .0105, r0=.0062, m=12), rod((.0925, 0, -.948), Z, .006, .0105, m=12)]+pipe([(.100, 0, -.951), (.150, 0, -.945), (.235, 0, -.955), (.284, 0, -1.0)], .004, m=8)+[spoke(.280, .330, -1.0, .0108, m=12)], LEAD), "Carries the spark's current; its plug waits outside for the wiring", "Cap snaps on the igniter; the plug lies in a notch under the ring", "Its cap", around=(2, O, Z), way=[(0, 0, .15)], mat="red", made="rubber and copper", carry="pocket", apart=(0, 0, 3.02)),
    Piece("BP-177", "Mounting ring", "c12", [lathe([(-.960, .300, .420, -.930, .300, .420)], 64)], "Bolts the whole chamber to the thrust frame, twelve M16 screws", "Six sunk screws to the air casing", "Sits on the casing, over both elbows", cut=[rod((x, x, -.97), Z, .05, .078) for x in (.18, -.18)]+[post(a, .39, -.97, -.92, .0088) for a in ring_of(12, 15)]+[c for a in ring_of(6) for c in (post(a, .330, -.97, -.92, .0055), post(a, .330, -.9405, -.92, .0085))]+[post(a, r, -.951, -.92, .005) for a in ring_of(6, 30) for r in (.316, .336)],
          way=[(0, 0, .25)], carry="two-hand", made="titanium", apart=(0, 0, 3.92)),
    Piece("H-10035@ring", "Screw M10×35", "c12", screw(pol(0, .330, -.940), (0, 0, -1), .035, .010), "Holds the mounting ring", "Threads in the air casing", "Its thread", around=(6, O, Z), way=[(0, 0, .12)], mat="yellow", tool="torque wrench", carry="pocket", apart=(0, 0, 4.06)),
    Piece("BP-178", "Guide vane", "c12", spin([box(.306, .346, -.011, .011, -.930, -.925), box(.306, .346, -.004, .004, -.925, -.906), box(.306, .346, -.008, .008, -.906, -.900)]+[rod((r, 0, -.950), Z, .020, .005, m=12) for r in (.316, .336)], 30), "Turns the air inward under the pump; turned over, the chamber stands on all six", "Two pegs, driven into the ring", "Tight in its holes", around=(6, O, Z), way=[(0, 0, .12)], tool="mallet", mat="cockpit", made="steel", carry="pocket", apart=(0, 0, 4.16)),

    # c13 pipes
    Piece("BP-179", "Hot-gas tap", "c13", spin([spoke(.214, .262, TAPA, .0175), spoke(.262, .268, TAPA, .030), spoke(.268, .290, TAPA, .034)], TAP), "Lets a little of the fire's gas out to drive the pump", "Thread through jacket and liner", "Its thread", cut=spin([spoke(.20, .30, TAPA, .012)], TAP), way=[out(TAP, .15)], tool="torque wrench", mat="copper", made="steel", carry="pocket", apart=out(TAP, .17, 1.36)),
    many(Piece("BP-182", "Copper ring", "c13", [spoke(0, .008, 0, .0335, .0252)], "Bites on the pipe and seals the joint when the nut squeezes it", "Squeezed by its union nut", "Lies in the loose nut; the pipe pushes through it", way=[(.12, 0, 0)], mat="copper", made="copper", carry="pocket", apart=(.32, 0, 2.70)), JOINTS),
    many(Piece("BP-183", "Union nut", "c13", [rod((-.0105, 0, 0), (1, 0, 0), .0185, .072/math.sqrt(3), .0345, m=6), rod((.008, 0, 0), (1, 0, 0), .006, .072/math.sqrt(3), .0258, m=6)], "Pulls the pipe's end tight", "Thread on the elbow, the ring's mouth or the tap", "Two turns of its thread, before the pipe goes in", way=[(.12, 0, 0)], tool="torque wrench", mat="yellow", made="steel", carry="pocket", apart=(.25, 0, 2.70)), JOINTS),
    Piece("BP-180", "Fuel pipe", "c13", spin(pipe([(.311, 0, PORT), (.350, 0, PORT), (.350, 0, -1.09), (.328, 0, -1.17), (.328, 0, INA), (.272, 0, INA)], .025, m=16), FUEL), "Takes cold fuel down to the lower ring", "A union nut at each end", "Its ends pushed into the two loose nuts", way=[out(FUEL, .2)], made="steel", mat="green", apart=out(FUEL, .44, 2.70)),
    Piece("BP-181", "Hot-gas pipe", "c13", [s for s in pipe([pol(GAS, .311, PORT), pol(GAS, .350, PORT), pol(GAS, .350, -1.065), pol(214, .346, -1.135), pol(TAP, .332, TAPA), pol(TAP, .290, TAPA)], .025, m=16)], "Takes hot gas from the tap up to the elbow", "A union nut at each end", "Its ends pushed into the two loose nuts", way=[out(217.5, .2)], made="steel", mat="copper", apart=out(218, .44, 2.70)),
    Piece("BP-184", "Pressure sensor", "c13", spin([spoke(.222, .262, TAPA, .0175), hexa((.262, 0, TAPA), (1, 0, 0), .012, .040), spoke(.274, .318, TAPA, .012)], SENSE), "Tells the pilot the fire is burning", "Thread in the jacket's second tap hole", "Its thread", way=[out(SENSE, .15)], tool="torque wrench", mat="glass", made="steel", ready="Sealed sensor, 96 mm", carry="pocket", apart=out(SENSE, .20, 1.36)),

    # c14 valve
    Piece("OR-068", "Round seal Ø68", "c14", spin([rod((VP, 0, -.9797), Z, .0040, .0350, .0314, m=24)], FUEL), "Seals the elbow in the valve", "Squeezed in the elbow's groove", "Stretched into its groove", way=[(0, 0, .15)], mat="rubber", made="rubber", carry="pocket", apart=(0, 0, 3.96)),
    Piece("BP-185", "Valve body", "c14", [rod((*VALVE, -.988), Z, .078, .046, m=28), box(.125, .235, .125, .235, -.914, -.900)]+spin([box(.196, .222, -.042, .042, SP-.018, SP+.018)], FUEL), "All the engine's fuel goes through it", "Four screws to the pump; a staple onto the elbow", "Pushed down over the elbow",
          cut=[rod((*VALVE, -.97), Z, .08, .030), rod((*VALVE, -.99), Z, .0205, .0345)]+[rod(plus((*VALVE, -.92), pol(a, .055)), Z, .03, .0055) for a in ring_of(4, 45)]+spin([spoke(.19, .297, SP, .0052), spoke(VP, .32, PORT, .0345)]+[rod((.18, s*.0335, -.984), (1, 0, 0), .125, .0027) for s in (-1, 1)]+[rod((.18, s*.034, SP), (1, 0, 0), .028, .003) for s in (-1, 1)], FUEL),
          way=[(0, 0, .2)], made="cast steel", mat="green", apart=(0, 0, 4.36)),
    Piece("BP-186", "Staple", "c14", spin([rod((.190, s*.0335, -.984), (1, 0, 0), .110, .0025, m=8) for s in (-1, 1)]+[rod((.190, -.0355, -.984), (0, 1, 0), .071, .0025, m=8)], FUEL), "Locks valve and elbow together", "Pushed through both, along the elbow's groove", "Its own spring", way=[pol(FUEL, -.13)], mat="yellow", made="spring steel", carry="pocket", apart=pol(FUEL, -.24, 4.24)),
    Piece("BP-187", "Valve disc", "c14", [rod((*VALVE, SP-.0025), Z, .005, .0293, m=24), bar(pol(FUEL, VP-.025, SP), pol(FUEL, VP+.025, SP), .014, .014)], "Shuts the fuel off, or turns edge-on to let it through", "Two screws through the spindle", "Held in the bore by hand", cut=spin([spoke(.22, .29, SP, .0052)]+[rod((VP+s*.015, 0, SP-.01), Z, .02, .003) for s in (-1, 1)], FUEL), way=[(0, 0, .15)], mat="brass", made="bronze", carry="pocket", apart=(0, 0, 4.54)),
    Piece("BP-188", "Valve spindle", "c14", spin([spoke(.186, .296, SP, .005)], FUEL), "Turns the disc", "Two screws to the disc; runs in the valve body", "Its fit in the body", cut=spin([rod((VP+s*.015, 0, SP-.01), Z, .02, .003) for s in (-1, 1)], FUEL), way=[pol(FUEL, -.12)], mat="steel", made="hardened steel", carry="pocket", apart=pol(FUEL, -.18, 4.36)),
    Piece("H-06016@disc", "Screw M6×16", "c14", spin(screw((VP-.015, 0, SP+.007), (0, 0, -1), .016, .006), FUEL), "Holds the disc on the spindle", "Threads in the disc's far side", "Its thread", at=[O, pol(FUEL, .03)], way=[(0, 0, .10)], mat="yellow", tool="torque wrench", carry="pocket", apart=(0, 0, 4.62)),
    Piece("BP-189", "Valve actuator", "c14", spin([spoke(.092, .196, SP, .028, m=24), box(.190, .196, -.042, .042, SP-.009, SP+.009)], FUEL), "Turns the spindle: starts, throttles and stops the engine", "Two screws to the valve body", "Its socket on the spindle's end", cut=spin([spoke(.184, .20, SP, .0052)]+[rod((.18, s*.034, SP), (1, 0, 0), .03, .0033) for s in (-1, 1)], FUEL), way=[pol(FUEL, -.05, .10), pol(FUEL, -.05)], mat="dark", made="steel and copper", ready="Sealed electric turning motor, 104 mm", apart=pol(FUEL, -.40, 4.36)),
    Piece("H-06016@valve", "Screw M6×16", "c14", spin(screw((.190, .034, SP), (1, 0, 0), .016, .006), FUEL), "Holds the actuator", "Threads in the valve body", "Its thread", at=[O, pol(FUEL-90, .068)], way=[pol(FUEL, -.08)], mat="yellow", tool="torque wrench", carry="pocket", apart=pol(FUEL, -.56, 4.36)),

    # c15 the pair from c2 goes on
    Piece("H-12035@wedge", "Screw M12×35", "c15", screw(pol(0, .452, -1.920), (0, 0, -1), .035, .012), "Holds the wedge ring to the flare", "Threads in the wedge ring", "Its thread", around=(16, O, Z), way=[(0, 0, .06)], mat="yellow", tool="torque wrench", carry="pocket", apart=(0, 0, .07)),
]

SUB = kit.Sub("chamber", "Combustion chamber: injector, copper liner, flare, wedge and screw ring", (151, 199), (-.535, .535, -.535, .535, -2.32, -.90), pages, pieces,
              fits=[("BP-162", "BP-159", "the jacket goes in a twelfth of a turn back and turns under the teeth: bayonet() below checks it")],
              moves=[("valve turns open", ["BP-187", "BP-188", "H-06016@disc"], lambda t: turned(pol(FUEL, VP, SP), pol(FUEL, 1), 90*t), ["BP-189"])], view=(35, 24), units=2)

# --- extra checks ----------------------------------------------------------------------------------------------------
def one(pn): return next(p for p in pieces if p.pn == pn)
class Thing:
    """A stand-in for a neighbour, as one placed piece."""
    def __new__(cls, add, cut=()): return Piece("BP-150", "stand-in", "", add, "x", "x", "x", cut=cut).placed[0]
def bayonet():
    """The jacket drops in 30 degrees back, clear of the teeth, then turns home; at home it can't be lifted."""
    ring, jacket = one("BP-159").placed[0], one("BP-162").placed[0]; bad = []
    for i in range(16):
        if kit.meet(jacket.moved(turned(O, Z, -30, (0, 0, .15*(1-i/15)))), ring): bad.append(f"jacket meets the lower fuel ring {150-10*i} mm up"); break
    for i in range(16):
        if kit.meet(jacket.moved(turned(O, Z, -30+2*i)), ring): bad.append(f"jacket meets the lower fuel ring {30-2*i} degrees before home"); break
    if not kit.meet(jacket.moved((0, 0, .006)), ring): bad.append("the lower fuel ring's teeth don't hold the jacket")
    return bad
def bell_climbs():
    """The bell's neck and its four rollers (README numbers) come up from 0.30 below, stop 0.10 low, climb a quarter turn and are caught."""
    neck = Thing(on_bell([lathe([(-.13, .40, .455, .22, .40, .455)])]), on_bell([s for a in ring_of(4, 45) for s in spin([spoke(.39, .47, CATCH, .012)], a)]))
    rolls = [Thing(on_bell(spin([spoke(.456, .482, HOME, ROLL)], a))) for a in ring_of(4)]; pin = one("BP-152").placed[0]; back = pin.moved(away(.0135)); still = [q for n in ("BP-151", "BP-156", "D-10030") for q in one(n).placed]; bad = []
    def at(turn, dz, what=neck): return what.moved(turned(BAX[0], BUP, turn-90, tuple(c*dz for c in BUP)))
    def look(step, turn, dz, others):
        for g in (neck, *rolls):
            for q in others:
                v = kit.meet(at(turn, dz, g), q, budget=1500)
                if v: bad.append(f"bell {step}: {'the neck' if g is neck else 'a roller'} meets {q.piece.name} by {v*1000:.1f} mm")
    for i in range(11): look(f"rising, {200-20*i} mm to go", 0, -.30+.02*i, still+[back])
    for i in range(31): look(f"climbing at {3*i} degrees", 3*i, climb(3*i)-HOME, still+[back])
    look("home, catch in", 90, 0, still+[pin])
    if not kit.meet(at(84, 0), pin): bad.append("the catch doesn't stop the bell turning back")
    if not all(kit.meet(at(90, -.006, g), still[0], budget=4000) for g in rolls): bad.append("the tracks don't hold the bell up")
    if not kit.meet(at(45, climb(45)-HOME), pin): bad.append("the neck should push the catch back on the way")
    return bad
def wrenches():
    """Room for the wrench from below on each of the thrust frame's twelve M16 screws."""
    tools = [Thing([post(a, .39, -1.30, -.962, .0135)]) for a in ring_of(12, 15)]; bad = []
    for p in pieces:
        if any(kit.meet(t, q, budget=1500) for t in tools for q in p.placed): bad.append(f"{p.name} is in the way of an M16 screw of the mounting ring")
    return bad
def outline():
    """What stands out of the README's outline, by radius from the booster's middle line. Wedge and screw ring lie along the bell's line, so on the side away from where the bell leans they may reach 0.525."""
    P = [(-.90, .44), (-.95, .44), (-1.20, .36), (-1.38, .36), (-1.69, .50), (-2.40, .50)]; over = {}
    for p in pieces:
        for q in p.placed:
            for v in (v for s in q.piece.add for f in s.faces for v in (f[1] if f[0] == "soft" else f)):
                x, y, z = q.put(v); lim = next((r0+(r1-r0)*(z-z0)/(z1-z0) for (z0, r0), (z1, r1) in zip(P, P[1:]) if z1 <= z <= z0), .44); leaned = z < TOP+.001 and x*BUP[0]+y*BUP[1] > 0; d = math.hypot(x, y)-(max(lim, .525) if leaned else lim)
                if d > .0015: over[p.name] = max(over.get(p.name, 0), d)
    return over

if __name__ == "__main__":
    if "quick" not in sys.argv:
        more = bayonet()+wrenches()+bell_climbs(); print("\n".join("  FAIL "+m for m in more) if more else "  The jacket turns in and is held. All twelve M16 screws can be reached. The bell enters 100 mm low, climbs a quarter turn and is caught.")
        print("  Outside the README's outline:", ", ".join(f"{n} {d*1000:.0f} mm" for n, d in outline().items()) or "nothing")
        if more: sys.exit(1)
    paint, plain = [(f, kit.COL["yellow"], "soft") for f in ([(x, y, -1.9375) for x, y, _ in arrow], [(x, y, -1.9505) for x, y, _ in arrow], *[[(*p, -1.9505), (*q, -1.9505), (*q, -1.9375), (*p, -1.9375)] for p, q in ((pol(ARROW-3.3, .470)[:2], pol(ARROW, .4983)[:2]), (pol(ARROW+3.3, .470)[:2], pol(ARROW, .4983)[:2]))])], kit.draw
    def draw(sub, path, apart=1.0, **k):
        """The kit's picture with the arrow painted, the near wall of the screw ring free of the lines behind it, and each ring named at its rim."""
        import copy
        az, el = (82, 24) if apart else (62, 13); a, e = math.radians(az), math.radians(el); d = (math.sin(a)*math.cos(e), math.cos(a)*math.cos(e), math.sin(e))
        dz = one("BP-156").apart[2]*apart; mark = [([(x, y, z+dz) for x, y, z in f], c, w) for f, c, w in paint]; mid = lambda f: [sum(v[i] for v in f)/len(f) for i in range(3)]; ps = []
        ring = one("BP-151").add[0]; whole = ring.faces; R, o = kit.BELL[1]
        def shown(f):
            q = kit._mv(tuple(zip(*R)), [c-b for c, b in zip(mid(f[1] if f[0] == "soft" else f), o)]); m = math.hypot(*q[:2]); return m > ROUT-.002 or q[2] > Z1-1e-4 or kit._dot(bell_dir((q[0], q[1], 0)), d) < 0
        ring.faces = [f for f in whole if shown(f)]
        for p in sub.pieces:
            p = copy.copy(p); p.placed = [copy.copy(q) for q in p.placed]; ps.append(p)
            for q in p.placed:
                if q.depth([(l+h)/2 for l, h in zip(q.lo, q.hi)]) < 0:
                    c = max((mid([q.put(v) for v in f[1]]) for s in q.piece.add for f in s.faces if f[0] == "soft"), key=lambda v: kit._dot(v, d)+.8*v[1]*(1 if len(ps) % 2 else -1)*(apart > 0), default=None)
                    if c: q.lo = q.hi = tuple(c)
                q.piece = p
        s2 = copy.copy(sub); s2.pieces = ps
        plain(s2, path, apart, extra=mark, view=(az, el), **(dict(size=(1500, 2600), fit=.60, title="Combustion chamber, pulled apart") if apart else {**k, "title": "Combustion chamber"})); ring.faces = whole
    kit.draw = draw; kit.main(SUB)
