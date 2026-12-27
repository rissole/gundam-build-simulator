#!/usr/bin/env python3
"""A8. Cart and travelling drum saddles. Run python3 -B design/game/rig-redesign/mast_cart.py.
Mast (x, forward, height) in metres. Robot parts keep the ball as their origin.
"""
import math
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "arms/parts"))
import kit
import elbow
import frame_fit as frame
import services_fit as service
import armour_fit as armour
import shells
from wrist import X, Y, Z, O, add, scale
from frame_fit import parts, put, gauge

B = 4.50
UP = (0,0,B)
LEVEL = elbow.pose(90)
STROKE = .060 / math.sqrt(2)
EYE = add(UP,put(LEVEL,elbow.B))
HEEL = add(UP,put(LEVEL,(0,-.300,-4.05)))
ORIGIN = HEEL[1] - 1.80
STOP = armour.MAST_STOP
RETREAT = 2.50 - ORIGIN - 1.16


def block(name, x0,x1,y0,y1,z0,z1):
    return gauge(name,[kit.box(x0,x1,y0,y1,z0,z1)])


def shift(ps, d):
    return [p.moved(d) for p in ps]


def lower(ps, angle=90):
    T = elbow.pose(angle)
    return [p.moved((T[0], add(T[1],UP))) for p in ps]


def clear(group, obstacles, where, delta=O):
    for p in group:
        a,b,c = add(p.lo,delta)
        u,v,w = add(p.hi,delta)
        for q in obstacles:
            if (q.hi[0]<=a or q.lo[0]>=u or q.hi[1]<=b or q.lo[1]>=v
                    or q.hi[2]<=c or q.lo[2]>=w):
                continue
            if depth := kit.meet(p,q,delta,350):
                raise AssertionError((where, p.key, q.key, round(depth*1000,3), delta))


def steps(a, b, n):
    for i in range(n+1):
        yield a+(b-a)*i/n


def deck():
    """A4 bed and four castors. A8 replaces the rigid bar by two retracting legs."""
    out = [block("deck",-.4,.4,ORIGIN+.07,ORIGIN+2.05,.14,.22)]
    for x in (-.44,.40):
        for y in (.25,1.80):
            # Upper envelope includes the 20 mm foundation plate. The
            # plate-side wheel retracts by that height into its sliding hub.
            out.append(gauge("castor",[kit.rod((x,ORIGIN+y,.11+rise),X,.040,.11)
                                        for rise in (0,.02)]))
    return out


def bar(lift):
    """Full length of the telescope occupies just this envelope, including its brake."""
    y = ORIGIN + 2.12
    h = .28+.74*lift
    grip = (0,y+.13*lift,h)
    return [gauge("grip",[kit.rod(add(grip,(-.42,0,0)),X,.84,.022)])] + [
        block("bar",x-.025,x+.025,y-.025,grip[1]+.025,.20,h)
        for x in (-.36,.36)] + [
        block("base",x-.025,x+.025,y-.12,y+.025,.18,.22) for x in (-.36,.36)]


def pads(stroke=0, eye=True, retract=0):
    """Two folding screw tables with captive wedge slides. Use their filled envelopes."""
    y,z = HEEL[1]+stroke,HEEL[2]-stroke
    z += (.28-z)*retract
    out = [block("heel",-.140,.140,y-.150,y+.150,z-.02,z),
           block("heel jack",-.115,.115,y-.115,y+.115,.22,z-.02)]
    if eye:
        y,z = EYE[1]+stroke,EYE[2]-stroke
        # Two axis-parallel rollers on AR-331 below its Ø380 cheek.
        rise = math.sqrt((.190+.026)**2-.060**2)
        out += [gauge("V roller",[kit.rod((-.080,y+sign*.060,z-rise),X,.160,.026)])
                for sign in (-1,1)]
        out.append(block("V jack",-.08,.08,y-.087,y+.087,.14,z-rise-.026))
    return out


def drum(a):
    _,f,h = put(elbow.pose(a),elbow.B)
    return f,h+B


def seats(a=90, slide=0):
    """Two travelling U shoes. Each cheek withdraws sideways from the drum.
    Lower rim supports the vertical reaction. Fore and aft stops trap the link angle.
    """
    f,h = drum(a)
    out = []
    for s in (-1,1):
        def jaw(name,l,r,y0,y1,z0,z1):
            out.append(block(name,*sorted((s*l,s*r)),f+y0,f+y1,h+z0,h+z1))
        jaw("sole",.534+slide,.785,-.295,.295,-.31,-.250)
        jaw("aft stop",.534+slide,.785,-.295,-.250,-.250,.012)
        jaw("front stop",.534+slide,.785,.250,.295,-.250,.012)
        jaw("carrier",.72,.785,-.295,.295,-.25,.012)
        # The jaw slides nest into a fixed outside carrier at the rail nose.
        jaw("rail",.72,.785,-1.40-f,-.295,-.194,-.074)
    return out


def wheel(y=.28,h=.425,x=.45):
    return gauge("drive wheel",[kit.rod((x,y,h),X,.040,.120)])


def hand_controls():
    # The handwheel plugs into the cart for the first turn. A second
    # socket on the rail takes it when the cart returns to the bay.
    for a in (0,35,70,80,90):
        arm = bare(a)+seats(a)
        controls = [(wheel(-.835,1,.80),(1.35,-.48,1.63))]
        if a>=70:
            controls.append((wheel(),(1.20,.30,1.63)))
        for target,eye in controls:
            clear([target],arm,"handwheel")
            centre = tuple((a+b)/2 for a,b in zip(target.lo,target.hi))
            assert math.dist(eye,centre)+.12<2.35
            for p in arm:
                assert p.hi[0]<eye[0]-.26 or p.lo[2]>1.70
                for k in range(1,50):
                    ray = tuple(u+(v-u)*k/50 for u,v in zip(eye,centre))
                    if all(lo<q<hi for lo,q,hi in zip(p.lo,ray,p.hi)):
                        assert p.depth(ray)<=0
    print("Rail wheel at five angles and cart wheel at three.")


def arrive():
    fixed = shift([q for q in elbow.moving(90)
                   if q.piece.page in {"plate","bone","ties","oil","fixed"}], UP)
    gears = shift([q for q in elbow.moving(90) if q.piece.page=="rolling"], UP)
    load = lower(frame.FRAME)+gears
    # The full frame rides with the lower rolling gears, identified by the
    # assembly frame. Both V rollers and the heel share the last stroke.
    assert max(g.hi[2] for g in load)-STROKE<1.65
    for a in steps(STROKE,0,60):
        d = (0,a,-a)
        clear(pads(a)+bar(1)+deck(), load, "cart delivery",scale(d,-1))
        clear(load,fixed,"gear entry",d)
        clear(pads(a)+bar(1)+deck(),fixed,"cart under upper blade")
    for a in steps(.60,0,60):
        clear(load,fixed,"cart approach",(0,STROKE+a,-STROKE))
        clear(pads(STROKE)+bar(1)+deck(),fixed,"cart approach",(0,a,0))
    for x in (-.137,.137):
        for f in (3.903,4.197):
            assert frame.frame.rear.placed[0].depth((x,-.299,-f)) > 0
    assert abs(HEEL[2]-.89645)<.00001 and abs(HEEL[2]-STROKE-.854)<.0001
    # The two wheels bear inside the eye's flat roller tracks.
    for sign in (-1,1):
        y,z = .060*sign,-math.sqrt(.216**2-.060**2)
        for x in (-.075,.075):
            p = add(EYE,(x,y*.189/.216,z*.189/.216))
            assert load[0].key=="AR-331" and load[0].depth(p)>0
    weights = [(kit.weight(q.piece),kit.centre(q,300)) for q in load]
    mass = sum(m for m,_ in weights)
    c = [sum(m*p[k] for m,p in weights)/mass for k in (0,1)]
    assert abs(c[0])<.075 and EYE[1]<c[1]<HEEL[1],c
    print(f"121 delivery positions, {mass:.0f} kg, projection x {c[0]:.3f}, f {c[1]:.3f}.")


def bare(a):
    return shift(elbow.moving(a),UP) + lower(frame.FRAME,a)


def bearing_checks():
    # Follow the link bearing through the hand trial and descent. No
    # friction needed to block angular motion. Both stops are horizontal.
    low = []
    for a in range(91):
        load = bare(a)
        clear(seats(a),load,"travelling saddles "+str(a))
        f,h = drum(a)
        rims = [p for p in load if p.key=="AR-259" and abs((p.lo[1]+p.hi[1])/2-f)<1e-6
                and abs((p.lo[2]+p.hi[2])/2-h)<1e-6]
        assert len(rims)==2
        for x in (-.565,.565):
            for y,z in ((-.249,0),(.249,0),(0,-.249)):
                assert any(q.depth((x,f+y,h+z))>0 for q in rims)
        low.append((min(p.lo[2] for p in load),a))
    assert .02<min(low)[0]<.22
    assert any(kit.meet(p,q) for p in deck() for q in bare(min(low)[1]))
    # The cam takes any load on the flat itself, then pins the slides at
    # 90 degrees. Holding just the h axis would lose leverage at straight.
    for a in (0,90):
        for da in (-1,1):
            f,h = drum(a+da)
            assert abs(f-drum(a)[0])>.003
            assert any(kit.meet(j,q) for q in bare(a+da) if q.key=="AR-259"
                       for j in seats(a) if j.key in ("front stop","aft stop"))
    print("91 saddle positions, opposed stop controls. Lowest frame",min(low))


def handoff_load():
    import ram
    import tray
    import cooler
    import wrist
    import wram
    fixed = bare(90) + shift(ram.moving(90) + shells.upper(),UP)
    units = parts(tray.SUB)+parts(cooler.SUB)+service.fitted(tray,wram)
    return fixed + lower(units+parts(wrist.SUB)+wram.moving(0,0,0))


def shell_stock(start, end):
    return [q for page in shells.pages[start-1:end] for p in shells.SUB.on(page) for q in p.placed]


def exchange():
    # The heel can only be lowered after the rim stop takes the load.
    load = handoff_load()+lower(shell_stock(9,12))
    keep = seats()
    clear(keep,load,"locked elbow")
    for out in steps(0,.134,35):
        clear(seats(slide=out),load,"arm before release")
    bare_arm = bare(90)
    for where in steps(0,1,21):
        clear(deck()+bar(where),bare_arm,"collapse bar on arrival")
        clear(bar(where),load+keep,"unfold outside wrist",(0,RETREAT,0))
    # Split saddle and removable eye support. V rollers leave after the
    # axle press, before the cable is threaded and the elbow starts to turn.
    for drop in steps(0,1,60):
        clear(pads(eye=False,retract=drop),load+keep,"fold pad")
    cart = deck()+bar(0)+pads(eye=False,retract=1)
    for away in steps(0,RETREAT,151):
        clear(cart,load+keep,"roll back",(0,away,0))
    # The 100-degree first cycle needs the cart parked away. On the
    # second arrival keep the bar down, with the V jack left in the bay.
    feet = [gauge("rear driver",[kit.rod((x,-.396,-3.780),(0,-1,0),.48,.010)])
            for x in (-.272,-.215,.215,.272)]
    clear(lower(feet),deck()+bar(0)+pads(eye=False),"four rear drivers")
    # Preserve a failing example for a rigid push bar.
    assert any(kit.meet(p,q) for p in bar(1) for q in load)
    print("36 saddle pickups, 21 bar positions, 61 pad heights, 151 cart positions.")


def stands():
    stops = []
    for s,edge in ((1,1.075),(-1,.925)):
        # Wedge directly under the lower bevel, cut at the open stop.
        T = kit.turned((s*shells.HINGE,shells.F,0),Z,-s*STOP)
        def contact(y):
            x = s*(.682+(edge-.682)*(y+.889)/.304)
            return add(put(LEVEL,put(T,(x,y,-4.315))),UP)
        a,b = contact(-.73),contact(-.63)
        top = [(a[0],a[2]),(b[0],b[2]),(b[0],0),(a[0],0)]
        stop = gauge("leaf stand",[kit.prism(top,'y',a[1]-.04,a[1]+.04)])
        assert any(kit.meet(stop,q) for q in lower(shells.door(s,STOP+1)))
        stops.append(stop)
    return stops


def shell_access():
    keep = seats()
    wedges = stands()
    # Check actual stock approaches and opened-leaf drivers against the hold.
    n = bits = 0
    shortest = margin = 9
    behind = []
    for i,page in enumerate(shells.pages,1):
        fixed = keep if i>12 else keep+bar(0)+deck()+pads(eye=False)
        if 41<=i<=52:
            fixed = keep+wedges
        for p in shells.SUB.on(page):
            for q in p.placed:
                original = q
                if 42 <= i <= 52:
                    side = 1 if p.group=="outer" else -1
                    q=q.moved(kit.turned((side*shells.HINGE,shells.F,0),Z,-side*STOP))
                q=q.moved(UP) if i<=8 else lower([q])[0]
                moving = [q]
                n+=1
                if p.pn.startswith(("H-","C-")):
                    head = p.add[0]
                    centre = q.put(tuple((a+b)/2 for a,b in zip(head.lo,head.hi)))
                    axis = kit._unit(q.turn(p.way[0]))
                    size = int(p.pn[2:4])*.001
                    start = add(centre,scale(axis,size/2))
                    # Use a short drive nose with a side ratchet for low seats.
                    bit = min(.135,start[2]+min(0,q.turn(p.way[0])[2])-.055)
                    if axis[2] > -.9:
                        bit = .135
                    shortest = min(bit,shortest)
                    assert bit>.027,(i,q.key,bit)
                    moving.append(gauge(q.key+" bit",[kit.rod(start,axis,bit,size*.6)]))
                    if bit<.135:
                        # A transverse shaft turns the compact angle head.
                        # Work singly from the nearer side of the arm.
                        assert i<42 or i>52
                        tip = add(start,scale(axis,bit))
                        side = 1 if start[0]>0 else -1
                        drive = gauge("side drive",[
                            kit.rod(tip,(side,0,0),1.30-abs(start[0]),.011),
                            kit.rod(add(tip,(0,0,-.013)),Z,.026,.014)])
                        moving.append(drive)
                        for d in [*kit._steps([q.turn(s) for s in p.way]),O]:
                            clear([drive],behind,"side drive",d)
                    bits+=1
                for d in [*kit._steps([q.turn(s) for s in p.way]),O]:
                    clear(moving,fixed,("shell",i),d)
                    margin = min(margin,min(b.lo[2]+d[2] for b in moving))
                behind.append(lower([original])[0] if 42<=i<=52 else q)
    assert margin>.020,margin
    assert STOP==16
    leaves = []
    for a in range(STOP+1):
        for side in (-1,1):
            leaf = lower(shells.door(side,a))
            clear(leaf,keep+wedges,"door opening")
            leaves += leaf
    assert max(max(abs(p.lo[0]),abs(p.hi[0])) for p in leaves)<1.70
    for travel in steps(0,.58,30):
        clear(lower(shells.forearm(travel)),keep,"cuff travel")
    print(f"Saddles clear {n} placements, {bits} drivers, {STOP+1} leaf and 31 cuff positions."
          f" Floor margin {margin:.3f}, shortest bit {shortest:.3f}.")


def cart_route():
    import mast_place as place
    issues,units = place.hall_check(place.EAST)
    assert not issues, issues
    assert place.cart_way(units,place.EAST)
    # All parts remain inside the proven loaded route envelope, including
    # the grip and the two guide elements. Replay the last correction.
    loaded = lower(frame.FRAME)+shift([q for q in elbow.moving(90) if q.piece.page=="rolling"],UP)
    envelope = deck()+bar(1)+pads(STROKE)+shift(loaded,(0,STROKE,-STROKE))
    assert min(p.lo[1] for p in envelope)>=ORIGIN-.39
    assert max(p.hi[1] for p in envelope)<=ORIGIN+2*place.CART[1]
    assert max(max(abs(p.lo[0]),abs(p.hi[0])) for p in envelope)<=place.CART[0]
    obs = place.obstacles(units,("arm_cart",))
    fork = place.world(place.M.PLAN["carriage and fork, when low"],place.EAST)
    x,z = place.EAST
    start = ORIGIN + place.CART[1]
    # Sight and footing are checked separately from the horizontal route.
    for f in steps(start,2.50,91):
        assert not place.hits(x,z+f,0,[q for q in obs if q!=fork],.03)
    print("A4 swept route and 91 final detent positions clear.")


def runners(slings):
    # Crossheads sit on the upper bevel. Look at the exposed top of
    # each button, both before and after the stroke.
    arm = lower(shells.forearm())+slings
    levers = [p for p in arm if p.key.startswith("AR-745")]
    assert len(levers)==4
    body = (.26,1.70)
    eye = (1.65,1.60,1.63)
    near = []
    for a in steps(-.076,0,12):
        for t in shells.LATCH:
            pt = add(put(LEVEL,shells.loc(-.064+a,.106,t)),UP)
            assert math.dist(pt,eye)<2.35
            near.append(math.dist(pt,eye))
            for i in range(1,96):
                ray = tuple(b+(c-b)*i/100 for b,c in zip(eye,pt))
                for p in arm:
                    if (p.lo[0]<ray[0]<p.hi[0] and p.lo[1]<ray[1]<p.hi[1]
                            and p.lo[2]<ray[2]<p.hi[2] and p not in levers):
                        assert p.depth(ray)<.0001,(p.key,ray,t,a)
    for q in arm:
        if q.lo[2] < body[1]:
            assert math.hypot(*(max(0,lo-p,p-hi) for p,lo,hi in
                                zip(eye[:2],q.lo,q.hi)))>body[0]
    print(f"Runner, four heads at 13 stations, farthest reach {max(near):.3f}.")

def tooling():
    joined = shift([p for p in elbow.moving(90)
                    if p.piece.page not in {"caps","upper","lower"}],UP)+lower(frame.FRAME)
    bare_cart = deck()+pads()+bar(1)
    for p in joined:
        if p.piece.page in {"bush","links","guide","press","washers","drums","nuts","rolling"}:
            for d in kit._steps([p.turn(s) for s in p.piece.way]):
                clear([p],bare_cart,"elbow fit",d)
    axles = [p for p in joined if p.key=="AR-257"]
    assert len(axles)==2
    fixed = [p for p in joined if p.piece.page not in {"press","washers","drums","nuts"}]+bare_cart
    for axle in axles:
        _,f,h = ((a+b)/2 for a,b in zip(axle.lo,axle.hi))
        # Telescope the A4 draw screw. Pilot travels out towards -x as
        # the new axle follows. Restrain the press against the outer link.
        screw = gauge("screw",[kit.rod((-1.69,f,h),X,3.40,.030)])
        # Bound the swept union (including the pilot and the two smaller threads).
        sleeve = gauge("swept press",[kit.rod((-1.56,f,h),X,3.24,.080,.035)])
        clear([screw],fixed,"press screw")
        clear([sleeve],fixed+[screw],"screw and pilot")
        # Each pin spanner cups the recess inside the rim. Follow with
        # an external strap wrench on the cap, clear of the new jaws.
        for s in (-1,1):
            spanner = gauge("spanner",[kit.rod((.602*s,f,h),scale(X,s),.10,.104,.080)])
            clear([spanner],joined+bare_cart,"nut access")
            cap = gauge("strap wrench",[kit.rod((.612*s,f,h),scale(X,s),.012,.195,.180)])
            closed = bare(90)+seats()+bare_cart
            for off in steps(0,.09,10):
                clear([cap],closed,"cap access",(off*s,0,0))
    rollers = pads()[2:4]
    for z in steps(0,-1.,55):
        clear(rollers,joined,"V stow",(0,0,z))
    assert max(q.hi[2] for q in rollers)-1. < .22
    print("Both presses, four nut and cap tools, 56 V withdrawal positions.")


def mount():
    import ram
    import tray
    import cooler
    import wram
    import wrist
    cart = deck()+bar(0)+pads(eye=False,retract=1)
    for a in range(70,91):
        clear(cart,seats(a)+bare(a),"hand trial")
    near = seats(0)
    cyl = shift(ram.moving(0),UP)
    for q in cyl:
        if q.key.startswith("AR-316@bone"):
            for d in kit._steps(q.piece.way):
                clear([q],near,"socket",d)
        elif q.piece.page != "hoses":
            for f in steps(-.30,0,30):
                clear([q],near,"sling",(0,f,0))
    for pin in shift(elbow.moving(0),UP):
        if pin.piece.page in ("upper","lower"):
            for d in kit._steps([pin.turn(v) for v in pin.piece.way]):
                clear([pin],near,"pin",d)
    straight = cyl+bare(0)
    for slide in steps(0,.134,17):
        clear(seats(0,slide),straight,"release at straight")
    park(0,straight)
    # Replay the A3d approaches with the whole cart, folded grip and saddles.
    fixed = seats()+deck()+bar(0)+pads(eye=False)
    targets = service.local_at(90,shift(fixed,scale(UP,-1)))
    service.approach(tray,Y,targets)
    service.approach(cooler,X,targets)
    service.install(wram,targets)
    for q in lower(parts(wrist.SUB)):
        for d in kit._steps([q.turn(v) for v in q.piece.way]):
            clear([q],fixed,"wrist mount",d)
    print("21 hand trial positions, both ram arrivals, pins, wrist entries and straight release.")


def park(angle,load):
    # Pull aft, then compress the last 52 mm outboard of the carriage.
    travel = -.846-drum(angle)[0]
    for move in steps(0,travel,70):
        shoe = [p for p in seats(angle,.134) if p.key!="rail"]
        clear(shoe,load,"boom withdrawal",(0,move,0))
    for p in seats(angle,.186):
        assert p.lo[2]>.52
        assert min(abs(p.lo[0]),abs(p.hi[0]))>.70
        assert max(abs(p.lo[0]),abs(p.hi[0]))<.84
        if p.key!="rail":
            assert -1.20 < p.lo[1]+travel < p.hi[1]+travel < -.54


def release():
    # Ease the unloaded shoes out across the shaft before telescoping.
    complete = handoff_load()+lower(shells.forearm())
    for slide in steps(0,.134,17):
        clear(seats(slide=slide),complete,"release after shell closure")
    park(90,complete)
    print("Loaded release over 18 cross-slide and 71 boom positions.")


def door_support():
    # The sling's shoe lies along the outward face of each lower bevel.
    # Route each line outboard of the upper rim. Remove the pair after
    # pinning and engaging the 16-degree door stand, before rim insertion.
    early = [p for p in shell_stock(9,41) if p.piece.group!="upper"]
    reserve = [p for p in early if p.piece.group not in ("inner","outer")]
    stationary = lower(reserve)+seats()+stands()
    hook = []
    closed = []
    for side,edge in ((1,1.075),(-1,.925)):
        same = shells.parts([shells.side_name(side)])
        if side<0:
            same += shift(shells.parts(["latch"]),scale(shells.U,-.076))
        for t in (3.914,4.763):
            def flank(y):
                return .682+(edge-.682)*(y+.889)/.304
            def foot(y):
                return side*flank(y),y
            a,b = -.75,-.69
            sole = kit.prism([foot(a),foot(b),(side*(edge+.09),b),
                              (side*(edge+.09),a)],'z',-t-.020,-t+.020)
            pad = kit.box(*sorted((side*edge,side*(edge+.08))),.498,.555,-t-.02,-t+.02)
            for f in (a+.005,b-.005):
                assert same[0].depth((side*(flank(f)-.002),f,-t))>0
            for angle in range(STOP+1):
                swing = kit.turned((side*shells.HINGE,shells.F,0),Z,-side*angle)
                # The rigid side link reaches the high bevel. A flexible
                # plumb rope takes the remaining height from the travelling eye.
                shoe = gauge("shoe",[sole,pad,kit.rod((side*(edge+.07),a,-t),Y,1.50,.014)])
                pivot = put(swing,(side*(edge+.07),.75,-t))
                line = gauge("sling",[kit.rod(pivot,Y,1.70,.014)])
                rig = lower([shoe.moved(swing),line])
                plates = lower([q.moved(swing) for q in same])+stationary
                clear(rig,plates,"sling swing")
                hook.extend(max(abs(q.lo[0]),abs(q.hi[0])) for q in rig)
                if angle==0:
                    closed += rig
                if angle in (0,STOP):
                    for off in steps(0,.075,10):
                        clear(rig,plates,"sling clears",(side*off,0,0))
                    hook.append(max(max(abs(q.lo[0]),abs(q.hi[0])) for q in rig)+.075)
                    # Collapse both contacts inside the unloaded link, pivot
                    # out to plumb then lift the link straight past the leaf.
                    for tilt in range(angle+1):
                        v = math.radians(tilt)
                        link = gauge("post",[kit.rod(pivot,(-side*math.sin(v),-math.cos(v),0),1.50,.020)])
                        post = lower([link])
                        clear(post,plates,"stand down",(side*.075,0,0))
                    x = abs(pivot[0])+.075
                    for q in plates:
                        if q.hi[1]>post[0].lo[1] and q.lo[1]<post[0].hi[1]:
                            assert max(side*q.lo[0],side*q.hi[0]) < x-.020,(q.key,x)
                    hook.append(x+.020)
    assert max(hook)<1.70
    print(f"Four slings at {STOP+1} positions, furthest reach {max(hook):.3f} from centre.")
    return closed


def lines_check():
    import lines
    import lines_fit
    for a in (0,70,90):
        hardware = seats(a)
        if a>=70:
            hardware += deck()+bar(0)+pads(eye=False,retract=0 if a==90 else 1)
        fixtures = service.local_at(a,shift(hardware,scale(UP,-1)))
        clear(lines_fit.pose(a)[1],fixtures,"A3f fittings")
        for i in range(3):
            segments = [kit._Wall(g,"line"+str(i)) for g in kit.pipe(lines.run(i,a),lines.RADII[i])]
            clear(segments,fixtures,"A3f lines")
    print("A3f fittings and three flexible lines clear at 0, 70 and 90 degrees.")


def interlocks():
    # Each input certifies a completed physical event, not a command.
    # Only the successor of the current retained pose may be requested.
    jaw = {"left seated","right seated","left dog","right dog","both loaded"}
    heel = {"level","heel pinned","cart locked","heel loaded"}
    mast = {"both mast lines","two valves closed","arm off","mast loaded"}
    empty = {"V down","heel down","grip down","cart unloaded"}
    rules = [
        ("release V",heel | {"two shafts","four nuts","press clear"}),
        ("drop heel",jaw | {"V down","grip down","level","cart locked"}),
        ("hand trial",empty | {"wheels locked","both followers","drive engaged"}),
        ("fit caps",jaw | {"70 reached","level","drive braked"}),
        ("cart out",empty | jaw | {"four caps","level"}),
        ("lower straight",{"cart parked","drive engaged","both followers"}),
        ("release shoes",mast | {"straight","ram pins","ram hoses","brake set"}),
        ("powered trial",mast | {"shoes parked","cart parked"}),
        ("bring cart",mast | {"100 reached","level","brake set","grip down","V down"}),
        ("wrist test",heel | jaw | {"rail bolts","test supply","shaft locked","arm off",
                                    "motor unplugged","two valves closed"}),
        ("transfer",jaw | {"tested","test vented","test disconnected","wrist locked",
                            "level","gaiter seated","cart locked"}),
        ("withdraw",empty | jaw | {"level"}),
        ("rear spine",jaw | {"cart parked","level","outriggers bolted","cuff carried"}),
        ("unhook leaves",jaw | {"four hinge pins","two stops","both stands loaded"}),
        ("lift",mast | {"level","shoes parked","cart parked","tie retained","grip proved",
                        "four cuff pins","four latches","tools parked"})]
    def permits(index,request,proof):
        return (request==rules[index][0] and rules[index][1]<=proof
                and not ({"motion","obstruction","unknown load"} & proof))
    faults = 0
    for i,(request,proof) in enumerate(rules):
        assert permits(i,request,proof)
        for missing in proof:
            assert not permits(i,request,proof-{missing})
            faults+=1
        for fault in ("motion","obstruction","unknown load"):
            assert not permits(i,request,proof|{fault})
            faults+=1
        for other,_ in rules:
            if other!=request:
                assert not permits(i,other,proof)
                faults+=1
    print(len(rules),"retained transitions,",faults,"refusals.")


def check():
    interlocks()
    arrive()
    hand_controls()
    bearing_checks()
    exchange()
    shell_access()
    tooling()
    mount()
    release()
    runners(door_support())
    cart_route()
    if "--lines" in sys.argv:
        lines_check()


if __name__=="__main__":
    kit._turn()
    check()
