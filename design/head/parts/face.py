#!/usr/bin/env python3
"""The two halves of the face: the dark faceplate with the four eyelids, and the mask with its cheeks over it. Both hang on the robot's right, on one upright line, and are shut from the front rope at X-1.10. Robot axes, metres."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit
from kit import Page, Piece, Sub, box, chunk, prism, rod, turned
from shell import go, hole, low, sink, tap
EYE = (.30, 16.36)
HINGE = .770, .470                                        # |X|, Y of the hinge line (+X, both halves) and of the pins the catches close on (-X)
OPEN = 95                                                 # degrees; the frame's hinge lug stops and holds them there (frame.py)
ROPE, BODY = (-1.10, 1.25), .26                           # where you hang to shut the face, and half your width: the game's own numbers
def flank(x, d=0): return .800-.460*(abs(x)-.20)+d*1.10       # Y of the mask's slanting side, d out from it
def face_y(x, d=0): return .755-.300*abs(x)+d*1.044           # Y of the faceplate, which stands behind the mask
def slab(pts, f, t):
    """A plate over the outline pts (x, z) lying on the slanting plane f: its outside at 0, its inside t behind."""
    return chunk([(x, f(x, 0), z) for x, z in pts]+[(x, f(x, -t), z) for x, z in pts])
flipped = lambda pts: [(-x, z) for x, z in pts]
both = lambda pts, f, t: [slab(pts, f, t), slab(flipped(pts), f, t)]
# Straight folded lips. The pocket stops on a 6 mm web behind the guide.
SOCKET = [(.175,16.258), (.540,16.358), (.590,16.444), (.064,16.368)]
BACK = [(.171,16.244), (.547,16.348), (.607,16.456), (.040,16.376)]
plate = both([(0,15.98),(.46,15.98),(.635,16.05),(.635,16.458),(0,16.458)], face_y, .010)
pockets = []
for sign in (-1, 1):
    def layer(path, a, b):
        return chunk([(sign*x,face_y(x,-d),z) for x,z in path for d in (a,b)])
    plate.append(layer(BACK, .008, .035))
    pockets.append(layer(SOCKET, -.012, .029))
fits, pieces = [("HD-304", "HD-301", "webbing bends through its slots")], []
# One fork for each half and side: a plate screwed behind the half, two arms, a barrel on each. Right: on the frame's hinge lug. Left: its pin runs into the frame's catch. Both sides are the same part, mirrored.
ARM = .025                                                # half an arm's height
FZ, MZ = (16.180, 16.285), (15.970, 16.116)               # the arms' heights; between them the frame's lug or catch
# Return at the temple and a dark top ledge keep the light inside the aperture.
for sign in (-1,1):
    plate.append(chunk([(sign*x,face_y(x,d),z) for x in (0,.63) for d in (-.009,.068) for z in (16.448,16.458)]))
    # Blackout wing behind the outer corner of the socket.
    plate.append(chunk([(sign*x,y,z) for x in (.625,.635) for y in (.42,.565)
                        for z in (16.319,16.458)]))
def arm(z, y0, x0): return prism([(x0, y0), (x0, y0+.030), (HINGE[0]-.028, HINGE[1]+.018), (HINGE[0]-.028, HINGE[1]-.018)], "z", z-ARM, z+ARM)
def fork(zs, x0, y0, f, off, x1):
    """x0: where the arms leave the plate; f, off: the slanting plane it lies on and how far behind; x1: the plate's inner edge."""
    pad = [slab([(x0, z-ARM), (x1, z-ARM), (x1, z+ARM), (x0, z+ARM)], lambda x, d: f(x, d-off), .016) for z in zs]+[slab([(x0, zs[0]), (.622, zs[0]), (.622, zs[1]), (x0, zs[1])], lambda x, d: f(x, d-off), .016)]
    return pad+[p for z in zs for p in (arm(z, y0, x0), rod((*HINGE, z-ARM), (0, 0, 1), 2*ARM, .032, .0127, m=20))]
def pin(zs, up):
    """Its flange lies on the outer face of one arm, the end stops level with the other arm. up: it goes in from above."""
    a, b = zs[0]-ARM, zs[1]+ARM; fl, d = (b, 1) if up else (a, -1)
    return [rod((*HINGE, a+.001), (0, 0, 1), b-a-.002, .0125, m=20), rod((*HINGE, fl), (0, 0, d), .008, .030, m=20)], ((HINGE[0]+(0 if up else .0215), HINGE[1]+(.0215 if up else 0), fl+.008*d), (0, 0, d))
def pinned(half, zs, up, page, no, what):
    """The pin and its lock screw, twice: hinge and catch."""
    shapes, (p, n) = pin(zs, up); d_ = 1 if up else -1; way = [(0, .35, .05), (0, .10, .17), (0, 0, .17)] if up else [(0, 0, -.30)]
    pieces.append(Piece(no, f"{half} pin", page, shapes, what, "An M6 screw through its flange into the fork", "Its flange lies on the fork" if up else "Your other hand", way=way, cut=[rod(tuple(c+.01*e for c, e in zip(p, n)), tuple(-c for c in n), .05, .0033, m=12)], mirror="x", tool="hand", mat="dark", made="steel, blackened, 25 mm, with a flange"))
    pieces.append(Piece(f"L-06016@{no[-3:]}", "Cap screw M6 x 16, low head", page, [rod(tuple(c+.004*e for c, e in zip(p, n)), tuple(-c for c in n), .004, .0052, m=12), rod(p, tuple(-c for c in n), .016, .003, m=12)], "Keeps the pin in", "Thread", "Its thread", way=[(0, 0, .10*d_)], mirror="x", carry="pocket", tool="driver", mat="steel", label=False))
    return rod((p[0], p[1], p[2]+.01*n[2]), tuple(-c for c in n), .06, .003, m=12)            # its thread in the fork
FB = [(.60, z+dz) for z in FZ for dz in (-.013, .013)]
def fspot(x, z, f): s = 1 if x > 0 else -1; k = -.300 if f is face_y else -.460; n = kit._unit((-k*s, 1, 0)); return (x, f(x), z), n
LOOP = [(-.530, 16.030), (-.530, 16.100)]                  # two slots near its free edge: the pull strap goes through them
pieces.append(Piece("HD-301", "Faceplate", "door", plate, "Shuts the front and shades the light guides", "A fork at each end", "The bench", way=[(0, -.20, 0)],
    cut=pockets+[c for q in FB for s in (1, -1) for c in hole(*fspot(s*q[0], q[1], face_y), 8)]+[box(x-.016, x+.016, .4, .7, z-.004, z+.004) for x, z in LOOP], carry="two-hand", mat="dark", made="steel plate 10 mm, folded"))
# The eye, as in the approved picture: a small bright core, a dark channel, a thin ring, and one straight blade of light through the middle.
# Turned round the lens's axis, square to the plate; it goes dark with the door open.
EYE, OUT = (.30, 16.36), kit._unit((.3, 1, 0))
def eye(deep): k = .021-deep; return (EYE[0]+OUT[0]*k, face_y(EYE[0], -.021)+OUT[1]*k, EYE[1])          # the axis meets x .300 at 21 deep
def disc(a, b, r, r2=None): return rod(eye(a), OUT, a-b, r, 0, r2, m=32)
guide = [disc(.021, .019, .038, .040), disc(.019, .0145, .040), disc(.0145, -.003, .025, .0235), disc(-.003, -.010, .0235, .017), disc(-.010, -.013, .017, .008), disc(.020, .0062, .0165)]
SIDE = kit._unit((1, -.3, 0))
def round_(k, r, deep): a = math.tau*k/32; p = eye(deep); return (p[0]+r*math.cos(a)*SIDE[0], p[1]+r*math.cos(a)*SIDE[1], p[2]+r*math.sin(a))
guide += [chunk([round_(k+i, r, deep) for i in (0, 1) for r, deep in ((.040, .0147), (.040, .013), (.0385, .0115), (.0367, .0115), (.034, .0145), (.034, .0147))]) for k in range(32)]          # the thin ring, its inner side sloping into the channel
def section(x, h, d, b):
    """Across the blade at x: a ridge d deep in front, a facet at each shoulder, and the same behind, b deep."""
    m, z = .7*h, EYE[1]+.19*(x-EYE[0]); return [(x, face_y(x, -k), z+dz) for dz, e in ((0, 0), (m, m/2), (h, m/2+.48*h)) for k in (d+.70*e, b-.70*e) for dz in {dz, -dz}]
guide += [chunk(section(.300, .016, -.003, .026)+section(x, .003, .001, .018)) for x in (.548, .160)]
guide.append(chunk([(x, face_y(x, -d), z) for x in (.2955, .3045) for z in (16.342, 16.378) for d in (.019, .029)]))          # its foot, behind the ring
pieces.append(Piece("HD-306","Lamp light guide","door",guide,"Spreads light along the lower lid",
                    "Optical cement","Its foot, on the socket floor",way=[(0,.11,0)],mirror="x",
                    mat="glass",made="clear optical glass"))
lock = pinned("Faceplate", FZ, True, "hangf", "HD-303", "Right: the faceplate swings on it. Left: the catch closes on it")
pieces.append(Piece("HD-302", "Faceplate fork", "door", fork(FZ, .632, face_y(.632, -.0105)-.030, face_y, .0102, .565), "Carries the faceplate: on the hinge at one end, in the catch at the other", "Four screws from the front", "The faceplate lies on it, on the bench", way=[(0, -.16, 0)],
    cut=[c for q in FB for c in tap(*fspot(*q, face_y), 8)]+[lock], mirror="x", mat="dark", made="steel, blackened: a plate with two arms, a barrel on each"))
for j, q in enumerate(FB): p, n = fspot(*q, face_y); pieces.append(Piece(f"L-08020@f{j}", "Cap screw M8 x 20, low head", "door", low(p, n, 8, 20), "Holds the fork", "Thread", "Its thread", way=[sink(n)], mirror="x", carry="pocket", tool="driver", mat="steel", label=False))
sx = LOOP[0][0]; sy = lambda d: face_y(sx, d)
strap = [box(sx-.0125, sx+.0125, sy(.0135), sy(.0165), LOOP[0][1]-.0015, LOOP[1][1]+.0015)]+[box(sx-.0125, sx+.0125, sy(-.0195), sy(.0165), z-.0015, z+.0015) for _, z in LOOP]+[box(sx-.0125, sx+.0125, sy(-.0195), sy(-.0165), LOOP[0][1]-.0015, LOOP[0][1]+.030), box(sx-.0125, sx+.0125, sy(-.0195), sy(-.0165), LOOP[1][1]-.030, LOOP[1][1]+.0015)]
pieces.append(Piece("HD-304", "Pull strap", "strap", strap, "Your hold on the faceplate; it lies flat under the mask afterwards", "Its two ends pressed onto its bar, behind the plate", "The slots", way=[(0, .15, 0)], tool="hand", mat="yellow", made="webbing 25 x 3, sewn"))
pieces.append(Piece("HD-305", "Pull strap bar", "strap", [box(sx-.022, sx+.022, sy(-.0255), sy(-.0197), 16.058, 16.072)], "Holds the strap's two ends", "Two press studs through the strap's eyelets", "The strap", way=[(0, -.10, 0)], carry="pocket", mat="steel", made="steel 44 x 14 x 6"))
# Mask: nose, muzzle with three breathing slots, two slanting sides, chin.
W = .012
# Hollow nose with side returns to the sockets.
nose = [chunk([(s*w,y-d,z) for y,z,w in ((.910,16.300,.062),(.865,16.448,.049))
               for s in (1,-1) for d in (0,W)])]
for sign in (-1,1):
    nose.append(chunk([(sign*(x-d),y,z) for x,y,z in
                       ((.062,.91,16.30),(.049,.865,16.448),(.105,.730,16.448),
                        (.115,.730,16.30),(.20,.800,16.20)) for d in (0,W)]))
bridge = [chunk([(s*w, y-d, z) for (y, z, w) in ((.998, 16.188, .126), (.910, 16.300, .062)) for s in (1, -1) for d in (0, W)])]
muzzle = [chunk([(s*w, y-d, z) for (y, z, w) in ((.998, 16.188, .126), (.930, 15.731, .128)) for s in (1, -1) for d in (0, W)]), chunk([(s*w, y-d, z) for (y, z, w) in ((.930, 15.731, .128), (.860, 15.696, .130)) for s in (1, -1) for d in (0, W)])]
# Folded light trap. Air escapes at both sides and below the skirt.
def trap(width, bottom, top, front, back):
    return chunk([(x, .998-(16.188-z)*68/457-d, z) for x in (-width,width)
                  for z in (bottom,top) for d in (front,back)])
muzzle.extend([trap(.109,16.163,16.173,.007,.060),
               trap(.113,15.768,16.170,.056,.062)])
def cheekwall(s): return [chunk([(s*x, y, z) for x, y, z in q]) for q in (
    [(.126, .998, 16.188), (.128, .930, 15.731), (.200, .800, 15.746), (.200, .800, 16.200), (.114, .998, 16.188), (.116, .930, 15.731), (.188, .795, 15.746), (.188, .795, 16.200)],
    [(.126, .998, 16.188), (.062, .910, 16.300), (.200, .800, 16.200), (.122, .986, 16.188), (.058, .898, 16.296), (.190, .795, 16.196)],
    [(.128, .930, 15.731), (.130, .860, 15.696), (.200, .800, 15.746), (.116, .920, 15.733), (.120, .850, 15.704), (.188, .795, 15.752)])]
side = both([(.20, 15.746), (.28, 15.696), (.50, 15.708), (.655, 15.720), (.655, 16.336), (.20, 16.200)], flank, W)
# A folded return wraps the barrels, outside both pin flanges.
for sign in (-1,1):
    for a,b,top in [((.650,flank(.650)),(.812,.519),16.308),
                    ((.812,.519),(.812,.427),16.319)]:
        side.append(chunk([(sign*(x-dx),y-dy,z) for x,y in (a,b)
                           for z in (15.720,top)
                           for dx,dy in ((0,0),(.008,.006))]))
low_lip = [chunk([(s*x, flank(x, -t), z+dz) for x, z in (a, b) for t in (0, .05) for dz in (0, .010)]) for s in (1, -1) for a, b in (((.28, 15.696), (.50, 15.708)), ((.50, 15.708), (.655, 15.720)))]
chin = [chunk([(s*x, y, z) for s in (1, -1) for x, y in ((.130, .860), (.28, flank(.28)), (.28, .66), (.130, .66)) for z in (15.696,)]+[(s*x, y, 15.708) for s in (1, -1) for x, y in ((.130, .860), (.28, .66))])]
jaw = [chunk([(s*x, y+dy, z+dz) for x, y, z in ((.130, .860, 15.696), (.200, .800, 15.746), (.280, flank(.28), 15.696)) for dy, dz in ((0, 0), (-W, .004))]) for s in (1, -1)]   # closes the corner between chin and side
SLOTS = [chunk([(u, .998-(16.188-z)*68/457-d, z)
                for u in (x-.019,x+.019) for z in (15.786,16.155)
                for d in (-.01,.048)]) for x in (-.076, 0, .076)]
MB = [(.61, z+dz) for z in MZ for dz in (-.013, .013)]
CH = [(.375, 16.174), (.718, 16.285), (.750, 15.956), (.505, 15.752), (.342, 15.919)]                     # cheek, as in the approved outline
CB = [(.389, 16.144), (.640, 16.225), (.484, 15.804)]  # upper corners and lower point, at the mask plane
up_ = lambda f, o: (lambda x, d: f(x, d+o))
def cs(q, o): p, n = fspot(*q, flank); return go(p, n, o), n
pieces.append(Piece("HD-311", "Mask", "mask", nose+bridge+muzzle+[s for k in (1, -1) for s in cheekwall(k)]+side+low_lip+chin+jaw, "The stern face; breathes through three slots", "A fork at each end", "The bench", way=[(0, .30, 0)],
    cut=SLOTS+[c for q in MB for s in (1, -1) for c in hole(*fspot(s*q[0], q[1], flank), 8)]+[c for s in (1, -1) for q in CB for c in [rod(go(cs((s*q[0], q[1]), 0)[0], cs((s*q[0], q[1]), 0)[1], .02), tuple(-v for v in cs((s*q[0], q[1]), 0)[1]), .06, .0046, m=12)]],
    carry="two-hand", mat="dark", made="steel plate 12 mm, folded and welded"))
lock = pinned("Mask", MZ, False, "hangm", "HD-315", "Right: the mask swings on it. Left: the catch closes on it")
pieces.append(Piece("HD-312", "Mask fork", "mask", fork(MZ, .650, flank(.650, -W)-.030, flank, W+.0002, .575), "Carries the mask: on the hinge at one end, in the catch at the other", "Four screws from the front", "The mask lies on it, on the bench", way=[(0, -.16, 0)], cut=[c for q in MB for c in tap(*fspot(*q, flank), 8)]+[lock], mirror="x", mat="dark", made="steel, blackened: a plate with two arms, a barrel on each"))
for j, q in enumerate(MB): p, n = fspot(*q, flank); pieces.append(Piece(f"L-08020@m{j}", "Cap screw M8 x 20, low head", "mask", low(p, n, 8, 20), "Holds the fork", "Thread", "Its thread", way=[sink(n)], mirror="x", carry="pocket", tool="driver", mat="steel", label=False))
STAND, THICK = .022, .034
for j, q in enumerate(CB):
    p, n = cs(q, 0)
    pieces.append(Piece(f"HD-314@{j}", "Cheek standoff", "cheeks", [rod(go(p, n, .0002), n, STAND-.0004, .013, .0046, m=12)], "Holds the cheek off the mask", "Squeezed by its screw", "The screw through it", way=[sink(n, .2)], mirror="x", carry="pocket", mat="dark", label=j == 0))
# Folded tray with load sleeves under the three screw seats.
tray = [slab(CH, up_(flank,STAND+THICK),.008)]
for a,b in zip(CH,CH[1:]+CH[:1]):
    tray.append(slab([a,b]+[(.54+.945*(x-.54),16.03+.945*(z-16.03)) for x,z in (b,a)],
                     up_(flank,STAND+THICK-.007),THICK-.007))
for q in CB:
    p,n = cs(q,STAND)
    tray.append(rod(p,n,THICK-.007,.014))
pieces.append(Piece("HD-313", "Cheek plate", "cheeks", tray, "A second plate over each side of the mask", "Three screws into its standoffs", "Its standoffs' pilots", way=[(.05, .12, 0)],
    cut=[c for q in CB for c in hole(*cs(q, STAND+THICK), 8, .08)], mirror="x", mat="ivory", made="steel plate 8 mm, folded into a tray"))
for j, q in enumerate(CB):
    p, n = cs(q, 0); q2, n = cs(q, STAND+THICK); pieces.append(Piece(f"L-08070@c{j}", "Cap screw M8 x 70, low head", "cheeks", low(q2, n, 8, 70), "Pulls cheek, standoff and mask together", "Its nut, inside the mask", "Its thread", way=[sink(n, .25)], mirror="x", carry="pocket", tool="driver", mat="dark", label=False))
    pieces.append(Piece(f"N-08@c{j}", "Nut M8", "cheeks", [kit.hexa(go(p, n, -W-.0002), tuple(-c for c in n), .0065, .013)], "Holds the cheek's screw", "Thread", "Its thread", way=[sink(tuple(-c for c in n), .1)], cut=[rod(go(p, n, -W+.01), tuple(-c for c in n), .06, .004, m=12)], mirror="x", carry="pocket", mat="steel", label=False))
kit.HANDED_ALSO.add("HD-312")                              # left and right differ only by the lock screw's thread
FACE_SET = [p.pn for p in pieces if p.page in ("door", "strap", "hangf")]; MASK_SET = [p.pn for p in pieces if p.pn not in FACE_SET]
swing = lambda t: turned((*HINGE, 0), (0, 0, 1), -OPEN*(1-t))          # both halves: t 0 open, 1 shut
# neighbours: the guards' front edges and the brow, whole
import guards, bowl
near = [s for sx in (1, -1) for t in (1, 2, 3) for s in guards.skin(t).facet(3, flip=sx < 0)+guards.skin(t).facet(2, flip=sx < 0)]+bowl.b_all+guards.COLLAR
pages = [Page("mask", "Mask", "torque", "bench", "Screw the forks to the mask.", "A stern face with two arms at each end"), Page("cheeks", "Cheek plates", "bolts", "bench", "Fit the cheek plates.", "The dark mask gets its light cheeks"),
         Page("door", "Faceplate", "screw in", "bench", "Screw the forks to the faceplate.", "The dark plate with the four eyelids", waits=[]), Page("strap", "Pull strap", "thread", "bench", "Thread the pull strap.", "One yellow loop to hold it by"),
         Page("hangf", "Faceplate on", "drop the pin", "stand", "Hang the faceplate on its hinge.", "One half of the face, open like a door", waits=["strap"]), Page("hangm", "Mask on", "hoist, then pin", "stand", "Hang the mask on its hinge.", "The other half outside it, on the same line", waits=["cheeks", "hangf"])]
def gap(pns, deg):
    """How far the turning half stays from your body at the rope, in plan."""
    from shell import plan_gap
    T = swing(1-deg/OPEN); return min(plan_gap(q.moved(T), ROPE) for p in pieces if p.pn in pns for q in p.placed)-BODY
SUB = Sub("face", "Face", (301, 349), [-.84, .84, .42, 1.0, 15.696, 16.46], pages, pieces, fits=fits, fixed=near, loads=[("the faceplate", "hangf", [q for p in pieces if p.pn in FACE_SET for q in p.placed], [(0, .30, 0)]), ("the mask", "hangm", [q for p in pieces if p.pn in MASK_SET for q in p.placed], [(0, .30, 0)])], view=(-32, 12), borne={"HD-301", "HD-302", "HD-311", "HD-312", "HD-303", "HD-315", "HD-304"},
          moves=[("faceplate, open to shut", FACE_SET, swing, MASK_SET), ("mask, open to shut over the shut faceplate", MASK_SET, swing)])
if __name__ == "__main__":
    # Only the chin occupies the added 54 mm. Keep the original floor for all other parts.
    for part in pieces:
        for placed in part.placed:
            if part.pn == "HD-311":
                assert abs(placed.lo[2]-15.696) < 1e-6
            else:
                assert placed.lo[2] >= 15.750-kit.TOL, part.pn
    for n, s in (("faceplate", FACE_SET), ("mask", MASK_SET)): g = min((gap(s, d), d) for d in range(0, OPEN+1, 5)); print(f"  {n}: passes {g[0]:.2f} m from your body at the rope (at {g[1]} degrees open)"); assert g[0] > .15
    kit.main(SUB)
