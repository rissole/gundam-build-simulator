#!/usr/bin/env python3
"""Forearm frame in the straight arm. x = e, y = f, z = -t. See frame.md."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit
from kit import Page, Piece, Sub, box, prism, rod, turned
from motor import Kitbag, X, Y, Z, O, neg

P = Kitbag()
add, screws = P.add, P.screws


def bx(e0, e1, f0, f1, t0, t1):
    return box(e0, e1, f0, f1, -t1, -t0)


def polar(r, angle):
    a = math.radians(angle)
    return r*math.cos(a), r*math.sin(a)


# A single hot forging. The roll of the eye ends at e ±110 mm, flush
# with both gear seats. The root below it narrows to a tapered web.
gear_holes = []
for side in (-1, 1):
    for i in range(8):
        f, t = polar(.128, 22.5 + i*45)
        gear_holes.append(rod((side*.111, .200+f, -3.250-t), (-side, 0, 0), .036, .0088))

AXLE_LUG = add("AR-331", "Forearm eye", "eye", [
    rod((-.110, .200, -3.250), X, .220, .190, .080, m=48),
    prism([(.300, -3.370), (.235, -3.600), (-.250, -3.600), (-.170, -3.425),
           (.100, -3.370)], "x", -.110, .110),
    bx(-.160, .160, -.300, .220, 3.560, 3.640),
    bx(-.170, .170, -.300, .135, 3.640, 3.840)],
    "carries the forearm from the lower axle", "two sectors and spine bolts",
    "cart V blocks and axle mandrel", way=[(0, .28, 0)], cut=gear_holes,
    mat="frame", made="forged steel", tool="hoist", carry="crane", apart=(0, 0, .12))
AXLE_LUG.cut += [rod((0, -.301, -3.705), Y, .381, .067), rod((0, 0, -3.691), neg(Z), .156, .080)]

# The two elbow lines cross the open spine above the cable take-off.
# At the back is both the service connection and the cart's bearing face.
ELBOW = (.065, .125)
rear = add("AR-332", "Heel block", "eye", [bx(-.170, .170, -.300, -.228, 3.840, 4.210)],
           "carries the cart load and the elbow hose seats", "rail screws through both sides",
           "cart heel stop", way=[(0, 0, -.20)], mat="dark", tool="hoist", carry="crane",
           cut=[s for x in ELBOW for s in (
               rod((x, -.301, -3.875), Y, .033, .018),
               rod((x, -.301, -3.875), Y, .007, .021),
               rod((x, -.277, -3.875), Y, .051, .007),
               rod((x, -.244, -3.875), Y, .018, .0122))],
           apart=(0, -.14, -.07))

# Renewable threaded seats face the moving hoses. The heel is held by
# its ends so the spanner can turn under the two ports before the rails.
add("AR-336", "Hose bush", "bushes",
    [rod((0, -.300, 0), Y, .006, .021, .012),
     rod((0, -.294, 0), Y, .024, .018, .012),
     rod((0, -.276, 0), Y, .006, .012, .007)],
    "replaceable M24 thread for the elbow hose", "M36 shoulder thread into heel",
    "first turn", at=[(x,0,-3.875) for x in ELBOW], way=[(0,-.09,0)],
    cut=[rod((x,-.301,0), Y, .006, .002) for x in (-.016,.016)],
    mat="brass", made="bronze", tool="pin spanner", carry="pocket", apart=(0,-.26,-.07))

# One plate per side. The pair can be fitted in either order.
rails = []
for side in (-1, 1):
    a, b = sorted((side*.170, side*.250))
    rail = add("AR-333" + ("-I" if side < 0 else "-O"),
               ("Inner" if side < 0 else "Outer") + " rail", "rails",
               [bx(a, b, -.300, .135, 3.755, 4.210)],
               "takes bending load between the eye and wrist", "eight recessed M16",
               "cart side clamp", way=[(side*.15, 0, 0)], tool="hoist", carry="crane",
               cut=[bx(a-.001, b+.001, -.180, .025, 3.862, 4.106)],
               apart=(side*.18, 0, -.05))
    rails.append(rail)
    screws("rail"+str(side), "bolts",
           [(side*.232, f, -3.795) for f in (-.252, -.149, -.046, .057)] +
           [(side*.232, -.264, -t) for t in (3.865, 3.953, 4.041, 4.129)],
           (-side, 0, 0), 16, .085, "tie the rail to the eye and heel",
           [rail, AXLE_LUG, rear], sunk=True, apart=(side*.28, 0, -.05))

# Standpipes in the rear counterbores. Lead the manifold onto them before
# tightening its four pairs of screws. Face seals trapped at both shoulders.
elbow_centres = [(x, 0, -3.875) for x in ELBOW]
for end, face, sign in [("rear", -.228, 1), ("front", .135, -1)]:
    add(f"AR-334@{end}", "Elbow pipe seal", "pipe" if sign == 1 else "seals",
        [rod((0, face, 0), (0, sign, 0), .004, .0175, .012)],
        "seals the elbow oil gallery", "squeezed by the flare", "grease",
        at=elbow_centres, way=[(0, .045, 0)], mat="rubber", made="nitrile rubber",
        carry="pocket", apart=(0, .030*sign, .034))
    if sign == 1:
        add("AR-335", "Elbow oil pipe", "pipe",
            [rod((0, -.242, 0), Y, .391, .012, .007),
             rod((0, -.224, 0), Y, .355, .018, .012)],
            "takes oil across the spine", "both ends trapped in counterbores",
            "snug in the heel", at=elbow_centres, way=[(0, .42, 0)],
            mat="steel", apart=(0, .018, .08))

# Cored galleries terminate at the centre of their cross holes. The two
# supply tees also feed the upper arm. Neither crosses the wrist pair.
WRIST = [polar(.160, a) for a in (210, 240)]
TRAY = [(WRIST[0][0], 3.965), (WRIST[1][0], 4.050), (.125, 3.965), (.065, 4.050)]
TROUGH = .165
COOLER = [3.965, 4.050]
gallery = []
for x, t in TRAY:
    gallery.extend([rod((x, .158, -t), Y, .05, .007),
                    rod((x, .191, -t), Y, .020, .021)])
    if x < 0:
        gallery.append(rod((x, TROUGH, -t), neg(Z), 4.211-t, .007))
    else:
        gallery.extend([rod((x, .134, -3.875), Y, .017, .0122),
                        rod((x, .149, -3.875), Y, .023, .007),
                        rod((x, TROUGH, -3.875), neg(Z), t-3.875, .007),
                        rod((x, TROUGH, -t), X, .251-x, .007),
                        rod((.226, TROUGH, -t), X, .025, .012)])
manifold = add("AR-337", "Valve bridge", "bridge",
               [bx(-.25, .25, .135, .206, 3.840, 4.210)],
               "joins both rails and separates the four oil paths",
               "eight M16 and two oil pipe spigots", "cart stop and crane sling",
               way=[(0, .26, 0)], cut=gallery, mat="dark", made="cast steel",
               tool="hoist", carry="crane", apart=(0, .26, 0))
screws("bridge", "bridgebolts", [(x, .188, -t) for x in (-.215, .215)
                                for t in (3.866, 3.940, 4.006, 4.153)],
       neg(Y), 16, .09, "close the spine on the pipes", [manifold]+rails,
       sunk=True, apart=(0, .41, 0))
# Four locating posts on the bridge. A screw through each ear of the tray
# engages a tapped centre after the tray has landed on the four shoulders.
POSTS = [(x, 0, -t) for x in (-.202, .202) for t in (3.916, 4.122)]
manifold.cut += [rod((x, .176, z), Y, .031, .010) for x, _, z in POSTS]
add("AR-338", "Tray pilot", "posts",
    [rod((0, .179, 0), Y, .027, .010), kit.hexa((0, .206, 0), Y, .044, .044),
     rod((0, .250, 0), Y, .043, .015), rod((0, .293, 0), Y, .007, .015, r2=.010)],
    "takes the weight before the seals meet", "M20 thread in bridge, M12 core for tray",
    "its thread", way=[(0, .12, 0)], at=POSTS,
    cut=[rod((0, .261, 0), Y, .040, .006)], tool="ring spanner",
    mat="ochre", apart=(0, .40, 0))

# Socket sleeves. The thread starts behind the face packing. The seal in
# the mouth is held in a recessed bore with a narrow retaining lip.
sockets = [(x, 0, -t) for x, t in TRAY]
add("AR-339", "Tray face packing", "pack",
    [rod((0, .206, 0), Y, .003, .026, .021)],
    "seals the thread shoulder", "trapped by the socket", "grease",
    at=sockets, way=[(0, .13, 0)], mat="rubber", made="fibre rubber", carry="pocket",
    apart=(0, .33, 0))
add("AR-340", "Oil socket", "sockets",
    [rod((0, .193, 0), Y, .016, .021, .0112), kit.hexa((0, .209, 0), Y, .041, .053)],
    "accepts a tray spigot", "pipe thread in the bridge", "its thread",
    cut=[rod((0, .208, 0), Y, .044, .0112), rod((0, .235, 0), Y, .006, .014)],
    at=sockets, way=[(0, .13, 0)], mat="steel", tool="ring spanner", apart=(0, .455, 0))
# Rings squeeze into the groove before pulling the tray.
add("AR-341", "Oil lip", "lips",
    [rod((0, .235, 0), Y, .006, .014, .011)], "wipes and seals the incoming tray pipe",
    "mouth groove", "its spring", at=sockets, way=[(0, .08, 0)],
    mat="rubber", made="nitrile rubber", carry="pocket", apart=(0, .54, 0))

# Dry connector at the bottom of the bridge.
PLUG = (0, .250, -4.143)
manifold.cut.append(rod((0, .134, PLUG[2]), Y, .074, .029))
socket = add("AR-342", "Valve contact block", "socket",
             [rod((0, .206, PLUG[2]), Y, .044, .054),
              rod((0, .151, PLUG[2]), Y, .055, .0288)],
             "keyed power and data to the tray", "two M8 and a close pilot",
             "friction in the bore", way=[(0, .18, 0)],
             cut=kit.contacts(PLUG, neg(Y), .008, play=.0005),
             mat="ochre", made="ceramic and copper",
             ready="insulated five-pole connector potted against oil", apart=(0, .405, -.08))
screws("contact", "socket", [(x, .240, PLUG[2]) for x in (-.044, .044)], neg(Y),
       8, .050, "hold the keyed connector", [socket, manifold], sunk=True, apart=(0, .48, -.08))

# The two dowels carry the frame load across the flange while the player
# turns the cart for the eight screws. Leave a full 160 bore through.
WRIST_HOLES = [polar(.400, a) for a in range(0, 360, 30)]
for x, _ in WRIST:
    manifold.cut.append(rod((x, TROUGH, -4.211), Z, .004, .014))
add("AR-343", "Wrist gallery seal", "heel",
    [rod((0, TROUGH, -4.210), Z, .003, .014, .007)],
    "seals the oil path into the wrist", "flange seat", "grease",
    at=[(x, 0, 0) for x, _ in WRIST], way=[(0, 0, -.09)],
    mat="rubber", made="nitrile rubber", carry="pocket", apart=(0, .26, -.045))
PEG = [(x, .003, -4.230) for x in (-.21, .21)]
for rail, (x, y, _) in zip(rails, PEG):
    rail.cut.append(rod((x, y, -4.211), Z, .024, .009))
add("AR-344", "Heel dowel", "heel",
    [rod(O, Z, .040, .009)], "locates flange and takes shear", "driven fit",
    "first tap starts it", at=PEG, way=[(0, 0, -.085)], mat="steel", carry="pocket",
    tool="mallet", apart=(0, 0, -.076))
holes = [rod((x, y, -4.251), Z, .033, .008) for x, y in WRIST_HOLES]
holes += [rod((x, y, -4.232), Z, .024, .0092) for x, y, _ in PEG]
for x, y in WRIST:
    # Dogleg round the cable bore. The inboard straight drilling
    # would open into the centre hole at its tangent.
    path = [(x, TROUGH, -4.230)]
    if x > -.10:
        path += [(-.110, .074, -4.230), (-.110, -.060, -4.230)]
    path += [(x, y, -4.230)]
    holes += kit.pipe(path, .007)
    holes.extend([rod((x, TROUGH, -4.209), neg(Z), .028, .007),
                  rod((x, y, -4.251), Z, .021, .0112),
                  rod((x, y, -4.231), Z, .008, .007)])
FLANGE = add("AR-345", "Wrist seat", "flange",
             [rod((0, 0, -4.250), Z, .040, .435, .080, m=60)],
             "supports the wrist and turns two oil feeds", "two pilots and eight bolts",
             "cart end jack", way=[(0, 0, -.22)], cut=holes,
             tool="hoist", carry="crane", made="cast steel", apart=(0, 0, -.18))
screws("seat", "seat", [(x, y, -4.228) for x in (-.210, .210)
                        for y in (-.233, -.106, .081, .166)], Z, 20, .055,
       "fix wrist seat to rails and bridge", [FLANGE, manifold]+rails,
       sunk=True, apart=(0, 0, -.29))

# The cooler has two identical cantilevers with tapped end plates. All
# bracket screws go in from outside before the heat exchanger arrives.
BEAMS = [3.835, 4.144]
beam = add("AR-346", "Cooler arm", "arms",
           [box(.250, .280, -.221, .095, -.026, .026),
            box(.280, .610, -.076, -.050, -.026, .026),
            box(.610, .640, -.193, .067, -.026, .026)],
           "hangs cooler outside the moving cage", "four M12 per arm",
           "cart arm clamp", way=[(.34, 0, 0)], mat="frame", carry="two-hand",
           at=[(0, 0, -t) for t in BEAMS],
           cut=[rod((.614, y, 0), X, .027, .006) for y in (-.151, .025)],
           apart=(.24, 0, -.04))
B_Y = (-.196, -.130, .005, .071)
# This piece is repeated by offset. Cut it in its own local coordinates.
beam.cut += [rod((.249, y, 0), X, .032, .0066) for y in B_Y]
screws("arms", "armbolts", [(.280, y, -t) for y in B_Y for t in BEAMS], neg(X),
       12, .055, "clamp cooler arm at the rail", [rails[1]], apart=(.34, 0, -.04))
# Paired steel oil lines with union threads and replaceable face seals.
outlets = [(0, TROUGH, -t) for t in COOLER]
add("AR-347", "Cooler seal", "unions",
    [rod((.250, 0, 0), X, .003, .021, .012)],
    "seals rail end of the cooler tube", "squeezed by pipe shoulder", "grease",
    at=outlets, way=[(.13, 0, 0)], mat="rubber", made="nitrile rubber",
    carry="pocket", apart=(.17, .26, 0))
add("AR-348", "Cooler pipe", "unions", [
    rod((.228, 0, 0), X, .412, .012, .007),
    kit.hexa((.253, 0, 0), X, .020, .043),
    rod((.599, 0, 0), X, .041, .023, .0112)],
    "moves oil to and from the pump", "M24 thread into bridge", "first turns of thread",
    at=outlets, way=[(.43, 0, 0)],
    cut=[rod((.250, 0, 0), X, .03, .007), rod((.610, 0, 0), X, .031, .0112),
         rod((.624, 0, 0), X, .006, .014)],
    mat="steel", tool="open spanner", apart=(.29, .26, 0))
add("AR-349", "Cooler lip", "cooler",
    [rod((.624, 0, 0), X, .006, .014, .011)],
    "seals the cooler spigot", "groove in the pipe mouth", "its spring",
    at=outlets, way=[(.065, 0, 0)], mat="rubber", made="nitrile rubber",
    carry="pocket", apart=(.4, .26, 0))


def page(key, title, action, cue, sign):
    return Page(key, title, action, "cart", cue, sign)


pages = [
    page("eye", "Eye and heel", "crane", "Lower the eye and heel block.", "Two stops seated"),
    page("bushes", "Hose bushes", "thread", "Seat both hose bushes.", "Flush with the heel"),
    page("rails", "Side rails", "clamp", "Clamp both rails.", "Windows line up"),
    page("bolts", "Rail bolts", "bolt", "Tighten the rail bolts.", "Heads below the face"),
    page("pipe", "Elbow feed and return", "slide", "Fit both pipes.", "Flares touch the seals"),
    page("seals", "Front packings", "seal", "Fit the front seals.", "Two black rings"),
    page("bridge", "Valve bridge", "crane", "Lower the valve bridge.", "Both pilots enter"),
    page("bridgebolts", "Bridge bolts", "bolt", "Tighten the bridge bolts.", "Bridge flat"),
    page("posts", "Tray pilots", "thread", "Fit the four pilots.", "Noses level"),
    page("pack", "Face packings", "seal", "Seat the four packings.", "Four black seats"),
    page("sockets", "Oil sockets", "thread", "Wind in the oil sockets.", "Packings trapped"),
    page("lips", "Socket lips", "press", "Seat each lip seal.", "Four rings snap open"),
    page("socket", "Tray connector", "plug", "Fit the tray socket.", "Keyway up"),
    page("heel", "Dowel seats", "mallet", "Fit the seals and dowels.", "Both pins half in"),
    page("flange", "Wrist seat", "jack", "Slide the flange onto the dowels.", "Gap closes"),
    page("seat", "Flange bolts", "bolt", "Tighten the seat bolts.", "Heads clear the face"),
    page("arms", "Cooler arms", "clamp", "Clamp both arms.", "Two feet align"),
    page("armbolts", "Arm bolts", "bolt", "Secure the cooler arms.", "Clamp opens"),
    page("unions", "Pump lines", "thread", "Fit the pump lines.", "Shoulders against seals"),
    page("cooler", "Cooler lips", "snap", "Seat both cooler seals.", "Lips open in both sockets"),
]

SUB = Sub("frame", "Forearm frame", (331, 379), (-.435, .640, -.435, .435, -4.25, -3.06),
          pages, P, fits=[("AR-340", "AR-341", "compress ring into mouth until groove"),
                          ("AR-348", "AR-349", "compress ring into mouth until groove")],
          view=(45, 16), down={"cart": neg(Y)})


# Assembly interlocks, shared by the future mast and tray controls.
# A step changes the command only if every named confirmation is present.
# Both seat confirmations refer to *actual* positions, not coil commands.
RAMS = {"two barrel pins", "two rod pins", "four ram hoses", "head hose",
        "rod hose", "isolator leads"}
SUPPORTED = {"load supported"}
SHUT = {"head isolator shut", "rod isolator shut"}
MAST = {"head breakaway mated", "rod breakaway mated"}
OFF = {"head breakaway shut", "rod breakaway shut"}
ARM = {"tray A", "tray B", "tray P", "tray T",
       "cooler P", "cooler T", "wrist A", "wrist B", "wrist rams sealed",
       "tray locked", "cooler fastened", "circuit filled"}
OPEN = {"head isolator open", "rod isolator open"}
# No connection to an incompletely assembled branch is needed on mast oil.
CHANGEOVER = {
    "dry": ("mast", SUPPORTED | RAMS | MAST | SHUT),
    "mast": ("vent", SUPPORTED | MAST | SHUT),
    "vent": ("release", SUPPORTED | MAST | SHUT | {"mast off", "both lines vented"}),
    "release": ("isolated", SUPPORTED | OFF | SHUT),
    "isolated": ("open", SUPPORTED | OFF | SHUT | ARM | RAMS | {"pump off"}),
    "open": ("pump", SUPPORTED | OFF | OPEN | ARM | RAMS),
}


def changeover(state, command, proved):
    """Ordered handover on support. Only mast and pump are powered states."""
    target, required = CHANGEOVER.get(state, (None, set()))
    if target is None or command != target or not required <= proved or (MAST & proved and OFF & proved):
        return state
    if SHUT & proved and OPEN & proved:
        return state
    return target


def oil_outputs(state):
    """Mast drive, arm valve coils, arm pump. Both drives stop in neutral."""
    return state == "mast", state in {"open", "pump"}, state == "pump"


if __name__ == "__main__":
    kit.main(SUB)
