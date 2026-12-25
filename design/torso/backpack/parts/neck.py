#!/usr/bin/env python3
"""The neck plate that closes the slope above the spine, and the two clamps it locks onto. Page: neck.md. Run: see kit.py. Robot axes; the right side is written, mirror "x" makes the left."""
import copy, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit
from kit import box, prism, rod, pipe, turned, Piece, Placed, Page, Sub

X, Y, Z, O = (1, 0, 0), (0, 1, 0), (0, 0, 1), (0, 0, 0)
neg = lambda d: tuple(-v for v in d)
flip = lambda s, sh: kit._put(sh, (((s, 0, 0), (0, 1, 0), (0, 0, 1)), O))
P = []
def add(*a, **k): k.setdefault("mirror", "x"); q = Piece(*a, **k); q.both = "x" in k["mirror"]; P.append(q); return q
def cut(hosts, *c):
    for h in hosts: h.cut += list(c) if h.both else [flip(s, g) for g in c for s in (1, -1)]
def screws(pn, name, page, pts, d, dia, n, job, joint, holds, hosts, sunk=0, **k):
    """Cap screws, the under side of the head at pts moved in by sunk; cuts holes in the hosts."""
    m = dia/1000; pts = [tuple(p[i]+sunk*d[i] for i in range(3)) for p in pts]; p0 = pts[0]
    cut(hosts, *[g for p in pts for g in [rod(tuple(p[i]-.001*d[i] for i in range(3)), d, n+.002, m/2)]+([rod(p, neg(d), sunk+.002, m*.75+.001)] if sunk else [])])
    k = {"way": [tuple(-(n+.05)*v for v in d)], "carry": "pocket", "tool": "torque wrench", "mat": "yellow", **k}
    return add(pn, name, page, [rod(p0, neg(d), m*.75, m*.75, m=12), rod(p0, d, n, m/2, m=10)], job, joint, holds, at=[tuple(a-b for a, b in zip(p, p0)) for p in pts], **k)

# ==== neck plate, leaning with the chest ====
ny = lambda z: -1.50+.4*(z-14.5)/.7
lean = lambda x0, x1, z0, z1, a, b: prism([(ny(z0)+a, z0), (ny(z0)+b, z0), (ny(z1)+b, z1), (ny(z1)+a, z1)], "x", x0, x1)
sheet = lambda a, b, foot=14.64: [lean(-1.02, 1.02, 14.93, 15.20, a, b), lean(-1.02, -.62, foot, 14.93, a, b), lean(.62, 1.02, foot, 14.93, a, b)]; FOOT = 14.67      # the front ends higher: the chest's rail covers stand under it, top Z 14.65
IN = (.008, .052); NZ = (15.03, 15.17); NX = (.640, .990)
nup = add("BP-707", "Neck upright", "neck", [lean(NX[0], NX[0]+.01, FOOT, 15.19, *IN)], "holds the neck plate's two skins apart", "slotted halfway to take the long rails", "stands in the bench's grooves", way=[(0, 0, .3)], at=[O, (NX[1]-NX[0], 0, 0)], cut=[box(.5, 1.1, ny(z)+.030, 0, z-.0003, z+.0103) for z in NZ], made="aluminium", apart=(0, 0, 0))
lrail = add("BP-708", "Neck rail", "neck", [prism([(ny(NZ[0])+IN[0]+.006, NZ[0]), (ny(NZ[0])+IN[1], NZ[0]), (ny(NZ[0])+IN[1], NZ[0]+.01), (ny(NZ[0])+IN[0]+.006, NZ[0]+.01)], "x", -1.01, 1.01)], "keeps two metres of plate straight", "slotted halfway, drops into the uprights", "the slots", way=[(0, .25, 0)], at=[O, (0, ny(NZ[1])-ny(NZ[0]), NZ[1]-NZ[0])], mirror="", cut=[box(*sorted((s*(x-.0003), s*(x+.0103))), -2, ny(NZ[0])+.030, 14, 16) for x in NX for s in (1, -1)], made="aluminium", carry="two-hand", apart=(0, .25, .12))
shelf = add("BP-709", "Shelf", "neck", [box(-.56, .56, -1.78, ny(14.915)+.016, 14.915, 14.927), lean(-.56, .56, 14.927, 15.00, .008, .016)], "carries the neck plate on the spine's roof", "its upright edge screws to the back skin", "stands on the bench under the rails", way=[(0, -.3, 0)], mirror="", made="aluminium", carry="two-hand", apart=(0, -.35, -.10))
nback = add("BP-710", "Neck back skin", "neck", sheet(0, .008), "the armour you see above the spine", "four screws into the shelf's edge", "leans on the uprights", way=[(0, -.35, 0)], mirror="", made="aluminium", mat="ivory", carry="two-hand", apart=(0, -.62, .10))
screws("H-06012@shelf", "Screw M6×12", "neck", [(x, ny(14.965), 14.965) for x in (.15, .45)], Y, 6, .012, "joins back skin and shelf, head sunk", "M6 thread in the shelf's edge", "its thread, turned in by hand", [nback, shelf], sunk=.004, apart=(0, -.80, .10))
nfront = add("BP-711", "Neck front skin", "neck", sheet(.052, .060, FOOT), "faces the chest's slope; lies close to it all along", "eight long screws from the back skin", "leans on the uprights", way=[(0, .35, 0)], mirror="", made="aluminium", mat="ivory", carry="two-hand", apart=(0, .55, .10))
NS = [(.72, 14.70), (.90, 14.70), (.80, 15.10), (.30, 15.10)]
screws("H-06050", "Screw M6×50", "neck", [(x, ny(z), z) for x, z in NS], Y, 6, .050, "runs between the ribs and pulls both skins together, head sunk", "M6 thread in the front skin", "its thread, turned in by hand", [nback, nfront], sunk=.006, apart=(0, -.80, .10))
keep = add("BP-712", "Roof clamp", "clamps", [box(.04, .20, -1.655, -1.530, 14.8755, 14.913), box(.04, .20, -1.543, -1.530, 14.843, 14.8755), box(.04, .20, -1.600, -1.543, 14.843, 14.858)], "grips the front lip of the spine's roof, no holes needed; the shelf locks into its two slots", "a screw on top presses it tight", "its jaw round the roof's edge", way=[(0, .25, 0)], mat="dark", apart=(0, .10, -.42))
screws("H-10025@clamp", "Screw M10×25", "clamps", [(.12, -1.585, 14.900)], neg(Z), 10, .025, "presses on the roof and pulls the jaw up under it, head sunk", "M10 thread in the clamp", "its thread, turned in by hand", [], way=[(0, 0, .08)], apart=(0, .10, -.30))
keep.cut += [rod((.12, -1.585, 14.87), Z, .06, .005), rod((.12, -1.585, 14.900), Z, .02, .0085)]
QX, QY = (.065, .175), -1.60
stud = add("BP-713", "Shelf stud", "neckon", [rod((QX[0], QY, 14.927), Z, .007, .014, m=20), box(QX[0]-.012, QX[0]+.012, QY-.002, QY+.002, 14.934, 14.940), rod((QX[0], QY, 14.886), Z, .041, .0055, m=14), box(QX[0]-.002, QX[0]+.002, QY-.0125, QY+.0125, 14.887, 14.892)], "locks the neck plate to the spine without a tool", "pushed down through the slot and turned a quarter", "its cross pin under the clamp's lip", way=[(0, 0, .08)], at=[O, (QX[1]-QX[0], 0, 0)], carry="pocket", mat="yellow", apart=(0, -.10, .32))
for x in QX:
    cut([shelf], rod((x, QY, 14.90), Z, .05, .0135)); keep.cut += [rod((x, QY, 14.89), Z, .03, .0058), box(x-.0132, x+.0132, QY-.0026, QY+.0026, 14.88, 14.92), rod((x, QY, 14.884), Z, .010, .0135)]

pages = [
    Page("clamps", "Roof clamps", "clamp", "rig", "Clamp both roof clamps to the spine's roof first.", "Two small jaws bite the front lip of the roof; one screw each pulls them tight. Two slots wait on top.", waits=[]),
    Page("neck", "Neck plate", "long screws", "bench", "Screw both skins onto the neck plate first.", "The same crossing slots, two metres wide and leaning, with a shelf behind. Then eight long screws run from skin to skin and the floppy thing is a wing.", waits=[]),
    Page("neckon", "Neck plate on", "quarter turn", "robot", "Clamp on both roof clamps, then lock the neck plate.", "The shelf lands on the two jaws. Four yellow studs, down and a quarter turn, and the slope above the spine is closed.", waits=["clamps", "neck"]),
]
FIXED = {q.pn for q in P}                                              # all of it stays on the spine when the arms swing
fits = [("BP-713", "BP-712", "the stud's cross pin goes down along the slot and is then turned; own check")]
SUB = Sub("neck", "Neck plate", (707, 719), (-1.03, 1.03, -1.785, -1.03, 14.63, 15.205), pages, P, fits=fits, view=(28, 18), units=1)

# --- own checks --------------------------------------------------------------------------------------------------
HX, HY = 2.45, -1.62
class W(kit._Wall): pass
def right(pns): return [q for p in P if p.pn in pns for q in p.placed if q.lo[0]+q.hi[0] > 0]
def own():
    import arms, spine
    bad = []
    rail = W(box(.76, 1.00, -1.36, -1.335, 12.70, 14.65), "chest's rail cover")
    def sweep(name, mine, rest, moves, skip=()):
        hit = set()
        for i, T in enumerate(moves):
            for q in mine:
                g = q.moved(T)
                for w in rest:
                    if (q.key, w.key) in hit or (q.key, w.key) in skip: continue
                    v = kit.meet(g, w, budget=500)
                    if v: hit.add((q.key, w.key)); bad.append(f"{name}: {q.key} {q.piece.name} cuts {v*1000:.0f} mm into {w.key} at step {i}")
        print(f"  {name}: {'ok' if not hit else 'FAIL'}")
    sp = [q for p in spine.SUB.pieces for q in p.placed]; high = [q for q in sp if q.hi[2] > 14.5]; turns = [turned((HX, HY, 0), Z, d) for d in range(0, 49, 3)]; lift = lambda v: (kit.I3, v)
    neck = right(FIXED); plate = [q for q in neck if q.key not in ("BP-712", "H-10025@clamp", "BP-713")]; jaw = [q for q in neck if q not in plate and q.key != "BP-713"]
    sweep("roof clamps from in front", jaw, high, [lift((0, .02*i, 0)) for i in range(11, -1, -1)])
    sweep("neck plate lowered 0.4, past the chest's rail covers", plate, high+jaw+[rail], [lift((0, 0, .02*i)) for i in range(20, -1, -1)])
    for q in [q for q in neck if q.key == "BP-713"]:
        o = q.put((QX[0], QY, 0)); keepq = [k for k in jaw if k.key == "BP-712"]
        for h, a in [(.04-.004*i, 90) for i in range(11)]+[(0, 90-15*i) for i in range(7)]:
            T = turned(o, Z, a, (0, 0, h))
            if any(kit.meet(q.moved(T), k) for k in keepq): bad.append(f"a shelf stud meets its clamp {h*1000:.0f} mm up, turned {a}"); break
        if not kit.meet(q.moved(lift((0, 0, .006))), keepq[0]): bad.append("a turned shelf stud can be pulled out")
    print("  shelf studs: down, a quarter turn, locked")
    a48 = arms.right([p for p in arms.P if p.pn == "BP-384"][0])+arms.right([p for p in arms.P if p.pn == "BP-382"][0]); sweep("neck plate, arm swinging past", a48, neck, turns)
    print(*(f"  FAIL {b}" for b in bad), sep="\n") if bad else None; return bad

def some(pns, one=False):
    s = copy.copy(SUB); s.pieces = []
    for p in P:
        if p.pn in pns: q = copy.copy(p); q.placed = [copy.copy(c) for c in p.placed if not one or c.lo[0]+c.hi[0] > 0]; s.pieces.append(q); [setattr(c, 'piece', q) for c in q.placed]
    return s
APART = {"BP-709": (0, -.9, -.30), "BP-713": (0, -.9, -.10), "BP-712": (0, -.9, -.62), "H-10025@clamp": (0, -.9, -.50)}
def pictures():
    import arms, spine
    keepa = {p.pn: p.apart for p in P}
    for p in P: p.apart = APART.get(p.pn, p.apart)
    kit.draw(some(FIXED), os.path.join(kit.HERE, "neck-apart.jpg"), view=(205, 24), size=(1800, 1000), title="Neck plate, from behind", fit=.62)
    for p in P: p.apart = keepa[p.pn]
    seen = some(FIXED-{"BP-707", "BP-708"}); hide = ("BP-345", "BP-344", "BP-323", "BP-329", "BP-330", "BP-336", "BP-337", "BP-338", "BP-333", "BP-332", "BP-335")
    seen.pieces += [p for p in spine.SUB.pieces if p.pn.startswith("BP") and p.pn not in hide]+[p for p in arms.SUB.pieces if p.pn in ("BP-372", "BP-371", "BP-375", "BP-400")]
    kit.draw(seen, os.path.join(kit.HERE, "neck-together.jpg"), 0, names=False, view=(203, 10), size=(1800, 1180), title="On the hinge frame, from behind (boosters left out)", fit=.90)
if __name__ == "__main__":
    if "pictures" in sys.argv: pictures(); sys.exit()
    turn = kit._turn(); bad = own()+kit.check(SUB); kit.table(SUB)
    if "draw" in sys.argv: pictures()
    print("All checks pass." if not bad else f"{len(bad)} FAILED"); sys.exit(bool(bad))
