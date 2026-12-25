"""One screen panel in the lower place of the right window, and the main screen lying beside it as on the bench. `python3 screens.py [draw|way]`.
A window takes two such panels, the upper one UP higher; four panels in all, every one the same.
Across the thickness X runs from the pilot's side (0.600) to the back (0.680). The main screen on the door is the same with Y = X + 0.320 and X = Y - 1.40."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit
from kit import Piece, Page, Placed, box, rod
X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
P = []
def add(*a, **k): p = Piece(*a, **k); P.append(p); return p
def put(p, *places): p.placed = [Placed(p, o, f) for o, f in places]; return p
def ring(x0, x1, y0, y1, z0, z1, w): return [box(x0, x1, y0, y1, z1-w, z1), box(x0, x1, y0, y1, z0, z0+w), box(x0, x1, y0, y0+w, z0, z1), box(x0, x1, y1-w, y1, z0, z1)]
class Size:
    """A screen's outline: middle, outer size, picture columns."""
    def __init__(s, yc, zc, w, h, cols): s.y, s.z, s.w, s.h, s.cols = yc, zc, w/2, h/2, cols; s.iy, s.iz = s.w-.055, s.h-.055
    def four(s): return [((0, 0, 0), (1, 1, 1)), ((0, 2*s.y, 0), (1, -1, 1)), ((0, 0, 2*s.z), (1, 1, -1)), ((0, 2*s.y, 2*s.z), (1, -1, -1))]
SIDE = Size(.225, 13.5855, 1.22, .565, [-.219, .003, .225, .447, .669]); MAIN = Size(1.40, 13.675, .84, .65, [1.157, 1.40, 1.643]); UP = .567
TOP, SZ = SIDE.z+SIDE.h, SIDE.z                # top edge and middle of the lower panel
LY, LZ = (-.15, .60), TOP-.033                 # panel latches; the main screen's one is at (1.40, 13.383)
SOCK = (.225, SZ-SIDE.h+.027); SM = 13.7175    # socket (one at each edge of a panel); the main screen's board height, its socket is at the top edge
CLIPS = {"": (-.26, .115, .335, .71), "@main": (1.27, 1.53)}; FEET = (-.02, .35)
def rebate(s): return box(.59, .6145, s.y-s.iy-.011, s.y+s.iy+.011, s.z-s.iz-.011, s.z+s.iz+.011)
def keycut(s): return [box(.664, .68, *sorted((s.y+a*(s.w-.010), s.y+a*(s.w-b))), *sorted((s.z+c*(s.h-.015), s.z+c*(s.h-d)))) for a in (1, -1) for c in (1, -1) for b, d in ((.110, .040), (.035, .135))]
def keyholes(s, r=.003): return [rod((.65, s.y+a*(s.w-y), s.z+c*(s.h-z)), X, .04, r) for a in (1, -1) for c in (1, -1) for y, z in ((.085, .0275), (.0225, .110))]
def latchcut(y, z, up=True): return [rod((.59, y, z), X, .08, .005), rod((.59, y, z), X, .018, .0142), box(.646, .69, y-.045, y+.045, z-.016, z+.034), rod((.628, y, z), X, .0032, .0081)]      # the groove squeezes the drag ring onto the knob
def clipcut(s, tag): return [c for y in CLIPS[tag] for q in (1, -1) for c in (box(.59, .6065, y-.0122, y+.0122, *sorted((s.z+q*(s.iz-.002), s.z+q*(s.iz+.0205)))), rod((.60, y, s.z+q*(s.iz+.0148)), X, .02, .003))]
def sockcut(y=.225, z=SOCK[1]): return [rod((.59, y, z), X, .056, .009), box(.645, .663, y-.010, y+.010, z-.006, z+.040)]
def railcut(s, zt): return [box(.59, .6465, y-.0205, y+.0205, zt-.02, zt) for y in s.cols]
plate_y = {"": (-.23, .225, .68), "@main": (1.12, 1.68)}
def platepts(s, tag): return [(y, s.z+q*(s.h-.025)) for y in plate_y[tag] for q in (1, -1)]+[(s.y+q*(s.w-.0275), s.z+d) for q in (1, -1) for d in ((-.12, .12) if not tag else (0,))]
def backholes(s, tag): return [rod((.66, *p), X, .04, .003) for p in platepts(s, tag)]
flipz = lambda shapes, s: [kit.Shape(q.lo, q.hi, lambda p, q=q: q.depth((p[0], p[1], 2*s.z-p[2])), q.faces) for q in shapes]
def screen(s, tag, n, pre):
    """The pieces the two sizes have in common. n: part numbers that differ by size; pre: page id prefix."""
    T = lambda pn: pn+tag; big = "" if tag else "Long "
    lc = [c for y in LY for c in latchcut(y, LZ)] if not tag else latchcut(1.40, 13.383)
    cut = [rebate(s)]+keycut(s)+keyholes(s)+clipcut(s, tag)+backholes(s, tag)+lc
    if not tag: cut += railcut(s, s.z+s.iz+.011)+flipz(sockcut(), s)+[box(.645, .665, -1, 2, TOP-.0205, TOP+.01)]+[rod((.64, y, TOP-.010), X, .04, .003) for y in (-.25, .225, .70)]+[rod((.638, y, TOP-.02), Z, .04, .0035) for y in FEET]+[rod((.638, .45-y, TOP-.0135), Z, .02, .0068) for y in FEET]
    if tag: cut += flipz(lc, s)+flipz(sockcut(1.62, s.z-s.h+.027), s)
    low = s.z-.2135; bars = [low] if not tag else [low, s.z+.2415]; pockets = [s.z+q*d for q in (1, -1) for d in ((.2135,) if not tag else (.2135, .2415))]      # the same pockets above and below the middle: a short rail fits either side
    put(add(n["long"], ("Main" if tag else "Panel")+" long rail", pre+"frame", [box(.600, .676, s.y-s.w, s.y+s.w, s.z+s.iz, s.z+s.h)], "Top and bottom of the frame: one part, turned over", "corner keys", "Lies on the bench mat", [(0, 0, .1)], cut, mat="dark", carry="hand", made="aluminium section"), ((0, 0, 0), (1, 1, 1)), ((0, 2*s.y, 2*s.z), (1, -1, -1)))
    put(add(n["short"], ("Main" if tag else "Panel")+" short rail", pre+"frame", [box(.600, .676, s.y-s.w, s.y-s.iy, s.z-s.iz, s.z+s.iz)], "Sides of the frame", "corner keys", "Lies on the bench mat", [(0, -.1, 0)], [rebate(s)]+keycut(s)+keyholes(s)+backholes(s, tag)+[box(.59, .6545, s.y-s.iy-.0155, s.y, z-.0122, z+.0122) for z in pockets], mat="dark", made="aluminium section"), ((0, 0, 0), (1, 1, 1)), ((0, 2*s.y, 0), (1, -1, 1)))
    y0, z1 = s.y-s.w, s.z+s.h
    put(add(T("CH-653"), "Corner key", pre+"frame", [box(.664, .670, y0+.010, y0+.110, z1-.040, z1-.015), box(.664, .670, y0+.010, y0+.035, z1-.135, z1-.015)], "Ties two rails square", "bolt", "Drops into its pocket", [(.05, 0, 0)], [rod((.65, y0+.085, z1-.0275), X, .04, .003), rod((.65, y0+.0225, z1-.110), X, .04, .003)], carry="pocket", mat="steel"), *s.four())
    a, b = (y0+.085, z1-.0275), (y0+.0225, z1-.110); pts = [a, b]
    h = add("H-06012"+(tag or ""), "M6 screw", pre+"frame", [rod((.670, *a), X, .006, .0045), rod((.670, *a), (-1, 0, 0), .012, .003)], "Holds a corner key", "bolt", "Its thread, started by hand", [(.05, 0, 0)], carry="pocket", tool="torque wrench", mat="steel")
    put(h, *[((o[0], o[1]+f[1]*(p[0]-a[0]), o[2]+f[2]*(p[1]-a[1])), f) for o, f in s.four() for p in pts])
    # latch
    ly, lz = (LY[0], LZ); at = ((0, 0, 0), (0, LY[1]-LY[0], 0)) if not tag else ((0, 1.40-ly, 13.383-lz),)
    lat = pre+"latch"
    add(T("CH-655"), "Latch knob", lat, [rod((.600, ly, lz), X, .008, .014), rod((.608, ly, lz), X, .0678, .005)], "Quarter turn: locks the screen", "spring ring", "Its hole in the rail", [(-.08, 0, 0)], at=at, carry="pocket", mat="yellow", tool="hand")
    add(T("OR-010"), "Seal ring 10", lat, [rod((.628, ly, lz), X, .003, .0085, .0052)], "Drags on the knob so it stays where you turn it", "squeezed ring", "Its groove in the rail", [(-.05, 0, 0)], at=at, carry="pocket", mat="rubber", made="rubber")
    add(T("CH-656"), "Latch arm", lat, [box(.660, .674, ly-.008, ly+.008, lz-.008, lz+.036)], "Swings behind the catch", "square hole, spring ring", "The knob's square", [(.06, 0, 0)], [rod((.65, ly, lz), X, .03, .005)], at=at, carry="pocket", mat="steel")
    add(T("R-10"), "Shaft ring 10", lat, [rod((.6744, ly, lz), X, .001, .0085, .0045)], "Keeps the arm on the knob", "spring ring", "Snaps in its groove", [(.05, 0, 0)], at=at, carry="pocket", mat="steel", made="spring steel")
    # back
    by, bz = (.225, SZ) if not tag else (1.62, SM); fy, fz = (.36, SZ) if not tag else (1.46, SM); hole = [rod((.67, fy, fz), X, .02, .034)]+[rod((.67, fy+i*.033, fz+j*.033), X, .02, .0035) for i in (1, -1) for j in (1, -1)]+[rod((.67, by+i*.052, bz+j*.037), X, .02, .003) for i in (1, -1) for j in (1, -1)]
    gaps = [box(.67, .69, y-.045, y+.045, LZ-.016, TOP+.1) for y in LY] if not tag else [box(.67, .69, 1.355, 1.445, 13.367, 13.45)]+[c for y in (1.10, 1.70) for c in (rod((.67, y, 13.90), X, .02, .0095), box(.67, .69, y-.0055, y+.0055, 13.90, 13.9255))]
    add(n["back"], ("Main" if tag else "Panel")+" back plate", pre+"back", [box(.676, .680, s.y-s.w+.003, s.y+s.w-.003, s.z-s.h+.003, s.z+s.h-.003)], "Closes the back; carries fan and board"+("; two keyholes hang it on the door" if tag else ""), "bolt", "Lies on the frame", [(.12, 0, 0)], gaps+hole+backholes(s, tag)+([rod((.678, *p), X, .01, .0052) for p in platepts(s, tag)] if tag else []), mat="cockpit", made="aluminium, 4 mm")
    q = platepts(s, tag); xb = .678 if tag else .680; add("H-06012@back"+tag.strip("@"), "M6 screw", pre+"back", [rod((xb, *q[0]), X, .006, .0045), rod((xb, *q[0]), (-1, 0, 0), .012, .003)], "Holds the back plate", "bolt", "Its thread, started by hand", [(.05, 0, 0)], at=[(0, p[0]-q[0][0], p[1]-q[0][1]) for p in q], carry="pocket", tool="torque wrench", mat="steel")
    # works
    y, z = SOCK; two = [((0, 0, 0), (1, 1, 1)), ((0, 0, 2*SZ), (1, 1, -1))] if not tag else [((0, by-y, SM+SZ), (1, 1, -1))]; m, f = (0, by-y, bz-SZ), (0, fy-.36, fz-SZ)
    put(add(T("CH-674"), "Inner lead", pre+"works", [rod((.6455, y, z), X, .0145, .003), rod((.660, y, z), Z, .2105, .003)], "Joins a socket to the board", "plug each end", "Its two plugs", [(0, 0, .05)], carry="pocket", mat="red", made="wire"), *two)
    four = lambda o, a: [(o[0], o[1]-i*2*a, o[2]-j*2*(a if a < .04 else .037)) for i in (0, 1) for j in (0, 1)]
    add(T("CH-662"), "Board post", pre+"works", [rod((.664, .277, SZ+.037), X, .0155, .003), rod((.664, .277, SZ+.037), X, .012, .005)], "Holds the board off the plate", "push fit", "Its hole in the plate", [(-.06, 0, 0)], at=four(m, .052), carry="pocket", mat="ivory", made="nylon")
    add(T("CH-661"), "Driver board", pre+"works", [box(.655, .664, .165, .285, SZ-.045, SZ+.045)], "Splits the picture between the tiles", "clips on four posts", "The posts", [(-.06, 0, 0)], at=[m], mat="green", made="circuit board", ready="A circuit board 0.12 long; nobody solders one in a hangar")
    add(T("CH-659"), "Fan", pre+"works", [box(.650, .676, .32, .40, SZ-.04, SZ+.04)], "Blows the heat out of the back", "four rubber buttons", "Your hand", [(-.06, 0, 0)], [rod((.64, .36, SZ), X, .03, .034, .012)]+[rod((.64, .36+i*.033, SZ+j*.033), X, .05, .0035) for i in (1, -1) for j in (1, -1)], at=[f], mat="dark", made="small fan", ready="A sealed 80 mm fan with its own motor")
    add(T("CH-660"), "Rubber button", pre+"works", [rod((.642, .393, SZ+.033), X, .008, .006), rod((.642, .393, SZ+.033), X, .0415, .0035), rod((.680, .393, SZ+.033), X, .0035, .0055, 0, .0036)], "Pulls through; holds the fan and stops it humming", "pulled through", "Its own barb", [(-.06, 0, 0)], at=four(f, .033), carry="pocket", mat="rubber", made="rubber")
    put(add(T("CH-673"), "Screen socket", pre+"works", [rod((.600, y, z), X, .045, .009)], "A cable or link plugs in here", "push fit", "Its hole in the rail", [(-.06, 0, 0)], carry="pocket", mat="brass", made="socket", ready="A sealed connector 45 mm long"), *two)
    # picture
    c0 = SIDE.cols[0]; dz = s.z-SZ; each = [((0, y-c0, dz), (1, 1, 1)) for y in s.cols]
    put(add(n["feed"], ("Main" if tag else "Panel")+" feed bar", pre+"bar", [box(.630, .654, s.y-s.iy-.015, s.y+s.iy+.015, low-.012, low+.012)], "Feeds power and picture to every tile rail", "drops in two pockets", "Its pockets in the short rails", [(-.08, 0, 0)], [box(.62, .6465, y-.0205, y+.0205, low+.003, low+.013) for y in s.cols], mat="copper", made="copper in a plastic channel"), *([((0, 0, 0), (1, 1, 1))]+([((0, 0, sum(bars)), (1, 1, -1))] if tag else [])))
    z0, z1 = SZ-.2095, SZ+.2375
    put(add(T("CH-663"), "Tile rail", pre+"bar", [box(.634, .646, c0-.020, c0+.020, z0, z1)], "Two tiles click on each", "hooks in a feed bar, snaps in at the top", "The feed bar's pocket", [(-.08, 0, 0)], [box(.63, .639, c0-.012, c0+.012, z0+.012, z1-.014)], mat="frame", made="aluminium channel"), *each)
    put(add(T("CH-664"), "Contact strip", pre+"strip", [box(.6345, .639, c0-.0115, c0+.0115, z0+.013, z1-.015)], "Carries power and picture along the rail", "pressed in", "The channel grips it", [(-.06, 0, 0)], carry="pocket", mat="copper", made="copper on plastic"), *each)
    tz = (SZ+.114, SZ-.114); put(add(T("CH-665"), "Display tile", pre+"tile", [box(.616, .634, c0-.058, c0+.058, tz[0]-.058, tz[0]+.058)], "Throws its square of the picture on the glass", "two spring clips", "The clips", [(-.06, 0, 0)], carry="pocket", mat="glass", made="sealed display", ready="A sealed display 0.12 square"), *[((0, o[1], o[2]+t-tz[0]), f) for o, f in each for t in tz])
    # front
    i = lambda e: (s.y-s.iy+e, s.y+s.iy-e, s.z-s.iz+e, s.z+s.iz-e)
    add(n["sheet"], ("Main" if tag else "Panel")+" spreader sheet", pre+"glass", [box(.6146, .6160, *i(.002))], "Joins the tiles' squares into one picture", "trapped under the glass", "Lies on the tiles", [(-.10, 0, 0)], carry="hand", mat="ivory", made="milky plastic, 1.4 mm")
    add(n["seal"], ("Main" if tag else "Panel")+" glass seal", pre+"glass", ring(.611, .6145, *i(-.009), .008), "Keeps dust out; cushions the glass", "squeezed by the glass", "Lies on the frame's step", [(-.10, 0, 0)], mat="rubber", made="rubber, one loop")
    add(n["glass"], ("Main" if tag else "Panel")+" glass", pre+"glass", [box(.605, .611, *i(-.009))], "The face you look at", "snap clips", "Its step in the frame", [(-.12, 0, 0)], carry="two-hand" if not tag else "hand", mat="glass", made="hard glass, 6 mm")
    c = CLIPS[""][0]; zt = SIDE.z+SIDE.iz
    put(add(T("CH-671"), "Glass clip", pre+"glass", [box(.600, .605, c-.012, c+.012, zt-.001, zt+.020), rod((.604, c, zt+.0148), X, .012, .003)], "Snaps into the frame; holds the glass", "snap", "Its barb", [(-.05, 0, 0)], carry="pocket", mat="yellow", made="spring steel"), *[((0, y-c, (s.z+s.iz-zt) if f == 1 else s.z+s.iz-2*s.iz+zt), (1, 1, f)) for y in CLIPS[tag] for f in (1, -1)])
_u = kit._unit
screen(SIDE, "", dict(long="CH-651", short="CH-652", back="CH-658", feed="CH-666", sheet="CH-667", seal="CH-670", glass="CH-669"), "s-")
BOT = TOP-2*SIDE.h
add("CH-654", "Tongue", "s-tongue", [box(.645, .665, -.36, .81, BOT, BOT+.020), box(.6465, .6635, -.36, .81, BOT-.021, BOT)], "Stands in the groove of the window sill, or of the panel below", "three driven pins", "Its slot in the frame", [(0, 0, -.06)], [rod((.64, y, BOT+.010), X, .04, .003) for y in (-.25, .225, .70)]+[box(.659, .67, y-.047, y+.047, BOT-.03, BOT+.03) for y in LY], made="nylon", mat="ivory")
add("D-06030", "Drive pin", "s-tongue", [rod((.646, -.25, BOT+.010), X, .030, .003)], "Locks the tongue", "driven pin", "A tap to start it", [(.05, 0, 0)], at=((0, 0, 0), (0, .475, 0), (0, .95, 0)), carry="pocket", tool="mallet", mat="steel")
add("CH-677", "Rubber foot", "s-tongue", [rod((.638, FEET[0], TOP-.010), Z, .012, .0035), rod((.638, FEET[0], TOP), Z, .0145, .006)], "Touches the window's top edge, or sinks into the panel above: no rattle", "pushed in", "Its own barb", [(0, 0, .05)], at=((0, 0, 0), (0, FEET[1]-FEET[0], 0)), carry="pocket", mat="rubber", made="rubber")
z = SOCK[1]; add("CH-675", "Screen cable", "s-test", [box(.572, .600, .213, .237, z-.012, z+.012), rod((.572, .225, z), (0, 0, -1), .23, .004), box(.556, .579, .213, .237, 13.05, 13.10)], "Plugs a panel into the bench, later the lower panel into the cockpit", "plug", "The socket grips it", [(-.08, 0, 0)], mat="red", made="cable with two plugs")
P[-1].share = .5      # one cable a window: only the lower panel goes into the cockpit
add("CH-676", "Link plug", "s-upper", [box(.590, .600, .205, .245, TOP-.040, TOP+.042)], "Carries power and picture from the lower panel to the upper one", "plug, across the joint", "Both sockets grip it", [(-.05, 0, 0)], carry="pocket", mat="yellow", made="plug with two ends", ready="A sealed plug 82 mm long")
screen(MAIN, "@main", dict(long="CH-681", short="CH-682", back="CH-683", feed="CH-684", sheet="CH-685", seal="CH-687", glass="CH-686"), "m-")
z = 13.973; add("CH-688", "Main cable", "m-hang", [box(.572, .600, 1.608, 1.632, z-.012, z+.012), rod((.576, 1.62, z), Z, .34, .004), rod((.576, 1.62, z+.34), Y, .12, .004), rod((.576, 1.74, z+.34), (0, 0, -1), .20, .004), box(.565, .588, 1.728, 1.752, z+.09, z+.14)], "Main screen to the socket over the front opening, with slack for the door", "plug", "The socket grips it", [(-.08, 0, 0)], mat="red", made="cable with two plugs")
G = lambda i, t, c, tell, see, w="bench", **k: Page(i, t, c, w, tell, see, **k)
pages = [
 G("s-frame", "Frame and corner keys", "bolts", "Bolt all four corner keys first.", "A long picture frame, face down"),
 G("s-tongue", "Tongue and buttons", "mallet", "Pin the tongue first.", "One pale edge along the bottom"),
 G("s-latch", "Two quarter-turn latches", "key and ring", "Fit both latches first.", "Turn a knob: an arm swings up at the back"),
 G("s-back", "Back plate", "bolts", "Bolt the back plate onto the screen panel first.", "The back is shut; turn the frame face up", extra=15),
 G("s-works", "Fan, board and leads", "push in", "Plug in both inner leads first.", "The works lie open in a tray"),
 G("s-bar", "Feed bar and tile rails", "hook and drop", "Hook in all five tile rails first.", "Five rails make a grid"),
 G("s-strip", "Contact strips", "press", "Press in all five contact strips first.", "A copper line down every rail"),
 G("s-tile", "Display tiles", "snap", "Click on all ten tiles first.", "Ten dark squares, any tile in any place"),
 G("s-glass", "Sheet, seal and glass", "lay in, then clip", "Clip in the glass first.", "One smooth dark face"),
 G("s-test", "First light", "plug", "Light all four panels on the bench first.", "Fan spins; squares light one by one, then one whole picture", kind="test", extra=30),
 G("s-lower", "Lower panel", "set down", "Set the lower panel in the window sill first.", "In over the stick, out to the window, down: the tongue stands in the sill", w="lift down", kind="move", extra=40, waits=["s-test"]),
 G("s-upper", "Upper panel", "tip up, turn", "Link both upper panels first.", "Tongue in the lower panel, tip up, turn the knobs, push in the link plug: one picture across both", w="lift down", extra=50),
 G("m-frame", "Main screen's frame", "bolts", "Bolt the main screen's frame together first.", "The same corners, shorter and taller", waits=[]),
 G("m-latch", "One latch", "key and ring", "Fit the main screen's latch first.", "The same latch, at the bottom"),
 G("m-back", "Back plate with keyholes", "bolts", "Bolt on the main back plate first.", "Two keyholes at the top"),
 G("m-works", "Fan, board and lead", "push in", "Plug in the main screen's inner lead first.", "The same tray, shorter"),
 G("m-bar", "Three tile rails", "hook and drop", "Hook in the three tile rails first.", "Two bars, three rails"),
 G("m-strip", "Contact strips", "press", "Press in the contact strips first.", "Three copper lines"),
 G("m-tile", "Six tiles", "snap", "Click on all six tiles first.", "Six dark squares"),
 G("m-glass", "Sheet, seal and glass", "lay in, then clip", "Clip in the main screen's glass first.", "One dark face"),
 G("m-hang", "Onto the door", "hang", "Hang the main screen on the cockpit door first.", "Push over two studs, drop 20 mm, one quarter turn, plug in", w="lift down", kind="move", extra=30, waits=["m-glass", "s-upper"]),
]
FITS = [*[("CH-660"+t, n, "the soft barb is pulled through, squeezed 2 mm all round") for t, n in (("", "CH-659"), ("", "CH-658"), ("@main", "CH-659@main"), ("@main", "CH-683"))],
        ("OR-010", "CH-655", "squeezed ring"), ("OR-010", "CH-651", "squeezed ring"), ("OR-010@main", "CH-655@main", "squeezed ring"), ("OR-010@main", "CH-681", "squeezed ring"), ("R-10", "CH-655", "ring in its groove"), ("R-10@main", "CH-655@main", "ring in its groove")]
CATCH = [box(.648, .658, y-.02, y+.02, 14.418, 14.45) for y in LY]
WINDOW = [box(.58, .645, -.40, .85, 13.0, 13.30), box(.645, .665, -.40, .85, 13.0, 13.28), box(.665, .70, -.40, .85, 13.0, 13.30), box(.58, .70, -.40, .85, 14.45, 14.75)]
SUB = kit.Sub("screens", "Screen panel, and the main screen beside it", (651, 699), (.55, .70, -.39, 1.83, 13.04, 14.445), pages, P, FITS, WINDOW+CATCH, view=(-62, 16))
# --- the way in for the right window's two panels, one plate each, past the rooms of what is already in the cockpit --------------
def plate(o=(0, 0, 0), foot=True):
    cuts = [box(.646, .70, y-.045, y+.045, LZ-.016, TOP+.02) for y in LY]+[box(.646, .70, y-.045, y+.045, BOT-.001, BOT+.049) for y in LY]+[box(.645, .665, -1, 2, TOP-.0205, TOP+.02)]
    body = Placed(Piece("CH-651", "Panel", "x", [box(.600, .680, -.385, .835, BOT, TOP)], "x", "x", "x", cut=cuts), o)
    knobs = [rod((.638, y, TOP-.001), Z, .0155, .006) for y in FEET]+[rod((.680, y, z), X, .006, .0048) for y in (-.23, .225, .68) for z in (BOT+.025, TOP-.025)]
    return [body, Placed(Piece("CH-654", "Tongue", "x", [box(.6465, .6635, -.36, .81, BOT-.021, BOT+.001)], "x", "x", "x", cut=[box(.659, .67, y-.047, y+.047, BOT-.03, BOT+.03) for y in LY]), o), Placed(Piece("CH-660", "Buttons and screws", "x", knobs, "x", "x", "x"), o)]
def way():
    front = [box(-.70, .70, .92, 1.0, 14.40, 14.75), box(-.70, .70, .92, 1.0, 12.55, 13.0), box(-.70, -.48, .92, 1.0, 13.0, 14.4), box(.48, .70, .92, 1.0, 13.0, 14.4)]
    shell = [box(-.70, .70, -.55, 1.0, 14.63, 14.75), box(-.70, .70, -.55, -.43, 12.67, 14.63), box(.58, .70, -.43, -.40, 13.0, 14.63), box(.58, .70, .85, .92, 13.0, 14.63)]
    rooms = {"seat": box(-.29, .29, -.42, .44, 12.67, 14.45), "pedals": box(-.29, .29, .52, .90, 12.67, 13.02), "right stick": box(.32, .56, -.18, .50, 12.92, 13.50), "left stick": box(-.56, -.32, -.18, .50, 12.92, 13.50)}
    walls = [kit._Wall(w, n) for w, n in [(w, "front wall") for w in front]+[(w, "shell") for w in shell]+[(w, "window") for w in WINDOW]+[(w, "blade") for w in CATCH]+[(w, n) for n, w in rooms.items()]]
    # lean (degrees, top towards the pilot), then the foot of the tongue: (x, y, z) away from its place
    paths = {"Lower panel": ((0, 0, 0), walls, [(0, (-.265, 1.75, .24)), (0, (-.265, 0, .24)), (0, (0, 0, .24)), (0, (0, 0, 0))]),
             "Upper panel": ((0, 0, UP), walls+[q for q in plate()[:2]], [(0, (-.265, 1.75, -.325)), (0, (-.265, 0, -.325)), (0, (-.110, 0, -.325)), (0, (-.110, 0, -.05)), (12, (-.110, 0, .03)), (12, (0, 0, .03)), (9, (0, 0, .0075)), (5, (0, 0, .0035)), (0, (0, 0, 0))])}
    bad = {}
    for name, (o0, ws, path) in paths.items():
        gap = {}
        for (a0, p0), (a1, p1) in zip(path, path[1:]):
            n = max(12, int(math.dist(p0, p1)/.01))
            for i in range(n+1):
                t = i/n; o = [u+(v-u)*t for u, v in zip(p0, p1)]
                for part in plate(o0):
                    q = Lean(part, math.radians(a0+(a1-a0)*t), o, BOT-.021+o0[2])
                    for w in ws:
                        v = kit.meet(q, w, (0, 0, 0), 400)
                        if v > gap.get(w.key, (.0015,))[0]: gap[w.key] = (v, round(a0+(a1-a0)*t), [round(u, 3) for u in o], part.piece.name)
        print(f"  {name}, seat, sticks and pedals in: "+("clear" if not gap else "; ".join(f"{v[3]} into {k} by {v[0]*1000:.0f} mm or more, leaning {v[1]}, {v[2]} from its place" for k, v in gap.items()))); bad.update(gap)
    return bad
def stack():
    """The upper panel on the lower one, every piece against every piece, all latches turned up."""
    mine = [q for p in P if p.page.startswith("s-") and p.pn not in ("CH-675", "CH-676") for q in p.placed]; link = [q for p in P if p.pn == "CH-676" for q in p.placed]; walls = [kit._Wall(w, "window") for w in WINDOW+CATCH]
    bad = {f"upper {a.key} into {b.key} by {v*1000:.0f} mm" for a in mine for b in mine+link+walls for v in [kit.meet(a, b, (0, 0, UP))] if v}
    print("  Upper panel standing on the lower, under the window's top edge: "+("clear" if not bad else "; ".join(sorted(bad)))); return bad
def hang():
    """The main screen going onto the door's three studs: 20 mm high, back against the studs, then down; the latch arm only at the end."""
    stud = lambda x, z: [rod((.674, x+1.40, z), X, .020, .005), rod((.670, x+1.40, z), X, .004, .009), rod((.680, x+1.40, z), X, .004, .010)]
    door = [kit._Wall(q, "screen stud") for x, z in ((-.30, 13.92), (.30, 13.92), (0, 13.428)) for q in stud(x, z)]+[kit._Wall(box(.684, .688, .9, 1.9, 13.0, 14.39), "inner sheet")]; bad = set()
    for o, arm in [((-.03*(1-i/10), 0, .02), False) for i in range(11)]+[((0, 0, .02*(1-i/10)), False) for i in range(11)]+[((0, 0, 0), True)]:
        for p in P:
            if not p.page.startswith("m-") or (p.pn == "CH-656@main" and not arm): continue
            for q in p.placed:
                for w in door:
                    v = kit.meet(q, w, o, 300)
                    if v: bad.add(f"{q.key} {q.piece.name} by {v*1000:.0f} mm at {[round(u, 3) for u in o]} into the {w.key}")
    print("  Main screen onto the door: "+("clear" if not bad else "; ".join(sorted(bad)))); return bad
class Lean:
    """The screen leaning by `a` about the foot of its tongue, then moved by o."""
    def __init__(s, q, a, o, foot):
        s.q, s.a, s.o, s.key, s.ft = q, a, o, q.key, foot; pts = [s.out((x, y, z)) for x in (q.lo[0], q.hi[0]) for y in (q.lo[1], q.hi[1]) for z in (q.lo[2], q.hi[2])]
        s.lo, s.hi = tuple(min(p[i] for p in pts) for i in range(3)), tuple(max(p[i] for p in pts) for i in range(3))
    def out(s, p): x, z, k, n = p[0]-.655, p[2]-s.ft, math.cos(s.a), math.sin(s.a); return (.655+x*k-z*n+s.o[0], p[1]+s.o[1], s.ft+z*k+x*n+s.o[2])
    def depth(s, p, o=(0, 0, 0)): x, z, k, n = p[0]-o[0]-s.o[0]-.655, p[2]-o[2]-s.o[2]-s.ft, math.cos(s.a), math.sin(s.a); return s.q.depth((.655+x*k+z*n, p[1]-o[1]-s.o[1], s.ft+z*k-x*n))
BACK = {"CH-651": (0, 0, .06), "CH-652": (0, -.06, 0), "CH-653": (.10, -.0, .0), "H-06012": (.17, 0, 0), "CH-654": (0, 0, -.12), "D-06030": (.09, 0, -.12), "CH-677": (0, 0, .13), "CH-655": (-.16, 0, .06), "OR-010": (-.10, 0, .06), "CH-656": (.12, 0, .06), "R-10": (.18, 0, .06), "CH-658": (.45, 0, 0), "H-06012@back": (.54, 0, 0)}
INSIDE = {"CH-662": (.0, 0, 0), "CH-661": (-.07, 0, 0), "CH-659": (-.10, 0, 0), "CH-660": (-.18, 0, 0), "CH-673": (-.22, 0, 0), "CH-674": (-.10, 0, 0), "CH-666": (-.40, 0, 0), "CH-663": (-.52, 0, 0), "CH-664": (-.62, 0, 0), "CH-665": (-.74, 0, 0), "CH-667": (-.95, 0, 0), "CH-670": (-1.06, 0, 0), "CH-669": (-1.18, 0, 0), "CH-671": (-1.28, 0, 0), "CH-675": (-.42, 0, -.12)}
WINDOWFUL = ("CH-651", "CH-652", "CH-654", "CH-655", "CH-658", "CH-677", "CH-669", "CH-671", "CH-673", "CH-675", "CH-676")
MAINS = {"CH-683": (.40, 0, 0), "CH-681": (0, 0, .03), "CH-682": (0, -.03, 0), "CH-684": (-.22, 0, 0), "CH-663@main": (-.30, 0, 0), "CH-665@main": (-.42, 0, 0), "CH-685": (-.56, 0, 0), "CH-687": (-.64, 0, 0), "CH-686": (-.74, 0, 0), "CH-655@main": (-.12, 0, 0), "CH-656@main": (.12, 0, 0), "CH-653@main": (.09, 0, 0), "CH-659@main": (.20, 0, 0), "CH-661@main": (.20, 0, 0), "CH-671@main": (-.82, 0, 0), "CH-688": (-.30, .10, 0)}
if __name__ == "__main__":
    if "way" in sys.argv: sys.exit(bool(way()) + bool(stack()) + bool(hang()))
    if "draw" in sys.argv:
        from door import panels, again; here = kit.HERE
        def copy(p, tag, up, label):
            q = object.__new__(Piece); q.__dict__.update(p.__dict__); q.pn, q.label, q.placed = p.pn+tag, label, []
            for x in p.placed: y = again(x, q); y.off = (x.off[0], x.off[1], x.off[2]+up); y.lo, y.hi = (*x.lo[:2], x.lo[2]+up), (*x.hi[:2], x.hi[2]+up); q.placed.append(y)
            return q
        named = ("CH-654", "CH-655", "CH-675", "CH-676", "CH-673", "CH-677")
        stacked = lambda gap: [copy(p, "", 0, p.pn in named) for p in P if p.pn in WINDOWFUL]+[copy(p, "@up", UP+gap, p.pn in named) for p in P if p.pn in WINDOWFUL and p.pn not in ("CH-675", "CH-676")]
        views = [("1  Panel (build four): frame, tongue, latches, back", set(BACK), (38, 16), BACK, False, .60), ("2  Panel: works, tiles, glass", set(INSIDE), (-38, 16), INSIDE, False, .60),
                 ("3  Main screen: same tiles, tile rails, fan, board, latch", set(MAINS), (-38, 16), MAINS, False, .60)]
        pic = os.path.join(here, "screens-apart.jpg"); panels(SUB, pic, views, 2)
        show = kit.Sub("screens", "4  Two panels in one window", SUB.numbers, SUB.room, SUB.pages, stacked(.16)); last = pic[:-4]+"-4.jpg"
        for p in show.pieces: p.apart = (-.16, 0, 0) if p.pn in ("CH-676", "CH-675") else (0, 0, 0)
        kit.draw(show, last, 1, view=(-38, 16), size=(1300, 980), fit=.60)
        from PIL import Image
        im = Image.open(pic); im.load(); im.paste(Image.open(last), (1300, 980)); im.save(pic, quality=84); os.remove(last)
        pair = stacked(0)
        kit.draw(kit.Sub("screens", "One window's two panels, and the main screen", SUB.numbers, SUB.room, SUB.pages, pair+[p for p in P if p.page.startswith("m-")]), os.path.join(here, "screens-together.jpg"), 0, names=False, size=(1100, 900), view=(-62, 16)); sys.argv.remove("draw")
    kit.main(SUB)
