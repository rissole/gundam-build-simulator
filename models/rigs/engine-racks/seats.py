"""Rack-local transforms from the registered P,Q,A vertices."""
from math import cos, sin, radians

PLATES = (('BP-201__001',.456),('BP-212__001',.316),
          ('BP-201__002',.220),('BP-212__002',.080))


def plates(b):
    for uid,y in PLATES:
        v,t = b.mesh(uid)
        a = .19 if uid.startswith('BP-201') else -.314
        yield uid,[(p,y+a-w,q) for p,q,w in v],t


def swing(name):
    # x,z signs in order --, -+, +-, ++
    return 90 if int(name[-1]) in (0,3) else -90


# Centre X, level above floor, translation Z, yaw after (P,-A,Q).
def bays():
    for unit,y in enumerate((1.15,.46),1):
        yield 'BP-208__%03d'%unit,-1.715,y,-.26,0
        yield 'BP-209__%03d'%unit,-.315,y,.425,0
        for j in range(2):
            yield 'BP-231__%03d'%(2*unit-1+j),.90+j*1.02,y,-.185,-30+j*180


def hand(b):
    for uid,x,y,z,angle in bays():
        v,t = b.mesh(uid)
        c,s = cos(radians(angle)),sin(radians(angle))
        h = y+(.165 if angle==0 else -.3605)
        yield uid,[(x+c*p+s*q,h-a,z-s*p+c*q) for p,q,a in v],t


def pads(uid):
    # X and Z in the turned part frame, half set mirrored across the centre.
    if '208' in uid:
        return [(.32,.30),(.32,.35)]
    if '209' in uid:
        return [(.48,-.4),(.32,-.45)]
    return [(.40,.14),(.20,.37)]
