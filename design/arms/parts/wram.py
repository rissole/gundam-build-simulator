"""Wrist cylinders in metres. z runs from eye to stud. Run wram.py draw for both sets of checks."""
import math

import kit
import wrist
from kit import (Piece, Page, Sub, rod, ball, box, _dot, _mv, _unit, _cross,
                 _Wall, meet)
from wrist import O, X, Y, Z, FOOT, add, sub, scale

LOW, HIGH = 1.010, 1.520
TAPS = [(0, y, .100) for y in (-.093,.093)]
END = .050

def seat(a,b,pin):
    """Roll the head with the fork. Project the through pin onto the normal plane."""
    z = _unit(sub(b,a))
    x = _unit(_cross(pin,z))
    y = _cross(z,x)
    return tuple(zip(x,y,z))

def ports(twist,flex,side):
    """(Seat, exit unit vector) for outer extension, outer retraction, rear extension, rear retraction."""
    return [(add(a,_mv(seat(a,b,pin),p)),_unit(sub(a,b)))
            for a,b,pin,_ in wrist.axes(twist,flex,side) for p in TAPS]

def cyl(lo,hi,r,bore=0,x=0,y=0):
    return rod((x,y,lo),Z,hi-lo,r,bore,m=24)

def limit(s,lo,hi,axis):
    """A slice normal to axis. Clip the drawing polygons to the same shoulders, and shut each cut with a flat face."""
    def clip(points,d,h):
        out=[]
        for a,b in zip(points[-1:]+points[:-1],points):
            m,n = d*(a[axis]-h),d*(b[axis]-h)
            if m*n<0: out.append(add(a,scale(sub(b,a),m/(m-n))))
            if n>=0: out.append(b)
        return out
    faces=[]
    for f in s.faces:
        pts=list(f[1] if f[0]=="soft" else f)
        pts=clip(clip(pts,1,lo),-1,hi)
        # A face squeezed flat against the cut has no width, and would give an edge a third face.
        if len({tuple(round(v,6) for v in p) for p in pts})>2: faces.append(("soft",pts))
    i,j=(axis+1)%3,(axis+2)%3
    for h,out in ((lo,-1),(hi,1)):
        # The slice is convex, so its corners in order round their middle make the face.
        cut=list({tuple(round(v,6) for v in p):p for _,pts in faces for p in pts if abs(p[axis]-h)<1e-9}.values())
        if len(cut)<3: continue
        ci,cj=(sum(p[k] for p in cut)/len(cut) for k in (i,j))
        cut.sort(key=lambda p:out*math.atan2(p[j]-cj,p[i]-ci))
        if any(abs(p[i]-ci)>1e-6 for p in cut) and any(abs(p[j]-cj)>1e-6 for p in cut):
            faces.append(("soft",cut))
    return kit._hull([p for _,pts in faces for p in pts],
                     lambda p:min(s.depth(p),p[axis]-lo,hi-p[axis]),faces)

P=[]
def part(n,name,page,solids,job,joint,held,way,**kw):
    p=Piece("AR-"+str(n) if isinstance(n,int) else n,name,page,solids,job,joint,held,
            way=[way] if way else [],**kw)
    P.append(p)
    return p

RUBBER=dict(made="nitrile rubber",mat="rubber")
BRONZE=dict(made="sintered bronze",mat="brass",tool="drift")
TOP,LOWER=(0,0,-.2),(0,0,.36)
part(511,"Mushroom rod","rod",
     [cyl(.112,.124,.018),cyl(.124,.895,.032),cyl(.895,.924,.014),cyl(.924,.942,.032)],
     "Pulls on the split socket without a threaded extension","M36 piston end and captive head",
     "V blocks",(0,.20,0),made="chrome plated steel",mat="steel",carry="two-hand")
part(512,"Short piston","piston",
     [cyl(.112,.124,.064,.018)]+[cyl(a,a+.001,.0697,.064) for a in (.112,.115,.120,.123)],
     "Separates the two chambers","M36 locking thread against shoulder","First turn",TOP,
     tool="torque wrench",mat="dark")
for lo,tag in ((.121,"rod"),(.116,"lip"),(.113,"rear")):
    if tag=="lip":
        part(514,"Piston lip","bands",[cyl(lo,lo+.004,.070,.064)],
             "Keeps both chambers tight","Stretch into central groove","Elastic lip",TOP,**RUBBER)
    else:
        part("AR-513@"+tag,"Split guide","bands",[cyl(lo,lo+.002,.06995,.064)],
             "Runs against honed wall","Wrap around end land","Spring tension",TOP,
             made="PTFE composite",mat="ivory")
FITS=[(p.pn,"AR-512","Spread over the land before closing in the groove")
      for p in P if p.page=="bands"]

# Oil crosses each end plate through a shallow recess, behind the corresponding port.
# Only B goes the length of the cylinder. Both hose unions stay up at the fork.
studs=[(.107*math.cos(math.radians(a)),.107*math.sin(math.radians(a)),0)
       for a in range(15,360,30)]
shell=part(515,"Drilled barrel","barrel",[cyl(.111,.635,.120,.070)],
           "Guides piston and feeds the far chamber","Bolted at both faces","Bench sling",
           (0,0,.90),made="aluminium",mat="dark",carry="crane",tool="hoist",
           cut=[cyl(.110,.636,.004,y=.093),cyl(.110,.113,.102),cyl(.633,.636,.102)])
for z0,z1 in ((.110,.144),(.602,.636)):
    shell.cut.extend(cyl(z0,z1,.004,x=x,y=y) for x,y,_ in studs)

def gasket(tag,z,way):
    part("AR-516@"+tag,"Barrel gasket",tag,[cyl(z,z+.002,.102,.070)],
         "Seals both bore and transfer drilling","Clamp behind cover","Grease on face",way,
         cut=[cyl(z-.001,z+.003,.004,y=.093)],made="rubber coated steel",mat="rubber")

def clamp(tag,c,head,sgn):
    """Flush low heads on opposite faces. Twelve independent taps per end."""
    d=scale(Z,sgn)
    for x,y,_ in studs:
        p=(x,y,c)
        head.cut.extend([rod(p,scale(d,-1),.007,.0067),
                         rod(p,d,.006,.0043)])
    part("L-08035@"+tag,"Screw M8×35 low",tag+"bolts",
         [rod((0,0,c),scale(d,-1),.0056,.0064),rod((0,0,c),d,.035,.004)],
         "Clamps end plate","M8 into barrel","First turn",scale(d,-.060),
         at=studs,tool="torque wrench",carry="pocket",mat="yellow")

gasket("head",.111,TOP)
eye=part(517,"Fork head","head",
         [cyl(.100,.111,.120),cyl(.036,.100,.014),rod((0,-.016,0),Y,.032,.040)],
         "Carries both ports and the upper eye","Twelve recessed screws","Bench collar",TOP,
         cut=[rod((0,-.017,0),Y,.034,.037),cyl(.099,.108,.008,y=-.093),
              cyl(.099,.108,.008,y=.093),cyl(.108,.112,.004,y=.093),
              box(-.004,.004,-.097,-.060,.108,.112)])
clamp("head",.106,eye,1)
# The through-ball enters between two identical press rings, sliding from the second side.
for j in (-1,1):
    if j==1:
        part(519,"Pivot ball","bearing",[limit(ball(O,.034),-.026,.026,1)],
             "Turns on the wrist pin","Captured spherical seat","Far race",scale(Y,.080),
             cut=[rod((0,-.030,0),Y,.060,.0202)],made="hardened steel",mat="steel")
    part("AR-518@"+("far" if j<0 else "near"),"Pivot race","bearing",
         [rod(O,scale(Y,j),.016,.037)],"Takes side thrust","Interference fit in eye",
         "First press stroke",scale(Y,j*.085),cut=[ball(O,.0341)],**BRONZE)

gasket("gland",.633,LOWER)
gland=part(520,"Gland plate","gland",[cyl(.635,.646,.120,.039),cyl(.635,.636,.039,.033)],
           "Guides rod and feeds the return side","Twelve recessed screws","Bench sleeve",LOWER,
           cut=[box(-.004,.004,.060,.097,.634,.639)],mat="dark")
clamp("gland",.640,gland,-1)
part(521,"Guide bush","guide",[cyl(.636,.638,.039,.0321)],
     "Runs on chrome","Press into gland","First press stroke",LOWER,**BRONZE)
for n,name,lo,hi,job in ((522,"Rod cup",.638,.642,"Stops leakage"),
                          (523,"Dust wiper",.642,.646,"Scrapes the returning rod")):
    # The cup opens towards the oil. The outside edge of the scraper lip falls away.
    groove=cyl(lo-.001,lo+.002,.037,.034) if n==522 else cyl(hi-.002,hi+.001,.040,.035)
    part(n,name,"pack",[cyl(lo,hi,.039,.032)],job,"Press into gland","Outer rim",
         LOWER,cut=[groove],**RUBBER)

# Same exposed length on the two swivels, distinct tails to suit the respective port depths.
def union(n,name,page,at,reach):
    return part(n,name,page,[cyl(-END,0,.012,.004),cyl(0,reach,.008,.004)],
                "Allows the line to turn without winding up","M16 fine thread and spring collet",
                "First turns",TOP,at=at,cut=[cyl(-.051,-.038,.008)],mat="ochre",
                made="steel",tool="torque wrench",ready="Lapped swivel and captive collet")
union(524,"Head swivel","ports",TAPS,.008)
# The detached tray swivels and uncut lines are shown in the workbench rack.
# Their moving, installed route is separate from this rigid machine.
union(525,"Tray swivel","tails",[(.22,y,.100) for _,y,_ in TAPS],.016)
def coil_path():
    # Four turns, 20 mm pitch, 24 chords per turn. Cut length is exactly four metres.
    radius=math.sqrt(4**2-.080**2)/(192*math.sin(math.pi/24))
    pts=[(radius*math.cos(i*math.pi/12),radius*math.sin(i*math.pi/12),i*.080/96)
         for i in range(97)]
    assert abs(sum(map(math.dist,pts,pts[1:]))-4)<1e-9
    return pts


def coil():
    pts=coil_path()
    return [rod(a,sub(b,a),math.dist(a,b),.008,.004,m=8) for a,b in zip(pts,pts[1:])]

part(526,"Wrist oil line","lines",coil(),
     "Takes oil between tray and ram","Cut to length and snap both ends into collets",
     "Bench comb",(.25,0,0),at=[(.42,0,z) for z in (.30,.55)],
     mat="rubber",made="braided rubber")

# Two blocks close around the rod head and lower stud while the cart holds both.
# Counterbores and tapped holes distinguish the palm-side block from the other one.
# The mouth reaches 9.5 mm past the middle of the ball. Under a pull the ball wedges
# the jaws apart there, so the screws sit as far forward as the seat allows, two rows of
# two. The outside stays round: the folds of the wrist boot leave no room for ears.
SEAT, LIP = .05005, .0095
sc=[(x*s,0,z) for x,z in ((.028,.951),(.042,.972)) for s in (-1,1)]
for s in (1,-1):
    lo,hi=(0,.060) if s==1 else (-.060,0)
    cuts=[cyl(.894,.924,.0141),cyl(.924,.942,.0321),ball((0,0,LOW),SEAT)]
    for x,_,z in sc:
        cuts.append(rod((x,-.025,z),Y,.052,.004 if s==1 else .0043))
        if s==-1: cuts.append(rod((x,-.060,z),Y,.035,.0063))
    part("AR-527-"+("A" if s==1 else "B"),
         "Threaded jaw" if s==1 else "Counterbored jaw","jaws",
         [limit(cyl(.895,.959,.046),lo,hi,1),limit(cyl(.959,LOW+LIP,.060),lo,hi,1)],
         "Captures the mushroom and ball","Four transverse screws","Cart jaw",scale(Y,s*.160),
         cut=cuts,made="hard bronze",mat="brass" if s==1 else "frame",carry="two-hand")
part("H-08050@jaw","Screw M8×50","jawbolts",
     [rod((0,-.025,0),Y,.050,.004),rod((0,-.033,0),Y,.008,.006)],
     "Holds the socket closed","M8 into threaded jaw","First turn",scale(Y,-.12),
     at=sc,tool="torque wrench",mat="yellow",carry="pocket")

ROD={p.pn for p in P if p.page in ("rod","piston","bands","jaws","jawbolts")}
LOCAL=[q for p in P if p.page not in ("lines","tails") for q in p.placed]
def group(a,b,pin,stud):
    R=seat(a,b,pin)
    d=_unit(sub(b,a))
    travel=math.dist(a,b)-LOW
    # The ball turns with the pin, inside the two races.
    for q in LOCAL:
        M=R
        if q.key=="AR-519":
            x=_unit(_cross(pin,d))
            M=tuple(zip(x,pin,_cross(x,pin)))
        root=add(a,scale(d,travel)) if q.key in ROD else a
        yield q.moved((M,root))

def moving(twist,flex,side):
    return [q for ax in wrist.axes(twist,flex,side) for q in group(*ax)]

def page(key,title,control,tell,see,where="bench",kind="build",extra=0):
    return Page(key,title,control,where,tell,see,kind=kind,extra=extra)

pages=[
    page("rod","Mushroom rod","lay","Seat the rod in the blocks.","The short thread faces the stop"),
    page("piston","Short piston","thread","Tighten the piston.","The shoulder closes against the piston"),
    page("bands","Guide bands","wrap","Fit the seal between both guides.","Two pale bands flank the lip"),
    page("barrel","Cylinder barrel","hoist","Slide the barrel over the piston.","The lead edge covers both bands"),
    page("glide","Open stroke","pull","Pull the rod through the bore.","The far end clears the guide",
         kind="test",extra=12),
    page("head","Fork head","index","Fit the gasket and line up the fork head.","The holes meet the return drilling"),
    page("headbolts","Head screws","torque","Tighten the head screws.","Twelve low heads sit flush"),
    page("bearing","Pivot ball","press","Capture the ball between both races.","The bore tilts inside the eye"),
    page("gland","Rod end","slide","Fit the gasket and gland.","The return drilling meets the slot"),
    page("glandbolts","Gland screws","torque","Tighten the gland screws.","The gland closes over the gasket"),
    page("guide","Guide bush","drift","Drive the bush to the stop.","The bronze ring clears the rod"),
    page("pack","Rod cup","press","Seat the cup and wiper.","The black lip runs on the rod"),
    page("ports","Head swivels","thread","Tighten both short swivels.","The collars turn independently"),
    page("lines","Hose coils","hang","Hang both oil lines on the comb.","Two coils ride on the rack"),
    page("tails","Tray swivels","rack","Park both long swivels beside the hose coils.","Two long tails face the coils"),
    page("lift","Ram sling","hoist","Lift the ram onto the cart.","The pivot holes line up","mast","carry",55),
    page("jaws","Ball socket","close","Close both jaws over the ball pin.","The socket traps the rod head","mast"),
    page("jawbolts","Socket screws","torque","Tighten the four socket screws.","Four heads disappear into the jaw","mast"),
    # Both wrist pivots on wrist page 28 must be tight before this transfer.
    page("plug","Tray ports","thread","Tighten the long swivels in the tray.",
         "Both seats on the tray close","mast","move",22),
    page("feed","Oil lines","cut and plug","Cut and connect both oil lines.",
         "Both collets close on each line","mast","move",36),
]
# The drawing separates the piston, barrel, glands and socket from the hose rack.
for q in P:
    q.apart={
        "AR-511":(-.40,0,.11),"AR-512":(-.40,0,-.12),
        "AR-513@rod":(-.40,0,.061),"AR-514":(-.40,0,0),"AR-513@rear":(-.40,0,-.060),
        "AR-515":O,"AR-516@head":(0,0,-.09),"AR-516@gland":(0,0,.08),
        "AR-517":(0,0,-.20),"L-08035@head":(0,0,-.30),
        "AR-518@far":(0,-.16,-.20),"AR-518@near":(0,.275,-.20),
        "AR-519":(0,.138,-.20),"AR-520":(0,0,.16),
        "L-08035@gland":(0,0,.26),"AR-521":(0,0,.32),
        "AR-522":(0,0,.38),"AR-523":(0,0,.44),
        "AR-524":(.39,0,-.21),"AR-525":(.22,0,0),"AR-526":O,
        "AR-527-A":(-.40,.165,.11),"AR-527-B":(-.40,-.165,.11),
        "H-08050@jaw":(-.40,-.31,.11),
    }[q.pn]
SUB=Sub("wram","Wrist ram",(511,539),(-.13,.61,-.18,.18,-.05,1.04),pages,P,units=2,
        fits=FITS,view=(23,18),moves=[("Stroke",ROD,lambda u:(0,0,(HIGH-LOW)*u))])

def fluids():
    """Trace both routes in half-millimetre steps. At either stop the chambers are 1 mm deep."""
    head=[p.placed[0] for p in P if p.page in ("head","gland","barrel")]
    center=(0,.093,.108)
    for path in ([(0,-.093,.108),(0,-.093,.109),(0,-.061,.109),(0,-.061,.1115)],
                 [center,(0,.093,.637),(0,.061,.637),(0,.061,.6345)]):
        for a,b in zip(path,path[1:]):
            n=math.ceil(math.dist(a,b)/.0005)
            for k in range(n+1):
                t=add(a,scale(sub(b,a),k/n))
                assert max(g.depth(t) for g in head)<=1e-9, t
    assert shell.placed[0].depth((0,-.093,.150))>.001
    seals={p.pn:p.placed[0] for p in P if p.page=="pack"}
    assert seals["AR-522"].depth((.0355,0,.639))<0
    assert seals["AR-523"].depth((.0355,0,.643))>0
    for i in range(101):
        h=.112+(HIGH-LOW)*i/100
        assert h>.1115 and h+.012<.6345
        # The two sealing lips touch the bore and the rod through the stroke.
        assert P[3].placed[0].depth((.0699,0,h+.006),(0,0,h-.112))>0
        assert P[0].placed[0].depth((.0319,0,.640),(0,0,h-.112))>0
    print("  Two oil routes, 101 piston positions and both 1 mm end pockets.")

def level(flex,side):
    """The most either ram has to pull, in kN, when the arm is held so that the hand is level with this bend of the
    wrist. The hand weighs 1.23 t with its middle 0.76 m past the wrist. Friction, pressure and jerks are left out."""
    h=.001; middle=lambda f,s: wrist.shifted(wrist.bend(f,s),(0,0,-5.6-.76))
    long=lambda f,s: [math.dist(a,b) for a,b,_,_ in wrist.axes(0,f,s)]
    turn=2*math.radians(h)
    go=[((flex+h,side),(flex-h,side)),((flex,side+h),(flex,side-h))]      # the hand's two ways to bend
    d=[[(x-y)/turn for x,y in zip(long(*p),long(*q))] for p,q in go]       # how fast each ram grows with each
    m=[[(x-y)/turn for x,y in zip(middle(*p),middle(*q))] for p,q in go]   # and where the hand's middle goes
    det=d[0][0]*d[1][1]-d[0][1]*d[1][0]
    pulls=([(d[1][1]*a-d[0][1]*b)/det for a,b in zip(*m)],[(d[0][0]*b-d[1][0]*a)/det for a,b in zip(*m)])
    return max(1230*9.81/1000*math.hypot(*v) for v in pulls)

def check_grip(pieces=None, swing=math.radians(66.70), pin=None):
    """Measure on the solids how the closed jaws hold the ball against a pull, and what the wedge does to the screws."""
    pieces = P if pieces is None else pieces
    jaws=[q for p in pieces if p.pn.startswith("AR-527") for q in p.placed]
    screws=[q.off for p in pieces if p.pn=="H-08050@jaw" for q in p.placed]
    solid=lambda r,z: max(q.depth((r*math.cos(1),r*math.sin(1),z)) for q in jaws)>0
    step=.00001
    deep=max(k for k in range(1,2000) if solid(.056,LOW+k*step))*step
    edge=next(r*step for r in range(4500,6000) if solid(r*step,LOW+deep-step))
    capture=.050-edge
    reach=math.sqrt(.050**2-edge**2)               # where the ball meets the mouth's edge
    play,wedge=deep-reach,reach/edge
    # The stud at its furthest swing, against the edge of the mouth.
    stud=next(q for p in (pin or wrist.SUB.pieces) if p.pn=="AR-476" for q in p.placed)
    along=max(.0525,edge*math.sin(swing)+deep*math.cos(swing))      # past the ball itself
    stem=max(k for k in range(1,2000)
             if stud.depth(add(FOOT,add(scale(wrist.STUD,-along),scale(Y,k*step))))>0)*step
    gap=edge*math.cos(swing)-deep*math.sin(swing)-stem
    # With the wrist straight one ram pulls on a 0.36 m arm. Bent, the arm gets shorter.
    pull=level(0,0)
    one=max(level(f,s) for f,s in ((45,0),(-45,0),(0,45),(0,-45)))
    both=max(level(f,s) for f in range(-45,46,15) for s in range(-45,46,15))
    press=pull*1000/(math.pi*(reach*1000)**2)
    apart=pull/(math.pi*wedge)                     # kN on each jaw, greased and with no help from friction
    # The jaws pry open about their back edge. Each screw takes its share by its distance from there.
    arms=[z-.895 for _,_,z in screws]
    each=apart*(LOW+reach-.895)*max(arms)/sum(v*v for v in arms)
    proof=36.6*.970                                # M8, class 12.9
    print(f"  Jaw mouth {deep*1000:.1f} past the middle, ball held by {capture*1000:.2f}, end play {play*1000:.2f}, "
          f"stud {gap*1000:.2f} clear at {math.degrees(swing):.1f}°.")
    print(f"  Straight wrist only: a level hand pulls {pull:.1f} kN: {press:.0f} MPa on the lip, {each:.0f} of {proof:.0f} kN in each front screw.")
    print(f"  NOT held by these sums: up to {one:.0f} kN bent 45° one way, {both:.0f} kN bent both ways. The front screws reach proof at {pull*proof/each:.0f} kN.")
    assert capture>=.0008, f"Ball held by only {capture*1000:.2f} mm"
    assert play<=.00035, f"Ball slides {play*1000:.1f} mm before the lip holds it"
    assert gap>=.0005, f"Stud {gap*1000:.2f} mm from the mouth at full swing"
    assert press<=100 and each<=.75*proof, (press,each)
    # The jaws may roll, and the folds of AR-480 come within 5 mm of them: check_boot in wrist.py.
    assert max(math.hypot(x,y) for q in jaws for a in q.piece.add for f in a.faces for x,y,_ in f[1])<=.0601


def check_closed(pieces=None):
    """The modelling tool builds from the faces, so every solid and every hole has to be shut."""
    bad=[p.pn for p in (P if pieces is None else pieces) if not all(wrist.closed(s) for s in p.add+p.cut)]
    assert not bad,f"Open solid, some edge has only one face: {', '.join(bad)}"

def verify():
    check_closed()
    errors={}
    def check(placed,near,tag,offset=O,budget=130):
        for q in placed:
            for g in near:
                if (q.key,g.key) not in errors:
                    v=meet(q,g,offset,budget)
                    if v: errors[q.key,g.key]=(tag,round(v*1000,3))
    fluids()
    # End-plate tools run straight in while both ports are bare.
    body=[q for q in LOCAL if q.piece.page not in ("ports","jaws","jawbolts")]
    for key,s in (("L-08035@head",-1),("L-08035@gland",1)):
        for q in body:
            if q.key!=key: continue
            tip=q.put((0,0,.1004 if s<0 else .6456))
            check([_Wall(rod(tip,scale(Z,s),.180,.004),"driver")],body,key)
    home=[q for q in wrist.moving(0,0,0) if q.key not in ("AR-477","AR-479","AR-480")]
    # Check each ram arriving second. This covers both independent orders.
    sets=[list(group(*axes)) for axes in wrist.axes(0,0,0)]
    allrams=sets[0]+sets[1]
    for n,qs in enumerate(sets):
        fixed=home+sets[1-n]
        bare=[q for q in qs if q.piece.page not in ("jaws","jawbolts")]
        # Lower just outside the fork to stay inside the fixed cooler.
        path=([(0,-.01*j,0) for j in range(40,-1,-1)] if n else
              [(.083,.01*j,0) for j in range(80,-1,-1)]+[(.001*j,0,0) for j in range(82,-1,-1)])
        for offset in path:
            check(bare,fixed,"cart",offset)
        near=fixed+bare
        for q in qs:
            if q.piece.page not in ("jaws","jawbolts"): continue
            for j in range(33):
                check([q],near,"jaws",scale(q.turn(q.piece.way[0]),j/32))
            near.append(q)
            if q.piece.page=="jawbolts":
                tip=q.put((0,-.033,0))
                check([_Wall(rod(tip,q.turn((0,-1,0)),.18,.004),"jaw driver")],
                      near,"jaw tool")
    for q in wrist.moving(0,0,0):
        if q.key!="AR-477": continue
        for j in range(31):
            check([q],allrams,"pivot",scale(q.turn(q.piece.way[0]),j/30))
        tip=q.put((.440,-.060,-4.35))
        check([_Wall(rod(tip,q.turn((0,-1,0)),.16,.009),"pin driver")],
              allrams+home,"pivot tool")
    print("  Bench drivers, both cart orders, split jaws, four screws per jaw pair and both upper pins.")
    # Twist turns the whole spider. Only parts upstream of the spider stay still.
    spans=[]
    upper=[]
    lower=[]
    for f in range(-45,46,9):
        for s in range(-45,46,9):
            tag=(f,s)
            near=[q for q in wrist.moving(0,f,s) if q.key!="AR-480"]
            for ax in wrist.axes(0,f,s):
                a,b,u,v=ax
                d=_unit(sub(a,b))
                spans.append(math.dist(a,b))
                upper.append(abs(math.asin(_dot(d,u))))
                lower.append(math.acos(_dot(d,v)))
                qs=list(group(*ax))
                check(qs,near,tag)
                ballpin=[q for q in qs if q.key=="AR-519"]
                check(ballpin,[q for q in qs if q.piece.page in ("head","bearing")
                               and q.key!="AR-519"],tag)
                near+=qs
    assert min(spans)>=LOW and max(spans)<=HIGH
    check_grip(swing=max(lower))
    assert .040*math.sin(max(upper))+.016*math.cos(max(upper))<.028
    for t in range(-45,46,5):
        fixed=[q for q in wrist.moving(t,0,0) if hasattr(q,"piece") and q.piece.page in wrist.FIXED]
        check(moving(t,0,0),fixed,("twist",t))
    print(f"  {len(spans)} spans {min(spans):.6f} to {max(spans):.6f} m, "
          f"eye {math.degrees(max(upper)):.2f}°, ball {math.degrees(max(lower)):.2f}°, 19 twists.")
    assert not errors,errors

if __name__=="__main__":
    if not kit.ONLY: verify()
    kit.main(SUB)
