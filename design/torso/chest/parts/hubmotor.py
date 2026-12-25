"""The shoulder's hub motor with its brake: a flat motor on a hollow shaft that turns the whole shoulder. See hubmotor.md.

Built on the bench, drawn where it sits in the right shoulder: it turns about the line along X through Y0, Z14.40. X 1.765 is its flange, X 1.930 its outer end.
Angles go round that line: 0 is forward, 90 up. Plug (150) and release (330) lie on one line through the middle, half way between flange screws,
so the very same motor, turned round, has both in the mirrored places of the left shoulder. Teeth are drawn coarse.

    python3 design/torso/chest/parts/hubmotor.py [draw]        checks it (and draws it); also turns the shaft, presses the release and tries the cap's way in
"""
import math, sys
import kit
from kit import Page, Piece, bar, prism, rod

CAP12 = "C"                                  # M12 x 30, 40 and 50 with a socket head: H- is a hex bolt
ZA, PLUG, FREE = 14.40, 150, 330                                # axle height; angles of plug and yellow release
AX = (1, 0, 0)
def X(x0, x1, r, r0=0, m=40): return rod((x0, 0, ZA), AX, x1-x0, r, r0, m=m)
def at(x, t, a, l=0): c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); return (x, t*c-l*s, ZA+t*s+l*c)      # t out from the middle at angle a, l sideways
def out(a, k=1): return (0, k*math.cos(math.radians(a)), k*math.sin(math.radians(a)))
def B(x0, x1, t0, t1, a, w, l=0): return bar(at((x0+x1)/2, t0, a, l), at((x0+x1)/2, t1, a, l), w, x1-x0, up=AX)       # block from t0 to t1, w wide
def hole(x0, x1, r, t, a, l=0, m=16): return rod(at(x0, t, a, l), AX, x1-x0, r, m=m)
def screw(p, d, n, dia): return [rod(p, d, n, dia/2, m=10), rod(p, tuple(-v for v in d), dia, dia*.75, m=12)]
UP, DOWN = lambda d: (d, 0, 0), lambda d: (-d, 0, 0)            # on the bench the outer end points up; the chest's side is down
def fan(make, angles):
    """The same piece at several angles: one number, each drawn turned."""
    first, *rest = [make(a) for a in angles]; first.placed += [p.placed[0] for p in rest]; return first
def spline(x0, x1, r, t, w): return [B(x0, x1, r-.003, t, a, w) for a in range(0, 360, 60)]
FLANGE = range(0, 360, 60); TIES = (45, 135, 225, 315); TEETH = range(0, 360, 30); POLES = range(0, 360, 36); HOOKS = (90, 210, 330)
BRAKE = [FREE+a for a in (50, 130, 230, 310)]; SPRINGS = [FREE+a for a in (0, 90, 180, 270)]; EYE = (FREE+90, FREE+270)
K, H = dict(carry="pocket"), dict(mat="yellow", tool="torque wrench", carry="pocket")

pages = [
    Page("m1", "Motor housing", "press", "bench", "Press the bearing into the motor housing first.", "A bowl with a wide flange. The bearing goes down until it sounds solid."),
    Page("m2", "Twelve coils", "click on", "bench", "Fit all twelve coils first.", "One copper coil on every tooth, each with a click. A ring joins their ends, and the whole crown sinks into the housing.", extra=15),
    Page("m3", "Rotor", "slide", "bench", "Drop the rotor into the coils first.", "Ten magnets slide into their slots. Let the rotor down: the coils' iron grabs it, and it goes home with a thump.", extra=20),
    Page("m4", "Brake housing", "bolts", "bench", "Bolt on the brake housing first.", "Now it has a bearing at both ends. Turn the rotor by hand: it clicks from magnet to magnet, sixty small steps a turn.", extra=20),
    Page("m5", "Brake disc", "lay in", "bench", "Lay in the brake disc and its plate first.", "The disc turns with the rotor. The plate over it can't turn, only move up and down. Four springs stand on it."),
    Page("m6", "Brake magnet", "squeeze and screw", "bench", "Screw down the brake magnet first.", "The springs go down, and the rotor won't turn any more. Press the yellow button: it turns. Let go: it stops.", extra=25),
    Page("m7", "Sensor and plug", "plug in", "bench", "Fit the angle sensor and the plug first.", "Three short leads, three places: coils, brake, sensor."),
    Page("m8", "End cap", "push and twist", "bench", "Twist on the end cap first.", "The cap drops, turns a little and clicks. The outer end is shut and flat: the motor can stand on it."),
    Page("m9", "Shaft and sun gear", "nut", "bench", "Fit the hollow shaft and the sun gear first.", "Turned over, it stands on its cap. The shaft drops through and locks, the gear goes on its end, and you can look right through.", extra=15),
    Page("m10", "Bench power", "switch on", "bench", "Run the motor on bench power first.", "Clack: the disc jumps free. The gear makes one slow turn. Power off: clack, it stops dead, and no hand can turn it.", kind="test", extra=25),
    Page("m11", "Onto the shoulder", "hand wheel, then bolts", "socket stand", "Screw the motor to the turning plate first.", "The sun gear goes in between the three planets, the lip finds its bore, and six screws hold the flange. In the round window the little gear stands between three wheels.", extra=10, up=(1, 0, 0)),
]

pieces = [
    # --- m1
    Piece("CH-480", "Motor housing", "m1", [X(1.765, 1.779, .150, .034), X(1.761, 1.765, .0695, .034), X(1.779, 1.797, .124, .102), X(1.797, 1.845, .124, .105), X(1.779, 1.787, .057, .050)], "Holds the coils and one end of the rotor, and carries the motor", "Its flange bolts to the turning plate, its lip fits in the plate's bore", "Stands on the bench on its lip",
          cut=[X(1.768, 1.790, .050), X(1.7625, 1.769, .042), X(1.75, 1.764, .034), B(1.797, 1.85, .103, .1083, FREE, .0105)]+[hole(1.76, 1.785, .0062, .135, a) for a in FLANGE]+[hole(1.820, 1.846, .004, .1135, a) for a in TIES],
          way=[UP(.25)], carry="two-hand", mat="dark", made="cast aluminium", apart=DOWN(.14)),
    Piece("CH-481", "Shaft seal", "m1", [X(1.7625, 1.768, .042, .0325)], "Keeps the gears' grease out of the motor", "Pressed in the housing, its lip runs on the rotor", "Tight in its bore", way=[UP(.12)], mat="rubber", made="rubber in a steel ring", apart=UP(.045), **K),
    Piece("CH-482", "Bearing 65×100", "m1", [X(1.768, 1.786, .050, .0325)], "Lets the rotor turn", "Pressed in the housing", "Tight in its bore", way=[UP(.12)], mat="steel", made="bearing steel", ready="Sealed bearing, 100 mm", tool="mallet", apart=UP(.09)),
    # --- m2
    Piece("CH-483", "Coil core", "m2", [X(1.797, 1.829, .105, .092), B(1.797, 1.829, .103, .108, FREE, .010)]+[B(1.797, 1.829, .066, .0935, a, .016) for a in TEETH], "Its teeth lead the coils' pull to the rotor", "Its rib fits a groove in the housing, so it can't turn", "Rests on the housing's step", way=[UP(.12)], carry="two-hand", mat="frame", made="stacked iron sheets", apart=UP(.13)),
    fan(lambda a: Piece("CH-484", "Copper coil", "m2", [B(1.7875, 1.8385, .072, .091, a, .031)], "Pulls the magnets past it when it has power", "Clicks onto its tooth", "Its own clip", cut=[B(1.7965, 1.8295, .06, .10, a, .0166)], way=[tuple(p+q for p, q in zip(UP(.09), out(a, -.055))), out(a, -.055)], mat="copper", made="copper wire on a plastic frame",
                        ready="Wound on a machine and baked in lacquer, 51 mm", apart=UP(.23), **K), TEETH),
    Piece("CH-485", "Contact ring", "m2", [X(1.840, 1.844, .100, .076), hole(1.844, 1.868, .005, .096, PLUG)], "Joins the twelve coils in three groups; its post brings the current in", "Pushed onto the coils' pins", "Tight on the pins", way=[UP(.12)], mat="brass", made="copper bars in plastic", apart=UP(.31)),
    # --- m3
    Piece("CH-486", "Rotor", "m3", [X(1.794, 1.830, .064, .045), X(1.804, 1.820, .046, .037), X(1.786, 1.830, .038, .0245), X(1.762, 1.786, .0325, .0245), X(1.830, 1.856, .0325, .0245), X(1.856, 1.908, .028, .0245)]+spline(1.856, 1.892, .028, .031, .008),
          "The part that turns", "Runs in two bearings", "Its lower end in the bearing",
          cut=[X(1.76, 1.771, .0285), X(1.7633, 1.7652, .030)]+[B(1.77, 1.802, .022, .0262, a, .0072) for a in range(0, 360, 60)]+[B(1.796, 1.832, .052, .060, a, .027) for a in POLES], way=[UP(.15)], carry="two-hand", mat="steel", made="steel", apart=UP(.41)),
    fan(lambda a: Piece("CH-487", "Magnet", "m3", [B(1.796, 1.830, .0522, .0598, a, .0266)], "The coils pull on it", "Slides into its slot", "Clings to the iron", way=[UP(.05)], mat="red", made="magnet, nickel-plated", ready="One pressed and magnetised block, 34 mm", apart=UP(.485), **K), POLES),
    Piece("CH-488", "Magnet cover", "m3", [X(1.830, 1.833, .063, .0325), X(1.833, 1.836, .039, .0325)], "Keeps the magnets in their slots", "Trapped under the upper bearing", "Lies on the rotor", way=[UP(.12)], mat="brass", made="brass", apart=UP(.55), **K),
    Piece("CH-482@outer", "Bearing 65×100", "m3", [X(1.836, 1.854, .050, .0325)], "Lets the rotor turn", "Pressed on the rotor", "Tight on the rotor", way=[UP(.12)], mat="steel", made="bearing steel", ready="Sealed bearing, 100 mm", tool="mallet", apart=UP(.60)),
    # --- m4
    Piece("CH-489", "Brake housing", "m4", [X(1.845, 1.857, .124, .036), X(1.8365, 1.846, .058, .050), X(1.857, 1.915, .124, .120), B(1.886, 1.9108, .112, .1265, PLUG, .048)]+[B(1.907, 1.911, .114, .121, a, .024) for a in HOOKS], "Holds the rotor's upper bearing; the brake works in its bowl", "Four screws into the motor housing", "Sits on the bearing",
          cut=[X(1.83, 1.854, .050), X(1.85, 1.86, .036), hole(1.84, 1.86, .0066, .096, PLUG), rod(at(1.863, .110, FREE), out(FREE), .02, .0034), rod(at(1.8985, .10, PLUG), out(PLUG), .03, .0113)]+[rod(at(1.8985, .110, PLUG, s*.018), out(PLUG), .02, .003) for s in (-1, 1)]
              +[c for a in TIES for c in (hole(1.84, 1.851, .0043, .1135, a), hole(1.849, 1.858, .0066, .1135, a))]+[c for a in BRAKE for c in (hole(1.8462, 1.8575, .003, .074, a), hole(1.856, 1.858, .0061, .074, a))],
          way=[UP(.15)], carry="two-hand", mat="cockpit", made="cast iron", apart=UP(.68)),
    fan(lambda a: Piece("H-08025@tie", "", "m4", screw(at(1.849, .1135, a), DOWN(1), .025, .008), "Joins the two housings", "Threads in the motor housing's wall", "Its thread", way=[UP(.12)], apart=UP(.83), **H), TIES),
    # --- m5
    Piece("CH-490", "Release fork", "m5", [B(1.857, 1.8635, .084, .0935, FREE, .148), B(1.857, 1.869, .085, .099, FREE, .020)]+[B(1.857, 1.8635, -.014, .085, FREE, .008, s*.070) for s in (-1, 1)]+[B(1.863, 1.8658, -.003, .003, FREE, .008, s*.070) for s in (-1, 1)], cut=[rod(at(1.863, .088, FREE), out(FREE), .02, .003)],
          job="Pushed in, its two humps lift the brake plate off the disc", joint="Lies between housing and brake plate", holds="Lies in the bowl", way=[UP(.12)], mat="steel", made="spring steel", apart=UP(.10)),
    Piece("CH-491", "Brake disc", "m5", [X(1.857, 1.865, .062, .028)], "Turns with the rotor until it is pinched", "Slides on the rotor's six ribs", "Its fit on the ribs", cut=[B(1.85, 1.87, .024, .0313, a, .0084) for a in range(0, 360, 60)], way=[UP(.12)], mat="copper", made="steel with brake lining on both faces", apart=UP(.16), **K),
    fan(lambda a: Piece("CH-492", "Guide bush", "m5", [rod(at(1.856, .074, a), AX, .017, .006, .0032)], "Keeps the plate from turning and sets its free travel", "Trapped under the brake magnet", "Stands in a pocket", way=[UP(.10)], mat="brass", made="bronze", apart=UP(.205), **K), BRAKE),
    Piece("CH-493", "Brake plate", "m5", [X(1.865, 1.872, .084, .036)], "Pinches the disc against the housing", "Slides on four guide bushes", "Lies on the disc", cut=[hole(1.86, 1.88, .0063, .074, a) for a in BRAKE]+[hole(1.870, 1.873, .0047, .068, a) for a in SPRINGS]+[B(1.86, 1.867, -.0045, .0045, FREE, .010, s*.070) for s in (-1, 1)]+[B(1.86, 1.88, .076, .09, FREE, .024)],
          way=[UP(.12)], mat="steel", apart=UP(.255)),
    fan(lambda a: Piece("CH-494", "Brake spring", "m5", [rod(at(1.870, .068, a), AX, .0175, .0044, .0026, m=12)], "Pushes the plate down: no power, brake on", "Trapped between plate and magnet", "Stands in the plate's pocket", way=[UP(.10)], mat="steel", made="spring steel", apart=UP(.31), **K), SPRINGS),
    # --- m6
    Piece("CH-495", "Brake coil", "m6", [X(1.874, 1.883, .057, .043)], "Turns the brake magnet on", "Pushed into the magnet's groove", "Tight in the groove", mat="copper", made="copper wire on a plastic frame", ready="Wound on a machine and baked in lacquer, 114 mm", apart=UP(.375)),
    Piece("CH-496", "Brake magnet", "m6", [X(1.873, 1.893, .084, .034)], "Pulls the plate up off the disc when it has power", "Four screws, down on the guide bushes", "Your palm, against the springs", cut=[X(1.87, 1.884, .0575, .0425)]+[c for a in BRAKE for c in (hole(1.87, 1.89, .0032, .074, a), hole(1.887, 1.90, .0048, .074, a))]+[hole(1.87, 1.888, .0047, .068, a) for a in SPRINGS]+[hole(1.8855, 1.90, .003, .047, a) for a in EYE],
          way=[UP(.12)], mat="green", made="soft iron", apart=UP(.44)),
    fan(lambda a: Piece("H-06040@brake", "", "m6", screw(at(1.887, .074, a), DOWN(1), .040, .006), "Holds the brake magnet down", "Threads in the brake housing", "Its thread", way=[UP(.10)], apart=UP(.52), **H), BRAKE),
    Piece("CH-497", "Release button", "m6", [rod(at(1.863, .089, FREE), out(FREE), .045, .003), rod(at(1.863, .132, FREE), out(FREE), .010, .010)], "Press it and the brake lets go", "Thread M6 in the release fork", "Its thread", way=[out(FREE, .08)], mat="yellow", made="steel", apart=tuple(p+q for p, q in zip(UP(.10), out(FREE, .055))), **K),
    # --- m7
    Piece("CH-498", "Angle sensor", "m7", [X(1.893, 1.908, .040, .028), X(1.893, 1.898, .054, .028)], "Tells how far the rotor has turned", "Two screws to the brake magnet; its inner ring grips the rotor", "Its fit on the rotor", cut=[hole(1.89, 1.90, .0032, .047, a) for a in EYE], way=[UP(.10)], mat="dark", made="sealed electronics", ready="Sealed sensor, 108 mm", apart=UP(.60)),
    fan(lambda a: Piece("H-06012@eye", "", "m7", screw(at(1.898, .047, a), DOWN(1), .012, .006), "Holds the angle sensor", "Threads in the brake magnet", "Its thread", way=[UP(.10)], apart=UP(.66), **H), EYE),
    Piece("CH-499", "Plug socket", "m7", [B(1.888, 1.909, .1265, .1305, PLUG, .046), rod(at(1.8985, .104, PLUG), out(PLUG), .042, .011), rod(at(1.8985, .1305, PLUG), out(PLUG), .0145, .0105, .008), bar(at(1.8985, .106, PLUG, -.003), at(1.870, .096, PLUG, -.001), .005, .005), bar(at(1.8985, .106, PLUG, .004), at(1.880, .0865, PLUG, .012), .004, .004), bar(at(1.8985, .106, PLUG), at(1.8995, .054, PLUG), .004, .004)],
          "Power and signals come in here", "Two screws in the brake housing's rim", "Its body in the hole", cut=[rod(at(1.8985, .12, PLUG, s*.018), out(PLUG), .02, .0032) for s in (-1, 1)], mat="dark", made="sealed contacts with three short leads", ready="Sealed socket with its leads, 94 mm", apart=tuple(p+q for p, q in zip(UP(.10), out(PLUG, .06)))),
    fan(lambda l: Piece("H-06012@plug", "", "m7", screw(at(1.8985, .1305, PLUG, l), out(PLUG, -1), .012, .006), "Holds the plug socket", "Threads in the brake housing's rim", "Its thread", way=[out(PLUG, .08)], apart=tuple(p+q for p, q in zip(UP(.10), out(PLUG, .10))), label=False, **H), (-.018, .018)),
    # --- m8
    Piece("OR-240", "Round seal Ø240", "m8", [X(1.9145, 1.9177, .1234, .1206)], "Keeps water out", "Squeezed under the end cap", "Tight in the cap's groove", way=[UP(.12)], mat="rubber", made="rubber", apart=UP(.73), **K),
    Piece("CH-489-A", "End cap", "m8", [X(1.915, 1.930, .124, .0175), X(1.9113, 1.916, .1195, .116)]+[b for a in HOOKS for b in (B(1.902, 1.916, .108, .1132, a, .020), B(1.902, 1.9068, .112, .119, a, .020))], "Shuts the brake in; holds the cable tube", "Three hooks under the rim's lugs, then a click", "Its lip in the rim",
          cut=[X(1.91, 1.922, .026), X(1.92, 1.94, .0175), X(1.91, 1.9172, .1236, .1204)], mat="cockpit", made="aluminium", apart=UP(.80)),
    # --- m9
    Piece("CH-486-A", "Hollow shaft", "m9", [X(1.612, 1.919, .0245, .019), X(1.7653, 1.771, .0283, .019)]+spline(1.630, 1.664, .0245, .026, .007)+spline(1.7705, 1.800, .0245, .026, .007), "Brings the turning to the sun gear; the arm's cable goes through it", "Six ribs in the rotor, a spring ring under its collar", "Its collar in the rotor", way=[DOWN(.35)], mat="steel", made="hardened steel", apart=DOWN(.38)),
    Piece("R-57", "", "m9", [X(1.7635, 1.765, .0298, .0263)], "Keeps the hollow shaft in the rotor", "Snaps in the rotor's groove", "Its own spring", way=[DOWN(.18)], mat="steel", made="spring steel", apart=DOWN(.46), **K),
    Piece("CH-486-B", "Sun gear", "m9", [X(1.612, 1.667, .039, .0245)]+[prism([at(0, .037, a, -.0053)[1:], at(0, .045, a, -.0037)[1:], at(0, .050, a, -.0019)[1:], at(0, .050, a, .0019)[1:], at(0, .045, a, .0037)[1:], at(0, .037, a, .0053)[1:]], "x", 1.612, 1.667) for a in range(0, 360, 20)], "Drives the shoulder's three planet gears", "Six ribs on the hollow shaft, a nut in front", "Its fit on the ribs, whose ends stop it",
          cut=[X(1.60, 1.68, .0245), X(1.60, 1.622, .0325)]+[B(1.6298, 1.68, .022, .0262, a, .0072) for a in range(0, 360, 60)], way=[DOWN(.12)], mat="brass", made="hardened steel, coppered", apart=DOWN(.44)),
    Piece("CH-486-C", "Gear nut", "m9", [X(1.613, 1.622, .0305, .0245, m=6)], "Holds the sun gear", "Thread M48 on the hollow shaft; a nylon ring in it grips", "Its thread", way=[DOWN(.10)], made="steel", apart=DOWN(.51), **H),
    Piece("CH-489-B", "Cable tube", "m9", [X(1.612, 1.930, .0175, .0162)], "Stands still while the shaft turns round it, so nothing rubs on the arm's cable", "Clicks into the end cap", "Its end in the cap", way=[DOWN(.35)], mat="ivory", made="hard plastic", apart=DOWN(.81)),
    # --- m11
    fan(lambda a: Piece(f"{CAP12}-12030@flange", "M12 × 30 screw", "m11", screw(at(1.779, .135, a), DOWN(1), .030, .012), "Holds the motor on the turning plate", "Threads in the turning plate", "Its thread", way=[UP(.17)], apart=UP(.035), **H), FLANGE),
]
by = {p.pn: p for p in pieces}
kit.ways(pieces, {"CH-495": "pushed into the brake magnet beside the motor, then goes in with it; both tried in turning() below", "CH-489-A": "goes in turned back by 25 degrees, then twists home; tried in turning() below", "CH-499": "its soft leads go in through the hole first"})
fits = [("OR-240", "CH-489-A", "squeezed seal"), ("OR-240", "CH-489", "squeezed seal"), ("R-57", "CH-486", "a split spring ring: it goes in small and springs out into the groove"), ("CH-490", "CH-493", "the humps lie in the plate's hollows")]

# What it meets in the shoulder: turning plate (without the edge its screws are tapped in), planet carrier, planets, saddle.
FIXED = [X(1.743, 1.761, .125, .056), X(1.761, 1.765, .125, .070), X(1.667, 1.743, .155, .056), kit.box(1.960, 2.10, -.30, .30, 14.10, 14.72)]+[rod(at(1.615, .105, a), AX, .050, .0537) for a in (90, 210, 330)]
SUB = kit.Sub("hubmotor", "Shoulder hub motor with its brake", (480, 499), (1.612, 1.930, -.150, .150, ZA-.150, ZA+.150), pages, pieces, fits=fits, fixed=FIXED[:3]+FIXED[4:], mount=[UP(.26)], units=2, second="turned", view=(-30, 18),
              moves=[("the brake opens", ["CH-493"], lambda t: UP(.0009*t)), ("the release is pressed", ["CH-490", "CH-497"], lambda t: out(FREE, -.006*t), ["CH-493"])])

class Turned(kit.Placed):
    """A placed piece turned about the motor's line."""
    def __init__(s, q, deg): s.q, s.key, s.c, s.s = q, q.key, math.cos(math.radians(deg)), math.sin(math.radians(deg)); r = far(q); s.lo, s.hi = (q.lo[0], -r, ZA-r), (q.hi[0], r, ZA+r)
    def depth(s, p, o=(0, 0, 0)): x, y, z = (p[i]-o[i] for i in range(3)); z -= ZA; return s.q.depth((x, y*s.c+z*s.s, ZA-y*s.s+z*s.c))
def near(q): return min(math.hypot(v[1], v[2]-ZA) for f in q.faces() for v in f[0])-.006      # a flat face comes a little nearer than its corners
def far(q): return max(math.hypot(v[1], v[2]-ZA) for f in q.faces() for v in f[0])
def turning():
    """What kit's straight moves can't try: the shaft's turning, the cap's twist, the round room, the free hole, and the motor turned round for the left shoulder."""
    bad = []; every = [q for p in pieces for q in p.placed]; mine = ("CH-486", "CH-487", "CH-488", "CH-491", "R-57", "CH-486-A", "CH-486-B", "CH-486-C"); touch = ("CH-481", "CH-482", "CH-482@outer", "CH-498")
    span = {id(q): (near(q), far(q)) for q in every}; pairs = [(q, b) for q in every for b in every if q.key in mine and b.key not in mine+touch and span[id(q)][0] < span[id(b)][1] and span[id(b)][0] < span[id(q)][1] and q.lo[0] < b.hi[0] and b.lo[0] < q.hi[0]]
    for deg in (0, 4, 9, 15, 22, 30, 47):
        for q, b in pairs:
            if kit.meet(Turned(q, deg), b, budget=400): bad.append(f"turned {deg} degrees, {q.key} runs into {b.key}")
    cap = by["CH-489-A"].placed[0]
    for deg, o in [(-25, .001*k) for k in range(0, 40, 3)]+[(-d, 0) for d in range(0, 25, 4)]:
        for b in every:
            if b.key not in ("CH-489-A", "OR-240", "CH-489-B", "CH-486-A") and kit.meet(Turned(cap, deg), b, UP(o), 400): bad.append(f"the end cap, turned {deg} degrees and {o*1000:.0f} mm up, runs into {b.key}")
    coil, magnet = by["CH-495"].placed[0], by["CH-496"].placed[0]
    for o in [.0025*k for k in range(1, 20)]:
        if kit.meet(coil, magnet, DOWN(o), 400): bad.append(f"the brake coil meets the brake magnet {o*1000:.0f} mm before its place")
        bad += [f"the brake coil, going in with its magnet, runs into {b.key}" for b in every if b.piece.page in ("m1", "m2", "m3", "m4", "m5") and kit.meet(coil, b, UP(o), 400)]
    wide = max((far(q), q.key) for q in every); say = [f"widest {wide[0]*1000:.1f} mm ({wide[1]})"]
    if wide[0] > .1501: bad.append(f"{wide[1]} reaches {wide[0]:.4f} from the middle, more than 0.150")
    if any(q.depth((1.60+.33*i/300, *at(0, .016, a)[1:])) > 0 for q in every for i in range(301) for a in range(0, 360, 30)): bad.append("the hole through the middle isn't free to 0.016")
    left = lambda a: (2*PLUG-a) % 360                            # the angle a thing at a gets when the motor is turned round about the line through its plug
    if left(PLUG) != PLUG or left(FREE) != FREE or {left(a) for a in FLANGE} != set(FLANGE): bad.append("turned round for the left shoulder, plug, release or screws are elsewhere")
    print(f"  Turned by hand: {len(bad)} wrong; {say[0]}", *(f"  FAIL {b}" for b in bad), sep="\n"); return bad

def named(only, places=None):
    """The motor for a picture, its names pointing at something you can see: round pieces on their upper rim, or at the places given (number: point)."""
    import copy
    sub = copy.copy(SUB); shown, tags = [copy.copy(p) for p in pieces if p.pn in only], []
    for p in shown:
        n = sum(len(q.placed) for q in shown if kit.short(q.pn) == kit.short(p.pn)); p.label = False; q = max(p.placed, key=lambda q: q.hi[1]); mid = [(a+b)/2 for a, b in zip(q.lo, q.hi)]
        if any(kit.short(t.was) == kit.short(p.pn) for t in tags) or places and p.pn not in places: continue
        point = places or {"CH-480": at(1.772, .147, 90), "CH-490": at(1.860, .089, FREE, -.045), "CH-485": at(1.842, .098, 90), "CH-486": at(1.812, .064, 90), "CH-486-A": at(1.72, .0245, 60)}
        if p.pn in point: mid = point[p.pn]
        elif abs(mid[1]) < .02 and abs(mid[2]-ZA) < .02: mid = [mid[0], 0, ZA+far(q)*.97]
        t = Piece("CH-480", p.name+(f" ×{n}" if n > 1 else ""), p.page, [rod(mid, AX, .0004, .0002, m=6)], "-", "-", "-", mat=p.mat, apart=p.apart if not places else (0, 0, 0)); t.pn = f"T-{len(tags)}"; t.was = p.pn; tags.append(t)
    for t in tags: t.was = t.pn
    sub.pieces = shown+tags; return sub
def pictures():
    import os, tempfile
    from PIL import Image
    d = tempfile.mkdtemp(); f = [os.path.join(d, n) for n in ("a.jpg", "b.jpg", "c.jpg", "e.jpg")]; every = {p.pn for p in pieces}
    brake = {p.pn for p in pieces if p.page in ("m5", "m6", "m7", "m8")}
    kit.draw(named(every-brake), f[0], 1, size=(1900, 760), view=(-38, 16), title="The motor, pulled apart: brake end on the left, gear end on the right", fit=.70)
    kit.draw(named(brake), f[1], 1, size=(1900, 860), view=(-38, 16), title="The brake and the outer end: all of this goes into the brake housing's bowl", fit=.70)
    im = [Image.open(p) for p in f[:2]]; page = Image.new("RGB", (1900, sum(i.height for i in im))); y = 0
    for i in im: page.paste(i, (0, y)); y += i.height
    page.save(os.path.join(kit.HERE, "hubmotor-apart.jpg"), quality=88)
    chest = {"CH-486-B": at(1.64, .050, 80), "CH-486-A": at(1.70, .0245, 60), "CH-489-B": at(1.612, .0165, 90), "CH-480": at(1.765, .115, 330), "CH-489": at(1.88, .124, 20), "CH-497": at(1.863, .142, FREE), f"{CAP12}-12030@flange": at(1.75, .135, 60)}
    outer = {"CH-489-A": at(1.93, .09, 100), "CH-489-B": at(1.93, .0165, 180), "CH-499": at(1.90, .140, PLUG), "CH-480": at(1.80, .124, 60), "CH-489": at(1.88, .124, 60), "CH-486-B": at(1.64, .050, 90), "CH-497": at(1.863, .142, FREE)}
    kit.draw(named(every, chest), f[2], 0, size=(1000, 800), view=(-40, 20), title="Together, from the chest's side", fit=.50)
    kit.draw(named(every, outer), f[3], 0, size=(1000, 800), view=(40, 20), title="Together, from outside", fit=.50)
    im = [Image.open(p) for p in f[2:]]; page = Image.new("RGB", (2000, 800)); [page.paste(i, (1000*n, 0)) for n, i in enumerate(im)]; page.save(os.path.join(kit.HERE, "hubmotor-together.jpg"), quality=88)
if __name__ == "__main__":
    if "draw" in sys.argv: pictures(); sys.argv.remove("draw")
    kit.main(SUB, [] if "pick" in sys.argv else turning())
