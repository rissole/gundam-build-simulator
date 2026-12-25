"""The service loop, LG-255, from single pieces, and the spring bails for its two spar clips, LG-256.

Four fluid lines and one power-and-data cable in a ribbed sleeve, 1.45 m long, between the service block and the hip. Built straight in a bench's long hold, then hung in its U:
one swap of the whole mesh, the accepted one. Bench axes, mm: Z along the loop, zero at the block's front face; x = leg X, y = leg -Z. The clips are in leg axes.
Only the free end is ever opened (at the hip), so only it and the block have valves; the plug's four probes push the block's open.
    python3 design/legs/services/loop.py                 checks everything; writes loop.csv
    python3 design/legs/services/loop.py only LG-733     quick look at a few part numbers
"""
import math
import common as c
from common import B, H, P, R, X, Y, Z, Page, Piece, Sub, kit, neg, ways
kit.TOL = .0006                                                 # small parts: 0.6 mm of overlap counts here, not 1.5
O, BACK = (0, 0, 0), neg(Z)
def at(r, a, z): return (r*math.cos(math.radians(a)), r*math.sin(math.radians(a)), z)
def T(z0, z1, r, r0=0, r2=None, m=40): return R((0, 0, z0), Z, z1-z0, r, r0, r2, m)
def solid(add, cut=()):
    """Several shapes and their holes as one Shape, for a neighbour."""
    return kit._hull([p for g in add for p in (g.lo, g.hi)], lambda p: min([max(g.depth(p) for g in add)]+[-g.depth(p) for g in cut]), [f for g in add for f in g.faces])
def ribbed(z0, z1, inner=21):
    """The accepted sleeve: ribs r25 at 70, 82, 94 ..., valleys r22 between them."""
    r = lambda z: 22+.5*abs((z-70) % 12-6)
    def depth(p): z, q = p[2]*1000, 1000*math.hypot(p[0], p[1]); return min(z-z0, z1-z, (r(z)-q)*.894, q-inner)/1000
    zs = [z0]+[z for z in range(76, int(z1)+1, 6) if z0 < z < z1]+[z1]; ring = [[P(*at(r(z), 22.5*i, z)) for i in range(17)] for z in zs]
    return kit.Shape(P(-25, -25, z0), P(25, 25, z1), depth, [("soft", [a[i], a[i+1], b[i+1], b[i]]) for a, b in zip(ring, ring[1:]) for i in range(16)])
def lug(a, wide, r0, r1, z0, z1, n=4):
    s = [a-wide/2+wide*i/n for i in range(n+1)]; k = 1/math.cos(math.radians(wide/n/2)); return [kit.prism([P(*at(r, v, 0))[:2] for r, v in ((r0, u), (r1*k, u), (r1*k, w), (r0, w))], "z", z0/1000, z1/1000) for u, w in zip(s, s[1:])]
four = (4, O, Z)
RP, RH, A = 22, 13.5, 45                                         # probes' circle in the block, hoses' circle in the sleeve, the first one's angle
MOUTH, FACE = 1444, -32                                          # free end's valve mouths; the floor of the block's port with its four valve seats
# --- the free end -----------------------------------------------------------------------------------------------------------
m = at(RH, A, MOUTH)
def tail(z, d): o = at(RH, A, z); s = d[2]; q = lambda t: at(RH, A, z+s*t); return [R(q(0), d, 7.9, 4), H(q(7.9), d, 5, 10.4), R(q(12.9), d, 23, 3.9)], [R(q(-1), d, 38, 2.5)]     # thread, hexagon, tail
def ferrule(z, s): q = lambda t: at(RH, A, z+s*t); d = (0, 0, s); return [R(q(0), d, 21, 6.25)], [R(q(-1), d, 3, 4.3), R(q(.9), d, 21, 5.5)]
t1, t1c = tail(1399.9, BACK); t0, t0c = tail(44.1, Z); f0, f0c = ferrule(57.1, 1); f1, f1c = ferrule(1386.9, -1); seat = c.cell_seat(m, BACK); pop = c.cell_poppet(m, BACK)
TAIL = "Carries one line from the metal into its hose", "Threads into the body; its ribs grip the hose", "Its thread"
END = Sub("loop_end", "Service loop, free end", (710, 749), [-.06, .06, -.06, .06, 1.3, 1.5], [
    Page("f1", "Free end", "drop in, screw flush", "bench", "Screw all four valve seats into the loop's free end first.", "The block's own four valves again, side by side in one small body: poppet, spring, seat, four times in one sweep."),
    Page("f2", "Thumb test", "press with the thumb", "bench", "Press all four valves of the loop's free end first.", "Each valve sinks under the thumb and snaps back shut.", kind="test", extra=10)], [
    Piece("LG-742", "End body", "f1", [T(1394, 1426, 24, r2=25), T(1426, MOUTH, 25), T(1363, 1394, 20.9)], "Holds the four valves that keep the lines shut when the loop hangs free", "Pushed into the four hoses and the sleeve; a band holds it", "The bench's stand",
          cut=[T(1362, 1392, 19.9), T(1391, 1434, 4.25), T(1433, 1445, 3.5), T(1420, 1423, 4.8)]+[g for i in range(4) for o in [at(RH, A+90*i, 0)] for g in (*c.cell((*o[:2], MOUTH), BACK), R((*o[:2], 1391), Z, 9.2, 4), R((*o[:2], 1399), Z, 6, 3))], mat="frame", made="machined aluminium", apart=(0, 0, .12)),
    Piece("LG-743", "Contact insert", "f1", [T(1415, 1434, 4.2, m=16), T(1434, 1443, 3.4, m=16), T(1420.3, 1422.7, 4.7, m=16)], "Passes power and data on to the hip", "Clicks into a groove in the end body", "Its own spring tongues", cut=[T(1414, 1419, 2.1)]+[R(at(2, 72*i, 1439), Z, 5, .5, m=8) for i in range(5)],
          way=ways((0, 0, -90)), mat="rubber", made="plastic and gold contacts", ready="Sealed contact insert, 28 mm", carry="pocket", apart=(0, 0, -.02)),
    Piece("LG-736@end", "Hose tail", "f1", t1, *TAIL, cut=t1c, around=four, way=ways((0, 0, -70)), mat="brass", made="bronze", carry="pocket", tool="nut driver", apart=(0, 0, -.06)),
    Piece("LG-710@loop", "Valve poppet", "f1", pop[0], "Shuts its line until a probe pushes it back", "Slides in the end body, pressed shut by its spring", "Its spring", cut=pop[1], around=four, way=ways((0, 0, 60)), mat="brass", made="bronze", carry="pocket", apart=(0, 0, .2)),
    Piece("LG-711@loop", "Valve spring", "f1", c.cell_spring(m, BACK), "Pushes the poppet shut", "Squeezed between end body and poppet", "Lies in its bore", around=four, way=ways((0, 0, 70)), mat="yellow", made="spring steel", carry="pocket", apart=(0, 0, .165)),
    Piece("LG-712@loop", "Valve seat", "f1", seat[0], "The ring the poppet shuts against", "Threads into the end body", "Its thread", cut=seat[1], around=four, way=ways((0, 0, 50)), mat="steel", made="stainless steel", carry="pocket", tool="wide screwdriver", apart=(0, 0, .23)),
], fits=[("LG-742", "LG-743", "the insert's tongues spring in")])
END.pieces = [END.pieces[i] for i in (0, 1, 2, 4, 3, 5)]        # the spring goes in under the poppet
# --- the plug, hoses and sleeve ------------------------------------------------------------------------------------------------
p = lambda z: at(RP, A, z)
def slant(i): a, b = at(RP, A+90*i, -14.4), at(RH, A+90*i, 45); return c.L(a, b, 3)
LOOP = Sub("loop", "Service loop", (710, 749), [-.06, .06, -.06, .06, -.05, 1.5], [
    Page("l1", "Plug", "nut driver", "bench", "Screw the probes and hose tails into the loop's plug first.", "Four hollow probes round a contact plug: each will push one of the block's valves open. Four hose tails behind."),
    Page("l2", "Coupling ring", "slide on, snap", "bench", "Snap the coupling ring onto the plug first.", "The ring spins freely on the plug. A spring ring and a cone behind it stop it ever coming off."),
    Page("l3", "Hoses", "push and twist", "bench", "Push all four hoses onto the plug first.", "One cable in the middle, four hoses round it, each jammed between a ribbed tail and its ferrule."),
    Page("l4", "Sleeve", "slide over", "bench", "Slide the ribbed sleeve over the hoses first.", "Hoses and cable vanish: one black, ribbed arm."),
    Page("l5", "Close the loop", "push home, wind the cap", "bench", "Push the free end into the hoses and wind its cap on first.", "Bunch the sleeve back: four tails go into four hoses. Let the sleeve spring out over them. A yellow cap keeps it clean.", extra=8)], [
    Piece("LG-730", "Plug body", "l1", [T(-26, -14.5, 33.9), T(-14.5, 41, 29), T(41, 52, 26)], "Leads the four lines from the block's wide circle to the hoses' narrow one", "Pulled into the block's port by the coupling ring", "The bench's stand",
          cut=[T(-27, -12, 9.1), T(-13, 2.1, 5.1), T(2, 53, 8), T(39.4, 41.1, 29.1, 27.6)]+[g for i in range(4) for g in (R(at(RP, A+90*i, -27), Z, 13, 5), slant(i), R(at(RH, A+90*i, 44), Z, 9, 4))], mat="frame", made="machined aluminium", apart=(0, 0, -.12)),
    Piece("LG-731", "Contact plug", "l1", [T(-27, -12.1, 9, m=24), T(-12.1, 11, 5, m=16)]+[R(at(5, 72*i, -32), Z, 6, .9, m=8) for i in range(5)], "Takes power and data from the block", "A nut behind it", "Stands in its bore", way=ways((0, 0, -60)), mat="rubber", made="plastic and gold contacts", ready="Sealed contact plug, 43 mm", carry="pocket", apart=(0, 0, -.27)),
    Piece("LG-732", "Contact nut", "l1", [H((0, 0, 2.1), Z, 5, 11)], "Holds the contact plug", "Threads onto the contact plug's end", "Its thread", cut=[T(1, 8, 5)], way=ways((0, 0, 80)), mat="steel", carry="pocket", tool="nut driver", apart=(0, 0, -.05)),
    Piece("LG-733", "Probe", "l1", [R(p(-38), Z, 9.1, 4), H(p(-29), Z, 3, 11.3), R(p(-26), Z, 12, 5)], "Pushes one of the block's valves open and lets its line through", "Threads into the plug body", "Its thread", cut=[R(p(-39), Z, 26, 2.5), R(p(-35.9), Z, 1.4, 4.1, 3.2)]+[c.B(p(0)[0]-a, p(0)[0]+a, p(0)[1]-b, p(0)[1]+b, -39, -36.4) for a, b in ((5, 1), (1, 5))],
          around=four, way=ways((0, 0, -60)), mat="steel", made="stainless steel", carry="pocket", tool="nut driver", apart=(0, 0, -.2)),
    Piece("OR-008", "Probe seal", "l1", [R(p(-35.8), Z, 1.2, 4.3, 3.2)], "Seals the probe in its valve's seat", "Stretched into the probe's groove", "Its own stretch", around=four, way=ways((0, 0, -40)), mat="rubber", made="rubber", carry="pocket", apart=(0, 0, -.235)),
    Piece("LG-736", "Hose tail", "l1", t0, *TAIL, cut=t0c, around=four, way=ways((0, 0, 70)), mat="brass", made="bronze", carry="pocket", tool="nut driver", apart=(0, 0, .02)),
    Piece("LG-734", "Coupling ring", "l2", [T(-14, .5, 34), T(.5, 13, 33), T(13, 17, 33, r2=30), T(17, 39.2, 30), R((0, 0, 16), Z, 23, 33, m=6)]+[g for a in (-30, 90, 210) for g in lug(a, 28, 33, 37, -13.3, -8.3)], "Three lugs lock the loop to the block with a sixth of a turn", "Turns freely on the plug body, against its flange", "Sits on the plug body",
          cut=[T(-15, 40, 29.2)], way=ways((0, 0, 90)), mat="yellow", made="aluminium", apart=(0, 0, -.03)),
    Piece("R-58", "Spring ring Ø58", "l2", [T(39.6, 40.9, 30, 27.7)], "Keeps the coupling ring on the plug", "Snaps into the plug body's groove", "Its own spring", way=ways((0, 0, 40)), mat="steel", made="spring steel", carry="pocket", tool="ring pliers", apart=(0, 0, .03)),
    Piece("LG-735", "Sleeve cone", "l2", [T(41, 53, 30), T(53, 62, 30, r2=27), T(62, 71, 27, r2=24), T(71, 97, 20.9)], "Covers the spring ring and carries the sleeve's end", "Threads onto the plug body", "Its thread", cut=[T(40, 52.1, 26), T(52, 98, 19.9)], way=ways((0, 0, 80)), mat="frame", made="aluminium", carry="pocket", apart=(0, 0, .07)),
    Piece("LG-739", "Service cable", "l3", [T(8, 30, 7, m=16), T(30, 1396, 4, m=12), T(1395, 1414.8, 4.1, m=12), T(1414, 1418, 2, m=8)], "Power and data along the loop", "Plugs into both contacts", "Its plug on the contact plug's end", cut=[T(7, 11.1, 5.05)], way=ways((0, 0, 80)), mat="yellow", made="copper and rubber", ready="Loom: a soft cable with a moulded plug at each end", carry="hand", apart=(0, 0, .12)),
    Piece("LG-737", "Ferrule", "l3", f0, "Stops the hose swelling off its tail", "Trapped between the tail's hexagon and the hose", "Slips on the hose's end", cut=f0c, around=four, way=ways((0, 0, 90)), mat="copper", made="copper", carry="pocket", apart=(0, 0, .18)),
    Piece("LG-738", "Loop hose", "l3", [R(at(RH, A, 58), Z, 1328, 5.5, 3.5, m=14)], "One line: oil out, oil back, fuel or oxidiser", "Pushed over a tail at each end, inside a ferrule", "Tight on its tail", around=four, way=ways((0, 0, 120)), mat="rubber", made="rubber", apart=(0, 0, .22)),
    Piece("LG-737@end", "Ferrule", "l3", f1, "Stops the hose swelling off its tail", "Trapped between the tail's hexagon and the hose", "Slips on the hose's end", cut=f1c, around=four, way=ways((0, 0, 60)), mat="copper", made="copper", carry="pocket", apart=(0, 0, .27)),
    Piece("LG-740", "Ribbed sleeve", "l4", [ribbed(71.1, 1393.8)], "Keeps hoses and cable together and lets them bend", "Pushed over the sleeve cone; a band in the first valley", "Tight on the sleeve cone", way=ways((0, 0, 1400)), mat="rubber", made="rubber", apart=(0, .12, .22)),
    Piece("LG-741", "Sleeve band", "l4", [T(85.6, 90.4, 24.4, 22.4)], "Clamps the sleeve", "Springs shut in a valley between two ribs", "Its own spring", mat="steel", made="spring steel", carry="pocket", tool="band pliers", apart=(0, .12, -.03)),
    Piece("LG-741@end", "Sleeve band", "l5", [T(1369.6, 1374.4, 24.4, 22.4)], "Clamps the sleeve on the end body", "Springs shut in a valley between two ribs", "Its own spring", mat="steel", made="spring steel", carry="pocket", tool="band pliers", apart=(0, .12, .27)),
    Piece("OR-047", "Cap seal", "l5", [T(MOUTH-.05, 1445.3, 24.6, 23)], "Keeps dirt and drips in", "Lies in the cap's groove", "Tight in its groove", way=ways((0, 0, -10)), mat="rubber", made="rubber", carry="pocket", apart=(0, 0, .44)),
    Piece("LG-744", "End cap", "l5", [T(1432, 1447, 28), R((0, 0, 1436), Z, 9, 28.6, m=12), T(1447, 1450, 28, r2=25)], "Covers the free end until the hip takes it", "Threads onto the end body", "Its thread", cut=[T(1431, MOUTH, 25), T(MOUTH-1, 1445.4, 24.7, 22.9)], way=ways((0, 0, 60)), mat="yellow", made="aluminium", carry="pocket", apart=(0, 0, .48)),
], fits=[("LG-730", "R-58", "the ring springs over the body's edge"), ("LG-736", "LG-738", "the tail swells the hose"), ("LG-740", "LG-741", "the band squeezes the ribs"), ("LG-740", "LG-741@end", "the band squeezes the ribs"), ("OR-008", "LG-733", "the seal stretches over the tip")])
# --- the clips on the spar, leg axes ----------------------------------------------------------------------------------------------
CX, CY, ZV, HY, OPEN = 180, 225, 8050-18.4, 212, 120                        # the loop's line through both clips; the valley between two ribs; the bail's hinge
def bail():
    arc = [(CX+24.6*math.cos(math.radians(a)), CY+24.6*math.sin(math.radians(a))) for a in range(161, 18, -10)]; pts = [(151, HY), (145.2, HY), (145.2, 233), *arc[:1], *arc[1:], (214.8, 233), (214.8, HY), (209, HY)]
    return c.tube([(x, y, ZV) for x, y in pts], 1.1, m=8)
def hook(z): return solid([B(147, 213, 195, 231, z-22, z+22), B(166, 194, 178, 199, z-16, z+16), B(130, 230, 160.5, 180, z-20, z+20)], [R((CX, CY, z-30), Z, 60, 26), R((140, HY, z-18.4), X, 80, 1.3)])
TWO = (O, P(0, 0, -300))
CLIPS = Sub("clips", "Loop clips", (710, 749), [.12, .24, .15, .26, 7.7, 8.1], [
    Page("c1", "Clip liners", "press in", "lift up", "Press a rubber liner into both loop clips first.", "Two hooks on the spar get a rubber bed each; a wire bail hangs open in its two holes."),
    Page("c2", "Bails", "snap over", "lift up", "Snap the wire bails over the loop at both clips first.", "The loop lies in its hooks; a spring wire snaps over it into a valley between two ribs. Now the leg can be turned over.", kind="move", extra=6)], [
    Piece("LG-745", "Clip liner", "c1", [R((CX, CY, 8027), Z, 46, 26, 25, m=32), R((CX, CY, 8026.5), Z, 1.4, 28, 25, m=32), R((CX, CY, 8072.1), Z, 1.4, 28, 25, m=32)], "A soft bed that grips the ribs", "Its two lips snap over the hook's edges", "Its lips", cut=[B(140, 220, 231, 260, 8000, 8100)], at=TWO, way=ways((0, 60, 0)), mat="rubber", made="rubber", carry="pocket"),
    Piece("LG-746", "Wire bail", "c1", bail(), "Holds the loop in its hook when the leg is turned over", "Both ends spring into holes in the hook; swings over the loop and snaps shut", "Its own spring", at=TWO, mat="steel", made="spring steel", carry="pocket", apart=(0, .1, 0)),
], fits=[("LG-745", "neighbour 1", "the liner bends to go in"), ("LG-745", "neighbour 2", "the liner bends to go in")], fixed=[hook(8050), hook(7750)], view=(35, 20))
SUBS = [END, LOOP, CLIPS]

def placed(sub): return [q for g in sub.pieces for q in g.placed]
def outside(z):
    """The accepted loop's radius (services_build.py), mm."""
    prof = [(0, 33), (13, 33), (17, 30), (53, 30), (62, 27), (71, 24)]; end = [(1394, 24), (1426, 25), (1432, 28), (1447, 28), (1450, 25)]
    f = lambda q: next(a[1]+(b[1]-a[1])*(z-a[0])/(b[0]-a[0]) for a, b in zip(q, q[1:]) if a[0] <= z <= b[0])
    return max(33 if 16 <= z <= 39 else 0, 28.6 if 1436 <= z <= 1445 else 0, f(prof) if z <= 71 else f(end) if z >= 1394 else 22+.5*abs((z-70) % 12-6))
def extra():
    bad = []; loop, end = placed(LOOP), placed(END); allow = {frozenset(x) for x in (("LG-738", "LG-736@end"), ("LG-740", "LG-741@end"))}
    for z in (60, 45, 30, 20, 10, 5, 2, 0):                      # the free end pushed home, all four tails, cable and spigot at once
        for q in end:
            for b in loop:
                if b.key in ("LG-744", "OR-047", "LG-741@end") and z: continue
                v = 0 if frozenset((q.key, b.key)) in allow else kit.meet(q, b, P(0, 0, z))
                if v: bad.append(f"free end, {z} mm out: {q.key} cuts {v*1000:.1f} mm into {b.key}")
    for q in loop:                                               # the cap going on
        if q.key in ("LG-744", "OR-047"): bad += [f"cap, {z} mm out: {q.key} meets {b.key}" for z in (50, 20, 5) for b in end if kit.meet(q, b, P(0, 0, z))]
    top = {}                                                     # radius against length, against the accepted loop
    for q in loop+end:
        for f in q.faces():
            for v in f[0]:
                z = v[2]*1000
                if .5 <= z <= 1450: d = 1000*math.hypot(v[0], v[1])-max(outside(max(.5, min(1450, z+e))) for e in (-.4, 0, .4)); top[q.key] = max(top.get(q.key, -99), d)
    bad += [f"{k} stands {d:.1f} mm out of the accepted loop" for k, d in top.items() if d > (2.5 if k.startswith("LG-741") else 1.2)]
    bare = [z for z in range(2, 1450, 7) for a in (10, 100, 190, 280) if max(q.depth(P(*at(outside(z)-.8, a, z))) for q in loop+end) < -.0012 and not 16 <= z <= 39]
    bad += [f"nothing under the accepted surface at z {sorted(set(bare))}"] if bare else []
    bad += [f"{k} stands more than 24.5 out" for k in ("LG-741", "LG-741@end") for q in loop if q.key == k and q.hi[0] > .0245]
    block = [Piece(n, n, "x", a, "", "", "", cut=k, around=four) for n, (a, k) in (("LG-712", c.cell_seat(at(RP, A, FACE), BACK)), ("LG-710", c.cell_poppet(at(RP, A, FACE), BACK)))]        # in the block: probes go into its seats and meet its poppets
    for g in block:
        for q in g.placed:
            for b in loop:
                push = P(0, 0, 0 if g.pn == "LG-712" else -5.5)
                if b.key != "OR-008" and (v := kit.meet(q, b, push)): bad.append(f"in the block: {b.key} cuts {v*1000:.1f} mm into {g.pn}")
    for i in range(4): bad += c.open_way(f"line {i+1}, plug", [at(RP, A+90*i, -37.9), at(RP, A+90*i, -14.4), at(RH, A+90*i, 44.8), at(RH, A+90*i, 1398), at(RH, A+90*i, 1403)], [q for q in loop+end if q.key not in ("LG-711@loop",)])
    ph = (ZV-76) % 12; line = Piece("LG-255", "loop", "x", [ribbed(7700, 8100, 0)], "", "", ""); line = kit.Placed(line, P(CX, CY, ph if ph < 6 else ph-12))     # the loop with a valley at the bail
    for q in placed(CLIPS):
        for o in (0, 5, 15, 30, 60):                             # the loop goes in from the front, bails hanging open, then they close
            g = q.moved(c.turned(P(CX, HY, ZV-(300 if q.off[2] < -.1 else 0)), X, -OPEN)) if q.key == "LG-746" and o else q
            v = kit.meet(line, g, P(0, o, 0))
            if v and not (q.key == "LG-745" and v < .0045): bad.append(f"loop, {o} mm out: cuts {v*1000:.1f} mm into {q.key}")
        if q.key == "LG-746":
            for a in range(0, OPEN+1, 10):
                g = q.moved(c.turned(P(CX, HY, ZV-(300 if q.off[2] < -.1 else 0)), X, -a)); bad += [f"bail at {a} degrees meets {n}" for n, w in [("a hook", h) for h in CLIPS.fixed]+[("a liner", l) for l in placed(CLIPS) if l.key == "LG-745"] if kit.meet(g, w)]
    return bad
if __name__ == "__main__": raise SystemExit(bool(c.run(SUBS, extra, "loop")))
