#!/usr/bin/env python3
"""A29. The lifting head: it carries the finished thumb over the palm. One head for both hands.
hand_cart.py uses these solids in every clearance. Run this file for the head's own checks.
Mast metres, f counted from the middle of the beam unless said; newtons, MPa."""
import json,math
from functools import lru_cache
from pathlib import Path

from mast_cart import block, gauge, kit, X, Y, Z
import hand_cart_frame as frame
from hand_cart_frame import Beam, E, STRESS, SAG, KG

RX,RF = .205,.105               # the four rods, straight over the flange's holes: left thumb on -x, right on +x
ROD = .012                      # radius: a driver of 13 passes 5.5 beside it
SCREWS = -1                     # the two rods on this side are screws, the other two plain
LX = .285                       # x of the legs: the flange passes between them
LEG = .038,.030                 # tube, outer and inner radius
SLIDES = .053                   # outer radius of the long bush round it
GAP,SHOE = .012,(.056,.020)     # each shoe ends this far from x 0; wide, thick
ROOT = .195,.030                # from the leg in to this |x| a shoe stands this much higher, beside the thumb's cheek
PLATE = 3.420,3.500             # head plate, thumb seated
FOOT = .066,.096                # bar that ties the four feet, over the thumb's underside: open at the back. The screws are seen under it
HUB = .190                      # grip handle over the shoes
BAR = .300                      # its length
BOX = 2.500,2.690               # gearbox
SLEEVE = 2.780                  # top of the long bushes
FLAT = .0044                    # half width of a pilot: flats on both sides, so any pilot fits any rod
JAW = .0066                     # its jaws are ground to the hole's radius
SPREAD = .0006                  # each jaw moves this far, only along f
DRAWN = .018                    # and rides this far up its wedge to be shut
SEATED,BITES = .0305,(.004,.0295)   # over the thumb's underside: foot of the rod; the pilot
UNDER = .0008                   # the head's stop at the seat is this far below where the flange touches the palm
THUMB_TOP,TOP_STOP = .35,.45    # the head's stops over its seat: with the thumb, and empty
MOTOR = lambda b:(-.2629,b-.1865)  # 100 from the front nut: gears 25 and 55 teeth, module 2.5
CORD = .85                      # f of the valve box: behind the push handle, so the cords never come as far forward as the side arms' stems
AIR = .34                       # f of the air block on the handle's arm
UP_CORD,DOWN_CORD = (CORD+.05,1.600),(CORD-.05,1.200)   # f of each cord and the foot of its grip
FREE,CLEAR = .040,.010          # air all round what a hand holds, and round everything else that moves
CORD_X = .9475
SWING = .31                     # m/s at which the bridge runs into its stop: language.md, heavy, .3 of its way a second
TRIP = .0113                    # the trip rod, 16 square, from its middle to a corner
# Where the player stands: x, f, floor. The mat is 15 thick. The hall's side, x < 0, can't be reached.
# At x 1.30 the cords pass his body 60 clear as the bridge runs. "Close" is for the grip handle, with the bridge standing still.
# The glove post stands between the first two and the mat; he walks round its outer side.
STANDS = {"beside":(1.30,4.65,0.),"close":(1.24,4.63,0.),"on the mat":(1.30,3.75,.015),"the mat's place":(1.30,3.75,0.),"behind":(.50,5.65,0.)}
BODY = .26
SHOULDER,ARM = 1.40,1.17        # as finger_post.md: a hand gets this far from the shoulder
FROM_EYE = 1.20                 # and this far from the eye: language.md A2, the distance a control is held at
LEAD,SPEED = .005,.0813         # screws Tr24 x 5; metres a second: 976 in 12 s


def pilot(x, f, foot, out=SPREAD, up=0.):
    """Two jaws on a flat wedge. out: how far each jaw stands out. They open along f only."""
    xs = [FLAT*k/4 for k in range(-4,5)]
    rim = [(v,math.sqrt(JAW**2-v*v)-SPREAD+out-2e-5) for v in xs]
    ends = [(x+a,f+b) for a,b in rim]+[(x-a,f-b) for a,b in rim]
    return gauge("pilot",[kit.prism(ends,"z",foot+up,foot+up+BITES[1]-BITES[0])])


def turned(x, f, reach, wide, z0, z1, angle, start=0.):
    """A flat bar from (x, f) out at an angle from +x."""
    c,s = math.cos(math.radians(angle)),math.sin(math.radians(angle))
    pts = [(x+a*c-b*s,f+a*s+b*c) for a,b in ((start,-wide/2),(reach,-wide/2),(reach,wide/2),(start,wide/2))]
    return kit.prism(pts,"z",z0,z1)


def moving(at, dz=0, opening=0, jaws=None):
    """All that rises: rods, pilots, legs, shoes, handle, plate, slide. opening 0 shut under the thumb, 1 let go."""
    b,top,tip,under = at
    turn = -90*opening
    late = max(0,min(1,(opening-.45)/.5))           # the ramps lift the jaws in the second half of the turn
    out = []
    for s in (-1,1):
        for v in (-RF,RF):
            out += [gauge("screw" if s==SCREWS else "guide rod",[kit.rod((s*RX,b+v,top+SEATED+dz),Z,PLATE[1]-top-SEATED,ROD)]),
                    pilot(s*RX,b+v,top+BITES[0]+dz,SPREAD*(1-late) if jaws is None else jaws,DRAWN*late),
                    gauge("pull rod",[kit.rod((s*RX,b+v,PLATE[1]+dz),Z,.012+.020*late,.003),
                                      kit.rod((s*RX,b+v,PLATE[1]+.012+.020*late+dz),Z,.008,.011)])]
        out += [gauge("leg",[kit.rod((s*LX,tip,under-SHOE[1]+dz),Z,PLATE[1]+.030-under+SHOE[1],LEG[0])]),
                gauge("shoe",[turned(s*LX,tip,LX-GAP,SHOE[0],under-SHOE[1]+dz,under+dz,(180 if s>0 else 0)-s*90*opening)]),
                gauge("shoe",[turned(s*LX,tip,LX-ROOT[0],SHOE[0],under+dz,under+ROOT[1]+dz,(180 if s>0 else 0)-s*90*opening)]),
                gauge("leg collar",[kit.rod((s*LX,tip,PLATE[1]+dz),Z,.012,.043)]),
                gauge("leg lever",[turned(s*LX,tip,.066,.018,PLATE[1]+.014+dz,PLATE[1]+.026+dz,
                                          (225 if s>0 else -45)-s*90*opening)]),
                block("head plate",*sorted((s*.2025,s*.2875)),b-.140,tip-.040,PLATE[0]+dz,PLATE[1]+dz),
                gauge("head plate",[kit.rod((s*LX,tip,PLATE[0]+dz),Z,PLATE[1]-PLATE[0],.058)])]
        slid = .085*opening
        out += [block("slide",*sorted((s*.190,s*.220)),b-.175+slid,tip-.030+slid,PLATE[1]+dz,PLATE[1]+.012+dz),
                block("slide",*sorted((s*.220,s*.2435)),tip-.055+slid,tip-.030+slid,PLATE[1]+dz,PLATE[1]+.012+dz)]
        out += [block("ramp",*sorted((s*.190,s*.220)),b+v-.075+slid,b+v-.035+slid,PLATE[1]+.012+dz,PLATE[1]+.032+dz) for v in (-RF,RF)]
    out += [block("head plate",-.2025,.2025,b+f0,b+f1,PLATE[0]+dz,PLATE[1]+dz) for f0,f1 in ((-.140,-.080),(.080,.140))]
    out += [block("slide",-.190,.190,b+.30+slid,b+.33+slid,PLATE[1]+dz,PLATE[1]+.012+dz)]
    # The slide's tongue turns the trip rod by a crank, a quarter turn with the handle.
    out += [block("slide",.085,.125,b-.165+slid,b+.30+slid,PLATE[1]+dz,PLATE[1]+.012+dz),
            gauge("trip crank",[turned(.150,b-RF,.066,.018,PLATE[1]+.014+dz,PLATE[1]+.026+dz,225-90*opening)])]
    out += [block("foot bar",*sorted((s*.195,s*.232)),b-.175,b+.125,top+FOOT[0]+dz,top+FOOT[1]+dz) for s in (-1,1)]
    out += [block("foot bar",-.195,.195,b-.175,b-.141,top+FOOT[0]+dz,top+FOOT[1]+dz)]
    z = under+HUB+dz
    c,n = math.cos(math.radians(90+turn)),math.sin(math.radians(90+turn))
    # Squeezed, the lever lifts a rod in the hollow leg, and with it the pin that holds the handle at either end.
    side = 45+turn
    a,o = math.cos(math.radians(side)),math.sin(math.radians(side))
    out += [gauge("squeeze lever",[turned(LX,tip,.268,.016,z-.150,z-.020,90+turn,.240)]),
            gauge("handle pin",[turned(LX,tip,.062,.020,PLATE[1]+.032+dz,PLATE[1]+.040+dz,side),
                                kit.rod((LX+.052*a,tip+.052*o,PLATE[1]-.008+dz),Z,.040,.005)])]
    out += [gauge("grip handle",[kit.rod((LX,tip,z-.030),Z,.060,.053),turned(LX,tip,BAR,.030,z-.010,z+.010,90+turn,.035),
                                 turned(LX,tip,BAR-.020,.016,z-.026,z-.020,90+turn,.050),
                                 kit.rod((LX+BAR*c,tip+BAR*n,z-.160),Z,.170,.018)]),
            gauge("trip rod",[kit.rod((.150,b-RF,PLATE[0]-1.20+dz),Z,PLATE[1]+.030-PLATE[0]+1.20,TRIP)])]
    return out


def fixed(at):
    """All that only travels with the beam."""
    b,_,tip,_ = at
    out = [block("gearbox",-.295,.295,b+f0,b+f1,*BOX) for f0,f1 in ((-.150,-.045),(.045,.150))]
    out += [block("gearbox",-.295,.295,b-.045,b+.045,*v) for v in ((BOX[0],2.520),(2.630,BOX[1]))]
    out += [block("gear case",-.315,-.135,b-.240,b-.150,2.625,BOX[1]),
            gauge("air motor",[kit.rod((*MOTOR(b),BOX[1]),Z,.175,.042)]),
            block("trip valves",.080,.136,b-.145,b-.065,BOX[1],2.775)]
    for v in (-RF,RF):
        out.append(gauge("guide sleeve",[kit.rod((-SCREWS*RX,b+v,BOX[1]),Z,SLEEVE-BOX[1],.022,ROD+.0003)]))
    for s in (-1,1):
        out += [block("arm",*sorted((s*.235,s*.295)),b+.150,tip-.040,2.510,2.590),
                gauge("leg sleeve",[kit.rod((s*LX,tip,BOX[0]),Z,SLEEVE-BOX[0],SLIDES,LEG[0]+.0003)])]
    return out+[block("arm tie",-.240,.240,tip-.030,tip+.030,2.510,2.590)]


def cords(at, tip=0, cord=CORD):
    """On the right handle's arm: the air block, and on a bar out behind the push handle the valve box,
    its rocker and two cords. tip: the rocker, degrees, up cord down."""
    b = at[0]
    a,v = b+AIR,b+cord
    out = [block("air block",.913,.925,a-.06,a+.06,2.505,2.630),block("air block",.970,.982,a-.06,a+.06,2.505,2.630),
           block("air block",.925,.970,a-.06,a+.06,2.505,2.540),
           block("cord bar",.925,.970,a-.06,v+.06,2.610,2.630),
           block("valve box",.920,.982,v-.06,v+.06,2.505,2.610),
           *[block("valve box",x,x+.008,v-.012,v+.012,2.475,2.505) for x in (.925,.962)],
           gauge("rocker axle",[kit.rod((.925,v,2.487),X,.045,.006)])]
    s = math.tan(math.radians(tip))
    def bar(f0,f1,x0,x1,deep):                      # a thin bar through the axle, tipped
        return kit.prism([(v+f0,2.487-f0*s-deep),(v+f1,2.487-f1*s-deep),(v+f1,2.487-f1*s+deep),(v+f0,2.487-f0*s+deep)],"x",x0,x1)
    out += [gauge("rocker",[bar(-.056,.056,.940,.955,.007)])]
    for f,z,up in ((v+.05,UP_CORD[1],True),(v-.05,DOWN_CORD[1],False)):
        drop = -(f-v)*s
        out += [gauge("cord",[kit.rod((CORD_X,f,z+.15+drop),Z,2.480-z-.15,.002)]),
                gauge("up grip" if up else "down grip",[
                    kit.rod((CORD_X,f,z+drop+(.080 if up else .070)),Z if up else (0,0,-1),.070,.032,0,.004),
                    kit.rod((CORD_X,f,z+drop+(0 if up else .070)),Z,.080,.014),
                    kit.rod((CORD_X,f,z+drop+(0 if up else .142)),Z,.008,.020)])]
    # A thin bar from the up grip's foot, with an eye round the down cord, keeps the two apart.
    z = UP_CORD[1]-.05*s
    out += [gauge("spacer",[kit.rod((CORD_X,v+.05,z+.004),(0,-1,0),.094,.003),
                            kit.rod((CORD_X,v-.05,z),Z,.008,.009,.0045)])]
    # The feeler that meets the back leg at the rear stop, and the air: along the arm's outer side to the valve box.
    out += [block("feeler",.827,.913,a+.02,a+.04,2.565,2.585),
            gauge("feeler",[kit.rod((.832,a+.03,2.575),Y,frame.REAR-.05-frame.THUMB_REAR-AIR-.0305,.005)]),
            *[block("hoses",*w,2.546,2.590) for w in ((.911,.925,b+.178,a-.06),(.690,.925,b+.178,b+.192),
                                                      (.690,.704,b+.060,b+.178),(.295,.704,b+.046,b+.060),(.970,.984,a+.06,v-.06))]]
    # The coil sags as it is drawn out: 100 in its middle with the bridge over the palm.
    f0,f1 = a+.06,frame.REAR-.058
    sag = .100*max(0,min(1,(f1-f0-.25)/(THUMB_RUN)))
    for k in range(10):
        u,w = k/10,(k+1)/10
        low = 4*sag*max(n*(1-n) for n in (u,w,min(max(.5,u),w)))
        out.append(block("air coil",.846,.904,f0+(f1-f0)*u,f0+(f1-f0)*w,2.540-low,2.602-4*sag*min(u*(1-u),w*(1-w))))
    leg = frame.REAR-.05,frame.REAR+.05
    return out+[block("leg clamp",.745,.765,leg[0]-.008,leg[1]+.008,2.400,2.460),block("leg clamp",.845,.865,leg[0]-.008,leg[1]+.008,2.400,2.460),
                block("leg clamp",.765,.845,leg[0]-.008,leg[0],2.400,2.460),block("leg clamp",.765,.845,leg[1],leg[1]+.008,2.400,2.460),
                block("leg clamp",.845,.905,leg[0]-.008,leg[0],2.440,2.600)]


THUMB_RUN = frame.THUMB_REAR-frame.THUMB_FRONT


SPEC = Path(__file__).resolve().parents[3]/"models/rigs/hand-bench/spec_palm.json"


@lru_cache(None)
def arm_rooms():
    """The side arms as they are to be modelled, at rest: node -> (the way it goes to work, its rooms and spare rooms)."""
    spec = json.loads(SPEC.read_text())
    nodes = spec["hand_bench_side_arm"]["nodes"]
    def flip(r):
        (a,b,c),(d,e,f) = r
        return [[-d+0.,b,c],[-a+0.,e,f]]
    for n,d in nodes.items():                       # one is the other's mirror image, so either hand has the same arm on the player's side
        if n.endswith("_R"):
            other = nodes[n[:-1]+"L"]
            for key in ("rooms","spare"):
                assert sorted(map(flip,d[key]))==sorted([[[v+0. for v in e] for e in r] for r in other[key]]), n
    assert abs(spec["arm_waits"]-frame.WAIT)<1e-6
    return spec["arm_works"],spec["paths"],nodes


def side_stems(z=frame.WAIT):
    """All that stands out behind both side arms, waiting at a height: hand_cart.py's own arms end at the box."""
    out = []
    for n,d in arm_rooms()[2].items():
        for lo,hi in d["rooms"]+d["spare"]:
            if n!="Chain" and max(abs(lo[0]),abs(hi[0]))>.906:
                s = 1 if hi[0]>0 else -1
                a,b = sorted((s*.906,s*max(abs(lo[0]),abs(hi[0]))))
                out.append(block("arm stem",a,b,lo[1],hi[1],lo[2]+z-frame.WAIT,hi[2]+z-frame.WAIT))
    return out


def between(p, q, step=0.):
    """Air between two solids' bounds; p may stand up to step farther along f either way."""
    (a,b,c),(d,e,f),(g,h,i),(j,k,l) = p.lo,p.hi,q.lo,q.hi
    return math.hypot(max(0.,a-j,g-d),max(0.,b-step-k,h-e-step),max(0.,c-l,i-f))


def held(at, cord=CORD):
    """What a hand holds, over the cords' whole pull: name -> solids. The push handle on either side."""
    b,out = at[0],{}
    for tip in (-15,0,15):
        for p in cords(at,tip,cord):
            if p.key in ("cord","up grip","down grip","spacer"):
                out.setdefault("%s cord"%("up" if p.key=="up grip" or p.key in ("cord","spacer") and p.lo[1]>b+cord else "down")
                               if p.key!="spacer" else "spacer",[]).append(p)
    for s in (-1,1):
        x = sorted((s*.925,s*.970))
        out["push handle, %s"%("player's side" if s>0 else "far side")] = [block("push handle",*x,b+.54,b+.60,1.45,1.80),block("trigger",*x,b+.60,b+.666,1.50,1.74)]
    return out


def free_all_round(posts, cord=CORD, guard=0., say=True):
    """With both side arms waiting, over the bridge's whole way, the head at every height and turn it can have there:
    the air round what a hand holds and round everything else that moves. guard: the guard's stem moved along f, to try the old place."""
    arms = []
    for n,d in arm_rooms()[2].items():
        for lo,hi in d["rooms"]+d["spare"]:
            tail = guard and (n[:8]=="Head_639" and max(abs(lo[0]),abs(hi[0]))>1.)
            arms.append(block(n,lo[0],hi[0],lo[1]+tail*guard,hi[1]+tail*guard,lo[2],hi[2]))
    still = arms+posts+frame.side_frames()+frame.table()
    still += [p for p in cords((frame.THUMB_REAR,0,0,0)) if p.key=="leg clamp"]
    hold,rest,reach = {},(9.,),{}
    n = 40
    for k in range(n+1):                    # between two places the bounds are drawn out by the step
        b = frame.THUMB_FRONT+THUMB_RUN*k/n
        at = b,HANG[1],HANG[2]+b-HANG[0],HANG[3]
        step = THUMB_RUN/n/2 if 0<k<n else 0.
        grips,beam = held(at,cord),fixed(at)
        line = cords(at,0,cord)
        beam += [p for p in line if p.key in ("air coil","air block")]
        for name,ps in grips.items():
            for p in ps:
                near = min([(between(p,q,step),q.key) for q in still]+[(between(p,q),q.key) for q in beam])
                hold[name] = min(hold.get(name,(9.,)),(*near,b))
        for name,ps in (*grips.items(),("valve box",[p for p in line if p.key=="valve box"]),("push handles, whole",frame.bridge(b)[-6:])):
            for p in ps:                    # and to the side arms alone
                v = min((between(p,q,step),q.key,b) for q in arms)
                reach[name] = min(reach.get(name,(9.,)),v)
        own = [p for p in line if p.key not in ("leg clamp","feeler")]+frame.bridge(b)+fixed(at)
        # What rises passes the arms here; that it passes posts, hand and thumb is thumb_fit's to show.
        heights = [-.626+j*(TOP_STOP+.626)/12 for j in range(13)] if k==n else [THUMB_TOP,TOP_STOP]+([0,.12,.24] if k==0 else [])
        rises = [p for dz in heights for turn in ((0,.5,1) if dz in (0,TOP_STOP) else (0,)) for p in moving(at,dz,turn)]
        hung = [p for p in line if p.key not in ("leg clamp","feeler","hoses") and not (p.key=="air coil" and p.hi[1]>frame.REAR-.059)]     # the coil's last turn is held on the leg
        for ps,qs in ((own,arms+posts),(rises,arms),(hung,still)):
            for p in ps:
                for q in qs:
                    v = between(p,q,step)
                    if v<rest[0]:
                        rest = v,p.key+" to "+q.key,b
        for name,ps in grips.items():
            hold[name] = min(hold[name],min((between(p,q),q.key,b) for p in ps for q in rises))
    if say:
        for name,(v,what,b) in hold.items():
            print("  %s: %.0f mm free all round, nearest %s with the bridge at %.2f."%(name.capitalize(),v*1000,what,b))
        print("  To the side arms alone: "+", ".join("%s %.0f mm (%s, bridge at %.2f)"%(k,v*1000,w,b) for k,(v,w,b) in reach.items())+".")
        print("  All else that moves with the bridge: %.0f mm, %s at %.2f."%(rest[0]*1000,*rest[1:]))
    return min(v[0] for v in hold.values()),rest[0]


HANG = 3.3035533905932737,1.6764466094067267,3.954,1.7944466094067266   # hand_cart.HANGS


def beside_stems(posts):
    """The new places pass, each old one is refused, and the player's body passes the cords."""
    a,b = free_all_round(posts)
    assert a>=FREE and b>=CLEAR, (a,b)
    a,_ = free_all_round(posts,cord=.34,say=False)
    assert a<=0, ("the cords beside the stems pass",a)
    _,b = free_all_round(posts,guard=.0336,say=False)
    assert b<CLEAR, ("the guard's stem on its bar's middle passes",b)
    x = STANDS["beside"][0]-BODY-max(p.hi[0] for p in held((frame.THUMB_FRONT,))["up cord"])
    assert x>=FREE, ("the cords brush the player",x)
    print("  Refused as they should be: cords at %.2f, guard's stem 34 farther back. The cords pass the player %.0f clear."%(.34,x*1000))


def low_stems(posts):
    """Where a side arm at work stands out into the player's way: past x 0.97 and lower than 1.75. For each stem
    the nearest stand that is free at every height the arm works at on that hand."""
    works,paths,nodes = arm_rooms()
    out = []
    for hand,heads in (("left",("AR-629","AR-627","AR-639","AR-621","AR-638")),("right",("AR-624","AR-640"))):
        bars = {(1.40,1.70,4.10,4.40)}              # the hall's glove post
        bars |= {(p.lo[0],p.hi[0],p.lo[1],p.hi[1]) for p in frame.side_frames()+posts if p.lo[2]<1.75 and p.hi[0]>.80}
        stems = {}                                  # (f0, f1, reach) of one stem -> {arm height: (z0, z1)}
        for pn in heads:
            for dz in sorted({0.}|{p[2] for way in paths[pn] for p in way if p[2]<.3}):
                down = works[pn]+dz-frame.WAIT
                def gone(n):                        # how far this node has gone to work, its parents with it
                    d = nodes[n]
                    x,f = gone(d["parent"]) if d["parent"] else (0.,0.)
                    go = d.get("move") or {}
                    return (x+go.get("x",0),f+go.get("s",0)) if d["parent"] and pn[3:] in n else (x,f)
                for n,d in nodes.items():
                    x,f = gone(n) if n.endswith("_R") else (0,0)
                    for lo,hi in d["rooms"]+d["spare"] if n.endswith("_R") else ():
                        if lo[2]+down<1.75:
                            bars.add((lo[0]+x,hi[0]+x,lo[1]+f,hi[1]+f))
                            if hi[0]+x>.97:
                                mid = (lo[1]+hi[1])/2+f,(lo[2]+hi[2])/2
                                key = next((k for k in stems if math.dist(k,mid)<.004),mid)
                                was = stems.setdefault(key,[9,0,0,9,0,{}])
                                was[:5] = min(was[0],lo[1]+f),max(was[1],hi[1]+f),max(was[2],hi[0]+x),min(was[3],lo[2]),max(was[4],hi[2])
                                was[5][round(works[pn]+dz,3)] = pn
        spots = [(x/100,f/100) for x in range(98,151) for f in range(290,431)
                 if all(math.hypot(max(0,a-x/100,x/100-b),max(0,c-f/100,f/100-e))>=BODY for a,b,c,e in bars)]
        for (mid,_),(c,e,b,g,h,at) in sorted(stems.items()):
            x,f = min(spots,key=lambda v:math.hypot(v[0]-b,v[1]-mid))
            out.append((hand,c,e,b,(g-frame.WAIT)*1000,(h-frame.WAIT)*1000,x,f,at))
            print("  %s hand: f %.3f-%.3f out to x %.3f, %+.0f to %+.0f off the arm's middle. Stand %.2f, %.2f. Arm at %s"%(
                *out[-1][:-1],", ".join("%.3f"%v for v in sorted(at))))
    return out

def head(at, dz=0, opening=0, jaws=None, tip=0):
    return moving(at,dz,opening,jaws)+fixed(at)+cords(at,tip)


# How the thumb goes on: metres back and up from its place, degrees its base hangs down.
WAY_IN = ((.90,.459,0),(.55,.459,0),(.30,.279,0),(.29,.12,8),(.28,0,16),(.28,-.06,16),(.18,-.06,14),(.04,-.06,9),(.01,-.05,6),(0,-.0425,4))
WEDGE = SPREAD/DRAWN            # slope of a pilot's wedge
GREASED = .10                   # steel on greased steel
LIGHT = 50.


def contacts(at, hand, rub, pins=(0,1), shoes=True):
    """Every way the head can push on the hanging thumb: (point, push). The jaws can only
    hold it up; the rod's foot stops it from rising; the shoes push up and rub."""
    b,top,tip,under = at
    out = []
    for i in pins:
        x,f = -hand*RX,b+(-RF,RF)[i]
        for way in (-1,1):
            for a in (-40,40):                      # each jaw bears with its two edges
                n = math.sin(math.radians(a)),way*math.cos(math.radians(a)),0
                t = -n[1],n[0]
                for z in (BITES[0]+.002,BITES[1]-.002):
                    p = x+JAW*n[0],f+JAW*n[1],top+z
                    out += [(p,(n[0]+rub*u*t[0],n[1]+rub*u*t[1],rub*v),(i,way)) for u,v in ((-1,0),(1,0),(0,1),(-.7,.7),(.7,.7))]
        for u,v in ((1,0),(-1,0),(0,1),(0,-1)):
            out.append(((x+.0095*u,f+.0095*v,top+.0295),(0,0,-1),("foot",i)))
    for x in [hand*v for v in (-.120,-.040,.015,.043)] if shoes else ():
        out += [((x,tip,under),(rub*u,rub*v,1),("shoe",x>0)) for u,v in ((0,0),(1,0),(-1,0),(0,1),(0,-1))]
    return out


def holds(at, hand, mass, middle, corners, balance, limit, rub=.15):
    """The hanging thumb with 50 N at any corner, any way, and a tenth of its weight as sway."""
    assert math.tan(math.atan(WEDGE)+math.atan(GREASED))<rub, "the weight would pull it off the jaws"
    w = 9.81*mass
    def push(ways, sway, light, corner):
        want = [-sway[0]-light[0],-sway[1]-light[1],w-sway[2]-light[2]]
        want += [-10*v for v in kit._cross([a-b for a,b in zip(corner,middle)],light)]
        cols = [(*n,*[10*v for v in kit._cross([a-b for a,b in zip(p,middle)],n)]) for p,n,_ in ways]
        x = balance(cols,want)
        if x is None:
            return None
        sums = {}
        for v,(_,_,who) in zip(x,ways):
            sums[who] = sums.get(who,0)+v
        return max(sums.values())
    sways = [(0,0,0)]+[tuple(s*.1*w*v for v in d) for d in (X,Y) for s in (-1,1)]
    lights = [tuple(s*LIGHT*v for v in d) for d in (X,Y,Z) for s in (-1,1)]
    all_ = contacts(at,hand,rub)
    worst = 0
    for sway in sways:
        for corner in corners:
            for light in lights:
                got = push(all_,sway,light,corner)
                assert got is not None and got<=limit, ("thumb slips or tips",sway,light,corner,got)
                worst = max(worst,got)
    for name,ways in (("front pilot alone",contacts(at,hand,rub,(0,))),("rear pilot alone",contacts(at,hand,rub,(1,))),("no shoes",contacts(at,hand,rub,shoes=False))):
        assert any((lambda g:g is None or g>limit)(push(ways,s,l,c)) for s in sways for c in corners for l in lights[:4]), (name,"should not be enough")
    return worst


def tube(outer, inner=0.):
    b = Beam(2*outer)
    b.area,b.i = math.pi*(outer**2-inner**2),math.pi*(outer**4-inner**4)/4
    b.j = 2*b.i
    return b


def box_(wide, high, wall):
    b = Beam(wide,high,wall)
    b.i = min(b.i,Beam(high,wide,wall).i)       # its weaker way, whichever way it is bent
    b.j = 4*((wide-wall)*(high-wall))**2*wall/(2*(wide+high-2*wall))
    b.h = max(wide,high)
    return b


def bar_(wide, high):
    b = Beam(wide,high)
    b.j = max(wide,high)*min(wide,high)**3*.16      # a square's; a flat bar has more
    return b


CORE = .00925                   # radius at the root of the thread
SECTION = {"screw":tube(CORE,.0035),"guide":tube(ROD,.0035),"leg":tube(*LEG),"plate":box_(.085,.080,.006),"tie":box_(.060,.080,.006),
           "arm":box_(.060,.080,.006),"sleeve":tube(SLIDES,.0385),"shoe":bar_(*SHOE),"shoe root":bar_(SHOE[0],SHOE[1]+ROOT[1]),"thumb":tube(.070),"foot":bar_(.034,.030)}
G = 79e9


class Frame:
    """Straight members welded at their ends, and springs. Six movements a joint."""
    def __init__(self):
        self.at,self.bars,self.springs = [],[],[]
    def joint(self, p):
        self.at.append(p)
        return len(self.at)-1
    def member(self, name, a, b):
        self.bars.append((name,a,b))
    def hold(self, a, ways, b=None, k=1e9):
        self.springs += [(a,w,b,k) for w in ways]
    def stiff(self, name, a, b):
        s,p,q = SECTION[name],self.at[a],self.at[b]
        n = math.dist(p,q)
        x = [(v-u)/n for u,v in zip(p,q)]
        y = kit._cross(Z if abs(x[2])<.9 else X,x)
        m = math.sqrt(sum(v*v for v in y))
        y = [v/m for v in y]
        axes = x,y,kit._cross(x,y)
        k = [[0.]*12 for _ in range(12)]
        def put(i,j,v):
            k[i][j] = v
            k[j][i] = v
        ea,gj,ei = E*s.area/n,G*s.j/n,E*s.i
        for i,v in ((0,ea),(3,gj)):
            put(i,i,v),put(i+6,i+6,v),put(i,i+6,-v)
        for u,r,sign in ((1,5,1),(2,4,-1)):
            put(u,u,12*ei/n**3),put(u+6,u+6,12*ei/n**3),put(u,u+6,-12*ei/n**3)
            put(r,r,4*ei/n),put(r+6,r+6,4*ei/n),put(r,r+6,2*ei/n)
            for a_,b_,v in ((u,r,1),(u,r+6,1),(u+6,r,-1),(u+6,r+6,-1)):
                put(a_,b_,sign*v*6*ei/n**2)
        return k,axes
    def solve(self, loads):
        """loads: list of [(joint, way, N)]. Returns the movements and the worst stress of each section, per load."""
        n = 6*len(self.at)
        m = [[0.]*(n+len(loads)) for _ in range(n)]
        parts = []
        for name,a,b in self.bars:
            k,axes = self.stiff(name,a,b)
            where = [6*j+t for j in (a,b) for t in range(6)]
            turn = lambda i,j:axes[i%3][j%3] if i//3==j//3 else 0.
            kt = [[sum(k[i][l]*turn(l,j) for l in range(12)) for j in range(12)] for i in range(12)]
            for i in range(12):
                for j in range(12):
                    m[where[i]][where[j]] += sum(turn(l,i)*kt[l][j] for l in range(12))
            parts.append((name,where,kt))
        for a,w,b,k in self.springs:
            i = 6*a+w
            m[i][i] += k
            if b is not None:
                j = 6*b+w
                m[j][j] += k
                m[i][j] -= k
                m[j][i] -= k
        for c,load in enumerate(loads):
            for a,w,v in load:
                m[6*a+w][n+c] += v
        for p in range(n):
            row = m[p]
            assert row[p]>1e-3, ("loose joint",p//6,p%6,self.at[p//6])
            reach = [j for j in range(p+1,n+len(loads)) if row[j]]
            for i in range(p+1,n):
                f = m[i][p]/row[p]
                if f:
                    for j in reach:
                        m[i][j] -= f*row[j]
        out = []
        for c in range(len(loads)):
            x = [0.]*n
            for i in reversed(range(n)):
                x[i] = (m[i][n+c]-sum(m[i][j]*x[j] for j in range(i+1,n) if m[i][j]))/m[i][i]
            worst = {}
            for name,where,kt in parts:
                s = SECTION[name]
                force = [sum(kt[i][j]*x[where[j]] for j in range(12)) for i in range(12)]
                bend = max(math.hypot(force[4],force[5]),math.hypot(force[10],force[11]))
                worst[name] = max(worst.get(name,0),(abs(force[0])/s.area+bend*s.h/2/s.i)/1e6)
            out.append((x,worst))
        return out


def carried(at, hand, mass, middle, dz, shoes=(-1,1), only=None):
    """The whole head as a frame, hung in its nuts and bushes, with the thumb on it."""
    b,top,tip,under = at
    fr = Frame()
    plate = (PLATE[0]+PLATE[1])/2+dz
    tops,feet,ties,nuts = {},{},{},[]
    level = top+sum(FOOT)/2+dz
    for s in (-1,1):
        name = "screw" if s==SCREWS else "guide"
        for v in (-RF,RF):
            zs = sorted({top+SEATED+dz,level,2.51,2.655 if name=="screw" else SLEEVE-.010,plate})
            js = [fr.joint((s*RX,b+v,z)) for z in zs]
            for i,j in zip(js,js[1:]):
                fr.member(name,i,j)
            for i,z in zip(js,zs):
                if z in (2.51,2.655,SLEEVE-.010):
                    fr.hold(i,(0,1))
            if name=="screw":
                fr.hold(js[-2],(2,))
                nuts.append(js[-2])
            feet[s,v],ties[s,v],tops[s,v] = js[0],js[1],js[-1]
    front = [fr.joint((s*RX,b-.158,level)) for s in (-1,1)]
    for s,j in zip((-1,1),front):
        fr.member("foot",ties[s,-RF],ties[s,RF])
        fr.member("foot",j,ties[s,-RF])
    fr.member("foot",*front)
    legs,mids = {},[]
    for s in (-1,1):
        zs = [under-SHOE[1]/2+dz,BOX[0]+.01,SLEEVE-.01,plate]
        js = [fr.joint((s*LX,tip,z)) for z in zs]
        for i,j in zip(js,js[1:]):
            fr.member("leg",i,j)
        root,mid = fr.joint((s*.265,b+.150,2.55)),fr.joint((s*LX,tip,2.55))
        ends = [fr.joint((s*LX,tip,z)) for z in zs[1:3]]
        fr.hold(root,range(6),k=1e10)
        fr.member("arm",root,mid)
        for j,e in zip(js[1:3],ends):
            fr.member("sleeve",mid,e)
            fr.hold(j,(0,1),e)
        fr.member("plate",tops[s,-RF],tops[s,RF])
        fr.member("plate",tops[s,RF],js[-1])
        legs[s] = js
        mids.append(mid)
    fr.member("arm",*mids)
    for v in (-RF,RF):
        fr.member("tie",tops[-1,v],tops[1,v])
    # The thumb: pinned on its two pilots, lying on both shoes.
    heart = fr.joint((middle[0],middle[1],middle[2]+dz))
    pins = []
    for v in (-RF,RF):
        j = fr.joint((-hand*RX,b+v,top+SEATED+dz+1e-4))
        fr.hold(j,(0,1,2),feet[-hand,v])
        fr.member("thumb",j,heart)
        pins.append((j,feet[-hand,v]))
    lie = []
    for s in shoes:
        x = s*(.070 if s==-hand else .029)
        a = fr.joint((x,tip,under-SHOE[1]/2+dz))
        c = fr.joint((x,tip,under-SHOE[1]/2+dz+2e-4))
        root = fr.joint((s*ROOT[0],tip,under-SHOE[1]/2+dz))
        fr.member("shoe root",legs[s][0],root)
        fr.member("shoe",root,a)
        fr.member("thumb",c,heart)
        fr.hold(c,(0,1,2),a)
        lie.append((a,c))
    w = 9.81*mass
    own = [(j,2,-9.81*weights()["plate"]/6) for j in (*tops.values(),*(l[-1] for l in legs.values()))]
    own += [(j,2,-9.81*weights()["rod"]) for j in tops.values()]+[(l[-1],2,-9.81*weights()["leg"]) for l in legs.values()]
    still = own+[(heart,2,-w)]
    loads = [still]+[still+[(heart,a,s*.1*w)] for a in (0,1) for s in (-1,1)]
    empty,*found = fr.solve([own]+(loads if only is None else loads[only:only+1]))
    got = []
    for x,worst in found:                   # sag is what the thumb adds: the empty head is set level when it is built
        moved = lambda j:[a-b for a,b in zip(x[6*j:6*j+3],empty[0][6*j:6*j+3])]
        rub = [math.hypot(*[x[6*a+k]-x[6*c+k] for k in (0,1)])/max(1e-12,x[6*a+2]-x[6*c+2]) for a,c in lie]
        got.append(dict(sink=max(-moved(j)[2] for j in (heart,*(p for p,_ in pins),*(c for _,c in lie))),
                        side=max(math.hypot(*moved(j)[:2]) for j in (heart,*(p for p,_ in pins),*(c for _,c in lie))),
                        nuts=[-1e9*x[6*j+2] for j in nuts],jaws=max(-moved(j)[2] for j,_ in pins),shoes=[1e9*(x[6*c+2]-x[6*a+2])*-1 for a,c in lie],hang=[1e9*(x[6*a+2]-x[6*j+2]) for j,a in pins],rub=rub,**{"stress":worst}))
        off = [s for s,n in zip(shoes,got[-1]["shoes"]) if n<0]
        if off:                             # a shoe can't pull: the thumb lies on the other one alone
            got[-1] = carried(at,hand,mass,middle,dz,tuple(s for s in shoes if s not in off),len(got)-1)[0]
    return got


def weights():
    """kg of one rod, one leg with its shoe and lever, the plate with its slide, and all that stays on the beam."""
    kg = lambda name,n:SECTION[name].area*n*KG
    return dict(rod=kg("guide",1.764),leg=kg("leg",1.72)+5.,plate=2*kg("plate",.79)+2*kg("tie",.40)+14.,
                still=85.)      # gearbox 46, motor 8, arms and sleeves 18, air block, bar, valve box, cords and hoses 13


def total():
    w = weights()
    return 4*w["rod"]+2*w["leg"]+w["plate"]


def strong(at, hand, mass, middle):
    """Thumb low, high and travelling, seated: still, and swaying a tenth of its weight each way."""
    low = middle[2]-at[1]
    worst,drop,sway,hard = {},0,0,0
    for dz in (-.626,0,THUMB_TOP):
        for k,g in enumerate(carried(at,hand,mass,middle,dz)):
            for name,v in g["stress"].items():
                worst[name] = max(worst.get(name,0),v)
            drop,sway = max(drop,g["sink"]),max(sway,g["side"])
            hard = max(hard,*map(abs,g["nuts"]))
            if not k and dz==0:
                lie = sorted(([max(0,n) for n in g["shoes"]]+[0])[:2],reverse=True)
                # On the palm the head runs on UNDER. That takes the jaws' load off, but for what is left of their spring.
                hang = sum(max(0,n) for n in g["hang"])*max(0,1-UNDER/g["jaws"])
                assert UNDER<SEATED-.0295, "rods stand on the flange"
            if not k:
                need,hold = drive(g["nuts"])
                assert need<MOTOR_POWER*.8 and hold>0, (need,hold)
    twist = 9.81*(mass*(middle[1]-at[0])+total()*.35)/2*.73/(G*box_(.090,.110,.006).j)*(at[2]-at[0])
    assert max(worst.values())<STRESS and drop+twist<SAG and sway<SAG, (worst,drop,twist,sway)
    first,ramps = handle_pull(lie,hang)
    assert max(first,ramps)<200, ("too hard to turn",first,ramps)
    assert abs(frame.bridge_weight(0)[2][0]-total())<1 and abs(frame.bridge_weight(0)[1][0]-weights()["still"])<1
    assert hard<9000 and hard/(NUT/LEAD*math.pi*.0215*.0025)/1e6<2.5
    print("Head: "+", ".join("%s %.0f"%v for v in sorted(worst.items()) if v[0]!="thumb")+" of %d MPa. The thumb sinks %.2f mm, the beam's twist %.2f more: %.2f of 2. It sways %.2f."%(
        STRESS,drop*1000,twist*1000,(drop+twist)*1000,sway*1000))
    print("  Busiest nut %.1f kN. Lifting takes %.0f W of %.0f. On the palm the jaws keep %.0f N; the grip handle takes %.0f N, then %.0f."%(
        hard/1000,need,MOTOR_POWER,hang,first,ramps))


NUT = .110                      # thread in each bronze nut
MOTOR_POWER = 1800.             # vane motor at 6 bar, W; a spring brake in it opens only on air


def drive(nuts):
    """Power to lift, W, and how far the threads are from running back by themselves, in slope."""
    r = .01075
    lead,rub = math.atan(LEAD/(2*math.pi*r)),math.atan(.10/math.cos(math.radians(15)))
    torque = sum(r*(n+600)*math.tan(rub+lead) if n>0 else -r*n*math.tan(rub-lead) for n in nuts)    # 600 N rub in the bushes
    slack = .08/math.cos(math.radians(15))-math.tan(lead)       # even if the grease leaves only .08
    return torque*SPEED/LEAD*2*math.pi/.90,slack


def handle_pull(shoes, hang):
    """N at the end of the grip handle: first the shoes slide out from under what is left of the
    weight, then the ramps draw the jaws up."""
    first = sum(.15*n*(LX-x) for n,x in zip(shoes,(.070,.029)))/BAR
    squeeze = hang/2/math.tan(math.atan(WEDGE)+math.atan(GREASED))
    lift = 2*2*squeeze*(.15+GREASED-WEDGE)+4*60
    return first,lift*math.tan(math.radians(23.2+5.7))*.060/BAR


def controls(at, dz=0, opening=0):
    """Where the hand goes, and how thick it is there: name -> (middle of the grip, radius)."""
    b,_,tip,under = at
    a = math.radians(90-90*opening)
    grip = lambda n:(LX+n*math.cos(a),tip+n*math.sin(a),under+HUB+dz-.085)
    return {"up cord":((CORD_X,b+UP_CORD[0],UP_CORD[1]+.040),.014),"down cord":((CORD_X,b+DOWN_CORD[0],DOWN_CORD[1]+.110),.014),
            "push handle":((CORD_X,b+.57,1.62),.021),"trigger":((CORD_X,b+.632,1.62),.034),
            "grip handle":(grip(BAR),.018),"squeeze lever":(grip(.254),.016)}


def alone(at, bridge):
    """The head against itself, its beam and the hand on the push handle."""
    b = at[0]
    in_bush = {("screw","gearbox"),("guide rod","gearbox"),("guide rod","guide sleeve"),("trip rod","gearbox"),("leg","leg sleeve"),("leg","arm")}
    still = fixed(at)+cords(at)+[p for p in bridge if p.key!="bridge handle"]
    for k in range(41):
        dz = -.626+k*(TOP_STOP+.626)/40
        turns = (0,1) if 0<dz<TOP_STOP else (0,)
        for turn in turns:
            for p in moving(at,dz,turn):
                for q in still:
                    assert (p.key,q.key) in in_bush or kit.meet(p,q)<3e-4, (p.key,q.key,dz,turn)
    for dz in (0,TOP_STOP):
        for k in range(11):
            for p in moving(at,dz,k/10):
                for q in still:
                    assert (p.key,q.key) in in_bush or kit.meet(p,q)<3e-4, (p.key,q.key,dz,k)
    # An unused pilot stands half a millimetre clear of the flange's edge, jaws in or out.
    assert RX-FLAT-.200>=.0005
    # Cords: apart from each other, the handle and the hand on it; pulled to the end either way.
    fist = [gauge("hand on the handle",[kit.rod((CORD_X,b+.57,1.46),Z,.32,.055)])]
    for tip in (-15,0,15):
        loose = [p for p in cords(at,tip) if p.key in ("cord","up grip","down grip","rocker","spacer")]
        for p in loose:
            for q in fist+[p for p in bridge if p.key=="bridge handle"]:
                assert kit.meet(p,q)<1e-4, (p.key,q.key,tip)
    up,down = [next(p for p in cords(at) if p.key==k) for k in ("up grip","down grip")]
    assert up.lo[2]-down.hi[2]>=.20 and down.lo[2]>=1.15 and up.hi[2]<=1.7501
    # The bridge runs into its front stop and the cords swing on, along f only: how far, with a hand on the push handle's trigger.
    # The spacer keeps the grips apart however they swing: the down grip hangs too far under its eye.
    assert UP_CORD[0]-DOWN_CORD[0]-.032-.009>.05
    for name,(f,z) in (("Up",UP_CORD),("Down",DOWN_CORD)):
        far = SWING*math.sqrt((2.487-z-.075)/9.81)
        beside = z+.15>1.45                     # the grip itself hangs beside the push handle, not under its end
        gap = f-.666-(far+.032 if beside else far*(2.487-1.45)/(2.487-z-.15)+.002)
        assert gap>.010, ("cord knocks the hand on the push handle",name,f,gap)
        print("  %s cord swings %.0f mm when the bridge stops, %.0f left to the hand on the push handle."%(name,far*1000,gap*1000))
    # The trip rod lets the handle turn only at the seat and at the empty top: its two round necks.
    necks = [PLATE[0]+dz-2.770 for dz in (0,TOP_STOP)]
    free = [round(dz,3) for dz in [-.626+k*.001 for k in range(1077)] if any(abs(PLATE[0]+dz-2.770-n)<.004 for n in necks)]
    assert all(min(abs(v),abs(v-TOP_STOP))<.005 for v in free)
    print("Head clear of itself, beam, cords and hand over its whole run. Handle free at the seat and the empty top only.")


def run():
    """Both hands, whole: hanging on, up, over, down, plug, four drivers, let go, back."""
    import hand_cart as hc
    alone(hc.HANGS,frame.bridge(hc.HOME))
    assert max(abs(a-b) for a,b in zip(HANG,hc.HANGS))<1e-9
    posts = [q for s in (-1,1) for q in frame.front_post(s*frame.ASIDE)+frame.finger_post(s*frame.PARKED)+frame.parked_feed(s*frame.PARKED)]
    beside_stems(posts)
    low_stems(frame.front_post(frame.GATE))
    pages = [p.id for p in hc.palm.SUB.pages][:12]
    for hc.HAND in (1,-1):
        print("Left hand" if hc.HAND>0 else "Right hand")
        arm = [q for q in hc.for_hand(hc.arm_at_mast()) if q.hi[1]>2.85]
        arm += [q for p in hc.palm.SUB.pieces if p.page in pages for q in hc.seated(p.placed)]
        arm += [q for r in hc.ORDER for p in hc.digit(r).pieces if p.page=="palm" for q in hc.seated(p.placed)]
        hc.thumb_fit(hc.bench(),arm,[q for r in hc.ORDER for q in hc.for_hand(hc.knuckle(r,(90,0,0)))])


if __name__=="__main__":
    run()
