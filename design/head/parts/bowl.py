#!/usr/bin/env python3
"""The helmet's bowl of folded plates, its roof, the brow with the range finder's window and the upper eyelids. Robot axes, metres."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit
from kit import Page, Piece, Sub, box, chunk, prism, rod
from shell import Shell, go, hole, inset, low, sink, tap
SEAM = .003
# The bowl: an eight-cornered cone in two steps. x: side; f, r: front and rear; a, b: how far the front and rear corners are cut.
def oct_(x, f, r, a, b): return [(0, f), (x-a, f), (x, f-.8*a), (x, r+.9*b), (x-b, r), (0, r)][::-1]      # from the rear seam round to the front middle
FOOT = (.835, .785, -.965, .36, .46)
Z0, Z1, Z2 = 16.840, 17.370, 17.540
# Continue the original lower facets through the old fold without moving any seats.
KNEE = tuple(a+(b-a)*(Z1-Z0)/.380 for a,b in zip(FOOT, (.750, .655, -.810, .30, .34)))
ROOF = (.360, .270, -.540, .145, .170)  # retain material behind the rear eye
bowl = Shell((oct_(*FOOT), Z0, .009, 0), (oct_(*KNEE), Z1, .011, .005), (oct_(*ROOF), Z2, .006, .009))
def at(z, d=0):
    k = (z-Z0)/(Z1-Z0); o = oct_(*[a+(b-a)*k for a, b in zip(FOOT, KNEE)]); return inset(o, d) if d else o
# Ribs the plates lie on: they belong to the top's frame. A lower ring behind the foot, an upper ring under the roof's edge.
LOW, HIGH = (17.010, 17.070), (17.495, 17.525)
def lower_ring(): s = Shell(*[(at(z, .0135), z, .016, 0) for z in LOW]); return [f for i in range(5) for f in s.facet(i)]
def up(z, d):
    k = (z-Z1)/(Z2-Z1); o = oct_(*[a+(b-a)*k for a, b in zip(KNEE, ROOF)]); return inset(o, d)
def upper_ring(): s = Shell(*[(up(z, .026), z, .030, 0) for z in HIGH]); return [f for i in range(5) for f in s.facet(i)]
sides = {"rear": (0, "Rear bowl plate"), "hind": (1, "Rear corner plate"), "side": (2, "Side bowl plate"), "fore": (3, "Front corner plate"), "front": (4, "Front bowl plate")}
where = {0: (.25, .75), 1: (.25, .75), 2: (.2, .8), 3: (.25, .75), 4: (.8,)}
STUD = (0, .878-.40*.9629, 16.986-.40*.2696), (0, .9629, .2696), .40      # the crest's stud, square to its blades (crest.py)
pieces = []
def fix(i, u): return [bowl.spot(i, t, 17.040) for t in u]
def rim(i): p, n = bowl.spot(i, .5, 17.510, 1); return p, n
for k, (i, name) in sides.items():
    mid = i == 4
    add = bowl.facet(i, SEAM if i else .003, 0 if mid else SEAM)
    if mid:
        # One sheet across the centre. Avoid a coincident face between halves.
        levels = []
        for outer, inner in zip(bowl.out, bowl.inn):
            row = []
            for x,y,z in (outer[4], inner[4]):
                row.extend([(sign*(x-SEAM),y,z) for sign in (-1,1)])
            levels.append(row)
        add = [chunk(a+b) for a,b in zip(levels,levels[1:])]
    S = fix(i, where[i])+[rim(i)] if not mid else fix(i, where[i])
    cuts = [c for p, n in S for c in hole(p, n, 8)]
    if mid: cuts += [c for p, n in S for c in hole((-p[0], p[1], p[2]), (-n[0], n[1], n[2]), 8)]
    if mid: cuts += [rod(*STUD, .062)]                                     # the crest's stud comes out here
    pg = {"rear": "back", "hind": "back", "side": "flank", "fore": "flank", "front": "front"}[k]
    pieces.append(Piece(f"HD-20{i+1}", name, pg, add, "The helmet's outside", "Its screws, into both rings", "Its fold hooks over the upper ring", way=[(0, 0, .25)], cut=cuts, mirror="" if mid else "x", carry="two-hand", mat="ivory", made="steel plate 8 mm, folded once"))
    for j, (p, n) in enumerate(S):
        pieces.append(Piece(f"L-08020@b{i}{j}", "Cap screw M8 x 20, low head", pg, low(p, n, 8, 20), "Holds the plate on its ring", "Thread", "Its thread", way=[sink(n)], mirror="x", carry="pocket", tool="driver", mat="dark", label=False))
half = [s for k, (i, _) in sides.items() for s in fix(i, where[i])+([] if i == 4 else [rim(i)])]
# The frame's own screws through the rings, L-10030, three a side: the place of the head's top and the way out (side, rear, front).
SEATS = {"HD-211": [((.7750, .3550, 17.0408), (.9724, 0, .2334)), ((.5939, -.6825, 17.0408), (.6505, -.7228, .2334)), ((.3000, .7013, 17.0407), (0, .9724, .2334))],
         "HD-212": [((0.3969, 0.08, 17.5083), (0.4695, -0.0, 0.8829)), ((0.065, -0.5433, 17.5142), (0.0, -0.4695, 0.8829)), ((0.15, 0.3016, 17.5089), (0.0, 0.4695, 0.8829))]}
for pn, name, add in (("HD-211", "Lower bowl ring", lower_ring()), ("HD-212", "Upper bowl ring", upper_ring())):
    pieces.append(Piece(pn, name, "rings", add, "Carries the bowl's plates", "Bolted to the frame (frame.py)", "The frame's ledges", way=[(0, 0, .3)], cut=[c for p, n in half for c in tap(p, n, 8)]+[c for p, n in SEATS[pn] for c in hole(p, n, 10)]+[rod(*STUD, .062)], mirror="x", carry="two-hand", mat="dark", made="steel, bent and welded"))
# Roof plate: lies on the upper ring and hides the plates' upper edge; two lids over the lifting eyes.
EYES = [(0, .02), (0, -.42)]
R = oct_(*ROOF)
R2 = up(17.550, 0)
full = lambda o: o+[(-x, y) for x, y in o[::-1] if x > 1e-6]
LID = [(-.10, -.07), (.10, -.07), (.10, .07), (-.10, .07)]
# Twelve screws into the ledge on the frame's top (HD-592, top.py), 30 inside the edge of the top, like a row of rivets: place of the head's top, right side; the way out is straight up.
ROW = up(17.550, .030)
_on = lambda i, t: tuple(a+(b-a)*t for a, b in zip(ROW[i], ROW[i+1]))
ROOFS = [(*p, 17.550) for p in ((.100, ROW[4][1]), _on(3, .5), (ROW[2][0], .040), (ROW[2][0], -.200), _on(1, .5), (.150, ROW[0][1]))]
UP = (0, 0, 1)
LIDS = [(x+k*.075, y, 17.550) for x, y in EYES for k in (1, -1)]             # the lids' studs, two a lid, over the seats HD-577
def slab(o0, o1, z0, z1): return chunk_ring(full(o0), full(o1), z0, z1)
def chunk_ring(a, b, z0, z1): return kit.loft([(x, y, z0) for x, y in a], [(x, y, z1) for x, y in b])
pieces.append(Piece("HD-206", "Roof plate", "roof", [slab(R, R2, Z2+.0005, 17.550)], "Shuts the bowl, and hides the plates' upper edge", "Twelve screws into the ledge on the frame's top (HD-592)", "It lies on the ledge", way=[(0, 0, .25)],
    cut=[box(x-.105, x+.105, y-.075, y+.075, 17.5, 17.6) for x, y in EYES]+[c for x, y, z in ROOFS for k in (1, -1) for c in hole((k*x, y, z), UP, 8)], carry="two-hand", mat="ivory", made="steel plate 10 mm, edge bevelled"))
for j, (x, y) in enumerate(EYES):
    pieces.append(Piece(f"HD-207@{j}", "Lifting eye lid", "roof", [box(x-.103, x+.103, y-.073, y+.073, Z2+.0005, 17.550)], "Hides a lifting eye", "Two quarter-turn studs", "The lifting block under it (HD-576)", way=[(0, 0, .2)], cut=[c for k in (1, -1) for c in hole((x+k*.075, y, 17.550), UP, 10)], mat="ivory", made="steel, 10 mm"))
for j, p in enumerate(ROOFS):
    pieces.append(Piece(f"L-08020@r{j}", "Cap screw M8 x 20, low head", "roof", low(p, UP, 8, 20), "Holds the roof plate on its ledge", "Thread", "Its thread", way=[sink(UP)], mirror="x", carry="pocket", tool="driver", mat="dark", label=j == 0))
pieces.append(Piece("HD-208", "Lid stud", "roof", [rod((.075, 0, 17.550), (0, 0, -1), .0045, .0085, m=20), rod((.075, 0, 17.546), (0, 0, -1), .0212, .0050, m=14), box(.0725, .0775, -.0076, .0076, 17.5255, 17.5285)], "Shuts a lid", "A quarter turn: its two ears catch under the bronze seat (HD-577)", "Its hole in the lid", way=[(0, 0, .10)],
    cut=[box(.066, .084, -.0008, .0008, 17.5478, 17.56)], at=[(k, y, 0) for _, y in EYES for k in (0, -.15)], carry="pocket", tool="driver", mat="steel", made="steel, slotted head, two ears"))
# The folded brow. All points on the long face satisfy y + .08x + .30(z-16.5) = 1.
def band(z, rise):
    y = 1-.30*(z-16.50)
    x = .930-.12*(z-16.50)
    return [(x,.501),(x,y-.19),(x-.075,y-.08*(x-.075)),(0,y-.30*rise)], [z,z,z,z+rise]
brow = Shell((*band(16.485,.026),.014,0), (*band(16.875,.004),.014,0))
b_all = [f for flip_side in (False,True) for i in range(3) for f in brow.facet(i,flip=flip_side)]
BS = [brow.spot(0,.42,16.70), brow.spot(2,.045,16.54), brow.spot(2,.56,16.84)]
# A small painted index on the left.
marker = [chunk([(-x,1-.08*x-.30*(z-16.50)+d,z) for x in (.58,.76)
                 for z in (16.587,16.625) for d in (.0001,.001)])]
index_mark = Piece("HD-222","Brow marker","brow",marker,"Marks the left","Pressure adhesive","Backing film",
                    way=[(0,.1,0)],carry="pocket",mat="red",made="red vinyl")
flip = lambda p, n: ((-p[0], p[1], p[2]), (-n[0], n[1], n[2]))
pieces.append(Piece("HD-221", "Brow", "brow", b_all, "Overhangs the face and keeps the light off the cameras", "Six screws into three arms of the frame", "Its two ends hook behind the upper guards", way=[(0, .40, 0)],
    cut=[box(-.090, .090, .7, 1.2, 16.722, 16.758)]+[c for s in BS for t in (s, flip(*s)) for c in hole(*t, 10)], carry="crane", tool="floor hoist", mat="ivory", made="steel plate 12 mm, folded and welded"))
pieces.append(index_mark)
for j, (p, n) in enumerate(BS):
    pieces.append(Piece(f"L-10030@w{j}", "Cap screw M10 x 30, low head", "brow", low(p, n, 10, 30), "Holds the brow on the frame", "Thread", "Its thread", way=[sink(n)], mirror="x", carry="pocket", tool="driver", mat="dark", label=j == 0))
pieces.append(Piece("HD-231", "Crest stud", "stud", [rod(STUD[0], STUD[1], .500, .024, m=20), rod(go(STUD[0], STUD[1], .100), STUD[1], .1995, .050, m=20)], "Carries the crest", "Thread and collar, in the frame's front plate (frame.py)", "Its thread", way=[tuple(.30*c for c in STUD[1])], mat="steel", made="turned, M48 at its end"))
pages = [Page("rings", "Bowl rings", "lay in", "stand", "Lay the bowl rings on the frame.", "Two rings, one above the other"), Page("back", "Bowl, back", "bolts", "stand", "Fit the bowl's back plates.", "The back closes, seam in the middle"),
         Page("flank", "Bowl, sides", "hook over", "stand", "Fit the bowl's side plates.", "The bowl grows round to the front"), Page("front", "Bowl, front", "press", "stand", "Fit the front bowl plate.", "The hole for the crest"),
         Page("stud", "Crest stud", "screw in", "stand", "Screw the crest stud into the frame.", "One thick thread sticks out over the brow"), Page("brow", "Brow", "hoist, then bolts", "stand", "Fit the brow.", "It starts to scowl"),
         Page("roof", "Roof", "driver, then quarter turns", "stand", "Screw the roof plate down and shut its two lids.", "The top is shut")]      # last: top.md says why
SUB = Sub("bowl", "Bowl and brow", (201, 249), [-.94, .94, -1.02, 1.04, 16.46, 17.56], pages, pieces, view=(-32, 22), borne={"HD-211", "HD-212", "HD-207@0", "HD-207@1", "HD-206", "HD-231"})
if __name__ == "__main__": kit.main(SUB)
