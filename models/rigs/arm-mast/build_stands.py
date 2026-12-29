"""Shop fittings for the arm mast. Dimensions in metres, right/forward/up."""
import sys
from mathutils import Matrix
from importlib.util import module_from_spec, spec_from_file_location
from math import sin, cos, radians, tau
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
s = spec_from_file_location("rig_kit", HERE.parents[1]/"rig-kit/build.py")
kit = module_from_spec(s)
s.loader.exec_module(kit)
kit.OUT = HERE/"output"
MAST = kit.rot((1, 0, 0), -90)
FRONT = kit.rot((0, 1, 0), 180)
X, F, UP = (1, 0, 0), (0, 1, 0), (0, 0, 1)
S, D, B = "slate", "deep_slate", "steel"


def at(x, f, h):
    return x, h, -f


def anchor(p, x, f, h):
    p.rod(B, (x,f,h-.001), (x,f,h+.004), .019, 8)
    p.bolt((x,f,h+.004), UP, .015, .014)
    p.rod("graphite", (x,f,h+.017), (x,f,h+.024), .008, 8)


def gusset(p, outline, axis, center, width=.014, bevel=0):
    p.prism(S, outline, axis, center-width/2, center+width/2, bevel)


def plate(p, lo, hi, axis, holes, r=.013, mat=D):
    p.span(mat, lo, hi, .002)
    i = next(j for j, a in enumerate(axis) if a)
    for uv in holes:
        point = list(uv)
        point.insert(i, hi[i] if axis[i] > 0 else lo[i])
        p.bolt(point, axis, r, .009)


def hoist():
    p = kit.Part()
    with p.frame(MAST):
        plate(p, (.70,-1.78,1.90), (.725,-1.42,2.68), X,
              [(f,h) for f in (-1.76,-1.45) for h in (1.932,2.106,2.29,2.485,2.648)], .016, S)
        # Paired channels and transverse diaphragms
        for f in (-1.718,-1.582):
            p.span(S,(.724,f-.007,2.426),(1.065,f+.007,2.594),.002)
        for h in (2.42,2.584):
            p.span(S,(.724,-1.742,h),(1.066,-1.558,h+.016),.002)
        for x in (.776,.847,1.016,1.058):
            p.box(S,(x,-1.65,2.51),(.014,.178,.152),.002)
        p.span(D,(.874,-1.579,2.43),(.986,-1.555,2.59),.002)
        for f in (-1.71,-1.59):
            gusset(p,[(.724,2.28),(.724,2.424),(.865,2.424),(.865,2.405)],'y',f,.016,.002)

        # Flat cuts at the wall shoe and underside of the reducer
        plate(p,(.724,-1.744,1.90),(.748,-1.556,2.112),X,
              [(f,h) for f in (-1.721,-1.579) for h in (1.924,2.086)])
        plate(p,(1.145,-1.745,2.36),(1.356,-1.555,2.382),(0,0,-1),
              [(x,f) for x in (1.166,1.335) for f in (-1.719,-1.581)])
        p.prism(S,[(.746,1.906),(.746,2.034),(1.16,2.362),(1.322,2.362)],
                'y',-1.70,-1.60,.004)
        gusset(p,[(.746,2.01),(.746,2.112),(.872,2.112)],'y',-1.65,.018,.002)
        gusset(p,[(1.168,2.362),(1.215,2.262),(1.341,2.362)],'y',-1.65,.018,.002)

        # Shaft and twin flange lips
        p.rod(B,(1.06,-1.65,2.516),(1.157,-1.65,2.516),.052,24)
        for x in (1.1,1.122):
            p.lathe(D,(x,-1.65,2.516),X,[(0,.091),(.003,.094),(.02,.094),(.023,.091)],24)
        for i in range(8):
            a = tau*i/8
            p.bolt((1.10,-1.65+.075*cos(a),2.516+.075*sin(a)),(-1,0,0),.011,.009)

        p.span(D,(1.14,-1.763,2.378),(1.423,-1.563,2.676),.011)
        plate(p,(1.42,-1.76,2.386),(1.442,-1.566,2.668),X,
              [(f,h) for f in (-1.738,-1.588) for h in (2.41,2.644)],.012,S)
        p.span(B,(1.441,-1.735,2.44),(1.446,-1.575,2.60),.001)      # the chain wheel's seat
        for x in (1.18,1.237,1.294,1.351,1.408):
            p.span(D,(x,-1.77,2.405),(x+.012,-1.756,2.666),.002)
            p.span(D,(x,-1.755,2.67),(x+.012,-1.586,2.689),.003)
        p.lathe(B,(1.30,-1.566,2.52),F,[(0,.11),(.023,.11),(.026,.107)],24)
        for x in (1.182,1.401):
            for h in (2.408,2.647):
                p.bolt((x,-1.563,h),F,.013,.01)
        p.hexa("bronze",(1.35,-1.564,2.40),F,.016,.012)
    top = kit.obj("Hoist",p)
    kit.obj("Mount_Wheel",at=at(1.30,-1.54,2.52),m=FRONT,parent=top)
    kit.obj("Mount_Lamp",at=at(.93,-1.555,2.51),m=FRONT,parent=top)


def buttons():
    p = kit.Part()
    with p.frame(MAST):
        p.span(D,(1.13,-1.04,.02),(1.37,-.80,.045),.003)
        for x in (1.15,1.35):
            for f in (-1.02,-.82):
                anchor(p,x,f,.045)
        # The mitre runs across both the tray and its inset cover.
        for outline in (
            [(.992,-.88),(1.09,-.97),(1.195,-.97),(1.195,-.88)],
            [(.992,-.88),(.992,-1.31),(1.09,-1.31),(1.09,-.97)]):
            p.prism(S,outline,'z',.044,.102,.003)
            p.prism(D,outline,'z',.102,.11,.002)
        p.span(S,(1.014,-.959,.048),(1.074,-.897,.099),.002)
        for j in range(5):
            for x in (1.007,1.075):
                p.hexa(B,(x,-1.29+.08*j,.109),UP,.006,.004)
        for x in (1.001,1.081,1.161):
            p.hexa(B,(x,-.895,.109),UP,.006,.004)
        for x in (1.081,1.161):
            p.hexa(B,(x,-.955,.109),UP,.006,.004)
        p.span(S,(.98,-1.45,.02),(.995,-1.30,.08),.002)
        for f in (-1.42,-1.345):
            p.bolt((.995,f,.06),X,.012,.009)
    with p.frame(MAST @ Matrix.Translation((1.25,-.92,0)) @ kit.rot(UP,-132)):
        p.span(S,(-.05,-.05,.044),(.05,.05,.735),.003)
        for d in (-1,1):
            gusset(p,[(d*t,h) for t,h in ((.049,.044),(.117,.044),(.049,.159))],'y',0)
            gusset(p,[(h,d*t) for t,h in ((.049,.044),(.121,.044),(.049,.159))],'x',-.026)
        a = radians(25)
        def slope(t, drop):
            return (.885-t*sin(a)-drop*cos(a), t*cos(a)-drop*sin(a))
        p.prism(D,[(.726,-.088),(.726,.089),slope(.191,.018),slope(-.19,.018)],
                'x',-.096,.096,.009)
        p.prism(S,[slope(-.23,0),slope(.23,0),slope(.23,.02),(.960,-.208)],
                'x',-.12,.12,.002)
        p.rod("rubber",(.025,-.068,.044),(.025,-.068,.732),.011,12)
        for h in (.22,.39,.56):
            p.box(B,(.025,-.064,h),(.034,.032,.015),.002)
        p.hexa(B,(.025,-.068,.727),(0,0,-1),.018,.026)
    top = kit.obj("Buttons_Post",p)
    kit.obj("Mount_Buttons",at=at(1.25,-.92,.885),m=kit.rot((0,1,0),-132) @ kit.rot(X,-25) @ FRONT,parent=top)


def bar():
    p = kit.Part()
    with p.frame(MAST):
        p.lathe(B,(0,0,0),X,[(0,.026),(.004,.03),(.164,.03),(.166,.028),(.174,.028),
                            (.176,.03),(.195,.03),(.195,.038),(.197,.04),(.213,.04),
                            (.215,.038),(.215,.03),(.702,.03)],12)
        grip = [(.70,.038),(.704,.042)]
        for t in (.737,.76,1.023,1.046):
            grip.extend([(t-.005,.042),(t-.003,.039),(t+.003,.039),(t+.005,.042)])
        p.lathe("graphite",(0,0,0),X,grip+[(1.078,.042),(1.082,.038)],12)
        p.lathe(B,(0,0,0),X,[(1.081,.037),(1.096,.037),(1.10,.033)],12)
    kit.obj("Hand",at=(.90,0,0),parent=kit.obj("Bar",p))


def step():
    p = kit.Part()
    with p.frame(MAST):
        # Landing and perimeter channels, inset on the mast side
        p.prism("deck",[(-1.66,-1.8),(-.89,-1.8),(-.89,-1.32),(-.84,-1.28),
                        (-.84,-.669),(-1.66,-.669)],'z',.494,.51,.002)
        p.span("yellow",(-1.66,-.67,.49),(-.84,-.62,.51),.002)
        for x in (-1.58,-.932):
            p.box(S,(x,-1.21,.455),(.012,1.116,.064),.002)
            for h in (.42,.49):
                p.box(S,(x,-1.21,h),(.079,1.116,.01),.002)
        for f in (-1.748,-1.21,-.669):
            p.box(S,(-1.256,f,.455),(.652,.014,.064),.002)
            for h in (.42,.49):
                p.box(S,(-1.256,f,h),(.56,.056,.01),.002)
        p.span(S,(-1.66,-1.8,.509),(-.891,-1.784,.61),.002)
        p.span(S,(-1.66,-1.785,.509),(-1.646,-.62,.61),.002)

        for x,f in [(-1.58,-1.72),(-1.58,-.72),(-.92,-1.20),(-.92,-.72)]:
            p.box(D,(x,f,.03),(.16,.16,.02),.002)
            for d in (-1,1):
                for e in (-1,1):
                    anchor(p,x+d*.055,f+e*.055,.04)
            p.box(S,(x,f,.228),(.074,.074,.378),.003)
            p.box(D,(x,f,.403),(.104,.104,.024),.002)
            for d in (-1,1):
                gusset(p,[(x+d*t,h) for t,h in ((.036,.039),(.075,.039),(.036,.127))],
                       'y',f,.012)
        for x,back in ((-1.58,-1.72),(-.92,-1.20)):
            gusset(p,[(.103,back),(.163,back),(.409,-.746),(.349,-.746)],'x',x,.024,.002)
        gusset(p,[(-1.554,.399),(-1.554,.337),(-.95,.103),(-.95,.165)],'y',-.72,.024,.002)

        # Bent treads bolted through the stringers
        for h,front in ((.34,-.31),(.17,.05)):
            p.span("deck",(-1.609,front-.32,h-.019),(-.891,front-.049,h),.002)
            p.span("yellow",(-1.609,front-.05,h-.022),(-.891,front,h),.002)
            for x in (-1.598,-.902):
                p.box(S,(x,front-.16,h-.046),(.02,.314,.056),.002)
        for x,d in ((-1.62,-1),(-.88,1)):
            p.prism(S,[(.412,-.69),(.412,-.643),(.335,-.643),(.335,-.426),(.167,-.298),(.167,-.09),(.106,.021),(.036,.021),
                       (.036,-.095),(.318,-.69)],'x',x-.014,x+.014,.003)
            p.box(D,(x-d*.023,-.018,.029),(.122,.192,.018),.002)
            for f in (-.085,.052):
                anchor(p,x-d*.051,f,.038)
            for h,f in ((.364,-.653),(.288,-.565),(.288,-.464),(.119,-.204),(.119,-.104)):
                p.bolt((x+d*.014,f,h),(d,0,0),.013,.009)
            p.box(S,(x,-.665,.409),(.021,.067,.062),.002)

        # Continuous top tube turned down into the end sockets
        x = -1.62
        path = [(x,-1.76,.515),(x,-1.76,1.61),(x,-.66,1.61),(x,-.66,.515)]
        p.sweep("ochre",kit.fillet(path,.075,4),.018,16)
        p.rod("ochre",(x,-1.21,.515),(x,-1.21,1.61),.018,16)
        p.rod("ochre",(x,-1.76,1.06),(x,-.66,1.06),.018,16)
        for f in (-1.76,-1.21,-.66):
            p.lathe(D,(x,f,.509),UP,[(0,.033),(.014,.033),(.018,.026),(.081,.026)],16)
            for h in ([1.06,1.61] if f == -1.21 else [1.06]):
                p.rod("graphite",(x,f-.035,h),(x,f+.035,h),.024,16)
                p.rod("graphite",(x,f,h-.033),(x,f,h+.019),.023,16)
                p.bolt((x-.021,f,h),(-1,0,0),.011,.007)
    kit.obj("Step",p)


MODELS = {"mast_hoist":hoist,"mast_buttons":buttons,"mast_step":step,"capstan_bar":bar}
names = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else list(MODELS)
for name in names:
    kit.reset()
    MODELS[name]()
    kit.export(name)
