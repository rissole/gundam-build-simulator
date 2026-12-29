import sys
from math import cos, sin, radians, tau, sqrt
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import bpy
from mathutils import Matrix, Vector

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
s = spec_from_file_location("rig_kit", HERE.parents[1]/"rig-kit/build.py")
kit = module_from_spec(s)
s.loader.exec_module(kit)
kit.PALETTE["red"] = ("e13823", .1, .4, 0)
kit.OUT = HERE/"output"
MAST = kit.rot((1, 0, 0), -90)

def at(x, f, h):
    return (x, h, -f)

Y, S, D, G, B, R, T = "yellow", "slate", "deep_slate", "graphite", "bronze", "rubber", "steel"
X, F, H, O = (1,0,0), (0,1,0), (0,0,1), (0,0,0)
sides = (-1,1)

def angles(n, phase=0):
    return [tau*(i+phase)/n for i in range(n)]

def studs(p, x, radius, n, sign=1, size=.011):
    for a in angles(n,.5):
        p.bolt((x,radius*cos(a),radius*sin(a)),(sign,0,0),size,.008)

def cable(p, path, radius=.012):
    pts=kit.fillet(path,.043,1)
    for i,j in [(0,1),(-1,-2)]:
        pts[i]=Vector(pts[i])+(Vector(path[j])-Vector(path[i])).normalized()*.012
    p.sweep(R,pts,radius,8)
    for i,j in [(0,1),(-1,-2)]:
        a = Vector(path[i])
        d = (Vector(path[j])-a).normalized()
        p.lathe(T,a,d,[(0,.018),(.009,.018),(.011,.016),(.036,.016)],12)

def wall(p, outline, x1, x2, bevel=.003, mat=Y):
    p.prism(mat,[(z,y) for y,z in outline],"x",x1,x2,bevel)

def shoe(p,z):
    # Oil bronze guide strips and return lips straddle the T.
    for sign in sides:
        with p.frame(Matrix.Translation((.52,0,z)) @ Matrix.Diagonal((sign,1,1,1))):
            p.span(S,(.057,-1.398,-.118),(.079,-1.302,.118),.008)
            p.span(B,(.0515,-1.386,-.11),(.061,-1.329,.11),.002)
            p.span(B,(.031,-1.395,-.11),(.073,-1.3755,.11),.003)
            for dz in (-.086,.086):
                p.bolt((.08,-1.295,dz),F,.016,.012)
    p.lathe(T,(.478,-1.2935,z),X,[(0,.042),(.003,.045),(.081,.045),(.084,.042)],16)
    p.rod(G,(.448,-1.2935,z),(.592,-1.2935,z),.017,12)
    for x in (.461,.579):
        p.box(Y,(x,-1.272,z),(.023,.074,.104),.004)

def holed_web(p, a,b, bottom,top, end_bottom,end_top, radius):
    # Loft the rolled edges of a lightening hole into the four sides of the web.
    mid = (a+b)/2
    z = (bottom+top+end_bottom+end_top)/4
    outer,inner = [],[]
    for t in angles(16):
        u,v = cos(t),sin(t)
        scale = max(abs(u),abs(v))
        w = .5+.5*u/scale
        h = .5+.5*v/scale
        # Use the two samples either side of each corner for its chamfer.
        if abs(u)>.3 and abs(v)>.3:
            if abs(u)>abs(v)+.01:
                h=.975 if v>0 else .025
            elif abs(v)>abs(u)+.01:
                w=.98 if u>0 else .02
            else:
                w=.992 if u>0 else .008
                h=.990 if v>0 else .010
        outer.append((a+w*(b-a),(1-w)*(bottom+h*(top-bottom))+w*(end_bottom+h*(end_top-end_bottom))))
        inner.append((mid+radius*u,z+radius*v))
    inset=[(mid+.974*(f-mid),z+.96*(h-z)) for f,h in outer]
    p.loft([[(x,f,h) for f,h in pts] for x,pts in
            [(.55,inset),(.554,outer),(.686,outer),(.69,inset),(.69,inner),(.55,inner)]],Y,closed=True)
    for x in (.545,.687):
        p.ring_solid(Y,(x,mid,z),X,[(0,radius+.018),(.01,radius+.018)],radius-.002,12)

def fork(p):
    wall(p,[(-1.20,-.50),(-.85,-.085),(-.79,-.085),(-.79,.15),(-1.20,.36)],.55,.69,.004)
    holed_web(p,-.795,-.46,-.08,.145,-.08,.135,.071)
    holed_web(p,-.46,-.112,-.08,.135,-.08,.124,.058)
    wall(p,[(-1.207,.345),(-.81,.132),(-.083,.104),(-.045,.123),(-.80,.156),(-1.207,.37)],.54,.70)
    wall(p,[(-1.202,-.508),(-.844,-.085),(-.10,-.085),(-.06,-.111),(-.087,-.067),(-.857,-.067),(-1.202,-.475)],.54,.70)
    for sign in sides:
        wall(p,[(-1.297,sign*.065),(-1.296,sign*.367),(-.965,sign*.101)],.538,.562)
    p.ring_solid(Y,O,X,[(.54,.126),(.55,.136),(.681,.136),(.692,.126)],.093,24)
    p.ring_solid(B,O,X,[(.536,.097),(.704,.097)],.083,24)
    p.ring_solid(S,O,X,[(.687,.129),(.693,.129),(.697,.125)],.098,24)
    studs(p,.697,.113,6,size=.010)

def turner(p):
    p.ring_solid(S,O,X,[(-.792,.098),(-.789,.104),(-.775,.104),(-.772,.111),
                       (-.748,.111),(-.742,.125),(-.696,.125)],.047,24)
    studs(p,-.742,.112,10,-1,.010)
    studs(p,-.792,.084,6,-1,.011)
    for i in range(2):
        f = .043-i*.086
        x = -.603-i*.046
        p.hexa(T,(-.755,f,.096),H,.021,.045)
        p.sweep(S,kit.fillet([(-.755,f,.132),(-.755,f,.19),(x,f,.19),(x,-.119,.19)],.035,3),.017,6)
        cable(p,[(x,-.10,.19),(x,-.25,.169),(x,-.78,.192),(x,-1.05,.236),(x,-1.18,.236)])
        p.hexa(T,(x,-1.165,.236),(0,-1,0),.022,.054)
    for f,z in [(-.24,.17),(-.54,.182),(-.84,.202)]:
        p.box(D,(-.626,f,z-.014),(.092,.026,.062),.003)

def carriage():
    p = kit.Part()
    with p.frame(MAST):
        # Sheet interrupted by two pairs of roller pockets and the pawl windows.
        p.span(Y,(-.36,-1.307,-.72),(.36,-1.295,.58))
        # Flush reinforcing frame. The back cannot project into the counterweight lane.
        for lo,hi in ((-.669,-.297),(-.263,.123),(.157,.529)):
            p.span(Y,(-.326,-1.32,lo),(.326,-1.305,hi),.002)
        for x in (-.343,.343):
            p.box(Y,(x,-1.312,-.07),(.034,.016,1.30),.002)
        for z in (-.703,-.28,.14,.563):
            p.box(Y,(0,-1.312,z),(.652,.016,.034),.002)
        for x in (-.29,0,.29):
            p.box(Y,(x,-1.217,-.07),(.026,.16,1.25),.003)
        for z in (-.553,-.026,.412):
            p.box(Y,(0,-1.238,z),(1.18,.122,.026),.003)
        for z in (-.695,.555):
            p.box(Y,(0,-1.263,z),(1.19,.07,.049),.004)
        for sign in sides:
            with p.frame(Matrix.Diagonal((sign,1,1,1))):
                for a,b,intervals in [
                    (.36,.445,[(-.72,-.39),(-.14,.58)]),
                    (.445,.472,[(-.72,.58)]),(.472,.568,[(-.72,-.573),(-.467,.407),(.513,.58)]),
                    (.568,.593,[(-.72,.58)])]:
                    for lo,hi in intervals:
                        p.span(Y,(a,-1.32,lo),(b,-1.295,hi))
                p.prism(Y,[(.593,-.72),(.66,-.653),(.66,.513),(.593,.58)],'y',-1.32,-1.23,.004)
                for z in (-.695,.555):
                    for x in (.19,.438,.564):
                        p.bolt((x,-1.228,z),F,.016,.012)
                for z in (-.604,.463):
                    p.bolt((.626,-1.23,z),F,.016,.012)
                for z in (-.52,.46):
                    shoe(p,z)
                fork(p)
                for x in (.072,.152):
                    wall(p,[(-1.35,.577),(-1.35,.618),(-1.33,.64),(-1.303,.64),
                            (-1.193,.504),(-1.193,.483),(-1.295,.522)],x,x+.016)
                p.rod(T,(.0735,-1.32,.60),(.1665,-1.32,.60),.014,12)
                for x in (.34,.465):
                    p.box(S,(x,-1.274,-.24),(.036,.083,.10),.006)
                p.rod(T,(.338,-1.26,-.24),(.472,-1.26,-.24),.018,12)
        turner(p)
        p.ring_solid(S,(.77,0,0),F,[(-.20,.034),(-.194,.04),(-.145,.04),(-.14,.035)],.018,12)
        p.box(S,(.714,-.205,0),(.063,.13,.101),.006)
        for f in (-.241,-.16):
            for z in (-.034,.034):
                p.bolt((.7455,f,z),X,.011,.005)
    top = kit.obj("Carriage",p,at=O)
    for sign,label in zip(sides,"LR"):
        q = kit.Part()
        with q.frame(MAST):
            wall(q,[(-.123,-.097),(-.123,-.083),(-.10,-.083),(-.024,.018),(.016,.026),
                    (.089,.066),(.10,.038),(.008,-.017),(-.074,-.094)],-.018,.018,.001,T)
            q.rod(S,(-.017,0,0),(.017,0,0),.027,16)
            q.torus(B,O,X,.031,.005,12,4)
        kit.obj("Dog_"+label,q,at=at(sign*.405,-1.26,-.24),parent=top)
    q = kit.Part()
    with q.frame(MAST):
        q.rod(T,(0,-.07,0),(0,.04,0),.015,12)
        q.rod(T,(0,-.086,0),(0,-.067,0),.012,12)
        q.torus(Y,(0,-.105,0),X,.027,.007,12,5)
    kit.obj("Tip_Pin",q,at=at(.77,-.13,0),parent=top)

def bell(p):
    def shell(mat, profile):
        p.loft([[(r*cos(a),r*sin(a),z) for a in angles(40 if mat==R else 32)] for z,r in profile],
               mat,closed=True,smooth=True)
    # Radial section from skirt up to crown, returning down the spherical seat.
    seat = [(h,sqrt(.3406**2-h*h)) for h in [0,.04,.08,.12,.16,.195,.225,.255,.28,.30]]
    shell(Y,[(-.11,.457),(-.10,.467),(-.057,.467),(-.05,.46),(.249,.46),
             (.269,.454),(.348,.398),(.4,.34),(.447,.24),(.476,.133),(.48,.058),
             (.34,.058),(.307,.173)]+[(z,r+.012) for z,r in reversed(seat[::3])]+[(-.11,.352)])
    shell(R,seat+[(z,r+.016) for z,r in reversed(seat[::3])])
    p.ring_solid(G,O,H,[(-.057,.466),(-.045,.466)],.455,32)
    p.lathe(S,O,H,[(.34,.069),(.471,.069),(.478,.09),(.522,.09),(.535,.077)],16)
    p.torus(T,(0,0,.568),F,.039,.013,16,6)
    for a in angles(8,.5):
        with p.frame(kit.rot(H,a*360/tau)):
            p.prism(Y,[(.45,-.066),(.468,-.063),(.468,.259),(.407,.351),(.341,.41),
                       (.235,.457),(.145,.477),(.141,.464),(.319,.391),(.445,.249)],"y",-.019,.019,.003)
    for a in angles(20,.5):
        with p.frame(kit.rot(H,a*360/tau)):
            p.bolt((.464,0,-.081),X,.014,.007)
    for sign in sides:
        axis = (sign,0,0)
        p.lathe(Y,O,axis,[(.442,.117),(.481,.126),(.494,.117),(.508,.105)],16)
        p.lathe(S,O,axis,[(.503,.111),(.521,.111),(.526,.106)],16)
        studs(p,.526*sign,.094,6,sign,.010)
        p.lathe(T,O,axis,[(.512,.08),(.705 if sign<0 else .754,.08)],16)
    p.rod(T,(-.696,0,0),(-.796,0,0),.045,16)
    p.box(G,(-.797,.034,0),(.004,.018,.012),.001)
    p.box(Y,(-.797,-.021,0),(.004,.044,.011),.001)
    # Slotted index disc. Leave the two thin cheeks either side of the pin.
    outline = [(.12*cos(a),.12*sin(a)) for a in angles(32)]
    wall(p,outline[:16]+[(-.119,.017),(-.084,.017),(-.084,-.017),(-.119,-.017)]+outline[17:],
         .75,.79,.002,S)
    studs(p,.79,.084,6,1,.013)
    p.lathe(T,O,X,[(.787,.058),(.795,.058),(.8,.053)],16)

def bracket(p):
    for lo,hi in [(-.10,-.06),(-.46,-.43)]:
        p.prism(S,[(-.24,-.59),(-.215,-.62),(.215,-.62),(.24,-.59),(.24,-.424),
                   (.19,-.38),(-.19,-.38),(-.24,-.424)],'z',lo,hi,.004)
    p.span(D,(-.238,-.618,-.45),(.238,-.59,-.176),.004)
    for sign in sides:
        with p.frame(Matrix.Diagonal((sign,1,1,1))):
            p.span(D,(.205,-.618,-.20),(.238,-.59,-.08),.004)
            wall(p,[(-.585,-.064),(-.391,-.064),(-.375,.105),(-.409,.105)],.198,.222,.004)
            p.rod(T,(.16,-.5,-.467),(.16,-.5,-.041),.025,16)
            p.hexa(T,(.16,-.5,-.06),H,.042,.024)
            for z in (-.212,-.391):
                p.bolt((.2,-.62,z),(0,-1,0),.015,.011)
    base=(.16,-.5,0)
    p.lathe(S,base,H,[(-.061,.081),(-.04,.081),(-.035,.063),(.086,.063),(.094,.057)],16)
    p.lathe(D,base,H,[(.087,.065),(.112,.065),(.118,.059)],16)
    for a in angles(4,.5):
        p.bolt((.16+.072*cos(a),-.50+.072*sin(a),-.04),H,.010,.008)
    for a in angles(6):
        p.bolt((.16+.048*cos(a),-.50+.048*sin(a),.118),H)
    for i in sides:
        x=.16+i*.026
        p.hexa(T,(x,-.50,.116),H,.019,.027)
        p.rod(S,(x,-.514,.134),(x,-.455,.134),.016,12)

def outrigger(p):
    # Broad curved web with rolled top and lower flanges.
    arm=[(.15,.38),(.32,.361),(.361,.487),(.415,.603),(.493,.653),
         (.643,.663),(.636,.711),(.469,.722),(.391,.701),(.319,.642),(.238,.492)]
    p.prism(Y,arm,'y',.264,.336,.009)
    p.prism(Y,[(.215,.45),(.311,.635),(.386,.703),(.468,.728),(.642,.718),
               (.644,.694),(.473,.702),(.402,.681),(.333,.621),(.243,.439)],'y',.24,.36,.004)
    p.box(Y,(.6,.30,.660),(.18,.16,.02),.003)
    for x in (.534,.666):
        for f in (.242,.358):
            p.bolt((x,f,.67),H,.014,.012)
    for i in sides:
        x=.16+.026*i
        cable(p,[(.46,.30+i*.045,.634),(.37,.30+i*.045,.634),
                 (x,.178,.524),(x,-.12,.504),(x,-.344,.401),(x,-.456,.286),
                 (x,-.406,.134),(x,-.462,.134)])
        p.box(D,(x,-.12,.484),(.047,.028,.102),.004)

def jaw(p,sign):
    # Local coordinates in the outward-facing half of the closed head.
    with p.frame(Matrix.Diagonal((sign,1,1,1)) @ Matrix.Translation((-.16,.50,0))):
        def band(mat,profile):
            rings=[]
            for t in [-60,-59]+list(range(-50,90,10))+[89,90]:
                edge=t in (-60,90)
                ring=[]
                for r,z in profile:
                    if edge:
                        r += .003 if r<sum(v for v,_ in profile)/len(profile) else -.003
                        z += .003 if z<sum(v for _,v in profile)/len(profile) else -.003
                    a=radians(t)
                    x=max(.0005,r*cos(a))
                    if edge and mat==R:
                        x+=.0012
                    ring.append((x,r*sin(a),z))
                rings.append(ring)
            p.loft(rings,mat)
        band(Y,[(.294,-.17),(.472,-.17),(.48,-.178),(.48,-.312),(.472,-.32),
                (.302,-.32),(.294,-.312)])
        band(R,[(.1105,-.325),(.14,-.325),(.14,-.42),(.1105,-.42)])
        band(Y,[(.138,-.327),(.194,-.327),(.20,-.331),(.20,-.414),(.194,-.418),(.138,-.418)])
        for t in range(-55,90,20):
            with p.frame(kit.rot(H,t)):
                p.bolt((.478,0,-.243),X,.017,.010)
                p.prism(Y,[(.161,-.338),(.348,-.306),(.427,-.309),(.382,-.345),
                           (.193,-.41),(.161,-.407)],'y',-.012,.012)
        p.prism(Y,[(.106,-.485),(.165,-.519),(.24,-.432),(.307,-.338),
                   (.223,-.271),(.128,-.407)],'z',-.36,-.18,.009)
        p.ring_solid(S,(.16,-.50,0),H,[(-.421,.062),(-.411,.072),(-.173,.072),
                      (-.165,.068),(-.12,.068)],.027,24)
        # Each tooth has a narrow crown and a tapered root.
        outline=[]
        for k in range(7):
            a=180+15*k+(0 if sign>0 else 7.5)
            if a>271:
                break
            for offset,r in [(-4,.146),(-2.2,.17),(2.2,.17),(4,.146)]:
                t=radians(a+offset)
                outline.append((.16+r*cos(t),-.50+r*sin(t)))
        for t in range(270,179,-30):
            outline.append((.16+.052*cos(radians(t)),-.50+.052*sin(radians(t))))
        p.prism(T,outline,'z',-.16,-.125,.002)

def clasp(q, sign):
    # Clevis ears welded to the rim. Leave a continuous bore through both.
    with q.frame(Matrix.Translation((-.16,.50,0))):
        for z in (-.326,-.198):
            q.ring_solid(Y,(.14,.538,z),H,[(0,.046),(.003,.049),(.034,.049),(.037,.046)],.026,14)
            q.span(Y,(.099,.426,z+.001),(.181,.507,z+.036),.004)
        q.span(Y,(.116,.435,-.314),(.164,.476,-.174),.004)
        if sign>0:
            q.lathe(T,(.14,.538,0),H,[(-.337,.031),(-.334,.034),(-.327,.034),(-.327,.025),
                      (-.16,.025),(-.16,.034),(-.153,.034),(-.15,.031)],16)

def latch(jaw, sign):
    p=kit.Part()
    with p.frame(MAST):
        if sign>0:
            for x in (0,-.28):
                p.ring_solid(S,(x,0,0),H,[(-.044,.045),(-.04,.049),(.04,.049),(.044,.045)],.026,14)
            p.span(S,(-.248,-.035,-.043),(-.032,.035,.043),.005)
        else:
            p.lathe(T,O,H,[(-.09,.024),(.075,.024),(.081,.018)],16)
            p.rod("red",(0,0,-.081),(0,0,-.06),.025,16)
            p.lathe(Y,O,H,[(-.114,.038),(-.11,.042),(-.085,.042),(-.082,.039)],20)
    kit.obj("Hasp" if sign>0 else "Lock_Pin",p,at=at(-sign*.02,1.038,-.244),parent=jaw)

def head():
    p = kit.Part()
    with p.frame(MAST):
        bell(p)
        bracket(p)
        outrigger(p)
    top=kit.obj("Head",p,at=O)
    mount=bpy.data.objects.new("Mount_Handle",None)
    bpy.context.collection.objects.link(mount)
    mount.parent=top
    mount.location=(.60,.30,.650)
    for sign,label in zip(sides,"LR"):
        q=kit.Part()
        with q.frame(MAST):
            jaw(q,sign)
            with q.frame(Matrix.Diagonal((sign,1,1,1))): clasp(q,sign)
        node=kit.obj("Jaw_"+label,q,at=at(sign*.16,-.50,0),parent=top)
        latch(node,sign)

MODELS={"mast_carriage":carriage,"mast_head":head}
names=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else list(MODELS)
for name in names:
    kit.reset()
    MODELS[name]()
    kit.export(name)
