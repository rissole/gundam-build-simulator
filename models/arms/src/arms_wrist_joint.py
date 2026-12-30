"""Wrist joint. Leave both guide slots and the running ball untouched."""
import sys, math
sys.path.insert(0, 'models/arms/src')
from arms import *

r = Run('arms_wrist_joint')
r.relieve(470,472)
r.as_drawn(480, 'moulded rubber bellows with the full wall drawn')


def spider(o):
    m = Mill(r,o,3)
    trim_rims(o,.002)
    m.bays(-4367,-4351,132,182,36,8)
    for angle in (0,-90):
        for z in (-4391,-4364):
            m.radial(z,z+13,232,325,-34,34,angle)
    r.paint(o,'K.Steel',lambda p,n: abs(n.z)>.99 and (p.xy.length<.124 or n.z<0))


def neck(o):
    """One continuous casting. Full rings at the lands and eight axial ribs."""
    from math import tau,cos,sin
    from small import mesh
    profile = [(-4390,128),(-4390,216),(-4394,220),(-4410,220),(-4414,216),
               (-4414,180),(-4436,180),(-4440,None),(-4766,None),
               (-4770,185),(-4830,185),(-4834,None),(-5126,None),
               (-5130,185),(-5190,185),(-5194,None),(-5440,None),
               (-5444,180),(-5491,180),(-5495,176),(-5495,114),
               (-5493,112),(-5472,112),(-5470,114),(-5470,165),(-4414,165),
               (-4414,128),(-4412,126),(-4392,126)]
    n = 40
    points,faces = [],[]
    for i,(z,radius) in enumerate(profile):
        for j in range(n):
            angle = tau*j/n
            radial = radius or (180 if j%5 in (0,1,4) else 172)
            points.append(r.local(o,(radial*cos(angle)/1000,radial*sin(angle)/1000,z/1000)))
            a,b = i*n,((i+1)%len(profile))*n
            k = (j+1)%n
            faces.append((a+j,a+k,b+k,b+j))
    r.swap(o,mesh(points,faces))
    split_faces(o.data)
    r.holes(o)
    r.paint(o,'K.Steel',lambda p,n: p.xy.length < .166 or abs(n.z)>.99)


def ball(o):
    m = Mill(r,o,3)
    m.bays(-5775,-5764,52,138,30,8)


def cup_half(o):
    m = Mill(r,o,2)
    # Keep a column around the four screws and the horizontal guide key.
    for angle in (-45,45):
        m.bays(-5598,-5536,141,162,24,1,angle,steps=4)


def foot(o):
    m = Mill(r,o,2.5)
    # Stop the base chamfer against the 1 mm step up to the web.
    for side in (-1,1):
        tool = [(x,side*y,z) for x in (.146,.387) for y,z in
                ((.0429,-5.738),(.045,-5.738),(.045,-5.744),(.0429,-5.74))]
        r.cut(o,build(('hull',tool),r.parts[o.name].at))
    m.box(228,372,-26,26,-5766,-5749)
    m.box(228,288,-24,24,-5730,-5703)


def pin(o):
    line = [(-58,0),(-58,18),(-60,18),(-60,27.5),(-57.5,30),
            (-52,30),(-52,20)]
    for i in range(4):
        y = 35+4.5*i
        # Circumscribe the 18.5 mm root so no flat overcuts the thread.
        root = 18.51/math.cos(math.pi/15)
        line.extend([(y,20),(y,root),(y+2,root),(y+2,20)])
    line.extend([(52,18.5),(52,0)])
    spec = ('turn',(.44,0,-4.35),(0,1,0),[(y/1000,d/1000) for y,d in line],15)
    r.swap(o,build(spec,r.parts[o.name].at))


for number, make in [(471,neck),(470,spider),(472,ball),(473,cup_half),(475,foot),(477,pin)]:
    r.shape(number,make)
r.finish()
