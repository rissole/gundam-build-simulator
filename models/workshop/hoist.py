"""Rope stations. Run from the repository root with

blender -b --factory-startup --python-exit-code 1 --python models/workshop/hoist.py

Metres, Godot axes. hoist_clip and hoist_recall mount on the unchanged
rope_access fixture nodes with their own origins and visibility. All other
parts replace the corresponding blockout visual at its centre in the leaf
or fixed rear frame. The gate, line and hook remain game-owned. The longer
front arms share their first 650 mm with the neighbouring davit.
"""
import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import workshop as w

kit, Part, move, rot = w.kit, w.Part, w.move, w.rot
kit.OUT = HERE / "output"
data = json.loads((w.ROOT / "game/workshop/assets/workshop-layout.json").read_text())["workshop"]
X, Y, Z = (1,0,0), (0,1,0), (0,0,1)
SIGNS = (-1,1)


def reel():
    p = Part()
    # The hub remains exactly on the E target. Flanges and the brake bail
    # fit inside the former clip's 120 x 180 x 120 mm outline.
    turns = [(-.036,.044),(-.034,.051),(-.029,.051),(-.028,.033)]
    for i in range(9):
        t = -.027+i*.006
        turns.extend([(t,.034),(t+.003,.037),(t+.005,.036)])
    turns.extend([(.028,.033),(.029,.051),(.034,.051),(.036,.044)])
    p.lathe("bronze",(0,0,0),X,turns,20)
    p.rod("steel",(-.057,0,0),(.057,0,0),.011)
    for sign in SIGNS:
        with p.frame(rot(Y,90*sign)):
            # Outboard cast bearings and pressed side cheeks, relieved at
            # the line exit. In this frame the shaft runs along +Z.
            p.prism("slate",[(-.045,-.066),(.038,-.066),(.031,.015),
                             (.014,.033),(-.017,.033),(-.032,.016)],"z",.037,.044,.002)
            p.lathe("yellow",(0,0,.044),Z,[(0,.028),(.006,.028),(.009,.021)],16)
            p.bolt((0,0,.053),Z,.010,.006)
            p.prism("deep_slate",[(-.041,-.061),(-.041,-.022),(-.009,-.061)],
                    "x",.018,.022,.001)
    p.box("slate",(0,-.066,0),(.097,.012,.089),.003)
    # Finned transverse motor, reduction bell and cable gland.
    p.lathe("graphite",(-.04,-.067,0),X,[(0,.014),(.004,.018),(.051,.018),
                                        (.054,.022),(.074,.022),(.081,.016)],12)
    for i in range(5):
        x = -.031+.008*i
        p.rod("steel",(x,-.067,0),(x+.002,-.067,0),.020,12)
    p.prism("yellow",[(-.018,-.077),(.017,-.077),(.026,0),(.014,.021),
                      (-.015,.021),(-.026,0)],"x",.044,.050,.002)
    for y in (-.067,0):
        p.bolt((.050,y,0),X,.008,.006)
    for x in (-.024,.024):
        p.rod("steel",(x,-.048,-.054),(x,-.010,-.054),.005,8)
    p.rod("steel",(-.039,-.047,-.054),(.039,-.047,-.054),.005)
    # Brake lever and a narrow black grip below the existing recall key.
    p.sweep("yellow",kit.fillet([(-.052,0,0),(-.052,.065,.029),
                                 (-.052,.076,.032),(.025,.076,.032)],.008),.005,8)
    p.rod("rubber",(-.030,.076,.032),(.028,.076,.032),.009)
    return p


def hanger():
    # Separate mount behind the brake handle. Origin on the drum, +Z
    # towards the boom. Turn with the gate, never with the retracting line.
    p = Part()
    for side in SIGNS:
        x = side*.040
        p.box("deep_slate",(x,.096,.014),(.012,.148,.025),.002)
        p.prism("slate",[(.006,.118),(.006,.164),(.047,.164)],"x",x-.004,x+.004)
    p.box("slate",(0,.161,.030),(.096,.014,.056),.002)
    return p


def recall():
    p = Part()
    p.box("deep_slate",(0,-.018,0),(.10,.064,.10),.006)
    p.lathe("steel",(0,.014,0),Y,[(0,.045),(.009,.045),(.012,.039)],16)
    p.lathe("graphite",(0,.026,0),Y,[(0,.035),(.017,.035),(.024,.030)],16)
    for i in SIGNS:
        for j in SIGNS:
            p.bolt((i*.039,.014,j*.039),Y,.005,.004)
    return p


def pier(size):
    p = Part()
    a,h,b = [n/2 for n in size]
    p.box("deep_slate",(0,-h+.012,0),(2*a,.024,2*b),.003)
    p.rod("slate",(0,-h+.024,0),(0,h-.06,0),.62*a,12)
    for i in SIGNS:
        p.prism("slate",[(i*.46*a,-h+.024),(i*.98*a,-h+.024),
                         (i*.46*a,-h+.115)],"z",-.006,.006)
        for j in SIGNS:
            p.bolt((i*.74*a,-h+.024,j*.74*b),Y,.008,.005)
    p.box("ochre",(0,h-.078,0),(a*1.75,.038,b*1.75),.004)
    p.rod("steel",(0,h-.060,0),(0,h,0),.023,10)
    return p


def arm(size):
    p = Part()
    a,h,b = [n/2 for n in size]
    start = -a+(.650 if size[0]>1 else 0)
    finish = a-h
    # Stop the forks on the tip end plate. The underside is recessed over
    # the round pier socket, which is always at the other end.
    if size[0] < 1:
        p.rod("deep_slate",(start+h,-h,0),(start+h,h,0),h*.95,12)
    p.box("slate",((start+finish)/2,0,0),(finish-start,1.56*h,.016),.003)
    for sign in SIGNS:
        p.box("ochre",((start+finish)/2,sign*.86*h,0),(finish-start,.28*h,1.82*b),.002)
    return p


def tip(size, direction):
    p = Part()
    a,h,b = [n/2 for n in size]
    with p.frame(rot(Y,180 if direction<0 else 0)):
        # A channel carries a grooved sheave. The rope leaves tangent at
        # the far end, on the centreline of the unchanged anchor.
        r = h*.86
        z = b-r
        for s in SIGNS:
            p.prism("ochre",[(-b,-h*.92),(z,-h*.92),(b,-h*.44),
                              (b,h*.44),(z,h*.92),(-b,h*.92)],
                    "x",s*a*.74-.006,s*a*.74+.006,.002)
            p.bolt((s*a*.74,0,z),(s,0,0),.013,.011)
        p.box("slate",(0,0,-r),(.051,.038,2*(b-r)),.003)
        p.lathe("steel",(-.027,0,z),X,[(0,r),(.014,r),(.024,r-.008),
                                        (.030,r-.008),(.040,r),(.054,r)],16)
        p.rod("graphite",(-a,0,z),(a,0,z),.009)
    return p


def models():
    yield "hoist_clip",reel(),(.12,.18,.12)
    yield "hoist_hanger",hanger(),(.10,.34,.12)
    yield "hoist_recall",recall(),(.10,.10,.10)
    seen = set()
    for part in data["solids"]:
        code, size = part["id"], part["size"]
        if not (code.startswith(("rope_boom_","rope_davit_")) or "_davit_pier_" in code):
            continue
        if "pier" in code:
            name,build = "pier",pier
        elif "_arm_" in code:
            name,build = "arm",arm
        else:
            reverse = "front_r" in code or "rear" in code
            name = "reverse" if reverse else "tip"
            build = lambda dims: tip(dims,-1 if reverse else 1)
        name = "hoist_"+name+"_"+str(round(1000*max(size)))+"_"+str(round(1000*min(size)))
        if name not in seen:
            seen.add(name)
            yield name,build(size),size


def main():
    for name,part,size in models():
        kit.reset()
        node = w.obj(name,part)
        w.bpy.context.view_layer.update()
        for point in node.bound_box:
            assert all(abs(x)<=dim/2+.0001 for x,dim in zip(point,(size[0],size[2],size[1]))), (name,point)
        print(name,kit.triangles(),"triangles")
        kit.export(name)
    w._draw["reset"](False)
    w._place("hoist_pier_1200_100",(-.5,-.6,0),kit.OUT)
    w._place("hoist_arm_600_100",(-.25,0,0),kit.OUT)
    w._place("hoist_tip_300_100",(0,0,.10),kit.OUT)
    w._place("hoist_clip",(-.34,-.20,-.05),kit.OUT)
    w._place("hoist_hanger",(-.34,-.20,-.05),kit.OUT)
    w._place("hoist_recall",(-.34,.05,-.05),kit.OUT)
    a = w._shot((.66,.62,-1.06),(-.23,-.19,.035),34,(960,720))
    b = w._shot((-.05,-.098,-.47),(-.34,-.19,-.05),31,(800,720))
    w._board([(a,(0,0)),(b,(960,0))],(1760,720),kit.OUT/"hoist.jpg")


if __name__ == "__main__":
    main()
