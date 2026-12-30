"""Hydraulic wrist ram in its own cylinder axes."""
import sys
sys.path.insert(0, 'models/arms/src')
from arms import *

r = Run('arms_wrist_ram')
r.as_drawn(511,'a ground chrome rod and its head')
r.as_drawn(519,'a ground ball')
r.as_drawn(526,'hose cut from stock')
r.plain(517,'the gasket seals on this face','+Z')


def rod(o):
    m = Mill(r,o,.5)
    for z in (113,116,119,122):
        m.tube(z,z+1.2,17,19)


def piston(o):
    m = Mill(r,o,0)
    m.bays(120.5,125,38,56,42,6,30,2)


def barrel(o):
    m = Mill(r,o,2)
    for a,b in ((152,238),(262,478),(502,594)):
        m.bays(a,b,108,124,70,4,45,steps=5)


def fork(o):
    m = Mill(r,o,2)
    m.bays(99,104.5,32,92,45,4,42)
    r.join(o,r.solid('rod',(0,0,.08),(0,0,1),.021,.014,r2=.030,on=o))


def race(o):
    Mill(r,o,1.5)
    r.cut(o,r.solid('rod',(0,-.017,0),(0,1,0),.0025,.0334,r0=.0326,on=o))


def jaw(o):
    m = Mill(r,o,2)
    centre = 90 if o.name.endswith('A') else -90
    for offset in (-38,38):
        m.bays(903,938,42,49,44,1,centre+offset,steps=4)
    # Leave the socket outside whole under the counterbores.


for number, make in [(511,rod),(512,piston),(515,barrel),(517,fork),(518,race),
                     ('AR-527-A',jaw),('AR-527-B',jaw)]:
    r.shape(number,make)
r.finish()
