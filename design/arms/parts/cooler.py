"""Forearm oil set. Millimetres on the drawing, kit solids in metres (e, f, -t).
Run python3 -B cooler.py draw to check and regenerate the inventory and plates.
"""
import math
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import kit
from kit import Page, Sub, box, rod, turned
from motor import Kitbag, O, X, Y, Z, neg

P = Kitbag()
add, screws = P.add, P.screws
MOUNT_PAGES = {"dock", "feet", "power"}
# Reserve 10 L for gas at the high oil mark, 2 L of oil at the low mark.
USABLE_L = math.pi * .097**2 * .840 * 1000 - 12


def pt(x, y, t):
    return x/1000, y/1000, -t/1000


def slab(x, end, y, far, t, foot):
    return box(x/1000, end/1000, y/1000, far/1000, -foot/1000, -t/1000)


def bore(x, y, t, d, length, r, inner=0):
    return rod(pt(x, y, t), d, length/1000, r/1000, inner/1000)


def axle(x, end, y, t, r, inner=0):
    return bore(x, y, t, X, end-x, r, inner)


def station(x, y, t, foot, r, inner=0):
    return bore(x, y, t, neg(Z), foot-t, r, inner)


SEAL = dict(mat="rubber", made="nitrile rubber", carry="pocket")
AL = dict(mat="dark", made="cast aluminium")
SLIDE = [(.35, 0, 0)]
T = 4007.5
AXES = (133, 197)
PADS = [pt(662, y, t) for t in (3835, 4144) for y in (-151, 25)]
PLUG = pt(310, 355, 4000)
FAN = pt(0, 25, 4440)
# The foot ribs and the oil drillings belong to one casting. The ports of
# the low-side selector tee off the arm side of both lines. The lower
# gallery turns through the two headers before reaching the gear chamber.
body = [slab(640, 662, -342, 245, t-21, t+21) for t in (3835, 4144)]
body += [slab(640, 700, -175, 260, 3930, 4085),
         slab(640, 700, -330, -175, 3988, 4027),
         slab(640, 700, -342, -278, 3814, 4165),
         slab(640, 700, -134, -42, 3890, 4115),
         slab(640, 676, -24, 0, 3856, 4123),
         slab(640, 764, 78, 260, 3940, 4075),
         slab(640, 730, 144, 186, 4075, 4240),
         slab(640, 730, -186, -144, 4165, 4240),
         slab(640, 730, -186, 186, 4180, 4220)]
# A vertical inlet and outlet at the ends of the bottom rail, joined only
# through the loose finned tubes. Two separate cast bores in the same rib.
holes = [axle(614, 730, 165, 3965, 7), axle(614, 667, 165, 4050, 7),
         station(660, 165, 4043, 4241, 7),
         station(660, -165, 4193, 4241, 7), axle(653, 717, -165, 4200, 7),
         bore(710, -172, 4200, Y, 344, 7), station(710, 165, 4043, 4207, 7),
         axle(703, 730, 165, 4050, 7)]
for t, mouth in ((3965, 3983), (4050, 4032)):
    holes += [bore(660, -100, t, Y, 361, 7), bore(660, 238, t, Y, 23, 10),
              station(724, 165, min(t, mouth)-7, max(t, mouth)+7, 7),
              axle(717, 746, 165, mouth, 7)]
# Spool senses both lines beyond its lands as well as at the seats.
holes += [station(660, -100, 3813, 3857, 22),
          station(660, -100, 3889, 4105, 13),
          station(660, -100, 3889, 3910, 16),
          bore(660, -317, T, Y, 217, 7), axle(653, 701, -310, T, 7),
          axle(697, 701, -310, T, 15)]
for seat, end in ((3965, 3918), (4050, 4097)):
    holes += [bore(660, -100, end, Y, 50, 3),
              station(660, -50, min(seat, end)-3, max(seat, end)+3, 3)]
holes += [axle(729.98, 765, y, T, 36) for y in AXES]
holes += [axle(712, 731, y, T, 13) for y in AXES]
holes += [station(660, y, 4237, 4241, 15) for y in (-165, 165)]
holes += [rod(q, neg(X), .023, .0066) for q in PADS]
base = add("AR-431", "Cooler casting", "casting",
           body + [axle(615, 640, 165, t, 11) for t in (3965, 4050)],
           "carries the pump and routes oil to both headers", "four M12 into frame arms",
           "bench clamps under both feet", cut=holes, way=SLIDE, carry="crane",
           tool="hoist", apart=(-.18, 0, .04), **AL)

# Through centre both seats are shut. The floating shuttle keeps its last
# position at equal pressure. With the head line
# high it slides down to admit make-up oil to the rod line, and vice versa.
add("AR-432", "Charge shuttle", "shuttle",
    [station(660, -100, 3938, 3978, 13), station(660, -100, 4037, 4077, 13),
     station(660, -100, 3978, 4037, 5)],
    "joins the bladder tank to the lower pressure line", "ground lands in selector bore",
    "bore and lower stop",
    # Turn down both noses to keep pilot oil around the stop faces at
    # full stroke. The end pilot bores are 8 mm inboard of these faces.
    cut=[station(660, -100, t, t+13, 15, 8) for t in (3937, 4065)], way=[(0, 0, .22)], mat="steel", carry="pocket",
    apart=(0, .02, .31))
add("AR-433", "Shuttle stop", "stop",
    [station(660, -100, 3890, 3910, 16), station(660, -100, 3881, 3890, 20)],
    "limits selector travel and closes the bore", "32 mm ground plug with taper seat",
    "first thread", tool="torque wrench", mat="yellow", carry="pocket",
    way=[(0, 0, .05)], apart=(0, .02, .40))
add("AR-434", "Fill valve", "fill",
    [bore(660, 238, 3965, Y, 22, 10), bore(660, 260, 3965, Y, 34, 16)],
    "dock the two closed-loop fill hoses", "M20 cone seat",
    "first thread", at=[O, pt(0, 0, 85)], way=[(0, .12, 0)],
    tool="torque wrench", carry="pocket", mat="brass", made="brass",
    ready="coupler and shutoff tested together", apart=(0, .24, 0))

# Twin gears. A gear and both its journals are one machined piece.
def wheel(y, phase):
    # 20 degree involute, 4 mm module. Leave 0.08 mm per flank.
    y, z = y/1000, -T/1000
    alpha = math.radians(20)
    root, pitch, tip, base = .0276, .032, .0358, .032*math.cos(alpha)
    period, start = math.tau/16, math.radians(phase)

    def half(r):
        a = math.acos(base/max(base, r))
        return period/4 - .00008/pitch + math.tan(alpha)-alpha - (math.tan(a)-a)

    def depth(point):
        x, v, w = point
        v, w = v-y, w-z
        r = math.hypot(v, w)
        tooth = (math.atan2(w, v)-start+period/2) % period-period/2
        flank = .8*r*(half(r)-abs(tooth))
        return min(x-.7301, .7639-x, max(root-r, min(tip-r, flank)))

    radii = [root]+[base+(tip-base)*i/8 for i in range(9)]
    outline = []
    for k in range(16):
        for side, run in ((-1, radii), (1, reversed(radii))):
            for r in run:
                a = start+k*period+side*half(r)
                outline.append((y+r*math.cos(a), z+r*math.sin(a)))
    faces = []
    for a, b in zip(outline, outline[1:]+outline[:1]):
        faces.append(("soft", [(.7301, *a), (.7301, *b), (.7639, *b), (.7639, *a)]))
        for x in (.7301, .7639):
            faces.append(("soft", [(x, y, z), (x, *a), (x, *b)]))
    return kit.Shape((.7301, y-tip, z-tip), (.7639, y+tip, z+tip), depth, faces)


def bush(tag, x, page):
    add("AR-435@"+tag, "Pump bush", page, [axle(x, x+17, 133, T, 13, 9)],
        "supports one pump journal", "pressed into a journal seat", "interference fit",
        at=[O, pt(0, 64, 0)], way=SLIDE, tool="mallet", mat="brass",
        made="sintered bronze", carry="pocket", apart=(.11 if x < 760 else .31, 0, .14))


bush("rear", 713, "bush")
add("AR-436", "Pump drive gear", "pair",
    [wheel(133, 0), axle(713, 790, 133, T, 9), axle(790, 854, 133, T, 7),
     kit.hexa(pt(854, 133, T), X, .011, .012)],
    "turns the idler and traps oil between teeth", "two bushes and rotor spline",
    "rear bush", way=SLIDE, mat="steel", made="ground steel", apart=(.18, -.07, .08))
add("AR-437", "Pump idler", "pair",
    [wheel(197, 11.25), axle(713, 781, 197, T, 9)],
    "returns oil on the other side of the mesh", "two bushes", "rear bush",
    way=SLIDE, mat="steel", made="ground steel", apart=(.18, .08, .08))
add("AR-438", "Pump gasket", "seal",
    [slab(764, 766, 80, 250, 3943, 4072)],
    "seals the joint around both gears", "cover preload", "assembly grease",
    cut=[slab(763, 767, 93, 237, 3967, 4048)],
    way=SLIDE, apart=(.24, .06, 0), **SEAL)
gasket = P[-1]
cover = add("AR-439", "Pump cover", "cap",
            [slab(766, 790, 80, 250, 3943, 4072), slab(764, 766, 94, 236, 3968, 4047)],
            "carries outboard bushes and drive seal", "six socket screws",
            "bench clamp", cut=[axle(763, 781, y, T, 13) for y in AXES] +
            [axle(780, 791, 133, T, 9.2), axle(781, 791, 133, T, 14)],
            way=SLIDE, apart=(.35, .09, 0), **AL)
# Slide both bushes over the journals before pressing the cover home.
bush("outer", 764, "outer")
add("AR-440", "Pump shaft seal", "lip", [axle(781, 790, 133, T, 14, 9)],
    "keeps oil off the drive winding", "press into cover", "spring lip",
    way=SLIDE, tool="mallet", apart=(.38, .06, 0), **SEAL)
screws("pump", "bolt", [pt(790, y, t) for y in (92, 165, 238) for t in (3955, 4060)],
       neg(X), 8, .045, "clamp the gasket", [base, cover, gasket], apart=(.43, .12, .03))

# Pump and fan use the same winding cup and magnetic sleeve. The shaft
# remains accessible through the cup for the removable test stand lock.
def motor(tag, x, y, t, host, draw):
    pos = pt(x, y, t)
    add("AR-441@"+tag, "Magnet sleeve", tag+"rotor",
        [axle(x, x+56, y, t, 21, 7)],
        "turns with the field", "interference spline", "pressed spline",
        way=SLIDE, mat="ochre", made="magnet steel", tool="mallet",
        carry="pocket", apart=(draw, .05, 0))
    winding = add("AR-442@"+tag, "Drive winding", tag+"coil",
                  [axle(x, x+56, y, t, 42, 23), axle(x+56, x+64, y, t, 42, 16)],
                  "makes the rotating field", "three cap screws", "pilot on bench press",
                  mat="copper", made="copper winding on laminated iron",
                  way=SLIDE, apart=(draw+.08, .06, 0))
    screws(tag, tag+"ties",
           [pt(x+64, y+33*math.cos(a), t+33*math.sin(a))
            for a in (math.pi/2, 7*math.pi/6, 11*math.pi/6)],
           neg(X), 6, .080, "hold the winding", [host, winding], apart=(draw+.14, .07, 0))


motor("oil", 790, 133, T, cover, .45)
# Cooler matrix. Each tube is an extrusion with ten continuous fins.
# Hand the inward drillings but keep the rail screw faces together.
HEADER = []
for s, tag in [(-1, "rear"), (1, "front")]:
    y = 165*s
    header = add("AR-443-"+("A" if s < 0 else "B"), tag.capitalize()+" oil header", tag,
                 [slab(640, 720, y-20, y+20, 4240, 4640)],
                 "shares oil among eight tubes", "tie screws and rail feet",
                 "matrix jig", cut=[station(660, y, 4239, 4620, 7)],
                 way=[(0, s*.36, 0)], apart=(0, s*.34, -.14), **AL)
    HEADER.append(header)
    for t in range(4280, 4600, 40):
        header.cut.append(bore(660, y, t, (0, -s, 0), 21, 9))
times = [pt(0, 0, i*40) for i in range(8)]
add("AR-444", "Finned tube", "tubes",
    [bore(660, -155, 4280, Y, 310, 9, 7),
     slab(650, 710, -145, 145, 4279, 4281)] +
    [slab(x, x+1.5, -145, 145, 4264, 4296) for x in range(652, 709, 6)],
    "spreads heat into the fan stream", "swaged ferrule seats in both headers",
    "tube comb", cut=[bore(660, -156, 4280, Y, 312, 7)],
    at=times, way=[(0, .33, 0)], mat="steel", made="extruded aluminium",
    apart=(.14, 0, -.18))
# Tie both ends from the front before offering the matrix to the casting.
screws("matrix", "tie", [pt(695, 185, t) for t in (4255, 4620)], neg(Y), 10, .350,
       "squeeze the tube shoulders", HEADER, way=[(0, .38, 0)], apart=(0, .43, -.2))
add("AR-445@header", "Cooler face seal", "pads",
    [station(660, -165, 4237, 4240, 15, 8)],
    "seals header to crossbar", "face groove", "grease",
    way=[(0, 0, -.025)], at=[O, pt(0, 330, 0)], apart=(0, .1, -.08), **SEAL)

# Four through screws enter from the outside of the casting rail into the
# two thick pads at the top of the headers.
for s in (-1, 1):
    y = s*165
    base.add.append(slab(720, 730, y-18, y+18, 4240, 4300))
screws("rail", "rail", [pt(730, y, t) for y in (-165, 165) for t in (4270, 4290)],
       neg(X), 10, .035, "hold the matrix in the rail", [base]+HEADER, apart=(.23, .06, -.25))

# Gas bladder in a removable pressure barrel. The folded neck seats under
# the threaded gas head. An inward strainer keeps the side passage open.
add("AR-445@tank", "Cooler face seal", "charge", [axle(697, 700, -310, T, 15, 8)],
    "seals the common gallery", "face groove", "grease", way=SLIDE, apart=(.14, -.07, 0), **SEAL)
tank = add("AR-447", "Oil tank", "tank",
           [station(822, -310, 3760, 4620, 108)] +
           [slab(700, 749, -340, -280, t-20, t+20) for t in (3835, T, 4144)],
           "supplies rod displacement and receives surplus oil", "four screws and a side seal",
           "lift cradle", cut=[station(822, -310, 3759, 4610, 97),
                               axle(699, 728, -310, T, 7)],
           way=SLIDE, mat="frame", made="forged aluminium", tool="hoist",
           carry="two-hand", apart=(.15, -.34, 0))
screws("tank", "hold", [pt(655, y, t) for y in (-325, -295) for t in (3835, 4144)],
       X, 12, .060, "clamp the tank to the rails", [base, tank], sunk=True,
       way=[(-.12, 0, 0)], apart=(-.27, -.18, 0))
add("AR-448", "Tank bladder", "bladder",
    [station(822, -310, 3770, 4590, 79, 76),
     station(822, -310, 4590, 4593, 79), station(822, -310, 3770, 3775, 97, 79)],
    "separates gas from oil in either arm position", "bead under gas head",
    "bead against mouth", way=[(0, 0, .88)], mat="rubber", made="rubber",
    apart=(.15, -.53, .31))
add("AR-449", "Gas head", "gas",
    [station(822, -310, 3748, 3760, 104, 9), station(822, -310, 3760, 3770, 97, 9)],
    "clamps bladder neck and admits nitrogen", "fine thread on mouth",
    "first turn", tool="torque wrench", way=[(0, 0, .05)], apart=(.15, -.41, .40), **AL)
add("AR-450", "Gas valve", "gas",
    [station(822, -310, 3748, 3766, 9), station(822, -310, 3730, 3748, 13)],
    "holds bladder charge", "18 mm gas seat", "first turn", mat="brass", made="brass",
    ready="gas-tight valve core", carry="pocket", tool="torque wrench",
    way=[(0, 0, .06)], apart=(.15, -.41, .48))

# The independent electric fan never reverses with the oil pump.
spider = add("AR-451", "Fan bridge", "bridge",
             [slab(730, 753, -85, 100, 4180, 4220),
              slab(730, 753, 8, 42, 4220, 4440),
              axle(730, 754, 25, 4440, 50, 13)],
             "centres the fan in front of the tubes", "three M10 screws", "jig pins",
             cut=[axle(729, 755, 25, 4440, 13)], way=SLIDE, apart=(.24, -.10, -.19), **AL)
screws("bridge", "bridge", [pt(753, y, 4200) for y in (-65, 25, 80)], neg(X),
       10, .035, "secure the fan bridge", [spider, base], apart=(.3, -.10, -.19))
add("AR-452", "Fan bearing", "bearings", [axle(730, 742, 25, 4440, 13, 7)],
    "locates the fan shaft", "pressed into the bridge", "press fit",
    at=[O, pt(12, 0, 0)], tool="mallet", mat="steel", ready="sealed ball race",
    way=SLIDE, carry="pocket", apart=(.29, -.12, -.12))
add("AR-453", "Fan spindle", "spindle",
    [axle(730, 854, 25, 4440, 7), axle(854, 868, 25, 4440, 6)],
    "drives the blade carrier", "bearing fit and spline", "bearing press",
    way=SLIDE, mat="steel", tool="mallet", apart=(.35, -.12, -.19))
motor("fan", 754, 25, 4440, spider, .39)
wheel_hub = add("AR-454", "Fan wheel", "wheel",
                [axle(835, 854, 25, 4440, 51, 7)],
                "carries six blades", "spline and centre nut", "pressed spline",
                way=SLIDE, mat="dark", made="aluminium", apart=(.57, -.10, -.19))
add("AR-456", "Fan locknut", "wheel", [axle(854, 866, 25, 4440, 12, 6)],
    "retains the wheel", "M12 locking thread", "first thread", way=SLIDE, mat="yellow",
    tool="torque wrench", carry="pocket", apart=(.68, -.10, -.19))
blade = add("AR-455", "Fan blade", "blades",
            [kit._put(slab(843, 860, 80, 197, 4417, 4463), turned(pt(851.5, 25, 4440), Y, 21)),
             slab(854, 861, 52, 95, 4425, 4455)],
            "pulls air through the fixed intake", "two screws in hub face", "jig clip",
            cut=[axle(853, 862, 62, t, 3.2) for t in (4432, 4448)],
            way=SLIDE, around=(6, FAN, X),
            mat="steel", made="aluminium", apart=(.64, .08, 0))
screws("blade", "roots", [q.put(pt(861, 62, t)) for q in blade.placed for t in (4432, 4448)],
       neg(X), 6, .020, "clamp each blade to the wheel", [wheel_hub], apart=(.80, 0, 0))

# The flexible loom clips to both winding rims. Leave the return leg to
# the tray coiled on the cart until the wrist test hoses are removed.
terminal = add("AR-457", "Cooler junction", "junction",
               [slab(707, 760, 260, 350, 3974, 4026)],
               "takes the arm supply to both drives", "two screws", "jig clamp",
               mat="dark", made="plastic", way=[(0, .15, 0)], apart=(.22, .29, 0))
screws("junction", "junction", [pt(719, 350, t) for t in (3986, 4014)], neg(Y), 6, .105,
       "hold the terminal box", [terminal, base], apart=(.22, .36, 0))
add("AR-458", "Drive loom", "loom",
    kit.pipe([pt(760, 320, 4000), pt(829, 320, 4000), pt(829, 175, T)], .005) +
    kit.pipe([pt(829, 300, 4000), pt(807, 300, 4300), pt(790, 200, 4400),
              pt(790, 67, 4440)], .005),
    "feeds the fan and reversible pump separately", "spring contacts", "moulded clips",
    mat="rubber", made="copper in rubber", apart=(.28, .34, -.1))

screws("feet", "feet", PADS, neg(X), 12, .045, "lock both frame pads", [],
       way=[(.39, 0, 0)], apart=(.72, -.07, .08))
POWER = add("AR-459", "Cooler lead", "power",
            [bore(310, 355, 4000, Y, 35, 39)] +
            kit.contacts(PLUG, neg(Y), .007) +
            kit.pipe([pt(310, 390, 4000), pt(310, 400, 4000),
                      pt(743, 400, 4000), pt(743, 350, 4000)], .008),
            "runs both motors from the tray", "keyed plug and box gland", "plug detents",
            way=[(0, .06, 0)], mat="rubber", made="copper in rubber",
            apart=(.10, .38, .1))


def page(name, title, control, tell, see, kind="build", extra=0):
    return Page(name, title, control, "rig" if name in MOUNT_PAGES else "bench",
                tell, see, kind=kind, extra=extra)


pages = [
    page("casting", "Oil casting", "hoist", "", "Spigots in the cradle slots"),
    page("shuttle", "Charge shuttle", "slide", "Clamp the casting.", "Two polished lands disappear"),
    page("stop", "Shuttle stop", "wind", "Slide in the shuttle.", "Stop against the shoulder"),
    page("fill", "Test valves", "torque", "Close the shuttle bore.", "Two valves stand upright"),
    page("bush", "Pump bushes", "press", "Tighten the test valves.", "Two bronze circles"),
    page("pair", "Pump gears", "mesh", "Press both bushes.", "Two gears turn together"),
    page("spin", "Gear test", "turn", "Mesh both gears.", "Idler turns backwards", "test", 12),
    page("outer", "Outer bushes", "press", "Turn the pump gears.", "Two bronze sleeves over journals"),
    page("seal", "Cover gasket", "lay", "Fit the outer bushes.", "A clear rim round both wheels"),
    page("cap", "Pump cover", "slide", "Fit the gasket.", "Cover against gasket"),
    page("lip", "Drive seal", "press", "Slide on the cover.", "Lip around shaft"),
    page("bolt", "Cover screws", "bolt", "Press in the seal.", "Six heads seated"),
    page("oilrotor", "Pump rotor", "press", "Bolt down the cover.", "Sleeve on drive spline"),
    page("oilcoil", "Pump field", "centre", "Press on the pump rotor.", "Air gap around sleeve"),
    page("oilties", "Pump ties", "bolt", "Centre the pump winding.", "Three seated heads"),
    page("pads", "Rail seals", "grease", "Secure the winding.", "Two seals under the rail"),
    page("rear", "Rear header", "clamp", "Fit both rail seals.", "Eight open seats"),
    page("tubes", "Finned tubes", "slide", "Clamp the rear header.", "Eight parallel rows"),
    page("front", "Front header", "press", "Fit all eight tubes.", "Both headers on stops"),
    page("tie", "Header ties", "torque", "Press the front header.", "Tube ends swaged"),
    page("lift", "Matrix lift", "lift", "Tighten the header ties.", "Headers against rail", "move", 22),
    page("rail", "Rail screws", "bolt", "Lift the matrix.", "Both headers secured"),
    page("charge", "Tank seal", "grease", "Secure the headers.", "Seal in the side groove"),
    page("tank", "Oil tank", "hoist", "Fit the tank seal.", "Feet against both ribs"),
    page("hold", "Tank screws", "bolt", "Seat the oil tank.", "Four recessed heads"),
    page("bladder", "Gas bladder", "feed", "Secure the tank.", "Bead sits under the rim"),
    page("gas", "Gas head", "wind", "Seat the bladder bead.", "Gas valve in cap"),
    page("bridge", "Fan bridge", "bolt", "Tighten the gas head.", "Open bearing hole"),
    page("bearings", "Fan bearings", "press", "Secure the fan bridge.", "Two races flush"),
    page("spindle", "Fan spindle", "tap", "Fit both races.", "Shaft in both bearings"),
    page("fanrotor", "Fan rotor", "press", "Fit the fan spindle.", "Spline under sleeve"),
    page("fancoil", "Fan field", "centre", "Fit the fan rotor.", "Gap around rotor"),
    page("fanties", "Fan ties", "bolt", "Centre the winding.", "Three seated heads"),
    page("wheel", "Fan wheel", "wind", "Tighten the fan ties.", "Nut against wheel"),
    page("blades", "Fan blades", "clip", "Lock the fan wheel.", "Six blades in jig"),
    page("roots", "Blade roots", "bolt", "Fit all six blades.", "Two screws per blade"),
    page("free", "Fan test", "spin", "Secure all six blades.", "Fan turns freely", "test", 10),
    page("junction", "Junction box", "bolt", "Turn the fan.", "Box against casting"),
    page("loom", "Drive leads", "clip", "Secure the box.", "Both winding clips shut"),
    page("dock", "Cooler cart", "push", "Clip both drives.", "Spigots inside both lips", "carry", 60),
    page("feet", "Cooler feet", "torque", "Push the cooler home.", "Two screws per rib"),
    page("power", "Cooler supply", "plug", "Vent and disconnect the wrist test hoses.", "Keyed plug flush")
]
SUB = Sub("cooler", "Forearm oil cooler", (431, 459), (.27, .95, -.42, .42, -4.68, -3.72),
          pages, P, moves=[
              ("fan", {"AR-453", "AR-441@fan", "AR-454", "AR-455", "AR-456", "H-06020@blade"},
               lambda a: turned(FAN, X, 60*a)),
              ("selector", {"AR-432"}, lambda a: pt(0, 0, 56*a-28))],
          view=(52, 19))


def mesh_check():
    profiles = [p.add[0] for p in P if p.pn in ("AR-436", "AR-437")]
    centres = [pt(0, y, T) for y in AXES]
    edges = [{(.748, y, z) for f in g.faces for _, y, z in f[1] if abs(y-.165) < .006}
             for g in profiles]

    def peak(i, a, b):
        r, d = turned(centres[i], X, a)
        t, o = turned(centres[1-i], X, -b)
        matrix = kit._mm(t, r)
        shift = [v+w for v, w in zip(kit._mv(t, d), o)]
        return max(profiles[1-i].depth(tuple(u+v for u, v in zip(kit._mv(matrix, p), shift)))
                   for p in edges[i])

    for offset in (.0, -.5, .5):
        for k in range(101):
            a = 22.5*k/100
            b = -a+offset
            high = max(peak(0, a, b), peak(1, b, a))
            assert high > 0 if offset else high < 0, (a, b, high)
    print("Pump mesh clears 101 phases per pitch and binds at half a degree either way.")


def oil_check():
    """Trace open lines and measure selector lands in all three positions."""
    circuit = [q for p in P if p.pn.startswith(("AR-431", "AR-443", "AR-444", "AR-445"))
               or p.pn.startswith("H-") for q in p.placed]

    def trace(*stations):
        for a, b in zip(stations, stations[1:]):
            count = math.ceil(math.dist(a, b))
            for k in range(count+1):
                pos = pt(*(u+(v-u)*k/count for u, v in zip(a, b)))
                for q in circuit:
                    if all(l < w < h for l,w,h in zip(q.lo, pos, q.hi)):
                        assert q.depth(pos) < .00001, (q.key, pos)

    trace((615,165,3965), (724,165,3965), (724,165,3983), (741,165,3983))
    trace((615,165,4050), (660,165,4050), (660,165,4620))
    for t in range(4280,4600,40):
        trace((660,-165,t), (660,165,t))
    trace((660,-165,4620), (660,-165,4200), (710,-165,4200), (710,165,4200),
          (710,165,4050), (724,165,4050), (724,165,4032), (741,165,4032))
    for t, pilot in ((3965,3918), (4050,4097)):
        trace((660,260,t), (660,-100,t))
        trace((660,-50,t), (660,-50,pilot), (660,-100,pilot))
    trace((660,-100,T), (660,-310,T), (728,-310,T))
    spool = next(p for p in P if p.pn=="AR-432").placed[0]
    for travel in range(-28,29):
        free = []
        for seat in (3965,4050):
            free.append(any(spool.depth(pt(660,-90,seat+i-travel)) < 0
                            for i in range(-6,7) if abs(seat+i-travel-T) < 29.5))
        assert sum(free) <= 1
        for pilot in (3918, 4097):
            # The pilot mouth remains connected to its end chamber.
            assert spool.depth(pt(660, -90, pilot-travel)) < 0
        if travel in (-28, 0, 28):
            assert free == [travel < 0, travel > 0]
    assert USABLE_L > 10
    print(f"Eight tubes, two service taps, 57 shuttle stations, {USABLE_L:.2f} L usable.")


def installation():
    # Bench jig slides the tied matrix up, then locks both headers.
    moving = [q for p in P if p.page in ("rear", "front", "tubes", "tie")
              for q in p.placed]
    casting = [q for p in P if p.page in ("casting", "pads") for q in p.placed]
    for i in range(21):
        for q in moving:
            for b in casting:
                assert not kit.meet(q, b, pt(0,0,5*i)), (q.key, b.key, i)
    print("Tied matrix rises 100 mm to both rail seals.")


if __name__ == "__main__":
    mesh_check()
    oil_check()
    installation()
    kit.main(SUB)
