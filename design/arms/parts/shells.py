"""Arm armour in metres, e out, f forward, z = -t. Run shells.py draw."""
import math
import os
import sys

import kit

# The two rail bores are offset from the centre plane by different
# amounts. The hinge feet have unequal pin bores above and below.
kit.HANDED_ALSO.update(('AR-722', 'AR-734'))
from kit import Page, Sub, box, prism, rod, turned, meet
from motor import Kitbag, X, Y, Z, O, neg
from frame import bx
import wrist

P = Kitbag()
pages = []
by_group = {}
group = "upper"


def pg(tag, title, control, tell, see, kind="build"):
    global current
    current = tag
    pages.append(Page(tag, title, control, "rig", tell, see, kind=kind))


def stock(obj):
    obj.group = group
    by_group.setdefault(group, []).append(obj)
    return obj


def add(no, name, shapes, job, joint, held, way, **kw):
    return stock(P.add("AR-"+str(no), name, current, shapes, job, joint, held,
                       way=[way], **kw))


def screws(tag, pts, axis, dia, length, job, hosts, **kw):
    i = len(P)
    P.screws("skin"+tag, current, pts, axis, dia, length, job, hosts, **kw)
    for p in P[i:]:
        stock(p)


def ox(s, a, b, y, v, i, j):
    return bx(*sorted((s*a, s*b)), y, v, i, j)


def xy(poly, a, b):
    return prism(poly, 'z', -b, -a)


def plate(vertices, normal, thickness=.050):
    """A folded facet with a mitred edge. The points wind around the outer rim."""
    pts = list(vertices)
    step = tuple(-thickness*v for v in normal)
    inside = [wrist.add(p, step) for p in pts]
    centre = tuple(sum(p[i] for p in pts)/len(pts)+step[i]/2 for i in range(3))
    faces = [pts, inside]+[[a,b,d,c] for a,b,c,d in
        zip(pts,pts[1:]+pts[:1],inside,inside[1:]+inside[:1])]
    planes = []
    for face in faces:
        a,b,c = face[:3]
        n = kit._unit(kit._cross(wrist.sub(b,a),wrist.sub(c,a)))
        if kit._dot(n,wrist.sub(centre,a))<0:
            n = neg(n)
        planes.append((n, kit._dot(a,n)))
        assert all(kit._dot(n,p)-planes[-1][1] > -1e-6 for p in pts+inside)
    def depth(p):
        x,y,z=p
        best=math.inf
        for (a,b,c),d in planes:
            distance=a*x+b*y+c*z-d
            if distance<best:
                best=distance
        return best
    return kit._hull(pts+inside,depth,faces)


CRANE = dict(tool="hoist",carry="crane",made="composite",mat="ivory")
RIG = dict(tool="hoist",carry="crane",made="aluminium",mat="dark")
BOTH = dict(tool="pin wrench",carry="two-hand",made="aluminium",mat="frame")
SIGNS = (-1,1)

# A split saddle grips the smooth 720 mm block and hooks under its step.
# Nothing is drilled in the oil block. The rear stays open for both couplers.
pg("yoke","Upper saddle","clamp","Clamp both jaws to the lower bone.","Pads meet the step")
jaws = add(721,"Saddle jaw",[
    bx(.360,.424,-.030,.384,1.835,2.125),
    bx(.256,.364,-.030,.296,2.060,2.125),
    bx(.0,.365,.300,.384,1.835,2.036)],
    "Carry the upper shields on the lower bone","Two cross bolts and a hooked toe",
    "Twin mast clamps",(.5,0,0),mirror="x",**RIG,apart=(.46,0,0))
pg("draw","Saddle ties","bolt","Tighten both saddle ties.","Jaws pull together")
# Only the opposing jaw is tapped. Model the two clearance bores and
# opposing taps at nominal shank diameter, in common with the arm kit.
screws("ties",[(.424,.342,-t) for t in (1.885,1.980)],neg(X),16,.490,
       "Draw jaws against the block",[jaws],apart=(.70,0,0))
# All jaw holes are cut in the common local casting, from each outside edge.
jaws.cut.extend([rod((.425,.342,-t),neg(X),.426,.008) for t in (1.885,1.98)])
pg("bridge","Front rails","guide","Hang the two front rails.","Rails level with the shoulder seam")
uprights=add(722,"Shield rail",[bx(.226,.302,.384,.55,1.895,2.320)],
    "Support the front armour","Two recessed M12 screws into the saddle","Rail sling",
    (0,.3,0),mirror="x",**BOTH,apart=(.14,.22,0))
pg("rail","Rail locks","torque","Bolt both front rails.","Four flush heads")
# These hosts have mirrored copies. Positive side holes are reflected by the kit.
def twins(tag, pts, axis, dia, length, job, hosts, **kw):
    screws(tag+"a",pts,axis,dia,length,job,hosts,**kw)
    screws(tag+"b",[(-x,y,z) for x,y,z in pts],(-axis[0],*axis[1:]),dia,length,
           job,[],**kw)
twins("rails",[(.263,.528,-t) for t in (1.925,2.012)],neg(Y),12,.175,
      "Fasten both rails to the jaws",[jaws,uprights],sunk=True)
pg("shield","Front shield","lift","Hang the front shield.","Sloping lip above the drums")
shield=add(723,"Front shield",[
    prism([(.500,-1.780),(.600,-1.90),(.550,-1.90),(.450,-1.780)],"x",-.40,.40),
    bx(-.4,.4,.55,.60,1.90,2.320),
    prism([(.600,-2.320),(.50,-2.410),(.45,-2.410),(.55,-2.320)],"x",-.40,.40)],
    "Cover the saddle and shed grit","Four socket screws","Mast hook",
    (0,.32,0),**CRANE,apart=(0,.75,0))
pg("shieldbolts","Shield screws","bolt","Secure the front shield.","Two pairs of flush heads")
screws("shield",[(s*.268,.583,-t) for s in SIGNS for t in (2.09,2.26)],neg(Y),
       12,.065,"Secure the shield to both rails",[shield],sunk=True)
uprights.cut.extend(rod((.268,.555,-t),neg(Y),.04,.006) for t in (2.09,2.26))
pg("wings","Open cheeks","slide","Slide both cheeks over the jaws.","Rear opening clear")
# Cheek is a single stamping with rolled edges and a standoff inside.
wing=add(724,"Upper cheek",[
    bx(.586,.636,-.43,.43,1.90,2.32),
    xy([(.400,.55),(.586,.383),(.636,.43),(.400,.60)],1.90,2.32),
    bx(.424,.587,.008,.270,1.93,2.12),
    *[plate([(x,-y,-t),(x,y,-t),(.636,.43,-h),(.636,-.43,-h)],X)
      for x,y,t,h in ((.526,.34,1.78,1.90),(.536,.37,2.43,2.32))],
    *[plate([a,b,c],Y,.045)
      for x,y,t,h in ((.526,.34,1.78,1.90),(.536,.37,2.41,2.32))
      for a,b,c in [((.400,.6,-h),(.400,.5,-t),(x,y,-t)),
                    ((.400,.6,-h),(x,y,-t),(.636,.43,-h))]]
    ],"Deflect side blows with the rams visible","Four recessed bolts per cheek",
    "Side cradle",(.36,0,0),mirror="x",**CRANE,apart=(.92,0,0))
pg("wingbolts","Cheek screws","bolt","Bolt the cheeks to the jaws.","Rear edge free of the hoses")
twins("cheeks",[(.615,y,-t) for y in (.045,.22) for t in (1.965,2.081)],neg(X),12,.225,
      "Draw each cheek against its jaw",[wing,jaws],sunk=True)

def parts(groups):
    return [q for g in groups for p in by_group[g] for q in p.placed]


def upper():
    return parts(["upper"])


def make():
    return Sub("shells","Open upper arm and sliding gauntlet",(721,819),
               (-.99,1.11,-.96,1.025,-5.53,-1.78),pages,P,view=(40,15))

# The yoke takes the forearm shell loads directly from the recessed rail
# land. Its rear arms pass outside the return loops into the hinge spine.
group="guard"
pg("clamp","Gauntlet clamp","guide","Fit both jaws around the rails.","Rail screws remain recessed")
jaw=add(725,"Rail hook",[
    bx(.250,.304,-.350,.177,3.755,3.802),
    bx(.180,.304,-.215,.110,3.750,3.755),
    bx(.184,.252,.135,.177,3.758,3.802),
    bx(.184,.253,-.350,-.300,3.758,3.802),
    bx(.304,.695,-.350,-.303,3.758,3.802)],
    "Grip both side rails and carry the guard","Two draw plates and eight M12 screws",
    "Twin mast clamps",(.38,0,0),mirror="x",**RIG,apart=(.3,-.38,.05))
pg("clampbars","Draw plates","drop","Fit both draw plates.","Both plates sit in the hooks")
# Slide front/rear bars onto the outside of the jaws.
back=add(726,"Rear draw plate",[bx(-.305,.305,-.384,-.350,3.758,3.802)],
    "Tie both hooks at the rear","Bolts into the rail hooks","Cart clip",(0,-.022,0),**BOTH)
front=add(727,"Front draw plate",[bx(-.305,.305,.177,.211,3.758,3.802)],
    "Tie both hooks at the front","Bolts into the rail hooks","Cart clip",(0,.05,0),**BOTH)
pg("clampbolts","Clamp screws","bolt","Bolt the plates onto the hooks.","All four corners secure")
for h,y,d in ((front,.211,neg(Y)),(back,-.384,Y)):
    screws(h.pn,[(s*x,y,-3.780) for s in SIGNS for x in (.215,.272)],d,12,.060,
           "Anchor each draw plate to both hooks",[h])
    jaw.cut.extend(rod((x,y,-3.780),d,.061,.006) for x in (.215,.272))
pg("arms","Hinge outriggers","sling","Guide the outriggers onto the jaws.","Forks face the elbow")
arm=add(728,"Hinge outrigger",[
    bx(.666,.695,-.875,-.350,3.758,3.802),
    bx(.626,.709,-.875,-.824,3.708,3.840),
    bx(.625,.682,-.854,-.808,3.762,3.834)],
    "Carry the rear spine clear of elbow hoses","Two M10 screws into the jaws",
    "Twin rear slings",(0,-.20,0),mirror="x",**BOTH,apart=(.36,-.62,0))
pg("armscrews","Outrigger screws","bolt","Secure the hinge outriggers.","Four sunk heads")
twins("arms",[(.684,-.841,-t) for t in (3.768,3.792)],Y,10,.515,
      "Clamp the outriggers to the hook tails",[arm,jaw],sunk=True,
      way=[(0,-.219,0),(0,-.019,0)])
pg("spine","Rear spine","hoist","Seat the spine on both outriggers.","Cart pad still in view")
# The centre is left clear to let the split foot leave the heel after handover.
spine=add(729,"Hinge spine",[
    bx(-.610,.610,-.925,-.875,3.70,4.6),
    bx(-.730,.730,-.925,-.875,3.704,3.839),
    plate([(-.61,-.925,-4.6),(.61,-.925,-4.6),(.605,-.85,-4.91),(-.526,-.85,-4.91)],neg(Y),.016)],
    "Back both hinges with a rigid torque plate","Four bolts on each outrigger",
    "Rear sling",(0,-.15,0),cut=[bx(-.16,.16,-.94,-.86,3.89,4.22)],**CRANE,apart=(0,-.89,-.1))
pg("spinebolts","Spine bolts","torque","Tighten the spine bolts.","Heads level with the rear plate")
screws("spine",[(s*x,-.912,-t) for x in (.640,.688) for t in (3.730,3.820) for s in SIGNS],
       Y,12,.065,"Clamp the spine to the outriggers",[spine],sunk=True)
arm.cut.extend(rod((x,-.876,-t),Y,.032,.006) for x in (.640,.688) for t in (3.730,3.820))
pg("guard","Elbow shield","slide","Bring the shield up behind the elbow.","Key sits in the spine")
outline=[(-.81,2.94),(-.52,2.52),(.62,2.52),(.935,2.94),(.935,3.70),(-.81,3.70)]
shield2=add(730,"Elbow shield",[
    prism([(x,-t) for x,t in outline],"y",-.925,-.875),
    bx(-.622,.622,-.875,-.838,3.61,3.791)],
    "Cover the elbow rams without sealing the drum ends","Lap and six screws",
    "Rear sling",(0,0,.30),**CRANE,apart=(0,-.89,.33))
pg("lap","Shield lap","bolt","Tighten the lap screws.","Lap closes across the back")
screws("lap",[(s*x,-.909,-3.737) for x in (.09,.31,.56) for s in SIGNS],
       Y,12,.060,"Secure the shield lap to the spine",[spine,shield2],sunk=True)
pg("brow","Guard brow","key","Lower the ochre brow over the shield.","Top edge follows the ram heads")
brow=add(731,"Guard brow",[
    prism([(-.60,-2.66),(-.48,-2.42),(.58,-2.42),(.72,-2.66)],"y",-.957,-.925),
    prism([(-.53,-2.52),(-.48,-2.42),(.58,-2.42),(.64,-2.52)],"y",-.925,-.79),
    bx(-.48,.58,-.93,-.79,2.50,2.52)],
    "Protect the leading edge","Two screws in shield","Lifting clamp",(0,-.12,0),
    carry="two-hand",mat="ochre",made="aluminium",apart=(0,-1.15,.47))
pg("pinbrow","Brow screws","bolt","Bolt the brow to the shield.","Brow fixed at both corners")
screws("brow",[(x,-.945,-2.585) for x in (-.49,.595)],Y,10,.060,
       "Secure the brow strip",[brow,shield2],sunk=True)
pg("guards","Guard cheeks","guide","Hang both cheeks on the shield.","Drum caps exposed")
cheeks=[]
for s,no,name in [(-1,732,"Inner"),(1,733,"Outer")]:
    e=.810 if s<0 else .935
    span=sorted((s*(e+.05),s*(e+.095)))
    crease=(-.38,-3.34)
    heel=(-.76,-3.70)
    cheek=add(no,name+" guard cheek",[
        prism([(-.76,-2.94),(-.625,-2.94),crease,heel],"x",*span),
        prism([crease,(.32,-3.70),heel],"x",*span),
        xy([(s*x,y) for x,y in ((e,-.925),(e+.095,-.76),(e+.05,-.74),(e,-.83))],2.94,3.70),
        plate([(s*e,-.925,-2.94),(s*(e+.095),-.76,-2.94),
               (s*(e-.165),-.76,-2.56),(s*(e-.26),-.925,-2.56)],neg(Y),.04),
        prism([(s*x,-t) for x,t in ((e-.216,2.56),(e-.165,2.56),(e+.095,2.94),(e+.044,2.94))],
              "y",-.76,-.625),
        ox(s,e-.09,e+.02,-.875,-.82,3.149,3.65)],
        "Shield the rear drum links","Two recessed M12 screws","Side clamp",
        (s*.10,0,0),**CRANE,
        apart=(s*.78,-.68,.08))
    cheeks.append(cheek)
pg("guardbolts","Cheek bolts","bolt","Bolt both cheeks to the shield.","Drums turn between the cheeks")
for s,e,c in [(-1,.78,cheeks[0]),(1,.90,cheeks[1])]:
    screws("braces"+c.pn,[(s*e,-.91,-t) for t in (3.21,3.58)],Y,12,.065,
           "Tie each cheek to the rear shield",[c,shield2],sunk=True)

# Rear pivot lanes are clear of the flank vents. Pins enter from the wrist
# end before the moving skirt closes the view under the sleeve.
HINGE = .642
F = -.898
T = (3.98,4.48)
def side_name(s):
    return "inner" if s<0 else "outer"


# Front seam has two flat bearing strips, both on e+f=1.660.
pg("doors","Gauntlet leaves","hoist","Hang the leaves on the door stand.","Window faces the cooler")
doors={}
for s,no,e in [(-1,735,.925),(1,736,1.075)]:
    group=side_name(s)
    # Each row gives the side reach, half width, forward reach and corner.
    skin=[]
    def course(t,x,w,y,c):
        return [(s*a,b,-t) for a,b in ((.685,-.889 if t<=4.6 else -.849),
            (x,-w),(x,y-c),(x-c,y))]
    def band(a,b):
        # The rear hinge interrupts the 45 degree bevel.
        for i,n in enumerate(((s,-1,0),(s,0,0),(s,1,0))):
            v=[a[i],a[i+1],b[i+1],b[i]]
            for face in ([v[:3],[v[0],*v[2:]]] if i==0 else [v]):
                skin.append(plate(face,kit._unit(n),.017 if a[0][2]==-4.6 else .045))
    waist=course(4.6,e,.585,.925,.340)
    # End each flat 19 mm outside the skirt. The 45 degree facets
    # need 28 mm in the sum of the two coordinates for the same lap.
    foot=course(4.91,.845,.531,.850,.319) if s<0 else course(4.91,.970,.485,.850,.365)
    foot[0]=(-.54,-.836,-4.91) if s<0 else (.619,-.836,-4.91)
    top=course(3.72,e-.118,.54,.64,.20)
    shoulder=course(3.9,e,.585,.829,.34)
    mid=course(4.035,e,.585,.925,.34)
    band(top,shoulder)
    band(shoulder,mid)
    band(mid,waist)
    band(waist,foot)
    if s<0:
        for a,b,d in [(top,shoulder,.044),(shoulder,mid,.044),(mid,waist,.05),(waist,foot,.016)]:
            l=a[-1]; r=b[-1]
            bevel=[(-v[0]+.15,v[1],v[2]) for v in (a[-2],l,r,b[-2])]
            if b is foot:
                bevel[2:]=[(.605,.850,-4.91),(.970,.485,-4.91)]
            skin.append(plate(bevel,kit._unit((1,1,0)),d))
            skin.append(plate([l,bevel[1],bevel[2],r],Y,d))
    for t in T:
        skin += [rod((s*HINGE,F,-t-.059),Z,.118,.025,.018),
                 ox(s,HINGE,.709,-.906,-.852,t-.058,t+.058)]
    cuts = [rod((s*HINGE,F,-t-.060),Z,.120,.018) for t in T]
    cuts += [ox(s,.55,.733,-.95,-.80,3.69,3.846)]
    cuts += [ox(s,.605,.670,-.94,-.70,t+j,t+j+.038) for t in T for j in (-.101,.063)]
    if s>0:
        cuts += [bx(.90,1.12,-.420,.420,3.70,4.695)]
    doors[s]=add(no,side_name(s).capitalize()+" leaf",skin,
        "Close the forearm at the forward bevel","Pressed bushes on rear pins",
        "Side slings and a door stand",(s*.016,.0,0),cut=cuts,**CRANE,
        apart=(s*1.54,.20,-.18))
pg("bush","Door bushes","press","Press both bushes into each hinge.","Oil bronze lips meet the ears")
for s in SIGNS:
    group=side_name(s)
    for j in (-1,1):
        bearing=add("737@"+str(s)+str(j),"Leaf bush",[
            rod((s*HINGE,F,0),(0,0,j),.061,.018,.0141),
            rod((s*HINGE,F,.059*j),(0,0,j),.002,.023,.0141)],
            "Carry the hinge on an oil film","Press fit up to the lip",
            "Arbor mandrel",(0,0,j*.075),at=[(0,0,-t) for t in T],
            tool="press",carry="pocket",mat="brass",made="oil bronze",
            apart=(s*.97,-.40,j*.08))
group="guard"
pg("pivots","Rear hinges","slide","Fit the hinge feet to the spine.","Four pairs of ears")
pivot=add(734,"Hinge foot",[
    bx(.513,.609,-.875,-.840,-.10,.10)] + [
    sh for i in (-.10,.064) for sh in (
        rod((HINGE,F,-i-.036),Z,.036,.026,.014 if i>0 else .012),
        bx(.592,HINGE,-.90,-.840,i,i+.036))],
    "Support a door between lugs","Four through bolts from the back","Spine fixture",
    (0,.095,0),at=[(0,0,-t) for t in T],mirror="x",
    cut=[bx(.58,.610,-.930,-.875,-.11,.11),rod((HINGE,F,-.11),Z,.174,.014),rod((HINGE,F,.064),Z,.046,.012)],
    mat="frame",made="aluminium",apart=(.5,-.52,.10))
pg("feet","Hinge screws","bolt","Bolt the hinge feet to the spine.","Four pairs of heads per side")
screws("hinge",[(s*x,-.910,-t-j) for s in SIGNS for x in (.533,.585) for t in T for j in (-.075,.075)],
       Y,10,.060,"Clamp the hinge foot to the spine",[spine],sunk=True)
pivot.cut.extend(rod((x,-.875,j),Y,.030,.005) for j in (-.075,.075) for x in (.533,.585))

# Fit both bushes on the stand before offering the leaf. Verify this
# ordering on the actual stand approach in the hinge check below.
pg("hang","Hinge alignment","hoist","Hang both leaves between the hinge ears.","Eyes align","move")
group="guard"
pg("pins","Door pins","thread","Screw the pins into the rear hinges.","Pin shoulders reach the lower ears")
# A turned pin with a thread at the upper end and two flats on its head.
pin=add(738,"Door pin",[rod((HINGE,F,-.100),Z,.164,.014),rod((HINGE,F,.064),Z,.036,.012),
                        kit.hexa((HINGE,F,-.100),neg(Z),.016,.038)],
        "Let the doors swing around the spine","M24 fine end in the upper ear",
        "First ear in the sling",(0,0,-.235),at=[(0,0,-t) for t in T],
        mirror="x",mat="steel",tool="torque wrench",apart=(.74,-.63,-.30))
pg("turn","Door travel","swing","Swing both leaves to the mast stops.","Daylight at the bevel","test")

def door(side, angle):
    return [q.moved(turned((side*HINGE,F,0),Z,-side*angle))
            for q in parts([side_name(side)])]

# Intake and latches are built on the open leaves. Drive the case screws
# before inserting the latch. The crosshead then travels in the slot.
group="outer"
pg("rim","Intake rim","locate","Locate the rim in the cooler window.","Upper lip bridges the window")
def bezel():
    # Mitred bevels follow the same section around the four sides.
    def loop(x,w):
        return [(x,a*w,-4.21+b*(w+.01)) for a,b in ((-1,1),(1,1),(1,-1),(-1,-1))]
    pieces=[]
    for a,b in zip([loop(1.075,.48),loop(1.10,.457),loop(1.10,.402)],
                   [loop(1.10,.457),loop(1.10,.402),loop(1.08,.38)]):
        for i in range(4):
            pieces.append(plate([a[i-1],a[i],b[i],b[i-1]],X,.025))
    return pieces

rim=add(739,"Intake rim",bezel()+[
    bx(1.000,1.075,-.418,.418,3.78,3.82),
    bx(1.000,1.075,-.418,.418,4.60,4.64)]+[
    bx(1.000,1.075,*sorted((s*.38,s*.42)),3.78,4.64) for s in SIGNS],
    "Keep the intake open and stiffen the outer leaf","Four M10 screws",
    "Intake sling",(.18,0,0),mat="ochre",carry="two-hand",made="aluminium",
    cut=[bx(.95,1.075,.42,.5,3.70,4.72),bx(.95,1.075,-.5,-.42,3.70,4.72),bx(.95,1.075,-.5,.5,4.695,4.72)],apart=(2.30,0,.16))
pg("rimbolts","Rim screws","bolt","Secure the intake rim.","Two corner heads per side")
screws("intake",[(1.088,s*.442,-t) for s in SIGNS for t in (3.94,4.55)],
       neg(X),10,.050,"Keep the rim clamped against the leaf",[rim,doors[1]],sunk=True,apart=(2.48,0,.16))
pg("vanes","Intake vanes","slide","Slide the vanes between the lips.","Three vanes over the fan")
VANES = (-.247,0,.247)
vane=add(740,"Intake vane",[
    xy([(1.052,-.132),(1.074,-.124),(.981,.132),(.955,.123)],3.820,4.600),
    bx(1.003,1.08,-.026,.026,3.820,3.875),
    bx(1.003,1.08,-.026,.026,4.545,4.600)],
    "Screen the fan while leaving an air path","Two removable clips",
    "Two packing combs",(.15,0,0),at=[(0,y,0) for y in VANES],mat="dark",
    made="aluminium",apart=(2.68,0,.14))
rim.cut.extend(bx(1.08,1.12,y-.024,y+.024,t-.049,t+.049)
               for y in VANES for t in (3.82,4.6))
pg("clips","Vane clips","push","Push each clip over a vane foot.","Six tabs bridge the joints")
for t in (3.820,4.600):
    add("741@"+str(t),"Vane clip",[bx(1.080,1.090,-.023,.023,-.048,.048)],
        "Bridge each vane to the rim","Two M8 points","Comb finger",(.063,0,0),
        at=[(0,y,-t) for y in VANES],
        cut=[rod((1.091,0,j),neg(X),.012,.0044) for j in (-.023,.023)],
        carry="pocket",mat="steel",apart=(2.96,0,.14))
pg("vanebolts","Clip screws","bolt","Tighten the vane clips.","Comb slides off")
screws("clips",[(1.09,y,-t+j) for y in VANES for t in (3.820,4.600) for j in (-.023,.023)],
       neg(X),8,.035,"Keep vane clips on the rim",[rim],apart=(3.08,0,.14))
vane.cut += [rod((1.09,0,-t),neg(X),.037,.004) for t in (3.843,4.577)]

A=1/math.sqrt(2)
U=(A,-A,0)
N=(A,A,0)
LATCH=(4.087,4.219,4.351,4.483)
def loc(u,n,t=0):
    n-=.125
    return (.905+A*(u+n),.755+A*(-u+n),-t)
def slab(l,r,b,h,i,j):
    return xy([loc(x,y)[:2] for x,y in [(l,b),(r,b),(r,h),(l,h)]],i,j)

def latch(no,name,shapes,job,joint,held,way,**kw):
    return add(no,name,shapes,job,joint,held,way,at=[(0,0,-t) for t in LATCH],
               apart=(1.3 if group=="outer" else -.3,1.6,0),**kw)

# Backing plates below the seam. Leave the mouths open for the runner.
for side,l,r in [(-1,-.224,-.005),(1,.005,.146)]:
    leaf=doors[side]
    leaf.add.extend([slab(l,r,-.036,0,4.009,4.561),
                     slab(l,r,-.03,.105,4.009,4.026),
                     slab(l,r,-.03,.105,4.544,4.561)])
    leaf.cut.extend([slab(-.226,.148,.0001,.19,4.026,4.274),
                     slab(-.226,.148,.0001,.19,4.296,4.544),
                     slab(-.226,.148,.109,.19,4.274,4.296),
                     slab(-.226,-.164,.0001,.19,4.274,4.296),
                     slab(-.096,.148,.0001,.19,4.274,4.296)])
doors[-1].cut.append(slab(-.004,.54,-.50,.25,3.65,4.91))
doors[1].cut.append(slab(-.50,.004,-.50,.25,3.65,4.91))
# Clearance at the inboard end for feeding each bolt.
doors[-1].cut.extend(rod(loc(-.33,.045,t),U,.13,.013) for t in LATCH)
pg("keepers","Latch keepers","seat","Seat all four keepers on the outer bevel.","Sockets face the split")
keeper=latch(742,"Latch keeper",[slab(.015,.116,0,.018,-.054,.054),
                 slab(.015,.074,.018,.073,-.029,.029)],
    "Receive the tip of a sliding bolt","Four M8 screws","Spring clip in stand",
    wrist.scale(N,.10),cut=[rod(loc(.014,.045),U,.053,.0124)],mat="frame")
group="inner"
case=latch(743,"Slide case",[slab(-.204,-.014,0,.018,-.054,.054),
                 slab(-.204,-.014,.018,.073,-.029,.029)],
    "Hold the sliding bolt square","Four M8 screws","Stand fingers",
    wrist.scale(N,.10),cut=[rod(loc(-.205,.045),U,.192,.01225),
                           slab(-.150,-.056,.045,.080,-.007,.007)],mat="dark")
for s,host,title,ends in [(-1,case,"Case",(-.183,-.036)),(1,keeper,"Keeper",(.037,.095))]:
    group=side_name(s)
    pg("bolts"+group,title+" screws","bolt" if s<0 else "torque",
       "Bolt the "+title.lower()+"s to the bevel.","Two rows clear the slides")
    screws(group, [loc(u,.018,t+j) for u in ends for t in LATCH for j in (-.041,.041)],
           neg(N),8,.045,"Hold latch bodies against the leaf",[doors[s]],apart=(.5*s,1.73,.05))
    host.cut += [rod(loc(u,.020,j),neg(N),.021,.0044) for u in ends for j in (-.041,.041)]

# Store shut for the inventory. A slide entering from the split can be
# tested in its own case on the open door before the leaves ever meet.
group="latch"
pg("slides","Latch bolts","slide","Slide each bolt into a case.","Cross holes show in the slots")
# Enter from the open end opposite the seam with the keeper already aligned.
slide=latch(744,"Latch bolt",[rod(loc(-.107,.045),U,.166,.012)],
    "Lock both leaves together","Crosshead in a milled track","Case bore",
    wrist.scale(U,-.204),cut=[rod(loc(-.064,.058),neg(N),.021,.005)],
    mat="steel",tool="runner")
pg("rods","Crossheads","thread","Screw a crosshead into each bolt.","Heads slide together")
lever=latch(745,"Crosshead",[rod(loc(-.064,.036),N,.053,.005),
             rod(loc(-.064,.089),N,.017,.019)],
    "Transfer the runner stroke to each bolt","M10 into the cross hole","First turn",
    wrist.scale(N,.12),mat="yellow",carry="pocket")
pg("trial","Latch stroke","draw","Pull all four crossheads back.","Tips withdraw into the cases","test")

# The wrist cassette enters sideways while the leaves are supported open.
# Two telescoping cheek plates clear the fixed cooler at full withdrawal.
group="skirt"
pg("hoop","Cuff halves","clamp","Clamp the cuff around the wrist.","Both tie holes face the bar")
C = .580
def half(out,inside,t,h):
    return kit._put(wrist.half_ring(out,inside,t,h),turned(O,Z,90))

hoop=add(746,"Cuff half",[half(.610,C,5.500,.200)] +
         [ox(s,.578,.654,0,.065,5.318,5.474) for s in SIGNS],
    "Take the tie bar pins at the transport stop","Four joint screws",
    "Split wrist fixture",(0,.35,0),mirror="y",
    cut=[rod((0,.552,-5.4),Y,.105,.02015),wrist.tube(5.50,.20,C),wrist.tube(5.442,.011,.588)],
    **RIG,apart=(0,.55,-.68))
pg("hoopbolts","Cuff screws","bolt","Bolt both cuff joints.","Two pairs of heads on top")
screws("hoop",[(s*.633,.065,-t) for s in SIGNS for t in (5.35,5.442)],neg(Y),12,.105,
       "Pull both halves together",[hoop],apart=(0,.90,-.69))
pg("lip","Boot lip","stretch","Stretch the gaiter around the wrist boot.","Dark folds on the split support")
# Follow the rubber in section, from the revolving bead to the bonded
# lip. The turned flanges overlap each adjacent web by one thickness.
# Store the folds near the wrist. Withdraw the outer bead with the cuff.
def gaiter(stroke):
    assert 0 <= stroke <= .580 + 1e-9
    out = [wrist.tube(5.442-stroke,.011,.587,.5685)]
    if stroke:
        out.append(wrist.tube(5.442,stroke+.0015,.570,.5685))
    low = .456 + stroke/12
    for i in range(12):
        t = 5.442 + .0045*i
        out.append(wrist.tube(t,.0015,.570,low))
        edge = low if i%2 == 0 else .5685
        out.append(wrist.tube(t+.0045,.006,edge+.0015,edge))
    out += [wrist.tube(5.496,.0015,.570,.430),wrist.tube(5.500,.0055,.433,.430)]
    # Bond to the first tapered face of AR-480 right down to its valley.
    outer = rod((0,0,-5.50),neg(Z),.0225,.433,m=40)
    inner = rod((0,0,-5.50),neg(Z),.0225,.430,r2=.424,m=40)
    out.append(kit.Shape(outer.lo,outer.hi,
        lambda p:min(outer.depth(p),-inner.depth(p)),outer.faces[:-2]+inner.faces[:-2]+
        [("soft",[a[i-1],a[i],b[i],b[i-1]]) for a,b in zip(outer.faces[-2:],inner.faces[-2:]) for i in range(40)]))
    # This is a turned bond. The forty facets above are the diagram
    # only, with 1.3 mm sag against the circular seat at the boot.
    out[-1].spec = ('turn',(0,0,-5.50),neg(Z),
                    [(0,.433),(.0225,.433),(.0225,.424),(0,.430)],72)
    return out


def bent(flex,side,azimuth,flat=wrist.FLAT,webs=(.114,)*12):
    """AR-747 with the cuff drawn back 580 and the hand bent, seen along one line from the cuff to the hand, the boot AR-480 pulled flat.
    Returns the length between the cuff's groove and the boot, and how deep each of its folds still is."""
    path=wrist.drawn(flex,side,azimuth)[0]-flat
    return path,(sum(webs)-path)/len(webs)


def webs(lip):
    """The depth of each fold of AR-747 as its solid has it: every flat run between the rim and the return to the boot."""
    solid=lip.placed[0]; into=lambda r,t: solid.depth((r,0,-t))>0
    low=-solid.lo[2]; runs=[]; t=-solid.hi[2]
    mid=.513; at=[]
    while t<low:
        if into(mid,t): at.append(t)
        elif at: runs.append(sum(at)/len(at)); at=[]
        t+=.0002
    if at: runs.append(sum(at)/len(at))
    def edge(t,s):
        r=mid
        for n in (.002,.0001,.000005):
            while into(r+s*n,t): r+=s*n
        return r
    ends=[(edge(t,-1),edge(t,1)) for t in runs]; near=[ends[max(0,i-1):i+2] for i in range(len(ends)-1)]          # the rim is no part of the first fold
    return [min(b for _,b in n)-max(a for a,_ in n) for n in near]


def stacked(lip):
    """How much of the way AR-747 fills with its folds pressed flat on each other: the rubber between the cuff's groove and the boot's edge, on its solid.
    That is eleven runs, the return to the boot and the collar that stands up from the boot's edge."""
    solid=lip.placed[0]; groove,edge=5.60-wrist.GROOVE+.580,5.77-wrist.FOLDS[-1][1]; n=2400
    def rubber(r): return [solid.depth((r,0,-groove-(edge-groove)*(i+.5)/n))>0 for i in range(n)]
    runs,collar=rubber(.513),rubber(.4315)
    first=collar.index(True)                      # the return belongs to the collar from here on
    return (sum(runs[:first])+sum(collar))*(edge-groove)/n


def reserve(lip,flat):
    """The shallowest and the deepest fold of AR-747 over every bend, with so much of boot pulled flat. The rubber may not pull tight, nor fold deeper than it is moulded,
    and between the groove and the flat boot there must be room for all its runs on top of each other."""
    deep=webs(lip)
    if len(deep)!=12: raise ValueError(f"AR-747 has {len(deep)} folds, not twelve")
    left=[(bent(f,s,a,flat,deep)[1],f,s,a) for f in range(-45,46,15) for s in range(-45,46,15) for a in range(0,360,12)]
    least,most=min(left),max(left)
    room=(bent(*most[1:],flat,deep)[0],*most[1:]); thick=stacked(lip)
    if least[0]<.0015: raise ValueError(f"The rubber is pulled tight: {least[0]*1000:.1f} mm left in each fold of AR-747 at flex {least[1]}, side {least[2]}, {least[3]} degrees round")
    if most[0]>min(deep): raise ValueError(f"The boot is {12000*(most[0]-min(deep)):.0f} mm too long: each fold of AR-747 would have to be {most[0]*1000:.1f} deep at flex {most[1]}, side {most[2]}, {most[3]} degrees round, and has {min(deep)*1000:.1f}")
    if room[0]<thick: raise ValueError(f"The boot is {1000*(thick-room[0]):.0f} mm too long: it leaves {room[0]*1000:.1f} for the runs of AR-747 at flex {room[1]}, side {room[2]}, {room[3]} degrees round, and pressed flat they are {thick*1000:.1f} thick")
    return deep,least,most,room[0],thick,len(left)


def check_gaiter(pieces=None, boot=None):
    """Twelve folds must hold every bend with rubber to spare, and the lip must stay on the boot's top fold. Both are measured on the solids."""
    lip,=[p for p in (P if pieces is None else pieces) if p.pn=="AR-747"]
    boot,=[p for p in (wrist.SUB.pieces if boot is None else boot) if p.pn=="AR-480"]
    solid=lip.placed[0]
    rows,turns=wrist.skins(boot)
    top=[(h,r) for h,_,r in rows if turns[-2][1]<=h]
    for h,r in top[::max(1,len(top)//5)]:         # the bonded lip follows the boot's top fold to 0.1 mm
        if not solid.depth((r+.0001,0,h-5.77))>0>solid.depth((r-.0001,0,h-5.77)): raise ValueError(f"AR-747 leaves the top fold of AR-480 at height {h*1000:.1f}")
    flat=wrist.flat(turns); deep,least,most,room,thick,n=reserve(lip,flat)
    print(f"Rolling lip AR-747: {len(deep)} folds {min(deep)*1000:.0f} deep at rest, {least[0]*1000:.1f} to {most[0]*1000:.1f} over {n} bent sections, with {flat*1000:.1f} of boot. At least {room*1000:.1f} between groove and flat boot, for {thick*1000:.1f} of rubber.")


def check_closed(pieces=None):
    """No solid of the kit may be an open skin: a face has to end on another one at every edge. Two blocks that touch along an edge share it by four."""
    pieces=P if pieces is None else pieces; n=0
    for p in pieces:
        for s in (*p.add,*p.cut):
            n+=1; left=[e for e,k in wrist.edges_of(s).items() if k%2]
            if left or not s.faces: raise ValueError(f"{p.name} {p.pn} is an open skin: {len(left)} edges with nothing beyond them, the first at {[round(1000*v) for v in min(min(e) for e in left)] if left else 'no face at all'}")
    print(f"All {n} solids of the shells are closed.")


group="boot"
lip=add(747,"Rolling gaiter",gaiter(0),
    "Pay out the extra length ahead of the six wrist folds",
    "Rim turns freely in the cuff's groove, lip bonded round the top fold of AR-480","Split form before the palm",(0,0,0),
    mat="rubber",made="rubber",carry="two-hand",apart=(0,0,-1.6))
group="skirt"
pg("skirt","Skirt sectors","cradle","Fit the sectors around the cuff.","Outer gap faces the intake")
# The lower flange is bored out to the full cuff radius and split on f=0.
# A deep rebate at the cooler lets the cover telescope behind the lip.
def skirt_skin():
    def row(t,l,r,w,c):
        return [(x,y,-t) for x,y in [(-l,0),(-l,w-min(.309,c)),(-l+min(.309,c),w),(r-c,w),(r,w-c),(r,.454)]]
    rows=[row(4.91,.826,.951,.831,.355),row(5.20,.756,.851,.78,.28),
          row(5.314,.66,.717,.68,.22)]
    skin=[]
    for a,b in zip(rows,rows[1:]):
        for i,n in enumerate([neg(X),(-1,1,0),Y,(1,1,0),X]):
            skin.append(plate([a[i],a[i+1],b[i+1],b[i]],kit._unit(n),.023))
    skin.append(xy([p[:2] for p in rows[-1][:-1]]+[(.717,0)],5.285,5.315))
    return skin

sector=add(748,"Skirt sector",[
    *skirt_skin(),
    # Fold behind the outboard guide, closing its running clearance from
    # inside. The long return ends where the bevel reaches it at the wrist.
    bx(.822,.842,.454,.525,4.91,5.20),
    prism([(.822,-4.91),(.895,-4.91),(.835,-5.2),(.822,-5.2)],"y",.515,.531),
    bx(.625,.662,.36,.418,5.238,5.298),
    *[bx(x-.046,x+.046,.738,.78,4.48,4.933) for x in (-.31,.31,-.217,.217)],
    *[bx(x-.046,x+.046,.76,.826,4.91,4.946) for x in (-.31,.31,-.217,.217)],
    half(.655,.610,5.377,.063)],
    "Slide under the closed leaves and hide the cylinders","Six radial screws into the cuff",
    "Wrist fixture",(0,.23,0),mirror="y",
    cut=[bx(.842,1,.45,.515,4.9,5.31),wrist.tube(5.316,.04,.610),bx(.658,.861,0,.458,5.24,5.316),bx(.632,.69,.27,.34,5.24,5.316),
         *[ox(s,.570,.662,0,.097,5.316,5.380) for s in SIGNS]],
    mat="ivory",carry="crane",made="composite",tool="hoist",apart=(0,1.16,-.43))
pg("cuffs","Skirt screws","torque","Secure both skirt sectors to the cuff.","Heads below the running face")
for angle in (30,90,150,210,270,330):
    v=wrist.radial(1,angle,0)
    point=wrist.radial(.640,angle,5.344)
    screws("sector"+str(angle),[point],neg(v),12,.050,
           "Secure the sectors to the cuff",[hoop,sector] if v[1]>0 else [],sunk=True,
           apart=wrist.add(wrist.scale(v,1.45),(0,0,-.35)))
# Ferrules and track pins through the closed skins. The carriage shoulder
# carries radial thrust. A socket in the outer race drives each screw.
pg("lock","Door latch runner","latch runner","Close the doors and run the latches.","Four slides reach the keepers","move")
group="locks"
pg("dogs","Latch locks","bolt","Screw each lock into the bolt.","Four heads next to the slides")
screws("dogs",[loc(-.033,.073,t) for t in LATCH],neg(N),8,.035,
       "Block the crosshead after the runner closes",[],apart=(0,1.81,0))
for host in (case,slide):
    host.cut += [rod(loc(-.033,.074),neg(N),.038,.004)]
group="skirt"
pg("shoes","Guide shoes","press","Press the shoes into both guide tracks.","Eight runners lie level")
STUDS = (4.610,4.682)
for s,host in [(-1,spine),(1,doors[-1])]:
    def fy(a,b): return sorted((s*a,s*b))
    for x in (-.31,.31):
        for w,h in [(.017,.790),(.027,.858)]:
            host.cut += [bx(x-w,x+w,*fy(h,.889 if w>.02 else .878),STUDS[0]-.580-w,STUDS[1]+w)]
        host.cut.extend(rod((x,s*.85,-t),(0,s,0),.09,.0275) for t in STUDS)
        host.add.append(bx(x-.045,x+.045,*fy(.837,.889),4.003,4.71))
        sector.cut += [rod((x,.781,-t),neg(Y),.037,.008) for t in STUDS] if s==1 else []
    d=tuple(c*s for c in Y)
    points=[(x,0,-t) for x in (-.31,.31) for t in STUDS]
    add("749@"+str(s),"Track shoe",[
        rod((0,s*.780,0),d,.078,.0168,.0084),
        rod((0,s*.858,0),d,.009,.0268,.0084)],
        "Guide the skirt on the long tracks","Shoulder screw through the flange",
        "Track mouth",wrist.scale(d,.14),at=points,
        mat="brass",made="oil bronze",carry="pocket",apart=wrist.scale(d,1.55))
pg("studs","Shoulder screws","bolt","Bolt the shoes to the skirt.","Heads clear the tracks")
for s in SIGNS:
    screws("shoes"+str(s),[(x,s*.867,-t) for x in (-.31,.31) for t in STUDS],
           (0,-s,0),16,.115,"Keep the shoes on the moving sectors",[],
           apart=(0,s*1.70,-.38))

def forearm(offset=0, unlocked=None):
    assert 0<=offset<=.580+1e-9
    out=parts(["guard","inner","outer","latch","locks"])
    out.extend(q.moved((0,0,offset)) for q in parts(["skirt"]))
    if offset==0:
        out.extend(parts(["boot"]))
    if unlocked is None:
        unlocked = 0 < offset < .58
    out.extend(keys(offset,unlocked))
    for g,delay in (("first",.38),("second",.19)):
        out.extend(q.moved((0,0,max(0,offset-delay))) for q in parts([g]))
    return out

# Bring the cassette in before closing the rear panel. It stays in
# the split wrist fixture until the shoes have been tightened.
def ahead(first,last,target):
    i,j,k=[next(i for i,p in enumerate(pages) if p.id==id) for id in (first,last,target)]
    assert k<i<=j
    pages[:]=pages[:k]+pages[i:j+1]+pages[k:i]+pages[j+1:]

ahead("hoop","cuffs","spine")
ahead("lip","lip","arms")

# Two overlapping wrist plates on the cooler side. The drive pulls the
# cuff 580 mm. The first two pairs of shoulder buttons take up 190 mm and
# 190 mm of lost motion. The third pair permits the last 200 mm of travel.
def track(a,b,f,t0,t1,r):
    return [bx(a,b,f-r,f+r,t0,t1)] + [
        rod((a,f,-t),X,b-a,r) for t in (t0,t1)]

def window(inset,outer,f,t0,t1):
    return sum([track(a,outer+.001,s*f,t0,t1,r)
                for s in SIGNS for a,r in ((outer-.016,.015), (inset-.001,.0091))],[])

def button(n, title, x, y, t, seat):
    """Two Ø18 shouldered pins. The seats take a shortened M12 tip."""
    return add(n,title,[rod((x,y,-t),X,.011,.0135),
                        rod((seat,y,-t),X,x-seat,.009),
                        rod((seat-.021,y,-t),X,.021,.006)],
               "Pull the next plate after lost motion","M12 tip in the moving plate",
               "First thread",(.24,0,0),mirror="y",mat="steel",carry="pocket",
               tool="pin spanner",apart=(1.15,.04,-.23),
               cut=[rod((x+.011,y+j,-t),neg(X),.005,.002) for j in (-.007,.007)])

pg("cover","Wrist shutter","guide","Seat the shutter between the skirt tips.","Two side slots align")
group="second"
def rails(x,end,y,a,b):
    return [bx(x,end,*sorted((s*(y-.026),s*(y+.026))),a,b) for s in SIGNS]

def ports(x,y,t):
    # Only the circular entry for the pin spanner pierces the top sheet.
    return [rod((x,s*y,-t),X,.35,.014) for s in SIGNS]

lower=add(750,"Wrist shutter",[
    prism([(.89,-5.06),(.844,-5.2),(.823,-5.2),(.869,-5.06)],'y',-.452,.452),
    prism([(.844,-5.2),(.727,-5.307),(.697,-5.307),(.814,-5.2)],'y',-.452,.452),
    *rails(.663,.708,.388,5.06,5.29),
    *rails(.69,.874,.388,5.06,5.095),
    *rails(.598,.637,.305,5.06,5.093), *rails(.606,.87,.25,5.06,5.093), *rails(.605,.633,.277,5.06,5.093)],
    "Close the gap ahead of the cooler, paint a 340 × 26 mm red stripe on the outer face at t 5160","Two shoulder buttons","Skirt sling",
    (.23,0,0),cut=window(.663,.708,.388,5.080,5.270)+ports(.708,.388,5.27),
    **CRANE,apart=(1.75,.16,-.51))
sector.cut += [rod((.663,.388,-5.270),neg(X),.023,.006)]
pg("buttons","Shutter buttons","thread","Fit the shoulder buttons.","Both heads enter the slots")
group="skirt"
button(751,"Shutter button",.692,.388,5.270,.662)

pg("apron","Intake apron","slide","Seat the apron above the shutter.","Narrow overlap at the wrist")
group="first"
apron=add(752,"Intake apron",[
    prism([(.972,-4.85),(.894,-5.106),(.877,-5.106),(.955,-4.85)],'y',-.453,.453),
    *rails(.638,.683,.305,4.866,5.106),
    *rails(.66,.962,.305,4.85,4.869),
    *rails(.86,.914,.486,4.85,4.91), *rails(.87,.963,.432,4.85,4.869), *rails(.87,.914,.45,4.85,4.869)],
    "Bridge the gap to the fixed leaf","Two buttons from the shutter",
    "Wrist fixture",(.2,0,0),**CRANE,
    cut=window(.638,.683,.305,4.890,5.080)+ports(.683,.305,5.08),apart=(1.80,.16,-.1))
apron.way=[(.2,0,.06),(.026,0,.06),O]
lower.cut += ports(.638,.305,5.08)+[rod((.638,s*.305,-5.080),neg(X),.023,.006) for s in SIGNS]
pg("apronbolts","Apron buttons","thread","Tighten both apron buttons.","Heads clear the outer leaf")
group="second"
button(753,"Apron button",.667,.305,5.080,.637)
pg("outerbolts","Outer guide","pin wrench","Lock the apron into the outer guide.","Heads seat in the guides")
group="first"
doors[1].add.extend(rails(.95,1.04,.486,4.665,4.70))
# Mitre the two buried guide corners inside the closing bevel.
for sign in SIGNS:
    doors[1].add.append(xy([(x,sign*y) for x,y in
        [(.915,.460),(.960,.460),(.960,.495),(.943,.512),(.915,.512)]],4.665,4.91))
doors[1].cut += window(.915,.96,.486,4.688,4.888)+ports(.96,.486,4.888)
apron.cut += [rod((.915,s*.486,-4.888),neg(X),.024,.006) for s in SIGNS]
button(754,"Guide button",.944,.486,4.888,.914)
pg("test","Cuff travel","runner","Draw the cuff back and return the cuff.","Both shutters nest behind the rim","test")

# Fit the two sliding plates on the cassette, then join the apron to
# the outer leaf through the two guide slots when latched.
ahead("cover","apronbolts","spine")
# Push from outside to release. Front and rear keys stay captive in
# the moving skirt, with the same pilot in both of the fixed holes.
HEIGHT=4.625
KEYS=[(x,0,-HEIGHT) for x in (-.217,.217)]
group="springs"
pg("spring","Cuff detents","press","Fit the four return springs.","Springs stand in the sockets")
sector.cut += [rod((x,.745,-HEIGHT),Y,.038,.018) for x,_,_ in KEYS]
for d,h in ((1,doors[-1]),(-1,spine)):
    h.add.extend(bx(x-.032,x+.032,*sorted((d*.875,d*.906)),HEIGHT-.022,HEIGHT+.022)
                 for x,_,_ in KEYS)
    h.cut += [rod((x,d*.874,-t),(0,d,0),.053,.00925) for x,_,_ in KEYS
              for t in (HEIGHT,HEIGHT-.58)]

def coils(stroke):
    # Solid swept annulus at the wire limits. Allow ten turns at 2 mm.
    return [rod((0,.745,0),Y,.078-stroke,.011,.009)]

spring=add(755,"Detent spring",coils(.036),
    "Lift the captive pin into either travel stop","Trapped between pilot and pin",
    "Compression fork",(0,.11,0),at=KEYS,mirror="y",
    mat="steel",made="spring steel",carry="pocket",apart=(0,1.39,-.12))
group="pins"
pg("dogscrew","Lock pins","seat","Seat the four lock pins.","Shoulders land on the springs")
pinlock=add(756,"Cuff lock pin",[rod((0,.787,0),Y,.012,.012),rod((0,.799,0),Y,.068,.009)],
    "Stop travel at each end of the guides","Head trapped inside a gland",
    "Compression fork",(0,.16,0),at=KEYS,mirror="y",
    carry="pocket",mat="yellow",apart=(0,1.53,-.12))
group="skirt"
pg("glands","Lock glands","thread","Tighten the glands over the lock pins.","Pins spring out and stay captive")
gland=add(757,"Lock gland",[rod((0,.755,0),Y,.025,.018),rod((0,.780,0),Y,.084,.019),
    kit.hexa((0,.78,0),Y,.016,.044)],
    "Retain the pin even with the doors open","M36 threaded spigot",
    "First thread",(0,.17,0),at=KEYS,mirror="y",
    cut=[rod((0,.754,0),Y,.081,.0122),rod((0,.834,0),Y,.031,.0092)],
    carry="pocket",mat="steel",tool="open spanner",apart=(0,1.69,-.12))
pg("release","Cuff release","push","Press the pins into the glands.","The runner holds four heads back","test")
ahead("spring","release","cover")
# The trim is split at the cuff joints. Two bosses on each half bear
# directly against the flange so neither half loads the rubber lip.
group="skirt"
pg("trim","Wrist ring","locate","Seat the ring halves below the tie holes.","Joint caps meet")
trim=add(758,"Wrist ring",[
    half(.643,.612,5.475,.050),
    *[ox(s,.654,.67,0,.102,5.425,5.475) for s in SIGNS],
    *[ox(s,.610,.662,.079,.102,5.425,5.475) for s in SIGNS],
    *[rod((s*.260,.57,-5.43),Z,.053,.015) for s in SIGNS]],
    "Protect the rolling cuff edge","Two axial screws per half","Split cradle",
    (0,.14,0),mirror="y",mat="ochre",made="composite",carry="two-hand",
    cut=[ox(s,.59,.654,0,.078,5.42,5.48) for s in SIGNS])
pg("trimbolts","Ring screws","bolt","Bolt the ring to the skirt.","Tie holes clear")
for d in SIGNS:
    screws("band"+str(d),[(s*.26,d*.57,-5.463) for s in SIGNS],Z,10,.110,
           "Draw the ring onto the skirt",[trim,sector] if d==1 else [],sunk=True)
group="locks"
pg("covers","Service covers","slide","Slide both covers into their seats.","Both covers flush")
# A removable slide on two parallel tongues. The shoulders bottom on
# the two ledges, leaving the four crossheads clear below.
lid=add(759,"Latch slide",[
    slab(-.225,.147,.109,.125,4.027,4.543),
    *[slab(-.214,-.19,.070,.110,t,t+.015) for t in (4.027,4.528)]],
    "Close the four runner openings","Two tongues and one M8 lock","Slide guides",
    wrist.scale(N,.16),mat="ivory",made="composite",carry="two-hand")
doors[-1].add.append(slab(-.164,-.096,0,.109,4.274,4.296))
spine.cut.append(bx(-.192,.192,-.95,-.905,3.858,4.252))
hatch=add(760,"Heel cover",[
    bx(-.729,.729,-.94,-.925,3.705,3.838),
    bx(-.609,.609,-.94,-.925,3.836,4.580),
    bx(-.191,.191,-.925,-.905,3.859,4.251),
    bx(-.159,.159,-.906,-.885,3.891,4.219)],
    "Close the heel support opening","Rebated edge and M10 lock","Rear cradle",
    (0,-.11,0),cut=[rod((x,-.945,.58-HEIGHT),Y,.03,.00925) for x,_,_ in KEYS],
    **CRANE,apart=(0,-1.4,0))
pg("coverbolts","Cover screws","torque","Lock both covers.","Both locks seated")
screws("hatch",[(0,-.914,-3.875)],Y,10,.032,"Secure the heel cover",[hatch,spine],sunk=True)
screws("lid",[loc(-.13,.116,4.285)],neg(N),8,.036,"Retain the latch slide",[lid,doors[-1]],sunk=True)
# Include all internal returns in the bounds used by the broad phase.
for host in (spine,*doors.values()):
    host.placed=[q.moved(O) for q in host.placed]
    host.size=sorted((host.placed[0].hi[i]-host.placed[0].lo[i] for i in range(3)),reverse=True)
SUB=make()


def keys(offset,unlocked):
    stroke=.036*unlocked
    out=[]
    for q in parts(["pins"]):
        out.append(q.moved(wrist.add(q.turn((0,.036-stroke,0)),(0,0,offset))))
    import copy
    shorter=copy.copy(spring)
    shorter.add=coils(stroke)
    for q in parts(["springs"]):
        out.append(kit.Placed(shorter,wrist.add(q.off,(0,0,offset)),q.rot))
    return out


def illustrate():
    # Include the two rows of fastener callouts without clipping the heading.
    kit.draw(SUB,os.path.join(kit.HERE,"shells-apart.jpg"),size=(1800,1480))
    kit.draw(SUB,os.path.join(kit.HERE,"shells-together.jpg"),apart=0,names=False,
             size=(1100,900))


if __name__=="__main__":
    import shells_fit
    kit._turn()
    if "only" not in sys.argv:
        shells_fit.threads(sys.modules[__name__])
        shells_fit.check(sys.modules[__name__])
        check_closed()
        check_gaiter()
    errors=kit.check(SUB)
    if not errors and "only" not in sys.argv:
        kit.table(SUB)
        if "draw" in sys.argv:
            illustrate()
    sys.exit(bool(errors))
