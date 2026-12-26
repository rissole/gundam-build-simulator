"""The calf engine: a throttled ring-burner that opens and shuts its own throat with a crank. See README.md.

Engine axes, metres: X = s (the leg's inner side), Y = t (up the leg), Z = w (out of the bell); zero in the cradle seat, as in ../model-briefs/05-thrusters.md.
    python3 design/legs/engine/engine.py                 checks throttle, engine and bell; writes engine.csv
    python3 design/legs/engine/engine.py only LG-612     quick look at a few part numbers
    python3 design/legs/engine/engine.py draw            the four pictures
"""
import copy, math, os, sys
import kit
from kit import Page, Piece, ball, bar, box, pipe, prism, rod, turned

UP, DN, O = (0, 0, 1), (0, 0, -1), (0, 0, 0)
cs = lambda a: (math.cos(math.radians(a)), math.sin(math.radians(a)))
def at(r, a, z): return (r*cs(a)[0]/1000, r*cs(a)[1]/1000, z/1000)
def P(x, y, z): return (x/1000, y/1000, z/1000)
def B(*v): return box(*[a/1000 for a in v])
def T(z0, z1, r, r0=0, r2=None, m=40): return rod(P(0, 0, z0), UP, (z1-z0)/1000, r/1000, r0/1000, None if r2 is None else r2/1000, m)      # round thing on the engine's axis, mm
def V(x, y, z0, z1, r, m=14, r0=0): return rod(P(x, y, z0), UP, (z1-z0)/1000, r/1000, r0/1000, m=m)                                 # upright hole, pin or tube
def Yr(x, z, y0, y1, r, m=20, r0=0, r2=None): return rod(P(x, y0, z), (0, 1, 0), (y1-y0)/1000, r/1000, r0/1000, None if r2 is None else r2/1000, m)      # round thing along Y
def rev(pts, inner=0, m=56): return [rod(P(0, 0, z0), UP, (z1-z0)/1000, r0/1000, inner/1000, r1/1000, m) for (z0, r0), (z1, r1) in zip(pts, pts[1:]) if z1 > z0]
def ring(n, r, a0=0): return [at(r, a0+360*i/n, 0) for i in range(n)]
def screw(x, y, seat, dia, long, to=1):
    """Cap screw along the axis, its head on the far side of the seat from where it points (to = 1: towards the bell)."""
    return [rod(P(x, y, seat), (0, 0, to), long/1000, dia/2000, m=10), rod(P(x, y, seat), (0, 0, -to), dia/1000, dia*.75/1000, m=12)]
def wash(x, y, seat, dia, t, r, to=1): return [rod(P(x, y, seat), (0, 0, -to), t/1000, r/1000, dia/2000+.0002, m=16)]
def sector(r0, r1, a0, a1, z0, z1, n=4):
    out = []
    for i in range(n):
        u, v = a0+(a1-a0)*i/n, a0+(a1-a0)*(i+1)/n; out.append(prism([at(r, a, 0)[:2] for r, a in ((r0, u), (r1, u), (r1, v), (r0, v))], "z", z0/1000, z1/1000))
    return out
def ways(*o): return [P(*a) for a in o]
def around(n, a=None): return (n, O, UP) if a is None else (n, O, UP, a)

# --- levels along the axis, mm. The outside is the accepted one (thruster_build.py) and must not change ------------------
OUT_BULK = [(-165, 200), (-156, 204), (-144, 221), (-122, 280), (-112, 299), (-105, 307), (-100, 310), (-86, 312), (-42, 312)]
OUT_BODY = [(-42, 312), (34, 312), (45, 304), (49, 304), (51.5, 308), (51.5, 349), (54.5, 352), (93.5, 352), (96.5, 349), (96.5, 300), (101, 300), (108, 293), (115, 265), (118, 262), (127.5, 262), (127.5, 290), (139.5, 290)]
OUT_CAN = [(-320, 187), (-317, 195), (-310, 200), (-165, 200)]
BELL_IN = [(126, 188), (170, 186), (200, 185), (225, 187), (250, 194), (280, 205), (320, 222), (360, 240), (400, 258), (440, 275), (480, 289), (520, 300), (560, 305), (595, 309), (610, 315), (625, 322), (645, 333), (660, 343), (670, 344), (676, 346), (682, 350), (692, 361), (700, 373)]
BELL_OUT = [(126, 205), (140.5, 205), (140.5, 290), (152.5, 290), (152.5, 264), (158, 246), (170, 225), (180, 216), (190, 211), (200, 210), (215, 211.5), (230, 215), (245, 219.7), (260, 225), (300, 240), (340, 255), (380, 270), (420, 284.5), (460, 298), (495, 309), (520, 316), (530, 322), (590, 322), (595, 325), (605, 350), (610, 356), (670, 356)]
LIP = [(670, 356), (675, 363), (683, 376), (691, 383), (696, 385), (700, 385)]
DECK, SHAFT, THROW, STROKE = -173, -266, 12, 24                # the bulkhead's front face; the crankshaft; its throw; how far the plug travels
VX, VY = 32, 96                                                # needles; the second valve is the first moved by -2 VX
def hollow(outer, inner, m=56):
    """A shell between two profiles, drawn hollow and cut exactly."""
    f = lambda p, z: next(a[1]+(b[1]-a[1])*(z-a[0])/(b[0]-a[0]) for a, b in zip(p, p[1:]) if b[0] > a[0] and a[0]-1e-6 <= z <= b[0]+1e-6)
    zs = sorted({z for z, _ in outer}|{z for z, _ in inner if outer[0][0] <= z <= outer[-1][0]}); add = []
    for u, v in zip(zs, zs[1:]):
        g = next((a, b) for a, b in zip(outer, outer[1:]) if b[0] > a[0] and a[0] <= u and b[0] >= v); r = lambda z: g[0][1]+(g[1][1]-g[0][1])*(z-g[0][0])/(g[1][0]-g[0][0])
        add.append(rod(P(0, 0, u), UP, (v-u)/1000, r(u)/1000, min(f(inner, u), f(inner, v))/1000, r(v)/1000, m))
    return add, rev(inner)
thick = lambda p, t: [(z, r+t) for z, r in p]
IGN = lambda a, z: at(156+(z+173)*60/93, a, z)                 # the igniters lean outwards from the head into the ring of fire
def slant(a, u, v, r, m=14): p, q = IGN(a, u), IGN(a, v); return rod(p, [d-c for c, d in zip(p, q)], math.dist(p, q), r, m=m)

SOCKET = [(10*cs(a)[0]/1000, (SHAFT+10*cs(a)[1])/1000) for a in (-55.1+290.2*i/20 for i in range(21))]      # the motor's socket: round, with the crank's flat at w -274.2. It is the end of the motor's own shaft and turns with the crank
def gap(r, a, x0, x1, z0, z1):
    """A cut through a ring's wall at angle a: x0 to x1 along its rim, z0 to z1 along the axis, mm."""
    (c, s), x, z = cs(a), (x0+x1)/2, (z0+z1)/2; return bar(*[P(q*c-x*s, q*s+x*c, z) for q in (r-12, r+12)], (x1-x0)/1000, (z1-z0)/1000)
WIRE, WIREBORE = hollow([(-40, 312.4), (-39.1, 313.3), (-37.9, 313.3), (-37, 312.4)], [(-40, 311.2), (-39.1, 310.3), (-37.9, 310.3), (-37, 311.2)], 60)      # a round wire of 3, eight-sided

pages = {
"throttle": [
    Page("t1", "Throttle rod", "tilt, then drop through", "head up", "Fit the yoke on the throttle rod first.", "The rod slides down through two bronze bushes until its yoke lies on top. Lift it, let go: it glides."),
    Page("t2", "Crank stands", "torque wrench", "head up", "Bolt down both crank stands first.", "Two bridges stand over the yoke's arms, half a bearing seat in each."),
    Page("t3", "Crankshaft", "lay in", "head up", "Lay the crankshaft in its stands first.", "The connecting rod is pinned in the rod's fork; the crank, with a bearing on each end, drops into three open seats at once."),
    Page("t4", "Bearing caps", "caps and screws", "head up", "Screw down the bearing caps first.", "Three caps close over the crank, like in a car engine. A yellow knob goes on its end."),
    Page("t5", "Turn the crank", "turn by hand", "head up", "Turn the crank open and shut by hand first.", "Round goes in, up and down comes out: the yoke rises and falls 23 mm between two stops.", kind="test", extra=14),
    Page("t6", "Metering valves", "long screws", "head up", "Screw down both metering valves first.", "Two valve blocks stand in front of the yoke's ends: one for fuel, one for oxidiser."),
    Page("t7", "Needles", "screw down until they touch", "head up", "Screw both needles into the yoke first.", "Each needle drops through its valve into the yoke. Turn it down until it seats: now crank, rod and both needles move as one.", extra=12)],
"engine": [
    Page("e1", "Rod guide", "press in", "bell up", "Bolt the rod guide down first.", "A round casting hangs on the bench. The guide stands in its middle; two bronze bushes go down inside."),
    Page("e2", "Injector ring", "bolts in a star", "bell up", "Bolt the injector ring down first.", "Three seals, a heavy ring with two hidden channels behind it, and the copper inner wall: one circle of bolts holds the lot."),
    Page("e3", "Injectors", "thread by hand", "bell up", "Screw in all the injectors first.", "Eighteen bronze nozzles in a circle: the ring of fire."),
    Page("e4", "Spring and plug", "squeeze with the nut", "bell up", "Tighten the plug's big nut first.", "The plug stands on a spring as thick as a thumb. The nut pulls it down, hard.", waits=["t7"], extra=8),
    Page("e5", "Plug face", "big bolts", "bell up", "Bolt the plug's face on first.", "The shield that faces the fire: eight big bolts and a cap that snaps over the nut."),
    Page("e6", "Carbon lining", "stand in, hoop round", "bell up", "Lay the throat ring on the carbon bricks first.", "Twelve black bricks close into a kiln; a spring hoop snaps round them and the throat ring lies on top."),
    Page("e7", "Chamber", "lower, then mallet", "bell up", "Lower the chamber over the bricks and drive its pins in first.", "The heavy casing comes down over everything. Twelve pins lock it all round."),
    Page("e8", "Open and shut", "turn and let go", "bell up", "Turn the crank until the throat opens first.", "From the side, turn the knob: the plug sinks and a black ring opens round it. Let go and the spring snaps it shut.", kind="test", extra=20),
    Page("e9", "Retaining ring", "slide on", "bell up", "Slide the retaining ring onto the chamber first.", "The ring that will hold the engine in the leg goes on now: the bell is wider than its hole."),
    Page("e10", "Bell on", "carry, lower and clamp", "bell up", "Clamp the bell to the chamber first.", "The bell comes over from its own bench and drops into its socket on a copper ring. Two clamp halves pull the joint together.", waits=["e9", "b3"], extra=20),
    Page("e11", "Belt", "tilt, then push", "head up", "Push the belt over the twelve pins first.", "One steel belt slides over the pins until it clicks. None of them can come out again."),
    Page("e12", "Throttle motor", "slide on, two screws", "head up", "Screw the throttle motor on first.", "The motor slips onto the crank's free end. From now on it turns the crank, not you."),
    Page("e13", "Ignition", "screw in and plug", "head up", "Plug in both igniters first.", "Two igniters lean into the ring of fire. One loom joins them, the motor and the box."),
    Page("e14", "Head cover", "cover, then six bolts", "head up", "Bolt the head cover down first.", "Six posts, then the cover goes down over the crank and the works are gone."),
    Page("e15", "Valve block", "push in, then wrench", "head up", "Bolt the valve block on first.", "Two feed pipes and a contact push in through the cover's side; the block shuts over them. Finished.")],
"bell": [
    Page("b1", "Bronze liner", "wrap", "bench", "Wrap both blankets round the bronze liner first.", "A trumpet of bronze standing on its narrow end, wrapped in two pale blankets."),
    Page("b2", "Bell shells", "close from both sides", "bench", "Close both bell shells round the liner first.", "Two dark halves close over it like a mould, seams front and back."),
    Page("b3", "Collar bands", "bolts across", "bench", "Bolt both collar bands round the bell first.", "Two steel bands squeeze the halves shut, their joints across the seams.")]}

PIN, OPEN = (18, -248), 150                                     # the dowel in each crank stand (x, w); the crank's turn from shut to full throttle, short of its dead centre so the spring can always shut it
def track():
    """The curved slot in the knob's back that runs over the dowel: shut at one end, full throttle at the other."""
    out = []
    for i in range(26):
        a = math.radians(-OPEN*i/25); x, z = PIN[0], PIN[1]-SHAFT; out.append(Yr(x*math.cos(a)+z*math.sin(a), SHAFT-x*math.sin(a)+z*math.cos(a), 41.9, 47.5, 3.2, 12))
    return out
# --- the throttle works ----------------------------------------------------------------------------------------------------
stand = [B(-58, 58, 19, 37, SHAFT, -238)]+[g for s in (1, -1) for g in (B(*sorted((40*s, 58*s)), 19, 37, -238, -181), B(*sorted((40*s, 84*s)), 16, 40, -181, DECK))]
valve = [B(5, 59, 66, 150, -294, -232), B(5, 59, 122, 150, -232, DECK)]
throttle = [
    Piece("LG-607", "Throttle rod", "t1", [T(-198, -185, 22.3), T(-185, 72, 24), T(72, 116, 18), B(-13, 13, -18, -8.5, -217, -198), B(-13, 13, 8.5, 18, -217, -198)], "Carries the crank's push to the plug at the other end", "Slides in two bushes; pinned to the connecting rod", "Rests by its yoke on the bulkhead",
          cut=[B(-30, 30, -8.5, 8.5, -230, -190), Yr(0, -207, -20, 20, 6), T(-194.8, -192.9, 24, 20.6)], way=ways((0, 0, -340)), carry="two-hand", mat="steel", made="hardened steel"),
    Piece("LG-608", "Yoke", "t1", [T(-193, -185, 34, 22.5), bar(P(6, 28, -189), P(VX, VY, -189), .022, .008), bar(P(-6, 28, -189), P(-VX, VY, -189), .022, .008), V(VX, VY, -193, -185, 14), V(-VX, VY, -193, -185, 14)], "Joins both needles to the rod, so all three move together", "A spring ring on the rod",
          "Rests on the rod's shoulder", cut=[V(VX, VY, -200, -180, 5), V(-VX, VY, -200, -180, 5), T(-200, -180, 22.5)], way=ways((0, 0, -120)), mat="steel", made="forged steel"),
    Piece("R-44", "Spring ring Ø44", "t1", [T(-194.6, -193, 25.5, 20.8)], "Keeps the yoke on its shoulder", "Snaps into the rod's groove", "Its own spring", way=ways((0, 0, -120)), mat="steel", made="spring steel", carry="pocket"),
    Piece("LG-609", "Crank stand", "t2", stand, "Holds one end of the crankshaft", "Two bolts to the bulkhead", "Stands on its two feet on the bulkhead", cut=[Yr(0, SHAFT, 18, 38, 17), Yr(0, SHAFT, 25, 38, 21)]+[V(70*s, 28, -190, -170, 5.3) for s in (1, -1)]+[V(32*s, 28, -270, -248, 4) for s in (1, -1)]+[Yr(48*s, -252, 21, 38, 4) for s in (1, -1)]+[Yr(*PIN, 28.4, 38, 3)],
          around=around(2), way=ways((0, 0, -180)), carry="hand", mat="frame", made="cast titanium"),
    Piece("W-10@stand", "Washer M10", "t2", wash(70, 28, -181, 10, 2, 10), "Spreads the bolt's pull", "Under its bolt", "Lies on the foot", around=around(2), at=(O, P(-140, 0, 0)), way=ways((0, 0, -150)), mat="steel", carry="pocket"),
    Piece("H-10030@stand", "Bolt M10×30", "t2", screw(70, 28, -183, 10, 30), "Holds the stand", "Threads in the bulkhead", "Its thread", around=around(2), at=(O, P(-140, 0, 0)), way=ways((0, 0, -150)), mat="yellow", carry="pocket", tool="torque wrench"),
    Piece("D-06018", "Dowel 6×18", "t2", [Yr(*PIN, 28.5, 46.5, 3, 12)], "One is the crank's stop, shut and at full throttle; the other sets the motor true", "Driven into the stand", "Tight in its hole", around=around(2), way=ways((0, 40, 0)), mat="brass", made="hardened steel", carry="pocket", tool="mallet"),
    Piece("LG-610", "Connecting rod", "t3", [B(-25, 25, -8, 8, SHAFT+THROW, -236), B(-7, 7, -8, 8, -238, -207), Yr(0, -207, -8, 8, 11)], "Turns the crank's circle into the rod's up and down", "Pinned in the fork, capped round the crank", "Its pin", cut=[Yr(0, SHAFT+THROW, -9, 9, 9), Yr(0, -207, -9, 9, 6)]+[V(18*s, 0, -256, -234, 4) for s in (1, -1)],
          way=ways((0, 0, -120)), mat="steel", made="forged steel"),
    Piece("LG-611", "Connecting rod pin", "t3", [Yr(0, -207, -21, 21, 6)], cut=[Yr(0, -207, *t, 8, r0=5.5) for t in ((-19.5, -18), (18, 19.5))], job="The hinge between fork and connecting rod", joint="A spring ring at each end, in a groove of the pin", holds="Tight in the fork", way=ways((0, 90, 0)), mat="steel", made="hardened steel", carry="pocket"),
    Piece("R-12", "Spring ring Ø12", "t3", [Yr(0, -207, 18.1, 19.4, 9.5, r0=5.6)], "Keeps the pin in", "Snaps into the pin's groove", "Its own spring", around=around(2), way=ways((0, 60, 0)), mat="steel", made="spring steel", carry="pocket"),
    Piece("LG-612", "Crankshaft", "t3", [Yr(0, SHAFT, 17, 56, 10), Yr(0, SHAFT, -62, -17, 10), Yr(0, SHAFT, 9, 17, 22), Yr(0, SHAFT, -17, -9, 22), Yr(0, SHAFT+THROW, -9, 9, 9)], "Pushes and pulls the throttle rod: five twelfths of a turn opens the engine, back again shuts it", "Two bearings under caps", "Lies in both stands and in the connecting rod",
          cut=[B(-12, 12, -63, -40, SHAFT-12, SHAFT-8), Yr(0, SHAFT, 26, 57, 4)], way=ways((0, 0, -120)), mat="steel", made="forged steel"),
    Piece("B-20042", "Bearing 20×42", "t3", [Yr(0, SHAFT, 25, 37, 21, r0=10, m=28)], "Lets the crank turn under the engine's full push", "Pressed on the crank before that goes in, clamped by a cap", "Tight on the shaft", around=around(2), way=ways((0, 60, 0)), mat="steel", made="bearing steel", ready="Sealed ball bearing, 42 mm", carry="pocket"),
    Piece("LG-613", "Bearing cap", "t4", [B(-24, 24, 19, 37, -293, SHAFT), B(-42, 42, 19, 37, -280, SHAFT)], "Shuts the bearing's seat", "Two screws to the stand", "Sits on the stand", cut=[Yr(0, SHAFT, 18, 38, 17), Yr(0, SHAFT, 25, 38, 21)]+[V(32*s, 28, -290, -260, 4.2) for s in (1, -1)], around=around(2), way=ways((0, 0, -90)), mat="frame", made="cast titanium", carry="pocket"),
    Piece("LG-614", "Connecting rod cap", "t4", [B(-13, 13, -8, 8, -273, SHAFT+THROW), B(-25, 25, -8, 8, -262, SHAFT+THROW)], "Closes the connecting rod round the crank", "Two screws", "Sits on the crank's pin", cut=[Yr(0, SHAFT+THROW, -9, 9, 9)]+[V(18*s, 0, -270, -250, 4.2) for s in (1, -1)], way=ways((0, 0, -90)), mat="steel", made="forged steel", carry="pocket"),
    Piece("H-08030@cap", "Screw M8×30", "t4", screw(32, 28, -280, 8, 30), "Holds the bearing cap", "Threads in the stand", "Its thread", around=around(2), at=(O, P(-64, 0, 0)), way=ways((0, 0, -90)), mat="yellow", carry="pocket", tool="torque wrench"),
    Piece("H-08025@rod", "Screw M8×25", "t4", screw(18, 0, -262, 8, 25), "Holds the connecting rod's cap", "Threads in the connecting rod", "Its thread", around=around(2), way=ways((0, 0, -90)), mat="yellow", carry="pocket", tool="torque wrench"),
    Piece("LG-615", "Hand knob", "t4", [Yr(0, SHAFT, 42, 56, 30, r0=10, m=20)], "Turns the crank by hand; a slot in its back runs over the stop", "One screw in the shaft's end", "Slides on the shaft's end", cut=track(), way=ways((0, 5, 0)), mat="yellow", made="aluminium", carry="pocket"),
    Piece("H-08025@knob", "Screw M8×25", "t4", [Yr(0, SHAFT, 31, 56, 4, 10), Yr(0, SHAFT, 56, 64, 6, 12)], "Holds the hand knob", "Threads in the crankshaft", "Its thread", way=ways((0, 60, 0)), mat="steel", carry="pocket", tool="torque wrench"),
    Piece("OR-024", "Round seal Ø24", "t6", [V(VX, 136, -175, -171, 12, 20, 9)], "Keeps the feed tight under the valve", "Squeezed under the valve", "Lies in its groove", at=(O, P(-2*VX, 0, 0)), way=ways((0, 0, -150)), mat="rubber", made="rubber", carry="pocket"),
    Piece("LG-617", "Needle sleeve", "t6", [V(VX, VY, -240, -232, 8, 20, 5.05)], "The needle slides in it and nothing leaks past", "Pressed into the valve's underside", "Tight in its bore", at=(O, P(-2*VX, 0, 0)), way=ways((0, 0, -150)), mat="rubber", made="carbon plastic", carry="pocket"),
    Piece("LG-616", "Metering valve", "t6", valve, "Lets through as much fuel or oxidiser as the plug's opening needs", "Two long screws to the bulkhead", "Stands on its hollow leg on the bulkhead",
          cut=[V(VX, VY, -295, -256, 15), rod(P(VX, VY, -256), UP, .006, .0125, r2=.009, m=20), V(VX, VY, -250, -240, 9), V(VX, VY, -240, -231, 8), Yr(VX, -260, 96, 151, 9), Yr(VX, -260, 132, 151, 13.2), Yr(VX, -244, 96, 136, 4), V(VX, 136, -248, -170, 7), V(VX, 136, -175, -170, 12.2)]+[g for s in (1, -1) for g in (V(VX+18*s, 138, -290, -170, 4.2), V(VX+18*s, 138, -295, -283, 6.4))],
          at=(O, P(-2*VX, 0, 0)), way=ways((0, 0, -130)), mat="cockpit", made="machined aluminium"),
    Piece("H-08140", "Screw M8×140", "t6", screw(VX+18, 138, -283, 8, 140), "Holds the valve through its whole height", "Threads in the bulkhead", "Its thread", at=(O, P(-36, 0, 0), P(-2*VX, 0, 0), P(-2*VX-36, 0, 0)), way=ways((0, 0, -160)), mat="yellow", carry="pocket", tool="torque wrench"),
    Piece("LG-618", "Needle", "t7", [V(VX, VY, -250, -184, 4.95), rod(P(VX, VY, -256), UP, .006, .0121, r2=.0055, m=20), V(VX, VY, -262, -256, 12.1, 20)], "Shuts the feed on its seat and opens it in step with the plug", "Threads into the yoke, turned from above", "Its thread", cut=[B(20, 44, 94.8, 97.2, -263, -259)], at=(O, P(-2*VX, 0, 0)), way=ways((0, 0, -140)), mat="brass", made="bronze", carry="pocket"),
    Piece("LG-619", "Valve plug", "t7", [V(VX, VY, -294, -288, 15, 24), V(VX, VY, -300, -294, 20, 6)], "Closes the valve once its needle is set", "Threads into the valve", "Its thread", at=(O, P(-2*VX, 0, 0)), way=ways((0, 0, -90)), mat="steel", carry="pocket", tool="torque wrench"),
]
# --- the engine's own pieces ------------------------------------------------------------------------------------------------
def feed(x, r): a = math.degrees(math.atan2(136, x)); q = math.hypot(x, 136); s, e = P(x, 136, -174), at(r, a, -116); return rod(s, [b-c for b, c in zip(e, s)], math.dist(s, e), .006)
coil = [(67.2*math.cos(math.pi*i/6)/1000, 67.2*math.sin(math.pi*i/6)/1000, (-91+166*i/66)/1000) for i in range(67)]
THROAT = [(61.9, 262.1), (77, 222), (86, 202), (92, 193.8), (95.8, 191), (101, 190.45), (103, 188.6), (118.1, 192)]      # the throat ring inside: rolled in before its shoulder at w 95.8, so that shoulder and nose are one piece, and past the plug's edge, r 190 to w 101
RINGS = (23.8, 32.2), (37.8, 46.2)                             # the plug's two ring grooves: inside the copper wall shut and open
skirt = [T(20, 82, 190, 182), T(82, 101, 190, 18), T(64, 82, 44, 18)]+[bar(at(80, 45*i, 69), at(184, 45*i, 69), .022, .026) for i in range(8)]      # forged: eight ribs 26 deep tie the bolts' bosses to the skirt; the spring keeps them off the hub
def lead(*p): return pipe([P(*q) for q in p], .004, m=8)
ig = lambda a, z: tuple(1000*c for c in IGN(a, z)); arc = lambda z, *a: [tuple(1000*c for c in at(181, b, z)) for b in a]      # leads run between the posts and the cover
# One moulded plug on the box's top; four leads leave it, so the loom is one piece with five plugs: box, motor, two igniters, contact post
LOOM = [B(-138, -94, -62, -24, -261, -243.1)]+lead((-98, -52, -252), (-84, -60, -254), (-62, -92, -264), (-50, -100, -266), (-30.1, -100, -266))+lead((-128, -28, -252), (-130, -8, -252), (-132, 25, -225), ig(150, -200), ig(150, -187.2))+lead((-134, -52, -252), (-150, -56, -250), *arc(-232, 202), *arc(-205, 218, 233, 248, 263, 278, 293, 308, 322), ig(330, -200), ig(330, -187.2))+lead((-104, -28, -252), (-101, -8, -252), (-97, 60, -228), (-112, 125, -222), *arc(-222, 125, 112, 101), (-14, 167, -205), (-9.1, 167, -205))
engine = [
    Piece("LG-601", "Bulkhead", "e1", [T(DECK, -165, 187.5, 30), *rev(OUT_BULK[:5], 30), *rev(OUT_BULK[4:], 297.7), T(-112, -110, 298, 30), B(-110, 110, 185, 214.9, -165, -150)], "The engine's backbone: crank and valves stand on one side of it, the fire burns on the other", "Hangs on the bench's long hold; everything else is fixed to it", "The bench's long hold",
          cut=[T(-110, -41, 297.7), T(-122, -109, 44.2), T(-126, -109, 230, 210), T(-126, -109, 262, 240), T(-112.5, -109, 207.6, 203.9), T(-112.5, -109, 237, 233), T(-112.5, -109, 270, 266), T(-171, -167, 189, 184.5), feed(VX, 220), feed(-VX, 251)]
          +[V(*[1000*c for c in q[:2]], -174, -153, 8) for q in ring(6, 159)]+[V(*[1000*c for c in q[:2]], -130, -109, 5) for q in ring(12, 186, 15)]+[V(*[1000*c for c in q[:2]], -136, -109, 5) for q in ring(6, 83, 30)]+[V(70*a, 28*b, -174, -152, 5) for a in (1, -1) for b in (1, -1)]
          +[V(x, 138, -174, -142, 4) for x in (14, 50, -14, -50)]+[V(s*VX, 136, -174, -171, 12.2) for s in (1, -1)]+[g for a in (150, 330) for g in (slant(a, -188, -130, .008), slant(a, -188, -100, .0052))]
          +[rod(at(320, 15+30*i, -54), tuple(-c for c in at(1000, 15+30*i, 0)), .04, .006, m=12) for i in range(12)]+[V(-116, y, -174, -162, 3) for y in (-80, -4)]+[V(0, 159, -174, -160, 3)], way=ways((0, 0, 400)), carry="two-hand", mat="frame", made="cast titanium"),
    Piece("LG-602", "Rod guide", "e1", [T(-122, -110, 44, 30), T(-110, -98, 96, 40), T(-98, 10, 56, 40)], "Keeps the throttle rod dead straight; the spring stands round it", "Six bolts to the bulkhead", "Rests in the bulkhead's middle", cut=[T(-119, 11, 40)]+[V(*[1000*c for c in q[:2]], -112, -96, 5.2) for q in ring(6, 83, 30)], way=ways((0, 0, 250)), mat="frame", made="cast titanium"),
    Piece("LG-603", "Guide bush", "e1", [T(-119, -89, 39.9, 24.1)], "The rod slides on it", "Pressed into the guide", "Tight in its bore", at=(O, P(0, 0, 99)), way=ways((0, 0, 250)), mat="brass", made="bronze", carry="pocket", tool="mallet"),
    Piece("H-10025@guide", "Bolt M10×25", "e1", screw(*[1000*c for c in at(83, 30, 0)[:2]], -98, 10, 25, -1), "Holds the rod guide", "Threads in the bulkhead", "Its thread", around=around(6), way=ways((0, 0, 200)), mat="yellow", carry="pocket", tool="torque wrench"),
    *[Piece(pn, name, "e2", [T(-112.5, -109.8, r+1.6, r-1.6, m=56)], "Keeps the two feeds apart and inside", "Squeezed under the injector ring", "Lies in its groove in the bulkhead", way=ways((0, 0, 200)), mat="rubber", made="rubber", carry="pocket") for pn, name, r in (("OR-412", "Round seal Ø412", 205.75), ("OR-470", "Round seal Ø470", 235), ("OR-536", "Round seal Ø536", 268))],
    Piece("LG-604", "Injector ring", "e2", [T(-110, -84, 284, 174, m=60), T(-84, -76, 284, 281, m=60), T(-84, -79, 255.5, 251, m=60)], "Leads fuel and oxidiser from its two channels to every injector", "Twelve bolts to the bulkhead", "Rests on the bulkhead", cut=[V(*[1000*c for c in q[:2]], -102, -83, 10) for q in ring(18, 235)]+[V(*[1000*c for c in q[:2]], -111, -83, 5.3) for q in ring(12, 186, 15)]
          +[slant(a, -120, -74, .0052) for a in (150, 330)]+[g for i in range(18) for u, v in ((222, 232), (249, 238)) for g in [rod(at(u, 20*i, -111), [q-p for p, q in zip(at(u, 20*i, -111), at(v, 20*i, -99))], math.dist(at(u, 20*i, -111), at(v, 20*i, -99)), .0025, m=8)]], way=ways((0, 0, 250)), carry="two-hand", mat="steel", made="stainless steel"),
    Piece("LG-605", "Inner wall", "e2", [T(-84, -78, 197, 176, m=60), T(-84, 56, 204, 197, m=60)], "The inside wall of the ring of fire; the plug slides in it like a piston", "The same twelve bolts", "Rests on the injector ring", cut=[V(*[1000*c for c in q[:2]], -85, -77, 5.3) for q in ring(12, 186, 15)], way=ways((0, 0, 250)), carry="two-hand", mat="copper", made="copper"),
    Piece("H-10050", "Bolt M10×50", "e2", screw(*[1000*c for c in at(186, 15, 0)[:2]], -78, 10, 50, -1), "Holds inner wall and injector ring together", "Threads in the bulkhead", "Its thread", around=around(12), way=ways((0, 0, 250)), mat="yellow", carry="pocket", tool="torque wrench"),
    Piece("LG-606", "Injector", "e3", [V(235, 0, -100, -84, 10), rod(P(235, 0, -84), UP, .009, .0145, m=6), rod(P(235, 0, -75), UP, .009, .010, r2=.007, r0=.004)], "Spins fuel and oxidiser together into a spray that burns at once", "Threads into the injector ring", "Its thread", around=around(18), way=ways((0, 0, 200)), mat="brass", made="bronze", carry="pocket"),
    Piece("LG-620", "Plug spring", "e4", [rod(a, [q-p for p, q in zip(a, b)], math.dist(a, b), .007, m=8) for a, b in zip(coil, coil[1:])], "Shuts the engine by itself when the power goes", "Squeezed between guide and plug: 200 mm long when free, 180 shut, 157 open", "Stands on the rod guide's flange", way=ways((0, 0, 250)), mat="yellow", made="spring steel"),
    Piece("LG-622", "Plug ring", "e4", [T(24, 32, 196.7, 186.7, m=56)], cut=[gap(192, 90, -8.5, -5.5, 27.85, 33), gap(192, 90, -8.5, 8.5, 27.85, 28.15), gap(192, 90, 5.5, 8.5, 23, 28.15)], job="Seals the plug in the copper wall, like a piston ring", joint="Sprung over the plug into its groove before the plug goes in", holds="Its own spring", at=(O, P(0, 0, 14)), way=ways((0, 0, 250)), mat="rubber", made="carbon plastic"),
    Piece("LG-621", "Plug", "e4", skirt+[V(*[1000*c for c in q[:2]], 56, 82, 19, 18) for q in ring(8, 99)], "Opens and shuts the throat: up it seals the engine, down it lets the fire out", "One big nut on the throttle rod", "Stands on the spring",
          cut=[T(63, 72, 24.2), T(88, 102, 33), T(*RINGS[0], 191, 186.5), T(*RINGS[1], 191, 186.5)]+[V(*[1000*c for c in q[:2]], 55, 102, 12) for q in ring(8, 99)], way=ways((0, 0, 250)), carry="two-hand", mat="dark", made="titanium"),
    Piece("N-36", "Nut M36", "e4", [T(88, 117, 31, 18.1, m=6)], "Pulls the plug down onto the rod and squeezes the spring", "Thread on the throttle rod", "Its thread", way=ways((0, 0, 150)), mat="yellow", carry="pocket", tool="torque wrench"),
    Piece("LG-623", "Plug face", "e5", [T(101, 119, 190, 40.2, 172, 60), *[rod(P(0, 0, z0), UP, (z1-z0)/1000, r/1000, .150, r1/1000, 60) for z0, z1, r, r1 in ((119, 126, 172, 172), (126, 129, 172, 169))]], "The shield the fire hits; its sloping edge is the shut-off", "Eight big bolts to the plug", "Rests on the plug",
          cut=[V(*[1000*c for c in q[:2]], 100, 120, 12.2) for q in ring(8, 99)]+[V(*[1000*c for c in q[:2]], 108, 120, 18.2) for q in ring(8, 99)], way=ways((0, 0, 250)), carry="two-hand", mat="dark", made="nickel alloy steel"),
    Piece("H-24050", "Bolt M24×50", "e5", screw(99, 0, 108, 24, 50, -1), "Holds the plug's face", "Threads in the plug", "Its thread", around=around(8), way=ways((0, 0, 200)), mat="steel", carry="hand", tool="torque wrench"),
    Piece("LG-624", "Nose cap", "e5", [T(112, 119, 40, 35), T(119, 127, 46, 0), T(127, 131, 46, 0, 42), T(131, 134.5, 30, 0, 12)], "Keeps the fire off the nut", "Snaps into the plug's face", "Its own spring", cut=[T(111, 122, 35)], way=ways((0, 0, 200)), mat="steel", made="stainless steel", carry="pocket"),
    Piece("LG-625", "Carbon brick", "e6", sector(256, 280, .1, 29.9, -84, 62), "Lines the ring of fire; soaks up the heat of a short burn", "Trapped by injector ring, hoop and throat ring", "Stands in the injector ring's groove", cut=[T(-12.2, -5.8, 290, 277)], around=around(12), way=ways((0, 0, 200)), mat="rubber", made="carbon composite"),
    Piece("LG-626", "Hoop", "e6", [T(-12, -6, 283, 277.3, m=60)], cut=[gap(280, 105, -9, -7, -9.9, -5), gap(280, 105, -9, .2, -9.9, -9.5), gap(280, 105, -.2, .2, -9.9, -8.1), gap(280, 105, -.2, 9, -8.5, -8.1), gap(280, 105, 7, 9, -13, -8.1)], job="Holds the twelve bricks in a circle", joint="Snaps into the groove round them", holds="Its own spring", way=ways((0, 0, 200)), mat="steel", made="spring steel"),
    Piece("LG-627", "Throat ring", "e6", [T(62, 95.8, 283, 190, m=60), T(95.8, 118, 197.6, 188.6, m=60)], "Turns the fire inwards to the ring-shaped throat; the plug shuts against it", "Clamped between bricks and chamber", "Rests on all twelve bricks",
          cut=[T(u, v, a, r2=b, m=60) for (u, a), (v, b) in zip(THROAT, THROAT[1:])], way=ways((0, 0, 200)), carry="two-hand", mat="dark", made="carbon composite"),
    Piece("OR-590", "Round seal Ø590", "e7", [T(-98, -94, 298, 294, m=60)], "Seals the casing", "Squeezed between chamber and bulkhead", "Rides in the chamber's groove", way=ways((0, 0, 350)), mat="rubber", made="rubber"),
    Piece("LG-628", "Chamber", "e7", [T(-106, -42, 297.5, 285, m=60), *rev(OUT_BODY[:9], 286, 60), *rev([(96, 300), (96.5, 300)]+OUT_BODY[10:15], 198, 60), *rev([(118, 262), (127.5, 262)], 198, 60), T(127.5, 139.5, 290, 206, m=60)], "The casing that holds the fire in and hands the engine's push to the leg", "Twelve pins to the bulkhead", "Rests on the throat ring",
          cut=[T(-107, -41.9, 285), T(-40.2, -36.8, 313, 308.5), T(-42, 96, 286), T(120, 140, 206), T(-98.2, -93.8, 299, 294)]+[rod(at(320, 15+30*i, -54), tuple(-c for c in at(1000, 15+30*i, 0)), .04, .006, m=12) for i in range(12)], way=ways((0, 0, 350)), carry="trolley", mat="frame", made="cast titanium"),
    Piece("D-12025", "Dowel 12×25", "e7", [rod(at(311.8, 15, -54), tuple(-c for c in at(1000, 15, 0)), .025, .006, m=12)], "Locks the chamber to the bulkhead", "Driven in from outside, flush", "Tight in its hole", around=around(12), way=[at(80, 15, 0)], mat="brass", made="hardened steel", carry="pocket", tool="mallet"),
    Piece("LG-441", "Engine retaining ring", "e9", [T(50, 81.2, 430, 355.8, m=60), T(81.2, 97, 411, 355.8, m=60), T(98, 112, 411, 311, m=60)]+[V(*[1000*c for c in q[:2]], 97, 115, 26) for q in ring(6, 385, 30)], "Holds the engine in the leg's cradle", "Six big bolts, once the engine is in the leg", "Rests on the chamber's flange", cut=[V(*[1000*c for c in q[:2]], 49, 116, 13) for q in ring(6, 385, 30)], way=ways((0, 0, 400)), carry="trolley", mat="frame"),
    Piece("LG-645", "Joint ring", "e10", [T(120, 126, 205.5, 198.5, m=60)], cut=[T(122, 124, 208, 203.5, m=60)], job="Crushes a little and seals the bell's joint", joint="Squeezed under the bell", holds="Lies in the chamber's socket", way=ways((0, 0, 200)), mat="copper", made="copper"),
    Piece("LG-453", "Nozzle clamp half", "e10", [T(118.5, 127, 330, 266, m=60), T(127, 153, 330, 290.5, m=60), T(153, 161.5, 330, 266, m=60), *[B(*sorted((318*s, 372*s)), 6, 20, 119.5, 160.5) for s in (1, -1)]], "Grips both flanges and pulls the joint together", "Two bolts, one from each side", "Hugs the two flanges",
          cut=[B(-400, 400, -400, 6, 110, 170), rod(P(350, 0, 140), (0, 1, 0), .03, .007), rod(P(-350, 0, 140), (0, 1, 0), .03, .00625)], around=around(2), way=ways((0, 300, 0)), mat="steel"),
    Piece("W-12@clamp", "Washer M12", "e10", [Yr(350, 140, 20, 22.5, 12, 16, 6.2)], "Spreads the bolt's pull", "Under its bolt", "Lies on the clamp's ear", around=around(2), way=ways((0, 150, 0)), mat="steel", carry="pocket"),
    Piece("H-12040@clamp", "Bolt M12×40", "e10", [Yr(350, 140, -17.5, 22.5, 6, 10), Yr(350, 140, 22.5, 30, 10, 6)], "Draws the halves together", "Threads in the other half", "Its thread", around=around(2), way=ways((0, 150, 0)), mat="yellow", carry="pocket", tool="torque wrench"),
    Piece("LG-631", "Belt wire", "e11", WIRE, cut=WIREBORE+[gap(312, 90, -6, 6, -42, -35)], job="Catches the belt", joint="Springs into the chamber's groove", holds="Its own spring", way=ways((0, 0, -350)), mat="yellow", made="spring steel"),
    Piece("LG-629", "Belt", "e11", [T(-65, -35, 318, 312.2, m=60)], cut=[T(-41, -36, 314, 312)], job="Covers the twelve pins so none can come out", joint="Snaps over a spring wire in the chamber", holds="Hugs the chamber", way=ways((0, 0, -350)), mat="steel", made="steel"),
    Piece("LG-630", "Throttle motor", "e12", [B(-52, 52, -47, -37, -268, -238), Yr(0, SHAFT, -140, -47, 30, 24)], "Turns the crank when the pilot asks for more or less push", "Two screws to the crank stand, a flat on the crank", "Slides on the crank's end", cut=[prism(SOCKET, "y", -.066, -.0403), Yr(0, SHAFT, -40.3, -36, 10), Yr(-PIN[0], PIN[1], -48, -36, 3.2)]+[Yr(48*s, -252, -48, -36, 4.2) for s in (1, -1)], way=ways((0, -40, 0)), mat="green", made="steel and copper",
          ready="Sealed gear motor, 104 mm"),
    Piece("H-08025@motor", "Screw M8×25", "e12", [Yr(48, -252, -47, -22, 4, 10), Yr(48, -252, -55, -47, 6, 12)], "Holds the motor", "Threads in the crank stand", "Its thread", at=(O, P(-96, 0, 0)), way=ways((0, -60, 0)), mat="yellow", carry="pocket", tool="torque wrench"),
    Piece("LG-632", "Igniter", "e13", [slant(150, a, b, r, m) for a, b, r, m in ((-187, -181.5, .013, 6), (-181.5, -132, .0079, 14), (-132, -82, .005, 12))], "Lights the ring of fire", "Threads into the bulkhead on a slant", "Its thread", around=around(2), way=[tuple(q-p for p, q in zip(IGN(150, -80), IGN(150, -200)))], mat="ivory", made="ceramic", ready="Sealed ceramic igniter, 125 mm", carry="pocket"),
    Piece("LG-633", "Igniter box", "e13", [B(-140, -92, -72, -12, -243, DECK), B(-128, -104, -88, 4, -179, DECK)], "Makes the spark and drives the motor", "Two screws to the bulkhead", "Stands on the bulkhead", cut=[V(-116, y, -180, -172, 3.2) for y in (-80, -4)], way=ways((0, 0, -120)), mat="green", made="plastic", ready="Sealed electronics, 92 mm", carry="pocket"),
    Piece("H-06016@box", "Screw M6×16", "e13", screw(-116, -80, -179, 6, 16), "Holds the igniter box", "Threads in the bulkhead", "Its thread", at=(O, P(0, 76, 0)), way=ways((0, 0, -120)), mat="yellow", carry="pocket", tool="torque wrench"),
    Piece("LG-634", "Contact post", "e13", [B(-9, 9, 153, 181, -214, DECK)], "Brings power in from the valve block", "One screw from its top", "Stands on the bulkhead", cut=[V(0, 159, -215, -170, 3.2), Yr(0, -205, 170, 182, 4.2)], way=ways((0, 0, -120)), mat="ivory", made="plastic", ready="Sealed connector, 41 mm", carry="pocket"),
    Piece("H-06050", "Screw M6×50", "e13", screw(0, 159, -214, 6, 50), "Holds the contact post", "Threads in the bulkhead", "Its thread", way=ways((0, 0, -120)), mat="yellow", carry="pocket", tool="torque wrench"),
    Piece("LG-635", "Loom", "e13", LOOM,
          "Joins box, motor, both igniters and the contact post", "Five plugs", "Its plugs", way=(), mat="ochre", made="rubber", ready="Loom: soft cable with its plugs on, coiled to the size of a fist", carry="hand"),
    Piece("LG-638", "Cover post", "e14", [V(159, 0, -300, DECK, 14, 6), V(159, 0, DECK, -154, 8)], "Carries the head cover's bolts", "Threads into the bulkhead", "Its thread", cut=[V(159, 0, -301, -268, 8)], around=around(6), way=ways((0, 0, -160)), mat="steel", carry="hand"),
    Piece("OR-374", "Round seal Ø374", "e14", [T(-171, -167, 187.9, 184.6, m=56)], "Keeps dust out of the works", "Squeezed inside the head cover", "Lies in the bulkhead's groove", way=ways((0, 0, -180)), mat="rubber", made="rubber", carry="pocket"),
    Piece("LG-639", "Head cover", "e14", [*rev(OUT_CAN[:3], 0, 56), T(-310, -300, 200, m=56), T(-300, -165, 200, 188, m=56), B(-110, 110, 160, 214.9, -305, -165)], "Closes the works in", "Six bolts to its posts", "Rests on the bulkhead's edge",
          cut=[T(-300, -164, 188, m=56), T(-306, -299, 138, m=56)]+[g for i in range(6) for g in (V(159*cs(60*i)[0], 159*cs(60*i)[1], -330, -299, 8.3), V(159*cs(60*i)[0], 159*cs(60*i)[1], -330, -310, 12.3))]+[g for s in (1, -1) for g in (Yr(32*s, -260, 150, 216, 13.3), Yr(32*s, -260, 207, 216, 17.3))]+[Yr(0, -205, 150, 216, 9.2)]+[Yr(x, z, 174.9, 216, 6) for x in (88, -88) for z in (-285, -185)], way=ways((0, 0, -330)), carry="two-hand", mat="frame", made="cast titanium"),
    Piece("H-16040", "Bolt M16×40", "e14", screw(159, 0, -310, 16, 40), "Holds the head cover", "Threads in its post", "Its thread", around=around(6), way=ways((0, 0, -150)), mat="steel", carry="pocket", tool="torque wrench"),
    Piece("OR-026", "Round seal Ø26", "e15", [Yr(32, -260, 138, 141, 13.2, 20, 11.1)], "Seals the feed pipe in its valve", "Squeezed in the valve's mouth", "Rides on the feed pipe", at=(O, P(-64, 0, 0)), way=ways((0, 200, 0)), mat="rubber", made="rubber", carry="pocket"),
    Piece("LG-640", "Feed pipe", "e15", [Yr(32, -260, 133, 207, 13, 20, 9), Yr(32, -260, 207, 214.9, 17, 20, 9)], "Brings fuel or oxidiser through the cover to its valve", "Trapped under the valve block", "Tight in its seal", cut=[Yr(32, -260, 137.8, 141.2, 14, 20, 11), Yr(32, -260, 212.4, 216, 13.4, 20, 10.9)], at=(O, P(-64, 0, 0)), way=ways((0, 200, 0)), mat="copper", made="stainless steel", carry="pocket"),
    Piece("OR-026@block", "Round seal Ø26", "e15", [Yr(32, -260, 212.5, 215.5, 13.2, 20, 11.1)], "Seals the feed pipe against the valve block", "Squeezed under the valve block", "Lies in the pipe's end", at=(O, P(-64, 0, 0)), way=ways((0, 200, 0)), mat="rubber", made="rubber", carry="pocket"),
    Piece("LG-641", "Contact plug", "e15", [Yr(0, -205, 182, 226, 9), Yr(0, -205, 171, 182, 4)], "Joins the leg's igniter plug to the contact post", "Trapped under the valve block", "Tight in its hole", way=ways((0, 200, 0)), mat="ivory", made="plastic", ready="Sealed connector, 55 mm", carry="pocket"),
    Piece("LG-454", "Valve block", "e15", [B(-108, 108, 215.5, 235, -300, -170), B(-62, 62, 231, 267, -297, -175), B(-61, 61, 261, 275, -294, -230)]+[Yr(x, z, 260, 283, r+8, 24) for x, z, r in ((-32, -260, 17), (32, -260, 17), (0, -205, 12))], "Two hose ports and the igniter plug: where the leg's services join the engine", "Four bolts to the head cover", "Rests on the head cover's flat",
          cut=[Yr(x, z, 263, 286, r, 24) for x, z, r in ((-32, -260, 17), (32, -260, 17), (0, -205, 12))]+[Yr(x, -260, 215, 264, 9) for x in (32, -32)]+[Yr(0, -205, 215, 264, 9.2)]+[Yr(x, z, 213, 240, 7) for x in (88, -88) for z in (-285, -185)], way=ways((0, 200, 0)), carry="hand", mat="frame", made="machined aluminium"),
    Piece("W-12@block", "Washer M12", "e15", [Yr(88, -285, 235, 237.5, 12, 16, 6.2)], "Spreads the bolt's pull", "Under its bolt", "Lies on the block's foot", at=(O, P(-176, 0, 0), P(0, 0, 100), P(-176, 0, 100)), way=ways((0, 150, 0)), mat="steel", carry="pocket"),
    Piece("H-12040@block", "Bolt M12×40", "e15", [Yr(88, -285, 197.5, 237.5, 6, 10), Yr(88, -285, 237.5, 245, 10, 6)], "Holds the valve block", "Threads in the head cover", "Its thread", at=(O, P(-176, 0, 0), P(0, 0, 100), P(-176, 0, 100)), way=ways((0, 150, 0)), mat="yellow", carry="pocket", tool="torque wrench"),
]
# --- the bell, built on its own bench ----------------------------------------------------------------------------------------
LIN = thick(BELL_IN[:19], 5); liner, bore = hollow(LIN, BELL_IN[:19]); lip, lipbore = hollow(LIP, BELL_IN[18:])
WRAP = [(z, r) for z, r in thick(BELL_IN, 10) if 200 <= z <= 520]; WIN = [(z, r) for z, r in thick(BELL_IN, 5.2) if 200 <= z <= 520]; wrap, wrapbore = hollow(WRAP, WIN)
SIN = [(126, 193.2)]+thick([(z, r) for z, r in BELL_IN if 126 < z < 200], 5.2)+[(199.9, 190.2), (200, 195.2)]+thick([(z, r) for z, r in BELL_IN if 200 < z <= 520], 10.2)+[(520.1, 305.2)]+thick([(z, r) for z, r in BELL_IN if 520 < z <= 670], 5.2)
shell, shellbore = hollow(BELL_OUT, SIN)
def band(p, name, r, z): 
    return Piece(p, name, "b3", [T(z-25, z+25, r+29.5, r, m=60), *[B(*sorted(((r+20)*s, (r+64.5)*s)), 6, 16, z-25, z+25) for s in (1, -1)]], "Squeezes the two shells shut on the liner", "Two bolts, one from each side", "Hugs the bell", cut=[B(-450, 450, -450, 6, z-30, z+30), rod(P(r+46, 0, z), (0, 1, 0), .03, .007), rod(P(-r-46, 0, z), (0, 1, 0), .03, .00625)], around=around(2), way=ways((0, 300, 0)), mat="steel")
bell = [
    Piece("LG-642", "Bronze liner", "b1", liner+lip, "The fire's own wall: it spreads the heat along the whole bell", "Trapped between the two shells", "Hangs on the bench stand", cut=bore+lipbore, way=ways((0, 0, 300)), carry="two-hand", mat="ochre", made="bronze"),
    Piece("LG-643", "Heat blanket", "b1", wrap, "Keeps the liner's heat off the shells", "Trapped between liner and shell", "Two tapes round the liner", cut=wrapbore+[B(-400, .3, -400, 400, 100, 700)], around=around(2), way=ways((300, 0, 0)), mat="ivory", made="ceramic felt"),
    Piece("LG-644", "Bell shell", "b2", shell, "Half of the bell's outside; carries the load of the jet to the chamber", "Clamp at the neck, two collar bands", "Its seams butt against the other half's", cut=shellbore+[B(-400, .2, -400, 400, 100, 700)], around=around(2), way=ways((350, 0, 0)), carry="two-hand", mat="frame", made="titanium"),
    band("LG-455-A", "Front collar band half", 322.5, 560), band("LG-455-B", "Rear collar band half", 356.5, 640),
    Piece("W-12", "Washer M12", "b3", [Yr(368.5, 560, 16, 18.5, 12, 16, 6.2)], "Spreads the bolt's pull", "Under its bolt", "Lies on the band's ear", around=around(2), at=(O, P(34, 0, 80)), way=ways((0, 150, 0)), mat="steel", carry="pocket"),
    Piece("H-12030", "Bolt M12×30", "b3", [Yr(368.5, 560, -11.5, 18.5, 6, 10), Yr(368.5, 560, 18.5, 26, 10, 6)], "Draws the band tight", "Threads in the other half", "Its thread", around=around(2), at=(O, P(34, 0, 80)), way=ways((0, 150, 0)), mat="yellow", carry="pocket", tool="torque wrench"),
]
NUM, ROOM = (441, 645), [-.431, .431, -.431, .431, -.327, .701]
FITS = [("LG-622", "LG-621", "the rings spring open over the plug and into their grooves"), ("LG-626", "LG-625", "the hoop springs open over the bricks and into their groove"),
        ("LG-631", "LG-601", "the wire is stretched wide on its way over"), ("LG-631", "D-12025", "the wire is stretched wide on its way over")]
order = [("engine", ("e1", "e2", "e3")), ("throttle", None), ("engine", None)]
def joined():
    """The long hold's pages in the order they are built: three of the engine, the throttle works, the rest."""
    left = {k: list(v) for k, v in pages.items()}; out = []
    for k, ids in order:
        take = [p for p in left[k] if ids is None or p.id in ids]; out += take; left[k] = [p for p in left[k] if p not in take]
    out = [copy.copy(p) for p in out]
    for p in out:
        if p.waits: p.waits = [w for w in p.waits if w != "b3"]
    return out
SUB = kit.Sub("engine", "Calf engine", NUM, ROOM, joined(), throttle+engine, fits=FITS, view=(-60, 18), units=2, borne=["LG-607"], down={"head up": UP})      # LG-607 hangs in its guide by the yoke; the yoke comes after it
BELL = kit.Sub("bell", "Bell", NUM, ROOM, pages["bell"], bell, view=(-60, 18), units=2)
def place(pn): return next(p for p in throttle+engine+bell if p.pn == pn)

# --- what the kit doesn't know: the crank turning, and the finished bell going on -------------------------------------------
CRANK = ["LG-612", "B-20042", "LG-615", "H-08025@knob"]; CON = ["LG-610", "LG-614", "H-08025@rod"]; SLIDE = ["LG-607", "LG-608", "R-44", "LG-611", "R-12", "LG-618", "LG-621", "LG-622", "N-36", "LG-623", "H-24050", "LG-624"]
def pose(deg):
    """Moves for crank, connecting rod and everything that slides, with the crank turned deg from shut."""
    a = math.radians(deg); y = (0, 1, 0); L = SHAFT+THROW+207; px, pz = THROW*math.sin(a), SHAFT+THROW*math.cos(a); small = pz+math.sqrt(L*L-px*px); up = (0, 0, (small+207)/1000)
    lean = math.degrees(math.atan2(px, small-pz)); R, o = turned(P(0, 0, -207), y, -lean); return turned(P(0, 0, SHAFT), y, deg), (R, tuple(p+q for p, q in zip(o, up))), up
def turning():                                                 # the spring is drawn at its longest and squeezes; needles and yoke share a thread; the motor's socket turns with the crank
    bad, skip = [], {frozenset(f[:2]) for f in FITS}|{frozenset(p) for p in (("LG-618", "LG-608"), ("LG-620", "LG-621"), ("LG-620", "LG-623"), ("LG-612", "LG-630"))}; pieces = [p for p in SUB.pieces if p.pn != "LG-635"]
    for deg in range(0, OPEN+1, 15):
        c, r, s = pose(deg); put = []
        for p in pieces:
            for q in p.placed: put.append((q.moved(c if p.pn in CRANK else r if p.pn in CON else s) if p.pn in CRANK+CON+SLIDE else q, p.pn in CRANK+CON+SLIDE))
        for i, (a, m) in enumerate(put):
            for b, n in put[i+1:]:
                if not (m or n) or frozenset((a.key, b.key)) in skip or kit.ONLY and not {kit.short(a.key), kit.short(b.key)} & kit.ONLY: continue
                v = kit.meet(a, b, budget=300)
                if v: bad.append(f"crank at {deg}°: {a.key} cuts {v*1000:.0f} mm into {b.key}"); skip.add(frozenset((a.key, b.key)))
    return bad
def room():
    """Springs and rings: is there room to spring, and are the plug's rings in their bore, shut and open?"""
    bad = []; wall = place("LG-605").placed[0]; up = pose(OPEN)[2][2]
    for q in place("LG-622").placed:
        for o in (0, up):
            if not wall.lo[2] < q.lo[2]+o < q.hi[2]+o < wall.hi[2]: bad.append(f"room: plug ring at w {(q.lo[2]+o)*1000:.0f} is out of the inner wall")
    wire, body = place("LG-631"), place("LG-628"); thick = max(a.rod[3]-a.bore for a in wire.add) if hasattr(wire.add[0], "rod") else .003; floor = next(r/1e4 for r in range(3050, 3130) if body.placed[0].depth((0, r/1e4, -.0385)) < 0)
    if .3122-floor < thick: bad.append(f"room: belt wire {thick*1000:.1f} mm, {(.3122-floor)*1000:.1f} mm of groove under the belt")
    rod_, ring = place("LG-607").placed[0], place("R-44").placed[0]
    if rod_.depth((0, .0215, -.1938)) > 0 or ring.depth((0, .0215, -.1938)) <= 0 or rod_.depth((0, .0215, -.1960)) <= 0: bad.append("room: the yoke's spring ring sits in no groove")
    for i in range(18):                                          # the feed's way from both channels to every injector
        for u, v in ((222, 232), (249, 238)):
            for t in range(11):
                p = tuple(a+(b-a)*t/10 for a, b in zip(at(u, 20*i, -110.5), at(v, 20*i, -99.5)))
                if place("LG-604").placed[0].depth(p) > 0: bad.append(f"room: no way for the feed to injector {i+1}"); break
    pin, knob = place("D-06018").placed[0], place("LG-615").placed[0]
    for deg in (-8, OPEN+8):
        if not kit.meet(knob.moved(pose(deg)[0]), pin): bad.append(f"room: nothing stops the crank at {deg}°")
    ig = place("LG-632"); n = math.dist(IGN(150, -187), IGN(150, -82))
    if n > kit.FIST: bad.append(f"room: igniter {n*1000:.0f} mm long")
    return bad
def bell_on():
    bad, seen = [], set(); there = [q for p in SUB.pieces if p.page in ("e7", "e9", "e6", "e5", "e4", "e2") or p.pn in ("LG-601", "LG-645") for q in p.placed]; bells = [q for p in bell for q in p.placed]; clamps = [q for p in SUB.pieces if p.page == "e10" and p.pn != "LG-645" for q in p.placed]
    for up in (*(.3*(1-i/25) for i in range(25)), .009, .006, .003, 0):
        for a in bells:
            for b in there+(clamps if not up else []):
                if (a.key, b.key) not in seen and (v := kit.meet(a, b, (0, 0, up), 300)): seen.add((a.key, b.key)); bad.append(f"bell on its way in, {up*1000:.0f} mm out: {a.key} cuts {v*1000:.0f} mm into {b.key}")
    for a in clamps:                                            # the clamp halves and their bolts come in with the bell there
        for o in kit._steps([a.turn(w) for w in a.piece.way]):
            for b in bells:
                if (a.key, b.key) not in seen and (v := kit.meet(a, b, o, 250)): seen.add((a.key, b.key)); bad.append(f"{a.key} on its way in cuts {v*1000:.0f} mm into {b.key}")
    return bad
def outside():
    """The finished engine against the accepted outline: nothing may stand out of it. The ring is accepted, the ears and heads are its own exceptions."""
    f = lambda p, z: max([a[1]+(b[1]-a[1])*(z-a[0])/(b[0]-a[0]) for a, b in zip(p, p[1:]) if b[0] > a[0] and a[0] <= z <= b[0]], default=0); line = OUT_CAN+OUT_BULK+OUT_BODY+[(139.5, 290), (140.5, 290)]+BELL_OUT[2:]+LIP; bad = []; new = [p for p in SUB.pieces+bell if p.pn.startswith(("LG-6", "OR", "D-", "H-10", "H-08", "R-", "N-"))]
    for p in new:
        for q in p.placed:
            for g in q.faces():
                for v in g[0]:
                    z, r = v[2]*1000, math.hypot(v[0], v[1])*1000
                    lim = max(f(line, max(-320, min(700, z+d))) for d in (-.6, 0, .6)); lim = 318 if -65.1 <= z <= -34.9 else lim
                    if r > lim+.7 and not (p.pn in ("LG-639", "LG-601") and -305.1 <= z <= -149.9 and v[1] <= .21491 and abs(v[0]) <= .1101) and kit.short(p.pn) not in ("LG-641", "LG-640", "OR-026"): bad.append(f"{p.pn} stands {r-lim:.1f} mm out of the accepted outline at w {z:.0f}"); break
                else: continue
                break
    return sorted(set(bad))
def table():
    kit.table(SUB, os.path.join(kit.HERE, "engine.csv")); kit.table(BELL, os.path.join(kit.HERE, "bell.csv")); a, b = (open(os.path.join(kit.HERE, n), encoding="utf-8").read() for n in ("engine.csv", "bell.csv")); os.remove(os.path.join(kit.HERE, "bell.csv"))
    rows = a.splitlines(); i = next(n for n, r in enumerate(rows) if r.startswith("e10,")); rows[i:i] = b.splitlines()[1:]; open(os.path.join(kit.HERE, "engine.csv"), "w", encoding="utf-8").write("\n".join(rows)+"\n")
def totals():
    every = SUB.pieces+bell; own = {kit.short(p.pn) for p in every}; n = lambda ps: (sum(len(p.placed) for p in ps), len({kit.short(p.pn) for p in ps}))
    for name, ps, pg in (("throttle", throttle, pages["throttle"]), ("engine", engine, pages["engine"]), ("bell", bell, pages["bell"])): print(f"{name}: {n(ps)[0]} pieces, {n(ps)[1]} part numbers, {len(pg)} pages")
    print(f"one engine: {sum(len(p.placed) for p in every)} pieces, {len(own)} part numbers ({sum(k.startswith('LG-') for k in own)} of the leg's own), {sum(map(len, pages.values()))} pages, {kit.minutes(SUB)+kit.minutes(BELL):.0f} minutes, {kit.kilos(SUB)+kit.kilos(BELL):.0f} kg")
if __name__ == "__main__":
    bad = kit.check(SUB)+kit.check(BELL)+turning()+room()+bell_on()+outside(); print(*(f"  FAIL {b}" for b in bad if "crank at" in b or "bell on" in b or "outline" in b or "on its way in cuts" in b or b.startswith("room")), sep="\n")
    if not kit.ONLY: table(); totals(); print("ALL CLEAR" if not bad else f"{len(bad)} faults")
    if "draw" in sys.argv: import engine_pictures; engine_pictures.main()
    sys.exit(bool(bad))
