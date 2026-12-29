#!/usr/bin/env python3
"""Double elbow. Metres in arm axes e, f, -t. See elbow.md."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit
import ring
from kit import Page, Sub, box, prism, rod, turned
from motor import Kitbag, X, Y, Z, neg, pol

P = Kitbag()
add, screws = P.add, P.screws
UP = [(0, 0, -.32)]
A, B = (0, .20, -2.75), (0, .20, -3.25)
ROOT, END = (0, -.44, -1.86), (0, -.68, -3.02)
BOLTS = [22.5+45*i for i in range(8)]


def axial(c, lo, hi, r, bore=0, m=32):
    return rod((lo, *c[1:]), X, hi-lo, r, bore, m=m)


def stations(c, e, r, angles=BOLTS):
    return [(e, c[1]+f, c[2]+z) for f,z,_ in (pol(r,i) for i in angles)]


def across(lo, hi):
    return (min(lo,hi), max(lo,hi))


def mirrored_screws(tag, page, pts, dia, length, job, host, apart):
    screws(tag, page, pts, neg(X), dia, length, job, [host], apart=(apart,0,0))
    screw = P[-1]
    screw.placed += [kit.Placed(screw, (-q.off[0], *q.off[1:]),
                                 ((-1,0,0), Y, Z)) for q in screw.placed]
    return screw


# Plate first. The cap screws are below the plate, inside pockets in the casting.
plate = add("AR-251", "Roll plate", "plate", [
    box(-.36,.36,-.4,.30,-1.76,-1.74)],
    "Bridges the eight spoke seats", "Eight M16 into the roll ring",
    "Split pad on the mast cart", way=UP, mat="steel", carry="crane",
    cut=[rod((0,0,-1.77),Z,.04,.080)]+[rod(p,Z,.025,.0088) for p in
         (pol(.3,a,-1.762) for a in BOLTS)], apart=(0,0,.34))
screws("plate", "plate", [pol(.3,a,-1.76) for a in BOLTS], Z, 16, .045,
       "Hang the plate from the eight spokes", [], apart=(0,0,.25))

# Cast the fork roots and the blade together. Keep both ram lanes open
# behind the central manifold. The plate projects over the milled relief.
bone_shapes = [
    box(-.36,.36,-.210,.30,-2.06,-1.76),
    box(-.180,.180,-.40,-.205,-2.033,-1.76),
    box(-.180,.180,-.30,-.205,-2.06,-2.03),
    box(-.110,.110,-.36,.30,-2.74,-2.06),
    axial(A,-.11,.11,.19)]
# Core the cable elbow and cast two separate oil galleries, each fed
# from the forearm pump or from a plugged-in mast coupling. The
# two arm feeds close at the casting before the mast can apply oil.
cuts = [axial(A,-.112,.112,.080),rod((0,0,-1.75),neg(Z),.55,.080),
        rod((0,-.37,-2.30),Y,.37,.080), kit.ball((0,0,-2.30),.080)]
cuts += [rod(pol(.3,a,-1.759),neg(Z),.020,.015) for a in BOLTS]
for s in (-1,1):
    for i,j in ((.245,.275),(.365,.395)):
        lo,hi = across(s*i,s*j)
        bone_shapes += [axial(ROOT,lo,hi,.065),
                        prism([(-.44,-1.795),(-.44,-1.92),(-.202,-1.92),(-.202,-1.795)],"x",lo,hi)]
    bone_shapes += [box(*across(s*.35,s*.395),-.24,-.175,-1.92,-1.795)]
    cuts += [axial(ROOT,*across(s*.235,s*.401),.0301),
             rod((s*.4,-.395,-1.86),(-s,0,0),.029,.006)]
    cuts += [rod(pt,(-s,0,0),.036,.0088) for pt in stations(A,s*.111,.128)]
    for t in (1.83,2.00):
        cuts.append(rod((s*.05,-.401,-t),Y,.025,.012))
    # Positive e feeds both head ends, negative e both rod ends. Drillings
    # terminate in a cast gallery inside the central cheek.
    cuts += kit.pipe([(s*.05,-.382,-1.83),(s*.05,-.34,-1.83),
                      (s*.05,-.34,-2),(s*.05,-.382,-2)],.009)
    # Dry insulated feed-throughs for the two spring-return cartridges.
    # Both pairs reach the main cable bore above the oil drillings.
    cuts += [rod((s*x,-.401,-1.800),Y,.365,.0022) for x in (.044,.056)]
    for t in (1.89,1.97):
        cuts += [rod((s*.145,-.401,-t),Y,.025,.012)]
        cuts += [rod((s*.145,-.382,-t),Y,.083,.009)]
for s,t in ((1,1.89),(-1,1.97)):
    cuts += [rod((-.145,-.30,-t),X,.290,.009)]
    cuts += [rod((s*.05,-.34,-t),Y,.04,.009)]

bone = add("AR-252","Forked lower bone","bone",bone_shapes,
           "Carries the upper axle and feeds the rams", "Eight tie screws into the roll plate",
           "Cart jack under the blade with a sling on the forks", way=UP, cut=cuts,
           made="cast titanium", carry="crane", tool="cart jack")
ties = [(s*.153, f,-2.06) for s in (-1,1) for f in (-.235,-.10,.055,.220)]
screws("block","ties",ties,Z,16,.315,"Pull the bone against the plate",[plate,bone],
       way=[(0,0,-.34)],apart=(.44,0,-.20))
# Body and seat volumes of four sealed purchases, shown de-energised
# and disconnected. Opening a cartridge withdraws its closure from the
# throat inside the same envelope. The section is used by frame_fit.
def barrier(t, y):
    return rod((.05,y,-t),Y,.004,.008)


ARM_FACE = -.476
MAST_FACE = -.485
mast_socket = add("AR-253","Breakaway socket","oil",
    [rod((.05,MAST_FACE,-2),Y,.085,.024,.008), rod((.05,-.4,-2),Y,.023,.012,.008),
     barrier(2,-.462)],
    "Joins the mast oil lines and closes on release", "M24 shoulder against the manifold",
    "Starts in the rear thread", way=[(0,-.16,0)], mirror="x", tool="spanner",
    mat="ochre", made="steel", ready="Sealed dry-break valve", apart=(.05,-.36,0))
# Two identical 24 V normally closed, pressure-balanced seats. These
# isolate in *either* direction. No arm-side hose needs to hold mast oil.
arm_socket = add("AR-264","Arm isolation valve","oil",
    [rod((.05,ARM_FACE,-1.83),Y,.076,.024,.008),
     rod((.05,-.400,-1.83),Y,.023,.012,.008),
     box(.005,.095,-.415,-.400,-1.860,-1.793),
     rod((.044,-.400,-1.800),Y,.007,.002),
     rod((.056,-.400,-1.800),Y,.007,.002),
     barrier(1.83,-.440)],
    "Shuts the forearm branch during mast operation", "Two M8 screws and a sealed nose",
    "Pilot enters the block before the two power pins", way=[(0,-.16,0)], mirror="x",
    cut=[rod((.05,ARM_FACE-.001,-1.83),Y,.025,.012),
         rod((.05,-.416,-1.83),Y,.017,.008)]+
        [rod((x,-.416,-1.83),Y,.017,.0044) for x in (.016,.084)],
    mat="dark", made="steel", ready="Sealed spring seat, balanced poppet and potted coil",
    apart=(.097,-.260,.105))
screws("isolate","oil",[(x,-.415,-1.83) for x in (-.084,-.016,.016,.084)],Y,8,.035,
       "Retain the isolation valves against the block",[bone],apart=(.08,-.36,.105))


def section(p, opened):
    """Placed hydraulic section of either sealed stock item with its seat open or shut."""
    assert p is mast_socket or p is arm_socket
    if not opened:
        return p.placed
    return kit.Piece(p.pn, p.name, p.page, p.add[:-1], p.job, p.joint, p.holds,
                     cut=p.cut, mirror="x").placed


# The same 36-tooth involute blank indexed one bolt round for the second
# station. Gear coordinates (radial, radial, axial) map to (f, -t, e).
gears = []
for c,tag,phase in ((A,"fixed",0),(B,"rolling",45)):
    raw = ring.gear((0,0),.11,.17,36,.5/36,phase,.080)
    gear = add("AR-254@"+tag,"Elbow gear",tag,[kit._put(raw,((Z,X,Y),c))],
               "Divides the bend equally between the two axles",
               "Eight M16 against the eye", "Hoist and centre pilot",
               way=[(.30,0,0)], mirror="x", mat="steel", made="case hardened steel",
               carry="crane", tool="hoist", apart=(.12,0,0))
    # Catalogue by tip diameter. A box around the 45° copy would give
    # the same wheel two sizes because it spans gaps instead of tips.
    gear.size = [2*(.25+.95*.5/36)]*2+[.060]
    gears.append(gear)
    pts = stations(c,.15,.128)
    gear.cut += [rod(p, X,.021,.015) for p in pts]
    mirrored_screws(tag,tag,pts,16,.070,"Clamp each gear to its eye",gear,.24)

# The ears wrap underneath the moving ram. Their long webs turn edge-on
# in the swept barrel lane. The two plates are handed in the same arm.
links = [box(.18,.23,.018,.38,-3.25,-2.75),
         box(.18,.23,-.115,.04,-3.165,-2.835),
         box(.125,.184,-.695,-.082,-3.175,-2.945),
         box(.125,.395,-.69,-.53,-3.175,-3.115)]
for i,j in ((.245,.275),(.365,.395)):
    links += [axial(END,i,j,.065), box(i,j,-.74,-.625,-3.145,-3.02)]
holes = [axial(END,.235,.402,.0301),rod((.40,-.68,-3.065),neg(X),.029,.006)]
for c in (A,B):
    links.append(axial(c,.18,.23,.182))
    holes.append(axial(c,.17,.24,.095))
link = add("AR-255","Elbow link","links",links,
           "Keeps the axle centres half a metre apart and turns with the ram",
           "Two flanged bushes and the drums", "Cart pilot bars through the eyes",
           way=[(.42,0,0)], cut=holes, mirror="x", carry="crane", tool="hoist",
           made="forged titanium", mat="dark", apart=(.53,0,0))

# A pair of identical saddles drops over the two inner webs. Free lane
# between bars is e ±.100 and f -.570 .. -.460.
def guide_shapes():
    shapes = [box(-.101,.101,-.600,-.570,-3.05,-3.01)]
    for s in (-1,1):
        shapes += [box(*across(s*.100,s*.124),-.60,-.57,-3.05,-2.925),
                   box(*across(s*.12,s*.18),-.60,-.57,-2.945,-2.925)]
    return shapes


guide = add("AR-263","Line guide","guide",guide_shapes(),
            "Keeps the cable and oil hoses between the links", "Screws through both hooks",
            "Hooks over both webs", way=[(0,0,.21)], at=[(0,0,0),(0,.14,0)],
            mat="dark", made="aluminium", apart=(0,-.35,.23))
guide.cut += [rod((s*.150,-.585,-2.924),neg(Z),.022,.0065) for s in (-1,1)]
link.cut += [rod((.150,f,-2.944),neg(Z),.026,.006) for f in (-.585,-.445)]
screws("guide","guide",[(s*.15,f,-2.925) for s in (-1,1) for f in (-.585,-.445)],
       neg(Z),12,.040,"Fasten the line guides",[],apart=(0,-.35,.45))

# Feed the bushes from the outside onto the pilot bars before the links.
# The screw press then draws each shaft through both eyes, from one side.
twice = [(0,0,0),(0,0,-.5)]
bush = add("AR-256","Link bush","bush",
           [axial(A,.1702,.18,.110,.0802),axial(A,.18,.23,.095,.0802)],
           "Carries the turning link clear of the gear face", "Press fit into the link",
           "Cart pilot through the centre", way=[(.17,0,0)], mirror="x", at=twice,
           tool="pilot bar", mat="brass", made="oil bronze", apart=(.345,0,0))
shaft = add("AR-257","Hollow axle","press",
            [axial(A,-.56,.56,.080,.035),axial(A,-.60,-.56,.079,.035),
             axial(A,.56,.60,.079,.035)],
            "Pins both links through the gears and eye", "Press fit through eye and two end nuts",
            "Mast screw press and hoist", way=[(1.08,0,0)], at=twice, tool="screw press",
            carry="crane", mat="steel", made="ground steel", apart=(1.85,0,-.59))
add("AR-258","Thrust washer","washers",[axial(A,.2302,.235,.115,.0802)],
    "Keeps the link off the drum", "Trapped against drum shoulder", "On the axle",
    way=[(.41,0,0)], at=twice, mirror="x", made="oil bronze", mat="brass", apart=(.63,0,0))
# One casting, solid round the bore: nothing could core or see a hollow here.
drum = add("AR-259","Elbow drum","drums",
    [axial(A,.235,.475,.158,.080),
     rod((.475,*A[1:]),X,.045,.158,.080,.250,m=48),
     axial(A,.520,.56,.25,.080,48),axial(A,.56,.61,.25,.125,48)],
    "Guards the exposed shaft and backs the thrust washer", "Axle nut on the outer web",
    "Hoist on a rim sling", way=[(.42,0,0)], at=twice, mirror="x",
    carry="crane", made="cast aluminium", mat="frame", tool="hoist", apart=(.78,0,0))
drum.kg = 87.1                                # its accepted model, measured
# Four holes for the two pins, so the spanner finds a grip every quarter turn.
add("AR-260","Axle nut","nuts",[axial(A,.56,.60,.108,.079)],
    "Sets the running clearance at each end", "158 mm prevailing torque thread", "Starts on the axle",
    cut=[rod(p,neg(X),.021,.009) for p in stations(A,.601,.094,(0,90,180,270))],
    way=[(.08,0,0)], at=twice, mirror="x", mat="steel", tool="pin spanner", apart=(.90,0,0))
add("AR-261","Drum cap","caps",
    [axial(A,.61,.625,.180),axial(A,.625,.66,.105),axial(A,.585,.61,.125,.114)],
    "Seals the press passage against dirt", "Threaded lip in drum mouth",
    "Thread catches in the mouth", way=[(.09,0,0)], at=twice, mirror="x",
    tool="strap wrench", mat="dark", made="aluminium", apart=(1.05,0,0))

pins = []
for c,tag,angle in ((ROOT,"upper",0),(END,"lower",-90)):
    pin = add("AR-262@"+tag,"Ram pin",tag,[axial(c,.245,.395,.03), axial(c,.395,.410,.056)],
              "Lets the eye swing between the fork cheeks", "Head screw to outer cheek",
              "Close sliding fit", way=[(.19,0,0)], mirror="x", mat="steel", tool="mallet",
              made="hard chrome steel", apart=(.38,-.08,0))
    pins += [pin,mirrored_screws(tag,tag,stations(c,.410,.045,[angle]),12,.035,
                                "Lock the ram pin head",pin,.51)]


def page(key,title,control,tell,see,kind="build"):
    return Page(key,title,control,"rig",tell,see,kind=kind,extra=18 if kind=="test" else 0)


pages = [
    page("plate","Roll plate","bolt","Bolt the plate to the spokes.","Eight heads under the plate"),
    page("bone","Lower bone","jack","Raise the lower bone.","Heads vanish into the pockets"),
    page("ties","Tie screws","torque","Tighten the tie screws.","The cart pad drops clear"),
    page("oil","Oil changeover","thread","Fit both mast sockets and both isolation valves.","Two dark valves above the brass sockets"),
    page("fixed","Fixed gears","seat","Seat the fixed gears.","Opposing teeth point down"),
    page("rolling","Rolling gears","index","Index the gears on the forearm eye.","A tooth enters each gap"),
    page("bush","Link bushes","slide","Slide on the bronze bushes.","Four flanges face the gears"),
    page("links","Side links","press","Press the links onto the bushes.","Two empty eyes behind the elbow"),
    page("guide","Line guides","hook","Hook both guides over the links.","A clear lane between the bars"),
    page("press","Axle press","wind","Wind the axles through the eyes.","Both threaded ends emerge"),
    page("washers","Thrust faces","slide","Slide on the thrust washers.","A bronze rim at each end"),
    page("drums","Elbow drums","hoist","Seat the drums on the washers.","Dark links between drums and gears"),
    page("nuts","Axle nuts","torque","Tighten the four axle nuts.","Matching thread ends"),
    page("bend","First bend","turn","Turn the elbow on the cart.","The links travel half as far","test"),
    page("caps","Drum caps","thread","Close the drum caps.","The dark hubs hide the nuts"),
    page("upper","Barrel pins","pin","Pin the barrels to the bone.","Both barrels can swing"),
    page("lower","Rod pins","lock","Lock the rod eyes to the links.","Four heads flush against the forks")]
SUB = Sub("elbow","Geared elbow",(251,299),(-.66,.66,-.8,.50,-3.55,-1.70),pages,P,view=(43,18))


def carrier(angle):
    return turned(A,X,angle/2)


def pose(angle):
    """Forearm rotates half the bend relative to the already turning links."""
    R,d = carrier(angle)
    S,h = turned(B,X,angle/2)
    return kit._mm(R,S),tuple(v+w for v,w in zip(kit._mv(R,h),d))


def group(q):
    if q.piece.page in {"links","bush","lower","guide"}:
        return 1
    if q.piece.page == "rolling" or (q.piece.page in {"press","washers","drums","nuts","caps"}
                                    and q.hi[2] < -2.99):
        return 2
    return 0


def moving(angle):
    transforms = [None,carrier(angle),pose(angle)]
    return [q.moved(transforms[group(q)]) if group(q) else q for p in P for q in p.placed]


def shut_in(q):
    """Hollows with no way out, in a turned part on axle A: flood its half
    section from outside, 2.5 mm a square, and count what stays dry."""
    h = .0025
    n,m = round((q.hi[0]-q.lo[0])/h)+4,round((q.hi[1]-A[1])/h)+3
    air = {(i,j) for i in range(n) for j in range(m)
           if q.depth((q.lo[0]+(i-1.5)*h,A[1]+(j+.5)*h,A[2]))<=0}
    todo = [(0,0)]
    air.remove((0,0))
    for i,j in todo:
        for k in ((i+1,j),(i-1,j),(i,j+1),(i,j-1)):
            if k in air:
                air.remove(k)
                todo.append(k)
    return len(air)


def check_drum():
    """The drum as it was drawn, with its shut-in hollow, must be refused."""
    import copy
    old = copy.copy(drum)
    old.add = [axial(A,.235,.56,.107,.080),axial(A,.235,.475,.158,.130),
               axial(A,.235,.257,.130,.107),rod((.475,*A[1:]),X,.045,.158,.130,.250,m=48),
               axial(A,.520,.610,.25,.223,48),axial(A,.54,.56,.225,.107),axial(A,.56,.61,.225,.125)]
    assert not shut_in(drum.placed[0]) and shut_in(kit.Placed(old,(0,0,0)))>500
    print("Drums solid. The hollow one is refused.")


def check_faces():
    """Inspect seats on actual pieces, including holes and thread bottoms."""
    import frame
    spokes = [q for p in ring.P if kit.short(p.pn) in ("AR-212","AR-213") for q in p.placed]
    flange = plate.placed[0]
    head = bone.placed[0]
    for q in P[1].placed:
        # Axis at the centre of the seated head.
        x,y = [(a+b)/2 for a,b in zip(q.lo[:2],q.hi[:2])]
        assert abs(q.hi[2]+1.715) < 1e-7
        assert flange.depth((x,y,-1.75)) < -.0087
        assert head.depth((x,y,-1.768)) < -.0079
        assert max(b.depth((x,y,-1.715)) for b in spokes) < -.0029
        assert max(b.depth((x,y,-1.711)) for b in spokes) > .0005
        for a in range(0,360,30):
            dx,dy,_ = pol(.011,a)
            assert flange.depth((x+dx,y+dy,-1.741)) > .0008
            assert max(b.depth((x+dx,y+dy,-1.739)) for b in spokes) > .0008
    for x,y,z in ties:
        assert flange.depth((x,y,-1.75)) < -.006
        assert flange.depth((x,y,-1.742)) > .0005
        assert head.depth((x,y,-1.95)) < -.006
        assert flange.depth((x+.011,y,-1.759)) > .0005
        assert head.depth((x+.011,y,-1.761)) > .0005
    for t in (1.75,1.80,1.92,2.15,2.295):
        body = flange if t < 1.76 else head
        for a in range(0,360,30):
            assert body.depth(pol(.079,a,-t)) < -.0005
    for s in (-1,1):
        for e,t in ((.05,2),(.05,1.83),(.145,1.89),(.145,1.97)):
            assert head.depth((s*e,-.38,-t)) < -.003
            assert head.depth((s*e+.015,-.39,-t)) > .001
    eye = frame.AXLE_LUG.placed[0]
    for c,host,g in ((A,head,gears[0]),(B,eye,gears[1])):
        for s,wheel in zip((1,-1),g.placed):
            for x,y,z in stations(c,.11,.128):
                assert host.depth((s*.080,y,z)) < -.004
                assert host.depth((s*.074,y,z)) > .0005
                assert wheel.depth((s*.132,y,z)) < -.0079
                assert wheel.depth((s*.159,y,z)) < -.008
                for _,f,h in stations((0,y,z),0,.012,range(0,360,45)):
                    assert host.depth((s*.109,f,h)) > .0005
                    assert wheel.depth((s*.111,f,h)) > .0005
            for _,y,z in stations(c,0,.079,range(0,360,15)):
                assert host.depth((0,y,z)) < -.0009
                assert wheel.depth((s*.14,y,z)) < -.0009
                assert bush.placed[0].depth((.195,y,z+.5*(c==B))) < -.001
                assert shaft.placed[0].depth((s*.4,y,z+.5*(c==B))) > .0009
    for q,c in zip(shaft.placed,(A,B)):
        for x in (-.58,-.48,0,.48,.58):
            assert q.depth((x,.234,c[2])) < -.0009
            assert q.depth((x,.236,c[2])) > .0009
    print("Seats in ring spokes, plate, block and both eyes. Eight spoke screws, eight ties, 32 gear screws.")


def check_teeth():
    """Use one complete pitch in link coordinates. Repeats seven times in a bend."""
    fixed,roller = (g.add[0] for g in gears)

    def profile(g,c,sign):
        return {(.14,y,z) for face in g.faces for x,y,z in face[1]
                if abs(y-.20)<.106 and sign*(z-c[2])>.21}

    a = profile(fixed,A,-1)
    b = profile(roller,B,1)
    assert a and b

    def peak(points,source,target,first,second,other):
        r,d = turned(source,X,first)
        s,h = turned(target,X,-second)
        m = kit._mm(s,r)
        k = [v+w for v,w in zip(kit._mv(s,d),h)]
        return max(other.depth(tuple(u+v for u,v in zip(kit._mv(m,p),k))) for p in points)

    nearest = -1
    for i in range(101):
        phi = i/10
        for error in (0,.15,-.15):
            high = max(peak(a,A,B,-phi,phi+error,roller),
                       peak(b,B,A,phi+error,-phi,fixed))
            if error:
                assert high>0, ("lost mesh",phi,error,high)
            else:
                assert high<0, ("collision",phi,high)
                nearest = max(nearest,high)
    print(f"101 phases per pitch, minimum sampled tooth clearance {-nearest*1000:.3f} mm, both flanks engage within 0.15°")


def check_bend():
    """In the links' frame the shafts, bushes and drum skins are circular
    about fixed centres. Only the eyes and fixed block change their outside
    profiles. Check them against the other bodies at each bend."""
    import frame
    import ram
    lug = frame.AXLE_LUG.placed[0]
    for angle in sorted(set(range(0,141,5))|{1,99,101,139}):
        parts = moving(angle)
        top = [q for q in parts if q.piece.page in ("bone","oil","ties","upper","plate")]
        bottom = lug.moved(pose(angle))
        cylinders = ram.moving(angle)
        for q in parts:
            if q.piece.page == "drums":
                for component in cylinders:
                    assert not kit.meet(q,component,budget=200), (angle,q.key,component.key)
            if group(q) != 2:
                assert not kit.meet(q,bottom,budget=150), (angle,q.key,bottom.key)
            if group(q) != 0:
                for fixed in top:
                    assert not kit.meet(q,fixed,budget=150), (angle,q.key,fixed.key)
        r,d = carrier(angle)
        s,k = pose(angle)
        assert math.dist(tuple(a+b for a,b in zip(kit._mv(r,B),d)),
                         tuple(a+b for a,b in zip(kit._mv(s,B),k))) < 1e-8
    print("33 poses, 0 to 140° including mast and roll limits. Block, pins, links, forearm eye and drums against rams clear.")


if __name__ == "__main__":
    failed = kit.check(SUB)
    if failed:
        sys.exit(1)
    if not kit.ONLY:
        check_drum()
        check_faces()
        check_teeth()
        check_bend()
        kit.table(SUB)
        if "draw" in sys.argv:
            kit.draw(SUB,os.path.join(kit.HERE,"elbow-apart.jpg"))
            kit.draw(SUB,os.path.join(kit.HERE,"elbow-together.jpg"),0,names=False,size=(1100,900))
        print("All checks pass.")
