#!/usr/bin/env python3
"""Probe the inserted stock against the arm at its working bends."""
import math

import tray
import cooler
import wrist
import kit
import bone
import ring
import elbow
import ram
import shells
import frame_fit as fit
import armour_fit as armour
import services_fit as service
import lines
import lines_move
from wrist import sub, X, Y, Z
from frame_fit import gauge, parts
from armour_fit import clash

STOCK = parts(lines.SUB)
HEAD = [q for q in STOCK if q.piece.page in ('entry','feed','upper','coils')]
ARM = [q for q in STOCK if q.piece.page in ('boots','tails','seal','cuffs','collets','anchors','neck')]
LOWER = [q for q in STOCK if q.piece.page in ('ways','lower','branches','cap','drums')]
LINK = [q for q in STOCK if q.piece.page=='fair']
# Held at 90 degrees, the first twelve fittings are on the rails before
# the rear spine. Later parts may legitimately obstruct the four tools.
EARLY = [q for q in shells.parts(['guard'])
         if q.piece.page in ('clamp','clampbars','clampbolts')]
INSTALLED = parts(tray.SUB)+parts(cooler.SUB)+parts(wrist.SUB)


def carriage(bend):
    for q in STOCK:
        pg=q.piece.page
        if pg not in ('slides','takeup','locks') and not pg.startswith('shoe'):
            continue
        shoe=pg.startswith('shoe') and '@' not in q.key
        n = (int(q.key[3:])-365)%2 if shoe else int(q.key[-1])
        if q.key.startswith('AR-377-B@'):
            yield gauge(q.key,lines.follower(int(pg[-1]),n,bend))
        elif pg=='takeup':
            yield gauge(q.key, lines.spring(n,bend))
        else:
            i = int(pg[-1]) if shoe else 1
            dx=lines.anchor(i,bend)[n]-lines.anchor(i,0)[n]
            yield q.moved((dx,0,0))


def pose(a):
    ctx = elbow.moving(a)+ram.moving(a)+shells.upper()
    if a <= 100:ctx += armour.mast_heads()
    return (service.local_at(a,ctx) + fit.FRAME + shells.forearm(.580) + [service.PAD],
            service.local_at(a, HEAD + [q for q in ARM if q.hi[2]>-3]) +
            [q for q in ARM if q.hi[2]<-3] + LOWER + list(carriage(a)) +
            service.local_at(a,[q.moved(elbow.carrier(a)) for q in LINK]))


def check_elbow(a):
    ctx, rigid = pose(a)
    clash(rigid,ctx+INSTALLED,'fittings %d'%a)
    for i,q in enumerate(rigid):
        clash([q],rigid[:i],'track %d'%a)
    near=ctx+rigid
    for i in range(3):
        segments=[kit._Wall(g,'line'+str(i)) for g in kit.pipe(lines.run(i,a),lines.RADII[i])]
        clash(segments,near+INSTALLED,'flex %d'%a,budget=100)
        near += segments
    if a==90:
        for x in (-.272,-.215,.215,.272):
            tool=gauge('driver '+str(x),[kit.rod((x,-.396,-3.780),(0,-1,0),.48,.010)])
            clash([tool],near[len(ctx):]+fit.FRAME+EARLY+[service.PAD],'rear access')
        for p in shells.parts(['guard']):
            for d in kit._steps([p.turn(x) for x in p.piece.way]):
                clash([p],near[len(ctx):],'shell approach',d)
            if p.key=='AR-726':
                # From either side, under the lower track and past all three lines.
                for j in range(-40,41):
                    clash([p],near[len(ctx):],'draw plate slide',(.020*j,-.022,0))
    if a in (0,90,140):
        print(a,'degrees',len(fit.seen),'clashes so far',flush=True)


def by_number(key,stock=STOCK):
    return next(q for q in stock if q.key==key)


def profile():
    """Angled seats, sampled curvature and matching rolling planes."""
    low=[1,1,1]
    tracks=[by_number('AR-361@'+str(k)) for k in range(2)]
    for a in range(141):
        for i,(cut,radius) in enumerate(zip(armour.CUTS,lines.RADII)):
            path=lines.run(i,a)
            assert abs(armour.total(path)-cut)<1e-6
            for p,q,r in zip(path,path[1:],path[2:]):
                u,v=kit._unit(sub(q,p)),kit._unit(sub(r,q))
                cosine=kit._dot(u,v)
                assert cosine>0
                sine=math.sqrt(max(0,1-cosine*cosine))
                if sine>1e-6:
                    low[i]=min(low[i],math.dist(p,r)/(2*sine))
            # The upper saddle fills the inside of the quarter turn, its twin
            # on the lower track lies along the run from the lower shoe.
            y,x=lines.TRACKS[i],lines.COMB[i]+.084
            for k in range(2,10):
                dx,dz=-math.cos(k*math.pi/18),-math.sin(k*math.pi/18)
                assert min(math.dist(p,(x+.084*dx,y,-3.411+.084*dz)) for p in path)<1e-8
                rim=(x+(.084-radius)*dx,y,-3.411+(.084-radius)*dz)
                assert abs(tracks[0].depth(rim))<1e-7
            for e in (-.149,-(x+.149)/2,-x):
                if e < lines.anchor(i,a)[1]:
                    continue  # near full bend the shoe itself carries it here
                assert any(abs(p[2]+3.831)<1e-9 and abs(q[2]+3.831)<1e-9
                           and min(p[0],q[0])<=e<=max(p[0],q[0]) for p,q in zip(path,path[1:]))
                assert abs(tracks[1].depth((e,y,-3.831-radius)))<1e-7
            for n,c in enumerate(lines.anchor(i,a)):
                y,t=lines.TRACKS[i],lines.LEVEL[n]
                if i!=1:
                    lines.follower(i,n,a)  # fitted between solid height and free length
                # Contact at all 21 stations on the circular shoe.
                for k in range(21):
                    b=k*math.pi/20
                    dx,dz=lines.SIDE[n]*math.sin(b),math.cos(b)
                    q=(c+.084*dx,y,-t+.084*dz)
                    assert min(math.dist(p,q) for p in path)<1e-8
                    shoe=by_number('AR-'+str(365+2*i+n))
                    rim=shoe.put(((.084-radius)*dx,y,(.084-radius)*dz))
                    assert abs(shoe.depth(rim))<1e-7
                # The square pin and its four corners stay inside the slot.
                x=lines.anchor(1,a)[n]
                assert .080<abs(x)-.012 and abs(x)+.012<.560
                for h in (-.006,.006):
                    for v in (-.006,.006):
                        assert shoe.depth(shoe.put((x-c+h,y,v)))<1e-8
    assert all(v+1e-8>=target for v,target in zip(low,(armour.PORT,armour.PORT,armour.BORE)))
    print('141 positions, fixed cuts, axle slots, six shoes and three saddles of 84 mm. Tightest bends in mm',
          [round(v*1000,2) for v in low],flush=True)


def dry():
    shell=parts(bone.SUB)+parts(ring.SUB)
    clash(HEAD,shell,'gland',budget=500)
    # The elastomer lips seat on opposite plate faces. Probe out to 22 mm
    # radius all round the new bore, through the full plate thickness.
    plate=bone.outer.placed[0]
    boot=by_number('AR-351')
    for j in range(72):
        b=math.radians(5*j)
        def point(e,r):
            return e,.080+r*math.sin(b),-1.125+r*math.cos(b)
        for e in (.130,.150):
            assert abs(plate.depth(point(e,.009)))<1e-7
            assert abs(boot.depth(point(e,.009)))<1e-7
        for i in range(20):
            e=.1305+i*.001
            assert plate.depth(point(e,.0069))<0
            for r in (.0071,.010,.015,.022):
                assert plate.depth(point(e,r))>0
    # Collapse the inner lip during insertion. The shank passes through
    # the bore with a temporary 0.2 mm squeeze on radius.
    shank=gauge('grommet pilot',[kit.rod((.128,.080,-1.125),X,.024,.0068)])
    for j in range(51):
        clash([shank],shell,'grommet approach',(.001*j,0,0))
    clamps=[p for p in shell if p.key=='AR-176']
    assert len(clamps)==5
    for i,c in enumerate(clamps):
        assert abs(c.depth(lines.breakout(i)[-1]))<1e-8
    # The upper lead is on axis by the post. Only the contacts and
    # branch block turn as rigid bodies. The circular cable twists.
    for roll in range(-20,61,5):
        clash([q.moved(kit.turned((0,0,0),Z,roll)) for q in HEAD[2:]],
              shell,'roll connectors')
    print('Gland and bore, five contacts, 17 roll stations.',flush=True)


def tools():
    base=elbow.moving(0)+ram.moving(0)+fit.FRAME+[service.PAD]
    rigid=HEAD+ARM+LOWER+list(carriage(0))+LINK
    for q in rigid:
        if q.piece.page in ('anchors','boots','collets','cuffs','neck','slides','drums'):
            for d in kit._steps([q.turn(v) for v in q.piece.way]):
                clash([q],base,'rigid entry',d)
        if q.piece.page in ('upper','lower','ways'):
            for j in range(43):
                clash([q],base,'block and rail approach',(0,-.010*j,0))
    for q in rigid:
        if q.piece.page!='tails':
            continue
        x,y,z=q.off
        # The head and ring come in together before push-on hoses.
        socket=gauge('tail driver',[kit.rod((x,y-.119,z),Y,.116,.022,.018)])
        near=base+[u for u in rigid if u.piece.page not in ('cuffs','tails')]
        for j in range(31):
            for part in (q,socket):
                clash([part],near,'M24 entry',(0,-.004*j,0))
        # Two-part crimp head on the seated cuff. All four must fit
        # before either mast coupling enters. The jaws move sideways.
        jaw=gauge('swage',[kit.rod((x,y-.032,z),Y,.016,.023,.016)])
        clash([jaw],base+rigid,'cuff tool')
        # Bores and positive 24 mm engagement at each end.
        host=next(p for p in base if p.key==('AR-264' if z>-3 else 'AR-336')
                  and abs((p.lo[0]+p.hi[0])/2-x)<1e-6)
        for j in range(24):
            depth=y+.0005+j*.001
            assert host.depth((x+.0119,depth,z))<0
            assert host.depth((x+.0121,depth,z))>0
            assert q.depth((x+.0119,depth,z))>0
            assert q.depth((x+.0069,depth,z))<0
    # Face pins key into the cap, while the 12 mm square turns freely
    # inside its circular relief as the M8 retainer winds along the stud.
    for q in rigid:
        if q.piece.page!='locks':
            continue
        for x in (-.008,.008):
            assert q.depth(q.put((x,-.571,0)))<0
            assert q.depth(q.put((x,-.569,0)))>0
        for degree in range(0,360,5):
            a=math.radians(degree)
            assert q.depth(q.put((.0085*math.cos(a),-.564,.0085*math.sin(a))))<0
    bridge=by_number('AR-360-F')
    for side in (-1,1):
        # Only 0.5 mm radial clearance at the two bridge throats.
        path=lines.run((side+1)//2,0)
        for j in range(53):
            z=-1.974-j*.001
            centre=(side*.014,-.560,z)
            assert any(math.dist(a,b)+1e-9>=math.dist(a,centre)+math.dist(centre,b)
                       for a,b in zip(path,path[1:]))
            assert abs(side*.05-centre[0])-.012-.021>=.00299
            if 0<j<52:
                assert bridge.depth((side*.0264,-.560,z))<0
                assert bridge.depth((side*.0266,-.560,z))>0
    # Each steel tool must actually pass through the lower shoes.
    for q in carriage(90):
        if q.key not in ('AR-366','AR-368','AR-370'):
            continue
        for x in (-.272,-.215):
            y=(q.lo[1]+q.hi[1])/2
            assert q.depth((x+.0109,y,-3.780))<0
            assert q.depth((x+.0111,y,-3.780))>0
    print('Rigid entries, four M24 seats, 31 ring-driver stations per tail,'
          ' four cuff jaws, two stem lanes and six rear windows.',flush=True)


def check():
    kit._turn()
    service.stock([(lines.SUB,1)])
    dry()
    tools()
    profile()
    lines_move.check()
    fit.isolation()
    for a in range(0,141,5):
        check_elbow(a)
    assert not fit.seen,fit.seen
    print('29 elbow bends, mast noses to 100 degrees, four rear drivers at 90.',flush=True)
    lines.restraints.check()


if __name__=='__main__':
    check()
