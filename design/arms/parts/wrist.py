"""Forearm twist and ball joint. Metres (out, forward, -down). Run wrist.py draw."""
import math
import sys
import kit
from kit import (Page, Piece, Sub, ball, box, prism, rod, turned, meet, _mv, _mm,
                 _dot, _unit, _Wall)

O, X, Y, Z = (0,0,0), (1,0,0), (0,1,0), (0,0,1)
B = (0,0,-5.60)
PAIR = (2,O,Z,-90)
def add(a,b): return tuple(x+y for x,y in zip(a,b))
def sub(a,b): return tuple(x-y for x,y in zip(a,b))
def scale(a,n): return tuple(x*n for x in a)
def spin(a): return turned(O,Z,a)[0]
def radial(r,a,t): return _mv(spin(a),(r,0,-t))
def circle(r,a,t,n): return [radial(r,a+i*360/n,t) for i in range(n)]
def tube(t,h,r,bore=0): return rod((0,0,-t),Z,h,r,bore,m=32)
def frame(R): return (R,sub(B,_mv(R,B)))
def bend(flex,side): return _mm(turned(O,X,flex)[0],turned(O,Y,side)[0])
def shifted(R,p): return add(B,_mv(R,sub(p,B)))

OIL = [radial(.16,a,4.25) for a in (210,240)]
TOP = (.44,0,-4.35)
FOOT = (.36,0,-5.60)
STUD = _mv(turned(O,Y,13)[0],Z)
def axes(twist,flex,side):
    """Upper and lower centres, upper pin direction, lower stud axis towards ball."""
    for az in (0,-90):
        A = spin(az+twist)
        R = _mm(spin(twist),_mm(bend(flex,side),spin(az)))
        yield _mv(A,TOP),shifted(R,FOOT),_mv(A,Y),_mv(R,STUD)

# The wrist boot's outer face, from its foot on the hand flange to its top edge: radius and height above the foot.
# Five folds stand 35 out over valleys at 430. The lowest and the highest run keep 6: AR-747 is bonded round the highest.
FOLD, WALL = .035, .003                   # how deep a fold is, how thick the rubber
FOLDS = [(r,.0225*j) for j,r in enumerate([.430,.424]+[.430+FOLD,.430]*4+[.430+FOLD,.424,.430])]
FLAT = sum(math.dist(p,q) for p,q in zip(FOLDS,FOLDS[1:]))         # its length with every fold pulled flat
SLEEVE, SEATED, GROOVE = .570, .170, .738 # radius of the bulge round the wrist's ball, how far below it the first fold starts (t 5.770), and how far above it the withdrawn cuff's groove
def behind(line,t):
    """The inner face of a sheet t thick, from its outer face: t behind every run, and flat t behind the tip of a valley."""
    runs=[]
    for (a,h),(b,k) in zip(line,line[1:]):
        m=(b-a)/(k-h)
        runs.append((a-m*h-t*math.hypot(1,m),m))
    out=[(runs[0][0]+runs[0][1]*line[0][1],line[0][1])]
    for (r,_),(c,m),(d,n) in zip(line[1:],runs,runs[1:]):
        if m<0<n: out+=[(r-t,(r-t-c)/m),(r-t,(r-t-d)/n)]
        else: out.append((c+m*(d-c)/(m-n),(d-c)/(m-n)))
    return out+[(runs[-1][0]+runs[-1][1]*line[-1][1],line[-1][1])]
def spun(line,z,m=48):
    """A ring about the arm's axis from one closed outline, points (radius, height above z). `spec` says the same to the modelling tool, models/tools/solids.py."""
    lo,hi=(tuple(f(p[i] for p in line) for i in (0,1)) for f in (min,max))
    sides=[(a,h,b-a,k-h,(b-a)**2+(k-h)**2) for (a,h),(b,k) in zip(line,line[1:]+line[:1])]
    def depth(p):
        r,h=math.hypot(p[0],p[1]),p[2]-z
        off=max(lo[0]-r,r-hi[0],lo[1]-h,h-hi[1])
        if off>0: return -off
        near,within=9,False
        for a,k,u,v,n in sides:
            w=min(1,max(0,((r-a)*u+(h-k)*v)/n))
            near=min(near,math.hypot(r-a-w*u,h-k-w*v))
            if (k>h)!=(k+v>h) and r<a+u*(h-k)/v: within=not within
        return near if within else -near
    at=lambda i,p:(p[0]*math.cos(2*math.pi*i/m),p[0]*math.sin(2*math.pi*i/m),p[1]+z)
    s=kit.Shape((-hi[0],-hi[0],lo[1]+z),(hi[0],hi[0],hi[1]+z),depth,
        [("soft",[at(i,p),at(i+1,p),at(i+1,q),at(i,q)]) for p,q in zip(line,line[1:]+line[:1]) for i in range(m)])
    s.spec=("turn",(0,0,z),Z,[(h,r) for r,h in line],0)
    return s
def boot(folds=FOLDS,t=WALL):
    """At rest, as it is moulded and as the split form holds it: one closed solid. A band 10 high under the folds,
    a disc 3 thick in to the hand flange and a lip 4 thick over its rim, which ends at t 5.800."""
    return [spun([(.224,-.030),(.224,-.013),(.430,-.013)]+list(folds)+behind(folds,t)[::-1]+
        [(.427,-.0004),(.427,-.010),(.220,-.010),(.220,-.030)],-5.77)]
def drawn(flex,side,azimuth):
    """The way the rubber takes on one side of the wrist with the cuff withdrawn 580: from the boot's foot out over its own plane,
    then round the bulge and up to the cuff's groove, or straight across where the hand leans towards that side.
    Returns how long it is, and a function: the point so far along it from the middle of the ball, and the direction of the inner face."""
    # The rim turns freely in its groove, so only the lean counts, not the twist that comes with it.
    n=_mv(bend(flex,side),Z)
    R=turned(O,(-n[1],n[0],0),math.degrees(math.acos(min(1,n[2]))))[0] if n[2]<1-1e-9 else kit.I3
    u=radial(1,azimuth,0); out=_mv(R,u); up=_mv(R,Z)
    face=math.sqrt(SLEEVE**2-SEATED**2); level=face-.430
    foot,edge=(add(scale(out,r),scale(up,-SEATED)) for r in (.430,face))
    if edge[2]<0:
        arc=SLEEVE*math.acos(min(1,_dot(edge,u)/SLEEVE))
        e=_unit(edge); on=_unit(sub(u,scale(e,_dot(e,u))))
        def at(d):
            if d<=level: return add(foot,scale(out,d)),up
            a=(d-level)/SLEEVE
            if d-level<=arc:
                e_=add(scale(e,math.cos(a)),scale(on,math.sin(a)))
                return scale(e_,SLEEVE),scale(e_,-1)
            return add(scale(u,SLEEVE),(0,0,d-level-arc)),scale(u,-1)
        return level+arc+GROOVE,at
    end=add(scale(u,SLEEVE),(0,0,GROOVE)); c=_unit(sub(end,edge)); away=_unit(sub(up,scale(c,_dot(c,up))))
    return level+math.dist(edge,end),lambda d:(add(foot,scale(out,d)),up) if d<=level else (add(edge,scale(c,d-level)),away)

def half_ring(r,i,t,h):
    """Positive x half of a turned ring, including the two sawn faces."""
    def pt(a,s,z): return (math.cos(a)*s,math.sin(a)*s,z)
    faces = []
    for k in range(24):
        a,b = (math.pi*j/24 for j in (k-12,k-11))
        A,D = [[pt(j,s,z) for s,z in ((i,-t),(r,-t),(r,h-t),(i,h-t))] for j in (a,b)]
        faces.extend(('soft',[A[j-1],A[j],D[j],D[j-1]]) for j in range(4))
        if k==0: faces.append(A)
        if k==23: faces.append(D)
    g = tube(t,h,r,i)
    return kit.Shape((0,-r,-t),(r,r,h-t),lambda p:min(p[0],g.depth(p)),faces)

def lead(R):
    # Split the bend between ball and socket. Pay the extra length from a
    # bow held between the two neck guides, leaving the crimps unloaded.
    guide=(0,0,-5.330)
    knee=add(B,scale(_unit(add(Z,_mv(R,Z))),.130))
    spare=.538-(math.dist(guide,knee)-.140)
    bow=math.sqrt((spare/2)**2-.25**2)
    return kit.pipe([(0,0,-4.250),(0,0,-4.600),(bow,0,-4.850),(0,0,-5.100),
                     guide,knee,B,shifted(R,(0,0,-5.774))],.008)

def build():
    ps=[]
    def part(n,name,page,solids,job,joint,holds,way=(0,0,-.25),**kw):
        pn = f"AR-{n}" if isinstance(n,int) else n
        p=Piece(pn,name,page,solids,job,joint,holds,[way],**kw)
        ps.append(p)
        return p
    def screws(tag,page,points,dia,length,job,clear=(),tap=None,around=None,recess=0):
        """Bores belong to one unrotated copy of a host, tap may be common to both."""
        n,r = length/1000,dia/2000
        for p in points:
            for body in clear: body.cut.append(rod(add(p,(0,0,-.001)),Z,n+.003,r*1.1))
            if recess: clear[0].cut.append(rod(p,(0,0,-1),recess+.002,r*1.65))
            if tap:
                for a in ([0,-90] if around==PAIR else [0]):
                    tap.cut.append(rod(_mv(spin(a),p),Z,n+.002,r))
        p=points[0]
        prefix="C" if dia==12 and length in (30,40,50) else "H"
        return part(f"{prefix}-{dia:02d}{length:03d}@{tag}",f"Screw M{dia}×{length}",page,
            [rod(p,Z,n,r,m=10),rod(p,(0,0,-1),2*r,1.5*r,m=12)],job,
            f"M{dia} thread","First thread",(0,0,-n-.035),around=around,
            at=[sub(q,p) for q in points],carry="pocket",tool="torque wrench",mat="yellow")
    # Plate, double-ended oil ferrules, passage into either side of the dam.
    part(462,"Oil ferrule","oil",[rod(add(OIL[0],(0,0,-.020)),Z,.038,.011,.006)],
        "Feeds a vane chamber","Push into frame port","Spring seal",around=(2,O,Z,30),
        carry="pocket",mat="brass",made="brass")
    plate=part(461,"Twist plate","plate",[tube(4.270,.020,.435,.080)],
        "Closes the frame and forms the top of the vane chamber","Twelve frame screws",
        "Mast cart pads",made="aluminium",carry="two-hand",apart=(0,0,.60),
        cut=[rod(add(p,(0,0,-.021)),Z,.022,.0112) for p in OIL])
    screws("frame","bolt",circle(.40,0,4.270,12),16,45,"Clamp the twist plate",[plate])
    plate.cut.extend([tube(4.270,.003,.222,.216),tube(4.270,.003,.124,.118)])
    part(481,"Gallery seal","seals",[tube(4.270,.003,.222,.216)],
        "Keeps oil inside the housing","Press into plate groove","Grease in groove",
        mat="rubber",made="nitrile rubber")
    part(482,"Rotor face seal","seals",[tube(4.270,.003,.124,.118)],
        "Keeps oil out of the cable passage","Press into plate groove","Grease in groove",
        mat="ivory",made="white PTFE plastic")
    housing=part(463,"Vane housing","shell",[tube(4.310,.040,.255,.20)],
        "Seals the outer wall","Through screws in the gland","Cart centring fingers",
        made="aluminium",carry="two-hand",apart=(0,0,.43))
    housing.cut.append(tube(4.310,.003,.222,.216))
    # Hard stops touch the side of the travelling vane at +/-45 degrees.
    stops=[(.185,-.017,-4.310),(-.017,.185,-4.310)]
    part(464,"Stop dowel","shell",[rod(stops[0],Z,.055,.008)],
        "Limits twist to 45 degrees","Press in the plate","Pilot bore",at=[O,sub(*stops[::-1])],
        tool="drift",carry="pocket",mat="steel")
    plate.cut.extend(rod(p,Z,.056,.008) for p in stops)
    dam=part(465,"Oil divider","dam",kit._put([box(.136,.200,-.009,.009,-4.310,-4.270)],turned(O,Z,225)),
        "Keeps the two feeds apart","Two recessed screws","Cart fork against housing",mat="dark")
    dam.cut.append(tube(4.315,.050,.210,.200))
    screws("dam","dam",[radial(r,225,4.304) for r in (.150,.184)],6,48,
           "Seal the stationary divider",[dam],plate,recess=.006)
    part("AR-481@lower","Gallery seal","seam",[tube(4.310,.003,.222,.216)],
        "Keeps oil inside the housing","Press into housing groove","Grease in groove",
        mat="rubber",made="nitrile rubber")
    sleeve=part(466,"Rotor","rotor",[tube(4.310,.040,.136,.080),tube(4.352,.042,.116,.080)],
        "Turns the cage and carries its thrust","Shoulder captured by gland","Cart mandrel",
        cut=kit._put([box(.122,.145,-.009,.009,-4.311,-4.269)],turned(O,Z,45)),
        made="titanium",mat="steel",carry="two-hand",apart=(.40,0,.32))
    vane=part(467,"Drive vane","key",kit._put([box(.122,.200,-.009,.009,-4.310,-4.270)],turned(O,Z,45)),
        "Oil pushes the rotor round","Tongue in rotor","Key slot",mat="brass",made="bronze")
    vane.cut.append(tube(4.315,.050,.210,.200))
    part(468,"Thrust liner","liner",[tube(4.314,.004,.136,.116)],
        "Takes the pull of the cage","Rebate in the gland","Oil film on rotor",
        made="bronze",mat="brass")
    gland=part(469,"Gland","gland",[tube(4.334,.024,.255,.116)],
        "Traps the rotor shoulder","Twelve screws into twist plate","Cart mandrel",
        cut=[tube(4.314,.005,.136)],made="aluminium",carry="two-hand",apart=(0,0,.25))
    gland.cut.append(tube(4.334,.007,.125,.116))
    part(483,"Shaft seal","clamp",[tube(4.334,.007,.125,.116)],
        "Wipes the rotating sleeve","Press into gland","Pilot on rotor",
        tool="drift",mat="rubber",made="nitrile rubber")
    screws("gland","clamp",circle(.235,15,4.334,12),12,80,
        "Close the oil chamber",[gland,housing],plate)
    # Forks forged with the spider. Pins are installed after the two rams arrive.
    fork=[box(.170,.393,-.052,.052,-4.39,-4.352)]
    for y in (-.052,.028):
        fork.extend([box(.340,.440,y,y+.024,-4.39,-4.310),rod((.44,y,-4.35),Y,.024,.040)])
    bore=[rod((.44,-.055,-4.35),Y,.089,.0202),rod((.44,.034,-4.35),Y,.020,.020)]
    quarter=turned(O,Z,-90)
    spider=part(470,"Fork spider","forks",[tube(4.390,.038,.220,.080)]+fork+kit._put(fork,quarter),
        "Carries the upper ram pins and neck","Ten screws into rotor","Mast cart",
        cut=bore+kit._put(bore,quarter),made="titanium",carry="two-hand",apart=(0,0,.075))
    screws("rotor","lock",circle(.100,0,4.390,10),12,65,
        "Lock the spider to the rotor",[spider],sleeve)
    neck=part(471,"Hollow neck","neck",[tube(4.414,.024,.220,.126),tube(5.470,1.056,.180,.165),
        tube(5.495,.025,.180,.112)],"Supports the socket and shields the cable",
        "Eight screws to spider","Cart cradle",made="aluminium",carry="crane",mat="dark",apart=(0,0,-.08))
    # Fasteners come up outside the tube. A deep socket clears the outer wall.
    screws("neck","neckbolts",circle(.200,22.5,4.414,8),12,50,
        "Join the neck to the cage",[neck],spider)
    # A single forging carries the hand. The annular slot follows the two
    # fixed keys in the ball frame. Limit it to two arcs about the equator.
    ring=rod((0,-.0082,-5.60),Y,.0164,.128,.104)
    def slot(s,n=40):
        """One of the two, closed all round: the ring from its cut 61 beside the middle outwards."""
        pt=lambda r,i,y:(s*r*math.cos(k:=math.acos(.061/r)*(2*i/n-1)),y,-5.60+r*math.sin(k))
        row=[[pt(.128,i,-.0082),pt(.128,i,.0082),pt(.104,i,.0082),pt(.104,i,-.0082)] for i in range(n+1)]
        tall=math.sqrt(.128**2-.061**2)
        return kit.Shape((min(s*.061,s*.128),-.0082,-5.60-tall),(max(s*.061,s*.128),.0082,-5.60+tall),
            lambda p:min(ring.depth(p),s*p[0]-.061),
            [row[0],row[-1]]+[("soft",[a[j-1],a[j],b[j],b[j-1]]) for a,b in zip(row,row[1:]) for j in range(4)])
    hand=part(472,"Wrist ball","ball",[ball(B,.122),tube(5.765,.056,.038),tube(5.80,.035,.220)],
        "Carries the palm and both lower pins","Split socket and guide keys","Cart V block",
        cut=[tube(5.801,.350,.030),rod(B,Z,.13,.016,r2=.091),slot(1),slot(-1)]+
            [rod(p,Z,.031,.008) for p in circle(.18,22.5,5.801,8)],
        mat="steel",made="titanium",carry="crane",apart=(0,0,-.56))
    halves=(2,O,Z)
    cup=part(473,"Socket half","cup",[half_ring(.155,.104,5.616,.121)],
        "Retains the ball below its equator","Four screws to neck","Cart side jaw",
        (.28,0,0),around=halves,cut=[ball(B,.1223),rod((.105,0,-5.60),X,.055,.008)],
        made="bronze",mat="brass",carry="two-hand",apart=(.415,0,-.12))
    part(474,"Guide key","pins",[rod((.108,0,-5.60),X,.047,.008),
        rod((.155,0,-5.60),X,.008,.012)],"Stops the ball rolling in the socket",
        "Thread into socket to shoulder","Guide drilling",(.10,0,0),
        around=halves,tool="hex key",carry="pocket",mat="yellow",apart=(.49,0,-.12))
    # Each group takes the same four screws. Tap the neck above both halves.
    seats=circle(.139,22.5,5.616,8)
    cup.cut.extend(rod(p,Z,.122,.0055) for p in seats if p[0]>0)
    neck.cut.extend(rod(p,Z,.137,.005) for p in seats)
    tie=screws("cup","close",seats[:1],10,135,"Retain the split socket",around=(8,O,Z))
    tie.way=[radial(.092,22.5,.138),(0,0,-.138),O]
    # The stud leans in toward the neck so one pattern works in both positions.
    boss=add(FOOT,scale(STUD,-.095))
    arm=part(475,"Ram foot","feet",[box(.145,.388,-.044,.044,-5.765,-5.739),
        prism([(.205,-5.739),(.388,-5.739),(.378,-5.704),(.296,-5.704)],"y",-.043,.043),
        rod(boss,scale(STUD,-1),.046,.040)],
        "Brings ram thrust into the hand flange","Four recessed M10 screws",
        "Cart jaw",(.32,0,0),around=PAIR,made="titanium",
        cut=[rod(add(boss,scale(STUD,.001)),scale(STUD,-1),.038,.012)],
        apart=(.16,0,-.56))
    # The same plate has two clearance patterns. All heads finish flush.
    feet=[(x,y,-5.790) for x in (.159,.200) for y in (-.024,.024)]
    for az in (0,-90):
        for p in feet:
            q=_mv(spin(az),p)
            hand.cut.extend([rod(q,Z,.026,.0055),rod(q,(0,0,-1),.011,.00825)])
    arm.cut.extend(rod(p,Z,.047,.005) for p in feet)
    screws("foot","feetbolts",feet,10,45,"Clamp the ram feet",around=PAIR).apart=(.26,0,-.68)
    # The neck is as thin as the core of the M24 thread. That costs nothing in a
    # straight pull only: bent sideways it carries 58 % of what 24 mm would. The
    # thin neck lets the ram's jaws reach further round the ball.
    down=scale(STUD,-1)
    part(476,"Ball pin","stud",[ball(FOOT,.050),rod(FOOT,down,.056,.010),
        rod(add(FOOT,scale(down,.056)),down,.004,.010,r2=.012),
        rod(add(FOOT,scale(down,.060)),down,.070,.012),
        rod(add(boss,scale(STUD,.008)),scale(STUD,-1),.008,.018)],
        "Lets a lower rod end swing on two axes","M24 thread to shoulder","First thread",
        scale(STUD,.125),around=PAIR,mat="steel",tool="open spanner",apart=(.16,0,-.39))
    part(477,"Upper pivot","axles",[rod((.44,-.052,-4.35),Y,.104,.020),
        rod((.44,-.060,-4.35),Y,.008,.030)],"Holds the ram eye in its fork",
        "Last 18 mm thread into far cheek","First cheek bore",(0,-.145,0),
        around=PAIR,tool="hex key",mat="steel",apart=(.20,-.16,.08))
    part(478,"Hand lead","lead",lead(kit.I3),
        "Carries hand power and signals","Crimp both ends in place","Draw cord",
        made="copper",mat="copper",way=(0,0,-1.55),apart=(-.65,0,0))
    part(479,"Jumper socket","wire",[tube(5.800,.026,.030)],
        "Presents the hand connection","Press into flange after crimp","Cable end",
        made="plastic",mat="green",ready="Potted spring contacts inside the sleeve",
        carry="pocket",apart=(0,0,-.63))
    part(480,"Wrist boot","boot",boot(),
        "Keeps grit off the rod ends","Lower lip stretched over the hand flange, top fold bonded inside AR-747",
        "Cart hoop",(0,0,-.34),made="rubber",mat="rubber",carry="two-hand",apart=(.97,0,-.54))
    # Spread the two sets of seals and the bolt circles alongside the
    # hollow neck so the small pieces remain visible in the exploded view.
    # Drawing offsets only. Retain the radial spacing of the paired parts.
    layout={
        "AR-461":(0,.85), "AR-463":(0,.56), "AR-469":(0,.30),
        "AR-464":(-.78,.61), "AR-465":(-1.18,.59), "H-06048@dam":(-1.18,.47),
        "AR-466":(-.76,.38), "AR-467":(-1.08,.34), "AR-468":(-.94,.16),
        "AR-481":(.93,.78), "AR-481@lower":(.93,.54),
        "AR-482":(.93,.33), "AR-483":(.93,.14),
        "H-16045@frame":(-.97,.89), "H-12080@gland":(.82,-.15),
        "H-12065@rotor":(.82,-.38), "C-12050@neck":(.82,-.60),
        "AR-478":(1.23,-.88), "AR-480":(-1.1,-1.76),
        "AR-472":(0,-1.94), "AR-479":(0,-2.22),
    }
    for p in ps:
        if p.pn not in layout: continue
        x,y=layout[p.pn]
        centre=tuple((min(q.lo[i] for q in p.placed)+max(q.hi[i] for q in p.placed))/2
                     for i in range(3))
        p.apart=sub(add((0,0,-4.35+y/.951),_mv(spin(-35),(-x,0,0))),centre)
    return ps

def pg(key,title,control,tell,see,kind="build",extra=0):
    return Page(key,title,control,"mast",tell,see,kind=kind,extra=extra)

PAGES=[
    pg("oil","Oil feeds","plug","Seat both oil ferrules.","Two brass rings in the frame"),
    pg("plate","Frame flange","slide","Seat the twist plate.","Two feeds level with the plate"),
    pg("bolt","Flange screws","torque","Tighten the twelve flange screws.","A clear centre bore"),
    pg("seals","Face seals","bed","Bed both seals in grease.","A black ring round a white one"),
    pg("shell","Vane housing","press","Centre the housing and press in the stops.","Two steel pins inside the drum"),
    pg("dam","Oil divider","screw","Screw the divider between the ports.","A feed on either side"),
    pg("seam","Housing seal","press","Press the seal into the housing.","A dark circle surrounds the stops"),
    pg("rotor","Rotor","slide","Seat the rotor against the plate.","An open keyway opposite the divider"),
    pg("key","Vane","key","Fit the drive vane.","The vane bridges the channel"),
    pg("swing","First turn","turn","Turn the rotor to both stops.","The vane covers a quarter circle","test",18),
    pg("liner","Thrust liner","oil","Oil and seat the thrust liner.","A bronze rim on the shoulder"),
    pg("gland","Gland","slide","Seat the gland over the rotor.","The liner disappears into the rebate"),
    pg("clamp","Gland screws","drift and torque","Press in the shaft seal and tighten the gland screws.","The rotor still turns"),
    pg("forks","Fork spider","index","Line up the two forks.","One fork points down on the mast"),
    pg("lock","Spider screws","tighten","Bolt the spider to the rotor.","Both forks follow the vane"),
    pg("neck","Neck","crane","Seat the hollow neck.","A clear passage through the wrist"),
    pg("neckbolts","Neck flange","torque","Tighten the neck screws.","Eight heads around the neck"),
    pg("lead","Hand lead","draw","Feed the cable through the neck.","A bow remains inside the neck"),
    pg("ball","Wrist ball","centre","Centre the wrist ball on the cart.","Both curved slots face out"),
    pg("cup","Split socket","clamp","Bring both socket halves together.","The seam closes around the ball"),
    pg("pins","Guide keys","wind","Wind both keys into the guides.","Both shoulders touch the socket"),
    pg("close","Socket screws","torque","Bolt the socket to the neck.","All eight screws pull tight"),
    pg("feet","Ram feet","slide","Seat both feet against the flange.","Two angled seats face the forks"),
    pg("feetbolts","Foot screws","recess","Tighten all eight foot screws.","The flange face stays flush"),
    pg("stud","Ball pins","wind","Screw the pins into the feet.","Two polished balls face the forks"),
    pg("sweep","Free movement","tilt","Tip the flange both ways.","The feet move but cannot spin","test",18),
    pg("rams","Wrist rams","dock","Seat both wrist rams.","Both eyes line up in the forks","carry"),
    pg("axles","Upper pivots","pin","Lock both pivots through the eyes.","Both pivot heads touch the cheeks"),
    pg("wire","Jumper socket","crimp","Crimp the lead and press in the socket.","A green socket in the flange"),
    pg("drive","First stroke","cycle","Test both wrist rams.","The two rods move independently","test",25),
    pg("boot","Wrist boot","stretch","Seat the boot on the flange.","The folds cover the ball pins"),
]
SUB=Sub("wrist","Twist cage and wrist",(461,509),(-.60,.60,-.60,.60,-5.80,-4.22),
        PAGES,build(),view=(35,18),down={"mast":(0,-1,0)})

FIXED={"seam","seals","oil","plate","bolt","shell","dam","liner","gland","clamp"}
HAND={"ball","feet","feetbolts","stud","wire"}
def placed(subassembly):
    return [q for p in subassembly.pieces for q in p.placed]

def moving(twist,flex,side):
    """Rigid parts in pose, cable paid out. The cloth is shown only at rest."""
    base=turned(O,Z,twist)
    T=frame(_mm(spin(twist),bend(flex,side)))
    for p in SUB.pieces:
        if p.page=="boot" and any((twist,flex,side)): continue
        if p.page=="lead":
            for g in lead(T[0]): yield _Wall(g,p.pn)
            continue
        for q in p.placed:
            yield q if p.page in FIXED else q.moved(T if p.page in HAND else base)

def ram_space(a,b):
    """Keep these four volumes empty for the wrist ram. Eye and fork share a pin."""
    d=_unit(sub(b,a))
    return [_Wall(rod(add(a,scale(d,.100)),d,.546,.120),"barrel"),
            _Wall(rod(add(a,scale(d,.646)),d,math.dist(a,b)-.646,.046),"rod"),
            _Wall(ball(b,.060,n=6),"lower socket"),
            _Wall(rod(a,d,.100,.014),"upper neck")]

def cuff_reach(parts,poses):
    """Cylinder samples: clip each vertical generator to each local box,
    then walk down to actual material. Include both faces of the annulus.
    """
    high=.100
    witness=None
    xy=[radial(r*.001,a,0) for a in range(360) for r in range(580,611,5)]
    for f,s in poses:
        R=bend(f,s)
        u=R[2]
        inv=tuple(zip(*R))
        lines=[add(B,_mv(inv,p)) for p in xy]
        for q in parts:
            cap=sum(v*(hi if v>0 else lo) for v,lo,hi in zip(u,q.lo,q.hi))-_dot(B,u)
            if cap<=high: continue
            for p in lines:
                l,h=high,cap
                for c,v,lo,hi in zip(p,u,q.lo,q.hi):
                    if abs(v)<1e-8:
                        if c<lo or c>hi: break
                    else:
                        a,b=(lo-c)/v,(hi-c)/v
                        l,h=max(l,min(a,b)),min(h,max(a,b))
                        if l>=h: break
                else:
                    while h>l:
                        if q.depth(add(p,scale(u,h)))>=-1e-8:
                            high=h
                            witness=(q.key,f,s,tuple(round(t,5) for t in shifted(R,add(p,scale(u,h)))))
                            break
                        h-=.001
    print(f"  Annulus t {5.6-high:.5f}, retract at least {high-.1:.5f} m",witness)
    return high

def travel():
    import palm
    bad=[]
    def check(tag,items,near,budget=300):
        for q in items:
            for w in near:
                v=meet(q,w,budget=budget)
                if v: bad.append(f"{tag}: {q.key} into {w.key} by {v*1000:.1f} mm")
    allparts=placed(SUB)
    base=[q for q in allparts if q.piece.page in FIXED]
    # The outer rotor thrust face is a journal, the vane meets its dowels.
    turns=[q for q in allparts if q.piece.page in {"rotor","key","forks","lock","axles"}]
    for a in range(-45,46,5):
        check(f"twist {a}",[q.moved(turned(O,Z,a)) for q in turns],base)
    print("  Twist from stop to stop, including shoulders and fork spider.")
    anchors=[p for p in allparts if p.piece.page in {"neck","neckbolts","cup","close","pins"}]
    hand=[p for p in allparts if p.piece.page in HAND]
    plate=next(p for p in hand if p.key=="AR-472")
    palm_parts=placed(palm.SUB)
    for q in palm_parts:
        check("palm fit",[q],allparts)
    for x,y in palm.BOLTS:
        for d in (X,Y,scale(X,-1),scale(Y,-1)):
            at=(x,y,-5.7701)
            assert plate.depth(add(at,scale(d,.0079)))<=0
            assert plate.depth(add(at,scale(d,.0081)))>0
        assert plate.depth((x,y,-5.769))>0
    print("  Actual palm, eight 30 mm M16 holes and seated screws.")
    # A full cuff cylinder is a diagnostic for the future shells. A witness
    # point avoids relying on a box overlap as evidence of interference.
    cuff=tube(5.50,.20,.610,.580)
    witness=None
    spans=[]
    tilts=[]
    gap=[]
    forks=[q for q in allparts if q.key=="AR-470"]
    for flex in range(-45,46,9):
        for side in range(-45,46,9):
            tag=f"flex {flex} side {side}"
            R=bend(flex,side)
            T=frame(R)
            feet=[q.moved(T) for q in hand if q.key!="AR-472"]
            check(tag,feet,anchors)
            # At the socket lip the stem occupies at most 60 + 18.2 degrees.
            # The guide pins follow an arc around Y in the ball's own frame.
            tilt=math.acos(_dot(Z,_mv(R,Z)))
            assert tilt+math.asin(.038/.122)<math.acos(.016/.122)
            guide=_mv(tuple(zip(*R)),X)
            assert abs(guide[1])<1e-8 and guide[0]*.108-.008>.061
            check(tag,[_Wall(g,"lead") for g in lead(R)[4:7]],anchors+[plate.moved(T)],150)
            pair=[]
            for a,b,u,v in axes(0,flex,side):
                spans.append(math.dist(a,b))
                d=_unit(sub(a,b))
                # 24 mm neck through a lip 6 mm beyond a 50 mm ball equator.
                lower=math.acos(_dot(d,v))
                upper=abs(math.asin(_dot(d,u)))
                tilts.append((math.degrees(lower),math.degrees(upper)))
                assert lower+math.asin(.012/.05)<math.acos(.006/.05)
                assert .040*math.sin(upper)+.016*math.cos(upper)<.028
                ram=ram_space(a,b)
                # Measure the minimum distance of the barrel and rod to the
                # neck axis, including the two ends of each finite segment.
                for s,t,r in ((.100,.646,.120),(.646,math.dist(a,b),.046)):
                    k=max(s,min(t,(a[0]*d[0]+a[1]*d[1])/(d[0]**2+d[1]**2))) if any(d[:2]) else s
                    gap.append(math.hypot(*sub(a,scale(d,k))[:2])-r-.180)
                check(tag,ram,anchors+pair,120)
                check(tag,[ram[0]],forks,120)
                # Everything above the lower socket must miss the raised feet.
                check(tag,[ram[0],ram[1]],[q for q in feet if q.key=="AR-475"],120)
                pair.extend(ram)
            if witness is None:
                for p in palm_parts:
                    if p.key!="AR-621": continue
                    crown=p.moved(T)
                    for i in range(-34,44,2):
                        for j in range(-54,48,2):
                            q=shifted(R,(i/100,j/100,-5.812))
                            if min(cuff.depth(q),crown.depth(q))>.006:
                                witness=(tag,tuple(round(x,4) for x in q))
                                break
                        if witness: break
    assert min(spans)>=1.01 and max(spans)<=1.52 and min(gap)>0
    print(f"  121 poses, 242 ram lengths {min(spans):.5f}..{max(spans):.5f} m. "
          f"Neck gap {min(gap)*1000:.1f} mm, lower and upper tilt "
          f"{max(t[0] for t in tilts):.2f} and {max(t[1] for t in tilts):.2f} degrees.")
    if witness: print("  A fixed full cuff would hit AR-621 at",witness)
    import thumb
    straight=palm_parts+placed(thumb.SUB)
    for poses in ([(45,0),(-45,0)],[(0,-45),(0,45)],[(f,s) for f in (-45,45) for s in (-45,45)]):
        assert cuff_reach(straight,poses)<.68
    # With the hand straight retract the cuff 580 mm before allowing flex.
    # A straight wrist puts every hand part at least .20 m beyond the
    # ball. The tilted plane bounds all points at the cuff radius. Twist
    # rotates this calculation around the cylinder without changing it.
    for angle,stroke in ((45,.250),(60,.580)):
        theta=math.radians(angle)
        rise=(.610*math.sin(theta)-.20)/math.cos(theta)
        assert .100+stroke-rise>.020
    # All ram centres stay within radius .44 from the twist axis.
    assert max(.44,.36)+.120 < .580
    boot=next(p for p in allparts if p.key=="AR-480")
    for a,b,u,v in axes(0,0,0):
        check("boot at rest",ram_space(a,b),[boot])
    crown=next(q for q in palm_parts if q.key=="AR-621")
    for f,s in ((-45,0),(0,-45),(-45,-45)):
        assert meet(boot,crown.moved(frame(bend(f,s))),budget=800)
    print("  Retract cuff t5.30..5.50 to 4.72..4.92 before bending. "
          "At least 20 mm inside sleeve. Boot must fold against the crown.")
    return list(dict.fromkeys(bad))

def edges_of(shape):
    """Every edge of a shape and how many of its faces meet there."""
    edges={}
    for f in shape.faces:
        ring=[tuple(round(v,6) for v in p) for p in (f[1] if f[0]=="soft" else f)]
        for e in zip(ring,ring[1:]+ring[:1]):
            if e[0]!=e[1]: edges[frozenset(e)]=edges.get(frozenset(e),0)+1
    return edges
def closed(shape):
    """Whether a shape's faces shut it in: every edge between exactly two of them."""
    return set(edges_of(shape).values())=={2}
def skins(part, step=.00125):
    """The boot as its solid has it: height above the foot, radius of the inner and of the outer face, every 1.25 mm.
    Then the points where the outer face turns, the two ends among them."""
    solid=part.placed[0]
    into=lambda r,h: solid.depth((r,0,h-5.77))>0
    rows=[]
    for i in range(2000):
        h=max(.0001,i*step)
        if h>solid.hi[2]+5.77-.0001: h=solid.hi[2]+5.77-.0001
        rs=[.38+.0015*j for j in range(148)]
        walls=[(p,q) for p,q in zip(rs,rs[1:]) if into(p,h)!=into(q,h)]
        if len(walls)!=2: raise ValueError(f"AR-480 isn't one sheet at height {h*1000:.1f}: {len(walls)} faces in a row, not two")
        ends=[]
        for p,q in walls:
            was=into(p,h)
            for _ in range(14):
                m=(p+q)/2
                p,q=(m,q) if into(m,h)==was else (p,m)
            ends.append((p+q)/2)
        rows.append((h,*ends))
        if h<i*step: break
    turns=[(rows[0][2],rows[0][0])]; far=turns[0]; way=0
    for h,_,r in rows[1:]:
        if way==0 and abs(r-far[0])>.002: way=1 if r>far[0] else -1
        if way and (far[0]-r)*way>.002: turns.append(far); way=-way; far=(r,h)
        if way==0 or (r-far[0])*way>0: far=(r,h) if way else far
    return rows,turns+[(rows[-1][2],rows[-1][0])]
def flat(turns): return sum(math.dist(p,q) for p,q in zip(turns,turns[1:]))
def rams(flex,side):
    """How far a point is from the nearest wrist ram with the hand bent so. Each ram's rod and jaws may turn, so every piece of it counts as round."""
    import wram
    round_=[]
    for q,a in ((q,a) for q in wram.LOCAL for a in q.piece.add):
        P=[q.put(v) for f in a.faces for v in (f[1] if f[0]=="soft" else f)]
        round_.append((min(p[2] for p in P),max(p[2] for p in P),max(math.hypot(*p[:2]) for p in P),q.key in wram.ROD))
    round_=[p for p in set(round_) if not any(p!=q and p[3]==q[3] and q[0]<=p[0] and p[1]<=q[1] and p[2]<=q[2] for q in round_)]
    both=[(a,_unit(sub(b,a)),math.dist(a,b)-wram.LOW) for a,b,_,_ in axes(0,flex,side)]
    def far(p):
        best=9
        for a,d,out in both:
            v=sub(p,a); t=_dot(v,d); c=math.sqrt(max(0,_dot(v,v)-t*t))
            for lo,hi,r,rod_ in round_:
                x,y=max(lo+out*rod_-t,t-hi-out*rod_),c-r
                best=min(best,math.hypot(x,y) if x>0 and y>0 else max(x,y))
        return best
    return far
def check_boot(pieces=None, lip=None):
    """Everything here is measured on the solid of AR-480, whatever folds it has: at rest, while the cuff withdraws and in every bend.
    The rubber never stretches along its length. Its top fold must lie in the lip of AR-747, the solid from shells.py, which pays out everything else."""
    import shells
    gaiter=lip or next(p for p in shells.P if p.pn=="AR-747")
    part=next(p for p in (SUB.pieces if pieces is None else pieces) if p.pn=="AR-480")
    for s in part.add:
        if not closed(s): raise ValueError("AR-480 is an open skin: some edge has only one face")
    rows,turns=skins(part)
    if len(turns)!=13: raise ValueError(f"AR-480 has {(len(turns)-1)/2:g} folds, not six")
    depths=[abs(p[0]-q[0]) for p,q in zip(turns,turns[1:])]
    wall=min(min(math.hypot(r-a,h-k) for k,a,_ in rows if abs(h-k)<.012) for h,_,r in rows if .004<h<rows[-1][0]-.004)
    if wall<WALL-.0001: raise ValueError(f"AR-480 is only {wall*1000:.2f} mm thick somewhere")
    # The air between two neighbouring walls, half way down each fold: outside at a valley, inside at a peak.
    air=[]
    for i in range(1,12):
        face=2 if turns[i][0]<turns[i-1][0] else 1
        near=[q for q in rows if turns[i-1][1]<=q[0]<=turns[i+1][1]]
        tip=(min if face==2 else max)(q[face] for q in near)
        ends=[(max if face==2 else min)(q[face] for q in near if (q[0]<=turns[i][1])==low) for low in (True,False)]
        half=(tip+(min if face==2 else max)(ends))/2
        free=[q[0] for q in near if (q[face]<half if face==2 else q[face]>half)]
        air.append(max(free)-min(free))
    if min(air)<2*WALL: raise ValueError(f"Two folds of AR-480 come within {min(air)*1000:.1f} mm of each other")
    # Rubber against rubber all round the top fold.
    long=flat(turns)
    solid,held=part.placed[0],gaiter.placed[0]
    top=[(h,r) for h,_,r in rows if turns[-2][1]<=h]
    for h,r in top[::max(1,len(top)//5)]:
        for a in range(0,360,15):
            if solid.depth(radial(r-.0003,a,5.77-h))<=0 or held.depth(radial(r+.0003,a,5.77-h))<=0:
                raise ValueError(f"AR-747 doesn't hold the top fold of AR-480 at {a} degrees, height {h*1000:.1f}")
    shells.reserve(gaiter,long)
    # At rest, then opening from its folds to flat while the cuff withdraws with the hand straight.
    far=rams(0,0)
    rest=min(far(radial(r,a,5.77-h)) for h,r,_ in rows for a in range(-105,16,15))
    along=[0]
    for p,q in zip(turns,turns[1:]): along.append(along[-1]+math.dist(p,q))
    _,at=drawn(0,0,0)
    end=[(p[0],p[2]+SEATED) for p in (at(d)[0] for d in along)]
    opening=9
    for i in range(1,11):
        line=[tuple(u+(v-u)*i/10 for u,v in zip(p,q)) for p,q in zip(turns,end)]
        if min(math.dist(p,q)/2 for p,q in zip(line,line[2:]))<2*WALL: raise ValueError(f"Two folds of AR-480 touch while it opens, {i} tenths of the way")
        opening=min(opening,*(far(radial(p[0]+(q[0]-p[0])*j/4-WALL,a,5.77-p[1]-(q[1]-p[1])*j/4)) for p,q in zip(line,line[1:]) for j in range(5) for a in range(-105,16,15)))
    # In a bend it lies flat along the way the rubber takes, its outer face on it.
    def closest(flexes,sides,round_):
        best=(9,)
        for f in flexes:
            for s in sides:
                far=rams(f,s)
                for a in round_:
                    _,at=drawn(f,s,a)
                    for j in range(51):
                        p,n=at(long*j/50)
                        best=min(best,(far(add(add(B,p),scale(n,WALL))),f,s,a))
        return best
    bent=closest(range(-45,46,15),range(-45,46,15),range(0,360,15))
    for step in (5,2):                          # the closest bend may lie between two of these
        bent=min(bent,closest(*([v for v in range(c-2*step,c+2*step+1,step) if abs(v)<=45] for c in bent[1:3]),range(bent[3]-2*step,bent[3]+2*step+1,step)))
    bent=bent[0]
    for name,gap in (("at rest",rest),("while it opens",opening),("in a bend",bent)):
        if gap<.003: raise ValueError(f"AR-480 comes within {gap*1000:.1f} mm of a wrist ram {name}")
    wide=max(q[0]/p[0] for p,q in zip(turns,end))-1
    if wide>.35: raise ValueError(f"AR-480 has to open {wide:.0%} round the wrist")
    print(f"  Boot AR-480: {(len(turns)-1)/2:g} folds, {min(depths[1:-1])*1000:.0f} to {max(depths)*1000:.0f} deep, first and last {depths[0]*1000:.0f}. "
          f"Wall {wall*1000:.1f} at least, {min(air)*1000:.0f} of air between neighbours, {long*1000:.1f} along the folds.")
    print(f"  From the rams: {rest*1000:.1f} at rest, {opening*1000:.1f} while the cuff withdraws, {bent*1000:.0f} in the closest bend. Opens {wide:.0%} at most.")

if __name__=="__main__":
    bad=[] if kit.ONLY else travel()
    if bad:
        print(*("  FAIL "+s for s in bad[:20]),sep="\n")
        sys.exit(1)
    if not kit.ONLY: check_boot()
    kit.main(SUB)
