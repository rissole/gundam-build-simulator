"""Stand S. Run with blender -b --factory-startup --python models/rigs/socket-stand/build.py.
Frame at the spindle, metres, Y up. Fork and jaw meshes share the spindle frame.
"""
import sys
from math import cos, sin, tau
from pathlib import Path
from importlib.util import module_from_spec, spec_from_file_location

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
spec = spec_from_file_location("kit", HERE.parents[1]/"rig-kit/build.py")
kit = module_from_spec(spec)
spec.loader.exec_module(kit)
kit.OUT = HERE/"output"
kit.reset()
Part, obj = kit.Part, kit.obj
S, D, M, A = "slate", "deep_slate", "steel", "yellow"
X, Y, Z = (1,0,0), (0,1,0), (0,0,1)

# Twin bed runners and a tapered casting carrying the reduction box.
p = Part()
for sign in (-1,1):
    x = sign*.49
    p.box(D,(x,-1.042,-.43),(.19,.116,1.85),.012)
    for z in (-1.27,.41):
        p.anchor(x,-.984,z)
for z in (-1.13,.24):
    p.box(S,(0,-1.041,z),(.79,.09,.16),.008)
p.box(D,(0,-.972,-1.135),(1.15,.05,.4),.01)
p.prism(S,[(-.37,-.947),(.37,-.947),(.17,-.18),(-.17,-.18)],'z',-1.31,-1.06,.016)
for s in (-1,1):
    for z in (-1.26,-1.02):
        p.anchor(s*.45,-.947,z)
p.lathe(D,(0,0,0),Z,[(-1.39,.19),(-1.37,.235),(-1.11,.235),(-1.075,.19)],48)
for z in (-1.39,-1.09):
    p.ring_solid(S,(0,0,z),Z,[(-.01,.25),(.01,.25)],.09,40)
    for i in range(8):
        t = tau*i/8
        p.bolt((.21*cos(t),.21*sin(t),z+.01*(1 if z>-1.2 else -1)),(0,0,1 if z>-1.2 else -1),.014,.009)
p.rod(M,(0,0,-1.45),(0,0,-1.0),.075,32)
# Folding leaf stowed flat against the operator's side of the column.
p.rod(M,(-.34,-.84,-1.35),(.34,-.84,-1.35),.018)
for s in (-1,1):
    p.box(S,(s*.22,-.84,-1.32),(.06,.072,.105),.006)
    # The hinge's collar stands 2 mm proud of its lug on both sides.
    p.rod(A,(s*.188,-.84,-1.35),(s*.252,-.84,-1.35),.029)
    p.rod(M,(s*.19,-.795,-1.35),(s*.19,-.51,-1.35),.013)
p.box("deck",(0,-.64,-1.382),(.68,.39,.04),.009)
p.box(A,(0,-.445,-1.382),(.68,.018,.042),.004)
obj("Pedestal",p)

p = Part()
p.torus(A,(0,0,0),Z,.235,.018,48,10)
for i in range(4):
    t = tau*i/4
    p.rod(M,(0,0,0),(.235*cos(t),.235*sin(t),0),.013)
p.rod(D,(0,0,-.032),(0,0,.03),.055,24)
p.bolt((0,0,-.032),(0,0,-1),.028,.015)
p.lathe("graphite",(.235,0,0),Z,[(-.13,.016),(-.124,.022),(-.04,.018),(-.03,.022),(-.014,.015)],20)
obj("HandWheel",p,at=(0,0,-1.465))

p, bolts = Part(), Part()
p.rod(D,(0,0,-1.035),(0,0,-.955),.099,32)
p.box(S,(0,-.052,-.965),(.62,.12,.07),.009)
p.box(D,(0,-.0725,-.905),(.404,.19,.05),.007)
for x in (-.13,.13):
    for y in (-.1175,-.0275):
        bolts.rod(M,(x,y,-1.012),(x,y,-.841),.012,16)
        bolts.hexa(A,(x,y,-1.01),(0,0,-1),.021,.016)
for side, label in ((-1,"L"),(1,"R")):
    x = .31*side
    p.rod(M,(x,-.117,-.965),(x,.016,-.965),.029,20)
    arm, jaw = Part(), Part()
    arm.rod(S,(x,-.093,-.965),(x,-.002,-.965),.046,24)
    arm.box(S,(x,-.046,-.71),(.068,.086,.51),.006)
    for z in (-.67,-.485):
        arm.box(S,(x,-.012,z),(.085,.16,.08),.005)
        arm.box(M,(side*.208,-.0375,z),(.124,.05,.078),.003)
        jaw.box(A,(side*.207,.0325,z),(.122,.04,.065),.004)
        jaw.rod(M,(side*.249,.05,z),(side*.249,.104,z),.016,16)
        jaw.hexa(D,(side*.249,.103,z),Y,.022,.014)
    obj("Fork"+label,arm)
    obj("Jaw"+label,jaw)
obj("Spindle",p)
obj("HeadBolts",bolts)
kit.export("socket_stand")
