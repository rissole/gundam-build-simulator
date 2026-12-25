"""The knee manifold LG-500 and the feed manifold LG-505 from single pieces. See README.md. Leg-local millimetres.

    python3 design/legs/services/manifolds.py            checks both; writes manifolds.csv
"""
import math, sys
from common import *
OUT, UP, DN = neg(Y), Z, neg(Z)                          # the knee manifold faces the rear; the feed manifold stands on the cradle
Q = dict(carry="pocket")
def make(pn, page, name, add, job, joint, holds, **k): return Piece(pn, name, page, add, job, joint, holds, **k)
def drill(pts, r=4): return tube(pts, r, m=10)
STEEL = dict(mat="steel", made="stainless steel"); RUB = dict(mat="rubber", made="rubber"); COP = dict(mat="copper", made="copper")

# --- the knee manifold: oil in from the thigh, shared to both cylinders ----------------------------------------------------------
RV, SD = 6940, 6825                                      # heights of the relief valve and the shock damper, both on X 0
KP = {"port": [(134, -380, 7076), (45, -380, 7076), (45, -396, 7076), (45, -396, 6825), (45, -372, 6825), (0, -372, 6825), (0, -386, 6825)], "relief": [(45, -396, RV), (45, -372, RV), (0, -372, RV), (0, -384, RV)], "hoses": [(134, -395, 6860), (-134, -395, 6860)]}
KT = {"port": [(134, -380, 7044), (-45, -380, 7044), (-45, -374, 7044), (-45, -374, 6811)], "relief": [(-18, -402, RV), (-45, -402, RV), (-45, -374, RV)], "hoses": [(136, -374, 6800), (136, -370, 6800), (136, -370, 6811), (-136, -370, 6811), (-136, -370, 6800), (-136, -374, 6800)]}
BOLT = [(x, z) for x in (-110, 110) for z in (6790, 6990)]
SEATS = [((145, -380, 7044), X), ((145, -380, 7076), X), ((145, -395, 6860), X), ((-145, -395, 6860), neg(X))]
def cavity(z): return [R((0, -425, z), Y, 40.2, 20), R((0, -431, z), Y, 12, 24.1), R((0, -436, z), Y, 6, 27.2)]
def spin(o, d): return [kit.turned((0, 0, 0), Z, 0 if d == X else 180)]
def port_seat(o, d): at = lambda t: tuple(p-t*q for p, q in zip(o, d)); return [R(at(5), d, 5, 14), R(at(16), d, 11.2, 12.4)], [R(at(10), d, 11, 11), R(at(17), d, 9, 5)]
def port_cut(o, d): at = lambda t: tuple(p-t*q for p, q in zip(o, d)); return [R(at(5), d, 6, 14.2), R(at(17.2), d, 13, 12.5)]
knee = [
    make("LG-750", "k1", "Manifold body", [C(-145, 145, 6750, 7095, 11, "y", -418, -366), C(-140, 140, 6755, 7090, 9, "y", -424, -360.5), C(-75, 75, 6788, 6980, 14, "y", -435, -422)], "Shares the thigh's oil out to both knee cylinders and gathers it again", "Four M12 bolts to the thigh beam, as now", "The bench's stand", mat="frame", made="cast titanium, its ways cored", carry="two-hand", way=ways((0, -250, 0)), apart=P(0, 0, 0),
         cut=[g for x, z in BOLT for g in (B(min(x*2, x*.77), max(x*2, x*.77), -450, -380, z-23, z+23), R((x, -381, z), Y, 30, 7))]+[g for w in (KP, KT) for p in w.values() for g in drill(p)]+cavity(RV)+cavity(SD)+[R((0, -386, z), Y, 14, 5) for z in (RV, SD)]+[g for o, d in SEATS for g in port_cut(o, d)]+[R((136*s, -424.5, 6800), Y, 44.5, 17.2) for s in (1, -1)]+[g for s in (1, -1) for g in (R((136*s, -381, 6800), Y, 8.4, 8.1), R((136*s, -374, 6800), Y, 5, 4))]),
    make("G-12016", "k1", "Copper ring Ø24", [R((145-17.1, -380, 7044), X, 1, 12.3, 5.2)], "Seals a port seat", "Squeezed under the seat", "Lies in the port", at=[P(0, 0, 0), P(0, 0, 32), P(0, -15, -184), P(-273.2+.4, -15, -184)][:3], way=ways((70, 0, 0)), apart=P(45, 0, 0), **COP, **Q),
    make("G-12016@far", "k1", "Copper ring Ø24", [R((-145+16.1, -395, 6860), X, 1, 12.3, 5.2)], "Seals a port seat", "Squeezed under the seat", "Lies in the port", way=ways((-70, 0, 0)), apart=P(-45, 0, 0), **COP, **Q),
    make("LG-751", "k1", "Port seat", port_seat(*SEATS[0])[0], "A pipe's or a hose's nut screws on here", "Threads into the body", "Its thread", cut=port_seat(*SEATS[0])[1], at=[P(0, 0, 0), P(0, 0, 32), P(0, -15, -184)], way=ways((70, 0, 0)), apart=P(80, 0, 0), tool="spanner", **STEEL, **Q),
    make("LG-751@far", "k1", "Port seat", port_seat(*SEATS[3])[0], "The outer hose's nut screws on here", "Threads into the body", "Its thread", cut=port_seat(*SEATS[3])[1], way=ways((-70, 0, 0)), apart=P(-80, 0, 0), tool="spanner", **STEEL, **Q),
    make("LG-752", "k2", "Relief cone", [R((0, -391, RV), Y, 9, 9, r2=3), R((0, -399, RV), Y, 8, 9), R((0, -409, RV), Y, 10, 5)], "Shut by its spring; if the knee takes too hard a knock it lifts and lets oil across to the return", "Held in by the cap", "Its spring", way=ways((0, -80, 0)), apart=P(0, -45, 0), mat="brass", made="bronze", **Q),
    make("LG-753", "k2", "Relief spring", coil((0, -399.2, RV), OUT, 18, 8, 2.6, 4), "Sets how hard a knock it takes", "Shut in by the cap", "Stands on the cone", way=ways((0, -80, 0)), apart=P(0, -80, 0), mat="yellow", made="spring steel", **Q),
    make("W-20", "k2", "Shim Ø20", [R((0, -418.6, RV), Y, 1.2, 10.5, 4)], "One more shim, a harder spring", "Shut in by the cap", "Lies on the spring", at=[P(0, -1.4*i, 0) for i in range(2)], way=ways((0, -80, 0)), apart=P(0, -110, 0), **STEEL, **Q),
    make("LG-754", "k3", "Damper piston", [R((0, -400, SD), Y, 15, 19.8)], "Oil pushes it back when the knee is jolted, so the shock dies in the springs", "Held in by springs and cap", "Tight on its seal", cut=[R((0, -395, SD), Y, 4, 20, 16.4), R((0, -401, SD), Y, 7, 12)], way=ways((0, -80, 0)), apart=P(0, -50, 0), mat="steel", made="hardened steel", **Q),
    make("OR-040", "k3", "Round seal Ø40", [R((0, -394.6, SD), Y, 3.2, 19.9, 16.6)], "Keeps the oil in front of the piston", "Squeezed between piston and body", "Lies in the piston's groove", way=ways((0, -80, 0)), apart=P(0, -50, 0), **RUB, **Q),
    make("LG-755", "k3", "Cup spring", [R((0, -402.4, SD), Y, 2.3, 17.5, 6)], "Eight steel cups, set mouth to mouth and back to back, make one very stiff spring", "Shut in by the cap", "Lies on the one before", at=[P(0, -2.4*i, 0) for i in range(8)], way=ways((0, -80, 0)), apart=P(0, -95, 0), mat="yellow", made="spring steel", **Q),
    make("OR-050", "k2", "Round seal Ø50", [R((0, -430.8, RV), Y, 1.6, 27, 24.2)], "Seals the cap", "Squeezed under the cap's rim", "Lies on its step", way=ways((0, -80, 0)), apart=P(0, -130, 0), **RUB, **Q),
    make("LG-756", "k2", "Manifold cap", [R((0, -435, RV), Y, 4.4, 27), R((0, -431, RV), Y, 11, 24)], "Shuts the relief valve in", "Threads into the body", "Its thread", cut=[H((0, -436, RV), Y, 7, 31)], way=ways((0, -80, 0)), apart=P(0, -150, 0), tool="hex key", **STEEL, **Q),
    make("OR-050@damper", "k3", "Round seal Ø50", [R((0, -430.8, SD), Y, 1.6, 27, 24.2)], "Seals the cap", "Squeezed under the cap's rim", "Lies on its step", way=ways((0, -80, 0)), apart=P(0, -130, 0), **RUB, **Q),
    make("LG-756@damper", "k3", "Manifold cap", [R((0, -435, SD), Y, 4.4, 27), R((0, -431, SD), Y, 11, 24)], "Presses the cup springs together", "Threads into the body", "Its thread", cut=[H((0, -436, SD), Y, 7, 31)], way=ways((0, -80, 0)), apart=P(0, -150, 0), tool="hex key", **STEEL, **Q),
    make("OR-016", "k4", "Round seal Ø16", [R((136, -376.6, 6800), Y, 1.6, 7.9, 5.8)], "Seals an elbow", "Squeezed in the elbow's hole", "Lies in the elbow's groove", at=(P(0, 0, 0), P(-272, 0, 0)), way=ways((0, -80, 0)), apart=P(0, -50, 0), **RUB, **Q),
    make("LG-757", "k4", "Port elbow", [B(127, 141, -408.5, -380, 6789, 6811), R((140, -395, 6800), X, 5, 14), R((136, -380, 6800), Y, 7, 8)], "Lifts the return port out past a bolt's head, to where the hose's nut reaches it", "Threads into the body", "Its thread", cut=[R((135, -395, 6800), X, 11, 11), *drill([(136, -369, 6800), (136, -395, 6800), (139, -395, 6800)]), R((136, -376.8, 6800), Y, 2, 9, 5.7)], around=(2, P(0, -395, 6800), Y), way=ways((0, -80, 0)), apart=P(0, -80, 0), tool="hand", **STEEL, **Q)]
kpages = [
    Page("k1", "Port seats", "thread in, spanner", "bench", "Screw in all four port seats first.", "A pocketed block, full of holes that meet inside. Four steel seats go into its sides on copper rings."),
    Page("k2", "Relief valve", "drop in, spin the cap down", "bench", "Shut the relief valve with its cap first.", "Cone, spring, two shims, cap: the knee's safety valve."),
    Page("k3", "Shock damper", "stack, squeeze down", "bench", "Shut the shock damper with its cap first.", "A piston, then eight steel cups, one this way, one that way. The cap presses the stack tight."),
    Page("k4", "Port elbows", "wind in until it faces out", "bench", "Turn both port elbows outwards first.", "Two small elbows wind in on seals. The last half turn brings each mouth round to its hose.")]
KNEE = kit.Sub("knee-manifold", "Knee manifold", (750, 764), [c/1000 for c in (-146, 146, -437, -360, 6749, 7096)], kpages, knee, view=(-150, 24), down={"bench": (0, 1, 0)}, fits=[("LG-752", "LG-750", "the cone sits in its seat")], moves=[("the damper pushed back", ["LG-754", "OR-040"], lambda t: P(0, -5*t, 0), ["LG-755"]), ("the relief cone lifted", ["LG-752"], lambda t: P(0, -6*t, 0), ["LG-753"])])

# --- the feed manifold: fuel and oxidiser from the thigh, shared to both engines, each through a flame trap ------------------------
TRAP = {"O": -868, "F": -912}; W = 3
FO = {"in": [(112, -722, 4600), (125, -722, 4600), (125, -722, 4540), (50, -722, 4540), (50, -835, 4504), (50, -868, 4504), (9, -868, 4504)], "out": [(0, -868, 4484), (0, -868, 4478), (25, -868, 4478), (25, -790, 4480), (29, -790, 4500), (29, -711, 4560)], "side": [(29, -790, 4500), (139, -790, 4500)]}
FF = {"in": [(112, -762, 4600), (125, -762, 4600), (125, -762, 4562), (-50, -762, 4562), (-50, -835, 4504), (-50, -912, 4504), (-9, -912, 4504)], "out": [(0, -912, 4484), (0, -912, 4478), (-25, -912, 4478), (-25, -790, 4480), (-29, -790, 4500), (-29, -711, 4560)], "side": [(-29, -790, 4500), (-139, -790, 4500)]}
fways = [g for w in (FO, FF) for p in w.values() for g in drill(p, W)]
TS = [(112, -743), (112, -779)]                           # the turret's two screws, from below
lead = [(112, -802, 4600), (140, -802, 4600), (140, -712, 4600)]
def gas_seat(y): return [R((100, y, 4600), X, 4, 12.8), R((104, y, 4600), X, 7, 11.6)], [R((99, y, 4600), X, 9, 9.5), R((99, y, 4600), X, 14, 3.2)]
feed = [
    make("LG-765", "f1", "Feed body", [C(-150, 150, -960, -815, 8, "z", 4465, 4519), C(-146, 146, -956, -819, 7, "z", 4460.5, 4500), C(-54, 54, -942, -838, 8, "z", 4510, 4525), C(-145.5, 145.5, -816, -704.5, 7, "z", 4460.5, 4553), B(-120, 145, -815.4, -704.5, 4470, 4550), B(-124, 145.5, -786, -704.5, 4550, 4580), B(92, 145.5, -815, -704.5, 4550, 4580), *[R((139*s, -790, 4500), (s, 0, 0), 11, 18) for s in (1, -1)], *[R((29*s, -706, 4560), Y, 6, 19) for s in (1, -1)]], "Shares fuel and oxidiser out to both engines", "Four M12 bolts to the thruster cradle, as now", "The bench's stand", mat="frame", made="cast titanium, its ways cored", carry="two-hand", way=ways((0, 0, 250)), apart=P(0, 0, 0),
         cut=[g for x in (-100, 100) for y in (-930, -830) for g in (B(min(x*.8, x*2), max(x*.8, x*2), y-20, y+20, 4480, 4550), R((x, y, 4455), Z, 60, 7))]+[B(-64, 64, -990, -690, 4440, 4468.5)]+fways+[g for y in TRAP.values() for g in (R((0, y, 4484), Z, 40, 10.05), R((0, y, 4515), Z, 20, 13))]+[R((29*s, -710, 4560), Y, 12, 11) for s in (1, -1)]+[R((140*s, -790, 4500), (s, 0, 0), 12, 11) for s in (1, -1)]
             +[g for x, y in TS for g in (R((x, y, 4455), Z, 130, 4.4), R((x, y, 4455), Z, 15.2, 7))]+[R((125, y, 4578.6), Z, 3, 6.9, 5.1) for y in (-722, -762)]),
    make("OR-016@trap", "f1", "Round seal Ø16", [R((0, -868, 4484), Z, 1.6, 7.9, 5.8)], "Seals the trap's foot", "Squeezed under the trap", "Lies on the hole's floor", at=(P(0, 0, 0), P(0, -44, 0)), way=ways((0, 0, 70)), apart=P(0, 0, 50), **RUB, **Q),
    make("LG-766", "f1", "Flame trap", [R((0, -868, 4485.6), Z, 22.4, 8)], "Fuel seeps through a cup of fused bronze grains; a flame can't come back", "Pressed down by a wave ring under the cap", "Stands in its hole", cut=[R((0, -868, 4485), Z, 19, 5)], at=(P(0, 0, 0), P(0, -44, 0)), way=ways((0, 0, 70)), apart=P(0, 0, 75), mat="brass", made="sintered bronze", **Q),
    make("R-16", "f1", "Wave ring Ø16", [R((0, -868, 4508.1), Z, 1.8, 8.5, 5.5)], "Keeps the trap down on its seal, hot or cold", "Shut in by the cap", "Lies on the trap", at=(P(0, 0, 0), P(0, -44, 0)), way=ways((0, 0, 70)), apart=P(0, 0, 105), mat="yellow", made="spring steel", **Q),
    make("G-10002", "f1", "Copper ring Ø20", [R((0, -868, 4515), Z, 1, 12, 10.1)], "Seals the cap", "Squeezed under the cap", "Lies on its step", at=(P(0, 0, 0), P(0, -44, 0)), way=ways((0, 0, 70)), apart=P(0, 0, 125), **COP, **Q),
    make("LG-767", "f1", "Trap cap", [R((0, -868, 4516), Z, 6, 12), R((0, -868, 4510), Z, 6, 10), H((0, -868, 4522), Z, 2, 12.1)], "Shuts the trap in; it comes out here to be cleaned", "Threads into the body", "Its thread", at=(P(0, 0, 0), P(0, -44, 0)), way=ways((0, 0, 70)), apart=P(0, 0, 150), tool="spanner", **STEEL, **Q),
    make("LG-768", "f2", "Turret", [C(100, 160, -815, -704.5, 4, "z", 4580, 4625), R((140, -706, 4600), Y, 6, 17)], "The knee's hoses and cable plug in here", "Two screws from below", "Stands on the body", mat="frame", made="cast titanium", way=ways((0, 0, 120)), apart=P(0, 0, 150),
         cut=[*fways, R((99, -802, 4600), X, 12, 10.6), R((140, -716, 4600), Y, 17, 10.6), B(110, 151, -812.5, -791, 4579, 4611), B(132.5, 151, -795, -715, 4579, 4611), *[R((x, y, 4579), Z, 24, 4) for x, y in TS], *[g for y in (-722, -762) for g in (R((99, y, 4600), X, 5, 12.9), R((99, y, 4600), X, 12.2, 11.7))]]),
    make("LG-769", "f2", "Turret cable", tube([(116.2, -802, 4600), (140, -802, 4600), (140, -716.2, 4600)], 5), "Leads power and data through the turret to the shin's harness", "Shut in when the turret goes on the body", "Lies in the turret's hollow", mat="rubber", made="rubber and copper", ready="Loom: a short soft cable with plugs moulded on", way=[], apart=P(0, 0, 75), **Q),
    make("LG-771", "f2", "Turret contact", [R((101, -802, 4600), X, 14.8, 10.4)], "The knee's harness plugs in on one side, the shin's on the other", "Clicks into its hole", "Tight in its hole", cut=[R((100+0, -802+5*math.cos(math.radians(72*i)), 4600+5*math.sin(math.radians(72*i))), X, 7, 1.2, m=8) for i in range(5)], around=(2, P(171, -771, 4600), Z, -90), mat="glass", made="plastic and gold contacts", ready="Sealed contact set, 21 mm", way=ways((-60, 0, 0)), apart=P(-70, 0, 0), **Q),
    make("G-10003", "f2", "Copper ring Ø22", [R((110.8, -722, 4600), X, 1, 11.5, 3.4)], "Seals a hose seat", "Squeezed under the seat", "Lies in the port", at=(P(0, 0, 0), P(0, -40, 0)), way=ways((-60, 0, 0)), apart=P(-40, 0, 150), **COP, **Q),
    make("LG-770", "f2", "Hose seat", gas_seat(-722)[0], "A knee hose screws on here", "Threads into the turret", "Its thread", cut=gas_seat(-722)[1], at=(P(0, 0, 0), P(0, -40, 0)), way=ways((-60, 0, 0)), apart=P(-75, 0, 150), tool="spanner", **STEEL, **Q),
    make("OR-013@turret", "f3", "Round seal Ø13", oring((125, -722, 4579.4), Z, 6), "Keeps a line tight where it crosses into the turret", "Squeezed under the turret", "Lies in its groove", at=(P(0, 0, 0), P(0, -40, 0)), way=[], apart=P(0, 0, 40), **RUB, **Q),
    make("H-08135", "f3", "Long screw M8×135", [R((TS[0][0], TS[0][1], 4468), Z, 133, 3.9, m=12), R((TS[0][0], TS[0][1], 4461), Z, 8, 6.8)], "Holds the turret, out of sight from below", "Threads in the turret", "Its thread", cut=[H((TS[0][0], TS[0][1], 4460), Z, 5, 6)], at=(P(0, 0, 0), P(0, TS[1][1]-TS[0][1], 0)), way=ways((0, 0, -170)), apart=P(0, 0, -110), mat="yellow", tool="hex key", **Q)]
fpages = [
    Page("f1", "Flame traps", "drop in, spanner", "bench", "Screw both trap caps down first.", "Two bronze cups that let fuel through and stop a flame. They stand side by side in the middle, each under its own cap."),
    Page("f2", "Turret", "lay in, push on from outside", "bench", "Push both contacts into the turret and screw in both hose seats first.", "Upside down in the hand: a short cable lies in the hollow, two contacts push onto its ends through the holes, two seats screw in."),
    Page("f3", "Turret screws", "turn it over, two long screws", "bench", "Screw the turret on from below first.", "Two seals, the turret, over on its head: two long screws come up from underneath, where nobody will see them.")]
# the turret is made up in the hand, then set on the seals: the kit sees it stand from the start, so its seals and screws come last
FEED = kit.Sub("feed-manifold", "Feed manifold", (765, 779), [c/1000 for c in (-151, 161, -961, -699, 4460, 4626)], fpages, feed, view=(150, 26))
SUBS = [KNEE, FEED]
def in_hand():
    """The turret is made up before it stands on the body: its cable goes in from below."""
    t, c = (next(p for p in feed if p.pn == n).placed[0] for n in ("LG-768", "LG-769")); return [f"the turret's cable, {-z} mm below its place, cuts into the turret" for z in range(-60, 1, 4) if kit.meet(c, t, P(0, 0, z))]
def winding():
    e = next(p for p in knee if p.pn == "LG-757").placed[0]; rest = [q for p in knee if p.pn != "LG-757" and p.pn != "OR-016" for q in p.placed]
    return [f"an elbow wound in, {d} degrees before its place, cuts into {q.key}" for d in range(0, 360, 20) for q in rest if kit.meet(e.moved(turned(P(136, 0, 6800), Y, d)), q)]
def extra():
    bad = in_hand()+winding(); k = [q for p in knee for q in p.placed]; f = [q for p in feed for q in p.placed]; soft = ("LG-754", "OR-040", "LG-752", "LG-766")
    for tag, w, ps, r in (("oil out", KP, k, 4), ("oil back", KT, k, 4), ("oxidiser", FO, f, W), ("fuel", FF, f, W)): bad += [b for n, p in w.items() for b in open_way(f"{tag}, {n}", p, [q for q in ps if kit.short(q.key) not in soft])]
    pre = {"oil out": KP["port"], "oil out to the hoses": KP["hoses"], "oil out to the relief valve": KP["relief"], "oil back": KT["port"], "oil back from the hoses": KT["hoses"], "oil back from the relief valve": KT["relief"]}
    same = lambda b: b.split(" and ")[0].startswith("oil out") == b.split(" and ")[1].startswith("oil out")
    bad += [b for b in apart({n: (p, 4) for n, p in pre.items()}) if not same(b)]
    g = {f"{t} {'before' if n == 'in' else 'after'} its trap, {n}": (p, W) for t, w in (("oxidiser", FO), ("fuel", FF)) for n, p in w.items()}; bad += [b for b in apart(g) if b.split(" its ")[0] != b.split(" and ")[1].split(" its ")[0]]
    bolts = {f"bolt hole {x} {z}": ([(x, -381, z), (x, -360, z)], 7) for x, z in BOLT}; bad += [b for b in apart({**{n: (p, 4) for n, p in pre.items()}, **bolts}) if ("bolt" in b.split(" and ")[0]) != ("bolt" in b.split(" and ")[1])]
    screws = {f"turret screw {i}": ([(x, y, 4475), (x, y, 4600)], 4.4) for i, (x, y) in enumerate(TS)}; bad += [b for b in apart({**g, **screws}) if ("screw" in b.split(" and ")[0]) != ("screw" in b.split(" and ")[1])]
    for x, z in BOLT:                                     # room for the M12's tool, 30 across
        c = R((x, -480, z), Y, 99, 15); bad += [f"no room for the tool on the bolt at {x} {z}: {q.key}" for q in k if kit.meet(q, kit._Wall(c, "tool"))]
    bad += ["knee outline: "+b for b in outline(k, Mesh("thigh-channel", "LG-500__001"), 4, new=lambda p: abs(p[0]) > 84 and p[1] < -379 and 6767 < p[2] < 6818)]+["feed outline: "+b for b in outline(f, Mesh("knee-crossover", "LG-505__001"), 4)]
    return bad
if __name__ == "__main__": sys.exit(bool(run(SUBS, extra, "manifolds")))
