"""Reduction gearing, wound stator and dry brake in motor axes."""
import sys
sys.path.insert(0, 'models/arms/src')
from arms import *

r = Run('arms_motor_core')
r.relieve(112,121,124)
r.as_drawn(115,'ground shaft, bearing and magnet seats')
r.as_drawn(120,'the mating hexagon and both thrust faces must stay')


def gear(o):
    m = Mill(r,o,0)
    for a in (284,292):
        m.tube(a,a+4,11,16,26)


def pillar(o):
    profile = [(281,3),(281,7),(287,7),(288,6.1),(310,6.1),
               (311,7),(317.5,7),(317.5,3)]
    r.swap(o,build(('turn',(.018,.018*3**.5,0),(0,0,1),
                    [(z/1000,q/1000) for z,q in profile],20),r.parts[o.name].at))


def stator(o):
    # The outside seats in the tube. Keep full lands around both ends.
    m = Mill(r,o,1.35)
    for angle in (90,210,330):
        m.radial(217,251,36,42,-5,5,angle)


def winding(o):
    m = Mill(r,o,1.35)
    for z in (225,):
        for a in (-13,10.4):
            m.box(28.3,32.5,a,a+2.6,z,z+16)


def disc(o):
    # Vent through the rim between the two continuous friction faces.
    m = Mill(r,o,0)
    for angle in range(15,360,60):
        m.radial(189.1,191.2,26,36,-1.8,1.8,angle)


def brake(o):
    plate = o.name == 'AR-122'
    m = Mill(r,o,1.35)
    for angle in range(10,360,60):
        m.radial(185.05 if plate else 170,185.45 if plate else 180,38 if plate else 39,46,-4,4,angle)
    if not plate:
        r.paint(o,'K.Steel',lambda p,n: n.z>.99 and p.z>.182)


def coil(o):
    # The entire upper face bears against the brake plate.
    Mill(r,o,0)


r.as_drawn(124,'potted winding enclosed by the cup and brake plate')
for number, make in [(108,gear),(109,pillar),(112,stator),(113,winding),(121,disc),
                     (122,brake),(123,brake),(124,coil)]:
    r.shape(number,make)
r.finish()
