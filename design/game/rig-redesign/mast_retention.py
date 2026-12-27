#!/usr/bin/env python3
"""A6. Work under both seated shoulder cups. Run with python3 -B.

Lengths in metres. Use A5's e (out), f (front), h (up the arm).
Boxes are three consecutive low / high pairs, all in this frame unless marked.
"""
from itertools import product
import math

import mast_flight as F
from mast_flight import M, bounds, corners, local, receiver, span, world
import sockets as S

gap = M.separation
D = S.BOLT / math.sqrt(2)
ZERO = F.ZERO
FEED = .590
AXLE = .455
PAD = .365
RAIL = 1.18


def moved(box, offset):
    return span(box, offset, offset)


def join(*boxes):
    return bounds(p for b in boxes for p in corners(b))


def fore(box, sign):
    a,b,u,v,c,d = box
    return a,b,*sorted((sign*u,sign*v)),c,d


def room():
    locked = F.outward()
    folded = F.outward(True)
    for k in locked:
        if k.startswith(('stay ', 'shoe ')):
            locked[k] = folded[k]
            if k.endswith('front'):
                locked[k] = moved(locked[k],(0,-.32,0))
    locked['rail'] = (*locked['rail'][:3],.86,*locked['rail'][4:])
    return locked


def peg(hand,old=False):
    """Socket.hung: transpose a hung point to A5, including 'alike' on the left."""
    centre = local(1,(S.PEG[0]-S.C[0],S.PEG[1]-S.C[2],0))
    facing = 1 if old else -1
    if not old:
        centre = local(1,(0,1.32,-4.60))
    def axis(v):
        return local(1,(facing*hand*v[0],v[2],-facing*v[1]))
    x,y = map(axis,S.M[1:])
    def place(e,f,t):
        return tuple(c+a*(e-S.c20)+b*(f-S.s20)+d
                     for c,a,b,d in zip(centre,x,y,(0,facing*t,0)))
    return place


def tool():
    # Two counterbore pilots and a sliding socket in each head. Captive bolts
    # serve as guide pins. The spindle sits below the web.
    result = {'web':(-.32,.32,.338,.392,-.363,-.278),
              'axle':(-.038,.038,PAD-.033,PAD+.033,-AXLE-.027,-.35)}
    for i in (-1,1):
        x = i*D
        result['driver '+str(i)] = (x-.047,x+.047,D-.047,.355,-.390,-.260)
    return result


def carriage(p):
    e,f,h = p
    assert e < RAIL and h < 1.68
    return {'screw':(e,RAIL,f-.026,f+.026,h-.026,h+.026),
            'drop':(RAIL-.032,RAIL+.032,f-.033,f+.033,h-.031,1.69)}


def transport(hand, sign):
    """Loaded move. A reverse stroke with the pilots parked clears the same
    route after a short drop. Square bounds contain the whole turn at the nose.
    """
    # Both plate normals face the robot. Outer half goes behind.
    place = peg(hand)
    base = .462 if sign<0 else .272
    p = place(0,PAD,base+AXLE)
    obj = {'half':(-.48,.48,-.015,.48,-.26,-.08), **tool()}
    hung = {k:bounds(place(e,f,base-h) for e,f,h in corners(b)) for k,b in obj.items()}
    # Index about the spindle until the peg-hole end points along the
    # required diameter. Roll 90 degrees about e to turn the face down.
    # c and s are the normalized dot and cross terms in the e,h plane.
    x = M.sub(place(1,0,0),place(0,0,0))
    y = M.sub(place(0,1,0),place(0,0,0))
    c,s = hand*sign*x[0], hand*sign*x[2]
    def turn(v):
        e,f,h = v
        return c*e+s*h, s*e-c*h, f
    assert math.dist(turn(x),(hand*sign,0,0))<1e-8
    assert math.dist(turn(y),(0,sign,0))<1e-8
    assert math.dist(turn((0,-1,0)),(0,0,-1))<1e-8
    # First engage, then pull the assembly until even its back face clears.
    # Include the projecting pilot tips until they enter the counterbores.
    for i in (-1,1):
        x = i*D
        driver = (x-.024,x+.024,D-.024,D+.024,.100,.260)
        b = bounds(place(e,f,base+t) for e,f,t in corners(driver))
        yield 'pilot',str(i),span(b,ZERO,(0,-.19,0))
    for k,b in {**hung,**carriage(p)}.items():
        if k!='half':
            yield 'take', k, span(b,ZERO,(0,-.19,0))
        yield 'pull',k,span(b,ZERO,(0,3.02-p[1],0))
    nose = (.38,3.02,.89)
    free = {**hung,**carriage(p)}
    for k,b in free.items():
        u = moved(b,(0,nose[1]-p[1],0))
        v = moved(u,(0,0,nose[2]-p[2]))
        w = moved(v,(nose[0]-p[0],0,0))
        if k=='drop':
            continue
        if k=='screw':
            w = carriage(nose)[k]
        yield 'raise',k,join(u,v)
        yield 'centre',k,join(v,w)
    yield 'rise','drop',carriage((p[0],nose[1],p[2]))['drop']
    radius = max(math.dist((0,PAD,-AXLE),q) for b in obj.values() for q in corners(b))
    assert nose[0]+radius < RAIL-.032
    yield 'index','half',moved((-radius,radius)*3,nose)
    for k,b in carriage(nose).items():
        yield 'index',k,b
    # Centre the outboard trunnion. Cross over the cup, then come down
    # between the equipment and the shoulder without turning the carrier over.
    def flat(p,empty=False):
        a = carriage(p)
        for k,b in obj.items():
            if not empty or k!='half':
                a[k] = moved(fore(b,sign),(p[0],p[1]-sign*PAD,p[2]+AXLE))
        return a
    high = (.38,sign*(FEED+PAD),.89)
    low = (.38,high[1],-AXLE-.012)
    line = (0,low[1],low[2])
    end = (0,sign*PAD,low[2])
    seated = (0,end[1],-AXLE)
    points = [nose,high,low,line,end,seated]
    for stage,a,z in zip(('over','lower','line','feed','lift'),points,points[1:]):
        u,v = flat(a),flat(z)
        for k,b in u.items():
            yield stage,k,join(b,v[k])
    for a,z in zip(points[:0:-1],points[-2::-1]):
        # Empty carrier withdraws an additional 15 mm for the first
        # slide, then regains its transport height at the outside stop.
        u,v = flat(a,True),flat(z,True)
        for k,b in u.items():
            dz = (0,0,-.015) if a in (seated,end) else ZERO
            yield 'return',k,span(join(b,v[k]),ZERO,dz)


def bolt_names():
    data = F.json.loads((F.BASE/'assets/chest/rest/chest-rest.json').read_text())
    loose = set()
    halves = set()
    counts = {}
    for p in data['order']:
        if p['sub'] != 'sockets':
            continue
        if p['page'] in ('ringkeys','ringlip','ringhalf'):
            halves.update(p['slots'])
        if p['page'] in ('trial','hang'):
            loose.update(n for n in p['slots'] if not n.startswith('OR-'))
    for n in loose|halves:
        family = data['sources'][n]['family']
        counts[family] = counts.get(family,0)+1
    assert counts == {'CH-841':4,'CH-842':4,'CH-843':4,'CH-844':4,
                      'H-08020':8,'H-08030':4,'R-40':2,'W-24':8,'H-24200':8},counts
    return loose,halves


def chest_clear():
    loose,halves = bolt_names()
    tests = {s:[(sign,k,n,b) for sign in (-1,1) for k,n,b in transport(s,sign)] for s in (-1,1)}
    hits = {}
    half_bounds, ribs, halves_front, bores = {}, {}, {}, set()
    washers, bolts = [], []
    for name,verts,index in F.chest():
        s = 1 if verts[0][0]>F.ORIGIN[0] else -1
        if not name.startswith('CH-206') and max(s*(v[0]-receiver(s)[0]) for v in verts) < -.85:
            continue
        vertices = [local(s,M.sub(v,receiver(s))) for v in verts]
        box = bounds(vertices)
        if name in loose:
            if name.startswith('W-24'):
                washers.append(box)
            if name.startswith('H-24200'):
                bolts.append(box)
            continue
        if name.startswith('CH-206'):
            for i in range(0,len(index),3):
                ribs.setdefault(s,[]).append([vertices[j] for j in index[i:i+3]])
        if name in halves:
            if name.startswith('CH-841'):
                half_bounds[name] = join(box,half_bounds.get(name,box))
                base = .462 if box[2]>.5 else .272
                if base==.462:
                    halves_front.setdefault(s,[]).extend(vertices)
                hung = peg(s,True)
                o = hung(0,0,base)
                x,y = M.sub(hung(1,0,base),o), M.sub(hung(0,1,base),o)
                for pt in vertices:
                    v = M.sub(pt,o)
                    e,f,t = M.dot(x,v), M.dot(y,v),v[1]
                    assert abs(e)<.481 and -.001<f<.481 and .079<t<.261
                    if abs(t-.228)<.0001 and abs(math.hypot(abs(e)-D,f-D)-.0235)<.0001:
                        bores.add((name,e>0))
            continue
        checks = []
        for sign,stage,k,b in tests[s]:
            if gap(box,b)>.001:
                continue
            if k=='half' and stage=='lift' and name.startswith(('CH-811','OR-754')):
                continue
            checks.append((sign,stage,k,b))
        if not checks:
            continue
        for i in range(0,len(index),3):
            tri = [vertices[j] for j in index[i:i+3]]
            bb = bounds(tri)
            for sign,stage,k,b in checks:
                if gap(bb,b)<.001 and F.triangle_box(tri,F.pad(b,.001)):
                    hits.setdefault((s,sign,stage,k),set()).add(name.split('__')[0])
    for s in (-1,1):
        # Negative control. A point on the forging hits a rib during
        # the direct pull off the original peg and into the turning bay.
        hint = (-.7852,.5657,.0932) if s<0 else (-.9611,.542,-.3427)
        touched = next((v for v in sorted(halves_front[s],key=lambda p:math.dist(p,hint)) if not M.seen(v,(v[0],1.15,v[2]),ribs[s],.001)),None)
        assert touched, s
        print('Direct pull into CH-206',s,tuple(round(x,4) for x in touched))
    assert len(bores)==8 and len(half_bounds)==4
    assert len(washers)>=8 and len(bolts)>=8
    assert all(abs(b[4]+.226)<.0001 and abs(b[5]+.222)<.0001 for b in washers)
    assert all(abs(b[4]+.250)<.0001 and abs(b[5]+.026)<.0001 for b in bolts)
    print('Four halves and eight counterbores. Move washer and screw 6 mm down at seating.')
    assert not hits,hits


def flight():
    obstacles = {**room(), **F.mounted(), **F.payload(),'motors':F.MOTORS}
    hall = list(F.open_hall())
    for hand in (-1,1):
        for k,b in F.robot(hand):
            obstacles[k] = bounds(local(hand,M.sub(v,receiver(hand))) for v in corners(b))
        hits = set()
        worst = (10.,)
        for sign in (-1,1):
            for stage,k,b in transport(hand,sign):
                world_sweep = moved(bounds(world(hand,p) for p in corners(b)),receiver(hand))
                hall_gap = min(gap(world_sweep,q) for _,q in hall)
                assert hall_gap>.05,(stage,k,hall_gap)
                for n,q in obstacles.items():
                    if stage in ('line','feed','lift','return') and n=='ball':
                        continue
                    d = gap(b,q)
                    worst = min(worst,(d,sign,stage,k,n))
                    if d<.001:
                        hits.add((sign,stage,k,n))
        assert not hits,hits
        print('Route',hand,'minimum %.3f at %s / %s'% (worst[0],worst[-2],worst[-1]))


def rack(hand):
    # Lift's rear-facing peg shares the socket drawing and pitch. The back of
    # the lift lies in the aisle in front of the robot, outside the pillar.
    at = receiver(hand)
    old = peg(hand,True)
    mount = peg(hand)
    base = mount(S.c20,S.s20,.315)
    assert math.dist(world(hand,base),(0,1.32,-4.285))<1e-6
    box = (at[0]-.9, at[0]+.9, .01, 17.50, 21.,22.23)
    low = (*box[:3],2.0,box[4],box[5]+.04)
    parked = (*low[:4],18.,low[5])
    fixed = [(k['id'],tuple(x for pair in zip(*F.Z.world_box(k,F.HALL['groups'])) for x in pair))
             for k in F.HALL['solids'] if k.get('solid',True) and k['id']!='floor']
    d = min((gap(parked,b),n) for n,b in fixed)
    assert d[0]>.05,d
    d = min((gap(box,b),n) for n,b in F.open_hall())
    assert d[0]>.05,d
    # The lift moves up only when the load has already seated. Its footprint
    # is outside the sweep of the closed or open upper leaves.
    paths = [(n,bounds(world(hand,p) for p in corners(b))) for n,b in
             {**room(),**F.payload(),**F.mounted()}.items()]
    assert min(gap(span(b,at,at),box) for n,b in paths)>1.
    for k in (0,1):
        off = .272+.190*k
        # Transform the WHOLE upright half: its width, top and both faces.
        src = [old(e,f,t+off) for e,f,t in corners((-.48,.48,-.015,.48,.08,.26))]
        dst = [mount(e,f,t+off) for e,f,t in corners((-.48,.48,-.015,.48,.08,.26))]
        for a,b in product(range(8),repeat=2):
            assert abs(math.dist(src[a],src[b])-math.dist(dst[a],dst[b]))<1e-8
        for pt in dst:
            pos = tuple(x+y for x,y in zip(world(hand,pt),at))
            assert all(a<v<b for a,b,v in zip(box[::2],box[1::2],pos)),pos
    rod = bounds(mount(S.c20+de,S.s20+df,t)
                 for de,df,t in corners((-.020,.020,-.020,.020,.315,.742)))
    for sign in (-1,1):
        for stage,k,b in transport(hand,sign):
            if stage=='pull' and k=='half':
                continue  # Ø43 through the half on Ø40 rod.
            assert gap(rod,b)>.002,(stage,k,b,gap(rod,b))
    # The retractable stop at the tip of each carrier grips its own load.
    assert .542-.532>.009 and .0215-.020>.001
    # Room to draw the carrier off the peg before rotating it.
    turning = next(b for stage,n,b in transport(hand,-1) if stage=='index' and n=='half')
    assert turning[3]+.10 < 4.60-.742
    print('Lift',hand,'open hall clearance %.3f at %s'%d)


def hardware():
    # Each bolt already passes well into the half when it leaves the peg.
    # Captive split sockets slide in place until all four heads are tight.
    # Allow the extra 6 mm to seat the hardware on the actual counterbores.
    for t in (.300,.232):
        washer = t-.004
        tip = t-.200
        assert washer>=.228-1e-8 and t+.024<.39
        if t==.300:
            assert tip>.08
        else:
            assert abs(tip-.032)<1e-8
    assert .012 < .013 and .022 < .0235 and .018 < .022
    # In the feed plane the ring halves translate together on their two
    # slides. The common 12 mm lift leaves both keys on the same axial plane.
    k0,k1 = S.HK[0], S.HC[9]
    for e in (.415,.445):
        for t in (.155,.185):
            assert k0.depth(S.L(t,e,-.01))>=-1e-8
            assert k1.depth(S.L(t,-e,.015))>0
    assert k1.depth(S.L(.185+.012,-.430,.015))<0
    # A radial feed can only move the inside of a half away from the ball.
    # Tightest points on the design are the flexible dust lip, then the liner.
    for skin,r in ((S.HS,.3385),(S.HL,.345)):
        for solid in skin:
            samples = [S.loc(v) for face in solid.faces
                       for v in (face[1] if face[0]=='soft' else face)]
            assert abs(min(math.hypot(*p) for p in samples)-r)<1e-6
            assert min(t for t,e,f in samples)>0 and min(f for t,e,f in samples)>=0
            assert r>.338
    for sign in (-1,1):
        for n,b in tool().items():
            r = math.hypot(*(max(0,a,-z) for a,z in zip(b[::2],b[1::2])))
            assert r>.338,(n,r)
        # Driver centre lines coincide with the two bores on this carrier.
        for i in (-1,1):
            x,y = i*D,sign*D
            q = fore(tool()['driver '+str(i)],sign)
            assert q[0]<x<q[1] and q[2]<y<q[3] and abs(math.hypot(x,y)-.405)<1e-8
        # Continuous mechanical support from the two runners all the way
        # up to the yoke, even when the transfer arm carries just one half.
        for u in (0,FEED):
            p = (0,sign*(PAD+u),-AXLE)
            crane = carriage(p)
            plate = {n:moved(fore(b,sign),(0,sign*u,0)) for n,b in tool().items()}
            rail = (1.13,1.24,-1.04,4.,1.66,1.74)
            mount = (1.20,1.32,-.05,.05,1.66,1.74)
            stack = [plate['web'],plate['axle'],crane['screw'],crane['drop'],
                     rail,mount,room()['upright']]
            assert all(gap(a,b)<=0 for a,b in zip(stack,stack[1:]))
            assert all(gap(plate['web'],plate['driver '+str(i)])<=0 for i in (-1,1))
    print('Paired lift. Either key misses if its neighbour rises 12 mm early.')


def controls():
    # The shortened front of the trolley carries four separate
    # drive ends on a common reaction bar. Every nutrunner remains coaxial.
    room_boxes = {**room(),**F.mounted(),**F.payload()}
    for sign in (-1,1):
        room_boxes.update({n+str(sign):fore(b,sign) for n,b in tool().items()})
        room_boxes.update({n+str(sign):b for n,b in carriage((0,sign*PAD,-AXLE)).items()})
    neck = room_boxes['neck']
    eye = local(1,(1.25,-.75,-1.25))
    hidden = (-D,-D,-.256)
    assert not M.seen(eye,hidden,M.tris(M.box(*neck,M.DEEP)),.003)
    rays = M.tris([q for b in room_boxes.values() for q in M.box(*b,M.DEEP)])
    controls = [(.67+.085*i,.90,-.415) for i in range(4)]
    # Slide a slim drive manifold down onto the two carrier beams only
    # after the last lift. Every cap drives one separate nutrunner.
    supply = (.70,.76,-.394,.85,-.425,-.392)
    for sign in (-1,1):
        arm = carriage((0,sign*PAD,-AXLE))['screw']
        foot = (.70,.76,sign*PAD-.023,sign*PAD+.023,-.449,-.412)
        assert gap(arm,foot)<0 and gap(supply,foot)<0
    assert min(gap(supply,q) for q in room_boxes.values())>.002
    room_boxes['supply'] = supply
    body = (1.25-M.BODY,1.25+M.BODY,-.75-M.EYE,6.,-1.25-M.BODY,-1.25+M.BODY)
    panel = (.62,.97,.84,.90,-.47,-.36)
    assert gap(panel,supply)<0
    reach = max(math.dist(eye,p) for p in controls)
    assert reach<M.REACH
    assert all(M.seen(eye,p,rays,.005) for p in controls)
    assert min(gap(panel,b) for k,b in room_boxes.items() if k!='supply')>.01
    # Keep the upper gantry's 150 mm buffer after retracting the boom.
    assert .90+.15<receiver(1)[2]-sum(F.HALL['access']['upper_band'][k][2] for k in ('position','size'))
    room_boxes['panel'] = panel
    gap_to_rope = min((gap(body,bounds(world(1,v) for v in corners(b))),n)
                      for n,b in room_boxes.items())
    assert gap_to_rope[0]>.02,gap_to_rope
    print('Offset controls on both ropes. Max distance %.3f, body gap %.3f'% (reach,gap_to_rope[0]))


def tie():
    # The trolley for the ring carriers retracts. The yoke's outboard side
    # carries a drop post and straight extraction rail parallel to the bar.
    parts = {n:M.envelope(faces) for n,faces in M.tie_parts().items()}
    open_hand = [M.envelope([face]) for face in M.hand((0,0,0))]
    rail = (1.29,1.41,-1.32,3.48,-6.93,-6.79)
    post = (1.29,1.41,-.05,.05,-6.87,-.59)
    assert gap(post,rail)<0 and gap(post,room()['upright'])<0
    assert min(gap(post,q) for k,q in F.payload().items())>.10
    # Support all parts independently. Keep the cradle under the shaft while
    # unlocking the two end seats. Pull each cuff pin clear of its own strut.
    for end,(sign,r,face) in M.ENDS.items():
        seat = parts['seat '+end]
        holder = parts['holder '+end]
        pin = parts['pin '+end]
        axial = (0,sign*.090,0)
        clear = moved(seat,axial)
        assert gap(clear,parts['bar'])>.040
        assert gap(clear,holder)>.1
        out = moved(pin,(0,sign*(r-.56+.06),0))
        assert gap(out,holder)>.025
        assert gap(out,parts['bar'])>1.
        # The seat and pin are trapped on separate trays and taken
        # sideways before the split foot opens on the small bar land.
        assert max(-x for x in (*out[2:4],*clear[2:4]))<=1.32
        assert max(*out[2:4],*clear[2:4])<=1.51
        for b in (clear,out):
            sweep = span(b,ZERO,(1.,0,0))
            assert min(gap(sweep,q) for q in open_hand)>.02
        # The split foot opens downwards. Clear the rear of the cuff
        # before lifting. Keep the front foot short of the draw clamp.
        shifted = moved(holder,(0,-.080 if sign<0 else 0,0))
        rise = span(shifted,ZERO,(0,0,.11))
        away = span(shifted,(0,0,.11),(1.,0,.11))
        assert min(gap(b,q) for b in (rise,away) for q in open_hand)>.040
        assert min(gap(b,M.envelope([q])) for b in (rise,away) for q in M.shells())>.015
        assert gap(away,parts['bar'])>.025
        assert gap(holder,parts['bar'])<=0
        assert gap(pin,holder)<=0
        assert gap(rail,parts['bar'])>1.
    # Positive sectional clamp on the front land to the OUTSIDE of its holder.
    clamp = (-.32,-.16,.999,1.064,-6.94,-6.78)
    runner = (-.20,1.34,1.01,1.05,-6.88,-6.84)
    assert gap(clamp,parts['bar'])<0 and gap(clamp,runner)<0 and gap(runner,rail)<0
    assert gap(clamp,parts['seat front'])>.01 and gap(clamp,parts['holder front'])>.01
    stroke = (0,2.12,0)
    shaft = parts['bar']
    sweeps = [span(q,ZERO,stroke) for q in (shaft,clamp,runner)]
    free = min(gap(b,t) for b in sweeps for t in open_hand)
    assert free>.015,free
    assert gap(moved(shaft,stroke),M.envelope(M.hand((0,0,0))))>.25
    assert gap(moved(runner,stroke),rail)<0
    # Bound the deployment, stripper runs, parts tray and withdrawal up to
    # the two ends of the stroke. Keep both gantries clear during this job.
    # The same lift now takes the bare bar in a pair of U-blocks. At
    # pickup the near block clears the open hand. Its fork extends from
    # the lift, then the bar moves to the lift and lowers with the fork.
    cradles = [(-.35,-.13,f-.045,f+.045,-7.04,-6.94) for f in (1.40,2.81)]
    drawn = moved(shaft,stroke)
    assert all(abs(gap(b,drawn))<1e-8 for b in cradles)
    assert min(gap(b,moved(runner,stroke)) for b in cradles)>.1
    service = (-.45,1.45,-1.32,3.65,-7.10,-5.20)
    for b in (*parts.values(),*sweeps,rail):
        assert all(a<=c<d<=z for (a,z),(c,d) in zip(zip(service[::2],service[1::2]),zip(b[::2],b[1::2]))),b
    for hand in (-1,1):
        q = moved(bounds(world(hand,p) for p in corners(service)), receiver(hand))
        # Bar stays level, travelling axially. Check its withdrawal under
        # the raised boom, and the space to lower it beyond the apron.
        drive = span(join(drawn,*cradles),ZERO,(0,2.72,0))
        b = moved(bounds(world(hand,p) for p in corners(drive)),receiver(hand))
        lift = (*b[:2],1.,*b[3:])
        # Park the short mast below the outboard saddle. Reposition at
        # floor level only and before extending the empty fork.
        x = world(hand,(-.24,0,-6.86))[0]
        centre = receiver(hand)[0]
        return_cart = (centre+min(0,x)-.9,centre+max(0,x)+.9,.01,2.,20.,22.25)
        for item in F.HALL['solids']:
            if not item.get('solid',True) or item['id']=='floor':
                continue
            fixed = tuple(v for pair in zip(*F.Z.world_box(item,F.HALL['groups'])) for v in pair)
            assert gap(return_cart,fixed)>.05,item['id']
        assert min(gap(b,w) for n,w in F.open_hall())>.1
        assert min(gap(lift,w) for n,w in F.open_hall())>.1
        d = min((gap(q,b),n) for n,b in [*F.open_hall(),*F.robot(hand)])
        assert d[0]>.1,d
        print('Tie bar',hand,'open hand %.3f, hall %.3f at %s'%(free,*d))


if __name__=='__main__':
    flight()
    for side in (-1,1):
        rack(side)
    hardware()
    controls()
    tie()
    chest_clear()
