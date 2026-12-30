"""Forgings under the covers. Dimensions in arm millimetres."""
import sys
sys.path.insert(0, 'models/arms/src')
from arms import *

r = Run('arms_shells_frame')
r.relieve(721,722,725,728,734,743)
r.plain(721, 'the jaw bears directly against the bone on both faces', '-X -Y')
r.plain(734, 'the hinge foot sits flush against the spine', '-Y')
r.plain(743, 'the case needs its flat mounting land alongside the slider', '-X')


def jaw(o):
    m = Mill(r,o,5)
    m.box(412,426,20,270,-1915,-1855)
    m.box(30,195,364,386,-2010,-1860)
    m.box(325,400,368,386,-2010,-1860)
    for z in (-2126,-1845):
        m.box(372,412,20,260,z,z+11)


def rail(o):
    m = Mill(r,o,5)
    for a,b in ((1945,1995),(2030,2072),(2108,2242),(2276,2302)):
        for x in (225,284):
            m.box(x,x+19,405,525,-b,-a)
    m.box(242,286,383,400,-2300,-2060)


def hook(o):
    m = Mill(r,o,5)
    for x,y in ((325,465),(495,640)):
        for z in (-3803,-3768):
            m.box(x,y,-340,-313,z,z+11)
        for a in (-351,-311):
            m.box(x,y,a,a+9,-3792,-3768)
    for a,b in ((-270,-150),(-110,10),(50,120)):
        m.box(294,305,a,b,-3786,-3766)
        m.box(262,292,a,b,-3803,-3790)


def tie(o):
    m = Mill(r,o,4)
    y = -384 if o.name == 'AR-726' else 177
    for a,b in ((-170,-15),(15,170)):
        for z in ((-3803,-3767) if y > 0 else (-3803,)):
            m.box(a,b,y+8,y+26,z,z+10)
        for side in (y-1,y+25):
            m.box(a,b,side,side+10,-3790,-3770)


def outrigger(o):
    m = Mill(r,o,4)
    for a,b in ((-790,-600),(-560,-380)):
        m.box(665,673,a,b,-3792,-3768)
    m.box(640,695,-832,-823,-3752,-3718)
    m.box(638,697,-866,-834,-3718,-3707)
    m.box(638,697,-866,-834,-3841,-3832)
    m.box(699,710,-866,-834,-3805,-3745)


def hinge(o):
    m = Mill(r,o,2.5)
    m.box(528,590,-852,-839,-4035,-3925)
    m.box(512,519,-868,-850,-4035,-3925)
    for z in (-4081,-3888):
        m.box(525,590,-868,-848,z,z+9)


def latch(o):
    m = Mill(r,o,2)
    def pocket(a,b,lo,hi):
        m.sweep(a-4087,b-4087,[(905+(u+n-125)/2**.5,755+(n-u-125)/2**.5)
                               for u,n in ((-165,lo),(-55,lo),(-55,hi),(-165,hi))])
    pocket(-30,-23,28,62)
    pocket(23,30,28,62)


for number, make in [(721,jaw),(722,rail),(725,hook),(726,tie),(727,tie),
                     (728,outrigger),(734,hinge),(743,latch)]:
    r.shape(number,make)
r.finish()
