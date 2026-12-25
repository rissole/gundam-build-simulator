"""Do the units fit into each other? The loop's plug in the block's port and the harness's plug in the block's socket: straight in, turned, locked. `python3 design/legs/services/joins.py`"""
import sys
from common import *
import block, loop, harness
def clash(name, mine, theirs, shifts):
    bad = {}
    for s in shifts:
        for a in mine:
            for b in theirs:
                if (a.key, b.key) not in bad and (v := kit.meet(a, b, P(*s), 400)): bad[a.key, b.key] = f"{name}, {[round(c, 1) for c in s]} from its place: {a.key} cuts {v*1000:.1f} mm into {b.key}"
    return list(bad.values())
def bayonet(name, mine, ring, M, O, axis, open_, there, holder, out, pushed=()):
    """mine: pieces in their own axes, the ring drawn at angle 0; M, O lead to leg axes; open_: the ring's angle that passes the slots; locked: 0."""
    put = lambda deg: [(q.moved(turned(axis[0], axis[1], deg)) if kit.short(q.key) == ring else q).moved((M, P(*O))) for q in mine]; only = lambda qs: [q for q in qs if kit.short(q.key) == ring]
    bad = clash(name+" going in", put(open_), there, [(0, y, 0) for y in out])
    for t in (.75, .5, .25, 0): bad += clash(f"{name}, ring {open_*(1-t):.0f} degrees round", put(open_*t), [*there, *pushed], [(0, 0, 0)])
    pull = [(0, y, 0) for y in (2, 4, 6, 9)] if out[0] > 0 else [(0, -y, 0) for y in (2, 4, 6, 9)]
    if not clash("", only(put(0)), holder, pull): bad.append(f"{name}: the turned ring isn't held")
    if clash("", only(put(open_)), holder, pull): bad.append(f"{name}: the ring is held before it is turned")
    return bad
def placed(sub, *pns): return [q for p in sub.pieces if kit.short(p.pn) in pns for q in p.placed]
def main():
    probes = [q for q in (q for p in loop.LOOP.pieces for q in p.placed) if q.lo[2] < .05]; pop = placed(block.SUB, "LG-710"); ports = placed(block.SUB, "LG-705", "LG-706", "LG-707", "LG-712"); M = ((1, 0, 0), (0, 0, 1), (0, -1, 0)); O = (-80, 690, 8230)      # x = X+80, y = -(Z-8230), z = Y-690
    bad = bayonet("loop", probes, "LG-734", M, O, ((0, 0, 0), Z), 60, ports, placed(block.SUB, "LG-706"), (45, 38, 30, 24, 18, 14, 10, 7, 4, 2, 0), [q.moved(P(0, -5.5, 0)) for q in pop])
    if len(clash("", [q.moved((M, P(*O))) for q in probes if kit.short(q.key) == "LG-733"], pop, [(0, 0, 0)])) < 1: bad.append("loop: the probes don't push the valves")
    plug = [q for q in placed(harness.HARNESS, "LG-793", "LG-794", "LG-798") if q.hi[0] < -.6]; M = ((0, 1, 0), (-1, 0, 0), (0, 0, 1)); O = (322+220, 150.25-650, 7876)       # the plug looks along -x, its mouth at x -650, y -220
    bad += bayonet("harness", plug, "LG-793", M, O, (P(-650, -220, 0), X), 90, placed(block.SUB, "LG-715", "LG-707"), placed(block.SUB, "LG-715"), (-30, -20, -14, -10, -7, -4, -2, 0))
    return bad
if __name__ == "__main__": b = main(); print(*(f"  FAIL {x}" for x in b), sep="\n"); print("ALL CLEAR" if not b else f"{len(b)} faults"); sys.exit(bool(b))
