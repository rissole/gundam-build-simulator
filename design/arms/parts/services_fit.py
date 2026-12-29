#!/usr/bin/env python3
"""Cross-machine checks for the forearm. Run from this folder, no asset writes."""
from collections import Counter, defaultdict
import csv
import math
from pathlib import Path
import sys
import tempfile

import kit
import frame
import frame_fit as fit
import elbow
import ram
import wrist
from frame import X, Y, Z, neg, bx
from wrist import add, scale

HERE = Path(__file__).resolve().parent


def stock(machines):
    """Assembly copies draw from the same stock. Every slot consumes one piece."""
    pooled, carry = Counter(), Counter()
    identities = defaultdict(set)
    for path in HERE.glob('*.csv'):
        if path.name.startswith(('whole','lines-paths')):     # the arm's ledgers and the lines' centre lines, not a parts list
            continue
        with path.open() as stream:
            for row in csv.DictReader(stream):
                if row['part_no']:
                    identities[row['part_no']].add((row['name'], row['material'], row['carry']))
    pages = mass = minutes = 0
    with tempfile.TemporaryDirectory() as scratch:
        for sub, copies in machines:
            draft = Path(scratch, sub.name + '.csv')
            kit.table(sub, draft)
            assert draft.read_bytes() == (HERE / draft.name).read_bytes(), draft.name
            ids = {page.id for page in sub.pages}
            assert len(ids) == len(sub.pages)
            for page in sub.pages:
                assert sum(len(p.placed) for p in sub.on(page)) <= 18, page.id
                assert (page is sub.pages[0] or page.tell) and page.see and page.control, page.id
            for piece in sub.pieces:
                assert piece.page in ids and piece.carry and piece.tool, piece.pn
                names = kit.names(piece)
                assert len(piece.placed) % len(names) == 0
                for number in names:
                    assert len(identities[number]) == 1, (number, identities[number])
                    pooled[number] += copies * len(piece.placed) // len(names)
                carry[piece.carry] += copies * len(piece.placed)
            c = kit.counts(sub)
            kg = kit.kilos(sub)
            pages += c['pages'] * copies
            minutes += c['minutes'] * copies
            mass += kg * copies
            print(f"{copies} x {sub.name}: {c['pieces']} pieces, {c['numbers']} numbers,"
                  f" {c['pages']} pages, {c['minutes']:.1f} min, {kg:.0f} kg per unit.")
    assert sum(carry.values()) == sum(pooled.values())
    print(f"One arm: {sum(pooled.values())} pieces on {pages} pages, {len(pooled)} stock"
          f" numbers, {mass:.0f} kg, {minutes:.1f} min. Handling {dict(carry)}.")


def local_at(a, parts):
    R, d = elbow.pose(a)
    back = tuple(zip(*R))
    return [q.moved((back, kit._mv(back, neg(d)))) for q in parts]


# Conservatively enclose the upper-arm plates in ar1_guides.rams.
UPPER = fit.gauge("upper plate envelope", [bx(-.65,.65,-.12,.60,1.78,2.53)])
PAD = fit.gauge("heel support", [bx(-.14,.14,-.61,-.30,3.90,4.20)])


def approach(module, axis, there):
    """The assembled unit moves first. Its bolts and leads follow individually."""
    sub = module.SUB
    unit = [q for q in fit.parts(sub) if q.piece.page not in module.MOUNT_PAGES]
    assert unit and module.MOUNT_PAGES <= {p.id for p in sub.pages}
    for i in range(60, -1, -1):
        fit.clash(unit, there, sub.name + " slide", scale(axis, i*.01))
    mount = []
    for page in sub.pages:
        if page.id in module.MOUNT_PAGES:
            for p in sub.on(page):
                for q in p.placed:
                    mount.append(q)
                    for d in kit._steps([q.turn(step) for step in p.way]):
                        fit.clash([q], there, sub.name + " " + page.id, d)
                    fit.clash([q], there, sub.name + " " + page.id)
    print(f"{sub.name}: 61 arrival stations and {len(mount)} later placements at 90 degrees.")
    return unit + mount


def unique_at(parts, pt):
    hits = [q for q in parts if all(a < x < b for a,x,b in zip(q.lo,pt,q.hi)) and q.depth(pt)>0]
    assert len(hits)==1, (pt, [q.key for q in hits])
    return hits[0]


def lock(parts, page, face, axis, thread, there):
    """Look into the thread, then pass a straight bit all the way from outside."""
    screw = unique_at(parts, add(face, scale(axis,-.0119)))
    assert screw.piece.page == page and kit.short(screw.key).startswith(("C-12","H-12")), screw.key
    i = axis.index(1)
    assert face[i]-thread <= screw.lo[i]+1e-6 < face[i]-.011, (face, screw.lo)
    assert max(q.depth(add(face, scale(axis, -.012))) for q in fit.FRAME) <= 0
    driver = fit.gauge("hex bit", [kit.rod(add(face, scale(axis,screw.hi[i]-face[i])),axis,.8,.005)])
    fit.clash([driver], there + parts, page + " driver")


def spigot(parts, face, axis, length, lip):
    """Probe the bore, annular wall and rubber lip across the joint."""
    for deep in (.001, lip, length-.0001):
        line = add(face,scale(axis,-deep))
        for u in (Z, neg(Z), X if axis==Y else Y, neg(X if axis==Y else Y)):
            pipe = unique_at(parts, add(line,scale(u,.0109)))
            assert pipe.depth(add(line,scale(u,.0071))) > 0
            assert pipe.depth(add(line,scale(u,.0069))) < 0
            assert pipe.depth(add(line,scale(u,.0111))) < 0
            if deep == lip:
                seal = unique_at(fit.FRAME, add(line,scale(u,.0111)))
                assert seal.key in ("AR-341","AR-349")
                assert seal.depth(add(line,scale(u,.0109))) < 0
    assert not any(q.depth(add(add(face,scale(axis,-length-.0001)),scale(Z,.01)))>0 for q in parts)


def docks(tray, cooler):
    fixed = [q for q in elbow.moving(90) if elbow.group(q)!=2] + ram.moving(90) + [UPPER]
    there = fit.FRAME + [PAD] + local_at(90, fixed)
    valves = approach(tray,Y,there)
    for x,_,z in frame.POSTS:
        lock(valves, "lock", (x,.300,z), Y, .039, there)
    for x,t in frame.TRAY:
        spigot(valves, (x,.25,-t), Y, .046, .012)
    assert not kit.reaches(tray.plug.placed[0],frame.socket.placed[0],frame.PLUG,neg(Y))
    there += valves
    pump = approach(cooler,X,there)
    for t in frame.BEAMS:
        for y in (-.151,.025):
            lock(pump, "feet", (.640,y,-t), X, .026, there)
    for t in frame.COOLER:
        spigot(pump, (.640,frame.TROUGH,-t), X, .025, .013)
    plugs = [q for q in pump if q.piece.page=="power" and
             not kit.reaches(q,tray.cooler.placed[0],tray.COOLER,neg(Y))]
    assert len(plugs)==1, "cooler power lead must enter the tray"
    print("Six sealed spigots, eight M12 threads and driver lanes, two keyed power connections.")
    static = valves + pump
    for q in fit.parts(wrist.SUB):
        for d in kit._steps([q.turn(v) for v in q.piece.way]):
            fit.clash([q], static, "wrist assembly", d)
        fit.clash([q], static, "wrist assembly")
    return static


def round_line(points, bends):
    """Trim both legs to a common tangent. Return sampled circular bends."""
    path = [points[0]]
    for i, b in enumerate(points[1:-1],1):
        u = kit._unit(wrist.sub(b, points[i-1]))
        v = kit._unit(wrist.sub(points[i+1], b))
        angle = math.acos(kit._dot(u,v))
        r = bends[i-1]
        d = r*math.tan(angle/2)
        a = add(b, scale(u,-d))
        assert kit._dot(u,wrist.sub(a,path[-1])) > 0, (i, points, d)
        normal = kit._unit(kit._cross(kit._cross(u,v),u))
        n = math.ceil(math.degrees(angle)/12)
        for j in range(n+1):
            t = angle*j/n
            path.append(add(add(a,scale(u,r*math.sin(t))),scale(normal,r*(1-math.cos(t)))))
    assert kit._dot(v,wrist.sub(points[-1],path[-1])) > 0, (i, points, d)
    return path+[points[-1]]


def hose_route(tray, wram, i, pose, turn):
    """One line in the flat space between the frame and first cylinder heads.

    Feed from each collet, loop round the flange on two radii. The bight
    rolls as the ring turns. Fixed clips retain the outer leg only.
    """
    rear = i >= 2
    spin = 1 if rear else -1
    origin = tray.RAM_PORTS[3.870 if rear else 4.130][i%2]
    seat, axis = wram.ports(*pose)[i]
    tail = add(seat,scale(axis,.05))
    outer, inner = .612, .520
    level, start = ((4.339,80), (4.314,68), (4.364,115), (4.389,105))[i]
    end = pose[0] + (270 if rear else 0) + (-11 if i%2==0 else 11)
    first = wrist.radial(outer,start,level)
    path = [add(origin,scale(Y,.050)), add(origin,scale(Y,.092)),
            (first[0], .653, origin[2]-.075)]

    def arc(radius, a, b):
        assert (b-a)*spin*radius > 0
        n = math.ceil(abs(b-a)/6)
        return [wrist.radial(abs(radius),a+(b-a)*j/n,level) for j in range(n+1)]

    outer_run = arc(outer, start, turn)
    path = round_line(path+outer_run[:2], (.035,.035,.035)) + outer_run[2:]
    centre = wrist.radial((outer+inner)/2,turn,level)
    path += [add(centre,wrist.radial((outer-inner)/2,turn+spin*a,0)) for a in range(10,180,10)]
    path += arc(-inner, turn, end)
    return path[:-2] + round_line(path[-2:] + [add(tail,scale(axis,.045)),tail], (.023,.023))


def length(path):
    # Each collet receives 12 mm inside the end face.
    return .024 + sum(math.dist(a,b) for a,b in zip(path,path[1:]))


def loops(tray, wram, pose, cuts):
    for i in range(4):
        turn = (-52 if i<2 else 322) + .46*pose[0]
        target = cuts[i]
        # The derivative of the two arcs is the sum of their radii.
        for _ in range(4):
            angle = turn
            path = hose_route(tray,wram,i,pose,angle)
            turn += math.degrees((target-length(path))/1.132) * (-1 if i<2 else 1)
        assert abs(length(path)-target)<.0001, (pose,i,length(path),target)
        yield angle, path


def lines(tray, wram, pose, cuts):
    for _, path in loops(tray, wram, pose, cuts):
        yield path


def fitted(tray,wram):
    # Remove the long swivel from the bench comb. Local +z is the thread.
    swivel = next(p for p in wram.SUB.pieces if p.pn=="AR-525")
    assert len(swivel.placed)==2
    return [kit.Placed(swivel,o,kit.turned(wrist.O,X,90)[0])
            for ports in tray.RAM_PORTS.values() for o in ports]


def routes(tray, wram, static, poses):
    neutral = (0,0,0)
    cuts = [round(length(hose_route(tray,wram,i,neutral, -52 if i<2 else 322)),3)
            for i in range(4)]
    print("AR-526 route lengths in metres, outer A/B and rear A/B:", cuts, flush=True)
    assert max(cuts)<4
    tails = fitted(tray,wram)
    for i in range(10,-1,-1):
        fit.clash(tails, static, "tray swivels", (0,i*.01,0))
    for pose in poses:
        cylinders = wram.moving(*pose)
        joint = list(wrist.moving(*pose))
        nearby = static + tails + fit.FRAME + cylinders + joint
        for i,path in enumerate(lines(tray,wram,pose,cuts)):
            # Solid tubes without their bores bound the flexible stock.
            tubes = [kit._Wall(g,"hose "+str(i)) for g in kit.pipe(path,.008,m=8)]
            fit.clash(tubes,nearby,f"line {i} at {pose}", budget=75)
            nearby += tubes
    print(f"Four constant lengths, {len(poses)} poses. See lines_wrist.py for restraints and mirrored returns.")


def travel(tray,wram,static,poses):
    import palm
    for pose in poses:
        cylinders = wram.moving(*pose)
        joint = [q for q in wrist.moving(*pose)
                 if not hasattr(q,"piece") or q.piece.page not in wrist.FIXED]
        fit.clash(cylinders+joint,static,f"service clearance {pose}")
    print(f"Both cylinders, twist cage and wrist at {len(poses)} poses against mounted services.")
    payload = static + wram.moving(0,0,0) + fit.parts(wrist.SUB) + fit.parts(palm.SUB)
    stations = range(0,141,5)
    fit.bend(stations,payload)
    for a in stations:
        fit.clash(static,local_at(a,[UPPER]),f"services against upper plate envelope {a}")


def install(wram,static):
    # The outer 400 mm radial approach used on an open wrist hits the
    # cooler. Lower through the narrow lane from above on a locked carriage.
    near = static + fit.FRAME + [PAD]
    for i, axes in enumerate(wrist.axes(0,0,0)):
        bare, later = [], []
        for q in wram.group(*axes):
            (later if q.piece.page in ("jaws","jawbolts") else bare).append(q)
        way = [(0,-.40,0)] if i else [(.083,.8,0),(.083,0,0)]
        for u,v in zip(way,way[1:]+[wrist.O]):
            n = math.ceil(math.dist(u,v)/.005)
            for j in range(n+1):
                fit.clash(bare,near,"wrist ram arrival",add(scale(u,j/n),scale(v,1-j/n)))
        for q in later:
            for d in kit._steps([q.turn(s) for s in q.piece.way]):
                fit.clash([q],near,"wrist ram fastening",d)
    print("Wrist ram arrivals against frame, support, valve tray and cooler.")


def test_access(static):
    before = [q for q in static if q.key!="AR-459"]
    coupling = fit.gauge("test sockets", [
        kit.rod((.660,.260,-t),Y,.4,.021,.0162) for t in frame.COOLER]
        + [bx(.639,.681,.382,.418,3.965,4.050)])
    lock = fit.gauge("pump shaft lock", [kit.rod((.854,.133,-4.0075),X,.35,.013)],
                     [kit.hexa((.853,.133,-4.0075),X,.013,.0123)])
    fit.clash([coupling,lock],before,"cart wrist test")
    assert kit.meet(coupling, next(q for q in static if q.key=="AR-459")), "sequence changed"
    print("Both test sockets and the shaft lock fit. Lead first would block the jig.")


# Pressure authorisations are proof conditions. The hardware must give
# independent indication of both seats and both stop positions.
PAIRED = {f"{end} {port}" for end in ("outer","rear") for port in ("A","B")}
SEALED = frame.RAMS | frame.ARM | PAIRED | {"wrist pivots", "four jaws secured"}
TEST = SEALED | frame.MAST | frame.SHUT | frame.SUPPORTED | {
    "elbow stopped", "test hoses locked", "shaft locked", "motor unplugged",
    "cart locked", "test pressure limited", "two other spools centred"}
RUN = SEALED | frame.OFF | {"both fill valves shut", "shaft free", "motor plugged"}
POWER = RUN | frame.OPEN | {"all spools centred"}
DRIVE = POWER | {"pump transferred"}


def allow(mode, proofs):
    needs = {"test": TEST, "start": POWER | frame.SUPPORTED,
             "elbow": DRIVE, "wrist": RUN | frame.SHUT | {
                 "elbow held", "pump transferred", "two other spools centred"}}
    if not needs[mode] <= proofs:
        return False
    conflicts = ((frame.OPEN,frame.SHUT), (frame.OFF,frame.MAST),
                 ({"motor plugged"},{"motor unplugged"}),
                 ({"shaft free"},{"shaft locked"}), ({"both fill valves shut"},{"test hoses locked"}))
    return not any(a & proofs and b & proofs for a,b in conflicts)


def controls(cooler, wram):
    # The same pump feeds both cylinder pairs. The imbalance equals the
    # volume of the rods, summed for both pairs at full nominal stroke.
    litres = 2*math.pi*1000*(.033**2*(1.904-1.180)+.032**2*(wram.HIGH-wram.LOW))
    assert litres < cooler.USABLE_L
    assert not frame.oil_outputs("mast")[2]
    proof = frame.SUPPORTED | frame.SHUT | RUN | {"pump off"}
    assert frame.changeover("isolated","open",proof) == "open"
    start = POWER | frame.SUPPORTED
    assert frame.changeover("open","pump",start) == "pump"
    wrist_run = RUN | frame.SHUT | {"elbow held","pump transferred","two other spools centred"}
    blocked = 0
    for mode,proofs in (("test",TEST),("start",start),("elbow",DRIVE),("wrist",wrist_run)):
        assert allow(mode,proofs)
        for missing in proofs:
            assert not allow(mode,proofs-{missing})
            blocked += 1
        wrong = frame.OPEN if frame.SHUT <= proofs else frame.SHUT
        for extra in wrong:
            assert not allow(mode,proofs | {extra})
            blocked += 1
        for other in (TEST,wrist_run):
            if not proofs <= other:
                assert not allow(mode,other)
                assert not allow(mode,other|proofs)
                blocked += 2
    print(f"Rod volume {litres:.3f} L against {cooler.USABLE_L:.3f} L usable."
          f" {blocked} missing, conflicting or wrong-mode requests blocked.")


def check():
    import tray
    import cooler
    import wram
    poses = [(t,f,s) for t in range(-45,46,15) for f in (-45,0,45) for s in (-45,0,45)]
    stock([(tray.SUB,1),(cooler.SUB,1),(wram.SUB,2)])
    controls(cooler,wram)
    static = docks(tray,cooler)
    test_access(static)
    install(wram,static)
    routes(tray,wram,static,poses)
    travel(tray,wram,static,poses)
    if fit.seen:
        sys.exit(1)
    print("All services checks pass.")


if __name__=="__main__":
    kit._turn()
    check()
