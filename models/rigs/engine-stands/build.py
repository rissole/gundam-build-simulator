"""Engine fixtures, in Godot metres. Run from the repository root."""
import sys
from pathlib import Path
from math import sin, cos, radians, sqrt

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/'chamber-frames'))
from build import kit, Part, obj, V, rot, move, bolt, turn, X, Y, Z

OUT = HERE/'output'
# Machine origin is the hanging chamber axis. Block coordinates relative to its centre.
BLOCK = (-1.765, 0, 2.34)
XS = (-1.035, -.345, .345, 1.035)


def block():
    p = Part()
    p.box('deep_slate',(0,.02,0),(2.75,.04,.51),.007)
    for x in XS:
        with p.frame(move(x,0,0)):
            p.box('slate',(0,.054,0),(.325,.028,.42),.006)
            for a in (-1,1):
                for b in (-1,1):
                    p.anchor(.124*a,.068,.164*b)
                p.prism('slate',[(a*z,y) for z,y in [(.059,.068),(.142,.068),(.142,.10),(.078,.22),(.059,.22)]],
                        'x',-.009,.009,.002)
            p.box('slate',(0,.219,0),(.152,.302,.122),.008)
            for y in (.071,.367):
                for a in (-1,1):
                    p.rod('worn',(-.069,y,.061*a),(.069,y,.061*a),.004)
            p.box('slate',(0,.38,0),(.37,.02,.29),.004)
            for a in (-1,1):
                p.prism('slate',[(a*x,y) for x,y in [(.075,.25),(.163,.352),(.163,.371),(.075,.371)]],
                        'z',-.009,.009,.002)
    # Continuous rolled beam under all four receiver plates.
    for s in (-1,1):
        p.box('deep_slate',(0,.436,.103*s),(2.73,.092,.015),.002)
    p.box('slate',(0,.491,0),(2.75,.018,.414),.003)
    for x in XS:
        with p.frame(move(x,0,0)):
            p.box('deep_slate',(0,.521,0),(.446,.042,.396),.007)
            p.box('rubber',(0,.546,0),(.116,.008,.30),.001)
            for s in (-1,1):
                p.box('slate',(.133*s,.559,0),(.15,.034,.396),.003)
                p.box('rubber',(.109*s,.578,0),(.114,.004,.296),.001)
                p.box('rubber',(.055*s,.56,0),(.006,.036,.292),.001)
                p.box('rubber',(0,.561,.149*s),(.104,.038,.012),.001)
                p.box('slate',(0,.559,.1765*s),(.116,.034,.043),.002)
                for t in (-1,1):
                    bolt(p,(s*.183,.576,t*.16),Y,.013,.011)
            # Pointer inset at the key end.
            p.prism('steel',[(-.019,.187),(.019,.187),(0,.159)],'y',.575,.577)
    root = obj('AxleBlock',p,BLOCK)
    for i,x in enumerate(XS):
        obj('Shoulder%d'%i,at=(x,.58,0),parent=root)


def export(name, make):
    kit.OUT = OUT
    kit.reset()
    make()
    kit.bpy.context.view_layer.update()
    kit.export(name)
    print(name,kit.triangles())


def shoe(root, tag, d):
    mount = obj('Guide'+tag,parent=root,m=move(-.64,0,0)@rot(Y,-d))
    p = Part()
    p.box('slate',(.662,-.038,0),(.128,.014,.048),.002)
    for s in (-1,1):
        p.box('deep_slate',(.662,-.020,.024*s),(.128,.030,.006),.001)
        for x in (.637,.709):
            bolt(p,(x,-.025,.027*s),(0,0,s),.004,.003)
    p.box('slate',(.692,.009,0),(.065,.027,.048),.003)
    turn(p,'graphite',(.699,.022,0),Y,.005,.010)
    obj('Sleeve'+tag,p,parent=mount)
    obj('Contact'+tag,kit.lens_part((.699,.027,0),Y,.007),parent=mount)
    p = Part()
    turn(p,'steel',(0,0,0),Z,.021,.004)
    turn(p,'yellow',(0,0,.020),Z,.008,.009)
    obj('Latch'+tag,p,(.615,-.024,.028),mount)
    p = Part()
    for a,b in ((0,.100),(.110,.124)):
        p.box('steel',((a+b)/2,0,0),(b-a,.014,.041),.001)
    for s in (-1,1):
        p.box('steel',(.105,.006*s,0),(.012,.002,.041))
    mid = obj('Slide'+tag,p,(.597,-.024,0),mount)
    p = Part()
    p.box('worn',(.124,0,0),(.124,.012,.035),.001)
    p.box('yellow',(.081,.018,0),(.039,.027,.036),.002)
    nose = obj('Ram'+tag,p,(-.058,.013,0),mid)
    p = Part()
    p.box('yellow',(.002,.014,0),(.060,.020,.040),.002)
    # A continuous rectangular land around an open pilot well.
    for j in range(24):
        a = radians(15*j)
        c,s = cos(a),sin(a)
        r = min((.022 if c>0 else .028)/max(abs(c),1e-8),.024/max(abs(s),1e-8))
        if j==0:
            rings = []
        rings.append([(x*c,y,x*s) for x,y in ((.0125,.024),(r,.024),(r,.044),(.0125,.044))])
    p.loft(rings,'steel',closed=True)
    obj('Sole'+tag,p,(.087,.002,0),nose)


def fork(tag, angle, cart):
    # X points away from the load. All cart heads start parked.
    base = obj('Bearing'+tag,m=rot(Y,-angle))
    seat = 2.56 if cart else 2.72
    p = Part()
    if cart:
        turn(p,'steel',(.91,2.32,0),Y,.142,.032)
        turn(p,'yellow',(.91,2.439,0),Y,.024,.044)
    y = seat-.035-(.024 if cart else 0)
    turn(p,'deep_slate',(.855,y,0),X,.091,.042,24,.022)
    turn(p,'worn',(.840,y,0),X,.016,.037,24,.022)
    turn(p,'steel',(.946,y,0),X,.006,.029,16)
    for i in range(6):
        a = radians(60*i)
        bolt(p,(.952,y+.022*cos(a),.022*sin(a)),X,.004,.003)
    pivot = obj('Jack'+tag,p,parent=base)
    p = Part()
    if cart:
        turn(p,'worn',(0,0,0),X,.101,.021,16,.0185)
        obj('Stage'+tag,p,(.844,seat-.059,0),pivot)
        p = Part()
    turn(p,'steel',(0,0,0),X,.125 if cart else .23,.018)

    p.lathe('yellow',(0,0,0),X,[(-.023,.030),(.017,.030),(.020,.026),(.022,.026)],20)
    shaft = obj('Hub'+tag,p,(.816 if cart else .64,seat-.035-(.024 if cart else 0),0),pivot)
    p = Part()
    for s in (-1,1):
        path = [(0,0,0),(-.043,-.055,.16*s),(-.008,-.057,.262*s)]
        p.sweep('slate',path,.023,8)
        turn(p,'worn',path[-1],Y,.014,.023)
        bolt(p,(-.008,-.079,.262*s),(0,-1,0),.009,.006)
    roll = obj('Roll'+tag,p,parent=shaft,m=rot(X,90 if cart else 0))
    for j,d in enumerate((-22.5,22.5)):
        shoe(roll,tag+str(j),d)


def bed():
    p = Part()
    p.box('deep_slate',(0,.02,1.751),(1.64,.04,.282),.006)
    p.box('deep_slate',(-.555,.02,2.006),(.20,.04,.284),.004)
    for s in (-1,1):
        with p.frame(move(.643*s,0,1.75)):
            p.box('slate',(0,.057,0),(.32,.034,.276),.004)
            for a in (-1,1):
                for b in (-1,1):
                    p.anchor(.128*a,.074,.107*b)
                p.box('slate',(0,1.343,.066*a),(.132,2.54,.017),.002)
                p.prism('slate',[(.066*a,.074),(.106*a,.074),(.066*a,.36)],'z',-.009,.009,.002)
            p.box('slate',(0,1.343,0),(.021,2.54,.124),.002)
            p.box('deep_slate',(0,2.607,0),(.156,.026,.18),.003)
            p.prism('slate',[(-.071,2.27),(-.071,2.62),(-.394,2.62),(-.394,2.568),(-.125,2.27)],'x',-.015,.015,.004)
            for x in (-.056,.056):
                for z in (-.061,.061):
                    bolt(p,(x,2.62,z),Y)
            p.box('slate',(0,2.663,-1.18),(.019,.078,2.52),.002)
            for y in (2.622,2.703):
                p.box('slate',(0,y,-1.18),(.082,.014,2.52),.002)
            p.box('deep_slate',(0,2.660,-2.436),(.084,.095,.015),.002)
            q = -.643*s-1.75
            p.box('deep_slate',(0,2.663,q),(.088,.09,.085),.003)
            for x in (-.028,.028):
                bolt(p,(x,2.71,q),Y)
    obj('Spine',p)
    for tag,a in zip('AB',(135,315)):
        fork(tag,a,False)


def tower(tag,a):
    p = Part()
    with p.frame(rot(Y,-a)):
        turn(p,'deep_slate',(.91,.277,0),Y,.036,.055,16)
        for angle in range(0,360,90):
            t = radians(angle)
            bolt(p,(.91+.049*cos(t),.313,.049*sin(t)),Y,.004)
        turn(p,'slate',(.91,.313,0),Y,2.115,.044,24,.033)
        turn(p,'deep_slate',(.91,2.355,0),Y,.073,.052,24,.033)
        for y in (.323,2.351):
            p.torus('worn',(.91,y,0),Y,.045,.004)
        p.prism('slate',[(.719,.277),(.874,.277),(.874,.535),(.84,.535),(.719,.35)],'z',-.009,.009,.003)
    obj('Tower'+tag,p)
    fork(tag,a,True)


def wheel_corner(p, x,z,i):
    with p.frame(move(x,0,z)):
        p.box('deep_slate',(0,.17,0),(.16,.02,.16),.002)
        turn(p,'steel',(0,.141,0),Y,.021,.057)
    c = Part()
    turn(c,'worn',(0,.131,0),Y,.011,.055)
    for s in (-1,1):
        c.prism('slate',[(-.045,.132),(.044,.132),(.038,.056),(.019,.044),(-.015,.044)],
                'x',s*.029,s*.04,.003)
        bolt(c,(.04*s,.065,.012),(s,0,0))
    carrier = obj('Caster'+i,c,(x,0,z))
    w = Part()
    w.ring_solid('rubber',(-.026,0,0),X,[(0,.06),(.006,.065),(.046,.065),(.052,.06)],.043,24)
    turn(w,'steel',(-.029,0,0),X,.058,.044,20,.017)
    turn(w,'worn',(-.042,0,0),X,.084,.017)
    obj('Wheel'+i,w,(0,.065,.012),carrier)
    c = Part()
    c.box('yellow',(0,.008,-.033),(.027,.011,.073),.002)
    c.box('rubber',(0,.014,-.059),(.029,.005,.021),.001)
    turn(c,'steel',(-.043,0,0),X,.086,.006)
    obj('Brake'+i,c,(0,.122,-.036),carrier)
    fx = x*.64/.49
    with p.frame(move(fx,0,z)):
        turn(p,'deep_slate',(0,.114,0),Y,.068,.039,16,.016)
        turn(p,'worn',(0,.105,0),Y,.013,.032,16,.016)
        p.torus('steel',(0,.117,0),Y,.031,.003)
    w = Part()
    turn(w,'steel',(0,.018,0),Y,.178,.016)
    turn(w,'rubber',(0,0,0),Y,.009,.05)
    w.lathe('yellow',(0,.008,0),Y,[(0,.05),(.009,.05),(.024,.028),(.03,.028)])
    obj('Foot'+i,w,(fx,.038,z))


def cart():
    p = Part()
    for j,s in enumerate((-1,1)):
        p.box('slate',(0,.2285,.622*s),(1.40,.097,.156),.006)
        p.box('slate',(.636*s,.2285,0),(.128,.097,1.09),.004)
        for n,t in enumerate((-1,1)):
            wheel_corner(p,.49*s,.588*t,str(2*j+n))
            with p.frame(move(.636*s,0,.622*t)):
                for a in (-1,1):
                    bolt(p,(a*.043,.277,-t*.049),Y)
        for q in (-.27,.17):
            with p.frame(move(.5*s,0,q)):
                p.box('deep_slate',(.07*s,.29,0),(.26,.026,.146),.004)
                p.prism('slate',[(s*u,y) for u,y in [(-.047,.303),(.167,.303),(.167,.338),(.04,.409),(-.047,.409)]],
                        'z',-.028,.028,.004)
                for a in (-1,1):
                    bolt(p,(.122*s,.303,.052*a),Y)
                turn(p,'worn',(0,.405,0),Y,.017,.066)
                turn(p,'yellow',(0,.422,0),Y,.013,.058)
                turn(p,'rubber',(0,.435,0),Y,.010,.055,32)
                # A relieved pad. Only the outer land carries weight.
                p.prism('rubber',[(s*.055*cos(radians(a)),.055*sin(radians(a)))
                                 for a in range(-95,96,5)],'y',.444,.450,.0005)
        with p.frame(move(.58*s,0,-.06)):
            p.box('slate',(0,.289,0),(.116,.024,.126),.003)
            turn(p,'deep_slate',(0,.3,0),Y,.116,.039)
            turn(p,'worn',(0,.415,0),Y,.021,.028,16,.013)
            for t in (-1,1):
                bolt(p,(.042,.301,t*.046),Y)
        pin = Part()
        pin.lathe('steel',(0,0,0),Y,[(-.058,.012),(.015,.012),(.020,.009)],20)
        draw = obj('Draw'+str(j),pin,(.58*s,.423,-.06))
        for k in range(4):
            jaw = Part()
            jaw.box('worn',(.0114,.010,0),(.0012,.012,.002),.0002)
            obj('Collet%d%d'%(j,k),jaw,parent=draw,m=rot(Y,11.25+k*90))
    # Supply lines to the tower sockets, carried on the inside of the chassis.
    for s in (-1,1):
        for y in (.211,.236):
            p.sweep('rubber',[(.381,y,-.55),(.381,y,-.54),(.548*s,y,-.54),
                               (.566*s,y,-.522),(.566*s,y,.516 if s<0 else -.49),(.61*s,y,.56 if s<0 else -.55)],.007,8)
        for q in ((-.43,0,.43) if s<0 else (-.51,)):
            p.box('worn',(.566*s,.224,q),(.019,.046,.016),.002)
    obj('Chassis',p)
    panel()


def panel():
    p = Part()
    p.box('deep_slate',(0,.291,-.006),(.185,.028,.068),.003)
    p.box('slate',(0,.408,-.017),(.08,.212,.042),.004)
    p.box('slate',(0,.935,-.019),(.269,.864,.038),.008)
    for x in (-.079,.079):
        bolt(p,(x,.305,-.007),Y)
    for x,y,w,h in ((.082,.78,.031,.199),(-.049,.78,.118,.026)):
        p.box('graphite',(x,y,.002),(w,h,.005),.002)
    turn(p,'deep_slate',(0,.98,0),Z,.032,.039)
    for i in range(4):
        x = (i-1.5)*.039
        p.lens((x,.642,0),Z)
    base = obj('Panel',p,(.3875,0,-.58),m=rot(Y,180))
    for i in range(4):
        obj('Repeat%d'%i,kit.lens_part(((i-1.5)*.039,.642,0),Z),parent=base)
    for i,x in enumerate((-.048,.048)):
        p = Part()
        turn(p,'deep_slate',(0,0,0),Z,.016,.032)
        turn(p,'yellow',(0,0,.016),Z,.011,.024)
        p.prism('graphite',[(-.013,0),(.013,0),(0,.014*(1-2*i))],'z',.026,.028)
        obj('Rise%d'%i,p,(x,.57,0),base)
    p = Part()
    turn(p,'steel',(0,0,0),Z,.021,.015)
    p.box('yellow',(0,.036,.012),(.02,.075,.014),.003)
    turn(p,'graphite',(0,.068,.011),Z,.041,.016)
    obj('Sector',p,(0,.98,.031),base,m=rot(Z,45))
    from mathutils import Matrix
    kit.hand_wheel(base,(0,1.22,0),Matrix.Diagonal((.543,.543,.42,1)))
    kit.t_bar()
    bar = kit.bpy.data.objects['TBar']
    bar.parent = base
    bar.location = kit.xyz((.082,.693,.052))
    bar.scale = (.257,.98,.65)
    kit.grab_handle()
    grab = kit.bpy.data.objects['GrabHandle']
    grab.parent = base
    grab.matrix_basis = kit.C4 @ move(-.093,.78,.003) @ rot(Z,90) @ kit.C4I
    grab.scale = (.32,.9,.6)
    p = Part()
    turn(p,'steel',(0,0,-.052),Z,.045,.009)
    obj('PushRod',p,parent=bar)



def bridge():
    # Preserve the exact four magnets' lands and the bearing underneath.
    import build as chamber
    chamber.hanger()
    for o in list(kit.bpy.context.scene.objects):
        if o.name!='Bridge':
            kit.bpy.data.objects.remove(o,do_unlink=True)
    p = Part()
    turn(p,'steel',(0,.843,0),Y,.028,.086,32)
    turn(p,'deep_slate',(0,.827,0),Y,.02,.12,28)
    for i in range(8):
        with p.frame(rot(Y,45*i)):
            bolt(p,(.102,.847,0),Y,.008,.006)
    obj('Socket',p)


def head():
    p = Part()
    turn(p,'slate',(0,.782,0),Y,.045,.114,28)
    turn(p,'worn',(0,.812,0),Y,.013,.123,28)
    for a in range(0,360,90):
        with p.frame(rot(Y,a)):
            bolt(p,(.081,.782,0),(0,-1,0))
    return p


def turnover():
    p = head()
    p.box('slate',(0,.785,0),(.68,.061,.084),.005)
    p.box('deep_slate',(0,.75,0),(.69,.014,.126),.003)
    for i,s in enumerate((-1,1)):
        with p.frame(rot(Y,180 if s<0 else 0)):
            p.prism('slate',[(-.067,.048),(-.048,.163),(-.048,.62),(-.082,.746),
                             (.082,.746),(.048,.62),(.048,.163),(.067,.048)],'x',.305,.331,.004)
            for side in (-1,1):
                p.box('slate',(.334,.396,.041*side),(.022,.686,.012),.002)
                p.prism('slate',[(.212,.746),(.306,.621),(.306,.746)],'z',side*.025-.006,side*.025+.006,.001)
                bolt(p,(.311,.816,.022*side),Y)
            turn(p,'slate',(.301,0,0),X,.058,.073,24,.034)
            turn(p,'deep_slate',(.357,0,0),X,.026,.065,24,.031)
            turn(p,'steel',(.382,0,0),X,.004,.042,24,.031)
            for j in range(6):
                a = radians(60*j)
                bolt(p,(.383,.052*cos(a),.052*sin(a)),X,.006)
        roll = obj('Trunnion%d'%i,m=rot(Y,180 if s<0 else 0))
        q = Part()
        turn(q,'worn',(0,0,0),X,.119,.031,24,.024)
        obj('Quill%d'%i,q,(.300,0,0),roll)
        q = Part()
        turn(q,'steel',(.017,0,0),X,.128,.023,24)
        # The registered BP-203 relief is a 44-sided cut. Span six facets.
        # The pad stands back from the shell's rims, or the two paints fight there.
        for mat,inner,outer,h in [('rubber',.1455,.153,.021),('yellow',.152,.169,.023)]:
            rings = []
            for j in range(-3,4):
                a = j*radians(360/44)
                rings.append([(r*cos(a)-.1455,y,r*sin(a)) for r,y in
                              ((inner,-h),(outer,-h),(outer,h),(inner,h))])
            q.loft(rings,mat)
        q.box('yellow',(.014,0,0),(.014,.048,.060),.004)
        for z in (-.048,.048):
            bolt(q,(.014,0,z),X,.005)
        obj('Grip%d'%i,q,(.275,0,0),roll)
    obj('AxleHead',p)


def expander():
    p = head()
    turn(p,'slate',(0,.112,0),Y,.683,.053,24)
    for y in (.718,.121):
        turn(p,'deep_slate',(0,y,0),Y,.034,.07,24)
        p.torus('steel',(0,y,0),Y,.066,.005)
    turn(p,'deep_slate',(0,.052,0),Y,.074,.094,24)
    # Six pairs of flats around the 60-sided bore. Both plates have
    # the same bore but BP-212 has just six millimetres of depth.
    for i in range(6):
        angle = 3+60*i
        with p.frame(rot(Y,-angle)):
            p.box('slate',(.145,.085,0),(.16,.05,.058),.004)
            turn(p,'worn',(.223,.085,0),X,.01,.024,16,.015)
            bolt(p,(.181,.11,0),Y)
        socket = obj('Radial%d'%i,m=rot(Y,-angle))
        q = Part()
        turn(q,'steel',(.191,.085,0),X,.054,.014,16)
        q.prism('yellow',[(.231,.001),(.246,.001),(.246,.103),(.236,.103),
                          (.236,.065),(.231,.032)],'z',-.018,.018,.001)
        for j in (-1,0,1):
            with q.frame(rot(Y,6*j)):
                r = .270*cos(radians(3))
                q.box('rubber',(r-.003,0,0),(.006,.004,.026))
                q.box('yellow',(r-.015,.012,0),(.018,.028,.026),.001)
        q.box('yellow',(.24,.017,0),(.019,.016,.072),.002)
        obj('Chuck%d'%i,q,(-.012,0,0),socket)
    obj('PlateHead',p)


def transfer():
    import build as chamber
    chamber.fingers()
    p = head()
    for i,a in enumerate(chamber.FINGERS):
        with p.frame(rot(Y,-a)):
            p.box('slate',(.293,.783,0),(.563,.049,.052),.004)
            p.box('deep_slate',(.306,.754,0),(.544,.012,.085),.002)
            for s in (-1,1):
                p.prism('slate',[(.451,.748),(.543,.621),(.557,.621),(.557,.748)],'z',
                        s*.038-.005,s*.038+.005,.001)
                p.box('slate',(.545,.413,.041*s),(.036,.68,.012),.002)
                bolt(p,(.546,.808,s*.017),Y,.006)
            for y in (.5,.64):
                p.box('slate',(.545,y,0),(.028,.019,.079),.002)
            for y in (.08,.18):
                turn(p,'steel',(.545,y,-.05),Z,.1,.009)
                for s in (-1,1):
                    turn(p,'slate',(.545,y,.032*s),(0,0,s),.017,.019,16,.009)
                turn(p,'graphite',(.545,y,.048),Z,.025,.016)
                bolt(p,(.545,y,.073),Z,.007)
        for name,y,angle in [('Upper',.08,-110),('Lower',.18,120)]:
            place = rot(Y,-a)@move(.545,y,0)@rot(X,180)
            base = obj('Pivot'+name+str(i),m=place)
            finger = kit.bpy.data.objects[name].copy()
            kit.bpy.context.scene.collection.objects.link(finger)
            finger.name = name+str(i)
            finger.parent = base
            finger.matrix_basis = kit.C4 @ rot(Z,angle) @ kit.C4I
    for name in ('Upper','Lower'):
        kit.bpy.data.objects.remove(kit.bpy.data.objects[name],do_unlink=True)
    obj('TransferHead',p)


def pit():
    # The bed spans both openings. Its deck follows the six ram ends.
    well,deck = Part(),Part()
    outline = [(-.86,-.74),(.86,-.74),(.86,2.65),(-3.18,2.65),(-3.18,1.95),(-.86,1.95)]
    for x,z in [(-.62,-.5),(.62,-.5),(-.62,1.72),(.62,1.72),(-2.8,2.34),(-1.42,2.34)]:
        turn(well,'deep_slate',(x,-6.07,z),Y,2.89,.126,24,.1)
        turn(well,'slate',(x,-6.09,z),Y,.021,.126,24)
    # Lined sump under the ram bores.
    well.prism('deep_slate',outline,'y',-6.14,-6.09)
    for a,b in zip(outline,outline[1:]+outline[:1]):
        x,z = a
        u,w = b
        if x==u:
            sign = 1 if w>z else -1
            well.box('slate',(x+.015*sign,-3.045,(z+w)/2),(.03,6.09,abs(z-w)))
        else:
            sign = 1 if x>u else -1
            well.box('slate',((x+u)/2,-3.07,z+.015*sign),(abs(x-u),6.04,.03))
    for i,(x0,x1,z0,z1) in enumerate([(-.86,.86,-.74,1.95),(-3.18,.86,1.95,2.65)]):
        lid = Part()
        for p,h in ((lid,.044),(deck,.081)):
            p.span('deck',(x0+.006,-h,z0+.006),(x1-.006,0,z1-.006),.003)
            for x in (x0+.037,x1-.037):
                for z in (z0+.042,z1-.042):
                    turn(p,'worn',(x,-.003,z),Y,.004,.013,8)
        obj('Cover%d'%i,lid)
    deck.box('deep_slate',(0,-.106,1.95),(1.55,.05,.52),.003)
    for x,z in [(-.62,-.5),(.62,-.5),(-.62,1.72),(.62,1.72),(-2.8,2.34),(-1.42,2.34)]:
        with well.frame(move(x,0,z)):
            turn(well,'deep_slate',(0,-3.19,0),Y,.16,.168,24,.10)
            turn(well,'yellow',(0,-3.03,0),Y,.035,.137,24,.101)
            for a in range(0,360,60):
                with well.frame(rot(Y,a)):
                    bolt(well,(.15,-3.03,0),Y,.009)
        with deck.frame(move(x,0,z)):
            turn(deck,'steel',(0,-3.181,0),Y,3.03,.098,24)
            turn(deck,'slate',(0,-.154,0),Y,.074,.157,24)
    obj('Well',well)
    obj('Platen',deck,(0,-2.82,0))


if __name__ == '__main__':
    export('bed_pit',pit)
    if 'pit' not in sys.argv and 'heads' not in sys.argv:
        export('axle_block',block)
        export('service_bed',bed)
        export('engine_cart',cart)
        export('tower_a',lambda:tower('A',135))
        export('tower_b',lambda:tower('B',315))
    if 'pit' not in sys.argv:
        export('lift_bridge',bridge)
        export('axle_head',turnover)
        export('plate_head',expander)
        export('transfer_head',transfer)
