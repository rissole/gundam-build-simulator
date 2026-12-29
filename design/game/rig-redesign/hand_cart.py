#!/usr/bin/env python3
"""A9. Reuse the A8 cart as a hand bench. Run from the project root with -B."""
import csv
import itertools
from functools import lru_cache
import math
import sys
from pathlib import Path

import mast_cart as mast
from mast_cart import block, clear, shift, steps, lower, gauge, kit, X, Y, Z, O, add
import hand_cart_frame as frame
import lifting_head as lifting
import finger_post as fp
import finger
import thumb
import palm

# Coordinates of the level forearm, in mast metres. All gauges are removable.
F = mast.LEVEL[1][1]
H = mast.LEVEL[1][2] + mast.B
DOCK = 4.04
HINGE = F + 6.60
FIRST = 4.61
THUMB_BENCH = 4.33
BENCH = 1.05
TOP = H + .48
LIFT = .35
HOME = F + thumb.T0
TIP_Y = 3.954
TIP_Z = H+thumb.Y0-.132
D = Path(palm.__file__).parent
ORDER = (.14, -.14, .42, -.42)
PINS = [(thumb.X0+x, HOME+t) for x,t in thumb.FOUR]
PINNED,FREE = (0,1),(2,3)        # flange holes on the thumb's outer side, for the head; the two its screws go in first
HANGS = HOME,TOP,TIP_Y,TIP_Z      # where the head stands with the thumb seated


def shaft(key, point, direction, length, radius):
    return gauge(key,[kit.rod(point, direction, length, radius)])


def witness(q, point, direction, radius):
    """Check bore centre and an intact ring of stock outside it."""
    for x in (X,Y,Z):
        if kit._dot(direction,x):
            continue
        for sign in (-1,1):
            inner,outer = [add(point, tuple(sign*v*(radius+dr) for v in x))
                           for dr in (-.001,.001)]
            assert q.depth(inner)<0 and q.depth(outer)>0, (q.key,point,inner,outer)


def along(pieces, other, offsets, note):
    for d in (*kit._steps(offsets),offsets[-1]):
        clear(pieces,other,note,d)


def docked():
    """The bench standing at the mast as the hand is left: arms at the top of
    their legs with every head drawn back, front post slid aside."""
    return bench()+waiting(frame.ASIDE)


def bench():
    return frame.table()+frame.side_frames()


def arm_at_mast():
    """The forearm as the mast holds it, level, before the hand."""
    return mast.handoff_load()+lower(mast.shell_stock(9,12))+mast.seats()


def a4_route():
    """A4's way from the arm cart's bay to the turning place: (x, f, heading) every 0.10 m."""
    import mast_place as place
    x,y = place.EAST[0]-sum(place.BAY[:2])/2,sum(place.BAY[2:])/2-place.EAST[1]
    out = [(x,y,60)]
    for angle,n in ((60,1),(75,1),(82.5,58)):
        s,c = math.sin(math.radians(angle)),math.cos(math.radians(angle))
        for _ in range(n):
            x,y = x-s*.10,y-c*.10
            out.append((x,y,angle))
    return out


def egress(arm):
    """Keep the bar down to the straight part of the A4 aisle."""
    import mast_place as place
    low = shift(mast.deck()+mast.bar(0)+mast.pads(eye=False,retract=1),(0,2.50-mast.ORIGIN-1.16,0))
    # The bearing is the centre of the route envelope, 1.16 m from the nose.
    radius = max(math.hypot(x,y-2.50) for q in low for x in (q.lo[0],q.hi[0])
                 for y in (q.lo[1],q.hi[1]))
    assert radius<1.24 and max(q.hi[2] for q in low)<.31
    assert min(q.lo[2] for q in arm if q.hi[1]>1.20)>.31
    raised = shift(mast.bar(1),(0,mast.RETREAT,0))
    assert any(kit.meet(p,q) for p in raised for q in arm)
    units = place.units(*place.layout(),place.EAST)
    assert place.cart_way(units,place.EAST)
    obs = place.obstacles(units,("arm_cart",))
    def room(x,y):
        hx,hz = place.EAST[0]-x,place.EAST[1]+y
        return min([place.WALL-hx,hz-place.BACK]+[math.hypot(max(x0-hx,hx-x1,0),
                          max(y0-hz,hz-y1,0)) for x0,x1,y0,y1 in obs])
    # Match A4's grid endpoint, then reverse its long straight by 32 increments.
    x,y,angle = a4_route()[-1]
    s,c = math.sin(math.radians(angle)),math.cos(math.radians(angle))
    assert abs(x)<.06 and abs(y-2.50)<.06
    assert room(x,y)>radius+.02
    for i in range(33):
        px,py = x+s*i*.1,y+c*i*.1
        assert not place.hits(place.EAST[0]-px,place.EAST[1]+py,
                              math.radians(-82.5),obs)
    edge = max(q.hi[0] for q in arm if q.hi[1]>1.20)
    assert px-1.61-.26>edge
    print("Grip blocks at 2.50. Folded sweep radius %.3f m. Raise at %.3f, %.3f."%
          (radius,px,py))


def view(stand, target, stock, height=1.63):
    eye = (*stand,height)
    for x in (-1.7075,1.7075):
        assert math.hypot(max(0,abs(x-stand[0])-.0925),max(0,abs(4.25-stand[1])-.12))>BODY
    assert math.dist(eye,target)<2.35, (eye,target)
    for p in stock:
        if p.lo[2]<height+.07:
            r = math.hypot(*(max(0,a-x,x-b) for x,a,b in zip(stand,p.lo,p.hi)))
            assert r>.26, ("footing",eye,p.key)
        if any(max(u,v)<a or min(u,v)>b for a,b,u,v in zip(p.lo,p.hi,eye,target)):
            continue
        for i in range(1,96):
            ray = tuple(a+(b-a)*i/100 for a,b in zip(eye,target))
            assert p.depth(ray)<.0001, ("sight",p.key,eye,target,i)


def watch(x,target,stock):
    """Somewhere beside the bench, walking along with the load, it is in plain sight
    past the front post and the waiting heads."""
    for f in (3.76,4.32,4.70,4.60,4.40,4.20,4.00,3.90,3.65,3.55,3.45,3.35):
        try:
            return view((x,f),target,stock)
        except AssertionError as e:
            why = e
    raise AssertionError(("out of sight",target,why))


def controls():
    # These are condition sets, not inferred sensor values. No action resets a fitted part.
    common = {"wrist locked","elbow rams shut","ram pressure","bench latched","wheels bearing"}
    holes = {"AR-566","screw1","screw2","screw3","screw4"}
    transfer = {"four sleeves","aligned","carrier bearing"}
    hanging = {"pilots loaded","both shoes loaded","upright","hoist braked"}
    states = {
        "index":{"post pinned","bar level","beam at ride","bar empty"},
        "feed":transfer|{"row pinned","level pin","right foot"},
        "finger release":holes|{"root seated"},
        "raise thumb":hanging|{"tip straight","flange free"},
        "open root":hanging|{"high pin","finger post parked","all four secure"},
        "run bridge":hanging|{"high pin","all four open","cranks out"},
        "lower thumb":hanging|{"over seat","track pinned","all four open"},
        "release shoes":{"flange loaded","plug","free pair tight","lift unloaded"},
        "glove":{"five locked","five leads","both taps shut","pump off",
                 "mast power","mast oil","portal clear","tooling clear"},
        "back":{"grip passed","hand open","four spacers","guard tight"},
    }
    def allow(key,proof):
        return (common | states[key]) <= proof
    refused = 0
    for key,state in states.items():
        proofs = common|state
        assert allow(key,proofs)
        for one in proofs:
            assert not allow(key,proofs-{one})
            refused += 1
    def back_out(fixed,holding):
        return holding and not fixed
    assert back_out(set(),True)
    for fixed in holes:
        assert not back_out({fixed},True)
    assert not back_out(set(),False)
    print(len(states),"permits,",refused,"missing proofs refused. Reverse only before retention.")


def gauge_data():
    with (D/'whole.csv').open() as stream:
        rows = list(csv.DictReader(stream))[355:434]
    keys = [p['key'] for p in rows]
    assert [int(p["step"]) for p in rows]==list(range(356,435))
    assert keys[0]=='clearHeel' and keys[-1]=='clearHand'
    assert keys[1:14]==['palm.%d'%i for i in range(1,14)]
    assert keys[14:62]==['finger%+d.%d'%(round(v*1000),i) for v in ORDER for i in range(1,13)]
    assert keys[62:72]==['thumb.%d'%i for i in range(1,11)]
    assert keys[72:78]==['palm.%d'%i for i in range(14,20)]
    count = sum(int(p["pieces"]) for p in rows)
    assert count==99 + 4*107 + 98
    print("Ledger 356 to 434,",count,"pieces.")


HAND = 1                        # 1 the left hand, -1 the mirrored right hand; the bench stays the same
FLIP = ((-1,0,0),(0,1,0),(0,0,1)),(0,0,0)


def for_hand(ps):
    """Solids written for the left hand, as they stand for the hand on the mast."""
    return list(ps) if HAND>0 else [p.moved(FLIP) for p in ps]


def out(v):
    return (HAND*v[0],*v[1:])


def seated(ps):
    return for_hand(lower(ps))


GRIP = 2000.                    # most force one pad is ever wound to, N
RUB = .15                       # steel or nylon on painted aluminium, dry
PAD = .008                      # radius of a round pad
CHEEK = .012                    # thickness of a shoe's base and its two lips
UP = (0,0,1)


DROP = [(0,0,-.05)]


def edge_shoe(at, side, faces, foot, width=.05, rise=.03):
    """A slotted shoe under a plate's lower edge: one base pad pair, two lips.

    at runs along the edge, side is the axis across the plate (0 = e, 1 = t).
    Every shoe is its pads (point, way into the metal, rub), its solid boxes and
    pegs, its stems and the way it leaves once the part is screwed on. A stop
    has no rub: it holds because the metal is in the way. Only a clamp's two
    opposed jaws, squeezed by the player, are given any.
    """
    def point(along,across,f):
        return (across,along,f) if side==0 else (along,across,f)
    lo,hi = faces
    pads = [(point(at+s*width*.3,(lo+hi)/2,foot),UP) for s in (-1,1)]
    for v,d in ((lo,1),(hi,-1)):
        for s in (-1,1):
            pads.append((point(at+s*width*.3,v,foot+rise-PAD),point(0,d,0)))
    boxes = [(point(at-width/2,u,f),point(at+width/2,v,g)) for u,v,f,g in (
        (lo-CHEEK,hi+CHEEK,foot-CHEEK,foot),(lo-CHEEK,lo,foot,foot+rise),
        (hi,hi+CHEEK,foot,foot+rise))]
    return pads,boxes,[((*point(at,(lo+hi)/2,0)[:2],foot-CHEEK),(0,0,-1))],DROP


def rests(*points):
    """Round pins straight up from the table. They stop nothing sideways."""
    return [(p,UP) for p in points],[],[(p,(0,0,-1)) for p in points],DROP


def jaws(pads):
    """Opposed jaws a clamp squeezes shut: these hold by rubbing too."""
    return [(p,d,RUB) for p,d in pads]


def tray(e, t, f, rise=.045):
    """A floor with a wall on each side. e and t are the two pairs of edges."""
    (a,b),(c,d) = e,t
    pads = [((x,y,f),UP) for x in (a+.015,b-.015) for y in (c+.015,d-.015)]
    for up in (f+.012,f+rise-.010):         # between the screw holes in its long faces
        pads += [((x,y,up),(n,0,0)) for x,n in ((a,1),(b,-1)) for y in (c+.104,d-.077)]
        pads += [((x,y,up),(0,n,0)) for y,n in ((c,1),(d,-1)) for x in (a+.04,b-.04)]
    boxes = [((a-CHEEK,c-CHEEK,f-CHEEK),(b+CHEEK,d+CHEEK,f)),
             ((a-CHEEK,c+.03,f),(a,d-.03,f+rise)),((b,c+.03,f),(b+CHEEK,d-.03,f+rise)),
             ((a+.02,c-CHEEK,f),(b-.02,c,f+rise)),((a+.02,d,f),(b-.02,d+CHEEK,f+rise))]
    return pads,boxes


# What turns a part away when it is offered the wrong way round. Pegs: the hole
# they need, where the peg starts, its way, length and radius. e, t, f.
PEGS = {"AR-626":((.008,6.42,.063),(0,-1,0),.030,.005),     # a knuckle block's own thread
        "AR-627":((.334,6.42,.063),(0,-1,0),.030,.005),
        "AR-624":((-.402,5.965,-.114),X,.030,.0075)}        # a palm pad's own stud hole
SLANT = (-.377,5.965,.347),(-.345,6.035,.361)               # the tray catch leans over the slant


PRESSED = .028                  # a soft block or peg the part pushes down


def holds(pn,j,shut=True,pressed=True):
    """The shoes that carry each palm part. Every pad sits on a plain face or in
    a hole the part has anyway, so the palm needs nothing for the cart. shut is
    how the catch behind a knuckle block stands. Points in e, t, f."""
    if pn=="AR-621":            # two shoes below, one clamp on the outer edge
        edge,t0,t1 = .44,5.80,5.824
        pads = [((.425,t,f),(0,d,0)) for t,d in ((t0,1),(t1,-1)) for f in (.08,.12)]
        boxes = [((.41,t0-CHEEK,.07),(edge+CHEEK,t0,.13)),((.41,t1,.07),(edge+CHEEK,t1+CHEEK,.13)),
                 ((edge,t0,.07),(edge+CHEEK,t1,.13))]
        feet = [edge_shoe(e,1,(t0,t1),-.55) for e in (-.20,.20)]            # the same two for either hand
        return feet+[
            (jaws(pads),boxes,[((edge+CHEEK,5.812,.10),X)],[(.20,0,0)])]
    if pn=="AR-622":            # four pins, and four blocks on soft cylinders: two fill the ends of its window
        foot,top,y = -.53-CHEEK,-.505,-.516
        out_ = [rests(*((x,t,-.53) for x in (-.335,.335) for t in (5.91,6.12)))]
        for lo,edge,d in ((-.13,-.13,-1),(.275,.30,1),(.105,None,0),(-.30,None,0)):
            pads = [((edge,t,y),(d,0,0)) for t in (5.97,6.235)] if d else []
            if d:
                pads += [((lo+.0125,t,y),(0,n,0)) for t,n in ((5.935,-1),(6.27,1))]
            low = PRESSED if lo==-.30 and pressed else 0        # the post's own metal pushes this one down
            out_.append((pads,[((lo,5.935,foot-low),(lo+.025,6.27,top-low))],
                         [((lo+.0125,6.17,foot-low),(0,0,-1))],DROP))
        return out_
    if pn=="AR-623":            # all of it goes down again through the heel post's window, either hand's
        down = [(0,0,-.80)]
        pads = [((-.04+.017*u,6.0+.017*v,.272),(u,v,0)) for u,v in ((1,0),(-1,0),(0,1),(0,-1))]
        low = PRESSED if pressed else 0                         # the other hand's peg finds no hole
        lip = [((x,6.132,.275),(0,-1,0)) for x in (-.08,.08)]
        pins = rests(*((x,t,.26) for x in (-.09,.09) for t in (5.975,6.10)))
        return [(*pins[:3],down),(pads,[((-.04,6.0,.248),UP,.030,.0165)],[((-.04,6.0,.248),(0,0,-1))],down),
                ([],[((.04,6.0,.248-low),UP,.030,.0165)],[((.04,6.0,.248),(0,0,-1))],down),
                (lip,[((-.095,6.132,.248),(.095,6.144,.285))],[((x,6.138,.248),(0,0,-1)) for x in (-.08,.08)],down)]
    if pn=="AR-640":            # a tray with four sides, the outer one a spring catch
        pads,boxes = tray((-.365,-.230),(5.870,6.164),.20)
        if shut:                # the outer wall runs on up and leans in over the slant
            boxes += [((-.377,5.965,.245),(-.365,6.035,.361)),SLANT]
        else:                   # let down flat on its hinge
            boxes[1] = ((-.542,5.90,.188),(-.377,6.134,.20))
        return [(pads,boxes,[((-.377,t,.194),(-1,0,0)) for t in (5.925,6.11)],
                 [(0,0,-.06),(-.21,0,-.06)])]
    if pn=="AR-624":            # a clamp on each long edge, through the open hand
        out = []
        out_,in_ = -.390,-.365
        for t,d in ((5.88,1),(6.18,-1)):
            back,face = sorted((t-d*CHEEK,t)),sorted((t-d*CHEEK,t+d*.03))
            f0,f1 = -.145,-.095
            boxes = [((out_,back[0],f0),(in_,back[1],f1)),
                     ((out_-CHEEK,face[0],f0),(out_,face[1],f1)),
                     ((in_,face[0],f0),(in_+CHEEK,face[1],f1))]
            pads = []
            for f in (f0+.012,f1-.012):
                pads += [((out_,t+d*.018,f),X),((in_,t+d*.018,f),(-1,0,0)),
                         (((out_+in_)/2,t,f),(0,d,0))]
            out.append((jaws(pads),boxes,[((out_-CHEEK,t+d*.009,-.12),(-1,0,0))],
                        [(0,-d*.035,0),(-.20,-d*.035,0)]))
        at = PEGS[pn]
        return out+[([],[at],[(at[0],(-1,0,0))],[(-.04,0,0),(-.20,0,0)])]
    if pn in ("AR-626","AR-627"):
        # A shoe under the end, and one clamp over the front at half height.
        a,b = (-.08,.04) if pn=="AR-626" else (.29,.44)
        front = 6.41
        pads = jaws([((e,6.39,f),(d,0,0)) for e,d in ((a,1),(b,-1)) for f in (-.02,.02)])
        pads += [((e,front,0),(0,-1,0)) for e in (a+.02,b-.02)]
        boxes = [((a-CHEEK,6.375,-.03),(a,front,.03)),((b,6.375,-.03),(b+CHEEK,front,.03)),
                 ((a-CHEEK,front,-.03),(b+CHEEK,front+CHEEK,.03))]
        x = PEGS[pn][0][0]
        boxes += [((x-.02,front,.03),(x+.02,front+CHEEK,.075)),PEGS[pn]]
        at,wide = (0,.07) if pn=="AR-626" else (.365,.10)       # the middle one serves either hand
        return [edge_shoe(at,1,(6.35,front),-.56,width=wide,rise=.025),
                (pads,boxes,[(((a+b)/2,front+CHEEK,0),Y)],[(0,.20,0)]) if pn=="AR-626" else
                (pads,boxes,[((b+CHEEK,6.40,0),X)],[(0,.08,0),(.30,.08,0)])]     # on the side arm: it keeps the front post narrow
    if pn=="AR-628":            # a plug in the finger's square pocket, a nose through its wire hole
        f = palm.ROWS[j]
        depths = (6.460,6.488)
        pads = [((.06+u*.045,t,f+v*.062),(0,0,v)) for u in (-1,1) for v in (-1,1) for t in depths]
        pads += [((.06+u*.062,t,f+v*.045),(u,0,0)) for u in (-1,1) for v in (-1,1) for t in depths]
        pads += [((.06+u*.045,6.448,f-.045),(0,-1,0)) for u in (-1,1)]
        pads += [((.058,6.41,f+.045),Y)]
        a,b = (.051,.080) if shut else (.070,.099)
        back = .052 if pressed else 0           # it meets the block and is pushed into the plug
        return [(pads,[((-.002,6.448,f-.062),(.122,6.512,f+.062)),
                       ((a,6.398,f+.039),(b,6.409999,f+.051)),
                       ((.075,6.40,f+.045),Y,.05,.005),
                       ((.021,6.398+back,f+.039),(.050,6.409999+back,f+.051)),
                       ((.045,6.40+back,f+.045),Y,.05-min(back,.04),.005)],[((.06,6.512,f),Y)],[(0,.20,0)])]
    if pn=="AR-629":            # one clamp across the beam, from the fingers' side
        a,b = .245,.296
        pads = jaws([((e,5.87,f),(d,0,0)) for e,d in ((a,1),(b,-1)) for f in (-.20,-.12)])
        boxes = [((a-CHEEK,5.85,-.21),(a,5.916,-.11)),((b,5.85,-.21),(b+CHEEK,5.916,-.11)),
                 ((a-CHEEK,5.916,-.21),(b+CHEEK,5.916+CHEEK,-.11))]
        return [(pads,boxes,[((b+CHEEK,5.90,-.16),X)],[(0,.08,0),(.30,.08,0)])]
    if pn=="AR-638":            # two shoes below, one clamp over the top edge, on the four guides
        a,b,top = .57,.59,.62
        pads = [((e,t,.605),(d,0,0)) for e,d in ((a,1),(b,-1)) for t in (6.21,6.25)]
        boxes = [((a-CHEEK,6.20,.59),(a,6.26,top)),((b,6.20,.59),(b+CHEEK,6.26,top)),
                 ((a-CHEEK,6.20,top),(b+CHEEK,6.26,top+CHEEK))]
        rods = [((.5725,t+.0066*u,y+.0066*v),(0,u,v)) for t in (5.91,6.30) for y in (-.515,.465)
                for u,v in ((1,0),(-1,0),(0,1),(0,-1))]
        return [edge_shoe(t,0,(a,b),-.62) for t in (6.06,6.38)]+[(rods,[],[],DROP)]+[
            (jaws(pads),boxes,[((b+CHEEK,6.23,.605),X)],[(0,0,.05),(.20,0,.05)])]
    if pn=="AR-639":            # two clamps across the two long edges
        out = []
        for f in (-.25,.25):
            pads,boxes = [],[]
            for t,d in ((6.44,1),(6.62,-1)):
                pads += [((.5815,t,f+v),(0,d,0)) for v in (-.015,.015)]
                u = sorted((t,t-d*CHEEK))
                boxes.append(((.570,u[0],f-.025),(.612,u[1],f+.025)))
            boxes.append(((.600,6.44-CHEEK,f-.025),(.612,6.62+CHEEK,f+.025)))
            out.append((jaws(pads),boxes,[((.612,6.53,f),X)],[(.25,0,0)]))
        return out
    return []


def every_pad(pn,j):
    """Points in mast metres, with the rub each pad may count on."""
    return [(out(mast_point(p[0])),out(p[1]),p[2] if len(p)>2 else 0.) for shoe in holds(pn,j) for p in shoe[0]]


def mast_point(p):
    return (p[0],F+p[1],H+p[2])


def stem_length(here,way):
    """From a shoe out to the side arm, the front post or the table."""
    return (frame.SILL[1]-abs(here[0]),4.25-here[1],here[2]-.365)[way]


def shoe_boxes(shoe,key,offset=O):
    out = []
    for lo,hi,*peg in shoe[1]:
        if peg:
            out.append(shaft("shoe "+key,add(mast_point(lo),offset),hi,*peg))
            continue
        a,b = [add(mast_point(v),offset) for v in (lo,hi)]
        out.append(block("shoe "+key,a[0],b[0],a[1],b[1],a[2],b[2]))
    return out


# Every holder of the palm, where it waits and how it comes and goes. A place is
# (x, f, height, open) away from where it holds the part. way: which stems.
SINK = .245                             # shoes on the table wait this much lower: AR-622 comes in over them
DOWN = .93                              # and the lift under AR-623 this much
RIDES = {"AR-621":.25,"AR-626":.20,"AR-627":.20}        # shoes that carry the part in along f


def group(pn,j,way,pressed=True):
    """The shoes of one part whose stems run one way: 0 side, 1 front, 2 down."""
    shoes = holds(pn,j,pressed=pressed)
    if pn=="AR-639":
        return shoes if way==0 else []
    return [s for s in shoes if s[2] and [i for i in range(3) if s[2][0][1][i]][0]==way]


@lru_cache(None)
def holders():
    """(pn, j, way) -> (places on the way in, places out). First in and last out is
    where it waits. The part is carried from the last place in to home."""
    out = {}
    for p in palm.SUB.pieces:
        for j in range(len(p.placed)):
            for way in range(3):
                shoes = group(p.pn,j,way)
                if not shoes:
                    continue
                boxes = [b for s in shoes for b in shoe_boxes(s,p.pn)]
                key = p.pn,j,way
                if p.pn=="AR-623":
                    wait = (0,0,-DOWN,0)
                    out[key] = [wait,(0,0,.24,0)],[wait]
                elif p.pn=="AR-622":        # waits where it receives the post
                    out[key] = [(0,0,-SINK,0),(0,0,-.20,0)],[(0,0,-SINK,0)]
                elif way==2:
                    wait,ride = (0,0,-.15 if p.pn=="AR-638" else -SINK,0),RIDES.get(p.pn,0)
                    out[key] = [wait]+([(0,0,0,0),(0,ride,0,0)] if ride else []),[wait]
                elif way==1:
                    back = 4.25-max(b.hi[1] for b in boxes)
                    turned = 1 if p.pn=="AR-628" else 0         # both noses wait turned to pass a wire hole
                    out[key] = [(0,back,0,turned)]+([(0,.19,0,1)] if turned else []),[(0,0,0,1),(0,back,0,1)]+([] if turned else [(0,back,0,0)])
                else:
                    side = 1 if boxes[0].lo[0]>0 else -1
                    back = .845-max(b.hi[0] for b in boxes) if side>0 else -.845-min(b.lo[0] for b in boxes)
                    if p.pn=="AR-639":          # its upright bar, 25 thick, stops at the arm
                        back -= side*.025
                    top = frame.WAIT-arm_height(p.pn)
                    drawn = lambda f=0,z=0,o=0:(back,f,z,o)
                    if p.pn=="AR-640":
                        flat = [(0,0,-.06,1),(-.21,0,-.06,1),(-.21,0,-.06,0)]
                        out[key] = [drawn(z=top),drawn(z=-.06),*flat[::-1]],[*flat,drawn(z=-.06),drawn(z=top)]
                    elif p.pn=="AR-624":
                        out[key] = [drawn(z=top,o=1),drawn(o=1),(-.15,0,0,1),(0,0,0,1)],[(0,0,0,1),drawn(o=1),drawn(z=top,o=1)]
                    elif p.pn=="AR-629":
                        out[key] = [drawn(.08,top),drawn(.08),(.36,.08,0,0),(.36,0,0,0)],[(0,.08,0,0),drawn(.08),drawn(.08,top)]
                    elif p.pn=="AR-627":
                        out[key] = [drawn(.08,top),drawn(.08),(0,.08,0,0)],[(0,.08,0,0),drawn(.08),drawn(.08,top)]
                    elif p.pn=="AR-638":
                        out[key] = [drawn(z=top),drawn(z=.05),(0,0,.05,0)],[(0,0,.05,0),drawn(z=.05),drawn(z=top)]
                    else:
                        out[key] = [drawn(z=top),drawn()]+([(.20,0,0,0)] if p.pn=="AR-639" else []),[drawn(),drawn(z=top)]
    return out


CARRIES = {("AR-621",2),("AR-622",2),("AR-623",2),("AR-626",2),("AR-627",2),("AR-628",1),("AR-624",0),("AR-629",0),("AR-639",0)}


def arm_height(pn):
    """Height of the side arm when this head holds its part."""
    at = {"AR-639":0.,"AR-624":-.12}.get(pn)
    if at is None:
        at = group(pn,0,0)[0][2][0][0][2]
    return H+at-frame.ROW.get(pn,0)


def head(pn,j,way,place):
    """One holder's shoes and stems at a place, without the arm or post behind them."""
    x,f,z,open_ = place
    out = []
    pressed = {"AR-622":z>-.21,"AR-623":z>-.05,"AR-628":f<.06}.get(pn,True)
    for shoe in (group(pn,j,way,pressed) if not (open_ and pn in ("AR-640","AR-628")) else
                 [s for s in holds(pn,j,shut=False,pressed=pressed)]):
        d = (x,f+(open_*shoe[3][0][1] if pn=="AR-624" else 0),z)
        out += shoe_boxes(shoe,pn,d)
        for point,to in shoe[2]:
            here = add(mast_point(point),d)
            if way==2:                      # stands in a sprung foot under the table
                long = mast_point(point)[2]-.315
                out += [shaft("stem "+pn,here,to,long,frame.STEM[2].b/2),
                        shaft("cylinder",(here[0],here[1],.035),UP,.29,.016)]
            elif pn!="AR-639" and stem_length(here,way)>.001:
                out.append(shaft("stem "+pn,here,to,stem_length(here,way),frame.STEM[way].b/2))
    if pn=="AR-639":                        # both clamps on one upright bar; a foot on its middle takes the one stem, nearer the mast
        b = add(mast_point((.612,6.53,0)),(x,f,z))
        out.append(block("shoe "+pn,b[0],b[0]+.025,b[1]-.02,b[1]+.02,b[2]-.275,b[2]+.275))
        s = frame.BOSS[pn][0]+f
        out.append(block("shoe "+pn,b[0],b[0]+.025,s-.025,b[1]-.02,b[2]-.025,b[2]+.025))
        if frame.SILL[1]-b[0]-.025>.001:
            out.append(shaft("stem "+pn,(b[0]+.025,s,b[2]),X,frame.SILL[1]-b[0]-.025,.016))
    if pn=="AR-623":
        points = [add(mast_point(at),(x,f,z)) for s in group(pn,j,2) for at,_ in s[2]]
        out = [q for q in out if q.key not in ("stem "+pn,"cylinder")]+frame.thumb_post_lift(points[0][2],points)
    return out


# What the other hand has besides: the whole opposite arm, a clamp on the front post and three shoes.
SPARE = ("AR-626",1),("AR-627",2),("AR-638",2)


def mirrored(ps):
    return [p.moved(FLIP) for p in ps]


def side_of(key):
    return -1 if key[0] in ("AR-640","AR-624") else 1


def arm_with(side,z,skip=None):
    """A side arm at a height with every head but one drawn back on it. Both arms
    carry the same heads. side is the hand's own, as everything here."""
    out = frame.side_arm(side,z)
    for key,(come,_) in holders().items():
        if key[2]==0 and not (key==skip and side_of(key)==side):
            x,f,_,o = come[0]
            one = head(*key,(x,f,z-arm_height(key[0]),o))
            out += one if side_of(key)==side else mirrored(one)
    return out


def at_place(key,place,post=frame.GATE):
    """A holder at a place, with the arm it slides on if it has one."""
    out = head(*key,place)
    if key[2]==0:
        out += arm_with(side_of(key),arm_height(key[0])+place[2],key)
    return for_hand(shift(out,(post-frame.GATE,0,0)) if key[2]==1 else out)


def waiting(post, busy=()):
    """Everything that waits: shoes sunk, lift down, arms up, front heads drawn back,
    and all that only the other hand needs."""
    out = frame.front_post(post)+mirrored(frame.under_table()) if HAND<0 else frame.front_post(post)+frame.under_table()
    for side in (-1,1):
        if not any(k[2]==0 and side_of(k)==side for k in busy):
            out += arm_with(side,frame.WAIT)
    for key,(come,_) in holders().items():
        if key[0::2] in SPARE:
            twin = mirrored(head(*key,come[0]))
            out += shift(twin,(post+frame.GATE,0,0)) if key[2]==1 else twin
    out = for_hand(out)
    for key,(come,_) in holders().items():
        if key[2] and key not in busy:
            out += at_place(key,come[0],post)
    return out


def slots_fit():
    """Every stem and lift tube, for the hand on the mast, keeps 1 mm clear in a listed slot at every height."""
    n = 0
    for key,(come,go) in holders().items():
        if key[2]!=2:
            continue
        places = [*come,(0,0,0,0),*go]
        for a,b in zip(places,places[1:]):
            for u in steps(0,1,8):
                for q in at_place(key,(0,*[a[i]+(b[i]-a[i])*u for i in (1,2)],0)):
                    if q.lo[2]<.353 and q.hi[2]>.365:
                        assert any(x0+.001<=q.lo[0] and q.hi[0]<=x1-.001 and f0+.001<=q.lo[1] and q.hi[1]<=f1-.001
                                   for k in ("near cover","shelf") for x0,x1,f0,f1 in frame.SLOTS[k]), ("no slot",key,q.key,q.lo,q.hi)
                        n += 1
    for x0,x1,f0,f1 in frame.SLOTS["near cover"]:
        assert -.400<x0 and x1<.400 and 3.080<f0 and f1<3.920
    print(n,"stem places in the listed slots.")


def same_bench():
    """Nothing changes over: with the front post taken off, the bench that waits for one
    hand is, solid for solid, the bench that waits for the other."""
    global HAND
    seen_ = []
    for HAND in (1,-1):
        seen_.append(sorted((q.key,*[round(v,5)+0. for v in (*q.lo,*q.hi)])
                            for q in waiting(HAND*frame.GATE if HAND>0 else frame.GATE)))
    HAND = 1
    # The post itself stands at x .06 or -.06; its solids are compared from its own middle.
    front = lambda q,x:q[2]>3.95 and (q[0],round(q[1]-x,5),*q[2:4],round(q[4]-x,5),*q[5:])
    a,b = [(sorted(q for q in s if not front(q,0)),sorted(front(q,x) for q in s if front(q,0)))
           for s,x in zip(seen_,(frame.GATE,-frame.GATE))]
    assert a[0]==b[0], ("moves for the other hand",[q for q in a[0] if q not in b[0]][:3])
    assert a[1]==b[1], ("front post is one-sided",[q for q in a[1] if q not in b[1]][:3])
    print(len(seen_[0]),"solids wait in the same places for either hand.")


def palm_fixture(q,j,way=None):
    """Everything that holds one palm part, where it holds it."""
    return [s for key in holders() if key[:2]==(q.key.split("@")[0],j) and way in (None,key[2])
            for s in at_place(key,(0,0,0,0))]


def travel(key,places,stock,note):
    """Move a holder through its places past everything standing there."""
    for a,b in zip(places,places[1:]):
        n = max(1,math.ceil(math.dist(a[:3],b[:3])/.03))
        for i in range(n+1):
            clear(at_place(key,(*[u+(v-u)*i/n for u,v in zip(a[:3],b[:3])],b[3])),stock,note+" "+key[0])


def slotted(stock):
    """The shoes and the lift go through slots in the table and the side shelf."""
    return [c for c in stock if "plate" not in c.key]


def let_go(carried,stock,post=frame.GATE):
    """The holders leave the finished joint and go back to where they wait, one after another."""
    left = list(carried)
    for key in list(carried):
        left.remove(key)
        travel(key,[(0,0,0,0)]+holders()[key][1],
               stock+waiting(post,left+[key])+[s for k in left for s in at_place(k,(0,0,0,0))],"holder leaves")


def balanced(centre_, kg, pads, force=O, at=None, twist=O):
    """The pushes, one per pad, that keep a part still under its weight, one
    force at a point and one twist. Or None: then it moves. Each pad is a
    point, a way into the metal and how much it may rub."""
    want = [-force[0],-force[1],9.81*kg-force[2]]
    lever = [10*(a-b) for a,b in zip(at or centre_,centre_)]
    want += [-a-10*b for a,b in zip(kit._cross(lever,force),twist)]     # tenths of a metre
    columns,owner = [],[]
    for i,(point,into,rub) in enumerate(pads):
        u = X if abs(into[0])<.5 else Y
        v = kit._cross(into,u)
        arm = [10*(a-b) for a,b in zip(point,centre_)]
        for a,b in ((1,1),(1,-1),(-1,1),(-1,-1)) if rub else ((0,0),):
            push = [into[k]+rub*.7071*(a*u[k]+b*v[k]) for k in range(3)]
            columns.append(push+list(kit._cross(arm,push)))
            owner.append(i)
    x = balance(columns,want)
    if x is None:
        return None
    return [sum(v for v,o in zip(x,owner) if o==i) for i in range(len(pads))]


def carries(centre_, kg, pads, limit=GRIP, sway=.10, rub=RUB):
    """Can round grips hold a finished digit still? Its weight and a sideways
    jolt of a tenth of it each way, by pushes and dry friction. Returns the
    largest push on one pad in N, or None if nothing balances."""
    worst,w = 0,9.81*kg
    for jolt in (O,(sway*w,0,0),(-sway*w,0,0),(0,sway*w,0),(0,-sway*w,0)):
        load = balanced(centre_,kg,[(p[0],p[1],rub) for p in pads],jolt)
        if load is None:
            return None
        worst = max(worst,*load)
    return worst if worst<=limit else None


EVEN = 1e-6                     # shares the load over the pads instead of piling it on a few


def balance(columns,want):
    """Even, non-negative pushes that add up to want (Lawson and Hanson's method
    with a small weight on the pushes themselves), or None if nothing does."""
    n = len(columns)
    x,used = [0.]*n,[]
    scale = max(map(abs,want))
    def gap():
        return [w-sum(c[k]*v for c,v in zip(columns,x) if v) for k,w in enumerate(want)]
    for _ in range(10*n):
        r = gap()
        gain,best = max(((sum(a*b for a,b in zip(columns[i],r)),i)
                         for i in range(n) if i not in used),default=(0,0))
        if gain<1e-6*scale:
            break
        used.append(best)
        while True:
            trial = solve(columns,used,want)
            if min(trial)>0:
                break
            step = min(x[i]/(x[i]-t) for i,t in zip(used,trial) if t<=0)
            for i,t in zip(used,trial):
                x[i] += step*(t-x[i])
            used = [i for i in used if x[i]>1e-9]
            x = [v if i in used else 0. for i,v in enumerate(x)]
        x = [0.]*n
        for i,t in zip(used,trial):
            x[i] = t
    return x if max(map(abs,gap()))<3e-3*scale else None


def solve(columns,used,want):
    """Least squares over the used columns, by elimination."""
    m = len(used)
    rows = [[sum(a*b for a,b in zip(columns[i],columns[j]))+(EVEN if i==j else 0) for j in used]
            +[sum(a*b for a,b in zip(columns[i],want))] for i in used]
    for k in range(m):
        p = max(range(k,m),key=lambda i:abs(rows[i][k]))
        rows[k],rows[p] = rows[p],rows[k]
        for i in range(k+1,m):
            f = rows[i][k]/rows[k][k]
            rows[i] = [a-f*b for a,b in zip(rows[i],rows[k])]
    out = [0.]*m
    for k in reversed(range(m)):
        out[k] = (rows[k][m]-sum(rows[k][j]*out[j] for j in range(k+1,m)))/rows[k][k]
    return out


def bears(stock,point,into,radius=PAD):
    """Every part of a pad's face has metal right behind it, none in front."""
    u = X if abs(into[0])<.5 else Y
    v = kit._cross(into,u)
    for r in (0,.5*radius,.95*radius):
        for b in range(0,360,30):
            c,s = r*math.cos(math.radians(b)),r*math.sin(math.radians(b))
            here = [point[k]+c*u[k]+s*v[k] for k in range(3)]
            inside,outside = [tuple(here[k]+d*into[k] for k in range(3)) for d in (.0008,-.0008)]
            if not any(q.depth(inside)>0 for q in stock) or any(q.depth(outside)>0 for q in stock):
                return False
    return True


def one_point(pn,j):
    """The single contact each part had before, kept to prove the check bites."""
    old = {"AR-621":((.18,5.812,-.55),UP),"AR-622":((-.185,6.02,-.53),UP),
           "AR-623":((.05,6.02,.26),UP),"AR-626":((-.02,6.38,-.56),UP),
           "AR-627":((.35,6.38,-.56),UP),"AR-638":((.58,6.20,-.62),UP),
           "AR-640":((-.365,6.00,.26),X),"AR-624":((-.390,6.04,-.12),X),
           "AR-629":((.296,5.89,-.16),(-1,0,0)),"AR-639":((.60,6.56,.20),(-1,0,0))}
    return old.get(pn) or ((.24,6.50,palm.ROWS[j]),(0,-1,0))


SQUEEZE = 60.                   # the plate wound onto each spacer tube, N
LIGHT = 50.                     # a light push, at any corner of a part, N
DRIVE = 150.,15.                # leaning on a driver, N, and its twist, N·m


def loose_before(pn):
    """The three supports that let their part slide, kept to prove the check bites."""
    if pn=="AR-622":
        return rests((-.25,5.91,-.53),(-.25,6.12,-.53),(.38,5.91,-.53),(.38,6.12,-.53))[0]
    if pn=="AR-623":
        return rests((-.09,5.975,.26),(-.09,6.10,.26),(.15,5.975,.26),(.15,6.10,.26))[0]
    if pn=="AR-640":
        return [((e,t,.20),UP) for t in (5.925,6.11) for e in (-.35,-.25)]


def stands(q, kg, middle, pads):
    """The largest push on a pad while someone pushes at any corner, or None."""
    worst = max(balanced(middle,kg,pads) or [math.inf])
    for corner in itertools.product(*zip(q.lo,q.hi)):
        for way in (X,Y,finger.neg(X),finger.neg(Y)):
            load = balanced(middle,kg,pads,tuple(LIGHT*v for v in way),corner)
            worst = max(worst,*(load or [math.inf]))
    return worst if worst<=GRIP else None


def ringed(point, d, r):
    """Four points round a screw."""
    u = X if abs(d[0])<.5 else Y
    v = kit._cross(d,u)
    return [tuple(point[k]+1.6*r*w[k]*n for k in range(3)) for w in (u,v) for n in (-1,1)]


def joint(q, host, head, d, r, length):
    """Where a screw pulls its part against the metal behind: points on that face."""
    out = []
    for p in ringed(head,d,r):
        for n in range(1,int(length*2000)):
            a,b = [tuple(p[k]+d[k]*(n/2000+o) for k in range(3)) for o in (-.0004,.0004)]
            if q.depth(a)>0 and q.depth(b)<=0:
                if any(h.depth(b)>0 for h in host):
                    out.append(tuple(p[k]+d[k]*n/2000 for k in range(3)))
                break
    return out


def drive_holds(q, kg, middle, pads, host, screws):
    """Lean on the driver at each screw in turn and twist it. Only shoes, screws
    already tight and the metal behind the screw may hold the part."""
    tight,worst = [],0
    for head,d,r,length in screws:
        seat = joint(q,host,head,d,r,length)
        if len(seat)<3:
            return None
        back = [(p,finger.neg(d),0.) for p in seat]
        for turn in (-1,1):
            load = balanced(middle,kg,pads+tight+back,tuple(DRIVE[0]*v for v in d),head,
                            tuple(turn*DRIVE[1]*v for v in d))
            if load is None or max(load)>GRIP:
                return None
            worst = max(worst,*load)
        tight += [(p,w,RUB) for p in seat for w in (d,finger.neg(d))]
    return worst


# What keeps each part the cart does not carry. Every other way is blocked by metal.
KEPT = {"AR-625":("two studs click into the liner",("-e",)),
        "AR-641":("the end cap closes the groove",()),
        "AR-642":("clicks into the end of the bar",("+f",)),
        "AR-630":("clicks into its bore",("+t",)),
        "AR-631":("clicks into the wrist and the rear socket",("+t","-t")),
        "AR-632":("collar clicks over the plug",("+t","-t")),"AR-633":("collar clicks over the plug",("+t","-t")),
        "AR-634":("collar clicks over the plug",("+t","-t")),"AR-635":("collar clicks over the plug",("+t","-t")),
        "AR-636":("collar clicks over the plug",("+t","-t")),
        "AR-637":("a sprung ball in the guide",("+e",))}
WAYS = {"+e":X,"-e":(-1,0,0),"+t":Y,"-t":(0,-1,0),"+f":UP,"-f":(0,0,-1)}


def free_ways(q, stock, step=.004):
    """The ways a part can still move once it sits: nothing is in its road there."""
    near = [p for p in stock if p is not q and all(p.lo[i]<q.hi[i]+step and p.hi[i]>q.lo[i]-step for i in range(3))]
    return tuple(k for k,d in WAYS.items()
                 if not any(kit.meet(q,p,tuple(step*v for v in d))>.0004 for p in near))


# Soft cylinder under metal: its push up in N, and where. e, t, f.
SOFT = {"AR-622":(25.,(-.2875,6.1025,-.53)),"AR-623":(15.,(.04,6.0,.26))}


def guides():
    """Four rods in the back screws' threads, each with a sprung ball at its end."""
    return [shaft("guide",out((.424,F+t,H+y)),out(X),.50,.0055) for t in (5.91,6.30) for y in (-.515,.465)]


def palm_holds():
    """Every page of the palm: nothing on it slides, tips or falls, whether it is
    pushed, screwed down or only clicked in. No part may be left out."""
    built = seated(palm.FLANGE.placed)
    said,driven,clicked = [],0,0
    screws_on = {}
    for page in palm.SUB.pages:
        parts = palm.SUB.on(page)
        fresh = [(p,j,q) for p in parts for j,q in enumerate(seated(p.placed))]
        for p in parts:
            if hasattr(p,"drive"):
                heads,d,r,length = p.drive
                d = out(kit._mv(mast.LEVEL[0],d))
                for head in heads:
                    screws_on.setdefault(page.id,[]).append((out(add(mast.UP,mast.put(mast.LEVEL,head))),d,r,length))
        stock = built+[q for _,_,q in fresh]+(guides() if page.id=="posts" else [])
        for p,j,q in fresh:
            if hasattr(p,"drive"):
                continue
            assert bool(holds(p.pn,0)) != (p.pn in KEPT), ("nothing said about",p.pn)
            if p.pn in KEPT:
                ways = tuple({"+e":"-e","-e":"+e"}.get(w,w) if HAND<0 else w for w in free_ways(q,stock))
                assert set(ways)<=set(KEPT[p.pn][1]) and "-f" not in ways, ("falls or slides",p.pn,ways)
                clicked += 1
                continue
            kg = kit.weight(p,1500)
            pads = every_pad(p.pn,j)
            for point,into,_ in pads:
                peg = (p.pn=="AR-623" and abs(math.hypot(HAND*point[0]+.04,point[1]-F-6.0)-.017)<1e-6
                       or p.pn=="AR-638" and not into[0] and HAND*point[0]==.5725 and abs(point[2]-H)<.6)
                small = .005 if (p.pn,into)==("AR-628",Y) else .006
                assert bears([q],point,into,.0005 if peg else small+EDGE), ("pad off the flat",p.pn,point)
            middle = kit.centre(q,1500)
            if p.pn in SOFT:                    # the soft block or peg under it takes off some of its weight
                up,at = SOFT[p.pn]
                less = kg-up/9.81
                middle = [(kg*m-up/9.81*v)/less for m,v in zip(middle,out(mast_point(at)))]
                kg = less
            push = stands(q,kg,middle,pads)
            assert push, ("slides or tips",p.pn)
            a,d = one_point(p.pn,j)
            assert not stands(q,kg,middle,[(out(mast_point(a)),out(d),RUB)]), p.pn
            old = loose_before(p.pn)
            if old:
                assert not stands(q,kg,middle,[(out(mast_point(v[0])),v[1],0.) for v in old]), p.pn
            said.append((p.pn,q,kg,middle,pads,push,page.id))
        # A page's screws go through the parts that came with it, or before it.
        for tag in {k for k in screws_on if k==page.id}:
            left = list(screws_on[tag])
            for pn,q,kg,middle,pads,push,_ in said:
                mine = [s for s in left if len(joint(q,[o for o in stock if o is not q],*s))>2
                        and q.depth(add(s[0],tuple(.004*v+1.6*s[2]*w for v,w in zip(s[1],side(s[1])))))>0]
                if mine:
                    worst = drive_holds(q,kg,middle,pads,[o for o in stock if o is not q],mine)
                    assert worst is not None, ("moves under the driver",pn)
                    left = [s for s in left if s not in mine]
                    driven += len(mine)
            assert not left, ("screw no part answers for",tag,left)
        built += [q for _,_,q in fresh]
    # While a rod is swapped for its screw, the wound-up plate alone pinches the tube.
    tube, = [p for p in palm.SUB.pieces if p.pn=="AR-637"]
    assert 2*RUB*SQUEEZE>5*9.81*kit.weight(tube,1500)/4, "spacer tube drops"
    assert (driven,clicked)==(60,25), (driven,clicked)
    print("Every palm page: 50 N at any corner and the driver on",driven,"screws move no part,",
          clicked,"parts only leave the way they click in. Largest push on a pad in N:",
          ", ".join("%s %d"%(pn[3:],push) for pn,_,_,_,_,push,_ in said))


def one_way():
    """A bracket, rail or liner turned any wrong way meets metal on the cart, so its
    clamp or catch can't shut. Nothing else on the support would have stopped it."""
    turned = 0
    for pn in ("AR-640",*PEGS):
        q, = [q for p in palm.SUB.pieces if p.pn==pn for q in seated(p.placed)]
        if pn=="AR-640":
            stop = [out(mast_point([a+(b-a)*k for a,b,k in zip(*SLANT,(u,v,w))]))
                    for u in (.6,.8,1) for v in (0,.5,1) for w in (0,1)]
        else:
            at,way,n,r = PEGS[pn]
            stop = [out(add(mast_point(at),tuple(way[k]*n*d+r*(c*side(way)[k]+s*kit._cross(way,side(way))[k])
                                             for k in range(3))))
                    for d in (.45,.9,1) for a in range(0,360,30)
                    for c,s in ((math.cos(math.radians(a)),math.sin(math.radians(a))),)]
        assert all(q.depth(p)<-.0003 for p in stop), ("stop in the part's way",pn)
        mid = [(a+b)/2 for a,b in zip(q.lo,q.hi)]
        rest = [s for s in palm_fixture(q,0) if not any(s.depth(p)>-1e-6 for p in stop)]
        assert len(rest)<len(palm_fixture(q,0))
        for axis in (X,Y,Z):
            wrong = q.moved(kit.turned(mid,axis,180))
            assert max(wrong.depth(p) for p in stop)>.001, ("goes in the wrong way",pn,axis)
            assert not any(kit.meet(s,wrong)>.0015 for s in rest), ("stopped by something else",pn,axis)
            turned += 1
    print("Bracket, liner and both rails:",turned,"wrong ways refused by one peg or catch each, none without it.")


def side(d):
    return X if abs(d[0])<.5 else Y


MATS = ((1.40,3.70),)                   # one kneeling mat beside the bench, for both hands
MAT = .50,.60,.015                      # each mat: across, along f, thick
BODY = .26                              # the player, round
TURN = 2.50                             # f where the walk to the mast starts
HEAD = 1.75                             # top of a standing player
OPEN = 3.20,2.90                        # clear floor where the A4 straight ends
LYING = .42,1.75,.30                    # the settled cart's lying bar: |x|, reach behind its middle, height
CROUCH = .93


def heel_heads():
    screws, = [p for p in palm.SUB.pieces if p.pn=="C-12050@heel"]
    heads = [add(mast.UP,mast.put(mast.LEVEL,h)) for h in screws.drive[0]]
    return [add(h,(0,0,-.242)) for h in heads]      # the grip ring on each driver post


def seen(stand,target,stock,height):
    try:
        view(stand,target,stock,height)
    except AssertionError:
        return False
    return True


def crouch(near=()):
    """The heel post's four screws point down, out of sight. Each stands on its own
    driver post, and the player turns the ring on the post. From the lit mat all
    four rings are in view and in reach once crouched, never all while standing."""
    stock = [q for p in palm.SUB.pieces if p.page in ("wrist","heel") and not hasattr(p,"drive")
             for q in lower(p.placed)]
    stock += [s for q in stock if q.key=="AR-622" for s in palm_fixture(q,0)]+list(near)
    for mat in MATS:
        for head in heel_heads():
            assert seen(mat,head,stock,CROUCH), ("heel screw hidden",mat,head)
        assert not all(seen(mat,head,stock,1.63) for head in heel_heads())
    print("Heel screws: all four driver rings seen from the mat crouched, not standing.")


def apart(a, b):
    """Gap in plan between two convex outlines; below nothing where they overlap."""
    def edges(p):
        return list(zip(p,p[1:]+p[:1]))
    for (x0,y0),(x1,y1) in edges(a)+edges(b):
        n = y0-y1,x1-x0
        u,v = [[n[0]*x+n[1]*y for x,y in p] for p in (a,b)]
        if max(u)<=min(v) or max(v)<=min(u):
            break
    else:
        return -1.
    def off(p,q0,q1):
        d = q1[0]-q0[0],q1[1]-q0[1]
        t = max(0,min(1,((p[0]-q0[0])*d[0]+(p[1]-q0[1])*d[1])/(d[0]**2+d[1]**2)))
        return math.dist(p,(q0[0]+t*d[0],q0[1]+t*d[1]))
    return min(off(p,*e) for one,other in ((a,b),(b,a)) for p in one for e in edges(other))


def outline(x0,x1,f0,f1,at=(0,0),heading=0):
    """A rectangle in plan, turned by heading degrees from +f toward +x, then moved to at."""
    s,c = math.sin(math.radians(heading)),math.cos(math.radians(heading))
    return [(at[0]+u*c+v*s,at[1]-u*s+v*c) for u,v in ((x0,f0),(x1,f0),(x1,f1),(x0,f1))]


def spot(x,f):
    return outline(x-1e-5,x+1e-5,f-1e-5,f+1e-5)


def walls():
    """The hall's solids round the mast, in mast metres, with their tops, with the
    mast and benches moved west as in hand_way.py."""
    import mast_place as place
    east,front = place.EAST[0]-MOVED,place.EAST[1]
    out = []
    for k,u in place.units(*place.layout(),(east,front)).items():
        if k not in ("arm_cart","crane_columns","mast_glove_1","mast_glove_2"):
            moved = ASKED if k in ("bench_3","bench_4") else 0
            out += [block("hall "+k,east-b+moved,east-a+moved,c-front,d-front,0,max(u.top,.01)) for a,b,c,d in u.rects
                    if b>11.5 and c<9]
    # The crane column beside the waiting bench: a wide foot 0.24 high, then the column.
    # Workbench 4's guard and the mast's button post.
    for name,a,b,c,d,top in (("crane column",24.9,25.7,.6,1.4,.24),("crane column",25.1,25.5,.8,1.2,12),
                             ("guard",22.29,22.405,1.35,2.15,.80),("button post",21.92,22.31,-6.10,-5.58,1.4)):
        out.append(block("hall "+name,east-b,east-a,c-front,d-front,0,top))
    for x in (-1.7075,1.7075):              # the two glove stands
        out.append(block("hall glove stand",x-.0925,x+.0925,4.13,4.37,0,1.8))
    return out+[block("hall wall",east-place.WALL-1,east-place.WALL,-6,12,0,12)]


def mats(arm,deck):
    """The mat lies on clear floor beside the standing bench, can be knelt on and
    walked to, and is thin enough for the bench to pass 60 mm over it."""
    def flat(solids,hand=1):
        return [outline(*sorted((hand*q.lo[0],hand*q.hi[0])),q.lo[1],q.hi[1]) for q in solids]
    solid = flat(walls())+[r for hand in (-1,1) for r in flat(
        [q for q in deck+arm if q.lo[2]<HEAD],hand)]
    (x,f),(w,d,thick) = MATS[0],MAT
    lying = min(apart(outline(x-w/2,x+w/2,f-d/2,f+d/2),r) for r in solid)
    kneeling = min(apart(spot(x,f),r) for r in solid)-BODY
    # All outlines here are axis aligned. Keep spot()'s 10 micron half-width.
    def gap(x,f,r):
        return math.hypot(max(0,r[0][0]-x-1e-5,x-r[2][0]-1e-5),
                          max(0,r[0][1]-f-1e-5,f-r[2][1]-1e-5))
    walk = [tuple(u+(v-u)*i/100 for u,v in zip(OPEN,MATS[0])) for i in range(101)]
    walking = min(gap(x,f,r) for x,f in walk for r in solid)-BODY
    assert min(lying,kneeling,walking)>0 and thick<.06, ("mat",lying,kneeling,walking)
    print("One kneeling mat at x %.2f f %.2f. To spare in mm: lying %d, kneeling %d, walking to it %d."%(
        x,f,lying*1000,kneeling*1000,walking*1000))


MOVED,ASKED = .41,.91                   # the mast, and workbenches 3 and 4, stand this much further west than mast_place.py has them


def rolling(leaving):
    """The post rides upright. Include the ends projecting beyond the arm boxes."""
    x = HAND*(frame.PARKED if leaving else frame.POST)
    base = docked() if leaving else bench()+waiting(frame.GATE)
    return base+bridge_back()+lifting.side_stems()+frame.finger_post(x)+frame.parked_feed(x)


def ride(arm,hand,fingers):
    """The bench of the hand on the mast, with every arm, stem, post and cord as it
    waits: straight in under the wrist ready for the palm, straight out past the open
    hand, 25 mm of room each side."""
    arm = [q for q in arm if q.hi[1]>1.5]
    ready, left = rolling(False), rolling(True)
    for rig in (ready,left):
        assert any(q.key=="cord" for q in rig)
        for side in (-1,1):
            assert any(q.key=="arm stem" and side*q.lo[0]>.90 for q in rig)
    hall = walls()
    for rig,stock,note in ((ready,arm+hall,"way in"),(left,arm+hand+fingers+hall,"way out")):
        for out_ in steps(0,frame.AWAY,92):
            for x in (-.025,0,.025):
                clear(rig,stock,note,(x,out_,0))
    gap = 3.00+frame.AWAY-max(q.hi[1] for q in hand+fingers)
    assert gap>.10,gap
    # Unmoved, workbench 4 stands in the way: this is what the move is for.
    stay = [shift([q],(MOVED-ASKED,0,0))[0] for q in hall if "bench" in q.key]
    assert any(kit.meet(p,q) for p in shift(left,(0,frame.AWAY,0)) for q in stay)
    print("Bench straight in and out, 25 mm clear each side. Out, it stands %.2f m past the open fingers."%gap)


def stages(first,last,arm,cart,done):
    """The actual page order: all loose pieces, screw drivers, and every holder
    from where it waits to the part and back, past all the others."""
    pilots,busy = [],[]
    within = lambda s:(s.lo[0] if HAND>0 else -s.hi[0])>-.366
    order = [p.id for p in palm.SUB.pages]
    turn = {k:order.index(k)+1 for k in ("thumb","rails","feet","footbolts","posts","back")}
    n = tools = trips = 0
    block_distances = []
    cart = slotted(cart)
    for i in range(first,last+1):
        page = palm.SUB.pages[i-1]
        post = frame.GATE if i<=turn["footbolts"] else frame.ASIDE
        def rig(but=()):
            return cart+waiting(post,busy+list(but))+[s for k in busy if k not in but for s in at_place(k,(0,0,0,0))]
        if i==turn["posts"]:
            pilots = guides()
            along(pilots,arm+done+rig(),[out((.25,0,0)),O],"spacer guides")
        if page.where=="bench":                 # the filled socket bar: comes with the next page, held by its clamp
            filled = [q for p in palm.SUB.on(page) for q in seated(p.placed)]
            continue
        if page.id=="bus":
            bar, = [q for q in filled if q.key=="AR-629"]
            way = [out(kit._mv(mast.LEVEL[0],d)) for d in bar.piece.way]+[O]
            mine = [k for k in holders() if k[0]=="AR-629"]
            for k in mine:
                travel(k,holders()[k][0],arm+done+pilots+rig([k]),"holder comes")
            along(filled,arm+pilots+rig(mine)+done,way,"filled socket bar")
            for k in mine:                      # and drives it home; it bears on the bar, so only what is in the bar is left out
                for d in kit._steps(way):
                    clear(at_place(k,(*out(d),0)),arm+pilots+rig(mine)+done,"carried in AR-629")
            done += filled
            clear(palm_fixture(bar,0),arm+[q for q in done if q is not bar]+pilots+cart,"holds AR-629")
            trips += len(mine)
            busy += mine
            n += len(filled)
        for p in palm.SUB.on(page):
            for j,q in enumerate(seated(p.placed)):
                if page.id=="back" and hasattr(p,"drive"):
                    _,y,z = mast.put(mast.LEVEL,p.drive[0][j])
                    pin, = [u for u in pilots if abs(y-u.lo[1]-.0055)<.001 and abs(z+mast.B-u.lo[2]-.0055)<.001]
                    pilots.remove(pin)
                    along([pin],arm+done+rig(),[O,out((.60,0,0))],"recover guide")
                way = [out(kit._mv(mast.LEVEL[0],d)) for d in p.way]+[O]
                mine = [k for k in holders() if k[:2]==(p.pn,j)]
                first_ = [k for k in mine if (p.pn,k[2]) in CARRIES or p.pn=="AR-640"]
                after = [k for k in mine if k not in first_]
                for k in first_:                # comes to where it takes the part, and glows
                    travel(k,holders()[k][0],arm+done+pilots+rig([k]),"holder comes")
                stock = arm+pilots+rig(first_)
                if p.pn=="AR-640":
                    still = [s for s in palm_fixture(q,j) if within(s)]
                    along([q],still,[out((-.18,0,0)),O],"bracket into its tray")
                    stock += [s for s in at_place(first_[0],(0,0,0,1)) if within(s) or s.hi[2]<H+.201]
                along([q],stock,way,"palm "+p.pn)
                for k in first_:                # and drives it home
                    if p.pn=="AR-640":
                        continue
                    o = 1 if p.pn in ("AR-624","AR-628") else 0
                    for d in kit._steps(way):
                        clear(at_place(k,(*out(d),o)),stock+done,"carried in "+p.pn)
                done.append(q)
                for k in after:                 # the clamp closes by itself
                    travel(k,holders()[k][0]+[(0,0,0,0)],arm+done+pilots+rig(mine)+[s for u in first_ for s in at_place(u,(0,0,0,0))],"clamp closes")
                trips += len(mine)
                busy += mine
                if mine:
                    clear(palm_fixture(q,j),arm+done+pilots+cart,"holds "+p.pn)
                if hasattr(p,"drive"):
                    heads,d,r,_ = p.drive
                    op = finger.neg(out(kit._mv(mast.LEVEL[0],d)))
                    top = out(add(mast.UP,mast.put(mast.LEVEL,heads[j])))
                    tool = shaft("driver",top,op,.30,.95*r)
                    clear([tool],rig()+pilots+arm,"palm drive "+p.pn)
                    if page.id=="footbolts":
                        target = add(top,tuple(.012*v for v in op))
                        stand = HAND*1.30,4.60
                        stock = rig()+arm+done[:-1]+lifting.side_stems()
                        view(stand,target,stock)
                        block_distances.append(math.dist((*stand,1.40),target))
                    tools += 1
                n += 1
                if p.pn=="C-12050@frontin" and j==1:
                    let_go(busy,arm+done+cart,post)
                    busy.clear()
        if i not in (turn["thumb"],turn["rails"],turn["feet"]) and busy:
            let_go(busy,arm+done+cart,post)
            busy.clear()
        if page.id=="footbolts":                # the player pushes the front post aside
            for x in steps(frame.GATE,frame.ASIDE,20):
                clear(waiting(x,[k for k in holders() if k[2]!=1]),arm+done+cart,"front post slides aside")
    print(first,last,":",n,"palm placements,",tools,"tool lanes and",trips,"holders out and back.")
    if first<=turn["footbolts"]<=last:
        assert len(block_distances)==16
        print("Block screws seen standing at x %.2f f 4.60, farthest %.2f from shoulder."%
              (HAND*1.30,max(block_distances)))
    assert not pilots and (n,tools)==((78,50) if first==1 else (21,10))


@lru_cache(None)
def digit(row):
    return finger.sub(abs(row)>.30,row)


def knuckle(row,angles):
    sub = digit(row)
    pose = finger.pose(sub.at_,angles)
    # The straight cable blank crosses the bend. Only its fixed root stays axial.
    root = shaft("AR-557 root",(.084,HINGE-.200,H+row+.045),Y,.2,.006)
    return [root]+lower([q.moved(pose[finger.segment(q.key)]) for p in sub.pieces
                         if p.page!="palm" and p.pn!="AR-557" for q in p.placed])


def carrier(row, back=0, **how):
    """The bar with its four sleeves, on the working hand's side of the bench."""
    how.setdefault("long_",abs(row)<.30)
    return fp.bar(-HAND*fp.WORK,H+row,back,0 if HAND>0 else 180,**how)


EDGE = .003                     # most an edge is bevelled on a finished part
SLEEVE = dict(tip=dict(zip(("AR-563","AR-564"),fp.TIP)), slit=dict(zip(("AR-563","AR-564"),fp.LONG)), recess=fp.HOLE)      # rubber on sprung jaws on a cone, Ø18 drawn back
BITE = 4000.                    # most force on one side of a sleeve or a pilot's jaw, N


def round_grip(axis_point, axis, radius, depths):
    """Eight pushes on the wall of a round hole: four sides at two depths."""
    u = Z if abs(axis[2])<.5 else X
    v = kit._cross(axis,u)
    return [(tuple(axis_point[k]+d*axis[k]+radius*r*w[k] for k in range(3)),tuple(r*c for c in w))
            for d in depths for w in (u,v) for r in (-1,1)]


def full_bore(q, point, axis, radius, far):
    """How far along its axis a hole has metal all the way round."""
    u = Z if abs(axis[2])<.5 else X
    v = kit._cross(axis,u)
    n = 0
    while n*.001<far:
        here = [point[k]+n*.001*axis[k] for k in range(3)]
        for b in range(0,360,15):
            c,s = math.cos(math.radians(b)),math.sin(math.radians(b))
            inner,wall = [tuple(here[k]+r*(c*u[k]+s*v[k]) for k in range(3))
                          for r in (radius-.0003,radius+.004)]
            if q.depth(inner)>0 or not q.depth(wall)>0:
                return n*.001
        n += 1
    return far


def sleeves_hold(load,jaws,mass,middle):
    """The four sleeves carry the finger by the covers' own screw recesses: its weight
    and a tenth of it sideways, then 50 N on every corner, every way."""
    pads = []
    for jaw in [j for j in jaws if j.key=="stem"]:
        x,z = (jaw.lo[0]+jaw.hi[0])/2,(jaw.lo[2]+jaw.hi[2])/2
        plate, = [q for q in load if q.key in SLEEVE["tip"] and q.lo[0]<x<q.hi[0]]
        y,slit = SLEEVE["tip"][plate.key],SLEEVE["slit"][plate.key]
        deep = full_bore(plate,(x,y,z),Y,SLEEVE["recess"],.12)
        assert deep-EDGE>=slit, ("sleeve opens outside its recess",plate.key,deep)
        heads = [q.hi[1] for q in load if q.key.startswith("H-10040")
                 and q.lo[0]<x<q.hi[0] and q.lo[2]<z<q.hi[2]]
        assert y-max(heads)>.003, ("sleeve on a screw head",plate.key)
        assert abs(jaw.hi[1]-plate.hi[1])<.001, ("shoulder off the cover",plate.key,jaw.hi[1],plate.hi[1])
        pads += round_grip((x,y,z),Y,SLEEVE["recess"],(.010,slit-.005))
    push = carries(middle,mass,pads,BITE)
    assert push, "finger slips or tips"
    lo = [min(q.lo[i] for q in load) for i in range(3)]
    hi = [max(q.hi[i] for q in load) for i in range(3)]
    for corner in itertools.product(*zip(lo,hi)):
        for way in (X,Y,Z):
            for s in (-LIGHT,LIGHT):
                found = balanced(middle,mass,[(*p,RUB) for p in pads],tuple(s*v for v in way),corner)
                assert found and max(found)<BITE, ("finger moves at a corner",corner,way,s)
                push = max(push,*found)
    return push


REACHED = {}                    # control -> the longest arm it took: (from the shoulder, from the eye, stand)


def at_hand(stock,dy,dz,opening=0,use=("up cord","down cord","push handle","trigger"),stands=("beside",)):
    """From each named stand the player sees every control in use and gets a hand on it: no farther from the
    shoulder than the finger post's grip, no farther from the eye than language.md holds a control."""
    b,top,tip,under = HANGS
    spots = lifting.controls((b+dy,top,tip+dy,under),dz,opening)
    for name in stands:
        x,f,floor = lifting.STANDS[name]
        for key in use:
            at,thick = spots[key]
            eye = x,f,floor+1.63
            far = math.dist(eye,at)
            arm = math.dist((x,f,floor+lifting.SHOULDER),at)
            assert arm<=lifting.ARM and far<=lifting.FROM_EYE, ("out of reach",key,name,round(arm,3),round(far,3))
            side = math.dist(eye[:2],at[:2])        # the near face of the grip
            view((x,f),(at[0]+(eye[0]-at[0])/side*(thick+.002),at[1]+(eye[1]-at[1])/side*(thick+.002),at[2]),stock,eye[2])
            REACHED[key] = max(REACHED.get(key,(0,)),(arm,far,name))


def screw_seen(target,stock):
    """Where beside or behind the bench, never on the hall's side, the player sees a screw's or the plug's place."""
    for spot in [(x,f/20) for x in (1.24,1.12) for f in range(56,96)]+[(x/10,5.58) for x in range(-4,7)]:
        on_mat = spot[0]>1.11 and 3.40<spot[1]<4.00
        if all(seen(spot,target,stock,floor+1.63) for floor in ((0,.015) if on_mat else (0,))):
            return spot
    return None


def pilots_hold(flange,load,mass,middle):
    """The head holds the thumb by two pilots on its outer side and both shoes."""
    holes = [pin_at(i) for i in PINNED]
    for x,y in holes:
        low,high = lifting.BITES
        assert full_bore(flange,(x,y,TOP+.0005),Z,lifting.JAW,.0285)>=high-.001
    ends = [[f(q.lo[i] if f is min else q.hi[i] for q in load) for f in (min,max)] for i in range(3)]
    return lifting.holds(HANGS,HAND,mass,middle,list(itertools.product(*ends)),balance,BITE)


def pushes(foot,grip,stock,last):
    """Where the player stands to push, nearest to where he stood: grip and foot both in plain sight and within reach."""
    for x,f in sorted(((x/100,4.70+.05*i) for x in (130,132,140) for i in range(21)),key=lambda p:math.dist(p,last)):
        try:
            view((HAND*x,f),foot,stock)
            view((HAND*x,f),grip,stock)
            return x,f
        except AssertionError:
            pass
    raise AssertionError(("can't see the foot from the grip",foot,grip))


def grips(arm,deck,seated=()):
    """Every handle of the finger post in plain sight and within 2.35 of the eye, from where its step is done."""
    at,row,found = -HAND*fp.WORK,ORDER[0],{}
    base = list(arm)+list(deck)+waiting(frame.ASIDE)+list(seated)
    def middle(ps,key,top=False):
        p = max((p for p in ps if p.key==key),key=lambda p:p.lo[2])
        return tuple((a+b)/2 for a,b in zip(p.lo,p.hi))
    def try_(name,point,stock,places):
        for x,f in places:
            try:
                view((x,f),point,stock)
                found[name] = (x,f),math.dist((x,f,1.63),point)
                return
            except AssertionError as e:
                why = e
        raise AssertionError((name,point,why))
    behind = [(at+.1*i*k,5.65+.05*j) for i in range(8) for k in (1,-1) for j in range(5)]
    beside = [(HAND*x/100,f/100) for x in (130,132,140) for f in range(470,575,5)]
    for name,x in (("post lever at work",at),("post lever parked",HAND*fp.PARK)):
        stock = base+fp.post(x)+fp.parked(x)
        near = [(x+.1*i*k,5.65+.05*j) for i in range(8) for k in (1,-1) for j in range(5)]
        try_(name,middle(stock,"post grip"),stock,near)
    stock = base+fp.post(at)+fp.parked(at)
    try_("hub knob, bar upright",(at+.105,4.2+fp.RIDE,.95),stock,behind+beside)     # it turns with the bar
    try_("grip, bar upright",middle(stock,"grip"),stock,behind+beside)
    for row in ORDER:
        h = H+row
        stock = base+fp.post(at)+frame.feed(h,fp.RIDE,at)+carrier(row,fp.RIDE)
        try_("carriage grip %.3f"%h,middle(stock,"carriage grip"),stock,behind)
        for name,back in (("grip, ride place",fp.RIDE),("grip, hanging place",fp.HANG)):
            stock = base+fp.post(at)+frame.feed(h,back,at)+carrier(row,back)
            try_(name+" %.3f"%h,middle(stock,"grip"),stock,beside)
        stock = base+fp.post(at)+frame.feed(h,0,at)+carrier(row)+for_hand(knuckle(row,(90,0,0)))
        try_("release knob %.3f"%h,middle(stock,"knob"),stock,beside)
    for name,(p,far) in found.items():
        print("  %-28s from x %5.2f f %.2f, %.2f from the eye"%(name,*p,far))


def digit_fit(row,arm,deck,seated):
    """One finger from the player's hands into the palm, and the empty bar back out."""
    at = -HAND*fp.WORK
    deck = deck+waiting(frame.ASIDE)
    load = for_hand(knuckle(row,(90,0,0)))
    mass,middle = centre(load,FIRST-HINGE)
    assert abs(FIRST-HINGE-fp.HANG)<.001
    jaws = carrier(row)
    print("Sleeves, 50 N at every corner: largest side push %.0f N."%sleeves_hold(load,jaws,mass,middle))
    clear(jaws,load,"sleeves inside covers")
    h = H+row
    other = arm+seated+deck+frame.finger_post(at)
    legs = deck+arm+seated
    # Empty: slid to its place, bar turned level, up or down to the row, drawn back.
    for z in steps(.95,h,24):
        clear(shift(carrier(row,fp.RIDE),(0,0,z-h)),other,"empty bar rides")
        clear(frame.feed(z,fp.RIDE,at),legs,"empty feed rides")
    for back in steps(fp.RIDE,fp.HANG,12):
        clear(carrier(row,back)+frame.feed(h,back,at),legs,"bar drawn back")
    # Hung: in from the side the fingertip points to, then ENTRY straight onto the sleeves.
    ahead = fp.HANG-fp.ENTRY
    held = carrier(row,fp.HANG)
    along(load,other+frame.feed(h,fp.HANG,at)+held,[out((-1.0,ahead,0)),(0,ahead,0)],"finger brought in")
    # The horn moves the fork over on this last stretch: finger_post.horn() shows it for both lengths.
    along(load,other+frame.feed(h,fp.HANG,at)+held,[(0,ahead,0),(0,fp.HANG,0)],"finger hung")
    # Pushed in.
    for back in steps(fp.HANG,0,60):
        clear(carrier(row,back)+frame.feed(h,back,at),legs,"feed")
        clear(load,other+frame.feed(h,back,at),"finger pushed in",(0,back,0))
    grip, = [p for p in jaws if p.key=="grip"]
    hold = [(a+b)/2 for a,b in zip(grip.lo,grip.hi)]
    stood = []
    for dy in steps(FIRST-HINGE,0,24):
        foot = out((.25,HINGE-.09+dy,h))
        stock = other+carrier(row,dy)+frame.feed(h,dy,at)+shift(load,(0,dy,0))
        watch(HAND*1.11,foot,stock)             # the bench's own sight check, for every place of the feed
        stood.append(pushes(foot,(hold[0],hold[1]+dy,h),stock,stood[-1] if stood else (1.30,4.85)))
    print("Foot and grip in one view at all %d places: from x %.2f to %.2f, f %.2f to %.2f, longest step %.2f, farthest grip %.2f from the eye."
          %(len(stood),min(p[0] for p in stood),max(p[0] for p in stood),min(p[1] for p in stood),max(p[1] for p in stood),
            max(math.dist(p,q) for p,q in zip(stood,stood[1:])),
            max(math.dist((HAND*x,f,1.63),(hold[0],hold[1]+dy,h)) for (x,f),dy in zip(stood,steps(FIRST-HINGE,0,24)))))
    still = other+load+jaws+frame.feed(h,0,at)
    for p in digit(row).pieces:
        if p.page!="palm": continue
        for q in for_hand(lower(p.placed)):
            way = [out(kit._mv(mast.LEVEL[0],d)) for d in p.way]
            if p.pn=="AR-566":
                way = [out(v) for v in ([(.44,-.08,-.055),(0,-.08,-.055)] if row>.30 else [(.44,-.08,0)])]+way
            else:
                x,z = [(q.lo[i]+q.hi[i])/2 for i in (0,2)]
                tool = shaft("M12 socket",(x,F+6.525,z),Y,.30,.013)
                clear([tool],still,"finger socket")
            along([q],still,way+[O],"finger fitting")
            seated.append(q)
    # Released: handle either way, jaws back on their stems, bar drawn out empty.
    for swing in (-fp.SWING,0,fp.SWING):
        clear(carrier(row,shut=fp.PULL,swing=swing),arm+seated+deck+load,"release handle")
    bare = arm+seated+deck+load
    for back in steps(0,fp.RIDE,40):
        clear(carrier(row,back,shut=fp.PULL)+frame.feed(h,back,at),bare,"bar drawn back empty")
    # Then down or up to the parking height, turned upright past the seated fingers, and slid across.
    for z in steps(h,.95,24):
        clear(shift(carrier(row,fp.RIDE),(0,0,z-h))+frame.feed(z,fp.RIDE,at),bare,"empty bar to parking")
    for turn in steps(0,90,30):
        clear(fp.bar(at,.95,fp.RIDE,turn if HAND>0 else 180-turn),bare,"bar turns upright")
    for x in steps(at,HAND*fp.PARK,60):
        clear(fp.post(x,True)+fp.parked(x),bare,"finger post slides")
    print("Finger",row,"hung, pushed in, plug and four drivers, released; bar out, turned and parked.")


def pin_at(i):
    """A flange hole of the hand on the mast."""
    return HAND*PINS[i][0],PINS[i][1]


def pick(dz=0,opening=0,jaws=None,dy=0):
    """The bridge and its lifting head, dz over the seated thumb and dy back from the palm."""
    b,top,tip,under = HANGS
    return frame.bridge(b+dy)+lifting.head((b+dy,top,tip+dy,under),dz,opening,jaws)


def bridge_back():
    """The empty bridge at its rear stop, head at the top, handle pushed back: as the hand is left."""
    return pick(lifting.TOP_STOP,0,dy=THUMB_BENCH-HOME)


def thumb_sits(payload,stock):
    """Hanging it on: over the push bar and the ready shoes, base down, forwards, tip on the shoes,
    base up until both pilots click. In sight all the way, within reach at the end."""
    dy,low = THUMB_BENCH-HOME,BENCH-TOP
    waits = pick(low,0,0.,dy)
    q = HOME,TOP+.0295
    def tilted(back,up,dip):
        """Turned about the middle of the flange's top: its base dip degrees down."""
        c,n = math.cos(math.radians(dip)),math.sin(math.radians(dip))
        turn = (1,0,0),(0,c,-n),(0,n,c)
        off = kit._mv(turn,(0,*q))
        return [p.moved((turn,(0,q[0]-off[1]+dy+back,q[1]-off[2]+low+up))) for p in payload]
    stops = lifting.WAY_IN
    n = 0
    for dip in steps(4,0,8):                # the last bit: the tip lies on the shoes' front edge and the base comes up
        c,s = math.cos(math.radians(dip)),math.sin(math.radians(dip))
        away,high = TIP_Y-lifting.SHOE[0]/2-q[0],TIP_Z-q[1]
        clear(tilted(0,high-(s*away+c*high),dip),stock+waits,("lift the base",dip))
        n += 1
    for a,b in zip(stops,stops[1:]):
        for k in range(9):
            clear(tilted(*[u+(v-u)*k/8 for u,v in zip(a,b)]),stock+waits,("hang the thumb on",a,b,k))
            n += 1
    hung = shift(payload,(0,dy,low))+stock+waits
    def seen(target):
        for x in (0,-.12,.12,-.24,.24,-.36,.36,-.48,-.60):
            try:
                view((x,5.66),target,hung)
                return x
            except AssertionError as e:
                why = e
        raise why
    pin = pin_at(PINNED[1])                 # the back edge of the flange under the rear pilot, then the tip on a shoe
    spots = [seen((pin[0],pin[1]+dy+.0255,BENCH+.015)),seen((HAND*.043,THUMB_BENCH+TIP_Y-HOME+.0285,TIP_Z+low-.004))]
    print("Seen from x",spots,"behind the push bar.")
    print("Thumb hung on: %d places on the way in."%n)


def thumb_fit(deck,arm,curled):
    REACHED.clear()
    held = waiting(frame.ASIDE)
    names = {q.key for q in frame.side_frames()}
    gantry = [q for q in deck if q.key in names]+held
    # Parked at .62 the finger post stands in the way of the right hand's fingers as they open, so
    # it waits on the far side from them. The head and the thumb pass it on either side.
    post = [frame.finger_post(s*frame.PARKED)+frame.parked_feed(s*frame.PARKED) for s in (HAND,-HAND)]
    gantry += post[0]+lifting.side_stems()  # and what stands out behind the waiting side arms
    base = [q for q in deck if q.key not in names]+arm
    clear(gantry,slotted(base)+curled,"thumb portal")
    payload = seated([q for p in thumb.SUB.pieces if p.page!="palm" for q in p.placed])
    dy,low,top = THUMB_BENCH-HOME,BENCH-TOP,lifting.TOP_STOP
    flange, = [p for p in payload if p.key=='AR-592']
    for i in range(4):
        witness(flange,(*pin_at(i),TOP+.014),Z,.0066)
    clear(pick(),payload,"rods and shoes on the thumb")
    for at in steps(HAND*frame.POST,HAND*frame.PARKED,24):
        clear(frame.finger_post(at)+frame.parked_feed(at),[q for q in base if q.key!="far plate"]+held+curled+pick(top,dy=dy),"finger post slides over")
    cheek, = [q for q in payload if q.key=="AR-595"]
    for v in (*range(-123,-11,3),*range(12,46,3)):          # both shoes, the full width they take
        for w in (-.018,0,.018):
            assert cheek.depth((HAND*v/1000,TIP_Y+w,TIP_Z+.001))>0, "tip shoe off the knuckle"
    mass,middle = centre(payload,dy)
    assert middle[1]+FIRST-HOME>4.85  # the finger bench would overhang
    print("Pilots and shoes: largest push %.0f N"%pilots_hold(flange,payload,mass,middle))
    lifting.strong(HANGS,HAND,mass,middle)
    for dz in steps(top,low,40):            # the empty head comes down behind the fingers
        clear(pick(dz,dy=dy),base+curled+gantry+post[1],"head down")
    thumb_sits(payload,base+curled+gantry)
    edge = flange.hi[0]-.001
    for dz in steps(low,LIFT,60):
        clear(payload,base+curled+gantry+post[1],"thumb up",(0,dy,dz))
        clear(pick(dz,dy=dy),base+curled+gantry+post[1],"head up")
        if dz in (low,LIFT):                # the cords and the push handle
            at_hand(base+curled+gantry+shift(payload,(0,dy,dz))+pick(dz,dy=dy),dy,dz)
    tall = shift(payload,(0,dy,LIFT))+pick(LIFT,dy=dy)
    fingers = unwind(tall+base+gantry)
    clear(gantry,fingers,"straight fingers")
    old = block("old tower",-.70,-.62,4.73,4.81,.365,2.63)
    assert any(kit.meet(old,q) for a in range(0,91,5)
               for q in lower([p for _,p in finger.body(digit(.14),(a,0,0))]))
    margin = min(min(q.lo[2] for q in payload)+LIFT,min(q.lo[2] for q in lifting.moving(HANGS,LIFT)))-max(q.hi[2] for q in fingers)
    assert margin>.04
    print("Straight thumb over open fingers, low lead margin %.1f mm"%(margin*1000))
    along(payload,base+fingers+gantry+post[1],[(0,dy,LIFT),(0,0,LIFT)],"travel thumb")
    for f in steps(dy,0,40):
        clear(pick(LIFT,dy=f),base+fingers+gantry+post[1],"travel head")
    for f in steps(0,dy,10):
        watch(1.24,(edge,HOME+.105+f,TOP+.015+LIFT),base+gantry+fingers+shift(payload,(0,f,LIFT))+pick(LIFT,dy=f))
    for dz in steps(LIFT,0,35):
        clear(payload,base+fingers+gantry+post[1],"seat thumb",(0,0,dz))
        clear(pick(dz),base+fingers+gantry+post[1],"lower head")
        watch(1.24,(edge,HOME+.105,TOP+.015+dz),base+gantry+fingers+shift(payload,(0,0,dz))+pick(dz))
    port = arm+fingers+payload+deck+gantry
    tap = [q for p in thumb.SUB.pieces if p.page=="palm" for q in seated(p.placed)]
    plug, *screws = tap
    def fit(q,stock,at=None):
        if at is not None:
            tool = shaft("thumb driver",(*pin_at(at),H+.522),Z,.40,.013+(.005 if at in FREE else 0))
            clear([tool],stock,"thumb screw")
        along([q],stock,[out(kit._mv(mast.LEVEL[0],d)) for d in q.piece.way],"thumb fit "+q.key)
        port.append(q)
    # Plug, two free screws, let go, head up, bridge back, the two screws the pilots left.
    spots = {}
    def sight(what,q,x,y,stock):
        spots[what] = screw_seen((x,y,q.hi[2]+.003),stock)
        assert spots[what], ("out of sight",what)
    x,y,z = [(plug.lo[i]+plug.hi[i])/2 for i in range(3)]
    for back in (.55,.40,.25,.10,0):        # the plug's way in through the palm's open back, then its seat
        spots["plug %d back"%(back*1000)] = screw_seen((x+HAND*back,y,z-.08),port+pick())
    assert spots["plug 550 back"] and spots["plug 400 back"]
    fit(plug,port+pick())
    for i in FREE:
        sight("screw %d"%i,screws[i],*pin_at(i),port+pick())
        fit(screws[i],port+pick(),i)
    mat = "on the mat","the mat's place"
    grips = "grip handle","squeeze lever"
    at_hand(base+fingers+gantry+shift(payload,(0,0,LIFT))+pick(LIFT),0,LIFT,stands=(*mat,"beside"))
    at_hand(port+pick(),0,0,stands=(*mat,"beside"))
    for turn in (0,.5,1):                   # both on the way round: the player stays where he is
        at_hand(port+pick(0,turn),0,0,turn,grips,("close",))
        at_hand(port+pick(top,turn,dy=dy),dy,top,turn,grips,("behind",))
    at_hand(port+pick(top,1),0,top,1,stands=(*mat,"beside"))
    at_hand(port+pick(top,1,dy=dy),dy,top,1)
    at_hand(port+pick(top,dy=dy),dy,top)
    for key,(arm,far,name) in REACHED.items():
        print("  %s: %.2f from the shoulder, %.2f from the eye at most, %s."%(key,arm,far,name))
    for share in steps(0,1,30):
        clear(pick(0,share),port,"let go of the thumb")
    for dz in steps(0,top,40):
        clear(pick(dz,1),port,"empty head up")
    for f in steps(0,dy,40):
        clear(pick(top,1,dy=f),port,"bridge back")
    for share in steps(1,0,10):
        clear(pick(top,share,dy=dy),port,"handle back")
    for i in PINNED:
        sight("screw %d"%i,screws[i],*pin_at(i),port+bridge_back())
        fit(screws[i],port+bridge_back(),i)
    print("  Seen from:",spots)
    print("Thumb hung on, up, over, 350 mm down, plug, two screws, let go, head back, two screws.")
    return payload+tap,fingers


def centre(ps,travel):
    # Take the mass of the cable blank even though only its fixed root is gauged.
    def kg(p):
        if p.key=="AR-557 root":
            return .203
        return kit.weight(p.piece,60000 if p.key=="AR-597" else 600)
    weights = [(kg(p),kit.centre(p,300)) for p in ps]
    mass = sum(w for w,c in weights)
    x,f,z = [sum(w*c[i] for w,c in weights)/mass for i in range(3)]
    assert -.94<x<.94 and 3.12<f<=f+travel<4.85, (x,f,travel)
    print("Moving stock %.1f kg, centre x %.3f f %.3f to %.3f"%(mass,x,f,f+travel))
    return mass,(x,f,z)


def crank(row,angle):
    """Socket beyond the drive hex, moving with the first cheek."""
    shaft_bit = shaft("crank",(.174,row,-6.60-finger.WS),X,.222,.012)
    return lower([shaft_bit.moved(finger.joint(0,digit(row).at_,angle))])


def unwind(other):
    straight = []
    for row in ORDER:
        for angle in steps(90,0,15):
            moving = for_hand(knuckle(row,(angle,0,0)))
            clear(moving,other,"opening row")
            clear(for_hand(crank(row,angle)),other+moving,"crank arc")
        assert min(q.lo[2] for q in moving)>H+row-.14
        assert max(q.hi[2] for q in moving)<H+row+.14
        straight += moving
    return straight


def empty_grip(frame):
    # Fixed palm wiring and fixtures, no close-out plates or powered bench drives.
    palm_only = [p for p in frame if p.piece.page not in ("posts","back","guard")]
    straight = lower([p for _,p in thumb.body(O)])
    for start,stop in ((O,(0,84,84)),((0,84,84),(66,84,84))):
        for a in steps(0,1,12):
            angles = [u+a*(v-u) for u,v in zip(start,stop)]
            fist = lower([p for y in ORDER for _,p in finger.body(digit(y),angles)])
            clear(fist,straight+palm_only,"glove closes")
    for start,stop in ((O,(0,0,70)),((0,0,70),(49,0,70)),((49,0,70),thumb.FIST)):
        for a in steps(0,1,12):
            angles = [u+a*(v-u) for u,v in zip(start,stop)]
            t = lower([p for _,p in thumb.body(angles)])
            clear(t,fist+palm_only,"thumb wrap")
    print("Glove trial and reverse, 65 samples.")


def strong(arm,before,curled,straight,thumb_on):
    """The real weights in every place the cart carries them, on the real sections."""
    parts,reach = {},{}
    for p in palm.SUB.pieces:
        for j,q in enumerate(lower(p.placed)):
            stems = [(mast_point(at),[i for i in range(3) if d[i]][0]) for s in holds(p.pn,j) for at,d in s[2]]
            if stems:
                parts[p.pn+("@%d"%j if j else "")] = kit.weight(p,1500),[
                    (w,frame.TUBE if p.pn=="AR-623" else stem_length(at,w)) for at,w in stems]
                out = [at[1] for at,w in stems if w==0]
                if out:
                    reach[p.pn] = max(out)
    frame.stems(parts,reach)
    block_, = [p for p in palm.SUB.pieces if p.pn=="AR-628"]
    frame.saddle([(kit.weight(block_,1500),kit.centre(q,1500)[1]) for q in lower(block_.placed)])
    fingers = []
    for row in (.14,.42):
        kg,(x,f,z) = centre(knuckle(row,(90,0,0)),FIRST-HINGE)
        for back in (FIRST-HINGE,0):
            fingers.append((kg,(x,f+back,z)))
    boss = [q for q in thumb_on if q.piece.page!="palm"]
    kg,(x,f,z) = centre(boss,THUMB_BENCH-HOME)
    dy = THUMB_BENCH-HOME
    moves = [(HOME+back,kg,(x,f+back,z+up)) for back,up in ((dy,BENCH-TOP),(dy,LIFT),(0,LIFT),(0,0))]
    hand = []
    for digits in (curled,straight):
        weights = [(kit.weight(q.piece,600) if q.key!="AR-557 root" else .203,kit.centre(q,300))
                   for q in before+digits+thumb_on]
        hand.append(frame.total(weights))
    print("Finished hand %.0f kg, centre at f %.2f curled and %.2f straight."%(hand[0][0],hand[0][1][1],hand[1][1][1]))
    frame.prove(fingers,moves,hand)


def run(hands=None):
    gauge_data()
    controls()
    palm_holds()
    one_way()
    same_bench()
    slots_fit()
    lower_arm = arm_at_mast()
    near = [q for q in lower_arm if q.hi[1]>2.85]
    deck = bench()+bridge_back()
    clear(deck+waiting(frame.GATE)+frame.finger_post(),lower_arm,"bench stands")
    crouch(near+slotted(deck)+waiting(frame.GATE))
    mats(lower_arm,deck+waiting(frame.GATE))
    for hand in ((1,-1) if hands is None else hands):
        before,mounted,curled,boss,fingers = build(hand,lower_arm,deck)
        if hand>0:                          # the same sums for the mirror image
            fp.prove([centre(knuckle(row,(90,0,0)),0) for row in (.14,.42)])
            strong(near,before,curled,fingers,boss)
            empty_grip(before+near+deck)
            egress(lower_arm+before+mounted+fingers+boss)


def build(hand,arm,deck):
    """One hand from the bare wrist to the last screw, and the bench in before it and out after it."""
    global HAND
    HAND = hand
    try:
        print("=== the %s hand"%("left" if hand>0 else "right"),flush=True)
        arm = for_hand(arm)
        near = [q for q in arm if q.hi[1]>2.85]
        at = lambda x:frame.finger_post(HAND*x)+frame.parked_feed(HAND*x)
        before,mounted,curled = [],[],[]
        stages(1,13,near,deck+at(frame.POST),before)
        grips(near+before,deck)
        for row in ORDER:
            digit_fit(row,near+before+curled,deck,mounted)
            curled += for_hand(knuckle(row,(90,0,0)))
        boss,fingers = thumb_fit(bench(),near+before+mounted,curled)
        stages(14,19,near+boss+mounted+fingers,deck+at(frame.PARKED),before)
        ride(arm,before+mounted+boss,fingers)
        return before,mounted,curled,boss,fingers
    finally:
        HAND = 1


if __name__=='__main__':
    run({"left":(1,),"right":(-1,)}.get(sys.argv[1]) if len(sys.argv)>1 else None)
