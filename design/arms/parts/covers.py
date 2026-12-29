"""Removable skins. The kit owns the installed profiles, AF2 also shows them spread."""
import math
import kit
import pauldron as paul
from frame_fit import gauge
from elbow import A, B, axial, pose, carrier

def arc(c, span, angles, inside, outside):
    a, b = angles
    n = math.ceil((b-a)/6)
    def p(r, i):
        t = math.radians(a+(b-a)*i/n)
        return c[1]+r*math.cos(t), c[2]+r*math.sin(t)
    sectors = [kit.prism([p(inside,i), p(outside,i), p(outside,i+1), p(inside,i+1)],
                      'x', *span) for i in range(n)]
    faces = [f for i,g in enumerate(sectors) for j,f in enumerate(g.faces)
             if not (j==2 and i or j==4 and i<n-1)]
    u,v = map(math.radians,angles)
    def depth(p):
        x,y,z = p[0],p[1]-c[1],p[2]-c[2]
        r = math.hypot(y,z)
        ends = (z*math.cos(u)-y*math.sin(u), y*math.sin(v)-z*math.cos(v))
        return min(x-span[0],span[1]-x,r-inside,outside-r,
                   (max if b-a>180 else min)(ends))
    return [kit._hull([p for f in faces for p in f],depth,faces)]


def elbow_shapes(bend, opened=False, spread=False):
    """New parts only, separately attached to the three moving frames."""
    link = carrier(bend)
    for s in (1,-1):
        def span(a,b):
            return sorted((s*a,s*b))
        for c, motion in ((A, (kit.I3,(0,0,0))),(B,pose(bend))):
            band = arc(c,span(.241,.512),(-90,90),.238,.247)
            # Two spring saddles, rooted at the front of the pressing.
            for x in (.257,.432):
                r = .164 if spread else .158
                band += arc(c,span(x,x+.026),(-104,104),r,r+.004)
                band += arc(c,span(x,x+.026),(-18,18),.161,.240)
            yield gauge('AR-265',band).moved((0,.58*opened,0)).moved(motion)
            cap = [axial(c,*span(.646,.660),.158,.105,48),
                   axial(c,*span(.660,.670),.158,0,48),
                   axial(c,*span(.670,.681),.108,0,48)]
            yield gauge('AR-268',cap).moved((s*1.35*opened,0,0)).moved(motion)
        bridge = [axial(c,*span(.631,.641),.217,.106,48) for c in (A,B)]
        bridge += [kit.box(*span(.631,.641),-.017,.417,-3.25,-2.75)]
        bores = [axial(c,*span(.628,.644),.106,0,48) for c in (A,B)]
        yield gauge('AR-267',bridge,bores).moved((s*.93*opened,0,0)).moved(link)
    guard = []
    for c, d in ((A,1),(B,-1)):
        guard += arc(c,(-.234,.234),sorted((-45*d,-5*d)),.271,.279)
        for s in (1,-1):
            guard += arc(c,sorted((s*.112,s*.234)),sorted((-5*d,90*d)),.271,.279)
    guard += [kit.box(-.234,.234,.391,.398,-3.063,-2.937)]
    for s in (-1,1):
        def jaw(a,b,f,g):
            return kit.box(*sorted((s*a,s*b)),f,g,-3.021,-2.979)
        u = .022 if spread else 0
        guard += [jaw(.175,.235,.380,.394), jaw(.175,.180,.279,.382),
                  jaw(.230+u,.235+u,-.121,.382),jaw(.211+u,.234+u,-.121,-.115),
                  jaw(.230,.235+u,.380,.394)]
    yield gauge('AR-266',guard).moved((0,1.49*opened,0)).moved(link)


def shoulder_shapes(splay=18.5):
    for start,end in ((-28,-15),(195,208)):
        # End shoes grip the existing hoop edges for three degrees.
        lip = paul.sector(1.979,2.591,start,end,.951,.963,3)
        a,b = (-15,-12) if start < 0 else (192,195)
        for x in (1.95,2.59):
            lip += paul.sector(x,x+.03,start,end,.883,1.02,3)
            lip += paul.sector(x,x+.03,a,b,.879,.883,1)
            lip += paul.sector(x,x+.03,a,b,1.020,1.024,1)
            lip += paul.sector(x,x+.03,*((-16,-15) if start<0 else (195,196)),.879,1.024,1)
        yield gauge('AR-697',lip)
    for q in paul.motors((splay-15,0,0)):
        if q.key == 'AR-135':
            # Slit on the switch side, with a 32 mm clear lane for AR-139.
            sleeve = kit.rod((0,0,.438),(0,0,1),.165,.079,.070,m=48)
            cut = kit.box(-.016,.016,.065,.082,.43,.61)
            yield gauge('AR-147',[sleeve],[cut]).moved((q.rot,q.off))


pages, P = [], []
elbow = list(elbow_shapes(0))
shoulder = list(shoulder_shapes())


def page(code, number, title, action, see, job, joint, holds, approach, **options):
    pages.append(kit.Page(code, title, action, 'robot', action.capitalize()+' '+title.lower(), see))
    key = 'AR-'+str(number)
    first = next(q for q in elbow+shoulder if q.key == key)
    p = kit.Piece(key, title, code, first.piece.add, job, joint, holds,
                  cut=first.piece.cut, way=[approach], mat='dark',
                  made='lined moulded plastic', **options)
    P.append(p)
    return p


guard = page('E1',266,'Twin gear guard','spread',
    'Both returns behind the links', 'Screens both front gear pairs',
    'Hook both AR-255 backs and seat the nose pads', 'Lift until both hooks close',
    (0,.60,0),carry='two-hand')
shell = page('E2',265,'Drum half shells','snap',
    'Both saddles over centre on each waist', 'Closes the four drum waists',
    'Two lined 208 degree saddles on AR-259', 'Hands until both jaws close',
    (0,.32,0),mirror='x',at=[(0,0,0),(0,0,-.5)],carry='two-hand')
plate = page('E3',267,'Oval cheeks','slide',
    'Both plates supported on the lift', 'Follows the two axle centres',
    'Floats on AR-261 between shoulders and keepers', 'Lift pads through both caps per side',
    (.18,0,0),mirror='x',carry='two-hand')
cap = page('E4',268,'Keeper caps','press',
    'Four buttons bottomed before unloading pads', 'Captures the floating cheeks',
    'Lined socket over 14 mm of AR-261', 'Hand until the lip grips',
    (.18,0,0),mirror='x',at=[(0,0,0),(0,0,-.5)])
sleeve = page('S1',147,'Guide sleeves','wrap',
    'All three splits clear the switch strips', 'Shields stationary guides',
    'Lined wrap on AR-135 opposite AR-139', 'Hand until the split closes',
    (0,-.17,0))
sleeve.made = 'chrome faced lined plastic'
sleeve.placed = [kit.Placed(sleeve,q.off,q.rot) for q in shoulder if q.key==sleeve.pn]
lip = page('S2',697,'Drum extensions','clip',
    'Both shoes home on each end', 'Extends the open drum',
    'Three degree shoes on AR-671 and AR-673', 'Hands until both shoes grip',
    paul.v(0,-.259*.22,-.966*.22),around=(2,paul.point(2.285,0,14.4),paul.v(0,0,1)),carry='two-hand')
SUB = kit.Sub('covers','Removable covers',(147,697),(-2,2,-2,2,-4,2),pages,P)


def moving(bend):
    for p in P[:4]:
        for q in p.placed:
            if p in (guard,plate):
                yield q.moved(carrier(bend))
            elif q.hi[2] < -3:
                yield q.moved(pose(bend))
            else:
                yield q


def installed(splay):
    yield from lip.placed
    for q in paul.motors((splay-15,0,0)):
        if q.key=='AR-135':
            yield kit.Placed(sleeve,q.off,q.rot)


if __name__=='__main__':
    kit.main(SUB)
