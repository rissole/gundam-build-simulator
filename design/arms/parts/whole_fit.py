#!/usr/bin/env python3
"""A3g. Crossings between assembled machines. Run with python3 -B."""
import importlib
import math
from pathlib import Path
import sys

import kit
kit._turn()
import bone
import elbow
import covers
import finger
import frame_fit
import lines
import lines_fit
import lines_wrist
import motor
import palm
import pauldron
import ram
import ring
import services_fit as service
import shells
import thumb
import tray
import wrist
import wram
from frame_fit import parts, gauge
from wrist import O, X, Y, Z, add
from finger import after, STILL

DESIGN = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(DESIGN/'game/rig-redesign'))
# The flight loader imports the chest design, with a distinct kit.
del sys.modules['kit']
try:
    import mast_retention as rack
    import author_chest_parts as chest
finally:
    sys.modules['kit'] = kit
from mast_retention import F, bounds, corners, gap, span

CENTRE = (2.45,0,14.4)
RAISE = (kit.turned(O,Y,-20)[0],CENTRE)
FLIGHT = (kit.turned(O,Y,-15)[0],CENTRE)
ROLLS = (-20,-10,0,10,20,30,42,50,60)


def torso(machine):
    """Load each design with its own kit, including same-named lines and shells."""
    folder = DESIGN/'torso'/machine/'parts'
    names = [p.stem for p in folder.glob('*.py')]
    keep = {n:sys.modules.pop(n) for n in names if n in sys.modules}
    path = sys.path[:]
    try:
        sys.path.insert(0,str(folder))
        whole = importlib.import_module('whole')
        groups = whole.subs()
        return whole,groups
    finally:
        sys.path[:] = path
        for n in names:
            sys.modules.pop(n,None)
        sys.modules.update(keep)


def fixed():
    # Cup, bridge and pin interfaces turn with the load. A3b checks those
    # in their local coordinates. Leave the chest around the hub in place.
    for n,s in chest.SUBS.items():
        if n in ('sockets','turn'):
            continue
        for q in parts(s):
            if n!='screens' or not q.piece.page.startswith('m-'):
                yield q
        if s.second=='mirror':
            yield from chest.whole.kit.across(s)
    for n,b in F.robot(1):
        if n in ('hips and thighs','waist','head'):
            points = (F.M.sub(p,F.ORIGIN) for p in corners(b))
            yield gauge(n,[kit.box(*bounds((x,-z,h) for x,h,z in points))])
    pack,groups = torso('backpack')
    for n,s in groups.items():
        for q in parts(s):
            for side in ((1,-1) if n in pack.AXES else (1,)):
                yield pack.in_place(n,q,side)


def box(q):
    return q.lo[0],q.hi[0],q.lo[1],q.hi[1],q.lo[2],q.hi[2]


class Tree:
    """Median split along the longest dimension of a group of solids."""
    def __init__(self,items):
        self.lo = tuple(min(q.lo[i] for q in items) for i in range(3))
        self.hi = tuple(max(q.hi[i] for q in items) for i in range(3))
        self.items = items
        if len(items)>6:
            i = max(range(3),key=lambda j:self.hi[j]-self.lo[j])
            items = sorted(items,key=lambda q:q.lo[i]+q.hi[i])
            mid = len(items)//2
            self.items = None
            self.children = Tree(items[:mid]),Tree(items[mid:])


class Pose:
    """Turn the bounds first. Only evaluate solids at overlapping leaves."""
    def __init__(self,T):
        self.R,self.p = T
        self.abs = tuple(tuple(map(abs,r)) for r in self.R)
        self.back = tuple(zip(*self.R))

    def project(self,q,offset=O):
        x,y,z = q.lo
        a,b,c = q.hi
        u,v,w = kit._mv(self.R,((a+x)/2,(b+y)/2,(c+z)/2))
        d,e,f = kit._mv(self.abs,((a-x)/2,(b-y)/2,(c-z)/2))
        u += self.p[0]+offset[0]
        v += self.p[1]+offset[1]
        w += self.p[2]+offset[2]
        return u-d,u+d,v-e,v+e,w-f,w+f

    def moved(self,q):
        # Preserve the original kit's cuts and flexible line sections.
        class Solid:
            key = q.key
            def depth(_,p,o=O):
                return q.depth(kit._mv(self.back,tuple(p[i]-o[i]-self.p[i] for i in range(3))))
        a = Solid()
        b = self.project(q)
        a.lo,a.hi = b[::2],b[1::2]
        return a


def overlap(b,q):
    t = kit.TOL
    return (q.lo[0]+t<b[1] and q.hi[0]-t>b[0] and q.lo[1]+t<b[3]
            and q.hi[1]-t>b[2] and q.lo[2]+t<b[5] and q.hi[2]-t>b[4])


def contact(mobile,fixed,T=STILL):
    pose = Pose(T)
    def visit(m,targets):
        b = pose.project(m)
        near = [q for q in targets if overlap(b,q)]
        if not near:
            return
        if m.items is None:
            targets = [node for q in near for node in ([q] if q.items else q.children)]
            for child in m.children:
                if hit := visit(child,targets):
                    return hit
        elif any(q.items is None for q in near):
            return visit(m,[node for q in near for node in ([q] if q.items else q.children)])
        else:
            for q in m.items:
                b = pose.project(q)
                for node in near:
                    for r in node.items:
                        if overlap(b,r) and (d:=kit.meet(pose.moved(q),r,budget=150)):
                            return q.key,r.key,round(d*1000,2)
    return visit(mobile,[fixed])


def glove(gesture):
    out = parts(palm.SUB)
    for y in finger.ROW:
        short = abs(y)>.3
        angles = ((7,80,74) if short else (7,90,62)) if gesture=='bar' else (
            finger.FIST if gesture=='fist' else O)
        out.extend(q for _,q in finger.body(finger.sub(short,y),angles))
    out.extend(q for _,q in thumb.body({'bar':thumb.GRIP,'fist':thumb.FIST,'flat':O}[gesture]))
    return out


def lower(delivery=False):
    hoses = [gauge('AR-526',kit.pipe(path,.008,m=8))
             for path in service.lines(tray,wram,O,lines_wrist.CUTS)]
    return (frame_fit.FRAME+shells.forearm(0 if delivery else .580)
            +lines_fit.INSTALLED+service.fitted(tray,wram)+wram.moving(*O)
            +[q for q in lines_fit.STOCK if q.piece in lines_wrist.PARTS]+hoses)


def plumbing(bend):
    return (lines_fit.pose(bend)[1]+[gauge('elbow line '+str(i),
            kit.pipe(lines.run(i,bend),lines.RADII[i])) for i in range(3)])


def head(delivery=False,splay=20):
    motors = ([q for g in range(3) for q in motor.delivery(g)] if delivery
              else list(pauldron.motors((splay-15,0,0))))
    return parts(bone.SUB)+parts(ring.SUB)+motors+([] if delivery else parts(pauldron.SUB))


def check_motion(body):
    # With the bar off, move the straight arm from delivery to rest.
    # Fit the pauldron at rest. Splay a little further before raising.
    straight = Tree(shells.upper()+elbow.moving(0)+ram.moving(0)+lower(True)
                    +plumbing(0)+glove('flat'))
    for i in range(21):
        a = 15+.25*i
        T = (kit.turned(O,Y,-a)[0],CENTRE)
        assert not (hit:=contact(straight,body,T)),(a,hit)
        if a<18.5:
            bare = Tree(parts(bone.SUB)+parts(ring.SUB)+list(pauldron.motors((a-15,0,0))))
            assert not (hit:=contact(bare,body,T)),(a,hit)
    # Check both hand outlines against the body during wrist work.
    skins = Tree(list(covers.moving(0))+list(covers.installed(20)))
    digits = Tree(glove('flat')+glove('fist'))
    for twist in range(-45,46,15):
        for flex in (-45,0,45):
            for side in (-45,0,45):
                T = wrist.frame(kit._mm(wrist.spin(twist),wrist.bend(flex,side)))
                assert not (hit:=contact(digits,skins,T)),(twist,flex,side,hit)
                assert not (hit:=contact(digits,body,after(RAISE,T))),(twist,flex,side,hit)
    print('Straight arrival to working splay and 63 wrist poses.',flush=True)
    for i in range(7):
        a = 18.5+.25*i
        T = (kit.turned(O,Y,-a)[0],CENTRE)
        cap = Tree(head(splay=a)+list(covers.installed(a))+lines_fit.HEAD[:2])
        assert not (hit:=contact(cap,body,T)),(a,hit)
        if i==0:
            hit = contact(cap,body,after(kit.turned(CENTRE,X,114),T))
            assert hit and hit[:2]==('AR-135','CH-918-C'),hit
            print('Blocked at 18.5 out, 114 up:',hit,flush=True)
    rotor = {"teeth","wheel","toothbolts","rim0","sockets","rim1"}
    shoulder = Tree([q for q in head() if q.piece not in ring.P or q.piece.page not in rotor]
                    +list(covers.installed(20))+lines_fit.HEAD[:2])
    for lift in range(131):
        T = after(kit.turned(CENTRE,X,lift),RAISE)
        assert not (hit:=contact(cap,body,T)),(lift,hit)
    print('Shoulder against chest and closed pack through 130 degrees.',flush=True)
    payload = lower()
    samples = cleared = 0
    blocked = {}
    # Check the plate, upper shell and branch block once at each roll.
    # The wheel turns with the plate. Its own mesh is checked in ring.py.
    wheel = Tree([q for q in parts(ring.SUB) if q.piece.page in rotor])
    upper = Tree([q for q in elbow.moving(0) if elbow.group(q)==0]
                 +shells.upper()+lines_fit.HEAD[2:])
    for roll in ROLLS:
        R = kit.turned(O,Z,roll)
        assert not (hit:=contact(upper,shoulder,R)),(roll,hit)
        for lift in range(0,131,5):
            A = after(kit.turned(CENTRE,X,lift),after(RAISE,R))
            assert not (hit:=contact(upper,body,A)),(roll,lift,hit)
            assert not (hit:=contact(wheel,body,A)),(roll,lift,hit)
    for bend in range(0,141,5):
        T = elbow.pose(bend)
        arm = Tree([q for q in elbow.moving(bend) if elbow.group(q)!=0]+ram.moving(bend)+list(covers.moving(bend)))
        fore = Tree(payload+[q for q in plumbing(bend)
                             if q.key not in {p.key for p in lines_fit.HEAD}])
        if bend<=100:
            mast = Tree(lines_fit.armour.mast_heads())
            assert not (hit:=contact(fore,mast,T)),(bend,hit)
        for roll in ROLLS:
            if roll<0 and bend>125:
                continue
            R = kit.turned(O,Z,roll)
            assert not (hit:=contact(arm,shoulder,R)),(bend,roll,hit)
            for group in (fore,digits):
                assert not (hit:=contact(group,shoulder,after(R,T))),(bend,roll,hit)
            for lift in range(0,131,5):
                A = after(kit.turned(CENTRE,X,lift),after(RAISE,R))
                B = after(A,T)
                hit = contact(arm,body,A) or contact(fore,body,B) or contact(digits,body,B)
                # Pass the specified straight raise and separate deep folds.
                # Preserve witness pairs for rejected simultaneous commands.
                if hit:
                    assert not (roll==0 and (bend<=100 or lift==0)
                                or roll<0 and lift==0 or bend==0),(bend,roll,lift,hit)
                    blocked[bend,roll] = lift,hit
                    break
                cleared += 1
            samples += 1
        if bend in (0,100,125,140):
            print('Bend',bend,samples,flush=True)
    assert samples==255
    # Optional complete list of first contacts for the control designer.
    for key in (blocked if '--contacts' in sys.argv else ((100,50),(110,0),(140,0))):
        print('Blocked (bend, roll), raise and parts:',key,blocked[key],flush=True)
    print('Raise samples clear:',cleared,'paths stopped:',len(blocked),flush=True)


def swept_gap(faces, hand, start, end, wall):
    """Signed box expansion at contact with a translating surface, in metres.

    A triangle swept along a line is a prism. Separating axes are the
    box normals, prism face normals and edge cross products. Dividing
    by the axis one-norm gives the same cubic clearance as gap().
    A fan includes all of a concave face, conservatively filling recesses.
    """
    shift = F.M.sub(end,start)
    centre = F.mid(wall)
    extent = F.M.sub(wall[1::2],centre)
    dot, cross = F.M.dot, F.M.cross
    closest = math.inf
    for face,*_ in faces:
        points = [F.M.sub(add(F.world(hand,p),start),centre) for p in face]
        for j in range(2,len(points)):
            tri = points[0],points[j-1],points[j]
            edges = [F.M.sub(tri[i],tri[i-1]) for i in range(3)]
            axes = [X,Y,Z,cross(*edges[:2])]
            axes.extend(cross(edge,shift) for edge in edges)
            axes.extend(cross(edge,d) for edge in edges+[shift] for d in (X,Y,Z))
            distance = -math.inf
            for axis in axes:
                norm = sum(map(abs,axis))
                if not norm:
                    continue
                projected = [dot(axis,p) for p in tri]
                step = dot(axis,shift)
                reach = dot(tuple(map(abs,axis)),extent)
                separation = max(min(projected)+min(step,0),-max(projected)-max(step,0))
                distance = max(distance,(separation-reach)/norm)
            closest = min(closest,distance)
    assert math.isfinite(closest)
    return closest


def travel(body):
    # Payload only. The A5 tooling stays on the yoke.
    load = (head(True)+shells.upper()+elbow.moving(0)+ram.moving(0)
            +lower(True)+plumbing(0)+glove('bar'))
    moving = Tree(load)
    hall = list(F.open_hall())
    # Index about the station, then tilt. The horizontal radius bounds
    # all yaw angles. Pitch is applied only after locking yaw.
    radius = max(math.hypot(e,f) for q in load for e,f,h in corners(box(q)))
    assert radius<F.FULL-.83
    yaw = (-radius,radius,moving.lo[2],moving.hi[2],-radius,radius)
    assert min(gap(span(yaw,F.STATION,F.STATION),w) for _,w in hall)>.02
    for hand in (-1,1):
        for angle in range(16):
            R = kit.turned(O,Y,-angle)[0]
            pitch = bounds((hand*x,z,-y) for x,y,z in
                           (kit._mv(R,p) for p in corners(box(moving))))
            assert min(gap(span(pitch,F.STATION,F.STATION),w) for _,w in hall)>.02
        path = F.legs(hand)
        envelopes = [(q.key,bounds(F.world(hand,p) for p in corners(box(q))),q.faces)
                     for q in load]
        for n,faces in F.M.tie_parts().items():
            faces = list(faces)
            envelopes.append((n,bounds(F.world(hand,p) for face,*_ in faces for p in face),
                              lambda faces=faces: faces))
        robot = list(F.robot(hand))
        least = (99.,)
        region = bounds(p for _,b,_ in envelopes for p in corners(b))
        for i,(a,z) in enumerate(zip(path,path[1:])):
            near = [(k,w) for k,w in hall+robot if gap(span(region,a,z),w)<.3]
            for n,b,surfaces in envelopes:
                sweep = span(b,a,z)
                for k,w in near:
                    distance = gap(sweep,w)
                    if distance <= .002:
                        distance = swept_gap(surfaces(),hand,a,z,w)
                        print('Swept faces',hand,n,k,i,distance,flush=True)
                    least = min(least,(distance,n,k,i))
        assert least[0]>.002,least
        at = F.receiver(hand)
        lift = (at[0]-.9,at[0]+.9,.01,17.50,21.,22.23)
        assert min(gap(span(b,at,at),lift) for _,b,_ in envelopes)>1
        # At entry, the rack's half and its carrier intentionally enclose
        # the ball. A6 tests the bore, liner, neck and screw seats separately.
        targets = [(q.key,box(q)) for q in load if q.piece.page!="ball" and q.key!="AR-152"]
        targets.append(('neck',F.payload()['neck']))
        clearance = min((gap(b,v),sign,stage,k,n)
                         for sign in (-1,1) for stage,k,b in rack.transport(hand,sign)
                         for n,v in targets)
        assert clearance[0]>.001,clearance
        print('Flight',hand,least,'rack',clearance,flush=True)
    # The two final strokes share arm coordinates on the symmetric chest.
    # Test both design sides, including any differences in fixed neighbours.
    for hand in (-1,1):
        turn = tuple(tuple((hand if i==0 else 1)*v for v in row) for i,row in enumerate(FLIGHT[0]))
        for i in range(131):
            off = (0,6.50-i*.05,-F.D)
            p = add((hand*CENTRE[0],0,CENTRE[2]),kit._mv(turn,off))
            assert not (hit:=contact(moving,body,(turn,p))),(hand,'advance',i,hit)
        for i in range(96):
            off = (0,0,-F.D*(1-i/95))
            p = add((hand*CENTRE[0],0,CENTRE[2]),kit._mv(turn,off))
            assert not (hit:=contact(moving,body,(turn,p))),(hand,'seat',i,hit)


if __name__=='__main__':
    body = Tree(list(fixed()))
    travel(body)
    check_motion(body)
