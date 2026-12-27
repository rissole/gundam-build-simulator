"""Arm armour in metres, e out, f forward, z = -t. Run shells.py draw."""
import math
import os
import sys

import kit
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
    return kit._hull(pts+inside,
                     lambda p:min(kit._dot(n,p)-d for n,d in planes), faces)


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
    bx(.586,.636,-.09,.43,1.90,2.32),
    xy([(.401,.545),(.586,.407),(.636,.43),(.412,.597)],1.90,2.32),
    bx(.424,.587,.008,.270,1.93,2.12),
    plate([(.526,-.05,-1.78),(.526,.34,-1.78),(.636,.43,-1.90),(.636,-.09,-1.90)],X),
    plate([(.636,-.09,-2.32),(.636,.43,-2.32),(.536,.37,-2.430),(.536,-.04,-2.430)],X)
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
    bx(-.610,.610,-.925,-.875,3.70,4.91),
    bx(-.730,.730,-.925,-.875,3.704,3.839)],
    "Back both hinges with a rigid torque plate","Four bolts on each outrigger",
    "Rear sling",(0,-.15,0),cut=[bx(-.16,.16,-.94,-.86,3.89,4.22)],**CRANE,apart=(0,-.89,-.1))
pg("spinebolts","Spine bolts","torque","Tighten the spine bolts.","Heads level with the rear plate")
screws("spine",[(s*x,-.912,-t) for x in (.640,.688) for t in (3.730,3.820) for s in SIGNS],
       Y,12,.065,"Clamp the spine to the outriggers",[spine],sunk=True)
arm.cut.extend(rod((x,-.876,-t),Y,.032,.006) for x in (.640,.688) for t in (3.730,3.820))
pg("guard","Elbow shield","slide","Bring the shield up behind the elbow.","Key sits in the spine")
outline=[(-.8,2.94),(-.52,2.52),(.62,2.52),(.92,2.94),(1.,3.70),(-.872,3.70)]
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
    prism([(-.60,-2.66),(-.48,-2.42),(.58,-2.42),(.72,-2.66)],"y",-.945,-.925)],
    "Protect the leading edge","Four screws in shield","Lifting clamp",(0,-.12,0),
    carry="two-hand",mat="ochre",made="aluminium",apart=(0,-1.15,.47))
pg("pinbrow","Brow screws","bolt","Bolt the brow to the shield.","Brow fixed at both corners")
screws("brow",[(x,-.945,-2.585) for x in (-.49,-.12,.22,.595)],Y,10,.040,
       "Secure the brow strip",[brow,shield2])
pg("guards","Guard cheeks","guide","Hang both cheeks on the shield.","Drum caps exposed")
cheeks=[]
for s,no,name in [(-1,732,"Inner"),(1,733,"Outer")]:
    e=.810 if s<0 else .935
    # Split the pressing at the re-entrant corner to keep both prisms convex.
    span=sorted((s*e,s*(e+.05)))
    crease=(-.40,-3.30)
    heel=(-.875,-3.70)
    cheek=add(no,name+" guard cheek",[
        prism([(-.90,-2.985),(-.64,-2.99),crease,heel],"x",*span),
        prism([crease,(.06,-3.60),(.14,-3.70),heel],"x",*span),
        ox(s,e-.09,e,-.875,-.82,3.149,3.65)],
        "Shield the rear drum links","Three recessed M12 screws","Side clamp",
        (s*.10,0,0),**CRANE,
        cut=[ox(s,e-.002,e+.051,-.93,-.875,2.96,3.71)],apart=(s*.78,-.68,.08))
    cheeks.append(cheek)
pg("guardbolts","Cheek bolts","bolt","Bolt both cheeks to the shield.","Drums turn between the cheeks")
for s,e,c in [(-1,.78,cheeks[0]),(1,.90,cheeks[1])]:
    screws("braces"+c.pn,[(s*e,-.91,-t) for t in (3.21,3.39,3.58)],Y,12,.065,
           "Tie each cheek to the rear shield",[c,shield2],sunk=True)

# Rear pivot lanes are clear of the flank vents. Pins enter from the wrist
# end before the moving skirt closes the view under the sleeve.
HINGE = .642
F = -.898
T = (3.98,4.58)
def side_name(s):
    return "inner" if s<0 else "outer"


# Front seam has two flat bearing strips, both on e+f=1.660.
pg("doors","Gauntlet leaves","hoist","Hang the leaves on the door stand.","Window faces the cooler")
doors={}
for s,no,e in [(-1,735,.925),(1,736,1.075)]:
    group=side_name(s)
    # Folded shells with a deep front return on the inner door.
    skin = [ox(s,e-.05,e,-.585,.585,3.820,4.91),
            xy([(s*x,y) for x,y in [(.682,-.889),(e,-.585),
                (e-.05,-.566),(.672,-.826)]],3.851,4.91)]
    for t in T:
        skin += [rod((s*HINGE,F,-t-.059),Z,.118,.025,.018),
                 ox(s,HINGE,.709,-.906,-.852,t-.058,t+.058)]
    if s<0:
        skin += [xy([(-.925,.585),(-.585,.925),(-.564,.875),(-.875,.564)],3.820,4.910),
                 bx(-.585,.735,.875,.925,4.035,4.910),
                 prism([(.875,-4.035),(.925,-4.035),(.688,-3.755),(.638,-3.755)],'x',-.585,.735),
                 xy([(.735,.925),(.902,.758),(.867,.722),(.714,.875)],3.820,4.910)]
    else:
        skin += [xy([(.908,.752),(1.075,.585),(1.025,.564),(.873,.716)],3.820,4.910)]
    # The cooler intake opens through the outer flank. Two strips either
    # side of the mouth carry the five rim screws on that side.
    cuts = [rod((s*HINGE,F,-t-.060),Z,.120,.018) for t in T]
    if s<0:
        cuts += [bx(-.675,-.57,.640,1,3.7,4.035)]
    if s>0:
        cuts += [bx(.98,1.12,-.420,.420,3.77,4.695)]
        # The kit cuts the opening in the solid, but draws only add faces.
        # Draw the actual aperture so all three vanes remain visible.
        rim_parts = [bx(1.025,1.075,a,b,lo,hi) for a,b,lo,hi in
                     ((-.585,-.420,3.820,4.910),(.420,.585,3.820,4.910),
                      (-.420,.420,4.695,4.910))]
        skin[0].faces = [f for part in rim_parts for f in part.faces]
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
rim=add(739,"Intake rim",[
    bx(1.075,1.080,-.480,.480,3.72,3.780),
    bx(1.075,1.080,-.480,.480,4.64,4.700),
    bx(.992,1.075,-.415,.415,3.72,3.780),
    bx(.992,1.075,-.415,.415,4.640,4.695)] + [
    bx(1.075,1.080,*sorted((s*.42,s*.48)),3.78,4.64) for s in SIGNS],
    "Keep the intake open and stiffen the outer leaf","Ten M10 screws",
    "Intake sling",(.18,0,0),mat="ochre",carry="two-hand",made="aluminium",
    apart=(2.30,0,.16))
pg("rimbolts","Rim screws","bolt","Secure the intake rim.","Five screw heads per side")
screws("intake",[(1.080,s*.451,-t) for s in SIGNS for t in (3.868,4.05,4.23,4.41,4.62)],
       neg(X),10,.050,"Keep the rim clamped against the leaf",[rim,doors[1]],apart=(2.48,0,.16))
pg("vanes","Intake vanes","slide","Slide the vanes between the lips.","Three vanes over the fan")
VANES = (-.21,0,.21)
vane=add(740,"Intake vane",[
    bx(.963,1.040,-.017,.017,3.780,4.640),
    bx(1.040,1.08,-.026,.026,3.780,3.823),
    bx(1.040,1.08,-.026,.026,4.597,4.640)],
    "Screen the fan while leaving an air path","Two removable clips",
    "Two packing combs",(.15,0,0),at=[(0,y,0) for y in VANES],mat="dark",
    made="aluminium",apart=(2.68,0,.14))
pg("clips","Vane clips","push","Push each clip over a vane foot.","Six tabs bridge the joints")
for t in (3.780,4.640):
    add("741@"+str(t),"Vane clip",[bx(1.080,1.090,-.023,.023,-.048,.048)],
        "Bridge each vane to the rim","Two M8 points","Comb finger",(.063,0,0),
        at=[(0,y,-t) for y in VANES],
        cut=[rod((1.091,0,j),neg(X),.012,.0044) for j in (-.023,.023)],
        carry="pocket",mat="steel",apart=(2.96,0,.14))
pg("vanebolts","Clip screws","bolt","Tighten the vane clips.","Comb slides off")
screws("clips",[(1.09,y,-t+j) for y in VANES for t in (3.780,4.640) for j in (-.023,.023)],
       neg(X),8,.035,"Keep vane clips on the rim",[rim],apart=(3.08,0,.14))
vane.cut += [rod((1.09,0,-t),neg(X),.037,.004) for t in (3.803,4.617)]

A=1/math.sqrt(2)
U=(A,-A,0)
N=(A,A,0)
LATCH=(3.89,4.19,4.49,4.79)
def loc(u,n,t=0):
    return (.905+A*(u+n),.755+A*(-u+n),-t)
def slab(l,r,b,h,i,j):
    return xy([loc(x,y)[:2] for x,y in [(l,b),(r,b),(r,h),(l,h)]],i,j)

def latch(no,name,shapes,job,joint,held,way,**kw):
    return add(no,name,shapes,job,joint,held,way,at=[(0,0,-t) for t in LATCH],
               apart=(1.3 if group=="outer" else -.3,1.6,0),**kw)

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
        lambda p:min(outer.depth(p),-inner.depth(p)),outer.faces[:-2]+inner.faces[:-2]))
    return out


group="boot"
lip=add(747,"Rolling gaiter",gaiter(0),
    "Pay out the extra length ahead of the six wrist folds",
    "Beads in the cuff and AR-480","Split form before the palm",(0,0,0),
    mat="rubber",made="rubber",carry="two-hand",apart=(0,0,-1.6))
group="skirt"
pg("skirt","Skirt sectors","cradle","Fit the sectors around the cuff.","Outer gap faces the intake")
# The lower flange is bored out to the full cuff radius and split on f=0.
# A deep rebate at the cooler lets the cover telescope behind the lip.
sector=add(748,"Skirt sector",[
    bx(-.48,.58,.730,.780,4.730,5.315),
    xy([(-.76,.50),(-.48,.78),(-.46,.73),(-.71,.48)],4.730,5.315),
    xy([(.58,.78),(.86,.50),(.81,.48),(.56,.73)],4.730,5.315),
    bx(-.76,-.71,0,.50,4.730,5.315),
    bx(.81,.86,.458,.50,4.730,5.315),
    bx(.81,.86,0,.46,5.288,5.315),
    xy([(-.76,0),(-.76,.50),(-.48,.78),(.58,.78),(.86,.50),(.86,0)],5.280,5.315),
    half(.655,.610,5.377,.063)],
    "Slide under the closed leaves and hide the cylinders","Six radial screws into the cuff",
    "Wrist fixture",(0,.23,0),mirror="y",
    cut=[wrist.tube(5.316,.04,.610),bx(.598,.861,0,.458,5.270,5.288),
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
STUDS = (4.767,4.865)
for s,host in [(-1,spine),(1,doors[-1])]:
    def fy(a,b): return sorted((s*a,s*b))
    for x in (-.31,.31):
        for w,h in [(.017,.840),(.027,.898)]:
            host.cut += [bx(x-w,x+w,*fy(h,.935),STUDS[0]-.580-w,STUDS[1]+w)]
        sector.cut += [rod((x,.781,-t),neg(Y),.037,.008) for t in STUDS] if s==1 else []
    d=tuple(c*s for c in Y)
    points=[(x,0,-t) for x in (-.31,.31) for t in STUDS]
    add("749@"+str(s),"Track shoe",[
        rod((0,s*.780,0),d,.118,.0168,.0084),
        rod((0,s*.898,0),d,.009,.0268,.0084)],
        "Guide the skirt on the long tracks","Shoulder screw through the flange",
        "Track mouth",wrist.scale(d,.14),at=points,
        mat="brass",made="oil bronze",carry="pocket",apart=wrist.scale(d,1.55))
pg("studs","Shoulder screws","bolt","Bolt the shoes to the skirt.","Heads clear the tracks")
for s in SIGNS:
    screws("shoes"+str(s),[(x,s*.907,-t) for x in (-.31,.31) for t in STUDS],
           (0,-s,0),16,.155,"Keep the shoes on the moving sectors",[],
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
               "First thread",(.105,0,0),mirror="y",mat="steel",carry="pocket",
               tool="pin spanner",apart=(1.15,.04,-.23),
               cut=[rod((x+.011,y+j,-t),neg(X),.005,.002) for j in (-.007,.007)])

pg("cover","Wrist shutter","guide","Seat the shutter between the skirt tips.","Two side slots align")
group="second"
lower=add(750,"Wrist shutter",[bx(.860,.910,-.497,.497,5.060,5.307)],
    "Close the gap ahead of the cooler","Two shoulder buttons","Skirt sling",
    (.23,0,0),cut=window(.860,.910,.477,5.080,5.270),
    **CRANE,apart=(1.75,.16,-.51))
sector.cut += [rod((.861,.477,-5.270),neg(X),.023,.006)]
pg("buttons","Shutter buttons","thread","Fit the shoulder buttons.","Both heads enter the slots")
group="skirt"
button(751,"Shutter button",.894,.477,5.270,.860)

pg("apron","Intake apron","slide","Seat the apron above the shutter.","Narrow overlap at the wrist")
group="first"
apron=add(752,"Intake apron",[bx(.920,.970,-.497,.497,4.86,5.106)],
    "Bridge the gap to the fixed leaf","Two buttons from the shutter",
    "Wrist fixture",(.2,0,0),**CRANE,
    cut=window(.920,.970,.355,4.890,5.080),apart=(1.80,.16,-.1))
lower.cut += [rod((.911,s*.355,-5.080),neg(X),.023,.006) for s in SIGNS]
pg("apronbolts","Apron buttons","thread","Tighten both apron buttons.","Heads clear the outer leaf")
group="second"
button(753,"Apron button",.954,.355,5.080,.910)
pg("outerbolts","Outer guide","pin wrench","Lock the apron into the outer guide.","Two long slots show the travel")
group="first"
doors[1].cut += window(1.025,1.075,.436,4.688,4.888)
apron.cut += [rod((.971,s*.436,-4.888),neg(X),.023,.006) for s in SIGNS]
button(754,"Guide button",1.059,.436,4.888,.970)
pg("test","Cuff travel","runner","Draw the cuff back and return the cuff.","Both shutters nest behind the rim","test")

# Fit the two sliding plates on the cassette, then join the apron to
# the outer leaf through the two guide slots when latched.
ahead("cover","apronbolts","spine")
# Push from outside to release. Front and rear keys stay captive in
# the moving skirt, with the same pilot in both of the fixed holes.
HEIGHT=4.790
KEYS=[(x,0,-HEIGHT) for x in (-.217,.217)]
group="springs"
pg("spring","Cuff detents","press","Fit the four return springs.","Springs stand in the sockets")
sector.cut += [rod((x,.745,-HEIGHT),Y,.038,.018) for x,_,_ in KEYS]
for d,h in ((1,doors[-1]),(-1,spine)):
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
    errors=kit.check(SUB)
    if not errors and "only" not in sys.argv:
        kit.table(SUB)
        if "draw" in sys.argv:
            illustrate()
    sys.exit(bool(errors))
