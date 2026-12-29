#!/usr/bin/env python3
"""A29. The finger post: what carries a finished finger from the player's hands into the palm.
Solids and checks, for either hand. Mast metres (x, f, height), newtons, MPa.

`back` is how far the bar is drawn back from the seated finger: BACK to hang a finger, RIDE to change
row, turn the bar or slide the post, 0 seated. `u` is x from the post's middle, `z` height from the bar's."""
import math

from mast_cart import block, gauge, kit, X, Y, Z, O, clear, shift, steps
import hand_cart_frame as frame

E = 205e9
G = 79e9
WORK,PARK = .30,.62             # |x| of the post at work (left -, right +) and parked (left +, right -)
HANG = .706                     # the bar's way: FIRST - HINGE in hand_cart
RIDE = .346                     # beam out, ram in: nothing behind f 5.235, so the bail and push bar are free
ENTRY = .185                    # the finger comes in sideways this far in front of its place on the sleeves
RISE = .075                     # the feed runs this much above the bar's own axis, over the push bar
SPAN = .52,.4888                # between the two screw holes, long and short finger
FIX = .214                      # u of the fixed fork
UPRIGHT = .1005                 # z of the sleeves
TIP = 4.0605,4.038              # f of the sleeves' noses, finger seated: first cover (fixed fork), second cover. The second's screw heads end at 4.0346
LONG = .040,.032                # length of their jaws: the second cover's hole is 36 deep above its screws
MOUTH = 4.154,4.0736            # f of the back of each cover: the stems' shoulders stand on it
HORN,SLANT = 3.988,.017         # f of the horn's front end, seated, and length of its slant: it has pushed the fork over before the second
                                # cover reaches the sleeves, and passes 4 behind the parked front post
PULL = .0126                    # way of the jaws off their cones
SWING = 17.5                    # of the release handle, either way, degrees
CONE,SLIP,BITES = 4.,.06,.40    # degrees; coated jaw on its cone; ribbed rubber on painted aluminium
HOLE,DRAWN = .0095,.0090        # radius of a cover's screw recess, and of a sleeve let go
RUBBER = dict(body=.0005,rib=.0005,wide=.0020,gap=.0012,young=9.4e6)    # moulded on the four jaws; 80 Shore
CORE = .0058                    # radius of the stem's core where a cone starts; two cones, 20 long each
POST_U = .070,.115              # u of each upright's inner and outer face
SQUEEZE = 8000.                 # one T-bolt of the post, N
FRONT_SQUEEZE = 8200.           # one of the front post, N
LEVER = 21.,56.                 # the post's lever from upright, at rest and held
LEAD = 11340.
TOP = 2.12                      # of the uprights: room for the lead bars to travel


def turned(ps, x, h, angle):
    """Solids drawn about (0, f, 0) with the grip to +x, put on the post with the grip turned up by angle."""
    c,s = [round(v,12) for v in (math.cos(math.radians(angle)),math.sin(math.radians(angle)))]
    return [p.moved((((c,0,-s),(0,1,0),(s,0,c)),(x,0,h))) for p in ps]


def rod(name, a, b, r):
    d = [q-p for p,q in zip(a,b)]
    n = math.hypot(*d)
    return gauge(name,[kit.rod(a,tuple(v/n for v in d),n,r)])


def outer(long_):
    return FIX-SPAN[0 if long_ else 1]


def head(long_=True, shut=0., swing=0.):
    """Everything that turns, seated, about its own axis. shut: jaws drawn back; swing: handle, degrees."""
    u1 = outer(long_)
    out = [rod("hub",(0,4.186,0),(0,4.215,0),.088),
           block("bar",.075,FIX-.034,4.190,4.226,-.030,.030),
           block("bar",-.345,-.075,4.190,4.226,-.030,.030),
           block("bar end",-.353,-.345,4.184,4.232,-.036,.036)]
    for u,mouth,tip in zip((FIX,u1),MOUTH,TIP):
        out.append(block("fork",u-.035,u+.035,4.180,4.236,-.125,.125))
        for s in (-1,1):
            z = s*UPRIGHT
            out += [rod("stem",(u,tip+shut,z),(u,mouth,z),.009),rod("stem root",(u,mouth,z),(u,4.182,z),.013),
                    rod("push rod",(u,4.190+shut,s*.040),(u,4.252+shut,s*.040),.005),
                    rod("jaw rod",(u,4.236,z),(u,4.262+shut,z),.0025)]
        out.append(block("yoke",u-.012,u+.012,4.250+shut,4.258+shut,-.115,.115))
    for s in (-1,1):                            # the nylon horn that feels the second cover's edge
        z = sorted((s*.034,s*.054))
        out.append(block("horn arm",u1+.030,u1+.157,4.160,4.180,*z))
        for i in range(4):                      # its slant, in steps
            out.append(block("horn",u1+.117+.0078*(3-i),u1+.157,HORN+SLANT/4*i,HORN+SLANT/4*(i+1),*z))
        out.append(block("horn",u1+.117,u1+.157,HORN+SLANT,4.160,*z))
    out.append(rod("release shaft",(-.350,4.168,0),(FIX+.093,4.168,0),.007))
    for s in (-1,1):
        a = math.radians(45*s+swing)
        out.append(rod("release handle",(FIX+.086,4.168,0),(FIX+.086,4.168+.198*math.cos(a),.198*math.sin(a)),.007))
        out.append(rod("knob",(FIX+.086,4.168+.168*math.cos(a),.168*math.sin(a)),
                       (FIX+.086,4.168+.200*math.cos(a),.200*math.sin(a)),.014))
    out += [block("grip arm",FIX+.035,FIX+.067,4.190,4.420,-.018,.018),
            block("grip arm",FIX+.035,.720,4.385,4.420,-.018,.018),
            rod("grip",(.720,4.4025,-.070),(.720,4.4025,.070),.016)]
    return out


def bar(x, h, back, angle, **how):
    return shift(turned(head(**how),x,h,angle),(0,back,0))


def feed(x, h, back):
    """Drop plate, ram, beam and carriage. From the back the beam goes out first, then the ram."""
    c = h+RISE
    out = [block("drop plate",x-.060,x+.060,4.216+back,4.236+back,h-.066,h+.117),
           rod("ring",(x,4.178+back,h),(x,4.185+back,h),.072),
           block("ram",x-.040,x+.040,4.236+back,4.881+back,c-.042,c+.042)]
    m = max(0.,back-RIDE)
    f0,f1 = 4.585+m,5.235+m
    out += [block("beam",*sorted((x+s*.045,x+s*.050)),f0,f1,c-.070,c+.070) for s in (-1,1)]
    out += [block("beam",x-.045,x+.045,f0,f1,*sorted((c+s*.060,c+s*.070))) for s in (-1,1)]
    return out+carriage(x,h)


def carriage(x, h):
    c = h+RISE
    out = []
    for s in (-1,1):
        out += [block("carriage",*sorted((x+s*.052,x+s*.062)),f0,f1,c-.130,c+.130) for f0,f1 in ((4.946,4.990),(5.030,5.235))]
        out += [block("carriage",x-.042,x+.042,4.990,5.030,*sorted((c+s*.080,c+s*.130))),
                block("carriage",x-.052,x+.052,4.946,5.235,*sorted((c+s*.108,c+s*.122)))]
        for f,k in ((4.965,-1),(5.215,1)):      # rollers: under the beam in front, over it behind
            out.append(rod("feed roller",(x+s*.030,f,c+k*.0845),(x+s*.046,f,c+k*.0845),.014))
    out.append(block("carriage grip",x-.060,x+.060,5.195,5.235,c-.160,c-.130))
    return out


def post(x, held=False):
    a = math.radians(LEVER[held])
    end = lambda r:(x-r*math.sin(a),5.150,.498+r*math.cos(a))
    out = [block("finger post",*sorted((x+s*POST_U[0],x+s*POST_U[1])),4.94,5.08,.385,TOP) for s in (-1,1)]
    out += [block("post rail",*sorted((x+s*.052,x+s*.070)),5.000,5.020,.56,1.86) for s in (-1,1)]
    out += [block("saddle",x-.120,x+.120,4.91,5.09,.365,.385),block("cap",x-.115,x+.115,4.94,5.08,TOP,TOP+.02)]
    out += [rod("T-bolt",(x+s*.040,f,.385),(x+s*.040,f,.470),.016) for s in (-1,1) for f in (4.96,5.04)]
    out += [block("yoke plate",x-.060,x+.060,4.945,5.055,.470,.486),
            block("place pin",x-.006,x+.006,5.101,5.113,.349+.016*held,.440+.016*held),
            block("pin lug",x-.012,x+.012,5.085,5.117,.386,.420),
            rod("cam shaft",(x,4.950,.498),(x,5.162,.498),.012),
            rod("post lever",end(0),end(.420),.0125),rod("post grip",end(.420),end(.560),.016)]
    return out


def place_rail():
    return [block("place rail",-.70,.70,5.101,5.109,.329,.361)]


def whole(x, h, back, angle, **how):
    return post(x)+feed(x,h,back)+bar(x,h,back,angle,**how)


def parked(x=PARK, h=.95):
    return feed(x,h,RIDE)+bar(x,h,RIDE,90)


class Box:
    """b across x, h tall; walls: sides s, top and bottom t. Solid without them."""
    def __init__(self, b, h, s=0, t=0):
        u,v = (b-2*s,h-2*t) if s else (0,0)
        self.b,self.h,self.s,self.t = b,h,s,t
        self.area,self.i,self.j = b*h-u*v,(b*h**3-u*v**3)/12,(h*b**3-v*u**3)/12
    def bend(self, m): return m*self.h/2/self.i/1e6
    def side(self, m): return m*self.b/2/self.j/1e6
    def twist(self, m): return m/(2*(self.b-self.s)*(self.h-self.t)*min(self.s,self.t))/1e6
    def mass(self, l): return self.area*l*7850


RAM,BEAM = Box(.080,.084,.006,.007),Box(.100,.140,.005,.010)
UPRIGHTS = Box(.140,.045,.005,.005)     # each: b along f here


def round_z(d, bore=0.):
    return math.pi*(d**4-bore**4)/32/d


def moving():
    """(kg, u, f) of what turns, seated. Forks and hub are cast steel, drilled and hollowed by a quarter."""
    st = 7850.
    p = [(math.pi*(.088**2-.062**2)*.029*st,0,4.20),(.036*.060*.105*st,.128,4.208),(.036*.060*.270*st,-.210,4.208),
         (.75*.070*.056*.250*st,FIX,4.208),(.75*.070*.056*.250*st,outer(True),4.208),
         (.9,FIX,4.14),(.9,outer(True),4.14),(.35,outer(True)+.1,4.12),(.8,-.02,4.168),(.7,FIX+.086,4.25),
         (.9,.28,4.30),(1.6,.50,4.40),(.45,.720,4.40)]
    return p


def strength(kg, centre):
    """The beam in every section, a finger seated: its weight and a tenth, 200 N leant on its far end."""
    x,f,_ = centre
    w = 9.81*kg*1.1
    off = abs(x)-WORK                           # the finger's middle past the post's
    own = moving()
    b = 9.81*sum(p[0] for p in own)
    said = {}
    def note(what, stress, sag=0.):
        said[what] = stress,sag*1000
    mram = w*(4.602-f)+b*(4.602-4.21)
    hung = w*off                                # rollers alone keep this level
    twist = hung+200*.84                        # leant on: bronze side pads take what the rollers can't
    r1 = (w*(4.602-f+.262)+b*(.392+.262))/.262
    lift = RAM
    ang = mram*.366/(2*E*lift.i)+mram*.262/(3*E*lift.i)     # free length and the part between its rollers
    note("ram",RAM.bend(mram)+200*1.2/RAM.j*.040/1e6*.5,ang*(4.602-f)*.66)
    mb = w*(4.965-f)+b*(4.965-4.21)+9.81*RAM.mass(.645)*.4
    ab = (mram+mb)/2*.363/(E*BEAM.i)+mb*.25/(3*E*BEAM.i)
    note("beam",BEAM.bend(mb),ab*(4.965-f)*.7)
    note("feed twist",max(RAM.twist(twist),BEAM.twist(twist)),twist*(.645/(4*(.074*.077)**2*.006/(2*(.074+.077)))/G)*.02)
    roll = r1/2+twist/2/.060
    back1 = (r1-w-b)/2-hung/2/.060
    front = (mb/.25+w+b+80)/2+twist/2/.080
    note("roller line, of 1500",math.sqrt(max(roll,front)*E/(2*.91)/(math.pi*.014*.016))/1e6)
    md = w*(4.216-f)
    note("drop plate",6*md/(.120*.020**2)/1e6,md*.040/(E*.120*.020**3/12)*(4.2-f))
    share = (off+FIX)/SPAN[0]                   # of the finger on the outer fork
    vert,tor = w*share*(-outer(True)-.075),w*share*(4.208-f)
    slide = Box(.036,.060)
    note("bar",math.hypot(slide.bend(vert),1.7*tor/(.21*.036**2*.060)/1e6),
         w*share*.231**3/(3*E*slide.i)+tor*.231/(G*.036**3*.060/3*.62)*(4.208-f))
    ring = w*share*(4.208-f)/.150*.060
    note("hub",6*ring/(.026*.029**2)/1e6)
    note("ring bolts",md/.100/3/36.6)
    tall = 1.616+RISE-.385
    mp = w*(5.01-f)+(b+300)*.5
    i = 2*(.045*.140**3-.035*.130**3)/12
    note("post",mp*.070/i/1e6,mp*tall/(E*i)*(5.01-f))
    j = 2*(UPRIGHTS.area*.0925**2)*.5           # braced only by cap and saddle: half of a full box
    note("post sideways",(w*off+200*1.4)*.115/j/1e6)
    block_ = mp/.210/2
    assert block_<12700/2, block_
    note("row pin",(w+20)/(2*math.pi*.010**2)*1.7/1e6)
    worst = max((v,k) for k,v in said.items() if "roller" not in k)
    for k,(stress,sag) in said.items():
        assert stress<(1500 if "roller" in k else frame.STRESS) and sag<frame.SAG*1000, (k,stress,sag)
    dip = sum(v[1] for v in said.values())
    assert dip<5., dip
    assert back1>0, "a roller lifts"
    push = .005*max(2*r1-w-b,2*mb/.25+w+b)       # needle rollers on hard strips
    print("Finger post: "+", ".join("%s %.0f MPa%s"%(k,s,"" if g<.05 else " %.1f mm"%g) for k,(s,g) in said.items())
          +". Far end dips %.1f mm. Rail shoes %.1f kN of 12.7. Push %.0f N rolling, %.0f through a click."%(dip,block_/1000,push,push+100))
    return worst


def tips(kg, centre):
    """Four T-bolts of the post against tipping: the finger, its sway and 200 N leaning at 1.4 above the table."""
    x,f,_ = centre
    w = 9.81*kg
    own = 9.81*145.                            # post, weights and carriage, middle at f 5.01
    feed_ = 9.81*(sum(p[0] for p in moving())+RAM.mass(.645)+BEAM.mass(.65))
    need = []
    for lean in (-1,1):                         # towards the mast, and back
        edge = 4.91 if lean<0 else 5.09
        for load,at in ((w,f),(0.,f)):
            m = 200*1.4+.05*load*1.4+lean*(load*(at-edge)+feed_*((4.65 if load else 4.75)-edge)+own*(5.01-edge))
            need.append(m/(2*sum(abs(edge-s) for s in (4.96,5.04))))
    side = (200*1.4+w*(abs(x)-WORK)-0*own)/(2*(.080+.160))
    worst = max(*need,side)
    assert SQUEEZE>=1.3*worst, ("post tips",worst)
    bolt("Finger post",SQUEEZE,worst)


def bolt(what, squeeze, need):
    """One M12 T-bolt: shank, head 23 x 36 x 10, and the slot's two cast lips 12 thick."""
    shank = squeeze/84.3
    land = 2*(.0115-.0072)*.036                 # both lips, slot's bevel off
    press = squeeze/land/1e6
    arm = (.0115+.0072)/2-.006                  # from the shank's side to the middle of a land
    head = 6*(squeeze/2*arm)/(.036*.010**2)/1e6
    lip = 6*(squeeze/2*.0022)/(.036*.012**2)/1e6+squeeze/2/(.036*.012)/1e6
    assert max(shank,press,head,lip)<frame.STRESS, (what,shank,press,head,lip)
    print("%s: each T-bolt needs %.1f kN, springs give %.1f: %.2f times. Shank %.0f, head %.0f, lips pressed %.0f, bent %.0f MPa."
          %(what,need/1000,squeeze/1000,squeeze/need,shank,head,press,lip))


def stem_stress(kg):
    """Two of the four stems take all of it, as before. Steps: core Ø11.6 at the jaws, Ø18 in the cover, Ø26 behind it."""
    v = 9.81*kg/2
    found = {}
    for mouth,tip in zip(MOUTH,TIP):
        found["core"] = v*.020/round_z(2*CORE,.005)/1e6
        found["Ø18"] = max(found.get("Ø18",0),v*(mouth-tip-.020)/round_z(.018,.005)/1e6)
        found["Ø26"] = max(found.get("Ø26",0),v*(4.182-tip-.020)/round_z(.026,.005)/1e6)
    assert max(found.values())<=120, found
    return found


def wedge(kg, centre):
    """Pulled forward, a jaw climbs its cone and presses harder than it can slide."""
    ratio = math.tan(math.radians(CONE)+math.atan(SLIP))
    assert BITES/ratio>=1.25, ratio
    pull = 9.81*kg*1.1*(4.154-centre[1])/(2*UPRIGHT)*.70+50*.75/(2*UPRIGHT)     # one upper sleeve, outer fork
    side = pull/ratio/4
    assert side<4000, side
    return BITES/ratio,pull,side


def rubber(pull, side, long_):
    """One sleeve: goes in let go, spreads until its ribs press, and stays on its jaws."""
    slope = math.tan(math.radians(CONE))
    free = DRAWN+PULL*slope                     # as far as its cones can spread it
    jaw = DRAWN-RUBBER["body"]-RUBBER["rib"]    # outside of the bronze
    wall = jaw-(CORE+long_/2*slope)             # its thin end
    left = long_/2-PULL                         # of each cone still under the jaws when spread all the way, with nothing in the way
    cover = RUBBER["wide"]/(RUBBER["wide"]+RUBBER["gap"])*jaw/HOLE      # ribs, and the slits between the jaws
    press = 4*side/(2*math.pi*HOLE*long_*cover)
    form = RUBBER["wide"]/2/RUBBER["rib"]
    squash = press/(RUBBER["young"]*(1+form**2))*(RUBBER["rib"]+RUBBER["body"])
    tear = pull/(2*math.pi*jaw*long_*jaw/HOLE)
    assert HOLE-DRAWN>=.0004, "sleeve rubs its hole when let go"
    assert free-HOLE>=1.5*squash, ("cones end before the ribs are pressed",free,squash)
    held = long_/2-(HOLE-DRAWN+squash)/slope    # and with the finger on them
    assert wall>=.0007 and left>=.003 and held>=.005 and press<15e6 and tear<2e6, (wall,left,held,press,tear)
    return HOLE-DRAWN,free,squash,press/1e6,tear/1e6,held


def balance():
    kg = sum(p[0] for p in moving())
    return kg,9.81*sum(p[0]*p[1] for p in moving())


def spare_weight():
    """The carriage's counterweight: two lead bars in the uprights, on a chain each."""
    kg = balance()[0]+RAM.mass(.645)+BEAM.mass(.65)+7.5+17.    # drop plate and ring 7.5, carriage 17
    long_ = kg/2/(.033*.128*LEAD)
    assert long_+(1.616-.776)<TOP-.385-.08, long_
    return kg,long_


def mirror():
    """The bar turned half over on the right hand's place is the left hand's mirror image."""
    flip = ((-1,0,0),(0,1,0),(0,0,1)),(0,0,0)
    for long_ in (True,False):
        a = [p.moved(flip) for p in bar(-WORK,1.2,0,0,long_=long_)]
        b = bar(WORK,1.2,0,180,long_=long_)
        key = lambda ps:sorted((p.key,*[round(v,6)+0. for v in (*p.lo,*p.hi)]) for p in ps)
        assert key(a)==key(b)


def works():
    """The feed in itself, over its whole way; the bar's turn past the post; the push bar and its bail."""
    behind = [block("push bar",-.70,.70,5.2595,5.3005,.9995,1.0405),block("bail",-.70,.70,5.2441,5.2601,.9369,.9529)]
    for row in ORDER_ROWS:
        for back in steps(0,HANG,40):
            f = feed(0,row,back)
            for i,name in enumerate(("ram","beam")):
                mine = [p for p in f if p.key==name]
                clear(mine,[p for p in f if p.key not in ("ram","beam","drop plate","ring")]+post(0)+behind,"feed")
            clear([p for p in f if p.key=="ram"],[p for p in f if p.key=="beam"],"ram in beam")
            clear(bar(0,row,back,0)+[p for p in f if p.key in ("drop plate","ring")],
                  post(0)+carriage(0,row)+[p for p in f if p.key=="beam"]+behind,"bar at the post")
    for h in steps(.776,1.616,60):
        clear(feed(0,h,RIDE),post(0)+behind,"carriage rides")
    for h in (.95,*ORDER_ROWS):
        for a in steps(0,180,60):
            clear(bar(0,h,RIDE,a),post(0)+carriage(0,h)+behind,"bar turns")
    for swing in (-SWING,SWING):                # handle against its own bar, both ways
        ps = head(shut=PULL,swing=swing)
        clear([p for p in ps if p.key in ("release handle","knob")],[p for p in ps if p.key in ("grip arm","fork","bar","yoke","grip")],"handle")
        clear([p for p in ps if p.key in ("release handle","knob")],post(-0.)+carriage(0,0),"handle at the post",(0,HANG,0))


ORDER_ROWS = .776,1.056,1.336,1.616


def horn():
    """Hung with the fork at the long place, a short finger's second cover pushes the fork over
    before its sleeve gets there; a long one never touches it."""
    for edge,span in ((-.490,SPAN[0]),(-.4588,SPAN[1])):   # measured on AR-564: full width up to f 4.0406, then 28 in over the last 33
        root = -WORK+outer(True)+.117
        for ahead in steps(.12,0,120):          # what is left of the way onto the sleeves
            need = 0.
            for f in steps(4.0056,MOUTH[1],136):
                into = f-ahead-HORN             # how far behind the horn's front end
                if into>=0:
                    need = max(need,edge-.848*max(0.,f-4.0406)-(root+.0312*(1-min(into/SLANT,1))))
            if MOUTH[1]-ahead>TIP[1]:
                assert abs(need-(SPAN[0]-span))<.0015, (span,ahead,need)
        assert need==0 or span<SPAN[0]


def prove(cases):
    """cases: (kg, centre) of each finger, seated, as the left hand has it."""
    mirror(); works(); horn()
    for kg,centre in cases:
        strength(kg,centre); tips(kg,centre)
        s = stem_stress(kg); w = wedge(kg,centre)
        for name,long_ in zip(("first","second"),LONG):
            gap,free,squash,press,tear,held = rubber(*w[1:],long_)
            print("Rubber sleeve, "+name+" cover, %.0f long: %.1f of each cone under it with a finger on. Let go"%(long_*1000,held*1000)+" %.1f mm clear all round; can spread to Ø%.1f, %.2f a side past the hole's wall, %.2f used at %.0f MPa on the ribs; its bond carries %.1f MPa. Friction needed %.3f."
                  %(gap*1000,2000*free,(free-HOLE)*1000,squash*1000,press,tear,BITES/w[0]))
        print("Stems: "+", ".join("%s %.0f"%v for v in s.items())+" MPa. Jaws hold %.2f times what they must; an upper one pulls %.0f N, presses %.0f a side."%w)
    print("Bar %.1f kg, %.1f N m out of balance; moving %.1f kg, two lead bars %.2f long."%(*balance(),*spare_weight()))
