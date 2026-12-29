"""The ram collars: what holds the elbow at 90 degrees while the arm hangs on shut oil. Two steel props, one round each ram's bare rod.
Run from the repository root: python3 -B design/game/rig-redesign/mast_collar.py (about 2 min). Mast metres (x, f, h), B 4.50."""
import math, sys
sys.dont_write_bytecode = True
import mast_hold as H                                            # first: it sets the paths of the arm's own parts
import mast_cart as C, mast_dock as D
import ram
from frame_fit import gauge
kit, O, X, Z = C.kit, (0, 0, 0), (1, 0, 0), (0, 0, 1)
TIES, STEM, PLAY = 1.019, 1.042, .003                            # along the ram from its upper pin: ends of the eight tie rods; end of the eye's stem, rams shut; room left in between
REST = (.85, -1.17, 1.63)                                        # where each waits beside its upright: axis and foot, mirrored on the left
AT = {1: ((1.05, -.32), .02), -1: ((-1.12, -.45), .52)}          # where the player stands, and on what height: floor plate, low step
RIBS = (-112.5, -67.5, -22.5, 22.5, 67.5, 112.5)                  # one under each tie rod that has the tube beside it
def stroke(a=90): return ram.seat(1, a)[2]
LONG = STEM+stroke()-TIES-PLAY                                   # 0.556


def solid(full=False, more=0.):
    """Its own axes: z up from its foot, x out from the arm, mouth 69 wide towards the arm. Foot on the rod eye's stem, head under the tie rods' ends."""
    L = LONG+more; ribs = [kit.bar((0, 0, L-.046), (.118*math.cos(t), .118*math.sin(t), L-.046), .012, .060, Z) for t in (math.radians(a) for a in RIBS)]
    ribs += [D.box(-.118, 0, *sorted((s*.036, s*.050)), L-.076, L-.016) for s in (1, -1)]          # beside the mouth, under the last two tie rods
    grip = [kit.rod((.105, 0, .20), Z, .15, .013)]+[kit.rod((.040, 0, h), X, .065, .010) for h in (.205, .345)]
    cuts = [kit.rod((0, 0, .024), Z, L, .036), kit.rod((0, 0, -.01), Z, .05, .0345)]+([] if full else [D.box(-.2, 0, -.0345, .0345, -.01, L+.01)])
    return gauge("collar", [kit.rod((0, 0, L-.016), Z, .016, .128), kit.rod((0, 0, 0), Z, L-.015, .046), *ribs, *grip], cuts)
def fingers():
    """The sprung tips that hold it on, let go: leaves that stand 8 mm into the mouth just behind the rod's widest place, at two heights."""
    return gauge("collar's fingers", [D.box(-.0225, -.021, *sorted((s*.0265, s*.0400)), h-.010, h+.010) for s in (1, -1) for h in (.12, .44)])
def on(side, out=0., a=90, **k):
    """On its rod, or `out` metres outside it."""
    R, root, st = ram.seat(1, a); foot = STEM+st; q = fingers() if k.pop("tips", 0) else solid(**k)
    # The ram's z runs from head to eye: the collar's own z is the other way round.
    x, y, z = zip(*R); S = tuple(zip(tuple(side*v for v in x), tuple(-side*v for v in y), tuple(-v for v in z)))
    p = C.put((R, (side*root[0], root[1], root[2])), (0, 0, foot)); return C.shift([q.moved((S, (p[0]+side*out, p[1], p[2])))], C.UP)
def rest(side):
    """What it waits on: an arm from the upright's plate, a shelf, and a steel bar as thick as the rod, so that it goes on the same way."""
    x, f, h = REST; return [gauge("collar's arm", [D.box(*sorted((side*.725, side*.755)), -1.50, f+.03, h-.07, h-.02), D.box(*sorted((side*.725, side*(x+.03))), f-.03, f+.03, h-.07, h-.02), kit.rod((side*x, f, h-.021), Z, .020, .060), kit.rod((side*x, f, h-.002), Z, .50, .033)])]
def waiting(side): return [solid().moved((((side, 0, 0), (0, side, 0), (0, 0, 1)), (side*REST[0], *REST[1:])))]
def states():
    late = C.handoff_load()
    return {"before the shells": C.bare(90)+C.shift(ram.moving(90), C.UP), "after shell page 12": late+C.lower(C.shell_stock(9, 12)), "after shell page 58": late+C.lower(C.shell_stock(9, 58))}


def loads():
    """What one collar carries if the oil is gone: the fall of everything beyond the elbow for a small turn, over the way the rams close."""
    import tray, cooler, wrist
    g = 9.81; hand = 387+4*152+138; more = [*C.frame.FRAME, *C.shells.forearm(), *C.parts(tray.SUB), *C.parts(cooler.SUB), *C.parts(wrist.SUB)]
    rest = [(kit.weight(q.piece), kit.centre(q, 300), C.elbow.group(q)) for p in C.elbow.P for q in p.placed if C.elbow.group(q)]+[(kit.weight(q.piece), kit.centre(q, 300), 2) for q in more]+[(hand, (0, 0, -6.25), 2)]
    def height(a): T = [None, C.elbow.carrier(a), C.elbow.pose(a)]; return sum(m*C.put(T[i], c)[2] for m, c, i in rest)
    N = g*(height(89.75)-height(90.25))/(stroke(89.75)-stroke(90.25))/2; arc = 1-2*math.asin(.0345/.039)/(2*math.pi); foot = sum(1 for i in range(-400, 401) for j in range(-400, 401) if .0345 <= math.hypot(i, j)*1e-4 <= .039 and not (i < 0 and abs(j) < 345))*1e-8
    m = 1-2*math.asin(.0345/.041)/(2*math.pi); body = m*math.pi*(.046**2-.036**2); half = m*math.pi; e = .0367*math.sin(arc*math.pi)/(arc*math.pi)            # the foot's push stands outside the axis by e
    c = .041*math.sin(half)/half; I = .041**3*.010*(half+math.sin(half)*math.cos(half)-2*math.sin(half)**2/half); lean = N*abs(e-c)*(.046+c)/I; rib = max(N/8*(.114-.046)/(.012*.060**2/6), N/8*(.1053-.0216)/(.014*.060**2/6))          # the straight ones leave the tube's wall at x -0.022
    s = (N/foot, N/body+lean, rib, N/8/(math.pi*.007**2)); euler = math.pi**2*2.06e11*I/LONG**2/N; droop = PLAY/((stroke(90.5)-stroke(89.5))/1); q = solid(); m_ = .004; kg = 7850*m_**3*sum(1 for i in range(-33, 34) for j in range(-33, 34) for k in range(0, 140) if q.depth(((i+.5)*m_, (j+.5)*m_, (k+.5)*m_)) > 0)
    assert max(s) < 235e6 and euler > 10 and droop < 1.0 and kg < 18, (N, [round(v/1e6) for v in s], euler, droop, kg)
    print(f"Loads. {sum(m for m, _, _ in rest):.0f} kg beyond the elbow with hand and shells: {N/1000:.0f} kN on each collar. Foot {s[0]/1e6:.0f}, body {s[1]/1e6:.0f}, rib {s[2]/1e6:.0f}, tie rods {s[3]/1e6:.0f} MPa; {euler:.0f} times from buckling. {LONG*1000:.0f} long, {kg:.1f} kg. Oil gone, the elbow sinks {droop:.1f} degrees")
def stops():
    """Home it touches neither end; one degree down the bare rod is shorter than the collar."""
    for s in (1, -1):
        P = C.shift(ram.moving(90), C.UP); C.clear(on(s), P, "collar home")
        ps = [q for q in P if q.key == "AR-301"]; C.clear(on(s, tips=1), ps, "fingers at rest")
        assert any(kit.meet(p, q, O, 700) for p in on(s, .006, tips=1) for q in ps), "the fingers let the collar slide off"
    for a in (89, 88): assert STEM+stroke(a)-TIES < LONG, ("the elbow still sinks", a)
def ways(**k):
    """Slid on from the outside over 0.60 m, in every state of the arm it can meet, both sides."""
    for name, arm in states().items():
        for s in (1, -1):
            for i in range(121): C.clear(on(s, i*.005, **k), arm, (name, "collar", s, f"{i*5} mm out"))
def pages():
    """Every shell part from page 13 on, its driver, the opening doors and the cuff's travel, against both collars."""
    keep = C.seats; both = on(1)+on(-1); C.seats = lambda *a, **k: both
    try: C.shell_access()
    finally: C.seats = keep
def rests():
    """Waiting beside the uprights: past carriage at every height, hold out and in, hooks, step, and lifted out."""
    fix = H.mast(); q = waiting(1)+waiting(-1)+rest(1)+rest(-1); C.clear(waiting(1)+waiting(-1), rest(1)+rest(-1), "collar on its rest"); C.clear(q, fix, "collar's rest")
    for i in range(682): C.clear(q, H.carriage(.99+.01*i), "collar's rest, carriage")
    arm = states()["after shell page 58"]; bone = C.shift(C.elbow.moving(0), C.UP)
    for what, load in (("finished arm hauled up", arm), ("bare upper arm hauled up", bone)):
        for i in range(111): C.clear(load, q, "collar's rest, "+what, (0, 0, .03*i))
    for n in range(71): C.clear(q, H.hold(H.PARK+n*.02, H.TOP, H.OPEN), "collar's rest, hold drawn out")
    for a in range(0, 91, 3): C.clear(q, H.at_angle(a), "collar's rest, hold bending")
    for s in (1, -1):
        for n in range(31): C.clear(waiting(s), fix+waiting(-s)+rest(s), "collar taken from its rest", (s*n*.02, 0, 0))
def player():
    fix = H.mast()+H.hold(H.PARK, H.TOP, H.OPEN, (1,))+H.hold(H.PARK, H.TOP, H.OPEN, (-1,), wheel=False)+D.dock()          # the wheel is on the right only
    for name, arm in list(states().items())[1:]:
        for s, ((x, f), base) in AT.items():
            e = (x, f, base+D.EYE-.02); man = [gauge("player", [kit.rod((x, f, base+.08), Z, 1.60, .26)])]; C.clear(man, fix+arm+on(s)+waiting(s), (name, "body", s))
            g = C.put(((((s, 0, 0), (0, s, 0), (0, 0, 1))), O), (.105, 0, .275)); p = on(s)[0]; grip = p.put(kit.V(.105, 0, .275)) if hasattr(kit, "V") else p.put((.105, 0, .275)); rest = (s*(REST[0]+.105), REST[1], REST[2]+.275)
            for what, t in (("rod", grip), ("rest", rest)):
                assert math.dist(e, t) < 2.0, (name, s, what, math.dist(e, t)); D.sight(f"collar, {what}", e, t, arm+[q for q in fix if q.key not in ("tie bar", "draw screw")], ("collar",))
                print(f"  {name}, side {s}: {what} {math.dist(e, t):.2f} m from the eye")
def refused():
    def no(what, fn):
        try: fn()
        except AssertionError as e: print(f"  refused: {what}: {str(e.args[0])[:90]}"); return
        raise SystemExit("not caught: "+what)
    no("a collar without a mouth", lambda: ways(full=True)); no("a collar 12 mm longer", lambda: ways(more=.012)); no("the rest 0.14 nearer the mast's middle", lambda: moved_rest())
def moved_rest():
    global REST; keep, REST = REST, (.71, *REST[1:])
    try: rests()
    finally: REST = keep
def check():
    kit._turn(); loads(); stops(); ways(); print("Slid on and off from outside in 5 mm steps: free before the shells, after page 12 and after page 58"); pages(); rests(); print("Rests: free of carriage, hold, hooks and step"); player(); refused(); print("ALL PASS")
if __name__ == "__main__": check()
