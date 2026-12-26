"""What the way-in check can't see: a screw hole with nothing in it.

    python3 design/torso/chest/parts/joints.py          a minute or two; whole.py fit runs it too
"""
import collections, itertools, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit
from kit import short
def everything(S):
    """(sub-assembly, placed piece) of the whole chest, with the second unit of a mirrored pair where it really is."""
    return [(n, q) for n, s in S.items() for p in s.pieces for q in p.placed]+[(n, q) for n, s in S.items() if s.second == "mirror" for q in kit.across(s)]
class Near:
    """Finds the pieces round a point quickly."""
    def __init__(s, every, d=.12):
        s.d, s.at = d, collections.defaultdict(list)
        for q in every:
            for k in itertools.product(*[range(math.floor(q.lo[i]/d), math.floor(q.hi[i]/d)+1) for i in range(3)]): s.at[k].append(q)
    def __call__(s, p): return [q for q in s.at[tuple(math.floor(v/s.d) for v in p)] if all(q.lo[i] <= p[i] <= q.hi[i] for i in range(3))]
def bores(q):
    """Every round hole of a placed piece: (its number among the cuts, radius, points on its axis with the piece's own material round them)."""
    for i, c in enumerate(q.piece.cut):
        if not hasattr(c, "rod") or getattr(c, "bore", 0): continue
        o, d, n, r = c.rod; e = kit._basis(d); k = max(3, min(40, math.ceil(n/.002))); pts = []
        for j in range(k):
            t = n*(j+.5)/k; p = [a+t*b for a, b in zip(o, d)]
            if sum(max(a.depth([x+(r+.0006)*(u*math.cos(w)+v*math.sin(w)) for x, u, v in zip(p, e[1], e[2])]) for a in q.piece.add) > 0 for w in (0, 1.571, 3.142, 4.712)) >= 3: pts.append(tuple(x*f+g for x, f, g in zip(p, q.flip, q.off)))
        if pts: yield i, r, pts
SIZES = (6, 8, 10, 12, 16, 20, 24)
TURNED = "one part for several places, turned round: this hole is used in the other place"
TWIN = "spare: the part is the same both ways round, and the matching hole at its other end is the one used"
ONE_SIDE = {("CH-136", 12): "only one mount of four is drawn", ("CH-151", 9): "one shoe takes the earth lead", ("CH-196", 25): "the start switch's cable runs on one side", ("CH-503", 16): "the fan's lead runs on one side", ("CH-505", 16): "the fan's lead runs on one side",
            ("CH-510", 16): "the fan's lead runs on one side", ("CH-571", 25): "the suit lead's socket is on the left", ("CH-581", 10): "only one stick of two is drawn", ("CH-827", 12): "only one hub motor of two is drawn", ("CH-920", 8): "the hatch's fixed gear sits on the right"}       # filled on one side of the chest, empty on the other
OPEN = {("CH-132", 16): TURNED, ("CH-138", 10): TURNED, ("CH-138", 17): TURNED, ("CH-151", 9): TWIN, ("CH-157", 9): TURNED, ("CH-157", 11): TURNED, ("CH-157", 12): TURNED, ("CH-170", 11): TURNED, ("CH-455", 12): TURNED, ("CH-455", 20): TURNED,
        ("CH-456", 10): TURNED, ("CH-456", 20): TURNED, ("CH-457", 10): TURNED, ("CH-457", 16): TURNED, ("CH-458", 10): TWIN, ("CH-458", 12): TWIN, ("CH-505", 16): TWIN, ("CH-507", 11): TWIN, ("CH-510", 16): TWIN,
        ("CH-720", 6): TURNED, ("CH-720", 10): TURNED, ("CH-806", 12): TURNED, ("CH-806", 16): TURNED, ("CH-893-A", 17): TURNED, ("CH-953", 7): TURNED, ("CH-977-B", 9): TURNED,
        ("CH-159", 16): "the core's four bolts", ("CH-198", 13): "the pins of the backpack's plug", ("CH-235", 24): "the backpack's bolts", ("CH-236", 24): "the backpack's bolts", ("CH-355", 24): "the head's bolts", ("CH-622", 12): "the crane's lifting eyes",
        ("CH-137", 12): "the front mounts' screws: only one mount of four is drawn", ("CH-173", 9): "the slots the shutter's pins run in", ("CH-174", 17): "the core's contacts reach through once the shutter has turned", ("CH-304", 25): "room for the deck screws' heads", ("CH-314", 25): "the wrench's way to the deck screws",
        ("CH-427", 21): "pockets round the shaft ends", ("CH-509", 10): "room behind the hinge seat's thread", ("CH-804", 20): "the crane's two eyes in the top lid; in the other the same two holes drain the box", ("CH-813", 10): "the grease's way in from its nipple", ("CH-907", 17): "the crane's threaded eyes"}
def holes(S):
    """In no copy of a piece: Screw holes nothing sits in, one line each. A hole counts as filled if any copy of its piece has something in it there, or in another hole on the same line. OPEN says why the others stay empty."""
    every = everything(S); near = Near([q for _, q in every]); got = collections.OrderedDict(); at_ = {}
    for n, q in every:
        k = short(q.key).removesuffix("-R").removesuffix("-L"); rows = []
        for i, r, pts in bores(q):
            c = q.piece.cut[i]; o, d, _, _ = c.rod
            if hasattr(c, "eye"): continue                      # a lifting eye's thread: kit.EYES, checked by `whole.py eyes`
            rows.append([o, d, r, any(b.piece is not q.piece and b.depth(p) > 0 for p in pts for b in near(p)), pts[len(pts)//2]])
        for o, d, r, full, at in rows:
            if not any(d_/2000 <= r <= d_/2000+.0005 for d_ in SIZES): continue
            line = lambda a, e: abs(kit._dot(d, e)) > .999 and (lambda g: math.sqrt(max(0, kit._dot(g, g)-kit._dot(g, d)**2)))([x-y for x, y in zip(a, o)]) < .0005
            full = any(f for a, e, _, f, _ in rows if line(a, e)); key = (k, round(r*2000), tuple(round(x, 4) for x in o)); v = got.setdefault(key, [n, q.piece.name, False, at]); v[2] |= full; spot = (k, round(r*2000), tuple(round(x, 3) for x in at)); at_[spot] = at_.get(spot, False) or full
    empty = collections.OrderedDict()
    for (k, d, _), (n, name, full, at) in got.items():
        if not full: empty.setdefault((k, d), [n, name, []])[2].append(at)
    bad = [f"{k} {name}: nothing sits in {len(at)} hole{'s' if len(at) > 1 else ''} Ø{d}, at {', '.join(str([round(v, 3) for v in a]) for a in at[:3])} (in {n})" for (k, d), (n, name, at) in empty.items() if (k, d) not in OPEN]
    bad += [f"OPEN in joints.py excuses {k} Ø{d}, but every such hole is filled" for k, d in OPEN if (k, d) not in empty]
    lone = collections.OrderedDict()                              # a screw forgotten on one side only: the same hole, mirrored, is filled on the other
    for (k, d, (x, y, z)), full in at_.items():
        if not full and any(at_.get((k, d, (round(e-x, 3), y, z))) for e in (0, .001, -.001)): lone.setdefault((k, d), []).append([x, y, z])
    bad += [f"{k}: a hole Ø{d} is empty at {v[0]}, but filled on the other side of the chest" for (k, d), v in lone.items() if (k, d) not in ONE_SIDE]+[f"ONE_SIDE in joints.py excuses {k} Ø{d}, but both sides are alike" for k, d in ONE_SIDE if (k, d) not in lone]
    print(f"Screw holes: {len(got)} looked at, {sum(len(v[2]) for v in empty.values())} stay empty for a reason, {len(bad)} wrong"); return bad
if __name__ == "__main__":
    import whole
    b = holes(whole.subs()); print(*("  FAIL "+x for x in b), sep="\n"); sys.exit(bool(b))
