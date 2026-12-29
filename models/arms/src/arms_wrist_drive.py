"""The twist drive, millimetres in arm axes."""
import sys
sys.path.insert(0, 'models/arms/src')
from arms import *
from arm_mill import compact

r = Run('arms_wrist_drive')
r.relieve(461)
r.as_drawn(468, 'a thrust washer with oil or a seat on every surface')


def plate(o):
    m = Mill(r, o, 1.5)
    m.bays(-4271, -4265, 263, 376, 24, 12, 15, 3)
    # The rear face and rim carry the frame and both clips.
    r.paint(o, 'K.Steel', lambda p,n: p.xy.length <= .262 and (n.z < -.9 or p.xy.length < .081))


def turn(o, profile, sides):
    line = [(z/1000,radius/1000) for z,radius in profile]
    r.swap(o,build(('turn',(0,0,0),(0,0,1),line,sides),r.parts[o.name].at))
    r.holes(o)


def housing(o):
    turn(o,[(-4310,200),(-4310,251),(-4306,255),(-4274,255),
            (-4270,251),(-4270,200)],48)
    m = Mill.on(r,o)
    m.bays(-4302, -4278, 242, 262, 8, 12, 7.5, 2)
    r.paint(o, 'K.Steel', lambda p,n: abs(n.z) > .9 or p.xy.length < .201)


def vane(o):
    m = Mill(r, o, .6)
    a,b,t = (157,177,225) if o.name == 'AR-465' else (140,170,45)
    for lo in (-11,6):
        m.radial(-4302,-4278,a,b,lo,lo+5,t)


def rotor(o):
    turn(o,[(-4352,81.5),(-4352,114.5),(-4350.5,116),
            (-4310,116),(-4310,136),(-4270,136),(-4270,81.5),
            (-4271.5,80),(-4282,80),(-4282,86),(-4340,86),
            (-4340,80),(-4350.5,80)],40)


def gland(o):
    Mill(r, o, 1.5).bays(-4336,-4322,140,246,21,12,0,2)
    r.paint(o, 'K.Steel', lambda p,n: n.z > .99 and p.z > -4.311)


for number, make in [(461,plate),(463,housing),(465,vane),(466,rotor),(467,vane),(469,gland)]:
    r.shape(number,make)
# Leave the twelve screw holes and sealing lands untouched.
compact(r[463],D.budget(r.parts['AR-463'].piece),lambda p: abs(p.xy.length-.235)<.0065)
r.finish()
