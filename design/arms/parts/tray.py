#!/usr/bin/env python3
"""Three independent four-way valves in arm axes (e, f, -t). See tray.md."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit
import frame
from frame import bx, X, Y, Z, neg
from motor import Kitbag
from kit import Page, Sub, rod, pipe

P = Kitbag()
add, screws = P.add, P.screws
SIDES = (-1, 1)
AXES = (3.870, 4., 4.130)
RAM_PORTS = {t: [(s*.028,.540,-t) for s in SIDES] for t in AXES[::2]}
COOLER = (.310, .355, -4.)
MOUNT_PAGES = {"dock", "lock"}
FRONT = [(0,.24,0)]
BACK = [(0,-.12,0)]

# Four separate cores in the casting. In order from the rear, the
# pressure tree, return fork and two crossing wrist lines.
A, B, PRESS, RETURN = frame.TRAY
routes = {k: [] for k in "ABPT"}
for name, (x,t), y in zip("ABPT",frame.TRAY,(.340,.340,.294,.318)):
    routes[name].append([(x,.264,-t), (x,y,-t)])
routes["P"].append([(.125,.294,-3.965),(0,.294,-3.965)])
routes["T"].append([(.065,.318,-4.050),(-.056,.318,-4.050)])
for name, x, y in (("P",0,.294),("T",-.056,.318),("T",.056,.318)):
    routes[name].append([(x,y,-3.870),(x,y,-4.130)])
    for t in AXES:
        routes[name].append([(x,y,-t),(x,.357,-t)])
for name, (x,t), s in (("A",A,-1),("B",B,1)):
    routes[name].append([(x,.340,-t),(s*.028,.340,-t),(s*.028,.340,-4),(s*.028,.357,-4)])

cores = [c for group in routes.values() for route in group for c in pipe(route,.007)]
body = add("AR-381","Valve bed","bed",[
    bx(-.240,.240,.250,.356,3.790,4.202), bx(.240,.355,.280,.355,3.951,4.049)],
    "feeds all three valves through four separate cores","four tapped pilots on the bridge",
    "bench jaws on the ends", way=FRONT, cut=cores, mat="frame", made="cast aluminium",
    tool="hoist", carry="crane", apart=(0,-.03,0))
for x,_,z in frame.POSTS:
    body.cut += [rod((x,.249,z),Y,.056,.0155), rod((x,.304,z),Y,.018,.0066),
                 rod((x,.321,z),Y,.036,.013)]
for x,t in frame.TRAY:
    body.cut += [rod((x,.249,-t),Y,.019,.012), rod((x,.249,-t),Y,.005,.019)]
add("AR-382","Dock spigot","tails",[
    rod((0,.204,0),Y,.046,.011,.007), rod((0,.250,0),Y,.004,.018,.007),
    rod((0,.254,0),Y,.013,.012,.007)],"mates to the lip seal in the bridge",
    "M24 shoulder thread and tapered seat","first thread",at=[(x,0,-t) for x,t in frame.TRAY],
    cut=[rod((s*.014,.249,0),Y,.003,.0018) for s in SIDES],
    mat="steel",way=BACK,tool="pin spanner",carry="pocket",apart=(0,-.17,0))

# Flush rear connector, with a through terminal below the oil galleries.
body.cut += [rod(frame.PLUG,Y,.020,.041), bx(-.010,.010,.249,.270,4.17,4.199),
             rod((0,.269,-4.190),Y,.088,.007)]
plug = add("AR-383","Valve tray plug","feed",kit.contacts(frame.PLUG,neg(Y),.007)+[
    rod(frame.PLUG,Y,.020,.041),bx(-.010,.010,.25,.270,4.170,4.199),
    rod((0,.270,-4.190),Y,.086,.0069)],"links the power strip to the forearm",
    "keyed recess and twin screws","push fit",mat="ochre",made="ceramic and copper",
    way=BACK,ready="five oil-tight feedthroughs potted in one insulator",apart=(0,-.25,0))
screws("feed","feed",[(x,.258,-4.149) for x in (-.018,.018)],Y,6,.030,
       "seat the feedthrough flush with the back",[plug,body],sunk=True,apart=(0,-.315,0))

# H-shaped printed power strip on the bed. One pair of sprung wipers
# under each bobbin and a lateral contact at the cooler socket.
body.cut += [rod(COOLER,neg(Y),.042,.040),bx(.250,.272,.340,.356,3.992,4.008)]
cooler = add("AR-384","Cooler power socket","power",
             [rod(COOLER,neg(Y),.042,.040)],"supplies the fan and oil pump",
             "interference fit in the wing","interference fit",way=FRONT,
             cut=kit.contacts(COOLER,neg(Y),.008,play=.0005),mat="ochre",
             made="ceramic and copper",ready="potted connector with recessed contacts",
             tool="mallet",apart=(.16,.05,0))
strip = add("AR-385","Valve power strip","power",[
    bx(-.141,.141,.356,.364,4.180,4.198),
    bx(.140,.261,.356,.364,3.991,4.009),
    bx(.250,.270,.340,.356,3.992,4.008)] +
    [bx(x-.012,x+.012,.356,.364,3.825,4.188) for x in (-.128,.128)] +
    [bx(x-.008,x+.008,.364,.446,t-.005,t+.005)
     for x in (-.128,.128) for t in AXES],
    "powers each winding through a separate pair of wipers",
    "printed spring contacts and four screws","bench clip",mat="green",
    made="copper on glass laminate",way=FRONT,apart=(.28,.08,0))
screws("strip","pads",[(x,.364,-t) for x in (-.128,.128) for t in (3.836,4.181)],
       neg(Y),6,.022,"secure the power strip",[strip,body],apart=(.31,.16,0))

# A and B of the middle block point back to the bed. The two others
# have front outlets to the ram hoses. Five ports across each bore.
seats = [(x,0,-t) for t in AXES for x in (-.056,0,.056)] + [(x,0,-4) for x in (-.028,.028)]
for x,_,z in seats:
    body.cut.append(rod((x,.354,z),Y,.003,.011))
add("AR-386","Gallery packing","seals",[rod((0,.354,0),Y,.002,.011,.007)],
    "seals one oil path at the block","groove under the block","grease",
    at=seats,way=FRONT,mat="rubber",made="nitrile rubber",carry="pocket",apart=(0,.065,0))
blocks = []
for twist in (True,False):
    holes = [rod((-.093,.480,0),X,.186,.0121)]
    for s in SIDES:
        holes.append(rod((.082*s,.480,0),(s,0,0),.011,.018))
    for i in range(-2,3):
        back = twist or i%2 == 0
        holes.append(rod((i*.028,.480,0),neg(Y) if back else Y,.125 if back else .061,.004))
        if not back:
            holes.append(rod((i*.028,.524,0),Y,.017,.008))
    # Clearance holes on the flanks keep the port bores intact.
    holes += [rod((x,.355,z),Y,.186,.0044) for x in (-.073,.073) for z in (-.028,.028)]
    blocks.append(add("AR-387" if twist else "AR-388",
        "Twist valve block" if twist else "Ram valve block","blocks",
        [bx(-.092,.092,.356,.540,-.042,.042)],
        "meters oil to the twist vane" if twist else "meters oil to a wrist ram",
        "four M8 into the bed","bench hold-down",way=FRONT,cut=holes,carry="two-hand",
        at=[(0,0,-4)] if twist else [(0,0,-t) for t in RAM_PORTS],
        mat="dark",made="honed steel",apart=(0,.135,0)))
# Kitbag.screws cuts in world coordinates, the blocks are local copies.
screws("valves","bolt",[(x,.540,-t+z) for t in AXES for x in (-.073,.073) for z in (-.028,.028)],
       neg(Y),8,.205,"clamp the blocks over the seals",[body],apart=(0,.30,0))

# Wet armature. End chambers communicate through the axial balance bore.
# The two inner lands shut A and B in neutral. The outer pair keeps tank
# pressure off the springs. All three spools use the same stroke.
STROKE = .011
offsets = [(0,.480,-t) for t in AXES]
spool = add("AR-389","Balance spool","spools",[
    rod((-.125,0,0),X,.250,.006,.002)] +
    [rod((s*x-w/2,0,0),X,w,r,.002) for s in SIDES
     for x,w,r in ((.028,.012,.012),(.080,.016,.012),(.1155,.019,.011))],
    "selects either feed direction or closes both working ports",
    "sliding lands and opposed springs","oiled bore and bench stop",at=offsets,
    way=[(.24,0,0)],mat="steel",made="ground magnetic steel",apart=(.40,.135,0))
def ends(n,name,page,shapes,job,joint,holds,dx,**kw):
    return add(f"AR-{n}",name,page,shapes,job,joint,holds,
               at=offsets,mirror="x",way=[(.135,0,0)],apart=(dx,.135,0),**kw)

ends(390,"Armature tube","tubes",[
    rod((.082,0,0),X,.079,.018,.0121),kit.hexa((.092,0,0),X,.009,.044)],
    "guides the outer land and seals the magnet chamber",
    "M36 shoulder thread","first thread",.185,
    cut=[rod((.081,0,0),X,.081,.0121),rod((.150,0,0),X,.012,.014)],
    mat="steel",made="nonmagnetic steel",tool="torque wrench")
ends(391,"Centring spring","springs",[rod((.125,0,0),X,.025,.010,.007)],
    "brings the spool to centre with the winding off","between plunger and pole",
    "bench spring fork",.260,mat="steel",made="spring steel",carry="pocket")
ends(397,"Travel stop","stops",[rod((.136,0,0),X,.020,.005)],
    "limits stroke while venting the end of the spool",
    "press fit in the pole","spring fork mandrel",.300,
    cut=[rod((.135,0,0),X,.010,.0025),rod((.143,-.006,0),Y,.012,.0018)],
    mat="brass",made="bronze",carry="pocket")
ends(392,"Magnet pole","poles",[rod((.150,0,0),X,.011,.014),rod((.161,0,0),X,.012,.018)],
    "closes the tube and attracts the spool","sealed fine thread in the tube",
    "first thread",.320,cut=[kit.hexa((.166,0,0),X,.008,.010),rod((.149,0,0),X,.007,.005)],
    mat="frame",made="soft magnetic steel",tool="torque wrench",carry="pocket")
ends(393,"Selector winding","coils",[rod((.101,0,0),X,.052,.034,.0182)],
    "pulls the spool towards the live pole","slips over tube onto wipers",
    "light push fit on wipers",.410,mat="copper",made="enamelled copper on resin")
ends(394,"Winding collar","collars",[rod((.153,0,0),X,.008,.026,.018)],
    "retains the winding against the tube flats","M36 fine thread on tube",
    "first thread",.470,cut=[rod((.157,s*.022,0),X,.005,.002) for s in SIDES],
    mat="dark",tool="pin spanner",carry="pocket")

# Hoist through four eyes, steer by either side rail. The handles run
# along t, level at the mast with the elbow held at 90 degrees.
EYES = [(x,.400,-t) for x in (-.169,.169) for t in (3.814,4.174)]
for x,y,z in EYES:
    body.cut.append(rod((x,.329,z),Y,.028,.008))
add("AR-395","Tray lifting eye","eyes",[
    rod((0,-.070,0),Y,.026,.008),rod((0,-.044,0),Y,.024,.015),
    rod((-.009,0,0),X,.018,.027,.015)],"receives a sling hook",
    "M16 shoulder thread","first thread",at=EYES,way=FRONT,
    mat="ochre",made="forged steel",apart=(0,.30,0))
bars = add("AR-396","Tray grab bar","handles",
    [rod((.425,.30,-4.164),Z,.328,.020)] +
    [rod((.258,.30,-t),X,.167,.020) for t in (3.836,4.164)] +
    [bx(.240,.258,.255,.345,t-.019,t+.019) for t in (3.836,4.164)],
    "lets the operator guide the last pull","two feet with two M10 each",
    "bench clamp",way=[(.18,0,0)],mirror="x",mat="yellow",made="forged aluminium",
    apart=(.23,0,0))
# Drill the right-hand bar once. Its rotated copy inherits the four holes.
bars.cut += [rod((.239,y,-t),X,.020,.0055) for t in (3.836,4.164) for y in (.270,.330)]
for s in SIDES:
    screws("grab"+("outer" if s>0 else "inner"),"feet",
           [(s*.258,y,-t) for t in (3.836,4.164) for y in (.270,.330)],(-s,0,0),
           10,.040,"lock the grab bar to the bed",[body],apart=(s*.315,0,0))
# Seat 321, pilot tip 300, screw tip 271. Leave 10 mm at blind end.
screws("pilots","lock",[(x,.321,z) for x,_,z in frame.POSTS],neg(Y),12,.050,
       "draw the bed onto the pilot shoulders",[body],way=[(0,.31,0)],apart=(0,.46,0))


def page(key,title,control,cue,sign,kind="build",seconds=0):
    return Page(key,title,control,"mast" if key in MOUNT_PAGES else "bench",cue,sign,
                kind=kind,extra=seconds)


pages = [
    page("bed","Valve bed","hoist","Clamp the valve bed.","Jaws close on the ends"),
    page("tails","Oil spigots","thread","Seat all four oil spigots.","Four shoulders flush"),
    page("feed","Power feed","plug","Fit the valve tray plug.","Key between the five pins"),
    page("power","Pump socket and strip","press","Press the pump socket and strip home.","Six pairs of contacts upright"),
    page("pads","Strip screws","bolt","Fasten the power strip.","Four heads against the strip"),
    page("seals","Oil galleries","seal","Set the gallery packings in the bed.","Eleven dark rings"),
    page("blocks","Valve blocks","place","Centre the twist block between the ram blocks.","Two pairs of hose ports face out"),
    page("bolt","Block screws","bolt","Clamp the valve blocks.","All three blocks flat"),
    page("spools","Balance spools","slide","Slide a spool through each valve.","Even lengths of steel at both ends"),
    page("tubes","Armature tubes","thread","Seat the armature tubes.","Six flats against the blocks"),
    page("springs","Centring springs","load","Load the centring springs.","Springs under the forks"),
    page("stops","Travel stops","centre","Centre the stops inside the springs.","Cross drillings clear"),
    page("poles","Magnet poles","turn","Close the armature tubes with the poles.","Forks slide free"),
    page("coils","Selector windings","slide","Slide the windings onto the tubes.","Each winding touches its wipers"),
    page("collars","Winding collars","thread","Retain the windings with the collars.","Collars against the bobbins"),
    page("test","Spool travel","pulse","Test both directions on each valve.","Oil flags swap sides then settle","test",42),
    page("eyes","Lifting eyes","thread","Fit the four lifting eyes.","Eye openings line up"),
    page("handles","Grab bars","clamp","Clamp a grab bar to each side.","Two level handles"),
    page("feet","Bar feet","bolt","Fasten the bar feet.","Both clamps release"),
    page("dock","Bridge pilots","pull","Lower the valve tray onto the bridge pilots.","Pilot shoulders touch the bed","carry",64),
    page("lock","Pilot screws","bolt","Bolt the valve tray to the bridge.","Sling goes slack"),
]
SUB = Sub("tray","Valve tray",(381,429),(-.45,.45,.204,.82,-4.205,-3.78),pages,P,
          moves=[("spool stroke",{"AR-389"},lambda u: ((2*u-1)*STROKE,0,0),
                  {"AR-391"})],view=(35,20),down={"mast":neg(Y),"bench":neg(Y)})

def line(a,b,step=.001):
    n = math.ceil(math.dist(a,b)/step)
    return [tuple(x+(y-x)*k/n for x,y in zip(a,b)) for k in range(n+1)]


def flow():
    # Probe the cored routes including branch junctions. Require every cut
    # to reach its own outlet and stay away from every other net.
    bed = body.placed[0]
    spans = {}
    for key,paths in routes.items():
        points = {v for path in paths for p,q in zip(path,path[1:]) for v in line(p,q)}
        spans[key] = points
        assert all(bed.depth(v) <= 1e-8 for v in points), key
        for other,other_points in spans.items():
            if key == other:
                continue
            assert min(math.dist(a,b) for a in points for b in other_points) >= .020, (key,other)
    holes = [(0,.480,-t) for t in AXES]
    for t,(x,f,z) in zip(AXES,holes):
        block = next(q for p in blocks for q in p.placed if q.off[2]==z)
        for i in range(-2,3):
            back = not i%2 or t==4.
            point = (i*.028,.356 if back else .540,z)
            assert all(block.depth(v)<=1e-8 for v in line(point,(point[0],f,z)))
            if back:
                assert (point[0],.357,z) in spans[("T","A","P","B","T")[i+2]]
            else:
                assert point in RAM_PORTS[t]
        for dx in (-STROKE,0,STROKE):
            slide = next(q for q in spool.placed if q.off[2]==z).moved((dx,0,0))
            # Between each work port and either neighbour, sample the
            # metering annulus. Neutral closes both work ports.
            def clear(a,b):
                return all(slide.depth(v)<0 and block.depth(v)<0
                           for v in line((a,f-.009,z),(b,f-.009,z),.0005))
            for s in SIDES:
                working = s*.028
                assert clear(working,0) == (s*dx>0)
                assert clear(working,s*.056) == (s*dx<0)
    # Spring envelopes change length with the spool. The stops sit
    # inside their clear bore. Check both limits against the real faces.
    for i in range(45):
        dx = (i-22)*.0005
        for s in SIDES:
            length = .150-(.125+s*dx)
            assert .014-1e-8 <= length <= .036+1e-8
            assert .136-(.125+s*dx) >= -1e-8
    print("Four cored circuits, 15 block ports, three spool positions, 45 spring stations pass.")


def dock():
    from frame_fit import FRAME, gauge
    assert not kit.reaches(plug.placed[0],frame.socket.placed[0],frame.PLUG,neg(Y))
    mates = gauge("pump plug",kit.contacts(COOLER,neg(Y),.007)+[rod(COOLER,Y,.040,.040)])
    assert not kit.reaches(mates,cooler.placed[0],COOLER,neg(Y))
    payload = [q for p in P if p.page not in MOUNT_PAGES for q in p.placed]
    for q in payload:
        assert not kit.meet(mates,q),(mates.key,q.key)
        for r in FRAME:
            for k in range(61):
                offset = (0,.010*k,0)
                assert not kit.meet(q,r,offset,budget=240),(q.key,r.key,offset)
    for p in P:
        if p.page=="lock":
            for screw in p.placed:
                for r in FRAME:
                    assert not kit.meet(screw,r), (screw.key,r.key)
    for x,_,z in frame.POSTS:
        driver = gauge("pilot wrench",[rod((x,.333,z),Y,.52,.011)])
        for q in payload:
            assert not kit.meet(driver,q),q.key
    print("Two five-pin mates, 61 bridge positions and four Ø22 pilot driver routes pass.")


if __name__=="__main__":
    kit._turn()
    if not kit.ONLY:
        flow()
        dock()
    kit.main(SUB)
