"""The cockpit's wheels: two drives (rear) and two plain wheels (front). See hull.md.

Built on the bench. Coordinates are the installed ones: axles at Z12.44, rear Y-0.40 in lane |X| 0.58..0.63, front Y+0.90 in lane |X| 0.64..0.69.
A drive is alike on both sides of its middle (Y-0.40), so the left one is the right one turned round, not mirrored. Teeth are drawn coarse.
"""
import math, sys
import kit
from kit import Page, Piece, box, bar, rod

Y, ZA, ZL, ZM = -.40, 12.44, 12.5205, 12.599                    # drive: axle, layshaft and motor heights
F, PX = .90, .07                                               # front wheel's Y; how much further out its tyre sits
def X(x0, x1, z, r, r0=0, y=Y, m=20): return rod((x0, y, z), (1, 0, 0), x1-x0, r, r0, m=m)
def screw(p, d, n, dia, h=None): return [rod(p, d, n, dia/2, m=10), rod(p, tuple(-a for a in d), h or dia, dia*.75, m=12)]
def polar(z, r, n, a0=0, y=Y): return [(y+r*math.cos(a0+2*math.pi*i/n), z+r*math.sin(a0+2*math.pi*i/n)) for i in range(n)]
def gear(x0, x1, z, r, teeth, y=Y):
    out = [X(x0, x1, z, r-.002, y=y, m=32)]
    for i in range(teeth):
        a = 2*math.pi*(i+.5)/teeth; u = (0, math.cos(a), math.sin(a)); at = lambda q: ((x0+x1)/2, y+u[1]*q, z+u[2]*q)
        out.append(bar(at(r-.004), at(r+.002), math.pi*r/teeth, x1-x0, up=(1, 0, 0)))
    return out
two = lambda f, *k: [f(s) for s in (-1, 1)]
AX, AY = (1, 0, 0), (0, 1, 0)
IN, OUT = lambda d: (-d, 0, 0), lambda d: (d, 0, 0)              # towards the middle of the cockpit, and away from it
ring_at, motor_at, brake_at = polar(ZA, .054, 6), polar(ZM, .026, 4, math.pi/4), polar(ZM, .0295, 3)
cover_at = [(Y+s*.037, z) for s in (-1, 1) for z in (12.424, 12.629)]
ARM = .111                                                      # the arms, the ledge bolts and the bracket screws: this far each side of the middle
M = dict(mirror="x")

pages = [
    Page("w1", "Drive housing", "press in", "bench", "Press all six bearings into the drive housing first.", "Three pairs of bearings in one tall casting: three shafts will run here, one above the other."),
    Page("w2", "Gear train", "slide in", "bench", "Fit the gears in the drive housing first.", "Turn the small pinion and the big gear creeps round after it."),
    Page("w3", "Four wheels", "mallet", "bench", "Drive the four tyres onto their wheels first.", "Rubber tyres on four wheels. The two with a toothed ring behind them are the driven ones."),
    Page("w4", "Tooth ring", "bolts", "bench", "Bolt the tooth ring to the drive wheel first.", "Six screws round the ring: this is what the drive will push on."),
    Page("w5", "Axle and key", "rock and push", "bench", "Push the axle through the drive wheel first.", "Rock the wheel until its teeth drop between the pinion's; the axle slides home."),
    Page("w6", "Axle nut", "nut and rings", "bench", "Tighten the axle nut first.", "Outer side up: the ends of all three shafts, each locked in its own way."),
    Page("w7", "Turn it by hand", "turn", "bench", "Turn the drive wheel by hand first.", "One slow turn of the wheel spins the top shaft twenty times. Everything still in the open.", kind="test", extra=12),
    Page("w8", "Motor", "bolts", "bench", "Bolt the motor to the drive first.", "The motor hangs over the wheel; its coupling closes on a rubber star."),
    Page("w9", "Brake", "squeeze and screw", "bench", "Fit the brake to the motor first.", "The wheel won't turn any more. Pull the ring and it does: the springs hold it, the ring frees it.", extra=10),
    Page("w10", "Drive covers", "snap on", "bench", "Close the drive cover first.", "Hood over the gears, cover over the shaft ends. One finished drive to pick up."),
    Page("w11", "Plain wheels", "press in", "bench", "Press the bearings into the plain wheels first.", "A plain wheel has its bearings inside itself, not in a housing."),
    Page("w12", "Stub axle", "nut and rings", "bench", "Fit the plain wheels to their brackets first.", "Flick a finished wheel: it runs on and on."),
]

pieces = [
    Piece("CH-401", "Drive housing", "w1", [box(.648, .682, Y-.045, Y+.045, 12.412, 12.64), box(.648, .682, Y-.125, Y+.125, 12.60, 12.625)],
          "Carries all three shafts; half of the drive's bracket", "Bolts to the motor bracket; its wings rest on the cockpit floor's ledges", "Lies on the bench on its outer face, bores up",
          cut=[X(.640, .679, ZA, .021), X(.67, .69, ZA, .0145)]+[X(*a, z, r) for z in (ZL, ZM) for *a, r in ((.640, .679, .012), (.67, .69, .0105))]+[X(.66, .69, z, .003, y=y) for y, z in cover_at]+two(lambda s: X(.64, .69, 12.6125, .005, y=Y+s*ARM)),
          way=[IN(-.25)], carry="two-hand", made="cast iron", apart=OUT(.30), **M),
    Piece("CH-402", "Bearing 20×42", "w1", [X(.667, .679, ZA, .021, .010)], "Lets the axle turn under the cockpit's weight", "Pressed in the housing", "Tight in its bore", way=[IN(.12)], at=((0, 0, 0),), mat="steel", made="bearing steel",
          ready="Sealed bearing, 42 mm", apart=OUT(.215), carry="pocket", **M),
    Piece("CH-403", "Axle spacer", "w1", [X(.664, .667, ZA, .0135, .010)], "Keeps the two axle bearings apart", "Trapped between the bearings", "Sits on the bearing below", way=[IN(.12)], mat="brass", made="brass", carry="pocket", apart=OUT(.237), **M),
    Piece("CH-402@near", "Bearing 20×42", "w1", [X(.667, .679, ZA, .021, .010)], "Lets the axle turn under the cockpit's weight", "Pressed in the housing", "Tight in its bore", way=[IN(.12)], at=((-.015, 0, 0),), mat="steel", made="bearing steel",
          ready="Sealed bearing, 42 mm", apart=OUT(.215), carry="pocket", **M),
    Piece("CH-404", "Shaft bearing 12×24", "w1", [X(.673, .679, z, .012, .006) for z in (ZL,)], "Carries a gear shaft", "Pressed in the housing", "Tight in its bore", way=[IN(.12)], at=((0, 0, 0), (0, 0, ZM-ZL)), mat="steel", made="bearing steel",
          ready="Sealed bearing, 24 mm", apart=OUT(.20), carry="pocket", **M),
    Piece("CH-405", "Shaft spacer", "w1", [X(.655, .673, ZL, .009, .006)], "Keeps a pair of shaft bearings apart", "Trapped between the bearings", "Sits on the bearing below", way=[IN(.12)], at=((0, 0, 0), (0, 0, ZM-ZL)), mat="brass", made="brass", carry="pocket", apart=OUT(.215), **M),
    Piece("CH-404@near", "Shaft bearing 12×24", "w1", [X(.673, .679, z, .012, .006) for z in (ZL,)], "Carries a gear shaft", "Pressed in the housing", "Tight in its bore", way=[IN(.12)], at=((-.024, 0, 0), (-.024, 0, ZM-ZL)), mat="steel", made="bearing steel",
          ready="Sealed bearing, 24 mm", apart=OUT(.20), carry="pocket", **M),
    Piece("CH-406", "Axle seal", "w1", [X(.648, .652, ZA, .021, .0135)], "Keeps floor dirt out of the bearings", "Pressed in on top of the bearings", "Tight in its bore", way=[IN(.12)], mat="rubber", made="rubber", carry="pocket", apart=OUT(.165), **M),

    Piece("CH-407", "Big gear", "w2", gear(.633, .645, ZL, .064, 26)+[X(.645, .6485, ZL, .009)], "First step down from the motor", "Spline on the layshaft", "Lies on the housing", cut=[X(.62, .66, ZL, .0075)], way=[IN(.12)], mat="brass", made="bronze", apart=OUT(.115), **M),
    Piece("CH-408", "Layshaft with pinion", "w2", gear(.617, .631, ZL, .0145, 8)+[X(.631, .6485, ZL, .0075), X(.6485, .6815, ZL, .006)], "Turns with the big gear and pushes the wheel's tooth ring", "Splined through the big gear, runs in two bearings", "Its own weight, in the bearings",
          way=[IN(.12)], mat="steel", made="hardened steel", apart=OUT(.06), **M),
    Piece("CH-409", "Motor pinion shaft", "w2", gear(.633, .645, ZM, .0145, 8)+[X(.584, .6815, ZM, .006)], "Brings the motor's turning to the big gear", "Runs in two bearings", "Its own weight, in the bearings", way=[IN(.12)], mat="steel", made="hardened steel", apart=OUT(.05), **M),

    Piece("CH-410", "Tooth ring", "w3", gear(.616, .630, ZA, .066, 28), "The last and slowest gear; makes the wheel a gear itself", "Six screws to the drive wheel", "Sits on the wheel's shoulder", cut=[X(.60, .64, ZA, .046)]+[X(.60, .626, z, .003, y=y) for y, z in ring_at], way=[IN(.15)], mat="brass", made="bronze", apart=OUT(-.02), **M),
    Piece("CH-411", "Drive wheel", "w3", [X(.582, .614, ZA, .072, .060, m=32), X(.600, .614, ZA, .061, m=32), X(.598, .630, ZA, .022), X(.614, .620, ZA, .0455), X(.630, .652, ZA, .0132)], "Carries the rear of the cockpit and drives it", "Key on the axle, clamped by the axle's head", "Its teeth and its nose in the housing",
          cut=[X(.57, .66, ZA, .010), box(.59, .66, Y-.003, Y+.003, ZA, ZA+.0135)]+[X(.59, .63, z, .003, y=y) for y, z in ring_at], way=[IN(.15)], made="cast iron", mat="dark", apart=IN(.085), **M),
    Piece("CH-412", "Plain wheel", "w3", [X(.652, .684, ZA, .072, .060, F, 32), X(.660, .676, ZA, .061, y=F, m=32), X(.643, .685, ZA, .028, y=F)], "Carries the front of the cockpit", "Two bearings on a stub axle", "Lies on the bench", cut=[X(.64, .659, ZA, .0235, y=F), X(.669, .69, ZA, .0235, y=F), X(.65, .68, ZA, .019, y=F)],
          way=[OUT(.15)], made="cast iron", mat="dark", apart=OUT(.10), **M),
    Piece("CH-413", "Tyre", "w3", [X(.582, .614, ZA, .090, .072, m=32)], "Quiet grip on the track", "Tight fit on the rim, driven on with the mallet", "Its lip on the rim", way=[IN(.12)], at=((0, 0, 0), (PX, F-Y, 0)), mat="rubber", made="hard rubber", tool="mallet", apart=IN(.13), **M),
    Piece("H-06025@ring", "Screw M6×25", "w4", [s for y, z in ring_at[:1] for s in screw((.600, y, z), AX, .025, .006)], "Holds the tooth ring", "Threads in the tooth ring", "Its thread", way=[IN(.08)], at=[(0, y-ring_at[0][0], z-ring_at[0][1]) for y, z in ring_at], mat="yellow", tool="torque wrench", carry="pocket", apart=IN(.20), **M),

    Piece("CH-414", "Axle key", "w5", [box(.604, .626, Y-.003, Y+.003, ZA+.0065, ZA+.0132)], "Makes wheel and axle turn as one", "Pressed in the axle's slot", "Tight in the slot", way=[IN(.10)], mat="brass", made="steel", carry="pocket", apart=(-.24, 0, .06), **M),
    Piece("CH-415", "Axle", "w5", [X(.590, .598, ZA, .016), X(.598, .679, ZA, .010), X(.679, .6925, ZA, .008)], "Carries the wheel", "Its head pulls the wheel up, the nut locks the far end", "Its fit in the bearings", cut=[box(.604, .626, Y-.003, Y+.003, ZA+.0065, ZA+.014)], way=[IN(.16)], mat="steel", made="hardened steel", apart=IN(.27), **M),

    Piece("CH-416", "Tab washer", "w6", [X(.679, .6815, ZA, .013, .008)], "Its tab locks the axle nut", "Under the axle nut", "Sits on the bearing", way=[OUT(.10)], mat="steel", carry="pocket", apart=OUT(.335), **M),
    Piece("CH-417", "Axle nut", "w6", [X(.6815, .6915, ZA, .014, .008, m=8)], "Holds wheel, axle and bearings together", "Thread M16 on the axle", "Its thread", way=[OUT(.10)], mat="yellow", tool="torque wrench", carry="pocket", apart=OUT(.36), **M),
    Piece("R-12", "Spring ring Ø12", "w6", [X(.6792, .6805, ZL, .0095, .0057)], "Stops a gear shaft sliding out", "Snaps in the shaft's groove", "Its own spring", way=[OUT(.10)], at=((0, 0, 0), (0, 0, ZM-ZL)), mat="steel", made="spring steel", carry="pocket", apart=OUT(.345), **M),

    Piece("CH-418", "Motor bracket", "w8", [box(.540, .556, Y-.045, Y+.045, 12.558, 12.642), box(.516, .556, Y-.125, Y+.125, 12.60, 12.625)]+two(lambda s: box(.540, .648, min(Y+s*.097, Y+s*.125), max(Y+s*.097, Y+s*.125), 12.60, 12.625)), "Holds the motor over the wheel; the other half of the drive's bracket", "Two long screws through the housing's wings", "Two hooks over the housing's wings",
          cut=[X(.53, .57, ZM, .018), box(.51, .541, Y-.045, Y+.045, 12.55, 12.65)]+[X(.53, .57, z, .003, y=y) for y, z in motor_at]+two(lambda s: X(.60, .66, 12.6125, .005, y=Y+s*ARM))+[rod((x, Y+s*ARM, 12.59), (0, 0, 1), .05, .005) for x in (.528, .598) for s in (-1, 1)],
          way=[(-.05, 0, .16), (-.05, 0, 0)], carry="hand", made="cast iron", apart=(-.12, 0, .17), **M),
    Piece("H-10060@bracket", "Screw M10×60", "w8", screw((.682, Y-ARM, 12.6125), (-1, 0, 0), .06, .010), "Joins the two halves of the bracket", "Threads in the motor bracket", "Its thread", way=[OUT(.10)], at=((0, 0, 0), (0, 2*ARM, 0)), mat="yellow", tool="torque wrench", carry="pocket", apart=OUT(.40), **M),
    Piece("CH-419", "Coupling half", "w8", [X(.583, .600, ZM, .016)], "Grips a shaft end by its flat", "Clamped on the shaft's flat", "Tight on the shaft", cut=[X(.57, .61, ZM, .006)], way=[IN(.15)], mat="steel", made="aluminium", carry="pocket", apart=(-.05, 0, .28), **M),
    Piece("CH-420", "Rubber star", "w8", [X(.577, .583, ZM, .0155, m=6)], "Takes the jolts between motor and gears", "Trapped between the coupling halves", "Sits in the outer coupling half", way=[IN(.12)], mat="red", made="rubber", carry="pocket", apart=(-.05, 0, .28), **M),
    Piece("CH-419@motor", "Coupling half", "w8", [X(.583, .600, ZM, .016)], "Grips a shaft end by its flat", "Clamped on the shaft's flat", "Tight on the shaft", cut=[X(.57, .61, ZM, .006)], way=[IN(.15)], at=((-.023, 0, 0),), mat="steel", made="aluminium", carry="pocket", apart=(-.05, 0, .28), **M),
    Piece("CH-421", "Motor", "w8", [X(.465, .540, ZM, .035, m=28), X(.456, .577, ZM, .006), box(.480, .506, Y+.03, Y+.052, ZM-.013, ZM+.013)], "Drives one wheel", "Four screws to the motor bracket", "Its shaft in the coupling", cut=[X(.53, .55, z, .003, y=y) for y, z in motor_at]+[X(.46, .477, z, .003, y=y) for y, z in brake_at],
          way=[IN(.20)], mat="dark", made="steel and copper", ready="Sealed electric motor, 75 mm, with a shaft at both ends", apart=(-.27, 0, .17), **M),
    Piece("H-06025@motor", "Screw M6×25", "w8", screw((.556, *motor_at[0]), (-1, 0, 0), .025, .006), "Holds the motor", "Threads in the motor", "Its thread", way=[OUT(.027)], at=[(0, y-motor_at[0][0], z-motor_at[0][1]) for y, z in motor_at], mat="yellow", tool="torque wrench", carry="pocket", apart=(-.01, 0, .28), **M),

    Piece("CH-422", "Brake disc", "w9", [X(.457, .463, ZM, .025)], "Turns with the motor until it is pinched", "Square hole on the motor's tail shaft", "Its fit on the shaft", cut=[X(.44, .47, ZM, .006)], way=[IN(.12)], mat="copper", made="brake lining", carry="pocket", apart=(-.31, 0, .17), **M),
    Piece("CH-423", "Brake plate", "w9", [X(.450, .456, ZM, .0345)], "Pinches the disc against the motor", "Slides on the three brake screws", "Lies on the disc", cut=[X(.44, .46, z, .0032, y=y) for y, z in brake_at], way=[IN(.12)], mat="steel", carry="pocket", apart=(-.335, 0, .17), **M),
    Piece("CH-424", "Brake spring", "w9", [rod((.427, Y+.017, ZM), AX, .023, .0045, m=10)], "Pushes the plate: no power, brake on", "Trapped in the magnet's pocket", "Sits in the magnet's pocket", way=[IN(.12)], at=[(0, y-Y-.017, z-ZM) for y, z in polar(ZM, .017, 3)], mat="yellow", made="spring steel", carry="pocket", apart=(-.37, 0, .17), **M),
    Piece("CH-425", "Brake magnet", "w9", [X(.415, .4485, ZM, .0345, m=28)], "Pulls the plate off the disc when you drive", "Three long screws to the motor", "Its springs, by hand", cut=[X(.40, .46, ZM, .006)]+[rod((.427, y, z), AX, .03, .0048) for y, z in polar(ZM, .017, 3)]+[X(.40, .46, z, .003, y=y) for y, z in brake_at],
          way=[IN(.12)], mat="green", made="steel and copper", ready="Sealed coil, 69 mm", carry="pocket", apart=(-.41, 0, .17), **M),
    Piece("H-06060", "Screw M6×60", "w9", screw((.415, *brake_at[0]), AX, .060, .006), "Holds the brake and guides its plate", "Threads in the motor", "Its thread", way=[IN(.12)], at=[(0, y-brake_at[0][0], z-brake_at[0][1]) for y, z in brake_at], mat="yellow", tool="torque wrench", carry="pocket", apart=(-.49, 0, .17), **M),
    Piece("CH-426", "Brake release ring", "w9", [X(.405, .450, ZM, .0045), rod((.392, Y-.004, ZM), AY, .008, .014, .009)], "Pull it and the wheel rolls free by hand", "Screwed into the brake plate", "Its thread", way=[IN(.12)], mat="red", carry="pocket", apart=(-.47, 0, .17), **M),

    Piece("OR-050", "Round seal Ø50", "w10", [X(.682, .6845, ZA, .027, .024)], "Keeps grease in and dirt out", "Squeezed under the drive cover", "Tight in the cover's groove", way=[OUT(.10)], mat="rubber", made="rubber", carry="pocket", apart=OUT(.42), **M),
    Piece("CH-427", "Drive cover", "w10", [box(.682, .697, Y-.045, Y+.045, 12.412, 12.64)], "Closes the housing over the shaft ends", "Four screws", "A lip round the bearing", cut=[X(.68, .694, ZA, .017), X(.68, .6845, ZA, .0272, .0238)]+[X(.68, .686, z, .0105) for z in (ZL, ZM)]+[c for y, z in cover_at for c in (X(.68, .70, z, .003, y=y), X(.691, .70, z, .0055, y=y))],
          way=[OUT(.12)], made="aluminium", mat="cockpit", apart=OUT(.47), **M),
    Piece("H-06025@cover", "Screw M6×25", "w10", screw((.691, *cover_at[0]), (-1, 0, 0), .025, .006), "Holds the drive cover", "Threads in the housing", "Its thread", way=[OUT(.10)], at=[(0, y-cover_at[0][0], z-cover_at[0][1]) for y, z in cover_at], mat="yellow", tool="torque wrench", carry="pocket", apart=OUT(.55), label=False, **M),
    Piece("CH-428", "Gear hood", "w10", [box(.6335, .6465, Y-.077, Y+.077, 12.619, 12.623)]+two(lambda s: box(.6335, .6465, Y+s*.0745-.0025, Y+s*.0745+.0025, 12.47, 12.619)), "Keeps fingers and dirt out of the gears", "Snaps on two pips on the housing", "Its own spring", way=[(0, 0, .18)], mat="cockpit", made="sheet steel", carry="pocket", apart=(.10, 0, .20), **M),

    Piece("CH-431", "Wheel spacer", "w11", [X(.659, .669, ZA, .0155, .0125, F)], "Keeps the two bearings apart", "Trapped between the bearings", "Lies in the wheel", way=[OUT(.10)], mat="brass", made="brass", carry="pocket", apart=OUT(.055), **M),
    Piece("CH-432", "Wheel bearing 25×47", "w11", [X(.669, .681, ZA, .0235, .0125, F)], "Lets the wheel run on its axle", "Pressed in the wheel", "Tight in its bore", way=[OUT(.10)], mat="steel", made="bearing steel", ready="Sealed bearing, 47 mm", carry="pocket", apart=OUT(.15), **M),
    Piece("CH-432-B", "Wheel bearing, inner", "w11", [X(.647, .659, ZA, .0235, .0125, F)], "x", "x", "x", way=[IN(.10)], **M),
    Piece("CH-433", "Felt ring", "w11", [X(.643, .647, ZA, .0235, .0155, F)], "Keeps floor dirt out of the wheel", "Pressed in after the inner bearing", "Tight in its bore", way=[IN(.10)], mat="leather", made="felt", carry="pocket", apart=OUT(.0), **M),
    Piece("CH-434", "Stub axle", "w12", [X(.636, .642, ZA, .017, y=F), X(.642, .647, ZA, .0155, y=F), X(.647, .6835, ZA, .0125, y=F), X(.598, .636, ZA, .010, y=F), X(.576, .598, ZA, .010, y=F)], "Stands still while the wheel turns on it", "Thread M20 and nut through the wheel bracket", "Its fit in the bearings", way=[IN(.15)], mat="steel", made="hardened steel", apart=IN(.05), **M),
    Piece("CH-435", "Wheel bracket", "w12", [box(.575, .636, F-.045, F+.045, 12.412, 12.55), box(.590, .620, F-.08, F+.08, 12.55, 12.566), box(.575, .630, F-.08, F+.08, 12.566, 12.596)], "Carries the wheel under the cockpit's front corner", "Its T-shaped top slides into the corner, two pins lock it", "The axle nut",
          cut=[X(.57, .598, ZA, .022, y=F), X(.59, .64, ZA, .010, y=F)]+two(lambda s: rod((.605, F+s*.06, 12.54), (0, 0, 1), .08, .008)), way=[IN(.20)], made="cast iron", apart=IN(.19), **M),
    Piece("W-20", "Washer M20", "w12", [X(.595, .598, ZA, .0185, .0103, F)], "Spreads the nut's load", "Under the nut", "Sits in the pocket", way=[IN(.10)], mat="steel", carry="pocket", apart=IN(.27), **M),
    Piece("N-20", "Nut M20", "w12", [X(.579, .595, ZA, .017, .0103, F, 6)], "Holds the stub axle in the bracket", "Thread M20", "Its thread", way=[IN(.10)], mat="yellow", tool="torque wrench", carry="pocket", apart=IN(.31), **M),
    Piece("R-25", "Spring ring Ø25", "w12", [X(.6812, .6826, ZA, .017, .0125, F)], "Stops the wheel running off its axle", "Snaps in the axle's groove", "Its own spring", way=[OUT(.10)], mat="steel", made="spring steel", carry="pocket", apart=OUT(.19), **M),
    Piece("CH-436", "Wheel cap", "w12", [X(.6835, .6885, ZA, .0235, y=F)], "Closes the wheel; full of grease", "Pressed in the wheel", "Tight in its bore", cut=[X(.68, .70, ZA, .003, y=F)], way=[OUT(.10)], mat="cockpit", made="sheet steel", tool="mallet", carry="pocket", apart=OUT(.23), **M),
    Piece("G-01", "Grease nipple", "w12", [X(.684, .6885, ZA, .003, y=F), X(.6885, .6945, ZA, .0045, y=F)], "Grease goes in here", "Thread M6 in the cap", "Its thread", way=[OUT(.10)], mat="brass", made="brass", carry="pocket", apart=OUT(.27), **M),
]
# the inner wheel bearing is the same part going in from the other side: one number, two places, the way in checked for both
_b = pieces.pop(next(i for i, p in enumerate(pieces) if p.pn == "CH-432-B")); INNER = _b.placed

# The track as it lies in the chest, with its four dips, the deck over the dock and the deck strips; the cockpit rides in on the first.
def lanes():
    out = []
    for x0, x1, y in ((.575, .635, -.40), (.636, .695, .90)): out += [(x0, x1, -.50, y-.10), (x0, x1, y+.10, 1.25)]
    return [box(min(s*a, s*b), max(s*a, s*b), c, d, 12.33, 12.40) for a, b, c, d in out for s in (-1, 1)]
TRACK = lanes()+[box(-.56, .56, -.60, .72, 12.45, 12.47)]+[box(min(s*.70, s*1.02), max(s*.70, s*1.02), -.60, 1.10, 12.36, 12.40) for s in (-1, 1)]
RIDE = [(0, 3.60, .05), (0, 0, .05)]
meshes = [("CH-407", "CH-409", "gears in mesh"), ("CH-408", "CH-410", "gears in mesh"), ("CH-414", "CH-415", "key pressed in the axle's slot"), ("OR-050", "CH-401", "squeezed seal")]
SUB = kit.Sub("wheels", "Cockpit wheels: two drives and two plain wheels", (401, 449), (-.70, .70, -.56, 1.0, 12.35, 12.65), pages, pieces, fits=meshes, fixed=TRACK, mount=RIDE,
              moves=[("brake release", ["CH-426", "CH-423"], lambda t: (-.0005*t, 0, 0))], view=(35, 20))
next(p for p in pieces if p.pn == "CH-432").placed += INNER

def right(sub, pns, title):
    """The same thing, only the right-hand one, for a picture."""
    import copy
    ps = []
    for p in sub.pieces:
        if p.pn in pns:
            q = copy.copy(p); q.placed = [copy.copy(z) for z in p.placed if z.flip[0] > 0]; ps.append(q)
            for z in q.placed: z.piece = q
    return kit.Sub(sub.name, title, sub.numbers, sub.room, sub.pages, ps, view=sub.view)
def pictures():
    import os
    from PIL import Image
    plain = {p.pn for p in pieces if p.page in ("w11", "w12")} | {"CH-412"}; drive = {p.pn for p in pieces}-plain; out = {}
    a, b = right(SUB, drive, "One drive, pulled apart. The second is the same, turned round"), right(SUB, plain | {"CH-413"}, "One plain wheel, pulled apart")
    for p in a.pieces: p.placed = [z for z in p.placed if z.lo[1] < .5]
    for p in b.pieces: p.placed = [z for z in p.placed if z.lo[1] > .5]; p.apart = (.10, 0, 0) if p.pn == "CH-413" else p.apart
    S = "/tmp" if not os.environ.get("SCRATCH") else os.environ["SCRATCH"]
    for s, ap, size, view, f in ((a, 1, (1600, 1050), (-28, 16), "a"), (b, 1, (1600, 620), (-28, 16), "b"), (a, 0, (900, 800), (-32, 22), "c"), (b, 0, (700, 800), (-32, 22), "d")):
        s.title = s.title if ap else {"c": "A drive, finished", "d": "A plain wheel"}[f]; out[f] = f"{S}/wheels-{f}.jpg"; kit.draw(s, out[f], ap, view=view, size=size, names=bool(ap), fit=.66 if ap else .8)
    for name, fs, across in (("apart", "ab", False), ("together", "cd", True)):
        im = [Image.open(out[f]) for f in fs]; w = sum(i.width for i in im) if across else im[0].width; h = im[0].height if across else sum(i.height for i in im); page = Image.new("RGB", (w, h)); at = 0
        for i in im: page.paste(i, (at, 0) if across else (0, at)); at += i.width if across else i.height
        page.save(os.path.join(kit.HERE, f"wheels-{name}.jpg"), quality=88)
if __name__ == "__main__":
    if "draw" in sys.argv: pictures(); sys.argv.remove("draw")
    kit.main(SUB)
