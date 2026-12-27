#!/usr/bin/env python3
"""A7. Socket stand to A6 on a shared low truck. World X, height, Z in metres.
Run with python3 -B design/game/rig-redesign/mast_rack.py .
"""
import math
from itertools import pairwise

import mast_retention as A6
from mast_retention import F, S, bounds, corners, gap, moved, span, world

P, Z = F.P, F.Z
HOIST = F.HALL['floor_hoist']
# S from workshop-upper-body/plan.py. Fold the bench away during the transfer.
STAND = (-2.075,.125,4.25,7.05)
DOCK = (.145,2.38,6.15,7.79)
TRUCK = (-.83,.83,0,2.,-.60,.60)  # includes footboard, rider and parked mast
HOME = (7.43,0,11.73)
WAIT = (3.25,0,6.43)
INDEX = (3.25,0,7.135)
LOW = 1.45                         # rack peg height
BASE = 7.22                         # shaft root
THROW = .427
LOAD = 8.02                         # back face of half at far end of draw
BAYS = (.72,1.75)
# Cassette relative to X and Z at peg root. A frame foot, a back post and
# shoes under the rim. Nothing above the work or in front of the peg nose.
CASSETTE = (-.413,.377,.225,1.66,-.09,.445)
D = A6.D
ZONE = 'module'


def footprint(b):
    return (*b[:2],*b[4:])


def limits(rect, height=3):
    return (*rect[:2],0,height,*rect[2:])


def sweep(box, a, b):
    assert sum(abs(u-v)>1e-9 for u,v in zip(a,b))<=1
    return span(box,a,b)


def check(moves, scenery, clearance=.004):
    # Reject contact, even at a stop. Swept extents include both endpoints.
    d = min((gap(a,b),action,name) for action,a in moves for name,b in scenery)
    assert d[0]>=clearance-1.e-8, d
    return d


def sites():
    lay,hip = P.layout()
    original = Z.units

    def proposed(lay,hip):
        u = P.units(lay,hip,P.EAST,real=original)
        for name,rect,h in (('S',STAND,2.4),('rack',DOCK,1.66),
                            ('truck',footprint(moved(TRUCK,HOME)),2)):
            u[name] = Z.Unit(name,ZONE)
            u[name].add(rect,h)
        return u

    before = Z.violations(lay,hip)
    try:
        Z.units = proposed
        extra = Z.violations(lay,hip).keys()-before.keys()
        assert not extra, extra
    finally:
        Z.units = original
    u = proposed(lay,hip)
    fixed = [(name,limits(q)) for name,unit in u.items() if name!='truck' for q in unit.rects]
    for name in ('S','rack'):
        for k,b in fixed:
            if k!=name:
                assert not Z.overlap(u[name].rects[0],footprint(b)),(name,k)
    print('Parking fits, no new zone violations')
    return fixed


def delivery(fixed):
    # The low crane decks use the cassette lanes before shoulder work.
    # Check the actual deck widths at the pickup stops. The first trip
    # to S is made after the pelvis leaves the heavy rig.
    crane = F.LAY['crane']
    lead = moved(TRUCK, HOME)
    early = [('stand',limits(STAND,2.4)),('truck',lead)]
    aisle = limits(DOCK,1.66)
    clashes = set()
    for k in ('socket_l','socket_r','hip_bearing','hip_yaw','hip_lean'):
        task = crane['tasks'][k]
        route = crane['ride']['routes'][k]
        points = list(task['magnetic_points'].values())
        top = max(p[1] for p in points)
        center = [sum(p[i] for p in points)/len(points) for i in (0,1,2)]
        center[1] = top + task['rig_clearance'] + route['deck_y']
        assert task['source_pose']['rotation_degrees']==[0,0,0]
        dx,_,dz = route['side']
        offset = tuple(u+v*route['offset'] for u,v in zip(center,route['side']))
        deck = bounds((x*dx-z*dz,y,x*dz+z*dx)
                      for x,y,z in corners((-.76,.76,-.03,1.12,-.76,.76)))
        start = moved(moved(deck,offset),task['source_pose']['position'])
        check([(k,start)],early)
        if gap(start,aisle)<0:
            clashes.add(k)
    assert {'socket_l','hip_bearing'}<=clashes
    print('Stow on truck until clear of', sorted(clashes))
    path = [HOME,(HOME[0],0,10.60),(INDEX[0],0,10.60),INDEX,WAIT]
    print('Both empty cassettes aboard', check([
        (str(i),sweep(TRUCK,a,b)) for i,(a,b) in enumerate(pairwise(path))],fixed))
    # Empty cassettes move west in order. The support rail rises only
    # under the selected cassette, with the other still latched.
    a = moved(CASSETTE,(-.395,0,.085))
    b = moved(CASSETTE,( .405,0,.085))
    assert gap(a,b)>.009
    for q in (a,b):
        assert all(lo<=v<=hi for v,lo,hi in zip(q[::2],TRUCK[::2],TRUCK[1::2]))
        assert all(lo<=v<=hi for v,lo,hi in zip(q[1::2],TRUCK[::2],TRUCK[1::2]))
    for i,off in enumerate((-.395,.405)):
        bridge = sweep(CASSETTE,(INDEX[0]+off,0,BASE),(BAYS[i],0,BASE))
        check([('empty',bridge)],[(k,b) for k,b in fixed if k!='rack'])
        if i:
            assert gap(bridge,moved(CASSETTE,(BAYS[0],0,6.44)))>.1


def hoist_at(axle, angle, hook=.4):
    """Actual authored collision cells and the pusher. Axle half a metre
    forward of base. Positive angle turns from -Z towards +X.
    """
    c,s = math.cos(math.radians(angle)),math.sin(math.radians(angle))
    for part,boxes in HOIST['solids'].items():
        rise = {'mast':(hook-.4)*.5,'carriage':hook,'base':0}[part]
        for box in boxes:
            yield part,bounds((axle[0]+x*c-(z+.50)*s,y+rise,axle[1]+x*s+(z+.50)*c)
                              for x,y,z in corners(box))
    x,z = axle[0]-1.61*s,axle[1]+1.61*c
    yield 'pusher',(x-.26,x+.26,0,1.85,z-.26,z+.26)


def hoist_route(hand,fixed):
    x,z,yaw = HOIST['home']
    assert yaw==90 and HOIST['reach']==1.55
    ax = stand_x(hand)
    start = -2.82
    bend = start+1.85*math.tan(math.radians(15))
    path = [(x-.50,z,-90),(start,z,-90),(start,z,0),(start,12.45,0),
            (start,12.45,15),(bend,10.60,15),(bend,10.60,90),
            (ax,10.60,90),(ax,10.60,0)]
    # Final straight line down to the service stop. The hoist arm passes
    # inside S only after the hook rises. Rack slide parked on the right.
    moves = []
    for i,((x,z,a),(u,v,b)) in enumerate(pairwise(path)):
        if a==b:
            ang = math.radians(a)
            assert abs((u-x)*math.cos(ang)+(v-z)*math.sin(ang))<1.e-8
            n = 30 if a==15 else 1
            for step in range(n):
                for name,box in hoist_at((x,z),a):
                    delta = ((u-x)/n,0,(v-z)/n)
                    moves.append((str(i)+' '+name,span(box,tuple(step*q for q in delta),
                                                        tuple((step+1)*q for q in delta))))
        else:
            assert (x,z)==(u,v)
            for ang in range(min(a,b),max(a,b)+1):
                # Furthest point travels at most 1.90*sin(.5 deg) < 17 mm
                # from an integer-degree station.
                for name,box in hoist_at((x,z),ang):
                    moves.append((str(i)+' '+name,F.pad(box,.017)))
    chest = ('chest at lift',(-10.4,-4.40,0,6,8.0,12.8))
    print('Empty hoist',hand,check(moves,[*fixed,chest,('truck',moved(TRUCK,WAIT))]))


def stand_x(hand):
    return -.975-hand*(S.PEG[0]-S.AXIS[0])


def drive(hand,fixed):
    x = F.receiver(hand)[0]
    goals = [WAIT,INDEX,(WAIT[0],0,10.6),(9.81,0,10.6),(9.81,0,20.12),
             (x,0,20.12),(x,0,21.63)]
    moves = [(str(n),sweep(TRUCK,a,b)) for n,(a,b) in enumerate(pairwise(goals))]
    print('Truck',hand,check(moves,fixed))
    return goals[-1]


def at_peg(e,f,t):
    """Stand faces +Z. Socket core mirrors, alike pieces do not, so both
    actual halves here face as A6 wants. t from the peg's mounting face.
    """
    a,b = e-S.c20, f-S.s20
    dx,dy = (a*S.M[1][i]+b*S.M[2][i] for i in (0,2))
    return -dx,dy,t


def half(back):
    return bounds(at_peg(e,f,t) for e,f,t in
                  corners((-.48,.48,-.015,.48,back,back+.180)))


def transfer(hand,fixed):
    x = stand_x(hand)
    y = S.STAND_UP+S.PEG[1]-S.AXIS[1]
    assert abs(y-1)<1.e-8
    peers = [(k,b) for k,b in fixed if k!='S']
    # Fold the stand bench. No S hardware in the front throat other than
    # the socket on it. The source proof in sockets.rack_pickup covers the
    # original peg, both actual seven-piece halves and the two sling legs.
    front = 5.75+.742
    assert BASE+CASSETTE[4]>STAND[3] and STAND[3]>front
    deck = [('truck',moved(TRUCK,WAIT))]
    tip = BASE+THROW
    assert LOAD-tip>.3
    load = half(0)
    assert y+load[2]>.05 and LOW+load[2]>.48
    # Hook over the peg-hole line (the nominal centre of gravity). Sling in
    # the offset M24 bore. Trim guide holds the forging against rotation.
    sx,sy,_ = at_peg(D,D,0)
    assert abs(sx)<.11 and sy+.4>.24
    assert load[3]<sy+.4
    draws = []
    for k in (1,0):
        start = 5.75+.352+k*.190
        first = start+.09
        away = LOAD+.09
        target_back = .037+.190*(1-k)
        final = BASE+target_back+.09
        # Hook rises with half, never while on either peg. Wheel locks in
        # the two end bays. The guides are on the stand and cassette.
        def position(z,h):
            assert HOIST['hook'][0]<=h+.4<=HOIST['hook'][1]
            return dict((f'{n} {k}',b) for n,(k,b) in enumerate(
                hoist_at((x,z+1.05),0,h+.40)))

        def push(a,u,b,v):
            old = position(a,u)
            for label,box in position(b,v).items():
                vol = A6.join(old[label],box)
                if 'carriage' not in label:
                    assert gap(vol,limits(STAND))>.03,(label,vol)
                draws.append((label,vol))
            draws.append(('load',sweep(load,(x,u,a-.09),(x,v,b-.09))))

        # Come in empty after the previous shuttle has cleared.
        rest = dict((f'{n} {name}',b) for n,(name,b) in enumerate(
            hoist_at((x,10.60),0)))
        high = position(10.60-1.05,y)
        for name,box in position(first,y).items():
            draws.append(('pump '+name,A6.join(rest[name],high[name])))
            draws.append(('reach '+name,A6.join(high[name],box)))
        push(first,y,away,y)
        push(away,y,away,LOW)
        # A cassette can translate across only with 300+ mm to the
        # retracted load. The other cassette is in the forward row.
        cross = sweep(CASSETTE,(BAYS[1-k],0,BASE),(x,0,BASE))
        assert gap(cross,moved(load,(x,LOW,LOAD)))>.30

        push(away,LOW,final,LOW)
        # Both sling strands pass out over the respective face. No part of
        # the bridle above their ends crosses the other half or the back.
        assert LOW+sy+.4>CASSETTE[3]
        assert target_back-.005>.03 and target_back+.185<THROW
        if k==0:
            assert target_back-.009-(.037+.180)>=.001-1.e-8
        # Lift the empty hook well above the cassette before retracting it.
        down = position(final,LOW)
        up = position(final,LOW+.26)
        for label,box in up.items():
            draws.append(('free '+label,A6.join(box,down[label])))
            if 'carriage' in label:
                assert gap(box,cross)>.02
        # Returning empty hook stays high until slide returns to the dock.
        for label,box in position(away,LOW+.26).items():
            draws.append(('back '+label,A6.join(box,up[label])))
    # Before bridge installation. Compare carriage sweep with the actual
    # socket piece extents, leaving the two gripped halves to the sling
    # and peg tests in sockets.py. Mirror only the stand coordinates.
    sub = S.SUB if hand==1 else S.kit.other(S.SUB)
    pages = [g.id for g in sub.pages]
    def stand_bounds(q):
        ext = tuple(v for pair in zip(q.lo,q.hi) for v in pair)
        return bounds((-.975-hand*(u-S.AXIS[0]),1.10+w-S.AXIS[1],5.75+v)
                      for u,v,w in corners(ext))
    socket = [(q.key,stand_bounds(q)) for p in sub.pieces if
              pages.index(p.page)<=pages.index('hang') and p.pn not in S.RACK
              for q in p.placed]
    print('Carriage',hand,check([(n,b) for n,b in draws if 'carriage' in n],socket))
    print('Stand',hand,check(draws,peers+deck))
    clear = [(k,b) for k,b in fixed if k!='rack']
    shuttles = []
    for i,a in enumerate(BAYS):
        assert DOCK[0]<a+CASSETTE[0] and a+CASSETTE[1]<DOCK[1]
        row = (a,0,6.44)
        next_to = (BAYS[1-i],0,6.44)
        reset = sweep(CASSETTE,row,(a,0,BASE))
        assert gap(reset,moved(CASSETTE,next_to))>.1
        shuttles.append(('row',reset))
        # Other load remains in the forward row throughout. The truck is
        # interlocked at INDEX only for the eastbound handoff and its reverse.
        for target in (x,INDEX[0]):
            b = sweep(CASSETTE,(a,0,BASE),(target,0,BASE))
            assert gap(b,moved(CASSETTE,next_to))>.1
            shuttles.append(('bridge',b))
    print('Shuttle',hand,check(shuttles,clear))
    docked = moved(CASSETTE,(INDEX[0],0,BASE))
    bed = moved(TRUCK,INDEX)
    assert all(i<=j<=k for i,j,k in zip(bed[::2],docked[::2],bed[1::2]))
    assert all(i<=j<=k for i,j,k in zip(bed[::2],docked[1::2],bed[1::2]))


def climb(hand,stop):
    """Loaded cassette on the carriage. A6's lifted corridor and track.
    The stack is on the side away from the arm. Saddle shoes telescope
    down flush with the cassette foot before each carrier draws away.
    """
    at = F.receiver(hand)
    h = at[1]+1.32
    z = at[2]-4.60+.315
    assert abs(stop[2]+BASE-INDEX[2]-z)<1.e-8
    rack = (stop[0],h-LOW,z)
    high = moved(CASSETTE,rack)
    shaft = (stop[0]-.02, stop[0]+.02,h-.02,h+.02,z,z+THROW)
    post = moved((-.39,.39,0,h+.16,-.55,-.19),(stop[0],0,z))
    foot = moved((-.413,.377,.225,.38,-.09,.445),rack)
    back = moved((-.20,.20,.225,1.66,-.09,0),rack)
    volume = A6.join(high,post,moved(TRUCK,stop))
    assert volume[2]==0 and volume[3]<17.5 and volume[4]>=21 and volume[5]<=22.23
    scene = [(n,b) for n,b in F.open_hall()]
    check([('lift',volume)],scene)
    for sign in (-1,1):
        base = .462 if sign<0 else .272
        # Transform the actual fore and aft faces into A6. A wrong hand,
        # wrong clock or extra yaw must fail even if the boxes still fit.
        for e,f,t in corners((-.48,.48,-.015,.48,.08,.26)):
            target = tuple(a+b for a,b in zip(at,world(hand,A6.peg(hand)(e,f,base+t))))
            actual = tuple(a+b for a,b in zip((stop[0],h,z),at_peg(e,f,base+t-.315)))
            assert math.dist(target,actual)<1.e-8
        other = moved(half(.037), (stop[0],h,z))
        guards = [('post',post),('back',back),('foot',foot)]
        if sign<0:
            guards.append(('inner half',other))
        moves = []
        for stage,label,b in A6.transport(hand,sign):
            vol = moved(bounds(world(hand,p) for p in corners(b)),at)
            if stage=='pull' and label=='half':
                # Avoid expanding the 15 degree local box twice. Both
                # end faces remain parallel to the peg during this stroke.
                vol = moved(half(base+.08-.315),(stop[0],h,z))
                vol = (*vol[:5],at[2]-3.0)
            else:
                assert gap(vol,shaft)>.002,(stage,label)
            moves.append((stage+' '+label,vol))
        print('Carrier',hand,sign,check(moves,guards))
    # Truck must be waiting LOW before the player boards the crane. Verify
    # the actual A5 terminal flight sweeps over the stationary truck.
    F.hall([('truck',moved(TRUCK,stop))],hand)
    # A6 also verifies chest, arm and yoke against these same corridors.
    A6.rack(hand)


def access(hand, fixed, stop):
    # Body and control anchors, coarse walk back to the crane teleporter.
    # Side step on the truck, approach from +X. Deck pillar is behind the
    # cassettes, centred. The empty pair use the same support as one full.
    rider = (.565,.10,-.32)
    body = (-.26,.26,0,1.85,-.26,.26)
    rail = (.565,1.17,.015)
    assert math.dist((rider[0],rider[1]+1.63,rider[2]),rail)<.8
    assert gap(moved(body,rider),(-.2,.2,.1,2,-.59,-.105))>.10
    assert gap(moved(body,rider),(-.83,.83,.225,1.66,-.005,.53))>.05
    # At rest use the side step. At the narrow index remain aboard. The
    # side latch only opens in a clear bay. The aisle end of the walk
    # takes the player to the exposed east side of the teleporter.
    destinations = [(6.95,10.60),(4.50,6.11)]
    walks = []
    for base,(x,z) in zip((HOME,WAIT),destinations):
        stand = (base[0]+1.13,0,base[2]-.32)
        turn = (stand[0],0,z)
        for a,b in ((stand,turn),(turn,(x,0,z))):
            walks.append(('board',sweep(body,a,b)))
    # Step off behind the braked truck, cross the work strip before the
    # wheels and restore the clear front aisle on return.
    step = (stop[0]+1.13,0,stop[2]-.32)
    path = [step,(step[0],0,20.42),(8.45,0,20.42),(8.45,0,23.60)]
    for a,b in pairwise(path):
        walks.append(('walk',sweep(body,a,b)))
    # Side of S. Push bar, pump and lowering valve keep their live poses.
    # The two jogs are one mechanical selector on the stand at the west
    # side. Reach R-40 at either groove without climbing on S.
    x = stand_x(hand)
    foot = (-2.47,0,7.22)
    walks.append(('west',sweep(body,(-2.47,0,6.4),(-2.47,0,10.6))))
    eye = (foot[0],1.63,foot[2])
    faces = [(-2.04,1.13,6.88),(x,1.,5.75+.7336),(x,LOW,BASE+.4186)]
    assert max(math.dist(eye,q) for q in faces)<F.M.REACH
    for z in (5.75+.352+.09,LOAD+.09,BASE+.127):
        stand = (x,1.63,z+2.66)
        for dx,y,dz in ((0,1.03,.59),(.2,.72,.46),(-.21,1.02,.48)):
            assert math.dist(stand,(x+dx,y,z+1.55+dz))<1.2
    # One held dock button on the rider's platform powers the guided rise
    # and return. The jog lever takes over on the track.
    eye = (hand*F.FULL,F.M.DECK_H+1.63,0)
    assert math.dist(eye,(hand*2.56,F.M.DECK_H+1.08,-.48))<1.1
    print('Access',hand,check(walks,fixed))


def seats():
    # Lower rim on two tangent pads at 9 degrees either side of bottom.
    # The liner and key are inboard. Both supports collapse below the
    # entire loaded envelope before the carrier withdraws.
    centre = at_peg(0,0,0)
    for deg in (-9,9):
        a = math.radians(deg)
        dx,dy = .48*math.sin(a),-.48*math.cos(a)
        e,f = (-dx*q[0]+dy*q[2] for q in S.M[1:])
        assert 0<math.degrees(math.atan2(f,e))<180
        assert math.isclose(math.hypot(e,f),.48)
        assert CASSETTE[0] < centre[0]+dx < CASSETTE[1]
        assert .38 < LOW+centre[1]+dy < .66
    for z in (.037,.227):
        b = moved(half(z),(0,LOW,0))
        assert all(lo<=x<=hi for lo,hi,x in zip(CASSETTE[::2],CASSETTE[1::2],b[::2]))
        assert all(lo<=x<=hi for lo,hi,x in zip(CASSETTE[::2],CASSETTE[1::2],b[1::2]))
    pieces = [p for p in S.P if p.page in ('ringhalf','ringlip','ringkeys')
              and p.pn.split('@')[1].startswith('0')]
    assert len(pieces)==7
    mass = sum(S.kit.kg(p) for p in pieces)
    assert mass+15<350, mass
    print('Seven-piece half %.1f kg, 15 kg bridle allowance'%mass)


def custody():
    # Use actual part keys. The drawing's @1 half is outer on CH-845 but
    # inner after transfer. Each new owner locks before the old one opens.
    names = S.RACK-{'R-40@peg'}
    packs = [frozenset(k for k in names if k.split('@')[1][0]==str(i)) for i in (0,1)]
    ring = frozenset({'R-40@peg'})
    assert len(packs[0])==len(packs[1])==7
    assert packs[0] | packs[1] | ring == S.RACK
    moves = [('clip','tray'),('outside','hook'),('hook','deep'),
             ('inside','hook'),('hook','shallow'),('tray','rack clip'),
             ('rack clip','tray'),('shallow','rear'),('deep','front')]
    # A retaining ring traps both halves on a peg. A clamp on each saddle
    # remains locked even while the ring is in the tray.
    def trace(sequence):
        held = {'clip':ring,'outside':packs[1],'inside':packs[0]}
        for src,dst in sequence:
            if src not in held or dst in held:
                return False
            if src=='outside' and 'clip' in held:
                return False
            if src=='inside' and held.get('deep')!=packs[1]:
                return False
            if src=='tray' and not {'deep','shallow'}<=held.keys():
                return False
            if src=='shallow' and 'rack clip' in held:
                return False
            if src=='deep' and held.get('rear')!=packs[0]:
                return False
            held[dst] = held.pop(src)
            assert len(set().union(*held.values()))==sum(map(len,held.values()))==15
        return held=={'rear':packs[0],'front':packs[1],'tray':ring}

    assert trace(moves)
    assert not trace([moves[1],moves[0],*moves[2:]])
    assert not trace([*moves[:6],moves[7],moves[6],moves[8]])
    assert not trace([*moves[:7],moves[8],moves[7]])
    assert all(not trace(moves[:i]+moves[i+1:]) for i in range(len(moves)))
    print('Both seven-piece halves and R-40 retained through nine transfers')


def main():
    fixed = sites()
    delivery(fixed)
    seats()
    custody()
    for hand in (-1,1):
        hoist_route(hand,fixed)
        transfer(hand,fixed)
        stop = drive(hand,fixed)
        access(hand,fixed,stop)
        climb(hand,stop)
    print('A7 PASS')


if __name__=='__main__':
    main()
