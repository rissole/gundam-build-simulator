"""Rack-local transforms from the registered P,Q,A vertices."""
from math import cos, sin, radians

PLATES = (('BP-201__001',.84),('BP-212__001',.68),
          ('BP-201__002',.52),('BP-212__002',.36))


def plates(b):
    for uid,y in PLATES:
        v,t = b.mesh(uid)
        a = .19 if uid.startswith('BP-201') else -.314
        yield uid,[(p,y+a-w,q) for p,q,w in v],t


def swing(name):
    # x,z signs in order --, -+, +-, ++
    return 90 if int(name[-1]) in (0,3) else -90
