"""The cockpit's cage, panels and padding, built on the finished floor. See hull.md.

Three layers in the wall: frame |X| 0.60..0.68, panels outside it to 0.70, padding inside it to 0.58; the same behind, in front and in the roof.
Coordinates are the installed ones; it is built 3.60 m further forward and 0.05 higher. Front and rear corners are alike, turned round.
"""
import sys
import floor, kit, wheels
from kit import Page, Piece, Placed, box, rod
from floor import tubes, UP, AX, AY, DOWN, FOOT
from wheels import screw, IN, OUT

M = dict(mirror="x"); OVER = lambda d: (0, 0, d); T = 12.658; MID = .225          # MID: the middle of the cockpit, front to back
def quad(p, at=((0, 0, 0),)):
    """Four alike, one per corner: turned about the cockpit's middle."""
    p.placed = [Placed(p, (o[0]*fx, (0 if fy > 0 else 2*MID)+o[1]*fy, o[2]), (fx, fy, 1)) for o in at for fx in (1, -1) for fy in (1, -1)]; return p
def ends(p):
    """Front and rear alike."""
    p.placed = [Placed(p, (0, 0 if fy > 0 else 2*MID, 0), (1, fy, 1)) for fy in (1, -1)]; return p
def slot_side(z): return [box(.59, .657, -.447, -.41, z+.025, z+.085), box(.61, .657, -.434, -.41, z-.005, z+.085)]                # hook slots of a corner post
def slot_end(z): return [box(.59, .614, -.495, -.41, z+.025, z+.105), box(.61, .64, -.435, -.41, z+.025, z+.105), box(.59, .614, -.495, -.433, z-.005, z+.085)]
HOOK = lambda s, y0, y1, z: box(min(s*.60, s*.635), max(s*.60, s*.635), y0, y1, z, z+.05)
LOW, MIDZ = 12.79, 13.58; FAN = 14.30; BOWS = (-.50, -.02, .47, .95); STAN = (-.22, .67); LAMP = .47
TO_DOOR = [(.017, .955, 14.468), (.10, .955, 14.60), (.10, .9125, 14.64), (.10, .895, 14.69)]                      # the roof lead's end, through the hollow lintel to the door socket
def yr(r, y0, y1, r0=0, x=0, z=FAN, m=28): return rod((x, y0, z), AY, y1-y0, r, r0, m=m)

pages = [
    Page("c1", "Corner feet", "bolts", "floor", "Bolt down the four corner feet first.", "Four feet with a stub each. The rear ones bridge the drives.", waits=[], up=(0, 0, 1)),
    Page("c2", "Corner posts", "drop over and pin", "floor", "Pin the four corner posts first.", "Four posts, two metres tall: you stand inside your cockpit for the first time."),
    Page("c3", "Low walls", "hook in", "floor", "Hook in the low walls first.", "Every rail hooks into the posts and drops three centimetres to lock. The window sills have a groove for the screens."),
    Page("c4", "Door frame and top rails", "lower on", "floor", "Lower the top rails and the door lintel on first.", "The posts disappear into the top rails. The way in has its shape."),
    Page("c5", "Roof bows", "bolts", "floor", "Bolt down the four roof bows first.", "Eight screws lock everything below them. Shake a post: nothing moves."),
    Page("c6", "Seats and strikers", "screw in", "floor", "Screw on the hinge seats and strikers first.", "Everything the door and the screens will grip later."),
    Page("c7", "Side connectors", "ring and plug", "floor", "Fit both side connectors first.", "One big plug hole each side: the robot's power will come in here."),
    Page("c8", "Fan", "press on", "floor", "Fit the fan first.", "Flick the fan: it spins freely over your head."),
    Page("c9", "Lamp", "plug", "floor", "Plug in the lamp and the fan first.", "One lead runs from the lamp past the fan and down the rear wall."),
    Page("c10", "Light and air", "press", "floor", "Press the lamp first.", "The lamp comes on and the fan starts. The cockpit is alive, on its own battery.", kind="test", extra=12),
    Page("c11", "Lower panels", "hang on", "floor", "Hang the lower panels first.", "The frame disappears from the bottom up. Each panel's edge holds the next."),
    Page("c12", "Upper panels and roof", "lift on", "floor", "Lift on the upper panels and the roof first.", "From outside it is a hull now."),
    Page("c13", "Lock the panels", "quarter turn", "floor", "Turn all the panel studs first.", "A quarter turn each; the slots all stand level when they hold."),
    Page("c14", "Padding", "press on", "floor", "Press on the padding first.", "Cables and steel disappear, and it goes quiet."),
    Page("c15", "Stick rails and handles", "bolts", "floor", "Bolt on the stick rails first.", "The rails your sticks will stand on, and two handles to climb in by. Ready for the seat."),
]
stud = lambda pn, add, way: Piece(pn, "Panel stud", "c13", add, "Locks a panel", "Quarter turn; a cross pin catches behind the frame", "Its own spring", way=[way], mat="yellow", carry="pocket", apart=way)
SX = [(-.475, 12.95), (-.475, 13.90)]                          # side studs into the corner posts
pieces = [
    quad(Piece("CH-501", "Corner foot", "c1", [box(.58, .70, -.55, -.25, T, T+.02), box(.614, .666, -.516, -.434, T+.02, 12.778)], "Carries a corner post; bridges the drive or the plain wheel's pins below", "Four screws to the floor frame", "Lies on the frame", cut=[rod((x, y, 12.65), UP, .04, .0055) for x, y in FOOT if y < 0]+[rod((.60, -.475, 12.73), AX, .08, .006)],
         way=[OVER(.25)], made="cast aluminium", apart=(.10, -.12, .10))),
    quad(Piece("H-10050@foot", "Screw M10×50", "c1", screw((*FOOT[0], T+.02), DOWN, .05, .010), "Holds a corner foot", "Threads in the floor frame", "Its thread", way=[OVER(.1)], mat="yellow", tool="torque wrench", carry="pocket", apart=(.10, -.12, .24)), [(x-FOOT[0][0], y-FOOT[0][1], 0) for x, y in FOOT if y < 0]),
    quad(Piece("CH-502", "Corner post", "c2", [box(.60, .68, -.53, -.42, 12.6785, 14.55)], "Carries the roof; every wall rail hooks into it", "Over the foot's stub, one pin through", "The stub inside it", cut=[box(.612, .668, -.518, -.432, 12.66, 14.56), rod((.59, -.475, 12.73), AX, .10, .006)]+slot_side(13.20)+slot_end(LOW)+slot_end(MIDZ)+[rod((.66, y, z), AX, .03, .0055) for y, z in SX],
         way=[OVER(.35)], hands=True, carry="two-hand", made="aluminium tube", apart=(.10, -.12, .30))),
    quad(Piece("D-12080", "Pin Ø12×80", "c2", [rod((.60, -.475, 12.73), AX, .08, .006)], "Locks a post on its foot", "Driven through post and stub", "Tight in its hole", way=[OUT(.12)], mat="yellow", tool="mallet", carry="pocket", apart=(.30, -.12, .12))),
    Piece("CH-503", "Wall strut", "c3", [box(.60, .64, STAN[0]-.018, STAN[0]+.018, T+.01, 13.22), box(.60, .68, STAN[0]-.028, STAN[0]+.028, T, T+.01), box(.585, .599, STAN[0]-.028, STAN[0]+.028, 12.635, T+.01), box(.599, .60, STAN[0]-.028, STAN[0]+.028, T, T+.01), box(.612, .628, STAN[0]-.012, STAN[0]+.012, 13.22, 13.245)], "Holds up the window sill; carries the stick rail and the side connector",
          "Hooked on the side rail's edge, clamped by the window sill", "Its hook", cut=[rod((.622, STAN[0]-.05, 12.885), AY, .10, .008), rod((.59, STAN[0], 13.02), AX, .06, .005), rod((.62, STAN[0], 13.10), AX, .03, .003)], at=[(0, y-STAN[0], 0) for y in STAN], way=[OVER(.2)], made="aluminium", apart=OUT(.22), **M),
    Piece("CH-504", "Window sill", "c3", [box(.60, .68, -.4195, .8695, 13.22, 13.30)]+[box(.625, .655, *y, 13.20, 13.25) for y in ((-.445, -.4195), (.8695, .895))], "Bottom edge of the side window; its groove takes the side screen", "Hooks into two posts and drops", "Its hooks", cut=[box(.645, .665, -.40, .85, 13.28, 13.31)]+[box(.610, .630, y-.014, y+.014, 13.21, 13.247) for y in STAN]+[box(.668, .69, y-.022, y+.022, 13.235, 13.285) for y in (0, .45)],
          way=[(-.15, 0, .028), (0, 0, .028)], carry="two-hand", made="aluminium", apart=OUT(.34), **M),
    Piece("CH-505", "Rear rail", "c3", [box(-.5995, .5995, -.53, -.45, LOW, LOW+.08)]+[HOOK(s, -.49, -.436, LOW) for s in (-1, 1)], "Ties the rear posts; the rear panels hang on it", "Hooks into two posts and drops", "Its hooks", cut=[rod((s*.57, -.49, LOW-.01), UP, .10, .008) for s in (-1, 1)]+[box(s*.30-.022, s*.30+.022, -.54, -.518, LOW+.02, LOW+.07) for s in (-1, 1)],
          at=((0, 0, 0), (0, 0, MIDZ-LOW)), way=[(0, .15, .028), (0, 0, .028)], carry="two-hand", made="aluminium", apart=(0, -.38, .0)),
    Piece("CH-506", "Door sill", "c3", [box(-.5995, .5995, .935, .98, 12.68, 13.00)]+[b for s in (-1, 1) for b in (box(min(s*.58, s*.5995), max(s*.58, s*.5995), .886, .935, LOW, LOW+.05), HOOK(s, .886, .94, LOW))], "The step into the cockpit; ties the front posts", "Hooks into two posts and drops", "Its hooks", cut=[rod((s*x, .95, 12.94), AY, .04, .003) for s in (-1, 1) for x in (.342, .378)]+[box(*sorted((s*.52, s*.56)), .945, .97, 12.95, 13.01) for s in (-1, 1)]+[box(s*.30-.022, s*.30+.022, .968, .99, LOW+.02, LOW+.07) for s in (-1, 1)],
          way=[(0, -.15, .028), (0, 0, .028)], carry="two-hand", made="welded aluminium box", apart=(0, .34, 0)),

    Piece("CH-507", "Door jamb", "c4", [box(.48, .5995, .935, .98, 13.0005, 14.40), box(.521, .559, .946, .969, 12.955, 13.0005), box(.521, .559, .946, .969, 14.40, 14.445)], "Side of the way in", "A tongue in the door sill and one in the lintel", "Its tongue in the sill", cut=[rod((.53, .93, z), AY, .035, .004) for z in (13.53, 13.87)]+[rod((x, .95, 13.70), AY, .04, .0055) for x in (.50, .58)], way=[OVER(.2)], carry="two-hand", made="aluminium", apart=(0, .34, .16), **M),
    Piece("CH-508", "Top rail", "c4", [box(.60, .68, -.53, .98, 14.55, 14.65), box(.60, .68, -.41, .86, 14.465, 14.55), box(.614, .666, -.516, -.434, 14.50, 14.55), box(.614, .666, .884, .966, 14.50, 14.55)], "Ties the posts; top edge of the side window", "Its stubs in the posts, clamped by the roof bows", "Its stubs in the posts",
          cut=[rod((.64, y, 14.60), UP, .06, .005) for y in BOWS+tuple(2*MID-y for y in BOWS)]+[rod((.655, y+k, 14.46), UP, .03, .003) for y in (-.15, .60) for k in (-.034, .034)]+[rod((.65, MID, 14.60), AX, .04, .0055)], way=[OVER(.3)], carry="two-hand", made="aluminium", apart=(.12, 0, .42), **M),
    Piece("CH-509", "Door lintel", "c4", [box(-.598, .598, .935, .98, 14.40, 14.6495)], "Top of the way in; the door hangs on it", "Its slots over the jambs' tongues, trapped under the front roof bow", "The jambs' tongues", cut=[box(*sorted((s*.52, s*.56)), .945, .97, 14.39, 14.45) for s in (-1, 1)]+[rod((s*x, .945, 14.47), AY, .04, .005) for s in (-1, 1) for x in (.34, .42)]+[rod((s*.38, .945, z), AY, .04, .004) for s in (-1, 1) for z in (14.45, 14.49)]+[rod((s*.52, .95, 14.60), AY, .04, .0055) for s in (-1, 1)]+[yr(.0122, .93, .971, z=14.46)]+tubes(TO_DOOR[:3], .008),
          way=[OVER(.3)], carry="two-hand", made="aluminium", apart=(0, .34, .44)),
    Piece("CH-510", "Roof bow", "c5", [box(-.598, .598, BOWS[0]-.03, BOWS[0]+.03, 14.65, 14.73), box(-.68, -.598, BOWS[0]-.03, BOWS[0]+.03, 14.65, 14.67), box(.598, .68, BOWS[0]-.03, BOWS[0]+.03, 14.65, 14.67)], "Carries the roof and locks the whole cage", "One screw each end", "Lies on the top rails", cut=[rod((s*.64, BOWS[0], 14.64), UP, .04, .0055) for s in (-1, 1)]+[rod((s*.10, BOWS[0]-.04, 14.69), AY, .08, .008) for s in (-1, 1)]+[rod((s*.50, BOWS[0], 14.70), UP, .04, .0055) for s in (-1, 1)]
          +[rod((s*.035, BOWS[0]+k, 14.64), UP, .035, .003) for s in (-1, 1) for k in (0, .015)]+[rod((s*.50, BOWS[0]-.04, 14.69), AY, .04, .0055) for s in (-1, 1)], at=[(0, y-BOWS[0], 0) for y in BOWS], way=[OVER(.25)], carry="two-hand", made="aluminium", apart=OVER(.62)),
    Piece("H-10050@bow", "Screw M10×50", "c5", screw((.64, BOWS[0], 14.67), DOWN, .05, .010), "Holds a roof bow", "Threads in the top rail", "Its thread", at=[(0, y-BOWS[0], 0) for y in BOWS], way=[OVER(.1)], mat="yellow", tool="torque wrench", carry="pocket", apart=OVER(.76), **M),

    Piece("CH-511", "Hinge seat", "c6", [box(.30, .46, .98, 1.00, 14.43, 14.51)], "The inner door's hinge bolts on here", "Two screws to the lintel", "Its screws' holes, by hand", cut=[rod((x, .97, 14.47), AY, .04, .005) for x in (.34, .42)]+[c for z in (14.45, 14.49) for c in (rod((.38, .97, z), AY, .04, .004), rod((.38, .991, z), AY, .02, .0068))], way=[(0, .12, 0)], mat="steel", carry="pocket", apart=(0, .60, .44), **M),
    Piece("H-08030@hinge", "Screw M8×30", "c6", screw((.38, .9915, 14.45), (0, -1, 0), .030, .008), "Holds the hinge seat", "Threads in the lintel", "Its thread", at=((0, 0, 0), (0, 0, .04)), way=[(0, .1, 0)], mat="yellow", tool="torque wrench", carry="pocket", apart=(0, .74, .44), **M),
    Piece("CH-512", "Door striker", "c6", [box(.356, .364, .9885, 1.03, 12.92, 12.96), box(.332, .388, .9805, .9885, 12.915, 12.965)], "The inner door's bolt slides sideways through its hole", "Two screws to the door sill", "Held by hand", cut=[box(.35, .37, 1.005, 1.025, 12.93, 12.95)]+[rod((x, .97, 12.94), AY, .03, .003) for x in (.342, .378)],
          way=[(0, .1, 0)], mat="yellow", carry="pocket", made="hardened steel", apart=(0, .52, 0), **M),
    Piece("H-06025@door", "Screw M6×25", "c6", screw((.342, .9885, 12.94), (0, -1, 0), .025, .006), "Holds a door striker", "Threads in the door sill", "Its thread", at=((0, 0, 0), (.036, 0, 0)), way=[(0, .1, 0)], mat="yellow", tool="torque wrench", carry="pocket", apart=(0, .66, 0), **M),
    Piece("CH-513", "Window striker", "c6", [box(.64, .67, -.195, -.105, 14.45, 14.465), box(.648, .658, -.17, -.13, 14.418, 14.45)], "The side screen's catch swings up behind its blade", "Two screws up into the top rail", "Held up by hand", cut=[c for k in (-.034, .034) for c in (rod((.655, -.15+k, 14.44), UP, .04, .003), rod((.655, -.15+k, 14.44), UP, .0168, .0052))],
          at=((0, 0, 0), (0, .75, 0)), way=[OVER(-.12)], mat="steel", carry="pocket", apart=(.12, 0, .22), **M),
    Piece("H-06025@striker", "Screw M6×25", "c6", screw((.655, -.184, 14.4567), UP, .025, .006), "Holds a window striker", "Threads in the top rail", "Its thread", at=[(0, a+b, 0) for a in (0, .75) for b in (0, .068)], way=[OVER(-.1)], mat="yellow", tool="torque wrench", carry="pocket", apart=(.12, 0, .12), **M),

    Piece("CH-521", "Connector bracket", "c7", [box(.6405, .646, -.24, .69, 13.04, 13.16)], "Holds the side connector", "A screw into each wall strut", "Hooks on the struts", cut=[rod((.63, .20, 13.10), AX, .03, .0305)]+[rod((.63, y, 13.10), AX, .03, .0032) for y in STAN], way=[OUT(.15)], mat="dark", made="sheet steel", apart=OUT(.52), **M),
    Piece("H-06016@bracket", "Screw M6×16", "c7", screw((.646, STAN[0], 13.10), (-1, 0, 0), .016, .006), "Holds the connector bracket", "Threads in the wall strut", "Its thread", at=[(0, y-STAN[0], 0) for y in STAN], way=[OUT(.1)], mat="yellow", tool="torque wrench", carry="pocket", apart=OUT(.62), **M),
    Piece("CH-522", "Side connector", "c7", [rod((.646, .20, 13.10), AX, .010, .040), rod((.656, .20, 13.10), AX, .043, .036, .026), rod((.611, .20, 13.10), AX, .046, .030)], "The robot's power plugs in here once the cockpit is in place", "Ring nut behind the bracket", "Sits in the bracket", way=[OUT(.15)], mat="copper", made="copper and nylon", ready="Sealed connector, 88 mm", carry="pocket", apart=OUT(.70), **M),
    Piece("CH-523", "Ring nut", "c7", [rod((.632, .20, 13.10), AX, .008, .038, .030, m=8)], "Clamps the side connector", "Thread on the connector", "Its thread", way=[IN(.12)], mat="yellow", carry="pocket", apart=OUT(.44), **M),
    Piece("CH-586", "Suit socket", "c7", [rod((-.6105, .04, 12.79), (1, 0, 0), .010, .03), rod((-.6015, .04, 12.79), (1, 0, 0), .021, .012)], "The pilot's suit lead plugs in here, on the left", "Snaps into the wall panel", "Its catch", way=[(.12, 0, 0)], mat="brass", made="brass and nylon", ready="Sealed socket, 60 mm", carry="pocket", apart=(-.40, 0, 0)),
    Piece("CH-584", "Window socket", "c7", [rod((.6005, .20, 13.10), AX, .010, .045), rod((.5805, .225, 13.08), AX, .021, .012)], "The side screen's cable plugs in here", "Snaps on the back of the side connector", "Its catch", way=[IN(.12)], mat="brass", made="brass and nylon", ready="Sealed socket, 90 mm", carry="pocket", apart=OUT(.40), **M),
    Piece("CH-524", "Wall lead", "c7", tubes([(.621, .20, 13.066), (.621, .20, 12.95), (.66, .30, 12.90), (.66, .46, 12.80), (.625, .46, 12.70), (.625, .46, 12.685)], .005)+[box(.609, .641, .444, .476, 12.6565, 12.685)], "Joins the side connector to the side lead in the floor", "Two plugs that click", "Its plugs", mat="red", made="copper in rubber", carry="pocket", apart=OUT(.36), **M),

    Piece("CH-531", "Fan ring", "c8", [yr(.072, -.529, -.453, .066), yr(.0235, -.512, -.506)]+[kit.bar((0, -.509, FAN), (.068*a, -.509, FAN+.068*b), .008, .006, up=AY) for a, b in ((0, 1), (.87, -.5), (-.87, -.5))]+[b for s in (-1, 1) for b in (box(s*.035-.008, s*.035+.008, -.51, -.475, FAN+.063, 14.6495),)], "Holds the fan in the rear wall", "Hangs from the rear roof bow, two screws", "Held up by hand", cut=[rod((s*.035, -.485, 14.60), UP, .06, .0035) for s in (-1, 1)]+[box(s*.035-.009, s*.035+.009, -.496, -.47, 14.60, 14.638) for s in (-1, 1)],
          way=[(0, .15, -.02), (0, 0, -.02)], mat="dark", made="aluminium", apart=(0, -.62, .20)),
    Piece("H-06025@fan", "Screw M6×25", "c8", screw((.035, -.485, 14.638), UP, .025, .006), "Holds the fan ring", "Threads in the roof bow", "Its thread", way=[(0, .10, -.028), (0, 0, -.028)], mat="yellow", tool="torque wrench", carry="pocket", apart=(0, -.62, .30), **M),
    Piece("CH-532", "Fan motor", "c8", [yr(.022, -.506, -.474), yr(.003, -.474, -.455)], "Turns the fan", "Pressed into the ring's middle", "Its fit", way=[(0, .1, 0)], mat="green", made="steel and copper", ready="Sealed motor, 51 mm", carry="pocket", apart=(0, -.50, .20)),
    Piece("CH-533", "Fan rotor", "c8", [yr(.020, -.472, -.456)]+[kit.bar((.018*c, -.464, FAN+.018*s), (.062*c, -.464, FAN+.062*s), .022, .004, up=(.5*-s, .866, .5*c)) for i in range(5) for c, s in [(kit.math.cos(1.2566*i), kit.math.sin(1.2566*i))]], "Blows air over your head", "Pressed on the motor's shaft", "Its fit", cut=[yr(.003, -.48, -.45)], way=[(0, .1, 0)], mat="ochre", made="nylon", carry="pocket", apart=(0, -.40, .20)),

    Piece("CH-585", "Door socket", "c9", [yr(.020, .9205, .9345, z=14.46), yr(.012, .9345, .970, z=14.46)], "The main screen's cable plugs in here", "Snaps into the door lintel", "Its catch", way=[(0, -.12, 0)], mat="brass", made="brass and nylon", ready="Sealed socket, 50 mm", carry="pocket", apart=(0, .34, .26)),
    Piece("CH-541", "Lamp body", "c9", [rod((0, LAMP, 14.632), UP, .0178, .045)], "Holds the light; press the lens to switch it", "Two screws into a roof bow", "Held up by hand", cut=[rod((0, LAMP, 14.62), UP, .022, .031), *[rod((s*.035, LAMP, 14.60), UP, .06, .003) for s in (-1, 1)]], way=[OVER(-.12)], mat="dark", made="aluminium", carry="pocket", apart=(0, 0, .40)),
    Piece("H-06030@lamp", "Screw M6×30", "c9", screw((.035, LAMP, 14.632), UP, .030, .006), "Holds the lamp", "Threads in the roof bow", "Its thread", way=[OVER(-.1)], mat="yellow", tool="torque wrench", carry="pocket", apart=(0, 0, .30), **M),
    Piece("CH-542", "Light", "c9", [rod((0, LAMP, 14.632), UP, .010, .022)], "Lights the cockpit", "Snaps in the lamp body", "Its spring", way=[OVER(-.1)], mat="glass", made="glass", ready="Sealed light, 44 mm", carry="pocket", apart=(0, 0, .22)),
    Piece("CH-543", "Lens", "c9", [rod((0, LAMP, 14.606), UP, .0258, .047, .0445), rod((0, LAMP, 14.604), UP, .004, .047)], "Spreads the light; it is the switch too", "Quarter turn on the lamp body", "Its catch", way=[OVER(-.1)], mat="glass", made="frosted plastic", carry="pocket", apart=(0, 0, .12)),
    Piece("CH-544", "Roof lead", "c9", tubes(TO_DOOR+[(.10, LAMP, 14.69), (.10, -.45, 14.69), (.10, -.46, 14.66), (.10, -.46, 14.62), (.10, -.49, 14.42), (.57, -.49, 14.30), (.57, -.49, 12.885), (.625, -.475, 12.885), (.625, -.40, 12.885), (.62, .15, 12.885), (.621, .185, 13.066)], .004), "Power for lamp, fan and main screen", "A plug at each, and on the side connector", "The holes it is threaded through", mat="red", made="copper in rubber", carry="pocket", apart=(0, -.80, .25)),

    Piece("CH-551", "Low side panel", "c11", [box(.68, .70, -.55, 1.00, 12.68, 13.299)]+[box(.671, .68, y-.02, y+.02, 13.24, 13.262) for y in (0, .45)], "Outer skin below the window", "Two hooks in the window sill, two studs", "Its hooks", cut=[box(.67, .71, .155, .295, 13.04, 13.145), box(.6865, .6935, -.56, 1.01, 13.284, 13.31)]+[c for y in (-.475, .925) for c in (rod((.67, y, 12.95), AX, .04, .0062), rod((.6974, y, 12.95), AX, .01, .0115))],
          way=[(.15, 0, .02), (0, 0, .02)], carry="two-hand", made="aluminium with a foam core", mat="cockpit", apart=OUT(.90), **M),
    Piece("CH-552", "Low rear panel", "c11", [box(-.68, .68, -.55, -.53, 12.69, 13.62)]+[box(s*.30-.02, s*.30+.02, -.53, -.52, z+.025, z+.045) for s in (-1, 1) for z in (LOW,)], "Outer skin behind the seat", "Two hooks in the rear rail; the upper panel holds it down", "Its hooks", cut=[box(-.69, .69, -.5435, -.5365, 13.605, 13.63)], way=[(0, -.15, .02), (0, 0, .02)], carry="two-hand", made="aluminium with a foam core", mat="cockpit", apart=(0, -.86, 0)),
    Piece("CH-553", "Low front panel", "c11", [box(-.68, .68, .98, 1.00, 12.69, 12.999)]+[box(s*.30-.02, s*.30+.02, .97, .98, LOW+.025, LOW+.045) for s in (-1, 1)], "Outer skin under the way in", "Two hooks in the door sill; the side strips hold it down", "Its hooks", cut=[box(s*.36-.030, s*.36+.030, .97, 1.01, 12.893, 12.967) for s in (-1, 1)]+[box(*sorted((s*.47, s*.69)), .9865, .9935, 12.984, 13.01) for s in (-1, 1)], way=[(0, .15, .02), (0, 0, .02)], carry="two-hand", made="aluminium with a foam core", mat="cockpit", apart=(0, .86, 0)),
    quad(Piece("CH-554", "Corner strip", "c11", [box(.68, .70, -.55, -.40, 13.30, 14.449), box(.687, .693, -.545, -.405, 13.286, 13.30)], "Outer skin over a corner post", "Tongue in the low side panel, one stud", "Its tongue", cut=[rod((.67, -.475, 13.90), AX, .04, .0062), rod((.6974, -.475, 13.90), AX, .01, .0115)], way=[(.12, 0, .02), (0, 0, .02)], made="aluminium with a foam core", mat="cockpit", apart=OUT(.90))),
    Piece("CH-555", "Front strip", "c11", [box(.48, .68, .98, 1.00, 13.00, 14.399), box(.49, .67, .987, .993, 12.986, 13.00)], "Outer skin beside the way in", "Tongue in the low front panel, one stud", "Its tongue", cut=[rod((.58, .97, 13.70), AY, .04, .0062), rod((.58, .9974, 13.70), AY, .01, .0115)], way=[(0, .12, .02), (0, 0, .02)], made="aluminium with a foam core", mat="cockpit", apart=(0, .86, 0), **M),
    Piece("CH-556", "Top side panel", "c12", [box(.68, .70, -.55, 1.00, 14.45, 14.75)], "Outer skin over the window", "One stud; the roof traps its top edge", "Its lip on the top rail", cut=[rod((.67, MID, 14.60), AX, .04, .0062), rod((.6974, MID, 14.60), AX, .01, .0115)], way=[OUT(.15)], carry="two-hand", made="aluminium with a foam core", mat="cockpit", apart=(.90, 0, .30), **M),
    Piece("CH-557", "Top rear panel", "c12", [box(-.68, .68, -.55, -.53, 13.621, 14.73), box(-.67, .67, -.543, -.537, 13.607, 13.621)], "Outer skin with the air inlet", "Tongue in the low rear panel, two studs", "Its tongue", cut=[yr(.0745, -.56, -.52)]+[c for s in (-1, 1) for c in (rod((s*.50, -.56, 14.69), AY, .04, .0062), rod((s*.50, -.56, 14.69), AY, .0126, .0115))], way=[(0, -.12, .02), (0, 0, .02)], carry="two-hand", made="aluminium with a foam core", mat="cockpit", apart=(0, -.86, .20)),
    Piece("CH-558", "Top front panel", "c12", [box(-.68, .68, .98, 1.00, 14.40, 14.73)], "Outer skin over the way in", "Two studs", "The hinge seats stick through it", cut=[box(*sorted((s*.299, s*.461)), .97, 1.01, 14.429, 14.511) for s in (-1, 1)]+[c for s in (-1, 1) for c in (rod((s*.52, .97, 14.60), AY, .04, .0062), rod((s*.52, .9974, 14.60), AY, .01, .0115))], way=[(0, .15, 0)], carry="two-hand", made="aluminium with a foam core", mat="cockpit", apart=(0, .86, .30)),
    ends(Piece("CH-559", "Roof panel", "c12", [box(-.68, .68, -.55, MID, 14.73, 14.75)], "Half the roof", "Two studs; it traps the panels round it", "Lies on the bows", cut=[c for s in (-1, 1) for c in (rod((s*.50, -.50, 14.72), UP, .04, .0062), rod((s*.50, -.50, 14.7474), UP, .01, .0115))], way=[OVER(.2)], carry="two-hand", made="aluminium with a foam core", mat="cockpit", apart=(0, -.10, 1.02))),
    stud("CH-561", [rod((.655, SX[0][0], SX[0][1]), AX, .0425, .0052, m=10), rod((.6975, SX[0][0], SX[0][1]), AX, .0025, .011, m=12)], OUT(.1)),
    Piece("CH-534", "Air filter", "c13", [yr(.064, -.527, -.515)], "Keeps dust out", "Behind the grille", "Its fit in the ring", way=[(0, -.1, 0)], mat="ivory", made="felt", carry="pocket", apart=(0, -1.05, .20)),
    Piece("OR-150", "Round seal Ø150", "c13", [yr(.0735, -.532, -.5285, .0665)], "Keeps water out", "Squeezed under the grille", "Tight on the ring", way=[(0, -.1, 0)], mat="rubber", made="rubber", carry="pocket", apart=(0, -1.13, .20)),
    Piece("CH-535", "Air grille", "c13", [yr(.0735, -.549, -.5315, .058)]+[box(-.060, .060, -.546, -.5325, FAN+k-.004, FAN+k+.004) for k in (-.036, -.012, .012, .036)], "Lets air in and fingers not", "Quarter turn in the fan ring", "Its catch", way=[(0, -.1, 0)], mat="ochre", made="aluminium", carry="pocket", apart=(0, -1.22, .20)),

    Piece("CH-575", "Front roof pad", "c14", [box(-.599, .599, .226, .92, 14.631, 14.6485)], "Soft roof, with a hole for the lamp", "Press studs", "Its studs", cut=[rod((0, LAMP, 14.62), UP, .04, .0485), box(.09, .11, .88, .93, 14.62, 14.66)], way=[OVER(-.12)], carry="two-hand", mat="leather", made="padded leather", apart=OVER(.50)),
    Piece("CH-576", "Rear roof pad", "c14", [box(-.599, .599, -.4495, .224, 14.631, 14.6485)], "Soft roof over your head", "Press studs", "Its studs", way=[OVER(-.12)], carry="two-hand", mat="leather", made="padded leather", apart=OVER(.50)),
    Piece("CH-571", "Low side pad", "c14", [box(.5805, .5995, -.43, .88, 12.69, 13.298)], "Soft wall beside you; hides struts and cables. The spare hole on the right takes a plug", "Press studs", "Its studs", cut=[rod((.57, y, 13.02), AX, .04, .022) for y in STAN]+[rod((.57, MID, 13.08), AX, .04, .013), rod((.57, .04, 12.79), AX, .04, .0125)], way=[IN(.12)], mat="leather", made="padded leather", apart=OUT(.05), **M),
    quad(Piece("CH-572", "Corner pad", "c14", [box(.5805, .5995, -.429, -.402, 13.302, 14.448), box(.5995, .679, -.4195, -.402, 13.302, 14.448)], "Soft edge of the side window", "Press studs", "Its studs", way=[IN(.12)], mat="leather", made="padded leather", apart=(.0, 0, .0))),
    Piece("CH-573", "Low rear pad", "c14", [box(-.58, .58, -.4495, -.431, 12.672, 13.599)], "Soft wall behind the seat", "Press studs", "Its studs", way=[(0, .12, 0)], carry="two-hand", mat="leather", made="padded leather", apart=(0, -.12, 0)),
    Piece("CH-574", "Top rear pad", "c14", [box(-.58, .58, -.4495, -.431, 13.601, 14.628)], "Soft wall behind your head, with the air hole", "Press studs", "Its studs", cut=[yr(.066, -.46, -.42)], way=[(0, .12, 0)], carry="two-hand", mat="leather", made="padded leather", apart=(0, -.12, .20)),
    Piece("CH-577", "Window top pad", "c14", [box(.5805, .5995, -.43, .88, 14.452, 14.63)], "Soft edge over the side window", "Press studs", "Its studs", way=[IN(.12)], mat="leather", made="padded leather", apart=OUT(.05), **M),
    Piece("CH-578", "Door side pad", "c14", [box(.481, .579, .9205, .9345, 13.00, 14.40)], "Soft edge of the way in", "Press studs", "Its studs", cut=[rod((.53, .91, z), AY, .04, .0045) for z in (13.53, 13.87)], way=[(0, -.12, 0)], mat="leather", made="padded leather", apart=(0, .20, .16), **M),
    Piece("CH-579", "Door step pad", "c14", [box(-.579, .579, .9205, .9345, 12.672, 12.998)], "Rubber face of the step", "Press studs", "Its studs", way=[(0, -.12, 0)], mat="rubber", made="rubber", apart=(0, .20, 0)),
    Piece("CH-581", "Stick rail", "c15", [box(.56, .58, -.25, .70, 12.97, 13.07)]+[rod((.58, y, 13.02), AX, .0198, .020) for y in STAN], "The stick unit bolts on here", "Two screws into the wall struts", "Its bosses in the pad's holes", cut=[rod((.55, y, 13.02), AX, .04, .005) for y in (-.05, .35)]+[box(.55, .59, MID-.03, MID+.03, *z) for z in ((13.045, 13.08), (12.96, 12.995))]+[c for y in STAN for c in (rod((.55, y, 13.02), AX, .06, .0052), rod((.55, y, 13.02), AX, .0205, .0085))], way=[IN(.12)], mat="steel", carry="hand", apart=IN(.06), **M),
    Piece("H-10040@stick", "Screw M10×40", "c15", screw((.570, STAN[0], 13.02), AX, .04, .010), "Holds a stick rail", "Threads in the wall strut", "Its thread", at=[(0, y-STAN[0], 0) for y in STAN], way=[IN(.1)], mat="yellow", tool="torque wrench", carry="pocket", apart=IN(.14), **M),
    Piece("CH-582", "Stick socket", "c15", [box(.561, .5795, .13, .17, 12.935, 12.9695)], "The stick's cable plugs in here", "Snaps under the stick rail, with its tail through the pad", "Its catch", way=[(-.10, 0, -.02), (0, 0, -.02)], mat="copper", made="nylon and copper", ready="Sealed socket, 40 mm", carry="pocket", apart=(-.06, 0, -.10), **M),
    Piece("CH-583", "Grab handle", "c15", [rod((.53, .888, 13.551), UP, .298, .010)]+[rod((.53, .888, z), AY, .024, .009) for z in (13.56, 13.84)]+[box(.512, .548, .912, .9205, z-.045, z+.03) if z < 13.7 else box(.512, .548, .912, .9205, z-.03, z+.045) for z in (13.56, 13.84)], "To pull yourself in by", "Two screws into the door jamb", "Held by hand", cut=[rod((.53, .905, z), AY, .02, .0042) for z in (13.53, 13.87)], way=[(0, -.12, 0)], mat="yellow", made="steel tube", apart=(0, .06, .16), **M),
    Piece("H-08040@handle", "Screw M8×40", "c15", screw((.53, .912, 13.53), AY, .04, .008), "Holds a grab handle", "Threads in the door jamb", "Its thread", at=((0, 0, 0), (0, 0, .34)), way=[(0, -.1, 0)], mat="yellow", tool="torque wrench", carry="pocket", apart=(0, -.02, .16), **M),
]
P = {p.pn: p for p in pieces}
s0 = P["CH-561"]; quad(s0, [(0, 0, 0), (0, 0, SX[1][1]-SX[0][1])]); s0.apart = OUT(1.02)              # one part number in three directions: 20 studs
for add, way, ap, spots in (([rod((.655, MID, 14.60), AX, .0425, .0052, m=10), rod((.6975, MID, 14.60), AX, .0025, .011, m=12)], OUT(.1), (1.02, 0, .30), [((0, 0, 0), (1, 1, 1)), ((0, 0, 0), (-1, 1, 1))]),
        ([rod((.50, -.50, 14.705), UP, .0425, .0052, m=10), rod((.50, -.50, 14.7475), UP, .0025, .011, m=12)], OVER(.1), (0, -.10, 1.12), [((0, 0 if f > 0 else .45, 0), (s, f, 1)) for s in (1, -1) for f in (1, -1)]),
        ([rod((.50, -.5475, 14.69), AY, .0425, .0052, m=10), rod((.50, -.55, 14.69), AY, .0025, .011, m=12)], (0, -.1, 0), (0, -.98, .20), [((0, 0, 0), (s, 1, 1)) for s in (1, -1)]),
        ([rod((.52, .955, 14.60), AY, .0425, .0052, m=10), rod((.52, .9975, 14.60), AY, .0025, .011, m=12)], (0, .1, 0), (0, .98, .30), [((0, 0, 0), (s, 1, 1)) for s in (1, -1)]),
        ([rod((.58, .955, 13.70), AY, .0425, .0052, m=10), rod((.58, .9975, 13.70), AY, .0025, .011, m=12)], (0, .1, 0), (0, .98, 0), [((0, 0, 0), (s, 1, 1)) for s in (1, -1)])):
    extra = stud("CH-561", add, way); extra.apart = ap; s0.placed += [Placed(extra, o, f) for o, f in spots]
below = [q for m in (floor, wheels) for p in m.pieces for q in p.placed]
fits = [("CH-544", "CH-522", "plug"), ("CH-524", "CH-522", "plug"), ("CH-524", "CH-523", "the lead leaves through the ring nut"), ("OR-150", "CH-531", "squeezed seal"), ("OR-150", "CH-535", "squeezed seal")]
SUB = kit.Sub("cage", "Cockpit cage, panels and padding", (501, 599), (-.70, .70, -.55, 1.031, 12.60, 14.75), pages, pieces, fits=fits, fixed=below, view=(35, 22))
def pictures():
    import copy, os
    from PIL import Image
    S = os.environ.get("SCRATCH", "/tmp"); page = lambda *ids: [p for p in pieces if p.page in ids]
    def group(title, ps, aparts=None, right=False):
        out = []
        for p in ps:
            q = copy.copy(p); q.placed = [copy.copy(z) for z in p.placed if not right or z.flip[0] > 0]; q.apart = (aparts or {}).get(p.pn, p.apart); out.append(q)
            for z in q.placed:
                if z.piece is p: z.piece = q
        return kit.Sub("cage", title, SUB.numbers, SUB.room, pages, out)
    def shot(name, sub, apart, size, view=(35, 22), names=True, fit=.66): f = f"{S}/cage-{name}.jpg"; kit.draw(sub, f, apart, view=view, size=size, names=names, fit=fit); return Image.open(f)
    side = {"CH-521": (0, 0, 0), "H-06016@bracket": OUT(.12), "CH-522": OUT(.30), "CH-523": IN(.14), "CH-584": IN(.26), "CH-524": (-.42, 0, 0)}
    fan = {"CH-531": (0, 0, 0), "H-06025@fan": (0, .10, -.10), "CH-532": (0, .12, 0), "CH-533": (0, .24, 0), "OR-150": (0, -.10, 0), "CH-534": (0, -.20, 0), "CH-535": (0, -.30, 0)}
    lamp = {"CH-541": (0, 0, 0), "H-06030@lamp": OVER(-.05), "CH-542": OVER(-.10), "CH-543": OVER(-.17)}
    grip = {"CH-581": (0, 0, 0), "H-10040@stick": IN(.14), "CH-582": (0, 0, -.12), "CH-583": (0, 0, 0), "H-08040@handle": (0, -.12, 0)}
    skins = page("c11", "c12", "c13", "c14"); skins = [p for p in skins if p.pn not in fan]
    ims = [(0, 0, shot("a", group("The cage, pulled apart", page("c1", "c2", "c3", "c4", "c5", "c6")+[P["CH-544"], P["CH-585"]]), 1, (1600, 1300))),
           (0, 1300, shot("b", group("Side connector, one of two", [P[k] for k in side], side, True), 1, (800, 560), (-30, 20), fit=.4)), (800, 1300, shot("c", group("Fan", [P[k] for k in fan], fan), 1, (800, 560), (35, 20), fit=.4)),
           (0, 1860, shot("d", group("Lamp, seen from below", [P[k] for k in lamp], lamp), 1, (800, 560), (35, -20), fit=.4)), (800, 1860, shot("e", group("Stick rail and grab handle, one side", [P[k] for k in grip], grip, True), 1, (800, 560), (-60, 20), fit=.4)),
           (0, 2420, shot("f", group("Panels outside, padding inside, pulled apart", skins, {"CH-571": (.45, 0, 0), "CH-577": (.45, 0, .30), "CH-572": (.45, 0, 0), "CH-573": (0, -.45, 0), "CH-574": (0, -.45, .20)}), 1, (1600, 1300)))]
    big = Image.new("RGB", (1600, 3720), (248, 247, 240)); [big.paste(im, (x, y)) for x, y, im in ims]; big.save(os.path.join(kit.HERE, "cage-apart.jpg"), quality=84)
    ims = [shot("g", group("Frame and works", page("c1", "c2", "c3", "c4", "c5", "c6", "c7", "c8", "c9")), 0, (900, 1000), (35, 18), False, .9), shot("h", group("Finished", pieces), 0, (900, 1000), (35, 18), False, .9)]
    big = Image.new("RGB", (1800, 1000)); [big.paste(im, (900*i, 0)) for i, im in enumerate(ims)]; big.save(os.path.join(kit.HERE, "cage-together.jpg"), quality=88)
def grows():
    """Six stages side by side with a person beside each."""
    import os
    from PIL import Image
    sys.path[:0] = [os.path.join(kit.HERE, "..", "..", "images"), os.path.join(kit.HERE, "..")]
    import chest_pictures as C
    S = os.environ.get("SCRATCH", "/tmp"); G0 = 12.35; F, W, A = floor.pieces, wheels.pieces, pieces; upto = lambda ps, n: [p for p in ps if int(p.page[1:]) <= n]; front = [p for p in W if p.page in ("w11", "w12") or p.pn == "CH-412"]
    stands = [f for y0, y1 in ((-.52, -.28), (.56, .78)) for b, c in ((box(-.50, .50, y0, y1, G0, 12.53), "ochre"), (box(-.56, .56, y0+.05, y1-.05, 12.53, 12.55), "yellow")) for f in [(g, kit.COL[c]) for g in b.faces]]
    ground = [([(-1.1, -.75, G0-.004), (1.9, -.75, G0-.004), (1.9, 1.35, G0-.004), (-1.1, 1.35, G0-.004)], (226, 224, 216)), ([(-1.1, -.75, 14.9), (-1.09, -.75, 14.9), (-1.09, -.74, 14.9)], C.BG, "soft")]
    stages = [("1  Frame on its stands", upto(F, 5), stands), ("2  On its own wheels", upto(F, 11)+W, []), ("3  Floor closed", F+W, []), ("4  Posts, sills, roof bows", F+W+upto(A, 6), []), ("5  Light on, lower panels", F+W+upto(A, 10)+[p for p in A if p.pn in ("CH-551", "CH-552", "CH-553", "CH-554", "CH-555")], []), ("6  Padded and shut", F+W+A, [])]
    big = Image.new("RGB", (2100, 1360))
    for i, (t, ps, more) in enumerate(stages):
        f = f"{S}/grow-{i}.jpg"; kit.draw(kit.Sub("x", t, (0, 0), (), [], ps), f, 0, view=(35, 18), size=(700, 680), names=False, fit=.94, extra=ground+more+C.person(1.35, .30, G0, 180)); big.paste(Image.open(f), (700*(i % 3), 680*(i//3)))
    big.save(os.path.join(kit.HERE, "cockpit-grows.jpg"), quality=88)
if __name__ == "__main__":
    if "draw" in sys.argv: pictures(); grows(); sys.argv.remove("draw")
    kit.main(SUB)
