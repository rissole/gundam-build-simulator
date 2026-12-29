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
        for x in (.61,.709):
            bolt(p,(x,-.025,.027*s),(0,0,s),.004,.003)
    p.box('slate',(.692,.001,0),(.065,.043,.048),.003)
    turn(p,'graphite',(.699,.022,0),Y,.005,.010)
    obj('Sleeve'+tag,p,parent=mount)
    obj('Contact'+tag,kit.lens_part((.699,.027,0),Y,.007),parent=mount)
    p = Part()
    turn(p,'steel',(0,0,0),Z,.046,.005)
    turn(p,'yellow',(0,0,.045),Z,.008,.009)
    obj('Latch'+tag,p,(.675,.006,-.011),mount)
    p = Part()
    p.box('steel',(.062,0,0),(.124,.013,.041),.001)
    mid = obj('Slide'+tag,p,(.597,-.024,0),mount)
    p = Part()
    p.box('worn',(.124,0,0),(.124,.012,.035),.001)
    p.box('yellow',(.081,.018,0),(.039,.027,.036),.002)
    nose = obj('Ram'+tag,p,(-.058,.013,0),mid)
    p = Part()
    p.box('yellow',(.002,.010,0),(.060,.030,.048),.002)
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
        turn(p,'steel',(.91,2.32,0),Y,.18,.032)
        turn(p,'yellow',(.91,2.45,0),Y,.058,.044)
    y = seat-.035-(.024 if cart else 0)
    turn(p,'deep_slate',(.855,y,0),X,.091,.042,24,.022)
    turn(p,'worn',(.847,y,0),X,.009,.037,24,.022)
    turn(p,'steel',(.946,y,0),X,.006,.029,16)
    for i in range(6):
        a = radians(60*i)
        bolt(p,(.952,y+.022*cos(a),.022*sin(a)),X,.004,.003)
    pivot = obj('Jack'+tag,p,parent=base)
    p = Part()
    if cart:
        turn(p,'worn',(0,0,0),X,.117,.021,16,.0185)
        obj('Stage'+tag,p,(.828,seat-.059,0),pivot)
        p = Part()
    turn(p,'steel',(0,0,0),X,.125 if cart else .23,.018)

    p.lathe('yellow',(0,0,0),X,[(-.023,.030),(.017,.030),(.022,.026),(.035,.026)],20)
    shaft = obj('Hub'+tag,p,(.816 if cart else .64,seat-.035-(.024 if cart else 0),0),pivot)
    p = Part()
    for s in (-1,1):
        path = [(0,0,0),(-.037,0,.177*s),(.006,0,.268*s)]
        p.sweep('slate',path,.023,8)
        turn(p,'worn',path[-1],Y,.019,.023)
        bolt(p,(.006,.019,.268*s),Y,.009,.006)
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
            p.box('deep_slate',(0,2.661,-2.436),(.084,.097,.015),.002)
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
    c.box('yellow',(0,.008,-.033),(.027,.011,.081),.002)
    c.box('rubber',(0,.014,-.063),(.029,.005,.021),.001)
    turn(c,'steel',(-.043,0,0),X,.086,.006)
    obj('Brake'+i,c,(0,.113,-.033),carrier)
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
            obj('Collet%d%d'%(j,k),jaw,parent=draw,m=rot(Y,k*90))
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


if __name__ == '__main__':
    export('axle_block',block)
    export('service_bed',bed)
    export('engine_cart',cart)
    export('tower_a',lambda:tower('A',135))
    export('tower_b',lambda:tower('B',315))
