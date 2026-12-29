#!/usr/bin/env python3
"""A22. The hand bench: table, side frames, bridge, both posts and the arms behind
the shoes, one welded piece on four wheels in two floor rails. hand_cart.py uses these solids in every clearance and
calls prove() with the real loads. Mast metres, newtons, MPa."""
import math

from mast_cart import block, gauge, kit, X, Y, Z, add

E = 205e9                       # steel
STRESS = 120.                   # MPa, a third of what the steel yields at
SAG = .002                      # most a loaded support may give, m
KG = 7850.
SILL = .765,.845                # |x| of each side frame
FEET = [(k*.805,f) for k in (-1,1) for f in (3.14,4.95)]        # its four wheels under the sills, on two rails flush with the floor
FRONT,REAR = 3.03,5.07          # f of the front and rear legs
POST = -.30                     # x of the finger post at work
PARKED = .62                    # and slid across the back, clear of every finger and the thumb; -.62 for the right hand
GATE,ASIDE = .06,.68            # x of the front post for the palm, and slid to the slot's end: out of the player's view
LOW = .03                       # foot of the lift under AR-623, clear of the floor
TUBE = .43                      # each of its five tubes
WAIT = 2.255                    # height the side arms wait at
ROW = {"AR-640":.09,"AR-624":-.10,"AR-639":-.15,"AR-621":-.19,"AR-627":.16}     # stems off the arm's middle: every head has room on either arm
BOSS = {"AR-640":(3.229,3.414),"AR-624":(3.193,3.269,3.475),"AR-639":(3.800,),"AR-621":(3.116,),"AR-627":(3.704,)}   # f of the bosses that carry them. The guard's stands 34 nearer the mast than its bar: the bridge's push handle comes down to 3.844
BAR = 5.28,1.02                 # f and height of the push bar behind the rear legs
THUMB_REAR,THUMB_FRONT = 4.33,3.3036   # f of the bridge at its rear stop, where the thumb is hung on, and over the palm
AWAY = 2.30                     # how far out it waits, straight opposite the mast; sets the rails too


class Beam:
    """A box section b wide, h deep, t thick. A rod is b across with no h."""
    def __init__(self, b, h=0, t=0, n=1):
        self.b,self.h,self.n = b,h,n
        if h:
            u,v = (b-2*t,h-2*t) if t else (0,0)
            self.area = n*(b*h-u*v)
            self.i = n*(b*h**3-u*v**3)/12
        else:
            self.area,self.i,self.h = n*math.pi*b*b/4,n*math.pi*b**4/64,b
    def bend(self, moment):
        return moment*self.h/2/self.i/1e6
    def mass(self, length):
        return self.area*length*KG


RAIL = Beam(.072,.090,.006)     # cross rail, bolted to both sills
SILLS = Beam(.080,.120,.006)
LEG = Beam(.100,.080,.005)      # bending across the cart, its weaker way
BRIDGE = Beam(.090,.110,.006)
ARM = Beam(.050,.070,.006,2)    # the two arms out to the tip shoes
FINGER_POST = Beam(.045,.140,.005,2)
STEM = {0:Beam(.032),1:Beam(.040),2:Beam(.016)}     # by the way it runs: side, front, down
SIDE_ARM = Beam(.060,.100,.006)
RAM = Beam(.068,.068,.006)      # thinnest of the four square tubes under AR-623


def table():
    """Two cast plates with slots on two cross rails, and the shelf the back
    plate's two shoes stand on. Nothing under it but its own four wheels."""
    out = [block("near plate",-.44,.44,3.00,4.00,.325,.365),
           block("far plate",-.44,.44,4.05,5.10,.325,.365)]
    out += [block("cross rail",-.765,.765,f-.036,f+.036,.235,.325) for f in (3.04,4.85)]
    out += [block("keel",*sorted((s*.415,s*.475)),3.076,4.814,.235,.325) for s in (-1,1)]
    return out+[block("side plate",s*.44 if s>0 else -.765,.765 if s>0 else -.44,3.28,3.76,.353,.365) for s in (-1,1)]


def side_frames(up=0):
    """One flat welded frame each side, bolted to the cross rails for good."""
    out = []
    for s in (-1,1):
        def bar(name,a,b,f0,f1,z0,z1):
            return block(name,*sorted((s*a,s*b)),f0,f1,z0+up,z1+up)
        out += [bar("sill",*SILL,2.96,5.12,.245,.365),
                bar("front leg",*SILL,2.98,3.08,.365,2.63),
                bar("rear leg",*SILL,5.02,5.12,.365,2.63),
                bar("track web",.837,.845,2.98,5.12,2.63,2.75),
                bar("track",*SILL,2.98,5.12,2.63,2.638),bar("track",*SILL,2.98,5.12,2.742,2.75),
                bar("gusset",.801,.809,3.08,3.26,.365,.425),
                bar("gusset",.801,.809,4.82,5.02,.365,.425),
                bar("gusset",.801,.809,3.08,3.23,2.48,2.63),bar("gusset",.801,.809,4.87,5.02,2.48,2.63),
                bar("post step",.44,.765,4.94,5.08,.325,.365),
                bar("post step",.44,.765,4.23,4.35,.325,.365)]
        out += [bar("push bar",.79,.82,5.12,BAR[0],BAR[1]-.02,BAR[1]+.02)]
        for x,f in FEET:
            if x*s>0:
                out += [gauge("wheel",[kit.rod((x-.02,f,.10),X,.04,.10)]),
                        bar("wheel fork",.767,.777,f-.05,f+.05,.06,.245),bar("wheel fork",.833,.843,f-.05,f+.05,.06,.245)]
    # One bar across both rear legs, and the sprung latch that drops into the floor.
    out += [block("push bar",-.82,.82,BAR[0]-.02,BAR[0]+.02,BAR[1]-.02,BAR[1]+.02),
            block("latch",-.03,.03,4.82,4.88,.005,.235)]
    return out


def bridge(home):
    """The travelling bridge alone: beam, trucks, rollers and a push handle each side.
    The lifting head on it is lifting_head.py."""
    out = [block("bridge",-.733,.733,home-.045,home+.045,2.52,2.63)]
    for s in (-1,1):
        out.append(block("truck",*sorted((s*.733,s*.745)),home-.17,home+.17,2.52,2.735))
        out += [gauge("roller",[kit.rod((s*.745 if s>0 else -.825,home+f,2.689),X,.080,.0505)])
                for f in (-.12,.12)]
        # The push handle hangs outside the frame, well behind the beam.
        for x,f0,f1,z in ((.733,-.03,.03,2.54),(.925,-.03,.60,2.54),(.925,.54,.60,1.45)):
            out.append(block("bridge handle",*sorted((s*x,s*(.965 if x<.9 else .970))),home+f0,home+f1,z,2.61))
    return out


def finger_post(x=POST):
    """Twin uprights on a saddle across the back of the table, as finger_post.py draws them."""
    import finger_post as fp
    return fp.post(x)+fp.place_rail()


def feed(row, back, x=POST):
    """Drop plate, ram, beam and carriage, out to the bar."""
    import finger_post as fp
    return fp.feed(x,row,back)


def parked_feed(x=PARKED, h=.95):
    """The feed as it waits and rides: bar turned upright, beam run out forward so
    nothing stands behind the rear legs."""
    import finger_post as fp
    return fp.parked(x,h)


def thumb_post_lift(top, points):
    """AR-623 stands on a cast spider with four arms, on five square tubes hung
    from the near plate. The widest is fixed; the other four run out evenly."""
    x,f = 0,3.36
    hub,foot = top-.055,LOW+.012
    out = [block("lift foot",-.08,.08,f-.08,f+.08,LOW,foot)]
    fixed = foot+TUBE
    step = max(0,hub-fixed)/4
    assert step<TUBE-.10, ("tubes pull apart",step)
    out.append(block("lift tube",x-.068,x+.068,f-.068,f+.068,foot,fixed))
    for i,w in enumerate((.060,.051,.0425,.034)):
        if step:
            out.append(block("lift tube",x-w,x+w,f-w,f+w,fixed+i*step,fixed+(i+1)*step))
    out += [gauge(kind,[solid]) for kind,solid in spider(hub,points)]
    return out


def spider(hub, points):
    """One casting: a round hub under a bolted cover, four tapered arms, each through a round boss to
    the next one out. In front hub, peg's eye, pin; behind hub, pin, lip's post."""
    x,f = 0,3.36
    low,top = hub-.0079,hub+.0101
    out = [("spider hub",kit.rod((x,f,hub-.0114),Z,.022,.050)),("spider cover",kit.rod((x,f,hub+.0106),Z,.0094,.036))]
    pegs,pins,lip = [],[],[]
    for p in points:
        (pegs if abs(p[0])<.05 else lip if p[1]>3.42 else pins).append(p)
    for side in (-1,1):
        eye,front,back,end = [next(p for p in ps if p[0]*side>0) for ps in
                              (pegs,[p for p in pins if p[1]<f],[p for p in pins if p[1]>f],lip)]
        for a,b,wa,wb,skip in (((x,f),eye,.034,.026,.010),(eye,front,.024,.018,0),((x,f),back,.034,.020,0),(back,end,.018,.018,0)):
            n = math.dist(a[:2],b[:2])
            u,v = (b[0]-a[0])/n,(b[1]-a[1])/n
            s0,s1 = .010 if a is eye else 0,n-skip
            corner = lambda s,w:(a[0]+u*s-v*w/2,a[1]+v*s+u*w/2)
            out.append(("spider arm",kit.prism([corner(s0,wa),corner(s1,wb),corner(s1,-wb),corner(s0,-wa)],"z",low,top)))
        out.append(("spider eye",kit.rod((eye[0],eye[1],hub-.0079),Z,.019,.0145)))
        for p in (front,back,end):
            out += [("spider boss",kit.rod((p[0],p[1],low),Z,.019,.012)),
                    ("spider pin",kit.rod((p[0],p[1],hub),Z,p[2]-hub,.008))]
        out.append(("spider pin",kit.rod((eye[0],eye[1],hub),Z,eye[2]-hub,.008)))
    return out


def front_post(x=GATE):
    """For the rails and knuckle blocks. Its foot slides along a slot and out onto the side step."""
    return [block("front post",x-.05,x+.05,4.25,4.33,.385,1.72),
            block("front saddle",x-.08,x+.08,4.23,4.35,.365,.385),
            block("front head",x-.16,x+.16,4.25,4.29,1.146,1.246)]


# Slots for the palm's stems, (x0, x1, f0, f1). The same for either hand.
SLOTS = {"near cover":[(s-.010,s+.010,3.105,3.380) for s in (-.20,.20)]+[(s-.010,s+.010,3.670,3.895) for s in (-.365,0,.365)]
                      +[(s-.010,s+.010,f,f+.030) for s in (-.335,.335) for f in (3.200,3.410)]
                      +[(s-.0125,s+.0125,3.460,3.485) for s in (-.2875,-.1175,.1175,.2875)]+[(-.075,.075,3.285,3.435)],
         "shelf":[(s-.010,s+.010,f,f+.030) for s in (-.58,.58) for f in (3.350,3.670)],
         "far cover":[]}


def under_table():
    """What carries the palm's cylinders: bars between the keels, bars from keel to sill, and slide rods."""
    out = []
    def bar(f,deep,x0,x1,bores=()):
        at = x0
        for x in (*sorted(bores),None):         # a bored bar, drawn as the metal between its bores
            end = x1 if x is None else x-.0165
            out.append(block("cross bar",at,end,f-deep/2,f+deep/2,.265,.295))
            at = end+.033
    bar(3.087,.018,-.415,.415)
    bar(3.474,.060,-.415,.415,(-.2875,-.1175,.1175,.2875))
    bar(3.645,.030,-.415,.415)
    bar(3.950,.030,-.415,.415)
    for s in (-1,1):
        for f in (3.364,3.684):
            bar(f,.050,*sorted((s*.475,s*.765)),(s*.58,))
        for f in (3.2135,3.4235):
            out.append(block("cross bar",*sorted((s*.3515,s*.415)),f-.025,f+.025,.265,.295))
    for f0,f1,xs in ((3.096,3.444,(-.20,.20)),(3.660,3.935,(-.365,0,.365))):
        for x in xs:
            k = 1 if x>=0 else -1
            out += [gauge("slide rod",[kit.rod((x-k*.035,f0,.280),Y,f1-f0,.010)]),
                    gauge("slide rod",[kit.rod((x+k*.033,f0,.280),Y,f1-f0,.006)])]
    return out


def saddle(parts, slot=4.262, bearing=(4.23,4.31), squeeze=8200., bolts=4):
    """The front post's four M12 T-bolts in the slot. Someone leans 200 N on its top either way while
    it carries parts [(kg, f)]; it bears only on the casting, 80 wide. Disc springs squeeze it down."""
    top = 1.72-.365
    worst = 0
    for way,edge in ((-1,bearing[0]),(1,bearing[1])):
        for load in [[]]+[parts]:
            tip = 200*top+way*sum(9.81*kg*(f-edge) for kg,f in load)
            worst = max(worst,tip/abs(edge-slot)/bolts)
    assert squeeze>=1.3*worst, ("front post lifts off the table",round(worst))
    import finger_post as fp
    fp.bolt("Front post",squeeze,worst)
    return worst


def side_arm(side, z):
    """The arm on one front leg: carriage round the leg, arm along the outside."""
    def bar(name,a,b,*rest):
        return block(name,*sorted((side*a,side*b)),*rest)
    return [bar("side arm",.845,.905,2.98,3.90,z-.05,z+.05),
            *[bar("arm boss",.845,.905,f-.025,f+.025,*sorted((z+math.copysign(.05,ROW[pn]),z+ROW[pn]+math.copysign(.025,ROW[pn]))))
              for pn,fs in BOSS.items() for f in fs],
            bar("arm carriage",.755,.764,2.96,3.10,z-.14,z+.14),bar("arm carriage",.846,.857,2.96,3.10,z-.14,z+.14),
            bar("arm carriage",.755,.857,2.96,2.979,z-.14,z+.14),bar("arm carriage",.755,.857,3.081,3.10,z-.14,z+.14),
            *[bar("arm rib",.857,.900,f-.005,f+.005,*sorted((z+k*.05,z+k*.13))) for f in (2.990,3.070) for k in (-1,1)],
            bar("arm valve",.905,.935,3.085,3.145,z-.033,z+.033),       # one air line above and one below the windows, a branch to every boss that stands still
            *[bar("arm hose",.905,.9165,3.145,3.80,*sorted((z+k*.0345,z+k*.05))) for k in (-1,1)]]


def simple(load, a, b):
    """A load on a beam between two supports, a from one and b from the other."""
    return load*a*b/(a+b)


def stems(parts, reach):
    """Every shoe's stem, leant on with 200 N across the part at once: a driver
    and a careless hand. parts: name -> (kg, [(way, length)]).
    reach: name -> how far out its side stems stand."""
    worst = {}
    for pn,(kg,legs) in parts.items():
        if pn=="AR-623":
            continue
        for lean in range(3):
            force = 200.+(9.81*kg if lean==2 else 0)
            stiff = [1e8 if way==lean else 3*E*STEM[way].i/length**3 for way,length in legs]
            give = force/sum(stiff)
            for (way,length),k in zip(legs,stiff):
                if way!=lean:
                    stress = STEM[way].bend(give*k*length)
                    assert stress<STRESS and give<SAG, (pn,lean,round(stress),round(give*1000,2))
                    worst[pn] = max(worst.get(pn,(0,0)),(give*1000,stress))
    kg = parts["AR-623"][0]
    length = max(n for _,n in parts["AR-623"][1])
    give = 200*length**3/(3*E*RAM.i)
    assert give<SAG and RAM.bend(200*length)<STRESS, give
    worst["AR-623"] = give*1000,RAM.bend(200*length)
    for pn,f in reach.items():              # the arm the side stems slide in, out from the front leg
        load = 200+9.81*parts[pn][0]
        give = load*(f-3.08)**3/(3*E*SIDE_ARM.i)
        assert give<SAG and SIDE_ARM.bend(load*(f-3.08))<STRESS, (pn,give)
    pn = max(worst,key=worst.get)
    print("Shoe stems with 200 N across them: worst %s, %.1f mm and %.0f MPa."%(pn,*worst[pn]))


def own_weight():
    """(kg, centre) of the bench without its bridge and finger post: table, rails, frames, arms, lift, front post."""
    out = [(.55*.88*n*.04*KG,(0,f,.345)) for n,f in ((1.00,3.50),(1.05,4.575))]     # ribbed castings
    out += [(RAIL.mass(1.53)+4,(0,f,.28)) for f in (3.04,4.85)]
    out += [(46.,(0,3.36,.35)),(38.,(ASIDE,4.24,.95)),(30.,(0,3.45,.25))]   # lift, front post, sprung shoes
    for s in (-1,1):
        out += [(SIDE_ARM.mass(.92)+24,(s*.85,3.3,WAIT)),(14.,(s*.805,FRONT,1.5)),     # arm and heads, its weight
                (SILLS.mass(2.18)+12,(s*.805,4.05,.28)),(LEG.mass(2.265),(s*.805,FRONT,1.5)),
                (LEG.mass(2.265),(s*.805,REAR,1.5)),(.0021*2.14*KG,(s*.805,4.05,2.69))]
    return out


def bridge_weight(f):
    # The beam, then the lifting head at its highest: what stays on the beam and what rises (lifting_head.weights).
    return [(BRIDGE.mass(1.47)+16,(0,f,2.58)),(85.,(0,f+.1,2.6)),(126.,(0,f+.35,3.3))]


def post_weight(x):
    return [(FINGER_POST.mass(1.74)+28+78,(x,5.0,1.2)),(78.,(x,4.75,1.2))]     # with its lead bars; feed and bar


def total(weights):
    kg = sum(w for w,_ in weights)
    return kg,tuple(sum(w*c[i] for w,c in weights)/kg for i in range(3))


PUSH = 300.                     # someone's full weight against it at shoulder height, N
SHOULDER = 1.5


def steady(where, weights, load=None, feet=FEET):
    """Pushed at shoulder height from any side with the load swaying a tenth of
    its weight the same way: how many times over the weight holds the feet down."""
    kg,(x,f,_) = total(weights+([load] if load else []))
    sway,at = (.1*9.81*load[0],load[1][2]) if load else (0,0)
    tip = PUSH*SHOULDER+sway*at
    room = min(max(p[0] for p in feet)-x,x-min(p[0] for p in feet),
               max(p[1] for p in feet)-f,f-min(p[1] for p in feet))
    times = 9.81*kg*room/tip
    assert room>0 and times>2, (where,"tips",round(times,2),(x,f))
    # Weight on the busiest foot, sharing across and along like a table's legs.
    xs,fs = [sorted({p[i] for p in feet}) for i in (0,1)]
    share = max((x-xs[0]),(xs[1]-x))/(xs[1]-xs[0])*max(f-fs[0],fs[1]-f)/(fs[1]-fs[0])
    return times,9.81*kg*share+tip/min(xs[1]-xs[0],fs[1]-fs[0]),kg


def prove(finger, thumb, hand):
    """finger and thumb: [(kg, centre)] in each place they are carried. hand:
    (kg, centre) of the finished hand, fingers curled and straight."""
    base = own_weight()
    cases = [("rolling",post_weight(PARKED)+bridge_weight(4.9),None)]
    cases += [("finger at f %.2f"%c[1],post_weight(POST),(kg,c)) for kg,c in finger]
    cases += [("thumb at f %.2f"%c[1],post_weight(PARKED)+bridge_weight(f),(kg,c)) for f,kg,c in thumb]
    cases += [("whole hand set down",post_weight(PARKED)+bridge_weight(4.33),h) for h in hand]
    found = [(steady(name,base+more,load),name) for name,more,load in cases]
    (least,_,_),name = min(found)
    foot = max(v[1] for v,_ in found)
    print("%d places, pushed %d N at shoulder height: least steady is %s, %.1f times over. "
          "Busiest foot %d N."%(len(found),PUSH,name,least,foot))
    said = []
    def check(what, stress, give):
        assert stress<STRESS and give<SAG, (what,round(stress),round(give*1000,2))
        said.append("%s %.0f MPa %.1f mm"%(what,stress,give*1000))
    # Each rail on its own between the sills, with the whole hand set down on the
    # pair, which the build never does, and with a finger on the bench.
    span,wide = 1.53,.88                    # the cast plates spread it over their width
    kg = 9.81*(max(h[0] for h in hand)+total(base[:2])[0])
    share = max(max((h[1][1]-3.04)/1.81,(4.85-h[1][1])/1.81) for h in hand)
    load,(x,f,z) = max(finger,key=lambda v:v[1][1])
    both,(_,at,_) = total(post_weight(POST)+[(load,(x,f,z)),base[1]])
    rear = 9.81*both*(at-3.04)/1.81
    sag = lambda w:w*(8*span**3-4*wide**2*span+wide**3)/(384*E*RAIL.i)
    check("rail",RAIL.bend(kg*share/2*(span/2-wide/4)),max(sag(rear),sag(kg*share)))
    # The plates between the rails: ribs 40 deep alone would sag, so two 60 x 90 keels run under them.
    keel = Beam(.060,.090,.006,2)
    check("keels",keel.bend(kg*1.81/8),5*kg*1.81**3/(384*E*keel.i))
    f0,load,(x,f,z) = max(thumb,key=lambda v:v[2][1])
    w = 9.81*(load*1.1+total(bridge_weight(f0))[0])
    check("bridge",BRIDGE.bend(w*1.61/4),w*1.61**3/(48*E*BRIDGE.i))
    w2 = 9.81*load*.6
    check("shoe arm",ARM.bend(w2*.65),w2*.65**3/(3*E*ARM.i))
    check("track",Beam(.08,.12,.008).bend(w/2*2.11/4),w/2*2.11**3/(48*E*Beam(.08,.12,.008).i))
    side = PUSH+.1*w
    check("legs",LEG.bend(side/4*2.265),side/4*2.265**3/(3*E*LEG.i))
    check("sill",SILLS.bend(simple(foot,.22,1.83)),foot*.22**2*1.83**2/(3*E*SILLS.i*2.05))
    assert foot/(math.pi*.0155**2)/1e6<STRESS          # foot screw at the root of its thread
    print("Loaded: "+", ".join(said)+".")
