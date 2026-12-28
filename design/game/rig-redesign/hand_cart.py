#!/usr/bin/env python3
"""A9. Reuse the A8 cart as a hand bench. Run from the project root with -B."""
import csv
from functools import lru_cache
import math
from pathlib import Path

import mast_cart as mast
from mast_cart import block, clear, shift, steps, lower, gauge, kit, X, Y, Z, O, add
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
DIAG = (0,3)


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


def cart(arm):
    import mast_place as place
    empty = mast.deck()+mast.bar(0)+mast.pads(eye=False,retract=1)
    # The heel stays down in its original socket the whole time.
    for center in steps(2.50, DOCK,77):
        clear(empty,arm, "low return",(0,center-mast.ORIGIN-1.16,0))
    base = shift(empty,(0,DOCK-mast.ORIGIN-1.16,0))
    # Fold-out stringers support the interchangeable heads and table nests.
    base += [block("stringers",-.82,.82,a,b,.325,.365)
             for a,b in ((3.145,4.825),(4.875,5.01))]
    base += [block("foot rail",-.99,.99,y-.025,y+.025,.325,.365) for y in (3.12,4.85)]
    base += [block("jack",x-.042,x+.042,y-.042,y+.042,0,.325)
             for y in (3.12,4.85) for x in (-.94,.94)]
    base += [block("riser",-.24,.24,y-.02,y+.02,.22,.325) for y in (3.12,4.85)]
    clear(base,arm,"pinned bed")
    # Actual hall footprints plus both glove posts, on both sides.
    units = place.units(*place.layout(),place.EAST)
    obs = place.obstacles(units,("arm_cart",))
    for sign in (-1,1):
        for q in base:
            a,b = sorted((sign*q.lo[0],sign*q.hi[0]))
            box = place.world((a,b,q.lo[1],q.hi[1]),place.EAST)
            assert all(not place.Z.overlap(box,r) for r in obs), (q.key,box)
    print("78 stations to and from the hand stop, both sets of four feet.")
    return base


def egress(arm,deck):
    """Keep the bar down to the straight part of the A4 aisle."""
    import mast_place as place
    low = deck[:len(mast.deck()+mast.bar(0)+mast.pads(eye=False,retract=1))]
    # The bearing is the centre of the route envelope, 1.16 m from the nose.
    radius = max(math.hypot(x,y-DOCK) for q in low for x in (q.lo[0],q.hi[0])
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
    x,y = place.EAST[0]-sum(place.BAY[:2])/2,sum(place.BAY[2:])/2-place.EAST[1]
    for angle,n in ((60,1),(75,1),(82.5,58)):
        s,c = math.sin(math.radians(angle)),math.cos(math.radians(angle))
        x,y = x-s*n*.10,y-c*n*.10
    assert abs(x)<.06 and abs(y-2.50)<.06
    assert room(x,y)>radius+.02
    assert min(room(0,f) for f in steps(2.50,DOCK,77))>radius+.02
    for i in range(33):
        px,py = x+s*i*.1,y+c*i*.1
        assert not place.hits(place.EAST[0]-px,place.EAST[1]+py,
                              math.radians(-82.5),obs)
    edge = max(q.hi[0] for q in arm if q.hi[1]>1.20)
    assert px-1.61-.26>edge
    print("Grip blocks at 2.50. Folded sweep radius %.3f m. Raise at %.3f, %.3f."%
          (radius,px,py))


def view(stand, target, stock):
    eye = (*stand,1.63)
    for x in (-1.55,1.55):
        assert math.hypot(max(0,abs(x-stand[0])-.15),max(0,abs(4.25-stand[1])-.15))>.26
    assert math.dist(eye,target)<2.35, (eye,target)
    for p in stock:
        if p.lo[2]<1.70:
            r = math.hypot(*(max(0,a-x,x-b) for x,a,b in zip(stand,p.lo,p.hi)))
            assert r>.26, ("footing",eye,p.key)
        if any(max(u,v)<a or min(u,v)>b for a,b,u,v in zip(p.lo,p.hi,eye,target)):
            continue
        for i in range(1,96):
            ray = tuple(a+(b-a)*i/100 for a,b in zip(eye,target))
            assert p.depth(ray)<.0001, ("sight",p.key,eye,target,i)


def controls():
    # These are condition sets, not inferred sensor values. No action resets a fitted part.
    common = {"wrist locked","shoes pinned","shoe load","cart locked","feet bearing"}
    holes = {"AR-566","screw1","screw2","screw3","screw4"}
    transfer = {"four sleeves","aligned","carrier bearing"}
    hanging = {"pilots loaded","both shoes loaded","upright","hoist braked"}
    states = {
        "index":transfer|{"table lowered"},
        "feed":transfer|{"table lowered","level pin","right foot"},
        "finger release":holes|{"root seated"},
        "raise thumb":hanging|{"tip straight","flange free"},
        "open root":hanging|{"high pin","table stowed","all four secure"},
        "run bridge":hanging|{"high pin","all four open","cranks out"},
        "lower thumb":hanging|{"over seat","track pinned","all four open"},
        "release shoes":{"flange loaded","plug","free pair started","lift unloaded"},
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
        rows = list(csv.DictReader(stream))[355:433]
    keys = [p['key'] for p in rows]
    assert [int(p["step"]) for p in rows]==list(range(356,434))
    assert keys[0]=='clearHeel' and keys[-1]=='clearHand'
    assert keys[1:13]==['palm.%d'%i for i in range(1,13)]
    assert keys[13:61]==['finger%+d.%d'%(round(v*1000),i) for v in ORDER for i in range(1,13)]
    assert keys[61:71]==['thumb.%d'%i for i in range(1,11)]
    assert keys[71:77]==['palm.%d'%i for i in range(13,19)]
    count = sum(int(p["pieces"]) for p in rows)
    assert count==99 + 4*107 + 98
    print("Ledger 356 to 433,",count,"pieces.")


def palm_fixture(q,j,offset=O):
    """A contact point on each clamped shape. Carry the jaw in with the part."""
    direct = {
        "AR-621": (.18,5.812,-.55), "AR-622": (-.185,6.02,-.53),
        "AR-623": (.05,6.02,.26), "AR-626": (-.02,6.38,-.56),
        "AR-627": (.35,6.38,-.56), "AR-638": (.58,6.20,-.62)}
    side = {
        "AR-640": (-.365,6.00,.26,-1), "AR-624": (-.390,6.04,-.12,-1),
        "AR-629": (.296,5.89,-.16,1), "AR-639": (.60,6.56,.20,1)}
    if q.key in direct:
        x,t,h = direct[q.key]
        d,n = (0,0,-1),H+h-.365
    elif q.key in side:
        x,t,h,s = side[q.key]
        d,n = (s,0,0),.88-abs(x)
    elif q.key=="AR-628":
        x,t,h = .24,6.50,palm.ROWS[j]
        d,n = Y,.395
    else:
        return []
    here = (x,F+t,H+h)
    assert abs(q.depth(here))<1e-7 and q.depth(add(here,tuple(-.002*v for v in d)))>.001, q.key
    return [shaft("support "+q.key,add(here,offset),d,n-kit._dot(d,offset),.008)]


def finger_table():
    stops = [shaft("seat",(x,FIRST+dy,.365),Z,BENCH-.132-.365,.010)
             for x in (.119,-.18,-.697) for dy in (-.044,.044)]
    posts = [block("column",-.34,-.26,4.94,5.00,.365,1.74)]
    return stops,posts


def stages(first,last,arm,cart,done):
    """Check the actual page order, including all loose pieces and screw drivers."""
    pilots = []
    jaws = []
    n = tools = 0
    for i in range(first,last+1):
        page = palm.SUB.pages[i-1]
        if i == 17:
            pilots = [shaft("guide",(.424,F+t,H+y),X,.193,.0055)
                      for t in (5.91,6.30) for y in (-.515,.465)]
            along(pilots,arm+done+cart,[(.25,0,0),O],"spacer guides")
        for p in palm.SUB.on(page):
            for j,q in enumerate(lower(p.placed)):
                if i==18 and hasattr(p,"drive"):
                    x,y,z = mast.put(mast.LEVEL,p.drive[0][j])
                    pin, = [u for u in pilots if abs(y-u.lo[1]-.0055)<.001 and abs(z+mast.B-u.lo[2]-.0055)<.001]
                    pilots.remove(pin)
                    along([pin],arm+done+cart,[O,(.28,0,0)],"recover guide")
                way = [kit._mv(mast.LEVEL[0],d) for d in p.way]+[O]
                support = palm_fixture(q,j)
                along([q],arm+cart+pilots+jaws,way,"palm "+p.pn)
                if support:
                    for move in (*kit._steps(way),O):
                        clear(palm_fixture(q,j,move),arm+cart+pilots+jaws+done,"support "+p.pn)
                clear(support,[q],"jaw contact")
                jaws += support
                if hasattr(p,"drive"):
                    heads,d,r,_ = p.drive
                    op = finger.neg(kit._mv(mast.LEVEL[0],d))
                    head = add(mast.UP,mast.put(mast.LEVEL,heads[j]))
                    tool = shaft("driver",head,op,.30,.95*r)
                    clear([tool],cart+pilots+arm+jaws,"palm drive "+p.pn)
                    tools += 1
                done.append(q)
                n += 1
                if p.pn=="C-12050@front" and j==3:
                    jaws.clear()
        if i not in (6,8):
            jaws.clear()
    print(first,last,":",n,"palm placements and",tools,"tool lanes.")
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


def carrier(row):
    """Two pairs of expanding pilots in the existing AR-563/564 screw recesses."""
    h = H+row
    x0 = .060-.146
    x1 = x0-digit(row).at_[1]
    jaws = [block("crossbar",x1-.035,x0+.035,4.18,4.23,h-.117,h+.117)]
    for x in (x0,x1):
        for sign in (-1,1):
            pos = (x,HINGE+.157,h+.1005*sign)
            jaws.append(shaft("sleeve",pos,Y,4.18-pos[1],.009))
    return jaws


def digit_fit(row,arm,deck,seated):
    load = knuckle(row,(90,0,0))
    centre(load,FIRST-HINGE)
    jaws = carrier(row)
    clear(jaws,load,"pins inside covers")
    for jaw in jaws[1:]:
        x,y,z = [a+.009 if i!=1 else a+.01 for i,a in enumerate(jaw.lo)]
        plate, = [q for q in load if q.key in ("AR-563","AR-564") and q.lo[0]<x<q.hi[0]]
        witness(plate,(x,y,z),Y,.0095)
    other = arm + seated + deck
    path = [(0,FIRST-HINGE,BENCH-H-row),(0,FIRST-HINGE,0),(0,.25,0),O]
    stops,posts = finger_table()
    resting = shift(load,path[0])
    clear(stops+posts,resting+arm+seated,"bench entry")
    for stop in stops:
        pt = (stop.lo[0]+.010,stop.lo[1]+.010,stop.hi[2]+.003)
        assert any(q.depth(pt)>.001 for q in resting),pt
    for back in steps(0,FIRST-HINGE,60):
        h = H+row
        ram = block("feed",-.32,-.28,4.23+back,4.94,h-.02,h+.02)
        clear([ram],other,"slide")
    along(load+jaws,other+posts,path,"finger transfer")
    for dy in steps(0,FIRST-HINGE,8):
        view((1.11,4.32),(.25,HINGE-.09+dy,H+row),other+posts+shift(load+jaws,(0,dy,0)))
    for p in digit(row).pieces:
        if p.page!="palm": continue
        for q in lower(p.placed):
            way = [kit._mv(mast.LEVEL[0],d) for d in p.way]
            if p.pn=="AR-566":
                way = ([(.44,-.08,-.055),(0,-.08,-.055)] if row>.30 else [(.44,-.08,0)]) + way
            else:
                x,z = [(q.lo[i]+q.hi[i])/2 for i in (0,2)]
                tool = shaft("M12 socket",(x,F+6.525,z),Y,.30,.013)
                clear([tool],other+load+jaws,"finger socket")
            along([q],other+load+jaws,way+[O],"finger fitting")
            seated.append(q)
    along(jaws,other+load+seated,[O,(0,FIRST-HINGE,0)],"carrier return")
    print("Finger",row,"indexed from side bench, both pilots per plate, four drivers, plug.")
    return load


def rim():
    return [block("tower",x-.04,x+.04,3.32,3.40,.365,2.63) for x in (-.76,.76)] + [
        block("track",x-.095,x+.095,3.12,4.82,2.63,2.72) for x in (-.72,.72)]


def pick(dz=0,opening=0):
    # A split bridge lets both free screws enter from above.
    beams = [block("bridge",-.66,.66,HOME-.035,HOME+.035,2.52,2.63)]
    for i in DIAG:
        x,y = PINS[i]
        beams += [shaft("pilot",(x,y,TOP+.004+dz),Z,.0255,.006),
                  shaft("screw jack",(x,y,TOP+.0295+dz),Z,2.52-TOP-.0295-dz,.012),
                  block("ear",x-.018,x+.018,min(y,HOME)-.018,max(y,HOME)+.018,2.52,2.59)]
    # Lift the tip at its cheek. A single ram equalises the two shoes.
    y,z = TIP_Y,TIP_Z+dz
    for sign in (-1,1):
        x = thumb.X0 + sign*.31
        toe = thumb.X0 + sign*(.019+opening)
        beams += [block("rail",x-.025,x+.025,HOME+.035,y+.02,2.52,2.59),
                  block("drop",x-.018,x+.018,y-.015,y+.015,z-.016,2.52),
                  block("shoe",min(x,toe),max(x,toe),y-.015,y+.015,z-.016,z)]
    return beams


def thumb_fit(deck,arm,curled):
    base = deck+arm
    gantry = rim()
    stops = [shaft("seat",(x,THUMB_BENCH+dy,.365),Z,BENCH-.365,.012)
             for x in (-.202,.18) for dy in (-.046,.046)]
    clear(gantry,base+curled,"thumb portal")
    payload = lower([q for p in thumb.SUB.pieces if p.page!="palm" for q in p.placed])
    tooling = pick()
    flange, = [p for p in payload if p.key=='AR-592']
    for x,y in PINS:
        witness(flange,(x,y,TOP+.014),Z,.0066)
    clear(tooling,payload,"diagonal stems")
    cheek, = [q for q in payload if q.key=="AR-595"]
    for side in (-1,1):
        assert cheek.depth((thumb.X0+.05*side,TIP_Y,TIP_Z+.003))>.001
    # Datum references the underside of the mounting flange.
    dy = THUMB_BENCH-HOME
    mass,x,centre_f = centre(payload,dy)
    assert centre_f+FIRST-HOME>4.85  # the finger bench would overhang
    # Divide a vertical reaction between the two pilot centres and equalised
    # cheek shoes. A positive split keeps the tip moment off the pilots.
    a,b = (PINS[i] for i in DIAG)
    t = (thumb.X0,TIP_Y)
    def area(i,j,k):
        return (j[0]-i[0])*(k[1]-i[1])-(j[1]-i[1])*(k[0]-i[0])
    at = (x,centre_f)
    shares = [area(at,i,j)/area(a,b,t) for i,j in ((b,t),(t,a),(a,b))]
    assert min(shares)>0 and abs(sum(shares)-1)<1e-9
    print("Vertical reaction estimates at two pilots and shoe pair, N",
          [round(9.81*mass*v) for v in shares])
    stops.append(shaft("cheek stop",(thumb.X0,TIP_Y+dy,.365),Z,TIP_Z+BENCH-TOP-.365,.012))
    resting = shift(payload,(0,dy,BENCH-TOP))
    clear(stops,base+curled+resting,"thumb rest")
    for stop in stops:
        pt = (stop.lo[0]+.012,stop.lo[1]+.012,stop.hi[2]+.003)
        assert any(q.key in ("AR-592","AR-595") and q.depth(pt)>.001 for q in resting),pt
    for opening in steps(0,.23,15):
        clear(pick(BENCH-TOP,opening),resting+stops+gantry,"collect thumb",(0,dy,0))
    for dz in steps(BENCH-TOP,LIFT,80):
        clear(payload,base+curled+gantry,"hoist thumb",(0,dy,dz))
        clear(pick(dz),base+curled+gantry,"extend pilots",(0,dy,0))
    raised = shift(payload,(0,0,LIFT))+pick(LIFT)
    tall = shift(raised,(0,dy,0))
    fingers = unwind(tall+base+gantry)
    clear(gantry,fingers,"straight fingers")
    old = block("old tower",-.70,-.62,4.73,4.81,.365,2.63)
    assert any(kit.meet(old,q) for a in range(0,91,5)
               for q in lower([p for _,p in finger.body(digit(.14),(a,0,0))]))
    margin = min(q.lo[2] for q in tall)-max(q.hi[2] for q in fingers)
    assert margin>.04
    print("Straight thumb over open fingers, low lead margin %.1f mm"%(margin*1000))
    along(raised,base+fingers+gantry,[(0,dy,0),O],"travel thumb")
    for f in steps(0,dy,10):
        view((1.24,3.76),(.20,HOME+.105+f,TOP+.015+LIFT),base+gantry+fingers+shift(raised,(0,f,0)))
    for dz in steps(LIFT,0,35):
        clear(payload,base+fingers+gantry,"seat thumb",(0,0,dz))
        clear(pick(dz),base+fingers+gantry,"lower pilots")
        view((1.24,3.76),(.20,HOME+.105,TOP+.015+dz),base+gantry+fingers+shift(payload,(0,0,dz))+pick(dz))
    thumb_port = arm+fingers+payload+deck+gantry
    clamp = tooling.copy()
    tap = [q for p in thumb.SUB.pieces if p.page=="palm" for q in lower(p.placed)]
    plug, *screws = tap
    # Plug, free diagonal, retract, formerly captive diagonal.
    for i in (-1,1,2,*DIAG):
        if i==DIAG[0]:
            for opening in steps(0,.23,23):
                clear(pick(0,opening),thumb_port,"open shoes")
            for dz in steps(0,.68,53):
                clear(pick(dz,.23),thumb_port,"recover pilots")
            along(pick(.68,.23),thumb_port,[O,(0,dy,0)],"return bridge")
            clamp = []
        q = plug if i==-1 else screws[i]
        if i!=-1:
            x,y = PINS[i]
            tool = shaft("thumb driver",(x,y,H+.522),Z,.40,.013)
            clear([tool],thumb_port+clamp,"thumb screw")
        along([q],thumb_port+clamp,[kit._mv(mast.LEVEL[0],d) for d in q.piece.way],
              "thumb fit "+q.key)
        thumb_port.append(q)
    print("83 views of the finger and thumb approaches.")
    print("Thumb rise, 350 mm descent, plug, crossed pair, pilots, remaining pair.")
    return payload+tap,fingers


def centre(ps,travel):
    # Take the mass of the cable blank even though only its fixed root is gauged.
    def kg(p):
        if p.key=="AR-557 root":
            return .203
        return kit.weight(p.piece,60000 if p.key=="AR-597" else 600)
    weights = [(kg(p),kit.centre(p,300)) for p in ps]
    mass = sum(w for w,c in weights)
    x,f = [sum(w*c[i] for w,c in weights)/mass for i in (0,1)]
    assert -.94<x<.94 and 3.12<f<=f+travel<4.85, (x,f,travel)
    print("Moving stock %.1f kg, centre x %.3f f %.3f to %.3f"%(mass,x,f,f+travel))
    return mass,x,f


def crank(row,angle):
    """Socket beyond the drive hex, moving with the first cheek."""
    shaft_bit = shaft("crank",(.174,row,-6.60-finger.WS),X,.222,.012)
    return lower([shaft_bit.moved(finger.joint(0,digit(row).at_,angle))])


def unwind(other):
    straight = []
    for row in ORDER:
        for angle in steps(90,0,15):
            moving = knuckle(row,(angle,0,0))
            clear(moving,other,"opening row")
            clear(crank(row,angle),other+moving,"crank arc")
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


def run():
    gauge_data()
    controls()
    lower_arm = mast.handoff_load()+lower(mast.shell_stock(9,12))+mast.seats()
    near = [q for q in lower_arm if q.hi[1]>2.85]
    deck = cart(lower_arm)
    before = []
    stages(1,12,near,deck,before)
    mounted,curled = [],[]
    for row in ORDER:
        curled += digit_fit(row,near+before+curled,deck,mounted)
    boss,fingers = thumb_fit(deck,near+before+mounted,curled)
    stages(13,18,near+boss+mounted+fingers,deck,before)
    empty_grip(before+near+deck)
    egress(lower_arm+before+mounted+fingers+boss,deck)


if __name__=='__main__':
    run()
