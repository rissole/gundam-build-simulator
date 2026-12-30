#!/usr/bin/env python3
"""Design checks at the moving joints of the approved gauntlet. Metres, (e,f,-t)."""
import math

import kit
import elbow
import ram
import frame_fit as fit
import services_fit as service
import wrist
import tray
import cooler
import wram
from wrist import O, X, Y, Z, add, scale
from frame_fit import parts, put, gauge


def clash(moving, fixed, where, shift=O, budget=180):
    """Cull pairs in forearm coordinates before the kit's sampled solid checks."""
    t = kit.TOL
    for p in moving:
        x0,y0,z0 = add(p.lo,shift)
        x1,y1,z1 = add(p.hi,shift)
        for q in fixed:
            if (q.lo[2]+t >= z1 or q.hi[2]-t <= z0 or q.lo[1]+t >= y1
                    or q.hi[1]-t <= y0 or q.lo[0]+t >= x1 or q.hi[0]-t <= x0):
                continue
            pair = p.key,q.key
            if pair in fit.seen:
                continue
            if depth := kit.meet(p,q,shift,budget):
                print(f"FAIL {where}: {p.key} into {q.key} by {depth*1000:.2f} mm",flush=True)
                fit.seen.add(pair)


def mast_heads():
    """Space for both parallel withdrawal stems. Their common yoke stays behind the hoses."""
    return [gauge("mast nose", [kit.rod((x,elbow.MAST_FACE,-2),(0,-1,0),.45,.021)])
            for x in (-.05,.05)]


def curve(path, radii):
    """Roll each corner round its own radius, retaining tangent straights.
    Gives the points and, for each corner, the first and last point of its arc.
    """
    out, arcs = [path[0]], []
    for prev, corner, end, radius in zip(path,path[1:],path[2:],radii):
        u = kit._unit(wrist.sub(corner,prev))
        v = kit._unit(wrist.sub(end,corner))
        angle = math.acos(max(-1,min(1,kit._dot(u,v))))
        if angle < .01:
            arcs.append(None)
            continue
        trim = radius*math.tan(angle/2)
        entry = add(corner,scale(u,-trim))
        assert kit._dot(u,wrist.sub(entry,out[-1]))>0, (corner,prev,end,trim)
        normal = kit._unit(kit._cross(u,v))
        centre = add(entry,scale(kit._cross(normal,u),radius))
        n = math.ceil(angle/math.radians(10))
        arcs.append((len(out),len(out)+n))
        out.extend(put(kit.turned(centre,normal,math.degrees(angle)*i/n),entry)
                   for i in range(n+1))
    assert kit._dot(v,wrist.sub(path[-1],out[-1]))>0
    return out+[path[-1]], arcs


def ease(path, radius):
    """One radius for every corner."""
    return curve(path,[radius]*len(path))[0]


# Centre radii of the three elbow lines, from the upper end down. A line bears
# on a shoe or saddle at CARRIED. In the open it takes FREE. Only a bend whose
# ends are both held still may be tighter, and only where there is no room.
CARRIED, FREE, PORT, BORE = .084, .200, .045, .060
HOSE = (("upper port",PORT), ("bridge in",CARRIED), ("bridge out",CARRIED),
        ("below bridge",CARRIED), ("upper arm",FREE), ("comb in",FREE),
        ("comb",FREE), ("comb out",FREE), ("over saddle",FREE), ("saddle",CARRIED))
BENDS = (HOSE, HOSE, (("upper port",CARRIED),)+HOSE[4:])
FOOT = ((CARRIED,)*2, (CARRIED,)*2, (BORE,)*2)
# Lengths as cut: return, pressure, cable. The seats take a little of each
# hose; the cable runs on into both bores.
CUTS = (4.517, 4.559, 4.572)
SEATS = (-.032, -.032, .507)


def elbow_route(i, bend, travel, bends=BENDS):
    """Three S loops in parallel planes, in the straight forearm's own axes.
    The two return bends run apart by twice the travel. AR-263 slides.
    Gives the points and [(name, radius, first, last)] for every bend.
    """
    tag, r, path = list(fit.lines(bend))[i]
    x = path[0][0]
    entry = path[:6]
    # Leave the pair of dry-break couplings at t 2.00 clear for straight extraction.
    if i != 2:
        neck = math.copysign(.014,x)
        entry[2:2] = [(neck,-.56,-1.94),(neck,-.56,-2.06),(x,-.55,-2.22)]
    R, d = elbow.pose(bend)
    local = [kit._mv(tuple(zip(*R)), wrist.sub(p,d)) for p in entry]
    f = (-.495,-.548,-.443)[i]
    level, radius = 3.495,CARRIED
    local += [(x,f,-3.335),(x,f,-level)]
    loops = []
    for n, side in enumerate((1,-1)):
        y = (-.01 if i==2 else .02)+side*(.119+travel)
        for j in range(21):
            a = j*math.pi/20
            loops.append((y+side*radius*math.sin(a), f,
                          -level-radius*(2*n+1-math.cos(a))))
    e = (.065,.125,0)[i]
    t = 3.705 if i==2 else 3.875
    foot = [(e,f,-level-radius*4),(e,-.423 if i==2 else -.374,-t),(e,-.30,-t)]
    down, arcs = curve(local+loops[:1],[r for _,r in bends[i]])
    up, ends = curve(loops[-1:]+foot,FOOT[i])
    n = len(down)-1
    named = [(name,r,*arc) for (name,r),arc in zip(bends[i],arcs) if arc]
    named += [("upper shoe",radius,n,n+20),("lower shoe",radius,n+21,n+41)]
    named += [(name,r,n+41+a,n+41+b) for name,r,(a,b) in zip(("lower turn","lower port"),FOOT[i],ends)]
    return down[:-1]+loops+up[1:], named


def elbow_line(i, bend, travel, bends=BENDS):
    return ("return","pressure","cable")[i], (.012,.012,.020)[i], elbow_route(i,bend,travel,bends)[0]


def total(path):
    return sum(map(math.dist,path,path[1:]))


def travel(i, a, cut=None, bends=BENDS):
    """How far each pin stands out from its innermost place, for a line cut to this length."""
    tag, _, line = elbow_line(i,a,0,bends)
    room = (cut or CUTS[i])-SEATS[i]-total(line)
    if room < 0:
        raise ValueError(f"{tag} line cut {-room*1000:.1f} mm too short to bend to {a} degrees")
    if room > 4*.409:
        raise ValueError(f"{tag} line cut too long: its pin leaves the track at {a} degrees")
    return room/4


def feed(i, a):
    tag, r, line = elbow_line(i,a,travel(i,a))
    assert abs(total(line)-CUTS[i]+SEATS[i])<1e-6
    return tag,r,line


def elbow_checks(angles, upper, lower):
    print("Elbow reserves at 0 degrees", [round(total(feed(i,0)[2]),3) for i in range(3)], flush=True)
    for a in angles:
        static = upper + elbow.moving(a) + ram.moving(a)
        if a<=100:
            static += mast_heads()
        near = service.local_at(a,static) + fit.FRAME + lower
        for i in range(3):
            tag,r,line = feed(i,a)
            tubes = [kit._Wall(g,tag) for g in kit.pipe(line,r,m=12)]
            clash(tubes,near,f"{tag} at {a}",budget=130)
            near += tubes
    print(f"Three constant elbow routes through AR-263 at {len(angles)} bends.",flush=True)


def approach(upper, guard, static):
    """On the mast. The front of the forearm points up. Rear tools enter below."""
    fixed = elbow.moving(90) + ram.moving(90) + mast_heads()
    down = [q.moved(elbow.pose(90)) for q in fit.FRAME+[service.PAD]]
    for p in upper:
        for d in kit._steps([p.turn(s) for s in p.piece.way]):
            clash([p],fixed+down,"upper plate entry",d)
    early = {"clamp","clampbars","clampbolts"}
    hooks = [q for q in guard if q.piece.page in early]
    assert len(hooks)==12
    # The valve bed and fan obstruct the hooks' approach if fitted first.
    assert any(kit.meet(q,p,d) for q in hooks for p in static
               for d in kit._steps([q.turn(s) for s in q.piece.way]))
    service.approach(tray,Y,hooks)
    service.approach(cooler,X,hooks)
    reserved = fit.FRAME + [service.PAD] + service.local_at(90,upper+fixed)
    for index in range(3):
        tag,r,line = feed(index,90)
        reserved += [kit._Wall(s,tag) for s in kit.pipe(line,r)]
    near = static + reserved
    mast_floor(near)
    for q in guard:
        for d in kit._steps([q.turn(s) for s in q.piece.way]):
            clash([q],reserved if q in hooks else near,"guard entry",d)
        clash([q],near,"guard seat")
    # The hoses have to be there during the first bend. Leave a shaft lane
    # even for the inboard rear corner, closest to the rolling return.
    tools = [gauge("rear driver", [kit.rod((x,-.396,-3.780),(0,-1,0),.48,.010)])
             for x in (-.272,-.215,.215,.272)]
    clash(tools,reserved,"rear draw screws")
    print(f"Upper shell and {len(guard)} guard placements at 90 degrees, four rear drivers.",flush=True)


MAST_STOP = 16


def open_work(near):
    """Check pages 42–52 in order, with both leaves at their mast stops."""
    import finger
    import palm
    import shells as g
    import thumb
    level = elbow.pose(90)
    poses = {name:kit.turned((s*g.HINGE,g.F,0),Z,-s*MAST_STOP)
             for name,s in (("outer",1),("inner",-1),("latch",-1))}
    # Installations through page 41. The latches belong to the inner leaf.
    built = near + parts(palm.SUB) + parts(thumb.SUB)
    for page in g.pages[:41]:
        for p in g.SUB.on(page):
            if p.group=="upper":
                continue
            for q in p.placed:
                built.append(q.moved(poses[p.group]) if p.group in poses else q)

    limits = {"pickup":[],"driver":[],"trial":[]}
    reaches = []

    def check(q, path, kind):
        # Translation between endpoints cannot increase a coordinate extremum.
        for shift in path:
            vertices = finger.corners(q.moved(shift).moved(level))
            limits[kind].append((max(abs(x) for x,_,_ in vertices),q.key))
            reaches.extend(math.dist(v,(1.40,.60,1.63-4.50)) for v in vertices)
            assert min(z for _,_,z in vertices)+4.50>.08, q.key
            assert min(y for _,y,_ in vertices)-.60>.26+.10, q.key
        for shift in [*kit._steps(path),path[-1]]:
            clash([q],built,"open leaf "+kind,shift)

    assert g.pages[41].id=="rim" and g.pages[51].id=="trial"
    latches = []
    pieces = drivers = 0
    for page in g.pages[41:51]:
        for p in g.SUB.on(page):
            for original in p.placed:
                q = original.moved(poses[p.group])
                path = [q.turn(s) for s in p.way]
                check(q,path,"pickup")
                pieces += 1
                if p.pn.startswith(("H-","C-")):
                    # Carry the 135 mm bit with the screw from its initial offset.
                    head = p.add[0]
                    centre = q.put(tuple((a+b)/2 for a,b in zip(head.lo,head.hi)))
                    axis = kit._unit(path[0])
                    size = int(p.pn[2:4])*.001
                    start = add(centre,scale(axis,size/2))
                    bit = gauge(q.key+" bit",[kit.rod(start,axis,.135,size*.6)])
                    check(bit,path,"driver")
                    drivers += 1
                built.append(q)
                if p.group=="latch":
                    latches.append(q)
    # Crossheads and bolts move as four pairs, each in its own slot.
    built = [q for q in built if q not in latches]
    for q in latches:
        check(q,[O,q.turn(scale(g.U,-.076))],"trial")
    assert (pieces,drivers,len(latches))==(74,48,8)
    assert max(reaches)<2.35,max(reaches)
    for family in limits.values():
        assert max(family)[0]<1.70,max(family)
    print(f"At {MAST_STOP} degrees, {pieces} pickups and {drivers} drivers, reach {max(reaches):.3f}."
          f" Max |x| in m: {[(k,round(max(v)[0],5)) for k,v in limits.items()]}.",
          flush=True)


def mast_floor(reserved):
    """Corner extrema bound each straight entry. Sweep the doors in mast axes."""
    import finger
    import shells as g
    level = elbow.pose(90)
    open_work(reserved)
    floor = []
    open_pages = {p.id for p in g.pages[41:52]}
    for q in parts(g.SUB):
        if q.piece.page in open_pages:
            continue
        for travel in q.piece.way:
            landed = q.moved(q.turn(travel))
            if q.piece.group!="upper":
                landed = landed.moved(level)
            vertices = finger.corners(landed)
            assert max(abs(x) for x,_,_ in vertices)<1.70,q.key
            floor.append((4.50+min(pt[2] for pt in vertices),q.key))
    margin, part = min(floor)
    assert margin>.08,(margin,part)
    # The arm itself mirrors. The narrow side of the mast allows 1.70 m.
    # Hold the doors on side slings with all the latch tongues withdrawn.
    points = []
    for a in range(MAST_STOP+1):
        T = kit.turned((-g.HINGE,g.F,0),Z,a)
        slides = [q.moved(scale(g.U,-.076)).moved(T) for q in g.parts(["latch"])]
        sides = g.door(1,a) + g.door(-1,a) + slides
        clash(sides,reserved,"leaf at mast")
        points.extend(v for q in sides for v in finger.corners(q.moved(level)))
    span, depth, height = [(min(x),max(x)) for x in zip(*points)]
    assert max(map(abs,span)) < 1.70 and min(height)+4.50>.22
    # The operator (body radius .26) works from the elbow end on either side.
    assert min(depth)-.60 > .26+.10
    reach = []
    for a in (0,MAST_STOP):
        for side in (-1,1):
            T = kit.turned((side*g.HINGE,g.F,0),Z,-side*a)
            grip = put(level,put(T,(side*(1.075 if side==1 else .925),.46,-4.4)))
            reach.append(math.dist(grip,(side*1.40,.60,1.63-4.50)))
    assert max(reach)<2.35
    print(f"Lowest shell approach at mast: {margin*1000:.1f} mm at {part}."
          f" Leaf sweep e {min(span):.3f} to {max(span):.3f}, reach {max(reach):.3f}.",
          flush=True)


def shoulder(fixed, upper, lower):
    """Keep the shoulder fixed. The roll ring carries the elbow and everything below."""
    import pauldron
    import bone
    import ring
    head = parts(bone.SUB)+parts(ring.SUB)
    payload = [q for q in fixed if q.piece.page not in pauldron.LATE]
    # The arm is straight for this trip. Check the new plates under the load.
    down = [q for q in upper+lower if q.hi[2]>-2.02]
    for i in range(103):
        clash(payload,down,"lower shoulder",add((.30,0,0),pauldron.v(0,0,.02*i)))
    for i in range(30):
        clash(payload,down,"seat shoulder",(.01*i,0,0))
    rotations = {}
    for angle in (-20,-10,0,10,20,30,42,50,60):
        T = kit.turned(O,Z,-angle)
        local = rotations[angle] = [q.moved(T) for q in fixed+head]
        clash(upper,local,f"rolled upper at {angle}")
    poses = 0
    for bend in range(0,141,5):
        mobile = elbow.moving(bend) + ram.moving(bend)
        stationary = upper + mobile + (mast_heads() if bend<=100 else [])
        clash(upper,mobile,f"upper at {bend}")
        arm = [q.moved(elbow.pose(bend)) for q in lower]
        clash(arm,stationary,f"guard at {bend}")
        # Every part of the pauldron is above t 1.94. Skip lower solids
        # beneath this plane while testing motion relative to the shoulder.
        high = [q for q in arm if q.hi[2]>-1.95]
        for angle,local in rotations.items():
            if bend>125 and angle<0:
                continue
            clash(high,local,f"arm roll {angle}, bend {bend}")
            poses += 1
    print(f"133 shoulder arrival stations and {poses} combinations of bend and roll.",flush=True)


def highest(c,s):
    """Max of c cos(a) + s sin(a) for a in ±45°."""
    return math.hypot(c,s) if c>=abs(s) else (c+abs(s))/math.sqrt(2)


def hand_limit(cuff):
    """Maximise the height of the actual design vertices over both ±45°
    bends. Twist doesn't affect z. Include the curled digits and opposition.
    """
    import palm
    import thumb
    import finger
    fingers = [finger.sub(abs(y)>.3,y) for y in finger.ROW]
    low = max(-q.lo[2] for q in cuff)

    def room(matter):
        def t(p):
            x,y,z = wrist.sub(p,wrist.B)
            return 5.60-highest(highest(z,-x),y)
        return min((t(p)-low,q.key) for q in matter for p in set(finger.corners(q)))

    samples = [room(parts(palm.SUB))]
    for j in range(7):
        f = j/6
        for sub in fingers:
            samples.append(room([q for _,q in finger.body(sub,scale((66,84,84),f))]))
        for angles in (thumb.FIST,thumb.OPPOSE):
            samples.append(room([q for _,q in thumb.body(scale(angles,f))]))
    gap,key = min(samples)
    assert gap>0, (gap,key)
    print(f"Hand through ±45° with cuff at t {low:.3f}: nearest {key}, {gap*1000:.1f} mm.",flush=True)


def boot_room(rom, moving):
    """Check the space for a rolling sleeve, before choosing its folds.

    Below the raised cuff a cylindrical sleeve rounds over a spherical
    end centred at the wrist ball. Its return onto the flange is parallel
    to the palm. In the plane of the clamp lip the end must lie outside
    both lower sockets, yet stay on the arm side of the palm plate.
    """
    import finger
    twist, flex, side = rom
    R = kit._mm(wrist.spin(twist),wrist.bend(flex,side))
    normal = kit._mv(R,Z)
    # Signed distance from the nearest point of the circular bead to
    # the plane of the boot's foot below the ball, measured along the tilted hand.
    gap = .738*normal[2]-.57*math.hypot(*normal[:2])+wrist.SEATED
    assert gap>.015, (rom,gap)
    outer = 0
    for q in moving:
        if not hasattr(q,"piece") or q.piece.page=="boot":
            continue
        for p in set(finger.corners(q)):
            v = wrist.sub(p,wrist.B)
            r = math.hypot(v[0],v[1],min(0,v[2]))
            outer = max(outer,r)
            key = kit._dot(v,normal)
            # The palm flange and its screws sit in the central opening.
            if key<wrist.WALL-wrist.SEATED:
                assert math.dist(v,scale(normal,key))<.426, (rom,q.key,p)
    assert outer < .567, (rom,outer)
    return gap,.57-outer


def sleeve(extended):
    """Reach from the groove to the open flange on the longest meridian.
    The lip turns freely, independent of the angle of the upper pivot.
    """
    gaiter, = [q for q in extended if q.key=="AR-747"]
    boot, = [q for q in parts(wrist.SUB) if q.key=="AR-480"]
    exposed = parts(wrist.SUB) + wram.moving(0,0,0)
    # The bonded lip goes on over the boot's folds. Its narrowest edge, radius 424, has to pass the widest of them.
    narrow = min(math.hypot(x,y) for s in gaiter.piece.add for face in s.faces
                 for x,y,_ in (face[1] if face[0]=="soft" else face))
    stretch = boot.hi[0]/narrow-1
    assert stretch < .11, f"AR-747's lip has to stretch {stretch:.1%} to pass the folds of AR-480"
    exposed.remove(boot)
    for j in range(26):
        clash([gaiter],exposed,"gaiter before palm",(0,0,-.02*j))
    import shells
    # The orthogonal meridian runs in order from the captive bead through
    # the sleeve, twelve folds and the return to the bonded boot lip.
    # Require each web to touch its neighbours and only its neighbours.
    lengths = []
    for j in range(30):
        d = .02*j
        shapes = gaiter.piece.add if j==0 else shells.gaiter(d)
        assert len(shapes) == 28+bool(j)
        section = []
        for i,g in enumerate(shapes):
            radii = [math.hypot(x,y) for face in g.faces
                     for x,y,_ in (face[1] if face[0]=="soft" else face)]
            r0,r1 = min(radii),max(radii)
            z0,z1 = g.lo[2],g.hi[2]
            touches = []
            for k,(a,b,c,h) in enumerate(section):
                if min(r1,b)-max(r0,a)>1e-6 and min(z1,h)-max(z0,c)>=-1e-8:
                    touches.append(k)
            assert touches==([i-1] if i else []),(d,i,touches)
            section.append((r0,r1,z0,z1))
        flats = section[-27:-3:2]
        assert len(flats)==12
        lengths.append(d+sum(r-l for l,r,_,_ in flats))
        assert abs(lengths[-1]-1.368)<1e-7
        # The two halves capture the rim with a millimetre of radial play.
        bead = shapes[0]
        seats = [q.moved((0,0,d)) for q in extended if q.key=="AR-746"]
        for a in range(15,360,30):
            probe = lambda r,t: wrist.radial(r,a,t-d)
            mid = probe(.586,5.436)
            assert bead.depth(mid)>0 and max(q.depth(mid) for q in seats)<0
            for t in (5.429,5.444):
                assert max(q.depth(probe(.586,t)) for q in seats)>0
        if j:
            roll = gauge("paying out",[shapes[0],shapes[1]])
            clash([roll],seats+exposed,"gaiter retraction")
    # Conical bond, checked to 0.1 mm on both sides of the contact.
    for i in range(1,10):
        r,t = .430-.0006*i,5.50+.00225*i
        for tol in (-.0001,.0001):
            p = (r+tol,0,-t)
            assert boot.depth(p)*tol < 0 and gaiter.depth(p)*tol > 0
    assert boot.depth((.429,0,-5.769))>0
    tilt = math.acos(math.cos(math.radians(45))**2)
    radius, seat = wrist.SLEEVE,wrist.SEATED
    arc = radius*(tilt+math.asin(seat/radius))
    face = math.sqrt(radius**2-seat**2)-.430
    need = .738+arc+face
    # Ignore the length in the turns and the small radial annulus at the lip.
    available = min(lengths)+wrist.FLAT
    assert available > need
    print(f"Boot and sleeve: {need:.3f} m long-side allowance, {available:.3f} m in flats.",flush=True)


def transport(extended):
    """A4 tie pin, holder and taut cable gauges. Keys and sockets stay with the rig."""
    for sign, distance, lead, stroke in ((1,.95,1.13,.45),(-1,.80,1.05,.30)):
        axis = (0,sign,0)
        pin = gauge("tie pin",[
            kit.rod((0,sign*.56,-5.40),axis,distance-.48,.020),
            kit.rod((0,sign*(distance+.08),-5.40),axis,.020,.05)])
        centre = (0,sign*.595,-5.40)
        seat, = [q for q in extended if q.key=="AR-746" and q.depth(add(centre,(.023,0,0)))>0]
        for d in (X,Z):
            assert seat.depth(add(centre,scale(d,.0201)))<0
            assert seat.depth(add(centre,scale(d,.0202)))>0
        for j in range(31):
            clash([pin],extended,"tie pin",scale(axis,j*stroke/30))
        assert .56+stroke>distance+.03
        holder = gauge("holder",[kit.prism([
            (x-.06,-t) for x,t in ((-.24,6.86),(0,5.36))] +
            [(x+.06,-t) for x,t in ((0,5.36),(-.24,6.86))],
            "y",sign*distance-.03,sign*distance+.03)])
        cable = gauge("stay",[kit.rod((-.24,sign*lead,-6.76),Z,6.2,.02)])
        clash([holder,cable],extended,"tie and stay")
        # Pulling the sleeve with the bar pinned must catch both pin shanks.
        assert kit.meet(pin,seat,(0,0,-.025),350)
    print("Two transport sockets, both pin strokes, closed holders and stay lines.",flush=True)


def wrist_checks(extended, reduced, poses):
    import shells
    import palm
    # The centre lock is essential until all keys seat at the second stop.
    crown, = [q for q in parts(palm.SUB) if q.key=="AR-621"]
    tilted = crown.moved(wrist.frame(wrist.bend(0,45)))
    assert any(kit.meet(tilted,p,O,120) for p in extended if p.key=="AR-746")
    static = parts(tray.SUB)+parts(cooler.SUB)+service.fitted(tray,wram)
    neutral = parts(wrist.SUB) + wram.moving(0,0,0)
    cuts = [round(service.length(service.hose_route(tray,wram,i,(0,0,0),-52 if i<2 else 322)),3)
            for i in range(4)]
    for path in service.lines(tray,wram,(0,0,0),cuts):
        neutral += [kit._Wall(s,"AR-526") for s in kit.pipe(path,.008,m=8)]
    clash(extended,static+neutral,"parked cuff")
    moving_groups = {"first","second","skirt","springs","pins"}
    for i in range(1,30):
        movers = [q for q in shells.forearm(.02*i) if q.piece.group in moving_groups]
        clash(movers,static+neutral,"retraction")
    gaps = []
    for pose in poses:
        moving = list(wrist.moving(*pose))+wram.moving(*pose)
        clash(moving,reduced,f"retracted cuff at {pose}")
        gaps.append(boot_room(pose,moving))
        for path in service.lines(tray,wram,pose,cuts):
            hoses = [kit._Wall(s,"AR-526") for s in kit.pipe(path,.008,m=8)]
            clash(hoses,reduced,"rolling hose")
    print(f"30 withdrawal stages, {len(poses)} wrist poses, four oil paths."
          f" Min boot plane and outer gaps in mm: {[round(min(g)*1000,2) for g in zip(*gaps)]}.",flush=True)


def check():
    import shells
    import pauldron
    upper = shells.upper()
    guard = shells.parts(["guard"])
    extended = shells.forearm(0)
    reduced = shells.forearm(.580)
    static = parts(tray.SUB) + parts(cooler.SUB) + service.fitted(tray,wram)
    neutral = parts(wrist.SUB) + wram.moving(0,0,0)
    approach(upper,guard,static+neutral)
    hand_limit(reduced)
    sleeve(extended)
    transport(extended)
    # Check the running state with the telescoping pieces nested as well.
    nested = [q for q in reduced if q.piece.group in
              {"skirt","first","second","pins","springs"}]
    shoulder(parts(pauldron.SUB),upper,extended+nested+static)
    elbow_checks(range(0,141,5),upper,reduced+static+[service.PAD])
    poses = [(t,f,s) for t in range(-45,46,15) for f in (-45,0,45) for s in (-45,0,45)]
    wrist_checks(extended,reduced,poses)
    if fit.seen:
        raise SystemExit("Armour check failed")
    service.stock([(pauldron.SUB,1),(shells.SUB,1)])
    print("All armour checks passed.")


if __name__=="__main__":
    kit._turn()
    check()
