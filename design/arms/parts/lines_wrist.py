"""AR-526 line restraints. Installed dimensions in metres, e, f, -t.

Spring shoes grip the shared rim of the fixed wrist plates. A sliding
gate closes each pair of slots after both hoses have been laid in. Each
free bight carries its own bent liner. The hose slides through this liner
as the bight travels around the wrist. Keep all four hose identities from
the ram kits, including while feeding the long end through the liner.
"""
import math

import kit
from kit import Piece, Page, Placed, turned, box
from wrist import O, X, Y, Z, radial, scale, sub
from frame import bx
import wrist
import tray
import wram
import services_fit as service

NEUTRAL = (0,0,0)
PLANES = (4.339, 4.314, 4.364, 4.389)
CUTS = (2.360, 2.505, 3.731, 3.605)
STATIONS = ((28,48), (137,177,217,257))
PARTS = []
PAGES = [
    Page("wrshoe","Rim clips","spring pliers","arm mast",
         "Grip the wrist flange with the rim clips.","Two short arms face the cooler and four long arms reach the rear lines."),
    Page("wrloop","Rolling bends","thread through","arm mast",
         "Feed each wrist line through a bend guide.","Each open tail emerges from the inner leg of its guide."),
    Page("wrgate","Hose gates","slide latch","arm mast",
         "Slide a gate over each pair of wrist lines.","Both slots shut and the spring tab rises flush with the jaw."),
    Page("wrstroke","Wrist lines","sweep","arm mast",
         "Turn the wrist through both stops.","The four bends roll while the fixed gates keep the outer legs apart.",
         kind="test",extra=22),
]


def clip(no, station, title, t):
    # The free jaw spans slightly less than the 60 mm sandwich. Spread it
    # with the cart pliers for the radial slide. Draw the installed throat.
    body = [bx(.419,.441,-.008,.008,4.204,4.210),
            bx(.435,.441,-.008,.008,4.210,4.270),
            bx(.419,.603,-.008,.008,4.270,4.278),
            bx(.597,.602,-.008,.008,4.278,t+.040)]
    for a,b in ((-.015,-.010),(.010,.015),(.035,.040)):
        body.append(bx(.602,.621,-.008,.008,t+a,t+b))
    # A groove extending in the tangential direction at both ends.
    body += [bx(.621,.627,-.008,.008,t-.015,t-.013),
             bx(.624,.627,-.008,.008,t-.013,t-.010),
             bx(.621,.627,-.008,.008,t+.038,t+.040),
             bx(.624,.627,-.008,.008,t+.035,t+.038)]
    p = Piece(no,title,"wrshoe",body,
              "Keep the two outer runs on separate levels",
              "Preloaded jaws over the wrist seat and twist plate",
              "Spreader pliers",[(.120,0,0)],tool="spring pliers",
              made="spring steel",apart=(.25,0,0))
    p.placed = [Placed(p,O,wrist.spin(a)) for a in station]
    PARTS.append(p)


clip("AR-373",STATIONS[0],"Short rim clip",4.314)
clip("AR-374",STATIONS[1],"Deep rim clip",4.364)


def liner():
    # Semicircular formed tube. Two open ends, 18 mm bore, 22 mm outside.
    rings = []
    faces = []
    for j in range(19):
        row = []
        for r in (.009,.011):
            row.append([radial(.046+r*math.cos(k*math.pi/8),10*j,r*math.sin(k*math.pi/8))
                        for k in range(16)])
        rings.append(row)
    for j,row in enumerate(rings):
        for k in range(16):
            if j:
                for i,ring in enumerate(row):
                    prev = rings[j-1][i]
                    face = [prev[k-1],prev[k],ring[k],ring[k-1]]
                    faces.append(("soft",face if i else face[::-1]))
            if j in (0,18):
                face = [row[0][k-1],row[1][k-1],row[1][k],row[0][k]]
                faces.append(face if j else face[::-1])

    def depth(p):
        d = math.hypot(math.hypot(p[0],p[1])-.046,p[2])
        return min(p[1],d-.009,.011-d)

    return kit.Shape((-.057,0,-.011),(.057,.057,.011),depth,faces)


BEND = Piece("AR-375","Bend guide","wrloop",[liner()],
             "Hold the return at 46 mm radius while the wrist turns",
             "Captured on a single sliding line between the two collets",
             "Cart comb",[(.095,0,0)],carry="pocket",made="acetal plastic",mat="dark",
             apart=(.35,0,0))


def rolling(i,angle):
    R = wrist.spin(angle)
    if i<2:
        R = kit._mm(R, turned(O,X,180)[0])
    return Placed(BEND,radial(.566,angle,PLANES[i]),R)


BEND.placed = [rolling(i,angle) for i,(angle,_) in enumerate(service.loops(tray,wram,NEUTRAL,CUTS))]
PARTS.append(BEND)

# Sliding spring plate. Hook at the entry edge, detent behind the middle
# finger at the exit. The 1 mm leading detent flexes outward as it crosses the middle finger.
GATE = Piece("AR-376","Hose gate","wrgate",
             [box(.6212,.6238,-.010,.010,-.0378,.0128),
              box(.616,.624,.008,.010,-.015,-.010),
              box(.620,.624,-.010,-.008,-.015,-.010)],
             "Prevent either hose lifting from its slot",
             "Twin tracks with a stop and sprung detent",
             "End tracks",[(0,.045,0)],carry="pocket",made="spring steel",mat="ochre",
             apart=(.36,.07,0))
GATE.placed = [Placed(GATE,(0,0,-t),wrist.spin(a))
               for station,t in zip(STATIONS,(4.314,4.364)) for a in station]
PARTS.append(GATE)


def passage(p, a, b):
    """Local coordinates of the centre line where it crosses the clip."""
    u,v = (kit._mv(p.back,sub(x,p.off)) for x in (a,b))
    if u[1]*v[1] <= 0 and u[1] != v[1]:
        t = u[1]/(u[1]-v[1])
        return tuple(x+t*(y-x) for x,y in zip(u,v))
    return O


def seated(shoes):
    """Probe both jaws against the two flange faces and the edge stop."""
    from frame_fit import FRAME, parts
    upper = next(q for q in FRAME if q.key=="AR-345")
    lower = next(q for q in parts(wrist.SUB) if q.key=="AR-461")
    for shoe in shoes:
        for host,t,s in ((upper,4.210,1),(lower,4.270,-1)):
            for x in (.421,.431):
                for y in (-.006,.006):
                    face = shoe.put((x,y,-t))
                    assert abs(host.depth(face)) < 1e-7
                    assert abs(shoe.depth(face)) < 1e-7
                    assert shoe.depth(shoe.put((x,y,-t+.002*s))) > 0
                    assert host.depth(shoe.put((x,y,-t-.002*s))) > 0
            edge = shoe.put((.435,0,-t-.010*s))
            assert abs(host.depth(edge)) < 1e-7 and abs(shoe.depth(edge)) < 1e-7


def captured(shoe,gate):
    """Check the two rail sections and both detents, below kit tolerance."""
    for dz in (.0115,-.0365):
        middle = gate.put((.6225,0,dz))
        assert gate.depth(middle)>0 and shoe.depth(middle)<0
        for x in (.6209,.6241):
            stop = gate.put((x,0,dz))
            assert shoe.depth(stop)>0 and gate.depth(stop)<0
    for side in (-1,1):
        catch = gate.put((.6205,.009*side,-.0125))
        finger = gate.put((.6205,.007*side,-.0125))
        assert gate.depth(catch)>0 and shoe.depth(catch)<0
        assert gate.depth(finger)<0 and shoe.depth(finger)>0


def check():
    import armour_fit as armour
    import cooler
    import frame_fit as fit
    import shells
    shots = [(t,f,s) for t in range(-45,46,15) for f in (-45,0,45) for s in (-45,0,45)]
    shoes = PARTS[0].placed + PARTS[1].placed
    seated(shoes)
    for shoe,gate in zip(shoes,GATE.placed):
        captured(shoe,gate)
    fixed = shoes + GATE.placed
    installed = fixed + BEND.placed
    nearby = (fit.FRAME + fit.parts(tray.SUB) + fit.parts(cooler.SUB)
              + [service.PAD] + service.fitted(tray,wram))
    straight = fit.parts(wrist.SUB) + wram.moving(*NEUTRAL)
    # The rim shoes enter radially. Thread the bent liners on the bench
    # comb before turning the free tail into its quick coupling. Slide the
    # gate tangentially after laying in both lines, before closing the skins.
    hoses = [kit._Wall(g,"AR-526") for path in service.lines(tray,wram,NEUTRAL,CUTS)
             for g in kit.pipe(path,.008,m=8)]
    for q in installed:
        there = nearby + straight + (hoses if q.piece is GATE else [])
        for i in range(31):
            armour.clash([q],there,"wrist restraint approach",scale(q.turn(q.piece.way[0]),i/30))
    for i in range(30):
        armour.clash(installed,shells.forearm(.020*i),"cuff slide")
    # The floating liners roll with the bights, never with the cylinders.
    reduced = shells.forearm(.580)
    for pose in shots:
        loops = list(service.loops(tray,wram,pose,CUTS))
        bends = [rolling(i,a) for i,(a,_) in enumerate(loops)]
        joint = list(wrist.moving(*pose))+wram.moving(*pose)
        armour.clash(bends, fixed+nearby+reduced+joint,"bend guides")
        armour.clash(fixed,joint,"rim clips")
        for i,(angle,path) in enumerate(loops):
            assert abs(service.length(path)-CUTS[i]) < .0001
            # Gauge radius from every triple, including the two terminals.
            for a,b,c in zip(path,path[1:],path[2:]):
                u,v = kit._unit(sub(b,a)),kit._unit(sub(c,b))
                assert math.dist(a,c) >= .04599*math.sqrt(max(0,1-kit._dot(u,v)**2))
            # Whole 180 degree guide. A 10 degree chord cuts into the
            # 1 mm radial play by at most 0.176 mm.
            for k in range(19):
                tip = bends[i].put(radial(.046,k*10,0))
                assert min(math.dist(tip,p) for p in path) < 1e-8
            for shoe in PARTS[i//2].placed:
                slot = (.612,0,-PLANES[i])
                assert min(math.dist(passage(shoe,a,b),slot)
                           for a,b in zip(path,path[1:])) < .001
            restraints = fixed + [q for j,q in enumerate(bends) if j!=i]
            armour.clash([bends[i]],bends[:i],"adjacent guides")
            tubes = [kit._Wall(g,"AR-526") for g in kit.pipe(path,.008,m=8)]
            armour.clash(tubes,restraints,"retained line",budget=80)
    assert not fit.seen, fit.seen
    print("Wrist restraints: 16 entries, six flange grips, 30 cuff stations,"
          " four rolling guides and 63 wrist positions. Cuts in m",CUTS)


if __name__ == "__main__":
    kit._turn()
    check()
