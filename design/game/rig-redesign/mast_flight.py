#!/usr/bin/env python3
"""A5 design checks from the old upend station. Run with python3 -B.
World coordinates x, height, z. Boxes are three consecutive low/high pairs.
Local coordinates e outward, f toward the player's side of the robot, h up the arm.
"""
import json
import math
from itertools import product
from pathlib import Path

import mast as M
import mast_place as P
Z = P.Z
from glb_io import read
from author_core_parts import from_quaternion
from author_chest_parts import values

BASE = Path(M.ROOT) / 'game/workshop'
LAY = Z.load()[0]
HALL = LAY['workshop']
ORIGIN = HALL['robot']['origin']
S, C = math.sin(math.radians(15)), math.cos(math.radians(15))
D = HALL['arm_delivery']['approach_distance']
STATION = (14.10, M.FLIGHT, 9.90)
ZERO = (0,0,0)
MOTORS = (-.59,.36,-.59,.59,-1.62,-.59)
FULL = 3.15

def corners(b):
    return product(b[:2],b[2:4],b[4:])

def bounds(points):
    return tuple(v for axis in zip(*points) for v in (min(axis),max(axis)))

def span(b, a, z):
    return tuple(v+d for i,(low,high) in enumerate(zip(a,z))
                 for v,d in zip(b[2*i:2*i+2],sorted((low,high))))

def world(hand, p):
    e,f,h = p
    return hand*(e*C-h*S), h*C+e*S, -f

def local(hand, p):
    x,h,z = p
    return hand*x*C+h*S, -z, h*C-hand*x*S

def receiver(hand):
    return tuple(HALL['robot']['shoulders'][(hand+1)//2])

def open_hall():
    # workshop_access.gd frames_at. Both fronts OPEN for the crossing.
    # Leave its guards full size for a conservative bound on the compressed rails.
    g = {k:{**q,'position':q['position'][:]} for k,q in HALL['groups'].items()}
    for v in g.values():
        joint = v.get('joint')
        if joint=='wing':
            v['rotation_degrees'] = [0, v['rotation_degrees'][1] + (90 if v['side']=='left' else -90),0]
        if joint=='rear_outer':
            v['rotation_degrees'] = [0,v['rotation_degrees'][1],90]
        if joint=='rear_inner':
            v['rotation_degrees'] = [0,0,180]
    for s in HALL['solids']:
        if s.get('solid',True) and not s['id'].startswith(('arm_park_pedestal_', 'arm_cassette', 'right_arm_store')):
            lo,hi = Z.world_box(s,g)
            if hi[1] >= 6 and lo[1] <= 23:
                yield s['id'], tuple(x for pair in zip(lo,hi) for x in pair)

def robot(hand):
    # Robot X right, Y forward, Z up. Nominal neutral envelopes from
    # proportions, pelvis-and-waist and upper-body-interfaces, backpack shut.
    for k,b in {
        'hips and thighs': (-2.25,2.25,-1.8,1.8,5.1,10.35),
        'waist': (-1.8,1.8,-1.8,1.8,10.35,11.30),
        'tops': (-3.69,3.69,-3.10,-1.10,14.28,18.57),
        'engines': (-2.99,2.99,-3.22,-1.51,11.10,14.75),
        'bells': (-2.21,2.21,-3.50,-1.77,10.41,12.20),
        'middle': (-1.28,1.28,-3.09,-1.10,11.28,15.20),
        'head': (-1.,1.,-1.,1.,15.40,18.57),
    }.items():
        yield k,span(bounds((x,z,-y) for x,y,z in corners(b)),ORIGIN,ORIGIN)
    # Allow for the other arm already installed, including a closed pauldron.
    x = sorted((-hand*1.48,-hand*5.0))
    yield 'other arm',span((*x,7,18,-1.8,1.8), (ORIGIN[0],0,ORIGIN[2]), (ORIGIN[0],0,ORIGIN[2]))

def chest():
    """A group of transformed GLB vertices per piece, in world coordinates."""
    for path in ('chest-parts.json','rest/chest-rest.json'):
        data = json.loads((BASE/'assets/chest'/path).read_text())
        removed = {n for page in data['order'] if page['sub']=='sockets'
                   and page['page']=='pins' for n in page['slots']}
        for model,file in data['models'].items():
            glb,blob = read(BASE / file.removeprefix('res://'))
            nodes = {n['name']:glb['meshes'][n['mesh']]['primitives'] for n in glb['nodes'] if 'mesh' in n}
            for name,s in data['sources'].items():
                if s['model']!=model or name in removed or s['family']=='CH-825':
                    continue
                a,b,c = from_quaternion(s['quaternion'])
                tx,ty,tz = (v+p for v,p in zip(ORIGIN,s['position']))
                for m in nodes[s['node']]:
                    i = m['attributes']['POSITION']
                    pts = [(tx+a[0]*x+a[1]*y+a[2]*z,ty+b[0]*x+b[1]*y+b[2]*z,tz+c[0]*x+c[1]*y+c[2]*z)
                           for x,y,z in values(glb,blob,i,'f',3)]
                    j = m['indices']
                    index = values(glb, blob, j, {5121:'B',5123:'H',5125:'I'}[glb['accessors'][j]['componentType']], 1)
                    yield name,pts,[k[0] for k in index]

def outward(stowed=False, travel=1.):
    # Mirror the mast rail and each deployed extension about the tip it carries.
    y = M.yoke(-1, stowed=stowed, travel=travel)
    for name in ['posts and deck','hook','hanger']:
        del y[name]
    for name,b in y.items():
        y[name] = (-b[1],-b[0],*b[2:])
    y['upright'] = (*y['upright'][:5], 2.16)
    y['beam'] = (-.12,1.43,-.10,.10,2.10,2.28)
    for end,(sign,_,_) in M.ENDS.items():
        toe = y['toe '+end]
        f = min(abs(x) for x in toe[2:4])
        y['heel '+end] = (*toe[:2],*sorted(sign*(f+d) for d in (.09,.10)),toe[5],toe[5]+.025)
    return y

def payload():
    result = {}
    result['ball'] = (-.338,.338,-.338,.338,-.338,.338)
    result['neck'] = (-.11,.11,-.11,.11,-.45,-.28)
    result['box'] = (-.15,.15,-.15,.15,-1.55,-.45)
    result['flange'] = (-.25,.25,-.25,.25,-1.58,-1.55)
    for end,faces in M.lifting_lugs().items():
        result['lug '+end] = M.envelope(faces)
    for sign in (-1,1):
        result['ear '+str(sign)] = (.262,.300,*sorted((sign*.31,sign*.41)),-1.215,-.745)
    result['drive'] = (.15,.56,-.30,.30,-1.37,-.77)
    for n in M.ALL:
        if n not in ('bone','motors'):
            result[n] = M.envelope(M.arm([n],0,0))
    return result

def triangle_box(tri, b):
    """Triangle / box separation axes. Test XYZ before calling."""
    points = [M.sub(p, mid(b)) for p in tri]
    ext = [(hi-lo)*.5 for lo,hi in zip(b[::2],b[1::2])]
    edges = [M.sub(points[i],points[i-1]) for i in range(3)]
    axes = [M.cross(*edges[:2])]
    for x,y,z in edges:
        axes.extend(((0,-z,y),(z,0,-x),(-y,x,0)))
    for axis in axes:
        r = sum(abs(e)*w for e,w in zip(axis,ext))
        a,c,d = [M.dot(v,axis) for v in points]
        if max(a,c,d)<-r or min(a,c,d)>r:
            return False
    return True

def mid(b):
    return tuple((a+c)/2 for a,c in zip(b[::2],b[1::2]))

def pad(b, d):
    return tuple(x+(d if i%2 else -d) for i,x in enumerate(b))

def sphere_clear(tri, a, z):
    """Separate the swept sphere by clipping at axis end planes. In each
    region it reduces to distance to the origin in either two or three axes."""
    k = 1 if a[1]!=z[1] else 2
    low,high = sorted((a[k],z[k]))
    def split(poly, pos, sign):
        out = []
        for i,p in enumerate(poly):
            q = poly[i-1]
            if (p[k]-pos)*(q[k]-pos)<0:
                s = (pos-p[k])/(q[k]-p[k])
                out.append(tuple(x+(y-x)*s for x,y in zip(p,q)))
            if (p[k]-pos)*sign>=0:
                out.append(p)
        return out
    def distance(poly, pos):
        if not poly:
            return 1.
        clip = [tuple((x-pos if pos is not None else 0.) if i==k else x-z[i] for i,x in enumerate(p)) for p in poly]
        # Closest point on the polygon boundary.
        result = 1.
        for i,p in enumerate(clip):
            d = M.sub(clip[i-1],p)
            t = min(1,max(0,-M.dot(d,p)/max(1.e-24,M.dot(d,d))))
            result = min(result, math.hypot(*(x+t*y for x,y in zip(p,d))))
        # Or its face, when the projection lies on it.
        p = clip[0]
        for v,w in zip(clip[1:],clip[2:]):
            d,e = M.sub(v,p), M.sub(w,p)
            n = M.cross(d,e)
            if M.dot(n,n)>1.e-24 and all(M.dot(M.cross(v,w),n)>=-1.e-22 for v,w in ((p,v),(v,w),(w,p))):
                result = min(result,abs(M.dot(p,n))/math.hypot(*n))
        return result
    return min(distance(split(tri,low,-1),low), distance(split(tri,high,1),high),
               distance(split(split(tri,low,1),high,-1),None)) - .338


def deck():
    """Level hook, bearing, rider and full post envelope, relative to the ball."""
    x = -2.28*S
    return {'gimbal': (x-.09,x+.09,2.28*C-.03,2.78,-.09,.09),
            'hook': (x-.35,x+.35,2.40,3.06,-.35,.35),
            'hanger': (x,FULL,2.67,3.06,-.80,.80),
            'ride': (FULL-.83,FULL+.80,M.DECK_H-.10,3.06,-.8,.8)}

def mounted():
    return {name:bounds(local(1,p) for p in corners(box)) for name,box in deck().items()}

def chain(old, new):
    """During a change of side the original grip heads never leave the load.
    Butt the two half crossarms together at the sliding latches in the heads.
    """
    for end in (' front',' rear'):
        for cross,links in [('arm',['leg','toe']),('stay arm',['stay','shoe'])]:
            key = cross+end
            for y in (old,new):
                path = ['beam','upright','rail',key]+[k+end for k in links]
                for a,b in zip(path,path[1:]):
                    assert M.separation(y[a],y[b])<1.e-8, (a,b)
            for k in links:
                assert old[k+end]==new[k+end],k
            a,b = old[key],new[key]
            assert a[2:]==b[2:]
            assert min(a[1],b[1])-max(a[0],b[0]) >= (.08 if cross=='stay arm' else .035)-1.e-8
            # Drive one tongue in, catch both, then drive the old one out.
            # The brake freezes the two slides together at an interruption.
            for i in range(41):
                outboard = max(0,(i-20)/20)
                inboard = max(0,1-i/20)
                left = (a[0],a[1]+(-.88-a[1])*outboard,*a[2:])
                right = (b[0]+(.88-b[0])*inboard,*b[1:])
                head = old[links[0]+end]
                for rail,arm,locked in ((old['rail'],left,i<=20),(new['rail'],right,i>=20)):
                    assert M.separation(rail,arm)<=0
                    if locked:
                        assert M.separation(arm,head)<=0

def seat_lock():
    # Two bearing faces and opposing heels, with the ball preloaded
    # into its cup. The three independent moment arms arrest local twist.
    closed = outward()
    rows = []
    for end,(sign,_,_) in M.ENDS.items():
        toe,heel = closed['toe '+end],closed['heel '+end]
        lug = M.envelope(M.lifting_lugs()[end])
        assert abs(M.separation(heel,lug))<1e-8 and abs(M.separation(heel,toe))<1e-8
        assert min(abs(x) for x in heel[2:4])>=.33-1e-8
        rows.append(M.cross((mid(toe)[0],sign*.285,toe[5]),(0,0,1)))
        for i in range(21):
            grip = outward(travel=i/20)
            q = grip['heel '+end]
            assert M.separation(q,lug)>=-1e-8
            assert abs(M.separation(q,grip['toe '+end]))<1e-8
    axis = M.cross(mid(heel),(0,1,0))
    assert abs(M.dot(axis,M.cross(*rows)))>.009
    # A4 departure envelopes outside the loaded arm remain unchanged. The
    # heels never leave the toe width/depth and stay below the locked leg.
    motors = []
    for a,b in M.axes():
        ds = math.dist(a,b)/1000
        for i in range(1001):
            x,f,z = (u+(v-u)*i/1000 for u,v in zip(a,b))
            r = .05 if (i+1)*ds<.30 else .075
            d = math.hypot(max(.115-x,0,x-.15),max(.33-abs(f),0,abs(f)-.72),
                           max(.835+z,0,-z-.87))
            motors.append(d-r-ds)
    assert min(motors)>.020
    print('Heel sweep to A4 motor envelopes %.3f'%min(motors))

def station(walls):
    incoming = M.yoke(1)
    # The two heads reach each other on either side, before the old side retracts.
    y = outward()
    chain(incoming,y)
    # After raising the original beam, the load remains on the same hook.
    # In each orientation bearing -> beam -> upright -> rail must meet.
    assert M.separation(mounted()['gimbal'],y['beam'])<=0
    assert M.separation(mounted()['gimbal'],mounted()['hook'])<=0
    for end in M.ENDS:
        assert M.separation(y['shoe '+end], M.envelope(M.tie_parts()['seat '+end]))<1.e-8
        assert M.separation(y['toe '+end], M.envelope(M.lifting_lugs()[end]))<1.e-8
    # Validate intermediate extension volumes against the load. The outer
    # upright descends first; crossarms extend at the height of their heads.
    faces = M.arm(M.ALL,0,0)
    checks = []
    for k,b in y.items():
        if k.startswith(('leg','toe','heel','stay ','shoe')) and not k.startswith('stay arm'):
            continue
        if k=='beam':
            continue
        sweep = (*b[:5],2.10) if k in ('upright','rail') else b
        for face in faces:
            d = M.separation(sweep, M.envelope([face]))
            checks.append((d,k))
    assert min(checks)[0]>.001, min(checks)
    r = max(math.hypot(e,f) for b in y.values() for e,f,h in corners(b))
    # Before indexing, translate only the rider outward along the hanger. After
    # that all hardware fits INSIDE the deck's inner swept radius throughout yaw.
    assert r < FULL-.83
    turn_radius = math.hypot(FULL+.80,.80)
    limits = (-turn_radius,turn_radius,-7.2,23-STATION[1],-turn_radius,turn_radius)
    turn = span(limits,STATION,STATION)
    closest = min((M.separation(turn,b),n) for n,b in walls)
    assert closest[0]>.02,closest
    # Indexing is about the vertical, then outward tilt is about the f axis
    # through the ball. Bound every rotated point and the ride's inner face.
    for k,b in {**payload(),**y,'motors':MOTORS}.items():
        for e,f,h in corners(b):
            assert math.hypot(e,f)<FULL-.83
            assert -7.2 <= min(h,h*C)+min(0,e*S) and max(h,h*C)+max(0,e*S)<3.10, k
            outward_limit = max(e,e*C) + max(0,-h*S)
            if max(h,h*C)+max(0,e*S)>=M.DECK_H-.10:
                assert outward_limit<FULL-.83,(k,outward_limit)
            assert abs(e)+abs(h)*S<turn_radius
    print('Index radius %.3f, rider gap %.3f, hall margin %.3f at %s'%
          (turn_radius,FULL-.83-r,*closest))

def sight(hand):
    """Rider eye, cap centres and sight past the yoke to the ball and mouth."""
    nodes = {n['name']:n for n in read(BASE/'assets/crane-hook-platform.glb')[0]['nodes']}
    # Level deck frame +x out, +y up, +z along the deck as in crane_ride.gd.
    def point(p):
        return local(1,(FULL+p[0],M.DECK_H+p[1],hand*p[2]))
    eye = point((.25,M.EYE,.30))
    panel = nodes['ControlPanel']
    rotation = from_quaternion(panel['rotation'])
    reach = []
    for button in ('Operate','UpperGantry','Magnets'):
        cap = nodes[button]['translation']
        target = tuple(x+M.dot(a,cap) for x,a in zip(panel['translation'],rotation))
        assert target[0]<.25
        reach.append(math.dist(eye,point(target)))
    assert max(reach)<M.REACH
    blockers = outward()
    blockers['panel'] = bounds(point(p) for p in corners((-.82,.32,0,1.26,-.75,-.30)))
    for name,node in nodes.items():
        if name.startswith('Collision_Rail'):
            pos = M.sub(node['translation'],nodes['Platform']['translation'])
            b = tuple(x+s*d/2 for x,d in zip(pos,node['scale']) for s in (-1,1))
            blockers[name] = bounds(point(p) for p in corners(b))
    triangles = M.tris([q for b in blockers.values() for q in M.box(*b,M.DEEP)])
    rays = []
    for distance in (D,D/2,0.):
        # Aim below the equator. At full depth the rim hides the equator.
        for name,target in [('rim',(.403,-hand*.232,distance)),
                            ('ball',(.138,-hand*.12,-.284))]:
            assert M.seen(eye,target,triangles,.005), (hand,name,distance)
            offset = (0,0,distance)
            rays.append((name,M.sub(eye,offset),M.sub(target,offset)))
    print('Rider',hand,'max cap reach %.3f'%max(reach))
    return rays

def legs(hand):
    key = M.arm_name(hand).lower()+'_arm'
    task = LAY['crane']['tasks'][key]
    path = task['route_positions'][-5:]
    pre,at = path[-2:]
    # At pickup mast x is west and +f is +Z. A half-turn reverses BOTH.
    # If the label is transposed the marked outer lifting lug will face in.
    lug = mid(M.yoke(hand)['toe front'])
    pickup = (-lug[0],lug[2],lug[1])
    turned = (-pickup[0],pickup[1],-pickup[2])
    assert turned[0]*(at[0]-ORIGIN[0])>0 and turned[2]<0
    assert LAY['crane']['ride']['routes'][key]['side']==[hand,0,0]
    assert tuple(at)==receiver(hand)
    assert math.dist(M.sub(pre,at),world(hand,(0,0,-D)))<.000002
    assert task['route_rotations'][-1]==[75,hand*90,0]
    assert path[1][2]==path[2][2]==19.5 and path[3][2]-path[2][2]==6.50
    assert path[0][::2]==[STATION[0],STATION[2]]
    return [STATION,*path]

def hall(walls,hand):
    path = legs(hand)
    holds = {**outward(),**payload()}
    holds['three motors'] = MOTORS
    holds.update({'folded '+k:b for k,b in outward(True).items()})
    boxes = {k:bounds(world(hand,v) for v in corners(b)) for k,b in holds.items()}
    # The front rim of the shell is narrower above its broadest band.
    # Project vertices directly so high corners do not grow into the hip.
    boxes['shells'] = bounds(world(hand,v) for face,*_ in M.shells() for v in face)
    for k,b in deck().items():
        boxes[k] = b if hand>0 else (-b[1],-b[0],*b[2:])
    closest = (99.,)
    body = list(robot(hand))
    mounted_gap = (99.,)
    # Extend the hook footprint to runway height for the vertical cable.
    # The upper switch is needed before the crossing, even with a low deck.
    band = HALL['access']['upper_band']
    far = band['position'][2]+band['size'][2]
    for i,(a,z) in enumerate(zip(path,path[1:])):
        hook = span(boxes['hook'],a,z)
        cable = (*hook[:3],23.,*hook[4:])
        closest = min(closest,min((M.separation(cable,w),n,'cable',i)
                                  for n,w in walls if n!='crane_bridge'))
        for k,b in boxes.items():
            swept = span(b,a,z)
            assert swept[3]<21.80 and swept[2]>0
            if i==4:
                assert swept[4]-.15>far
            closest = min(closest,min((M.separation(swept,w),n,k,i) for n,w in walls))
            mounted_gap = min(mounted_gap,min((M.separation(swept,w),n,k,i) for n,w in body))
    print('Hall',hand,closest)
    print('Mounted robot',hand,mounted_gap)
    assert closest[0]>.02, closest
    assert mounted_gap[0]>.002,mounted_gap

def release():
    # The rider takes the shoes up with both toe carriages locked. Only
    # after full retention can the cams lower the toes and open the grip.
    locked = outward()
    retracted = outward(travel=0)
    shoes_up = {k:(retracted[k] if k.startswith(('stay ','shoe ')) else b)
                for k,b in locked.items()}
    folded = outward(True)
    sleeves = {k:(folded[k] if k.startswith(('stay ','shoe ')) else b)
               for k,b in shoes_up.items()}
    room = dict(sleeves)
    for k in ('stay front','stay arm front','shoe front'):
        room[k] = span(sleeves[k],(0,-.32,0),(0,-.32,0))
    room['rail'] = (*sleeves['rail'][:3],.86,*sleeves['rail'][4:])
    access(room)
    down = {k:(b if k.startswith(('toe ','heel ')) else shoes_up[k])
            for k,b in outward(travel=.5).items()}
    # After the rope and tools clear, reverse the two sleeve motions before
    # unlocking. One sweep also covers its reverse.
    stages = [locked,shoes_up,sleeves,room]
    for end in M.ENDS:
        key = 'toe '+end
        assert shoes_up[key]==locked[key] and down[key][:4]==locked[key][:4]
        assert abs(shoes_up[key][5]-down[key][5]-.010)<1e-7
    strokes = list(zip(('wind','sleeves','shorten'),stages,stages[1:]))
    strokes.extend([('unload',shoes_up,down),('open',down,retracted),('fold',retracted,folded)])
    for stage,a,z in strokes:
        for k,b in a.items():
            if b!=z[k]:
                yield stage,k,bounds((*corners(b),*corners(z[k])))

def access(room):
    # The outer front ropes descend only when the upper leaves are closed
    # and the unloaded sleeves shortened. Check reach separately from sight.
    for hand in (-1,1):
        x = receiver(hand)[0]+hand*1.25
        rope = next(q for q in HALL['rope_stations'] if q['id'].endswith('_%.1f'%x))
        g = HALL['groups'][rope['parent']]
        p = tuple(a+M.dot(r,rope['anchor']) for a,r in zip(g['position'],Z.euler_basis(g['rotation_degrees'])))
        assert math.dist(p,(x,21.8,24.75))<.001
    rider = (1.25-M.BODY,1.25+M.BODY,-.75-M.EYE,6.,-1.25-M.BODY,-1.25+M.BODY)
    boxes = {k:bounds(world(1,v) for v in corners(b)) for k,b in {**room,**payload()}.items()}
    boxes.update(deck())
    closest = min((M.separation(rider,b),k) for k,b in boxes.items())
    assert closest[0]>.02,closest
    eye = local(1,(1.25,-.75,-1.25))
    d = .405/math.sqrt(2)
    reach = max(math.dist(eye,(a,b,-.228)) for a,b in product((-d,d),repeat=2))
    assert reach<M.REACH
    print('Rope to bolt heads %.3f, room to yoke %.3f'%
          (reach,min(M.separation(rider,boxes[k]) for k in room)))

def paths():
    start,pre = (0,6.50,-D),(0,0,-D)
    full = {**payload(),**outward(),**mounted()}
    # A3b owns the actual motor/fork fit over the axial stroke.
    yield 'advance','motors',span(MOTORS,start,pre),start,pre
    for n,b in full.items():
        yield 'advance',n,span(b,start,pre),start,pre
        yield 'seat',n,span(b,pre,ZERO),pre,ZERO
    for stage,n,sweep in release():
        yield stage,n,sweep,ZERO,ZERO
    for n,b in {**outward(True),**mounted()}.items():
        yield 'back',n,span(b,ZERO,pre),ZERO,pre
        yield 'away',n,span(b,pre,start),pre,start
    # Negative control. Try the original pickup beam across the same chest.
    low = (*outward()['beam'][:4],1.50,M.BEAM_H)
    yield 'low','beam',span(low,start,pre),start,pre

def disengage(tests):
    # Allow the ring halves' final 550 mm radial feed and R50 tools from
    # t=.26 to .56. The peg-to-feed hoist needs its own path.
    halves = (-.48,.48,-1.03,1.03,-.26,-.08)
    tools = (-.34,.34,-.34,.34,-.56,-.26)
    for b in {**mounted(),**outward()}.values():
        assert M.separation(b,halves)>.02 and M.separation(b,tools)>.02
    fixed = {**payload(),'motors':MOTORS,'retained halves':(-.48,.48,-.48,.48,-.26,-.08)}
    closest = min((M.separation(sweep,q),stage,n,k)
                  for stage,n,sweep,_,_ in tests if stage in ('back','away')
                  for k,q in fixed.items())
    assert closest[0]>.02,closest
    print('Withdrawal',closest)

def check():
    walls = list(open_hall())
    seat_lock()
    station(walls)
    tests = list(paths())
    disengage(tests)
    regions = {}
    rays = {}
    for hand in (-1,1):
        hall(walls,hand)
        rays[hand] = [(title,a,z,bounds([a,z])) for title,a,z in sight(hand)]
        regions[hand] = span(bounds(world(hand,p) for t in tests for p in corners(t[2])),
                             receiver(hand),receiver(hand))
    hits = {}
    witness = set()
    least = (1.,)
    count = 0
    for name,pts,indices in chest():
        count += 1
        wb = bounds(pts)
        for hand in (-1,1):
            at = receiver(hand)
            x = at[0]+hand*1.25
            assert M.separation(wb,(x-M.BODY,x+M.BODY,13.42,21.8,24.75-M.BODY,24.75+M.BODY))>.02
            assert wb[4]>19.5+1.18
            if M.separation(wb,regions[hand])>.010:
                continue
            vertices = [local(hand,M.sub(p,at)) for p in pts]
            box = bounds(vertices)
            checks = [t for t in tests if M.separation(t[2],box)<(.010 if t[1]=='ball' else .002)]
            views = [r for r in rays[hand] if M.separation(r[3],box)<=0]
            if not checks and not views:
                continue
            for i in range(0,len(indices),3):
                tri = [vertices[k] for k in indices[i:i+3]]
                bb = bounds(tri)
                for title,eye,target,ray in views:
                    if M.separation(ray,bb)<=0 and not M.seen(eye,target,[tri],.015):
                        hits.setdefault(('view',title),set()).add(name.split('__')[0])
                for stage,n,swept,a,z in checks:
                    if M.separation(bb,swept)>(.010 if n=='ball' else .002):
                        continue
                    if stage=='low':
                        if M.separation(bb,swept)<0 and triangle_box(tri,swept):
                            witness.add(name.split('__')[0])
                        continue
                    if n=='ball':
                        d = sphere_clear(tri,a,z)
                        least = min(least,(d,stage,hand,name))
                        if d>=.002:
                            continue
                    elif not triangle_box(tri,pad(swept,.002)):
                        continue
                    hits.setdefault((stage,n),set()).add(name.split('__')[0])
    print('Chest primitives',count,'Low beam contacts',sorted(witness))
    print('Unexpected contacts',hits)
    print('ball',least)
    assert not hits and .002<least[0]<.010 and 'CH-814' in witness

if __name__=='__main__':
    check()
