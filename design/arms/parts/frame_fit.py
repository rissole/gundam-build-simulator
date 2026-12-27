#!/usr/bin/env python3
"""Checks across the lower arm machines in the straight arm's coordinates."""
import math
import sys

import kit
import elbow
import frame
import ram
from kit import Piece, rod
from frame import O, X, Y, Z, neg, bx

def parts(sub):
    return [q for p in sub.pieces for q in p.placed]


def put(T, v):
    return tuple(x+y for x, y in zip(kit._mv(T[0], v), T[1]))


def gauge(key, shapes, cuts=()):
    return Piece(key, key, "", shapes, "", "", "", cut=cuts).placed[0]


def clash(a, b, where, shift=O, budget=200):
    for q in a:
        for r in b:
            pair = (q.key, r.key)
            if pair in seen:
                continue
            if any(q.hi[i]+shift[i] < r.lo[i]+kit.TOL or r.hi[i] < q.lo[i]+shift[i]+kit.TOL
                   for i in range(3)):
                continue
            v = kit.meet(q, r, shift, budget)
            if v:
                print(f"FAIL {where}: {q.key} into {r.key} by at least {v*1000:.2f} mm", flush=True)
                seen.add(pair)


seen = set()
FRAME = parts(frame.SUB)

def bend(angles, payload):
    for a in angles:
        T = elbow.pose(a)
        # Only the lower axle shares the motion of the whole frame.
        # Check their common joint once and sweep the rest in arm axes.
        body = elbow.moving(a)
        upper = [q for q in body if elbow.group(q) != 2]
        if a == 0:
            clash([q for q in body if elbow.group(q) == 2], FRAME, "forearm axle")
        arm = [q.moved(T) for q in FRAME+payload]
        clash(arm, upper+ram.moving(a), f"bend {a}")
    print(f"Frame, links, both rams and lower bone: {len(angles)} bend stations.", flush=True)


def lines(a):
    """Space reservations at each bend, in upper arm coordinates.
    The lines slip at the carrier. Leave the bend radii and take-up to
    the full arm plumbing check. Ends begin on the port planes.
    """
    for i, (x, radius, at) in enumerate(((-.050, .012, .065), (.050, .012, .125),
                                         (0, .020, 0))):
        tag = ("return", "pressure", "cable")[i]
        top = (x, -.360, -2.30) if i == 2 else (x, elbow.ARM_FACE, -1.830)
        start = [top, (x, -.565, top[2]), (x, -.550, -2.64)]
        guide = [put(elbow.carrier(a), (x, -.515, -t)) for t in (2.88, 3.03, 3.14)]
        t = 3.705 if i == 2 else 3.875
        foot = [(x, -.425, -3.53)]
        if i == 0:
            foot += [(x, -.445, -3.800), (at, -.425, -3.875)]
        foot += [(at, -.382, -t), (at, -.300, -t)]
        pts = start + guide + [put(elbow.pose(a), v) for v in foot]
        yield tag, radius, pts


def segments(path, step):
    for a, b in zip(path, path[1:]):
        n = max(1, math.ceil(math.dist(a,b)/step))
        yield from (tuple(p+(q-p)*j/n for p,q in zip(a,b)) for j in range(n))


def sweep(angles):
    spans = {}
    # Bound worst distance to the centreline by sampling at <=8 mm
    # and allowing 4 mm between adjacent samples. End faces are seats.
    tight = {}
    for a in angles:
        T = elbow.pose(a)
        body = elbow.moving(a) + ram.moving(a) + [q.moved(T) for q in FRAME]
        prev = []
        for tag, radius, line in lines(a):
            spans.setdefault(tag, []).append(sum(map(math.dist, line, line[1:])))
            loose = list(segments(line, .008))
            for v, w in zip(line, line[1:]):
                near = [q for q in body if all(q.lo[i]-.10 <= max(v[i],w[i])
                         and q.hi[i]+.10 >= min(v[i],w[i]) for i in range(3))]
                for pt in segments((v, w), .008):
                    if min(math.dist(pt, line[0]), math.dist(pt, line[-1])) < .040:
                        continue
                    for q in near:
                        # Early exit where even the containing box is far away.
                        if any(q.lo[i]-pt[i] > .065 or pt[i]-q.hi[i] > .065 for i in range(3)):
                            continue
                        test = (-q.depth(pt)-radius-.004, q.key, a)
                        if test < tight.get(tag, (math.inf,)):
                            tight[tag] = test
            for other, r, pts in prev:
                margin = min(math.dist(u,v) for u in loose for v in pts)-radius-r-.008
                key = tag + " to " + other
                tight[key] = min((margin, key, a), tight.get(key, (math.inf,)))
            prev.append((tag, radius, loose))
    for tag, values in spans.items():
        print(f"  {tag} path {min(values):.3f}..{max(values):.3f} m.")
    for tag, (room, part, a) in tight.items():
        print(f"  {tag} allowance {room*1000:.2f} mm at {a} degrees, {part}.")
        if room < 0:
            seen.add((tag, part))


def oil():
    # Trace the passage through each actual casting, including the two
    # turns at the wrist and both elbows to the back of the heel.
    runs = []
    for x,t in frame.TRAY:
        start = [(x, .25, -t), (x, frame.TROUGH, -t)]
        if x > 0:
            runs += [start + [(.64, frame.TROUGH, -t)],
                     start + [(x, frame.TROUGH, -3.875), (x,-.30,-3.875)]]
        else:
            y = dict(frame.WRIST)[x]
            route = start + [(x, frame.TROUGH, -4.230)]
            if x > -.1:
                route += [(-.110, .074, -4.230), (-.110, -.060, -4.230)]
            runs.append(route + [(x,y,-4.230), (x,y,-4.250)])
    for run in runs:
        for x,y,z in segments(run, .005):
            for q in FRAME:
                if not (q.lo[0]-.005 < x < q.hi[0]+.005 and q.lo[1]-.005 < y < q.hi[1]+.005
                        and q.lo[2]-.005 < z < q.hi[2]+.005):
                    continue
                # Four cardinal points through a sharp cored elbow may
                # fall outside both drilled segments. Check the centre
                # throughout, then the sealing bore at each interface.
                assert q.depth((x,y,z)) < .00001, (q.key,x,y,z)
    for a in range(0,360,5):
        e,f = frame.polar(.081,a)
        assert frame.FLANGE.placed[0].depth((e,f,-4.23)) > .0005
    print("Six oil paths sampled every 5 mm, intact wall around the 160 mm cable bore.")


def valve_open(part, s, t, face, centre, opened):
    """Probe both ports on the actual axis and the entire nominal seat disk."""
    cartridge = elbow.section(part, opened)[0 if s == 1 else 1]
    x = s*.050
    # Sample all the way to the casting. A disconnected seat must block
    # every tested ray, including the rim, not just the centre.
    clear = []
    for angle in range(0,360,30):
        for radius in (0, .004, .00795):
            u,v = frame.polar(radius,angle)
            through = all(cartridge.depth((x+u,face+i*.001,-t+v)) < .00001
                          for i in range(round(1000*(-.377-face))+1))
            clear.append(through)
            assert (cartridge.depth((x+u,centre,-t+v)) < 0) == opened
        u,v = frame.polar(.009,angle)
        assert cartridge.depth((x+u,centre,-t+v)) > 0
    assert all(clear) if opened else not any(clear)
    return all(clear)


def isolation():
    """The gallery on each side can supply either sense of flow. Test both."""
    block = elbow.bone.placed[0]
    seats = {}
    for s, t in ((1,1.89), (-1,1.97)):
        x = s*.05
        for name, item, level, face, disk in (
                ("mast", elbow.mast_socket, 2.0, elbow.MAST_FACE, -.460),
                ("arm", elbow.arm_socket, 1.83, elbow.ARM_FACE, -.438)):
            for opened in (False, True):
                seats[s,name,opened] = valve_open(item, s, level, face, disk, opened)
            for exit_x in (-.145,.145):
                route = [(x,-.377,-level), (x,-.34,-level), (x,-.34,-t),
                         (x,-.30,-t), (exit_x,-.30,-t), (exit_x,-.40,-t)]
                assert all(block.depth(p) <= .00001 for p in segments(route,.002))
        # The two branches do not meet at the opposite cross drilling.
        other = 1.97 if t == 1.89 else 1.89
        assert block.depth((x,-.320,-other)) > .010

    f = frame
    confirmations = {
        "mast": f.RAMS | f.MAST | f.SHUT | f.SUPPORTED,
        "vent": f.MAST | f.SHUT | f.SUPPORTED,
        "release": f.MAST | f.SHUT | f.SUPPORTED | {"mast off","both lines vented"},
        "isolated": f.OFF | f.SHUT | f.SUPPORTED,
        "open": f.OFF | f.SHUT | f.SUPPORTED | f.RAMS | f.ARM | {"pump off"},
        "pump": f.OFF | f.OPEN | f.SUPPORTED | f.RAMS | f.ARM,
    }
    old = "dry"
    denied = 0
    for action, signals in confirmations.items():
        assert f.changeover(old,action,signals) == action
        for missing in signals:
            assert f.changeover(old,action,signals-{missing}) == old
            denied += 1
        for wrong in confirmations.keys()-{action}:
            assert f.changeover(old,wrong,signals) == old
            denied += 1
        old = action
    # The measured through-bores above supply the graph edges. In each
    # stroke, trace both the drive and exhaust gallery to every accessible
    # endpoint. Test a missing line as well as a hose ending at a bare tee.
    for pressure in (-1,1):
        for state in confirmations:
            drive, coils, pump = f.oil_outputs(state)
            if state not in {"mast","pump"}:
                assert not drive and not pump
                continue
            assert drive != pump
            for s in (pressure,-pressure):
                for hose in ((True,False) if drive else (True,)):
                    edges = []
                    if seats[s,"mast",state=="mast"]:
                        edges.append(("ram","mast"))
                    if seats[s,"arm",coils]:
                        edges.append(("ram","arm tap"))
                    if hose:
                        edges += [("arm tap","heel"), ("heel","cooler"), ("heel","tray")]
                    wet = {"ram"}
                    while True:
                        more = {v for edge in edges if wet.intersection(edge) for v in edge}-wet
                        if not more:
                            break
                        wet.update(more)
                    if drive:
                        assert wet == {"ram","mast"}, (s,hose,wet)
                    else:
                        assert wet == {"ram","arm tap","heel","tray","cooler"}, (s,wet)
    print(f"Two galleries, four seats. Both strokes isolated at the unused source, "
          f"{denied} incomplete or out-of-order changes blocked.")


def fixtures():
    # Tray floor steps over the flange. Stop at the guide shoulders before
    # starting four M12 screws through the pilot sleeves.
    tray = gauge("tray", [bx(-.45, .45, .25, .82, 3.78, 4.205),
                           bx(-.45, .45, .45, .82, 4.205, 4.22)] +
                 [rod((x, .25, -t), neg(Y), .046, .011, .007) for x,t in frame.TRAY] +
                 kit.contacts(frame.PLUG, neg(Y), .007),
                 [rod((x, .249, z), Y, .056, .0155) for x, _, z in frame.POSTS])
    cooler = gauge("cooler", [bx(.640, .95, -.42, .42, 3.72, 4.68)] +
                   [rod((.640, frame.TROUGH, -t), neg(X), .025, .011, .007) for t in frame.COOLER])
    return tray, cooler


def docks(tray, cooler):
    assert not kit.reaches(tray, frame.socket.placed[0], frame.PLUG, neg(Y))
    for step in range(60,-1,-1):
        d = step*.01
        clash([tray], FRAME, "tray entry", (0,d,0))
        clash([cooler], FRAME+[tray], "cooler entry", (d,0,0))
    for x, t in frame.TRAY:
        for y in (.206, .22, .245):
            wall = next(q for q in FRAME if q.key=="AR-340" and abs(q.off[0]-x)<1e-6)
            assert wall.depth((x+.01095, y, -t)) < 0 < wall.depth((x+.012, y, -t))
            assert tray.depth((x+.01095, y, -t)) > 0
    for x, y in frame.WRIST:
        for z in (-4.249, -4.241, -4.233):
            flange = frame.FLANGE.placed[0]
            assert flange.depth((x+.011, y, z)) < 0 < flange.depth((x+.0114, y, z))
    print("Tray, cooler: 61 entry stations each. Five keyed contacts and four 46 mm spigots.")


def cart():
    # The last 60 mm of travel follows the line of centres, tip to root.
    # At 90 degrees, that means 42.43 mm vertically up and back.
    T = elbow.pose(90)
    pre = [q for q in elbow.moving(90) if q.piece.page in {"plate","bone","ties","oil","fixed"}]
    loaded = [q.moved(T) for q in FRAME] + [q for q in elbow.moving(90) if q.piece.page=="rolling"]
    pad = gauge("cart pad", [bx(-.14, .14, -.61, -.30, 3.90, 4.20)])
    clash([pad], FRAME, "cart pad")
    loaded.append(pad.moved(T))
    for e in (-.120, .120):
        for t in (3.91, 4.19):
            assert frame.rear.placed[0].depth((e, -.299, -t)) > 0
    c = .06/math.sqrt(2)
    offsets = [(0,c+i*.01,-c) for i in range(60,0,-1)]
    offsets += [(0, c*i/60, -c*i/60) for i in range(60,-1,-1)]
    for off in offsets:
        clash(loaded, pre, "cart", off)
    print(f"Bent 90 degrees: frame, gears and pad at {len(offsets)} stations to the lower bone.")


def wrist_fit(tray, cooler):
    import wrist
    static = FRAME + [tray, cooler]
    allparts = parts(wrist.SUB)
    # Check the individual wrist approaches, including all twelve screws,
    # against the previously fitted tray, frame, guides and cooler.
    for q in allparts:
        for d in kit._steps([q.turn(v) for v in q.piece.way]):
            clash([q], static, "wrist entry", d, budget=130)
        clash([q], static, "wrist seat", budget=400)
    bolts = [q for q in allparts if q.key.endswith("@frame")]
    assert len(bolts) == 12
    flange = frame.FLANGE.placed[0]
    for x,y in frame.WRIST_HOLES:
        bolt = next(b for b in bolts if b.depth((x,y,-4.240))>.006)
        assert flange.depth((x,y,-4.219)) < 0 < flange.depth((x,y,-4.217))
        assert bolt.depth((x,y,-4.226)) > 0 > bolt.depth((x,y,-4.224))
        for u,v in ((.009,0),(-.009,0),(0,.009),(0,-.009)):
            assert flange.depth((x+u,y+v,-4.240)) > .0009
    for x,y in frame.WRIST:
        ferrule = next(q for q in allparts if q.key=="AR-462" and q.depth((x+.010,y,-4.245))>0)
        assert ferrule.depth((x+.010,y,-4.233)) > 0 > ferrule.depth((x+.010,y,-4.231))
    count = 0
    for twist in range(-45,46,15):
        for flex in (-45,0,45):
            for side in (-45,0,45):
                pose = (twist,flex,side)
                moving = [q for q in wrist.moving(*pose)
                          if not hasattr(q,"piece") or q.piece.page not in wrist.FIXED]
                for a,b,_,_ in wrist.axes(*pose):
                    moving += wrist.ram_space(a,b)
                clash(moving, static, f"wrist {pose}", budget=180)
                count += 1
    print(f"All wrist approaches and {count} poses against the frame and both docks. "
          "12 bolts engaged 25 mm, two ferrules engaged 18 mm.")
    return allparts


def links():
    forearm = [q.moved(elbow.pose(90)) for q in FRAME]
    total = 0
    body = elbow.moving(90)
    done = [q for q in body if q.piece.page in {"plate","bone","ties","oil","fixed"}]
    for page in elbow.SUB.pages:
        if page.id in {"plate","bone","ties","oil","fixed","upper","lower"}:
            continue
        for q in (p for p in body if p.piece.page==page.id):
            # Seat both gears on the cart before the approach above.
            near = forearm if page.id=="rolling" else forearm+done
            for d in kit._steps([q.turn(v) for v in q.piece.way]):
                clash([q], near, "elbow entry", d, budget=150)
            done.append(q)
            total += 1
    print(f"Elbow: {total} paths against frame at 90 degrees.")


if __name__ == "__main__":
    kit._turn()
    stations = (0, 45, 90, 100, 120, 125, 140) if "quick" in sys.argv else range(0, 141, 5)
    tray, cooler = fixtures()
    if "lines" in sys.argv:
        sweep(stations)
    else:
        oil()
        isolation()
        docks(tray, cooler)
        cart()
        links()
        wrist = wrist_fit(tray, cooler)
        import palm
        bend(stations, [tray,cooler]+wrist+parts(palm.SUB))
        sweep(stations)
    if seen:
        sys.exit(1)
    if "quick" not in sys.argv and "lines" not in sys.argv:
        print("All checks pass.")
