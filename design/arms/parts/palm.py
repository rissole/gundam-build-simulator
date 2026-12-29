"""The open palm, in arm metres. python3 design/arms/parts/palm.py draw"""
import math
import sys
import kit
import finger as fg
import thumb as th
from kit import Piece, Page, Sub, box, prism, rod, pipe, meet

X, Y, Z = fg.H, fg.F, fg.S
O = (0, 0, 0)
neg = fg.neg
ROWS = fg.ROW
BOLTS = [(.18*math.cos(a), .18*math.sin(a)) for a in (math.radians(22.5+45*i) for i in range(8))]
FLANGE = Piece("stem", "Wrist flange", "", [rod((0,0,-5.80), Z, .035, .22, .03)],
               "", "", "", cut=[rod((x,y,-5.801), Z, .031, .008) for x,y in BOLTS])
def offsets(pts):
    return [tuple(a-b for a,b in zip(p,pts[0])) for p in pts]

def build():
    ps = []
    def add(n, name, page, solids, job, joint, hold, way=(), **kw):
        p = Piece(f"AR-{n}", name, page, solids, job, joint, hold, way=way, **kw)
        ps.append(p)
        return p

    def screws(tag, pg, spots, d, dia, length, job, head, thread=None, recess=0):
        """Separate clearance bore and tapped bore. Positions are under the screw heads.
        For a host used several times, cut its one pattern in local coordinates instead.
        """
        r, n = dia/2000, length/1000
        for a in spots:
            if head:
                head.cut.append(rod(a, d, n+.002, r*1.1))
                if recess:
                    head.cut.append(rod(a, neg(d), recess+.001, r*1.5+.002))
            if thread:
                thread.cut.append(rod(a, d, n+.002, r))
        code = "C" if dia == 12 and length in (30,40,50) else "H"
        ps.append(Piece(f"{code}-{dia:02d}{length:03d}@{tag}", f"Screw M{dia}×{length}", pg,
                        [rod(spots[0], neg(d), 2*r, 1.5*r, m=12), rod(spots[0], d, n, r, m=10)],
                        job, f"M{dia} thread", "Thread started by hand", at=offsets(spots),
                        way=[tuple(-(n+.03)*a for a in d)], tool="torque wrench", mat="yellow", carry="pocket"))
        ps[-1].drive = (spots, d, r, n)

    # The forearm is horizontal on the mast. The cart holds the crown against
    # the wrist, leaving the whole bolt circle open from the finger end.
    crown = add(621, "Wrist plate", "wrist",
        [prism([(-.355,-.55),(.44,-.55),(.44,.48),(-.235,.48),(-.355,.36)], "z", -5.824,-5.80),
         box(-.32,.405,-.50,-.47,-5.865,-5.824), box(-.22,.405,.42,.45,-5.865,-5.824)],
        "Carries the palm on the wrist stem", "Eight M16 screws into the wrist flange", "Cart stop",
        [(0,0,-.25)], mat="frame", made="aluminium", carry="two-hand",
        cut=[rod((0,0,-5.83), Z, .04,.030), box(-.29,.228,-.43,-.262,-5.85,-5.79), box(.305,.37,-.43,-.262,-5.85,-5.79),
             box(-.20,.37,.266,.387,-5.85,-5.79)])
    screws("stem","wrist",[(x,y,-5.824) for x,y in BOLTS],Z,16,50,"Join wrist and palm",crown)

    rear = add(622, "Heel post", "heel",
        [box(-.365,.44,-.53,-.50,-6.35,-5.824), box(-.365,-.335,-.50,-.435,-6.19,-5.824)],
        "Braces the heel and supports the knuckle rails", "M12 screws in the wrist plate lip", "Cart support",
        [(0,-.20,0)], made="aluminium", mat="dark", carry="two-hand",
        cut=[box(-.13,.30,-.55,-.48,-6.27,-5.935), box(-.37,-.216,-.55,-.48,-6.36,-6.19)])
    screws("heel","heel",[(x,-.53,-5.845) for x in (-.275,-.06,.16,.365)],Y,12,50,
           "Pull the heel post against the lip",rear,crown)

    # This frame stands on the bevel. A slot behind it remains open to +e for the thumb plug.
    cheek = add(623,"Thumb post","thumb",
        [box(-.235,.44,.45,.48,-6.35,-5.824),
         box(-.230,.210,.26,.45,-6.132,-5.868)],
        "Locates the thumb drive and the far ends of the rails", "M12 screws in the front lip", "Cart support",
        [(0,.24,0)], mat="frame", made="aluminium", carry="two-hand",
        cut=[box(-.100,.161,.285,.49,-6.100,-5.883),rod((-.04,.255,-6.0),Y,.035,.017),
             box(-.175,.26,.445,.5,-6.30,-6.162),
             box(.055,.25,.445,.5,-6.351,-6.285),
             box(-.19,-.125,.245,.435,-6.105,-5.895),
             box(.25,.375,.445,.5,-6.25,-5.96)]
             +[rod((th.X0+x,.45,-th.T0-t),Y,.031,.006) for x,t in th.FOUR])
    screws("front","thumb",[(x,.48,-5.845) for x in (.365,.32,-.12,-.185)],neg(Y),12,50,
           "Clamp the thumb post to the wrist plate",cheek,crown)

    ear = add(640, "Slanted bracket", "thumb",
        [prism([(-.365,.200),(-.230,.200),(-.230,.445),(-.245,.445),(-.365,.325)],"z",-6.164,-5.870)],
        "Supports the grip without blocking thumb opposition", "Two long screws through the bracket", "Cart tray",
        [(-.18,0,0)], made="aluminium", mat="dark", carry="two-hand",
        cut=[box(-.331,-.255,.245,.455,-6.012,-5.953)])
    screws("bevel","thumb",[(-.365,.30,-t) for t in (5.925,6.076)],X,12,160,
           "Pull the bracket against the post",ear,cheek)
    lining = add(624, "Grip liner", "liner",
        [box(-.390,-.365,-.49,.255,-6.18,-5.88)],
        "Spreads pressure across the heel", "Through screws into both posts", "Cart support",
        [(-.15,0,0)], mat="dark", made="aluminium")
    for tag,y,host in (("heelpad",-.46,rear),("thumbpad",.229,ear)):
        screws(tag,"liner",[(-.390,y,-t) for t in (5.918,6.03,6.143)],X,10,40,"Tie the posts together",lining,host)
    pad = add(625, "Palm pad", "pads",
        [box(-.420,-.390,-.410,-.230,-6.155,-5.905)]
        +[rod((-.39,-.32,-t),X,.019,.008) for t in (5.965,6.095)],
        "Cushions a load in the heel", "Two snap studs", "Push the studs in together",
        [(-.08,0,0)], at=[(0,y,0) for y in (0,.206,.412)], mat="rubber", made="rubber on composite")
    lining.cut.extend(rod((-.395,y,-t),X,.027,.0081) for t in (5.965,6.095) for y in (-.32,-.114,.092))

    # Two rails span the four sockets. The counterbores leave the underside flush.
    rails = []
    for n, label, a,b in ((626,"Inner rail",-.08,.04),(627,"Back rail",.29,.44)):
        rail = add(n,label,"rails",[box(a,b,-.56,.56,-6.41,-6.35)],
                   "Carries the finger feet between the posts", "Four recessed M12 screws", "Cart clamp",
                   [(0,0,-.20)],made="aluminium",carry="two-hand",apart=(0,0,-.12))
        rails.append(rail)
    for rail in rails:
        for side,y,host in (("heel",-.515,rear),("front",.465,cheek)):
            screws(f"{side}{rail.pn[-1]}","railbolts",[(x,y,-6.396) for x in
                   (rail.add[0].lo[0]+.023,rail.add[0].hi[0]-.023)],Z,12,70,
                   "Seat the rail against the post",rail,host,.014)

    # Machine one interchangeable block, including its own wire passage.
    foot = add(628, "Knuckle block", "feet",
        [prism([(-.12,-6.41),(.38,-6.41),(.38,-6.50),(-.03,-6.50)],"y",-.139,.139)],
        "Gives a finger its square seat and room to curl", "Four M12 screws, two into each rail", "Cart plug",
        [(0,0,-.19)], at=[(0,y,0) for y in ROWS], made="aluminium", mat="dark", carry="two-hand",
        apart=(0,0,-.345), cut=[box(-.002,.122,-.062,.062,-6.51,-6.448),
          rod((.084,.045,-6.51),Z,.11,.017)]
        +[rod((.06+x,y,-6.501),Z,.031,.006) for x,y in fg.FEET])
    for rail,x in zip(rails,(.008,.334)):
        for v in (-.077,.077):
            foot.cut.extend([rod((x,v,-6.501),Z,.10,.0066),rod((x,v,-6.501),Z,.015,.011)])
        screws(rail.pn[-2:],"footbolts",[(x,y+v,-6.486) for y in ROWS for v in (-.077,.077)],
               Z,12,100,"Hold the blocks flush to the rails",None,rail)

    # A replaceable socket per digit. All five lead ends are accessible from the open back.
    rows = (-.265,-.21,-.155,-.10,-.045,.01)
    lanes = [.257+i*.006 for i in range(5)]
    bus = add(629,"Socket bar","bus",
        [box(.245,.296,-.337,.065,-5.916,-5.824),box(.296,.343,.010,.065,-5.916,-5.824)],
        "Insulates five bus strips", "Bolted to the wrist plate", "Cart clamp",
        [(.36,0,0)], mat="dark", made="glass-filled plastic",
        cut=[rod((.269,y,-5.917),Z,.051,.017) for y in rows]
            +[box(x-.0021,x+.0021,-.29,.066,-5.866,-5.832) for x in lanes]
            +[box(.249,.289,.030,.066,-5.871,-5.827)])
    screws("bus","bus",[(.269,-.318,-5.916),(.321,.039,-5.916)],Z,10,110,"Secure the socket bar",bus,crown)
    add(641,"Copper strip","strips",
        [box(.255,.259,-.29,.03,-5.866,-5.832)],
        "Connects one pin across six sockets", "The end cap closes the groove", "Slip fit",
        [(0,.355,0)], at=[(x-.257,0,0) for x in lanes],
        mat="copper", made="copper", apart=(.15,0,.1))
    add(642,"End cap","strips",[box(.249,.289,.030,.065,-5.871,-5.827)],
        "Stops the strips sliding back out", "Snap fit in the end of the bar", "Clip edge",
        [(0,.070,0)], mat="rubber", made="insulating plastic")
    add(630,"Finger socket","sockets",[rod((.269,-.265,-5.916),Z,.05,.0168)],
        "Connects five contacts to the feed strips", "Clips into a bus bore", "Bore guides the sleeve", [(0,0,-.10)],
        cut=[rod((.269,-.265,-5.917),Z,.042,.009)],
        at=[(0,i*.055,0) for i in range(6)], mat="green", made="plastic, plated contacts", carry="pocket",
        ready="Potted sockets with spring contacts")
    add(631,"Wrist wire","sockets",pipe([(0,0,-5.80),(0,0,-5.935),(.12,-.265,-6.027),(.269,-.265,-5.966),(.269,-.265,-5.882)],.008),
        "Feeds the five sockets", "Latches into the bus and wrist", "Wrist cable clip",
        mat="ochre", made="copper in rubber", apart=(-.10,0,-.15))

    for i,(y,v) in enumerate(zip(ROWS,(-.21,-.155,-.10,-.045))):
        end = (.084,y+.045,-6.365)
        route = [( .269,v,-5.882),(.269,v,-6.14),(.214,v,-6.21+i*.024),(.193,y+.045,-6.28+i*.022),(.084,y+.045,-6.32)]
        add(632+i, ("Rear","Rear middle","Front middle","Front")[i]+" finger wire","wire",
            pipe(route,.008)+[rod(route[-1],neg(Z),.045,.016),rod(end,neg(Z),.017,.020,.0142)],
            "Carries counts and power to one finger","Snap collar over the plug and a push fit in the bar",
            "Plug collar", mat="ochre",made="copper in rubber", apart=(.22,0,0))
    add(636,"Thumb wire","wire",
        pipe([(.269,.01,-5.882),(.269,.01,-6.016),(.178,.084,-6.03),(-.04,.13,-6.0),(-.04,.195,-6.0)],.008)
        +[rod((-.04,.195,-6.0),Y,.040,.016),rod((-.04,.235,-6.0),Y,.018,.020,.0142)],
        "Brings power to the sweeping base", "Snap collar over the plug and a push fit in the bar", "Plug collar",
        mat="ochre",made="copper in rubber", apart=(.23,.16,0))

    # Shut the service windows only after the loom has been exercised.
    # The short leg of the inner fold lands on the rail, below the liner.
    # The post seats stay flat. Press the outer skins into a shallow heel
    # and a taller cheek, both running out before the existing driver lands.
    heel = add(643,"Heel cover","cases",
        [prism([(-.35,-5.862),(.436,-5.862),(.436,-6.344),(-.202,-6.344),
                (-.35,-6.18)],"y",-.542,-.53),
         box(.043,.287,-.542,-.53,-6.408,-6.34),
         th.crown(-.134,.335,-6.340,-5.865,.094,-.539,-.591,.072,.110)],
        "Closes the rear post window","Four M10 into the heel post","First screw started by hand",
        [(0,-.16,0)],mat="dark",made="composite")
    heel.cut.append(th.crown(-.118,.319,-6.324,-5.881,.080,-.525,-.580,.072,.110))
    screws("heelcase","cases",[(x,-.542,-t) for x,t in
           [(-.24,5.912),(-.16,6.236),(.356,5.918),(.384,6.302)]],
           Y,10,30,"Hold the heel cover",heel,rear)
    side = add(644,"Thumb post cover","cases",
        [box(.21,.436,.48,.492,-6.16,-5.862),box(-.214,.436,.48,.492,-6.344,-6.14),
         th.crown(.211,.434,-6.309,-5.979,.080,.489,.574,.054,.075),
         th.crown(-.212,.208,-6.341,-6.143,.069,.489,.525,.088,.052)],
        "Shields the plug and the front post windows","Three M10 into the thumb post","First screw started by hand",
        [(.67,0,0)],mat="dark",made="composite")
    side.cut.extend([th.crown(.224,.421,-6.296,-5.992,.067,.475,.561,.054,.075),
                     th.crown(-.198,.194,-6.327,-6.157,.065,.475,.513,.082,.048)])
    screws("sidecase","cases",[(x,.492,-t) for x,t in
           [(.237,5.955),(.401,5.954),(.355,6.332)]],
           neg(Y),10,30,"Hold the thumb post cover",side,cheek)
    fold = add(645,"Palm fold","cases",
        [box(-.092,-.08,-.43,.414,-6.404,-6.335),
         prism([(-.092,-6.342),(-.342,-6.198),(-.336,-6.187),(-.08,-6.335)],"y",-.43,.414)],
        "Closes the span between grip and rail","Three M10 into the inner rail","First screw started by hand",
        [(-.22,0,0)],mat="dark",made="composite")
    screws("fold","cases",[(-.092,y,-6.38) for y in (-.198,0,.198)],
           X,10,30,"Seat the fold",fold,rails[0])

    # The plate stands on tubular spacers and leaves the digit connections accessible until last.
    seats = [(y,-t) for y in (-.515,.465) for t in (5.91,6.30)]
    add(637,"Spacer tube","posts",[rod((.44,*seats[0]),X,.13,.030,.007)],
        "Lifts the plate clear of the wiring", "Clamped between the posts and back plate", "Guide rods",
        [(.25,0,0)], at=offsets([(0,*p) for p in seats]), made="aluminium",mat="steel")
    outer = [(-.62,-6.44),(-.62,-6.02),(-.56,-5.80),(.54,-5.80),(.62,-6.02),(.62,-6.44)]
    inside = [(-.602,-6.44),(-.602,-6.023),(-.546,-5.818),(.527,-5.818),(.602,-6.023),(.602,-6.44)]
    plate = add(638,"Palm back plate","back",
        [prism(outer,"x",.57,.59)] +
        [prism([outer[i],outer[i+1],inside[i+1],inside[i]],"x",.444,.572) for i in range(5)],
        "Protects the wiring and plug collars", "Four screws through the stand-offs", "Cart lift",
        [(.32,0,0)],mat="ivory",made="composite",carry="two-hand",apart=(.52,0,0),
        cut=[box(.554,.57,-.63,-.582,-t-.034,-t+.034) for t in (6.06,6.38)]
            +[box(.554,.57,.582,.63,-6.27,-6.19)])
    for side,idx,host in (("heel",0,rear),("thumb",2,cheek)):
        screws(side+"back","back",[(.575,*p) for p in seats[idx:idx+2]],neg(X),12,160,
               "Clamp the back plate over the spacers",plate,host,.015)
    brow = add(639,"Knuckle guard","guard",
        [prism([(-.62,-6.44),(.62,-6.44),(.60,-6.62),(-.60,-6.62)],"x",.563,.60)]
        +[box(.44,.563,y-.032,y+.032,-6.51,-6.35) for y in (-.38,0,.38)]
        # Fold the dark underside of the same guard back over the
        # knuckles and up inside both edges of the plate. Keep clear
        # of the four spacers, the clamp jaws and the first cover.
        +[box(.326,.566,-.565,.565,-6.616,-6.606),
          box(.326,.336,-.565,.565,-6.611,-6.504)]
        +[box(.444,.56,y-.005,y+.005,-6.61,-6.444) for y in (-.560,.560)],
        "Protects the knuckles below the plate", "Six recessed screws into the back rail", "Cart clamp",
        [(.20,0,0)],mat="ochre",made="aluminium",carry="two-hand",apart=(.42,0,-.24))
    screws("guard","guard",[(.557,y,-t) for y in (-.38,0,.38) for t in (6.367,6.393)],neg(X),12,150,
           "Seat the guard against the rail",brow,rails[1],.006)
    return ps

def page(key, title, control, ask, see, **opts):
    return Page(key,title,control,"mast",ask,see,**opts)

PAGES = [
    page("wrist","Wrist plate","push bar","Fit the wrist plate first.","Light through the centre of the wrist"),
    page("heel","Heel post","hand chain","Bolt the heel post to the wrist plate.","The open rear post hangs from the lip"),
    page("thumb","Thumb post","hand wheel","Bolt on the thumb post.","The pocket faces up on the bent arm"),
    page("liner","Grip liner","clamp handle","Join the posts with the liner.","The dark grip liner bridges the two posts"),
    page("pads","Palm pads","rubber mallet","Knock in all three palm pads.","Six studs snap into the liner"),
    page("rails","Knuckle rails","push bar","Seat both knuckle rails.","Two rails under the posts"),
    page("railbolts","Rail screws","long wrench","Tighten the rail screws.","All eight heads sink below the rail faces"),
    page("feet","Knuckle blocks","T-handle","Seat the four knuckle blocks.","Four square pockets in a row"),
    page("footbolts","Block screws","crank driver","Tighten the block screws.","Four flush heads round each pocket"),
    page("bus","Socket bar","slide handle","Fit the socket bar.","Six empty bores"),
    page("strips","Copper strips","your hands","Fit the five copper strips.","Five copper edges slide into the bar"),
    page("sockets","Wrist wire","push tool","Plug in the wrist wire.","Six green sockets under the bar"),
    page("digits","Fingers and thumb","hand chain","Bolt on the four fingers and the thumb.","Five plugs face the open back",kind="carry"),
    page("wire","Finger wires","your hands","Plug in the five finger wires.","Five wires fan out to the fingers and thumb"),
    page("test","First grip","control glove","Test the fingers and thumb.","Curl the fingers and watch the wires through the open back",kind="test",extra=30),
    page("cases","Palm covers","short wrench","Bolt the covers to the posts and inner rail.","The fold meets the liner"),
    page("guard","Knuckle guard","clamp handle","Bolt on the knuckle guard.","An ochre rim stands clear of the knuckles"),
    page("posts","Spacer tubes","your hands","Fit the four spacer tubes.","Four tubes over the post holes"),
    page("back","Palm back plate","hand wheel","Bolt on the palm back plate.","The last white panel closes the palm"),
]
SUB = Sub("palm","Palm",(621,669),(-.42,.60,-.62,.62,-6.62,-5.77),PAGES,build(),
          view=(45,16),down={"mast":(0,-1,0)})


def travel():
    """Place each actual curled digit, then inspect the installed stack, the
    driving socket path and the room to move. Parts are fixed in arm axes.
    """
    bad = fg.open_solids(SUB.pieces)
    hits = set()
    def check(name,a,b,way=(O,)):
        for offset in way:
            for q in a:
                for p in b:
                    if any(q.hi[i]+offset[i] <= p.lo[i]+kit.TOL or
                           q.lo[i]+offset[i] >= p.hi[i]-kit.TOL for i in range(3)): continue
                    pair = (name,q.key,p.key)
                    if pair in hits: continue
                    if depth := meet(q,p,offset,budget=260):
                        bad.append(f"{name}: {q.key} into {p.key} by {1000*depth:.2f} mm at {offset}")
                        hits.add(pair)

    palm = [q for p in SUB.pieces for q in p.placed]
    by = {p.pn:p for p in SUB.pieces}
    for p in SUB.pages:
        assert sum(len(a.placed) for a in SUB.on(p)) <= 18
    built = list(FLANGE.placed)
    count = 0
    for page in SUB.pages:
        if page.id == "digits":
            built.extend(q for s in [th.SUB]+[fg.sub(abs(y)>.3,y) for y in ROWS]
                         for part in s.pieces for q in part.placed)
        for p in SUB.on(page):
            if hasattr(p,"drive"):
                points, d, r, length = p.drive
                for q,head in zip(p.placed,points):
                    count += 1
                    # Four radial witnesses for the head seat and four
                    # at the last 5 mm of full thread, on distinct hosts.
                    for axis in (X,Y,Z):
                        if abs(kit._dot(axis,d)) > .5: continue
                        for sign in (-1,1):
                            def found(distance,radius):
                                pos = tuple(head[i]+d[i]*distance+sign*axis[i]*radius*r for i in range(3))
                                return [h.key for h in built if all(h.lo[j]<pos[j]<h.hi[j] for j in range(3))
                                        and h.depth(pos) > 1e-6]
                            base, thread = found(.001,1.28), found(length-.005,1.22)
                            if not base or not thread or base==thread:
                                bad.append(f"{p.pn} bearing at {head} against {base} and {thread}")
                    start = tuple(head[i]-d[i]*(r*2+.0005) for i in range(3))
                    # Socket-head screws take a hex bit on a slim extension.
                    bit = kit._Wall(rod(start,neg(d),.30, .95*r),"driver "+p.pn)
                    check("driver",[bit],built)
                    built.append(q)
            else:
                built.extend(p.placed)
    print(f"  Checked {count} screws for separate seats, threads and driver paths at assembly.")
    for socket in by["AR-630"].placed:
        y = (socket.lo[1]+socket.hi[1])/2
        for strip in by["AR-641"].placed:
            x = (strip.lo[0]+strip.hi[0])/2
            if not all(abs(q.depth((x,y,-5.866)))<1e-6 for q in (socket,strip)):
                bad.append(f"open contact at {x,y}")
    before = [q for q in palm if q.piece.page not in ("wire","cases","guard","posts","back")]
    mounted = list(FLANGE.placed)
    for p in SUB.pieces:
        if p.page == "wrist":
            for q in p.placed:
                check("crown entry",[q],mounted,[*kit._steps(p.way),O])
                mounted.append(q)
                if p.tool == "torque wrench":
                    x,y = ((q.lo[i]+q.hi[i])/2 for i in range(2))
                    tool = kit._Wall(rod((x,y,-5.841),neg(Z),.32,.016),"M16 driver")
                    check("wrist tool",[tool],mounted)
    for p in SUB.pieces:
        if p.page not in ("wrist","wire","cases","guard","posts","back"):
            for q in p.placed: check("wrist clearance",[q],FLANGE.placed)
    fingers = [fg.sub(abs(y)>.3,y) for y in ROWS]
    all_digits = []
    for i,s in enumerate(fingers):
        fixed = [q for p in s.pieces if p.page=="palm" for q in p.placed]
        grips = [q for p in s.pieces if p.pn=="C-12040" for q in p.placed]
        pose = fg.pose(s.at_,(90,0,0))
        # The flexible lead bends inside the knuckles. Its root stays straight.
        curled = [q.moved(pose[fg.segment(q.key)]) for p in s.pieces if p.page!="palm" for q in p.placed]
        name = "finger "+str(i+1)
        check(name+" entry",curled,before,[*kit._steps([(0,0,-.25),O]),O])
        for q in fixed:
            path = q.piece.way
            if q.key=="AR-566":
                # Carry the forward plug through the post's side window,
                # below the rail screws, then start its straight push.
                path = ([(.44,-.055,.08),(0,-.055,.08)] if i==3 else [(.44,0,.08)])+path
            check(name+" fitting",[q],before,[*kit._steps(path),O])
        for q in grips:
            x,y = [(q.lo[k]+q.hi[k])/2 for k in (0,1)]
            tool = kit._Wall(rod((x,y,-6.525),neg(Z),.3,.013),"M12 socket")
            check(name+" tool",[tool],curled+before)
            # The tapped seat must have material around every screw.
            for a in (0,90,180,270):
                u = (x+.008*math.cos(math.radians(a)),y+.008*math.sin(math.radians(a)),-6.48)
                if not any(b.key=="AR-628" and b.depth(u)>0 for b in palm):bad.append(f"{name} thread at {u}")
        straight = [q for p in s.pieces for q in p.placed]
        check(name+" seated",straight,palm)
        all_digits += straight
        moves = [[(90,0,0),(0,0,0)],[(0,0,0),(0,*fg.FIST[1:]),fg.FIST],
                 [(0,0,0),(7,0,0),(7,80 if i in (0,3) else 90,0),
                  (7,80,74) if i in (0,3) else (7,90,62)]]
        for route in moves:
            for a,b in zip(route,route[1:]):
                for k in range(13):
                    angles = [l+(h-l)*k/12 for l,h in zip(a,b)]
                    check(name+" curl",[q for g,q in fg.body(s,angles) if g],palm)
    print("  All four finger feet, four plugs, 16 screw wells and tool paths. Root curl, fist and grip.")
    for p in th.SUB.pieces:
        for q in p.placed:
            way = p.way if p.page=="palm" else [(0,.35,0),O]
            check("thumb entry",[q],before+all_digits,[*kit._steps(way),O])
            check("thumb seated",[q],palm)
    for x,t in th.FOUR:
        tool = kit._Wall(rod((th.X0+x,.522,-th.T0-t),Y,.40,.013),"M12 socket")
        check("thumb tool",[tool],before+all_digits+[q for p in th.SUB.pieces for q in p.placed])
        for sx,sz in ((0,1),(0,-1),(1,0),(-1,0)):
            u = (th.X0+x+.008*sx,.46,-th.T0-t+.008*sz)
            if not any(q.key=="AR-623" and q.depth(u)>0 for q in palm): bad.append(f"thumb thread at {u}")
    for route in [[O,(0,0,70),(49,0,70),th.FIST],[O,(0,0,70),(80,0,70),th.OPPOSE],
                  [O,(0,0,30),(41,0,30),th.GRIP]]:
        for a,b in zip(route,route[1:]):
            for k in range(17):
                angles = [l+(h-l)*k/16 for l,h in zip(a,b)]
                check("thumb sweep",[q for g,q in th.body(angles) if g],palm)
    digits = all_digits + [q for p in th.SUB.pieces for q in p.placed]
    for p in SUB.pieces:
        if p.page == "cases":
            check("cover entry",p.placed,digits,[*kit._steps(p.way),O])
    guard = by["AR-639"]
    at_guard = [q for q in palm if q.piece.page not in ("guard","posts","back")]
    at_guard += all_digits + [q for p in th.SUB.pieces for q in p.placed]
    check("guard entry",guard.placed,at_guard,[*kit._steps(guard.way),O])
    check("plate entry",by["AR-638"].placed,at_guard+guard.placed+by["AR-637"].placed,
          [*kit._steps(by["AR-638"].way),O])
    check("mast tie bar",[th.BAR],palm)
    print("  Thumb, its lead, four sockets, sweep through three gestures and mast bar.")
    return list(dict.fromkeys(bad))

if __name__ == "__main__":
    bad = [] if kit.ONLY else travel()
    if bad:
        print(*("  FAIL "+b for b in bad),sep="\n")
        sys.exit(1)
    kit.main(SUB)
