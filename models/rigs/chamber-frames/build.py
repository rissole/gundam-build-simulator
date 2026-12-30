"""Export the two crane frames and landing hardware. Run with blender -b --python build.py."""
import importlib.util
import json
import sys
from math import cos, floor, radians, sin
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("rig_kit", HERE.parents[1]/"rig-kit"/"build.py")
kit = importlib.util.module_from_spec(spec); spec.loader.exec_module(kit)
Part, obj, V, rot, move = kit.Part, kit.obj, kit.V, kit.rot, kit.move
kit.PALETTE["slate"] = ("5d6a78",) + kit.PALETTE["slate"][1:]
kit.PALETTE.update(worn=("6f777d", .8, .45, 0), marking=("9c701d", .05, .5, 0), stripe=("222526", .05, .5, 0))

X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
FINGERS, HOOKS = (56.25, 146.25, 236.25, 326.25), (85, 175, 265, 355)

def turn(p, paint, base, axis, length, r, n=16, bore=0):
    if bore:
        p.ring_solid(paint, base, axis, [(0, r), (length, r)], bore, n)
    else:
        p.lathe(paint, base, axis, [(0, r), (length, r)], n)


def band(p, paint, y, stations, closed=False):
    """A curved bar of rectangular section: stations are ((x, z) inner, (x, z) outer)."""
    p.loft([[(a[0], y[0], a[1]), (b[0], y[0], b[1]), (b[0], y[1], b[1]), (a[0], y[1], a[1])] for a, b in stations], paint, closed=closed)


def chamber_at(b, r, t=0):
    c, s = cos(radians(b)), sin(radians(b))
    return (r*c-t*s, -r*s-t*c)


def ring_at(b, r):
    return (r*sin(radians(b)), .040+r*cos(radians(b)))


def sector(p, paint, x, stations):
    """A flat curved plate about the X axis: stations are (degrees from +Z towards +Y, inner r, outer r)."""
    def at(at_x, r, a):
        return (at_x, r*sin(radians(a)), r*cos(radians(a)))
    p.loft([[at(x[0], i, a), at(x[0], o, a), at(x[1], o, a), at(x[1], i, a)] for a, i, o in stations], paint)


def steps(a, b, most):
    n = int((b-a)/most)+1
    return [a+(b-a)*i/n for i in range(n+1)]


def bolt(p, base, axis, size=.009, h=.006):
    turn(p, "worn", V(*base)-V(*axis)*.001, axis, .003, size*1.32, 8)
    p.hexa("steel", V(*base)+V(*axis)*.002, axis, size, h)


def circle(z, y, radius, n):
    return [(z+radius*cos(radians(i*360/n)), y+radius*sin(radians(i*360/n))) for i in range(n)]


def pierced(p, outline, holes, start, end):
    """Cut plate stock normal to X. Keep the slot walls and both skins on one manifold."""
    from mathutils.geometry import tessellate_polygon
    if "slate" not in p.slots:
        p.slots.append("slate")
    loops = [[V(z, y, 0) for z, y in path] for path in [outline]+holes]
    tris = tessellate_polygon(loops)
    points = sum(loops, [])
    def face(vs):
        p.bm.faces.new(vs).material_index = p.slots.index("slate")
    layers = []
    for x in (start, end):
        layer = [p.bm.verts.new(kit.xyz(p.stack[-1] @ V(x, v.y, v.x))) for v in points]
        for tri in tris:
            face([layer[i if isinstance(i, int) else points.index(i)] for i in tri])
        layers.append(layer)
    a, b = layers
    k = 0
    for path in loops:
        for i in range(len(path)):
            j = k+(i+1)%len(path)
            face([a[k+i], a[j], b[j], b[k+i]])
        k += len(path)


def hanger():
    p = Part()
    turn(p, "deep_slate", (0, .865, 0), Y, .009, .130, 32, .088)
    edge = [(.300, -.130), (.270, -.160), (.164, -.160), (.094, -.127),
            (-.094, -.127), (-.164, -.160), (-.270, -.160), (-.300, -.130)]
    p.prism("slate", edge+[(-x, -z) for x,z in edge], "y", .871, .891, .003)
    for side in (0, 180):
        with p.frame(rot(Y, side)):
            for z in (-.09, .09):
                turn(p, "steel", (.22, .890, z), Y, .010, .066, 32)
            p.prism("slate", [(-.177,.141),(-.095,.111),(.095,.111),(.177,.141),
                              (.159,.151),(.091,.122),(-.091,.122),(-.159,.151)], "y", .89, .898)
    for a in range(0, 360, 45):
        with p.frame(rot(Y, a)):
            p.bolt((.097, .891, 0), Y, .008, .005)
    obj("Bridge", p)

    p = Part()
    p.span("slate", (-.611,.792,-.034), (.611,.857,.034), .004)
    for y in (.785,.854):
        p.span("deep_slate", (-.626,y,-.09),(.626,y+.010,.09),.002)
    turn(p, "steel", (0,.862,0), Y,.008,.086,32)
    for angle in (0,180):
        with p.frame(rot(Y,angle)):
            # Slotted plate, flared at the bearing and the shoulder.
            edge = [(-.059,.046),(-.046,.145),(-.044,.666),(-.079,.77),(-.079,.8)]
            slot = [(-.021,.208),(-.021,.652),(-.011,.673),(.011,.673),(.021,.652),
                    (.021,.208),(.011,.187),(-.011,.187)]
            plate = edge+[(-z,y) for z,y in reversed(edge)]
            pierced(p, plate, [slot,circle(0,.105,.018,16)],.590,.615)
            for s in (-1,1):
                flange = [(.050,.051),(.037,.16),(.035,.67),(.065,.769),(.065,.799),
                          (.081,.799),(.081,.768),(.048,.666),(.05,.16),(.063,.051)]
                p.prism("slate", [(z*s,y) for z,y in flange],"x",.608,.636,.003)
                p.prism("slate", [(.593,.675),(.639,.774),(.639,.808),(.593,.827)],"z",
                        s*.04-.006,s*.04+.006,.002)
                for y in (.155,.706,.784):
                    bolt(p,(.615,y,s*.026),X,.007)
            p.ring_solid("slate",(.590,0,0),X,[(0,.075),(.026,.075),(.031,.070)],.034,32)
            turn(p,"bronze",(.591,0,0),X,.023,.035,24,.026)
            p.lathe("deep_slate",(.613,0,0),X,[(0,.052),(.010,.052),(.016,.046),(.022,.046),(.027,.041)],32)
            for a in range(0,360,60):
                with p.frame(rot(X,a)):
                    bolt(p,(.621,0,.060),X,.007)
            p.ring_solid("deep_slate",(.591,.105,0),X,[(0,.021),(.029,.021),(.033,.018),(.049,.018)],.012,20)
    obj("Yoke",p)

    p = Part()
    p.lathe("steel",(.56,.105,0),X,[(0,.009),(.040,.009),(.040,.0115),(.051,.0115)],16)
    turn(p,"marking",(.610,.105,0),X,.016,.0114,16)
    turn(p,"stripe",(.625,.105,0),X,.015,.0115,16)
    turn(p,"steel",(.639,.105,0),X,.007,.011,16)
    head = [(-.020,.003),(-.009,.003),(-.009,-.020),(.009,-.020),(.009,.003),
            (.020,.003),(.020,.017),(.017,.020),(-.017,.020),(-.020,.017)]
    p.prism("yellow",[(z,.105+y) for z,y in head],"x",.645,.660)
    obj("Index",p)


def discs(p, rim):
    for s in (1,-1):
        holes = [(0,.105), (0,-.105) if rim else (-.105*sin(radians(8.85)),-.105*cos(radians(8.85)))]
        pierced(p,circle(0,0,.130,32),[circle(z,y,.015,12) for z,y in holes],s*.560,s*.585)
        for z,y in holes:
            turn(p,"bronze",(s*.559,y,z),(s,0,0),.027,.016,16,.0095)
        turn(p,"steel",(s*.584,0,0),(s,0,0),.028,.025,16)
        face = (s*.584,s*.588)
        tail, head = (-75,15) if rim else (-60,30)
        sector(p,"marking",face,[(q,.102,.116) for q in steps(tail,head,10)])
        sector(p,"marking",face,[(14,.094,.124),(30,.108,.110)] if rim
               else [(-75,.108,.110),(-59,.094,.124)])


def rim_collar():
    p = Part()
    flat = cos(radians(3.75))
    # One deep box section between grips, with two narrower shoulders and
    # a continuous web running between the upper and lower notches.
    def end(b, t):
        return chamber_at(b,.52515*flat,t), chamber_at(b,.556*flat,t)
    for b in FINGERS:
        corners = [(chamber_at(b+3.75+i*7.5,.52515), chamber_at(b+3.75+i*7.5,.556)) for i in range(12)]
        band(p,"slate",(-.425,-.355),[end(b,.031)]+corners+[end(b+90,-.031)])
        band(p,"slate",(-.400,-.380),[end(b,-.032),end(b,.032)])
        for s in (-1,1):
            band(p,"slate",(-.399,-.355),[end(b,s*.023),end(b,s*.032)])
    discs(p,True)
    for a in (0,180):
        with p.frame(rot(Y,a)):
            edge = [(.16,-.407),(.16,-.365),(.107,-.117),(.076,-.061),(-.076,-.061),
                    (-.107,-.117),(-.16,-.365),(-.16,-.407)]
            slot = [(.029,-.308),(.029,-.161),(.044,-.142),(.066,-.142),(.082,-.160),
                    (.112,-.305),(.100,-.323),(.044,-.323)]
            pierced(p,edge,[slot,[(-z,y) for z,y in slot]],.530,.559)
            for s in (-1,1):
                p.prism("slate",[(s*z,y) for z,y in [(.027,-.379),(.027,-.067),(.052,-.067),
                         (.052,-.12),(.039,-.171),(.039,-.379)]],"x",.558,.581,.002)
                p.rod("worn",(.559,-.359,s*.038),(.559,-.359,s*.14),.003,6)
            # The cheek backs the disc on both sides of the lower lock bore.
            for s in (-1,1):
                p.span("slate",(.555,-.110,s*.063-.012),(.568,-.077,s*.063+.012))
    for y in (-.421,-.400,-.379):
        p.prism("marking",[(x,y+d) for x,d in [(-.034,0),(0,.011),(.034,0),(.034,.009),
                (0,.020),(-.034,.009)]],"z",.553,.557)
    for b in FINGERS:
        with p.frame(rot(Y,b)):
            for y,t,sign in ((-.340,.024,1),(-.440,.032,-1)):
                edge = t+.012
                turn(p,"steel",(.545,y,-edge-.003),Z,2*edge+.004,.009,16)
                p.hexa("worn",(.545,y,-edge-.002),(0,0,-1),.012,.005)
                # Straight heel and semicircular nose forged in one ear.
                lug = [(-.015,-.020),(.010,-.020),(.015,-.012)]+[
                    (.015*cos(radians(a)),.015*sin(radians(a))) for a in range(0,181,30)]
                for s in (-1,1):
                    p.prism("yellow",[(.545+x,y+sign*d) for x,d in lug],"z",s*t,s*edge)
                    p.span("stripe",(.558,y-.004,s*(t+.006)-.0058),(.561,y+.004,s*(t+.006)+.0058))
                turn(p,"graphite",(.545,y,edge-.001),Z,.041,.015,12)
                p.sweep("worn",[(.545,y,edge+.032),(.544,y-sign*.026,edge+.036),
                                (.535,y-sign*.036,edge+.081)],.004,6)
    for b in (11.25,101.25,191.25,281.25):
        with p.frame(rot(Y,b)):
            p.span("deep_slate",(.531,-.451,-.027),(.554,-.424,.027),.003)
            p.span("rubber",(.530,-.460,-.028),(.555,-.45,.028))
    obj("Collar",p)


def fingers():
    for upper in (True,False):
        p = Part()
        w = .022 if upper else .030
        p.ring_solid("yellow",(0,0,-w),Z,[(0,.014),(.002,.016),(2*w-.002,.016),(2*w,.014)],.0095,32)
        p.span("stripe",(.013,-.004,-w+.001),(.0163,.004,w-.001))
        if upper:
            shape = [(-.068,-.032),(-.038,-.032),(-.011,-.010),(-.011,0),(-.041,-.006),(-.068,-.019)]
            p.prism("yellow",shape,"z",-.021,.021,.002)
            p.prism("yellow",[(-.065,-.022),(-.060,-.010),(-.034,-.001),(-.012,0),(-.012,-.007),
                               (-.044,-.017)],"z",-.006,.006,.0015)
            p.span("worn",(-.069,-.035,-.017),(-.039,-.030,.017))
        else:
            shape = [(-.099,.012),(-.075,.005),(-.012,.003),(-.010,.011),(-.038,.032),(-.099,.032)]
            p.prism("yellow",shape,"z",-.029,.029,.0025)
            for s in (-1,1):
                mid = s*.023
                p.prism("yellow",[(-.114,.009),(-.062,.003),(-.02,.004),(-.041,.021),
                                  (-.108,.023)],"z",mid-.006,mid+.006,.002)
                p.span("worn",(-.101,.027,mid-.007),(-.045,.035,mid+.007))
                p.prism("worn",[(-.120,.011),(-.113,.005),(-.100,.005),(-.100,.056),(-.117,.056),
                                (-.120,.052)],"z",mid-.007,mid+.007)
        obj("Upper" if upper else "Lower",p)


def ring_collar():
    p = Part()
    flat = cos(radians(3.75))
    relief = json.loads((HERE/"spec.json").read_text())["models"]["frame_ring"]["Collar"]["sleeve_relief"]

    def station(b, inner=None):
        mid = (floor(b/7.5)+.5)*7.5
        k = flat/cos(radians(b-mid))
        return ring_at(b,inner or .5552*k), ring_at(b,.580*k)

    marks = [(7.5*i,None) for i in range(21,64) if all(abs((7.5*i-h+180)%360-180)>2.2 for h in HOOKS)]
    for h in HOOKS:
        h += 360 if h < 151 else 0
        r = (.554+relief)/cos(radians(1.7))
        marks.extend([(h-2,None),(h-1.7,r),(h+1.7,r),(h+2,None)])
    rows = [station(151)]+[station(b,r) for b,r in sorted(marks)]+[station(479)]
    band(p,"slate",(-.050,.020),rows)
    band(p,"slate",(.085,.150),[(ring_at(b,.556),ring_at(b,.600)) for b in steps(113,157,5.5)])
    for a in (113,151):
        band(p,"slate",(-.040,.086),[(ring_at(b,.556),ring_at(b,.600)) for b in (a,a+3,a+6)])
        with p.frame(move(0,0,.04) @ rot(Y,a-87)):
            s = -1 if a==151 else 1
            p.prism("slate",[(s*z,y) for z,y in [(.02,.012),(.09,.012),(.09,.024),(.03,.134),(.02,.134)]],
                    "x",.560,.574,.003)
    discs(p,False)
    for a in (0,180):
        with p.frame(rot(Y,a)):
            for s in (-1,1):
                for t in (-1,1):
                    p.prism("slate",[(.556,t*.011),(.584,t*.011),(.584,t*.057),(.571,t*.077),
                                      (.556,t*.077)],"z",s*.068-.006,s*.068+.006,.002)
    for h in HOOKS:
        with p.frame(move(0,0,.04) @ rot(Y,h-90)):
            turn(p,"bronze",(.542,-.05,0),Y,.070,.0135,32,.0125)
            # Outer half of the gland sits in the relieved wall.
            p.prism("deep_slate",[(.5566,-.018),(.564,-.010),(.566,0),(.564,.010),(.5566,.018)],
                    "y",-.049,.024,.001)
            p.sweep("graphite",[(.561,.022,0),(.561,.029,.012),(.561,.029,.066),(.560,.017,.078)],.0035,8)
            p.hexa("steel",(.56,.024,-.010),Y,.005,.004)
    for b in (20,108,200,290):
        with p.frame(move(0,0,.040) @ rot(Y,b-90)):
            edge = [(-.042,-.049),(-.042,-.065),(-.018,-.109),(-.018,-.201),(-.026,-.207)]
            p.prism("slate",edge+[(-z,y) for z,y in reversed(edge)],"x",.557,.578,.003)
            p.span("deep_slate",(.556,-.209,-.030),(.579,-.199,.030),.002)
            p.span("rubber",(.556,-.215,-.03),(.579,-.208,.03))
            for z in (-.021,.021):
                bolt(p,(.578,-.064,z),X,.006,.004)
    obj("Collar",p)


def hook_and_tooth():
    p = Part()
    turn(p,"yellow",(0,-.036,0),Y,.056,.012,24)
    turn(p,"steel",(0,.019,0),Y,.092,.01195,24)
    turn(p,"stripe",(0,.110,0),Y,.060,.012,24)
    p.lathe("steel",(0,.169,0),Y,[(0,.01195),(.165,.01195),(.166,.010),(.169,.010),(.170,.0115),
                                 (.172,.0115)],24)
    p.hexa("steel",(0,.341,0),Y,.0115,.009)
    foot = [(-.104,-.025),(-.093,-.036),(-.005,-.036),(.002,-.027),(.002,-.004),(-.086,-.004)]
    p.prism("yellow",foot,"z",-.012,.012,.0025)
    p.prism("yellow",[(-.104,-.024),(-.096,-.034),(-.077,-.034),(-.077,-.009),(-.083,0),
                      (-.083,.109),(-.104,.109)],"z",-.012,.012,.0015)
    p.span("steel",(-.070,-.009,-.011),(-.050,0,.011))
    for s in (1,-1):
        p.prism("yellow",[(-.104,.105),(-.083,.105),(-.083,.141),(-.087,.145),(-.101,.145),
                          (-.104,.142)],"z",s*.0102,s*.012)
    obj("Hook",p)
    p = Part()
    p.prism("steel",[(-.090,.113),(-.087,.110),(-.063,.110),(-.063,.150),
                     (-.087,.150),(-.090,.147)],"z",-.010,.010)
    obj("Tooth",p)


def pad():
    p = Part()
    p.span("deep_slate",(-.040,0,-.032),(.022,.012,.032),.002)
    for x in (-.03,.012):
        for z in (-.022,.022):
            bolt(p,(x,.012,z),Y,.005,.006)
    p.lathe("yellow",(0,0,0),Y,[(.011,.016),(.021,.016),(.039,.011),(.100,.011),(.121,.016),
                                (.125,.016)],10,False)
    p.lathe("steel",(0,0,0),Y,[(.124,.014),(.127,.016),(.134,.016)],12)
    p.lathe("rubber",(0,0,0),Y,[(.133,.013),(.139,.013),(.140,.011)],12)
    obj("Pad",p)


def marks():
    for name,bearing,bars in (("Mark_1",-11.25,[(-.018,.018)]),("Mark_2",191.25,[(-.0185,-.005),(.005,.0185)])):
        p = Part()
        with p.frame(rot(Y,bearing)):
            for a,b in bars:
                def strip(t,chip):
                    return [(x,y,t) for x,y in [(.47763,.001+chip),(.47793,.001+chip),(.47793,.0153),
                            (.4631+chip,.0153),(.4631+chip,.015),(.47763,.015)]]
                p.loft([strip(a,0),strip(a+.003,.00045),strip(b,0)],"marking")
        obj(name,p)


if __name__ == "__main__":
    kit.OUT = HERE/"output"
    for file,parts in (("frame_hanger",[hanger]),("frame_rim",[rim_collar,fingers]),
                       ("frame_ring",[ring_collar,hook_and_tooth]),("guide_pad",[pad]),("flare_marks",[marks])):
        kit.reset()
        for part in parts:
            part()
        kit.bpy.context.view_layer.update()
        kit.export(file)
        print(file,kit.triangles())
