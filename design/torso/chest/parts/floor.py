"""The cockpit's floor frame: what stands on the wheels and carries the cage. See hull.md.

Built on the track in front of the lift, on two low stands with wedges. Coordinates are the installed ones: there everything is 3.60 m further forward and 0.05 higher.
The frame's top is Z12.658; the floor plates (12 mm) lie on it inside |X| 0.58, the cage stands on it outside that.
"""
import sys
import kit, wheels
from kit import Page, Piece, box, bar, rod
from wheels import screw, IN, OUT, two

T, B = 12.658, 12.55                                           # top and bottom of the frame
UP, AX, AY, DOWN = (0, 0, 1), (1, 0, 0), (0, 1, 0), (0, 0, -1)
M = dict(mirror="x"); OVER = lambda d: (0, 0, d)
def hole(x, y, r, z0=12.50, z1=12.70, r2=0): return [rod((x, y, z0), UP, z1-z0, r, m=10)]+([rod((x, y, T-.012), UP, .03, r2, m=12)] if r2 else [])
def tubes(pts, r): return [rod(a, tuple(q-p for p, q in zip(a, b)), kit.math.dist(a, b), r, m=10) for a, b in zip(pts, pts[1:])]
W, G = -.40, .90                                               # middle of the rear and of the front corner
RAIL_AT = (-.20, -.05, .10, .45, .60, .75); EAR_AT = (-.20, -.05, .45, .60)     # rail holes about Y0.275, ear holes about Y0.20: so both rails and both ears are alike
SEAT = [(.20, -.28), (.20, .26)]; PEDAL = [(.25, .58), (.25, .84)]
FOOT = [(x, y) for x in (.61, .67) for y in (W-.1385, W+.1385, .85-.1385, .85+.1385)]              # threads for the cage's feet
STUD = [(.42, y) for y in (-.2615, .2125, .2475, .5875, .625, .90)]                  # quarter-turn studs of the plates
stud_holes = [c for x, y in STUD for s in (-1, 1) for c in hole(s*x, y, .006, 12.625)]

pages = [
    Page("f1", "Ends of the floor", "drop on and bolt", "floor", "Join the four corners to the two end beams first.", "Two beams on their stands, a corner casting dropped on each end. Look through the rear corners: the drive wheels will come down there."),
    Page("f2", "Side rails", "mallet", "floor", "Pin the side rails to the corners first.", "Four pins, and four loose corners become one frame as big as the cockpit."),
    Page("f3", "Cross beams", "hook in", "floor", "Hook in the two cross beams first.", "The beams the seat and the pedals will stand on."),
    Page("f4", "Ears", "nuts", "bench", "Fit the four mushroom studs to the ears first.", "Two long ears, each with two mushroom studs underneath: the cockpit will hang its weight on these.", waits=[]),
    Page("f5", "Ears on", "bolts", "floor", "Bolt the ears to the side rails first.", "Now you see how wide the cockpit is.", waits=["f3", "f4"]),
    Page("f6", "Front wheels", "slide and pin", "floor", "Slide the plain wheels under the front corners first.", "They hang two centimetres over the track.", waits=["f3"]),
    Page("f7", "Drives", "lower in and bolt", "floor", "Lower both drives into the rear corners first.", "The drives fill the rear corners: wheel below, motor lying in the floor. Both motor sockets face the seat.", waits=["f6"]),
    Page("f8", "Onto its wheels", "mallet", "floor", "Knock out the four wedges first.", "Four blows. The floor drops two centimetres and stands on its own wheels.", kind="move", waits=["f5", "f7"], extra=40),
    Page("f9", "Battery", "drop in and clamp", "floor", "Fit the battery first.", "Four blocks in a tray, joined into one by three copper links."),
    Page("f10", "Drive cables", "plug", "floor", "Plug in both drive cables first.", "Two drive boxes blink. One cable each to the rear, one lead each to the side walls."),
    Page("f11", "Brake release", "hook on", "floor", "Hook on both release wires first.", "One red handle in the middle, a wire to each brake."),
    Page("f12", "First roll", "pull and push", "floor", "Pull the red handle and push the floor along the track first.", "Hold the handle and it rolls with one hand. Let go and it stops dead.", kind="test", extra=30),
    Page("f13", "Floor plates", "quarter turn", "floor", "Lay the three floor plates first.", "Everything you built goes out of sight, except the hatch."),
    Page("f14", "Floor hatch", "snap shut", "floor", "Shut the floor hatch first.", "The handle and the battery stay in reach under one lid."),
]
def yb(s, a, b): return min(s*a, s*b), max(s*a, s*b)

rear_corner = [box(.345, .70, W-.15, W-.127, B, T), box(.345, .70, W+.127, W+.15, B, T), box(.325, .345, W-.15, W+.15, B, T), box(.345, .555, W-.127, W+.127, B, B+.006)]
rear_corner += [box(.345, .70, *sorted((W+s*.097, W+s*.127)), B, 12.60) for s in (-1, 1)]+[box(.285, .325, W-.10, W+.10, 12.60, T)]
front_corner = [box(.50, .572, .80, 1.00, B, T), box(.632, .70, .80, 1.00, B, T), box(.572, .632, .80, 1.00, 12.60, T), box(.572, .588, .80, 1.00, B, 12.5645), box(.622, .632, .80, 1.00, B, 12.5645), box(.46, .50, .83, .97, 12.60, T)]
hatch_z, HY, HX = (12.658, 12.67), (.315, .525), .20            # the hatch opening
TRAY = (.30, .304, .536)

pieces = [
    Piece("CH-451", "Ear", "f4", [box(.70, .72, -.40, .80, 12.50, 12.60), box(.72, .92, -.40, .80, 12.50, 12.525)]+[box(.72, .90, y-.006, y+.006, 12.525, 12.595) for y in (-.392, .05, .35, .792)], "Carries the cockpit on its mounts", "Four bolts to the side rail", "Lies on the bench",
          cut=[rod((.69, y, 12.575), AX, .04, .008, m=10) for y in EAR_AT]+[rod((.82, y, 12.49), UP, .05, .008) for y in (-.30, .70)], way=[OVER(.2)], carry="two-hand", made="welded aluminium", mat="dark", apart=OUT(.42), **M),
    Piece("CH-452", "Mushroom stud", "f4", [rod((.82, -.30, 12.47), UP, .008, .015), rod((.82, -.30, 12.478), UP, .022, .009), rod((.82, -.30, 12.50), UP, .042, .008)], "The mount's latch closes on its head", "Thread M16, nut on top", "Its shoulder under the ear", way=[OVER(-.12)], at=((0, 0, 0), (0, 1.0, 0)), mat="yellow", made="hardened steel", carry="pocket", apart=(.42, 0, -.16), **M),
    Piece("W-16@ear", "Washer M16", "f4", [rod((.82, -.30, 12.525), UP, .003, .015, .0083)], "Spreads the nut's load", "Under the nut", "Its own weight", way=[OVER(.1)], at=((0, 0, 0), (0, 1.0, 0)), mat="steel", carry="pocket", apart=(.42, 0, .10), **M),
    Piece("N-16", "Nut M16", "f4", [rod((.82, -.30, 12.528), UP, .013, .0135, .0083, m=6)], "Holds the mushroom stud", "Thread M16", "Its thread", way=[OVER(.1)], at=((0, 0, 0), (0, 1.0, 0)), mat="yellow", tool="torque wrench", carry="pocket", apart=(.42, 0, .15), **M),

    Piece("CH-453", "Rear beam", "f1", [box(-.285, .285, -.55, -.53, B, T), box(-.285, .285, -.31, -.25, B, T), box(-.285, .285, -.53, -.31, 12.643, T), box(-.325, -.285, -.51, -.29, B, 12.5995), box(.285, .325, -.51, -.29, B, 12.5995)], "Ties the rear corners; carries the back of the seat", "Bolted under both rear corners", "Lies on the rear stand",
          cut=[c for x, y in SEAT[:1] for s in (-1, 1) for c in hole(s*x, y, .006, 12.62)]+[c for s in (-1, 1) for y in (-.45, -.35) for c in hole(s*.305, y, .006)]+[rod((s*.05, -.32, 12.60), AY, .10, .008) for s in (-1, 1)]+[box(*sorted((s*.28, s*.33)), -.404, -.396, 12.594, 12.61) for s in (-1, 1)], way=[OVER(.3)], carry="two-hand", made="aluminium", apart=(0, -.28, 0)),
    Piece("CH-454", "Front beam", "f1", [box(-.46, .46, .98, 1.00, B, T), box(-.46, .46, .80, .87, B, T), box(-.46, .46, .87, .98, 12.643, T), box(-.50, -.46, .80, 1.00, B, 12.5995), box(.46, .50, .80, 1.00, B, 12.5995)], "Ties the front corners; carries the front of the pedals and the door sill", "Bolted under both front corners", "Lies on the front stand",
          cut=[c for s in (-1, 1) for c in hole(s*.25, .84, .005, 12.62)]+[c for s in (-1, 1) for y in (.865, .935) for c in hole(s*.48, y, .006)]+stud_holes, way=[OVER(.3)], carry="two-hand", made="aluminium", apart=(0, .30, 0)),
    Piece("CH-455", "Rear corner", "f1", rear_corner, "Holds a drive; the cage's rear corner stands on it", "Two bolts to the rear beam", "Its lug lies on the beam, its foot on the stand", cut=[c for y in (-.45, -.35) for c in hole(.305, y, .0062, r2=.011)]+[c for x in (.528, .598) for s in (-1, 1) for c in hole(x, W+s*.111, .005, 12.56)]+[c for x, y in FOOT for c in hole(x, y, .005, 12.61)]
          +[rod((.488, y, 12.60), AY, .085, .0145) for y in (W+.09, W-.175)]+[rod((.32, W, wheels.ZM), AX, .03, .017)]+[box(.632, .71, *sorted((W+s*.10, W+s*.16)), 12.56, 12.594) for s in (-1, 1)]+[c for s in (-1, 1) for c in hole(.643, W+s*.1385, .010)]+stud_holes+hole(.42, W-.1385, .006, 12.625), way=[OVER(.3)], carry="two-hand", made="cast aluminium", apart=(.22, -.28, 0), **M),
    Piece("CH-456", "Front corner", "f1", front_corner, "Holds a plain wheel; the cage's front corner stands on it", "Two bolts to the front beam", "Its lug lies on the beam", cut=[c for y in (.865, .935) for c in hole(.48, y, .0062, r2=.011)]+[c for s in (-1, 1) for c in hole(.605, G+s*.06, .008)]+[c for x in (.61, .67) for y in (.8115, .9885) for c in hole(x, y, .005, 12.61)]+[box(.6325, .71, *sorted((G+s*.05, G+s*.11)), 12.56, 12.594) for s in (-1, 1)]+[c for s in (-1, 1) for c in hole(.643, G+s*.0885, .010)],
          way=[OVER(.3)], carry="two-hand", made="cast aluminium", apart=(.22, .30, 0), **M),
    Piece("H-12080@corner", "Screw M12×80", "f1", screw((.305, -.45, T-.012), DOWN, .08, .012), "Joins corner and end beam", "Threads in the beam", "Its thread", way=[OVER(.1)], at=((0, 0, 0), (0, .10, 0), (.175, 1.315, 0), (.175, 1.385, 0)), mat="yellow", tool="torque wrench", carry="pocket", apart=(.11, 0, .22), **M),

    Piece("CH-457", "Side rail", "f2", [box(.675, .70, -.249, .799, B, T), box(.60, .675, -.249, .799, B, 12.57), box(.60, .675, -.249, .799, 12.643, T), box(.634, .70, -.298, -.249, 12.562, 12.592), box(.634, .70, .799, .848, 12.562, 12.592)], "Joins rear and front; the ears hang on it, cables run in it", "Its two tongues in the corners' pockets, a pin through each", "Its tongues in the pockets",
          cut=[rod((.66, y, 12.575), AX, .05, .008, m=10) for y in RAIL_AT]+[c for y in (-.2615, .8115) for c in hole(.643, y, .010)]+[c for x in (.61, .67) for y in (-.1615, .7115) for c in hole(x, y, .005, 12.61)]+[c for y in (-.04, .25, .30, .59) for c in hole(.63, y, .005)]+[box(.595, .667, a, b, 12.62, 12.67) for a, b in ((-.076, -.004), (.214, .336), (.554, .626))]+[box(.605, .645, y-.02, y+.02, 12.62, 12.67) for y in (.09, .46)], way=[OUT(.30)], carry="two-hand", made="rolled aluminium", apart=OUT(.20), **M),
    Piece("D-20100", "Pin Ø20×100", "f2", [rod((.643, -.2615, T-.1005), UP, .10, .010, m=14)], "Locks rail and corner together", "Driven through rail and tongue", "Tight in its hole", way=[OVER(.14)], at=((0, 0, 0), (0, 1.073, 0)), mat="yellow", tool="mallet", carry="pocket", apart=(.20, 0, .22), **M),
    Piece("CH-458", "Cross beam", "f3", [box(-.60, .60, .20, .30, 12.643, T), box(-.60, .60, .20, .225, B, 12.643), box(-.60, .60, .275, .30, B, 12.643), box(-.29, -.16, .225, .275, 12.61, 12.643), box(.16, .29, .225, .275, 12.61, 12.643), box(-.665, -.60, .215, .285, 12.5705, 12.60), box(.60, .665, .215, .285, 12.5705, 12.60), box(-.30, .30, .188, .312, B, 12.5535)], "Carries the front of the seat, or the back of the pedals", "Its ends sit inside the side rails, one screw each",
          "Its ends in the rails", cut=[c for s in (-1, 1) for x in ((.20, .006), (.25, .005)) for y in (.26, .24) for c in hole(s*x[0], y, x[1], 12.615)]+[rod((s*x, .19, 12.59), AY, .12, r) for s in (-1, 1) for x, r in ((.05, .008), (.24, .014))]+[c for s in (-1, 1) for c in hole(s*.63, .25, .005)]+[rod((s*.10, .19, 12.60), AY, .12, .003) for s in (-1, 1)]+[c for s in (-1, 1) for y in (.2125, .2475, .285) for c in hole(s*.42, y, .006, 12.625)],
          way=[OVER(.2)], at=((0, 0, 0), (0, .34, 0)), carry="two-hand", made="aluminium", apart=OVER(.0)),
    Piece("H-10040@beam", "Screw M10×40", "f3", screw((.63, .25, 12.60), DOWN, .04, .010), "Holds the cross beam's end", "Threads in the side rail", "Its thread", way=[OVER(.1)], at=((0, 0, 0), (0, .34, 0)), mat="yellow", tool="torque wrench", carry="pocket", apart=OVER(.18), **M),

    Piece("W-16", "Washer M16", "f5", [rod((.72, EAR_AT[0], 12.575), AX, .003, .015, .0083)], "Spreads the load", "Under the screw's head", "On the screw", way=[OUT(.1)], at=[(0, y-EAR_AT[0], 0) for y in EAR_AT], mat="steel", carry="pocket", apart=OUT(.60), **M),
    Piece("H-16040", "Screw M16×40", "f5", screw((.723, EAR_AT[0], 12.575), (-1, 0, 0), .04, .016), "Holds the ear", "Threads in the side rail", "Its thread", way=[OUT(.1)], at=[(0, y-EAR_AT[0], 0) for y in EAR_AT], mat="yellow", tool="torque wrench", carry="pocket", apart=OUT(.68), **M),
    Piece("D-16080", "Pin Ø16×80", "f6", [rod((.605, G-.06, T-.081), UP, .08, .008, m=14)], "Locks a plain wheel under its corner", "Dropped through corner and wheel bracket; the cage's foot covers it", "Its own weight", way=[OVER(.12)], at=((0, 0, 0), (0, .12, 0)), mat="yellow", carry="pocket", apart=(.22, .30, .22), **M),
    Piece("H-10040@drive", "Screw M10×40", "f7", screw((.528, W-.111, 12.625), DOWN, .04, .010, .010), "Holds a drive", "Threads in the rear corner", "Its thread", way=[OVER(.1)], at=[(x, y, 0) for x in (0, .07) for y in (0, .222)], mat="yellow", tool="torque wrench", carry="pocket", apart=(.22, -.28, .22), **M),

    Piece("CH-461", "Battery tray", "f9", [box(-.30, .30, .304, .536, 12.554, 12.557), box(-.30, .30, .304, .307, 12.557, 12.64), box(-.30, .30, .533, .536, 12.557, 12.64), box(-.303, -.30, .304, .536, 12.554, 12.655), box(.30, .303, .304, .536, 12.554, 12.655), box(-.13, .13, .4085, .4115, 12.557, 12.58)], "Holds battery, drive boxes and handle", "Two screws into the rear cross beam", "Its floor on the cross beams' lower edges",
          cut=[rod((s*x, .29, 12.59), AY, .03, r) for s in (-1, 1) for x, r in ((.05, .008), (.24, .014))]+[rod((s*.295, .46, 12.60), (s, 0, 0), .02, .009) for s in (-1, 1)]+[rod((s*.10, .29, 12.60), AY, .03, .003) for s in (-1, 1)], way=[OVER(.15)], carry="hand", made="sheet steel", mat="dark", apart=OVER(.30)),
    Piece("H-06016@tray", "Screw M6×16", "f9", screw((.10, .307, 12.60), (0, -1, 0), .016, .006), "Holds the battery tray", "Threads in the cross beams", "Its thread", way=[(0, .03, .12), (0, .03, 0)], mat="yellow", tool="torque wrench", carry="pocket", apart=(.05, 0, .42), **M),
    Piece("CH-462", "Battery block", "f9", [box(.005, .125, .345, .407, 12.557, 12.63), *[rod((x, .375, 12.63), UP, .006, .005, m=10) for x in (.025, .105)]], "Drives the cockpit until it is plugged into the robot", "Clamped by the strap", "The tray's ribs", way=[OVER(.12)], at=((0, 0, 0), (0, .068, 0)), mat="green", made="battery", ready="Sealed battery, 120 mm", carry="hand", apart=OVER(.46), **M),
    Piece("CH-463", "Copper link", "f9", [box(-.032, .032, .369, .381, 12.636, 12.639)], "Joins two battery blocks", "Pushed on the blocks' posts, the strap holds it down", "Its springy ends", way=[OVER(.1)], at=((0, 0, 0), (0, .068, 0)), mat="copper", made="copper", carry="pocket", apart=OVER(.60)),
    Piece("CH-464", "Battery strap", "f9", [box(-.145, .145, .405, .414, 12.6395, 12.643), box(-.145, -.142, .405, .414, 12.557, 12.6395), box(.142, .145, .405, .414, 12.557, 12.6395)], "Holds blocks and links down", "Hooks in the tray, tightened by its own buckle", "Its hook", way=[OVER(.1)], mat="leather", made="woven strap", carry="pocket", apart=OVER(.74)),
    Piece("CH-465", "Drive box", "f10", [box(.18, .285, .33, .39, 12.5575, 12.62), rod((.2325, .322, 12.59), AY, .008, .012)], "Turns a stick's push into wheel speed", "Clips on the tray's floor", "Its clip", way=[OVER(.12)], mat="cockpit", made="aluminium", ready="Sealed electronics, 105 mm", carry="pocket", apart=(.10, 0, .44), **M),
    Piece("CH-466", "Drive cable", "f10", tubes([(.2325, .322, 12.59), (.2325, .12, 12.59), (.488, -.13, 12.60), (.488, -.316, 12.60)], .006)+[rod((.488, -.348, 12.60), AY, .032, .0125)], "Power from drive box to motor", "Plug with a quarter-turn collar", "The holes it is threaded through", mat="copper", made="copper in rubber", carry="pocket", apart=OVER(.18), **M),
    Piece("CH-467", "Side lead", "f10", tubes([(.135, .46, 12.60), (.615, .46, 12.60)], .005)+[box(.608, .642, .443, .477, 12.585, 12.656)], "Brings power to the side wall, and from the plug there back to the battery", "Snaps into the side rail; the cage's lead plugs in from above", "Its snap", mat="red", made="copper in rubber", carry="pocket", apart=(.10, 0, .26), **M),
    Piece("CH-468", "Release handle", "f11", [box(-.055, .055, .322, .336, 12.628, 12.642), rod((-.05, .329, 12.60), UP, .028, .004), rod((.05, .329, 12.60), UP, .028, .004), box(-.056, .056, .324, .334, 12.592, 12.602)], "Frees both brakes at once", "Slides up in two eyes of the tray", "Its spring", way=[OVER(.12)], mat="red", carry="pocket", apart=(0, -.16, .46)),
    Piece("CH-469", "Release wire", "f11", tubes([(.05, .3235, 12.59), (.05, -.36, 12.60), (.09, -.40, 12.599), (.382, -.40, 12.599)], .0025)+[rod((.382, -.40, 12.599), AX, .0035, .005)], "Pulls the brake's ring", "Hook on the ring, nipple in the handle", "Its hook", mat="steel", made="steel wire in a sleeve", carry="pocket", apart=OVER(.18), **M),

    Piece("CH-471", "Rear floor plate", "f13", [box(-.58, .58, -.43, .225, *hatch_z)], "The floor behind and under the seat", "Quarter-turn studs", "Lies on the frame", cut=[c for x, y in SEAT[:1] for s in (-1, 1) for c in hole(s*x, y, .0065)]+stud_holes[:0]+[c for x, y in STUD[:2] for s in (-1, 1) for c in hole(s*x, y, .007)], way=[OVER(.25)], carry="two-hand", made="ribbed aluminium", mat="cockpit", apart=OVER(1.15)),
    Piece("CH-472", "Middle floor plate", "f13", [box(-.58, -HX, .225, .60, *hatch_z), box(HX, .58, .225, .60, *hatch_z), box(-HX, HX, .225, HY[0], *hatch_z), box(-HX, HX, HY[1], .60, *hatch_z)], "The floor round the hatch", "Quarter-turn studs", "Lies on the frame", cut=[rod((0, .5335, 12.60), UP, .10, .0065)]+[c for s in (-1, 1) for c in hole(s*.20, .26, .0065)+hole(s*.25, .58, .0055)]+[c for x, y in STUD[2:4] for s in (-1, 1) for c in hole(s*x, y, .007)], way=[OVER(.25)], carry="two-hand", made="ribbed aluminium", mat="cockpit", apart=OVER(1.15)),
    Piece("CH-473", "Front floor plate", "f13", [box(-.58, .58, .60, .92, *hatch_z)], "The floor under the pedals and the step in", "Quarter-turn studs", "Lies on the frame", cut=[c for s in (-1, 1) for c in hole(s*.25, .84, .0055)]+[c for x, y in STUD[4:] for s in (-1, 1) for c in hole(s*x, y, .007)], way=[OVER(.25)], carry="two-hand", made="ribbed aluminium", mat="cockpit", apart=OVER(1.15)),
    Piece("CH-474", "Quarter-turn stud", "f13", [rod((*STUD[0], 12.63), UP, .040, .0058, m=10), rod((*STUD[0], 12.67), UP, .003, .012, m=12)], "Holds a floor plate", "Quarter turn; a cross pin catches under the frame", "Its own spring", way=[OVER(.1)], at=[(x-STUD[0][0], y-STUD[0][1], 0) for x, y in STUD], mat="yellow", carry="pocket", apart=OVER(1.30), **M),
    Piece("CH-478", "Pedal socket", "f14", [box(-.018, .018, .5265, .541, 12.67, 12.720), rod((0, .5335, 12.645), UP, .03, .006)], "The pedals' lead plugs in here", "Snaps into the floor plate", "Its catch", way=[OVER(.2)], carry="pocket", mat="brass", made="brass and nylon", ready="Sealed socket, 75 mm", apart=OVER(1.45)),
    Piece("CH-475", "Hatch seal", "f14", [box(-HX+.001, HX-.001, HY[0]+.001, HY[0]+.012, 12.652, 12.6585), box(-HX+.001, HX-.001, HY[1]-.012, HY[1]-.001, 12.652, 12.6585), box(-HX+.001, -HX+.012, HY[0]+.012, HY[1]-.012, 12.652, 12.6585), box(HX-.012, HX-.001, HY[0]+.012, HY[1]-.012, 12.652, 12.6585)], "Keeps spills off the battery", "Pressed on the plate's edge", "Its grip", way=[OVER(.1)], cut=[box(HX-.0125, HX, .413, .427, 12.65, 12.6576), box(-HX, -HX+.0125, .413, .427, 12.65, 12.6576)], mat="rubber", made="rubber", carry="pocket", apart=OVER(1.28)),
    Piece("CH-476", "Hatch lid", "f14", [box(-HX+.002, HX-.002, HY[0]+.002, HY[1]-.002, 12.6585, 12.67)], "Closes over handle and battery", "Two turn latches", "Lies on its seal", cut=[c for s in (-1, 1) for c in hole(s*.17, .42, .010)], way=[OVER(.2)], carry="hand", made="ribbed aluminium", mat="ochre", apart=OVER(1.42)),
    Piece("CH-477", "Hatch latch", "f14", [rod((.17, .42, 12.6585), UP, .0115, .0098, m=14), box(.165, .205, .414, .426, 12.6475, 12.6575), rod((.17, .42, 12.6575), UP, .001, .008, m=10)], "Locks the lid with half a turn of a coin or a finger", "Turns in the lid; its tongue goes under the floor plate", "Its spring clip", way=[OVER(.06)], mat="yellow", carry="pocket", apart=OVER(1.56), **M),
]
MOUNTS = [box(min(s*a, s*b), max(s*a, s*b), y+c, y+d, 12.40, 12.50) for s in (-1, 1) for y in (-.30, .70) for a, b, c, d in ((.74, .80, -.08, .08), (.84, .90, -.08, .08), (.80, .84, -.08, -.02), (.80, .84, .02, .08))]      # each with its mouth for the stud
fits = [("CH-466", "CH-465", "plug in its socket"), ("CH-469", "CH-468", "wire's nipple in the handle"), ("CH-477", "CH-476", "goes in tilted, tongue first"), ("CH-477", "CH-475", "its tongue goes in through the seal's notch"), ("CH-477", "CH-472", "goes in tilted, tongue first")]
SUB = kit.Sub("floor", "Cockpit floor", (451, 479), (-.92, .92, -.56, 1.0, 12.46, 12.725), pages, pieces, fits=fits, fixed=wheels.TRACK+MOUNTS, mount=wheels.RIDE, view=(35, 30))

def cross(a, ways, b, fits=()):
    """Pieces of one file against pieces of another: where they end up, and along each group's way in."""
    bad, seen = [], set()
    for q in a:
        for o in [*kit._steps([*ways(q), (0, 0, 0)]), (0, 0, 0)]:
            for r in b:
                k = (q.key, r.key)
                if k in seen or frozenset(k) in fits: continue
                v = kit.meet(q, r, o, 300)
                if v: seen.add(k); bad.append(f"{k[0]} {q.piece.name} cuts {v*1000:.0f} mm or more into {k[1]} {r.piece.name}, {[round(x, 3) for x in o]} from its place")
    return bad
def wheels_in():
    before = [q for p in pieces if p.page in ("f1", "f2", "f3", "f4", "f5") for q in p.placed]; ws = [q for p in wheels.pieces for q in p.placed]; ok = {frozenset(("CH-469", "CH-426"))}         # the wire hooks through the ring
    bad = cross([q for q in ws if q.lo[1] > .5], lambda q: [(0, .35, 0)], before)+cross([q for q in ws if q.lo[1] < .5], lambda q: [(0, 0, .32)], before)
    bad += cross([q for p in pieces if p.pn not in ("CH-466", "CH-469") for q in p.placed], lambda q: [], ws)+cross([q for p in pieces if p.pn in ("CH-466", "CH-469") for q in p.placed], lambda q: [], ws, ok)
    print("  Wheels against the floor, on their way in and in place: "+("clear" if not bad else ""), *(f"  FAIL {b}" for b in sorted(set(bad))), sep="\n"); return bad
def pictures():
    import os
    from PIL import Image
    S = os.environ.get("SCRATCH", "/tmp"); kit.draw(SUB, os.path.join(kit.HERE, "floor-apart.jpg"), 1, view=(35, 34), size=(1700, 1350), fit=.68, title="The cockpit's floor, pulled apart")
    late = ("f13", "f14"); both = lambda ps, t: kit.Sub("floor", t, SUB.numbers, SUB.room, [], ps); ims = []
    for f, sub, view in (("a", both([p for p in pieces if p.page not in late]+wheels.pieces, "On its wheels, before the floor plates"), (35, 38)), ("b", both(pieces+wheels.pieces, "Finished"), (35, 38))):
        kit.draw(sub, f"{S}/floor-{f}.jpg", 0, view=view, size=(1100, 800), names=False, fit=.92); ims.append(Image.open(f"{S}/floor-{f}.jpg"))
    page = Image.new("RGB", (1100, 1600)); [page.paste(im, (0, 800*i)) for i, im in enumerate(ims)]; page.save(os.path.join(kit.HERE, "floor-together.jpg"), quality=88)
if __name__ == "__main__":
    if "draw" in sys.argv: pictures(); sys.argv.remove("draw")
    wheels_in(); kit.main(SUB)
