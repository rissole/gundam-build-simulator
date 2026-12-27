"""The booster engine's turbopump: a hot turbine at the bottom of one shaft, an inducer and two impellers at the top. See pump.md.

Booster axes, installed place: the shaft is the A axis, fuel end up. Built standing up on the bench (turbine down, everything drops over the shaft) as far as the
inlet elbow; then turned over once, and the hot end is closed. It goes into the engine that way up. Seen from the fuel end the rotor turns anticlockwise.
"""
import copy, math, os, sys, tempfile
import kit
from kit import Page, Piece, ball, bar, box, prism, rod, turned

UP, DN, O = (0, 0, 1), (0, 0, -1), (0, 0, 0)
cs = lambda a: (math.cos(math.radians(a)), math.sin(math.radians(a)))
def at(r, a, z): return (r*cs(a)[0], r*cs(a)[1], z)
def T(z0, z1, r, r0=0, m=32, r2=None): return rod((0, 0, z0), UP, z1-z0, r, r0, r2, m)      # round thing on the shaft line
def V(r, a, z0, z1, d, m=10): return rod(at(r, a, z0), UP, z1-z0, d, m=m)                    # upright hole or pin at an angle
def ringof(n, r, a0=0): return [at(r, a0+360*i/n, 0) for i in range(n)]
def screw(p, n, dia, d=DN): return [rod(p, d, n, dia/2, m=10), rod(p, tuple(-a for a in d), dia, dia*.8, m=12)]
def sector(r0, r1, a0, a1, z0, z1, n=8):
    """Part of a flat ring, from angle a0 to a1."""
    out = []
    for i in range(n):
        u, v = a0+(a1-a0)*i/n, a0+(a1-a0)*(i+1)/n; out.append(prism([at(r, a, 0)[:2] for r, a in ((r0, u), (r1, u), (r1, v), (r0, v))], "z", z0, z1))
    return out
def ups(d): return (0, 0, d)
def soft(shapes):
    """The same shapes drawn without edge lines, for curved walls made of short pieces."""
    for g in shapes: g.faces = [f if f[0] == "soft" else ("soft", f) for f in g.faces]
    return shapes

# --- the levels up the shaft (A) -----------------------------------------------------------------------------------
DISC, FLG, SH = (-.835, -.808), (-.808, -.798), -.764           # turbine disc, shaft flange, the shaft's shoulder
B1, B2, R = -.748, -.702, .031                                  # undersides of the two bearings, 16 high; their outside radius
DECK, IMP, STEP = -.660, -.656, .062                            # top of the middle frame; lower impeller; how much higher the upper one is
LIP = -.735                                                     # where the volute's pipe meets the outlet pipe
TOP1, TOP2 = -.575, -.548                                       # upper housing: its screw flange, its roof
FEET = (90, 210, 330)
NB, NV, NI = 20, 13, 7                                          # turbine blades, nozzle vanes, impeller vanes: no common factor, so no humming
LONG = ringof(8, .120, 22.5); SCR = ringof(8, .160)             # long screws through the pump end; screws of the hot scroll
# volute: a pipe that grows round the lower impeller and leaves along a tangent, straight for (+.18, +.18)
C, ZV, FL = .170, -.658, math.hypot(.18, .18); LV = math.sqrt(FL*FL-C*C); AV = 45-math.degrees(math.acos(C/FL)); D = (-cs(AV)[1], cs(AV)[0], 0)
def out(t, z=ZV): return (C*cs(AV)[0]+t*D[0], C*cs(AV)[1]+t*D[1], z)
def snail(c, r0, r1, a0, a1, z, n, less=0):
    """A pipe round the shaft whose radius grows from r0 to r1."""
    s = []
    for i in range(n):
        p, q = (at(c, a0+(a1-a0)*k/n, z) for k in (i, i+1)); u, v = (r0+(r1-r0)*k/n-less for k in (i, i+1)); L = math.dist(p, q)
        s += [rod(p, [b-a for a, b in zip(p, q)], L, u, r2=v, m=16)]+([ball(q, v, n=6)] if i < n-1 else [])
    return s
# hot scroll: the same the other way: the gas comes from (-.18, -.18) and its pipe shrinks as it goes round
CS, ZS = .118, -.873; LS = math.sqrt(FL*FL-CS*CS); AS = 225+math.degrees(math.acos(CS/FL)); HOT = at(CS, AS, ZS)
# Drill the tangent between the vertical gas inlet and the scroll. The
# round end overlaps the first bend so no partition remains on the seam.
INLET = [b-a for a,b in zip(HOT,(-.18,-.18,-.869))]
HOT_BORE = [ball(HOT,.0211,n=8), rod(HOT,INLET,math.hypot(LS,.004),.021,r2=.023,m=24)]

SPLINE = lambda e=0, z0=-.655, z1=-.560: [T(z0, z1, .0125+e, m=20)]+[bar(at(.0125, 60*i, z0), at(.0125, 60*i, z1), .005+2*e, .0045+2*e, up=at(1, 60*i, 0)) for i in range(6)]
def vane(z0, z1, pts, w):                                       # an upright curved wall through (radius, angle) points
    p = [at(r, a, (z0+z1)/2) for r, a in pts]; return [bar(a, b, w, z1-z0, up=UP) for a, b in zip(p, p[1:])]
def foot(a):
    c = cs(a); return [bar(at(.040, a, -.707), at(.236, a, -.707), .030, .024, up=UP), bar(at(.228, a, -.707), at(.320, a, -.617), .030, .020), bar(at(.300, a, -.610), at(.370, a, -.610), .080, .020, up=UP), bar(at(.040, a, -.735), at(.140, a, -.735), .012, .050, up=UP)]

pages = [
    Page("p1", "Turbine wheel", "slide in", "bench", "Slide all twenty blades into the turbine disc first.", "Twenty small blades stand round a disc; one spring ring locks them all."),
    Page("p2", "Shaft", "mallet and screws", "bench", "Screw the shaft to the turbine disc first.", "A shaft standing up on its wheel, like a spinning top. Everything else drops over it."),
    Page("p3", "Middle frame", "lower over the shaft", "bench", "Lower the middle frame over the shaft and screw it down first.", "A cage round the wheel, then a frame with three feet: this is what holds the pump in the engine."),
    Page("p4", "Bearings", "press in", "bench", "Press both bearings into the middle frame first.", "Two bearings far apart with spacers between them. A sensor looks in from the side at the notches on the inner spacer."),
    Page("p5", "Cold seal", "squeeze and screw", "bench", "Screw down the seal cover first.", "A ring of carbon pressed on a turning collar by a spring: fuel stays above, hot gas below."),
    Page("p6", "Impellers", "line up and slide", "bench", "Slide both impellers down the shaft first.", "Two equal wheels on the shaft's splines, a small screw-shaped one above. As the nut tightens, the whole shaft rises and the turbine lifts off the bench.", extra=8),
    Page("p7", "Spin it", "spin", "bench", "Spin the shaft by hand first.", "Flick the inducer: impellers and turbine turn together, top and bottom, and the sensor's lamp blinks. All of it still in the open.", kind="test", extra=12),
    Page("p8", "Volute", "lower and seat", "bench", "Lower the volute over the impellers first.", "The snail shape: a pipe that gets wider all the way round, to slow the fuel down and turn speed into pressure."),
    Page("p9", "Return ring", "close from both sides", "bench", "Close the return ring between the impellers first.", "Two halves go in from the sides, between the wheels: the vanes under them lead the fuel from one impeller to the next."),
    Page("p10", "Upper housing", "long screws", "bench", "Screw down the upper housing first.", "The upper impeller goes out of sight. Eight long screws hold three layers at once."),
    Page("p11", "Inlet elbow", "quarter turn", "bench", "Turn the inlet elbow until the pipe is over the front foot first.", "It drops in pointing sideways and swings a quarter turn to the front, under the collar. Its pipe is the handle.", extra=4),
    Page("p12", "Nozzle ring", "turn over", "bench", "Turn the pump over and lay in the nozzle ring first.", "On its elbow now, turbine up. Thirteen slanted vanes sit right over the blades; try the wheel once more through them.", extra=15),
    Page("p13", "Hot scroll", "screws", "bench", "Screw the hot scroll to the exhaust ring first.", "The second snail, this time shrinking: it feeds the hot gas evenly all round the nozzles."),
    Page("p14", "Outlet pipe", "clamp", "bench", "Clamp the outlet pipe to the volute first.", "Two round pipes, one square and one three-cornered flange side by side: fuel out, hot gas in. Finished.", extra=6),
]

pieces = [
    # p1: turbine wheel
    Piece("BP-101", "Turbine disc", "p1", [T(-.833, -.811, .0928, .080, 40), T(-.833, -.829, .105, .090, 40), T(-.827, -.816, .082, .040, 40), T(*DISC, .045)]+[s for i in range(NB) for s in sector(.0915, .105, 360*i/NB+4.3, 360*i/NB+13.7, -.829, -.811, 1)], "Carries the blades and turns the shaft", "Three pins and six screws to the shaft's flange", "Lies on the bench on its hub", way=[ups(.15)],
          cut=[T(-.829, -.80, .018)]+[bar(at(.0925, 360*i/NB, -.8175), at(.108, 360*i/NB, -.8175), .0146, .0235, up=UP) for i in range(NB)]+[T(-.814, -.80, .1002, .0918, 40)]+[V(.031, 40*i, -.820, -.80, .004 if i % 3 == 0 else .003) for i in range(9)],
          carry="two-hand", mat="dark", made="nickel alloy steel"),
    Piece("BP-102", "Turbine blade", "p1", [box(.0932, .1055, -.007, .007, -.829, -.8145),
          bar((.122, -.010, -.831), (.122, .004, -.8215), .034, .004, up=(0, 1, 1)), bar((.122, .004, -.8225), (.122, -.010, -.813), .034, .004, up=(0, -1, 1))], "Catches the hot gas and is pushed round by it", "Its square root slides down into a slot in the disc", "Its slot",
          way=[ups(.10)], around=(NB, O, UP), mat="copper", made="nickel alloy steel", carry="pocket"),
    Piece("BP-103", "Blade ring", "p1", [T(-.8140, -.8112, .0998, .0922, 40)], "Stops every blade sliding back out", "Snaps into one groove across the disc and all twenty roots", "Its own spring", way=[ups(.10)], mat="steel", made="spring steel"),
    # p2: shaft
    Piece("BP-104", "Shaft", "p2", [T(-.827, *FLG[:1], .0178), T(*FLG, .042), T(FLG[1], SH, .0175), T(SH, -.655, .015), *SPLINE(), T(-.560, -.516, .011), T(-.516, -.498, .010)], "Takes the turbine's turning up to the impellers", "Its flange pinned and screwed to the disc", "Its spigot in the disc",
          cut=[V(.031, 40*i, -.82, -.79, .004 if i % 3 == 0 else .003) for i in range(9)]+[box(.008, .02, -.002, .002, -.552, -.528)], way=[ups(.20)], carry="two-hand", mat="steel", made="hardened steel"),
    Piece("D-08020@shaft", "Dowel 8×20", "p2", [V(.031, 0, -.818, -.798, .004)], "Carries the turning, so the screws only hold", "Tapped in through flange and disc", "Tight in its hole", way=[ups(.12)], around=(3, O, UP), mat="brass", made="hardened steel", carry="pocket", tool="mallet"),
    Piece("H-06016@shaft", "Screw M6×16", "p2", screw(at(.031, 40, -.798), .016, .006), "Holds the shaft on the disc", "Threads in the disc", "Its thread", way=[ups(.12)], at=(O, tuple(b-a for a, b in zip(at(.031, 40, 0), at(.031, 80, 0)))), around=(3, O, UP), mat="yellow", carry="pocket", tool="torque wrench"),
    # p3: middle frame
    Piece("BP-106", "Exhaust ring", "p3", [T(-.845, -.829, .172, .1425, 48), T(-.830, -.808, .152, .1425, 48), T(-.781, -.771, .168, .135, 48)]+[bar(at(.143, 20+40*i, -.795), at(.166, 20+40*i+9, -.795), .006, .030, up=UP) for i in range(9)], "Fits close round the blade tips and lets the spent gas out into the air stream",
          "Six screws and two pins to the middle frame", "Stands on the bench round the wheel", cut=[T(-.775, -.77, .1428, .13, 48), T(-.846, -.840, .1482, .14, 48)]+[V(.150, 60*i, -.79, -.77, .004) for i in range(6)]+[V(.150, a, -.783, -.77, .004) for a in (30, 150)]+[V(.160, 45*i, -.85, -.829, .004) for i in range(8)]+[V(.1475, 10, -.85, -.829, .004)],
          way=[ups(.40)], carry="two-hand", mat="dark", made="stainless steel"),
    Piece("BP-107", "Heat shield", "p3", [T(-.775, -.771, .142, .026, 40)], "Keeps the turbine's heat away from the bearings", "Trapped between exhaust ring and middle frame", "Lies in a step of the exhaust ring", way=[ups(.40)], mat="brass", made="stainless sheet steel"),
    Piece("BP-105", "Hot seal sleeve", "p3", [T(SH, B1, .0205, .015)]+[T(SH+.0015+.005*i, SH+.0035+.005*i, .0235, .0195) for i in range(3)], "Three thin fins that make the gas's way out as hard as can be", "Clamped with the whole stack against the shaft's shoulder", "Sits on the shoulder", way=[ups(.30)], mat="steel", carry="pocket", made="stainless steel"),
    Piece("BP-108", "Middle frame", "p3", [T(-.771, -.757, .168, .026, 48), T(-.757, -.700, .045, .030, 32), rod((0, 0, -.700), UP, .023, .045, r2=.080, m=32), T(-.678, DECK, .135, .034, 48), rod(at(.040, 150, -.720), at(1, 150, 0), .008, .0135)]+[s for a in FEET for s in foot(a)],
          "Holds the bearings, divides hot from cold, and carries the pump on three feet", "Its feet screw to the thrust frame's brackets; everything else bolts to it", "Stands on the exhaust ring",
          cut=[T(-.773, -.768, .026), T(-.768, B1, .0302), T(B1, -.684, R+.0001), T(-.6864, -.6843, .0342), T(-.6843, -.65, .0362), T(-.6695, -.65, .0563), T(-.6625, -.65, .1097, .1057, 48), rod(at(.02, 150, -.720), at(1, 150, 0), .04, .0083)]+[V(.340, a, -.63, -.59, .0065) for a in FEET]+
          [V(.150, 60*i, -.78, -.75, .004) for i in range(6)]+[V(.150, a, -.78, -.75, .004) for a in (30, 150)]+[V(.120, 22.5+45*i, -.68, -.65, .004) for i in range(8)]+[V(.120, a, -.671, -.65, .004) for a in (0, 180)]+[V(.0475, 45+90*i, -.684, -.65, .003) for i in range(4)],
          way=[ups(.40)], carry="two-hand", made="cast titanium"),
    Piece("D-08020@frame", "Dowel 8×20", "p3", [V(.150, 30, -.777, -.757, .004)], "Sets the frame true round the blades", "Tapped in through frame and exhaust ring", "Tight in its hole", way=[ups(.05)], around=(2, O, UP, 120), mat="brass", made="hardened steel", carry="pocket", tool="mallet"),
    Piece("H-08025@frame", "Screw M8×25", "p3", screw(at(.150, 0, -.757), .025, .008), "Holds the exhaust ring under the frame", "Threads in the exhaust ring", "Its thread", way=[ups(.035)], around=(6, O, UP), mat="yellow", carry="pocket", tool="torque wrench"),
    # p4: bearings
    Piece("BP-109", "Hot seal ring", "p4", [T(-.768, B1, .030, .0242)], "The sleeve's fins run almost touching inside it", "Pressed in the bottom of the bore", "Tight in its bore", way=[ups(.40)], mat="dark", made="carbon plastic", carry="pocket"),
    Piece("B-30062", "Bearing 30×62", "p4", [T(B1, B1+.016, R, .015)], "Lets the shaft turn", "Pressed on the shaft and in the frame", "Tight in its bore", way=[ups(.40)], mat="steel", made="bearing steel", ready="Sealed ball bearing, 62 mm", carry="pocket"),
    # Leave a 2 mm web under both speed marks. A notch tangent to the
    # shaft bore pinches the wall to zero along the middle of the cut.
    Piece("BP-110", "Inner spacer", "p4", [T(B1+.016, B2, .019, .015)], "Keeps the bearings apart; its notches tell the sensor how fast the shaft turns", "Clamped between the bearings' inner rings", "Sits on the lower bearing", way=[ups(.40)], cut=[bar(at(.0185, a, -.728), at(.0185, a, -.712), .006, .003, up=at(1, a, 0)) for a in (0, 180)], mat="brass", made="brass", carry="pocket"),
    Piece("BP-111", "Outer spacer", "p4", [T(B1+.016, -.708, R-.0004, .026)], "Keeps the outer rings apart, with a window for the sensor", "Trapped in the bore", "Sits on the lower bearing", cut=[rod(at(.02, a, -.720), at(1, a, 0), .02, .0085) for a in (150, 330)], way=[ups(.40)], mat="frame", made="aluminium", carry="pocket"),
    Piece("BP-112", "Wave spring", "p4", [T(-.708, B2, .029, .0265)], "Keeps the bearings lightly loaded so they never rattle", "Trapped under the upper bearing", "Lies on the spacer", way=[ups(.40)], mat="yellow", made="spring steel", carry="pocket"),
    Piece("B-30062@upper", "Bearing 30×62", "p4", [T(B2, B2+.016, R, .015)], "Lets the shaft turn", "Pressed on the shaft and in the frame", "Tight in its bore", way=[ups(.40)], mat="steel", made="bearing steel", ready="Sealed ball bearing, 62 mm", carry="pocket"),
    Piece("R-62", "Spring ring Ø62", "p4", [T(-.6859, -.6845, .0338, .0285)], "Keeps the bearings in the frame", "Snaps into the bore's groove", "Its own spring", way=[ups(.40)], mat="steel", made="spring steel", carry="pocket"),
    Piece("BP-113", "Speed sensor", "p4", [rod(at(.0212, 150, -.720), at(1, 150, 0), .029, .008), rod(at(.0485, 150, -.720), at(1, 150, 0), .022, .0125), rod(at(.0705, 150, -.720), at(1, 150, 0), .010, .008), bar(at(.050, 150, -.7385), at(.050, 150, -.7015), .010, .003, up=at(1, 150, 0))], "Counts turns, and blinks once each time a notch goes by", "Quarter turn in the frame", "Its nose in the hole",
          way=[at(.12, 150, 0)], mat="green", made="steel and plastic", ready="Sealed electronic sensor, 60 mm", carry="pocket"),
    # p5: cold seal
    Piece("BP-114", "Seal collar", "p5", [T(B2+.016, -.684, .019, .015), T(-.684, -.679, .0278, .015), T(-.679, IMP, .0190, .015)], "Turns with the shaft; its polished face is one half of the seal", "Clamped with the whole stack", "Sits on the upper bearing", way=[ups(.40)], mat="steel", made="hardened steel", carry="pocket"),
    Piece("BP-115", "Carbon ring", "p5", [T(-.679, -.671, .029, .0197)], "Stands still and rubs on the collar: the other half of the seal", "Pressed on the collar by the wave spring", "Lies on the collar", way=[ups(.40)], mat="rubber", made="carbon plastic", carry="pocket"),
    Piece("BP-132", "Seal spring", "p5", [T(-.671, -.665, .0285, .0215, r2=.0235)], "Keeps the carbon ring pressed on the collar as it wears", "Squeezed under the seal cover", "Lies on the carbon ring", way=[ups(.40)], mat="yellow", made="spring steel", carry="pocket"),
    Piece("OR-072", "Round seal Ø72", "p5", [T(-.6843, -.6815, .036, .033)], "Stops fuel going round the outside of the seal", "Squeezed under the seal cover", "Lies in the frame's pocket", way=[ups(.40)], mat="rubber", made="rubber", carry="pocket"),
    Piece("BP-116", "Seal cover", "p5", [T(-.6815, -.668, .036, .0297), T(-.669, DECK, .056, .0205)], "Holds the carbon ring and its spring down", "Four screws, heads sunk", "The spring pushes back: hold it down for the first screw", cut=[T(-.70, -.665, .0296)]+[V(.0475, 45+90*i, -.70, -.65, .003) for i in range(4)]+[V(.0475, 45+90*i, -.6662, -.65, .0052, 12) for i in range(4)],
          way=[ups(.40)], mat="cockpit", made="stainless steel"),
    Piece("H-06016@seal", "Screw M6×16", "p5", screw(at(.0475, 45, -.6662), .016, .006), "Holds the seal cover", "Threads in the middle frame", "Its thread", way=[ups(.30)], around=(4, O, UP), mat="yellow", carry="pocket", tool="torque wrench"),
    # p6: impellers
    Piece("BP-117", "Impeller", "p6", [T(IMP, IMP+.006, .095, .013, 40), T(IMP+.006, IMP+.018, .034, .013, r2=.026), T(IMP+.018, IMP+.034, .024, .013)]+
          [s for i in range(NI) for s in vane(IMP+.005, IMP+.028, [(.024, 360/NI*i), (.045, 360/NI*i-14), (.069, 360/NI*i-34), (.094, 360/NI*i-60)], .004)], "Throws the fuel outward and so pumps it", "Slides on the shaft's splines, clamped by the locknut", "Its splines",
          cut=SPLINE(.0004, -.70, -.50), way=[ups(.30)], at=(O, ups(STEP)), mat="steel", made="titanium"),
    # The six spline corners reach 14.96 mm. A 15.2 mm bore stays clear
    # even at the 15.07 mm flats of the 24-sided game mesh.
    Piece("BP-118", "Impeller spacer", "p6", [T(IMP+.034, IMP+STEP, .022, .0152)], "Sets the gap between the two impellers", "Clamped between them", "Sits on the lower impeller", way=[ups(.30)], mat="brass", made="bronze", carry="pocket"),
    Piece("BP-119", "Inducer key", "p6", [box(.0082, .0132, -.0019, .0019, -.551, -.529)], "Makes inducer and shaft turn as one", "Pressed in the shaft's slot", "Tight in its slot", way=[(.02, 0, .10), (.02, 0, 0)], mat="brass", made="steel", carry="pocket"),
    Piece("BP-120", "Inducer", "p6", [T(-.560, -.516, .020, .011, r2=.0145)]+soft([bar(at(.0135, a, z), at(.0415, a, z), .0085, .003, up=(.45*cs(a)[1], -.45*cs(a)[0], 1)) for k in range(3) for i in range(15) for a, z in [(120*k+10*i, -.5555+.0025*i)]]),
          "Screws itself into the fuel and pushes it into the first impeller, so no bubbles form", "Key on the shaft, clamped by the locknut", "Its key", cut=[box(0, .0136, -.0021, .0021, -.57, -.50)], way=[ups(.20)], mat="steel", made="titanium"),
    Piece("BP-121", "Tab washer", "p6", [T(-.516, -.514, .0165, .010), box(.0145, .0175, -.003, .003, -.514, -.507)], "One tab bends up against the locknut so that can't turn back", "Bent up after tightening", "Sits on the inducer", way=[ups(.15)], mat="steel", carry="pocket", made="soft steel"),
    Piece("BP-122", "Locknut", "p6", [rod((0, 0, -.514), UP, .014, .0162, .010, m=6)], "Pulls the whole stack tight and lifts the shaft into its bearings", "Thread M20 on the shaft's end", "Its thread", cut=[box(.0135, .02, -.0035, .0035, -.515, -.50)], way=[ups(.15)], mat="yellow", carry="pocket", tool="torque wrench"),
    # p8: volute
    Piece("OR-218", "Round seal Ø218", "p8", [T(-.6625, DECK, .1093, .1061, 48)], "Keeps the pressure in", "Squeezed between the layers", "Lies in its groove", way=[ups(.30)], mat="rubber", made="rubber"),
    Piece("D-08020@volute", "Dowel 8×20", "p8", [V(.120, 0, -.670, -.650, .004)], "Sets the volute true round the impeller", "Tapped into the middle frame", "Tight in its hole", way=[ups(.20)], around=(2, O, UP), mat="brass", made="hardened steel", carry="pocket", tool="mallet"),
    Piece("BP-123", "Volute", "p8", [T(DECK, -.622, .135, .100, 48), T(-.6595, -.634, .160, .130, 48), *soft(snail(C, .014, .034, 12, 360+AV, ZV, 22)), rod(out(0), D, LV, .034, m=24), ball((.18, .18, ZV), .036), rod((.18, .18, LIP), UP, ZV-LIP, .036, .030, m=24), rod((.18, .18, LIP), UP, .006, .040, .030, m=24)], "Gathers the fuel from the impeller and turns its speed into pressure", "Eight long screws to the middle frame",
          "Two pins", cut=[*snail(C, .014, .034, 12, 360+AV, ZV, 22, .005), rod(out(-.004), D, LV, .029), ball((.18, .18, ZV), .030), rod((.18, .18, LIP-.01), UP, .09, .030), rod((.18, .18, LIP-.01), UP, .0115, .0362)]+[bar(at(.09, 45*i, -.642), at(.165, 45*i, -.642), .045, .016, up=UP) for i in range(8)]+[V(.120, 22.5+45*i, -.67, -.6, .0045) for i in range(8)]+[V(.120, a, -.67, -.6, .0041) for a in (0, 180)]+[T(-.6245, -.62, .1097, .1057, 48)],
          way=[ups(.30)], carry="two-hand", mat="cockpit", made="cast aluminium"),
    # p9: return ring
    Piece("OR-218@return", "Round seal Ø218", "p9", [T(-.6245, -.622, .1093, .1061, 48)], "Keeps the pressure in", "Squeezed between the layers", "Lies in the volute's groove", way=[ups(.30)], mat="rubber", made="rubber"),
    Piece("BP-124", "Return ring half", "p9", soft(sector(.045, .135, -135, 45, -.6218, -.616, 12)+sector(.105, .135, -135, 45, -.616, -.597, 12)+sector(.0265, .098, -135, 45, -.602, -.597, 12))+[s for i in range(5) for s in vane(-.616, -.602, [(.050, -111+36*i), (.072, -121+36*i), (.096, -129+36*i)], .004)],
          "Leads the fuel from the upper impeller back in to the middle of the lower one", "Clamped between volute and upper housing by the long screws", "Lies on the volute; a pin holds each half", cut=[V(.120, 22.5+45*i, -.63, -.59, .0045) for i in range(8)]+[V(.120, a, -.63, -.59, .0041) for a in (0, 180)]+[T(-.5995, -.59, .1097, .1057, 48)],
          around=(2, O, UP), way=[at(.115, -45, .15), at(.115, -45, 0)], mat="brass", made="cast bronze"),
    Piece("D-08020@return", "Dowel 8×20", "p9", [V(.120, 0, -.633, -.613, .004)], "Holds one half where it belongs", "Tapped through into the volute", "Tight in its hole", way=[ups(.20)], around=(2, O, UP), mat="brass", made="hardened steel", carry="pocket", tool="mallet"),
    # p10: upper housing
    Piece("OR-218@first", "Round seal Ø218", "p10", [T(-.5995, -.597, .1093, .1061, 48)], "Keeps the pressure in", "Squeezed between the layers", "Lies in the return ring's groove", way=[ups(.30)], mat="rubber", made="rubber"),
    Piece("BP-125", "Upper housing", "p10", [T(-.597, TOP1, .135, .104, 48), T(TOP1, -.556, .1125, .0445, 48), T(-.556, TOP2, .1125, .0445, 48, r2=.088), T(TOP2, -.531, .066, .0597, 40)]+[s for a, b in ((-57, 47), (133, 237)) for s in sector(.0515, .064, a, b, -.5385, -.531, 6)], "Closes over the upper impeller; its collar takes the inlet elbow", "Eight long screws, through return ring and volute into the frame",
          "Its weight, on the return ring", cut=[T(-.60, -.562, .104), T(-.5505, -.547, .0493, .0452, 40), V(.0562, 0, -.56, -.52, .003)]+[V(.120, 22.5+45*i, -.60, -.57, .0045) for i in range(8)], way=[ups(.30)], carry="two-hand", mat="cockpit", made="cast aluminium"),
    Piece("H-08100", "Screw M8×100", "p10", screw(at(.120, 22.5, TOP1), .100, .008), "Clamps three layers to the middle frame at once", "Threads in the middle frame", "Its thread", way=[ups(.15)], around=(8, O, UP), mat="yellow", carry="pocket", tool="torque wrench"),
    # p11: inlet elbow
    Piece("OR-098", "Round seal Ø98", "p11", [T(-.5505, TOP2, .049, .0455, 40)], "Seals the elbow's foot", "Squeezed under the elbow", "Lies in its groove", way=[ups(.20)], mat="rubber", made="rubber", carry="pocket"),
    Piece("BP-126", "Inlet elbow", "p11", [T(TOP2, -.485, .0505, .0448, 40), T(-.485, -.445, .0505, r2=.032, m=40), rod((0, 0, -.485), (0, 1, 0), .18, .040, m=28), ball((0, .18, -.485), .040), rod((0, .18, -.485), UP, .045, .040, .033, m=28), box(-.080, .080, -.056, -.046, -.527, -.440)]+
          [s for a, w in ((0, 30), (180, 40)) for s in sector(.050, .0585, a-w, a+w, -.5455, -.5395, 6)], "Turns the fuel from the tank's pipe down into the inducer; the pump stands on its rib when turned over", "Two lugs under the upper housing's collar, one wider so it only goes in one way: a quarter turn, then one screw",
          "Its lugs, once turned", cut=[T(-.56, -.475, .0448), T(-.475, -.449, .0448, r2=.028), rod((0, 0, -.485), (0, 1, 0), .18, .033), ball((0, .18, -.485), .033), rod((0, .18, -.485), UP, .06, .033), V(.0562, 0, -.56, -.52, .003), T(-.545, -.54, .01)], way=(), apart=ups(.3), carry="two-hand", mat="cockpit", made="cast aluminium"),
    Piece("H-06016@elbow", "Screw M6×16", "p11", screw(at(.0562, 0, -.531), .016, .006), "Stops the elbow turning back", "Threads in the upper housing", "Its thread", way=[ups(.10)], mat="yellow", carry="pocket", tool="torque wrench"),
    # p12: nozzle ring (pump upside down: it goes in from below, which is now above)
    Piece("BP-127", "Nozzle ring", "p12", [T(-.852, -.840, .147, .138, 48), T(-.853, -.839, .107, .097, 40), T(-.848, -.843, .098)]+[bar(at(.122, 360/NV*i-3.5, -.8518), at(.122, 360/NV*i+3.5, -.8402), .034, .004, up=at(1, 360/NV*i+90, 0)) for i in range(NV)], "Turns the gas so it hits the blades square on", "Trapped between exhaust ring and hot scroll", "Lies in a step of the exhaust ring; a pin stops it turning",
          cut=[V(.1475, 10, -.86, -.83, .0042)], way=[ups(-.25)], mat="brass", made="nickel alloy steel"),
    Piece("D-08020@nozzle", "Dowel 8×20", "p12", [V(.1475, 10, -.853, -.833, .004)], "Stops the nozzle ring turning", "Tapped into the exhaust ring", "Tight in its hole", way=[ups(-.20)], mat="brass", made="hardened steel", carry="pocket", tool="mallet"),
    Piece("BP-128", "Copper ring", "p12", [T(-.854, -.852, .1465, .1385, 48)], "Seals against hot gas, where rubber would burn", "Crushed under the hot scroll", "Lies on the nozzle ring", cut=[V(.1475, 10, -.86, -.83, .0042)], way=[ups(-.20)], mat="copper", made="soft copper"),
    # p13: hot scroll
    Piece("BP-129", "Hot scroll", "p13", [T(-.857, -.845, .172, .138, 48), T(-.861, -.853, .100, m=40), *soft(snail(CS, .010, .025, AS+330, AS, ZS, 20)), rod(HOT, [b-a for a, b in zip(HOT, (-.18, -.18, -.869))], LS, .025, r2=.031, m=20), rod((-.18, -.18, -.900), UP, .040, .036, .030, m=24), rod((-.18, -.18, -.868), UP, .030, .036, m=24), ball((-.18, -.18, -.838), .036, half=UP),
          rod((-.18, -.18, -.900), UP, .014, .048, .030, m=24)]+[rod((-.18+.055*cs(a)[0], -.18+.055*cs(a)[1], -.900), UP, .014, .013, m=14) for a in (90, 210, 330)], "Spreads the hot gas evenly round the nozzles", "Eight screws to the exhaust ring", "Its rim over the nozzle ring",
          cut=[T(-.854, -.84, .1485), T(-.845, -.835, .1735, .148), T(-.873, -.84, .137, .1072), *snail(CS, .010, .025, AS+330, AS, ZS, 20, .004), *HOT_BORE, rod((-.18, -.18, -.91), UP, .06, .030)]+[rod((-.18+.055*cs(a)[0], -.18+.055*cs(a)[1], -.910), UP, .03, .0053, m=10) for a in (90, 210, 330)]+[V(.160, 45*i, -.86, -.84, .0045) for i in range(8)]+[V(.1475, 10, -.86, -.84, .0045)],
          way=[ups(-.30)], carry="two-hand", mat="copper", made="nickel alloy steel"),
    Piece("H-08025@scroll", "Screw M8×25", "p13", screw(at(.160, 0, -.857), .025, .008, UP), "Holds the hot scroll and crushes the copper ring", "Threads in the exhaust ring", "Its thread", way=[ups(-.15)], around=(8, O, UP), mat="yellow", carry="pocket", tool="torque wrench"),
    # p14: outlet pipe (its centre line is P .18, Q .18)
    Piece("OR-072@pipe", "Round seal Ø72", "p14", [T(LIP-.0015, LIP+.0015, .036, .033)], "Keeps the high-pressure fuel in", "Squeezed between the two lips", "Lies in the lip's groove", way=[ups(-.15)], at=[(.18, .18, 0)], mat="rubber", made="rubber", carry="pocket"),
    Piece("BP-130", "Outlet pipe", "p14", [T(-.900, LIP, .036, .030, 24), T(LIP-.006, LIP, .040, .030, 24), T(-.900, -.884, .046, .030, 24)]+[box(*b, -.900, -.884) for b in ((-.054, .054, .030, .054), (-.054, .054, -.054, -.030), (-.054, -.030, -.030, .030), (.030, .054, -.030, .030))], "Leads the high-pressure fuel down past the turbine to the main valve", "Clamped to the volute, lip to lip",
          "Stands on the volute's lip", cut=[T(LIP-.0015, LIP+.01, .0362)]+[V(.055, a, -.91, -.88, .0053) for a in (45, 135, 225, 315)], way=[ups(-.25)], at=[(.18, .18, 0)], carry="two-hand", mat="steel", made="stainless steel"),
    Piece("BP-131", "Pipe clamp half", "p14", sector(.0368, .0475, -135, 45, LIP-.009, LIP+.009)+[bar(tuple(u+v for u, v in zip(at(.054, a, LIP), at(.0015, -45, 0))), tuple(u+v for u, v in zip(at(.054, a, LIP), at(.013, -45, 0))), .019, .018, up=UP) for a in (-135, 45)], "Pulls the two lips together", "Two screws, one from each side", "Its groove on the lips",
          cut=[T(LIP-.0063, LIP+.0063, .0403)]+[rod(tuple(u+v for u, v in zip(at(.054, a, LIP), at(-.01, -45, 0))), at(1, -45, 0), .04, .0042) for a in (-135, 45)], way=[at(.10, -45, 0)], around=(2, (.18, .18, 0), UP), at=[(.18, .18, 0)], made="stainless steel"),
    Piece("H-08025@clamp", "Screw M8×25", "p14", screw(tuple(u+v for u, v in zip(at(.054, 45, LIP), at(.013, -45, 0))), .025, .008, at(-1, -45, 0)), "Closes the pipe clamp", "Threads in the other half", "Its thread", way=[at(.08, -45, 0)], around=(2, (.18, .18, 0), UP), at=[(.18, .18, 0)], mat="yellow", carry="pocket", tool="torque wrench"),
]
ROTOR = ["BP-101", "BP-102", "BP-103", "BP-104", "D-08020@shaft", "H-06016@shaft", "BP-105", "BP-110", "BP-114", "BP-117", "BP-118", "BP-119", "BP-120", "BP-121", "BP-122"]
LATER = [p.pn for p in pieces if p.page in ("p12", "p13", "p14")]+["H-06016@elbow"]
def swing(t): return turned(O, UP, -90, ups(.06*(1-2*t))) if t < .5 else turned(O, UP, -90*(2-2*t))
fits = [(a, b, "set down before the second one comes; checked in its true order by in_turn()") for a, b in (("BP-118", "BP-117"),)]
def in_turn():
    """The kit sets both impellers down at once. This runs that stack in the order the player does."""
    P = {p.pn: p.placed for p in pieces}; bad = []
    for stack in ([P["BP-104"][0], P["BP-117"][0], P["BP-118"][0], P["BP-117"][1]],):
        for i, q in enumerate(stack):
            for o in [*kit._steps(q.piece.way), O]:
                bad += [f"{q.key} cuts into {b.key} at {o}" for b in stack[:i] if kit.meet(q, b, o)]
    print("Impellers in their true order:", *(bad or ["clear."])); return bad
# the engine round it: the barrel, and a bracket of 40 mm above each foot. The pump goes up into it from below.
AROUND = [rod((0, 0, -.93), UP, .57, .440, .400, m=48)]+[bar(at(.300, a, -.580), at(.398, a, -.580), .080, .040, up=UP) for a in FEET]
SUB = kit.Sub("pump", "Turbopump", (101, 149), (-.38, .38, -.38, .38, -.90, -.44), pages, pieces, fits=fits, fixed=AROUND, mount=[ups(-.50)],
              moves=[("spin the shaft", ROTOR, lambda t: turned(O, UP, 54*t)), ("drop in the inlet elbow and turn it home", ["BP-126"], swing, LATER)], view=(35, 20), units=2)

# --- pictures ------------------------------------------------------------------------------------------------------
LINE = [["H-06016@elbow"], ["BP-126"], ["OR-098"], ["H-08100"], ["BP-125"], ["OR-218@first"], ["BP-122"], ["BP-121"], ["BP-120"], ["BP-119"], ["BP-117", 1], ["D-08020@return"], ["BP-124"], ["OR-218@return"], ["BP-118"], ["BP-117", 0], ["BP-123"], ["D-08020@volute"], ["OR-218"],
        ["H-06016@seal"], ["BP-116"], ["BP-132"], ["BP-115"], ["OR-072"], ["BP-114"], ["R-62"], ["B-30062@upper"], ["BP-112"], ["BP-111"], ["BP-110"], ["B-30062"], ["BP-109"], ["H-08025@frame", "D-08020@frame"], ["BP-108"], ["BP-107"], ["BP-106"], ["BP-105"],
        ["H-06016@shaft", "D-08020@shaft"], ["BP-104"], ["BP-103"], ["BP-102"], ["BP-101"], ["D-08020@nozzle"], ["BP-127"], ["BP-128"], ["BP-129"], ["H-08025@scroll"]]      # top to bottom
def place(pn): return next(p for p in pieces if p.pn == pn)
def picture_sub(title, moves):
    """A copy for a picture: (part number, which places or None, offset) for each entry."""
    ps = []
    for pn, which, o in moves:
        q = copy.copy(place(pn)); q.placed = [copy.copy(z) for z in (q.placed if which is None else [q.placed[i] for i in which])]; q.apart = o; ps.append(q)
        for z in q.placed: z.piece = q
    return kit.Sub("pump", title, SUB.numbers, SUB.room, pages, ps, view=SUB.view)
def laid_out(el, gap=.010):
    s, c = math.sin(math.radians(el)), math.cos(math.radians(el)); out, level, last, base = [], 0, 0, {}
    for e in LINE:
        pns = [x for x in e if isinstance(x, str)]; which = next(([x] for x in e if isinstance(x, int)), None); P = [z for pn in pns for z in (place(pn).placed if which is None else [place(pn).placed[i] for i in which])]
        lo, hi = min(z.lo[2] for z in P), max(z.hi[2] for z in P); r = max(max(abs(v) for v in z.lo[:2]+z.hi[:2]) for z in P)*(.75 if pns[0] == "BP-108" else 1)
        d = level-(hi*c+min(r, max(last, .02))*s+gap if r <= last else hi*c+r*s+gap)      # a small thing may hang close under a big one, a big one needs room for its far rim
        for pn in pns: out.append((pn, which, at(.035 if pn == "BP-124" else 0, -45, d/c))); base[pn] = d/c
        level, last = lo*c+d-r*s, r
    return out, base
def pictures():
    from PIL import Image
    S = os.environ.get("SCRATCH") or tempfile.mkdtemp(); el = 15; every, base = laid_out(el)
    side = base["BP-123"]
    every += [("BP-130", None, ups(side-.17)), ("BP-131", None, tuple(a+b for a, b in zip(at(.05, -45, 0), ups(side-.09)))), ("H-08025@clamp", None, tuple(a+b for a, b in zip(at(.10, -45, 0), ups(side-.09)))), ("OR-072@pipe", None, ups(side-.05)), ("BP-113", None, at(.10, 150, base["BP-110"]))]
    assert {e[0] for e in every} == {p.pn for p in pieces}, {p.pn for p in pieces} ^ {e[0] for e in every}
    kit.draw(picture_sub("Turbopump, pulled apart along its shaft", every), os.path.join(kit.HERE, "pump-apart.jpg"), 1, view=(VIEW, el), size=(1240, 2700), fit=.62)
    shown = [p.pn for p in pieces if p.page in ("p1", "p2", "p3", "p4", "p5", "p6")]
    kit.draw(picture_sub("In the open, when it is spun by hand", [(pn, None, O) for pn in shown]), S+"/pump-a.jpg", 0, view=(VIEW, 22), size=(900, 760), names=False, fit=.86)
    kit.draw(picture_sub("Finished", [(p.pn, None, O) for p in pieces]), S+"/pump-b.jpg", 0, view=(VIEW, 22), size=(900, 760), names=False, fit=.86)
    page = Image.new("RGB", (1800, 760)); [page.paste(Image.open(f"{S}/pump-{k}.jpg"), (x, 0)) for k, x in (("a", 0), ("b", 900))]; page.save(os.path.join(kit.HERE, "pump-together.jpg"), quality=88)
VIEW = -42                                                       # from the front left: fuel outlet on the left, hot gas inlet on the right
if __name__ == "__main__":
    if in_turn(): sys.exit(1)
    if "draw" in sys.argv: pictures(); sys.argv.remove("draw")
    kit.main(SUB)
