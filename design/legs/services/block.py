"""The leg's service block, LG-250-L, from single pieces. See README.md. Leg-local millimetres: X to the inner side, Y to the front, Z up.

Four lines and a cable come in at the port: oil out (P) and back (T), fuel (F), oxidiser (O). Dry-break valve, backbone, shut-off slide, backbone, outlet, pipe.
    python3 design/legs/services/block.py                checks; writes block.csv
    python3 design/legs/services/block.py only LG-703    quick look at a few part numbers
"""
import math, sys
from common import *
F, D = Y, neg(Y)                                         # to the front, to the back
PORT, FLOOR, FACE = (-80, 8230), 658, 532                # middle of the port (X, Z); the floor of its hole; the backbone's front face
k = 22/math.sqrt(2)
LINES = {"P": (-132, 8262, 8092), "T": (-116, 8196, 8092), "F": (-44, 8262, 8082), "O": (-28, 8196, 8082)}      # X; where the way leaves the dry-break module; where it enters the outlet
VALVE = {"P": (-80-k, FLOOR, 8230+k), "T": (-80-k, FLOOR, 8230-k), "F": (-80+k, FLOOR, 8230+k), "O": (-80+k, FLOOR, 8230-k)}
OUT = {"P": (-90, 645), "T": (-30, 645), "F": (-60, 560), "O": (-20, 560)}; RUN = {"P": "501b", "T": "501a", "F": "503b", "O": "503a"}
TOP, BOT, WAY = 8154, 8134, 3                            # the slide's two rows of holes; a way's radius
SX, SY, SZ, TRAVEL = (-153, -7), 606, 8144, 8            # the long screws; the slide's axis and travel
MOD = {"outlet": (8030, 8112, 672, (8071,)), "slide": (8118, 8170, 681, (8144,)), "port": (8176, 8350, 690, (8198, 8328))}
def body(m):
    z0, z1, y, zs = MOD[m]; return [C(-177, 17, FACE, y, 14, "z", z0+7, z1-7), C(-172, 12, FACE, y-5, 14, "z", z0, z1)], [g for x in SX for z in zs for g in (R((x, FACE-1, z), F, 200, 4.4), R((x, y-2, z), F, 9, 10.3))]
def slot(*q): return kit.prism([P(*p) for p in q], "y", .531, .571)              # the cable's way down the modules' backs
def bore(a, b, r=WAY): return tube([a, b], r, m=10)
def drill(*pts): return tube(pts, WAY, m=10)
ways_in = {}                                             # every drilled way from port to pipe, for the checks
for n, (x, z, q) in LINES.items():
    v = VALVE[n]; o = OUT[n]; mid = {"P": [(x, 600, q)], "T": [(x, 585, q)]}.get(n, [])
    ways_in[n] = dict(port=[(v[0], 617, v[2]), (x, FACE-1, z)], upper=[(x, FACE+1, z), (x, 511, z), (x, 511, TOP), (x, FACE+1, TOP)], slide=[(x, FACE-1, TOP), (x, SY-11, TOP)], slide_out=[(x, SY-11, BOT), (x, FACE-1, BOT)],
                      lower=[(x, FACE+1, BOT), (x, 511, BOT), (x, 511, q), (x, FACE+1, q)], outlet=[(x, FACE-1, q), *mid, (*o, q), (*o, 8058)])
def drawn(part): return [g for w in ways_in.values() for g in drill(*w[part])]
seals = [(x, FACE, z) for n, (x, a, b) in LINES.items() for z in (a, TOP, BOT, b)]
def holes(pn): return [q for p in pieces if p.pn == pn for q in p.placed]

# --- pipes and what joins them ----------------------------------------------------------------------------------------------
def sleeve(r, a, b, q): c = along(r, a, b); return [L(u, tuple(v+(w-t)*.02 for v, w, t in zip(v_, v_, u)), q, m=20) for u, v_ in zip(c, c[1:])]
def back(n, y): return cut_at(route(n), 1, y)[0]          # the block's own part of a run
def along(pts, a, b):
    """The stretch of a run between two lengths from its start."""
    out, s = [], 0
    for p, q in zip(pts, pts[1:]):
        d = math.dist(p, q)
        for t in (a, b):
            if s <= t <= s+d and d: out.append((t, tuple(u+(v-u)*(t-s)/d for u, v in zip(p, q))))
        if a < s+d < b: out.append((s+d, q))
        s += d
    return [p for i, (t, p) in enumerate(sorted(out)) if not i or t-sorted(out)[i-1][0] > .01]
def stub(n, y):
    p = back(n, y); p = [(*p[0][:2], 8056), *p[1:]]; return along(p, 0, length(p)-22)
def socket(n, y):
    """A pipe socket on the end of a run: it follows the run's bend, as the accepted one does."""
    r = back(n, y)[::-1]
    mouth = along(r, 0, 1); u = kit._unit([p-q for p, q in zip(*mouth[:2])]); wide = lambda a, b, q: kit.pipe([P(*p) for p in along(r, a, b)], q/1000, m=16); lead_in = wide(28, 46, 11.4); hole = [*wide(0, 46, 10.25), *sleeve(r, 6, 8.4, 11.9), *tube(along(r, 0, 41), 10.25), R(mouth[0], u, 14, 10.25), *lead_in]
    if n.startswith("501"): return [R(mouth[0], u, 14, 13.8), *sleeve(r, 0, 9.5, 17), *sleeve(r, 9.5, 36, 15), *sleeve(r, 36, 40, 13)], [*hole, B(400, 500, 250, y+.25, 6950, 7200)], r      # still in its bend, its mouth cut square
    return [R(r[0], Y, 9.5, 17), R(r[0], Y, 36, 15), R(r[0], Y, 40, 13.2)], hole, r
def ringat(n): r = A[n][2]; a, b = along(r, 6.3, 8.1)[0], along(r, 6.3, 8.1)[-1]; return [R(a, kit._unit([q-p for p, q in zip(a, b)]), 1.8, 11.8, 9.9)]
def grub(r, t): p = along(r, t, t+1)[0]; return [R((p[0]+9.2, p[1], p[2]), X, 5.2, 2.5, m=10)], [R((p[0]+9, p[1], p[2]), X, 9, 2.6, m=10)]
def nut(x, y): return [R((x, y, 8018), Z, 12, 18), H((x, y, 8003), Z, 15, 31.2), R((x, y, 7996), Z, 7, 16), R((x, y, 7992), Z, 4, 12), R((x, y, 8030), Z, 14, 14.4)], [R((x, y, 7990), Z, 60, 10.3)]
def seat(x, y): return [R((x, y, 8029), Z, 15.2, 14.6), R((x, y, 8044), Z, 8, 14.6, r2=10.4), R((x, y, 8050), Z, 8, 10.4)]
A = {n: socket(RUN[n], 290 if n in "PT" else 150) for n in "PTFO"}; A["E"] = socket("510", 150); E_ = A["E"][2][0]
A["E"][1].extend([R((E_[0], E_[1]-1, E_[2]), Y, 17.2, 12.6), R((E_[0], E_[1]+5, E_[2]), Y, 3.4, 14.4), *[kit.prism([P(E_[0]+r*math.cos(math.radians(b)), E_[2]+r*math.sin(math.radians(b))) for r, b in ((8, a-16), (14.2, a-16), (14.7, a), (14.2, a+16), (8, a+16))], "y", (E_[1]-1)/1000, (E_[1]+8.4)/1000) for a in (90, 270)]])      # the harness's plug: in, a quarter turn, two lugs behind the lip
lead = [(-80, 600, 8230), (-80, 560, 8230), (-80, 560, 8098), (-100, 560, 8052), *back("510", 150)[:1]]; full = back("510", 150); full = along(full, 0, length(full)-14)
trio = [A[n] for n in "OFE"]; G = {n: grub(A[n][2], 29) for n in A}; STUB = {n: stub(RUN[n], 290 if n in "PT" else 150) for n in OUT}
def onto(n, d): a, b = along(A[n][2], 22, 24)[0], along(A[n][2], 22, 24)[-1]; return ways([d*(p-q)/math.dist(a, b) for p, q in zip(a, b)])      # square onto the pipe's end
RISE = A["P"][2][0][2]-A["T"][2][0][2]                    # between the two oil pipes' ends
RING = [R((-80, 682, 8230), F, 8, 44, 35, m=40), R((-80, 676.5, 8230), F, 5.5, 41, 38.2, m=40)]
def lug(a, w, r0, r1, y0, y1): return [kit.prism([P(-80+r*math.cos(math.radians(b)), 8230+r*math.sin(math.radians(b))) for r, b in ((r0, a-w), (r1, a-w), (r1/math.cos(math.radians(w)), a), (r1, a+w), (r0, a+w))], "y", y0/1000, y1/1000)]

Q = dict(carry="pocket")
def part(name, m, *cuts, **k): a, c = body(m); return dict(name=name, add=a, cut=c+[g for v in cuts for g in v], mat="frame", made="cast aluminium", **k)
def make(pn, page, name, add, job, joint, holds, **k): return Piece(pn, name, page, add, job, joint, holds, **k)
def mod(pn, page, m, name, job, holds, way, cuts, apart): a, c = body(m); return make(pn, page, name, a, job, "Long screws to the backbone", holds, cut=c+cuts, way=way, carry="two-hand", mat="frame", made="machined aluminium", apart=apart)
UPW = ways((0, 220, 0))
pieces = [
    # the shut-off module, on its face
    mod("LG-702", "b1", "slide", "Shut-off module", "Shuts all four lines of the leg at once", "The bench's stand", UPW, [slot((-69, 8117), (-69, 8171), (-91, 8171), (-91, 8117)), *drawn("slide"), *drawn("slide_out"), R((-178, SY, SZ), X, 196, 13.05, m=32), R((-61, 531, SZ), F, 62, 4.6), R((-61, 531, SZ), F, 14, 6)], P(0, 330, 0)),
    make("LG-703", "b1", "Shut-off slide", [R((-177, SY, SZ), X, 186, 13, m=32)], "Four grooves lead the four lines past it; pushed 8 mm on, it shuts them", "The two long screws run through its slots and are its stops", "A ball clicks into its groove", mat="steel", made="hardened steel", way=ways((230, 0, 0)), apart=P(230, 330, 0),
         cut=[g for x, *_ in LINES.values() for g in [R((x-3.2, SY, SZ), X, 6.4, 13.2, 8.5, m=32)]]+[R((x-3.8, SY, SZ), X, 7.6, 13.2, 10.5, m=32) for x in (-61, -61-TRAVEL)]+[R((x-1.2, SY, SZ), X, 2.4, 13.2, 11.4, m=32) for x in (-146, -22)]+[B(x-TRAVEL-4.6, x+4.6, SY-14, SY+14, SZ-4.7, SZ+4.7) for x in SX]),
    make("OR-026", "b1", "Round seal Ø26", oring((-146, SY, SZ), X, 12.2)+[], "Keeps oil and propellant off the slide's ends", "Squeezed between slide and bore", "Lies in the slide's groove", at=(P(0, 0, 0), P(124, 0, 0)), way=ways((230, 0, 0)), mat="rubber", made="rubber", apart=P(230, 330, 0), **Q),
    make("B-08", "b1", "Steel ball 8", [kit.ball(P(-61, SY-14.5, SZ), .004, n=8)], "Clicks into the slide's two grooves: open, shut", "Pushed by its spring", "Lies in its hole", mat="steel", made="bearing steel", ready="Hardened ball, 8 mm", way=ways((0, -90, 0)), apart=P(0, 200, 0), **Q),
    make("LG-721", "b1", "Click spring", coil((-61, 546, SZ), F, 41, 3.2, 1.2, 8), "Presses the ball into the groove", "Shut in by its screw", "Lies in its hole", mat="yellow", made="spring steel", way=ways((0, -90, 0)), apart=P(0, 170, 0), **Q),
    make("G-12012", "b1", "Set screw M12×12", [R((-61, 533.5, SZ), F, 12, 5.9)], "Shuts the click's hole and loads the spring", "Threads in the module", "Its thread", cut=[kit.hexa(P(-61, 532, SZ), F, .007, .006)], mat="steel", way=ways((0, -90, 0)), apart=P(0, 140, 0), tool="hex key", **Q),
    # the dry-break module
    mod("LG-705", "b3", "port", "Dry-break module", "The loop plugs in here; its four valves are shut whenever it isn't", "The bench's stand", UPW, [slot((-69, 8175), (-69, 8231), (-91, 8231), (-91, 8175)), *drawn("port"), R((-80, FLOOR, 8230), F, 40, 35, m=40), R((-80, 676, 8230), F, 6, 41.3, m=40), R((-80, 681.9, 8230), F, 9, 44.2, m=40), R((-80, 531, 8230), F, 124, 10.2), R((-80, 650, 8230), F, 12, 9.2), R((-80, 616.6, 8230), F, 2, 11.6), *[g for v in VALVE.values() for g in cell(v, D)]], P(0, 330, 0)),
    *[make(pn, "b3", SHARED[pn][0], f(VALVE["P"], D)[0] if f is not cell_spring else f(VALVE["P"], D), job, joint, holds, cut=f(VALVE["P"], D)[1] if f is not cell_spring else [], at=[P(*[a-b for a, b in zip(v, VALVE["P"])]) for v in VALVE.values()], way=ways((0, 110, 0)), mat=SHARED[pn][2], made=SHARED[pn][1], apart=P(0, 330+up, 0), **Q)
      for pn, f, up, job, joint, holds in (("LG-711", cell_spring, 95, "Shuts the valve", "Shut in behind the poppet", "Drops into its hole"), ("LG-710", cell_poppet, 140, "Its cone shuts the line; the loop's probe pushes it open", "Held in by its seat", "Its spring"), ("LG-712", cell_seat, 175, "The poppet's cone closes against it", "Threads into the module", "Its thread"))],
    make("LG-707", "b4", "Port lead", [R((-80, 620, 8230), F, 34.8, 10), R((-80, 654.8, 8230), F, 7.2, 9), *tube(lead[:2]+lead[2:4]+full, 10), ], "Takes power and data from the port through the block to the harness", "A spring ring behind the contacts", "Tight in its hole", cut=[R((-80+5*math.cos(math.radians(72*i)), 657, 8230+5*math.sin(math.radians(72*i))), F, 6, 1.2, m=8) for i in range(5)]+G["E"][1]+[B(300, 345, 100, 166.6, 7855, 7900)],
         way=ways((0, -140, 0)), mat="rubber", made="rubber and copper", ready="Loom: a potted contact set with its cable; nobody opens one", apart=P(0, 60, 0)),
    make("R-22", "b4", "Spring ring Ø22", [R((-80, 617, 8230), F, 1.4, 11.4, 10.2)], "Keeps the contacts from being pushed out of the port", "Snaps into the module's groove", "Its own spring", way=ways((0, -90, 0)), mat="steel", made="spring steel", apart=P(0, 200, 0), **Q),
    make("LG-706", "b4", "Port ring", RING, "Three slots take the loop's three lugs; a sixth of a turn locks them behind it", "Threads into the module", "Its thread", cut=[g for a in (90, 210, 330) for g in lug(a, 16, 34, 37.6, 676, 691)], way=ways((0, 90, 0)), mat="steel", made="stainless steel", apart=P(0, 545, 0), **Q),
    # the backbone; the modules are set down on it
    make("LG-701", "b5", "Backbone", [C(-230, 70, 490.5, FACE, 10, "z", 8030, 8350)], "Carries the three modules on the leg and leads the lines from one to the next", "Four M24 bolts to the leg's service arm, as now", "The bench's long hold", mat="frame", made="forged aluminium", way=ways((0, -300, 0)), carry="two-hand", apart=P(0, 0, 0),
         cut=[R((x, 480, z), F, 60, 13) for x in (-205, 45) for z in (8055, 8325)]+[B(a, b, 480, 545, 8095, 8285) for a, b in ((-261, -200), (40, 101))]+[B(-173, 13, 525, 533, z, z+6) for z in (8112, 8170)]+[R((x, 514-2, z), F, 30, 4) for x in SX for m in MOD for z in MOD[m][3]]
             +[g for x, a, b in LINES.values() for g in (R((x, 511, TOP-3), Z, 200, 3.5), R((x, 511, 8339), Z, 12, 5.1), R((x, 511, 8029), Z, BOT+3-8029, 3.5), R((x, 511, 8029), Z, 12, 5.1))]+[R((x, 511, z), F, 25, WAY) for x, _, z in seals]+[R((x, 530.4, z), F, 3, 6.9, 5.1) for x, _, z in seals]),
    make("G-10010", "b5", "Way plug M10×10", [R((0, 511, 8340), Z, 10, 5)], "Shuts the end of a drilled way", "Threads into the backbone", "Its thread", cut=[kit.hexa(P(0, 511, 8345), Z, .006, .005)], mat="steel", way=ways((0, 0, 70)), tool="hex key", apart=P(0, 0, 90), at=[P(x, 0, 0) for x, *_ in LINES.values()], **Q),
    make("G-10010@low", "b5", "Way plug M10×10", [R((0, 511, 8030), Z, 10, 5)], "Shuts the end of a drilled way", "Threads into the backbone", "Its thread", cut=[kit.hexa(P(0, 511, 8029), Z, .006, .005)], mat="steel", way=ways((0, 0, -70)), tool="hex key", apart=P(0, 0, -90), at=[P(x, 0, 0) for x, *_ in LINES.values()], **Q),
    make("OR-013", "b6", "Round seal Ø13", oring((0, FACE-.7, 0), F, 6), "Keeps a line tight where it crosses into a module", "Squeezed under the module", "Lies in its groove", mat="rubber", made="rubber", way=[], apart=P(0, 60, 0), at=[P(x, 0, z) for x, _, z in seals], **Q),
    mod("LG-708", "b7", "outlet", "Outlet module", "Turns the four lines downwards into their pipes", "Lies on the backbone, against the lower key plate", UPW, [slot((-69, 8113), (-69, 8096), (-91, 8096), (-91, 8113)), slot((-69, 8097), (-88.5, 8051), (-111.5, 8051), (-91, 8097)), slot((-88.5, 8052), (-88.5, 8029), (-111.5, 8029), (-111.5, 8052)), R((-100, 560, 8029), Z, 14, 11.6), R((-100, 560, 8035), Z, 6, 14.6), B(-105, -95, 545, 575, 8029, 8036), *[g for o in OUT.values() for g in seat(*o)], *drawn("outlet")], P(0, 330, 0)),
    make("LG-704", "b7", "Key plate", [C(-172, 12, 525, 640, 5, "z", 8112, 8118)], "Carries the modules' weight, so the screws only pull; a leak runs out along it, where it shows", "Shut in between two modules", "Stands in the backbone's slot", cut=[B(-91, -69, 524, 571, 8111, 8119)], mat="steel", made="steel", way=ways((0, 160, 0)), apart=P(0, 165, 0), at=(P(0, 0, 0), P(0, 0, 58))),
    *[make(f"H-08{n}", "b8", f"Long screw M8×{n}", screw((SX[0], y, z), D, 8, n+2, head=4, flats=12.1), f"Holds the {name} on the backbone"+(" and stops the slide" if m == "slide" else ""), "Threads in the backbone", "Its thread", at=[P(a, 0, b) for a in (0, 146) for b in zz], way=ways((0, 190, 0)), mat="yellow", tool="torque wrench", apart=P(0, 590 if m == "port" else 520, 0), **Q)
      for m, n, y, z, zz, name in (("outlet", 155, 672, 8071, (0,), "outlet module"), ("slide", 165, 681, 8144, (0,), "shut-off module"), ("port", 175, 690, 8198, (0, 130), "dry-break module"))],
    *[make("W-08@"+m, "b8", "Washer M8", washer((SX[0], y-2, z), D, 8, 10), "Spreads the screw's pull", "Under its screw", "Lies in its recess", at=[P(a, 0, b) for a in (0, 146) for b in zz], way=ways((0, 190, 0)), mat="steel", apart=P(0, 560 if m == "port" else 490, 0), **Q) for m, y, z, zz in (("outlet", 672, 8071, (0,)), ("slide", 681, 8144, (0,)), ("port", 690, 8198, (0, 130)))],
    # the pipes
    *[make(f"LG-{717+i}", "b9", f"{name} pipe", tube(STUB[n], 10), f"Takes the {what} round to the leg's inner side", "A ring bites into it as its nut is tightened", "Pushed into the outlet module", cut=[*tube(STUB[n], 7.5), R((*OUT[n], 8050), Z, 10, 7.5), *G[n][1], L(STUB[n][-2], tuple(2*b-a for a, b in zip(*STUB[n][-2:])), 7.5)], way=ways((0, 0, -70)), mat="steel", made="stainless steel pipe", apart=P(0, 0, -160))
      for i, (n, name, what) in enumerate((("P", "Pressure", "oil out"), ("T", "Return", "oil back"), ("F", "Fuel", "fuel"), ("O", "Oxidiser", "oxidiser")))],
    make("LG-714", "b9", "Bite ring", [R((0, 0, 8044.2), Z, 7, 14, 10.1, 11.2)], "Squeezed into the pipe by the nut: holds it and seals it", "Bites into the pipe", "Slid on the pipe", mat="brass", made="brass", at=[P(*o, 0) for o in OUT.values()], way=ways((0, 0, -60)), apart=P(0, 0, -95), **Q),
    make("LG-713", "b9", "Union nut", nut(0, 0)[0], "Pulls the pipe tight", "Threads into the outlet module", "Its thread", cut=nut(0, 0)[1], mat="steel", made="stainless steel", at=[P(*o, 0) for o in OUT.values()], way=ways((0, 0, -60)), tool="spanner", apart=P(0, 0, -115), **Q),
    make("LG-709", "b10", "Cable gland", [R((-100, 560, 8006), Z, 24, 15), R((-100, 560, 8030), Z, 11, 11), B(-114, -86, 556, 564, 8036, 8040)], "Holds the cable where it leaves the block", "A quarter turn: two ears behind the module's edge", "Slid on the cable", cut=[R((-100, 560, 8000), Z, 50, 10.15)], mat="steel", made="stainless steel", way=[], tool="hand", apart=P(0, 0, -60), **Q),
    make("OR-020", "b10", "Round seal Ø20", ringat("O"), "The thigh's pipe is pushed through it and is tight", "Squeezed round the thigh's pipe", "Lies in the socket's groove", mat="rubber", made="rubber", at=(P(0, 0, 0), P(0, 0, 30)), way=onto("O", 60), apart=P(0, -100, 0), **Q),
    make("OR-020@pipe", "b10", "Round seal Ø20", ringat("T"), "The thigh's pipe is pushed through it and is tight", "Squeezed round the thigh's pipe", "Lies in the socket's groove", mat="rubber", made="rubber", at=(P(0, 0, 0), P(0, 0, RISE)), way=onto("T", 60), apart=P(0, -100, 0), **Q),
    make("LG-715", "b10", "Triple socket", [g for a in trio for g in a[0]], "Holds two pipes and the cable at their distance; the thigh's runs push in from behind", "Three set screws in the runs' grooves", "Slides onto all three runs at once", cut=[g for a in trio for g in a[1]]+[g for n in "OFE" for g in G[n][1]], mat="steel", made="stainless steel casting", way=onto("O", 50), apart=P(0, -60, 0)),
    make("LG-716", "b10", "Pipe socket", A["T"][0], "The thigh's pipe pushes in from behind", "A set screw in the pipe's groove", "Slides onto the pipe", cut=A["T"][1]+G["T"][1], mat="steel", made="stainless steel casting", at=(P(0, 0, RISE), P(0, 0, 0)), way=onto("T", 50), apart=P(0, -60, 0)),
    make("G-05005", "b10", "Set screw M5×5", G["O"][0], "Keeps a socket on its pipe", "Threads in the socket", "Its thread", at=[tuple(a-b for a, b in zip(G[n][0][0].lo, G["O"][0][0].lo)) for n in "OFETP"], way=ways((60, 0, 0)), mat="steel", tool="hex key", apart=P(70, -60, 0), **Q),
]

pages = [
    Page("b1", "Shut-off slide", "push it through", "bench", "Fit the shut-off slide first.", "A block with four pairs of holes in its back. The slide goes in from the side, then ball, spring and screw behind it."),
    Page("b2", "Click over", "push from either end", "bench", "Push the shut-off slide over and back first.", "Push one end: a click, and all eight holes go dark. Push the other end: a click, and they are open.", kind="test", extra=12),
    Page("b3", "Dry-break valves", "drop in, thread by hand", "bench", "Screw in all four valve seats first.", "Spring, poppet, seat, four times round the port. Each springs shut."),
    Page("b4", "Port", "push from behind, snap", "bench", "Screw the port ring on first.", "The contacts and their cable come up through the middle and a ring snaps in behind them. The port ring closes the front."),
    Page("b5", "Backbone", "hex key", "bench", "Screw all eight plugs into the backbone first.", "One thick plate, drilled through its length for four lines. A plug shuts each end."),
    Page("b6", "Backbone seals", "lay in", "bench", "Lay all sixteen seals in the backbone first.", "Sixteen small seals, one round each hole."),
    Page("b7", "Three modules", "set down in turn", "bench", "Set all three modules on the backbone first.", "Dry-break module, key plate, shut-off module, key plate, outlet module. Each goes down over the cable."),
    Page("b8", "Long screws", "torque wrench", "bench", "Tighten the eight long screws first.", "Eight screws as long as a hand go right through. The middle two run through the slide."),
    Page("b9", "Pipes", "push in, spin the nut", "bench", "Tighten the four pipe nuts first.", "Four bent pipes. Slip the nut and the bite ring on, push the pipe up into its hole, spin the nut."),
    Page("b10", "Sockets", "slide on, twist, hex key", "bench", "Screw the sockets to the pipes first.", "The cable's gland twists home. Three runs share one socket, two have their own: the thigh's pipes will push into them.")]
FITS = [("B-08", "LG-703", "the ball rides over the ridge between its two grooves"), ("LG-714", "LG-717", "bites into the pipe"), ("LG-714", "LG-718", "bites into the pipe"), ("LG-714", "LG-719", "bites into the pipe"), ("LG-714", "LG-720", "bites into the pipe"), ("OR-026", "LG-703", "stretched over the slide before it goes in"), ("OR-020", "LG-715", "folded to pass the socket's mouth"), ("OR-020@pipe", "LG-716", "folded to pass the socket's mouth")]
SUB = kit.Sub("block", "Service block", (701, 729), [c/1000 for c in (-560, 560, -20, 1000, 6950, 8460)], pages, pieces, fits=FITS, view=(35, 24), down={"bench": (0, -1, 0)},
              moves=[("the slide pushed over", ["LG-703", "OR-026"], lambda t: P(TRAVEL*t, 0, 0)), ("the valves pushed open", ["LG-710"], lambda t: P(0, -6*t, 0), ["LG-711"])])
SUBS = [SUB]
def lines():
    """Every line open from port to pipe with the slide open, shut with it shut; a wall between all ways; ball and seals where they belong."""
    bad = []; every = [q for p in pieces for q in p.placed]; springy = ("LG-710", "LG-711", "LG-712", "OR-013")
    for n, w in ways_in.items():
        bad += [b for part, pts in w.items() for b in open_way(f"line {n}, {part}", pts, [q for q in every if kit.short(q.key) not in springy])]
        x = LINES[n][0]; slide = holes("LG-703")[0]
        for y in (SY-10.5,):
            if any(slide.depth(P(x+d, y, z)) > 0 for d in (-2.9, 0, 2.9) for z in (TOP-2, BOT+2)): bad.append(f"line {n}: the open slide covers its hole")
            shut = slide.moved(P(TRAVEL, 0, 0))
            if any(shut.depth(P(x+d, SY-12.2*math.cos(math.radians(a)), SZ+12.2*math.sin(math.radians(a)))) <= 0 for d in (-3, 0, 3) for a in (-50, 0, 50)): bad.append(f"line {n}: the shut slide lets it through")
    flat = {f"{n} {part}": (pts, WAY if part not in ("upper", "lower") else 3.5) for n, w in ways_in.items() for part, pts in w.items() if part != "slide_out"}
    flat = {k: v for k, v in flat.items()}; cable = {"cable": (lead[1:4], 10)}
    bad += [b for b in apart({**flat, **cable}) if not any(b.split(" and ")[0].startswith(n+" ") and b.split(" and ")[1].startswith(n+" ") for n in LINES)]
    long = {f"long screw {x} {z}": ([(x, 688, z), (x, 513, z)], 4.4) for x in SX for m in MOD for z in MOD[m][3]}; bad += [b for b in apart({**flat, **long, "click": ([(-61, 532, SZ), (-61, 592, SZ)], 6)}) if ("long screw" in b.split(" and ")[0]) != ("long screw" in b.split(" and ")[1])]
    for d in (0, TRAVEL):
        for x in (-146, -22):
            for l in LINES.values():
                if abs(x+d-l[0]) < 1.2+3+1: bad.append(f"slide seal at {x+d} runs over the hole at {l[0]}")
    return bad
def set_down():
    """The real order on the backbone: seals, then module, plate, module, plate, module, each straight down over what lies there."""
    bad = []; of = lambda *n: [q for p in pieces if kit.short(p.pn) in n for q in p.placed]; keys = of("LG-704"); there = of("LG-701", "OR-013")
    turn = [of("LG-705", "LG-707", "LG-706", "R-22", "LG-712"), keys[1:], of("LG-702", "LG-703", "G-12012"), keys[:1], of("LG-708")]
    for group in turn:
        for up in (220, 160, 110, 80, 60, 40, 30, 20, 10, 5, 0):
            for a in group:
                for b in there:
                    if (v := kit.meet(a, b, P(0, up, 0), 250)): bad.append(f"set down, {up} mm up: {a.key} cuts {v*1000:.0f} mm into {b.key}")
        there = there+group
    return bad
def tail():
    """The loop's hanging end behind the block's pipes while the loop is still 45 mm out."""
    loop = [tuple(a+b for a, b in zip(p, (0, 45, 0))) for p in along(route("255_parked"), 600, 1440)]; return [f"the loop's tail, 45 mm out, meets {q.key}" for q in (q for p in pieces if p.page in ("b9", "b10") for q in p.placed) for p in loop if q.depth(P(*p)) > -.026][:3]
def extra():
    port = lambda p: math.hypot(p[0]+80, p[2]-8230) < 38 and p[1] > 640       # the valves' faces, contacts and lug slots inside the port
    return lines()+tail()+set_down()+["outline: "+b for b in outline([q for p in pieces for q in p.placed], Mesh("service-block", "LG-250-L__001"), 4, skip=("OR-020",), new=port)]
if __name__ == "__main__": sys.exit(bool(run(SUBS, extra, "block")))
