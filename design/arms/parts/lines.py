#!/usr/bin/env python3
"""A3f. Lower-arm services in the straight arm, (out, forward, -t), metres.
The flexible stock is shown installed. lines_fit exercises the moving shapes.
"""
import math
from functools import lru_cache
import kit
import elbow
import frame
import armour_fit as loops
import lines_wrist as restraints
from motor import O, X, Y, Z, Kitbag
from kit import rod, box, Page, Sub
from wrist import add, scale

P = Kitbag()
pages = []


def page(key, title, control, tell, see, kind='build', extra=0):
    where='arm bench' if key=='entry' else 'arm mast'
    pages.append(Page(key,title,control,where,tell,see,kind=kind,extra=extra))


def item(n, title, page, shapes, job, lock, support, **kw):
    return P.add('AR-'+str(n),title,page,shapes,job,lock,support,**kw)


def direction_shapes(path, radius, bore=0):
    # Rounds on the outside, a continuous lumen on the inside (the cut
    # is applied to the whole hose, not to a set of capped tubes).
    return dict(add=kit.pipe(path,radius,m=10),cut=kit.pipe(path,bore,m=8) if bore else [])


def sleeve(y, z, r, inner, length):
    return rod((0,y,z),Y,length,r,inner)


def breakout(i):
    # The five insulated tails remain part of the one stripped loom.
    f=-.043+.021*i
    return loops.ease([(.205,.045+.002*(i-2),-1.040),(.205,.045+.002*(i-2),-1.030),
                       (.182,f,-1.017),(.182,f,-1.005)],.006)


def loom():
    # Leave both rings and their tools clear. A short grommet protects
    # the return through the outer plate. The axial lead twists inside
    # the roll post. End the two pairs at the dry contacts behind AR-264.
    page('entry','Gland return','press','Fit the wire grommet under the box.',
         'Both flanges sit against the side plate')
    item(351,'Return grommet','entry',[
        rod((.128,.080,-1.125),X,.024,.007,.005),
        rod((.128,.080,-1.125),X,.002,.010,.005),
        rod((.150,.080,-1.125),X,.002,.010,.005)],
        'Protect the gland lead through the outer plate','Snap lips','Inside lip',
        way=[(.05,0,0)],mat='rubber',made='rubber',carry='pocket',apart=(.26,0,0))
    page('feed','Through the roll post','draw','Thread the forearm lead through the post.',
         'The lower end reaches the cable elbow')
    item(352,'Roll lead','feed',kit.pipe(ROLL,.005)+[
         seg for i in range(5) for seg in kit.pipe(breakout(i),.0009,m=8)],
         'Carry power and data through the rotating joint','Front gland and crimp block',
         'Draw cord through the hollow post',mat='copper',made='copper in rubber',apart=(.23,0,0))
    page('upper','Valve branch block','plug','Press the upper block into the lower bone.',
         'Two polarised pairs face the valve holes')
    item(353,'Valve branch block','upper',[
        rod((0,-.107,-2.30),Y,.123,.034),
        rod((0,0,-2.276),Z,.019,.013)],
        'Split the control pairs from the hand and tray bus','Crimp onto the roll lead',
        'Cord through the bend',mat='dark',made='potted copper contacts in plastic',
        cut=[sleeve(-.108,-2.30,.025,0,.035)] + [rod((s*.021,y,-2.287),Z,.024,.0018)
             for s in (-1,1) for y in (-.021,.006)] + [rod((0,0,-2.274),Z,.018,.005)],
        ready='Five-pole sealed crimp junction',carry='pocket',apart=(-.18,.14,0))
    page('coils','Isolation contacts','crimp','Connect both valve contact pairs.',
         'Four tails flush at the manifold face')
    for side, tag in ((1,'a'),(-1,'b')):
        for x, n in ((.044,354),(.056,355)):
            route = coil(side,x)
            item(str(n)+'@'+tag,('Inner' if n==354 else 'Outer')+' valve lead','coils',
                 kit.pipe(route,.00175,m=8),
                 'Feed a 24 V spring-return coil','Crimp recess and coil pin',
                 'Draw leader in the dry hole',mat='copper',made='copper in rubber',
                 carry='pocket',apart=(side*(.13 if n==354 else .20),0,.05))
    page('lower','Tray and hand junction','seat','Press the lower block into the eye.',
         'Two separate sockets face the wrist')
    item(356,'Wrist branch block','lower',[
        rod((0,-.107,-3.705),Y,.123,.043)],
        'Split the tray circuits from the hand bus','Crimp the branch ends into the block',
        'Cord in the frame bore',mat='dark',made='potted copper contacts in plastic',
        cut=[sleeve(-.108,-3.705,.025,0,.028)] + [rod((x,y,-3.75),Z,.019,.008) for x,y in ((0,0),(.018,.004))],
        ready='Sealed two-way distribution block',carry='pocket',apart=(-.28,.05,0))
    page('branches','Two dry leads','latch','Latch both service leads.',
         'One tail in the flange and one at the rear of the tray socket')
    for n,title,path in ((357,'Wrist feed',HAND),(358,'Tray feed',TRAY)):
        item(n,title,'branches',kit.pipe(path,.008),
             'Feed the '+('hand' if n==357 else 'tray')+' from the dry junction',
             'Keyed crimp sockets','Draw cord through the eye',mat='copper',
             made='copper in rubber',apart=((n-357.5)*.34,.27,0))
    page('anchors','Branch anchors','drive','Press the two collars over the branch blocks.',
         'The drivers stop at the shoulder marks')
    for suffix,z,r,h in [('C',-2.30,.080,.034),('D',-3.705,.067,.043)]:
        item('359-'+suffix,('Upper' if suffix=='C' else 'Lower')+' block collar','anchors',[
             sleeve(-.107,z,r,h,.022)],
             'Stop the junction moving under cable pull','Bond to the dry bore and block',
             'Tubular driver',way=[(0,-.36,0)],mat='ivory',made='plastic',
             tool='sleeve driver',carry='two-hand',apart=(.26,-.10,0))
    item('359-E','Hand ferrule','anchors',[rod((0,0,-4.268),Z,.036,.010,.008)],
         'Splice the hand lead at the wrist','Swage each half separately',
         'End of wrist feed',mat='steel',made='brass',tool='crimp press',
         carry='pocket',apart=(.10,.06,0))
    item('359-F','Tray ferrule','anchors',[sleeve(.130,-4.143,.010,.008,.021)],
         'Anchor the tray wiring at the contact block','Crimp and bond to the contact block',
         'End of tray feed',at=[(.018,0,0)],mat='steel',made='brass',tool='crimp press',
         carry='pocket',apart=(.14,.08,0))
    page('collets','Trunk sockets','bond','Secure both collets inside the blocks.',
         'The split mouths face the rear')
    page('boots','Cable entry boots','press','Seat both boots in the cable bores.',
         'The narrow end of each cone projects behind the plate')
    for tag,y,z,r,reach in [('upper',-.360,-2.30,.080,.287),('lower',-.300,-3.705,.067,.220)]:
        item('359-'+('A' if tag=='upper' else 'B'),tag.title()+' cable boot','boots',[
             sleeve(y,z,r,.020,.018),sleeve(y-.005,z,r+.009,.020,.005),
             rod((0,y-.038,z),Y,.033,.026,.020,r2=.044)],
             'Spread the cable load around the bore','Ribbed press fit',
             'Engaged rubber sleeve',way=[(0,-.050,0)],mat='rubber',made='rubber',
             carry='two-hand',apart=(-.25,-.08,0))
        item('360-A@'+tag,'Trunk collet','collets',[
             sleeve(y+reach-.034,z,.025,.020,.034)],
             'Protect the bare ends of the trunk','Bond the solid end into the block',
             'Tapered mandrel',mat='steel',made='brass',carry='pocket',
             cut=[box(.019,.026,y+reach-.035,y+reach-.005,z-.0006,z+.0006)],
             way=[(0,-.32,0)],tool='mandrel',apart=(.25,0,0))


# Reel coordinates are the forearm's, even while it is bent.
# The lower rail is the upper rail turned end-for-end about the guide pin.
LEVEL = (3.579,3.747)
TRACKS = (-.495,-.548,-.443)
RADII = (.012,.012,.020)
COMB = (-.05,.05,0)
SIDE = (1,-1)
# Above the upper track: centre of the three quarter turns, and the end of the
# saddles. Turned over on the lower track they stop short of the heel pad.
CORNER, SADDLE_END = .168, .149


@lru_cache(None)
def anchor(index,bend):
    _,_,path = loops.feed(index,bend)
    return max(p[0] for p in path)-.084,min(p[0] for p in path)+.084


def at_track(k, solids):
    return kit._put(solids,kit.turned(O,Y,180*k,(0,0,-LEVEL[k])))


def saddles():
    """Three quarter saddles on one arm of the track, in the track's own axes.
    On the upper track they turn the lines from the comb to the upper shoe.
    The same casting end for end at the lower track lies along the lower runs.
    """
    def slab(x, f, r, d, lo, hi):
        c = x+.084
        first = math.degrees(math.asin((CORNER-SADDLE_END)/d))
        arc = [first]+[a for a in range(10,91,10) if a>first+1]
        edge = [(c-d*math.cos(math.radians(a)),CORNER-d*math.sin(math.radians(a))) for a in arc]
        return kit.prism(edge+[(.150,CORNER-d),(.150,SADDLE_END)],"y",f+lo,f+hi)
    # The arm is a flat plate between the cable shoes and the lane by which
    # AR-726, the rear draw plate, still slides in behind the lower track.
    out = [box(.100,.156,-.4185,-.4085,.008,SADDLE_END),
           box(.106,.150,-.562,-.4085,.110,SADDLE_END)]
    for x,f,r in zip(COMB,TRACKS,RADII):
        d = .084-r
        out += [slab(x,f,r,d,-r-.002,r+.002),
                slab(x,f,r,d+.006,-r-.002,-r), slab(x,f,r,d+.006,r,r+.002)]
    return out


def track_hardware():
    page('ways','Take-up tracks','bond','Bond both tracks to the eye.',
         'Both mast shoes pinned and loaded at 0°, both track feet flat')
    # One machined T groove and anchor stud on each cantilever. The flat
    # root touches AR-331 behind the rail bolts. The open end faces centre.
    for k in range(2):
        t = LEVEL[k]
        item('361@'+str(k),'Take-up track','ways',at_track(k,[
             box(.071,.608,-.416,-.386,-.010,.010),
             box(.100,.153,-.386,-.300,-.010,.010),
             rod((.581,-.416,-.013),Y,.030,.021)]+saddles()),
             'Hold the travelling line return and turn the lines onto it','Bonded foot against AR-331',
             'Clamped against the eye',cut=at_track(k,[
                 box(.070,.581,-.4092,-.3938,-.0072,.0072),
                 box(.074,.078,-.407,-.396,.007,.0088),
                 rod((.581,-.417,-.013),Y,.024,.018,.006),
                 box(.070,.565,-.417,-.404,-.0042,.0042)]),
             carry='two-hand',mat='frame',made='aluminium',apart=(SIDE[k]*.30,.14,0))
    page('slides','Travelling pins','slide','Slide the pins into the tracks.',
         'Both heels sit behind the lips')
    for k in range(2):
        x=anchor(1,0)[k]
        item('362@'+str(k),'Travelling pin','slides',[
             box(-.012,.012,-.409,-.394,-.007,.007),
             box(-.011,.011,-.418,-.409,-.004,.004),
             box(-.006,.006,-.567,-.418,-.006,.006),
             rod((0,-.575,0),Y,.008,.004)],
             'Carry the three shoes on a square shaft','T foot in track',
             'Slide from the inner end',at=[(x,0,-LEVEL[k])],
             way=[(-x,0,0)],mat='steel',carry='pocket',apart=(SIDE[k]*.08,-.13,0))
    page('takeup','Return springs','wind','Wind each spring and bond the folded tab to the sliding T head.',
         'Both folded tabs bonded to the outer faces of the sliding T heads')
    for k in range(2):
        strip=item('363@'+str(k),'Take-up spring','takeup',spring(k,0),
             'Pull the pin away from centre as the arm straightens',
             'Folded tab bonded to the sliding T head','Winding key at the outer end',
             mat='steel',made='spring steel',carry='pocket',tool='winding key',
             apart=(SIDE[k]*.23,-.18,.055))
        # One stock size. Only the installed payout differs.
        strip.size=[.032,.032,.014]
    page('drums','Spring covers','press','Seat both covers over the drums.',
         'The spring edges clear the cover lips')
    for k in range(2):
        item('364-A@'+str(k),'Spring cover','drums',at_track(k,[
             rod((.581,-.416,-.013),Y,.005,.018,.006)]),
             'Keep the winding seated','Press on the central boss','Pilot bore',
             way=[(0,-.030,0)],mat='ochre',made='aluminium',carry='pocket',
             apart=(SIDE[k]*.14,-.17,0))
    page('cap','Track limits','snap','Snap both stops into the tracks.',
         'T heads can no longer slide out')
    for k in range(2):
        item('364-B@'+str(k),'Track stop','cap',at_track(k,[
             box(.064,.071,-.416,-.386,-.010,.010),
             box(.071,.080,-.409,-.394,-.007,.007),
             box(.0742,.0778,-.4068,-.3962,.007,.0086)]),
             'Retain the slide at full bend','Spring tongue in the groove',
             'Tapered nose',cut=at_track(k,[box(.0715,.081,-.4095,-.3935,.004,.0058)]),
             carry='pocket',mat='ochre',made='spring steel',apart=(-SIDE[k]*.12,.10,0))


def spring(k,bend):
    x = abs(anchor(1,bend)[k])
    # A strip inside the T groove, tangent to a drum sunk in the rail.
    # A thin folded tab bonds to the outer end of the sliding T.
    r = math.sqrt(.01575**2-(.536-x)*.00025/math.pi)
    z = r-.013
    return at_track(k,[rod((.581,-.409,-.013),Y,.014,r,.006),
        box(x+.012,.581,-.409,-.395,z-.00025,z),
        box(x+.012,x+.01225,-.409,-.395,-.005,z)])


def pocket(i,k):
    # Distance from each shoe centre to its blind spring seat. The cable
    # slots lie on opposite sides of the through pins' nominal positions.
    return SIDE[k]*.026 if i==0 else (.0595,.0005)[k]


def follower(i,k,bend):
    """Swept annulus of eight 0.7 mm turns on an 8 mm mean diameter."""
    c=anchor(i,bend)[k]
    d=SIDE[k]
    edge=anchor(1,bend)[k]+d*.006
    stroke=d*(c+pocket(i,k)-edge)
    assert .0056<stroke<.0265
    return [rod((edge,TRACKS[i],-LEVEL[k]),(d,0,0),stroke,.00435,.00365)]


def shoes():
    for i, title in ((2,'Cable shoes'),(0,'Return shoes'),(1,'Pressure shoes')):
        page('shoe'+str(i),title,('align','push','index')[i],
             'Fit the '+title.lower()+'.','Driver windows face the rear screws')
        for k in range(2):
            x,t = anchor(i,0)[k],LEVEL[k]
            # The pressure shoe keys directly to the axle. The other two
            # slide in short slots with axial capture between spacers.
            high,low = ((-.465,-.481),(-.509,-.534),(-.418,-.421))[i]
            item(('377-A','378','379')[i]+'@'+str(k),('Return','Pump','Cable')[i]+' spacer',
                 'shoe'+str(i),[sleeve(low,0,.010,0,high-low)],
                 'Keep the shoe in its own plane','Square bore over axle','Shoulder or previous shoe',
                 cut=[box(-.006,.006,low-.001,high+.001,-.006,.006)],
                 at=[(anchor(1,0)[k],0,-t)],way=[(0,-.160,0)],mat='steel',
                 carry='pocket',apart=(SIDE[k]*.12,-.19-.18*i,0))
            sy,r = TRACKS[i],RADII[i]
            D = .084-r
            l = r+.002
            key = (.003,0,.038 if k==0 else .022)[i]
            if k and i==0:key=-.003
            keywidth = (.011,.0062,.015)[i]
            cuts = [box(key-keywidth,key+keywidth,sy-l-.001,sy+l+.001,-.0062,.0062)]
            if i!=1:
                cuts.append(rod((pocket(i,k),sy,0),(-SIDE[k],0,0),.013,.0045))
            if k:
                cuts += [rod((e-anchor(i,90)[k],sy-l-.001,-.033),Y,2*l+.002,.011)
                         for e in (-.215,-.272)]
            tag = ('Return','Pump','Cable')[i] + (' lower' if k else ' upper')
            item(365+i*2+k,tag+' shoe','shoe'+str(i),[
                sleeve(sy-l,0,D,0,2*l),
                sleeve(sy-l,0,D+.006,D,.002),sleeve(sy+r,0,D+.006,D,.002)],
                'Lead the rolling bend around an 84 mm centre radius',
                'Square pin and keeper','Slide over the pin',
                cut=cuts,at=[(x,0,-t)],way=[(0,-.16,0)],mat='ivory',made='filled plastic',carry='two-hand',
                apart=(SIDE[k]*.15,-.20-.18*i,0))
            if i!=1:
                coil=item('377-B@'+str(i)+str(k),'Follower spring','shoe'+str(i),
                    follower(i,k,0),'Hold the floating shoe against its bend',
                    'Blind seat against the through pin','Compression fork in slot',
                    mat='steel',made='spring steel',tool='spring fork',carry='pocket',
                    apart=(SIDE[k]*.19,-.13-.18*i,.035))
                coil.size=[.0265,.0087,.0087]
    page('locks','Shoe retainers','screw','Tighten both shoe retainers.',
         'The three planes stay separate during travel')
    for k in range(2):
        x,t = anchor(1,0)[k],LEVEL[k]
        item('371@'+str(k),'Shoe retainer','locks',[
            sleeve(-.574,0,.012,.004,.012)],
            'Keep the shoes on the sliding pin','M8 locking thread','First turn',
            tool='pin spanner',at=[(x,0,-t)],mat='ochre',carry='pocket',
            # Circular counterbore rotates around the 12 mm square.
            cut=[sleeve(-.567,0,.009,0,.006)]+[
                rod((v,-.575,0),Y,.005,.0015) for v in (-.008,.008)],
            way=[(0,-.030,0)],
            apart=(SIDE[k]*.1,-.4,0))


def coil(s,x):
    y = -.021 if x<.050 else .006
    return loops.ease([(s*.021,y,-2.287),(s*.021,y,-1.93),
            (s*x,y,-1.87),(s*x,y,-1.80),(s*x,-.393,-1.80)],.011)


ROLL = loops.ease([(.205,.045,-1.040),(.205,.045,-1.090),(.182,.080,-1.125),
                   (.045,.080,-1.125),(0,0,-1.19),(0,0,-1.93),
                   (0,0,-2.274)],.025)
HAND = [(0,0,-3.731),(0,0,-4.25)]
TRAY = loops.ease([(.018,.004,-3.731),(.018,.004,-4.143),(.018,.151,-4.143)],.026)


loom()
track_hardware()
shoes()


def connections():
    # Four identical tails. The rubber hose ends in a straight socket
    # 16 mm inside the fitting, before the first moving bend.
    ends = [(x,elbow.ARM_FACE,-1.83) for x in (-.05,.05)]
    ends += [(x,-.30,-3.875) for x in frame.ELBOW]
    page('seal','Tail washers','seat','Seat a washer on each hose bush and valve.',
         'Four flat faces covered')
    item('360-B','M24 bonded washer','seal',[sleeve(-.002,0,.017,.012,.002)],
         'Seal against the flat shoulder','Clamped by union','Tack on the plate',
         mat='rubber',made='fibre rubber',at=ends,carry='pocket',apart=(.1,-.10,0))
    page('tails','Hose tails','thread','Tighten the four hose tails.',
         'Four washers compressed')
    item('360-C','M24 hose tail','tails',[
        sleeve(-.002,0,.012,.007,.026),rod((0,-.016,0),Y,.014,.018,.007,m=6),
        sleeve(-.032,0,.014,.012,.016)],
        'Turn the port into a hose seat','M24 nose','First turn',
        at=ends,carry='pocket',tool='ring spanner',mat='brass',made='brass',
        apart=(.17,-.10,0))
    page('neck','Breakaway bridge','seat','Push the bridge over both mast sockets.',
         'The shoulders sit flush and both stems can draw back')
    item('360-F','Breakaway bridge','neck',[
        box(-.078,.078,-.460,-.438,-2.028,-1.972),
        box(-.009,.009,-.548,-.460,-2.012,-1.988),
        box(-.0285,.0285,-.575,-.545,-2.026,-1.974)],
        'Hold both lines clear of the withdrawing stems','Bond to both socket bodies',
        'Slip fit over both noses',cut=[rod((x,-.461,-2),Y,.024,.024) for x in (-.05,.05)]+
        [rod((x,-.560,-2.027),Z,.054,.0125) for x in (-.014,.014)],
        way=[(0,-.10,0)],mat='ivory',made='plastic',carry='hand',apart=(0,-.21,0))
    page('fair','Link comb','slide','Slide the comb between the line guides.',
         'Three throats line up with the webs')
    # Padded slide through both crossbars. Install the blank comb on the
    # carrier before the hoses. Push the uncrimped ends through separately.
    item('360-D','Guide comb','fair',[
        box(-.088,.088,-.570,-.460,-3.05,-3.01),
        box(-.09,.09,-.579,-.451,-3.01,-3.006),
        box(-.09,.09,-.579,-.451,-3.054,-3.05)],
        'Keep the jacket and both hoses apart','Lips over the crossbars',
        'First lip',cut=[rod((x,-.515,-3.055),Z,.050,r+.002)
                         for x,r in zip(COMB,RADII)],
        mat='ivory',made='plastic',carry='two-hand',apart=(-.25,0,0))
    page('cuffs','Pressure cuffs','push','Slip a cuff over each hose tail.',
         'All four collars touch the hexagons')
    item('360-E','Hose cuff','cuffs',[sleeve(-.032,0,.016,.014,.016)],
         'Support the transition from hose to brass','Radial swage on the tail',
         'Light interference on the ferrule',at=ends,carry='pocket',tool='crimp press',
         way=[(0,-.040,0)],mat='steel',apart=(-.11,-.10,0))
    for i,number,title,control in [(2,'372-B','Elbow cable','draw'),
                                  (0,'372-A@return','Return hose','loop'),
                                  (1,'372-A@pressure','Pump hose','thread')]:
        pg='flex'+str(i)
        page(pg,title,control,'Fit the '+title.lower()+' through the guide.',
             'Both turns in their grooves and both ends fully home',extra=18)
        path=run(i,0)
        stock=direction_shapes(path,RADII[i],0 if i==2 else .007)
        part=item(number,'Elbow cable' if i==2 else 'Elbow oil hose',pg,
            stock['add'],'Feed the dry branches' if i==2 else 'Carry oil across the elbow',
            'Latched in both collets' if i==2 else 'Two swaged tails',
            'Threading tool and both shoes',cut=stock['cut'],
            mat='rubber' if i!=1 else 'dark',made='copper in rubber' if i==2 else 'rubber hose',
            carry='two-hand',apart=((-1 if i==0 else 1)*(.45 if i!=2 else .12),-.65,0))
        # Exchangeable inventory until cut. Stow in four turns in the drawer.
        part.size=coil_box(i)
    page('swage','Seal the tails','crimp','Crimp both cuffs on each oil line.',
         'Four locked jaws',kind='test',extra=24)
    page('first','Line travel','swing test','Load the rams before releasing the mast shoes.',
         'Elbow at 90° after the 100° trial. Both mast shoes pinned, deck locked and heel loaded.',kind='test',extra=38)


def run(i,bend):
    path = loops.feed(i,bend)[2]
    path = list(path)
    if i==2:
        path[0]=add(path[0],scale(kit._mv(tuple(zip(*elbow.pose(bend)[0])),Y),.287))
        path[-1]=add(path[-1],(0,.220,0))
    else:
        path[0]=add(path[0],scale(kit._mv(tuple(zip(*elbow.pose(bend)[0])),Y),-.016))
        path[-1]=add(path[-1],(0,-.016,0))
    return path


def coil_box(i):
    pitch=2*RADII[i]+.005
    length=4.650
    return [math.sqrt((length/4)**2-pitch**2)/math.pi+2*RADII[i]]*2+[4*pitch]


connections()
P.extend(restraints.PARTS)
pages.extend(restraints.PAGES)
SUB = Sub('lines','Arm oil and control lines',(351,379),(-.9,.9,-.95,.9,-4.6,-.90),
          pages,P,view=(19,14))


if __name__=='__main__':
    kit.main(SUB)
